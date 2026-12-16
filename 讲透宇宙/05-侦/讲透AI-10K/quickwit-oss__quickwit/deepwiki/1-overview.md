<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/quickwit · page 1 Overview · fetched 2026-11-19 -->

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

