<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/quickwit · page 2 Core Services · fetched 2026-11-19 -->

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

