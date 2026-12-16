# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/cargo-build-macos-binary/action.yml](.github/actions/cargo-build-macos-binary/action.yml)
- [.github/actions/cross-build-binary/action.yml](.github/actions/cross-build-binary/action.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-3rdparty.csv](LICENSE-3rdparty.csv)
- [README.md](README.md)
- [config/tutorials/stackoverflow/index-config.yaml](config/tutorials/stackoverflow/index-config.yaml)
- [docs/get-started/installation.md](docs/get-started/installation.md)
- [docs/get-started/quickstart.md](docs/get-started/quickstart.md)
- [docs/log-management/_category_.yaml](docs/log-management/_category_.yaml)
- [docs/reference/_category_.yaml](docs/reference/_category_.yaml)
- [docs/telemetry.md](docs/telemetry.md)
- [quickwit/Cargo.lock](quickwit/Cargo.lock)
- [quickwit/Cargo.toml](quickwit/Cargo.toml)
- [quickwit/Cross.toml](quickwit/Cross.toml)
- [quickwit/quickwit-cli/Cargo.toml](quickwit/quickwit-cli/Cargo.toml)
- [quickwit/quickwit-cli/src/logger.rs](quickwit/quickwit-cli/src/logger.rs)
- [quickwit/quickwit-serve/Cargo.toml](quickwit/quickwit-serve/Cargo.toml)
- [quickwit/quickwit-serve/src/grpc.rs](quickwit/quickwit-serve/src/grpc.rs)
- [quickwit/quickwit-serve/src/lib.rs](quickwit/quickwit-serve/src/lib.rs)
- [quickwit/quickwit-serve/src/openapi.rs](quickwit/quickwit-serve/src/openapi.rs)
- [quickwit/quickwit-serve/src/rest.rs](quickwit/quickwit-serve/src/rest.rs)

</details>



## Purpose and Scope

This document provides a high-level introduction to Quickwit's architecture, core components, and data flows. It explains what Quickwit is, how its services interact, and where data flows through the system from ingestion to search.

For detailed information about specific subsystems:
- Highlight distinguishing features: see [Key Features](#1.1)
- Deep dive into architecture and storage models: see [System Architecture](#1.2)
- Core service implementations: see [Core Services](#2)
- API specifications: see [API Reference](#3)
- Configuration options: see [Configuration](#4)
- Development and deployment: see [Development and Deployment](#5)

---

## What is Quickwit?

Quickwit is a **distributed search and analytics engine** designed for log management and observability use cases. It is built in Rust and provides both full-text search and analytics capabilities over large-scale data stored in cost-effective object storage (S3, GCS, Azure Blob Storage).

The system is designed as a **cloud-native, microservices-based architecture** where each service type (searcher, indexer, control plane, metastore, ingester) can be scaled independently. All services communicate via gRPC internally and expose REST APIs externally. Recent versions have expanded capabilities to include a Parquet-based metrics engine powered by DataFusion [quickwit/Cargo.toml:13-15]().

**Sources:**
- [quickwit/Cargo.toml:1-81]()
- [quickwit/quickwit-serve/src/lib.rs:77-116]()
- [README.md:32-72]()

---

## System Architecture

### High-Level Component View

```mermaid
graph TB
    subgraph "External Interfaces"
        CLI["CLI<br/>(quickwit-cli)"]
        WebUI["Web UI<br/>(React)"]
        RestClients["REST/HTTP Clients"]
        GrpcClients["gRPC Clients"]
    end
    
    subgraph "API Gateway"
        QuickwitServe["quickwit-serve<br/>REST & gRPC Server"]
    end
    
    subgraph "Core Services"
        Searcher["SearchService<br/>(quickwit-search)"]
        Indexer["IndexingService<br/>(quickwit-indexing)"]
        ControlPlane["ControlPlane<br/>(quickwit-control-plane)"]
        Metastore["MetastoreService<br/>(quickwit-metastore)"]
        IngestRouter["IngestRouter<br/>(quickwit-ingest)"]
        Ingester["Ingester<br/>(quickwit-ingest)"]
        Janitor["JanitorService<br/>(quickwit-janitor)"]
        Analytics["MetricsEngine<br/>(quickwit-datafusion)"]
    end
    
    subgraph "Infrastructure"
        Cluster["Cluster<br/>(quickwit-cluster)<br/>Chitchat Gossip"]
        Storage["StorageResolver<br/>(quickwit-storage)<br/>S3/GCS/Azure"]
        WAL["mrecordlog WAL"]
    end
    
    CLI --> QuickwitServe
    WebUI --> QuickwitServe
    RestClients --> QuickwitServe
    GrpcClients --> QuickwitServe
    
    QuickwitServe --> Searcher
    QuickwitServe --> Indexer
    QuickwitServe --> ControlPlane
    QuickwitServe --> Metastore
    QuickwitServe --> IngestRouter
    QuickwitServe --> Analytics
    
    IngestRouter --> Ingester
    Ingester --> WAL
    
    Indexer --> Ingester
    Indexer --> Storage
    Indexer --> Metastore
    
    Searcher --> Storage
    Searcher --> Metastore
    Analytics --> Storage
    
    ControlPlane --> Indexer
    ControlPlane --> Metastore
    ControlPlane --> Ingester
    
    Janitor --> Storage
    Janitor --> Metastore
    
    Searcher -.-> Cluster
    Indexer -.-> Cluster
    ControlPlane -.-> Cluster
    Metastore -.-> Cluster
    Ingester -.-> Cluster
```

**Diagram: Quickwit Service Architecture**

This diagram shows the main Rust crates and their relationships. Each box corresponds to a workspace member in [quickwit/Cargo.toml:4-42](). For details on the dual storage model and inter-service communication, see [System Architecture](#1.2).

**Sources:**
- [quickwit/Cargo.toml:4-42]()
- [quickwit/quickwit-serve/src/lib.rs:77-116]()

---

## Core Components

| Component | Crate | Primary Responsibilities |
|-----------|-------|--------------------------|
| **quickwit-serve** | `quickwit-serve` | REST & gRPC API gateway, request routing, middleware (compression, CORS, rate limiting) [quickwit/quickwit-serve/src/rest.rs:131-203]() |
| **SearchService** | `quickwit-search` | Distributed search execution, root-leaf query planning, result merging [quickwit/quickwit-search/Cargo.toml:1-64]() |
| **IndexingService** | `quickwit-indexing` | Actor-based indexing pipeline, document processing, Tantivy index management [quickwit/quickwit-indexing/Cargo.toml:1-120]() |
| **ControlPlane** | `quickwit-control-plane` | Cluster orchestration, indexing scheduler, ingest controller, shard allocation [quickwit/quickwit-control-plane/Cargo.toml:1-50]() |
| **MetastoreService** | `quickwit-metastore` | Metadata management (indexes, splits, sources, shards), PostgreSQL or file-backed [quickwit/quickwit-metastore/Cargo.toml:1-100]() |
| **IngestRouter** | `quickwit-ingest` | Route documents to shards, load balancing [quickwit/quickwit-ingest/Cargo.toml:1-62]() |
| **Ingester** | `quickwit-ingest` | Replicated write-ahead log, durable document buffering [quickwit/quickwit-ingest/Cargo.toml:1-62]() |
| **Metrics Engine** | `quickwit-datafusion` | Distributed SQL queries over Parquet splits using DataFusion [quickwit/quickwit-datafusion/Cargo.toml:1-50]() |
| **JanitorService** | `quickwit-janitor` | Garbage collection, retention policy enforcement [quickwit/quickwit-janitor/Cargo.toml:1-40]() |
| **Cluster** | `quickwit-cluster` | Node discovery via Chitchat gossip, membership tracking [quickwit/quickwit-cluster/Cargo.toml:1-50]() |

**Sources:**
- [quickwit/Cargo.toml:4-42]()
- [quickwit/quickwit-serve/src/lib.rs:77-116]()

---

## Service Initialization Flow

```mermaid
graph TB
    Start["serve_quickwit()"]
    
    StartCluster["start_cluster_service()<br/>Chitchat initialization"]
    
    ResolveMetastore["Resolve Metastore<br/>MetastoreResolver"]
    
    StartControlPlane["start_control_plane_if_needed()<br/>Setup ControlPlane actor"]
    
    StartIndexing["start_indexing_service()<br/>IndexingService actor"]
    
    SetupIngestV2["setup_ingest_v2()<br/>IngestRouter + Ingester"]
    
    StartSearcher["start_searcher_service()<br/>SearchJobPlacer + SearchService"]
    
    StartJanitor["start_janitor_service()<br/>JanitorService actor"]
    
    StartGrpc["start_grpc_server()<br/>Mount gRPC services"]
    
    StartRest["start_rest_server()<br/>Mount REST routes"]
    
    Start --> StartCluster
    StartCluster --> ResolveMetastore
    ResolveMetastore --> StartControlPlane
    StartControlPlane --> StartIndexing
    StartIndexing --> SetupIngestV2
    SetupIngestV2 --> StartSearcher
    StartSearcher --> StartJanitor
    StartJanitor --> StartGrpc
    StartJanitor --> StartRest
```

**Diagram: Service Initialization Sequence**

This flow is orchestrated during the startup of the `quickwit` binary. The `start_grpc_server` function in [quickwit/quickwit-serve/src/grpc.rs:45-52]() and `start_rest_server` in [quickwit/quickwit-serve/src/rest.rs:131-136]() mount the respective service handlers based on the node's enabled services.

**Sources:**
- [quickwit/quickwit-serve/src/lib.rs:77-116]()
- [quickwit/quickwit-serve/src/grpc.rs:45-160]()
- [quickwit/quickwit-serve/src/rest.rs:131-203]()

---

## Data Flows

### Ingestion Flow (IngestV2)

Quickwit features a durable ingestion system called **IngestV2**, which uses a replicated Write-Ahead Log (WAL) for reliability. For more details, see [Key Features](#1.1).

```mermaid
graph LR
    DataSource["Data Source<br/>(Kafka/Kinesis/REST)"]
    
    IngestRouter["IngestRouter<br/>(quickwit-ingest)"]
    
    Ingester1["Ingester Primary<br/>(quickwit-ingest)"]
    Ingester2["Ingester Replica"]
    
    WAL["mrecordlog WAL"]
    
    IndexingService["IndexingService<br/>(quickwit-indexing)"]
    
    Storage["Object Storage<br/>(quickwit-storage)"]
    
    Metastore["MetastoreServiceClient<br/>(quickwit-metastore)"]
    
    DataSource --> IngestRouter
    IngestRouter --> Ingester1
    IngestRouter --> Ingester2
    Ingester1 --> WAL
    Ingester2 --> WAL
    IndexingService --> Ingester1
    IndexingService --> Storage
    IndexingService --> Metastore
```

**Diagram: Document Ingestion Pipeline**

Documents flow through the `IngestRouter`, which assigns them to shards managed by `Ingester` instances. Ingesters provide durable storage via a replicated WAL (`mrecordlog`) before acknowledging writes. The `IndexingService` pulls from ingesters, processes documents, and publishes "splits" (index fragments) to object storage.

**Sources:**
- [quickwit/quickwit-serve/src/lib.rs:85-91]()
- [quickwit/quickwit-ingest/Cargo.toml:1-62]()
- [quickwit/Cargo.toml:167-167]()

---

### Search Flow

Quickwit supports distributed search across cloud storage using a root-leaf pattern. It also includes an Elasticsearch-compatible API for easy migration [README.md:98-111]().

```mermaid
graph LR
    SearchRequest["Search Request<br/>/api/v1/index/search"]
    
    RootSearch["Root Search Node<br/>SearchService"]
    
    MetastoreQuery["Query Metastore<br/>Get relevant splits"]
    
    LeafSearch1["Leaf Search Node 1<br/>SearchService"]
    LeafSearch2["Leaf Search Node 2<br/>SearchService"]
    
    FetchSplit1["Fetch Split from Storage"]
    FetchSplit2["Fetch Split from Storage"]
    
    Merge["Merge Results"]
    
    SearchRequest --> RootSearch
    RootSearch --> MetastoreQuery
    MetastoreQuery --> LeafSearch1
    MetastoreQuery --> LeafSearch2
    LeafSearch1 --> FetchSplit1
    LeafSearch2 --> FetchSplit2
    FetchSplit1 --> Merge
    FetchSplit2 --> Merge
```

**Diagram: Distributed Search Execution**

The root search node queries the metastore for relevant splits, dispatches leaf search requests to searcher nodes, and merges results. This implements a scatter-gather pattern optimized for high-latency object storage.

**Sources:**
- [quickwit/quickwit-search/Cargo.toml:1-64]()
- [quickwit/quickwit-serve/src/rest.rs:55-57]()
- [quickwit/quickwit-serve/src/search_api.rs:41-42]()

---

## Cluster Coordination

Quickwit uses the **Chitchat** gossip protocol for cluster membership and state dissemination.

```mermaid
graph TB
    Chitchat["Chitchat Gossip Protocol"]
    
    ClusterService["Cluster Service<br/>(quickwit-cluster)"]
    
    NodeDiscovery["Node Discovery<br/>& Readiness Tracking"]
    
    BalanceChannels["gRPC Balance Channels<br/>(Load Balancing)"]
    
    Chitchat --> ClusterService
    ClusterService --> NodeDiscovery
    NodeDiscovery --> BalanceChannels
```

**Diagram: Cluster Membership Flow**

The `Cluster` service wraps Chitchat to provide node discovery and health tracking. Internal gRPC clients use `BalanceChannel` middleware to load balance requests across available nodes based on this cluster state [quickwit/quickwit-serve/src/lib.rs:63-74]().

**Sources:**
- [quickwit/quickwit-cluster/Cargo.toml:1-50]()
- [quickwit/quickwit-serve/src/lib.rs:63-74]()
- [quickwit/Cargo.toml:107-107]()

---

## Configuration and Deployment

### Node Configuration

Quickwit nodes are configured via the `NodeConfig` struct [quickwit/quickwit-config/Cargo.toml:1-30](). Key settings include:

- **Enabled services**: Which `QuickwitService` types to run (Searcher, Indexer, ControlPlane, etc.) [quickwit/quickwit-serve/src/lib.rs:77-78]().
- **Network settings**: REST and gRPC listen addresses.
- **Storage**: URIs for S3, GCS, Azure, or local storage [quickwit/quickwit-storage/Cargo.toml:1-112]().
- **Metastore**: Backend selection (PostgreSQL or file-based) [quickwit/quickwit-metastore/Cargo.toml:112-113]().

### Build and Deployment

Quickwit is distributed as a single binary that can be deployed in various modes:
- **All-in-one**: For simple setups or local development.
- **Distributed**: Scaling searchers and indexers independently for production.
- **Docker/Kubernetes**: Official images and Helm charts are provided [README.md:62-63]().

**Sources:**
- [quickwit/quickwit-cli/Cargo.toml:1-133]()
- [quickwit/quickwit-config/Cargo.toml:1-30]()
- [docs/get-started/installation.md:16-21]()
- [README.md:62-63]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/cargo-build-macos-binary/action.yml](.github/actions/cargo-build-macos-binary/action.yml)
- [.github/actions/cross-build-binary/action.yml](.github/actions/cross-build-binary/action.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [config/tutorials/stackoverflow/index-config.yaml](config/tutorials/stackoverflow/index-config.yaml)
- [docs/assets/images/grafana-ui-quickwit-datasource-plugin-success.png](docs/assets/images/grafana-ui-quickwit-datasource-plugin-success.png)
- [docs/assets/images/screenshot-grafana-tutorial-dashboard.png](docs/assets/images/screenshot-grafana-tutorial-dashboard.png)
- [docs/assets/images/screenshot-quickwit-ui-docker-compose-logs.png](docs/assets/images/screenshot-quickwit-ui-docker-compose-logs.png)
- [docs/get-started/installation.md](docs/get-started/installation.md)
- [docs/get-started/quickstart.md](docs/get-started/quickstart.md)
- [docs/get-started/tutorials/trace-analytics-with-grafana.md](docs/get-started/tutorials/trace-analytics-with-grafana.md)
- [docs/get-started/tutorials/tutorial-hdfs-logs-distributed-search-aws-s3.md](docs/get-started/tutorials/tutorial-hdfs-logs-distributed-search-aws-s3.md)
- [docs/get-started/tutorials/tutorial-hdfs-logs.md](docs/get-started/tutorials/tutorial-hdfs-logs.md)
- [docs/get-started/tutorials/tutorial-jaeger.md](docs/get-started/tutorials/tutorial-jaeger.md)
- [docs/log-management/_category_.yaml](docs/log-management/_category_.yaml)
- [docs/log-management/send-logs/send-docker-logs.md](docs/log-management/send-logs/send-docker-logs.md)
- [docs/overview/index.md](docs/overview/index.md)
- [docs/overview/introduction.md](docs/overview/introduction.md)
- [docs/reference/_category_.yaml](docs/reference/_category_.yaml)
- [docs/reference/metrics.md](docs/reference/metrics.md)
- [docs/telemetry.md](docs/telemetry.md)
- [quickwit/Cross.toml](quickwit/Cross.toml)
- [quickwit/quickwit-common/src/io.rs](quickwit/quickwit-common/src/io.rs)

</details>



Quickwit is a cloud-native search and analytics engine designed for observability workloads (logs, traces, and metrics). It distinguishes itself through five core architectural features:

1.  **Distributed Search Architecture**: Root-leaf search pattern with aggregation merging.
2.  **Durable Ingestion (IngestV2)**: Replicated write-ahead log with exactly-once semantics.
3.  **Cost-Effective Object Storage**: Direct search on S3/Azure/GCS with multi-layer caching.
4.  **Cloud-Native Design**: Stateless services with independent scaling.
5.  **Unified Analytics Engine**: High-performance metrics and logs processing powered by Apache DataFusion and Parquet.

These features enable a **10x cost reduction** compared to traditional search engines while maintaining sub-second query latency on cloud storage.

---

## Distributed Search Architecture

Quickwit implements a distributed search pattern where a root node orchestrates queries across multiple leaf nodes that search immutable data "splits" in parallel.

### Root-Leaf Search Pattern

The coordination logic is primarily implemented in the search service, where the root node identifies relevant splits and dispatches work.

**Diagram: Distributed Search Flow with Code Entities**

```mermaid
graph TB
    subgraph "Client Space"
        SearchRequest["SearchRequest"]
    end
    
    subgraph "Root Searcher [quickwit-search/src/root.rs]"
        root_search["root_search()"]
        list_relevant_splits["list_relevant_splits()"]
        jobs_to_leaf_request["jobs_to_leaf_request()"]
        merge_collector["make_merge_collector()<br/>collector.rs"]
    end
    
    subgraph "Metastore [quickwit-metastore]"
        MetastoreClient["MetastoreServiceClient"]
        list_splits["list_splits()"]
        SplitMetadata["SplitMetadata[]"]
    end
    
    subgraph "Leaf Searcher [quickwit-search/src/leaf.rs]"
        leaf_search["leaf_search()"]
        open_index["open_index_with_caches()"]
        warmup["warmup()"]
    end
    
    subgraph "Storage [quickwit-storage]"
        BundleStorage["BundleStorage<br/>(Tantivy)"]
        SplitCache["SplitCache"]
        CloudStorage["S3/Azure/GCS"]
    end
    
    SearchRequest --> root_search
    root_search --> list_relevant_splits
    list_relevant_splits --> MetastoreClient
    MetastoreClient --> list_splits
    list_splits --> SplitMetadata
    
    root_search --> jobs_to_leaf_request
    jobs_to_leaf_request --> leaf_search
    
    leaf_search --> open_index
    open_index --> warmup
    open_index --> BundleStorage
    BundleStorage --> SplitCache
    SplitCache --> CloudStorage
    
    leaf_search --> merge_collector
    merge_collector --> root_search
```

**Key Components**:
- **`root_search()`**: Coordinates split discovery and result merging.
- **`list_relevant_splits()`**: Queries the metastore to identify splits matching time ranges and tags.
- **`leaf_search()`**: Executes search on a single split using Tantivy's query engine or the DataFusion-based metrics engine.
- **`SearchJobPlacer`**: Uses rendezvous hashing to assign splits to searcher nodes, ensuring cache locality.

**Sources**: [README.md:73-80](), [docs/get-started/quickstart.md:181-203]()

---

## Durable Ingestion with IngestV2

IngestV2 provides exactly-once ingestion semantics through a replicated write-ahead log (WAL). The `Ingester` service manages durable buffering before documents are indexed.

### Replication Architecture

**Diagram: IngestV2 Data Flow**

```mermaid
graph TB
    subgraph "Ingest Gateway [quickwit-serve]"
        REST["REST/gRPC Ingest"]
        Router["IngestRouter<br/>router.rs"]
    end
    
    subgraph "Primary Ingester [quickwit-ingest]"
        persist_inner["persist_inner()<br/>ingester.rs"]
        WAL["MultiRecordLogAsync<br/>(mrecordlog)"]
    end
    
    subgraph "Replica Ingester"
        replicate["replicate()<br/>replication.rs"]
        ReplicaWAL["Replica WAL"]
    end
    
    subgraph "Indexer [quickwit-indexing]"
        FetchStream["FetchStreamTask<br/>fetch.rs"]
        IndexerActor["IndexerActor"]
    end
    
    REST --> Router
    Router --> persist_inner
    persist_inner --> WAL
    persist_inner --> replicate
    replicate --> ReplicaWAL
    WAL --> FetchStream
    FetchStream --> IndexerActor
```

**Key Mechanisms**:
- **`IngestRouter`**: Routes requests to primary ingesters based on shard assignment.
- **`MultiRecordLogAsync`**: An append-only WAL implementation used for durability.
- **Exactly-Once**: Achieved via sequence numbers and replication acknowledgments before responding to the client.

**Sources**: [README.md:67-72](), [docs/reference/metrics.md:43-50]()

---

## Cost-Effective Object Storage

Quickwit is built to search directly on cloud storage (S3, GCS, Azure Blob Storage). It achieves sub-second performance through:

1.  **Immutable Splits**: Data is written once in large, optimized files called "splits".
2.  **Multi-layer Caching**:
    *   **Split Footer Cache**: Caches split metadata.
    *   **Fast Fields Cache**: Caches columnar data for aggregations.
    *   **Leaf Search Cache**: Caches full query results.
3.  **Split Pruning**: Uses `timestamp_field` and `tag_fields` in the index configuration to skip irrelevant data during queries.

**Sources**: [README.md:59-60](), [docs/get-started/tutorials/tutorial-hdfs-logs.md:80-84](), [docs/get-started/tutorials/tutorial-hdfs-logs-distributed-search-aws-s3.md:26-30]()

---

## Unified Metrics/Logs/Traces Analytics

Quickwit 0.8+ introduces a new engine for metrics and high-performance analytics, utilizing Apache Parquet and DataFusion.

| Feature | Log/Trace Engine (Tantivy) | Metrics/Analytics Engine (Parquet) |
| :--- | :--- | :--- |
| **Format** | Tantivy Segment Files | Apache Parquet |
| **Query Engine** | Tantivy | Apache DataFusion |
| **Data Model** | Document-oriented | Point-per-row / Columnar |
| **Compaction** | Log-structured Merge | Time-windowed Sorted Compaction |

**Implementation Details**:
- **`quickwit-datafusion`**: A framework for distributed SQL queries over Parquet splits.
- **Zonemap Pruning**: Leverages Parquet statistics to skip data blocks within a split.
- **OTLP Native**: Native support for OpenTelemetry logs, traces, and metrics.

**Sources**: [README.md:17-19](), [README.md:30-36](), [docs/get-started/tutorials/tutorial-jaeger.md:10-41]()

---

## Operational Features

### High Availability (HA)
- **Search HA**: Stateless searcher nodes can be scaled horizontally.
- **Indexing HA**: Supported via Kafka source checkpoints or IngestV2 replication.
- **Metastore HA**: Supported through PostgreSQL backends.

### Security and Governance
- **Retention Policies**: Automatic deletion of old splits based on age.
- **Delete Tasks**: Query-based deletions for GDPR compliance.
- **Role-Based Access**: Integrated through the API gateway.

### Ecosystem Integration
- **Elasticsearch API Compatibility**: Supports a large subset of the ES Query DSL and Bulk API.
- **Grafana**: Official datasource plugin for visualizing logs, traces, and metrics.
- **Jaeger**: Native storage backend for Jaeger tracing.

**Sources**: [README.md:53-64](), [README.md:98-111](), [docs/get-started/tutorials/trace-analytics-with-grafana.md:13-41]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/cargo-build-macos-binary/action.yml](.github/actions/cargo-build-macos-binary/action.yml)
- [.github/actions/cross-build-binary/action.yml](.github/actions/cross-build-binary/action.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-3rdparty.csv](LICENSE-3rdparty.csv)
- [README.md](README.md)
- [config/quickwit.yaml](config/quickwit.yaml)
- [docs/configuration/node-config.md](docs/configuration/node-config.md)
- [docs/operating/data-directory.md](docs/operating/data-directory.md)
- [docs/overview/architecture.md](docs/overview/architecture.md)
- [docs/overview/concepts/deletes.md](docs/overview/concepts/deletes.md)
- [docs/overview/concepts/indexing.md](docs/overview/concepts/indexing.md)
- [docs/overview/concepts/querying.md](docs/overview/concepts/querying.md)
- [quickwit/Cargo.lock](quickwit/Cargo.lock)
- [quickwit/Cargo.toml](quickwit/Cargo.toml)
- [quickwit/Cross.toml](quickwit/Cross.toml)
- [quickwit/quickwit-cli/Cargo.toml](quickwit/quickwit-cli/Cargo.toml)
- [quickwit/quickwit-cli/src/logger.rs](quickwit/quickwit-cli/src/logger.rs)
- [quickwit/quickwit-config/src/storage_config.rs](quickwit/quickwit-config/src/storage_config.rs)
- [quickwit/quickwit-config/src/templating.rs](quickwit/quickwit-config/src/templating.rs)
- [quickwit/quickwit-serve/Cargo.toml](quickwit/quickwit-serve/Cargo.toml)
- [quickwit/quickwit-serve/src/grpc.rs](quickwit/quickwit-serve/src/grpc.rs)
- [quickwit/quickwit-serve/src/lib.rs](quickwit/quickwit-serve/src/lib.rs)
- [quickwit/quickwit-serve/src/openapi.rs](quickwit/quickwit-serve/src/openapi.rs)
- [quickwit/quickwit-serve/src/rest.rs](quickwit/quickwit-serve/src/rest.rs)

</details>



## Purpose and Scope

This document describes the high-level architecture of Quickwit, including its service decomposition, data flow patterns, and inter-service communication mechanisms. It provides an overview of how the major components work together to deliver distributed search and analytics capabilities.

Quickwit is designed as a cloud-native search engine where compute and storage are decoupled. It leverages object storage (S3, GCS, Azure) as the primary storage layer for its dual-model data: Tantivy-based inverted indexes for search and Parquet-based columnar data for analytics.

## Service Decomposition

Quickwit follows a **microservices architecture** where each service has specialized responsibilities and can be deployed independently or together on a single node. Services are enabled/disabled via the `enabled_services` configuration parameter [docs/configuration/node-config.md:25-25]().

### Service Architecture

```mermaid
graph TB
    subgraph "External Clients"
        CLI["quickwit-cli"]
        WebUI["React UI (embedded)"]
        HTTPClients["HTTP/REST Clients"]
    end
    
    subgraph "quickwit-serve (API Gateway)"
        RestHandlers["rest.rs<br/>warp filters"]
        GrpcHandlers["grpc.rs<br/>tonic services"]
    end
    
    subgraph "Core Services"
        Searcher["SearchService<br/>(quickwit-search)"]
        Indexer["IndexingService<br/>(quickwit-indexing)"]
        ControlPlane["ControlPlane<br/>(quickwit-control-plane)"]
        Metastore["MetastoreService<br/>(quickwit-metastore)"]
        Janitor["JanitorService<br/>(quickwit-janitor)"]
    end
    
    subgraph "Ingestion Layer (IngestV2)"
        IngestRouter["IngestRouter<br/>(quickwit-ingest)"]
        Ingester["Ingester<br/>(mrecordlog WAL)"]
        IngesterPool["IngesterPool"]
    end
    
    subgraph "Storage & Coordination"
        Storage["StorageResolver<br/>S3/GCS/Azure"]
        Cluster["quickwit-cluster<br/>Chitchat gossip"]
    end
    
    CLI --> RestHandlers
    WebUI --> RestHandlers
    HTTPClients --> RestHandlers
    
    RestHandlers --> Searcher
    RestHandlers --> Metastore
    RestHandlers --> IngestRouter
    GrpcHandlers --> Searcher
    GrpcHandlers --> Indexer
    GrpcHandlers --> ControlPlane
    
    IngestRouter --> IngesterPool
    IngesterPool --> Ingester
    
    Indexer --> Ingester
    Indexer --> Storage
    Indexer --> Metastore
    
    Searcher --> Storage
    Searcher --> Metastore
    
    ControlPlane --> Indexer
    ControlPlane --> Metastore
    ControlPlane --> IngesterPool
    
    Janitor --> Storage
    Janitor --> Metastore
    
    Searcher -.-> Cluster
    Indexer -.-> Cluster
    ControlPlane -.-> Cluster
    Metastore -.-> Cluster
    Ingester -.-> Cluster
```

**Sources:** [quickwit/quickwit-serve/src/lib.rs:77-116](), [quickwit/Cargo.toml:3-42]()

### Service Responsibilities

| Service | Crate | Primary Responsibilities |
|---------|-------|-------------------------|
| **quickwit-serve** | `quickwit-serve` | API gateway, REST/gRPC routing, middleware (compression, CORS) [quickwit/quickwit-serve/src/rest.rs:29-38]() |
| **Searcher** | `quickwit-search` | Distributed query execution, root-leaf pattern, result merging [quickwit/quickwit-serve/src/lib.rs:112-115]() |
| **Indexer** | `quickwit-indexing` | Document processing, Tantivy/Parquet indexing, split creation and upload [quickwit/quickwit-serve/src/lib.rs:82-84]() |
| **Control Plane** | `quickwit-control-plane` | Indexing task assignment, shard management, auto-scaling [quickwit/quickwit-serve/src/lib.rs:79-80]() |
| **Metastore** | `quickwit-metastore` | Metadata storage (indexes, sources, splits, shards) [quickwit/quickwit-serve/src/lib.rs:94-96]() |
| **Ingest Router** | `quickwit-ingest` | Request routing, shard selection [quickwit/quickwit-serve/src/lib.rs:85-87]() |
| **Ingester** | `quickwit-ingest` | Write-ahead log (WAL) using `mrecordlog`, shard replication [quickwit/quickwit-serve/src/lib.rs:85-91]() |
| **Janitor** | `quickwit-janitor` | Garbage collection, index maintenance [quickwit/quickwit-serve/src/lib.rs:93-93]() |
| **Cluster** | `quickwit-cluster` | Node discovery, gossip-based state synchronization via `Chitchat` [quickwit/quickwit-serve/src/lib.rs:63-65]() |

**Sources:** [quickwit/quickwit-serve/src/lib.rs:77-116](), [quickwit/Cargo.toml:3-42]()

## Data Flow Architecture

### Ingestion to Search Pipeline

The following diagram shows how data flows through Quickwit from ingestion to search, highlighting the code entities involved.

```mermaid
graph LR
    subgraph "Data Sources"
        KafkaSource["Kafka/Kinesis/Pulsar"]
        RestAPI["POST /api/v1/*/ingest"]
    end
    
    subgraph "IngestV2 (quickwit-ingest)"
        Router["IngestRouter::ingest()"]
        Ingester1["Ingester<br/>mrecordlog WAL"]
    end
    
    subgraph "Indexing Pipeline (quickwit-indexing)"
        Source["SourceActor<br/>fetch from Ingesters"]
        IndexerActor["IndexerActor<br/>Tantivy/Parquet"]
        Uploader["UploaderActor<br/>upload to storage"]
        Publisher["PublisherActor<br/>publish to metastore"]
    end
    
    subgraph "Storage Layer"
        S3["Object Storage<br/>*.split files"]
        MetastoreDB["MetastoreServiceClient"]
    end
    
    subgraph "Search Pipeline (quickwit-search)"
        RootSearch["SearchService::search()"]
        LeafSearch["SearcherContext::leaf_search()"]
    end
    
    KafkaSource --> Router
    RestAPI --> Router
    
    Router -->|"route"| Ingester1
    
    Source -->|"fetch"| Ingester1
    Source --> IndexerActor
    IndexerActor -->|"split"| Uploader
    Uploader --> S3
    Uploader --> Publisher
    Publisher --> MetastoreDB
    
    RootSearch -->|"query metadata"| MetastoreDB
    RootSearch -->|"dispatch"| LeafSearch
    LeafSearch -->|"download"| S3
```

**Sources:** [quickwit/quickwit-serve/src/lib.rs:85-115](), [quickwit/quickwit-serve/src/rest.rs:48-57]()

### Key Data Flow Characteristics

1. **Durable Ingestion**: The `IngestRouter` routes documents to `Ingester` nodes, which persist data in a replicated write-ahead log (`mrecordlog`) before acknowledgment [quickwit/quickwit-serve/src/lib.rs:85-91]().
2. **Pull-Based Indexing**: `IndexingService` pulls records from `Ingester` nodes, providing natural backpressure. The pull model is implemented in `quickwit-indexing` [quickwit/quickwit-serve/src/lib.rs:82-84]().
3. **Actor Pipeline**: The indexing pipeline is composed of actors communicating via message passing (`quickwit-actors`).
4. **Dual Storage Model**: Quickwit produces immutable "splits". These splits can contain Tantivy inverted indexes for full-text search and Parquet files for columnar analytics [quickwit/Cargo.toml:179-179]().
5. **Distributed Search**: Search requests are planned by a root node that queries the metastore, then distributed to leaf nodes.

**Sources:** [quickwit/quickwit-serve/src/lib.rs:82-115](), [quickwit/Cargo.toml:167-167]()

## Inter-Service Communication

Quickwit services communicate through three primary mechanisms: REST APIs, gRPC, and the gossip protocol.

### Communication Patterns

```mermaid
graph TB
    subgraph "External Communication"
        ExtClient["External Clients"]
        RestAPI["REST API (warp)"]
    end
    
    subgraph "Internal Communication"
        GrpcLayer["gRPC (tonic)"]
        TowerStack["Tower Middleware<br/>Retry, Timeout, LoadShed"]
    end
    
    subgraph "Service Clients"
        SearchClient["SearchServiceClient"]
        MetastoreClient["MetastoreServiceClient"]
        IndexingClient["IndexingServiceClient"]
    end
    
    subgraph "Cluster Discovery"
        ClusterSvc["Cluster (Chitchat)"]
        ChangeStream["ClusterChangeStream"]
    end
    
    ExtClient --> RestAPI
    RestAPI --> SearchClient
    
    GrpcLayer --> TowerStack
    TowerStack --> SearchClient
    TowerStack --> MetastoreClient
    
    ClusterSvc --> ChangeStream
    ChangeStream --> SearchClient
```

**Sources:** [quickwit/quickwit-serve/src/rest.rs:29-38](), [quickwit/quickwit-serve/src/grpc.rs:45-52](), [quickwit/quickwit-serve/src/lib.rs:70-74]()

### Communication Mechanisms

#### REST API (External)
The REST API is implemented using `warp` filters and provides endpoints for search, ingestion, and management [quickwit/quickwit-serve/src/rest.rs:131-207](). It supports features like:
- **CORS**: Configurable origins [quickwit/quickwit-serve/src/rest.rs:32-32]().
- **Compression**: Automatic response compression based on size [quickwit/quickwit-serve/src/rest.rs:85-114]().
- **Elasticsearch Compatibility**: Endpoints like `_search` and `_bulk` [quickwit/quickwit-serve/src/rest.rs:44-44]().

#### gRPC (Internal)
Internal service-to-service communication uses gRPC (`tonic`) with a `Tower` middleware stack [quickwit/quickwit-serve/src/lib.rs:70-74](). Layers include:
- `GrpcMetricsLayer`: Request/response metrics [quickwit/quickwit-serve/src/lib.rs:160-178]().
- `TimeoutLayer`: Request timeout enforcement [quickwit/quickwit-serve/src/lib.rs:73-73]().
- `LoadShedLayer`: Overload protection [quickwit/quickwit-serve/src/lib.rs:72-72]().

#### Cluster Gossip (State Synchronization)
The `Cluster` service uses the `Chitchat` gossip protocol for peer discovery and state synchronization [quickwit/quickwit-serve/src/lib.rs:63-65]().
- **Node Discovery**: Nodes broadcast presence to `peer_seeds` [docs/configuration/node-config.md:30-30]().
- **Change Streams**: Services consume `ClusterChangeStream` to update internal pools [quickwit/quickwit-serve/src/lib.rs:64-64]().

**Sources:** [quickwit/quickwit-serve/src/lib.rs:63-74](), [quickwit/quickwit-serve/src/rest.rs:131-207]()

## Control Plane and Storage

### Control Plane Orchestration
The `ControlPlane` service acts as the cluster orchestrator:
- **Indexing Scheduler**: Assigns indexing tasks to available indexers [quickwit/quickwit-serve/src/lib.rs:80-80]().
- **Ingest Controller**: Manages shard lifecycle and distribution across ingesters [quickwit/quickwit-serve/src/lib.rs:79-79]().
- **Metastore Resolution**: Coordinates with the `Metastore` to maintain the source of truth for index metadata [quickwit/quickwit-serve/src/lib.rs:94-96]().

### Dual Storage Model
Quickwit utilizes two distinct storage formats within its "splits":
1. **Tantivy**: Optimized for full-text search and complex boolean queries.
2. **Parquet**: Used by the new metrics and analytics engine for high-performance columnar scans and aggregations [quickwit/Cargo.toml:179-179]().

The `StorageResolver` abstracts the underlying object storage provider (S3, GCS, Azure, or local file system) [quickwit/quickwit-serve/src/lib.rs:116-116]().

**Sources:** [quickwit/quickwit-serve/src/lib.rs:79-116](), [quickwit/Cargo.toml:179-179]()

---

# Page: Core Services

# Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-3rdparty.csv](LICENSE-3rdparty.csv)
- [quickwit/Cargo.lock](quickwit/Cargo.lock)
- [quickwit/Cargo.toml](quickwit/Cargo.toml)
- [quickwit/quickwit-cli/Cargo.toml](quickwit/quickwit-cli/Cargo.toml)
- [quickwit/quickwit-cli/src/logger.rs](quickwit/quickwit-cli/src/logger.rs)
- [quickwit/quickwit-cluster/Cargo.toml](quickwit/quickwit-cluster/Cargo.toml)
- [quickwit/quickwit-cluster/src/change.rs](quickwit/quickwit-cluster/src/change.rs)
- [quickwit/quickwit-cluster/src/cluster.rs](quickwit/quickwit-cluster/src/cluster.rs)
- [quickwit/quickwit-cluster/src/lib.rs](quickwit/quickwit-cluster/src/lib.rs)
- [quickwit/quickwit-cluster/src/member.rs](quickwit/quickwit-cluster/src/member.rs)
- [quickwit/quickwit-cluster/src/node.rs](quickwit/quickwit-cluster/src/node.rs)
- [quickwit/quickwit-config/src/node_config/mod.rs](quickwit/quickwit-config/src/node_config/mod.rs)
- [quickwit/quickwit-config/src/node_config/serialize.rs](quickwit/quickwit-config/src/node_config/serialize.rs)
- [quickwit/quickwit-serve/Cargo.toml](quickwit/quickwit-serve/Cargo.toml)
- [quickwit/quickwit-serve/src/grpc.rs](quickwit/quickwit-serve/src/grpc.rs)
- [quickwit/quickwit-serve/src/lib.rs](quickwit/quickwit-serve/src/lib.rs)
- [quickwit/quickwit-serve/src/openapi.rs](quickwit/quickwit-serve/src/openapi.rs)
- [quickwit/quickwit-serve/src/rest.rs](quickwit/quickwit-serve/src/rest.rs)

</details>



Quickwit implements a microservices architecture where each service type can be independently deployed and scaled. A single Quickwit node can run any combination of services, enabling flexible deployment topologies from all-in-one nodes to fully disaggregated clusters.

This page explains how services are structured, initialized, and coordinated. Each service type has its own dedicated page:

| Service | Page | Primary Responsibilities |
|---------|------|-------------------------|
| Search Service | [Search Service](#2.1) | Query execution, root-leaf search pattern, distributed aggregation |
| Indexing Service | [Indexing Service](#2.2) | Actor-based indexing pipeline, split lifecycle, document processing |
| Ingest Service | [Ingest Service](#2.3) | IngestRouter, Ingester nodes, WAL replication, shard management |
| Control Plane | [Control Plane](#2.4) | Indexing scheduler, ingest controller, cluster orchestration |
| Metastore Service | [Metastore Service](#2.5) | Index/split/shard metadata, PostgreSQL and file-based backends |
| Storage System | [Storage System](#2.6) | Object storage abstraction (S3/GCS/Azure), split caching |
| Cluster Management | [Cluster Management](#2.7) | Chitchat gossip protocol, node discovery, membership |
| Document Processing | [Document Processing](#2.8) | DocMapper, field validation, VRL transformations |
| API Gateway | [API Gateway](#2.9) | quickwit-serve REST/gRPC entry point, request routing |
| Metrics and Analytics Engine | [Metrics and Analytics Engine](#2.10) | Parquet-based storage, DataFusion SQL queries, time-windowed compaction |

## Multi-Service Node Architecture

A Quickwit node runs a subset of services controlled by the `enabled_services` field in `NodeConfig` [quickwit-config/src/node_config/serialize.rs:179](). The `QuickwitService` enum defines available services: `Searcher`, `Metastore`, `Indexer`, `ControlPlane`, and `Janitor`.

**Node Service Selection and Initialization**

```mermaid
graph TB
    subgraph "Configuration (quickwit-config)"
        NodeConfig["NodeConfigBuilder::build_and_validate()"]
        EnabledServices["enabled_services:<br/>List(Vec&lt;String&gt;)"]
    end
    
    subgraph "Service Initialization (quickwit-serve)"
        ServeQuickwit["serve_quickwit()<br/>quickwit-serve/src/lib.rs"]
        CheckEnabled["is_service_enabled()<br/>QuickwitService check"]
    end
    
    subgraph "Actor Runtime"
        Universe["Universe::new()<br/>quickwit-actors"]
    end
    
    subgraph "Service Instances"
        CPMailbox["control_plane_server_opt:<br/>Option&lt;Mailbox&lt;ControlPlane&gt;&gt;"]
        ISMailbox["indexing_service_opt:<br/>Option&lt;Mailbox&lt;IndexingService&gt;&gt;"]
        JSMailbox["janitor_service_opt:<br/>Option&lt;Mailbox&lt;JanitorService&gt;&gt;"]
        Ingester["ingester_opt:<br/>Option&lt;Ingester&gt;"]
    end
    
    subgraph "Shared State"
        QuickwitServices["QuickwitServices struct<br/>quickwit-serve/src/lib.rs"]
    end
    
    NodeConfig --> EnabledServices
    EnabledServices --> ServeQuickwit
    ServeQuickwit --> CheckEnabled
    ServeQuickwit --> Universe
    
    CheckEnabled -->|"QuickwitService::ControlPlane"| CPMailbox
    CheckEnabled -->|"QuickwitService::Indexer"| ISMailbox
    CheckEnabled -->|"QuickwitService::Janitor"| JSMailbox
    CheckEnabled -->|"QuickwitService::Indexer"| Ingester
    
    CPMailbox --> QuickwitServices
    ISMailbox --> QuickwitServices
    JSMailbox --> QuickwitServices
    Ingester --> QuickwitServices
```

The `serve_quickwit` function conditionally spawns services based on `node_config.is_service_enabled()` checks. All service instances are aggregated into the `QuickwitServices` struct.

**Sources:** [quickwit-serve/src/lib.rs:77-115](), [quickwit-config/src/node_config/serialize.rs:171-180](), [quickwit-config/src/node_config/mod.rs:142-166]()

## Core Services Structure

The `QuickwitServices` struct holds all active service instances and clients. Services can be local (running in the same process) or remote (accessed via gRPC).

| Field | Type | Local/Remote | Description |
|-------|------|--------------|-------------|
| `node_config` | `Arc<NodeConfig>` | Local | Node-level configuration |
| `cluster` | `Cluster` | Local | Chitchat cluster membership |
| `metastore_server_opt` | `Option<MetastoreServiceClient>` | Local | Metastore service if enabled |
| `metastore_client` | `MetastoreServiceClient` | Both | Metastore client (local or remote) |
| `control_plane_server_opt` | `Option<Mailbox<ControlPlane>>` | Local | Control plane actor if enabled |
| `control_plane_client` | `ControlPlaneServiceClient` | Both | Control plane client (local or remote) |
| `indexing_service_opt` | `Option<Mailbox<IndexingService>>` | Local | Indexing service actor if enabled |
| `ingest_service` | `IngestServiceClient` | Both | Ingest v1 client |
| `ingest_router_service` | `IngestRouterServiceClient` | Both | Router client (local or remote) |
| `ingester_opt` | `Option<Ingester>` | Local | Ingester instance if enabled |
| `janitor_service_opt` | `Option<Mailbox<JanitorService>>` | Local | Janitor actor if enabled |
| `search_service` | `Arc<dyn SearchService>` | Local | Search service implementation |

The distinction between `server_opt` (local instance) and `client` (access interface) allows services to call themselves locally without network overhead while still providing a uniform client interface for remote access.

**Sources:** [quickwit-serve/src/lib.rs:79-115](), [quickwit-serve/src/grpc.rs:79-160]()

## Service Initialization Flow

Services are initialized in a specific order to ensure dependencies are available. The initialization sequence establishes the cluster before launching the actor runtime.

**Service Startup Sequence**

```mermaid
graph TD
    Start["serve_quickwit() Entry"]
    
    Start --> Cluster["start_cluster_service()<br/>Initialize Chitchat"]
    Cluster --> Universe["Universe::new()<br/>Actor Runtime"]
    Universe --> Metastore["Initialize Metastore<br/>(if enabled)"]
    
    Metastore --> ControlPlane["start_control_plane_if_needed()<br/>Spawn ControlPlane Actor"]
    ControlPlane --> Indexing["start_indexing_service()<br/>(if indexer enabled)"]
    
    Indexing --> IngestV2["setup_ingest_v2()<br/>Router + Ingester"]
    IngestV2 --> Searcher["setup_searcher_context()<br/>(if searcher enabled)"]
    Searcher --> Janitor["start_janitor_service()<br/>(if janitor enabled)"]
    
    Janitor --> GRPC["start_grpc_server()<br/>Mount gRPC Services"]
    GRPC --> REST["start_rest_server()<br/>Mount REST Routes"]
    
    REST --> Ready["Node Ready"]
```

The process includes establishing membership via the Chitchat gossip protocol [quickwit-cluster/src/cluster.rs:111-172](), followed by mounting gRPC services [quickwit-serve/src/grpc.rs:45-160]() and REST handlers [quickwit-serve/src/rest.rs:131-205]().

**Sources:** [quickwit-serve/src/lib.rs:63-93](), [quickwit-serve/src/grpc.rs:45-160](), [quickwit-serve/src/rest.rs:131-205](), [quickwit-cluster/src/cluster.rs:111-172]()

## Service Communication Patterns

Quickwit services communicate through multiple mechanisms depending on whether they are local or remote.

### Actor-Based Communication

Local services use the actor model from `quickwit-actors`. Each actor has a typed `Mailbox<T>` for receiving messages. For example, the `IndexingService` is spawned as an actor and communicated with via a mailbox [quickwit-serve/src/grpc.rs:97-99]().

**Sources:** [quickwit-serve/src/lib.rs:62](), [quickwit-serve/src/grpc.rs:97-99]()

### gRPC-Based Communication

Remote service calls use gRPC with Tower middleware stacks for observability and reliability. Tower layers provide metrics, retries, and timeouts [quickwit-serve/src/lib.rs:160-180]().

**Tower Layer Constants:**
- `CP_GRPC_CLIENT_METRICS_LAYER`: Control plane client metrics [quickwit-serve/src/lib.rs:160]()
- `INDEXING_GRPC_SERVER_METRICS_LAYER`: Indexing server metrics [quickwit-serve/src/lib.rs:167]()
- `INGEST_GRPC_CLIENT_METRICS_LAYER`: Ingest client metrics [quickwit-serve/src/lib.rs:170]()
- `METASTORE_GRPC_CLIENT_METRICS_LAYER`: Metastore client metrics [quickwit-serve/src/lib.rs:175]()

**Sources:** [quickwit-serve/src/lib.rs:160-180](), [quickwit-serve/src/grpc.rs:97-100]()

### Event-Driven Coordination

Quickwit uses an `EventBroker` for cross-service notifications. Services subscribe to events like cluster changes or shard updates to react to system state transitions.

**Sources:** [quickwit-serve/src/lib.rs:66](), [quickwit-cluster/src/cluster.rs:39-47]()

## Service Pools and Discovery

Quickwit maintains pools of available nodes for each service type. These pools are dynamically updated based on cluster membership changes via Chitchat.

**Service Pool Management**

```mermaid
graph TB
    subgraph "Cluster Events"
        Cluster["Cluster::join()"]
        Chitchat["chitchat_handle.chitchat()"]
        LiveNodes["live_nodes_watch_stream()"]
    end
    
    subgraph "Pool Management"
        ReadyMembers["spawn_ready_members_task()"]
        IndexerPool["IndexerPool"]
        IngesterPool["IngesterPool"]
        SearcherPool["SearcherPool"]
    end
    
    Cluster --> Chitchat
    Chitchat --> LiveNodes
    LiveNodes --> ReadyMembers
    ReadyMembers --> IndexerPool
    ReadyMembers --> IngesterPool
    ReadyMembers --> SearcherPool
```

The cluster service tracks live nodes and their readiness [quickwit-cluster/src/cluster.rs:171-180](). These streams feed into pools that services like the `ControlPlane` or `IngestRouter` use to dispatch work.

**Sources:** [quickwit-cluster/src/cluster.rs:171-180](), [quickwit-serve/src/lib.rs:80-86]()

## Configuration and Runtime

Services are configured through the `NodeConfig` structure [quickwit-config/src/node_config/mod.rs:142-166]().

| Configuration Section | Purpose |
|----------------------|---------|
| `rest` | REST API settings (address, CORS, TLS) [quickwit-config/src/node_config/mod.rs:48-55]() |
| `grpc` | gRPC server settings (message size, TLS, keep-alive) [quickwit-config/src/node_config/mod.rs:59-68]() |
| `indexer` | Indexing behavior (concurrency, CPU capacity) [quickwit-config/src/node_config/mod.rs:142-166]() |

Quickwit allows hot-reloading of some configurations, such as logging filters, via `EnvFilterReloadFn` [quickwit-serve/src/lib.rs:146-150]().

**Sources:** [quickwit-config/src/node_config/mod.rs:48-166](), [quickwit-serve/src/lib.rs:146-150]()

## Service Lifecycle and Shutdown

Service shutdown follows a graceful sequence. The `quickwit-serve` layer handles the coordination of stopping servers and actors when a shutdown signal is received.

**Sources:** [quickwit-serve/src/lib.rs:118-121](), [quickwit-serve/src/rest.rs:131-136]()

---

# Page: Search Service

# Search Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quickwit/quickwit-common/src/rendezvous_hasher.rs](quickwit/quickwit-common/src/rendezvous_hasher.rs)
- [quickwit/quickwit-common/src/socket_addr_legacy_hash.rs](quickwit/quickwit-common/src/socket_addr_legacy_hash.rs)
- [quickwit/quickwit-proto/protos/quickwit/search.proto](quickwit/quickwit-proto/protos/quickwit/search.proto)
- [quickwit/quickwit-proto/src/codegen/quickwit/quickwit.search.rs](quickwit/quickwit-proto/src/codegen/quickwit/quickwit.search.rs)
- [quickwit/quickwit-search/src/cluster_client.rs](quickwit/quickwit-search/src/cluster_client.rs)
- [quickwit/quickwit-search/src/collector.rs](quickwit/quickwit-search/src/collector.rs)
- [quickwit/quickwit-search/src/fetch_docs.rs](quickwit/quickwit-search/src/fetch_docs.rs)
- [quickwit/quickwit-search/src/leaf.rs](quickwit/quickwit-search/src/leaf.rs)
- [quickwit/quickwit-search/src/leaf_cache.rs](quickwit/quickwit-search/src/leaf_cache.rs)
- [quickwit/quickwit-search/src/lib.rs](quickwit/quickwit-search/src/lib.rs)
- [quickwit/quickwit-search/src/list_fields.rs](quickwit/quickwit-search/src/list_fields.rs)
- [quickwit/quickwit-search/src/list_terms.rs](quickwit/quickwit-search/src/list_terms.rs)
- [quickwit/quickwit-search/src/root.rs](quickwit/quickwit-search/src/root.rs)
- [quickwit/quickwit-search/src/search_job_placer.rs](quickwit/quickwit-search/src/search_job_placer.rs)
- [quickwit/quickwit-search/src/service.rs](quickwit/quickwit-search/src/service.rs)
- [quickwit/quickwit-search/src/tests.rs](quickwit/quickwit-search/src/tests.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/model/bulk_body.rs](quickwit/quickwit-serve/src/elasticsearch_api/model/bulk_body.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/model/bulk_query_params.rs](quickwit/quickwit-serve/src/elasticsearch_api/model/bulk_query_params.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/model/field_capability.rs](quickwit/quickwit-serve/src/elasticsearch_api/model/field_capability.rs)
- [quickwit/quickwit-serve/src/search_api/rest_handler.rs](quickwit/quickwit-serve/src/search_api/rest_handler.rs)
- [quickwit/rest-api-tests/scenarii/es_field_capabilities/0001-field-capabilities.yaml](quickwit/rest-api-tests/scenarii/es_field_capabilities/0001-field-capabilities.yaml)
- [quickwit/rest-api-tests/scenarii/es_field_capabilities/_setup.quickwit.yaml](quickwit/rest-api-tests/scenarii/es_field_capabilities/_setup.quickwit.yaml)

</details>



## Purpose and Scope

The Search Service implements Quickwit's distributed search architecture, enabling query execution across multiple nodes and splits. It orchestrates the complete search pipeline from query parsing through split assignment, distributed execution, and result merging.

This page covers the search execution path. For search API endpoints and request formats, see [REST API](#3.1). For indexing and data ingestion, see [Indexing Service](#2.2) and [Ingest Service](#2.3).

## Architecture Overview

The Search Service implements a **root-leaf pattern** where:
- **Root nodes** receive search requests, validate queries, identify relevant splits, dispatch work to leaf nodes, and merge results.
- **Leaf nodes** execute searches locally on assigned splits, returning partial hits without document content.
- **Document fetching** occurs in a separate phase to minimize data transfer.

### Search Execution Flow
Title: Search Service Distributed Flow
```mermaid
graph TB
    subgraph "Search Request Flow"
        Client["Client Request"]
        RestAPI["rest_handler.rs<br/>search_post_handler"]
        SearchService["SearchService Trait<br/>service.rs"]
        RootSearch["root_search()<br/>root.rs"]
    end
    
    subgraph "Query Planning"
        ValidateRequest["validate_request_and_build_metadata()<br/>root.rs"]
        ListSplits["list_relevant_splits()<br/>lib.rs"]
        CreateJobs["SearchJob Struct<br/>root.rs"]
    end
    
    subgraph "Job Placement"
        JobPlacer["SearchJobPlacer<br/>search_job_placer.rs"]
        ClusterClient["ClusterClient<br/>cluster_client.rs"]
    end
    
    subgraph "Distributed Execution"
        LeafSearch1["Leaf Node 1<br/>leaf_search()"]
        LeafSearch2["Leaf Node 2<br/>leaf_search()"]
        LeafSearchN["Leaf Node N<br/>leaf_search()"]
    end
    
    subgraph "Result Processing"
        MergeCollector["make_merge_collector()<br/>collector.rs"]
        FetchDocs["fetch_docs_phase()<br/>root.rs"]
        BuildResponse["SearchResponse<br/>root.rs"]
    end
    
    Client --> RestAPI
    RestAPI --> SearchService
    SearchService --> RootSearch
    
    RootSearch --> ValidateRequest
    RootSearch --> ListSplits
    ListSplits --> CreateJobs
    CreateJobs --> JobPlacer
    
    JobPlacer --> ClusterClient
    ClusterClient --> LeafSearch1
    ClusterClient --> LeafSearch2
    ClusterClient --> LeafSearchN
    
    LeafSearch1 --> MergeCollector
    LeafSearch2 --> MergeCollector
    LeafSearchN --> MergeCollector
    
    MergeCollector --> FetchDocs
    FetchDocs --> BuildResponse
    BuildResponse --> Client
```

**Sources:** [quickwit/quickwit-search/src/root.rs:967-1041](), [quickwit/quickwit-search/src/service.rs:66-136](), [quickwit/quickwit-search/src/leaf.rs:437-608](), [quickwit/quickwit-serve/src/search_api/rest_handler.rs:272-294]()

## Core Components

### SearchService Trait

The `SearchService` trait defines the primary search operations. It is implemented by `SearchServiceImpl` and can be mocked for testing.

| Method | Purpose | Request Type | Response Type |
|--------|---------|--------------|---------------|
| `root_search` | Orchestrate distributed search | `SearchRequest` | `SearchResponse` |
| `leaf_search` | Execute local split search | `LeafSearchRequest` | `LeafSearchResponse` |
| `fetch_docs` | Retrieve document content | `FetchDocsRequest` | `FetchDocsResponse` |
| `scroll` | Paginate through results | `ScrollRequest` | `SearchResponse` |
| `search_plan` | Preview search execution plan | `SearchRequest` | `SearchPlanResponse` |

**Sources:** [quickwit/quickwit-search/src/service.rs:66-136]()

### SearchServiceImpl

`SearchServiceImpl` coordinates search execution using several internal clients and caches.

Title: SearchServiceImpl Code Entities
```mermaid
graph LR
    subgraph "SearchServiceImpl Struct"
        Impl["SearchServiceImpl<br/>service.rs"]
        
        Metastore["MetastoreServiceClient<br/>quickwit-proto"]
        StorageResolver["StorageResolver<br/>quickwit-storage"]
        ClusterClient["ClusterClient<br/>cluster_client.rs"]
        SearcherContext["SearcherContext<br/>service.rs"]
        LocalKV["MiniKV<br/>scroll_context.rs"]
    end
    
    Impl --> Metastore
    Impl --> StorageResolver
    Impl --> ClusterClient
    Impl --> SearcherContext
    Impl --> LocalKV
```

**Sources:** [quickwit/quickwit-search/src/service.rs:48-56](), [quickwit/quickwit-search/src/service.rs:138-154]()

## Root Search Orchestration

Root search (`root_search()`) orchestrates the complete search pipeline across multiple phases.

### Phase 1: Request Validation and Metadata Collection

The system validates the request against index metadata to ensure consistency across multiple indexes.

**Key validations:**
- Query AST must be consistent across all queried indexes [quickwit/quickwit-search/src/root.rs:190-210]().
- Timestamp fields must match across indexes [quickwit/quickwit-search/src/root.rs:226-239]().
- Sort fields must have consistent types; datetime fields must be datetime on all indexes [quickwit/quickwit-search/src/root.rs:286-316]().

**Sources:** [quickwit/quickwit-search/src/root.rs:182-283](), [quickwit/quickwit-search/src/lib.rs:219-239]()

### Phase 2: Split Selection and Job Creation

The root node queries the metastore for splits matching the query criteria.

**Filtering logic:**
- **Time Filter**: Uses `start_timestamp` and `end_timestamp` to prune splits [quickwit/quickwit-search/src/lib.rs:204-209]().
- **Tag Pruning**: Uses `extract_tags_from_query` to further filter splits based on tags [quickwit/quickwit-search/src/root.rs:28]().
- **State Filter**: Only `Published` splits are considered [quickwit/quickwit-search/src/lib.rs:202]().

Each split is converted into a `SearchJob` with an associated cost (number of documents) for load balancing [quickwit/quickwit-search/src/root.rs:111-129]().

**Sources:** [quickwit/quickwit-search/src/lib.rs:187-215](), [quickwit/quickwit-search/src/root.rs:111-129](), [quickwit/quickwit-search/src/root.rs:1224-1235]()

### Phase 3: Job Placement and Dispatch

The `SearchJobPlacer` assigns jobs to available searcher nodes. It uses a **Power of Two Choices (P2C)** algorithm combined with split affinity to minimize data movement and balance load [quickwit/quickwit-search/src/search_job_placer.rs]().

**Sources:** [quickwit/quickwit-search/src/root.rs:1074-1131](), [quickwit/quickwit-search/src/search_job_placer.rs]()

### Phase 4: Result Merging

Leaf responses are merged using a specialized collector.

Title: Merge Collector Implementation
```mermaid
graph TB
    LeafResponses["Vec&lt;LeafSearchResponse&gt;"]
    
    MakeCollector["make_merge_collector()<br/>collector.rs"]
    
    subgraph "Collector Logic"
        TopKCollector["TopK merge<br/>Sort by score/field"]
        AggCollector["Aggregation merge<br/>Tantivy intermediate results"]
        CountCollector["Count merge<br/>Sum num_hits"]
    end
    
    MergeFruits["merge_fruits()<br/>collector.rs"]
    MergedResponse["Merged LeafSearchResponse"]
    
    LeafResponses --> MakeCollector
    MakeCollector --> TopKCollector
    MakeCollector --> AggCollector
    MakeCollector --> CountCollector
    
    TopKCollector --> MergeFruits
    AggCollector --> MergeFruits
    CountCollector --> MergeFruits
    
    MergeFruits --> MergedResponse
```

**Sources:** [quickwit/quickwit-search/src/collector.rs:803-877](), [quickwit/quickwit-search/src/collector.rs:1028-1139]()

## Leaf Search Execution

Leaf search executes on a single searcher node for a specific set of splits.

### Split Opening and Caching

Opening a split involves multiple cache layers to minimize storage reads.
- **Split Footer Cache**: Caches split footers in memory [quickwit/quickwit-search/src/service.rs:407]().
- **Split Cache**: Optional cache for entire `.split` files [quickwit/quickwit-search/src/service.rs:413]().
- **Fast Field Cache**: Long-lived cache for fast field data [quickwit/quickwit-search/src/service.rs:402]().

**Sources:** [quickwit/quickwit-search/src/leaf.rs:148-189](), [quickwit/quickwit-search/src/service.rs:396-416]()

### Warmup Phase

The warmup phase pre-loads necessary data into the ephemeral cache before query execution. This includes terms, term ranges, dictionaries, and fast fields [quickwit/quickwit-search/src/leaf.rs:206-239]().

**Sources:** [quickwit/quickwit-search/src/leaf.rs:206-239]()

### Leaf Search Caching

The `LeafSearchCache` memoizes complete leaf search results for a specific split and query combination to avoid re-executing identical searches [quickwit/quickwit-search/src/leaf_cache.rs:27-77]().

**Sources:** [quickwit/quickwit-search/src/leaf_cache.rs:27-112](), [quickwit/quickwit-search/src/leaf.rs:466-473]()

## Document Fetching

The `fetch_docs()` phase retrieves full document content for the top-K partial hits identified in the search phase.

**Process:**
1. Group partial hits by split [quickwit/quickwit-search/src/fetch_docs.rs:58-62]().
2. Dispatch fetch requests to nodes hosting the splits [quickwit/quickwit-search/src/root.rs:1162-1203]().
3. Nodes open splits and retrieve documents from the Tantivy doc store [quickwit/quickwit-search/src/fetch_docs.rs:155-183]().
4. Documents are converted to JSON and snippets are generated if requested [quickwit/quickwit-search/src/fetch_docs.rs:226-290]().

**Sources:** [quickwit/quickwit-search/src/root.rs:819-900](), [quickwit/quickwit-search/src/fetch_docs.rs]()

## Scroll API

The Scroll API enables consistent pagination. It uses a `ScrollContext` stored in a cluster-wide KV store (`MiniKV`) [quickwit/quickwit-search/src/scroll_context.rs:40-137]().

**Workflow:**
1. **Initial Search**: Request includes `scroll_ttl_secs`.
2. **Context Storage**: Root node stores `ScrollContext` (splits, query, cached hits) in `MiniKV` [quickwit/quickwit-search/src/root.rs:565-638]().
3. **Replication**: `ClusterClient` replicates the context to 2 nodes [quickwit/quickwit-search/src/cluster_client.rs:145-182]().
4. **Subsequent Requests**: Clients provide `scroll_id`, root node retrieves context and serves next batch [quickwit/quickwit-search/src/service.rs:322-395]().

**Sources:** [quickwit/quickwit-search/src/scroll_context.rs:40-137](), [quickwit/quickwit-search/src/root.rs:565-638](), [quickwit/quickwit-search/src/service.rs:322-395]()

## Performance and Resource Management

### Memory Management

Search operations use `SearchPermitProvider` to limit concurrent memory usage.
- **Warmup Semaphore**: Limits the number of concurrent split warmup operations [quickwit/quickwit-search/src/search_permit_provider.rs]().
- **Memory Budget**: Tracks actual memory usage and blocks requests if the budget is exceeded [quickwit/quickwit-search/src/leaf.rs:488-543]().

**Sources:** [quickwit/quickwit-search/src/search_permit_provider.rs](), [quickwit/quickwit-search/src/leaf.rs:488-543]()

### Query Optimization

1. **Metadata Count**: Optimized hit counting using split metadata for `MatchAll` queries [quickwit/quickwit-search/src/root.rs:644-676]().
2. **Can-Split-Do-Better**: Prunes splits during search if their sort bounds cannot improve the current top-K results [quickwit/quickwit-search/src/leaf.rs:754-842]().
3. **Predicate Caching**: Caches results of expensive query predicates [quickwit/quickwit-search/src/leaf_cache.rs:192-235]().

**Sources:** [quickwit/quickwit-search/src/root.rs:644-676](), [quickwit/quickwit-search/src/leaf.rs:754-842](), [quickwit/quickwit-search/src/leaf_cache.rs:192-235]()

---

# Page: Indexing Service

# Indexing Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quickwit/quickwit-cluster/src/metrics.rs](quickwit/quickwit-cluster/src/metrics.rs)
- [quickwit/quickwit-common/src/metrics.rs](quickwit/quickwit-common/src/metrics.rs)
- [quickwit/quickwit-indexing/failpoints/mod.rs](quickwit/quickwit-indexing/failpoints/mod.rs)
- [quickwit/quickwit-indexing/src/actors/doc_processor.rs](quickwit/quickwit-indexing/src/actors/doc_processor.rs)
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
- [quickwit/quickwit-indexing/src/metrics.rs](quickwit/quickwit-indexing/src/metrics.rs)
- [quickwit/quickwit-indexing/src/models/indexed_split.rs](quickwit/quickwit-indexing/src/models/indexed_split.rs)
- [quickwit/quickwit-indexing/src/models/mod.rs](quickwit/quickwit-indexing/src/models/mod.rs)
- [quickwit/quickwit-indexing/src/source/file_source.rs](quickwit/quickwit-indexing/src/source/file_source.rs)
- [quickwit/quickwit-indexing/src/source/gcp_pubsub_source.rs](quickwit/quickwit-indexing/src/source/gcp_pubsub_source.rs)
- [quickwit/quickwit-indexing/src/source/ingest/mod.rs](quickwit/quickwit-indexing/src/source/ingest/mod.rs)
- [quickwit/quickwit-indexing/src/source/ingest_api_source.rs](quickwit/quickwit-indexing/src/source/ingest_api_source.rs)
- [quickwit/quickwit-indexing/src/source/kafka_source.rs](quickwit/quickwit-indexing/src/source/kafka_source.rs)
- [quickwit/quickwit-indexing/src/source/kinesis/kinesis_source.rs](quickwit/quickwit-indexing/src/source/kinesis/kinesis_source.rs)
- [quickwit/quickwit-indexing/src/source/mod.rs](quickwit/quickwit-indexing/src/source/mod.rs)
- [quickwit/quickwit-indexing/src/source/pulsar_source.rs](quickwit/quickwit-indexing/src/source/pulsar_source.rs)
- [quickwit/quickwit-indexing/src/source/source_factory.rs](quickwit/quickwit-indexing/src/source/source_factory.rs)
- [quickwit/quickwit-indexing/src/source/vec_source.rs](quickwit/quickwit-indexing/src/source/vec_source.rs)
- [quickwit/quickwit-indexing/src/source/void_source.rs](quickwit/quickwit-indexing/src/source/void_source.rs)
- [quickwit/quickwit-indexing/src/test_utils.rs](quickwit/quickwit-indexing/src/test_utils.rs)
- [quickwit/quickwit-janitor/src/actors/delete_task_pipeline.rs](quickwit/quickwit-janitor/src/actors/delete_task_pipeline.rs)
- [quickwit/quickwit-proto/src/ingest/ingester.rs](quickwit/quickwit-proto/src/ingest/ingester.rs)
- [quickwit/quickwit-search/src/metrics.rs](quickwit/quickwit-search/src/metrics.rs)
- [quickwit/quickwit-search/src/search_permit_provider.rs](quickwit/quickwit-search/src/search_permit_provider.rs)
- [quickwit/quickwit-serve/src/metrics.rs](quickwit/quickwit-serve/src/metrics.rs)
- [quickwit/quickwit-storage/src/cache/memory_sized_cache.rs](quickwit/quickwit-storage/src/cache/memory_sized_cache.rs)
- [quickwit/quickwit-storage/src/cache/slice_address.rs](quickwit/quickwit-storage/src/cache/slice_address.rs)
- [quickwit/quickwit-storage/src/file_descriptor_cache.rs](quickwit/quickwit-storage/src/file_descriptor_cache.rs)
- [quickwit/quickwit-storage/src/metrics.rs](quickwit/quickwit-storage/src/metrics.rs)
- [quickwit/quickwit-storage/src/split_cache/download_task.rs](quickwit/quickwit-storage/src/split_cache/download_task.rs)
- [quickwit/quickwit-storage/src/split_cache/mod.rs](quickwit/quickwit-storage/src/split_cache/mod.rs)
- [quickwit/quickwit-storage/src/split_cache/split_table.rs](quickwit/quickwit-storage/src/split_cache/split_table.rs)

</details>



The Indexing Service is responsible for transforming raw documents into searchable splits and managing their lifecycle from creation to publication. It orchestrates actor-based indexing pipelines that process documents, create Tantivy indexes, merge splits, and coordinate with the metastore and storage systems.

For information about data ingestion before indexing, see **Ingest Service (2.3)**. For search operations on published splits, see **Search Service (2.1)**. For overall service orchestration, see **Control Plane (2.4)**.

## Architecture Overview

The Indexing Service uses the Quickwit actor framework to build resilient, concurrent indexing pipelines. Each pipeline consists of multiple specialized actors that form a processing chain, with automatic supervision, retry logic, and failure isolation.

### Service Hierarchy

```mermaid
graph TB
    CP["ControlPlane"]
    IS["IndexingService<br/>(per node)"]
    IP1["IndexingPipeline<br/>(index1/source1)"]
    IP2["IndexingPipeline<br/>(index1/source2)"]
    IP3["IndexingPipeline<br/>(index2/source1)"]
    MP1["MergePipeline<br/>(index1)"]
    MP2["MergePipeline<br/>(index2)"]
    
    CP -->|"ApplyIndexingPlanRequest"| IS
    IS -->|"spawns/manages"| IP1
    IS -->|"spawns/manages"| IP2
    IS -->|"spawns/manages"| IP3
    IS -->|"spawns/manages"| MP1
    IS -->|"spawns/manages"| MP2
    
    IP1 -.->|"shares"| MP1
    IP2 -.->|"shares"| MP1
    IP3 -.->|"shares"| MP2
```

**Sources:** [quickwit-indexing/src/actors/indexing_service.rs:96-122](), [quickwit-indexing/src/actors/indexing_pipeline.rs:79-92]()

The `IndexingService` actor runs on each indexer node and manages multiple `IndexingPipeline` instances. Each pipeline processes documents from a specific source for a specific index. Multiple pipelines for the same index share a `MergePipeline` to consolidate splits.

## IndexingService Actor

The `IndexingService` is the top-level actor responsible for pipeline lifecycle management based on indexing plans received from the control plane.

### Key Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| **Pipeline Management** | Spawns, detaches, and observes indexing pipelines |
| **Plan Application** | Receives `ApplyIndexingPlanRequest` and reconciles state |
| **Merge Coordination** | Creates and manages merge pipelines per index |
| **Queue Cleanup** | Removes orphaned ingest API queues |
| **Resource Control** | Enforces cooperative indexing limits |

**Sources:** [quickwit-indexing/src/actors/indexing_service.rs:102-122]()

### State Structure

```mermaid
classDiagram
    class IndexingService {
        +NodeId node_id
        +Cluster cluster
        +MetastoreServiceClient metastore
        +HashMap~PipelineUid, BoxedPipelineHandle~ indexing_pipelines
        +HashMap~MergePipelineId, MergePipelineHandle~ merge_pipeline_handles
        +Arc~IndexingSplitCache~ local_split_store
        +Option~Arc~Semaphore~~ cooperative_indexing_permits
        +spawn_pipeline()
        +detach_pipeline()
        +observe_pipeline()
    }
    
    class BoxedPipelineHandle {
        +Mailbox~IndexingPipeline~ mailbox
        +ActorHandle~IndexingPipeline~ handle
    }
    
    class MergePipelineHandle {
        +Mailbox~MergePlanner~ mailbox
        +ActorHandle~MergePipeline~ handle
    }
    
    IndexingService --> BoxedPipelineHandle
    IndexingService --> MergePipelineHandle
```

**Sources:** [quickwit-indexing/src/actors/indexing_service.rs:102-122](), [quickwit-indexing/src/actors/indexing_service.rs:83-86]()

### Applying Indexing Plans

When the control plane sends an `ApplyIndexingPlanRequest`, the service reconciles the desired state with the current state in the `handle_apply_indexing_plan` method:

```mermaid
sequenceDiagram
    participant CP as Control Plane
    participant IS as IndexingService
    participant IP as IndexingPipeline
    participant MS as Metastore
    
    CP->>IS: ApplyIndexingPlanRequest
    IS->>IS: compare current vs desired pipelines
    
    alt New pipeline needed
        IS->>MS: fetch IndexMetadata
        IS->>IP: spawn_pipeline()
        IP->>IP: spawn actor chain
    end
    
    alt Pipeline needs shards update
        IS->>IP: AssignShards message
    end
    
    alt Pipeline should be removed
        IS->>IP: detach and shutdown
    end
    
    IS->>CP: ApplyIndexingPlanResponse
```

**Sources:** [quickwit-indexing/src/actors/indexing_service.rs:391-520]()

The service compares `IndexingTask` objects in the plan against running pipelines, spawning new ones via `SpawnPipeline` or shutting down excess pipelines as needed. Shard assignment changes can be applied to running pipelines via `AssignShards` without restarting them.

## Indexing Pipeline Architecture

Each `IndexingPipeline` is a supervisor actor that spawns and monitors a chain of specialized actors. The pipeline automatically retries on failure with exponential backoff.

### Actor Chain

The pipeline is initialized in `IndexingPipeline::initialize` and spawns the following actors:

```mermaid
graph LR
    Source["SourceActor<br/>Reads documents"]
    DocProc["DocProcessor<br/>Parse & transform"]
    Indexer["Indexer<br/>Tantivy indexing"]
    Serializer["IndexSerializer<br/>Serialize splits"]
    Packager["Packager<br/>Tag & prepare"]
    Uploader["Uploader<br/>Upload to storage"]
    Sequencer["Sequencer<br/>Ordering"]
    Publisher["Publisher<br/>Metastore commit"]
    
    Source -->|"RawDocBatch"| DocProc
    DocProc -->|"ProcessedDocBatch"| Indexer
    Indexer -->|"IndexedSplit"| Serializer
    Serializer -->|"IndexedSplit"| Packager
    Packager -->|"PackagedSplitBatch"| Uploader
    Uploader -->|"SplitsUpdate"| Sequencer
    Sequencer -->|"SplitsUpdate"| Publisher
```

**Sources:** [quickwit-indexing/src/actors/indexing_pipeline.rs:308-482]()

### Pipeline Lifecycle

The pipeline supervisor performs health checks every `SUPERVISE_INTERVAL` (1 second). If any actor fails or becomes unhealthy, the entire pipeline is terminated and scheduled for retry.

```mermaid
stateDiagram-v2
    [*] --> Initializing: spawn_pipeline()
    Initializing --> Running: all actors spawned
    Running --> HealthCheck: periodic supervision
    HealthCheck --> Running: healthy
    HealthCheck --> Terminating: actor failed
    Running --> Success: source exhausted
    Terminating --> Retry: schedule_self_msg
    Retry --> Initializing: after backoff delay
    Success --> [*]
    
    note right of Retry: Exponential backoff<br/>up to 10 minutes
```

**Sources:** [quickwit-indexing/src/actors/indexing_pipeline.rs:499-545](), [quickwit-indexing/src/actors/pipeline_shared.rs:42-43]()

The retry delay follows exponential backoff logic in `wait_duration_before_retry`, capped at 600 seconds.

### Pipeline Spawning

Spawning a pipeline is protected by `SPAWN_PIPELINE_SEMAPHORE` to limit concurrent metastore pressure.

```mermaid
sequenceDiagram
    participant Sup as IndexingPipeline Supervisor
    participant Sem as SPAWN_PIPELINE_SEMAPHORE
    participant Ctx as ActorContext
    participant Actors as Actor Chain
    
    Sup->>Sem: acquire permit (max 10 concurrent)
    Sem-->>Sup: permit granted
    
    Sup->>Ctx: create temporary directory
    Sup->>Ctx: spawn Publisher
    Sup->>Ctx: spawn Sequencer
    Sup->>Ctx: spawn Uploader
    Sup->>Ctx: spawn Packager
    Sup->>Ctx: spawn IndexSerializer
    Sup->>Ctx: spawn Indexer
    Sup->>Ctx: spawn DocProcessor
    Sup->>Ctx: spawn SourceActor
    
    Sup->>Actors: send AssignShards
    Sup->>Sem: release permit
```

**Sources:** [quickwit-indexing/src/actors/indexing_pipeline.rs:316-482](), [quickwit-indexing/src/actors/pipeline_shared.rs:41-42]()

## Actor Components

### SourceActor

Reads raw documents from configured sources. The `SourceActor` uses a `Source` trait implementation (e.g., `KafkaSource`, `IngestSource`) to fetch data and emit batches.

**Sources:** [quickwit-indexing/src/source/mod.rs:15-48](), [quickwit-indexing/src/actors/indexing_pipeline.rs:440-461]()

- **KafkaSource**: Uses `rdkafka` to consume messages, handling rebalances via `RdKafkaContext`. [quickwit-indexing/src/source/kafka_source.rs:100-174]()
- **IngestSource**: Streams documents from ingester shards, managing `PublishToken` for exactly-once semantics. [quickwit-indexing/src/source/ingest/mod.rs:138-193]()

### DocProcessor

The `DocProcessor` actor parses raw bytes into `ProcessedDocBatch`. It supports multiple `SourceInputFormat` (JSON, PlainText, OTLP) and can apply VRL transformations if configured.

**Sources:** [quickwit-indexing/src/actors/doc_processor.rs:153-190](), [quickwit-indexing/src/actors/doc_processor.rs:193-207]()

- **VRL Transform**: If `vrl` feature is enabled, documents are passed through a `VrlProgram` before indexing. [quickwit-indexing/src/actors/doc_processor.rs:193-207]()
- **OTLP Support**: Specialized parsing for OpenTelemetry logs and traces. [quickwit-indexing/src/actors/doc_processor.rs:164-179]()

### Indexer

The `Indexer` actor accumulates documents into an `IndexingWorkbench` and uses Tantivy's `IndexWriter` to create searchable segments.

#### Workbench Concept

The indexer maintains builders for multiple partitions. If the number of partitions exceeds `max_num_partitions`, documents are routed to a special `OTHER_PARTITION_ID`.

**Sources:** [quickwit-indexing/src/actors/indexer.rs:142-179](), [quickwit-indexing/src/actors/indexer.rs:181-252]()

#### Commit Triggers

The indexer triggers a commit (producing an `IndexedSplit`) based on:
- **Document count**: Reaching `split_num_docs_target`.
- **Time**: Reaching `commit_timeout_secs`.
- **Memory**: Tantivy's internal memory budget.

**Sources:** [quickwit-indexing/src/actors/indexer.rs:437-538]()

#### Cooperative Indexing

To prevent CPU oversubscription, the indexer can be configured to use `cooperative_indexing_permits`. It must acquire a permit from the `Semaphore` before processing a document batch.

**Sources:** [quickwit-indexing/src/actors/indexer.rs:387-413](), [quickwit-indexing/src/actors/indexing_service.rs:162-166]()

### Uploader

The `Uploader` actor is responsible for persisting split files to the storage backend (S3, GCS, etc.) and staging them in the metastore.

**Sources:** [quickwit-indexing/src/actors/uploader.rs:161-171](), [quickwit-indexing/src/actors/uploader.rs:205-275]()

- **Upload Types**: Distinguished between `IndexUploader`, `MergeUploader`, and `DeleteUploader`. [quickwit-indexing/src/actors/uploader.rs:58-63]()
- **Concurrency Control**: Uses static semaphores `CONCURRENT_UPLOAD_PERMITS_INDEX` and `CONCURRENT_UPLOAD_PERMITS_MERGE` to throttle IO. [quickwit-indexing/src/actors/uploader.rs:49-56]()

### Sequencer & Publisher

- **Sequencer**: In the indexing pipeline, the `Sequencer` ensures that `SplitsUpdate` messages are delivered to the `Publisher` in the correct order to maintain checkpoint integrity. [quickwit-indexing/src/actors/uploader.rs:65-85]()
- **Publisher**: The final stage that performs the atomic metastore update to transition splits to the `Published` state. [quickwit-indexing/src/actors/indexing_pipeline.rs:316-335]()

## Merge Pipeline

While `IndexingPipeline` creates new splits, the `MergePipeline` consolidates them to improve search performance and apply retention/deletes.

```mermaid
graph LR
    Planner["MergePlanner"]
    Downloader["MergeSplitDownloader"]
    Executor["MergeExecutor"]
    Packager["Packager"]
    Uploader["Uploader"]
    Publisher["Publisher"]
    
    Planner -->|"MergeTask"| Downloader
    Downloader -->|"MergeScratch"| Executor
    Executor -->|"IndexedSplitBatch"| Packager
    Packager -->|"PackagedSplitBatch"| Uploader
    Uploader -->|"SplitsUpdate"| Publisher
    Publisher -->|"NewSplits"| Planner
```

**Sources:** [quickwit-indexing/src/actors/merge_pipeline.rs:168-182](), [quickwit-indexing/src/actors/merge_executor.rs:81-164]()

### MergeExecutor

The `MergeExecutor` performs the actual Tantivy merge. It can perform standard merges or `DeleteAndMerge` operations where documents matching a `DeleteTask` are filtered out during the merge.

**Sources:** [quickwit-indexing/src/actors/merge_executor.rs:92-139]()

- **Runtime**: Runs on the `Blocking` runtime as it is CPU and IO intensive. [quickwit-indexing/src/actors/merge_executor.rs:65-67]()
- **Failure Handling**: Failures in merges are logged but do not crash the pipeline to prevent "splits of death" from blocking all progress. [quickwit-indexing/src/actors/merge_executor.rs:105-119]()

---

# Page: Ingest Service

# Ingest Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quickwit/quickwit-cluster/src/grpc_gossip.rs](quickwit/quickwit-cluster/src/grpc_gossip.rs)
- [quickwit/quickwit-common/src/rand.rs](quickwit/quickwit-common/src/rand.rs)
- [quickwit/quickwit-common/src/retry.rs](quickwit/quickwit-common/src/retry.rs)
- [quickwit/quickwit-common/src/temp_dir.rs](quickwit/quickwit-common/src/temp_dir.rs)
- [quickwit/quickwit-ingest/src/error.rs](quickwit/quickwit-ingest/src/error.rs)
- [quickwit/quickwit-ingest/src/ingest_api_service.rs](quickwit/quickwit-ingest/src/ingest_api_service.rs)
- [quickwit/quickwit-ingest/src/ingest_service.proto](quickwit/quickwit-ingest/src/ingest_service.proto)
- [quickwit/quickwit-ingest/src/ingest_v2/broadcast/capacity_score.rs](quickwit/quickwit-ingest/src/ingest_v2/broadcast/capacity_score.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/broadcast/local_shards.rs](quickwit/quickwit-ingest/src/ingest_v2/broadcast/local_shards.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/fetch.rs](quickwit/quickwit-ingest/src/ingest_v2/fetch.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/idle.rs](quickwit/quickwit-ingest/src/ingest_v2/idle.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/ingester.rs](quickwit/quickwit-ingest/src/ingest_v2/ingester.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/metrics.rs](quickwit/quickwit-ingest/src/ingest_v2/metrics.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/mod.rs](quickwit/quickwit-ingest/src/ingest_v2/mod.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/models.rs](quickwit/quickwit-ingest/src/ingest_v2/models.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/replication.rs](quickwit/quickwit-ingest/src/ingest_v2/replication.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/router.rs](quickwit/quickwit-ingest/src/ingest_v2/router.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/routing_table.rs](quickwit/quickwit-ingest/src/ingest_v2/routing_table.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/state.rs](quickwit/quickwit-ingest/src/ingest_v2/state.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/workbench.rs](quickwit/quickwit-ingest/src/ingest_v2/workbench.rs)
- [quickwit/quickwit-ingest/src/lib.rs](quickwit/quickwit-ingest/src/lib.rs)
- [quickwit/quickwit-ingest/src/queue.rs](quickwit/quickwit-ingest/src/queue.rs)
- [quickwit/quickwit-proto/protos/quickwit/ingester.proto](quickwit/quickwit-proto/protos/quickwit/ingester.proto)
- [quickwit/quickwit-proto/src/codegen/quickwit/quickwit.ingest.ingester.rs](quickwit/quickwit-proto/src/codegen/quickwit/quickwit.ingest.ingester.rs)
- [quickwit/quickwit-proto/src/ingest/mod.rs](quickwit/quickwit-proto/src/ingest/mod.rs)
- [quickwit/quickwit-serve/src/ingest_api/rest_handler.rs](quickwit/quickwit-serve/src/ingest_api/rest_handler.rs)

</details>



The Ingest Service implements Quickwit's IngestV2 architecture, which decouples document ingestion from indexing through a distributed, replicated write-ahead log (WAL). Documents are persisted to disk before acknowledgment, with optional replication across ingester nodes for fault tolerance.

The service consists of two main components:

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `IngestRouter` | [quickwit-ingest/src/ingest_v2/router.rs]() | Routes `IngestRequestV2` to ingester shards, maintains `RoutingTable` |
| `Ingester` | [quickwit-ingest/src/ingest_v2/ingester.rs]() | Manages `IngesterShard` instances, `MultiRecordLogAsync` WAL, replication streams |

Data is partitioned into shards identified by `(index_uid, source_id, shard_id)`. Each shard can be:
- **Primary shard**: Hosted on a leader ingester, optionally replicated to a follower.
- **Replica shard**: Hosted on a follower ingester, synchronized via `ReplicationStreamTask`.
- **Solo shard**: Single-node shard when replication factor is 1.

Indexers consume data from ingesters via `OpenFetchStreamRequest` gRPC streams. For indexing pipeline details, see page 2.2. For control plane shard orchestration, see page 2.4.

**Sources:**
- [quickwit-ingest/src/ingest_v2/mod.rs:1-65]()
- [quickwit-ingest/src/ingest_v2/ingester.rs:108-121]()
- [quickwit-ingest/src/ingest_v2/router.rs:92-108]()

## Architecture Overview

The Ingest Service operates on a **shard-based model** where data for each index-source pair is partitioned into shards. The `IngestRouter` acts as a load balancer and coordinator, while `Ingester` nodes handle the storage and replication.

**Diagram: Ingest Service Component Architecture**

```mermaid
graph TB
    Client["Client/REST/gRPC"]
    Router["IngestRouter::ingest_v2()"]
    CP["ControlPlaneServiceClient"]
    
    subgraph Leader["Ingester Node 1 (Leader)"]
        Ing1["Ingester::persist_inner()"]
        State1["IngesterState"]
        Inner1["InnerIngesterState::shards<br/>HashMap<QueueId, IngesterShard>"]
        WAL1["MultiRecordLogAsync<br/>(WAL)"]
        RepStream1["InnerIngesterState::replication_streams<br/>HashMap<FollowerId, ReplicationStreamTaskHandle>"]
    end
    
    subgraph Follower["Ingester Node 2 (Follower)"]
        Ing2["Ingester"]
        State2["IngesterState"]
        Inner2["InnerIngesterState::shards"]
        WAL2["MultiRecordLogAsync"]
        RepTask2["InnerIngesterState::replication_tasks<br/>HashMap<LeaderId, ReplicationTaskHandle>"]
    end
    
    Client -->|"IngestRequestV2"| Router
    Router -->|"GetOrCreateOpenShardsRequest"| CP
    Router -->|"PersistRequest"| Ing1
    
    Ing1 --> State1
    State1 --> Inner1
    State1 --> WAL1
    Inner1 --> RepStream1
    
    RepStream1 -.->|"SynReplicationMessage"| RepTask2
    RepTask2 -.->|"AckReplicationMessage"| RepStream1
    
    Indexer["IndexingService"] -->|"OpenFetchStreamRequest"| Ing1
    Indexer -->|"OpenFetchStreamRequest"| Ing2
```

**Sources:**
- [quickwit-ingest/src/ingest_v2/ingester.rs:108-121]()
- [quickwit-ingest/src/ingest_v2/router.rs:92-108]()
- [quickwit-ingest/src/ingest_v2/state.rs:46-64]()
- [quickwit-proto/src/codegen/quickwit/quickwit.ingest.ingester.rs:23-54]()

## Ingester

The `Ingester` is responsible for managing shards on a single node, persisting documents to a write-ahead log, and coordinating replication.

### Key Responsibilities

1. **Shard Management**: Initialize, open, and close shards based on control plane directives.
2. **WAL Persistence**: Write documents to `MultiRecordLogAsync` queues with configurable durability.
3. **Replication**: Replicate writes from primary to replica shards via `ReplicationStreamTask`.
4. **Fetch Streams**: Provide streaming access to shard data via `FetchStreamTask`.
5. **Capacity Management**: Enforce disk and memory limits via `WalCapacityTracker`.

**Diagram: Ingester Internal Structure**

```mermaid
graph TB
    subgraph IngesterStruct["Ingester"]
        Fields["self_node_id: NodeId<br/>disk_capacity: ByteSize<br/>memory_capacity: ByteSize<br/>replication_factor: usize"]
        State["state: IngesterState"]
    end
    
    subgraph StateStruct["IngesterState"]
        Inner["inner: Arc<Mutex<InnerIngesterState>>"]
        MRL["mrecordlog: Arc<RwLock<Option<MultiRecordLogAsync>>>"]
        StatusRx["status_rx: watch::Receiver<IngesterStatus>"]
    end
    
    subgraph InnerState["InnerIngesterState"]
        Shards["shards: HashMap<QueueId, IngesterShard>"]
        DocMappers["doc_mappers: HashMap<DocMappingUid, Weak<DocMapper>>"]
        RepStreams["replication_streams: HashMap<FollowerId, ReplicationStreamTaskHandle>"]
        RepTasks["replication_tasks: HashMap<LeaderId, ReplicationTaskHandle>"]
        CapTracker["wal_capacity_tracker: WalCapacityTracker"]
    end
    
    State --> Inner
    State --> MRL
    Inner --> Shards
    Inner --> RepStreams
    Inner --> RepTasks
    Inner --> CapTracker
```

**Sources:**
- [quickwit-ingest/src/ingest_v2/ingester.rs:96-108]()
- [quickwit-ingest/src/ingest_v2/state.rs:52-70]()
- [quickwit-ingest/src/ingest_v2/state.rs:138-164]()

### Shard Types

The `IngesterShard` model supports three types: `Primary`, `Replica`, and `Solo`.

| Field | Primary | Replica | Solo |
|-------|---------|---------|------|
| `shard_type` | `Primary { follower_id }` | `Replica { leader_id }` | `Solo` |
| `doc_mapper_opt` | `Some(Arc<DocMapper>)` | `None` | `Some(Arc<DocMapper>)` |
| `is_advertisable` | `true` | `false` | `true` |

**Sources:**
- [quickwit-ingest/src/ingest_v2/models.rs:24-60]()
- [quickwit-ingest/src/ingest_v2/ingester.rs:178-218]()

### Persist Request Flow

The `persist_inner` function handles the core logic of writing to the WAL and coordinating replication.

**Execution Flow:**
1. **Lock State**: Acquire `IngesterState::lock_fully()`.
2. **Capacity Check**: Verify `WalCapacityTracker` has enough space [quickwit-ingest/src/ingest_v2/mrecordlog_utils.rs:57-58]().
3. **Replication**: If primary, send `ReplicateRequest` to the follower [quickwit-ingest/src/ingest_v2/ingester.rs:652-663]().
4. **Local Write**: Append the `DocBatchV2` to the local `mrecordlog` [quickwit-ingest/src/ingest_v2/mrecordlog_utils.rs:105-115]().
5. **Update Position**: Update the shard's `replication_position_inclusive` [quickwit-ingest/src/ingest_v2/ingester.rs:774-775]().

**Sources:**
- [quickwit-ingest/src/ingest_v2/ingester.rs:434-831]()
- [quickwit-ingest/src/ingest_v2/mrecordlog_utils.rs:79-183]()

## IngestRouter

The `IngestRouter` distributes ingest requests across ingester nodes using a `RoutingTable` that tracks capacity and open shards.

### Request Processing

The router implements a retry loop using an `IngestWorkbench` to track subrequest progress across multiple attempts.

**Diagram: IngestRouter::ingest() Logic**

```mermaid
graph TB
    Start["IngestRouter::ingest_v2()"]
    Semaphore["ingest_semaphore.acquire_many()"]
    Workbench["IngestWorkbench::new()"]
    
    Loop{"workbench.is_complete()?"}
    GetShards["make_get_or_create_open_shard_request()"]
    BatchPersist["batch_persist()"]
    SelectNode["RoutingTable::pick_node()"]
    
    Start --> Semaphore
    Semaphore --> Workbench
    Workbench --> Loop
    Loop -->|"No"| GetShards
    GetShards --> BatchPersist
    BatchPersist --> SelectNode
    SelectNode -->|"Success"| Loop
    Loop -->|"Yes"| End["Return IngestResponseV2"]
```

**Sources:**
- [quickwit-ingest/src/ingest_v2/router.rs:117-142]()
- [quickwit-ingest/src/ingest_v2/router.rs:359-459]()
- [quickwit-ingest/src/ingest_v2/workbench.rs:67-127]()

### Routing Table and Selection

The `RoutingTable` uses **Power of Two Choices** to pick nodes. It prefers nodes in the same availability zone [quickwit-ingest/src/ingest_v2/routing_table.rs:87-114]().

- **Capacity Score**: A value from 0-10 indicating available WAL space [quickwit-ingest/src/ingest_v2/routing_table.rs:33-34]().
- **Open Shard Count**: Used as a tie-breaker; the router favors nodes that already have open shards for the source [quickwit-ingest/src/ingest_v2/routing_table.rs:35-37]().

**Sources:**
- [quickwit-ingest/src/ingest_v2/routing_table.rs:26-81]()
- [quickwit-ingest/src/ingest_v2/routing_table.rs:87-114]()

## Replication System

Replication ensures that every document is stored on two different nodes before acknowledgment.

### Replication Stream

The `ReplicationStreamTask` manages a bidirectional gRPC stream between a leader and a follower. It ensures that `SynReplicationMessage` and `AckReplicationMessage` are processed in sequence [quickwit-ingest/src/ingest_v2/replication.rs:160-202]().

**Sources:**
- [quickwit-ingest/src/ingest_v2/replication.rs:119-153]()
- [quickwit-ingest/src/ingest_v2/replication.rs:160-202]()
- [quickwit-proto/src/codegen/quickwit/quickwit.ingest.ingester.rs:107-144]()

### Replication Task (Follower Side)

On the follower node, a `ReplicationTask` listens for replication requests. It acquires a full lock on the follower's state and appends the batch to the local WAL [quickwit-ingest/src/ingest_v2/replication.rs:430-566]().

**Sources:**
- [quickwit-ingest/src/ingest_v2/replication.rs:395-428]()
- [quickwit-ingest/src/ingest_v2/replication.rs:430-566]()

## Fetch Streams

Indexers use fetch streams to pull data from the Ingest Service.

### FetchStreamTask

The `FetchStreamTask` polls the `mrecordlog` for a specific `QueueId`. It waits for new records using a `watch::Receiver<ShardStatus>` to avoid busy-polling [quickwit-ingest/src/ingest_v2/fetch.rs:45-60]().

**Key logic:**
- Reads a range of records from `mrecordlog` [quickwit-ingest/src/ingest_v2/fetch.rs:135-142]().
- Packages records into `MRecordBatch` [quickwit-ingest/src/ingest_v2/fetch.rs:169-172]().
- Detects EOF when the shard is closed and the current position reaches the `replication_position_inclusive` [quickwit-ingest/src/ingest_v2/fetch.rs:192-211]().

**Sources:**
- [quickwit-ingest/src/ingest_v2/fetch.rs:74-102]()
- [quickwit-ingest/src/ingest_v2/fetch.rs:106-243]()

## Scaling and Maintenance

### Background Tasks

- **Broadcast Capacity**: `BroadcastIngesterCapacityScoreTask` updates the cluster via gossip about the node's WAL capacity [quickwit-ingest/src/ingest_v2/ingester.rs:143-143]().
- **Broadcast Shards**: `BroadcastLocalShardsTask` advertises open shards to routers [quickwit-ingest/src/ingest_v2/ingester.rs:142-142]().
- **Idle Shard Closure**: `CloseIdleShardsTask` closes shards that haven't received data for a configured timeout (default 15 minutes) [quickwit-ingest/src/ingest_v2/ingester.rs:144-144]().

**Sources:**
- [quickwit-ingest/src/ingest_v2/ingester.rs:141-145]()
- [quickwit-ingest/src/ingest_v2/mod.rs:109-128]()

### Decommissioning

When an ingester node is decommissioned, it transitions to the `Decommissioning` status. It stops accepting new `PersistRequest` subrequests. Once all shards are fully indexed (truncated), the status changes to `Decommissioned` [quickwit-ingest/src/ingest_v2/ingester.rs:163-170]().

**Sources:**
- [quickwit-ingest/src/ingest_v2/ingester.rs:163-170]()
- [quickwit-ingest/src/ingest_v2/state.rs:77-83]()

## Metrics

The service tracks various performance and health metrics:
- **WAL Usage**: `INGEST_V2_METRICS.wal_disk_used_bytes` and `wal_memory_used_bytes` [quickwit-ingest/src/ingest_v2/metrics.rs:66-67]().
- **Ingest Outcomes**: Successes and failures categorized by reason [quickwit-ingest/src/ingest_v2/router.rs:48-48]().
- **Capacity**: Current capacity score of the node [quickwit-ingest/src/ingest_v2/routing_table.rs:33-34]().

**Sources:**
- [quickwit-ingest/src/ingest_v2/metrics.rs:33-136]()
- [quickwit-ingest/src/ingest_v2/router.rs:53-53]()

---

# Page: Control Plane

# Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [quickwit/quickwit-proto/protos/quickwit/control_plane.proto](quickwit/quickwit-proto/protos/quickwit/control_plane.proto)
- [quickwit/quickwit-proto/protos/quickwit/ingest.proto](quickwit/quickwit-proto/protos/quickwit/ingest.proto)
- [quickwit/quickwit-proto/src/codegen/quickwit/quickwit.control_plane.rs](quickwit/quickwit-proto/src/codegen/quickwit/quickwit.control_plane.rs)
- [quickwit/quickwit-proto/src/codegen/quickwit/quickwit.ingest.rs](quickwit/quickwit-proto/src/codegen/quickwit/quickwit.ingest.rs)

</details>



## Purpose and Scope

The Control Plane is Quickwit's central cluster orchestrator responsible for coordinating distributed indexing and ingestion operations. It manages two independent subsystems: the **Indexing Scheduler** assigns indexing tasks to indexer nodes, and the **Ingest Controller** manages shard lifecycle and auto-scaling on ingester nodes. The Control Plane maintains an in-memory model synchronized with the metastore and continuously reconciles the cluster state toward the desired configuration.

Sources: [quickwit/quickwit-control-plane/src/control_plane.rs:85-104]()

---

## Architecture Overview

### Core Components

The `ControlPlane` actor orchestrates cluster operations through three primary components:

| Component | Responsibility | Key State |
|-----------|---------------|-----------|
| `IndexingScheduler` | Assigns indexing tasks to indexers | Physical indexing plan, indexer pool |
| `IngestController` | Manages shard lifecycle and scaling | Shard allocation, ingester pool |
| `ControlPlaneModel` | In-memory cluster state cache | Index metadata, shard table |

**Control Plane Component Diagram**

```mermaid
graph TB
    subgraph "ControlPlane Actor"
        CP["ControlPlane"]
        Scheduler["IndexingScheduler"]
        Controller["IngestController"]
        Model["ControlPlaneModel"]
        Debouncer["Debouncer<br/>(rebuild_plan_debouncer)"]
    end
    
    subgraph "External Dependencies"
        Metastore["MetastoreServiceClient"]
        IndexerPool["IndexerPool"]
        IngesterPool["IngesterPool"]
        ClusterStream["ClusterChangeStream"]
    end
    
    subgraph "Persistent State"
        MetastoreDB[("Metastore<br/>(Source of Truth)")]
    end
    
    CP --> Scheduler
    CP --> Controller
    CP --> Model
    CP --> Debouncer
    
    Scheduler --> IndexerPool
    Controller --> IngesterPool
    Model --> Metastore
    Metastore --> MetastoreDB
    
    ClusterStream -->|"ClusterChange"| CP
    CP -->|"sync_with_all_ingesters"| IngesterPool
    Scheduler -->|"ApplyIndexingPlanRequest"| IndexerPool
```

Sources: [quickwit/quickwit-control-plane/src/control_plane.rs:85-104](), [quickwit/quickwit-control-plane/src/control_plane.rs:112-191]()

### Actor Lifecycle

The `ControlPlane` is implemented as a Quickwit actor with a supervised lifecycle:

1. **Initialization** ([control_plane.rs:221-243]()):
   - Loads complete state from metastore via `load_from_metastore`.
   - Synchronizes with all ingesters via `sync_with_all_ingesters`.
   - Schedules control loop with `CONTROL_PLAN_LOOP_INTERVAL` (5 seconds in production, 100ms in tests).
   - Spawns cluster change stream watcher.
   - Sets readiness flag to `true`.

2. **Operation** ([control_plane.rs:499-520]()):
   - Receives cluster events (indexer/ingester changes, shard updates).
   - Handles metadata mutations (create/delete index, add/remove source).
   - Executes control loop every 5 seconds.
   - Rebuilds indexing plans when topology changes.

3. **Error Recovery**:
   - Metastore errors trigger actor restart to resync state ([control_plane.rs:523-561]()).
   - Distinguishes between aborted transactions (safe) and uncertain outcomes (requires restart).

Sources: [quickwit/quickwit-control-plane/src/control_plane.rs:203-243](), [quickwit/quickwit-control-plane/src/control_plane.rs:523-561]()

---

## Indexing Scheduler

The `IndexingScheduler` assigns indexing tasks (sources and shards) to available indexer nodes while optimizing for shard locality, load balance, and pipeline stability.

### Scheduling Algorithm

**Physical Indexing Plan Construction**

```mermaid
graph LR
    subgraph "Input"
        Sources["SourceToSchedule<br/>(from ControlPlaneModel)"]
        Indexers["IndexerNodeInfo<br/>(from IndexerPool)"]
        PrevPlan["PhysicalIndexingPlan<br/>(last_applied_physical_plan)"]
        ShardLocs["ShardLocations<br/>(for locality)"]
    end
    
    subgraph "Scheduling Problem"
        Problem["SchedulingProblem"]
        SourceOrd["SourceOrd"]
        IndexerOrd["IndexerOrd"]
        Affinities["inc_affinity<br/>(locality hints)"]
    end
    
    subgraph "Solving"
        Solution["SchedulingSolution"]
        Phase1["remove_extraneous_shards"]
        Phase2["enforce_indexers_cpu_capacity"]
        Phase3["place_unassigned_shards_with_affinity"]
        Phase4["place_unassigned_shards_ignoring_affinity"]
    end
    
    subgraph "Output"
        PhysPlan["PhysicalIndexingPlan"]
        PerIndexer["indexing_tasks_per_indexer_id"]
    end
    
    Sources --> Problem
    Indexers --> Problem
    ShardLocs --> Affinities
    Affinities --> Problem
    
    Problem --> Phase1
    PrevPlan --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Solution
    
    Solution --> PhysPlan
```

Sources: [quickwit/quickwit-control-plane/src/indexing_scheduler/scheduling/mod.rs:353-453](), [quickwit/quickwit-control-plane/src/indexing_scheduler/scheduling/scheduling_logic.rs:38-69]()

### Scheduling Phases

The scheduler executes a multi-phase greedy algorithm ([scheduling_logic.rs:38-69]()):

1. **Inflate Capacities**: `inflate_node_capacities_if_necessary` ensures total indexer capacity is 120% of total load to enable balancing.
2. **Remove Extraneous Shards** ([scheduling_logic.rs:75-138]()): Removes excess shard assignments when sources are deleted or scaled down.
3. **Enforce CPU Capacity** ([scheduling_logic.rs:159-209]()): Shaves off shards from over-capacity indexers based on `CpuCapacity`.
4. **Place Unassigned Shards with Affinity** ([scheduling_logic.rs:252-284]()): Assigns shards to indexers hosting them (shard locality optimization).
5. **Place Remaining Shards** ([scheduling_logic.rs:286-312]()): Retries placement by inflating capacities if initial greedy allocation fails.

### Load Calculation

Shard load is computed dynamically based on measured throughput ([indexing_scheduler/mod.rs:163-182]()):

- If `QW_ENABLE_VARIABLE_SHARD_LOAD=true`: `load_per_shard` is derived from measured throughput vs `PIPELINE_THROUGHPUT`.
- Default: `load_per_shard` uses a fixed portion of `PIPELINE_FULL_CAPACITY`.

Sources: [quickwit/quickwit-control-plane/src/indexing_scheduler/mod.rs:163-194](), [quickwit/quickwit-control-plane/src/indexing_scheduler/scheduling/mod.rs:174-197]()

---

## Ingest Controller

The `IngestController` manages the lifecycle of shards on ingester nodes.

### Shard Allocation

Shard allocation ([ingest_controller.rs:540-605]()) balances shards across ingesters by picking nodes with the lowest shard count first.

```rust
// Logic in allocate_shards
let leader = pick_one(&mut shard_count_to_node_ids, None, rng)?;
let follower = pick_one(shard_count_to_node_ids, Some(leader), rng)?;
```

Sources: [quickwit/quickwit-control-plane/src/ingest/ingest_controller.rs:171-197](), [quickwit/quickwit-control-plane/src/ingest/ingest_controller.rs:540-605]()

### Auto-Scaling Logic

The `ScalingArbiter` determines when to scale shards up or down based on ingestion rates ([scaling_arbiter.rs:39-113]()).

**Scaling Thresholds**:
- `scale_up_shards_short_term_threshold`: 80% of max throughput ([scaling_arbiter.rs:19]()).
- `scale_down_shards_threshold`: 20% of max throughput ([scaling_arbiter.rs:23]()).

Sources: [quickwit/quickwit-control-plane/src/ingest/scaling_arbiter.rs:39-113]()

### Shard Rebalancing

Rebalancing ([ingest_controller.rs:1058-1356]()) redistributes shards when nodes join/leave. It involves closing shards on source nodes (with a delay `CLOSE_SHARDS_UPON_REBALANCE_DELAY`) and allowing routers to discover new shards via `GetOrCreateOpenShards`.

Sources: [quickwit/quickwit-control-plane/src/ingest/ingest_controller.rs:1058-1356]()

---

## Control Plane Model

The `ControlPlaneModel` maintains the in-memory state.

### Data Structures

```mermaid
classDiagram
    class ControlPlaneModel {
        +index_uid_table: FnvHashMap~IndexId, IndexUid~
        +index_table: FnvHashMap~IndexUid, IndexMetadata~
        +shard_table: ShardTable
        +load_from_metastore()
    }
    
    class ShardTable {
        +table_entries: FnvHashMap~SourceUid, ShardTableEntry~
        +ingester_shards: FnvHashMap~NodeId, FnvHashMap~SourceUid, BTreeSet~ShardId~~~
    }
    
    class ShardTableEntry {
        +shard_entries: FnvHashMap~ShardId, ShardEntry~
        +scaling_up_rate_limiter: RateLimiter
        +scaling_down_rate_limiter: RateLimiter
    }
    
    ControlPlaneModel --> ShardTable
    ShardTable --> ShardTableEntry
```

Sources: [quickwit/quickwit-control-plane/src/model/mod.rs:51-56](), [quickwit/quickwit-control-plane/src/model/shard_table.rs:83-88](), [quickwit/quickwit-control-plane/src/model/shard_table.rs:170-173]()

### Synchronization

`load_from_metastore` loads all index metadata and shards from the metastore in batches ([model/mod.rs:82-153]()). It iterates through all indexes and uses `ListShardsRequest` with subrequests to sync the `ShardTable`.

Sources: [quickwit/quickwit-control-plane/src/model/mod.rs:82-153]()

---

## Control Loop and Events

### Control Loop Reconciliation

The control loop ([control_plane.rs:499-520]()) runs every `CONTROL_PLAN_LOOP_INTERVAL`. It triggers `rebalance_shards` in the `IngestController` and `control_running_plan` in the `IndexingScheduler`.

Sources: [quickwit/quickwit-control-plane/src/control_plane.rs:499-520](), [quickwit/quickwit-control-plane/src/control_plane.rs:66-71]()

### Event Handling

The Control Plane handles various gRPC and internal messages:
- `GetOrCreateOpenShards`: Returns open shards or creates new ones ([ingest_controller.rs:759-856]()).
- `AdviseResetShards`: Tells ingesters which shards to delete/truncate ([ingest_controller.rs:1010-1056]()).
- `ShardPositionsUpdate`: Updates the publish position of shards and handles EOF for deletion ([control_plane.rs:435-495]()).

Sources: [quickwit/quickwit-control-plane/src/control_plane.rs:435-495](), [quickwit/quickwit-control-plane/src/ingest/ingest_controller.rs:759-856]()

### Metrics

The Control Plane tracks cluster health via `CONTROL_PLANE_METRICS` ([metrics.rs:27-46]()), including:
- `indexes_total`: Total indexes.
- `open_shards` / `closed_shards`: Shard counts.
- `apply_plan_total`: Counter for plan updates.
- `local_shards` / `remote_shards`: Locality stats.

Sources: [quickwit/quickwit-control-plane/src/metrics.rs:27-46](), [quickwit/quickwit-control-plane/src/metrics.rs:83-132]()

---

# Page: Metastore Service

# Metastore Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quickwit/quickwit-metastore/Cargo.toml](quickwit/quickwit-metastore/Cargo.toml)
- [quickwit/quickwit-metastore/src/checkpoint.rs](quickwit/quickwit-metastore/src/checkpoint.rs)
- [quickwit/quickwit-metastore/src/lib.rs](quickwit/quickwit-metastore/src/lib.rs)
- [quickwit/quickwit-metastore/src/metastore/control_plane_metastore.rs](quickwit/quickwit-metastore/src/metastore/control_plane_metastore.rs)
- [quickwit/quickwit-metastore/src/metastore/file_backed/file_backed_index/mod.rs](quickwit/quickwit-metastore/src/metastore/file_backed/file_backed_index/mod.rs)
- [quickwit/quickwit-metastore/src/metastore/file_backed/mod.rs](quickwit/quickwit-metastore/src/metastore/file_backed/mod.rs)
- [quickwit/quickwit-metastore/src/metastore/mod.rs](quickwit/quickwit-metastore/src/metastore/mod.rs)
- [quickwit/quickwit-metastore/src/metastore/postgres/metastore.rs](quickwit/quickwit-metastore/src/metastore/postgres/metastore.rs)
- [quickwit/quickwit-metastore/src/tests/index.rs](quickwit/quickwit-metastore/src/tests/index.rs)
- [quickwit/quickwit-metastore/src/tests/mod.rs](quickwit/quickwit-metastore/src/tests/mod.rs)
- [quickwit/quickwit-proto/protos/quickwit/metastore.proto](quickwit/quickwit-proto/protos/quickwit/metastore.proto)
- [quickwit/quickwit-proto/src/codegen/quickwit/quickwit.metastore.rs](quickwit/quickwit-proto/src/codegen/quickwit/quickwit.metastore.rs)

</details>



## Purpose and Scope

The Metastore Service is the **source of truth** for all metadata in a Quickwit cluster. It persists and manages:

- **Index definitions**: schemas, mappings, indexing settings, retention policies [quickwit-proto/src/codegen/quickwit/quickwit.metastore.rs:7-38]()
- **Split metadata**: split IDs, time ranges, file sizes, deletion status [quickwit-metastore/src/split_metadata.rs:58-69]()
- **Shard state**: shard assignments, positions, and lifecycle for IngestV2 [quickwit-proto/src/ingest.proto:31-60]()
- **Source configurations**: Kafka, Kinesis, file-based, and other ingestion sources [quickwit-proto/protos/quickwit/metastore.proto:22-40]()
- **Index templates**: reusable index configuration templates [quickwit-config/src/metastore_config.rs:28-29]()

This page covers the metastore service architecture, backends, access patterns, and integration with other services.

---

## Architecture Overview

### Metastore in the System

```mermaid
graph TB
    subgraph "Core Services"
        CP["ControlPlaneService"]
        Indexer["IndexingService"]
        Searcher["SearchService"]
        Janitor["JanitorService"]
    end
    
    subgraph "Metastore Service Layer"
        MSServer["MetastoreServiceClient<br/>(Server Instance)"]
        MSClient["MetastoreServiceClient<br/>(Client Instance)"]
        CPMetastore["ControlPlaneMetastore<br/>Proxy Layer"]
    end
    
    subgraph "Backends"
        PostgresBackend["PostgresqlMetastore"]
        FileBackend["FileBackedMetastore"]
    end
    
    subgraph "Storage Layer"
        PostgresDB[(PostgreSQL Database)]
        ObjectStorage[("Object Storage<br/>(S3/GCS/Azure)")]
    end
    
    CP --> CPMetastore
    Indexer --> MSClient
    Searcher --> MSClient
    Janitor --> MSClient
    
    CPMetastore --> CP
    CPMetastore --> MSClient
    
    MSClient -.gRPC.-> MSServer
    MSClient --> PostgresBackend
    MSClient --> FileBackend
    
    MSServer --> PostgresBackend
    MSServer --> FileBackend
    
    PostgresBackend --> PostgresDB
    FileBackend --> ObjectStorage
```

**Sources**: [quickwit-metastore/src/metastore/control_plane_metastore.rs:46-49](), [quickwit-metastore/src/metastore/postgres/metastore.rs:94-97](), [quickwit-metastore/src/metastore/file_backed/mod.rs:118-125]()

---

## Metastore Backends

Quickwit supports two metastore backends, selected via the `metastore_uri` configuration parameter.

### PostgreSQL Backend

The PostgreSQL backend provides **strong consistency** and **transactional semantics**, making it the recommended choice for production deployments.

**Key characteristics**:
- ACID transactions for metadata operations [quickwit-metastore/src/metastore/postgres/metastore.rs:59-60]()
- Connection pooling via `sqlx` and a `TrackedPool` [quickwit-metastore/src/metastore/postgres/metastore.rs:96-97]()
- Schema migrations handled automatically on startup [quickwit-metastore/src/metastore/postgres/metastore.rs:140-140]()

**Implementation Detail**: It uses `sea-query` to build SQL queries dynamically and `sqlx` for execution [quickwit-metastore/src/metastore/postgres/metastore.rs:57-59]().

**Sources**: [quickwit-metastore/src/metastore/postgres/metastore.rs:92-148]()

### File-Based Backend

The file-based backend stores metadata as JSON files in object storage. It is suitable for development, testing, and single-node environments [quickwit-metastore/src/metastore/file_backed/mod.rs:146-150]().

**Key characteristics**:
- Stores index-specific metadata in separate files [quickwit-metastore/src/metastore/file_backed/mod.rs:118-120]().
- Uses a `manifest.json` to track index IDs and statuses [quickwit-metastore/src/metastore/file_backed/mod.rs:77-77]().
- **Eventual consistency**: Readers poll for changes if not the primary writer [quickwit-metastore/src/metastore/file_backed/mod.rs:150-153]().

**Sources**: [quickwit-metastore/src/metastore/file_backed/mod.rs:118-153](), [quickwit-metastore/src/metastore/file_backed/file_backed_index/mod.rs:85-111]()

---

## Service Architecture

### Metastore Service Trait

All backends implement the `MetastoreService` trait, which defines the RPC interface for metadata operations [quickwit-proto/protos/quickwit/metastore.proto:88-210]().

| Method | Entity | Purpose |
|--------|--------|---------|
| `CreateIndex` | Index | Creates a new index in the metastore [quickwit-proto/protos/quickwit/metastore.proto:93-93]() |
| `StageSplits` | Split | Registers splits in `Staged` state before upload [quickwit-proto/protos/quickwit/metastore.proto:117-117]() |
| `PublishSplits` | Split | Moves splits to `Published` state, making them searchable [quickwit-proto/protos/quickwit/metastore.proto:120-120]() |
| `OpenShards` | Shard | Opens new shards for IngestV2 [quickwit-proto/protos/quickwit/metastore.proto:164-164]() |
| `CreateDeleteTask` | DeleteTask | Records a delete query to be applied to splits [quickwit-proto/protos/quickwit/metastore.proto:147-147]() |

**Sources**: [quickwit-proto/protos/quickwit/metastore.proto:88-210]()

---

## Metadata Model

### Split Lifecycle

Splits transition through states to ensure atomicity and consistency during ingestion and garbage collection [quickwit-proto/protos/quickwit/metastore.proto:50-68]().

```mermaid
stateDiagram-v2
    [*] --> Staged: StageSplits
    Staged --> Published: PublishSplits
    Published --> MarkedForDeletion: MarkSplitsForDeletion
    MarkedForDeletion --> [*]: DeleteSplits
```

- **Staged**: The split is being uploaded. It is not yet searchable [quickwit-proto/protos/quickwit/metastore.proto:51-52]().
- **Published**: Upload is complete. The split is now visible to searchers [quickwit-proto/protos/quickwit/metastore.proto:53-54]().
- **MarkedForDeletion**: The split is no longer needed (e.g., after a merge or retention expiry) and is awaiting file deletion [quickwit-proto/protos/quickwit/metastore.proto:55-56]().

**Sources**: [quickwit-proto/protos/quickwit/metastore.proto:50-68](), [quickwit-metastore/src/split_metadata.rs:50-56]()

### Shard Management (IngestV2)

The metastore manages the state of shards used by the Ingest service. It tracks the `leader_id`, `follower_id`, and `publish_position_inclusive` [quickwit-metastore/src/metastore/file_backed/file_backed_index/mod.rs:133-144]().

**Key Functions**:
- `AcquireShards`: Used by indexers to lock shards for publishing [quickwit-proto/protos/quickwit/metastore.proto:166-170]().
- `PruneShards`: Garbage collects metadata for shards that have been fully indexed [quickwit-proto/protos/quickwit/metastore.proto:178-178]().

**Sources**: [quickwit-proto/protos/quickwit/metastore.proto:158-180](), [quickwit-metastore/src/metastore/file_backed/file_backed_index/shards.rs]()

---

## Control Plane Integration

### ControlPlaneMetastore Proxy

The `ControlPlaneMetastore` acts as a proxy that routes specific write operations through the Control Plane while sending reads and split updates directly to the underlying metastore [quickwit-metastore/src/metastore/control_plane_metastore.rs:43-49]().

**Coordinated Operations (via Control Plane)**:
- `create_index`, `update_index`, `delete_index` [quickwit-metastore/src/metastore/control_plane_metastore.rs:82-101]()
- `add_source`, `update_source`, `delete_source` [quickwit-metastore/src/metastore/control_plane_metastore.rs:103-121]()

**Direct Operations (via Metastore)**:
- `index_metadata`, `list_splits` [quickwit-metastore/src/metastore/control_plane_metastore.rs:131-168]()
- `stage_splits`, `publish_splits` [quickwit-metastore/src/metastore/control_plane_metastore.rs:152-161]()

**Sources**: [quickwit-metastore/src/metastore/control_plane_metastore.rs:71-195]()

---

## Checkpoint System

The metastore tracks ingestion progress via checkpoints. An `IndexCheckpoint` is a map of `SourceId` to `SourceCheckpoint`, which in turn maps `PartitionId` to a `Position` [quickwit-metastore/src/checkpoint.rs:89-93]().

```mermaid
classDiagram
    class IndexCheckpoint {
        +BTreeMap~SourceId, SourceCheckpoint~ per_source
        +try_apply_delta(IndexCheckpointDelta)
    }
    class SourceCheckpoint {
        +BTreeMap~PartitionId, Position~ per_partition
    }
    class PartitionId {
        +Arc~String~ id
    }
    class Position {
        <<enumeration>>
        Beginning
        End
        Offset(u64)
    }
    IndexCheckpoint *-- SourceCheckpoint
    SourceCheckpoint *-- PartitionId
    SourceCheckpoint *-- Position
```

**Sources**: [quickwit-metastore/src/checkpoint.rs:31-172](), [quickwit-proto/src/types.rs]()

---

## Data Structures and Serialization

### IndexMetadata

The `IndexMetadata` struct is the primary container for index-level information. It is serialized to JSON for storage in the metastore [quickwit-proto/src/codegen/quickwit/quickwit.metastore.rs:19-19]().

**Key Fields**:
- `index_uid`: Unique identifier containing the index ID and a ULID [quickwit-proto/src/codegen/quickwit/quickwit.metastore.rs:17-17]().
- `index_config`: Contains `doc_mapping`, `indexing_settings`, and `retention_policy` [quickwit-config/src/index_config/mod.rs]().
- `checkpoint`: The current `IndexCheckpoint` for all sources [quickwit-metastore/src/metastore/index_metadata/mod.rs]().

**Sources**: [quickwit-metastore/src/metastore/index_metadata/mod.rs](), [quickwit-proto/src/codegen/quickwit/quickwit.metastore.rs:7-20]()

---

# Page: Storage System

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quickwit/quickwit-common/src/uri.rs](quickwit/quickwit-common/src/uri.rs)
- [quickwit/quickwit-directories/Cargo.toml](quickwit/quickwit-directories/Cargo.toml)
- [quickwit/quickwit-directories/src/bundle_directory.rs](quickwit/quickwit-directories/src/bundle_directory.rs)
- [quickwit/quickwit-directories/src/caching_directory.rs](quickwit/quickwit-directories/src/caching_directory.rs)
- [quickwit/quickwit-directories/src/hot_directory.rs](quickwit/quickwit-directories/src/hot_directory.rs)
- [quickwit/quickwit-metastore/src/metastore_resolver.rs](quickwit/quickwit-metastore/src/metastore_resolver.rs)
- [quickwit/quickwit-storage/Cargo.toml](quickwit/quickwit-storage/Cargo.toml)
- [quickwit/quickwit-storage/src/bundle_storage.rs](quickwit/quickwit-storage/src/bundle_storage.rs)
- [quickwit/quickwit-storage/src/cache/byte_range_cache.rs](quickwit/quickwit-storage/src/cache/byte_range_cache.rs)
- [quickwit/quickwit-storage/src/cache/storage_with_cache.rs](quickwit/quickwit-storage/src/cache/storage_with_cache.rs)
- [quickwit/quickwit-storage/src/debouncer.rs](quickwit/quickwit-storage/src/debouncer.rs)
- [quickwit/quickwit-storage/src/lib.rs](quickwit/quickwit-storage/src/lib.rs)
- [quickwit/quickwit-storage/src/local_file_storage.rs](quickwit/quickwit-storage/src/local_file_storage.rs)
- [quickwit/quickwit-storage/src/object_storage/azure_blob_storage.rs](quickwit/quickwit-storage/src/object_storage/azure_blob_storage.rs)
- [quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs](quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs)
- [quickwit/quickwit-storage/src/opendal_storage/base.rs](quickwit/quickwit-storage/src/opendal_storage/base.rs)
- [quickwit/quickwit-storage/src/prefix_storage.rs](quickwit/quickwit-storage/src/prefix_storage.rs)
- [quickwit/quickwit-storage/src/ram_storage.rs](quickwit/quickwit-storage/src/ram_storage.rs)
- [quickwit/quickwit-storage/src/split.rs](quickwit/quickwit-storage/src/split.rs)
- [quickwit/quickwit-storage/src/stable_deref_bytes.rs](quickwit/quickwit-storage/src/stable_deref_bytes.rs)
- [quickwit/quickwit-storage/src/storage.rs](quickwit/quickwit-storage/src/storage.rs)
- [quickwit/quickwit-storage/src/storage_resolver.rs](quickwit/quickwit-storage/src/storage_resolver.rs)
- [quickwit/quickwit-storage/tests/azure_storage.rs](quickwit/quickwit-storage/tests/azure_storage.rs)
- [quickwit/quickwit-storage/tests/s3_storage.rs](quickwit/quickwit-storage/tests/s3_storage.rs)

</details>



The Storage System provides a unified abstraction layer for accessing split files stored in cloud object stores (S3, Azure Blob Storage, Google Cloud Storage) and local filesystems. The system decouples compute from storage, allowing stateless services to read immutable split files directly from object storage.

## Architecture Overview

```mermaid
graph TB
    subgraph "Service Layer"
        INDEXER["IndexingService"]
        SEARCHER["SearchServiceImpl"]
        JANITOR["JanitorService"]
        METASTORE["MetastoreServiceClient"]
    end
    
    subgraph "Storage Abstraction Layer"
        RESOLVER["StorageResolver<br/>Arc<HashMap<StorageBackend, Box<dyn StorageFactory>>>"]
        FACTORY["StorageFactory::resolve()"]
        STORAGE["Arc<dyn Storage>"]
        CONFIGS["StorageConfigs"]
    end
    
    subgraph "Storage Implementations"
        S3["S3CompatibleObjectStorage<br/>aws_sdk_s3::Client"]
        AZURE["AzureBlobStorage<br/>azure_storage_blobs"]
        GCS["OpendalStorage<br/>opendal::Operator"]
        FILE["LocalFileStorage<br/>tokio::fs"]
        RAM["RamStorage<br/>HashMap<PathBuf, Bytes>"]
    end
    
    subgraph "Storage Wrappers"
        SPLITCACHE["SplitCache<br/>on-disk caching"]
        BUNDLE["BundleStorage<br/>concatenated files"]
        RETRY["TimeoutAndRetryStorage<br/>exponential backoff"]
        DEBOUNCE["DebouncedStorage<br/>rate limiting"]
    end
    
    subgraph "Cloud Providers"
        S3CLOUD["AWS S3 / MinIO /<br/>DigitalOcean Spaces"]
        AZCLOUD["Azure Blob Storage"]
        GCSCLOUD["Google Cloud Storage"]
        DISK["Local Filesystem"]
    end
    
    INDEXER --> RESOLVER
    SEARCHER --> RESOLVER
    JANITOR --> RESOLVER
    METASTORE --> RESOLVER
    
    RESOLVER --> CONFIGS
    RESOLVER --> FACTORY
    FACTORY --> STORAGE
    
    STORAGE --> S3
    STORAGE --> AZURE
    STORAGE --> GCS
    STORAGE --> FILE
    STORAGE --> RAM
    
    STORAGE --> SPLITCACHE
    SPLITCACHE --> RETRY
    RETRY --> DEBOUNCE
    STORAGE --> BUNDLE
    
    S3 --> S3CLOUD
    AZURE --> AZCLOUD
    GCS --> GCSCLOUD
    FILE --> DISK
```

**Title:** Storage System Architecture with Code Entities

The storage system consists of:
- **StorageResolver**: Thread-safe cache of storage factories that resolve URIs to storage instances [quickwit/quickwit-storage/src/storage_resolver.rs:34-36]().
- **Storage trait**: Core abstraction defining async I/O operations such as `get_slice`, `put`, `delete`, and `bulk_delete` [quickwit/quickwit-storage/src/storage.rs:43-118]().
- **Backend implementations**: Specialized implementations for S3 [quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs:87-96](), Azure [quickwit/quickwit-storage/src/object_storage/azure_blob_storage.rs:79-85](), and GCS via OpenDAL [quickwit/quickwit-storage/src/opendal_storage/base.rs:39-43]().
- **Storage wrappers**: Decorators adding caching [quickwit/quickwit-storage/src/cache/storage_with_cache.rs:35-41](), retry logic [quickwit/quickwit-storage/src/timeout_and_retry_storage.rs:33-38](), and debouncing [quickwit/quickwit-storage/src/debouncer.rs:38-42]().

**Sources:** [quickwit/quickwit-storage/src/storage_resolver.rs](), [quickwit/quickwit-storage/src/storage.rs](), [quickwit/quickwit-storage/src/lib.rs]()

## Storage Configuration

Storage backends are configured through the `StorageConfigs` struct. The `StorageResolver` selects the appropriate backend based on the URI scheme (e.g., `s3://`, `azure://`, `gs://`) [quickwit/quickwit-storage/src/storage_resolver.rs:52-65]().

### Configuration Structure

| Backend | Config Struct | URI Scheme | Default Credentials |
|---------|--------------|------------|---------------------|
| S3 | `S3StorageConfig` | `s3://` | AWS SDK chain / Env [quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs:132-155]() |
| Azure | `AzureStorageConfig` | `azure://` | Account key or Token [quickwit/quickwit-storage/src/object_storage/azure_blob_storage.rs:175-187]() |
| GCS | `GoogleCloudStorageConfig` | `gs://` | ADC (Application Default Credentials) [quickwit/quickwit-storage/src/opendal_storage/google_cloud_storage.rs:65-71]() |
| File | N/A | `file://` | Local filesystem permissions [quickwit/quickwit-storage/src/local_file_storage.rs:61-71]() |
| RAM | N/A | `ram://` | In-memory [quickwit/quickwit-storage/src/ram_storage.rs:40-45]() |

**Sources:** [quickwit/quickwit-storage/src/storage_resolver.rs](), [quickwit/quickwit-common/src/uri.rs:31-40]()

## Storage Resolution and Factory

The `StorageResolver` maintains a map of `StorageBackend` to `StorageFactory`. When `resolve(uri)` is called, it identifies the backend from the URI protocol and delegates to the registered factory [quickwit/quickwit-storage/src/storage_resolver.rs:51-72]().

```mermaid
graph TB
    subgraph "Resolution Process"
        URI["Uri('s3://bucket/path')"]
        RESOLVE["StorageResolver::resolve()"]
        FACTORIES["HashMap<StorageBackend, Box<dyn StorageFactory>>"]
        SCHEME["Uri::protocol()"]
    end
    
    subgraph "Factories"
        S3F["S3CompatibleObjectStorageFactory"]
        AZF["AzureBlobStorageFactory"]
        GCSF["GoogleCloudStorageFactory"]
        FILEF["LocalFileStorageFactory"]
    end
    
    URI --> RESOLVE
    RESOLVE --> SCHEME
    SCHEME --> FACTORIES
    FACTORIES --> S3F
    FACTORIES --> AZF
    FACTORIES --> GCSF
    FACTORIES --> FILEF
```

**Title:** Storage Factory Dispatching

**Sources:** [quickwit/quickwit-storage/src/storage_resolver.rs:44-72](), [quickwit/quickwit-storage/src/storage_factory.rs]()

## Storage Trait

The `Storage` trait is the primary interface for all data operations. It supports both whole-file and partial-file (range) reads, which is critical for search performance on large split files.

| Method | Role | Key Implementations |
|--------|------|---------------------|
| `get_slice` | Fetches a byte range [quickwit/quickwit-storage/src/storage.rs:55]() | S3 (Range header), Azure (Range header), File (Seek + Read) |
| `get_slice_stream` | Returns an `AsyncRead` for a range [quickwit/quickwit-storage/src/storage.rs:61]() | Used for streaming large segments |
| `put` | Uploads data via `PutPayload` [quickwit/quickwit-storage/src/storage.rs:71]() | Supports multi-part upload policies |
| `bulk_delete` | Deletes multiple files [quickwit/quickwit-storage/src/storage.rs:118]() | Optimized for S3 `DeleteObjects` [quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs:617]() |

**Sources:** [quickwit/quickwit-storage/src/storage.rs](), [quickwit/quickwit-storage/src/payload.rs]()

## Backend Implementations

### S3-Compatible Storage
`S3CompatibleObjectStorage` uses the AWS Rust SDK. It supports a `REQUEST_SEMAPHORE` to limit concurrency to avoid overwhelming providers like SeaweedFS or R2 [quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs:62-66](). It also supports a `MultiPartPolicy` to handle large split uploads [quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs:92]().

### Azure Blob Storage
`AzureBlobStorage` uses the `azure_storage_blobs` crate. It implements a specific `multipart_policy` where the target part size is 100MB, matching Azure's block blob limits [quickwit/quickwit-storage/src/object_storage/azure_blob_storage.rs:110-118]().

### Google Cloud Storage (via OpenDAL)
`OpendalStorage` serves as the implementation for GCS. It wraps an OpenDAL `Operator` [quickwit/quickwit-storage/src/opendal_storage/base.rs:41](). This backend leverages OpenDAL's capability to provide a unified writer with chunking support [quickwit/quickwit-storage/src/opendal_storage/base.rs:87-93]().

**Sources:** [quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs](), [quickwit/quickwit-storage/src/object_storage/azure_blob_storage.rs](), [quickwit/quickwit-storage/src/opendal_storage/base.rs]()

## Caching Strategies

Quickwit employs several layers of caching to reduce object storage latency.

### Byte Range Cache
The `ByteRangeCache` (L4) is a request-scoped cache that captures all I/O during the warmup phase of a search request [quickwit/quickwit-storage/src/cache/byte_range_cache.rs:56-62](). It uses a `BTreeMap` of `CacheKey` (tag + range start) to store `OwnedBytes` [quickwit/quickwit-storage/src/cache/byte_range_cache.rs:26-53]().

### Storage Cache Wrapper
The `wrap_storage_with_cache` function allows decorating any `Storage` instance with a `StorageCache` [quickwit/quickwit-storage/src/cache/storage_with_cache.rs:35-41](). This is typically used for the Fast Fields cache (L2).

### Split Cache
The `SplitCache` (L5) provides cluster-wide on-disk caching of entire split files [quickwit/quickwit-storage/src/split_cache.rs]().

**Sources:** [quickwit/quickwit-storage/src/cache/byte_range_cache.rs](), [quickwit/quickwit-storage/src/cache/storage_with_cache.rs](), [quickwit/quickwit-storage/src/split_cache.rs]()

## Bundle Storage

`BundleStorage` is a critical optimization that concatenates multiple Tantivy index files into a single object [quickwit/quickwit-storage/src/bundle_storage.rs](). This reduces the number of GET requests needed to open a split.

- **Structure**: It stores multiple files and a footer containing `BundleStorageFileOffsets` [quickwit/quickwit-storage/src/bundle_storage.rs:63]().
- **Access**: The `BundleDirectory` (in `quickwit-directories`) uses these offsets to provide a virtual filesystem view of the single bundled file.

**Sources:** [quickwit/quickwit-storage/src/bundle_storage.rs](), [quickwit/quickwit-storage/src/lib.rs:27-28]()

## Storage Middleware

Middleware layers wrap the base storage to provide cross-cutting concerns:

1. **TimeoutAndRetryStorage**: Implements exponential backoff and timeout handling [quickwit/quickwit-storage/src/timeout_and_retry_storage.rs:33-38]().
2. **DebouncedStorage**: Uses an `AsyncDebouncer` to prevent redundant concurrent requests for the same resource [quickwit/quickwit-storage/src/debouncer.rs:38-42]().
3. **LocalFileStorage**: Provides a `move_into` and `move_out` capability to safely transition files between external paths and the storage root [quickwit/quickwit-storage/src/local_file_storage.rs:75-87]().

**Sources:** [quickwit/quickwit-storage/src/timeout_and_retry_storage.rs](), [quickwit/quickwit-storage/src/debouncer.rs](), [quickwit/quickwit-storage/src/local_file_storage.rs]()

---

# Page: Cluster Management

# Cluster Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quickwit/quickwit-cluster/Cargo.toml](quickwit/quickwit-cluster/Cargo.toml)
- [quickwit/quickwit-cluster/src/change.rs](quickwit/quickwit-cluster/src/change.rs)
- [quickwit/quickwit-cluster/src/cluster.rs](quickwit/quickwit-cluster/src/cluster.rs)
- [quickwit/quickwit-cluster/src/lib.rs](quickwit/quickwit-cluster/src/lib.rs)
- [quickwit/quickwit-cluster/src/member.rs](quickwit/quickwit-cluster/src/member.rs)
- [quickwit/quickwit-cluster/src/node.rs](quickwit/quickwit-cluster/src/node.rs)
- [quickwit/quickwit-common/src/pubsub.rs](quickwit/quickwit-common/src/pubsub.rs)
- [quickwit/quickwit-common/src/tower/event_listener.rs](quickwit/quickwit-common/src/tower/event_listener.rs)
- [quickwit/quickwit-common/src/tower/mod.rs](quickwit/quickwit-common/src/tower/mod.rs)
- [quickwit/quickwit-common/src/tower/transport.rs](quickwit/quickwit-common/src/tower/transport.rs)
- [quickwit/quickwit-config/src/node_config/mod.rs](quickwit/quickwit-config/src/node_config/mod.rs)
- [quickwit/quickwit-config/src/node_config/serialize.rs](quickwit/quickwit-config/src/node_config/serialize.rs)
- [quickwit/quickwit-control-plane/src/cooldown_map.rs](quickwit/quickwit-control-plane/src/cooldown_map.rs)
- [quickwit/quickwit-control-plane/src/debouncer.rs](quickwit/quickwit-control-plane/src/debouncer.rs)
- [quickwit/quickwit-indexing/src/models/shard_positions.rs](quickwit/quickwit-indexing/src/models/shard_positions.rs)

</details>



## Purpose and Scope

This document explains how Quickwit nodes discover each other, synchronize cluster state, track readiness, and coordinate as a distributed system. It covers the gossip protocol, gRPC-based state synchronization, cluster change detection, and service discovery mechanisms.

For information about how the Control Plane uses cluster information to orchestrate indexing and ingestion, see [Control Plane](#2.4). For node configuration settings, see [Node Configuration](#4.1).

---

## Architecture Overview

Quickwit's cluster management combines two complementary mechanisms for robust node discovery and state synchronization:

1. **Chitchat Gossip Protocol**: Provides eventual consistency for cluster membership and node state via UDP-based peer-to-peer communication.
2. **gRPC State Fetching**: Ensures reliable catch-up and fast convergence by pulling complete state snapshots from peers.

### System Coordination Diagram

```mermaid
graph TB
    subgraph "Node_A [ClusterNode]"
        ClusterA["Cluster (quickwit-cluster/src/cluster.rs)"]
        ChitchatA["Chitchat (UDP Gossip)"]
        GrpcServerA["cluster_grpc_server"]
        NodeStateA["NodeState (Key-Value Store)"]
    end
    
    subgraph "Node_B [ClusterNode]"
        ClusterB["Cluster"]
        ChitchatB["Chitchat (UDP Gossip)"]
        GrpcServerB["cluster_grpc_server"]
        NodeStateB["NodeState (Key-Value Store)"]
    end
    
    subgraph "Node_C [ClusterNode]"
        ClusterC["Cluster"]
        ChitchatC["Chitchat (UDP Gossip)"]
        GrpcServerC["cluster_grpc_server"]
        NodeStateC["NodeState (Key-Value Store)"]
    end
    
    ChitchatA <-->|"UDP Gossip Messages"| ChitchatB
    ChitchatB <-->|"UDP Gossip Messages"| ChitchatC
    ChitchatA <-->|"UDP Gossip Messages"| ChitchatC
    
    ClusterA -.->|"fetch_cluster_state() [gRPC]"| GrpcServerB
    ClusterB -.->|"fetch_cluster_state() [gRPC]"| GrpcServerC
    ClusterC -.->|"fetch_cluster_state() [gRPC]"| GrpcServerA
    
    ClusterA --> NodeStateA
    ClusterB --> NodeStateB
    ClusterC --> NodeStateC
```

**Dual-Protocol Design**
The system uses UDP gossip for continuous, low-overhead state propagation and gRPC for periodic reliable synchronization. This design ensures both performance and correctness.

Sources: [quickwit/quickwit-cluster/src/cluster.rs:60-71](), [quickwit/quickwit-cluster/src/grpc_gossip.rs:39-45](), [quickwit/quickwit-cluster/src/lib.rs:33-33]()

---

## Node Discovery and Membership

### Cluster Initialization

Nodes join a cluster by contacting seed nodes. The `Cluster::join` method initializes Chitchat with peer seeds and establishes the node's identity.

```mermaid
sequenceDiagram
    participant Config as NodeConfig
    participant Cluster as Cluster::join()
    participant Chitchat as spawn_chitchat()
    participant Peers as Seed Nodes
    
    Config->>Cluster: cluster_id, peer_seed_addrs, self_node
    Cluster->>Chitchat: spawn_chitchat(chitchat_config, initial_key_values)
    Chitchat->>Peers: UDP connection
    Chitchat-->>Cluster: ChitchatHandle
    Cluster->>Chitchat: Set initial keys (ENABLED_SERVICES_KEY, GRPC_ADVERTISE_ADDR_KEY)
```

**Key Configuration Parameters**

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `cluster_id` | Unique identifier for the cluster | `"quickwit-default-cluster"` |
| `node_id` | Unique node identifier | Hostname (short) |
| `gossip_interval` | Gossip message frequency | 1s (25ms in tests) |

Sources: [quickwit/quickwit-cluster/src/cluster.rs:111-172](), [quickwit/quickwit-config/src/node_config/serialize.rs:42-50](), [quickwit/quickwit-config/src/node_config/serialize.rs:57-67]()

### Node Identity: ChitchatId and ClusterMember

Each node is uniquely identified by a `ChitchatId`. In the Quickwit abstraction layer, this is encapsulated within `ClusterMember` and `ClusterNode`.

```mermaid
classDiagram
    class ChitchatId {
        +String node_id
        +u64 generation_id
        +SocketAddr gossip_advertise_addr
    }
    
    class ClusterMember {
        +NodeId node_id
        +GenerationId generation_id
        +HashSet~QuickwitService~ enabled_services
        +SocketAddr grpc_advertise_addr
        +bool is_ready
    }
    
    class ClusterNode {
        +inner: Arc~InnerNode~
        +chitchat_id() ChitchatId
        +channel() Channel
        +is_ready() bool
    }
    
    ChitchatId --> ClusterMember : identifies
    ClusterMember --> ClusterNode : converted to
```

Sources: [quickwit/quickwit-cluster/src/member.rs:98-128](), [quickwit/quickwit-cluster/src/node.rs:29-59]()

### Gossip Protocol and Counting Transport

Quickwit implements a custom `CountingUdpTransport` to wrap Chitchat's UDP communication, enabling detailed metrics on gossip traffic.

Sources: [quickwit/quickwit-cluster/src/lib.rs:73-122]()

---

## Node State Management

### NodeState Key-Value Store

Each node maintains a key-value store in Chitchat that is gossiped to all peers.

**Standard Keys:**

| Key | Purpose |
|-----|---------|
| `enabled_services` | Comma-separated list of services (searcher, indexer, etc.) |
| `grpc_advertise_addr` | gRPC endpoint for inter-node communication |
| `readiness` | `"READY"` or `"NOT_READY"` status |
| `availability_zone` | Optional AZ identifier |
| `indexing_cpu_capacity` | CPU capacity for indexing (millicores) |
| `indexer.task:{ulid}` | Active indexing task identifier |

Sources: [quickwit/quickwit-cluster/src/member.rs:32-43](), [quickwit/quickwit-cluster/src/cluster.rs:57-57]()

### Shard Position Tracking

The `ShardPositionsService` is a specialized actor that listens to cluster updates to track the latest published positions of ingest shards across the cluster.

1. It subscribes to Chitchat keys prefixed with `indexer.shard_positions:`.
2. It parses these updates into `ClusterShardPositionsUpdate` messages.
3. It maintains a local map `shard_positions_per_source` to keep track of progress.

Sources: [quickwit/quickwit-indexing/src/models/shard_positions.rs:31-105](), [quickwit/quickwit-indexing/src/models/shard_positions.rs:132-177]()

---

## Readiness and Change Streams

### Readiness Tracking

Nodes signal their ability to serve requests via the `READINESS_KEY`.
- **`NOT_READY`**: Node is initializing.
- **`READY`**: Node is fully operational.

Sources: [quickwit/quickwit-cluster/src/member.rs:37-39]()

### Cluster Change Streams

The cluster emits `ClusterChange` events when the set of **ready nodes** changes. These events are consumed by internal services (like the Control Plane) to update their views of the cluster.

```mermaid
classDiagram
    class ClusterChange {
        <<enum>>
        Add(ClusterNode)
        Update(ClusterNode, ClusterNode)
        Remove(ClusterNode)
    }
    
    class ClusterChangeStream {
        +poll_next()
    }
    
    ClusterChangeStream --> ClusterChange : yields
```

**Change Detection logic:**
The `compute_cluster_change_events` function compares the `previous_node_states` and `new_node_states` to determine if a node joined, left, or updated its readiness/tasks.

Sources: [quickwit/quickwit-cluster/src/change.rs:36-43](), [quickwit/quickwit-cluster/src/change.rs:74-134]()

---

## Service Discovery and gRPC Channels

Quickwit uses `make_channel` to create gRPC connections to other nodes. These channels are often "warmed up" immediately after a node is detected as `READY` to minimize initial request latency.

**Channel Configuration:**
- **Keep-Alive**: Configurable interval and timeout via `KeepAliveConfig`.
- **TLS**: Supported via `TlsConfig` with CA, cert, and key paths.
- **Message Size**: Defaults to 20MiB.

Sources: [quickwit/quickwit-common/src/tower/transport.rs:208-241](), [quickwit/quickwit-config/src/node_config/mod.rs:59-68](), [quickwit/quickwit-cluster/src/change.rs:197-197]()

### Debouncing Cluster Events

In the Control Plane, cluster events are often debounced using the `Debouncer` helper to avoid rapid re-orchestration during cluster instability.

Sources: [quickwit/quickwit-control-plane/src/debouncer.rs:33-125]()

---

# Page: Document Processing

# Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/updating-mapper.md](docs/reference/updating-mapper.md)
- [quickwit/quickwit-common/src/path_hasher.rs](quickwit/quickwit-common/src/path_hasher.rs)
- [quickwit/quickwit-config/src/index_config/serialize.rs](quickwit/quickwit-config/src/index_config/serialize.rs)
- [quickwit/quickwit-doc-mapper/Cargo.toml](quickwit/quickwit-doc-mapper/Cargo.toml)
- [quickwit/quickwit-doc-mapper/src/doc_mapper/doc_mapper_impl.rs](quickwit/quickwit-doc-mapper/src/doc_mapper/doc_mapper_impl.rs)
- [quickwit/quickwit-doc-mapper/src/doc_mapper/field_mapping_entry.rs](quickwit/quickwit-doc-mapper/src/doc_mapper/field_mapping_entry.rs)
- [quickwit/quickwit-doc-mapper/src/doc_mapper/field_presence.rs](quickwit/quickwit-doc-mapper/src/doc_mapper/field_presence.rs)
- [quickwit/quickwit-doc-mapper/src/doc_mapper/mapping_tree.rs](quickwit/quickwit-doc-mapper/src/doc_mapper/mapping_tree.rs)
- [quickwit/quickwit-doc-mapper/src/doc_mapper/mod.rs](quickwit/quickwit-doc-mapper/src/doc_mapper/mod.rs)
- [quickwit/quickwit-doc-mapper/src/doc_mapper/tantivy_val_to_json.rs](quickwit/quickwit-doc-mapper/src/doc_mapper/tantivy_val_to_json.rs)
- [quickwit/quickwit-doc-mapper/src/doc_mapper/tokenizer_entry.rs](quickwit/quickwit-doc-mapper/src/doc_mapper/tokenizer_entry.rs)
- [quickwit/quickwit-doc-mapper/src/lib.rs](quickwit/quickwit-doc-mapper/src/lib.rs)
- [quickwit/quickwit-doc-mapper/src/query_builder.rs](quickwit/quickwit-doc-mapper/src/query_builder.rs)
- [quickwit/quickwit-doc-mapper/src/tag_pruning.rs](quickwit/quickwit-doc-mapper/src/tag_pruning.rs)
- [quickwit/quickwit-metastore/src/metastore/index_metadata/mod.rs](quickwit/quickwit-metastore/src/metastore/index_metadata/mod.rs)
- [quickwit/quickwit-query/Cargo.toml](quickwit/quickwit-query/Cargo.toml)
- [quickwit/quickwit-query/src/lib.rs](quickwit/quickwit-query/src/lib.rs)
- [quickwit/quickwit-query/src/query_ast/mod.rs](quickwit/quickwit-query/src/query_ast/mod.rs)
- [quickwit/quickwit-query/src/query_ast/visitor.rs](quickwit/quickwit-query/src/query_ast/visitor.rs)
- [quickwit/quickwit-query/src/query_ast/wildcard_query.rs](quickwit/quickwit-query/src/query_ast/wildcard_query.rs)
- [quickwit/quickwit-query/src/tokenizers/mod.rs](quickwit/quickwit-query/src/tokenizers/mod.rs)
- [quickwit/quickwit-query/src/tokenizers/tokenizer_manager.rs](quickwit/quickwit-query/src/tokenizers/tokenizer_manager.rs)
- [quickwit/rest-api-tests/scenarii/concat_fields/0001_concat_field.yaml](quickwit/rest-api-tests/scenarii/concat_fields/0001_concat_field.yaml)
- [quickwit/rest-api-tests/scenarii/concat_fields/_ctx.yaml](quickwit/rest-api-tests/scenarii/concat_fields/_ctx.yaml)
- [quickwit/rest-api-tests/scenarii/concat_fields/_setup.quickwit.yaml](quickwit/rest-api-tests/scenarii/concat_fields/_setup.quickwit.yaml)
- [quickwit/rest-api-tests/scenarii/concat_fields/_teardown.quickwit.yaml](quickwit/rest-api-tests/scenarii/concat_fields/_teardown.quickwit.yaml)
- [quickwit/rest-api-tests/scenarii/es_compatibility/0011-exists-query.yaml](quickwit/rest-api-tests/scenarii/es_compatibility/0011-exists-query.yaml)

</details>



This page details how Quickwit transforms raw documents into searchable Tantivy documents. The document processing pipeline consists of:

1.  **DocProcessor Actor**: Parses and validates raw bytes into JSON documents.
2.  **Input Format Handling**: Supports JSON, OTLP (logs/traces), and plain text.
3.  **VRL Transformations** (optional): Applies Vector Remap Language scripts to transform documents.
4.  **DocMapper**: Maps JSON documents to the Tantivy schema with field type validation and tokenization.
5.  **Error Tracking**: Categorizes and counts processing errors with metrics.

For the full indexing pipeline that orchestrates document processing, see **Indexing Service (2.2)**.

## Document Processing Pipeline

The `DocProcessor` actor sits between the source actor and the indexer actor in the indexing pipeline. It receives raw document batches, processes them according to the index configuration, and forwards valid documents to the indexer.

### DocProcessor Architecture

```mermaid
graph TB
    SourceActor["Source Actor"]
    
    subgraph "DocProcessor Actor"
        RawDocBatch["RawDocBatch<br/>(Vec&lt;Bytes&gt;)"]
        
        InputFormat["input_format:<br/>SourceInputFormat"]
        
        ParseRaw["parse_raw_doc()"]
        
        VRLTransform["VRL Transform<br/>(optional)"]
        
        ProcessJson["process_json_doc()"]
        
        DocMapper["DocMapper:<br/>Arc&lt;DocMapper&gt;"]
        
        ExtractTimestamp["extract_timestamp()"]
        
        Counters["DocProcessorCounters:<br/>valid, errors by type"]
    end
    
    IndexerActor["Indexer Actor"]
    
    ProcessedDocBatch["ProcessedDocBatch<br/>(Vec&lt;ProcessedDoc&gt;)"]
    
    SourceActor --> RawDocBatch
    RawDocBatch --> ParseRaw
    ParseRaw --> InputFormat
    
    InputFormat --> VRLTransform
    VRLTransform --> ProcessJson
    
    ProcessJson --> DocMapper
    DocMapper --> ExtractTimestamp
    
    ExtractTimestamp --> ProcessedDocBatch
    ProcessedDocBatch --> IndexerActor
    
    ProcessJson -.records.-> Counters
```

Sources: `quickwit-indexing/src/actors/doc_processor.rs` (Implementation of `DocProcessor` logic).

## DocMapper Architecture

The `DocMapper` is built from an index configuration and encapsulates the schema definition, field mappings, and tokenization rules. It is the core component responsible for translating between the "Natural Language Space" (JSON fields) and "Code Entity Space" (Tantivy `Field` and `Term`).

### DocMapper Core Components

The `DocMapper` structure contains the mapping tree and various settings derived from the `IndexConfig`.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Schema** | `tantivy::schema::Schema` | The underlying Tantivy schema. |
| **Field Mappings** | `HashMap<String, FieldMappingEntry>` | Maps field names to their specific indexing options. |
| **Tokenizer Manager** | `quickwit_query::tokenizers::TokenizerManager` | Manages named tokenizers used during indexing and search. |
| **Timestamp Field** | `Option<tantivy::schema::Field>` | The field used for time-based pruning and partitioning. |
| **Routing Expression** | `Option<quickwit_doc_mapper::RoutingExpr>` | Expression used to route documents to specific shards or partitions. |

Sources: [quickwit/quickwit-doc-mapper/src/doc_mapper/mod.rs:30-111](), [quickwit/quickwit-doc-mapper/src/doc_mapper/doc_mapper_impl.rs:1-100]()

### Mapping Natural Language Fields to Code Entities

This diagram bridges user-defined JSON fields to the internal Tantivy representation.

```mermaid
graph TD
    JSON["JSON Document"] -->|doc_from_json_obj| DM["DocMapper"]
    DM -->|lookup| MTree["MappingTree"]
    MTree -->|Field Name| FME["FieldMappingEntry"]
    FME -->|type| FMT["FieldMappingType"]
    
    subgraph "Tantivy Space"
        FMT -->|maps to| TF["tantivy::schema::Field"]
        FMT -->|defines| TFT["tantivy::schema::FieldType"]
    end

    subgraph "Query Space"
        QB["query_builder.rs"] -->|build_query| TA["Tantivy Query"]
        QB -->|uses| TM["TokenizerManager"]
    end
```

Sources: [quickwit/quickwit-doc-mapper/src/doc_mapper/field_mapping_entry.rs:47-52](), [quickwit/quickwit-doc-mapper/src/query_builder.rs:158-162]()

## Field Type System

Quickwit supports a rich set of field types defined in `FieldMappingType`. Each type specifies how the data is stored (doc store), indexed (inverted index), and whether it is available as a fast field (columnar storage).

### Supported Field Types

| Quickwit Type | Code Entity | Features |
| :--- | :--- | :--- |
| `text` | `QuickwitTextOptions` | Full-text search, configurable tokenizers. |
| `datetime` | `QuickwitDateTimeOptions` | Precision (secs/ms), multiple input formats. |
| `json` | `QuickwitJsonOptions` | Dynamic nested indexing, dot expansion. |
| `bytes` | `QuickwitBytesOptions` | Base64/Hex encoding support. |
| `numeric` | `QuickwitNumericOptions` | `i64`, `u64`, `f64` support. |
| `bool` | `QuickwitBoolOptions` | Boolean indexing and fast fields. |

Sources: [quickwit/quickwit-doc-mapper/src/doc_mapper/field_mapping_entry.rs:83-175](), [quickwit/quickwit-doc-mapper/src/doc_mapper/field_mapping_type.rs:1-50]()

### Field Type Mapping Logic
The transformation from JSON values to Tantivy values happens in `doc_from_json_obj`. For example, a `datetime` field uses `QuickwitDateTimeOptions` to parse various input formats (RFC3339, Unix timestamp) into a Tantivy `DateTime` object.

Sources: [quickwit/quickwit-doc-mapper/src/doc_mapper/doc_mapper_impl.rs:575-650]()

## Tokenization and Normalization

Quickwit uses a `TokenizerManager` to handle text analysis. Tokenizers are used both at index time (to create terms) and at search time (to analyze queries).

### Default Tokenizers
Quickwit registers several default tokenizers in `create_default_quickwit_tokenizer_manager`:

*   `raw`: No transformation, limits length to 255. [quickwit/quickwit-query/src/tokenizers/mod.rs:36-39]()
*   `default`: `SimpleTokenizer` + `LowerCaser` + `RemoveLongFilter`. [quickwit/quickwit-query/src/tokenizers/mod.rs:53-57]()
*   `source_code_default`: Uses `CodeTokenizer` for camelCase and snake_case splitting. [quickwit/quickwit-query/src/tokenizers/mod.rs:65-73]()

### Tokenizer Flow

```mermaid
graph LR
    Input["Raw String"] -->|TextAnalyzer| T["Tokenizer"]
    T -->|Stream| F1["Filter (e.g. LowerCaser)"]
    F1 -->|Stream| F2["Filter (e.g. RemoveLongFilter)"]
    F2 -->|Tokens| Output["Term Dictionary"]
```

Sources: [quickwit/quickwit-query/src/tokenizers/mod.rs:33-84]()

## Query Building and Warmup

The `query_builder.rs` module is responsible for converting a `QueryAst` into a Tantivy `Query`. It also calculates `WarmupInfo`, which tells the searcher which fields or terms to load into memory before executing the query.

### WarmupInfo Logic
The system visits the `QueryAst` to identify fields that require "warming":
*   **Fast Fields**: Identified by `TermSearchOnColumnar` and `ExistsQueryFastFields`. [quickwit/quickwit-doc-mapper/src/query_builder.rs:51-155]()
*   **Term Dictionaries**: Fields involved in term or range queries.

### Query Building Diagram

```mermaid
graph TD
    QA["QueryAst"] -->|build_query| BTAC["BuildTantivyAstContext"]
    BTAC -->|Schema| TS["Tantivy Schema"]
    BTAC -->|TokenizerManager| TM["TokenizerManager"]
    
    subgraph "Visitors"
        RQF["RangeQueryFields"]
        TSOC["TermSearchOnColumnar"]
        EQFF["ExistsQueryFastFields"]
    end
    
    QA --> RQF
    QA --> TSOC
    QA --> EQFF
    
    RQF & TSOC & EQFF -->|Collect| WI["WarmupInfo"]
    QA -->|Transform| TQ["Tantivy Query"]
```

Sources: [quickwit/quickwit-doc-mapper/src/query_builder.rs:158-196]()

## Document Mapping Updates

Quickwit allows updating the `DocMapping` of an index. However, certain changes are restricted to ensure compatibility with existing data.

### Validation Pipeline for Updates
When an index configuration is updated, `load_index_config_update` ensures:
1.  `index_id` and `index_uri` remain unchanged. [quickwit/quickwit-config/src/index_config/serialize.rs:80-91]()
2.  `prepare_doc_mapping_update` is called to merge new field mappings with existing ones. [quickwit/quickwit-config/src/index_config/serialize.rs:92-96]()

### Update Rules
*   New fields can be added.
*   Existing fields generally cannot change their `type` or `fast` status if they have already been indexed in existing splits.
*   The `doc_mapping_uid` is updated to track the version of the schema used for a particular split. [quickwit/quickwit-config/src/index_config/serialize.rs:154-167]()

Sources: [quickwit/quickwit-config/src/index_config/serialize.rs:69-100](), [quickwit/quickwit-metastore/src/metastore/index_metadata/mod.rs:102-136]()

---

# Page: API Gateway

# API Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-3rdparty.csv](LICENSE-3rdparty.csv)
- [quickwit/Cargo.lock](quickwit/Cargo.lock)
- [quickwit/Cargo.toml](quickwit/Cargo.toml)
- [quickwit/quickwit-cli/Cargo.toml](quickwit/quickwit-cli/Cargo.toml)
- [quickwit/quickwit-cli/src/logger.rs](quickwit/quickwit-cli/src/logger.rs)
- [quickwit/quickwit-indexing/src/models/processed_doc.rs](quickwit/quickwit-indexing/src/models/processed_doc.rs)
- [quickwit/quickwit-indexing/src/models/raw_doc_batch.rs](quickwit/quickwit-indexing/src/models/raw_doc_batch.rs)
- [quickwit/quickwit-serve/Cargo.toml](quickwit/quickwit-serve/Cargo.toml)
- [quickwit/quickwit-serve/src/decompression.rs](quickwit/quickwit-serve/src/decompression.rs)
- [quickwit/quickwit-serve/src/developer_api/mod.rs](quickwit/quickwit-serve/src/developer_api/mod.rs)
- [quickwit/quickwit-serve/src/developer_api/pprof.rs](quickwit/quickwit-serve/src/developer_api/pprof.rs)
- [quickwit/quickwit-serve/src/developer_api/pprof_disabled.rs](quickwit/quickwit-serve/src/developer_api/pprof_disabled.rs)
- [quickwit/quickwit-serve/src/grpc.rs](quickwit/quickwit-serve/src/grpc.rs)
- [quickwit/quickwit-serve/src/lib.rs](quickwit/quickwit-serve/src/lib.rs)
- [quickwit/quickwit-serve/src/openapi.rs](quickwit/quickwit-serve/src/openapi.rs)
- [quickwit/quickwit-serve/src/rest.rs](quickwit/quickwit-serve/src/rest.rs)

</details>



The API Gateway (`quickwit-serve`) is the unified entry point for all client interactions with Quickwit. It exposes both REST and gRPC interfaces, handles request routing to backend services, applies middleware layers for cross-cutting concerns (compression, CORS, rate limiting, metrics), and manages service discovery and health checking.

For information about specific API endpoints and their behavior, see REST API [#3.1](), Elasticsearch API Compatibility [#3.2](), and gRPC Services [#3.4](). For cluster service discovery mechanisms, see Cluster Management [#2.7]().

## Architecture Overview

The API Gateway is implemented in the `quickwit-serve` crate and serves as the facade for the entire Quickwit system. It routes requests to appropriate backend services based on the requested operation and maintains connections to all enabled services in the cluster.

**API Gateway Service Architecture**

```mermaid
graph TB
    subgraph "External Clients"
        HTTPClient["HTTP/REST Clients"]
        GRPCClient["gRPC Clients"]
        Browser["Web Browser (UI)"]
    end
    
    subgraph "quickwit-serve (API Gateway)"
        RestServer["REST Server<br/>start_rest_server()"]
        GrpcServer["gRPC Server<br/>start_grpc_server()"]
        QuickwitServices["QuickwitServices<br/>Service Registry"]
    end
    
    subgraph "Middleware Stack"
        Compression["CompressionLayer<br/>gzip, zstd"]
        CORS["CorsLayer<br/>build_cors()"]
        Metrics["GrpcMetricsLayer"]
        LoadShed["LoadShedLayer"]
        RateLimit["RateLimitLayer"]
    end
    
    subgraph "Backend Services"
        Searcher["SearchService"]
        Indexer["IndexingService"]
        Metastore["MetastoreServiceClient"]
        ControlPlane["ControlPlaneServiceClient"]
        IngestRouter["IngestRouterServiceClient"]
        Ingester["IngesterServiceClient"]
    end
    
    HTTPClient --> RestServer
    GRPCClient --> GrpcServer
    Browser --> RestServer
    
    RestServer --> Compression
    RestServer --> CORS
    Compression --> QuickwitServices
    CORS --> QuickwitServices
    
    GrpcServer --> Metrics
    GrpcServer --> LoadShed
    Metrics --> QuickwitServices
    LoadShed --> QuickwitServices
    
    QuickwitServices --> Searcher
    QuickwitServices --> Indexer
    QuickwitServices --> Metastore
    QuickwitServices --> ControlPlane
    QuickwitServices --> IngestRouter
    QuickwitServices --> Ingester
```

Sources: [quickwit/quickwit-serve/src/lib.rs:179-222](), [quickwit/quickwit-serve/src/rest.rs:129-277](), [quickwit/quickwit-serve/src/grpc.rs:45-263]()

## REST API Server

The REST API server is built on the `warp` framework and provides HTTP/1.1 and HTTP/2 support with optional TLS. It exposes endpoints under the `/api/v1/*` path prefix along with health checks, metrics, and UI routes.

**REST API Route Structure**

```mermaid
graph TB
    RootPath["/"]
    
    subgraph "API Routes (/api/v1)"
        ClusterRoutes["cluster_handler<br/>/cluster"]
        NodeInfo["node_info_handler<br/>/node/info"]
        IndexMgmt["index_management_handlers<br/>/indexes/*"]
        SearchRoutes["search_routes<br/>/indexes/*/search"]
        IngestRoutes["ingest_api_handlers<br/>/indexes/*/ingest"]
        IndexingStatus["indexing_get_handler<br/>/indexing/status"]
        DeleteTasks["delete_task_api_handlers<br/>/indexes/*/delete-tasks"]
        Templates["index_template_api_handlers<br/>/templates"]
        ElasticAPI["elastic_api_handlers<br/>/_elastic/*"]
        OtlpAPI["otlp_ingest_api_handlers<br/>/otlp/*"]
        JaegerAPI["jaeger_api_handlers<br/>/jaeger/*"]
    end
    
    subgraph "System Routes"
        HealthRoutes["health_check_handlers<br/>/health/*"]
        MetricsRoute["metrics_handler<br/>/metrics"]
        OpenAPIDoc["openapi.json<br/>/openapi.json"]
        UIHandler["ui_handler<br/>/ui/*"]
        DevAPI["developer_api_routes<br/>/api/developer/*"]
    end
    
    RootPath --> ClusterRoutes
    RootPath --> NodeInfo
    RootPath --> IndexMgmt
    RootPath --> SearchRoutes
    RootPath --> IngestRoutes
    RootPath --> IndexingStatus
    RootPath --> DeleteTasks
    RootPath --> Templates
    RootPath --> ElasticAPI
    RootPath --> OtlpAPI
    RootPath --> JaegerAPI
    RootPath --> HealthRoutes
    RootPath --> MetricsRoute
    RootPath --> OpenAPIDoc
    RootPath --> UIHandler
    RootPath --> DevAPI
```

Sources: [quickwit/quickwit-serve/src/rest.rs:131-204](), [quickwit/quickwit-serve/src/lib.rs:17-46]()

### REST Server Implementation

The REST server is initialized in `start_rest_server()` and uses `hyper-util` for HTTP connection handling:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| HTTP Framework | `warp` + `hyper-util` | Request routing and handling |
| Compression | `CompressionLayer` with gzip/zstd | Response compression for bandwidth optimization |
| CORS | `CorsLayer` | Cross-origin resource sharing control |
| TLS | `tokio-rustls` with `TlsAcceptor` | Optional HTTPS support |
| Graceful Shutdown | `hyper_util::server::conn::auto::Builder` | Clean connection termination and protocol negotiation |

Sources: [quickwit/quickwit-serve/src/rest.rs:131-204](), [quickwit/quickwit-serve/src/rest.rs:19-21]()

### Compression and Decompression

Quickwit handles both inbound request decompression and outbound response compression.

**Inbound Decompression:**
Requests with `Content-Encoding` headers (gzip, zstd, deflate) are decompressed before reaching handlers. This is handled by `decompress_body` which uses `run_cpu_intensive` to avoid blocking the async runtime.
Sources: [quickwit/quickwit-serve/src/decompression.rs:40-83]()

**Outbound Compression:**
Compression is configurable via the `QW_MINIMUM_COMPRESSION_SIZE` environment variable. When set, responses larger than the specified size are compressed using `tower_http::CompressionLayer`.
Sources: [quickwit/quickwit-serve/src/rest.rs:83-114]()

### Error Recovery

The REST API implements a rejection recovery mechanism via `recover_fn`. It maps internal rejections to HTTP status codes:

- `InvalidJsonRequest` → 400 Bad Request
- `UnsupportedEncoding` → 415 Unsupported Media Type
- `CorruptedData` → 400 Bad Request
- `TooManyRequests` → 429 Too Many Requests
- `InvalidArgument` → 400 Bad Request

Sources: [quickwit/quickwit-serve/src/rest.rs:62-81](), [quickwit/quickwit-serve/src/decompression.rs:85-95]()

## gRPC API Server

The gRPC server is built on `tonic` and conditionally mounts service implementations based on the node's enabled services.

**gRPC Service Mounting Logic**

```mermaid
graph TB
    StartGrpc["start_grpc_server()"]
    
    subgraph "Service Conditional Mounting"
        CheckMetastore{"is_service_enabled<br/>Metastore?"}
        CheckIndexer{"is_service_enabled<br/>Indexer?"}
        CheckControlPlane{"is_service_enabled<br/>ControlPlane?"}
        CheckSearcher{"is_service_enabled<br/>Searcher?"}
        CheckIngester{"ingester_service()<br/>exists?"}
    end
    
    subgraph "Mounted Services"
        MetastoreGrpc["MetastoreService<br/>metastore_grpc_service"]
        IndexingGrpc["IndexingService<br/>indexing_grpc_service"]
        IngestAPIGrpc["IngestApiService<br/>ingest_api_grpc_service"]
        IngestRouterGrpc["IngestRouterService<br/>ingest_router_grpc_service"]
        IngesterGrpc["IngesterService<br/>ingester_grpc_service"]
        ControlPlaneGrpc["ControlPlaneService<br/>control_plane_grpc_service"]
        SearchGrpc["SearchService<br/>search_grpc_service"]
        OtlpGrpc["OtlpServices<br/>otlp_trace/log_grpc_service"]
        JaegerGrpc["JaegerService<br/>jaeger_grpc_service"]
    end
    
    subgraph "Always Mounted"
        ClusterGrpc["ClusterService<br/>cluster_grpc_service"]
        HealthGrpc["HealthService<br/>health_service"]
        ReflectionGrpc["ReflectionService<br/>reflection_service"]
        DeveloperGrpc["DeveloperService<br/>developer_grpc_service"]
    end
    
    StartGrpc --> CheckMetastore
    StartGrpc --> CheckIndexer
    StartGrpc --> CheckControlPlane
    StartGrpc --> CheckSearcher
    StartGrpc --> CheckIngester
    
    CheckMetastore -->|Yes| MetastoreGrpc
    CheckIndexer -->|Yes| IndexingGrpc
    CheckIndexer -->|Yes| IngestAPIGrpc
    CheckIndexer -->|Yes| IngestRouterGrpc
    CheckIngester -->|Yes| IngesterGrpc
    CheckControlPlane -->|Yes| ControlPlaneGrpc
    CheckSearcher -->|Yes| SearchGrpc
    
    StartGrpc --> ClusterGrpc
    StartGrpc --> HealthGrpc
    StartGrpc --> ReflectionGrpc
    StartGrpc --> DeveloperGrpc
```

Sources: [quickwit/quickwit-serve/src/grpc.rs:45-230]()

### gRPC Service Registry

The gRPC server maintains file descriptor sets for reflection, enabling tools like `grpcurl` to discover service definitions.

| Service | Condition | File Descriptor Set |
|---------|-----------|---------------------|
| `cluster` | Always enabled | `CLUSTER_PLANE_FILE_DESCRIPTOR_SET` |
| `metastore` | `QuickwitService::Metastore` | `METASTORE_FILE_DESCRIPTOR_SET` |
| `indexing` | `QuickwitService::Indexer` | `INDEXING_FILE_DESCRIPTOR_SET` |
| `ingester` | `ingester_service()` returns Some | `INGEST_FILE_DESCRIPTOR_SET` |
| `control-plane` | `QuickwitService::ControlPlane` | `CONTROL_PLANE_FILE_DESCRIPTOR_SET` |
| `search` | `QuickwitService::Searcher` | `SEARCH_FILE_DESCRIPTOR_SET` |

Sources: [quickwit/quickwit-serve/src/grpc.rs:76-159]()

## Service Discovery and Load Balancing

The API Gateway uses a dynamic service discovery mechanism based on cluster membership. It creates `BalanceChannel` instances that automatically update their connection pools as nodes join or leave the cluster via the gossip protocol.

**Service Discovery Flow**

```mermaid
sequenceDiagram
    participant Cluster
    participant ChangeStream as "ClusterChangeStream"
    participant BalanceChannel
    participant ServiceClient as "ServiceClient<br/>(Metastore/Indexer/etc)"
    
    Note over Cluster: Node joins cluster
    Cluster->>ChangeStream: ClusterChange::Add(node)
    ChangeStream->>ChangeStream: Filter by service type
    ChangeStream->>BalanceChannel: Change::Insert(addr, channel)
    BalanceChannel->>BalanceChannel: Add to connection pool
    
    Note over ServiceClient: Request arrives
    ServiceClient->>BalanceChannel: Route request
    BalanceChannel->>BalanceChannel: Select endpoint (P2C)
    BalanceChannel-->>ServiceClient: Send to chosen node
```

Sources: [quickwit/quickwit-serve/src/lib.rs:224-259]()

## Middleware Layers

The API Gateway applies multiple middleware layers using the `Tower` framework.

### Ingest Rate Limiting and Load Shielding
To protect the system from memory exhaustion during high-volume ingestion:
1. **Load Shield**: `get_ingest_load_shield()` manages a `LoadShield` that tracks in-flight bytes and acquires permits before decompression.
2. **Rate Limiter**: Uses `RateModulator` to dynamically adjust ingestion rates based on the node's memory capacity.
3. **Estimation**: `SmaRateEstimator` tracks ingestion throughput to provide accurate rate limiting feedback.

Sources: [quickwit/quickwit-serve/src/decompression.rs:28-31](), [quickwit/quickwit-serve/src/lib.rs:261-300]()

### Developer API
The gateway exposes a `/api/developer/*` endpoint for low-level system interaction:
- **Debug**: `debug_handler` for cluster state inspection.
- **Log Level**: `log_level_handler` to hot-reload tracing filters via `EnvFilterReloadFn`.
- **Profiling**: `pprof_handlers` and `heap_prof_handlers` for CPU and memory profiling (if enabled via features).

Sources: [quickwit/quickwit-serve/src/developer_api/mod.rs:39-51]()

## OpenAPI Documentation

The API Gateway automatically generates OpenAPI 3.0 documentation. It uses the `utoipa` crate to merge schemas from all service modules into a single `openapi.json`.

Sources: [quickwit/quickwit-serve/src/openapi.rs:41-109]()

---

# Page: Metrics and Analytics Engine

# Metrics and Analytics Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quickwit/quickwit-common/src/metrics_specific.rs](quickwit/quickwit-common/src/metrics_specific.rs)
- [quickwit/quickwit-datafusion/Cargo.toml](quickwit/quickwit-datafusion/Cargo.toml)
- [quickwit/quickwit-datafusion/src/sources/metrics/mod.rs](quickwit/quickwit-datafusion/src/sources/metrics/mod.rs)
- [quickwit/quickwit-datafusion/src/sources/metrics/optimizer.rs](quickwit/quickwit-datafusion/src/sources/metrics/optimizer.rs)
- [quickwit/quickwit-datafusion/src/sources/metrics/predicate.rs](quickwit/quickwit-datafusion/src/sources/metrics/predicate.rs)
- [quickwit/quickwit-datafusion/src/sources/metrics/table_provider.rs](quickwit/quickwit-datafusion/src/sources/metrics/table_provider.rs)
- [quickwit/quickwit-datafusion/src/sources/metrics/test_utils.rs](quickwit/quickwit-datafusion/src/sources/metrics/test_utils.rs)
- [quickwit/quickwit-datafusion/tests/distributed.rs](quickwit/quickwit-datafusion/tests/distributed.rs)
- [quickwit/quickwit-datafusion/tests/metrics.rs](quickwit/quickwit-datafusion/tests/metrics.rs)
- [quickwit/quickwit-datafusion/tests/metrics_splits/mod.rs](quickwit/quickwit-datafusion/tests/metrics_splits/mod.rs)
- [quickwit/quickwit-df-core/src/grpc.rs](quickwit/quickwit-df-core/src/grpc.rs)
- [quickwit/quickwit-df-core/src/lib.rs](quickwit/quickwit-df-core/src/lib.rs)
- [quickwit/quickwit-df-core/src/service.rs](quickwit/quickwit-df-core/src/service.rs)
- [quickwit/quickwit-df-core/src/substrait.rs](quickwit/quickwit-df-core/src/substrait.rs)
- [quickwit/quickwit-metastore/migrations/postgresql/27_add-compaction-metadata.down.sql](quickwit/quickwit-metastore/migrations/postgresql/27_add-compaction-metadata.down.sql)
- [quickwit/quickwit-metastore/migrations/postgresql/27_add-compaction-metadata.up.sql](quickwit/quickwit-metastore/migrations/postgresql/27_add-compaction-metadata.up.sql)
- [quickwit/quickwit-metastore/src/tests/metrics.rs](quickwit/quickwit-metastore/src/tests/metrics.rs)
- [quickwit/quickwit-opentelemetry/src/otlp/arrow_metrics.rs](quickwit/quickwit-opentelemetry/src/otlp/arrow_metrics.rs)
- [quickwit/quickwit-parquet-engine/Cargo.toml](quickwit/quickwit-parquet-engine/Cargo.toml)
- [quickwit/quickwit-parquet-engine/src/bin/inspect_parquet.rs](quickwit/quickwit-parquet-engine/src/bin/inspect_parquet.rs)
- [quickwit/quickwit-parquet-engine/src/index/accumulator.rs](quickwit/quickwit-parquet-engine/src/index/accumulator.rs)
- [quickwit/quickwit-parquet-engine/src/index/config.rs](quickwit/quickwit-parquet-engine/src/index/config.rs)
- [quickwit/quickwit-parquet-engine/src/ingest/arrow_sketches.rs](quickwit/quickwit-parquet-engine/src/ingest/arrow_sketches.rs)
- [quickwit/quickwit-parquet-engine/src/ingest/processor.rs](quickwit/quickwit-parquet-engine/src/ingest/processor.rs)
- [quickwit/quickwit-parquet-engine/src/lib.rs](quickwit/quickwit-parquet-engine/src/lib.rs)
- [quickwit/quickwit-parquet-engine/src/merge/metadata_aggregation.rs](quickwit/quickwit-parquet-engine/src/merge/metadata_aggregation.rs)
- [quickwit/quickwit-parquet-engine/src/merge/mod.rs](quickwit/quickwit-parquet-engine/src/merge/mod.rs)
- [quickwit/quickwit-parquet-engine/src/merge/policy/const_write_amplification.rs](quickwit/quickwit-parquet-engine/src/merge/policy/const_write_amplification.rs)
- [quickwit/quickwit-parquet-engine/src/merge/policy/mod.rs](quickwit/quickwit-parquet-engine/src/merge/policy/mod.rs)
- [quickwit/quickwit-parquet-engine/src/merge/policy/scope.rs](quickwit/quickwit-parquet-engine/src/merge/policy/scope.rs)
- [quickwit/quickwit-parquet-engine/src/merge/tests.rs](quickwit/quickwit-parquet-engine/src/merge/tests.rs)
- [quickwit/quickwit-parquet-engine/src/merge/writer.rs](quickwit/quickwit-parquet-engine/src/merge/writer.rs)
- [quickwit/quickwit-parquet-engine/src/metrics.rs](quickwit/quickwit-parquet-engine/src/metrics.rs)
- [quickwit/quickwit-parquet-engine/src/schema/fields.rs](quickwit/quickwit-parquet-engine/src/schema/fields.rs)
- [quickwit/quickwit-parquet-engine/src/schema/mod.rs](quickwit/quickwit-parquet-engine/src/schema/mod.rs)
- [quickwit/quickwit-parquet-engine/src/sort_fields/window.rs](quickwit/quickwit-parquet-engine/src/sort_fields/window.rs)
- [quickwit/quickwit-parquet-engine/src/sorted_series/mod.rs](quickwit/quickwit-parquet-engine/src/sorted_series/mod.rs)
- [quickwit/quickwit-parquet-engine/src/sorted_series/tests.rs](quickwit/quickwit-parquet-engine/src/sorted_series/tests.rs)
- [quickwit/quickwit-parquet-engine/src/split/metadata.rs](quickwit/quickwit-parquet-engine/src/split/metadata.rs)
- [quickwit/quickwit-parquet-engine/src/storage/config.rs](quickwit/quickwit-parquet-engine/src/storage/config.rs)
- [quickwit/quickwit-parquet-engine/src/storage/mod.rs](quickwit/quickwit-parquet-engine/src/storage/mod.rs)
- [quickwit/quickwit-parquet-engine/src/storage/split_writer.rs](quickwit/quickwit-parquet-engine/src/storage/split_writer.rs)
- [quickwit/quickwit-parquet-engine/src/storage/writer.rs](quickwit/quickwit-parquet-engine/src/storage/writer.rs)
- [quickwit/quickwit-parquet-engine/src/test_helpers.rs](quickwit/quickwit-parquet-engine/src/test_helpers.rs)
- [quickwit/quickwit-parquet-engine/src/timeseries_id.rs](quickwit/quickwit-parquet-engine/src/timeseries_id.rs)

</details>



The Metrics and Analytics Engine is a specialized storage and query system within Quickwit designed for high-throughput time-series data. It complements the Tantivy-based search engine by utilizing a Parquet-based storage format and the Apache DataFusion query engine. This engine is optimized for metrics and analytics workloads, providing features like time-windowed sorted compaction, distributed SQL execution, and aggressive pruning using zonemaps and bloom filters [quickwit/quickwit-parquet-engine/src/lib.rs:15-20]().

## System Architecture and Data Flow

The engine operates on a "point-per-row" data model where each metric observation is stored as a row in a Parquet file. Data flows from ingestion through an indexing pipeline that produces sorted Parquet "splits" which are eventually merged by a compaction service.

### Metrics Ingestion and Storage Flow
1.  **Accumulation**: Metric points are collected into `RecordBatch` objects [quickwit/quickwit-parquet-engine/src/storage/writer.rs:15-22]().
2.  **Sorting**: The `ParquetWriter` sorts data according to a "sort schema" (e.g., `metric_name`, `timestamp_secs`) before writing [quickwit/quickwit-parquet-engine/src/storage/writer.rs:200-210]().
3.  **Metadata Extraction**: During writing, the system extracts `RowKeys` (min/max boundaries for sort columns) and zonemap regexes [quickwit/quickwit-parquet-engine/src/storage/writer.rs:40-49]().
4.  **Split Creation**: The `ParquetSplitWriter` saves the file and records metadata (time range, metric names, tags) in the metastore [quickwit/quickwit-parquet-engine/src/storage/split_writer.rs:35-42]().

### Code Entity Map: Ingestion to Storage
The following diagram maps high-level storage concepts to the specific Rust structs and functions responsible for them.

Title: Metrics Ingestion to Parquet Storage
```mermaid
graph TD
    subgraph "Ingestion Space"
        A["RecordBatch"] --> B["ParquetWriter::write_to_file_with_metadata"]
    end

    subgraph "quickwit-parquet-engine"
        B --> C["ParquetSplitWriter::write_split"]
        C --> D["build_compaction_key_value_metadata"]
        D --> E["Parquet Metadata (qh.* keys)"]
    end

    subgraph "Code Entities"
        B_fn["ParquetWriter"] -- "sorts & writes" --> B
        C_fn["ParquetSplitWriter"] -- "manages lifecycle" --> C
        D_fn["build_compaction_key_value_metadata"] -- "serializes tags" --> D
    end

    style B_fn stroke-dasharray: 5 5
    style C_fn stroke-dasharray: 5 5
    style D_fn stroke-dasharray: 5 5
```
Sources: [quickwit/quickwit-parquet-engine/src/storage/writer.rs:77-80](), [quickwit/quickwit-parquet-engine/src/storage/split_writer.rs:84-90](), [quickwit/quickwit-parquet-engine/src/storage/mod.rs:22-36]()

## Parquet Data Model and Metadata

The engine uses a specific Parquet layout to enable efficient pruning and compaction. Every split contains standard Parquet statistics and custom `qh.*` metadata keys [quickwit/quickwit-parquet-engine/src/storage/writer.rs:51-59]().

### Key Metadata Fields
| Key | Description |
| :--- | :--- |
| `qh.sort_fields` | The Husky-style string defining the sort order (e.g., `metric_name\|timestamp_secs/V2`) [quickwit/quickwit-parquet-engine/src/storage/writer.rs:53]() |
| `qh.window_start` | Epoch seconds for the start of the compaction window [quickwit/quickwit-parquet-engine/src/storage/writer.rs:54]() |
| `qh.row_keys` | Base64 encoded Protobuf of the first/last row keys in the split [quickwit/quickwit-parquet-engine/src/storage/writer.rs:57]() |
| `qh.zonemap_regexes` | Per-column regexes used for pruning during query planning [quickwit/quickwit-parquet-engine/src/storage/writer.rs:59]() |

Sources: [quickwit/quickwit-parquet-engine/src/storage/writer.rs:51-71](), [quickwit/quickwit-parquet-engine/src/split/metadata.rs:142-210]()

## Time-Windowed Sorted Compaction

Compaction in the metrics engine is governed by a time-windowed strategy. Splits are grouped by their `window_start` and `window_duration_secs` to ensure that merges only happen between splits covering the same logical time bucket [quickwit/quickwit-parquet-engine/src/storage/split_writer.rs:107-118]().

### The Merge Process
The `merge_sorted_parquet_files` function performs a k-way merge on N sorted Parquet files [quickwit/quickwit-parquet-engine/src/merge/mod.rs:141-145]().
1.  **Validation**: It ensures all input files share the same sort schema and window metadata [quickwit/quickwit-parquet-engine/src/merge/mod.rs:174-176]().
2.  **K-Way Merge**: It uses a `MergeRun` to preserve sort order across the `sorted_series` and `timestamp_secs` columns [quickwit/quickwit-parquet-engine/src/merge/mod.rs:15-21]().
3.  **Boundary Splitting**: Outputs are split at series boundaries so that resulting files have non-overlapping key ranges [quickwit/quickwit-parquet-engine/src/merge/mod.rs:54-58]().
4.  **Metadata Aggregation**: New metadata (zonemaps, row keys) is computed for the merged output [quickwit/quickwit-parquet-engine/src/merge/writer.rs:90-100]().

Sources: [quickwit/quickwit-parquet-engine/src/merge/mod.rs:15-28](), [quickwit/quickwit-parquet-engine/src/merge/writer.rs:57-65]()

## Distributed Query Engine (DataFusion)

Quickwit leverages Apache DataFusion for executing SQL queries over Parquet splits. This is integrated via the `quickwit-datafusion` and `quickwit-df-core` crates.

### Query Execution Components
*   **MetricsDataSource**: Bridges the Quickwit metastore with DataFusion, providing the schema and table providers [quickwit/quickwit-datafusion/tests/metrics.rs:48-61]().
*   **QuickwitObjectStoreRegistry**: Maps Quickwit's storage abstractions (S3, GCS, Local) to DataFusion's `ObjectStore` [quickwit/quickwit-datafusion/tests/metrics.rs:50-52]().
*   **Pruning**: DataFusion uses the `ParquetSource` with `page_index` enabled to prune data at the page level using the statistics emitted by the `ParquetWriter` [quickwit/quickwit-datafusion/tests/metrics.rs:107-112]().

### Code Entity Map: Query Planning
This diagram shows how a SQL string is transformed into a distributed execution plan.

Title: SQL Query Planning and Execution
```mermaid
graph LR
    subgraph "Query Entry"
        SQL["SQL Query String"] --> DSB["DataFusionSessionBuilder"]
    end

    subgraph "Planning Phase"
        DSB --> MDS["MetricsDataSource"]
        MDS --> TP["MetricsParquetTableProvider"]
        TP --> PR["Pruning (Zonemaps/Bloom Filters)"]
    end

    subgraph "Execution Phase"
        PR --> DSE["DataSourceExec"]
        DSE --> PW["ParquetRecordBatchReader"]
    end

    subgraph "Code Entities"
        DSB_fn["DataFusionSessionBuilder"]
        MDS_fn["MetricsDataSource"]
        TP_fn["MetricsParquetTableProvider"]
    end

    style DSB_fn stroke-dasharray: 5 5
    style MDS_fn stroke-dasharray: 5 5
    style TP_fn stroke-dasharray: 5 5
```
Sources: [quickwit/quickwit-datafusion/tests/metrics.rs:47-72](), [quickwit/quickwit-datafusion/src/sources/metrics/mod.rs:1-10]()

## Implementation Details

### ParquetWriter
The `ParquetWriter` is the core component for generating compatible Parquet files. It configures `WriterProperties` to include bloom filters for tag columns and page-level statistics for pruning [quickwit/quickwit-parquet-engine/src/storage/config.rs:170-185]().

### RowKeys and Zonemaps
*   **RowKeys**: Extracted using `row_keys::extract_row_keys`, these represent the logical boundaries of a split in the sort-key space [quickwit/quickwit-parquet-engine/src/merge/writer.rs:93-95]().
*   **Zonemaps**: The engine generates regex-based zonemaps for columns to allow the query planner to skip splits that cannot contain matching data [quickwit/quickwit-parquet-engine/src/merge/writer.rs:98-100]().

Sources: [quickwit/quickwit-parquet-engine/src/storage/writer.rs:40-49](), [quickwit/quickwit-parquet-engine/src/storage/config.rs:57-85]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/rest-api.md](docs/reference/rest-api.md)
- [quickwit/quickwit-cli/src/cli.rs](quickwit/quickwit-cli/src/cli.rs)
- [quickwit/quickwit-cli/src/cli_doc_ext.toml](quickwit/quickwit-cli/src/cli_doc_ext.toml)
- [quickwit/quickwit-cli/src/generate_markdown.rs](quickwit/quickwit-cli/src/generate_markdown.rs)
- [quickwit/quickwit-cli/src/index.rs](quickwit/quickwit-cli/src/index.rs)
- [quickwit/quickwit-cli/src/lib.rs](quickwit/quickwit-cli/src/lib.rs)
- [quickwit/quickwit-cli/src/main.rs](quickwit/quickwit-cli/src/main.rs)
- [quickwit/quickwit-cli/src/service.rs](quickwit/quickwit-cli/src/service.rs)
- [quickwit/quickwit-cli/src/source.rs](quickwit/quickwit-cli/src/source.rs)
- [quickwit/quickwit-cli/src/split.rs](quickwit/quickwit-cli/src/split.rs)
- [quickwit/quickwit-cli/src/tool.rs](quickwit/quickwit-cli/src/tool.rs)
- [quickwit/quickwit-cli/tests/cli.rs](quickwit/quickwit-cli/tests/cli.rs)
- [quickwit/quickwit-cli/tests/helpers.rs](quickwit/quickwit-cli/tests/helpers.rs)
- [quickwit/quickwit-integration-tests/src/test_utils/cluster_sandbox.rs](quickwit/quickwit-integration-tests/src/test_utils/cluster_sandbox.rs)
- [quickwit/quickwit-rest-client/Cargo.toml](quickwit/quickwit-rest-client/Cargo.toml)
- [quickwit/quickwit-rest-client/src/models.rs](quickwit/quickwit-rest-client/src/models.rs)
- [quickwit/quickwit-rest-client/src/rest_client.rs](quickwit/quickwit-rest-client/src/rest_client.rs)
- [quickwit/quickwit-serve/src/build_info.rs](quickwit/quickwit-serve/src/build_info.rs)
- [quickwit/quickwit-serve/src/cluster_api/rest_handler.rs](quickwit/quickwit-serve/src/cluster_api/rest_handler.rs)
- [quickwit/quickwit-serve/src/format.rs](quickwit/quickwit-serve/src/format.rs)
- [quickwit/quickwit-serve/src/index_api/rest_handler.rs](quickwit/quickwit-serve/src/index_api/rest_handler.rs)
- [quickwit/quickwit-serve/src/indexing_api/rest_handler.rs](quickwit/quickwit-serve/src/indexing_api/rest_handler.rs)
- [quickwit/quickwit-serve/src/node_info_handler.rs](quickwit/quickwit-serve/src/node_info_handler.rs)

</details>



This page documents Quickwit's external and internal API surface: REST endpoints for client applications, gRPC services for inter-node communication, CLI commands for operations, and observability integrations. For details on individual services' internal architecture, see [Core Services](#2). For configuration of API-related settings, see [Configuration](#4).

---

## API Architecture Overview

Quickwit exposes three primary API interfaces:

1. **REST API** (`/api/v1/*`): HTTP/JSON endpoints for external clients (search, ingest, index management).
2. **gRPC Services**: Internal service-to-service communication with load balancing and retries.
3. **CLI**: Command-line interface for operational tasks and local development.

The `quickwit-serve` crate acts as the unified API gateway, routing requests to appropriate backend services. The REST API is built using the `warp` framework, while gRPC services utilize `tonic`.

```mermaid
graph TB
    subgraph "External Clients"
        HTTPClient["HTTP/REST Clients"]
        CLIClient["CLI Tool (quickwit-cli)"]
        ESClient["Elasticsearch Clients"]
    end
    
    subgraph "API Gateway - quickwit-serve"
        RestServer["Warp REST Server"]
        GrpcServer["Tonic gRPC Server"]
        RestRoutes["rest_handler.rs"]
    end
    
    subgraph "REST API Handlers"
        SearchAPI["search_api"]
        IngestAPI["ingest_api"]
        IndexAPI["index_api/rest_handler.rs"]
        ClusterAPI["cluster_api"]
    end
    
    subgraph "gRPC Service Adapters"
        SearchGrpc["SearchServiceServer"]
        MetastoreGrpc["MetastoreServiceServer"]
        IndexingGrpc["IndexingServiceServer"]
        IngesterGrpc["IngesterServiceServer"]
    end
    
    subgraph "Backend Services"
        SearchService["SearchService"]
        MetastoreService["MetastoreService"]
        IndexingService["IndexingService"]
        IngesterService["IngesterPool"]
    end
    
    HTTPClient --> RestServer
    ESClient --> RestServer
    CLIClient --> RestServer
    
    RestServer --> RestRoutes
    
    RestRoutes --> SearchAPI
    RestRoutes --> IngestAPI
    RestRoutes --> IndexAPI
    RestRoutes --> ClusterAPI
    
    IndexAPI --> MetastoreService
    IngestAPI --> IngesterService
    
    GrpcServer --> SearchGrpc
    GrpcServer --> MetastoreGrpc
    GrpcServer --> IndexingGrpc
    GrpcServer --> IngesterGrpc
    
    SearchGrpc --> SearchService
    MetastoreGrpc --> MetastoreService
    IndexingGrpc --> IndexingService
```

**Sources:** [quickwit/quickwit-serve/src/index_api/rest_handler.rs:85-120](), [quickwit/quickwit-cli/src/lib.rs:123-141]()

---

## REST API

The REST API is the primary interface for external integrations. All endpoints are versioned and prefixed with `api/v1/` [docs/reference/rest-api.md:6-10]().

### OpenAPI and Documentation
Quickwit provides an OpenAPI 3.0 specification available at `/openapi.json` and an interactive Swagger UI at `/ui/api-playground` [docs/reference/rest-api.md:11-13](). The API documentation is generated using `utoipa` [quickwit/quickwit-serve/src/index_api/rest_handler.rs:48-67]().

### Core Endpoints

| Category | Endpoint | Method | Description |
|----------|----------|--------|-------------|
| **Search** | `/api/v1/{index_id}/search` | GET/POST | Search documents in an index [docs/reference/rest-api.md:37-51]() |
| **Ingest** | `/api/v1/{index_id}/ingest` | POST | Ingest NDJSON documents [docs/reference/rest-api.md:120-128]() |
| **Index** | `/api/v1/indexes` | POST | Create a new index [quickwit/quickwit-serve/src/index_api/rest_handler.rs:51]() |
| **Index** | `/api/v1/indexes/{index_id}` | DELETE | Delete an index [quickwit/quickwit-serve/src/index_api/rest_handler.rs:54]() |
| **Source** | `/api/v1/indexes/{index_id}/sources` | POST | Add a source to an index [quickwit/quickwit-serve/src/index_api/rest_handler.rs:59]() |

For detailed documentation, see [REST API](#3.1).

---

## Elasticsearch API Compatibility

Quickwit provides a compatibility layer for Elasticsearch clients, allowing them to interact with Quickwit without significant code changes. This includes support for the `_search` and `_bulk` endpoints [docs/reference/rest-api.md:127-132]().

For details, see [Elasticsearch API Compatibility](#3.2).

---

## CLI Reference

The `quickwit` binary serves as a multi-purpose tool for starting services and performing administrative tasks.

### Command Structure
The CLI is organized into several high-level commands [docs/reference/cli.md:56-61]():
- `run`: Starts a Quickwit node with specified services (indexer, searcher, metastore, etc.) [quickwit/quickwit-cli/src/service.rs:36-46]().
- `index`: Manages index lifecycles (create, update, delete, clear, describe) [quickwit/quickwit-cli/src/index.rs:50-126]().
- `source`: Manages data sources (Kafka, S3, etc.) [quickwit/quickwit-cli/src/source.rs:33-152]().
- `split`: Inspects and manages index splits [quickwit/quickwit-cli/src/index.rs:111-120]().
- `tool`: Utility commands like `local-ingest`, `local-search`, and `gc` (garbage collection) [quickwit/quickwit-cli/src/tool.rs:66-145]().

### Global Options
Common options across CLI commands include `--endpoint` (default: `http://127.0.0.1:7280`), `--timeout`, and `--config` (default: `config/quickwit.yaml`) [quickwit/quickwit-cli/src/lib.rs:78-109]().

For details, see [CLI Reference](#3.3).

---

## gRPC Services

Internal communication between nodes is handled via gRPC. This provides high-performance, typed interfaces for distributed operations.

### Key Services and Methods

| Service | Role | Key Methods |
|---------|------|-------------|
| `SearchService` | Distributed Search | `Search`, `FetchDocs` |
| `MetastoreService` | Metadata Management | `GetIndexMetadata`, `ListSplits`, `StageSplits` [quickwit/quickwit-cli/tests/cli.rs:38-45]() |
| `IndexingService` | Pipeline Control | `SpawnPipeline`, `DetachIndexingPipeline` [quickwit/quickwit-cli/src/tool.rs:40-44]() |
| `ControlPlaneService` | Orchestration | Task assignment and shard management |

The gRPC server typically listens on the REST port + 1 (default `7281`) [docs/reference/cli.md:99]().

For details, see [gRPC Services](#3.4).

---

## Observability Integration

Quickwit is built with observability as a first-class citizen, integrating with standard tools for monitoring and debugging.

### Metrics, Tracing, and Logging
- **Prometheus Metrics**: Exposed via the `/metrics` endpoint on the REST server [quickwit/quickwit-cli/src/main.rs:77]().
- **OpenTelemetry (OTLP)**: Support for exporting traces and logs to OTLP-compatible collectors [quickwit/quickwit-cli/src/main.rs:119-126]().
- **Jaeger**: Integration for distributed tracing visualization [quickwit/quickwit-integration-tests/src/test_utils/cluster_sandbox.rs:33]().
- **Tokio Console**: Support for runtime debugging via `QW_ENABLE_TOKIO_CONSOLE` [quickwit/quickwit-cli/src/lib.rs:63]().

### Bridge: Natural Language to Code Entity Space

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Search["Search Request"]
        Ingest["Data Ingestion"]
        Metadata["Index Metadata"]
        Maintenance["Garbage Collection"]
    end

    subgraph "Code Entities (API Reference)"
        SearchAPI["SearchIndexArgs<br/>quickwit-cli/src/index.rs"]
        IngestAPI["LocalIngestDocsArgs<br/>quickwit-cli/src/tool.rs"]
        MetastoreAPI["MetastoreServiceClient<br/>quickwit-proto/src/metastore.rs"]
        GCAPI["GarbageCollectIndexArgs<br/>quickwit-cli/src/tool.rs"]
        
        SearchRoute["api/v1/{index}/search<br/>rest-api.md"]
        IngestRoute["api/v1/{index}/ingest<br/>rest-api.md"]
    end

    Search --> SearchAPI
    Search --> SearchRoute
    Ingest --> IngestAPI
    Ingest --> IngestRoute
    Metadata --> MetastoreAPI
    Maintenance --> GCAPI
```

**Sources:** [quickwit/quickwit-cli/src/index.rs:152](), [quickwit/quickwit-cli/src/tool.rs:71](), [quickwit/quickwit-cli/src/tool.rs:140](), [docs/reference/rest-api.md:37-120]()

For details, see [Observability Integration](#3.5).

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/rest-api.md](docs/reference/rest-api.md)
- [quickwit/quickwit-cli/src/cli.rs](quickwit/quickwit-cli/src/cli.rs)
- [quickwit/quickwit-cli/src/cli_doc_ext.toml](quickwit/quickwit-cli/src/cli_doc_ext.toml)
- [quickwit/quickwit-cli/src/generate_markdown.rs](quickwit/quickwit-cli/src/generate_markdown.rs)
- [quickwit/quickwit-cli/src/index.rs](quickwit/quickwit-cli/src/index.rs)
- [quickwit/quickwit-cli/src/lib.rs](quickwit/quickwit-cli/src/lib.rs)
- [quickwit/quickwit-cli/src/main.rs](quickwit/quickwit-cli/src/main.rs)
- [quickwit/quickwit-cli/src/service.rs](quickwit/quickwit-cli/src/service.rs)
- [quickwit/quickwit-cli/src/source.rs](quickwit/quickwit-cli/src/source.rs)
- [quickwit/quickwit-cli/src/split.rs](quickwit/quickwit-cli/src/split.rs)
- [quickwit/quickwit-cli/src/tool.rs](quickwit/quickwit-cli/src/tool.rs)
- [quickwit/quickwit-cli/tests/cli.rs](quickwit/quickwit-cli/tests/cli.rs)
- [quickwit/quickwit-cli/tests/helpers.rs](quickwit/quickwit-cli/tests/helpers.rs)
- [quickwit/quickwit-integration-tests/src/test_utils/cluster_sandbox.rs](quickwit/quickwit-integration-tests/src/test_utils/cluster_sandbox.rs)
- [quickwit/quickwit-query/src/elastic_query_dsl/string_or_struct.rs](quickwit/quickwit-query/src/elastic_query_dsl/string_or_struct.rs)
- [quickwit/quickwit-rest-client/Cargo.toml](quickwit/quickwit-rest-client/Cargo.toml)
- [quickwit/quickwit-rest-client/src/models.rs](quickwit/quickwit-rest-client/src/models.rs)
- [quickwit/quickwit-rest-client/src/rest_client.rs](quickwit/quickwit-rest-client/src/rest_client.rs)
- [quickwit/quickwit-serve/src/build_info.rs](quickwit/quickwit-serve/src/build_info.rs)
- [quickwit/quickwit-serve/src/cluster_api/rest_handler.rs](quickwit/quickwit-serve/src/cluster_api/rest_handler.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/bulk.rs](quickwit/quickwit-serve/src/elasticsearch_api/bulk.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/bulk_v2.rs](quickwit/quickwit-serve/src/elasticsearch_api/bulk_v2.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/filter.rs](quickwit/quickwit-serve/src/elasticsearch_api/filter.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/mod.rs](quickwit/quickwit-serve/src/elasticsearch_api/mod.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/model/cat_indices.rs](quickwit/quickwit-serve/src/elasticsearch_api/model/cat_indices.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/model/error.rs](quickwit/quickwit-serve/src/elasticsearch_api/model/error.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/model/mod.rs](quickwit/quickwit-serve/src/elasticsearch_api/model/mod.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/model/search_query_params.rs](quickwit/quickwit-serve/src/elasticsearch_api/model/search_query_params.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/rest_handler.rs](quickwit/quickwit-serve/src/elasticsearch_api/rest_handler.rs)
- [quickwit/quickwit-serve/src/format.rs](quickwit/quickwit-serve/src/format.rs)
- [quickwit/quickwit-serve/src/index_api/rest_handler.rs](quickwit/quickwit-serve/src/index_api/rest_handler.rs)
- [quickwit/quickwit-serve/src/indexing_api/rest_handler.rs](quickwit/quickwit-serve/src/indexing_api/rest_handler.rs)
- [quickwit/quickwit-serve/src/node_info_handler.rs](quickwit/quickwit-serve/src/node_info_handler.rs)
- [quickwit/quickwit-serve/src/rest_api_response.rs](quickwit/quickwit-serve/src/rest_api_response.rs)

</details>



## Purpose and Scope

This document describes Quickwit's REST API, which serves as the primary external interface for interacting with Quickwit clusters. The REST API provides HTTP endpoints for search queries, document ingestion, index management, cluster administration, and monitoring. All API endpoints are versioned under `/api/v1/*` and return JSON responses by default.

For information about the Elasticsearch-compatible API, see [Elasticsearch API Compatibility](#3.2). For CLI usage that invokes these REST endpoints, see [CLI Reference](#3.3). For internal gRPC services, see [gRPC Services](#3.4).

## API Architecture

The REST API is implemented in the `quickwit-serve` crate and acts as a unified gateway to all Quickwit services. It runs on all nodes but routes requests to appropriate service instances based on cluster topology.

### REST Server Implementation

```mermaid
graph TB
    Client["HTTP Clients"]
    RestServer["start_rest_server<br/>[rest.rs:129-277]"]
    WarpService["warp::service<br/>Filter Chain"]
    TowerStack["Tower ServiceBuilder"]
    
    subgraph "Middleware Layers"
        Compression["CompressionLayer<br/>gzip/zstd"]
        CORS["CorsLayer<br/>build_cors()"]
    end
    
    subgraph "Route Handlers"
        APIv1["api_v1_routes()<br/>[rest.rs:290-351]"]
        Health["health_check_handlers"]
        Metrics["metrics_handler"]
        Developer["developer_api_routes"]
        UI["ui_handler"]
        OpenAPI["openapi.json"]
    end
    
    subgraph "Services"
        SearchSvc["SearchService"]
        MetastoreSvc["MetastoreServiceClient"]
        IngestSvc["IngestServiceClient"]
        IndexMgr["IndexManager"]
    end
    
    Client --> RestServer
    RestServer --> TowerStack
    TowerStack --> Compression
    Compression --> CORS
    CORS --> WarpService
    
    WarpService --> APIv1
    WarpService --> Health
    WarpService --> Metrics
    WarpService --> Developer
    WarpService --> UI
    WarpService --> OpenAPI
    
    APIv1 --> SearchSvc
    APIv1 --> MetastoreSvc
    APIv1 --> IngestSvc
    APIv1 --> IndexMgr
```

**Sources:** [quickwit/quickwit-serve/src/rest.rs:129-277](), [quickwit/quickwit-serve/src/rest.rs:290-351]()

The REST server is started by `start_rest_server()` which:
1. Binds to a TCP listener on the configured address.
2. Builds a Warp filter chain for routing.
3. Wraps the filter chain with Tower middleware (compression, CORS).
4. Handles TLS if configured via `apply_tls_if_necessary()`.
5. Serves connections with graceful shutdown support.

### API Route Organization

```mermaid
graph LR
    Root["/"]
    API["/api/v1/*"]
    Developer["/api/developer/*"]
    Static["/ui/*"]
    
    Root --> Redirect["/ui/search"]
    
    API --> Search["Search<br/>/{index}/search"]
    API --> Ingest["Ingest<br/>/{index}/ingest"]
    API --> Indexes["Indexes<br/>/indexes/*"]
    API --> Sources["Sources<br/>/indexes/{index}/sources/*"]
    API --> Cluster["Cluster<br/>/cluster"]
    API --> NodeInfo["Node Info<br/>/node/info"]
    API --> DeleteTasks["Delete Tasks<br/>/{index}/delete-tasks/*"]
    API --> Elastic["Elastic API<br/>/_elastic/*"]
    API --> OTLP["OTLP<br/>/otlp/*"]
    API --> Jaeger["Jaeger<br/>/jaeger/*"]
    API --> Templates["Templates<br/>/indexes/_template/*"]
    
    Developer --> EnvFilter["Logging<br/>/env-filter"]
    
    Static --> UI["React UI"]
    
    Root --> OpenAPISpec["/openapi.json"]
    Root --> Metrics["/metrics"]
    Root --> Health["/health/*"]
```

**Sources:** [quickwit/quickwit-serve/src/rest.rs:178-205](), [quickwit/quickwit-serve/src/rest.rs:290-351]()

## Endpoint Categories

### Search Endpoints

The search API provides full-text search capabilities with support for aggregations, sorting, and time-based filtering.

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/{index}/search` | GET, POST | Execute search query |
| `/api/v1/{index}/search/plan` | GET, POST | Get query execution plan |

**Key Parameters:**
- `query`: Query string in Quickwit query language. [docs/reference/rest-api.md:63-63]()
- `start_timestamp` / `end_timestamp`: Time range filters in seconds. [docs/reference/rest-api.md:64-65]()
- `start_offset` / `max_hits`: Pagination controls. [docs/reference/rest-api.md:66-67]()
- `search_field`: Fields to search (comma-separated). [docs/reference/rest-api.md:68-68]()
- `sort_by`: Sort fields. [docs/reference/rest-api.md:70-70]()
- `aggs`: JSON aggregation request. [docs/reference/rest-api.md:72-72]()

**Multi-Index Syntax:** The API supports multi-target syntax using comma-separated index IDs or glob patterns (e.g., `stackoverflow*` or `index1,index2`). [docs/reference/rest-api.md:89-101]()

**Sources:** [docs/reference/rest-api.md:36-114](), [quickwit/quickwit-serve/src/search_api/mod.rs]()

### Ingest Endpoints

The ingest API accepts NDJSON (newline-delimited JSON) documents for indexing.

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/{index}/ingest` | POST | Ingest NDJSON documents |

**Key Parameters:**
- `commit`: Commit behavior: `auto`, `wait_for`, or `force`. [docs/reference/rest-api.md:156-156]()
- `detailed_response`: Enable parse failure details (default: false). [docs/reference/rest-api.md:157-157]()

**Response Fields:**
- `num_docs_for_processing`: Documents submitted. [docs/reference/rest-api.md:171-171]()
- `num_ingested_docs`: Documents successfully persisted. [docs/reference/rest-api.md:172-172]()
- `num_rejected_docs`: Documents rejected (parse errors). [docs/reference/rest-api.md:173-173]()

**Payload Limit:** 10MB by default (configurable via `IngestApiConfig`). [quickwit/quickwit-rest-client/src/rest_client.rs:43-43]()

**Sources:** [docs/reference/rest-api.md:116-174](), [quickwit/quickwit-serve/src/ingest_api/mod.rs]()

### Index Management Endpoints

The `IndexApi` in `quickwit-serve` provides the REST interface for index operations, which are then delegated to the `IndexService`. [quickwit/quickwit-serve/src/index_api/rest_handler.rs:48-67]()

```mermaid
graph TB
    subgraph "REST Layer [rest_handler.rs]"
        CreateH["create_index_handler"]
        UpdateH["update_index_handler"]
        ClearH["clear_index_handler"]
        DeleteH["delete_index_handler"]
    end
    
    subgraph "Service Layer [quickwit-index-management]"
        IndexSvc["IndexService"]
        CreateIdx["create_index()"]
        UpdateIdx["update_index()"]
        ClearIdx["clear_index()"]
        DeleteIdx["delete_index()"]
    end
    
    subgraph "Persistence Layer"
        Meta["MetastoreServiceClient"]
    end
    
    CreateH --> CreateIdx --> Meta
    UpdateH --> UpdateIdx --> Meta
    ClearH --> ClearIdx --> Meta
    DeleteH --> DeleteIdx --> Meta
```

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/indexes` | GET | List all indexes |
| `/api/v1/indexes` | POST | Create new index |
| `/api/v1/indexes/{index}` | GET | Get index metadata |
| `/api/v1/indexes/{index}` | PUT | Update index configuration |
| `/api/v1/indexes/{index}` | DELETE | Delete index |
| `/api/v1/indexes/{index}/clear` | PUT | Clear index (delete all splits) |
| `/api/v1/indexes/{index}/describe` | GET | Get index statistics |

**Sources:** [quickwit/quickwit-serve/src/index_api/rest_handler.rs:85-120](), [docs/reference/rest-api.md:176-353]()

### Source Management Endpoints

Sources define where data is pulled from (e.g., Kafka, S3).

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/indexes/{index}/sources` | GET | List sources |
| `/api/v1/indexes/{index}/sources` | POST | Create source |
| `/api/v1/indexes/{index}/sources/{source}` | GET | Get source |
| `/api/v1/indexes/{index}/sources/{source}` | PUT | Update source |
| `/api/v1/indexes/{index}/sources/{source}` | DELETE | Delete source |
| `/api/v1/indexes/{index}/sources/{source}/toggle` | PUT | Enable/disable source |
| `/api/v1/indexes/{index}/sources/{source}/reset-checkpoint` | PUT | Reset source checkpoint |

**Sources:** [quickwit/quickwit-serve/src/index_api/rest_handler.rs:106-112](), [docs/reference/rest-api.md:355-506]()

### Cluster and Node Endpoints

Endpoints for cluster health and node-specific information.

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/cluster` | GET | Get cluster state |
| `/api/v1/node/info` | GET | Get node configuration |
| `/api/v1/version` | GET | Get build version |
| `/metrics` | GET | Prometheus metrics |
| `/health/livez` | GET | Liveness check |
| `/health/readyz` | GET | Readiness check |

**Sources:** [quickwit/quickwit-serve/src/cluster_api/rest_handler.rs](), [quickwit/quickwit-serve/src/node_info_handler.rs](), [quickwit/quickwit-serve/src/rest.rs:290-351]()

### Split Management Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/indexes/{index}/splits` | GET | List splits |
| `/api/v1/indexes/{index}/splits/mark-for-deletion` | PUT | Mark splits for deletion |

**Sources:** [quickwit/quickwit-serve/src/index_api/rest_handler.rs:101-103](), [docs/reference/rest-api.md:508-611]()

## Request and Response Handling

### Content Type and Response Formatting

The REST API supports multiple configuration formats and output styles.

```mermaid
graph LR
    subgraph "Input Parsing"
        CTHeader["Content-Type Header"]
        ConfigF["ConfigFormat Enum"]
        CTHeader -->|"application/json"| ConfigF
    end
    
    subgraph "Output Formatting"
        QSFormat["'format' Query Param"]
        BodyF["BodyFormat Enum"]
        QSFormat -->|"pretty_json"| BodyF
    end
```

- **Input:** `extract_config_format` detects format from `Content-Type`. [quickwit/quickwit-serve/src/format.rs:44-58]()
- **Output:** `extract_format_from_qs` detects format from the `format` query parameter. [quickwit/quickwit-serve/src/format.rs:88-100]()

**Sources:** [quickwit/quickwit-serve/src/format.rs:17-119]()

### Request Decompression

The API handles compressed payloads (gzip/zstd) transparently using filters defined in `quickwit-serve`. [quickwit/quickwit-serve/src/rest.rs:81-112]()

**Sources:** [quickwit/quickwit-serve/src/rest.rs:81-112]()

### Standard Response Structure

All responses are wrapped in `into_rest_api_response`, which converts internal results into `RestApiResponse` with proper HTTP status codes and formatting. [quickwit/quickwit-serve/src/rest_api_response.rs:27-39]()

**Sources:** [quickwit/quickwit-serve/src/rest_api_response.rs]()

## Error Handling

Quickwit uses a centralized error recovery mechanism in `warp`.

### Error Recovery Pipeline

```mermaid
graph TB
    Handler["Route Handler"]
    Rejection["warp::Rejection"]
    
    subgraph "Recovery Chain [rest.rs]"
        RecoverFn["recover_fn()"]
        GetStatus["get_status_with_error()"]
        RecoverFinal["recover_fn_final()"]
    end
    
    Handler -->|Error| Rejection
    Rejection --> RecoverFn
    RecoverFn --> GetStatus
    RecoverFn -->|Unhandled| RecoverFinal
```

- **`recover_fn`**: Translates `RestApiError` into HTTP responses. [quickwit/quickwit-serve/src/rest.rs:365-373]()
- **`get_status_with_error`**: Maps specific internal errors (e.g., `InvalidArgument`, `NotFound`) to HTTP status codes. [quickwit/quickwit-serve/src/rest.rs:398-480]()

**Sources:** [quickwit/quickwit-serve/src/rest.rs:353-480]()

## OpenAPI Specification

Quickwit auto-generates its OpenAPI specification using the `utoipa` crate.

### OpenAPI Generation

Each API module (Search, Index, Ingest, etc.) defines an `OpenApi` struct with path and component macros. [quickwit/quickwit-serve/src/index_api/rest_handler.rs:48-67]()

The complete specification is built in `openapi.rs` by merging all sub-modules. [quickwit/quickwit-serve/src/openapi.rs:41-106]()

**Endpoints:**
- `/openapi.json`: Returns the raw JSON specification. [quickwit/quickwit-serve/src/rest.rs:149-153]()
- `/ui/api-playground`: Provides a Swagger UI for interactive API testing. [docs/reference/rest-api.md:13-13]()

**Sources:** [quickwit/quickwit-serve/src/openapi.rs](), [quickwit/quickwit-serve/src/rest.rs:149-153]()

## Middleware and Features

### Tower Middleware Stack

Quickwit uses `tower::ServiceBuilder` to apply layers to the REST server: [quickwit/quickwit-serve/src/rest.rs:207-220]()

1. **CompressionLayer**: Supports gzip and zstd for responses. [quickwit/quickwit-serve/src/rest.rs:212-218]()
2. **CorsLayer**: Configured via `NodeConfig.rest_config.cors_allow_origins`. [quickwit/quickwit-serve/src/rest.rs:482-525]()
3. **Request Counter**: Logs request metrics (duration, count) for Prometheus. [quickwit/quickwit-serve/src/rest.rs:135-147]()

### TLS and Security

The server supports TLS if `NodeConfig.rest_config.tls` is provided. [quickwit/quickwit-serve/src/rest.rs:527-575]()
- Uses `rustls` for secure communication.
- Supports optional client certificate validation (mTLS). [quickwit/quickwit-serve/src/rest.rs:548-552]()

**Sources:** [quickwit/quickwit-serve/src/rest.rs:81-277](), [quickwit/quickwit-serve/src/rest.rs:482-575]()

---

# Page: Elasticsearch API Compatibility

# Elasticsearch API Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration/index-config.md](docs/configuration/index-config.md)
- [docs/internals/scroll.md](docs/internals/scroll.md)
- [docs/reference/es_compatible_api.md](docs/reference/es_compatible_api.md)
- [quickwit/quickwit-config/Cargo.toml](quickwit/quickwit-config/Cargo.toml)
- [quickwit/quickwit-config/src/index_config/mod.rs](quickwit/quickwit-config/src/index_config/mod.rs)
- [quickwit/quickwit-config/src/lib.rs](quickwit/quickwit-config/src/lib.rs)
- [quickwit/quickwit-config/src/merge_policy_config.rs](quickwit/quickwit-config/src/merge_policy_config.rs)
- [quickwit/quickwit-config/src/source_config/mod.rs](quickwit/quickwit-config/src/source_config/mod.rs)
- [quickwit/quickwit-config/src/source_config/serialize.rs](quickwit/quickwit-config/src/source_config/serialize.rs)
- [quickwit/quickwit-indexing/Cargo.toml](quickwit/quickwit-indexing/Cargo.toml)
- [quickwit/quickwit-query/src/elastic_query_dsl/match_bool_prefix.rs](quickwit/quickwit-query/src/elastic_query_dsl/match_bool_prefix.rs)
- [quickwit/quickwit-query/src/elastic_query_dsl/match_phrase_query.rs](quickwit/quickwit-query/src/elastic_query_dsl/match_phrase_query.rs)
- [quickwit/quickwit-query/src/elastic_query_dsl/match_query.rs](quickwit/quickwit-query/src/elastic_query_dsl/match_query.rs)
- [quickwit/quickwit-query/src/elastic_query_dsl/mod.rs](quickwit/quickwit-query/src/elastic_query_dsl/mod.rs)
- [quickwit/quickwit-query/src/elastic_query_dsl/multi_match.rs](quickwit/quickwit-query/src/elastic_query_dsl/multi_match.rs)
- [quickwit/quickwit-query/src/elastic_query_dsl/phrase_prefix_query.rs](quickwit/quickwit-query/src/elastic_query_dsl/phrase_prefix_query.rs)
- [quickwit/quickwit-query/src/elastic_query_dsl/query_string_query.rs](quickwit/quickwit-query/src/elastic_query_dsl/query_string_query.rs)
- [quickwit/quickwit-query/src/elastic_query_dsl/string_or_struct.rs](quickwit/quickwit-query/src/elastic_query_dsl/string_or_struct.rs)
- [quickwit/quickwit-search/src/scroll_context.rs](quickwit/quickwit-search/src/scroll_context.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/bulk.rs](quickwit/quickwit-serve/src/elasticsearch_api/bulk.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/bulk_v2.rs](quickwit/quickwit-serve/src/elasticsearch_api/bulk_v2.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/filter.rs](quickwit/quickwit-serve/src/elasticsearch_api/filter.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/mod.rs](quickwit/quickwit-serve/src/elasticsearch_api/mod.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/model/cat_indices.rs](quickwit/quickwit-serve/src/elasticsearch_api/model/cat_indices.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/model/error.rs](quickwit/quickwit-serve/src/elasticsearch_api/model/error.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/model/mod.rs](quickwit/quickwit-serve/src/elasticsearch_api/model/mod.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/model/search_query_params.rs](quickwit/quickwit-serve/src/elasticsearch_api/model/search_query_params.rs)
- [quickwit/quickwit-serve/src/elasticsearch_api/rest_handler.rs](quickwit/quickwit-serve/src/elasticsearch_api/rest_handler.rs)
- [quickwit/quickwit-serve/src/rest_api_response.rs](quickwit/quickwit-serve/src/rest_api_response.rs)
- [quickwit/rest-api-tests/scenarii/es_compatibility/0014-multi-match-query.yaml](quickwit/rest-api-tests/scenarii/es_compatibility/0014-multi-match-query.yaml)
- [quickwit/rest-api-tests/scenarii/es_compatibility/0016-misc-query.yaml](quickwit/rest-api-tests/scenarii/es_compatibility/0016-misc-query.yaml)

</details>



This document details Quickwit's Elasticsearch API compatibility layer, which allows users to leverage Elasticsearch-compatible client libraries and tools with Quickwit. This API aims to facilitate migrations and integrations with existing workflows that were built for Elasticsearch or OpenSearch.

The Elasticsearch API in Quickwit implements a subset of the Elasticsearch REST API endpoints with compatible semantics while leveraging Quickwit's architecture under the hood. This page documents the supported endpoints, request/response formats, and important implementation details.

## API Overview

### Endpoint Prefix and Format

All Elasticsearch-compatible API endpoints are prefixed with `/api/v1/_elastic/`. This prefix is handled by the `elastic_api_handlers` function in the serve module, which registers all ES-compatible routes. [quickwit/quickwit-serve/src/elasticsearch_api/mod.rs:60-70]()

```
http://your-quickwit-server.com:7280/api/v1/_elastic/...
```

The routing is implemented using Warp filters that match HTTP methods (GET, POST, DELETE) and path segments to appropriate handler functions. [quickwit/quickwit-serve/src/elasticsearch_api/filter.rs:41-389]()

### Architecture

The Elasticsearch compatibility layer translates ES API requests into Quickwit operations through a series of filters and handlers:

#### API Request Flow

```mermaid
flowchart TD
    ESClient["ES Client"] --> WarpFilter["warp::Filter<br/>elastic_api_handlers"]
    
    subgraph "Filter Layer"
        WarpFilter --> PathFilter["Path Matching<br/>e.g. elastic_search_filter"]
        PathFilter --> MethodFilter["HTTP Method<br/>GET/POST/DELETE"]
        MethodFilter --> ParamExtraction["Parameter Extraction<br/>extract_index_id_patterns"]
    end
    
    subgraph "Handler Layer"
        ParamExtraction --> HandlerFn["Handler Function<br/>e.g. es_compat_search_handler"]
        HandlerFn --> RequestConversion["Convert ES Request<br/>to SearchRequest"]
    end
    
    subgraph "Core Services"
        RequestConversion --> SearchService["SearchService"]
        RequestConversion --> IngestRouterService["IngestRouterServiceClient"]
        RequestConversion --> MetastoreService["MetastoreServiceClient"]
        SearchService --> ResponseConversion["Convert to ES Response<br/>make_elastic_api_response"]
        IngestRouterService --> ResponseConversion
        MetastoreService --> ResponseConversion
    end
    
    ResponseConversion --> ESClient
```

The implementation uses Warp's filter combinators to build the routing tree. Each endpoint is defined as a filter chain that extracts parameters, validates input, calls handler functions, and formats responses.

Sources: [quickwit/quickwit-serve/src/elasticsearch_api/mod.rs:60-119](), [quickwit/quickwit-serve/src/elasticsearch_api/filter.rs:41-125]()

## Supported Endpoints

The following Elasticsearch-compatible endpoints are implemented in Quickwit. Each endpoint is registered via a Warp filter in `elastic_api_handlers`. [quickwit/quickwit-serve/src/elasticsearch_api/mod.rs:60-119]()

| Endpoint | HTTP Method | Handler Function | Description |
|----------|------------|------------------|-------------|
| `/_elastic` | GET | `es_compat_cluster_info_handler` | Returns cluster information including version |
| `/_elastic/_search` | GET/POST | `es_compat_search_handler` | Search across all indices |
| `/_elastic/{index}/_search` | GET/POST | `es_compat_index_search_handler` | Search in specific index(es) |
| `/_elastic/{index}/_count` | GET/POST | `es_compat_index_count_handler` | Count documents in index |
| `/_elastic/_msearch` | POST | `es_compat_index_multi_search_handler` | Execute multiple searches in single request |
| `/_elastic/_bulk` | POST | `es_compat_bulk_handler` | Bulk document ingestion |
| `/_elastic/{index}/_bulk` | POST | `es_compat_index_bulk_handler` | Bulk ingestion with default index |
| `/_elastic/_search/scroll` | GET/POST | `es_compat_scroll_handler` | Paginate through large result sets |
| `/_elastic/{index}/_field_caps` | GET/POST | `es_compat_index_field_capabilities_handler` | Query field capabilities |
| `/_elastic/_field_caps` | GET/POST | `es_compat_field_capabilities_handler` | Query field capabilities across indices |
| `/_elastic/{index}/_stats` | GET | `es_compat_index_stats_handler` | Get index statistics |
| `/_elastic/_stats` | GET | `es_compat_stats_handler` | Get cluster-wide statistics |
| `/_elastic/{index}` | DELETE | `es_compat_delete_index_handler` | Delete an index |
| `/_elastic/_cluster/health` | GET | `es_compat_cluster_health_handler` | Get cluster health status |
| `/_elastic/_cat/indices` | GET | `es_compat_cat_indices_handler` | List all indices in CAT format |
| `/_elastic/{index}/_cat/indices` | GET | `es_compat_index_cat_indices_handler` | Get index info in CAT format |
| `/_elastic/_resolve/index/{index}` | GET | `es_compat_resolve_index_handler` | Resolve index patterns to concrete indices |

Sources: [quickwit/quickwit-serve/src/elasticsearch_api/filter.rs:41-389](), [quickwit/quickwit-serve/src/elasticsearch_api/mod.rs:60-119]()

## Request Processing Flow

### Search Request Processing

The `es_compat_index_search_handler` processes Elasticsearch search requests through the following stages:

```mermaid
flowchart TD
    ESRequest["POST /_elastic/myindex/_search<br/>{query: {...}}"]
    
    subgraph "Filter Layer"
        ESRequest --> ExtractIndexPatterns["extract_index_id_patterns<br/>Resolve index patterns"]
        ExtractIndexPatterns --> ExtractParams["warp::query::<br/>SearchQueryParams"]
        ExtractParams --> ParseBody["json_or_empty::<br/>SearchBody"]
    end
    
    subgraph "Handler: es_compat_index_search"
        ParseBody --> BuildSearchRequest["build_search_request<br/>Convert to quickwit_proto::search::SearchRequest"]
        BuildSearchRequest --> ValidateRequest["validate_index_id_pattern"]
    end
    
    subgraph "Core Search Execution"
        ValidateRequest --> SearchService["search_service.search<br/>Execute distributed search"]
        SearchService --> SplitPruning["Metastore: prune splits<br/>by time range, tags"]
    end
    
    subgraph "Response Transformation"
        SplitPruning --> ConvertResponse["convert_to_es_search_response<br/>Map to ElasticsearchResponse"]
        ConvertResponse --> ReturnJSON["make_elastic_api_response<br/>Return JSON response"]
    end
    
    ReturnJSON --> ESRequest
```

Key functions involved:
- `build_list_field_request_for_es_api`: Converts ES field requests. [quickwit/quickwit-serve/src/elasticsearch_api/rest_handler.rs:64]()
- `make_elastic_api_response`: Transforms results to ES-compatible format with `X-Elastic-Product` header. [quickwit/quickwit-serve/src/elasticsearch_api/mod.rs:150-159]()

Sources: [quickwit/quickwit-serve/src/elasticsearch_api/rest_handler.rs:304-417](), [quickwit/quickwit-serve/src/elasticsearch_api/mod.rs:112-116]()

## Key Features

### 1. Bulk API

The bulk API allows batch ingestion of documents. Quickwit provides two implementations, with v2 being the modern standard.

#### Bulk API v2

The v2 implementation uses `IngestRouterServiceClient` for improved reliability with write-ahead log (WAL) replication:

```mermaid
flowchart TD
    BulkRequest["POST /_elastic/_bulk<br/>NDJSON payload"]
    
    subgraph "Parsing: elastic_bulk_ingest_v2"
        BulkRequest --> SplitLines["lines() function<br/>Split NDJSON"]
        SplitLines --> ParseAction["Parse BulkAction line<br/>{create: {_index, _id}}"]
        ParseAction --> GroupByIndex["IngestRequestV2Builder.add_doc<br/>Group by index_id"]
    end
    
    subgraph "Ingestion: IngestRouterService"
        GroupByIndex --> IngestRouter["ingest_router.ingest<br/>(IngestRequestV2)"]
        IngestRouter --> WALReplication["Write to ingester WAL<br/>with replication"]
    end
    
    subgraph "Response: ElasticBulkResponse"
        WALReplication --> BuildResponse["make_elastic_bulk_response_v2<br/>items: [success/failure]"]
        BuildResponse --> ReturnJSON["Return JSON<br/>{took, errors, items}"]
    end
    
    ReturnJSON --> BulkRequest
```

Key components:
- `BulkAction`: Enum containing `Create`, `Index`, `Delete`, `Update`. [quickwit/quickwit-serve/src/elasticsearch_api/bulk_v2.rs:96]()
- `ElasticBulkResponse`: Contains per-item status in `items` array. [quickwit/quickwit-serve/src/elasticsearch_api/bulk_v2.rs:35-41]()
- `IngestRequestV2Builder`: Utility to batch documents for the router. [quickwit/quickwit-serve/src/elasticsearch_api/bulk_v2.rs:90]()

Sources: [quickwit/quickwit-serve/src/elasticsearch_api/bulk_v2.rs:83-167](), [quickwit/quickwit-serve/src/elasticsearch_api/mod.rs:75-82]()

### 2. Search API

The search API (`/_elastic/{index}/_search`) accepts Elasticsearch query DSL and translates it to Quickwit's internal `SearchRequest` format.

#### Supported Query Parameters

Quickwit implements a subset of ES search parameters: [quickwit/quickwit-serve/src/elasticsearch_api/model/search_query_params.rs:31-153]()
- `from` / `size`: Pagination.
- `q`: Lucene-style query string.
- `sort`: Field-based sorting.
- `scroll`: Context duration for pagination.
- `track_total_hits`: Accurate or approximate hit counts.

Sources: [quickwit/quickwit-serve/src/elasticsearch_api/model/search_query_params.rs:31-153](), [docs/reference/es_compatible_api.md:127-151]()

### 3. Query DSL Support

Quickwit supports various ES query types via translation to Tantivy queries:

| Query Type | Description |
|------------|-------------|
| `query_string` | Full-text search with complex syntax. [quickwit/quickwit-query/src/elastic_query_dsl/query_string_query.rs]() |
| `bool` | Logical combinations (must, should, must_not). [quickwit/quickwit-query/src/elastic_query_dsl/mod.rs]() |
| `match` | Analyzed text matching. [quickwit/quickwit-query/src/elastic_query_dsl/match_query.rs]() |
| `multi_match` | Search across multiple fields. [quickwit/quickwit-query/src/elastic_query_dsl/multi_match.rs]() |
| `term` / `terms` | Exact value matching. [quickwit/quickwit-query/src/elastic_query_dsl/mod.rs]() |

Sources: [docs/reference/es_compatible_api.md:368-500](), [quickwit/quickwit-query/src/elastic_query_dsl/mod.rs]()

### 4. Scroll API

The scroll API provides paginated access to large result sets by maintaining a server-side scroll context.

The `ScrollContext` maintains the state needed for pagination, including split metadata and original search parameters. [quickwit/quickwit-search/src/scroll_context.rs:47-122]()

- **Maximum TTL**: Limited to 30 minutes. [quickwit/quickwit-search/src/scroll_context.rs:214]()
- **Scroll ID**: Encodes context and offset information. [quickwit/quickwit-search/src/scroll_context.rs:172-214]()

Sources: [quickwit/quickwit-search/src/scroll_context.rs:47-214](), [docs/internals/scroll.md:1-78]()

## Implementation Details

### Error Handling

The `ElasticsearchError` type translates Quickwit errors into Elasticsearch-compatible error responses with appropriate HTTP status codes. [quickwit/quickwit-serve/src/elasticsearch_api/model/error.rs:15-195]()

- `StatusCode::NOT_FOUND`: For missing indices.
- `StatusCode::BAD_REQUEST`: For malformed queries or bulk actions.

Sources: [quickwit/quickwit-serve/src/elasticsearch_api/model/error.rs:15-195](), [quickwit/quickwit-serve/src/elasticsearch_api/mod.rs:154-157]()

### Index Pattern Resolution

The `resolve_index_patterns` function handles wildcard index patterns (e.g., `logs-*`) by querying the metastore. [quickwit/quickwit-serve/src/elasticsearch_api/rest_handler.rs:39-40]()

Sources: [quickwit/quickwit-serve/src/elasticsearch_api/rest_handler.rs:39-40](), [quickwit/quickwit-config/src/lib.rs:156-176]()

## Limitations and Compatibility Notes

- **Immutable Identity**: Quickwit does not support document-level updates or deletions via `_id`. The `_id` field in bulk requests is accepted but not used for identity. [docs/reference/es_compatible_api.md:44-49]()
- **Bulk Payload**: Limited to 10MB by default. [docs/reference/es_compatible_api.md:51-53]()
- **CAT API**: Returns a simplified subset of information. [quickwit/quickwit-serve/src/elasticsearch_api/rest_handler.rs:48-50]()

Sources: [docs/reference/es_compatible_api.md:7-53](), [quickwit/quickwit-serve/src/elasticsearch_api/bulk_v2.rs:52-60]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/rest-api.md](docs/reference/rest-api.md)
- [quickwit/quickwit-cli/src/cli.rs](quickwit/quickwit-cli/src/cli.rs)
- [quickwit/quickwit-cli/src/cli_doc_ext.toml](quickwit/quickwit-cli/src/cli_doc_ext.toml)
- [quickwit/quickwit-cli/src/generate_markdown.rs](quickwit/quickwit-cli/src/generate_markdown.rs)
- [quickwit/quickwit-cli/src/index.rs](quickwit/quickwit-cli/src/index.rs)
- [quickwit/quickwit-cli/src/lib.rs](quickwit/quickwit-cli/src/lib.rs)
- [quickwit/quickwit-cli/src/main.rs](quickwit/quickwit-cli/src/main.rs)
- [quickwit/quickwit-cli/src/service.rs](quickwit/quickwit-cli/src/service.rs)
- [quickwit/quickwit-cli/src/source.rs](quickwit/quickwit-cli/src/source.rs)
- [quickwit/quickwit-cli/src/split.rs](quickwit/quickwit-cli/src/split.rs)
- [quickwit/quickwit-cli/src/tool.rs](quickwit/quickwit-cli/src/tool.rs)
- [quickwit/quickwit-cli/tests/cli.rs](quickwit/quickwit-cli/tests/cli.rs)
- [quickwit/quickwit-cli/tests/helpers.rs](quickwit/quickwit-cli/tests/helpers.rs)
- [quickwit/quickwit-integration-tests/src/test_utils/cluster_sandbox.rs](quickwit/quickwit-integration-tests/src/test_utils/cluster_sandbox.rs)
- [quickwit/quickwit-rest-client/Cargo.toml](quickwit/quickwit-rest-client/Cargo.toml)
- [quickwit/quickwit-rest-client/src/models.rs](quickwit/quickwit-rest-client/src/models.rs)
- [quickwit/quickwit-rest-client/src/rest_client.rs](quickwit/quickwit-rest-client/src/rest_client.rs)
- [quickwit/quickwit-serve/src/build_info.rs](quickwit/quickwit-serve/src/build_info.rs)
- [quickwit/quickwit-serve/src/cluster_api/rest_handler.rs](quickwit/quickwit-serve/src/cluster_api/rest_handler.rs)
- [quickwit/quickwit-serve/src/format.rs](quickwit/quickwit-serve/src/format.rs)
- [quickwit/quickwit-serve/src/index_api/rest_handler.rs](quickwit/quickwit-serve/src/index_api/rest_handler.rs)
- [quickwit/quickwit-serve/src/indexing_api/rest_handler.rs](quickwit/quickwit-serve/src/indexing_api/rest_handler.rs)
- [quickwit/quickwit-serve/src/node_info_handler.rs](quickwit/quickwit-serve/src/node_info_handler.rs)

</details>



The Quickwit CLI (`quickwit`) is a command-line interface for managing Quickwit clusters, indexes, sources, and splits. It provides both operational commands (starting services) and management commands (creating/deleting indexes, ingesting data, executing searches). This page documents the CLI's architecture, command structure, arguments, and execution patterns.

For REST API operations, see [REST API](#3.1). For configuration of nodes and services, see [Node Configuration](#4.1).

## CLI Architecture

The Quickwit CLI is structured as a hierarchical command system where top-level commands have subcommands. The main binary is built in [quickwit/quickwit-cli/src/main.rs]() and uses the `clap` crate for argument parsing.

### Command Hierarchy

```mermaid
graph TB
    quickwit["quickwit<br/>(main binary)"]
    
    run["run<br/>RunCliCommand"]
    index["index<br/>IndexCliCommand"]
    source["source<br/>SourceCliCommand"]
    split["split<br/>SplitCliCommand"]
    tool["tool<br/>ToolCliCommand"]
    
    quickwit --> run
    quickwit --> index
    quickwit --> source
    quickwit --> split
    quickwit --> tool
    
    index --> index_create["create<br/>CreateIndexArgs"]
    index --> index_update["update<br/>UpdateIndexArgs"]
    index --> index_delete["delete<br/>DeleteIndexArgs"]
    index --> index_clear["clear<br/>ClearIndexArgs"]
    index --> index_describe["describe<br/>DescribeIndexArgs"]
    index --> index_list["list<br/>ListIndexesArgs"]
    index --> index_ingest["ingest<br/>IngestDocsArgs"]
    index --> index_search["search<br/>SearchIndexArgs"]
    
    source --> source_create["create<br/>CreateSourceArgs"]
    source --> source_update["update<br/>UpdateSourceArgs"]
    source --> source_delete["delete<br/>DeleteSourceArgs"]
    source --> source_enable["enable<br/>ToggleSourceArgs"]
    source --> source_disable["disable<br/>ToggleSourceArgs"]
    source --> source_list["list<br/>ListSourcesArgs"]
    source --> source_describe["describe<br/>DescribeSourceArgs"]
    source --> source_reset["reset-checkpoint<br/>ResetSourceCheckpointArgs"]
    
    split --> split_list["list<br/>ListSplitsArgs"]
    split --> split_describe["describe<br/>DescribeSplitArgs"]
    split --> split_mark["mark-for-deletion<br/>MarkSplitsForDeletionArgs"]
    
    tool --> tool_local_ingest["local-ingest<br/>LocalIngestDocsArgs"]
    tool --> tool_local_search["local-search<br/>LocalSearchArgs"]
    tool --> tool_gc["gc<br/>GarbageCollectIndexArgs"]
    tool --> tool_merge["merge<br/>MergeArgs"]
    tool --> tool_extract["extract-split<br/>ExtractSplitArgs"]
```

**Command Parsing Flow:** The CLI uses `build_cli()` in [quickwit/quickwit-cli/src/cli.rs:26-53]() to construct the command tree. Each command group implements a `parse_cli_args` method that converts `ArgMatches` into strongly-typed argument structs.

Sources: [quickwit/quickwit-cli/src/cli.rs:26-53](), [quickwit/quickwit-cli/src/main.rs:80-129](), [quickwit/quickwit-cli/src/index.rs:50-196](), [quickwit/quickwit-cli/src/source.rs:33-152](), [quickwit/quickwit-cli/src/split.rs:31-152]()

### Command Execution Model

```mermaid
graph LR
    CLI["CLI Entry Point<br/>main.rs:42-63"]
    Parse["Argument Parsing<br/>CliCommand::parse_cli_args"]
    Logging["Setup Logging<br/>setup_logging_and_tracing"]
    Execute["Command Execution<br/>command.execute()"]
    
    CLI --> Parse
    Parse --> Logging
    Logging --> Execute
    
    Execute --> RunCmd["RunCliCommand::execute<br/>Starts services"]
    Execute --> IndexCmd["IndexCliCommand::execute<br/>REST client calls"]
    Execute --> SourceCmd["SourceCliCommand::execute<br/>REST client calls"]
    Execute --> SplitCmd["SplitCliCommand::execute<br/>REST client calls"]
    Execute --> ToolCmd["ToolCliCommand::execute<br/>Direct operations"]
    
    IndexCmd --> RestClient["QuickwitClient<br/>REST API calls"]
    SourceCmd --> RestClient
    SplitCmd --> RestClient
    
    RunCmd --> ServeQuickwit["serve_quickwit()<br/>Start node services"]
    
    ToolCmd --> LocalOps["Local Operations<br/>direct metastore/storage"]
```

**Execution Context:** Commands are executed in an async context created by a `tokio` runtime in [quickwit/quickwit-cli/src/main.rs:50-58](). The runtime is configured with `QW_TOKIO_RUNTIME_NUM_THREADS` environment variable, defaulting to `num_cpus / 3` threads [quickwit/quickwit-cli/src/main.rs:33-40]().

Sources: [quickwit/quickwit-cli/src/main.rs:42-129](), [quickwit/quickwit-cli/src/cli.rs:55-98](), [quickwit/quickwit-cli/src/service.rs:108-151]()

## Common Arguments and Client Configuration

Most management commands (`index`, `source`, `split`) require connecting to a Quickwit cluster. These commands share a common set of client arguments defined in `ClientArgs`.

### Client Arguments Structure

| Argument | Environment Variable | Default | Description |
|----------|---------------------|---------|-------------|
| `--endpoint` | `QW_CLUSTER_ENDPOINT` | `http://127.0.0.1:7280` | Quickwit cluster endpoint URL |
| `--timeout` | - | Command-specific | Request timeout duration |
| `--connect-timeout` | - | `5s` | Connection timeout duration |
| `--commit-timeout` | - | - | Commit wait timeout (ingest only) |
| `--retries` | - | `0` | Maximum retry attempts |

**Timeout Defaults by Command:**
- Search: 1 minute [quickwit/quickwit-rest-client/src/rest_client.rs:46]()
- Ingest (auto commit): 1 minute [quickwit/quickwit-rest-client/src/rest_client.rs:47]()
- Ingest (force/wait): 30 minutes [quickwit/quickwit-rest-client/src/rest_client.rs:48]()
- Other operations: 10 seconds [quickwit/quickwit-rest-client/src/rest_client.rs:45]()

Defined in [quickwit/quickwit-cli/src/lib.rs:78-109]() and [quickwit/quickwit-rest-client/src/rest_client.rs:41-49]().

### ClientArgs to QuickwitClient Mapping

```mermaid
graph LR
    Args["ClientArgs<br/>lib.rs:123-141"]
    
    endpoint["cluster_endpoint: Url"]
    connect["connect_timeout: Option&lt;Timeout&gt;"]
    timeout["timeout: Option&lt;Timeout&gt;"]
    commit["commit_timeout: Option&lt;Timeout&gt;"]
    retries["num_retries: u32"]
    
    Args --> endpoint
    Args --> connect
    Args --> timeout
    Args --> commit
    Args --> retries
    
    Builder["QuickwitClientBuilder<br/>rest_client.rs:131-152"]
    
    endpoint --> Builder
    connect --> Builder
    timeout --> Builder
    commit --> Builder
    retries --> Builder
    
    Client["QuickwitClient<br/>rest_client.rs:236-250"]
    
    Builder --> Client
    
    Transport["Transport<br/>rest_client.rs:50-54"]
    RetryMiddleware["RetryTransientMiddleware<br/>ExponentialBackoff"]
    
    Client --> Transport
    Transport --> RetryMiddleware
```

**Client Construction:** The `ClientArgs::client_builder()` method in [quickwit/quickwit-cli/src/lib.rs:144-158]() creates a `QuickwitClientBuilder` which builds a `QuickwitClient` with retry middleware and timeouts configured.

Sources: [quickwit/quickwit-cli/src/lib.rs:123-209](), [quickwit/quickwit-rest-client/src/rest_client.rs:131-152]()

### Global Arguments

| Argument | Environment Variable | Description |
|----------|---------------------|-------------|
| `--config` | `QW_CONFIG` | Node config file path (for `run` and `tool` commands) |
| `--no-color` | `NO_COLOR` | Disable ANSI colors in output |

Defined in `build_cli()` at [quickwit/quickwit-cli/src/cli.rs:26-53]() and `config_cli_arg()` at [quickwit/quickwit-cli/src/lib.rs:68-76]().

Sources: [quickwit/quickwit-cli/src/cli.rs:26-53](), [quickwit/quickwit-cli/src/lib.rs:68-76]()

## Command Groups

### Run Command

The `run` command starts a Quickwit node with specified services. This is the primary operational command for deploying Quickwit.

**Syntax:** `quickwit run [--config <path>] [--service <service>]...`

**Arguments:**
- `--config`: Path to node configuration file (default: `config/quickwit.yaml`)
- `--service`: Services to enable (repeatable). If omitted, all services are started.

**Valid Services:** `indexer`, `searcher`, `metastore`, `control-plane`, `janitor` [quickwit/quickwit-cli/src/service.rs:42]()

**Implementation:** `RunCliCommand` in [quickwit/quickwit-cli/src/service.rs:48-52]() with execution in [quickwit/quickwit-cli/src/service.rs:108-151]().

```mermaid
graph TB
    RunCommand["RunCliCommand::execute<br/>service.rs:108-151"]
    
    LoadConfig["load_node_config<br/>lib.rs"]
    Telemetry["start_telemetry_loop<br/>quickwit_telemetry"]
    StartRuntimes["start_actor_runtimes<br/>lib.rs"]
    
    RunCommand --> LoadConfig
    LoadConfig --> Telemetry
    Telemetry --> StartRuntimes
    
    ServeQuickwit["serve_quickwit<br/>quickwit_serve"]
    
    StartRuntimes --> ServeQuickwit
    
    ShutdownSignal["Shutdown Signal<br/>SIGINT/SIGTERM"]
    InterruptHandler["listen_interrupt<br/>service.rs:54-76"]
    SigtermHandler["listen_sigterm<br/>service.rs:78-84"]
    
    ShutdownSignal --> InterruptHandler
    ShutdownSignal --> SigtermHandler
    
    InterruptHandler --> ServeQuickwit
    SigtermHandler --> ServeQuickwit
```

**Graceful Shutdown:** The command listens for `SIGINT` (Ctrl+C) and `SIGTERM` signals. First signal initiates graceful shutdown; second signal forces immediate exit [quickwit/quickwit-cli/src/service.rs:54-84]().

Sources: [quickwit/quickwit-cli/src/service.rs:36-151](), [docs/reference/cli.md:67-141]()

### Index Commands

Index commands manage index lifecycle, data ingestion, and search operations.

#### Index Create

Creates a new index from an index configuration file.

**Syntax:** `quickwit index create --index-config <path> [--overwrite]`

**Arguments:**
- `--index-config`: Path to index configuration YAML/JSON file
- `--overwrite`: Delete existing index data and recreate

**Implementation:** Handled by `CreateIndexArgs` in [quickwit/quickwit-cli/src/index.rs:206-211]().

#### Index Update

Updates an existing index's configuration using PUT semantics (full replacement).

**Syntax:** `quickwit index update --index <id> --index-config <path> [--create]`

**Arguments:**
- `--index`: Target index ID
- `--index-config`: Path to updated index configuration
- `--create`: Create index if it doesn't exist

**Implementation:** Handled by `UpdateIndexArgs` in [quickwit/quickwit-cli/src/index.rs:214-220]().

Sources: [quickwit/quickwit-cli/src/index.rs:50-109](), [docs/reference/cli.md:143-202]()

#### Index Ingest

Ingests NDJSON documents via the Ingest API.

**Syntax:** `quickwit index ingest --index <id> [--input-path <path>] [--batch-size-limit <size>] [--wait|--force]`

**Arguments:**
- `--index`: Target index ID
- `--input-path`: Input file path (or stdin if omitted)
- `--batch-size-limit`: Maximum batch size (e.g., `8MB`)
- `--wait`: Wait for documents to be committed (auto commit)
- `--detailed-response`: Print detailed errors

**Implementation:** Handled by `IngestDocsArgs` in [quickwit/quickwit-cli/src/index.rs:229-236]().

Sources: [quickwit/quickwit-cli/src/index.rs:128-161](), [docs/reference/cli.md:329-383]()

#### Index Search

Executes a search query against an index.

**Syntax:** `quickwit index search --index <id> --query <query> [options]`

**Key Arguments:**
- `--query`: Query in Quickwit query language
- `--max-hits`: Maximum results (default: 20)
- `--start-offset`: Result offset (default: 0)
- `--search-fields`: Fields to search
- `--snippet-fields`: Fields for snippet highlighting
- `--start-timestamp`, `--end-timestamp`: Time range filters (seconds)
- `--aggregation`: JSON aggregation request

**Implementation:** Handled by `SearchIndexArgs` in [quickwit/quickwit-cli/src/index.rs:239-251]().

Sources: [quickwit/quickwit-cli/src/index.rs:163-194](), [docs/reference/cli.md:384-452]()

#### Index Management Commands

| Command | Purpose | Argument Struct |
|---------|---------|----------------|
| `clear` | Delete all splits and reset checkpoints | `ClearIndexArgs` [quickwit/quickwit-cli/src/index.rs:223-227]() |
| `delete` | Delete entire index | `DeleteIndexArgs` [quickwit/quickwit-cli/src/index.rs:254-258]() |
| `describe` | Show index statistics | `DescribeIndexArgs` [quickwit/quickwit-cli/src/index.rs:261-264]() |
| `list` | List all indexes | `ListIndexesArgs` [quickwit/quickwit-cli/src/index.rs:267-269]() |

Sources: [quickwit/quickwit-cli/src/index.rs:84-126](), [docs/reference/cli.md:203-327]()

### Source Commands

Source commands manage data ingestion sources (Kafka, Kinesis, etc.) for indexes.

#### Source Operations

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `create` | Add new source | `CreateSourceArgs` [quickwit/quickwit-cli/src/source.rs:155-159]() |
| `update` | Update existing source | `UpdateSourceArgs` [quickwit/quickwit-cli/src/source.rs:162-168]() |
| `enable` | Enable a source | `ToggleSourceArgs` [quickwit/quickwit-cli/src/source.rs:171-176]() |
| `disable` | Disable a source | `ToggleSourceArgs` [quickwit/quickwit-cli/src/source.rs:171-176]() |
| `delete` | Remove a source | `DeleteSourceArgs` [quickwit/quickwit-cli/src/source.rs:179-184]() |
| `list` | List index sources | `ListSourcesArgs` [quickwit/quickwit-cli/src/source.rs:194-197]() |
| `describe` | Show source details | `DescribeSourceArgs` [quickwit/quickwit-cli/src/source.rs:187-191]() |
| `reset-checkpoint` | Reset source checkpoint | `ResetSourceCheckpointArgs` [quickwit/quickwit-cli/src/source.rs:200-204]() |

Sources: [quickwit/quickwit-cli/src/source.rs:33-152](), [docs/reference/cli.md:475-659]()

### Tool Commands

Tool commands perform utility operations that often interact directly with storage or metastore without requiring a running cluster.

#### Tool Local Ingest

Indexes documents locally and uploads splits to the configured storage.

**Syntax:** `quickwit tool local-ingest --index <id> --input-path <path> [options]`

**Arguments:**
- `--index`: Target index ID
- `--input-path`: Input file path
- `--input-format`: Format (`json` default)
- `--transform-script`: VRL transformation script
- `--keep-cache`: Don't clear local cache upon completion

**Implementation:** `LocalIngestDocsArgs` in [quickwit/quickwit-cli/src/tool.rs:63-71]().

#### Tool Garbage Collect (GC)

Garbage collects stale staged splits and splits marked for deletion.

**Syntax:** `quickwit tool gc --index <id> [options]`

**Implementation:** `GarbageCollectIndexArgs` in [quickwit/quickwit-cli/src/tool.rs:91-96]().

Sources: [quickwit/quickwit-cli/src/tool.rs:66-147](), [docs/reference/cli.md:762-839]()

## Command Execution Patterns

### Remote Operations (Index/Source/Split Commands)

```mermaid
graph TB
    UserCommand["User Command<br/>e.g., index create"]
    
    ParseArgs["Parse ClientArgs<br/>ClientArgs::parse"]
    
    BuildClient["Build REST Client<br/>ClientArgs::client_builder()"]
    
    Client["QuickwitClient<br/>rest_client.rs"]
    
    RestCall["REST API Call<br/>e.g., client.indexes().create()"]
    
    HTTPRequest["HTTP Request<br/>POST /api/v1/indexes"]
    
    QuickwitServe["quickwit-serve<br/>REST Handler"]
    
    Response["Response Processing<br/>Display to user"]
    
    UserCommand --> ParseArgs
    ParseArgs --> BuildClient
    BuildClient --> Client
    Client --> RestCall
    RestCall --> HTTPRequest
    HTTPRequest --> QuickwitServe
    QuickwitServe --> Response
```

Sources: [quickwit/quickwit-cli/src/lib.rs:144-162](), [quickwit/quickwit-rest-client/src/rest_client.rs:94-129]()

### Local Operations (Tool Commands)

```mermaid
graph TB
    UserCommand["User Command<br/>e.g., tool gc"]
    
    ParseArgs["Parse Args<br/>--config path"]
    
    LoadConfig["load_node_config<br/>lib.rs"]
    
    GetResolvers["get_resolvers<br/>StorageResolver<br/>MetastoreResolver"]
    
    DirectAccess["Direct Access<br/>No REST client"]
    
    MetastoreOps["Metastore Operations<br/>metastore.list_splits()"]
    
    StorageOps["Storage Operations<br/>storage.delete()"]
    
    UserCommand --> ParseArgs
    ParseArgs --> LoadConfig
    LoadConfig --> GetResolvers
    GetResolvers --> DirectAccess
    DirectAccess --> MetastoreOps
    DirectAccess --> StorageOps
```

Sources: [quickwit/quickwit-cli/src/lib.rs:248-264](), [quickwit/quickwit-cli/src/tool.rs:447-575]()

## Testing Infrastructure

CLI commands are validated through unit tests for parsing and integration tests for execution.

- **Parsing Tests:** [quickwit/quickwit-cli/src/main.rs:143-798]() verify that CLI arguments map correctly to argument structs.
- **Integration Tests:** [quickwit/quickwit-cli/tests/cli.rs]() execute commands against a mock cluster or local environment.
- **Helpers:** [quickwit/quickwit-cli/tests/helpers.rs]() provide utilities for starting test nodes and creating temporary storage.

Sources: [quickwit/quickwit-cli/src/main.rs:143-798](), [quickwit/quickwit-cli/tests/cli.rs:51-1061]()

---

# Page: gRPC Services

# gRPC Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quickwit/quickwit-codegen/README.md](quickwit/quickwit-codegen/README.md)
- [quickwit/quickwit-codegen/example/Cargo.toml](quickwit/quickwit-codegen/example/Cargo.toml)
- [quickwit/quickwit-codegen/example/build.rs](quickwit/quickwit-codegen/example/build.rs)
- [quickwit/quickwit-codegen/example/src/codegen/hello.rs](quickwit/quickwit-codegen/example/src/codegen/hello.rs)
- [quickwit/quickwit-codegen/example/src/lib.rs](quickwit/quickwit-codegen/example/src/lib.rs)
- [quickwit/quickwit-codegen/src/codegen.rs](quickwit/quickwit-codegen/src/codegen.rs)
- [quickwit/quickwit-ingest/build.rs](quickwit/quickwit-ingest/build.rs)
- [quickwit/quickwit-ingest/src/codegen/ingest_service.rs](quickwit/quickwit-ingest/src/codegen/ingest_service.rs)
- [quickwit/quickwit-proto/build.rs](quickwit/quickwit-proto/build.rs)
- [quickwit/quickwit-proto/protos/quickwit/router.proto](quickwit/quickwit-proto/protos/quickwit/router.proto)
- [quickwit/quickwit-proto/src/cluster/mod.rs](quickwit/quickwit-proto/src/cluster/mod.rs)
- [quickwit/quickwit-proto/src/codegen/quickwit/quickwit.indexing.rs](quickwit/quickwit-proto/src/codegen/quickwit/quickwit.indexing.rs)
- [quickwit/quickwit-proto/src/codegen/quickwit/quickwit.ingest.router.rs](quickwit/quickwit-proto/src/codegen/quickwit/quickwit.ingest.router.rs)
- [quickwit/quickwit-proto/src/control_plane/mod.rs](quickwit/quickwit-proto/src/control_plane/mod.rs)
- [quickwit/quickwit-proto/src/developer/mod.rs](quickwit/quickwit-proto/src/developer/mod.rs)
- [quickwit/quickwit-proto/src/indexing/mod.rs](quickwit/quickwit-proto/src/indexing/mod.rs)
- [quickwit/quickwit-proto/src/lib.rs](quickwit/quickwit-proto/src/lib.rs)
- [quickwit/quickwit-proto/src/metastore/mod.rs](quickwit/quickwit-proto/src/metastore/mod.rs)

</details>



This document describes the internal gRPC service architecture in Quickwit, including service contracts, code generation, server setup, and middleware layers. Quickwit uses gRPC primarily for inter-node communication and internal service-to-service orchestration.

## Overview

Quickwit exposes multiple internal services via gRPC. The architecture relies on `tonic` for the gRPC implementation and a custom code generation layer built on `prost` to provide enhanced client/server capabilities like integrated actor support and middleware stacking.

Key features of the gRPC layer include:
- **Service-to-service communication**: Core services communicate via gRPC when distributed across nodes.
- **Middleware layers**: Comprehensive tower layers for metrics, retries, timeouts, and load shedding.
- **Actor Integration**: Clients can be built directly from `quickwit-actors` mailboxes.
- **Load balancing**: Dynamic load balancing across available service instances via `BalanceChannel`.

## Service Catalog

Quickwit defines its service contracts in `.proto` files which are then compiled into Rust code using `quickwit-codegen`.

| Service Name | Proto File | Purpose |
|--------------|------------|---------|
| `SearchService` | `search.proto` | Executes distributed search queries on splits. |
| `IngesterService` | `ingester.proto` | Manages write-ahead log (WAL) and document persistence for IngestV2. |
| `IndexingService` | `indexing.proto` | Manages indexing pipelines and task application. |
| `ControlPlaneService` | `control_plane.proto` | Orchestrates indexing tasks and shard allocation. |
| `MetastoreService` | `metastore.proto` | Source of truth for index, split, and shard metadata. |
| `IngestRouterService` | `router.proto` | Routes document batches to the correct ingester shards. |

**Sources:** [quickwit/quickwit-proto/build.rs:21-180](), [quickwit/quickwit-proto/src/lib.rs:30-42]()

## Code Generation Architecture

Quickwit uses a custom `Codegen` builder to wrap `prost-build`. This generator produces specialized `Client` and `Server` types that support Tower layers and Actor mailboxes natively.

### Natural Language to Code Entity Space: Codegen
```mermaid
graph TD
    Proto["Protobuf Definition (.proto)"] --> Builder["CodegenBuilder"]
    Builder -->|run| Codegen["quickwit_codegen::Codegen"]
    
    subgraph "Generated Code Entities"
        Trait["IndexingService (Trait)"]
        Client["IndexingServiceClient (Struct)"]
        Mailbox["IndexingServiceMailbox (Struct)"]
        Adapter["IndexingServiceGrpcClientAdapter (Struct)"]
    end
    
    Codegen --> Trait
    Codegen --> Client
    Codegen --> Mailbox
    Codegen --> Adapter
```
**Sources:** [quickwit/quickwit-codegen/src/codegen.rs:24-58](), [quickwit/quickwit-proto/src/indexing/mod.rs:32-35]()

## Core Service Details

### SearchService
The SearchService is the entry point for distributed queries. It implements a root-leaf pattern where a searcher can act as a "leaf" (searching local/remote splits) or a "root" (aggregating results from other searchers).

### IngesterService
The `IngesterService` manages the lifecycle of shards and their associated Write-Ahead Logs (WAL).

| RPC Method | Request Type | Purpose |
|------------|--------------|---------|
| `persist` | `PersistRequest` | Appends documents to the WAL and replicates to followers. |
| `open_fetch_stream` | `OpenFetchStreamRequest` | Streams records from the WAL to an indexing pipeline. |
| `init_shards` | `InitShardsRequest` | Initializes shard state on an ingester node. |

**Sources:** [quickwit/quickwit-proto/build.rs:135-180](), [quickwit/quickwit-ingest/src/codegen/ingest_service.rs:172-185]()

### IndexingService
The `IndexingService` is responsible for applying indexing plans assigned by the Control Plane.

```mermaid
sequenceDiagram
    participant CP as ControlPlane
    participant IS as IndexingService
    participant Pipeline as IndexingPipeline (Actor)
    
    CP->>IS: apply_indexing_plan(ApplyIndexingPlanRequest)
    IS->>IS: Diff current tasks vs requested
    IS->>Pipeline: Start/Stop/Update Actors
    IS-->>CP: ApplyIndexingPlanResponse
```
**Sources:** [quickwit/quickwit-proto/src/indexing/mod.rs:112-152](), [quickwit/quickwit-proto/src/codegen/quickwit/quickwit.indexing.rs:37-43]()

### ControlPlaneService
The `ControlPlaneService` acts as the cluster orchestrator. It handles shard management and indexing scheduling.

- `get_or_create_open_shards`: Called by routers to find where to send data [quickwit/quickwit-proto/src/control_plane/mod.rs:129-133]().
- `advise_reset_shards`: Used to coordinate WAL truncation and shard closure [quickwit/quickwit-proto/src/control_plane/mod.rs:135-139]().

## Service Middleware and Tower Layers

Quickwit heavily utilizes the `tower` ecosystem to wrap gRPC services with resilience and observability features.

### Client-Side Stack
When a service client is created, it is typically wrapped in a "Tower Layer Stack" which includes:
1. **Retry Layer**: Automatically retries transient gRPC errors.
2. **Timeout Layer**: Enforces strict deadlines on internal RPCs.
3. **Metrics Layer**: Exports Prometheus metrics for request duration and success rates.
4. **Load Shedding**: Drops requests when the target node is overloaded.

### Server-Side Interceptors
Quickwit uses gRPC interceptors to propagate OpenTelemetry context across service boundaries.

```rust
// Injects span context into gRPC metadata
pub struct SpanContextInterceptor;

impl Interceptor for SpanContextInterceptor {
    fn call(&mut self, mut request: tonic::Request<()>) -> Result<tonic::Request<()>, Status> {
        global::get_text_map_propagator(|propagator| {
            propagator.inject_context(
                &tracing::Span::current().context(),
                &mut MutMetadataMap(request.metadata_mut()),
            )
        });
        Ok(request)
    }
}
```
**Sources:** [quickwit/quickwit-proto/src/lib.rs:163-178](), [quickwit/quickwit-proto/src/lib.rs:204-208]()

## Error Handling

Internal gRPC errors are mapped to a unified `ServiceError` trait, ensuring consistent error codes across the cluster.

| Service Error Code | gRPC Status Code | Description |
|--------------------|------------------|-------------|
| `Internal` | `Internal` | Unexpected server-side failure. |
| `Timeout` | `DeadlineExceeded` | Request exceeded configured timeout. |
| `Unavailable` | `Unavailable` | Service is shutting down or node is unreachable. |
| `TooManyRequests` | `ResourceExhausted` | Load shedding or rate limiting triggered. |

**Sources:** [quickwit/quickwit-proto/src/indexing/mod.rs:41-52](), [quickwit/quickwit-proto/src/indexing/mod.rs:59-72](), [quickwit/quickwit-proto/src/control_plane/mod.rs:33-44]()

## Distributed Data Flow: IngestV2

The `IngestRouterService` serves as the entry point for document ingestion, routing batches to the `IngesterService`.

### Ingest Data Flow Diagram
```mermaid
graph TD
    Client["Ingest API / REST"] --> Router["IngestRouterService"]
    Router -->|1. Get Shards| CP["ControlPlaneService"]
    CP -->|2. Shard Metadata| MS["MetastoreService"]
    Router -->|3. Persist Documents| Ingester["IngesterService (Leader)"]
    Ingester -->|4. Replicate| Follower["IngesterService (Follower)"]
    Ingester -->|5. Write| WAL["MultiRecordLog (Disk)"]
```
**Sources:** [quickwit/quickwit-proto/src/codegen/quickwit/quickwit.ingest.router.rs:134-141](), [quickwit/quickwit-proto/src/metastore/mod.rs:62-66]()

## Summary of Protobuf Extensions

Quickwit uses several `prost` attributes to customize the generated Rust code for specific needs:
- **Serde Support**: Most messages derive `Serialize` and `Deserialize` for JSON compatibility [quickwit/quickwit-codegen/src/codegen.rs:36-39]().
- **Utoipa Support**: Messages derive `ToSchema` for OpenAPI documentation [quickwit/quickwit-codegen/src/codegen.rs:38]().
- **Bytes Abstraction**: Large buffers (like `doc_buffer`) use `bytes::Bytes` instead of `Vec<u8>` to allow zero-copy sharing [quickwit/quickwit-proto/build.rs:137-141]().
- **External Types**: Common types like `IndexUid` and `ShardId` are mapped to shared definitions in `quickwit-proto/src/types.rs` [quickwit/quickwit-proto/build.rs:43-47]().

**Sources:** [quickwit/quickwit-proto/build.rs:25-57](), [quickwit/quickwit-codegen/src/codegen.rs:132-151]()

---

# Page: Observability Integration

# Observability Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/images/grafana-ui-quickwit-datasource-plugin-success.png](docs/assets/images/grafana-ui-quickwit-datasource-plugin-success.png)
- [docs/assets/images/screenshot-grafana-tutorial-dashboard.png](docs/assets/images/screenshot-grafana-tutorial-dashboard.png)
- [docs/assets/images/screenshot-indexers-grafana-dashboard.png](docs/assets/images/screenshot-indexers-grafana-dashboard.png)
- [docs/assets/images/screenshot-quickwit-ui-docker-compose-logs.png](docs/assets/images/screenshot-quickwit-ui-docker-compose-logs.png)
- [docs/assets/images/screenshot-searchers-grafana-dashboard.png](docs/assets/images/screenshot-searchers-grafana-dashboard.png)
- [docs/get-started/tutorials/prometheus-metrics.md](docs/get-started/tutorials/prometheus-metrics.md)
- [docs/get-started/tutorials/trace-analytics-with-grafana.md](docs/get-started/tutorials/trace-analytics-with-grafana.md)
- [docs/get-started/tutorials/tutorial-hdfs-logs-distributed-search-aws-s3.md](docs/get-started/tutorials/tutorial-hdfs-logs-distributed-search-aws-s3.md)
- [docs/get-started/tutorials/tutorial-hdfs-logs.md](docs/get-started/tutorials/tutorial-hdfs-logs.md)
- [docs/get-started/tutorials/tutorial-jaeger.md](docs/get-started/tutorials/tutorial-jaeger.md)
- [docs/log-management/send-logs/send-docker-logs.md](docs/log-management/send-logs/send-docker-logs.md)
- [docs/operating/monitoring.md](docs/operating/monitoring.md)
- [docs/overview/index.md](docs/overview/index.md)
- [docs/overview/introduction.md](docs/overview/introduction.md)
- [docs/reference/metrics.md](docs/reference/metrics.md)
- [monitoring/grafana/README.md](monitoring/grafana/README.md)
- [monitoring/grafana/dashboards/indexers.json](monitoring/grafana/dashboards/indexers.json)
- [monitoring/grafana/dashboards/ingesters.json](monitoring/grafana/dashboards/ingesters.json)
- [monitoring/grafana/dashboards/metastore.json](monitoring/grafana/dashboards/metastore.json)
- [monitoring/grafana/dashboards/searchers.json](monitoring/grafana/dashboards/searchers.json)
- [monitoring/grafana/provisioning/dashboards/default.yaml](monitoring/grafana/provisioning/dashboards/default.yaml)
- [monitoring/grafana/provisioning/datasources/default.yaml](monitoring/grafana/provisioning/datasources/default.yaml)
- [monitoring/prometheus.yaml](monitoring/prometheus.yaml)
- [quickwit/quickwit-common/src/io.rs](quickwit/quickwit-common/src/io.rs)
- [quickwit/quickwit-jaeger/Cargo.toml](quickwit/quickwit-jaeger/Cargo.toml)
- [quickwit/quickwit-jaeger/src/lib.rs](quickwit/quickwit-jaeger/src/lib.rs)
- [quickwit/quickwit-opentelemetry/Cargo.toml](quickwit/quickwit-opentelemetry/Cargo.toml)
- [quickwit/quickwit-opentelemetry/src/otlp/logs.rs](quickwit/quickwit-opentelemetry/src/otlp/logs.rs)
- [quickwit/quickwit-opentelemetry/src/otlp/mod.rs](quickwit/quickwit-opentelemetry/src/otlp/mod.rs)
- [quickwit/quickwit-opentelemetry/src/otlp/traces.rs](quickwit/quickwit-opentelemetry/src/otlp/traces.rs)
- [quickwit/quickwit-search/src/find_trace_ids_collector.rs](quickwit/quickwit-search/src/find_trace_ids_collector.rs)
- [quickwit/quickwit-serve/src/jaeger_api/model.rs](quickwit/quickwit-serve/src/jaeger_api/model.rs)
- [quickwit/quickwit-serve/src/jaeger_api/rest_handler.rs](quickwit/quickwit-serve/src/jaeger_api/rest_handler.rs)

</details>



This document describes Quickwit's observability features, including metrics collection, distributed tracing, health checks, and monitoring stack integration. These features enable operators to monitor cluster health, track performance, debug issues, and set up alerting.

For information about the REST API gateway that exposes these endpoints, see [API Gateway](#2.9). For configuration of observability features, see [Node Configuration](#4.1).

---

## Overview

Quickwit provides comprehensive observability through:

- **Prometheus Metrics**: HTTP endpoint exposing service-level and business metrics.
- **OpenTelemetry Tracing**: Distributed tracing with native Jaeger integration.
- **Health Checks**: REST and gRPC endpoints for liveness/readiness probes.
- **Structured Logging**: JSON-formatted logs with tracing context.
- **gRPC Metrics**: Per-service client/server request metrics.

All observability features are enabled by default and require no additional configuration for basic usage.

**Sources**: [quickwit/quickwit-opentelemetry/src/otlp/mod.rs:59-64](), [quickwit/quickwit-jaeger/src/lib.rs:72-78](), [docs/reference/metrics.md:1-6]()

---

## Metrics Collection Architecture

Quickwit uses the Prometheus client library to collect and expose metrics. Each service maintains its own metrics registry, with the REST API server aggregating and exposing them at the `/metrics` endpoint.

### Metrics Endpoint

**Diagram: Metrics Collection Flow**

```mermaid
graph TB
    subgraph "External Monitoring"
        Prometheus["Prometheus Server<br/>Scrapes /metrics"]
        Grafana["Grafana<br/>Visualization"]
    end
    
    subgraph "Quickwit Node"
        MetricsEndpoint["/metrics Endpoint"]
        
        subgraph "Service Metrics"
            SearchMetrics["JAEGER_SERVICE_METRICS<br/>quickwit-jaeger/src/metrics.rs"]
            OtlpMetrics["OTLP_SERVICE_METRICS<br/>quickwit-opentelemetry/src/otlp/metrics.rs"]
            StorageMetrics["quickwit_storage<br/>Object storage IO"]
            IndexingMetrics["quickwit_indexing<br/>Docs processed, errors"]
        end
    end
    
    Prometheus -->|"HTTP GET /metrics"| MetricsEndpoint
    MetricsEndpoint --> SearchMetrics
    MetricsEndpoint --> OtlpMetrics
    MetricsEndpoint --> StorageMetrics
    MetricsEndpoint --> IndexingMetrics
    
    Prometheus --> Grafana
```

The metrics endpoint returns Prometheus text format. Key metric namespaces include:

| Namespace | Metric Name | Description |
|-----------|-------------|-------------|
| `quickwit_search` | `leaf_searches_splits_total` | Number of leaf searches (count of splits) started [docs/reference/metrics.md:73]() |
| `quickwit_indexing` | `processed_docs_total` | Number of processed docs by status [docs/reference/metrics.md:38]() |
| `quickwit_ingest` | `docs_bytes_total` | Total size of the docs ingested [docs/reference/metrics.md:47]() |
| `quickwit_storage` | `object_storage_gets_total` | Number of objects fetched from storage [docs/reference/metrics.md:81]() |
| `quickwit_metastore` | `requests_total` | Number of metastore requests [docs/reference/metrics.md:57]() |

**Sources**: [docs/reference/metrics.md:1-85](), [quickwit/quickwit-jaeger/src/lib.rs:54-56](), [quickwit/quickwit-opentelemetry/src/otlp/logs.rs:42]()

---

## Distributed Tracing and Jaeger Integration

Quickwit integrates with OpenTelemetry (OTEL) for distributed tracing. It provides a native Jaeger storage implementation, allowing Quickwit to act as a backend for Jaeger.

### Tracing Architecture

**Diagram: Tracing Pipeline and Code Entities**

```mermaid
graph TB
    subgraph "Ingestion & Storage"
        OtlpTraces["OtlpGrpcTracesService<br/>quickwit-opentelemetry/src/otlp/traces.rs"]
        IndexConfig["OTEL_TRACES_INDEX_CONFIG<br/>Index Schema Definition"]
        IngestRouter["IngestRouterServiceClient"]
    end
    
    subgraph "Jaeger Query API"
        JaegerSvc["JaegerService<br/>quickwit-jaeger/src/lib.rs"]
        SearchSvc["SearchService<br/>Distributed Search"]
        Collector["FindTraceIdsCollector<br/>quickwit-search/src/find_trace_ids_collector.rs"]
    end
    
    subgraph "Rest API Layer"
        JaegerHandlers["jaeger_api_handlers<br/>quickwit-serve/src/jaeger_api/rest_handler.rs"]
    end

    OtlpTraces -->|"Ingest"| IngestRouter
    IngestRouter -->|"Store"| IndexConfig
    JaegerHandlers -->|"Query"| JaegerSvc
    JaegerSvc -->|"Collect"| Collector
    Collector -->|"Search"| SearchSvc
```

### Jaeger Service Implementation
The `JaegerService` in `quickwit-jaeger` implements the logic to query OpenTelemetry spans stored in Quickwit indexes. It provides methods like `get_services_for_indexes` [quickwit/quickwit-jaeger/src/lib.rs:91]() and `find_traces_for_indexes` [quickwit/quickwit-jaeger/src/lib.rs:148]().

To find trace IDs efficiently, Quickwit uses a specialized `FindTraceIdsCollector` [quickwit/quickwit-search/src/find_trace_ids_collector.rs:113](). This collector finds the most recent trace IDs among matching spans by accessing fast fields for `trace_id` and `span_timestamp` [quickwit/quickwit-search/src/find_trace_ids_collector.rs:116-120]().

### OpenTelemetry Indexing
Traces are indexed using a specific schema defined in `OTEL_TRACES_INDEX_CONFIG` [quickwit/quickwit-opentelemetry/src/otlp/traces.rs:53](). This configuration includes:
- `trace_id`: Hex-encoded bytes [quickwit/quickwit-opentelemetry/src/otlp/traces.rs:61]().
- `span_start_timestamp_nanos`: The primary timestamp field [quickwit/quickwit-opentelemetry/src/otlp/traces.rs:104]().
- `service_name`: Fast field for filtering [quickwit/quickwit-opentelemetry/src/otlp/traces.rs:69]().

**Sources**: [quickwit/quickwit-jaeger/src/lib.rs:72-180](), [quickwit/quickwit-opentelemetry/src/otlp/traces.rs:50-169](), [quickwit/quickwit-search/src/find_trace_ids_collector.rs:113-135]()

---

## OpenTelemetry Logs and Metrics

Quickwit supports receiving logs and metrics via the OTLP protocol.

### OTLP Logs
The `OtlpGrpcLogsService` [quickwit/quickwit-opentelemetry/src/otlp/logs.rs:198]() handles incoming log records. Logs are mapped to a strict schema `OTEL_LOGS_INDEX_CONFIG` [quickwit/quickwit-opentelemetry/src/otlp/logs.rs:46]() which indexes fields like `severity_text`, `body`, and `attributes` [quickwit/quickwit-opentelemetry/src/otlp/logs.rs:69-82]().

### OTLP Metrics
Metrics are processed by `OtlpGrpcMetricsService` [quickwit/quickwit-opentelemetry/src/otlp/mod.rs:47](). Quickwit can handle OTLP metrics and store them in a specialized index `OTEL_METRICS_INDEX_ID` [quickwit/quickwit-opentelemetry/src/otlp/mod.rs:47]().

**Sources**: [quickwit/quickwit-opentelemetry/src/otlp/logs.rs:44-188](), [quickwit/quickwit-opentelemetry/src/otlp/mod.rs:31-48]()

---

## Monitoring Stack Integration

Quickwit provides a pre-configured monitoring stack including Prometheus and Grafana dashboards.

### Grafana Dashboards
Quickwit provides several JSON dashboard definitions for monitoring different cluster components:
- **Searchers**: Tracks leaf search splits and memory usage [monitoring/grafana/dashboards/searchers.json:111,211]().
- **Indexers**: Monitors indexing throughput and document processing.
- **Ingesters**: Tracks WAL size and replication lag.
- **Metastore**: Monitors metastore request latency and error rates.

### Prometheus Configuration
Prometheus is configured to scrape the `/metrics` endpoint of Quickwit nodes. The default configuration includes labels for `instance` and `job` to allow for multi-node aggregation [monitoring/prometheus.yaml]().

**Sources**: [monitoring/grafana/dashboards/searchers.json:1-224](), [docs/reference/metrics.md:6-21](), [monitoring/prometheus.yaml]()

---

## Health Checks

Quickwit exposes health check endpoints for orchestration systems like Kubernetes.

### REST Health Endpoints
- `/health/livez`: Liveness probe. Returns 200 OK if the process is running.
- `/health/readyz`: Readiness probe. Returns 200 OK only if the node is ready to serve traffic (e.g., has joined the cluster).

### gRPC Health Service
Quickwit implements the standard gRPC Health Checking Protocol. The health status is updated based on internal service states such as the `SearchService` or `IndexingService` availability.

**Sources**: [quickwit/quickwit-opentelemetry/src/otlp/mod.rs:84-94](), [quickwit/quickwit-jaeger/src/lib.rs:65-70]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/quickwit.yaml](config/quickwit.yaml)
- [docs/configuration/node-config.md](docs/configuration/node-config.md)
- [docs/operating/data-directory.md](docs/operating/data-directory.md)
- [docs/overview/architecture.md](docs/overview/architecture.md)
- [docs/overview/concepts/deletes.md](docs/overview/concepts/deletes.md)
- [docs/overview/concepts/indexing.md](docs/overview/concepts/indexing.md)
- [docs/overview/concepts/querying.md](docs/overview/concepts/querying.md)
- [quickwit/quickwit-config/resources/tests/node_config/quickwit.json](quickwit/quickwit-config/resources/tests/node_config/quickwit.json)
- [quickwit/quickwit-config/resources/tests/node_config/quickwit.toml](quickwit/quickwit-config/resources/tests/node_config/quickwit.toml)
- [quickwit/quickwit-config/resources/tests/node_config/quickwit.yaml](quickwit/quickwit-config/resources/tests/node_config/quickwit.yaml)
- [quickwit/quickwit-config/src/config_value.rs](quickwit/quickwit-config/src/config_value.rs)
- [quickwit/quickwit-config/src/qw_env_vars.rs](quickwit/quickwit-config/src/qw_env_vars.rs)
- [quickwit/quickwit-config/src/storage_config.rs](quickwit/quickwit-config/src/storage_config.rs)
- [quickwit/quickwit-config/src/templating.rs](quickwit/quickwit-config/src/templating.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/publish_tracker.rs](quickwit/quickwit-ingest/src/ingest_v2/publish_tracker.rs)

</details>



This document provides an overview of Quickwit's configuration system, including the configuration file formats, structure, validation, and how configuration affects different components in the system. Configuration in Quickwit is divided into node-level settings that control service behavior and infrastructure, and index-level settings that control document mapping and indexing behavior.

For specific configuration options, see:
- [Node Configuration](#4.1) — Document NodeConfig: service selection, network settings (REST/gRPC), IndexerConfig, SearcherConfig, IngestApiConfig, and resource limits
- [Index Configuration](#4.2) — Detail IndexConfig: doc_mapping (field types, tokenizers), indexing_settings (commit timeout, merge policy), search_settings, and retention policy
- [Source Configuration](#4.3) — Document SourceConfig: source types (Kafka, Kinesis, Pulsar, Ingest API), parameters, checkpoints, transforms (VRL), and input formats
- [Storage Configuration](#4.4) — Explain storage backend configuration: S3, GCS, Azure, local file system, and storage URIs

## Configuration Architecture

Quickwit employs a hierarchical configuration system where node-level configuration controls cluster membership, service enablement, and resource allocation, while index-level configuration is specific to each index and controls document schema and indexing behavior.

Title: Configuration Flow and Code Entities
```mermaid
graph TB
    subgraph "Configuration Files"
        NodeConfigFile["quickwit.yaml"]
        IndexConfigFile["index_config.yaml"]
    end
    
    subgraph "Configuration Loading Logic"
        TemplateRenderer["render_config()<br/>templating.rs"]
        ConfigValue["ConfigValue<br/>config_value.rs"]
        NodeConfigParser["load_node_config_with_env()"]
    end
    
    subgraph "Configuration Structures"
        NodeConfig["NodeConfig<br/>node_config/mod.rs"]
        IndexerConfig["IndexerConfig"]
        SearcherConfig["SearcherConfig"]
        IngestApiConfig["IngestApiConfig"]
        
        DocMapper["DocMapper<br/>quickwit-doc-mapper/src/lib.rs"]
        StorageConfigs["StorageConfigs<br/>storage_config.rs"]
    end
    
    NodeConfigFile --> TemplateRenderer
    TemplateRenderer --> NodeConfigParser
    NodeConfigParser --> NodeConfig
    
    NodeConfig --> IndexerConfig
    NodeConfig --> SearcherConfig
    NodeConfig --> IngestApiConfig
    NodeConfig --> StorageConfigs
    
    IndexConfigFile --> DocMapper
```

Sources: [quickwit/quickwit-config/src/node_config/mod.rs:565-587](), [quickwit/quickwit-config/src/templating.rs:32-88](), [quickwit/quickwit-config/src/storage_config.rs:68-69]()

## Configuration File Formats

Quickwit configuration primarily uses YAML format, but the system is tested against JSON and TOML for compatibility.

| Configuration Type | Scope | Format |
|-------------------|-------|--------|
| Node Configuration | Cluster-wide node settings | YAML (standard), JSON, TOML |
| Index Configuration | Index-specific schema and settings | YAML/JSON |
| Storage Configuration | Storage backend settings | YAML subsection |

### File Format Versioning

Configuration files include a `version` field to support schema evolution. The current version is `0.8`, with backward compatibility for `0.7` and `0.5`.

```yaml
version: 0.8
```

Sources: [docs/configuration/node-config.md:22-22](), [quickwit/quickwit-config/resources/tests/node_config/quickwit.yaml:1-1](), [quickwit/quickwit-config/resources/tests/node_config/quickwit.json:3-3](), [quickwit/quickwit-config/resources/tests/node_config/quickwit.toml:1-1]()

## Environment Variable Templating

Quickwit supports environment variable substitution in configuration files using the `${VAR_NAME}` or `${VAR_NAME:-default_value}` syntax. This is processed before the YAML is parsed into Rust structures.

Title: Templating Engine Logic
```mermaid
graph LR
    ConfigFile["YAML with ${ENV_VAR}"]
    Regex["TEMPLATE_ENV_VAR_CAPTURE<br/>templating.rs"]
    EnvLookup["std::env::var()"]
    DefaultValue["Default Capture"]
    Rendered["Rendered String"]
    
    ConfigFile --> Regex
    Regex --> EnvLookup
    EnvLookup -->|"Not Found"| DefaultValue
    DefaultValue --> Rendered
    EnvLookup -->|"Found"| Rendered
```

The templating system is implemented in `quickwit/quickwit-config/src/templating.rs`. It uses a regular expression to find patterns and replaces them with environment values or provided defaults.

Example from `config/quickwit.yaml`:
```yaml
indexer:
  enable_otlp_endpoint: ${QW_ENABLE_OTLP_ENDPOINT:-true}
```

Sources: [quickwit/quickwit-config/src/templating.rs:27-30](), [quickwit/quickwit-config/src/templating.rs:58-73](), [config/quickwit.yaml:121-121]()

## Configuration Loading and Overrides

Quickwit uses a `ConfigValue<T, E>` wrapper to handle the precedence between configuration files and environment variables.

### Precedence Rules
1. **Environment Variables**: Variables like `QW_LISTEN_ADDRESS` take top priority and override any file setting.
2. **Configuration File**: Values explicitly set in the YAML/JSON/TOML file.
3. **System Defaults**: Hardcoded defaults used if neither of the above is provided.

The resolution logic is found in `ConfigValue::resolve_optional`:
[quickwit/quickwit-config/src/config_value.rs:65-94]()

Sources: [quickwit/quickwit-config/src/config_value.rs:25-31](), [docs/configuration/node-config.md:20-34]()

## Node Configuration Structure

The `NodeConfig` struct is the root for all node-level settings, including network, storage, and service-specific configurations.

### Key Configuration Sections

- **Common Settings**: `cluster_id`, `node_id`, `enabled_services`, and `data_dir`.
- **Network**: `listen_address`, `advertise_address`, and port settings for REST, gRPC, and Gossip.
- **Storage**: Backend-specific settings for `s3`, `azure`, `google`, and `file`.
- **Service Configs**:
    - **IndexerConfig**: Controls `split_store_max_num_bytes` and `max_concurrent_split_uploads`.
    - **SearcherConfig**: Controls `fast_field_cache_capacity` and `split_footer_cache_capacity`.
    - **IngestApiConfig**: Controls `max_queue_disk_usage` and `replication_factor`.

Title: NodeConfig and Service Association
```mermaid
graph TD
    NC["NodeConfig"]
    NC --> ST["StorageConfigs<br/>storage_config.rs"]
    NC --> IC["IndexerConfig<br/>indexer section"]
    NC --> SC["SearcherConfig<br/>searcher section"]
    NC --> IA["IngestApiConfig<br/>ingest_api section"]
    
    ST --> S3["S3StorageConfig"]
    ST --> AZ["AzureStorageConfig"]
    
    IC --> SSM["split_store_max_num_bytes"]
    SC --> FFC["fast_field_cache_capacity"]
```

Sources: [quickwit/quickwit-config/src/node_config/mod.rs:565-587](), [quickwit/quickwit-config/src/storage_config.rs:161-169](), [docs/configuration/node-config.md:6-15](), [config/quickwit.yaml:120-153]()

## Storage and Metastore Configuration

Quickwit separates the location of data (URI) from the credentials/settings of the backend.

- **Metastore**: Can be `file-backed` (local or S3) or `PostgreSQL`. PostgreSQL settings include connection pool tuning like `max_connections` and `acquire_connection_timeout`.
- **Storage**: Supports multiple backends simultaneously. The `StorageConfigs` struct validates that each backend is defined only once.

Sources: [quickwit/quickwit-config/src/storage_config.rs:90-105](), [docs/configuration/node-config.md:118-135](), [config/quickwit.yaml:109-115]()

## Validation and Data Directory

Quickwit performs validation on the configuration during startup. One critical setting is the `data_dir`, which defaults to `./qwdata`. This directory is used for:
- **WAL**: Write Ahead Logs for the Ingest API.
- **Indexing**: Intermediate data structures during split creation.
- **Cache**: Local split cache to reduce object storage IOPS.

For details on managing the data directory, see [Data Directory](#operating/data-directory.md).

Sources: [docs/operating/data-directory.md:6-10](), [docs/operating/data-directory.md:15-32](), [docs/configuration/node-config.md:31-31]()

---

# Page: Node Configuration

# Node Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/quickwit.yaml](config/quickwit.yaml)
- [docs/configuration/node-config.md](docs/configuration/node-config.md)
- [docs/operating/data-directory.md](docs/operating/data-directory.md)
- [docs/overview/architecture.md](docs/overview/architecture.md)
- [docs/overview/concepts/deletes.md](docs/overview/concepts/deletes.md)
- [docs/overview/concepts/indexing.md](docs/overview/concepts/indexing.md)
- [docs/overview/concepts/querying.md](docs/overview/concepts/querying.md)
- [quickwit/quickwit-cluster/Cargo.toml](quickwit/quickwit-cluster/Cargo.toml)
- [quickwit/quickwit-cluster/src/change.rs](quickwit/quickwit-cluster/src/change.rs)
- [quickwit/quickwit-cluster/src/cluster.rs](quickwit/quickwit-cluster/src/cluster.rs)
- [quickwit/quickwit-cluster/src/lib.rs](quickwit/quickwit-cluster/src/lib.rs)
- [quickwit/quickwit-cluster/src/member.rs](quickwit/quickwit-cluster/src/member.rs)
- [quickwit/quickwit-cluster/src/node.rs](quickwit/quickwit-cluster/src/node.rs)
- [quickwit/quickwit-config/src/node_config/mod.rs](quickwit/quickwit-config/src/node_config/mod.rs)
- [quickwit/quickwit-config/src/node_config/serialize.rs](quickwit/quickwit-config/src/node_config/serialize.rs)
- [quickwit/quickwit-config/src/storage_config.rs](quickwit/quickwit-config/src/storage_config.rs)
- [quickwit/quickwit-config/src/templating.rs](quickwit/quickwit-config/src/templating.rs)

</details>



## Purpose and Scope

This page documents the **NodeConfig** structure and its components, which define the runtime configuration for a Quickwit node. NodeConfig specifies which services run on a node, network settings (REST, gRPC, and gossip), resource limits, and service-specific parameters.

For index-level configuration (doc mapping, indexing settings), see [Index Configuration](#4.2). For source configuration (Kafka, Kinesis, etc.), see [Source Configuration](#4.3). For storage backend configuration, see [Storage Configuration](#4.4).

## Configuration Loading and Hierarchy

Quickwit loads node configuration from multiple sources with a defined precedence order:

**Configuration Precedence (highest to lowest):**
1. CLI arguments (e.g., `--config`)
2. Environment variables (prefixed with `QW_`)
3. Configuration file values (YAML/JSON/TOML)
4. Built-in defaults

### Loading Flow and Templating
Quickwit supports environment variable substitution within configuration files using the `${VAR:-default}` syntax. The `render_config` function uses regex to scan the file content and substitute values before deserialization [quickwit/quickwit-config/src/templating.rs:32-88]().

```mermaid
graph TD
    File["Configuration File<br/>(quickwit.yaml)"] --> Render["render_config()<br/>(template substitution)"]
    EnvVars["Environment Variables<br/>(QW_* prefix)"] --> Resolve
    Render --> Deserialize["ConfigFormat::parse()<br/>(VersionedNodeConfig)"]
    Deserialize --> Resolve["Resolve Overrides<br/>NodeConfigBuilder"]
    Resolve --> Validate["build_and_validate()"]
    Validate --> Build["Build NodeConfig"]
    Build --> ClusterService["start_cluster_service()"]

    subgraph "Code Entities"
    Render
    Deserialize
    Validate
    end
```
Sources: [quickwit/quickwit-config/src/node_config/serialize.rs:138-149](), [quickwit/quickwit-config/src/templating.rs:32-88](), [quickwit/quickwit-cluster/src/lib.rs:124-175]()

## Main Configuration Structure

The `NodeConfig` struct is the root configuration object for a Quickwit node:

| Field | Type | Description |
|-------|------|-------------|
| `cluster_id` | `String` | Cluster identifier (default: "quickwit-default-cluster") |
| `node_id` | `NodeId` | Unique node identifier (default: hostname or generated ID) |
| `availability_zone` | `Option<String>` | Availability zone for placement (optional) |
| `enabled_services` | `HashSet<QuickwitService>` | Services to run (control_plane, indexer, janitor, metastore, searcher) |
| `gossip_listen_addr` | `SocketAddr` | UDP address for gossip protocol |
| `grpc_listen_addr` | `SocketAddr` | TCP address for gRPC server |
| `gossip_advertise_addr` | `SocketAddr` | Address peers use for gossip |
| `grpc_advertise_addr` | `SocketAddr` | Address peers use for gRPC |
| `data_dir_path` | `PathBuf` | Local directory for node data (default: `./qwdata`) |
| `metastore_uri` | `Uri` | Metastore connection URI |
| `rest_config` | `RestConfig` | REST API configuration |
| `grpc_config` | `GrpcConfig` | gRPC configuration |
| `indexer_config` | `IndexerConfig` | Indexer service configuration |
| `searcher_config` | `SearcherConfig` | Searcher service configuration |

Sources: [quickwit/quickwit-config/src/node_config/serialize.rs:171-190](), [quickwit/quickwit-config/src/node_config/serialize.rs:42-44](), [docs/configuration/node-config.md:20-34]()

## Network Configuration

### REST Configuration (`RestConfig`)
Controls the REST API server settings [quickwit/quickwit-config/src/node_config/mod.rs:46-55]().
- **listen_port**: Port for HTTP traffic (default: 7280) [docs/configuration/node-config.md:42]().
- **cors_allow_origins**: Configures which origins can access the API from browsers [docs/configuration/node-config.md:43]().
- **extra_headers**: List of custom header names and values to include in responses [docs/configuration/node-config.md:44]().

### gRPC Configuration (`GrpcConfig`)
Controls internal communication between nodes [quickwit/quickwit-config/src/node_config/mod.rs:59-68]().
- **max_message_size**: Maximum size of messages exchanged (default: 20 MiB) [quickwit/quickwit-config/src/node_config/mod.rs:103-105]().
- **keep_alive**: Periodically performs pings to keep idle connections alive [quickwit/quickwit-config/src/node_config/mod.rs:66-68]().

### Gossip and Cluster Discovery
Quickwit uses the Chitchat protocol for node discovery.
- **peer_seeds**: List of addresses to bootstrap cluster discovery. Quickwit resolves hostnames every minute [docs/configuration/node-config.md:30]().
- **gossip_interval**: Frequency of gossip rounds (default: 1s, 25ms in tests) [quickwit/quickwit-config/src/node_config/serialize.rs:46-50]().

Sources: [quickwit/quickwit-config/src/node_config/mod.rs:46-125](), [quickwit/quickwit-cluster/src/cluster.rs:142-152](), [docs/configuration/node-config.md:28-30]()

## Service-Specific Configuration

### Indexer Configuration (`IndexerConfig`)
Controls the indexing pipeline and local split store [quickwit/quickwit-config/src/node_config/mod.rs:141-166]().

| Property | Default | Description |
|---|---|---|
| `split_store_max_num_bytes` | 100 GiB | Max local disk space for splits before upload |
| `max_concurrent_split_uploads` | 12 | Number of splits uploaded in parallel to storage |
| `merge_concurrency` | 2/3 CPU | Concurrent merge/delete operations [quickwit/quickwit-config/src/node_config/mod.rs:197-198]() |
| `enable_otlp_endpoint` | true | Ingest logs/traces via OTLP [quickwit/quickwit-config/src/node_config/mod.rs:173-182]() |
| `cpu_capacity` | num_cpus | Milli-cpu capacity for the scheduler [quickwit/quickwit-config/src/node_config/mod.rs:200-202]() |

### Searcher Configuration (`SearcherConfig`)
Manages caching and query resource limits [docs/configuration/node-config.md:135-149]().

- **fast_field_cache_capacity**: RAM for frequently accessed columnar data (default: 1 GiB).
- **split_footer_cache_capacity**: RAM for split internal representation metadata (default: 500 MiB).
- **partial_request_cache_capacity**: RAM for caching parts of queries (e.g., for dashboards).
- **split_cache**: On-disk cache to store entire splits locally to reduce object storage costs.

### Ingest API Configuration (`IngestApiConfig`)
Configures the IngestV2 Write-Ahead Log (WAL) and shard behavior.
- **max_queue_memory_usage**: RAM limit for the ingest queue (default: 2 GiB).
- **max_queue_disk_usage**: Disk limit for the WAL (default: 4 GiB).
- **replication_factor**: Number of copies for durability (1 or 2).

Sources: [quickwit/quickwit-config/src/node_config/mod.rs:141-234](), [docs/configuration/node-config.md:130-149]()

## Cluster Membership and Readiness

When a node starts, it joins the cluster by broadcasting its state via Chitchat [quickwit/quickwit-cluster/src/cluster.rs:111-172]().

```mermaid
graph LR
    Start["start_cluster_service()"] --> Member["Build ClusterMember"]
    Member --> Join["Cluster::join()"]
    Join --> Chitchat["spawn_chitchat()"]
    
    subgraph "Gossip State (Key-Values)"
        KV1["enabled_services"]
        KV2["grpc_advertise_addr"]
        KV3["readiness"]
        KV4["indexing_cpu_capacity"]
    end
    
    Chitchat -.-> KV1
    Chitchat -.-> KV2
    Chitchat -.-> KV3
    Chitchat -.-> KV4
```

**Readiness**: A node starts as `NOT_READY` [quickwit/quickwit-cluster/src/member.rs:39](). Once all services are initialized, the state is updated to `READY`, signaling to other nodes (like the Searcher root) that this node can receive traffic [quickwit/quickwit-cluster/src/member.rs:38]().

**Generation ID**: Used to distinguish between different incarnations of the same Node ID. It is typically based on the node's start timestamp [quickwit/quickwit-cluster/src/lib.rs:54-65]().

Sources: [quickwit/quickwit-cluster/src/lib.rs:124-175](), [quickwit/quickwit-cluster/src/member.rs:32-43](), [quickwit/quickwit-cluster/src/cluster.rs:153-172]()

## Resource Limits and Validation

The `NodeConfigBuilder` performs validation before starting services [quickwit/quickwit-config/src/node_config/serialize.rs:341-404]().

1. **Identifier Validation**: `cluster_id` and `node_id` must match valid identifier patterns [quickwit/quickwit-config/src/node_config/serialize.rs:341-353]().
2. **Disk Usage Validation**: Quickwit checks if the configured `data_dir` has enough space to accommodate the `split_store` and `max_queue_disk_usage`. It issues a warning if the required space exceeds 90% of the available disk [quickwit/quickwit-config/src/node_config/serialize.rs:356-404]().
3. **Network Validation**: Ensures gRPC and REST ports do not conflict and that the `advertise_address` is reachable [quickwit/quickwit-config/src/node_config/serialize.rs:238-278]().

Sources: [quickwit/quickwit-config/src/node_config/serialize.rs:341-404](), [quickwit/quickwit-config/src/node_config/mod.rs:107-114]()

---

# Page: Index Configuration

# Index Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration/index-config.md](docs/configuration/index-config.md)
- [docs/internals/scroll.md](docs/internals/scroll.md)
- [docs/reference/es_compatible_api.md](docs/reference/es_compatible_api.md)
- [quickwit/quickwit-config/Cargo.toml](quickwit/quickwit-config/Cargo.toml)
- [quickwit/quickwit-config/src/index_config/mod.rs](quickwit/quickwit-config/src/index_config/mod.rs)
- [quickwit/quickwit-config/src/index_config/serialize.rs](quickwit/quickwit-config/src/index_config/serialize.rs)
- [quickwit/quickwit-config/src/lib.rs](quickwit/quickwit-config/src/lib.rs)
- [quickwit/quickwit-config/src/merge_policy_config.rs](quickwit/quickwit-config/src/merge_policy_config.rs)
- [quickwit/quickwit-config/src/source_config/mod.rs](quickwit/quickwit-config/src/source_config/mod.rs)
- [quickwit/quickwit-config/src/source_config/serialize.rs](quickwit/quickwit-config/src/source_config/serialize.rs)
- [quickwit/quickwit-datetime/Cargo.toml](quickwit/quickwit-datetime/Cargo.toml)
- [quickwit/quickwit-datetime/src/date_time_format.rs](quickwit/quickwit-datetime/src/date_time_format.rs)
- [quickwit/quickwit-datetime/src/date_time_parsing.rs](quickwit/quickwit-datetime/src/date_time_parsing.rs)
- [quickwit/quickwit-datetime/src/java_date_time_format.rs](quickwit/quickwit-datetime/src/java_date_time_format.rs)
- [quickwit/quickwit-datetime/src/lib.rs](quickwit/quickwit-datetime/src/lib.rs)
- [quickwit/quickwit-doc-mapper/Cargo.toml](quickwit/quickwit-doc-mapper/Cargo.toml)
- [quickwit/quickwit-doc-mapper/src/doc_mapper/field_mapping_entry.rs](quickwit/quickwit-doc-mapper/src/doc_mapper/field_mapping_entry.rs)
- [quickwit/quickwit-doc-mapper/src/doc_mapper/mod.rs](quickwit/quickwit-doc-mapper/src/doc_mapper/mod.rs)
- [quickwit/quickwit-doc-mapper/src/doc_mapper/tokenizer_entry.rs](quickwit/quickwit-doc-mapper/src/doc_mapper/tokenizer_entry.rs)
- [quickwit/quickwit-doc-mapper/src/lib.rs](quickwit/quickwit-doc-mapper/src/lib.rs)
- [quickwit/quickwit-indexing/Cargo.toml](quickwit/quickwit-indexing/Cargo.toml)
- [quickwit/quickwit-metastore/src/metastore/index_metadata/mod.rs](quickwit/quickwit-metastore/src/metastore/index_metadata/mod.rs)
- [quickwit/quickwit-query/Cargo.toml](quickwit/quickwit-query/Cargo.toml)
- [quickwit/quickwit-query/src/json_literal.rs](quickwit/quickwit-query/src/json_literal.rs)
- [quickwit/quickwit-query/src/lib.rs](quickwit/quickwit-query/src/lib.rs)
- [quickwit/quickwit-query/src/query_ast/wildcard_query.rs](quickwit/quickwit-query/src/query_ast/wildcard_query.rs)
- [quickwit/quickwit-query/src/tokenizers/mod.rs](quickwit/quickwit-query/src/tokenizers/mod.rs)
- [quickwit/quickwit-search/src/scroll_context.rs](quickwit/quickwit-search/src/scroll_context.rs)
- [quickwit/rest-api-tests/scenarii/es_compatibility/0007-range_queries.yaml](quickwit/rest-api-tests/scenarii/es_compatibility/0007-range_queries.yaml)

</details>



Index configuration defines how documents are mapped, indexed, and stored in a Quickwit index. It specifies the schema (field types and mappings), indexing behavior (merge policies, commit timeouts), search defaults, and data retention rules. This configuration is set at index creation and can be updated via the REST API or CLI.

For node-level settings such as service enablement and networking, see [Node Configuration](#4.1). For configuring data sources that feed into an index, see [Source Configuration](#4.3).

## Configuration File Structure

Index configurations are expressed in YAML or JSON format and contain five main sections:

```mermaid
graph TB
    IndexConfig["IndexConfig"]
    
    IndexConfig --> IndexID["index_id<br/>Unique identifier"]
    IndexConfig --> IndexURI["index_uri<br/>Storage location"]
    IndexConfig --> DocMapping["doc_mapping<br/>Field schema"]
    IndexConfig --> IndexingSettings["indexing_settings<br/>Merge & commit config"]
    IndexConfig --> SearchSettings["search_settings<br/>Default search fields"]
    IndexConfig --> Retention["retention<br/>Data lifecycle policy"]
    
    DocMapping --> FieldMappings["field_mappings<br/>Field definitions"]
    DocMapping --> Mode["mode<br/>dynamic/lenient/strict"]
    DocMapping --> TimestampField["timestamp_field<br/>Time-series sharding"]
    DocMapping --> PartitionKey["partition_key<br/>Split partitioning"]
    
    IndexingSettings --> MergePolicy["merge_policy<br/>stable_log/limit_merge"]
    IndexingSettings --> CommitTimeout["commit_timeout_secs"]
    IndexingSettings --> SplitTarget["split_num_docs_target"]
    
    SearchSettings --> DefaultFields["default_search_fields"]
    
    Retention --> Period["period<br/>Retention duration"]
    Retention --> Schedule["schedule<br/>Cleanup frequency"]
```

Sources: [docs/configuration/index-config.md:9-15](), [quickwit/quickwit-config/src/index_config/mod.rs:104-133]()

## Index Metadata

### Index ID

The `index_id` uniquely identifies an index within the metastore. It must:
- Start with a letter
- Contain only ASCII letters, digits, hyphens (`-`), underscores (`_`), or dots (`.`)
- Be between 3 and 255 characters

Validation occurs via `validate_identifier`.

Sources: [quickwit/quickwit-config/src/lib.rs:141-151](), [docs/configuration/index-config.md:68-70]()

### Index URI

The `index_uri` defines where index files (splits) are stored. It accepts storage URIs pointing to S3, Azure Blob Storage, GCS, or local filesystems.

If omitted, the URI defaults to `{default_index_root_uri}/{index_id}`, where `default_index_root_uri` is set in the node configuration.

Sources: [docs/configuration/index-config.md:72-83](), [quickwit/quickwit-config/src/index_config/mod.rs:29-32]()

## Document Mapping

The `doc_mapping` section defines how JSON documents are converted into searchable Tantivy documents. This is implemented by the `DocMapper` in the `quickwit-doc-mapper` crate.

```mermaid
graph LR
    JSONDoc["JSON Document"] --> DocMapper["DocMapper"]
    DocMapping["doc_mapping config"] --> DocMapper
    DocMapper --> Validation["Document Validation"]
    DocMapper --> Transformation["Field Mapping"]
    Transformation --> TantivyDoc["Tantivy Document"]
    
    TantivyDoc --> FieldPresence["_field_presence<br/>exists queries"]
    TantivyDoc --> SourceField["_source<br/>original JSON"]
    TantivyDoc --> DynamicField["_dynamic<br/>unmapped fields"]
    TantivyDoc --> MappedFields["Mapped Fields<br/>per field_mappings"]
```

Sources: [quickwit/quickwit-doc-mapper/src/lib.rs:31-37](), [docs/configuration/index-config.md:85-101]()

### Field Types

Quickwit supports raw types (`text`, `i64`, `u64`, `f64`, `datetime`, `bool`, `ip`, `bytes`, `json`) and composite types (`array`, `object`).

| Type | Description | Fast Field Support |
|------|-------------|-------------------|
| `text` | Analyzed text for full-text search | Yes (with normalizer) |
| `i64`/`u64`/`f64` | Numeric types | Yes |
| `datetime` | Date/time with nanosecond precision | Yes |
| `json` | Nested JSON object | Yes |

Sources: [docs/configuration/index-config.md:103-108]()

### Text Field Configuration

Text fields are analyzed and tokenized. Available tokenizers include `raw`, `raw_lowercase`, `default`, `whitespace`, `chinese_compatible`, `source_code_default`, and `source_code_with_hex`.

Sources: [quickwit/quickwit-query/src/tokenizers/mod.rs:33-84](), [docs/configuration/index-config.md:110-140]()

### Datetime Configuration

Datetime fields support multiple input formats and flexible output formatting.

**Input Formats:**
- `iso8601`, `rfc2822`, `rfc3339`
- `unix_timestamp`: Auto-detects precision (seconds to nanos).
- `strptime`: Custom format using `strftime` characters.

Sources: [quickwit/quickwit-datetime/src/date_time_format.rs:28-36](), [quickwit/quickwit-datetime/src/date_time_parsing.rs:147-175]()

### Mapping Modes

The `mode` parameter controls how Quickwit handles unmapped fields:

- **dynamic** (default): Unmapped fields are indexed/stored according to `dynamic_mapping` rules.
- **lenient**: Unmapped fields are ignored.
- **strict**: Documents with unmapped fields are rejected.

Sources: [docs/configuration/index-config.md:490-500](), [quickwit/quickwit-config/src/index_config/mod.rs:31]()

### Field Presence Indexing

When `index_field_presence: true`, Quickwit enables `exists` queries for non-fast fields by storing field existence metadata.

Sources: [docs/configuration/index-config.md:99]()

## Indexing Settings

The `indexing_settings` section controls split creation and merging behavior.

| Setting | Description | Default |
|---------|-------------|---------|
| `commit_timeout_secs` | Max seconds before committing a split | `60` |
| `split_num_docs_target` | Target documents per split | `10,000,000` |
| `resources.heap_size` | Indexer heap size | `2 GB` |

Sources: [quickwit/quickwit-config/src/index_config/mod.rs:104-133](), [quickwit/quickwit-config/src/index_config/mod.rs:43-50]()

### Merge Policies

Merge policies optimize search performance and minimize write amplification.

- **Stable Log Policy** (default): Merges splits of similar sizes.
- **Limit Merge Policy**: Sets an upper bound on merge operations per split.
- **No Merge Policy**: Disables merging.

Sources: [quickwit/quickwit-config/src/merge_policy_config.rs:26-31](), [docs/configuration/index-config.md:610-620]()

### Parquet Indexing (Metrics)

For metrics-heavy workloads, Quickwit provides `parquet_indexing` settings to control the physical sort order of rows in Parquet files.

```yaml
parquet_indexing:
  sort_fields: "metric_name|service|timestamp_secs/V2"
  window_duration_secs: 3600
```

The `sort_fields` (Husky-style syntax) determines query pruning and compression efficiency.

Sources: [quickwit/quickwit-config/src/index_config/mod.rs:142-180]()

## Search Settings

Defines default behavior for search queries.

- `default_search_fields`: Fields searched if no field is specified in the query.

Sources: [quickwit/quickwit-config/src/index_config/mod.rs:214-220](), [docs/configuration/index-config.md:697-703]()

## Retention Policy

Configures automatic data deletion based on a time period.

```yaml
retention:
  period: 90 days
  schedule: daily
```

Splits are deleted when `now() - split.time_range.end >= retention.period`. This requires a `timestamp_field` in `doc_mapping`.

Sources: [quickwit/quickwit-config/src/index_config/mod.rs:242-250](), [docs/configuration/index-config.md:705-735]()

## Implementation Details

**Key Code Entities:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `IndexConfig` | `quickwit-config/src/index_config/mod.rs` | Main configuration struct |
| `DocMapping` | `quickwit-doc-mapper/src/lib.rs` | Schema definition |
| `IndexingSettings` | `quickwit-config/src/index_config/mod.rs` | Commit and merge settings |
| `ParquetIndexingConfig` | `quickwit-config/src/index_config/mod.rs` | Parquet-specific sorting |
| `TokenizerManager` | `quickwit-query/src/tokenizers/mod.rs` | Analysis and tokenization |

**Configuration Processing Pipeline:**

```mermaid
graph LR
    YAML["YAML/JSON Config"] --> Load["load_index_config_from_user_config()"]
    Load --> Validate["validate_identifier()"]
    Validate --> BuildMapper["build_doc_mapper()"]
    BuildMapper --> DocMapper["DocMapper Instance"]
    DocMapper --> Metastore["Metastore Service"]
```

Sources: [quickwit/quickwit-config/src/lib.rs:47-52](), [quickwit/quickwit-config/src/index_config/mod.rs:34]()

---

# Page: Source Configuration

# Source Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration/index-config.md](docs/configuration/index-config.md)
- [docs/configuration/source-config.md](docs/configuration/source-config.md)
- [docs/ingest-data/_category_.yaml](docs/ingest-data/_category_.yaml)
- [docs/ingest-data/ingest-api.md](docs/ingest-data/ingest-api.md)
- [docs/ingest-data/ingest-local-file.md](docs/ingest-data/ingest-local-file.md)
- [docs/ingest-data/kafka.md](docs/ingest-data/kafka.md)
- [docs/ingest-data/kinesis.md](docs/ingest-data/kinesis.md)
- [docs/ingest-data/pulsar.md](docs/ingest-data/pulsar.md)
- [docs/internals/scroll.md](docs/internals/scroll.md)
- [docs/reference/es_compatible_api.md](docs/reference/es_compatible_api.md)
- [quickwit/quickwit-config/Cargo.toml](quickwit/quickwit-config/Cargo.toml)
- [quickwit/quickwit-config/src/index_config/mod.rs](quickwit/quickwit-config/src/index_config/mod.rs)
- [quickwit/quickwit-config/src/lib.rs](quickwit/quickwit-config/src/lib.rs)
- [quickwit/quickwit-config/src/merge_policy_config.rs](quickwit/quickwit-config/src/merge_policy_config.rs)
- [quickwit/quickwit-config/src/source_config/mod.rs](quickwit/quickwit-config/src/source_config/mod.rs)
- [quickwit/quickwit-config/src/source_config/serialize.rs](quickwit/quickwit-config/src/source_config/serialize.rs)
- [quickwit/quickwit-indexing/Cargo.toml](quickwit/quickwit-indexing/Cargo.toml)
- [quickwit/quickwit-indexing/src/source/file_source.rs](quickwit/quickwit-indexing/src/source/file_source.rs)
- [quickwit/quickwit-indexing/src/source/gcp_pubsub_source.rs](quickwit/quickwit-indexing/src/source/gcp_pubsub_source.rs)
- [quickwit/quickwit-indexing/src/source/ingest/mod.rs](quickwit/quickwit-indexing/src/source/ingest/mod.rs)
- [quickwit/quickwit-indexing/src/source/ingest_api_source.rs](quickwit/quickwit-indexing/src/source/ingest_api_source.rs)
- [quickwit/quickwit-indexing/src/source/kafka_source.rs](quickwit/quickwit-indexing/src/source/kafka_source.rs)
- [quickwit/quickwit-indexing/src/source/kinesis/kinesis_source.rs](quickwit/quickwit-indexing/src/source/kinesis/kinesis_source.rs)
- [quickwit/quickwit-indexing/src/source/mod.rs](quickwit/quickwit-indexing/src/source/mod.rs)
- [quickwit/quickwit-indexing/src/source/pulsar_source.rs](quickwit/quickwit-indexing/src/source/pulsar_source.rs)
- [quickwit/quickwit-indexing/src/source/source_factory.rs](quickwit/quickwit-indexing/src/source/source_factory.rs)
- [quickwit/quickwit-indexing/src/source/vec_source.rs](quickwit/quickwit-indexing/src/source/vec_source.rs)
- [quickwit/quickwit-indexing/src/source/void_source.rs](quickwit/quickwit-indexing/src/source/void_source.rs)
- [quickwit/quickwit-proto/src/ingest/ingester.rs](quickwit/quickwit-proto/src/ingest/ingester.rs)
- [quickwit/quickwit-search/src/scroll_context.rs](quickwit/quickwit-search/src/scroll_context.rs)

</details>



Source configuration defines how Quickwit ingests data from external systems. A source specifies the origin of data (e.g., Kafka, Kinesis, Pulsar, Ingest API), the number of indexing pipelines to run, optional transformations to apply, and the input data format. Source configurations are stored in the metastore and referenced by indexes.

## Overview

The `SourceConfig` struct is the primary configuration object for defining data sources. It is defined in [quickwit/quickwit-config/src/source_config/mod.rs:55-71]() and contains:

- **source_id**: Unique identifier for the source.
- **num_pipelines**: Number of concurrent indexing pipelines to run on a cluster for the source [quickwit/quickwit-config/src/source_config/mod.rs:59-59]().
- **enabled**: Denotes if this source is active [quickwit/quickwit-config/src/source_config/mod.rs:62-62]().
- **source_params**: Source-specific parameters (Kafka, Kinesis, Pulsar, etc.) [quickwit/quickwit-config/src/source_config/mod.rs:64-64]().
- **transform_config**: Optional VRL transformation script [quickwit/quickwit-config/src/source_config/mod.rs:66-66]().
- **input_format**: Denotes the input data format (JSON, OTLP, etc.) [quickwit/quickwit-config/src/source_config/mod.rs:68-71]().

```mermaid
graph TB
    subgraph "Source Configuration Model"
    SourceConfig["SourceConfig struct"]
    SourceParams["SourceParams (enum)"]
    TransformConfig["TransformConfig struct"]
    InputFormat["SourceInputFormat (enum)"]
    end

    SourceConfig --> SourceParams
    SourceConfig --> TransformConfig
    SourceConfig --> InputFormat

    subgraph "Code Entities"
    SourceParams --> Kafka["Kafka(KafkaSourceParams)"]
    SourceParams --> Kinesis["Kinesis(KinesisSourceParams)"]
    SourceParams --> Pulsar["Pulsar(PulsarSourceParams)"]
    SourceParams --> Ingest["Ingest (V2)"]
    SourceParams --> IngestApi["IngestApi (V1)"]
    SourceParams --> File["File(FileSourceParams)"]
    end
    
    subgraph "Transform Logic"
    TransformConfig --> VRL["vrl_script: String"]
    end
```
**Diagram: Source Configuration Structure**

Sources: [quickwit/quickwit-config/src/source_config/mod.rs:52-71]()

## Reserved Source IDs

Quickwit reserves specific source IDs for internal and automated ingestion paths:

| Source ID | Constant | Purpose |
|-----------|----------|---------|
| `_ingest-cli-source` | `CLI_SOURCE_ID` | Used for the `quickwit index ingest` CLI command [quickwit/quickwit-config/src/source_config/mod.rs:40-40](). |
| `_ingest-api-source` | `INGEST_API_SOURCE_ID` | Used for the Quickwit Ingest V1 API [quickwit/quickwit-config/src/source_config/mod.rs:43-43](). |
| `_ingest-source` | `INGEST_V2_SOURCE_ID` | Used for native Quickwit Ingest V2 [quickwit/quickwit-config/src/source_config/mod.rs:47-47](). |

Sources: [quickwit/quickwit-config/src/source_config/mod.rs:39-50]()

## Source Types and Parameters

### Ingest API (V1)
The `IngestApiSource` reads data from a local queue directory managed by the Ingest V1 service [quickwit/quickwit-indexing/src/source/ingest_api_source.rs:53-59](). It polls the `IngestApiService` for new document batches [quickwit/quickwit-indexing/src/source/ingest_api_source.rs:156-167]().

### Ingest (V2)
The `IngestSource` (V2) streams documents from `Ingester` nodes. It uses a `MultiFetchStream` to aggregate data from multiple assigned shards [quickwit/quickwit-indexing/src/source/ingest/mod.rs:138-147](). It manages `PublishToken` and `PublishLock` to ensure exactly-once semantics during the handoff between ingesters and indexers [quickwit/quickwit-indexing/src/source/ingest/mod.rs:172-181]().

### Kafka Source
The Kafka source consumes messages from a Kafka topic using `librdkafka`.
- **topic**: The Kafka topic to consume [quickwit/quickwit-config/src/source_config/mod.rs:421-421]().
- **client_params**: A map of librdkafka configuration parameters [quickwit/quickwit-config/src/source_config/mod.rs:427-427]().
- **enable_backfill_mode**: If true, the source stops after reaching the end of the topic [quickwit/quickwit-config/src/source_config/mod.rs:430-430]().

The Kafka source implements rebalance callbacks via `RdKafkaContext` to handle partition assignment and revocation [quickwit/quickwit-indexing/src/source/kafka_source.rs:128-174]().

### Pulsar Source
The Pulsar source consumes from one or more Apache Pulsar topics [quickwit/quickwit-config/src/source_config/mod.rs:558-558]().
- **address**: The Pulsar broker address [quickwit/quickwit-config/src/source_config/mod.rs:561-561]().
- **authentication**: Supports `Token` or `OAuth2` [quickwit/quickwit-config/src/source_config/mod.rs:567-567]().

### File Source
Reads data from local or remote files. It can operate in a single-file mode (CLI) or via SQS notifications for automated ingestion of new files in S3 [docs/configuration/source-config.md:32-78]().

Sources: [quickwit/quickwit-config/src/source_config/mod.rs:420-431](), [quickwit/quickwit-indexing/src/source/ingest/mod.rs:138-147](), [quickwit/quickwit-indexing/src/source/kafka_source.rs:52-65](), [quickwit/quickwit-indexing/src/source/pulsar_source.rs:73-80]()

## Checkpoints and Exactly-Once Semantics

Quickwit uses a checkpointing mechanism to provide exactly-once semantics. A `SourceCheckpoint` is a mapping of `PartitionId -> Position` [quickwit/quickwit-indexing/src/source/mod.rs:39-40]().

- **PartitionId**: Represents a stream partition (e.g., Kafka partition ID, Kinesis shard ID, or file path).
- **Position**: Represents the offset within that partition (e.g., Kafka offset, file byte offset).

When a split is published, the metastore atomically updates the split metadata and the source checkpoint [quickwit/quickwit-indexing/src/source/mod.rs:43-44](). If a pipeline restarts, the source is initialized from the last successful checkpoint [quickwit/quickwit-indexing/src/source/mod.rs:46-47]().

```mermaid
sequenceDiagram
    participant S as Source (e.g. KafkaSource)
    participant I as Indexer
    participant M as Metastore

    S->>S: fetch_checkpoint()
    S->>S: Seek to Position in Partition
    S->>I: RawDocBatch (with CheckpointDelta)
    I->>I: Index Documents & Create Split
    I->>M: PublishSplit(SplitMetadata, CheckpointDelta)
    M-->>M: Atomic Update: Split + Checkpoint
```
**Diagram: Checkpoint Data Flow**

Sources: [quickwit/quickwit-indexing/src/source/mod.rs:26-47](), [quickwit/quickwit-metastore/src/checkpoint/mod.rs:103-103]()

## Document Transformations (VRL)

The `TransformConfig` allows users to define a Vector Remap Language (VRL) script to transform documents before they are indexed [quickwit/quickwit-config/src/source_config/mod.rs:623-630]().

- **vrl_script**: The VRL code to execute on each document.
- **timezone**: The timezone used for date-related functions in VRL [quickwit/quickwit-config/src/source_config/mod.rs:629-629]().

VRL transforms are applied in the `DocProcessor` actor. Note that VRL transforms are currently not supported for OTLP input formats [quickwit/quickwit-config/src/source_config/serialize.rs:137-148]().

Sources: [quickwit/quickwit-config/src/source_config/mod.rs:623-630](), [quickwit/quickwit-config/src/source_config/serialize.rs:137-148]()

## Input Formats

The `SourceInputFormat` specifies how the raw bytes from the source should be interpreted:

| Format | Description |
|--------|-------------|
| `Json` | Standard Newline-Delimited JSON (NDJSON). |
| `PlainText` | Raw text lines, wrapped into a JSON object `{"plain_text": "..."}`. |
| `OtlpLogsJson` | OpenTelemetry logs in JSON format. |
| `OtlpLogsProtobuf` | OpenTelemetry logs in Protobuf format. |
| `OtlpTracesJson` | OpenTelemetry traces in JSON format. |
| `OtlpTracesProtobuf`| OpenTelemetry traces in Protobuf format. |

Sources: [quickwit/quickwit-config/src/source_config/mod.rs:189-217]()

## Implementation: Source Factory

Sources are instantiated using a `SourceFactory` [quickwit/quickwit-indexing/src/source/source_factory.rs:112-112](). Each source type provides a `TypedSourceFactory` implementation:

- `KafkaSourceFactory` [quickwit/quickwit-indexing/src/source/kafka_source.rs:52-65]()
- `IngestSourceFactory` [quickwit/quickwit-indexing/src/source/ingest/mod.rs:54-74]()
- `PulsarSourceFactory` [quickwit/quickwit-indexing/src/source/pulsar_source.rs:45-58]()

The factory uses a `SourceRuntime` which provides access to the metastore, storage resolver, and other system services required by the source actor [quickwit/quickwit-indexing/src/source/mod.rs:154-165]().

Sources: [quickwit/quickwit-indexing/src/source/mod.rs:112-124](), [quickwit/quickwit-indexing/src/source/kafka_source.rs:52-65]()

---

# Page: Storage Configuration

# Storage Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/tutorials/vector-otel-logs/vector.toml](config/tutorials/vector-otel-logs/vector.toml)
- [docs/configuration/metastore-config.md](docs/configuration/metastore-config.md)
- [docs/configuration/ports-config.md](docs/configuration/ports-config.md)
- [docs/configuration/storage-config.md](docs/configuration/storage-config.md)
- [docs/guides/aws-setup.md](docs/guides/aws-setup.md)
- [docs/guides/schemaless.md](docs/guides/schemaless.md)
- [docs/guides/storage-setup/aws-s3.md](docs/guides/storage-setup/aws-s3.md)
- [docs/log-management/send-logs/using-vector.md](docs/log-management/send-logs/using-vector.md)
- [quickwit/quickwit-common/src/uri.rs](quickwit/quickwit-common/src/uri.rs)
- [quickwit/quickwit-metastore/src/metastore_resolver.rs](quickwit/quickwit-metastore/src/metastore_resolver.rs)
- [quickwit/quickwit-storage/Cargo.toml](quickwit/quickwit-storage/Cargo.toml)
- [quickwit/quickwit-storage/src/lib.rs](quickwit/quickwit-storage/src/lib.rs)
- [quickwit/quickwit-storage/src/object_storage/azure_blob_storage.rs](quickwit/quickwit-storage/src/object_storage/azure_blob_storage.rs)
- [quickwit/quickwit-storage/src/object_storage/policy.rs](quickwit/quickwit-storage/src/object_storage/policy.rs)
- [quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs](quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs)
- [quickwit/quickwit-storage/src/opendal_storage/base.rs](quickwit/quickwit-storage/src/opendal_storage/base.rs)
- [quickwit/quickwit-storage/src/opendal_storage/google_cloud_storage.rs](quickwit/quickwit-storage/src/opendal_storage/google_cloud_storage.rs)
- [quickwit/quickwit-storage/src/opendal_storage/mod.rs](quickwit/quickwit-storage/src/opendal_storage/mod.rs)
- [quickwit/quickwit-storage/src/stable_deref_bytes.rs](quickwit/quickwit-storage/src/stable_deref_bytes.rs)
- [quickwit/quickwit-storage/tests/azure_storage.rs](quickwit/quickwit-storage/tests/azure_storage.rs)
- [quickwit/quickwit-storage/tests/google_cloud_storage.rs](quickwit/quickwit-storage/tests/google_cloud_storage.rs)
- [quickwit/quickwit-storage/tests/s3_storage.rs](quickwit/quickwit-storage/tests/s3_storage.rs)

</details>



This document describes how to configure storage backends in Quickwit for persisting index data (splits), metadata, and temporary data. Quickwit abstracts storage into a unified interface, supporting Amazon S3, Azure Blob Storage, Google Cloud Storage, and local filesystems.

## Overview

Quickwit's storage system is responsible for the lifecycle of data objects. It manages split persistence, metadata storage (for file-backed metastores), and local caching.

The storage architecture follows a factory pattern where a `StorageResolver` [quickwit/quickwit-storage/src/storage_resolver.rs:1-50]() dispatches requests to specific backend implementations based on the URI scheme.

### Data Flow and Abstraction

```mermaid
graph TD
    subgraph "Storage Consumer Space"
        Indexer["IndexingService"]
        Searcher["SearchService"]
        Metastore["FileBackedMetastore"]
    end

    subgraph "Code Entity Space"
        SR["StorageResolver"]
        S["Storage (Trait)"]
        SF["StorageFactory (Trait)"]
    end

    subgraph "Backend Implementations"
        S3["S3CompatibleObjectStorage"]
        Azure["AzureBlobStorage"]
        GCS["OpendalStorage (GCS)"]
        Local["LocalFileStorage"]
    end

    Indexer -->|resolve(uri)| SR
    Searcher -->|resolve(uri)| SR
    Metastore -->|resolve(uri)| SR
    
    SR -->|lookup| SF
    SF -->|create| S
    
    S3 -.->|implements| S
    Azure -.->|implements| S
    GCS -.->|implements| S
    Local -.->|implements| S
```

**Sources:** [quickwit/quickwit-storage/src/lib.rs:20-40](), [quickwit/quickwit-storage/src/storage_factory.rs:1-40](), [quickwit/quickwit-storage/src/storage_resolver.rs:1-100]()

## Storage URIs

Quickwit uses URIs to identify storage locations. The protocol determines the backend factory used.

| Backend | Protocol | URI Example | Code Protocol Enum |
| :--- | :--- | :--- | :--- |
| Amazon S3 / Compatible | `s3://` | `s3://my-bucket/path` | `Protocol::S3` |
| Azure Blob Storage | `azure://` | `azure://container/path` | `Protocol::Azure` |
| Google Cloud Storage | `gs://` | `gs://my-bucket/path` | `Protocol::Google` |
| Local Filesystem | `file://` | `file:///var/lib/quickwit` | `Protocol::File` |
| In-Memory (Test) | `ram://` | `ram:///tmp` | `Protocol::Ram` |

**Sources:** [quickwit/quickwit-common/src/uri.rs:31-40](), [docs/configuration/storage-config.md:14-26]()

## Amazon S3 and S3-Compatible Storage

The S3 implementation uses the `aws-sdk-s3` crate. It supports standard AWS S3 and compatible providers like MinIO, Garage, or DigitalOcean Spaces.

### Configuration Structure
S3 configuration is defined in the `S3StorageConfig` struct [quickwit/quickwit-config/src/storage_config.rs]().

| Property | Description | Implementation Detail |
| :--- | :--- | :--- |
| `flavor` | Predefined settings for `minio`, `garage`, `gcs`, `digital_ocean`. | Sets flags like `force_path_style_access`. |
| `region` | AWS region (e.g., `us-east-1`). | `Region::new(region)` |
| `endpoint` | Custom URL for S3-compatible storage. | `s3_config.set_endpoint_url()` |
| `force_path_style_access` | Use `bucket/key` instead of `bucket.s3.amazonaws.com/key`. | `s3_config.set_force_path_style()` |

### Authentication and Client Creation
The `create_s3_client` function [quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs:132-166]() builds the client using a credential provider chain.

1.  **Explicit Keys**: `access_key_id` and `secret_access_key` from config [quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs:108-123]().
2.  **Environment Variables**: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`.
3.  **Instance Metadata**: IAM roles for EC2/ECS/EKS.

### Concurrency Control
Quickwit limits concurrent S3 requests using a global semaphore `REQUEST_SEMAPHORE` [quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs:62-66](). The limit is controlled by the `QW_S3_MAX_CONCURRENCY` environment variable (default: 10,000).

**Sources:** [quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs:87-166](), [docs/configuration/storage-config.md:47-95]()

## Azure Blob Storage

The Azure implementation is handled by `AzureBlobStorage` [quickwit/quickwit-storage/src/object_storage/azure_blob_storage.rs:79-85]().

### Authentication
The `AzureBlobStorage::from_uri` function [quickwit/quickwit-storage/src/object_storage/azure_blob_storage.rs:162-200]() resolves credentials in this order:
1.  **Access Key**: `QW_AZURE_STORAGE_ACCESS_KEY` or config `access_key`.
2.  **Token Credential**: Uses `azure_identity::create_credential()` for Managed Identity or Service Principals.

### URI Parsing
Azure URIs are parsed into a container name and a prefix path [quickwit/quickwit-storage/src/object_storage/azure_blob_storage.rs:202-220]().
Example: `azure://my-container/my-prefix/`
- Container: `my-container`
- Prefix: `my-prefix/`

**Sources:** [quickwit/quickwit-storage/src/object_storage/azure_blob_storage.rs:55-220](), [docs/configuration/storage-config.md:106-128]()

## Google Cloud Storage (Native)

Quickwit uses `opendal` with the `services-gcs` feature for native GCS support [quickwit/quickwit-storage/Cargo.toml:83]().

### Implementation: OpendalStorage
The `OpendalStorage` struct [quickwit/quickwit-storage/src/opendal_storage/base.rs:39-43]() wraps an OpenDAL `Operator`. It implements the standard `Storage` trait, providing:
- `put`: Uploads via OpenDAL writer [quickwit/quickwit-storage/src/opendal_storage/base.rs:82-100]().
- `get_slice`: Zero-copy range reads [quickwit/quickwit-storage/src/opendal_storage/base.rs:119-132]().

### GCS URI Resolution
The `GoogleCloudStorageFactory` [quickwit/quickwit-storage/src/opendal_storage/google_cloud_storage.rs:29-50]() parses `gs://` URIs using a regex [quickwit/quickwit-storage/src/opendal_storage/google_cloud_storage.rs:99-102](). It configures authentication via `credential_path` if provided in `GoogleCloudStorageConfig` [quickwit/quickwit-storage/src/opendal_storage/google_cloud_storage.rs:89-92]().

**Sources:** [quickwit/quickwit-storage/src/opendal_storage/base.rs:1-132](), [quickwit/quickwit-storage/src/opendal_storage/google_cloud_storage.rs:1-112]()

## Local File System

Local storage is handled by `LocalFileStorage` [quickwit/quickwit-storage/src/local_file_storage.rs]().

- **URI Handling**: Interprets paths like `/var/data` or `file:///var/data`.
- **Normalization**: Relative paths are resolved against the current working directory [docs/configuration/storage-config.md:29-37]().
- **Safety**: When using `file://`, three slashes are required for absolute paths (e.g., `file:///etc/`) [docs/configuration/storage-config.md:39-41]().

**Sources:** [quickwit/quickwit-storage/src/lib.rs:69](), [docs/configuration/storage-config.md:27-42]()

## Storage Internal Operations

The `Storage` trait [quickwit/quickwit-storage/src/storage.rs]() defines the interface for all backends.

### Key Methods
| Method | Description |
| :--- | :--- |
| `put(path, payload)` | Uploads a file. Supports `PutPayload` which can be a `Vec<u8>` or an `AsyncRead` stream. |
| `get_slice(path, range)` | Fetches a specific byte range. Crucial for "Search on S3" performance. |
| `get_all(path)` | Fetches the entire object. |
| `delete(path)` | Deletes a single object. |
| `bulk_delete(paths)` | Deletes multiple objects. S3 implementation uses `DeleteObjects` API [quickwit/quickwit-storage/src/object_storage/s3_compatible_storage.rs:32](). |

### Multi-Part Policy
Object storage backends use a `MultiPartPolicy` [quickwit/quickwit-storage/src/object_storage/policy.rs]() to manage large uploads.
- **Azure**: Max 50,000 blocks, 100MB target part size [quickwit/quickwit-storage/src/object_storage/azure_blob_storage.rs:110-118]().
- **S3**: Configurable via `S3StorageConfig` or defaults to standard AWS limits.

### Metrics
Storage operations are instrumented via `STORAGE_METRICS` [quickwit/quickwit-storage/src/metrics.rs]().
- `object_storage_get_total`: Counter for GET requests.
- `object_storage_put_total`: Counter for PUT requests.
- `object_storage_download_num_bytes`: Total bytes downloaded.

**Sources:** [quickwit/quickwit-storage/src/lib.rs:31-40](), [quickwit/quickwit-storage/src/object_storage/azure_blob_storage.rs:110-118](), [quickwit/quickwit-storage/src/opendal_storage/base.rs:82-117]()

## Storage Configuration in Metastore

Quickwit supports file-backed metastores on any storage backend. The `MetastoreResolver` [quickwit/quickwit-metastore/src/metastore_resolver.rs:36-45]() uses the `StorageResolver` to access the `metastore.json` file.

```mermaid
graph LR
    subgraph "Metastore Resolution"
        MR["MetastoreResolver"]
        FB["FileBackedMetastore"]
        SR["StorageResolver"]
    end

    subgraph "Storage Layer"
        S["Storage Trait"]
    end

    MR -->|resolve| FB
    FB -->|needs storage| SR
    SR -->|resolve URI| S
    S -->|read/write| JSON["metastore.json"]
```

**Sources:** [quickwit/quickwit-metastore/src/metastore_resolver.rs:53-78](), [quickwit/quickwit-metastore/src/metastore_resolver.rs:99-106]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/fmt/SKILL.md](.claude/skills/fmt/SKILL.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/dependency.yml](.github/workflows/dependency.yml)
- [.github/workflows/publish_cross_images.yml](.github/workflows/publish_cross_images.yml)
- [.github/workflows/publish_docker_images.yml](.github/workflows/publish_docker_images.yml)
- [.github/workflows/publish_lambda.yaml](.github/workflows/publish_lambda.yaml)
- [.github/workflows/publish_nightly_packages.yml](.github/workflows/publish_nightly_packages.yml)
- [.github/workflows/publish_release_packages.yml](.github/workflows/publish_release_packages.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/ui-ci.yml](.github/workflows/ui-ci.yml)
- [.localstack/init.sh](.localstack/init.sh)
- [Makefile](Makefile)
- [docker-compose.yml](docker-compose.yml)
- [quickwit/CLAUDE.md](quickwit/CLAUDE.md)
- [quickwit/Makefile](quickwit/Makefile)
- [quickwit/diesel-guard.toml](quickwit/diesel-guard.toml)

</details>



This document provides comprehensive guidance for developers and operators working with the Quickwit codebase. It covers local development environment setup, build processes, testing infrastructure, continuous integration/continuous deployment (CI/CD) pipelines, and production deployment strategies.

For configuration details, see [Configuration](#4). For information about the internal service architecture, see [Core Services](#2).

---

## Development Environment Setup

Quickwit provides a complete local development environment using Docker Compose, which provisions all external dependencies required for development and testing.

### Docker Compose Services

The [docker-compose.yml:1-234]() file defines a comprehensive set of services for local development:

```mermaid
graph TB
    subgraph "Core Dependencies"
        postgres["postgres<br/>Container: postgres<br/>Image: postgres:12.17-alpine<br/>Port: 5432<br/>Profile: all, postgres"]
        localstack["localstack<br/>Container: localstack<br/>Image: localstack/localstack:3.5.0<br/>Ports: 4566, 4571, 8080<br/>Profile: all, localstack"]
    end
    
    subgraph "Message Brokers"
        kafka["kafka-broker<br/>Container: kafka-broker<br/>Image: confluentinc/confluent-local:7.4.11<br/>Port: 9092<br/>Profile: all, kafka"]
        pulsar["pulsar-broker<br/>Container: pulsar-broker<br/>Image: apachepulsar/pulsar:3.0.0<br/>Port: 6650, 8081<br/>Profile: all, pulsar"]
        gcppubsub["gcp-pubsub-emulator<br/>Container: gcp-pubsub-emulator<br/>Image: thekevjames/gcloud-pubsub-emulator:550.0.0<br/>Port: 8681<br/>Profile: all, gcp-pubsub"]
    end
    
    subgraph "Cloud Storage Emulators"
        azurite["azurite<br/>Container: azurite<br/>Image: mcr.microsoft.com/azure-storage/azurite:3.24.0<br/>Port: 10000<br/>Profile: all, azurite"]
        fakegcs["fake-gcs-server<br/>Container: fake-gcs-server<br/>Image: fsouza/fake-gcs-server:1.47.7<br/>Port: 4443<br/>Profile: all, fake-gcs-server"]
    end
    
    subgraph "Observability Stack"
        prometheus["prometheus<br/>Container: prometheus<br/>Image: prom/prometheus:v2.43.0<br/>Port: 9090<br/>Profile: prometheus, monitoring"]
        grafana["grafana<br/>Container: grafana<br/>Image: grafana/grafana-oss:10.4.1<br/>Port: 3000<br/>Profile: grafana, monitoring"]
        jaeger["jaeger<br/>Container: jaeger<br/>Image: jaegertracing/all-in-one:1.48.0<br/>Port: 16686<br/>Profile: jaeger, monitoring"]
        otel["otel-collector<br/>Container: otel-collector<br/>Image: otel/opentelemetry-collector:0.84.0<br/>Ports: 4317, 4318<br/>Profile: otel, monitoring"]
    end
    
    Developer["Developer<br/>localhost"] -.-> postgres
    Developer -.-> localstack
    Developer -.-> kafka
    Developer -.-> pulsar
```

**Service Profiles**: The Docker Compose setup uses profiles defined via `COMPOSE_PROFILES` environment variable [docker-compose.yml:35-37]():
- `all` - Starts all core services (postgres, localstack, kafka, pulsar, azurite, fake-gcs-server, gcp-pubsub)
- Individual profiles: `postgres`, `localstack`, `kafka`, `pulsar`, `azurite`, `fake-gcs-server`
- `monitoring` - Starts observability stack (grafana, prometheus, jaeger, otel-collector) [docker-compose.yml:161-161]()

**Network Configuration** ([docker-compose.yml:19-25]()):
- Network name: `quickwit-network`
- Subnet: `172.16.7.0/24`

**Sources**: [docker-compose.yml:1-234](), [docker-compose.yml:19-25](), [docker-compose.yml:227-233]()

### Starting Development Services

Use the `Makefile` targets to manage Docker services:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `make docker-compose-up` | Start all services | `COMPOSE_PROFILES=all docker compose up -d --wait` [Makefile:25-27]() |
| `make docker-compose-up DOCKER_SERVICES='kafka,postgres'` | Start specific services | `COMPOSE_PROFILES=kafka,postgres docker compose up -d --wait` [Makefile:25-27]() |
| `make docker-compose-down` | Stop all services | `docker compose down --remove-orphans` [Makefile:29-30]() |
| `make docker-compose-monitoring` | Start monitoring stack | `COMPOSE_PROFILES=monitoring docker compose up -d` [Makefile:35-36]() |

For details on tool installation and environment variables, see [Development Environment](#5.1).

**Sources**: [Makefile:22-37](), [docker-compose.yml:29-48]()

---

## Build System and Packaging

Quickwit uses a multi-stage build process to handle UI assets and cross-platform Rust compilation.

### Build Process Overview

```mermaid
graph LR
    subgraph "UI Build [quickwit/quickwit-ui]"
        YarnInstall["yarn install"]
        YarnBuild["yarn build"]
        UIAssets["Embedded UI Assets"]
    end
    
    subgraph "Rust Build [quickwit]"
        CargoFeatures["Feature Selection<br/>release-feature-set<br/>postgres,metrics"]
        CrossCompile["cross build<br/>Multi-Platform"]
        QuickwitBinary["quickwit binary"]
    end
    
    subgraph "Packaging"
        Archive["Archive Creation<br/>tar.gz"]
        DockerImage["Docker Image<br/>Multi-Arch"]
    end
    
    YarnInstall --> YarnBuild
    YarnBuild --> UIAssets
    UIAssets --> CargoFeatures
    CargoFeatures --> CrossCompile
    CrossCompile --> QuickwitBinary
    QuickwitBinary --> Archive
    QuickwitBinary --> DockerImage
```

**Sources**: [Makefile:77-107](), [quickwit/Makefile:43-68](), [.github/workflows/ui-ci.yml:92-106]()

### Makefile Targets

| Target | Description | Source |
|--------|-------------|--------|
| `make build` | Build UI and Rust binary | [Makefile:80-82]() |
| `make build-ui` | Build React UI using Yarn | [quickwit/Makefile:77-79]() |
| `make docker-build` | Build multi-arch Docker image | [Makefile:15-20]() |
| `make archive` | Package binary, license, and config into tar.gz | [Makefile:89-98]() |

### Cross-Compilation

Quickwit uses `cross` with custom Docker images for multi-platform builds. The custom images are managed via `make cross-images` [Makefile:72-77]().

**Supported Targets**:
- `x86_64-unknown-linux-gnu`
- `aarch64-unknown-linux-gnu`
- `x86_64-unknown-linux-musl`
- `aarch64-unknown-linux-musl`

For details, see [Building and Packaging](#5.2).

**Sources**: [Makefile:67-74](), [quickwit/Makefile:56-68]()

---

## Testing Infrastructure

Quickwit employs a "simulation-first" strategy, combining unit tests, integration tests, and deterministic simulation testing (DST).

### Test Execution Architecture

```mermaid
graph TB
    subgraph "CI Environment"
        Postgres["postgres:latest<br/>Port 5432"]
        Localstack["localstack/localstack<br/>S3, Kinesis, SQS"]
        Kafka["confluentinc/confluent-local<br/>KRaft Broker"]
    end
    
    subgraph "Test Runners"
        Nextest["cargo nextest run<br/>Parallel Execution"]
        LLVMCov["cargo llvm-cov<br/>Coverage Reports"]
        PythonTests["pipenv run python3<br/>REST API tests"]
    end
    
    Nextest --> Postgres
    Nextest --> Localstack
    PythonTests --> Nextest
```

**Key Testing Commands**:
- **Unit & Integration**: `cargo nextest run --features=postgres,metrics` [.github/workflows/ci.yml:113-116]()
- **Coverage**: `cargo llvm-cov nextest --all-features` [.github/workflows/coverage.yml:171]()
- **REST API**: `python3 ./run_tests.py --binary ../target/debug/quickwit` [.github/workflows/ci.yml:123-126]()
- **Failpoints**: `cargo nextest run --test failpoints --features fail/failpoints` [quickwit/Makefile:50-51]()

For details on the testing stack, see [Testing](#5.3).

**Sources**: [.github/workflows/ci.yml:31-126](), [.github/workflows/coverage.yml:165-174](), [quickwit/Makefile:40-51]()

---

## Deployment Options

Quickwit is designed to be cloud-native and supports multiple deployment strategies.

### Docker and Kubernetes
Multi-arch Docker images are published to `quickwit/quickwit` [.github/workflows/publish_docker_images.yml:21](). Manifest lists are created to support both `amd64` and `arm64` [.github/workflows/publish_docker_images.yml:155-159]().

### CI/CD Release Pipeline
Quickwit automates releases via GitHub Actions:
- **Nightly Builds**: Scheduled daily builds for Linux and macOS [.github/workflows/publish_nightly_packages.yml:1-46]().
- **Release Packages**: Triggered by version tags (e.g., `v0.9.0`), producing binaries for multiple architectures [.github/workflows/publish_release_packages.yml:1-50]().

For details on production deployment, see [Deployment Options](#5.4).

**Sources**: [.github/workflows/publish_docker_images.yml:1-163](), [.github/workflows/publish_release_packages.yml:1-50]()

---

## UI Development

The Quickwit UI is a React application built with Vite/Yarn.

### UI Development Workflow
1. **Setup**: `yarn --cwd quickwit-ui install` [.github/workflows/ui-ci.yml:31-33]()
2. **Dev Server**: Standard React development workflow with hot reloading.
3. **Tests**:
   - **Lint/Unit**: `yarn --cwd quickwit-ui lint` and `yarn --cwd quickwit-ui test` [.github/workflows/ui-ci.yml:34-42]()
   - **E2E**: Playwright-based end-to-end tests [.github/workflows/ui-ci.yml:44-106]()

The UI is embedded into the Rust binary during the build process using the `build-ui` target [quickwit/Makefile:77-79]().

For details, see [UI Development](#5.5).

**Sources**: [.github/workflows/ui-ci.yml:1-106](), [quickwit/Makefile:77-79]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.claude/skills/fmt/SKILL.md](.claude/skills/fmt/SKILL.md)
- [.claude/skills/sesh-mode/SKILL.md](.claude/skills/sesh-mode/SKILL.md)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/cargo-build-macos-binary/action.yml](.github/actions/cargo-build-macos-binary/action.yml)
- [.github/actions/cross-build-binary/action.yml](.github/actions/cross-build-binary/action.yml)
- [.gitignore](.gitignore)
- [.localstack/init.sh](.localstack/init.sh)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/internals/specs/tla/CLAUDE.md](docs/internals/specs/tla/CLAUDE.md)
- [docs/internals/specs/tla/MergePipelineShutdown.cfg](docs/internals/specs/tla/MergePipelineShutdown.cfg)
- [docs/internals/specs/tla/MergePipelineShutdown.tla](docs/internals/specs/tla/MergePipelineShutdown.tla)
- [docs/internals/specs/tla/MergePipelineShutdown_chains.cfg](docs/internals/specs/tla/MergePipelineShutdown_chains.cfg)
- [quickwit/CLAUDE.md](quickwit/CLAUDE.md)
- [quickwit/Cross.toml](quickwit/Cross.toml)
- [quickwit/Makefile](quickwit/Makefile)
- [quickwit/diesel-guard.toml](quickwit/diesel-guard.toml)
- [quickwit/quickwit-dst/src/events/merge_pipeline.rs](quickwit/quickwit-dst/src/events/merge_pipeline.rs)
- [quickwit/quickwit-dst/src/events/mod.rs](quickwit/quickwit-dst/src/events/mod.rs)
- [quickwit/quickwit-dst/src/invariants/merge_pipeline.rs](quickwit/quickwit-dst/src/invariants/merge_pipeline.rs)

</details>



This page documents the local development environment setup for Quickwit, including required prerequisites, Docker Compose services for cloud emulation and testing, monitoring infrastructure, and common development workflows. This environment enables developers to run the full test suite locally without requiring actual cloud resources.

For information about building and packaging Quickwit binaries, see [Building and Packaging](#5.2). For deployment strategies, see [Deployment Options](#5.4).

## Prerequisites

Quickwit's development environment requires several tools to be installed:

| Tool | Purpose | Installation Link |
|------|---------|-------------------|
| Rust | Core language toolchain (v1.93) | https://rustup.rs |
| CMake | Build dependency for native code | Platform package manager |
| Docker | Container runtime for services | https://docs.docker.com/engine/install/ |
| Docker Compose | Multi-container orchestration | https://docs.docker.com/compose/install/ |
| Node.js 24 + Yarn | UI development | https://nodejs.org/ + `npm install -g yarn` |
| awslocal | CLI for Localstack | https://github.com/localstack/awscli-local |
| protoc | Protocol buffer compiler | https://grpc.io/docs/protoc-installation/ |
| nextest | Fast test runner | https://nexte.st/docs/installation/pre-built-binaries/ |

**Sources:**
- [CONTRIBUTING.md:30-36]()
- [quickwit/CLAUDE.md:24-24]()

## Docker Compose Architecture

The development environment uses Docker Compose to orchestrate multiple services organized by profile. Services can be started selectively or all together depending on testing requirements.

### Service Organization

```mermaid
graph TB
    subgraph "Docker Compose Profiles"
        AllProfile["Profile: all<br/>Complete Environment"]
        LocalstackProfile["Profile: localstack<br/>AWS Services"]
        PostgresProfile["Profile: postgres<br/>Metastore DB"]
        KafkaProfile["Profile: kafka<br/>Message Broker"]
        PulsarProfile["Profile: pulsar<br/>Message Broker"]
        AzuriteProfile["Profile: azurite<br/>Azure Storage"]
        GCSProfile["Profile: fake-gcs-server<br/>GCS Storage"]
        MonitoringProfile["Profile: monitoring<br/>Observability Stack"]
    end
    
    subgraph "Cloud Storage Emulators"
        Localstack["localstack<br/>Port: 4566<br/>S3 + Kinesis + SQS"]
        Azurite["azurite<br/>Port: 10000<br/>Azure Blob Storage"]
        FakeGCS["fake-gcs-server<br/>Port: 4443<br/>Google Cloud Storage"]
    end
    
    subgraph "Database Services"
        Postgres["postgres<br/>Port: 5432<br/>Metastore Backend"]
    end
    
    subgraph "Message Brokers"
        Kafka["kafka-broker<br/>Port: 9092<br/>Streaming Source (KRaft)"]
        Pulsar["pulsar-broker<br/>Port: 6650<br/>Streaming Source"]
    end
    
    subgraph "Monitoring Stack"
        Prometheus["prometheus<br/>Port: 9090<br/>Metrics Collection"]
        Grafana["grafana<br/>Port: 3000<br/>Dashboards"]
        Jaeger["jaeger<br/>Port: 16686<br/>Distributed Tracing"]
        OtelCollector["otel-collector<br/>Port: 4317/4318<br/>OTLP Receiver"]
    end
    
    AllProfile --> Localstack
    AllProfile --> Postgres
    AllProfile --> Kafka
    AllProfile --> Pulsar
    AllProfile --> Azurite
    AllProfile --> FakeGCS
    
    LocalstackProfile --> Localstack
    PostgresProfile --> Postgres
    KafkaProfile --> Kafka
    PulsarProfile --> Pulsar
    AzuriteProfile --> Azurite
    GCSProfile --> FakeGCS
    
    MonitoringProfile --> Prometheus
    MonitoringProfile --> Grafana
    MonitoringProfile --> Jaeger
    MonitoringProfile --> OtelCollector
```

**Sources:**
- [docker-compose.yml:1-206]()
- [Makefile:22-36]()

### Network Configuration

The Docker Compose environment creates a custom network `quickwit-network` with subnet `172.16.7.0/24` to ensure predictable networking between services [docker-compose.yml:19-26](). All services are mapped to `127.0.0.1` by default but can be exposed externally via environment variables in the `.env` file [docker-compose.yml:1-4]().

**Sources:**
- [docker-compose.yml:19-26]()

## Core Development Services

### Localstack (AWS Emulation)

Localstack provides local emulation of AWS services essential for testing Quickwit's S3 and Kinesis integrations.

**Configuration:**
- **Image:** `localstack/localstack:3.5.0` [docker-compose.yml:29-29]()
- **Ports:** 4566 (main), 4571, 8080 [docker-compose.yml:32-34]()
- **Services:** Kinesis, S3, SQS [docker-compose.yml:39-39]()
- **Persistence:** Enabled via volume `localstack_data` [docker-compose.yml:43-43]()

The initialization script [.localstack/init.sh:1-11]() creates default resources:
- S3 bucket `quickwit-dev`
- S3 bucket `quickwit-integration-tests` (cleaned on startup)
- Kinesis stream `quickwit-dev-stream` with 3 shards

**Sources:**
- [docker-compose.yml:29-49]()
- [.localstack/init.sh:1-11]()

### PostgreSQL (Metastore)

PostgreSQL serves as the metastore backend for storing index and split metadata during development.

**Configuration:**
- **Image:** `postgres:12.17-alpine` (oldest supported version) [docker-compose.yml:52-52]()
- **Port:** 5432 [docker-compose.yml:55-55]()
- **Database:** `quickwit-metastore-dev` [docker-compose.yml:63-63]()
- **Credentials:** `quickwit-dev:quickwit-dev` [docker-compose.yml:61-62]()
- **Data Directory:** `/var/lib/postgresql/data/pgdata` (persisted via `postgres_data` volume) [docker-compose.yml:60-65]()

**Sources:**
- [docker-compose.yml:51-71]()

### Kafka (Message Broker)

Quickwit uses Kafka in KRaft mode (single node) for testing streaming ingestion.

**Configuration:**
- **Image:** `confluentinc/confluent-local:7.4.11` [docker-compose.yml:89-89]()
- **Port:** 9092 [docker-compose.yml:92-92]()
- **Roles:** `broker,controller` [docker-compose.yml:101-101]()
- **Listeners:** `EXTERNAL://localhost:9092` [docker-compose.yml:108-108]()

**Sources:**
- [docker-compose.yml:88-129]()

### Azure Blob Storage Emulator (Azurite)

Azurite emulates Azure Blob Storage for testing Azure storage integrations.

**Configuration:**
- **Image:** `mcr.microsoft.com/azure-storage/azurite:3.24.0` [docker-compose.yml:131-131]()
- **Port:** 10000 (Blob storage) [docker-compose.yml:134-134]()
- **Command:** `azurite --blobHost 0.0.0.0 --loose` [docker-compose.yml:140-140]()

**Sources:**
- [docker-compose.yml:130-141]()

### Google Cloud Storage Emulator (Fake GCS Server)

Fake GCS Server provides a local GCS-compatible API for testing Google Cloud Storage integrations.

**Configuration:**
- **Image:** `fsouza/fake-gcs-server:1.47.7` [docker-compose.yml:143-143]()
- **Port:** 4443 [docker-compose.yml:146-146]()
- **Scheme:** HTTP [docker-compose.yml:152-152]()

**Sources:**
- [docker-compose.yml:142-153]()

### Pulsar (Alternative Message Broker)

Apache Pulsar provides an alternative to Kafka for testing streaming ingestion.

**Configuration:**
- **Image:** `apachepulsar/pulsar:3.0.0` [docker-compose.yml:74-74]()
- **Command:** `bin/pulsar standalone --no-functions-worker` [docker-compose.yml:76-76]()
- **Ports:** 6650 (broker), 8081 (HTTP) [docker-compose.yml:78-79]()
- **Memory:** 384MB heap [docker-compose.yml:81-81]()

**Sources:**
- [docker-compose.yml:72-87]()

## Monitoring and Observability Stack

The monitoring stack allows developers to observe Quickwit's internal state using the same tools as production environments.

```mermaid
graph LR
    subgraph "Quickwit Services"
        QW["Quickwit Binary<br/>(quickwit run)"]
    end
    
    subgraph "Collection Layer"
        OtelCol["otel-collector<br/>:4317 gRPC<br/>:4318 HTTP"]
    end
    
    subgraph "Storage Layer"
        Prom["prometheus<br/>:9090<br/>Metrics Storage"]
        Jaeger["jaeger<br/>:16686 UI<br/>Trace Storage"]
    end
    
    subgraph "Visualization"
        Grafana["grafana<br/>:3000<br/>Dashboards"]
    end
    
    QW -->|"OTLP Traces"| OtelCol
    QW -->|"Metrics Scrape"| Prom
    QW -->|"Direct Traces"| Jaeger
    OtelCol --> Jaeger
    OtelCol --> Prom
    Prom --> Grafana
    Jaeger --> Grafana
```

### Prometheus

Prometheus scrapes metrics from Quickwit services for monitoring system performance.

**Configuration:**
- **Image:** `prom/prometheus:v2.43.0` [docker-compose.yml:200-200]()
- **Port:** 9090 [docker-compose.yml:203-203]()

**Sources:**
- [docker-compose.yml:199-206]()

### Grafana

Grafana provides visualization dashboards for metrics and traces.

**Configuration:**
- **Image:** `grafana/grafana-oss:10.4.1` [docker-compose.yml:155-155]()
- **Port:** 3000 [docker-compose.yml:158-158]()
- **Auth:** Anonymous access enabled with Admin role [docker-compose.yml:163-165]()
- **Dashboards:** Pre-provisioned from `./monitoring/grafana/dashboards` [docker-compose.yml:169-170]()

**Sources:**
- [docker-compose.yml:154-171]()

### Jaeger

Jaeger provides distributed tracing visualization for debugging request flows.

**Configuration:**
- **Image:** `jaegertracing/all-in-one:1.48.0` [docker-compose.yml:173-173]()
- **Port:** 16686 (UI) [docker-compose.yml:176-176]()

To enable tracing, start Quickwit with:
```bash
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317 \
QW_ENABLE_OPENTELEMETRY_OTLP_EXPORTER=true \
quickwit run
```

**Sources:**
- [docker-compose.yml:172-180]()
- [CONTRIBUTING.md:75-85]()

## Environment Variables for Testing

The test suite requires specific environment variables to connect to development services. These are configured in `quickwit/Makefile`:

| Variable | Value | Purpose |
|----------|-------|---------|
| `AWS_ACCESS_KEY_ID` | `ignored` | Localstack auth (any value works) |
| `AWS_SECRET_ACCESS_KEY` | `ignored` | Localstack auth (any value works) |
| `AWS_REGION` | `us-east-1` | Localstack region |
| `QW_S3_ENDPOINT` | `http://localhost:4566` | Localstack S3 endpoint |
| `QW_S3_FORCE_PATH_STYLE_ACCESS` | `1` | Enable path-style S3 URLs for Localstack |
| `QW_TEST_DATABASE_URL` | `postgres://quickwit-dev:quickwit-dev@localhost:5432/quickwit-metastore-dev` | PostgreSQL connection string |
| `RUST_MIN_STACK` | `67108864` | Minimum stack size (64 MB) for Rust threads |

**Sources:**
- [quickwit/Makefile:41-48]()

## Common Development Workflows

### Makefile Usage

The root `Makefile` provides a unified interface for development tasks.

| Command | Action |
|---------|--------|
| `make docker-compose-up` | Starts all Docker services [Makefile:25-27]() |
| `make docker-compose-down` | Stops and removes containers [Makefile:29-30]() |
| `make test-all` | Starts services and runs full test suite [Makefile:62-63]() |
| `make fix` | Runs clippy fix, formatter, and unused dependency check [quickwit/Makefile:20-26]() |
| `make fmt` | Formats Rust code (requires nightly toolchain) [quickwit/Makefile:8-15]() |
| `make build-ui` | Compiles the React UI [quickwit/Makefile:78-79]() |
| `make doc` | Generates technical documentation [quickwit/Makefile:4-6]() |

**Sources:**
- [Makefile:1-110]()
- [quickwit/Makefile:1-87]()
- [quickwit/CLAUDE.md:3-23]()

### Running Tests

Quickwit uses `cargo nextest` for high-performance test execution.

```bash
# Run all tests with Docker services
make test-all

# Run only failpoint tests (simulating failures)
make test-failpoints
```

**Sources:**
- [quickwit/Makefile:38-53]()
- [quickwit/CLAUDE.md:16-19]()

### UI Development

The UI is built with React and embedded into the Rust binary.

1. **Start Server:** `cargo run -- run --config ../config/quickwit.yaml`
2. **Install Deps:** `yarn --cwd quickwit-ui install`
3. **Start Dev Server:** `yarn --cwd quickwit-ui start`
4. **Access:** http://localhost:3000/ui

**Sources:**
- [CONTRIBUTING.md:58-63]()

### GitHub Codespaces

Quickwit supports GitHub Codespaces for a zero-setup cloud development environment. It uses the configuration defined in `.devcontainer/devcontainer.json`.

**Sources:**
- [CONTRIBUTING.md:38-42]()

## Code Entity Mapping

The following diagram maps high-level development concepts to their implementation files.

```mermaid
graph TD
    subgraph "Local Environment"
        DComp["docker-compose.yml"]
        MFile["Makefile"]
        LInit[".localstack/init.sh"]
    end

    subgraph "Rust Workspace"
        CCommon["quickwit-common<br/>Metrics/Shared Utils"]
        CProto["quickwit-proto<br/>gRPC Definitions"]
        CActors["quickwit-actors<br/>Actor Framework"]
        CServe["quickwit-serve<br/>REST/gRPC/UI Server"]
    end

    subgraph "UI"
        UIApp["quickwit-ui<br/>React Application"]
    end

    DComp -.->|"Provides Services"| CServe
    MFile -.->|"Builds"| UIApp
    MFile -.->|"Orchestrates"| DComp
    LInit -.->|"Configures"| DComp
    CProto -.->|"Used by"| CServe
    CActors -.->|"Drives"| CServe
```

**Sources:**
- [quickwit/CLAUDE.md:39-81]()
- [docker-compose.yml:1-206]()
- [Makefile:1-110]()

---

# Page: Building and Packaging

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/cargo-build-macos-binary/action.yml](.github/actions/cargo-build-macos-binary/action.yml)
- [.github/actions/cross-build-binary/action.yml](.github/actions/cross-build-binary/action.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [build/cross-images/aarch64-unknown-linux-gnu.dockerfile](build/cross-images/aarch64-unknown-linux-gnu.dockerfile)
- [build/cross-images/aarch64-unknown-linux-musl.dockerfile](build/cross-images/aarch64-unknown-linux-musl.dockerfile)
- [build/cross-images/x86_64-unknown-linux-gnu.dockerfile](build/cross-images/x86_64-unknown-linux-gnu.dockerfile)
- [build/cross-images/x86_64-unknown-linux-musl.dockerfile](build/cross-images/x86_64-unknown-linux-musl.dockerfile)
- [distribution/docker/ubuntu/Dockerfile](distribution/docker/ubuntu/Dockerfile)
- [quickwit/Cross.toml](quickwit/Cross.toml)
- [quickwit/quickwit-ui/Makefile](quickwit/quickwit-ui/Makefile)
- [quickwit/quickwit-ui/README.md](quickwit/quickwit-ui/README.md)
- [quickwit/quickwit-ui/index.html](quickwit/quickwit-ui/index.html)
- [quickwit/quickwit-ui/jest.config.js](quickwit/quickwit-ui/jest.config.js)
- [quickwit/quickwit-ui/mocks/monacoMock.js](quickwit/quickwit-ui/mocks/monacoMock.js)
- [quickwit/quickwit-ui/mocks/swaggerUIMock.js](quickwit/quickwit-ui/mocks/swaggerUIMock.js)
- [quickwit/quickwit-ui/package.json](quickwit/quickwit-ui/package.json)
- [quickwit/quickwit-ui/src/index.tsx](quickwit/quickwit-ui/src/index.tsx)
- [quickwit/quickwit-ui/yarn.lock](quickwit/quickwit-ui/yarn.lock)

</details>



This page documents the build and packaging infrastructure for Quickwit, including local development builds, cross-compilation for multiple architectures, Docker image creation, and release artifact generation. This covers the technical details of how binaries and containers are compiled, packaged, and distributed.

For information about development environment setup and testing, see [Development Environment](./5.1). For deployment strategies, see [Deployment Options](./5.4).

---

## Build System Overview

Quickwit uses a multi-tiered build system supporting various targets and packaging formats:

| Build Type | Tool | Output | Use Case |
|------------|------|--------|----------|
| Local Development | `cargo build` | Debug binary | Development, testing |
| Release Binary | `cargo build --release` | Optimized binary | Local installation |
| Cross-Compilation | `cross` | Multi-arch binaries | Linux ARM64, x86_64 |
| macOS Native | `cargo build` | macOS binaries | Apple Silicon and Intel |
| Docker Image | `docker build` | Container image | Deployment |
| Release Archive | `make archive` | `.tar.gz` package | Distribution |

The build system integrates the UI build process (see [UI Development](./5.5)) as a mandatory step, embedding the React application into the final binary.

**Sources:** [CONTRIBUTING.md:93-98](), [Dockerfile:1-9](), [Dockerfile:34-49]()

---

## Build Process Flow

The following diagram illustrates the data flow from source code to final distribution artifacts.

### Build Artifact Data Flow

```mermaid
graph TB
    subgraph "Source_Preparation"
        Source["Source Code<br/>quickwit/"]
        UISource["UI Source<br/>quickwit/quickwit-ui/"]
        Config["Default Config<br/>config/quickwit.yaml"]
    end
    
    subgraph "UI_Build_Phase"
        YarnInstall["yarn install"]
        ViteBuild["vite build"]
        UIAssets["UI Static Assets<br/>/build"]
    end
    
    subgraph "Rust_Compilation"
        Protoc["protoc<br/>gRPC Code Gen"]
        CargoBuild["cargo build<br/>or cross build"]
        EmbedUI["Embed UI Assets<br/>quickwit-ui crate"]
    end
    
    subgraph "Distribution"
        Binary["quickwit binary"]
        Docker["Docker Image"]
        Tarball["Release Archive<br/>.tar.gz"]
    end
    
    UISource --> YarnInstall
    YarnInstall --> ViteBuild
    ViteBuild --> UIAssets
    
    UIAssets --> EmbedUI
    Source --> CargoBuild
    Protoc --> CargoBuild
    EmbedUI --> CargoBuild
    
    CargoBuild --> Binary
    Binary --> Docker
    Binary --> Tarball
    Config --> Docker
    Config --> Tarball
```

The build process always requires the UI to be built first, as it is embedded into the Rust binary. The `Dockerfile` handles this via a multi-stage build.

**Sources:** [Dockerfile:1-76](), [quickwit/quickwit-ui/package.json:53-55](), [CONTRIBUTING.md:104-106]()

---

## UI Build Process (Yarn/Vite)

The Quickwit UI is a React application located in `quickwit/quickwit-ui/`. It is built using `Vite` and packaged as static assets that the Rust binary serves.

- **Dependencies**: Managed via `yarn.lock` [quickwit/quickwit-ui/yarn.lock:1-10]().
- **Build Command**: `yarn build` executes `vite build --outDir build` [quickwit/quickwit-ui/package.json:55]().
- **Post-build**: Copies a specialized `.gitignore` to the build directory to manage artifact tracking [quickwit/quickwit-ui/package.json:57]().

In the Docker build, this is encapsulated in the `ui-builder` stage [Dockerfile:1-9]().

**Sources:** [quickwit/quickwit-ui/package.json:1-66](), [quickwit/quickwit-ui/Makefile:1-11]()

---

## Rust Compilation (Cargo)

Quickwit is primarily a Rust project. The binary is built using `cargo`, targeting the `quickwit-cli` package which produces the `quickwit` executable.

### Compilation Entity Mapping

```mermaid
graph LR
    subgraph "Code_Entities"
        CLI["quickwit-cli"]
        UIPkg["quickwit-ui (Rust crate)"]
        Protos["quickwit-proto"]
    end

    subgraph "Build_Process"
        CARGO["cargo build"]
        FEAT["--features release-feature-set"]
        PROF["--release"]
    end

    subgraph "System_Artifacts"
        BIN["/usr/local/bin/quickwit"]
    end

    CLI --> CARGO
    UIPkg --> CARGO
    Protos --> CARGO
    FEAT --> CARGO
    PROF --> CARGO
    CARGO --> BIN
```

### Feature Flags and Profiles
Quickwit uses specific feature sets for production builds:
- `release-feature-set`: The standard set of features for production [Dockerfile:13]().
- `release-feature-vendored-set`: Used for cross-compiled binaries to ensure all dependencies (like OpenSSL) are statically linked [quickwit/.github/actions/cross-build-binary/action.yml:40]().

**Sources:** [Dockerfile:11-50](), [.github/actions/cross-build-binary/action.yml:39-46]()

---

## Cross-Compilation

Quickwit uses [`cross`](https://github.com/rust-embedded/cross) to build binaries for different architectures (x86_64, aarch64) and C libraries (GNU, MUSL).

### Custom Cross Images
Because Quickwit has complex dependencies (Protobuf, OpenSSL, SASL), it uses custom Docker images for `cross`. These are defined in `build/cross-images/`.

- **x86_64-unknown-linux-gnu**: Based on Ubuntu 20.04 to provide a modern `libclang` for `bindgen` [build/cross-images/x86_64-unknown-linux-gnu.dockerfile:1-6]().
- **aarch64-unknown-linux-gnu**: Includes `libsasl2-dev:arm64` for Kafka support [build/cross-images/aarch64-unknown-linux-gnu.dockerfile:15-21]().
- **MUSL Targets**: Build OpenSSL and Zlib from source within the container to ensure fully static linking [build/cross-images/aarch64-unknown-linux-musl.dockerfile:15-33]().

**Sources:** [CONTRIBUTING.md:93-98](), [build/cross-images/x86_64-unknown-linux-gnu.dockerfile:1-20](), [build/cross-images/aarch64-unknown-linux-musl.dockerfile:1-47]()

---

## Docker Packaging

The primary distribution format for Quickwit is a Docker image based on `debian:bookworm-slim`.

### Multi-Stage Dockerfile
The `Dockerfile` in the root directory defines a three-stage process:

1.  **`ui-builder`**: Uses `node:24` to run `yarn build` [Dockerfile:1-9]().
2.  **`bin-builder`**: Uses `rust:bookworm`. It installs system dependencies (`clang`, `cmake`, `protobuf-compiler`), copies the built UI from the first stage, and runs `cargo build` [Dockerfile:11-50]().
3.  **`quickwit` (Final)**: A slim runtime image. It copies the final binary from `bin-builder` to `/usr/local/bin/quickwit` and sets up the default config and data directories [Dockerfile:52-76]().

### Metadata Embedding
During the build, git metadata is injected into the binary using environment variables:
- `QW_COMMIT_DATE`
- `QW_COMMIT_HASH`
- `QW_COMMIT_TAGS`

These are used by the CLI to report the version accurately [Dockerfile:15-21]().

**Sources:** [Dockerfile:1-76](), [distribution/docker/ubuntu/Dockerfile:1-31]()

---

## Release Artifact Creation

In addition to Docker images, Quickwit produces `.tar.gz` archives for manual installation.

### Archive Structure
The GitHub Actions `cross-build-binary` and `cargo-build-macos-binary` workflows handle the creation of these archives using a `make archive` command.

| File | Destination in Archive |
|------|------------------------|
| `quickwit` (binary) | Root directory |
| `quickwit.yaml` | `config/quickwit.yaml` |
| `LICENSE` | Root directory |
| `qwdata/` | Root directory (empty) |

**Sources:** [.github/actions/cross-build-binary/action.yml:47-51](), [.github/actions/cargo-build-macos-binary/action.yml:51-55]()

### CI/CD Integration
- **GitHub Actions**: Workflows in `.github/actions/` automate the build across Linux and macOS [quickwit/.github/actions/cargo-build-macos-binary/action.yml:1-71]().
- **Artifact Retention**: Nightly builds are retained for 3 days [quickwit/.github/actions/cross-build-binary/action.yml:52-57]().
- **Release Tags**: Pushing a tag starting with `v*` or `qw*` triggers a production Docker build and GitHub Release upload [CONTRIBUTING.md:100-103]().

**Sources:** [CONTRIBUTING.md:93-103](), [.github/actions/cross-build-binary/action.yml:1-67]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.claude/skills/sesh-mode/SKILL.md](.claude/skills/sesh-mode/SKILL.md)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/dependency.yml](.github/workflows/dependency.yml)
- [.github/workflows/publish_cross_images.yml](.github/workflows/publish_cross_images.yml)
- [.github/workflows/publish_docker_images.yml](.github/workflows/publish_docker_images.yml)
- [.github/workflows/publish_lambda.yaml](.github/workflows/publish_lambda.yaml)
- [.github/workflows/publish_nightly_packages.yml](.github/workflows/publish_nightly_packages.yml)
- [.github/workflows/publish_release_packages.yml](.github/workflows/publish_release_packages.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/ui-ci.yml](.github/workflows/ui-ci.yml)
- [.gitignore](.gitignore)
- [docs/internals/specs/tla/CLAUDE.md](docs/internals/specs/tla/CLAUDE.md)
- [docs/internals/specs/tla/MergePipelineShutdown.cfg](docs/internals/specs/tla/MergePipelineShutdown.cfg)
- [docs/internals/specs/tla/MergePipelineShutdown.tla](docs/internals/specs/tla/MergePipelineShutdown.tla)
- [docs/internals/specs/tla/MergePipelineShutdown_chains.cfg](docs/internals/specs/tla/MergePipelineShutdown_chains.cfg)
- [docs/reference/aggregation.md](docs/reference/aggregation.md)
- [quickwit/quickwit-common/src/kill_switch.rs](quickwit/quickwit-common/src/kill_switch.rs)
- [quickwit/quickwit-dst/src/events/merge_pipeline.rs](quickwit/quickwit-dst/src/events/merge_pipeline.rs)
- [quickwit/quickwit-dst/src/events/mod.rs](quickwit/quickwit-dst/src/events/mod.rs)
- [quickwit/quickwit-dst/src/invariants/merge_pipeline.rs](quickwit/quickwit-dst/src/invariants/merge_pipeline.rs)
- [quickwit/quickwit-indexing/src/controlled_directory.rs](quickwit/quickwit-indexing/src/controlled_directory.rs)
- [quickwit/quickwit-integration-tests/Cargo.toml](quickwit/quickwit-integration-tests/Cargo.toml)
- [quickwit/quickwit-integration-tests/src/test_utils/mod.rs](quickwit/quickwit-integration-tests/src/test_utils/mod.rs)
- [quickwit/quickwit-integration-tests/src/tests/basic_tests.rs](quickwit/quickwit-integration-tests/src/tests/basic_tests.rs)
- [quickwit/quickwit-integration-tests/src/tests/mod.rs](quickwit/quickwit-integration-tests/src/tests/mod.rs)
- [quickwit/quickwit-integration-tests/src/tests/otlp_tests.rs](quickwit/quickwit-integration-tests/src/tests/otlp_tests.rs)
- [quickwit/quickwit-integration-tests/src/tests/sqs_tests.rs](quickwit/quickwit-integration-tests/src/tests/sqs_tests.rs)
- [quickwit/quickwit-integration-tests/src/tests/update_tests/doc_mapping_tests.rs](quickwit/quickwit-integration-tests/src/tests/update_tests/doc_mapping_tests.rs)
- [quickwit/quickwit-integration-tests/src/tests/update_tests/mod.rs](quickwit/quickwit-integration-tests/src/tests/update_tests/mod.rs)
- [quickwit/quickwit-integration-tests/src/tests/update_tests/restart_indexer_tests.rs](quickwit/quickwit-integration-tests/src/tests/update_tests/restart_indexer_tests.rs)
- [quickwit/quickwit-integration-tests/src/tests/update_tests/search_settings_tests.rs](quickwit/quickwit-integration-tests/src/tests/update_tests/search_settings_tests.rs)
- [quickwit/quickwit-query/src/aggregations.rs](quickwit/quickwit-query/src/aggregations.rs)
- [quickwit/rest-api-tests/run_tests.py](quickwit/rest-api-tests/run_tests.py)
- [quickwit/rest-api-tests/scenarii/aggregations/0001-aggregations.yaml](quickwit/rest-api-tests/scenarii/aggregations/0001-aggregations.yaml)
- [quickwit/rest-api-tests/scenarii/aggregations/0002-doc-len.yaml](quickwit/rest-api-tests/scenarii/aggregations/0002-doc-len.yaml)
- [quickwit/rest-api-tests/scenarii/aggregations/_ctx.yaml](quickwit/rest-api-tests/scenarii/aggregations/_ctx.yaml)
- [quickwit/rest-api-tests/scenarii/aggregations/_setup.quickwit.yaml](quickwit/rest-api-tests/scenarii/aggregations/_setup.quickwit.yaml)
- [quickwit/rest-api-tests/scenarii/aggregations/_teardown.quickwit.yaml](quickwit/rest-api-tests/scenarii/aggregations/_teardown.quickwit.yaml)
- [quickwit/rest-api-tests/scenarii/default_search_fields/_setup.quickwit.yaml](quickwit/rest-api-tests/scenarii/default_search_fields/_setup.quickwit.yaml)
- [quickwit/rest-api-tests/scenarii/es_compatibility/_setup.quickwit.yaml](quickwit/rest-api-tests/scenarii/es_compatibility/_setup.quickwit.yaml)
- [quickwit/rest-api-tests/scenarii/es_compatibility/multi-indices/_setup.quickwit.yaml](quickwit/rest-api-tests/scenarii/es_compatibility/multi-indices/_setup.quickwit.yaml)
- [quickwit/rest-api-tests/scenarii/qw_search_api/_setup.quickwit.yaml](quickwit/rest-api-tests/scenarii/qw_search_api/_setup.quickwit.yaml)
- [quickwit/rest-api-tests/scenarii/sort_orders/0001-sort-elasticapi.yaml](quickwit/rest-api-tests/scenarii/sort_orders/0001-sort-elasticapi.yaml)
- [quickwit/rest-api-tests/scenarii/sort_orders/_setup.quickwit.yaml](quickwit/rest-api-tests/scenarii/sort_orders/_setup.quickwit.yaml)

</details>



## Purpose and Scope

This document covers the testing infrastructure for Quickwit, including unit tests, integration tests, failpoint testing, REST API testing, UI testing, and code coverage workflows. It also details the advanced verification strategies used for distributed systems reliability, including **Deterministic Simulation Testing (DST)** and **TLA+ model checking**.

Quickwit employs a "simulation-first" development workflow where critical distributed algorithms (like the indexing pipeline or ingest replication) are modeled and simulated before or alongside implementation.

---

## Test Types and Organization

Quickwit uses multiple testing strategies organized by test type and execution environment.

### Test Module Structure

```mermaid
graph TB
    subgraph "quickwit-cli"
        CliTests["tests/<br/>Unit + Integration"]
        CliFailpoints["tests/failpoints.rs"]
    end
    
    subgraph "quickwit-indexing"
        IndexingTests["tests/<br/>Unit Tests"]
        ControlledDir["controlled_directory.rs"]
    end
    
    subgraph "quickwit-dst"
        DST_Engine["quickwit-dst/src/"]
        DST_Events["events/merge_pipeline.rs"]
        DST_Invariants["invariants/merge_pipeline.rs"]
    end
    
    subgraph "rest-api-tests"
        PythonTests["run_tests.py<br/>HTTP API Validation"]
        Scenarios["scenarii/qw_search_api/"]
    end
    
    subgraph "quickwit-ui"
        PlaywrightTests["Playwright e2e"]
        JestTests["Unit tests"]
    end
    
    CargoNextest["cargo-nextest<br/>Test Runner"]
    
    CargoNextest --> CliTests
    CargoNextest --> IndexingTests
    CargoNextest --> CliFailpoints
    CargoNextest --> DST_Engine
    
    style CargoNextest fill:#f9f9f9
    style PythonTests fill:#f9f9f9
    style DST_Engine fill:#f9f9f9
```

**Sources:** [.github/workflows/ci.yml:113-116](), [.github/workflows/ui-ci.yml:45-105](), [quickwit/quickwit-dst/src/events/mod.rs:1-10]()

### Unit and Integration Tests

Tests are located in `tests/` directories within each crate. The test runner is `cargo-nextest`, configured via CI workflows.

**Test Execution Commands:**
```bash
# Standard unit tests with PostgreSQL and metrics features
cargo nextest run --features=postgres,metrics --retries 1

# All features enabled (used in coverage)
cargo nextest run --all-features --retries 4
```

**Required Services:**
- PostgreSQL on port 5432 for metastore tests.
- Connection string: `QW_TEST_DATABASE_URL=postgres://quickwit-dev:quickwit-dev@localhost:5432/quickwit-metastore-dev`.

**Sources:** [.github/workflows/ci.yml:113-116](), [.github/workflows/ci.yml:17-23](), [.github/workflows/coverage.yml:26-27]()

### Failpoint Testing

Failpoint tests inject controlled failures at specific code points using the `fail` crate. These tests verify error handling, retry logic, and recovery mechanisms in scenarios like network partitions or disk failures.

**Execution:**
```bash
cargo nextest run --test failpoints --features fail/failpoints --retries 4
```

**Sources:** [.github/workflows/coverage.yml:169-169](), [quickwit/quickwit-common/src/kill_switch.rs:1-15]()

---

## Simulation-First Development

Quickwit uses a verification pyramid ranging from formal specifications to deterministic simulations.

### TLA+ Model Checking
For complex distributed protocols, Quickwit maintains TLA+ specifications to prove safety and liveness properties.
- **Location:** `docs/internals/specs/tla/`
- **Key Specs:** `MergePipelineShutdown.tla` models the coordination required to shut down indexing actors without data loss.

**Sources:** [docs/internals/specs/tla/MergePipelineShutdown.tla:1-50](), [docs/internals/specs/tla/MergePipelineShutdown.cfg:1-10]()

### Deterministic Simulation Testing (DST)
The `quickwit-dst` crate provides a framework for deterministic testing. It allows simulating a cluster where time, network latency, and scheduling are controlled. This makes "flaky" distributed bugs 100% reproducible.

**Key Components:**
- `quickwit-dst/src/events/`: Defines discrete events that can occur in the simulation (e.g., `MergePipelineEvent`).
- `quickwit-dst/src/invariants/`: Defines properties that must always hold true (e.g., `merge_pipeline` invariants).

**Sources:** [quickwit/quickwit-dst/src/events/merge_pipeline.rs:1-20](), [quickwit/quickwit-dst/src/invariants/merge_pipeline.rs:1-20]()

---

## REST API Testing

Quickwit uses a Python-based suite to perform black-box testing of the REST and Elasticsearch-compatible APIs.

**Workflow:**
1. The `run_tests.py` script starts the `quickwit` binary.
2. It executes YAML-defined scenarios in `quickwit/rest-api-tests/scenarii/`.
3. It compares actual JSON responses against expected patterns.

**Example Scenario Structure:**
Scenarios include a `_setup.quickwit.yaml` to initialize indexes and ingest data before running specific assertions.

| Scenario Category | Path |
|-------------------|------|
| Search API | `quickwit/rest-api-tests/scenarii/qw_search_api/` |
| ES Compatibility | `quickwit/rest-api-tests/scenarii/es_compatibility/` |
| Aggregations | `quickwit/rest-api-tests/scenarii/aggregations/` |

**Sources:** [quickwit/rest-api-tests/run_tests.py:1-50](), [quickwit/rest-api-tests/scenarii/qw_search_api/_setup.quickwit.yaml:1-35](), [quickwit/rest-api-tests/scenarii/es_compatibility/_setup.quickwit.yaml:1-40]()

---

## UI Testing

The Quickwit UI testing pipeline includes unit tests (Jest) and end-to-end tests (Playwright).

**E2E Workflow:**
```mermaid
graph LR
    BuildUI["yarn build"] --> BuildBinary["cargo build --features=postgres"]
    BuildBinary --> StartServices["quickwit run --service searcher --service metastore"]
    StartServices --> Playwright["yarn e2e-test"]
```

**Sources:** [.github/workflows/ui-ci.yml:92-105](), [.github/workflows/ui-ci.yml:40-42]()

---

## Infrastructure and Test Services

### Docker Compose Services
Quickwit uses Docker Compose to provide local emulators for cloud services.

| Service | Port | Image | Role |
|---------|------|-------|------|
| **LocalStack** | 4566 | `localstack/localstack` | S3, Kinesis, SQS |
| **Postgres** | 5432 | `postgres:latest` | Metastore backend |
| **Kafka** | 9092 | `confluentinc/confluent-local` | Kafka source |
| **PubSub** | 8681 | `gcloud-pubsub-emulator` | GCP Pub/Sub source |
| **Azurite** | 10000 | `mcr.microsoft.com/azure-storage/azurite` | Azure Blob Storage |

**Sources:** [.github/workflows/coverage.yml:38-109](), [.github/workflows/coverage.yml:146-156]()

### Code Coverage Pipeline
Coverage is generated using `cargo-llvm-cov` and uploaded to Codecov.

```bash
# Coverage generation steps
cargo llvm-cov clean --workspace
cargo llvm-cov nextest --no-report --test failpoints --features fail/failpoints
RUST_MIN_STACK=67108864 cargo llvm-cov nextest --no-report --all-features
cargo llvm-cov report --lcov --output-path lcov.info
```

**Sources:** [.github/workflows/coverage.yml:167-173]()

---

## Test Environment Variables

| Variable | Value | Purpose |
|----------|-------|---------|
| `QW_DISABLE_TELEMETRY` | `1` | Prevents tests from sending usage data. |
| `QW_S3_ENDPOINT` | `http://localhost:4566` | Points storage to LocalStack. |
| `RUST_MIN_STACK` | `67108864` | Increases stack size for deep recursion tests. |
| `PUBSUB_EMULATOR_HOST` | `localhost:8681` | Configures GCP Pub/Sub client for testing. |

**Sources:** [.github/workflows/coverage.yml:17-27](), [.github/workflows/coverage.yml:170-171]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/tutorials/otel-logs/otel-values.yaml](config/tutorials/otel-logs/otel-values.yaml)
- [distribution/ecs/README.md](distribution/ecs/README.md)
- [distribution/ecs/example/terraform.tf](distribution/ecs/example/terraform.tf)
- [distribution/ecs/quickwit/configs.tf](distribution/ecs/quickwit/configs.tf)
- [distribution/ecs/quickwit/iam.tf](distribution/ecs/quickwit/iam.tf)
- [distribution/ecs/quickwit/quickwit-control-plane.tf](distribution/ecs/quickwit/quickwit-control-plane.tf)
- [distribution/ecs/quickwit/quickwit-indexer.tf](distribution/ecs/quickwit/quickwit-indexer.tf)
- [distribution/ecs/quickwit/quickwit-janitor.tf](distribution/ecs/quickwit/quickwit-janitor.tf)
- [distribution/ecs/quickwit/quickwit-metastore.tf](distribution/ecs/quickwit/quickwit-metastore.tf)
- [distribution/ecs/quickwit/quickwit-searcher.tf](distribution/ecs/quickwit/quickwit-searcher.tf)
- [distribution/ecs/quickwit/service/ecs.tf](distribution/ecs/quickwit/service/ecs.tf)
- [distribution/ecs/quickwit/service/variables.tf](distribution/ecs/quickwit/service/variables.tf)
- [distribution/ecs/quickwit/variables.tf](distribution/ecs/quickwit/variables.tf)
- [docs/assets/images/screenshot-glasskube-ui.png](docs/assets/images/screenshot-glasskube-ui.png)
- [docs/assets/screenshot-ui-otel-logs.png](docs/assets/screenshot-ui-otel-logs.png)
- [docs/deployment/cluster-sizing.md](docs/deployment/cluster-sizing.md)
- [docs/deployment/deployment-modes.md](docs/deployment/deployment-modes.md)
- [docs/deployment/kubernetes/_category_.yaml](docs/deployment/kubernetes/_category_.yaml)
- [docs/deployment/kubernetes/gke.md](docs/deployment/kubernetes/gke.md)
- [docs/deployment/kubernetes/glasskube.md](docs/deployment/kubernetes/glasskube.md)
- [docs/deployment/kubernetes/helm.md](docs/deployment/kubernetes/helm.md)
- [docs/distributed-tracing/otel-service.md](docs/distributed-tracing/otel-service.md)
- [docs/distributed-tracing/overview.md](docs/distributed-tracing/overview.md)
- [docs/distributed-tracing/plug-quickwit-to-jaeger.md](docs/distributed-tracing/plug-quickwit-to-jaeger.md)
- [docs/distributed-tracing/send-traces/_category_.yaml](docs/distributed-tracing/send-traces/_category_.yaml)
- [docs/distributed-tracing/send-traces/using-otel-collector.md](docs/distributed-tracing/send-traces/using-otel-collector.md)
- [docs/distributed-tracing/send-traces/using-otel-sdk-python.md](docs/distributed-tracing/send-traces/using-otel-sdk-python.md)
- [docs/log-management/otel-service.md](docs/log-management/otel-service.md)
- [docs/log-management/overview.md](docs/log-management/overview.md)
- [docs/log-management/send-logs/using-otel-collector-with-helm.md](docs/log-management/send-logs/using-otel-collector-with-helm.md)
- [docs/log-management/send-logs/using-otel-collector.md](docs/log-management/send-logs/using-otel-collector.md)
- [docs/log-management/supported-agents.md](docs/log-management/supported-agents.md)
- [quickwit/quickwit-indexing/src/actors/merge_split_downloader.rs](quickwit/quickwit-indexing/src/actors/merge_split_downloader.rs)
- [quickwit/quickwit-indexing/src/split_store/indexing_split_cache.rs](quickwit/quickwit-indexing/src/split_store/indexing_split_cache.rs)
- [quickwit/quickwit-indexing/src/split_store/indexing_split_store.rs](quickwit/quickwit-indexing/src/split_store/indexing_split_store.rs)
- [quickwit/quickwit-indexing/src/split_store/mod.rs](quickwit/quickwit-indexing/src/split_store/mod.rs)
- [quickwit/quickwit-indexing/src/split_store/split_store_quota.rs](quickwit/quickwit-indexing/src/split_store/split_store_quota.rs)

</details>



This document covers deployment strategies for Quickwit across different infrastructure types. The primary deployment methods are:

1. **Docker containers** - Pre-built images from Docker Hub.
2. **Kubernetes** - StatefulSets and Deployments with Helm or raw manifests.
3. **AWS ECS** - Terraform modules for AWS Fargate/ECS deployments.
4. **Bare metal/VM** - Binary releases with systemd services.

## Overview

Quickwit supports flexible deployment topologies based on the `enabled_services` configuration parameter. Core services include: `searcher`, `indexer`, `metastore`, `control_plane`, and `janitor` [docs/deployment/deployment-modes.md:6-12]().

Quickwit is distributed as a single binary or Docker image. The behavior is controlled via the `--service` option of the `quickwit run` command [docs/deployment/deployment-modes.md:14]().

| Method | Use Case | Advantages | Considerations |
|--------|----------|------------|----------------|
| Docker single container | Development, testing | Simple setup, fast start | No persistence by default |
| Kubernetes (Helm) | Production clusters | Auto-scaling, HA, declarative | Complexity, k8s expertise |
| AWS ECS (Terraform) | AWS-native infra | Managed Fargate, RDS integration | AWS costs, Terraform usage |
| Bare metal/VM | Traditional infra | Full control, no container overhead | Manual lifecycle management |

Sources: [docs/deployment/deployment-modes.md:1-15](), [quickwit-config/src/node_config/mod.rs:47-234]()

## Deployment Topologies

### Standalone vs. Cluster Mode

*   **Standalone Mode**: Simplest way to start. All services run on a single node. Suitable for experiments or small scale POCs (recommended 2 cores, 8GB RAM) [docs/deployment/deployment-modes.md:16-18](), [docs/deployment/cluster-sizing.md:94-99]().
*   **Cluster Mode**: Multi-node deployment. Requires shared storage (S3, GCS, Azure) and usually a PostgreSQL metastore for heavy workloads [docs/deployment/deployment-modes.md:20-22](), [docs/deployment/deployment-modes.md:33-36]().

### Service Sizing Guidelines

| Service | CPU Recommendation | RAM Recommendation | Storage / Notes |
|---------|--------------------|--------------------|-----------------|
| **Indexer** | ~7.5MB/s per core | 4GB per core | 120GB+ local SSD for split cache & WAL [docs/deployment/cluster-sizing.md:23-36]() |
| **Searcher** | Workload dependent | 8GB per core (S3) | Stateless; 4GB/core for fast storage [docs/deployment/cluster-sizing.md:50-64]() |
| **Control Plane** | 1 core | 2GB | Lightweight, no disk required [docs/deployment/cluster-sizing.md:78-79]() |
| **Metastore** | 1-2 cores | 2-4GB | PostgreSQL recommended for HA [docs/deployment/cluster-sizing.md:81-88]() |
| **Janitor** | 1 core | 2GB | Dimension like indexer if using Delete API [docs/deployment/cluster-sizing.md:89-93]() |

Sources: [docs/deployment/cluster-sizing.md:1-107](), [docs/deployment/deployment-modes.md:24-32]()

## Kubernetes Deployment

Kubernetes is the recommended path for production. Quickwit provides a [Helm chart](https://github.com/quickwit-oss/helm-charts) to manage the complexity of service decomposition [docs/deployment/deployment-modes.md:20-22]().

### Kubernetes Architecture and Code Mapping

The following diagram bridges the Kubernetes entities to the underlying Rust service implementations and configuration structures.

```mermaid
graph TB
    subgraph K8s["Kubernetes (Helm Deployment)"]
        subgraph StatefulSet["Indexer StatefulSet (quickwit-indexer)"]
            IdxPod["Indexer Pod"]
            IngesterSvc["Ingester (IngestV2)"]
        end
        
        subgraph Deployment["Searcher Deployment (quickwit-searcher)"]
            SrchPod["Searcher Pod"]
        end
    end

    subgraph CodeSpace["Code Entity Space"]
        NodeConfig["NodeConfig [quickwit-config]"]
        IndexingService["IndexingService [quickwit-indexing]"]
        SearchService["SearchService [quickwit-search]"]
        Ingester["Ingester [quickwit-ingest]"]
        SplitStore["IndexingSplitStore"]
    end

    IdxPod -- "enabled_services: [indexer]" --> IndexingService
    IdxPod -- "WAL/Cache" --> SplitStore
    SrchPod -- "enabled_services: [searcher]" --> SearchService
    IngesterSvc -- "IngestRouter" --> Ingester
    NodeConfig -- "Defines" --> IdxPod
```

### Cloud-Specific Kubernetes Guides
*   **Google GKE**: Uses GCS for storage. Requires binding GCP Service Accounts to GKE Service Accounts via Workload Identity [docs/deployment/kubernetes/gke.md:7-47]().
*   **OpenTelemetry Integration**: When deploying on K8s, an OTEL collector is often deployed as a `daemonset` to export logs to the Quickwit Indexer gRPC endpoint (port 7281) [docs/log-management/send-logs/using-otel-collector-with-helm.md:142-164]().

Sources: [docs/deployment/kubernetes/gke.md:1-104](), [docs/log-management/send-logs/using-otel-collector-with-helm.md:1-183]()

## AWS ECS (Terraform)

For AWS users, Quickwit provides Terraform modules to deploy on ECS/Fargate [distribution/ecs/README.md:1-15]().

### ECS Module Components
*   **VPC & Subnets**: Deployments are typically in private subnets with NAT Gateways or VPC Endpoints for S3/ECR [distribution/ecs/README.md:17-23]().
*   **Metastore**: Provisioned via AWS RDS (PostgreSQL). Multi-AZ is recommended for HA instead of backups to maintain consistency with S3 [distribution/ecs/README.md:32-37]().
*   **Task Policies**: IAM policies are attached to indexers to access sources like Kinesis [distribution/ecs/README.md:58-60]().

### Terraform Configuration Example
```terraform
module "quickwit" {
  source = "github.com/quickwit-oss/quickwit/distribution/ecs/quickwit"

  vpc_id     = var.vpc_id
  subnet_ids = var.subnet_ids
  
  quickwit_indexer = {
    desired_count = 3
    memory        = 8192
    cpu           = 4096
  }
}
```
Sources: [distribution/ecs/README.md:1-139](), [distribution/ecs/example/terraform.tf:24-88]()

## Production Configuration for Indexing

In production, managing how splits are stored and moved is critical for performance. The `IndexingSplitStore` manages the lifecycle of index files (splits) between local cache and remote storage [quickwit-indexing/src/split_store/indexing_split_store.rs:36-55]().

### Split Lifecycle Data Flow

```mermaid
graph LR
    subgraph LocalNode["Indexer Node"]
        Indexer["IndexingService"]
        Cache["IndexingSplitCache"]
        Quota["SplitStoreQuota"]
    end
    
    subgraph Remote["Remote Storage"]
        S3["S3 / GCS / Azure"]
    end

    Indexer -- "store_split()" --> S3
    Indexer -- "If !mature" --> Cache
    Cache -- "Check limits" --> Quota
    Indexer -- "fetch_and_open_split()" --> Cache
    Cache -- "Miss" --> S3
```

### Key Components
*   **IndexingSplitStore**: Wrapper around `Storage` to upload/download splits with efficient caching [quickwit-indexing/src/split_store/indexing_split_store.rs:36-55]().
*   **SplitStoreQuota**: Keeps track of cache size and file counts to prevent disk exhaustion [quickwit-indexing/src/split_store/split_store_quota.rs:20-29]().
*   **MergeSplitDownloader**: An actor that fetches splits from the `IndexingSplitStore` to a local scratch directory for merge operations [quickwit-indexing/src/actors/merge_split_downloader.rs:31-36]().

Sources: [quickwit-indexing/src/split_store/indexing_split_store.rs:109-160](), [quickwit-indexing/src/split_store/split_store_quota.rs:59-69](), [quickwit-indexing/src/actors/merge_split_downloader.rs:93-127]()

## Observability and Monitoring

Quickwit provides a native OpenTelemetry (OTLP) gRPC endpoint for receiving logs and traces [docs/log-management/otel-service.md:6-9]().

*   **Endpoint**: Enabled by default on port 7281.
*   **Customization**: Can be disabled via `QW_ENABLE_OTLP_ENDPOINT=false` [docs/log-management/otel-service.md:11-18]().
*   **Jaeger Integration**: Quickwit can serve as a span storage backend for Jaeger via gRPC [docs/distributed-tracing/send-traces/using-otel-sdk-python.md:27-57]().

Sources: [docs/log-management/otel-service.md:1-126](), [docs/distributed-tracing/send-traces/using-otel-sdk-python.md:216-235]()

---

# Page: UI Development

# UI Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [quickwit/quickwit-ui/Makefile](quickwit/quickwit-ui/Makefile)
- [quickwit/quickwit-ui/README.md](quickwit/quickwit-ui/README.md)
- [quickwit/quickwit-ui/index.html](quickwit/quickwit-ui/index.html)
- [quickwit/quickwit-ui/jest.config.js](quickwit/quickwit-ui/jest.config.js)
- [quickwit/quickwit-ui/mocks/monacoMock.js](quickwit/quickwit-ui/mocks/monacoMock.js)
- [quickwit/quickwit-ui/mocks/swaggerUIMock.js](quickwit/quickwit-ui/mocks/swaggerUIMock.js)
- [quickwit/quickwit-ui/package.json](quickwit/quickwit-ui/package.json)
- [quickwit/quickwit-ui/src/components/IndexSideBar.tsx](quickwit/quickwit-ui/src/components/IndexSideBar.tsx)
- [quickwit/quickwit-ui/src/components/IndexSummary.tsx](quickwit/quickwit-ui/src/components/IndexSummary.tsx)
- [quickwit/quickwit-ui/src/components/IndexesTable.tsx](quickwit/quickwit-ui/src/components/IndexesTable.tsx)
- [quickwit/quickwit-ui/src/components/QueryActionBar.tsx](quickwit/quickwit-ui/src/components/QueryActionBar.tsx)
- [quickwit/quickwit-ui/src/components/QueryEditor/config.ts](quickwit/quickwit-ui/src/components/QueryEditor/config.ts)
- [quickwit/quickwit-ui/src/components/SearchResult/ResultTable.tsx](quickwit/quickwit-ui/src/components/SearchResult/ResultTable.tsx)
- [quickwit/quickwit-ui/src/components/SearchResult/Row.tsx](quickwit/quickwit-ui/src/components/SearchResult/Row.tsx)
- [quickwit/quickwit-ui/src/components/TimeRangeSelect.tsx](quickwit/quickwit-ui/src/components/TimeRangeSelect.tsx)
- [quickwit/quickwit-ui/src/index.tsx](quickwit/quickwit-ui/src/index.tsx)
- [quickwit/quickwit-ui/src/services/client.ts](quickwit/quickwit-ui/src/services/client.ts)
- [quickwit/quickwit-ui/src/utils/models.ts](quickwit/quickwit-ui/src/utils/models.ts)
- [quickwit/quickwit-ui/src/views/IndexView.test.jsx](quickwit/quickwit-ui/src/views/IndexView.test.jsx)
- [quickwit/quickwit-ui/src/views/IndexView.tsx](quickwit/quickwit-ui/src/views/IndexView.tsx)
- [quickwit/quickwit-ui/src/views/IndexesView.test.jsx](quickwit/quickwit-ui/src/views/IndexesView.test.jsx)
- [quickwit/quickwit-ui/src/views/SearchView.test.jsx](quickwit/quickwit-ui/src/views/SearchView.test.jsx)
- [quickwit/quickwit-ui/src/views/SearchView.tsx](quickwit/quickwit-ui/src/views/SearchView.tsx)
- [quickwit/quickwit-ui/yarn.lock](quickwit/quickwit-ui/yarn.lock)

</details>



This page documents the development workflow, build process, and React application architecture for Quickwit's user interface. The UI is a standalone React application located in `quickwit/quickwit-ui` that is built into static assets and embedded into the Quickwit Rust binary.

## Architecture Overview

The Quickwit UI is a React single-page application (SPA) that provides an interactive interface for index management, search execution, and cluster monitoring. It communicates with the Quickwit backend via the REST API.

### UI Development and Deployment Flow

```mermaid
graph TB
    subgraph "Development Environment"
        vite_dev["Vite Dev Server<br/>(Port 5173/3000)"]
        react_app["React Application<br/>(Source)"]
        proxy["API Proxy<br/>(to :7280)"]
        
        react_app --> vite_dev
        vite_dev --> proxy
    end
    
    subgraph "Quickwit Backend"
        qw_binary["Quickwit Binary"]
        rest_api["REST API Gateway<br/>(quickwit-serve)"]
        
        qw_binary --> rest_api
    end
    
    subgraph "Production Build Process"
        vite_build["vite build<br/>(package.json:55)"]
        static_assets["Static Assets<br/>(quickwit-ui/build/)"]
        rust_embed["Rust Binary Embedding<br/>(Dockerfile:34)"]
        
        react_app --> vite_build
        vite_build --> static_assets
        static_assets --> rust_embed
    end
    
    proxy -.-> rest_api
    rust_embed --> qw_binary
```

**Sources**: [quickwit/quickwit-ui/package.json:54-55](), [Dockerfile:1-9](), [Dockerfile:34]()

## React Application Structure

The UI is built using React 19, TypeScript, and Vite. It utilizes Material-UI (MUI) for components and Monaco Editor for query editing.

### Technology Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 19.2.4 | UI Library |
| TypeScript | 5.9.3 | Programming Language |
| Vite | 7.3.1 | Build Tool & Dev Server |
| Material-UI | 7.3.8 | Component Library |
| Monaco Editor | 0.55.1 | Code Editor for Queries |
| React Router | 7.13.1 | Client-side Routing |
| Biome | 2.4.4 | Linting and Formatting |
| Jest | 30.2.0 | Unit Testing |

**Sources**: [quickwit/quickwit-ui/package.json:7-46]()

### Data Models and Types

The application defines its core data structures in `quickwit-ui/src/utils/models.ts`. These types mirror the backend's internal structures for indexes, splits, and search requests.

```mermaid
classDiagram
    class IndexMetadata {
        +IndexConfig index_config
        +object checkpoint
        +number create_timestamp
    }
    class IndexConfig {
        +string index_id
        +string index_uri
        +DocMapping doc_mapping
    }
    class DocMapping {
        +FieldMapping[] field_mappings
        +string timestamp_field
        +boolean dynamic_mapping
    }
    class SearchRequest {
        +string indexId
        +string query
        +number startTimestamp
        +number endTimestamp
        +Aggregation aggregationConfig
    }
    IndexMetadata *-- IndexConfig
    IndexConfig *-- DocMapping
```

**Sources**: [quickwit/quickwit-ui/src/utils/models.ts:76-100](), [quickwit/quickwit-ui/src/utils/models.ts:225-240]()

## Core UI Components

### API Client (`Client`)
The `Client` class in `src/services/client.ts` acts as the primary interface between the React UI and the Quickwit REST API. It handles URL construction, request serialization (including complex aggregations), and fetching.

*   `search(request, timestamp_field)`: Executes search queries [quickwit/quickwit-ui/src/services/client.ts:41-52]().
*   `buildAggregation(request, timestamp_field)`: Recursively builds the JSON aggregation body for the backend [quickwit/quickwit-ui/src/services/client.ts:170-226]().
*   `listIndexes()`: Fetches all index metadata [quickwit/quickwit-ui/src/services/client.ts:105-107]().

### Views and Layouts
*   **SearchView**: The main interface for querying. It manages the `searchRequest` state and coordinates between the `QueryEditor`, `IndexSideBar`, and `SearchResult` [quickwit/quickwit-ui/src/views/SearchView.tsx:63-108]().
*   **IndexSideBar**: Displays available fields and their types (e.g., Text, I64, DateTime) for the selected index [quickwit/quickwit-ui/src/components/IndexSideBar.tsx:149-212]().
*   **IndexSummary**: Provides statistics on a specific index, including document counts, split states (Published, Staged, MarkedForDeletion), and storage size [quickwit/quickwit-ui/src/components/IndexSummary.tsx:51-130]().

**Sources**: [quickwit/quickwit-ui/src/services/client.ts:26-227](), [quickwit/quickwit-ui/src/views/SearchView.tsx:15-162]()

## Development Workflow

### Local Development
To start the UI development server with hot-reloading:
1. Ensure a Quickwit backend is running (typically on port 7280).
2. Navigate to `quickwit-ui/`.
3. Run `yarn install` followed by `yarn start` [quickwit/quickwit-ui/package.json:54]().

### Build and Embedding
The UI is embedded into the Quickwit binary during the build process. This is managed via a multi-stage Docker build or the top-level Makefile.

1.  **UI Build Stage**: The UI is compiled using Vite into the `build/` directory [quickwit/quickwit-ui/package.json:55]().
2.  **Binary Build Stage**: The Rust compiler (Cargo) includes the contents of `quickwit-ui/build/` into the final binary [Dockerfile:34]().

```mermaid
sequenceDiagram
    participant Developer
    participant Vite
    participant Cargo
    participant Binary
    
    Developer->>Vite: yarn build
    Vite->>Vite: Compile TSX to JS/CSS
    Vite-->>Developer: quickwit-ui/build/
    Developer->>Cargo: cargo build
    Note over Cargo: Includes build/ directory as static assets
    Cargo-->>Binary: quickwit (executable)
```

**Sources**: [Dockerfile:1-9](), [Dockerfile:34-49](), [quickwit/quickwit-ui/Makefile:3-10]()

## Testing

The UI employs a two-tier testing strategy:
1.  **Unit/Component Tests**: Using Jest and React Testing Library to test individual component logic [quickwit/quickwit-ui/package.json:56]().
2.  **End-to-End (E2E) Tests**: Using Playwright to test full user flows (e.g., selecting an index, running a query, and verifying results) [quickwit/quickwit-ui/package.json:61]().

**Sources**: [quickwit/quickwit-ui/package.json:53-65]()

---

# Page: Internals and Architecture Decisions

# Internals and Architecture Decisions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/internals/adr/002-sort-schema-parquet-splits.md](docs/internals/adr/002-sort-schema-parquet-splits.md)
- [docs/internals/adr/gaps/002-fixed-sort-schema.md](docs/internals/adr/gaps/002-fixed-sort-schema.md)
- [docs/internals/adr/gaps/004-incomplete-split-metadata.md](docs/internals/adr/gaps/004-incomplete-split-metadata.md)
- [docs/internals/locality-compaction/phase-1-sorted-splits.md](docs/internals/locality-compaction/phase-1-sorted-splits.md)
- [docs/internals/specs/tla/SortSchema.tla](docs/internals/specs/tla/SortSchema.tla)
- [quickwit/quickwit-dst/src/invariants/mod.rs](quickwit/quickwit-dst/src/invariants/mod.rs)
- [quickwit/quickwit-dst/src/invariants/registry.rs](quickwit/quickwit-dst/src/invariants/registry.rs)
- [quickwit/quickwit-dst/src/invariants/sort.rs](quickwit/quickwit-dst/src/invariants/sort.rs)
- [quickwit/quickwit-dst/src/lib.rs](quickwit/quickwit-dst/src/lib.rs)
- [quickwit/quickwit-dst/src/models/mod.rs](quickwit/quickwit-dst/src/models/mod.rs)
- [quickwit/quickwit-dst/src/models/sort_schema.rs](quickwit/quickwit-dst/src/models/sort_schema.rs)
- [quickwit/quickwit-parquet-engine/src/row_keys/tests.rs](quickwit/quickwit-parquet-engine/src/row_keys/tests.rs)
- [quickwit/quickwit-parquet-engine/src/zonemap/automaton.rs](quickwit/quickwit-parquet-engine/src/zonemap/automaton.rs)
- [quickwit/quickwit-parquet-engine/src/zonemap/benchmark_data/integrations](quickwit/quickwit-parquet-engine/src/zonemap/benchmark_data/integrations)

</details>



This section provides an overview of Quickwit's internal design, focusing on architecture decision records (ADRs), formal verification methods, and the deep-dive internals of the Parquet-based metrics pipeline and compaction system.

Quickwit's architecture is increasingly moving towards a dual-engine model: [Tantivy](https://github.com/quickwit-oss/tantivy) for full-text search and logs, and a specialized **Parquet-based engine** for high-performance metrics and analytics.

## Architecture Decision Records (ADRs)

Quickwit uses ADRs to document significant design choices and their rationales. Key decisions regarding the modern analytics stack include:

*   **ADR-001: Parquet Data Model**: Defines a "point-per-row" model where each row represents a single data point. This avoids complex intra-row merges and last-write-wins (LWW) semantics [docs/internals/locality-compaction/phase-1-sorted-splits.md:47-57]().
*   **ADR-002: Configurable Sort Schema**: Formalizes the transition from hardcoded sort orders to a per-index configurable schema. This allows optimizing data layout (and thus compression and pruning) based on specific workload query patterns [docs/internals/adr/002-sort-schema-parquet-splits.md:27-33]().
*   **ADR-003: Time-Windowed Sorted Compaction**: Introduces epoch-aligned time windows to scope compaction, ensuring data is never merged across window boundaries while maintaining global sort order [docs/internals/locality-compaction/phase-1-sorted-splits.md:7-12]().

## Parquet Metrics Pipeline
The metrics pipeline leverages Apache Parquet and DataFusion to provide a high-throughput, cost-effective analytics engine.

*   **Data Layout**: Rows are sorted by a configurable schema (e.g., `metric_name|service|host|timestamp`) before being written to Parquet splits [docs/internals/adr/002-sort-schema-parquet-splits.md:68-77]().
*   **Query Pruning**: The engine uses **Zonemaps** (min/max statistics) and prefix-preserving superset regexes generated via a Deterministic Finite Automaton (DFA) to skip irrelevant data at the split and page levels [quickwit/quickwit-parquet-engine/src/zonemap/automaton.rs:15-25]().
*   **Distributed SQL**: Integration with `quickwit-datafusion` allows for distributed execution of SQL queries over Parquet splits stored in object storage.

For details, see [Parquet Metrics Pipeline](#6.1).

## Formal Verification and Simulation
Quickwit employs a "verification pyramid" to ensure system correctness, especially for complex distributed behaviors like compaction and merge pipelines.

### Verification Layers
| Layer | Tooling | Purpose |
| :--- | :--- | :--- |
| **Formal Spec** | TLA+ | Verify high-level safety and liveness invariants (e.g., `SortSchema.tla`) [docs/internals/specs/tla/SortSchema.tla:1-18](). |
| **Model Checking** | Stateright | Exhaustive state-space exploration of Rust-based models mirroring TLA+ specs [quickwit/quickwit-dst/src/lib.rs:23-29](). |
| **DST** | `quickwit-dst` | Deterministic Simulation Testing to catch race conditions and edge cases in the actual codebase [quickwit/quickwit-dst/src/lib.rs:15-21](). |
| **Production** | `debug_assert!` | Shared invariants checked at runtime [quickwit/quickwit-dst/src/invariants/mod.rs:15-21](). |

For details, see [Formal Verification and Simulation Testing](#6.2).

## Split Compaction Architecture
Compaction is the process of merging multiple small "immature" splits into larger, more efficient "mature" splits.

*   **Merge Scopes**: Compaction is scoped by `node_id`, `index_uid`, `source_id`, and `partition_id`. For Parquet splits, this also includes the `window_start` and `sort_schema` [docs/internals/adr/002-sort-schema-parquet-splits.md:33-33]().
*   **Policies**: Quickwit uses `StableLogMergePolicy` for Tantivy-based logs and a specialized time-windowed sorted merge for Parquet metrics [quickwit/quickwit-dst/src/invariants/registry.rs:44-56]().
*   **Deterministic TSID**: To facilitate efficient merging and grouping, a `timeseries_id` is computed (typically a SipHash-2-4 of tags) and persisted through the compaction lifecycle [quickwit/quickwit-dst/src/invariants/registry.rs:71-76]().

For details, see [Split Compaction Architecture](#6.3).

## System Entity Mapping

The following diagram bridges high-level architectural concepts to specific code entities within the repository.

### Mapping Architecture to Code
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Sort Schema"]
        B["Zonemap Pruning"]
        C["Invariant Registry"]
        D["Compaction Window"]
    end

    subgraph "Code Entity Space"
        A1["Parser in sort_fields/parser.rs"]
        B1["Automaton in zonemap/automaton.rs"]
        C1["InvariantId in quickwit-dst/src/invariants/registry.rs"]
        D1["window_duration_secs in MetricsSplitMetadata"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
```
Sources: [quickwit/quickwit-dst/src/invariants/registry.rs:31-32](), [quickwit/quickwit-parquet-engine/src/zonemap/automaton.rs:67-67](), [docs/internals/adr/gaps/004-incomplete-split-metadata.md:14-23]()

### Verification Data Flow
```mermaid
graph LR
    subgraph "Specification"
        TLA["SortSchema.tla"]
    end

    subgraph "Simulation & Testing"
        SR["Stateright Model: models/sort_schema.rs"]
        DST["quickwit-dst"]
    end

    subgraph "Production Logic"
        PW["ParquetWriter::sort_batch()"]
        IA["debug_assert!(IsSorted)"]
    end

    TLA -- "Defines Invariants" --> SR
    SR -- "Shares Logic" --> DST
    DST -- "Verifies" --> PW
    PW -- "Triggers" --> IA
```
Sources: [quickwit/quickwit-dst/src/lib.rs:31-38](), [docs/internals/specs/tla/SortSchema.tla:25-41](), [quickwit/quickwit-dst/src/models/sort_schema.rs:15-25]()

---

# Page: Parquet Metrics Pipeline

# Parquet Metrics Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/internals/adr/002-sort-schema-parquet-splits.md](docs/internals/adr/002-sort-schema-parquet-splits.md)
- [docs/internals/locality-compaction/phase-1-sorted-splits.md](docs/internals/locality-compaction/phase-1-sorted-splits.md)
- [docs/internals/specs/tla/SortSchema.tla](docs/internals/specs/tla/SortSchema.tla)
- [quickwit/quickwit-dst/src/invariants/mod.rs](quickwit/quickwit-dst/src/invariants/mod.rs)
- [quickwit/quickwit-dst/src/invariants/registry.rs](quickwit/quickwit-dst/src/invariants/registry.rs)
- [quickwit/quickwit-dst/src/invariants/sort.rs](quickwit/quickwit-dst/src/invariants/sort.rs)
- [quickwit/quickwit-dst/src/lib.rs](quickwit/quickwit-dst/src/lib.rs)
- [quickwit/quickwit-dst/src/models/mod.rs](quickwit/quickwit-dst/src/models/mod.rs)
- [quickwit/quickwit-dst/src/models/sort_schema.rs](quickwit/quickwit-dst/src/models/sort_schema.rs)
- [quickwit/quickwit-metastore/migrations/postgresql/27_add-compaction-metadata.down.sql](quickwit/quickwit-metastore/migrations/postgresql/27_add-compaction-metadata.down.sql)
- [quickwit/quickwit-metastore/migrations/postgresql/27_add-compaction-metadata.up.sql](quickwit/quickwit-metastore/migrations/postgresql/27_add-compaction-metadata.up.sql)
- [quickwit/quickwit-metastore/src/tests/metrics.rs](quickwit/quickwit-metastore/src/tests/metrics.rs)
- [quickwit/quickwit-opentelemetry/src/otlp/arrow_metrics.rs](quickwit/quickwit-opentelemetry/src/otlp/arrow_metrics.rs)
- [quickwit/quickwit-parquet-engine/Cargo.toml](quickwit/quickwit-parquet-engine/Cargo.toml)
- [quickwit/quickwit-parquet-engine/src/bin/inspect_parquet.rs](quickwit/quickwit-parquet-engine/src/bin/inspect_parquet.rs)
- [quickwit/quickwit-parquet-engine/src/index/accumulator.rs](quickwit/quickwit-parquet-engine/src/index/accumulator.rs)
- [quickwit/quickwit-parquet-engine/src/index/config.rs](quickwit/quickwit-parquet-engine/src/index/config.rs)
- [quickwit/quickwit-parquet-engine/src/ingest/arrow_sketches.rs](quickwit/quickwit-parquet-engine/src/ingest/arrow_sketches.rs)
- [quickwit/quickwit-parquet-engine/src/ingest/processor.rs](quickwit/quickwit-parquet-engine/src/ingest/processor.rs)
- [quickwit/quickwit-parquet-engine/src/lib.rs](quickwit/quickwit-parquet-engine/src/lib.rs)
- [quickwit/quickwit-parquet-engine/src/merge/merge_order.rs](quickwit/quickwit-parquet-engine/src/merge/merge_order.rs)
- [quickwit/quickwit-parquet-engine/src/merge/metadata_aggregation.rs](quickwit/quickwit-parquet-engine/src/merge/metadata_aggregation.rs)
- [quickwit/quickwit-parquet-engine/src/merge/mod.rs](quickwit/quickwit-parquet-engine/src/merge/mod.rs)
- [quickwit/quickwit-parquet-engine/src/merge/policy/const_write_amplification.rs](quickwit/quickwit-parquet-engine/src/merge/policy/const_write_amplification.rs)
- [quickwit/quickwit-parquet-engine/src/merge/policy/mod.rs](quickwit/quickwit-parquet-engine/src/merge/policy/mod.rs)
- [quickwit/quickwit-parquet-engine/src/merge/policy/scope.rs](quickwit/quickwit-parquet-engine/src/merge/policy/scope.rs)
- [quickwit/quickwit-parquet-engine/src/merge/schema.rs](quickwit/quickwit-parquet-engine/src/merge/schema.rs)
- [quickwit/quickwit-parquet-engine/src/merge/tests.rs](quickwit/quickwit-parquet-engine/src/merge/tests.rs)
- [quickwit/quickwit-parquet-engine/src/merge/writer.rs](quickwit/quickwit-parquet-engine/src/merge/writer.rs)
- [quickwit/quickwit-parquet-engine/src/row_keys/mod.rs](quickwit/quickwit-parquet-engine/src/row_keys/mod.rs)
- [quickwit/quickwit-parquet-engine/src/schema/fields.rs](quickwit/quickwit-parquet-engine/src/schema/fields.rs)
- [quickwit/quickwit-parquet-engine/src/schema/mod.rs](quickwit/quickwit-parquet-engine/src/schema/mod.rs)
- [quickwit/quickwit-parquet-engine/src/sort_fields/column_type.rs](quickwit/quickwit-parquet-engine/src/sort_fields/column_type.rs)
- [quickwit/quickwit-parquet-engine/src/sort_fields/mod.rs](quickwit/quickwit-parquet-engine/src/sort_fields/mod.rs)
- [quickwit/quickwit-parquet-engine/src/sort_fields/tests.rs](quickwit/quickwit-parquet-engine/src/sort_fields/tests.rs)
- [quickwit/quickwit-parquet-engine/src/sort_fields/validation.rs](quickwit/quickwit-parquet-engine/src/sort_fields/validation.rs)
- [quickwit/quickwit-parquet-engine/src/sort_fields/window.rs](quickwit/quickwit-parquet-engine/src/sort_fields/window.rs)
- [quickwit/quickwit-parquet-engine/src/sorted_series/mod.rs](quickwit/quickwit-parquet-engine/src/sorted_series/mod.rs)
- [quickwit/quickwit-parquet-engine/src/sorted_series/tests.rs](quickwit/quickwit-parquet-engine/src/sorted_series/tests.rs)
- [quickwit/quickwit-parquet-engine/src/split/metadata.rs](quickwit/quickwit-parquet-engine/src/split/metadata.rs)
- [quickwit/quickwit-parquet-engine/src/storage/config.rs](quickwit/quickwit-parquet-engine/src/storage/config.rs)
- [quickwit/quickwit-parquet-engine/src/storage/mod.rs](quickwit/quickwit-parquet-engine/src/storage/mod.rs)
- [quickwit/quickwit-parquet-engine/src/storage/split_writer.rs](quickwit/quickwit-parquet-engine/src/storage/split_writer.rs)
- [quickwit/quickwit-parquet-engine/src/storage/writer.rs](quickwit/quickwit-parquet-engine/src/storage/writer.rs)
- [quickwit/quickwit-parquet-engine/src/test_helpers.rs](quickwit/quickwit-parquet-engine/src/test_helpers.rs)
- [quickwit/quickwit-parquet-engine/src/timeseries_id.rs](quickwit/quickwit-parquet-engine/src/timeseries_id.rs)

</details>



The Parquet Metrics Pipeline is a high-throughput storage and query engine designed specifically for metrics and analytics workloads. It replaces the traditional Tantivy-based indexing for metrics while maintaining full compatibility with the rest of the Quickwit ecosystem. This pipeline leverages **Apache Parquet** for storage and **Apache DataFusion** for distributed query execution.

### 1. Data Model and Ingestion
Quickwit adopts a **point-per-row data model** (ADR-001) for metrics. Unlike traditional document search, metrics are stored as flat rows in Arrow `RecordBatch` format during ingestion.

#### Schema Discovery and Batching
During ingestion, the `ArrowMetricsBatchBuilder` performs dynamic schema discovery by scanning data points for the union of all tag keys [quickwit/quickwit-opentelemetry/src/otlp/arrow_metrics.rs:68-83](). It uses dictionary encoding for high-cardinality string columns like `metric_name` and tags to optimize memory usage [quickwit/quickwit-opentelemetry/src/otlp/arrow_metrics.rs:113-130]().

Every metric point is assigned a `timeseries_id`, computed by hashing the metric name, type, and tags [quickwit/quickwit-opentelemetry/src/otlp/arrow_metrics.rs:144-146](). This ID is critical for the sorted series model used during compaction and querying.

#### Ingestion Data Flow
The following diagram illustrates the flow from OTLP data points to the creation of a Parquet split.

**Metric Ingestion Flow**
```mermaid
graph TD
    A["MetricDataPoint (OTLP)"] --> B["ArrowMetricsBatchBuilder"]
    B -->|"Pass 1: Discovery"| C["Union of Tag Keys"]
    B -->|"Pass 2: Append"| D["RecordBatch (Arrow)"]
    D --> E["ParquetSplitWriter"]
    E --> F["ParquetWriter"]
    F -->|"Lexsort"| G["Sorted RecordBatch"]
    G --> H["Parquet File (.parquet)"]
    H --> I["ParquetSplitMetadata"]
```
Sources: [quickwit/quickwit-opentelemetry/src/otlp/arrow_metrics.rs:46-68](), [quickwit/quickwit-parquet-engine/src/storage/split_writer.rs:35-42]()

### 2. Sort Schema Design (ADR-002)
To maximize compression and query efficiency, rows within each Parquet split are sorted according to a **Sort Schema** [docs/internals/adr/002-sort-schema-parquet-splits.md:1-11]().

*   **Format**: A pipe-delimited string, e.g., `metric_name|host|timestamp/V2` [docs/internals/adr/002-sort-schema-parquet-splits.md:37-39]().
*   **Lexsort**: The `ParquetWriter` uses Arrow's `lexsort_to_indices` to compute the sort order, respecting the directions (ascending/descending) defined in the schema [quickwit/quickwit-parquet-engine/src/storage/writer.rs:23-26]().
*   **Null Handling**: Nulls always sort last to simplify range comparisons between splits [docs/internals/adr/002-sort-schema-parquet-splits.md:55-57]().

### 3. Split Writing and Metadata
The `ParquetSplitWriter` orchestrates the creation of a split, extracting both physical and logical metadata [quickwit/quickwit-parquet-engine/src/storage/split_writer.rs:35-42]().

#### Key Metadata Components
Quickwit embeds custom metadata into the Parquet file's `key_value_metadata` using the `qh.` prefix to avoid collisions [quickwit/quickwit-parquet-engine/src/storage/writer.rs:51-59]():

| Metadata Key | Purpose |
| :--- | :--- |
| `qh.sort_fields` | The schema string used to sort the file. |
| `qh.window_start` | The start of the time window for this split. |
| `qh.row_keys` | Protobuf-encoded min/max boundaries of the sort keys. |
| `qh.zonemap_regexes` | Regex patterns for column-level pruning. |
| `qh.rg_partition_prefix_len` | Number of sort columns aligned with row group boundaries. |

Sources: [quickwit/quickwit-parquet-engine/src/storage/writer.rs:51-71](), [quickwit/quickwit-parquet-engine/src/split/metadata.rs:142-210]()

### 4. Time-Windowed Sorted Compaction (ADR-003)
Metrics splits undergo **Time-Windowed Sorted Compaction**. Unlike logs, metrics compaction is restricted by a "compaction scope" to ensure that merged splits remain highly queryable.

#### Compaction Scope
Splits can only be merged if they share the same [quickwit/quickwit-parquet-engine/src/merge/policy/scope.rs]():
1.  `partition_id` (routing key)
2.  `sort_fields` (schema)
3.  `window` (time bucket)

#### K-Way Merge Engine
The merge engine (`merge_sorted_parquet_files`) takes $N$ sorted Parquet files and produces $M$ sorted output files [quickwit/quickwit-parquet-engine/src/merge/mod.rs:126-145](). It preserves sort order using a k-way merge on `(sorted_series, timestamp_secs)` [quickwit/quickwit-parquet-engine/src/merge/mod.rs:15-21]().

**Merge Implementation Details**
```mermaid
graph TD
    subgraph "Merge Process"
        I1["Input Parquet 1"] --> V["extract_and_validate_input_metadata"]
        I2["Input Parquet 2"] --> V
        V --> MO["MergeOrder Computation"]
        MO --> AP["apply_merge_permutation"]
        AP --> OB["optimize_output_batch"]
        OB --> PW["write_parquet_file"]
    end
    PW --> O["MergeOutputFile"]
```
Sources: [quickwit/quickwit-parquet-engine/src/merge/mod.rs:161-180](), [quickwit/quickwit-parquet-engine/src/merge/writer.rs:57-65]()

### 5. Query Pruning and DataFusion
Quickwit utilizes **Zonemap Pruning** and Parquet's native statistics to skip irrelevant data during queries.

*   **RowKeys**: The `row_keys_proto` stores the first and last values of the sort key in the split, allowing the searcher to skip entire splits [quickwit/quickwit-parquet-engine/src/storage/writer.rs:129-134]().
*   **Zonemaps**: Regex-based zonemaps are extracted for columns to allow pruning even when exact min/max values aren't sufficient [quickwit/quickwit-parquet-engine/src/storage/writer.rs:59-60]().
*   **DataFusion Integration**: The `quickwit-datafusion` framework provides a distributed SQL layer. It leverages the `sorting_columns` metadata in Parquet footers to perform page-level pruning [docs/internals/adr/002-sort-schema-parquet-splits.md:21-23]().

### 6. Implementation Summary Table

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Batch Builder** | `ArrowMetricsBatchBuilder` | Converts OTLP to Arrow, computes `timeseries_id`. |
| **Split Writer** | `ParquetSplitWriter` | Generates ULID-based split IDs and file paths. |
| **Core Writer** | `ParquetWriter` | Executes `lexsort`, extracts RowKeys and Zonemaps. |
| **Merge Engine** | `merge_sorted_parquet_files` | Orchestrates k-way merge of multiple splits. |
| **Metadata** | `ParquetSplitMetadata` | Unified struct for metrics/sketches split info. |

Sources: [quickwit/quickwit-parquet-engine/src/storage/split_writer.rs:35-42](), [quickwit/quickwit-parquet-engine/src/storage/writer.rs:172-185](), [quickwit/quickwit-parquet-engine/src/merge/mod.rs:141-147](), [quickwit/quickwit-parquet-engine/src/split/metadata.rs:142-146]()

---

# Page: Formal Verification and Simulation Testing

# Formal Verification and Simulation Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.claude/skills/sesh-mode/SKILL.md](.claude/skills/sesh-mode/SKILL.md)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.gitignore](.gitignore)
- [docs/internals/adr/002-sort-schema-parquet-splits.md](docs/internals/adr/002-sort-schema-parquet-splits.md)
- [docs/internals/adr/gaps/002-fixed-sort-schema.md](docs/internals/adr/gaps/002-fixed-sort-schema.md)
- [docs/internals/adr/gaps/004-incomplete-split-metadata.md](docs/internals/adr/gaps/004-incomplete-split-metadata.md)
- [docs/internals/locality-compaction/phase-1-sorted-splits.md](docs/internals/locality-compaction/phase-1-sorted-splits.md)
- [docs/internals/specs/tla/CLAUDE.md](docs/internals/specs/tla/CLAUDE.md)
- [docs/internals/specs/tla/MergePipelineShutdown.cfg](docs/internals/specs/tla/MergePipelineShutdown.cfg)
- [docs/internals/specs/tla/MergePipelineShutdown.tla](docs/internals/specs/tla/MergePipelineShutdown.tla)
- [docs/internals/specs/tla/MergePipelineShutdown_chains.cfg](docs/internals/specs/tla/MergePipelineShutdown_chains.cfg)
- [docs/internals/specs/tla/SortSchema.tla](docs/internals/specs/tla/SortSchema.tla)
- [quickwit/quickwit-dst/src/events/merge_pipeline.rs](quickwit/quickwit-dst/src/events/merge_pipeline.rs)
- [quickwit/quickwit-dst/src/events/mod.rs](quickwit/quickwit-dst/src/events/mod.rs)
- [quickwit/quickwit-dst/src/invariants/merge_pipeline.rs](quickwit/quickwit-dst/src/invariants/merge_pipeline.rs)
- [quickwit/quickwit-dst/src/invariants/mod.rs](quickwit/quickwit-dst/src/invariants/mod.rs)
- [quickwit/quickwit-dst/src/invariants/registry.rs](quickwit/quickwit-dst/src/invariants/registry.rs)
- [quickwit/quickwit-dst/src/invariants/sort.rs](quickwit/quickwit-dst/src/invariants/sort.rs)
- [quickwit/quickwit-dst/src/lib.rs](quickwit/quickwit-dst/src/lib.rs)
- [quickwit/quickwit-dst/src/models/mod.rs](quickwit/quickwit-dst/src/models/mod.rs)
- [quickwit/quickwit-dst/src/models/sort_schema.rs](quickwit/quickwit-dst/src/models/sort_schema.rs)
- [quickwit/quickwit-parquet-engine/src/row_keys/tests.rs](quickwit/quickwit-parquet-engine/src/row_keys/tests.rs)
- [quickwit/quickwit-parquet-engine/src/zonemap/automaton.rs](quickwit/quickwit-parquet-engine/src/zonemap/automaton.rs)
- [quickwit/quickwit-parquet-engine/src/zonemap/benchmark_data/integrations](quickwit/quickwit-parquet-engine/src/zonemap/benchmark_data/integrations)

</details>



Quickwit employs a "simulation-first" development workflow to ensure the correctness of its distributed systems, particularly the durable ingestion and compaction pipelines. This approach bridges the gap between high-level design and production code through a multi-layered verification pyramid, ranging from formal TLA+ specifications to Deterministic Simulation Testing (DST).

## The Verification Pyramid

The verification strategy is structured to catch bugs at the lowest possible cost, starting with abstract models and moving toward implementation-level simulation.

1.  **Formal Specifications (TLA+)**: Abstract models of core protocols (compaction, merge scoping, data durability) located in `docs/internals/specs/tla/`.
2.  **Exhaustive Model Checking (Stateright)**: Rust-based models that mirror TLA+ logic but run as unit tests, located in `quickwit-dst/src/models/`.
3.  **Deterministic Simulation Testing (DST)**: Execution of actual production code within a simulated environment that controls time, networking, and concurrency via `quickwit-dst`.
4.  **Production Monitoring**: Real-time verification of invariants in live clusters using `debug_assert!` and telemetry.

### Natural Language to Code Mapping

The following diagram illustrates how high-level architectural concepts are mapped to specific code entities and verification artifacts.

**Verification Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Sort Schema (ADR-002)"]
        B["Time-Windowed Compaction (ADR-003)"]
        C["Merge Correctness"]
    end

    subgraph "Formal Space (TLA+)"
        A_TLA["SortSchema.tla"]
        B_TLA["TimeWindowedCompaction.tla"]
    end

    subgraph "Code Space (Rust)"
        A_RS["quickwit-dst/src/models/sort_schema.rs"]
        B_RS["quickwit-dst/src/models/time_windowed_compaction.rs"]
        I_REG["quickwit-dst/src/invariants/registry.rs"]
        P_WR["quickwit-parquet-engine/src/storage/writer.rs"]
    end

    A --> A_TLA
    A_TLA -.->|"mirrors"| A_RS
    A_RS -->|"verifies"| I_REG
    I_REG -->|"debug_assert!"| P_WR
    
    B --> B_TLA
    B_TLA -.->|"mirrors"| B_RS
    B_RS -->|"verifies"| I_REG
```
Sources: [docs/internals/specs/tla/SortSchema.tla:25-41](), [quickwit/quickwit-dst/src/invariants/registry.rs:15-30](), [quickwit/quickwit-dst/src/lib.rs:17-38]()

---

## Formal Specifications (TLA+)

Formal specifications are located in `docs/internals/specs/tla/`. These files define the safety and liveness properties of the system using TLA+ (Temporal Logic of Actions).

### Key Specifications
*   **SortSchema.tla**: Verifies ADR-002. It models a metastore with a mutable sort schema and an indexing pipeline that must maintain row order despite schema changes [docs/internals/specs/tla/SortSchema.tla:1-18]().
*   **MergePipelineShutdown.tla**: Models the lifecycle of merges during node shutdowns and restarts, ensuring no data loss (MP-4) or duplication [quickwit/quickwit-dst/src/invariants/registry.rs:78-106]().

### Core Invariants (Example: Sort Schema)
The system defines specific invariant IDs that are tracked across all layers:
| ID | Description | TLA+ Property |
| :--- | :--- | :--- |
| **SS-1** | Rows within a split are sorted by the split's recorded schema | `RowsSorted` |
| **SS-2** | Nulls always sort after non-null values (nulls last) | `CompareValues` |
| **SS-3** | Missing sort columns are treated as NULL | `GetValue` |
| **SS-4** | A split's sort schema is immutable after write | `split_schema_history` |

Sources: [docs/internals/specs/tla/SortSchema.tla:12-18](), [quickwit/quickwit-dst/src/invariants/registry.rs:32-42]()

---

## Stateright Model Checking

Quickwit uses the `stateright` library to implement exhaustive model checking in Rust. These models are located in `quickwit-dst/src/models/` and serve as a bridge between TLA+ and production code [quickwit/quickwit-dst/src/lib.rs:23-29]().

### Implementation: `models::sort_schema`
The `SortSchemaState` struct mirrors the TLA+ variables [quickwit/quickwit-dst/src/models/sort_schema.rs:99-107](). It defines actions like `IngestBatch`, `ChangeSchema`, and `CompactSplits` [quickwit/quickwit-dst/src/models/sort_schema.rs:111-125]().

**Data Flow in Model Checking**

```mermaid
graph LR
    subgraph "Stateright Model (sort_schema.rs)"
        STATE["SortSchemaState"]
        ACT["SortSchemaAction"]
        INV["is_sorted()"]
    end

    subgraph "Shared Invariants (invariants/sort.rs)"
        NULL_ORD["compare_with_null_ordering"]
    end

    subgraph "Production Code (parquet-engine)"
        WRITER["ParquetWriter::sort_batch"]
    end

    ACT --> STATE
    STATE --> INV
    INV --> NULL_ORD
    WRITER --> NULL_ORD
```
Sources: [quickwit/quickwit-dst/src/models/sort_schema.rs:152-163](), [quickwit/quickwit-dst/src/invariants/sort.rs:30-47](), [docs/internals/adr/gaps/002-fixed-sort-schema.md:103-104]()

---

## Deterministic Simulation Testing (DST)

DST is provided via the `quickwit-dst` crate. It allows the execution of the full Quickwit stack in a single-threaded, deterministic environment.

### Shared Invariants Registry
The `InvariantId` enum in `quickwit-dst/src/invariants/registry.rs` is the single source of truth for all verified properties [quickwit/quickwit-dst/src/invariants/registry.rs:15-32]().

Key groups include:
*   **SS (Sort Schema)**: Verified in `ParquetWriter::sort_batch` [docs/internals/adr/gaps/002-fixed-sort-schema.md:102-104]().
*   **TW/CS/MC (Compaction)**: Verified during time-windowed merges [quickwit/quickwit-dst/src/invariants/registry.rs:44-65]().
*   **MP (Merge Pipeline)**: Verified in the indexing scheduler and control plane [quickwit/quickwit-dst/src/invariants/registry.rs:78-106]().

### Null Ordering (SS-2)
A critical invariant is **SS-2**: "Null values always sort after non-null values." This is implemented in `quickwit-dst/src/invariants/sort.rs` and used by both the simulation models and the production Parquet writer to ensure consistency during merges [quickwit/quickwit-dst/src/invariants/sort.rs:30-47]().

```rust
// quickwit-dst/src/invariants/sort.rs:30-34
pub fn compare_with_null_ordering<T: Ord>(
    a: Option<&T>,
    b: Option<&T>,
    ascending: bool,
) -> Ordering {
    match (a, b) {
        (None, None) => Ordering::Equal,
        (None, Some(_)) => Ordering::Greater, // null always after non-null
        (Some(_), None) => Ordering::Less,    // non-null always before null
        ...
```

---

## Verification in the Metrics Pipeline

The Parquet-based metrics pipeline (ADR-001, ADR-002) is the primary user of this verification framework.

### Sort Schema Enforcement
The `ParquetWriter` extracts row keys based on the `sort_schema` stored in the metastore [docs/internals/adr/002-sort-schema-parquet-splits.md:29-33](). Before writing a split, it performs a `lexsort_to_indices` and verifies the result against the `SS-1` invariant [docs/internals/specs/tla/SortSchema.tla:39-40]().

### Metadata Integrity (SS-5)
To satisfy **SS-5**, the sort schema is replicated in three locations:
1.  **Metastore**: `MetricsSplitMetadata` in PostgreSQL [docs/internals/adr/002-sort-schema-parquet-splits.md:82]().
2.  **Parquet KV**: `key_value_metadata` inside the file [docs/internals/adr/002-sort-schema-parquet-splits.md:84-92]().
3.  **Parquet Native**: The `sorting_columns` field in the Parquet footer [docs/internals/adr/002-sort-schema-parquet-splits.md:93-95]().

The DST environment validates that these three copies remain identical for every split produced [quickwit/quickwit-dst/src/invariants/registry.rs:41-42]().

Sources: [docs/internals/adr/002-sort-schema-parquet-splits.md:68-77](), [docs/internals/adr/gaps/004-incomplete-split-metadata.md:115-121](), [quickwit/quickwit-parquet-engine/src/row_keys/tests.rs:148-160]()

---

# Page: Split Compaction Architecture

# Split Compaction Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quickwit/quickwit-index-management/Cargo.toml](quickwit/quickwit-index-management/Cargo.toml)
- [quickwit/quickwit-index-management/src/garbage_collection.rs](quickwit/quickwit-index-management/src/garbage_collection.rs)
- [quickwit/quickwit-index-management/src/index.rs](quickwit/quickwit-index-management/src/index.rs)
- [quickwit/quickwit-index-management/src/lib.rs](quickwit/quickwit-index-management/src/lib.rs)
- [quickwit/quickwit-indexing/src/actors/merge_planner.rs](quickwit/quickwit-indexing/src/actors/merge_planner.rs)
- [quickwit/quickwit-indexing/src/merge_policy/const_write_amplification.rs](quickwit/quickwit-indexing/src/merge_policy/const_write_amplification.rs)
- [quickwit/quickwit-indexing/src/merge_policy/mod.rs](quickwit/quickwit-indexing/src/merge_policy/mod.rs)
- [quickwit/quickwit-indexing/src/merge_policy/nop_merge_policy.rs](quickwit/quickwit-indexing/src/merge_policy/nop_merge_policy.rs)
- [quickwit/quickwit-indexing/src/merge_policy/stable_log_merge_policy.rs](quickwit/quickwit-indexing/src/merge_policy/stable_log_merge_policy.rs)
- [quickwit/quickwit-janitor/Cargo.toml](quickwit/quickwit-janitor/Cargo.toml)
- [quickwit/quickwit-janitor/src/actors/delete_task_planner.rs](quickwit/quickwit-janitor/src/actors/delete_task_planner.rs)
- [quickwit/quickwit-janitor/src/actors/delete_task_service.rs](quickwit/quickwit-janitor/src/actors/delete_task_service.rs)
- [quickwit/quickwit-janitor/src/actors/garbage_collector.rs](quickwit/quickwit-janitor/src/actors/garbage_collector.rs)
- [quickwit/quickwit-janitor/src/actors/retention_policy_executor.rs](quickwit/quickwit-janitor/src/actors/retention_policy_executor.rs)
- [quickwit/quickwit-janitor/src/janitor_service.rs](quickwit/quickwit-janitor/src/janitor_service.rs)
- [quickwit/quickwit-janitor/src/lib.rs](quickwit/quickwit-janitor/src/lib.rs)
- [quickwit/quickwit-janitor/src/metrics.rs](quickwit/quickwit-janitor/src/metrics.rs)
- [quickwit/quickwit-janitor/src/retention_policy_execution.rs](quickwit/quickwit-janitor/src/retention_policy_execution.rs)
- [quickwit/quickwit-serve/src/delete_task_api/handler.rs](quickwit/quickwit-serve/src/delete_task_api/handler.rs)

</details>



The split compaction system in Quickwit is responsible for managing the lifecycle of data segments (splits), optimizing search performance through merging, and enforcing data retention policies. It operates across both the **Tantivy-based search engine** (for logs/traces) and the **Parquet-based metrics engine**.

## Overview and Merge Scope

Compaction is not a global process but is partitioned into specific scopes to ensure data consistency and efficient indexing. A merge operation only considers splits that share the same:
*   `node_id`: The identifier of the indexing node.
*   `index_uid`: The unique identifier for the index.
*   `source_id`: The source from which the data was ingested.
*   `partition_id`: The specific shard or partition of the source.
*   `doc_mapping_uid`: The version of the document mapping (schema) used to create the split.

The `MergePlanner` uses these attributes to group "young" (immature) splits into `MergePartition` buckets before applying merge policies.

### Merge Scope Entity Mapping
The following diagram illustrates how logical merge scopes map to internal code entities.

**Diagram: Merge Scope Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Scope["Merge Scope"]
        Policy["Merge Policy"]
        Task["Merge Task"]
    end

    subgraph "Code Entity Space"
        MergePartition["MergePartition (quickwit_indexing::actors::merge_planner.rs)"]
        SplitMetadata["SplitMetadata (quickwit_metastore::models)"]
        MergePolicy["trait MergePolicy (quickwit_indexing::merge_policy::mod.rs)"]
        MergeOperation["MergeOperation (quickwit_indexing::merge_policy::mod.rs)"]
    end

    Scope --> MergePartition
    MergePartition -->|contains| SplitMetadata
    Policy --> MergePolicy
    Task --> MergeOperation
    
    MergePartition -.->|groups by| partition_id["partition_id"]
    MergePartition -.->|groups by| doc_mapping_uid["doc_mapping_uid"]
```
Sources: [quickwit/quickwit-indexing/src/actors/merge_planner.rs:38-50](), [quickwit/quickwit-indexing/src/merge_policy/mod.rs:82-88]()

---

## Tantivy Split Compaction

For standard search indexes, Quickwit utilizes a log-structured merge approach. The `MergePlanner` actor monitors the publication of new splits and triggers the `MergePolicy` to evaluate potential merges.

### StableLogMergePolicy
The `StableLogMergePolicy` is the default policy for Tantivy splits. It is optimized for time-series data where documents arrive in roughly chronological order.

*   **Logic**: It sorts splits by reverse end-timestamp (newest first) and assigns them to levels based on document counts [quickwit/quickwit-indexing/src/merge_policy/stable_log_merge_policy.rs:39-51]().
*   **Levels**: Each level is approximately 3x larger than the previous one, creating a logarithmic scale [quickwit/quickwit-indexing/src/merge_policy/stable_log_merge_policy.rs:53-55]().
*   **Maturity**: A split is considered `Mature` if it reaches the `split_num_docs_target` or exceeds its `maturation_period` [quickwit/quickwit-indexing/src/merge_policy/stable_log_merge_policy.rs:116-123]().

### Delete-Task Integration
When a user submits a delete request via the REST API, it is recorded as a `DeleteTask` in the metastore [quickwit/quickwit-serve/src/delete_task_api/handler.rs:178-180](). The `DeleteTaskPlanner` then:
1.  Identifies "stale" splits whose `delete_opstamp` is behind the latest task [quickwit/quickwit-janitor/src/actors/delete_task_planner.rs:52-55]().
2.  Filters queries based on split tags and time ranges [quickwit/quickwit-janitor/src/actors/delete_task_planner.rs:64-66]().
3.  Triggers a `MergeOperationType::DeleteAndMerge` if hits are found, effectively rewriting the split without the deleted documents [quickwit/quickwit-indexing/src/merge_policy/mod.rs:110-118]().

---

## Parquet Split Compaction

The metrics engine uses a specialized compaction strategy for Parquet splits, integrated with DataFusion.

*   **Time-Windowed Sorted Compaction**: Metrics data is compacted within specific time windows to maintain sort order, which is critical for DataFusion's performance and zonemap pruning.
*   **Implementation**: The logic is handled by `run_parquet_garbage_collect` and specialized Parquet merge policies [quickwit/quickwit-janitor/src/actors/garbage_collector.rs:24-27]().

---

## Janitor and Garbage Collection Lifecycle

The Janitor service is a collection of actors that perform background maintenance.

### 1. Retention Policy Executor
This actor periodically checks for splits that have exceeded the configured `retention_period` [quickwit/quickwit-janitor/src/actors/retention_policy_executor.rs:60-66]().
*   It lists splits where `max_time_range_end` is older than the threshold [quickwit/quickwit-janitor/src/retention_policy_execution.rs:50-55]().
*   Expired splits are moved to the `MarkedForDeletion` state in the metastore [quickwit/quickwit-janitor/src/retention_policy_execution.rs:92-95]().

### 2. Garbage Collector (GC)
The `GarbageCollector` actor performs the physical deletion of split files from storage [quickwit/quickwit-janitor/src/actors/garbage_collector.rs:101-105]().

| Step | Action | Logic / Threshold |
| :--- | :--- | :--- |
| **1. Staged GC** | Mark `Staged` splits for deletion | If `update_timestamp` > 24 hours (default) [quickwit/quickwit-janitor/src/actors/garbage_collector.rs:77]() |
| **2. Physical GC** | Delete `MarkedForDeletion` splits | If `update_timestamp` > `deletion_grace_period` [quickwit/quickwit-index-management/src/garbage_collection.rs:181-182]() |
| **3. Cleanup** | Remove from Metastore | Only after successful storage deletion [quickwit/quickwit-index-management/src/garbage_collection.rs:215-220]() |

### Data Flow Diagram
This diagram shows the lifecycle of a split from creation through compaction to deletion.

**Diagram: Split Lifecycle and Janitor Flow**
```mermaid
sequenceDiagram
    participant I as Indexer
    participant M as Metastore
    participant S as Storage
    participant MP as MergePlanner
    participant J as Janitor (GC/Retention)

    I->>M: Publish Split (State: Published)
    M-->>MP: NewSplit Notification
    MP->>M: Create Merge Task
    M-->>I: Execute Merge Task
    I->>S: Upload Merged Split
    I->>M: Publish Merged Split & Mark Old for Deletion
    
    loop Every RUN_INTERVAL
        J->>M: List MarkedForDeletion Splits
        J->>S: Bulk Delete Files
        J->>M: Delete Split Metadata
    end
```
Sources: [quickwit/quickwit-indexing/src/actors/merge_planner.rs:162-175](), [quickwit/quickwit-janitor/src/actors/garbage_collector.rs:36](), [quickwit/quickwit-index-management/src/garbage_collection.rs:106-114]()

---

## Key Components Summary

| Component | File Path | Role |
| :--- | :--- | :--- |
| `MergePlanner` | [quickwit/quickwit-indexing/src/actors/merge_planner.rs]() | Groups splits by scope and schedules merges. |
| `StableLogMergePolicy` | [quickwit/quickwit-indexing/src/merge_policy/stable_log_merge_policy.rs]() | Decides which Tantivy splits to merge based on log-scale levels. |
| `DeleteTaskPlanner` | [quickwit/quickwit-janitor/src/actors/delete_task_planner.rs]() | Identifies splits requiring document deletion. |
| `GarbageCollector` | [quickwit/quickwit-janitor/src/actors/garbage_collector.rs]() | Orchestrates physical file deletion from storage backends. |
| `RetentionPolicyExecutor` | [quickwit/quickwit-janitor/src/actors/retention_policy_executor.rs]() | Enforces TTL by marking expired splits for deletion. |

Sources: [quickwit/quickwit-janitor/src/lib.rs](), [quickwit/quickwit-indexing/src/merge_policy/mod.rs]()

---

# Page: Glossary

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