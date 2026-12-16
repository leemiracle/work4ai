<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · page 2 System Architecture Overview · fetched 2026-11-19 -->

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/redoc/default_version.js](docs/redoc/default_version.js)
- [docs/redoc/index.html](docs/redoc/index.html)
- [docs/redoc/v1.20.x/openapi.json](docs/redoc/v1.20.x/openapi.json)
- [lib/api/Cargo.toml](lib/api/Cargo.toml)
- [lib/api/src/grpc/dynamic_channel_pool.rs](lib/api/src/grpc/dynamic_channel_pool.rs)
- [lib/api/src/grpc/transport_channel_pool.rs](lib/api/src/grpc/transport_channel_pool.rs)
- [lib/common/common/src/defaults.rs](lib/common/common/src/defaults.rs)
- [src/consensus.rs](src/consensus.rs)
- [src/main.rs](src/main.rs)
- [src/settings.rs](src/settings.rs)
- [src/tonic/mod.rs](src/tonic/mod.rs)
- [tests/consensus_tests/auth_tests/test_internal_auth.py](tests/consensus_tests/auth_tests/test_internal_auth.py)
- [tools/missed_cherry_picks.sh](tools/missed_cherry_picks.sh)

</details>



This document provides a high-level overview of Qdrant's system architecture, explaining how major components fit together and the modular workspace structure. For detailed information about specific subsystems, refer to:
- Module and workspace structure details: [Module and Workspace Structure](#2.1)
- Application startup and runtime configuration: [Application Initialization and Runtime](#2.2)
- Collection management: [Collections and Table of Content](#2.3)
- Distributed features: [Distributed System Features](#7)

## Purpose and Scope

This page describes Qdrant's layered architecture, the relationships between major components (`Dispatcher`, `TableOfContent`, `Collection`, `Shard`, `Segment`), and how the Cargo workspace is organized. It bridges the conceptual architecture with concrete code entities to help developers understand how requests flow through the system and where to find relevant implementations.

Sources: [src/main.rs:1-140](), [src/actix/mod.rs:62-154]()

## Layered Architecture

Qdrant follows a layered architecture with clear separation of concerns. Each layer has specific responsibilities and communicates through well-defined interfaces.

### System Layers

The architecture is organized into six distinct layers, from external clients down to disk persistence:

```mermaid
graph TB
    subgraph External["External Layer"]
        ["Clients (SDKs)"]
        ["Integrations (LangChain, etc)"]
    end
    
    subgraph API["API Layer - Ports 6333/6334"]
        REST["REST API<br/>actix_web::HttpServer<br/>src/actix/mod.rs"]
        GRPC["gRPC API<br/>tonic::transport::Server<br/>src/tonic/mod.rs"]
        InternalGRPC["Internal gRPC<br/>api::grpc::transport_channel_pool"]
    end
    
    subgraph Core["Application Core - src/main.rs"]
        Dispatcher["Dispatcher<br/>storage::dispatcher::Dispatcher"]
        Consensus["Consensus<br/>src/consensus.rs"]
        ToC["TableOfContent<br/>storage::content_manager::toc::TableOfContent"]
    end
    
    subgraph CollectionMgmt["Collection Management Layer"]
        Collection["Collection<br/>collection::collection::Collection"]
        ShardHolder["ShardHolder<br/>collection::shards::shard_holder"]
        ReplicaSet["ReplicaSet<br/>collection::shards::replica_set"]
    end
    
    subgraph ShardLayer["Shard Layer"]
        LocalShard["LocalShard<br/>collection::shards::local_shard"]
        RemoteShard["RemoteShard<br/>collection::shards::remote_shard"]
    end
    
    subgraph Storage["Storage Layer"]
        Segment["Segment<br/>segment::segment::Segment"]
        UpdateHandler["UpdateHandler<br/>collection::update_handler"]
        WAL["Write-Ahead Log<br/>wal::Wal"]
    end
    
    subgraph Index["Index Layer"]
        HNSW["HNSW Index<br/>segment::index::hnsw_index"]
        PayloadIndex["Payload Index<br/>segment::index::field_index"]
        VectorStorage["Vector Storage<br/>segment::vector_storage"]
        QuantizedVectors["Quantized Vectors<br/>lib/quantization"]
    end
    
    subgraph Persistence["Persistence"]
        Disk["Disk Storage<br/>Config: storage.storage_path"]
        Snapshots["Snapshots<br/>Config: storage.snapshots_path"]
    end
    
    External --> REST
    External --> GRPC
    
    REST --> Dispatcher
    GRPC --> Dispatcher
    
    Dispatcher --> Consensus
    Dispatcher --> ToC
    ToC --> Collection
    
    Consensus -.-> ToC
    InternalGRPC <-.-> Consensus
    
    Collection --> ShardHolder
    ShardHolder --> ReplicaSet
    
    ReplicaSet --> LocalShard
    ReplicaSet --> RemoteShard
    
    LocalShard --> Segment
    LocalShard --> UpdateHandler
    LocalShard --> WAL
    
    RemoteShard -.-> InternalGRPC
    
    Segment --> HNSW
    Segment --> PayloadIndex
    Segment --> VectorStorage
    Segment --> QuantizedVectors
```

**Key Layer Responsibilities:**

| Layer | Primary Components | Responsibilities |
|-------|-------------------|------------------|
| **API** | `actix-web`, `tonic` | HTTP/gRPC serving, auth, validation [src/actix/mod.rs:1-10](), [src/tonic/mod.rs:1-100]() |
| **Application Core** | `Dispatcher`, `Consensus`, `TableOfContent` | Routing, Raft coordination, collection management [src/main.rs:34-44]() |
| **Collection Management** | `Collection`, `ReplicaSet` | Shard distribution and consistency [Cargo.toml:126-127]() |
| **Shard** | `LocalShard`, `RemoteShard` | Data ownership or proxying [Cargo.toml:125-125]() |
| **Storage** | `Segment`, `UpdateHandler`, `WAL` | Indexing, durability, async updates [Cargo.toml:124-131]() |
| **Index** | `HnswIndex`, `VectorStorage` | Search and filtering [Cargo.toml:124-124]() |

Sources: [src/main.rs:1-140](), [src/tonic/mod.rs:1-165](), [Cargo.toml:120-132]()

## Workspace Organization

Qdrant uses a Cargo workspace to organize code into focused modules. The main binary (`qdrant`) orchestrates these libraries.

### Workspace Structure

```mermaid
graph TB
    subgraph "Binary: qdrant"
        MAIN["src/main.rs<br/>Entry Point"]
        ACTIX_MOD["src/actix/<br/>REST"]
        TONIC_MOD["src/tonic/<br/>gRPC"]
        CONSENSUS_MOD["src/consensus.rs<br/>Raft"]
    end
    
    subgraph "Core Libraries"
        API["lib/api<br/>Protocols"]
        STORAGE["lib/storage<br/>Content Manager"]
        COLLECTION["lib/collection<br/>Management"]
        SHARD["lib/shard<br/>Replicas"]
        SEGMENT["lib/segment<br/>Engines"]
    end
    
    subgraph "Support"
        COMMON["lib/common/common<br/>Utils"]
        SPARSE["lib/sparse<br/>Sparse Vectors"]
        GPU["lib/gpu<br/>Acceleration"]
        WAL_LIB["lib/wal<br/>WAL Impl"]
    end
    
    MAIN --> STORAGE
    STORAGE --> COLLECTION
    COLLECTION --> SHARD
    SHARD --> SEGMENT
    SEGMENT --> SPARSE
    SEGMENT --> GPU
    SEGMENT --> WAL_LIB
    API --> MAIN
```

Sources: [Cargo.toml:120-132](), [lib/api/Cargo.toml:1-47]()

### Key Workspace Members

| Crate | Purpose | Key Dependencies |
|-------|---------|-----------------|
| `api` | Protocol definitions (gRPC/REST) | `tonic`, `prost` [lib/api/Cargo.toml:17-22]() |
| `storage` | `TableOfContent`, `Dispatcher`, Raft | `collection`, `shard`, `raft` [Cargo.toml:126-128]() |
| `collection` | Collection lifecycle and ShardHolder | `segment`, `shard`, `wal` [Cargo.toml:124-126]() |
| `segment` | Vector storages, HNSW, Field indexes | `sparse`, `quantization`, `gpu` [Cargo.toml:124-130]() |
| `common` | CPU/Memory budgets, shared flags | `num_cpus`, `parking_lot` [lib/common/common/src/defaults.rs:1-50]() |

Sources: [Cargo.toml:120-132](), [lib/api/Cargo.toml:1-47](), [lib/common/common/src/defaults.rs:1-50]()

## Core Components

### Dispatcher

The `Dispatcher` is the top-level request router. It routes requests to the `TableOfContent` or coordinates cluster metadata changes via the `ConsensusManager`.

Sources: [src/main.rs:40-43]()

### TableOfContent

The `TableOfContent` (ToC) is the central manager for all collections on a node. It handles collection creation, deletion, and provides access to `Collection` instances.

Sources: [src/main.rs:41-42]()

### Collection and Shards

A `Collection` is partitioned into `Shards`. In a distributed setup, `ShardReplicaSet` manages multiple replicas of a shard, ensuring consistency and handling failover.

Sources: [Cargo.toml:125-127]()

### Local Shard Architecture

A `LocalShard` manages the physical storage of data. It utilizes a `Wal` for durability and a `SegmentHolder` to manage multiple `Segment` instances.

Sources: [Cargo.toml:124-126]()

## Storage and Index Architecture

Segments are the fundamental units of search. They encapsulate:
- **Vector Storage**: Dense or sparse vectors (in-memory or mmap) [lib/api/Cargo.toml:37-38]().
- **Payload Storage**: Metadata associated with points [lib/api/Cargo.toml:37]().
- **Indexes**: HNSW for vectors and field indexes for payload filtering [lib/api/Cargo.toml:37]().

Sources: [lib/api/Cargo.toml:35-40]()

## Configuration and Runtime

Qdrant loads settings via structured configuration objects and uses specialized runtimes to isolate workloads:
- **Search Runtime**: Scaled by `CPU_OVERCOMMIT_FACTOR` to handle IO-bound search tasks [lib/common/common/src/defaults.rs:91-103]().
- **Update Runtime**: Handles point updates and background optimizations [src/settings.rs:1-120]().

Sources: [src/settings.rs:1-120](), [lib/common/common/src/defaults.rs:90-103]()

## Distributed Cluster Architecture

Qdrant operates as a symmetric peer-to-peer cluster using the Raft consensus protocol to synchronize metadata (collections, aliases, shard distribution).

Sources: [Cargo.toml:109-120]()

## Feature Flags

Compile-time features allow for specialized builds, such as `gpu` for hardware acceleration or `service_debug` for deadlock detection.

Sources: [Cargo.toml:20-41]()

---

