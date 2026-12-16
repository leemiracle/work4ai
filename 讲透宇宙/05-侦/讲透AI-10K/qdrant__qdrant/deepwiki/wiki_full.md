# Page: Introduction to Qdrant

# Introduction to Qdrant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/redoc/default_version.js](docs/redoc/default_version.js)
- [docs/redoc/index.html](docs/redoc/index.html)
- [docs/redoc/v1.20.x/openapi.json](docs/redoc/v1.20.x/openapi.json)
- [lib/api/Cargo.toml](lib/api/Cargo.toml)
- [lib/common/common/src/defaults.rs](lib/common/common/src/defaults.rs)
- [tools/missed_cherry_picks.sh](tools/missed_cherry_picks.sh)

</details>



## Purpose and Scope

This document provides a high-level introduction to Qdrant, covering its purpose, core concepts, system architecture, and primary interfaces. It is intended for developers, operators, and technical users who need to understand Qdrant's capabilities and how the system is organized.

As a parent page, this overview outlines high-level abstractions. For deep technical details, refer to the following child pages:
- For fundamental concepts: [Key Concepts and Terminology](#1.1)
- For repository structure and top-level directories: [Repository Layout and Documentation Assets](#1.2)

Sources: [README.md:1-5](), [Cargo.toml:1-15]()

---

## What is Qdrant

Qdrant (pronounced "quadrant") is a **vector similarity search engine** and **vector database** designed for production-scale semantic search, recommendation systems, and neural network-based matching applications. It is implemented in Rust for performance, reliability, and memory safety.

The system stores **points**—which consist of high-dimensional vectors paired with arbitrary JSON payloads—and provides fast similarity search operations with advanced filtering capabilities. Qdrant supports billions of vectors through distributed deployment, quantization, and efficient indexing strategies.

**Current Version**: `1.20.0` (as defined in [lib/common/common/src/defaults.rs:10]() and [Cargo.toml:3]())

**Core Value Proposition**:
- High-performance vector similarity search at scale
- Extended filtering support on payload data
- Production-ready distributed architecture
- Multiple deployment options (Docker, native binaries, managed cloud, and Edge)

Sources: [README.md:22-30](), [Cargo.toml:1-15](), [lib/common/common/src/defaults.rs:10]()

---

## Core Data Model

For a complete breakdown of points, vectors, payloads, collections, shards, and replicas, see [Key Concepts and Terminology](#1.1).

### Points, Vectors, and Payloads

The fundamental data unit in Qdrant is a point, composed of an identifier (`u64` or `UUID` [lib/api/Cargo.toml:26]()), one or more vectors, and a JSON payload.

```mermaid
graph LR
    Point["Point"] --> ID["PointId<br/>u64 or UUID"]
    Point --> Vectors["VectorData<br/>Dense / Sparse / Multi"]
    Point --> Payload["Payload<br/>serde_json::Value"]
    
    Vectors --> VectorStorage["VectorStorage<br/>lib/segment/src/vector_storage"]
    Payload --> PayloadStorage["PayloadStorage<br/>lib/segment/src/payload_storage"]
    ID --> IdTracker["IdTracker<br/>lib/segment/src/id_tracker"]
```
**Diagram: Point Data Model Mapping to Code Entities**

Vectors support dense formats (`f32` arrays [lib/segment/Cargo.toml:128-137]()), sparse representations [lib/sparse/Cargo.toml:1-9](), and multi-vectors [lib/segment/Cargo.toml:198-200]().

Sources: [README.md:22-24](), [lib/api/Cargo.toml:26](), [lib/segment/Cargo.toml:128-200]()

---

## Repository Layout and Documentation Assets

For a detailed tour of top-level directories (`config/`, `docs/redoc`, `openapi/`, `tools/`, `tests/`, and `lib/` workspace crates), see [Repository Layout and Documentation Assets](#1.2).

Sources: [CLAUDE.md:1-38]()

---

## System Architecture

### Component Stack and Code Mapping

The following diagram bridges the high-level system architecture to the concrete Rust modules and structures in the codebase:

```mermaid
graph TB
    subgraph "External APIs"
        REST["REST API<br/>src/actix/"]
        GRPC["gRPC API<br/>src/tonic/"]
    end
    
    subgraph "Service & Storage Layer"
        Dispatcher["Dispatcher<br/>lib/storage/src/dispatcher/"]
        TOC["TableOfContent<br/>lib/storage/src/content_manager/toc.rs"]
        Consensus["ConsensusManager<br/>lib/storage/src/content_manager/consensus/"]
    end
    
    subgraph "Collection & Shard Layer"
        Collection["Collection<br/>lib/collection/src/collection.rs"]
        ReplicaSet["ReplicaSet<br/>lib/collection/src/shards/replica_set/"]
        LocalShard["LocalShard<br/>lib/collection/src/shards/local_shard.rs"]
    end
    
    subgraph "Segment & Persistence Layer"
        SegmentHolder["SegmentHolder<br/>lib/segment/src/segment_holder.rs"]
        Segment["Segment<br/>lib/segment/src/segment.rs"]
        WAL["RecoverableWal<br/>lib/wal/"]
    end
    
    REST --> Dispatcher
    GRPC --> Dispatcher
    Dispatcher --> TOC
    TOC --> Consensus
    TOC --> Collection
    Collection --> ReplicaSet
    ReplicaSet --> LocalShard
    LocalShard --> SegmentHolder
    SegmentHolder --> Segment
    LocalShard --> WAL
```
**Diagram: Architectural Component Stack and Code Symbols**

Sources: [Cargo.toml:123-130](), [lib/storage/Cargo.toml:48-61](), [CLAUDE.md:7-38]()

---

## Key Features and Capabilities

- **Vector Similarity Search**: Dense, sparse, and multi-vector search utilizing SIMD-accelerated distance metrics (`lib/segment/src/spaces/`) [lib/segment/Cargo.toml:1-10]().
- **Payload Filtering**: Boolean logic filtering (`must`, `should`, `must_not`) evaluated across full-text, keyword, numeric, geo, and datetime field indexes [lib/segment/Cargo.toml:72-105]().
- **Quantization**: Scalar, product, and binary quantization options to minimize RAM footprint (`lib/segment/src/index/quantization/`) [lib/segment/Cargo.toml:112]().
- **Distributed Scaling**: Raft-based consensus (`lib/storage/src/content_manager/consensus/`), sharding (`lib/collection/src/shards/`), and replication (`lib/collection/src/shards/replica_set/`) [Cargo.toml:109-118](), [lib/collection/Cargo.toml:48-78]().

Sources: [lib/segment/Cargo.toml:1-114](), [lib/collection/Cargo.toml:1-78](), [lib/storage/Cargo.toml:48-61]()

---

## Deployment Options

- **Docker Containers**: CPU-only and NVIDIA GPU variants (`qdrant/qdrant`, `qdrant/qdrant:latest-gpu-nvidia`) [Cargo.toml:37]()
- **Qdrant Edge**: Lightweight embeddable library (`lib/edge/`) for resource-constrained nodes [CLAUDE.md:33-37]()
- **Qdrant Cloud**: Fully managed multi-region service [README.md:30]()

Sources: [README.md:30-50](), [CLAUDE.md:33-37]()

---

## Next Steps

For detailed information on specific subsystems, consult the child pages:
- [Key Concepts and Terminology](#1.1)
- [Repository Layout and Documentation Assets](#1.2)

Sources: Wiki Table of Contents structure

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [docs/redoc/master/openapi.json](docs/redoc/master/openapi.json)
- [lib/api/src/grpc/proto/collections.proto](lib/api/src/grpc/proto/collections.proto)
- [lib/api/src/grpc/qdrant.rs](lib/api/src/grpc/qdrant.rs)
- [lib/collection/src/common/snapshots_manager.rs](lib/collection/src/common/snapshots_manager.rs)
- [lib/collection/src/operations/config_diff.rs](lib/collection/src/operations/config_diff.rs)
- [lib/common/common/src/flags.rs](lib/common/common/src/flags.rs)
- [lib/segment/src/data_types/collection_defaults.rs](lib/segment/src/data_types/collection_defaults.rs)
- [lib/segment/src/segment/vector_name_ops.rs](lib/segment/src/segment/vector_name_ops.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs](lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/mod.rs](lib/segment/src/segment_constructor/segment_constructor_base/mod.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/paths.rs](lib/segment/src/segment_constructor/segment_constructor_base/paths.rs)
- [lib/segment/src/types.rs](lib/segment/src/types.rs)
- [lib/storage/src/content_manager/collection_meta_ops.rs](lib/storage/src/content_manager/collection_meta_ops.rs)
- [lib/storage/src/content_manager/consensus_state_machine/mod.rs](lib/storage/src/content_manager/consensus_state_machine/mod.rs)
- [lib/storage/src/content_manager/toc/collection_meta_ops.rs](lib/storage/src/content_manager/toc/collection_meta_ops.rs)
- [lib/storage/src/content_manager/toc/mod.rs](lib/storage/src/content_manager/toc/mod.rs)
- [lib/storage/src/dispatcher.rs](lib/storage/src/dispatcher.rs)
- [tests/openapi/test_payload_indexing.py](tests/openapi/test_payload_indexing.py)

</details>



## Purpose and Scope
This document defines the fundamental concepts, data structures, and terminology used throughout the Qdrant codebase. It serves as an architectural reference for onboarding engineers, detailing how abstract database concepts map directly to underlying Rust structures, Protobuf definitions, and management traits in the Qdrant engine.

---

## Core Data Model

### Points
A **Point** is the fundamental data unit in Qdrant. Each point is uniquely identified and holds vector representations alongside optional metadata payloads. In code, point identifiers are handled via `ExtendedPointId` (supporting both numeric `u64` IDs and `Uuid`), defined in `[lib/segment/src/types.rs]()`. Points track version numbers (`SeqNumberType = u64`) for optimistic concurrency control during updates.

**Point Structure Diagram**
```mermaid
graph TB
    subgraph "Natural Language"
        [PointConcept]["Point"]
        [IdConcept]["Point ID"]
        [VectorConcept]["Vector Data"]
        [PayloadConcept]["Payload Metadata"]
    end

    subgraph "Code Entity Space"
        [PointId]["ExtendedPointId<br/>(lib/segment/src/types.rs)"]
        [NumId]["Num(u64)<br/>(lib/api/src/grpc/qdrant.rs)"]
        [UuidId]["Uuid<br/>(lib/api/src/grpc/qdrant.rs)"]
        [VectorsStruct]["VectorStructInternal<br/>(lib/segment/src/data_types/vectors.rs)"]
        [PayloadMap]["Payload<br/>(serde_json::Map)"]
    end

    [PointConcept] --> [PointId]
    [PointConcept] --> [VectorsStruct]
    [PointConcept] --> [PayloadMap]
    [IdConcept] --> [NumId]
    [IdConcept] --> [UuidId]
    [VectorConcept] --> [VectorsStruct]
    [PayloadConcept] --> [PayloadMap]
```
**Sources:** [lib/segment/src/types.rs:56-59](), [lib/segment/src/types.rs:172-179](), [lib/api/src/grpc/qdrant.rs:99-116]()

### Vectors and Named Vectors
Qdrant supports three primary vector representations within points:
- **Dense Vectors**: Standard floating-point arrays, represented as `DenseVector` (`Vec<f32>`). [lib/segment/src/data_types/vectors.rs:30-30]()
- **Sparse Vectors**: High-dimensional sparse representations defined by non-zero indices and values. [lib/api/src/grpc/proto/collections.proto:106-115]()
- **Multi-Dense Vectors**: Multiple dense vectors per point managed via `MultiVectorConfig` for late-interaction scoring. [lib/api/src/grpc/proto/collections.proto:121-125]()

Collections can also host multiple named vector spaces using `VectorsConfig` and `VectorParamsMap`, allowing heterogeneous multi-modal embeddings within a single point. [lib/api/src/grpc/proto/collections.proto:78-91]()

### Payloads
**Payloads** are arbitrary JSON documents attached to points (`serde_json::Value`). Qdrant indexes payload fields to accelerate filtering operations. Supported schema types include `Keyword`, `Integer`, `Float`, `Bool`, `Geo`, `Text`, `Datetime`, and `Uuid`. [lib/api/src/grpc/proto/collections.proto:184-194]()

---

## Storage Hierarchy

### Collections
A **Collection** is a logical container for points governed by a shared schema and configuration (`CollectionConfigInternal`). It dictates sharding methods, replication factor, vector distance metrics, and indexing parameters. [lib/storage/src/content_manager/collection_meta_ops.rs:125-172]()

### Shards and Replicas
Collections are partitioned horizontally into **Shards**. Sharding can operate under automatic hash distribution (`ShardingMethod::Auto`) or user-defined routing (`ShardingMethod::Custom`). Each shard maintains a replica set across cluster peers, where individual replicas transition through states like `Active`, `Dead`, `Partial`, or `Initializing`. [lib/collection/src/operations/types.rs:60-60](), [lib/storage/src/content_manager/collection_meta_ops.rs:145-149]()

### Segments
Within a local shard, data is physically organized into **Segments**. Segments can be appendable (for incoming writes), indexed (optimized with HNSW graphs and payload indexes), or proxy segments used during migration. [lib/collection/src/config.rs:18-22]()

---

## Distributed System Concepts

### Peers and Consensus State Machine
A **Peer** is an independent node in the cluster identified by a `PeerId` (`u64`). Cluster metadata and configuration changes are synchronized globally via the Raft consensus protocol. Operations are processed and validated by the `ConsensusStateMachine` before actions are dispatched to local instances of `TableOfContent`. [lib/storage/src/content_manager/consensus_state_machine/mod.rs:54-63]()

```mermaid
graph TB
    subgraph "Distributed Components"
        [PeerConcept]["Cluster Peer"]
        [ConsensusConcept]["Raft Consensus Engine"]
        [TocConcept]["Table of Content"]
    end

    subgraph "Code Entity Space"
        [PeerIdType]["PeerId (u64)<br/>(lib/collection/src/shards/shard.rs)"]
        [StateMachine]["ConsensusStateMachine<br/>(lib/storage/src/content_manager/consensus_state_machine/mod.rs)"]
        [TocStruct]["TableOfContent<br/>(lib/storage/src/content_manager/toc/mod.rs)"]
    end

    [PeerConcept] --> [PeerIdType]
    [ConsensusConcept] --> [StateMachine]
    [TocConcept] --> [TocStruct]
```
**Sources:** [lib/storage/src/content_manager/consensus_state_machine/mod.rs:54-63](), [lib/storage/src/content_manager/toc/mod.rs:70-75]()

---

## Indexing and Search Concepts

### Distance Metrics
Vector proximity is evaluated using configurable metrics: `Cosine`, `Euclid`, `Dot`, and `Manhattan`. [lib/api/src/grpc/proto/collections.proto:164-170]()

### HNSW Index
Hierarchical Navigable Small World graphs provide approximate nearest neighbor (ANN) search capabilities. Key configuration parameters include `m` (edges per node) and `ef_construct` (exploration depth during build). [lib/api/src/grpc/proto/collections.proto:229-238]()

### Quantization
To minimize memory consumption, vector quantization compresses float representations via Scalar Quantization (`Int8`), Product Quantization, or binary compression methods. [lib/api/src/grpc/proto/collections.proto:196-208]()

---

## Type System Mapping

### Collection Configuration Mapping
This diagram bridges system-level configuration names to their corresponding Rust structs within the storage and collection workspaces.

```mermaid
graph LR
    subgraph "System Configuration"
        [SysColConfig]["Collection Parameters"]
        [SysOptConfig]["Optimizer Settings"]
        [SysWalConfig]["WAL Configuration"]
    end

    subgraph "Code Entity Space"
        [ConfigInternal]["CollectionConfigInternal<br/>(lib/collection/src/config.rs)"]
        [OptimizersConfig]["OptimizersConfig<br/>(lib/collection/src/optimizers_builder.rs)"]
        [WalConfig]["WalConfig<br/>(lib/collection/src/config.rs)"]
    end

    [SysColConfig] --> [ConfigInternal]
    [SysOptConfig] --> [OptimizersConfig]
    [SysWalConfig] --> [WalConfig]
```
**Sources:** [lib/storage/src/content_manager/consensus_state_machine/mod.rs:30-36](), [lib/collection/src/config.rs:18-35]()

---

# Page: Repository Layout and Documentation Assets

# Repository Layout and Documentation Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/redoc/default_version.js](docs/redoc/default_version.js)
- [docs/redoc/index.html](docs/redoc/index.html)
- [docs/redoc/v1.20.x/openapi.json](docs/redoc/v1.20.x/openapi.json)
- [lib/api/Cargo.toml](lib/api/Cargo.toml)
- [lib/common/common/src/defaults.rs](lib/common/common/src/defaults.rs)
- [tools/missed_cherry_picks.sh](tools/missed_cherry_picks.sh)

</details>



## Purpose and Scope

This section provides a technical walkthrough of the Qdrant source code repository layout. It covers the organization of top-level directories—including configuration templates (`config/`), OpenAPI version archives (`docs/redoc/`), schema generation assets (`openapi/`), automation utilities (`tools/`), test suites (`tests/`), and the Cargo workspace library crates (`lib/`)—mapping high-level architectural concepts directly to their underlying code entities.

---

## Top-Level Directory Overview

Qdrant uses a Cargo workspace layout where the main server binary resides in `src/`, library crates are housed under `lib/`, and operational assets, configurations, and tests are organized into distinct top-level directories `[CLAUDE.md:3-4]`.

| Directory / File | Code Role / Description |
| :--- | :--- |
| `src/` | Server binary entry point, Actix REST handlers (`src/actix/api/`), Tonic gRPC handlers (`src/tonic/api/`), and Raft consensus loop (`src/consensus.rs`) `[CLAUDE.md:11-13]` |
| `lib/` | Workspace library crates powering storage, collections, shards, segments, and consensus `[CLAUDE.md:3]` |
| `config/` | Default configuration templates (e.g., `config/config.yaml`) loaded by `src/settings.rs` `[CLAUDE.md:12]` |
| `docs/redoc/` | OpenAPI version archive and interactive ReDoc browser interface `[docs/redoc/index.html:1-107]` |
| `openapi/` | OpenAPI schema specifications (`*ytt.yaml`) used for REST API documentation generation `[CLAUdev:56-59]` |
| `tools/` | Developer utility scripts, CI checks, and release tools (e.g., `tools/missed_cherry_picks.sh`) `[tools/missed_cherry_picks.sh:1-30]` |
| `tests/` | Comprehensive test suites including OpenAPI consistency checks, consensus tests, and auth validation `[CLAUDE.md:68-71]` |

Sources: `CLAUDE.md:3-13`, `docs/redoc/index.html:1-107`, `tools/missed_cherry_picks.sh:1-30`

---

## Workspace Craters and Library Layout (`lib/`)

The core vector database logic is modularized into independent crates inside the `lib/` directory. These crates enforce clear separation of concerns between cluster coordination, collection management, local sharding, and segment storage.

```mermaid
graph TD
    Server["Server Binary (\"src/\")"] --> Storage["Cluster Storage (\"lib/storage\")"]
    Storage --> Collection["Collection Management (\"lib/collection\")"]
    Collection --> Shard["Local Shard Runtime (\"lib/shard\")"]
    Shard --> Segment["Segment Storage & Indexing (\"lib/segment\")"]
    
    Server --> API["API Types (\"lib/api\")"]
    Collection --> Common["Common Utilities (\"lib/common/common\")"]
    Shard --> WAL["Write-Ahead Log (\"lib/wal\")"]
    Segment --> Sparse["Sparse Vectors (\"lib/sparse\")"]
    Segment --> BM25["BM25 Index (\"lib/bm25\")"]
    Segment --> GPU["GPU HNSW Acceleration (\"lib/gpu\")"]
    
    subgraph WorkspaceCrates ["Workspace Craters (Cargo.toml)"]
        Storage
        Collection
        Shard
        Segment
        API
        Common
        WAL
        Sparse
        BM25
        GPU
    end
```
*Figure 1: Workspace dependency graph mapping architectural layers to underlying Cargo crates (`Cargo.toml:121-131`).*

### Key Crate Responsibilities

* **`lib/storage`**: Manages cluster-wide state, metadata operations via `lib/storage/src/dispatcher.rs`, collection ownership via `content_manager/toc/` (`TableOfContent`), and Raft consensus integration under `content_manager/consensus/` `[CLAUDE.md:14-17]`.
* **`lib/collection`**: Implements collection-level logic including point routing via `hash_ring.rs`, replica set coordination (`shards/replica_set/`), shard holder management (`shards/shard_holder/`), shard transfers (`shards/transfer/`), and background workers in `update_handler.rs` `[CLAUDE.md:18-22]`.
* **`lib/shard`**: Implements single local shard execution, housing `segment_holder/`, optimization workers (`optimizers/`), write-ahead logging (`wal.rs`), and universal query execution (`query/`) `[CLAUDE.md:23-25]`.
* **`lib/segment`**: Serves as the fundamental unit of storage and indexing. It defines segment core traits in `entry/`, distance metrics with SIMD in `spaces/`, payload indexing in `payload_storage/`, and index query optimization in `index/query_optimization/` `[CLAUDE.md:26-30]`.
* **`lib/api`**: Defines shared REST data models and gRPC protocol buffers (`lib/api/src/grpc/proto/`) with automated compilation via `tonic-prost-build` `[lib/api/Cargo.toml:1-48, CLAUDE.md:5]`.
* **`lib/edge`**: Provides `qdrant-edge`, an embeddable single-shard library built on top of `lib/shard` and `lib/segment` with FFI and Python bindings `[CLAUDE.md:33-37]`.

Sources: `Cargo.toml:121-131`, `lib/api/Cargo.toml:1-48`, `CLAUDE.md:14-37`

---

## Documentation Assets and OpenAPI Archive (`docs/redoc/`)

The `docs/redoc/` directory hosts the static assets required to render versioned OpenAPI documentation via ReDoc. 

* **`docs/redoc/index.html`**: The HTML shell embedding the ReDoc standalone bundle and configuring dynamic version selection via URL query parameters (`?v=...`) `[docs/redoc/index.html:24-107]`.
* **`docs/redoc/default_version.js`**: Exposes `defaultApiVersion` (e.g., `'v1.20.x'`) to anchor the documentation viewer to the active release stream `[docs/redoc/default_version.js:1]`.
* **`docs/redoc/{version}/openapi.json`**: Archived OpenAPI specification files for historical and current versions (e.g., `docs/redoc/v1.20.x/openapi.json`) `[docs/redoc/v1.20.x/openapi.json:1-3]`.

```mermaid
graph LR
    Browser["Web Client (\"docs/redoc/index.html\")"] --> DefaultJS["Default Version (\"docs/redoc/default_version.js\")"]
    Browser --> RedocCDN["ReDoc Standalone Bundle"]
    Browser --> SpecJSON["OpenAPI Spec Archive (\"docs/redoc/v1.20.x/openapi.json\")"]
    
    subgraph DocumentationAssets ["Documentation & Redoc Pipeline"]
        DefaultJS
        SpecJSON
    end
```
*Figure 2: Component interaction for API documentation rendering and version resolution (`docs/redoc/index.html:24-107`).*

Sources: `docs/redoc/default_version.js:1`, `docs/redoc/index.html:24-107`, `docs/redoc/v1.20.x/openapi.json:1-3`

---

## Schema Generation and OpenAPI Pipeline (`openapi/`)

Qdrant maintains strict synchronization between Rust endpoint definitions and external REST documentation. The `openapi/` directory contains YAML schema templates (`*ytt.yaml`), which are compiled alongside `src/schema_generator.rs` via automation scripts `[CLAUDE.md:56-59]`.

* **REST API Schema Flow**:
  1. Endpoints and request/response structs are defined in Rust source files (`src/actix/api/`) `[CLAUDE.md:11]`.
  2. Specifications are maintained in `openapi/*ytt.yaml` templates `[CLAUDE.md:56]`.
  3. Schema definitions are validated in `src/schema_generator.rs` `[CLAUDE.md:57]`.
  4. Running `./tools/generate_openapi_models.sh` produces the canonical schema output verified by CI `[CLAUDE.md:58-59]`.

Sources: `CLAUDE.md:11, 56-59`

---

## Developer Utility Tools (`tools/`)

The `tools/` directory contains automation scripts used in local development, CI pipelines, and repository maintenance.

* **`tools/missed_cherry_picks.sh`**: Scans git commit histories to identify commits present on the `dev` branch that have not yet been cherry-picked into `master` `[tools/missed_cherry_picks.sh:3-30]`.
* **`tools/ast-grep/`**: Houses static analysis rules enforced by CI (`sg scan`) to maintain code cleanliness and structural conventions `[CLAUDE.md:47]`.

Sources: `tools/missed_cherry_picks.sh:3-30`, `CLAUDE.md:47`

---

## Test Suites (`tests/`)

Integration, consensus, and regression testing assets are consolidated under `tests/`:

* **`tests/openapi`**: Validates REST endpoints and schema consistency against generated specs `[CLAUDE.md:49-50]` via `tests/openapi_consistency_check.sh` `[CLAUDE.md:68]`.
* **`tests/consensus_tests`**: Spawns multi-node test clusters to verify Raft recovery, shard replication, and JWT access control policies (`auth_tests/test_jwt_access.py`) `[CLAUDE.md:49-50, 69]`.

Sources: `CLAUDE.md:49-50, 68-71`

---

# Page: System Architecture Overview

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

# Page: Module and Workspace Structure

# Module and Workspace Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/redoc/default_version.js](docs/redoc/default_version.js)
- [docs/redoc/index.html](docs/redoc/index.html)
- [docs/redoc/v1.20.x/openapi.json](docs/redoc/v1.20.x/openapi.json)
- [lib/api/Cargo.toml](lib/api/Cargo.toml)
- [lib/common/common/src/defaults.rs](lib/common/common/src/defaults.rs)
- [tools/missed_cherry_picks.sh](tools/missed_cherry_picks.sh)

</details>



This document describes the Cargo workspace organization, internal library structure, and dependency relationships within the Qdrant codebase. It covers the physical layout of modules, the purpose of each internal crate, and how they depend on each other.

## Workspace Organization

Qdrant is structured as a Cargo workspace containing multiple internal libraries (crates) and a main binary crate. The root crate (`qdrant`) serves as the main binary that integrates all internal libraries and provides the REST (via `actix-web`) and gRPC (via `tonic`) server implementations.

```
lib/
├── api/                 # API types and gRPC definitions
├── collection/          # Collection management logic
├── common/              # Common utilities (subdirectories)
│   ├── cancel/         # Cancellation tokens
│   ├── common/         # Shared utilities (CPU, memmap, etc.)
│   ├── dataset/        # Test dataset utilities
│   └── issues/         # Issue reporting
├── edge/               # Edge/embedded deployment support
├── gpu/                # GPU acceleration
├── gridstore/          # Grid-based storage structures
├── macros/             # Procedural macros
├── posting_list/       # Inverted index posting lists
├── quantization/       # Vector quantization (referenced by segment)
├── segment/            # Vector indexing and segment operations
├── shard/              # Shard-level operations
├── sparse/             # Sparse vector support
├── storage/            # Top-level storage and consensus
└── wal/                # Write-Ahead Log implementation
```

### Workspace Directory Layout

The following diagram maps the physical directory structure to the logical components of the system.

**Natural Language to Code Entity: Workspace Map**

```mermaid
graph TB
    Root["qdrant (root binary)"]
    LibDir["lib/ (internal libraries)"]
    
    subgraph "Core Logic"
        Storage["storage/ (Cluster & Metadata)"]
        Collection["collection/ (Sharding & Replicas)"]
        Shard["shard/ (Shard Ops)"]
        Segment["segment/ (Indexing & Search)"]
    end

    subgraph "Specialized Engines"
        Sparse["sparse/ (Inverted Index)"]
        Gpu["gpu/ (Vulkan Acceleration)"]
        Quantization["quantization/ (Compression)"]
    end

    subgraph "Communication & Interface"
        Api["api/ (gRPC & REST Types)"]
        Edge["edge/ (Embedded Library)"]
    end

    Root --> LibDir
    LibDir --> Storage
    LibDir --> Collection
    LibDir --> Shard
    LibDir --> Segment
    LibDir --> Api
    LibDir --> Edge
    LibDir --> Sparse
    LibDir --> Gpu
    LibDir --> Quantization
```

Sources: [Cargo.toml:1-15](), [Cargo.toml:121-131]()

## Core Library Crates

### api
The `api` crate ([lib/api/Cargo.toml:1-47]()) defines all API data structures and protocol buffer definitions. It includes gRPC service definitions built from `.proto` files via `tonic-prost-build` [lib/api/Cargo.toml:46]() and REST API request/response types with JSON schema support via `schemars` [lib/api/Cargo.toml:25]().

### segment
The `segment` crate implements vector indexing and storage at the lowest abstraction level. It handles HNSW index implementation, vector storage formats (dense, sparse, multi-dense), and payload storage. It depends on `quantization`, `sparse`, and `gpu` for specialized operations.

### collection
The `collection` crate manages the lifecycle of collections, shards, and replica sets. It orchestrates segment-level operations across multiple shards and handles shard distribution. It also includes support for snapshots and remote object storage.

### shard
The `shard` crate ([Cargo.toml:125]()) provides shard-level abstractions, including local shard implementations, remote shard proxies, and the update handler which processes incoming write operations.

### storage
The `storage` crate ([Cargo.toml:127]()) provides the top-level storage management layer and Raft consensus integration. It manages the `TableOfContent` (collection registry) and cluster peer state.

### edge
The `edge` crate is a specialized library for embedded or edge deployments. It provides simplified interfaces for vector search without the full distributed overhead of the main Qdrant binary.

Sources: [Cargo.toml:121-131](), [lib/api/Cargo.toml:1-47]()

## Crate Dependency Graph

The following diagram illustrates the internal dependency flow. Arrows point from the dependent crate to its dependency.

**Natural Language to Code Entity: Dependency Flow**

```mermaid
graph TD
    Binary["qdrant (main)"]
    Storage["lib/storage"]
    Collection["lib/collection"]
    Shard["lib/shard"]
    Segment["lib/segment"]
    Api["lib/api"]
    Common["lib/common/common"]
    Wal["lib/wal"]

    Binary --> Storage
    Storage --> Collection
    Storage --> Shard
    Collection --> Shard
    Collection --> Segment
    Collection --> Api
    Collection --> Wal
    Shard --> Segment
    Shard --> Wal
    Segment --> Common
    Api --> Segment
    Api --> Common
```

Sources: [Cargo.toml:120-131](), [lib/api/Cargo.toml:36-38]()

## Feature Flags

Qdrant uses Cargo feature flags to enable optional functionality, primarily defined in the root `Cargo.toml`.

| Feature | Purpose | Affected Crates |
| :--- | :--- | :--- |
| `tracing` | Enables distributed tracing | `api`, `collection`, `segment`, `storage` |
| `gpu` | Enables GPU acceleration | `gpu`, `segment` |
| `staging` | Enables experimental/staging features | `collection`, `storage`, `shard` |
| `service_debug` | Enables deadlock detection | `parking_lot`, `collection` |

Sources: [Cargo.toml:20-41]()

## Versioning and Defaults

The system version is centralized in `common` and used for User-Agent strings and consensus metadata.

| Constant | Value | File Reference |
| :--- | :--- | :--- |
| `QDRANT_VERSION_STRING` | `"1.20.0"` | [lib/common/common/src/defaults.rs:10]() |
| `APP_USER_AGENT` | `"Qdrant/1.20.0"` | [lib/common/common/src/defaults.rs:17-18]() |
| `defaultApiVersion` | `'v1.20.x'` | [docs/redoc/default_version.js:1]() |

The `common` library also provides dynamic defaults for system resources, such as `thread_count_for_hnsw` which scales based on available CPU cores [lib/common/common/src/defaults.rs:79-85]() and `search_thread_count` which implements a CPU overcommit factor [lib/common/common/src/defaults.rs:91-103]().

Sources: [lib/common/common/src/defaults.rs:1-103](), [docs/redoc/default_version.js:1]()

## Workspace Dependencies

The workspace utilizes workspace-level dependency specifications in `Cargo.toml` to ensure version parity across all internal crates. Key shared dependencies include:

*   **Web/RPC:** `actix-web` (v4.13.0), `tonic` (v0.12.3)
*   **Async:** `tokio` (v1.43.0)
*   **Serialization:** `serde` (v1.0.217), `prost` (v0.13.4)
*   **Consensus:** `raft` (v0.7.0)

Sources: [Cargo.toml:1-218]()

---

# Page: Application Initialization and Runtime

# Application Initialization and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/src/grpc/dynamic_channel_pool.rs](lib/api/src/grpc/dynamic_channel_pool.rs)
- [lib/api/src/grpc/transport_channel_pool.rs](lib/api/src/grpc/transport_channel_pool.rs)
- [src/consensus.rs](src/consensus.rs)
- [src/main.rs](src/main.rs)
- [src/settings.rs](src/settings.rs)
- [src/tonic/mod.rs](src/tonic/mod.rs)
- [src/tracing/default.rs](src/tracing/default.rs)
- [src/tracing/mod.rs](src/tracing/mod.rs)
- [src/tracing/on_disk.rs](src/tracing/on_disk.rs)
- [src/tracing/test.rs](src/tracing/test.rs)
- [tests/consensus_tests/auth_tests/test_internal_auth.py](tests/consensus_tests/auth_tests/test_internal_auth.py)

</details>



## Purpose and Scope

This document explains how Qdrant initializes when started, including command-line argument parsing, configuration loading, runtime creation, and component initialization. It covers both single-node and distributed deployment modes. For information about the workspace structure and module dependencies, see [Module and Workspace Structure](#2.1). For details about the `TableOfContent` component and collection management, see [Collections and Table of Content](#2.3).

---

## Application Entry Point

The Qdrant service starts in the `main()` function located at [src/main.rs](). The entry point uses the `clap` crate to parse command-line arguments defined in the `Args` struct [src/main.rs:74-140]().

### Command-Line Arguments

| Argument | Type | Environment Variable | Description |
|----------|------|---------------------|-------------|
| `--bootstrap` | `Option<Uri>` | `QDRANT_BOOTSTRAP` | URI of peer to bootstrap from in multi-peer deployment [src/main.rs:77-80]() |
| `--uri` | `Option<Uri>` | `QDRANT_URI` | URI of this peer (required for first peer or when bootstrapping) [src/main.rs:81-89]() |
| `--force-snapshot` | `bool` | - | Force snapshot re-creation on startup [src/main.rs:91-95]() |
| `--snapshot` | `Option<Vec<String>>` | - | List of snapshot files to restore (format: `path:collection_name`) [src/main.rs:97-103]() |
| `--storage-snapshot` | `Option<String>` | - | Path to full storage snapshot [src/main.rs:105-111]() |
| `--config-path` | `Option<String>` | - | Path to alternative configuration file [src/main.rs:113-118]() |
| `--disable-telemetry` | `bool` | - | Disable telemetry reporting [src/main.rs:120-124]() |
| `--stacktrace` | `bool` | - | Run stacktrace collector for debugging [src/main.rs:126-128]() |
| `--reinit` | `bool` | - | Reinitialize consensus state [src/main.rs:130-139]() |

Sources: [src/main.rs:74-140]()

---

## Configuration Loading

Configuration is loaded through the settings module, which implements a layered configuration system using the `config` crate [src/settings.rs:12-16]().

### Configuration Precedence

Qdrant loads settings in the following order of precedence (highest to lowest):

1. **Environment variables** - Prefixed with `QDRANT__`.
2. **CLI Config Path** - Specified via `--config-path` [src/main.rs:113-118]().
3. **Local config** - `config/local.yaml`.
4. **Run Mode config** - `config/{RUN_MODE}.yaml` (e.g., `production.yaml`).
5. **Main config** - `config/config.yaml`.
6. **Built-in defaults** - Compiled from `config/config.yaml` via `include_str!` [src/settings.rs:25]().

### Configuration Validation
After loading, the configuration is validated using the `validator` crate [src/settings.rs:16](). This ensures critical parameters like ports, hostnames, and timeouts are within acceptable ranges [src/settings.rs:27-109]().

Sources: [src/main.rs:113-118](), [src/settings.rs:12-307]()

---

## Runtime Creation

Qdrant creates separate Tokio runtimes to isolate different workload types and optimize resource allocation. This prevents long-running search queries from starving small update tasks or consensus heartbeats.

| Runtime | Creator Function / Context | Thread Naming | Purpose |
|---------|----------------------------|---------------|---------|
| **Search** | Search runtime manager | `search-{id}` | CPU-intensive vector similarity search queries. |
| **Update** | Update runtime manager | `update-{id}` | Data updates, WAL writing, and segment optimization. |
| **General** | General-purpose runtime | `general-{id}` | Misc tasks: telemetry, health checks, consensus. |

### Thread Pool Sizing
- **Search**: Determined by search thread configuration parameters.
- **Update**: Managed via optimization runtimes and update concurrency settings.

Sources: [src/main.rs:1-873]()

---

## Core Component Initialization

### Persistent Consensus State
The consensus state manages the Raft log and peer metadata [src/consensus.rs:64-74]().

### TableOfContent (ToC)
The `TableOfContent` is the central manager for all collections. It immediately begins loading collections from the storage path directory on disk [src/main.rs:41-42]().

### Dispatcher
The `Dispatcher` acts as a facade for the `TableOfContent`. It handles logic for routing operations between local operations and distributed consensus [src/main.rs:43-43]().

Sources: [src/main.rs:38-44](), [src/consensus.rs:64-74]()

---

## Distributed Mode Initialization

When cluster settings are enabled, Qdrant initializes the distributed consensus layer.

Title: "Distributed Initialization and Consensus Routing"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserReq["User Request"]
        Consensus["Cluster Consensus"]
        Storage["Disk Storage"]
    end

    subgraph "CodeEntitySpace"
        DispatcherEntity["storage::dispatcher::Dispatcher"]
        TocEntity["storage::content_manager::toc::TableOfContent"]
        ConsensusState["storage::content_manager::consensus_manager::ConsensusState"]
        RaftThread["crate::consensus::Consensus"]
        PersistentLog["storage::content_manager::consensus::persistent::Persistent"]
    end

    UserReq --> DispatcherEntity
    DispatcherEntity -- "submit_collection_meta_op" --> ConsensusState
    ConsensusState -- "propose" --> RaftThread
    RaftThread -- "append_log" --> PersistentLog
    RaftThread -- "apply_entry" --> TocEntity
    TocEntity --> Storage
```

### Internal gRPC (P2P)
Peers communicate over an internal gRPC channel managed via transport pools and dynamic channel pools [lib/api/src/grpc/transport_channel_pool.rs:118-130](), [lib/api/src/grpc/dynamic_channel_pool.rs:35-43](). This service handles Raft messages, heartbeats, log replication, and internal collections synchronization [src/consensus.rs:57-60](), [src/tonic/mod.rs:19-23]().

Sources: [lib/api/src/grpc/transport_channel_pool.rs:118-130](), [lib/api/src/grpc/dynamic_channel_pool.rs:35-43](), [src/consensus.rs:57-60](), [src/tonic/mod.rs:19-23]()

---

## Service Initialization (API Layer)

Qdrant exposes its functionality through multiple service threads, including Actix for REST and Tonic for gRPC.

Title: "API Service Initialization Flow"
```mermaid
graph LR
    subgraph "ServiceStartup"
        Init["crate::main"]
        TonicInit["crate::tonic::init"]
    end

    subgraph "CodeEntitySpace"
        TonicServer["tonic::transport::Server"]
        QdrantService["crate::tonic::QdrantService"]
        CollectionsService["crate::tonic::api::collections_api::CollectionsService"]
        PointsService["crate::tonic::api::points_api::PointsService"]
        Dispatcher["storage::dispatcher::Dispatcher"]
        Toc["storage::content_manager::toc::TableOfContent"]
    end

    Init --> TonicInit
    TonicInit --> TonicServer
    TonicServer --> QdrantService
    TonicServer --> CollectionsService
    TonicServer --> PointsService
    CollectionsService -- "uses" --> Dispatcher
    PointsService -- "uses" --> Dispatcher
    Dispatcher -- "wraps" --> Toc
```

### gRPC API (Tonic)
The gRPC service is initialized via [src/tonic/mod.rs:113-119](). It registers public services such as `CollectionsService`, `PointsService`, `SnapshotsService`, and `StorageReadService` [src/tonic/mod.rs:47-53](). Reflection services are also built and configured for schema discovery [src/tonic/mod.rs:134-135]().

Sources: [src/tonic/mod.rs:47-135]()

---

## Feature Flags and Hardware Checks

### Feature Flags
Global feature flags are initialized early in the boot sequence [src/main.rs:22](). These flags control low-level behaviors across the engine.

### Filesystem & Mmap Checks
Qdrant performs runtime checks to ensure the filesystem supports necessary operations:
- **Mmap Functionality**: Verifies if memory mapping works correctly on the storage path [src/main.rs:23]().
- **Multi-mmap support**: Checks for OS limits and configuration compatibility regarding memory maps [src/main.rs:26]().

Sources: [src/main.rs:22-27]()

---

## Shutdown Sequence

Qdrant handles graceful shutdown by intercepting system signals and joining all service threads.
1. **Signal Catching**: The system waits for `SIGINT` or `SIGTERM` via `wait_stop_signal` [src/tonic/mod.rs:103-111]().
2. **Thread Join**: The main thread iterates through join handles for web, gRPC, and consensus services [src/main.rs:1-873]().
3. **Indicator Cleanup**: Removes the started file indicator upon exit [src/main.rs:59]().

Sources: [src/main.rs:59](), [src/tonic/mod.rs:103-111]()

---

# Page: Collections and Table of Content

# Collections and Table of Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [docs/redoc/master/openapi.json](docs/redoc/master/openapi.json)
- [lib/api/src/grpc/proto/collections.proto](lib/api/src/grpc/proto/collections.proto)
- [lib/api/src/grpc/qdrant.rs](lib/api/src/grpc/qdrant.rs)
- [lib/collection/src/common/snapshots_manager.rs](lib/collection/src/common/snapshots_manager.rs)
- [lib/common/common/src/flags.rs](lib/common/common/src/flags.rs)
- [lib/segment/src/data_types/collection_defaults.rs](lib/segment/src/data_types/collection_defaults.rs)
- [lib/storage/src/content_manager/collection_meta_ops.rs](lib/storage/src/content_manager/collection_meta_ops.rs)
- [lib/storage/src/content_manager/consensus_manager.rs](lib/storage/src/content_manager/consensus_manager.rs)
- [lib/storage/src/content_manager/consensus_manager/action_applier.rs](lib/storage/src/content_manager/consensus_manager/action_applier.rs)
- [lib/storage/src/content_manager/consensus_shadow/tests.rs](lib/storage/src/content_manager/consensus_shadow/tests.rs)
- [lib/storage/src/content_manager/consensus_state_machine/mod.rs](lib/storage/src/content_manager/consensus_state_machine/mod.rs)
- [lib/storage/src/content_manager/mod.rs](lib/storage/src/content_manager/mod.rs)
- [lib/storage/src/content_manager/toc/collection_container.rs](lib/storage/src/content_manager/toc/collection_container.rs)
- [lib/storage/src/content_manager/toc/collection_meta_ops.rs](lib/storage/src/content_manager/toc/collection_meta_ops.rs)
- [lib/storage/src/content_manager/toc/mod.rs](lib/storage/src/content_manager/toc/mod.rs)
- [lib/storage/src/dispatcher.rs](lib/storage/src/dispatcher.rs)
- [lib/storage/tests/integration/consensus_action_applier_tests.rs](lib/storage/tests/integration/consensus_action_applier_tests.rs)
- [lib/storage/tests/integration/main.rs](lib/storage/tests/integration/main.rs)

</details>



## Purpose and Scope

This page describes the `TableOfContent` (ToC) component, which serves as the central registry and manager for all collections in Qdrant. The ToC coordinates collection lifecycle operations, manages collection metadata, and integrates with the Raft consensus system to ensure distributed consistency of collection state across cluster peers.

For information about individual collection internals and shard distribution, see [Shards and Replica Sets](#2.4). For details on how collections process updates and queries at the shard level, see [Local Shard Architecture](#2.5). For cluster-wide coordination mechanisms, see [Raft Consensus Protocol](#7.1).

## TableOfContent Architecture

The `TableOfContent` component acts as the bridge between the consensus layer and the collection management layer. It maintains the authoritative registry of all collections and their configurations, and ensures that all collection metadata operations are coordinated through Raft consensus in distributed mode.

### System Position and Responsibilities

```mermaid
graph TB
    Dispatcher["TocDispatcher<br/>(lib/storage/src/content_manager/toc/dispatcher.rs)"]
    ConsensusStateMachine["ConsensusStateMachine<br/>(lib/storage/src/content_manager/consensus_state_machine/mod.rs)"]
    ToC["TableOfContent<br/>(lib/storage/src/content_manager/toc/mod.rs)"]
    Collection1["Collection<br/>(lib/collection/src/collection/mod.rs)"]
    
    Dispatcher -->|"perform_collection_meta_op()"| ToC
    ConsensusStateMachine -->|"apply()"| ToC
    ToC -->|"Collection::load()"| Collection1
    
    subgraph "ToC Internal Components"
        Registry["collections: Arc&lt;RwLock&lt;Collections&gt;&gt;<br/>(lib/storage/src/content_manager/collections_ops.rs)"]
        Aliases["alias_persistence: RwLock&lt;AliasPersistence&gt;<br/>(lib/storage/src/content_manager/alias_mapping.rs)"]
        HwMetrics["collection_hw_metrics: DashMap&lt;CollectionId, Arc&lt;HwSharedDrain&gt;&gt;"]
    end
```

**Sources:** [lib/storage/src/content_manager/toc/mod.rs:70-114](), [lib/storage/src/content_manager/consensus_state_machine/mod.rs:54-96]()

The `TableOfContent` is initialized with specialized runtimes for search, update, and general tasks [lib/storage/src/content_manager/toc/mod.rs:80-86](). During startup, it iterates through the collections directory and loads existing collections asynchronously [lib/storage/src/content_manager/toc/mod.rs:125-134]().

| Field | Type | Role |
|-------|------|------|
| `collections` | `Arc<RwLock<Collections>>` | Thread-safe registry of active `Collection` objects [lib/storage/src/content_manager/toc/mod.rs:71]() |
| `alias_persistence` | `RwLock<AliasPersistence>` | Manages collection aliases and their mapping to names [lib/storage/src/content_manager/toc/mod.rs:90]() |
| `collection_create_lock` | `Mutex<()>` | Ensures sequential collection creation to prevent file conflicts [lib/storage/src/content_manager/toc/mod.rs:105]() |
| `optimizer_resource_budget` | `ResourceBudget` | Global CPU budget for all optimization tasks across collections [lib/storage/src/content_manager/toc/mod.rs:89]() |

## Consensus Operations and State Machine

Operations that modify collection metadata or cluster topology must go through Raft consensus. The `ConsensusStateMachine` evaluates these operations against the current `ClusterState`, returning ordered actions to be applied to the `TableOfContent` [lib/storage/src/content_manager/consensus_state_machine/mod.rs:3-5]().

### Meta-Operation Flow

When a collection operation is committed by Raft, it is executed locally via `perform_collection_meta_op` [lib/storage/src/content_manager/toc/collection_meta_ops.rs:36-40]().

```mermaid
graph TD
    Op["CollectionMetaOperations<br/>(lib/storage/src/content_manager/collection_meta_ops.rs)"] --> Create["CreateCollection"]
    Op --> Update["UpdateCollection"]
    Op --> Delete["DeleteCollection"]
    Op --> Alias["ChangeAliases"]
    Op --> Shard["TransferShard / Resharding"]
    
    Create --> ToC_Create["TableOfContent::create_collection()"]
    Update --> ToC_Update["TableOfContent::update_collection()"]
    Delete --> ToC_Delete["TableOfContent::delete_collection()"]
```

**Sources:** [lib/storage/src/content_manager/toc/collection_meta_ops.rs:41-111](), [lib/storage/src/content_manager/collection_meta_ops.rs:125-172]()

## Collection State Structure

Each collection's state is persistently stored and includes configuration, shard topology, and ongoing operations. The `State` struct serves as the authoritative record within the consensus state machine [lib/storage/src/content_manager/consensus_state_machine/state.rs]().

### State Components

```mermaid
graph TB
    State["State struct<br/>(lib/storage/src/content_manager/consensus_state_machine/state.rs)"]
    
    Config["collections: HashMap&lt;CollectionId, collection_state::State&gt;"]
    Peers["peers: HashMap&lt;PeerId, PeerData&gt;"]
    ClusterMeta["cluster_meta: HashMap&lt;String, String&gt;"]
    
    State --> Config
    State --> Peers
    State --> ClusterMeta
```

**Sources:** [lib/storage/src/content_manager/consensus_state_machine/mod.rs:54-58](), [lib/storage/src/content_manager/consensus_state_machine/state.rs]()

## Collection Lifecycle Operations

### Collection Creation
Creation is coordinated by `TableOfContent::create_collection` [lib/storage/src/content_manager/toc/create_collection.rs]() where the thread-safe `collection_create_lock` ensures serialized collection creation across threads [lib/storage/src/content_manager/toc/mod.rs:105]().

1. **Locking**: Acquires `collection_create_lock`.
2. **Path Setup**: Initializes storage directories under `storage_path/collections/` [lib/storage/src/content_manager/toc/mod.rs:125]().
3. **Instantiation**: Instantiates `Collection` utilizing the provided `CollectionConfigInternal` and shard distribution plan.

**Sources:** [lib/storage/src/content_manager/toc/create_collection.rs](), [lib/storage/src/content_manager/toc/mod.rs:103-105]()

Sources: [lib/storage/src/content_manager/toc/mod.rs](), [lib/storage/src/content_manager/consensus_state_machine/mod.rs](), [lib/storage/src/content_manager/toc/collection_meta_ops.rs](), [lib/storage/src/content_manager/collection_meta_ops.rs]()

---

# Page: Shards and Replica Sets

# Shards and Replica Sets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/src/rest/conversions.rs](lib/api/src/rest/conversions.rs)
- [lib/collection/src/collection/clean.rs](lib/collection/src/collection/clean.rs)
- [lib/collection/src/collection/distance_matrix.rs](lib/collection/src/collection/distance_matrix.rs)
- [lib/collection/src/collection/shard_transfer.rs](lib/collection/src/collection/shard_transfer.rs)
- [lib/collection/src/collection/sharding_keys.rs](lib/collection/src/collection/sharding_keys.rs)
- [lib/collection/src/collection_manager/tests/test_search_aggregation.rs](lib/collection/src/collection_manager/tests/test_search_aggregation.rs)
- [lib/collection/src/grouping/group_by.rs](lib/collection/src/grouping/group_by.rs)
- [lib/collection/src/shards/conversions.rs](lib/collection/src/shards/conversions.rs)
- [lib/collection/src/shards/local_shard/scroll.rs](lib/collection/src/shards/local_shard/scroll.rs)
- [lib/collection/src/shards/replica_set/mod.rs](lib/collection/src/shards/replica_set/mod.rs)
- [lib/collection/src/shards/resolve.rs](lib/collection/src/shards/resolve.rs)
- [lib/collection/src/shards/shard_holder/mod.rs](lib/collection/src/shards/shard_holder/mod.rs)
- [lib/collection/src/shards/shard_holder/resharding.rs](lib/collection/src/shards/shard_holder/resharding.rs)
- [lib/edge/ffi/src/types.rs](lib/edge/ffi/src/types.rs)
- [lib/edge/python/src/types/scored_point.rs](lib/edge/python/src/types/scored_point.rs)
- [lib/edge/src/read_view/ops/query.rs](lib/edge/src/read_view/ops/query.rs)
- [lib/storage/src/content_manager/consensus_state_machine/action.rs](lib/storage/src/content_manager/consensus_state_machine/action.rs)
- [lib/storage/src/content_manager/toc/action_applier.rs](lib/storage/src/content_manager/toc/action_applier.rs)
- [lib/storage/src/content_manager/toc/create_collection.rs](lib/storage/src/content_manager/toc/create_collection.rs)
- [lib/storage/tests/integration/action_applier_tests.rs](lib/storage/tests/integration/action_applier_tests.rs)
- [lib/storage/tests/integration/alias_tests.rs](lib/storage/tests/integration/alias_tests.rs)

</details>



## Purpose and Scope

This document details the shard distribution, replica set architecture, replica states, and consistency management mechanisms within Qdrant. It covers how data is partitioned across physical and virtual shards using `ShardHolder`, how `ShardReplicaSet` coordinates read/write operations across local and remote replicas, how replica lifecycle states are tracked via consensus actions, and how conflict-free data synchronization is achieved during updates and shard transfers.

---

## Shard Distribution and Architecture

Qdrant divides collections into **shards** for horizontal scalability. Shards can be distributed automatically across cluster nodes via hash rings or explicitly assigned using custom shard keys. 

### Core Components and Code Mapping

The storage topology centers around `ShardHolder`, which maintains all replica sets for a collection, and `ShardReplicaSet`, which coordinates individual shards.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    Collection["Collection"]
    ShardHolder["Shard Holder"]
    ReplicaSet["Replica Set"]
    LocalShard["Local Shard"]
    RemoteShard["Remote Shard"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    Toc["storage::content_manager::toc::TableOfContent"]
    Holder["collection::shards::shard_holder::ShardHolder"]
    ReplSet["collection::shards::replica_set::ShardReplicaSet"]
    Local["collection::shards::local_shard::LocalShard"]
    Remote["collection::shards::remote_shard::RemoteShard"]
    end

    Collection --> Toc
    ShardHolder --> Holder
    ReplicaSet --> ReplSet
    LocalShard --> Local
    RemoteShard --> Remote
```
Sources: [lib/collection/src/shards/shard_holder/mod.rs:83-109](), [lib/collection/src/shards/replica_set/mod.rs:98-133]()

### ShardHolder and Sharding Methods

The `ShardHolder` container stores the collection's shards in a `BTreeMap<ShardId, Arc<ShardReplicaSet>>` to ensure deterministic iteration order during fan-out operations, telemetry reporting, and consensus replay [lib/collection/src/shards/shard_holder/mod.rs:83-92]().

Depending on the collection configuration, sharding is handled via:
- **Auto Sharding**: Points are routed across `shard_number` shards using a single hash ring (`HashRingRouter`) [lib/collection/src/shards/shard_holder/mod.rs:96-100]().
- **Custom Sharding**: Users define explicit `ShardKey` mappings, where each key maps to its own hash ring of physical shard IDs [lib/collection/src/shards/shard_holder/mod.rs:96-104]().

Shard sets are initialized via consensus through actions like `CreateAndRegisterShards`, which builds missing replica sets and populates indices before registering them [lib/collection/src/collection/sharding_keys.rs:28-94]().

```mermaid
graph LR
    subgraph ShardHolder_Internal["ShardHolder Struct"]
        Shards["shards: BTreeMap&lt;ShardId, Arc&lt;ShardReplicaSet&gt;&gt;"]
        Rings["rings: HashMap&lt;Option&lt;ShardKey&gt;, HashRingRouter&gt;"]
        KeyMapping["key_mapping: SaveOnDisk&lt;ShardKeyMapping&gt;"]
    end
    
    Shards --> RS["ShardReplicaSet"]
    Rings --> HR["HashRingRouter"]
    KeyMapping --> KM["ShardKeyMapping"]
```
Sources: [lib/collection/src/shards/shard_holder/mod.rs:83-104](), [lib/collection/src/collection/sharding_keys.rs:28-94]()

---

## Replica Set Architecture

The `ShardReplicaSet` abstraction manages the set of replicas for a specific shard across the cluster. It delegates local operations to a `LocalShard` and remote operations to `RemoteShard` gRPC proxies.

### ShardReplicaSet Structure and Data Flow

```mermaid
graph TB
    subgraph ShardReplicaSet_Components["ShardReplicaSet Components"]
        SRS["ShardReplicaSet"]
        LocalField["local: RwLock&lt;Option&lt;Shard&gt;&gt;"]
        RemotesField["remotes: RwLock&lt;Vec&lt;RemoteShard&gt;&gt;"]
        StateField["replica_state: Arc&lt;SaveOnDisk&lt;ReplicaSetState&gt;&gt;"]
        ClockSetField["clock_set: Mutex&lt;ClockSet&gt;"]
        WriteLock["write_ordering_lock: Mutex&lt;()&gt;"]
    end
    
    subgraph Shard_Variants["Shard Enum"]
        LS["Shard::Local(LocalShard)"]
        PS["Shard::Proxy(ProxyShard)"]
        FPS["Shard::ForwardProxy(ForwardProxyShard)"]
    end
    
    SRS --> LocalField
    SRS --> RemotesField
    SRS --> StateField
    SRS --> ClockSetField
    SRS --> WriteLock
    
    LocalField --> Shard_Variants
```
Sources: [lib/collection/src/shards/replica_set/mod.rs:98-133](), [lib/collection/src/shards/shard.rs]()

### Key Fields and Responsibilities

- **`local`**: Holds the local shard implementation (`LocalShard`) or proxy shards (`ProxyShard`, `ForwardProxyShard`) used during shard transfers and resharding [lib/collection/src/shards/replica_set/mod.rs:98]().
- **`remotes`**: A vector of `RemoteShard` instances pointing to replicas hosted on other cluster nodes [lib/collection/src/shards/replica_set/mod.rs:100]().
- **`replica_state`**: A disk-persisted structure tracking the `ReplicaState` of every peer participating in this replica set [lib/collection/src/shards/replica_set/mod.rs:101]().
- **`clock_set`**: A logical clock manager (`ClockSet`) used to tag write operations and prevent stale updates from overwriting newer data [lib/collection/src/shards/replica_set/mod.rs:127]().
- **`write_ordering_lock`**: Serializes write operations when strong or medium consistency modes are requested [lib/collection/src/shards/replica_set/mod.rs:125]().

Sources: [lib/collection/src/shards/replica_set/mod.rs:98-133]()

---

## Replica States and Lifecycle

Each peer in a replica set maintains a specific `ReplicaState` governing its participation in read and write operations.

### Replica State Machine

```mermaid
stateDiagram-v2
    [*] --> Initializing: "Collection Created"
    
    Initializing --> Active: "Activate / Report created"
    Initializing --> Dead: "Update Failure"
    
    Active --> Listener: "User Promote"
    Active --> Dead: "Update Failure"
    Active --> Partial: "Transfer Started"
    
    Listener --> Active: "User Promote"
    Listener --> Dead: "Update Failure"
    
    Partial --> Active: "Transfer Finished"
    Partial --> Dead: "Transfer Failed/Cancelled"
    
    Dead --> Partial: "Transfer Started"
    Dead --> Recovery: "Snapshot Recovery"
    
    Recovery --> Partial: "Recovery to Partial"
    Recovery --> Dead: "Recovery Failed"
    
    Resharding --> Active: "Finish Migrating"
    ReshardingScaleDown --> Dead: "Finish Resharding"
```
Sources: [lib/collection/src/shards/replica_set/mod.rs:56-90](), [lib/collection/src/shards/replica_set/replica_set_state.rs:22-35]()

### State Descriptions and Capabilities

| Replica State | Read Operations | Write Operations | Description |
|---------------|-----------------|------------------|-------------|
| `Active` | Allowed | Allowed | Fully operational replica participating in reads and writes [lib/collection/src/shards/replica_set/mod.rs:70](). |
| `Dead` | Skipped | Skipped | Unhealthy or failed replica; updates are bypassed unless forced [lib/collection/src/shards/replica_set/mod.rs:82](). |
| `Initializing` | Skipped | Allowed | Newly created replica synchronizing initial state [lib/collection/src/shards/replica_set/mod.rs:61](). |
| `Listener` | Allowed | Allowed | Receives updates but does not count towards write consistency quorums [lib/collection/src/shards/replica_set/mod.rs:71](). |
| `Partial` | Skipped | Allowed | Destination replica receiving streamed records or snapshots during migration [lib/collection/src/shards/replica_set/mod.rs:76](). |
| `Recovery` | Skipped | Forced / Sync | Replica undergoing snapshot or WAL recovery [lib/collection/src/shards/replica_set/update.rs:78](). |

Sources: [lib/collection/src/shards/replica_set/mod.rs:55-89](), [lib/collection/src/shards/replica_set/replica_set_state.rs:22-45]()

---

## Consistency Management and Update Flow

Write operations in Qdrant are coordinated across all active replicas in a `ShardReplicaSet` based on the specified `WriteOrdering` level (`Weak`, `Medium`, or `Strong`).

### Distributed Update Execution Flow

```mermaid
sequenceDiagram
    participant Client
    participant RS as "ShardReplicaSet"
    participant CS as "ClockSet"
    participant LS as "LocalShard"
    participant RM as "RemoteShard"
    
    Client->>RS: "update(operation, wait, ordering)"
    RS->>RS: "Determine leader peer for update"
    alt "Current Peer is Leader"
        RS->>RS: "Acquire write_ordering_lock (if Strong/Medium)"
        RS->>CS: "Generate ClockTag"
        par "Local Update"
            RS->>LS: "update_local(operation + ClockTag)"
        and "Remote Update"
            RS->>RM: "update(operation + ClockTag)"
        end
        RS->>RS: "Verify write_consistency_factor"
        RS-->>Client: "UpdateResult"
    else "Current Peer is NOT Leader"
        RS->>RM: "Forward update to leader peer"
        RM-->>Client: "UpdateResult"
    end
```
Sources: [lib/collection/src/shards/replica_set/update.rs:145-180](), [lib/collection/src/operations/point_ops.rs:13-15]()

### Conflict Resolution via Clock Tags

Every write operation is paired with a `ClockTag` generated by the replica set's local `ClockSet` [lib/collection/src/shards/replica_set/mod.rs:127](). Replicas evaluate incoming clocks against their local state:
- If an operation arrives with an older clock tag than the current state, it is rejected to prevent out-of-order writes from corrupting data.
- If rejections occur due to clock skew or concurrent updates, the coordinator retries with a fresh clock up to `UPDATE_MAX_CLOCK_REJECTED_RETRIES` times [lib/collection/src/shards/replica_set/update.rs:28-40]().

Sources: [lib/collection/src/shards/replica_set/update.rs:28-140](), [lib/collection/src/shards/replica_set/clock_set.rs]()

---

# Page: Local Shard Architecture

# Local Shard Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/src/rest/conversions.rs](lib/api/src/rest/conversions.rs)
- [lib/collection/src/collection/distance_matrix.rs](lib/collection/src/collection/distance_matrix.rs)
- [lib/collection/src/collection_manager/tests/test_search_aggregation.rs](lib/collection/src/collection_manager/tests/test_search_aggregation.rs)
- [lib/collection/src/grouping/group_by.rs](lib/collection/src/grouping/group_by.rs)
- [lib/collection/src/shards/conversions.rs](lib/collection/src/shards/conversions.rs)
- [lib/collection/src/shards/local_shard/scroll.rs](lib/collection/src/shards/local_shard/scroll.rs)
- [lib/collection/src/shards/resolve.rs](lib/collection/src/shards/resolve.rs)
- [lib/edge/ffi/src/types.rs](lib/edge/ffi/src/types.rs)
- [lib/edge/python/src/types/scored_point.rs](lib/edge/python/src/types/scored_point.rs)
- [lib/edge/src/read_view/ops/query.rs](lib/edge/src/read_view/ops/query.rs)
- [lib/segment/src/entry/entry_point.rs](lib/segment/src/entry/entry_point.rs)
- [lib/segment/src/segment/entry.rs](lib/segment/src/segment/entry.rs)
- [lib/segment/src/segment/read_only/read_entry.rs](lib/segment/src/segment/read_only/read_entry.rs)
- [lib/segment/src/segment/read_only/tests.rs](lib/segment/src/segment/read_only/tests.rs)
- [lib/segment/src/segment/read_view/mod.rs](lib/segment/src/segment/read_view/mod.rs)
- [lib/shard/src/proxy_segment/segment_entry.rs](lib/shard/src/proxy_segment/segment_entry.rs)
- [lib/shard/src/proxy_segment/tests.rs](lib/shard/src/proxy_segment/tests.rs)
- [lib/shard/src/retrieve/retrieve_blocking.rs](lib/shard/src/retrieve/retrieve_blocking.rs)
- [lib/shard/src/segment_holder/read_points.rs](lib/shard/src/segment_holder/read_points.rs)

</details>



## Purpose and Scope
This document describes the internal architecture of a `LocalShard`, which is the fundamental data storage unit in Qdrant that lives on a single node. A `LocalShard` contains a portion of a collection's points and manages all operations (reads, writes, indexing) for those points locally. 

It covers the interaction between the Write-Ahead Log (`RecoverableWal`), the `UpdateHandler`, the `LockedSegmentHolder`, and the standalone shard library / read views.

Sources: `[lib/collection/src/shards/local_shard/mod.rs:101-149]()`, `[lib/collection/src/shards/shard.rs:51-57]()`

## Overview
A `LocalShard` represents a physical shard that resides on the local node and contains:
- **Segments**: Managed via a `LockedSegmentHolder`, these are the actual vector and payload data storage units (`Segment`).
- **WAL (Write-Ahead Log)**: Provides durability for recent updates using `RecoverableWal`.
- **UpdateHandler**: Asynchronous worker that applies updates to segments.
- **Optimizers**: Background tasks that rebuild, merge, or vacuum segments.
- **AppliedSeqHandler**: Persists the sequence number of the last operation applied to the segments to allow resumed recovery from WAL.

Sources: `[lib/collection/src/shards/local_shard/mod.rs:101-149]()`, `[lib/collection/src/shards/shard.rs:51-57]()`

## Core Data Structure
The `LocalShard` struct aggregates all components required for a shard's operation.

Diagram: Local Shard Components and Code Entities
```mermaid
graph TB
    subgraph LocalShard["LocalShard"]
        CollectionName["collection_name: CollectionId"]
        Segments["segments: LockedSegmentHolder"]
        WAL["wal: RecoverableWal"]
        UpdateHandler["update_handler: Arc<Mutex<UpdateHandler>>"]
        UpdateSender["update_sender: ArcSwap<Sender<UpdateSignal>>"]
        Optimizers["optimizers: ArcSwap<Vec<Arc<Optimizer>>>"]
        PayloadSchema["payload_index_schema: Arc<SaveOnDisk<PayloadIndexSchema>>"]
        Config["collection_config: Arc<TokioRwLock<CollectionConfigInternal>>"]
        UpdateTracker["update_tracker: UpdateTracker"]
        UpdateLock["update_operation_lock: Arc<tokio::sync::RwLock<()>>"]
        AppliedSeq["applied_seq_handler: Arc<AppliedSeqHandler>"]
    end

    Segments --> SegmentHolder["SegmentHolder"]
    WAL --> RecoverableWal["RecoverableWal"]
    UpdateHandler --> UpdateHandlerClass["UpdateHandler"]

    style LocalShard stroke-dasharray: 5 5
```
Sources: `[lib/collection/src/shards/local_shard/mod.rs:108-149]()`, `[lib/shard/src/segment_holder/mod.rs:85-138]()`

| Field | Type | Purpose |
|-------|------|---------|
| `segments` | `LockedSegmentHolder` | A thread-safe wrapper around `SegmentHolder` which manages the collection of segments. `[lib/collection/src/shards/local_shard/mod.rs:110]()` |
| `wal` | `RecoverableWal` | A WAL implementation that supports delta recovery using clock maps. `[lib/collection/src/shards/local_shard/mod.rs:114]()` |
| `update_handler` | `Arc<Mutex<UpdateHandler>>` | Manages the background execution of updates, optimizations, and flushes. `[lib/collection/src/shards/local_shard/mod.rs:115]()` |
| `update_operation_lock` | `Arc<RwLock<()>>` | A lock used to block updates during sensitive operations like scroll/retrieve or snapshot creation. `[lib/collection/src/shards/local_shard/mod.rs:145]()` |
| `applied_seq_handler` | `Arc<AppliedSeqHandler>` | Responsible for persisting the applied sequence number to disk. `[lib/collection/src/shards/local_shard/mod.rs:148]()` |

Sources: `[lib/collection/src/shards/local_shard/mod.rs:108-149]()`, `[lib/shard/src/segment_holder/mod.rs:85-138]()`

## Update Processing Pipeline
Updates are processed through a multi-stage pipeline to ensure durability and eventual consistency across segments.

Diagram: Update Processing Pipeline Flow
```mermaid
sequenceDiagram
    participant API as "ShardOperation::update"
    participant LS as "LocalShard"
    participant WAL as "RecoverableWal"
    participant UH as "UpdateHandler"
    participant SH as "SegmentHolder"

    API->>LS: "update(CollectionUpdateOperations)"
    LS->>WAL: "lock_and_write(operation)"
    WAL-->>LS: "(SeqNumberType, WalLock)"
    LS->>UH: "send(UpdateSignal::Operation)"
    Note over UH, SH: "Async processing in UpdateWorker"
    UH->>SH: "apply_operation(op_num, operation)"
    UH->>LS: "Notify completion (if wait=true)"
```
Sources: `[lib/collection/src/wal_delta.rs:50-72]()`, `[lib/collection/src/update_handler.rs:54-61]()`, `[lib/segment/src/segment/segment_ops.rs:60-75]()`

1. **WAL Logging**: Every update is first written to the `RecoverableWal`. This generates a `SeqNumberType` which serves as the version for the operation. `[lib/collection/src/wal_delta.rs:50-72]()`
2. **Signaling**: The `LocalShard` sends an `UpdateSignal::Operation` via the `update_sender` to the background `UpdateHandler`. `[lib/collection/src/update_handler.rs:54-61]()`
3. **Application**: The `UpdateHandler`'s worker picks up the signal and applies the operation to the `SegmentHolder`. `[lib/collection/src/update_handler.rs:173-200]()`
4. **Segment Versioning**: Each segment checks the operation's sequence number. If the operation is older than the segment's current state, it is skipped. `[lib/segment/src/segment/segment_ops.rs:60-75]()`

Sources: `[lib/collection/src/wal_delta.rs:50-72]()`, `[lib/collection/src/update_handler.rs:54-61]()`, `[lib/segment/src/segment/segment_ops.rs:60-75]()`

## Segment Holder and Segment Entry
The `SegmentHolder` manages the set of `Segment` objects, which are the fundamental units of storage.

- **Appendable vs Non-Appendable**: Segments are categorized based on whether they allow new point insertions. The `SegmentHolder` keeps these in separate `BTreeMap` structures for efficient access. `[lib/shard/src/segment_holder/mod.rs:87-88]()`
- **Read Access**: Read operations use the `ReadSegmentEntry` trait, which provides a unified interface for searching (`search_batch`), retrieving (`retrieve`), and reading filtered points (`read_filtered`). `[lib/segment/src/entry/entry_point.rs:35-186]()`
- **Segment Implementation**: The `Segment` struct implements `ReadSegmentEntry`, handling the low-level logic of querying vector storages and payload indexes. `[lib/segment/src/segment/entry.rs:40-213]()`

Sources: `[lib/shard/src/segment_holder/mod.rs:85-138]()`, `[lib/segment/src/entry/entry_point.rs:35-186]()`, `[lib/segment/src/segment/entry.rs:40-213]()`

## Proxy Shard Architecture
During maintenance or distributed operations (like shard transfers), a `LocalShard` may be wrapped in a proxy to intercept and handle operations differently.

| Proxy Class | Purpose | Key Mechanism |
| :--- | :--- | :--- |
| `ForwardProxyShard` | Migrates data to a new node. | Forwards all updates to a `RemoteShard` while still allowing local reads/writes. `[lib/collection/src/shards/forward_proxy_shard.rs:107-116]()` |
| `QueueProxyShard` | Accumulates updates in WAL. | Prevents WAL truncation by holding a `wal_keep_from` index, ensuring updates can be replayed to a remote node later. `[lib/collection/src/shards/queue_proxy_shard.rs:69-76]()` |
| `RemoteShard` | Represents a shard on a different peer. | Uses gRPC clients (`PointsInternalClient`, `CollectionsInternalClient`) to communicate with other nodes. `[lib/collection/src/shards/remote_shard.rs:87-94]()` |

Sources: `[lib/collection/src/shards/forward_proxy_shard.rs:107-116]()`, `[lib/collection/src/shards/queue_proxy_shard.rs:69-76]()`, `[lib/collection/src/shards/remote_shard.rs:87-94]()`

## WAL Delta and Recovery
The `RecoverableWal` is a wrapper around the standard WAL that integrates `ClockMap` logic to support partial synchronization between replicas.

- **Clock Tracking**: It tracks `newest_clocks` (latest versions seen) and `oldest_clocks` (earliest versions still in WAL). `[lib/collection/src/wal_delta.rs:14-30]()`
- **Recovery Points**: The `RecoveryPoint` (sourced from `ClockMap`) defines the state of a replica's clocks, allowing the system to resolve which WAL records are missing on a specific peer. `[lib/collection/src/wal_delta.rs:127-149]()`
- **Delta Resolution**: The `resolve_wal_delta` function determines the starting WAL index for recovery by comparing a peer's `RecoveryPoint` against the local WAL contents. `[lib/collection/src/wal_delta.rs:131-149]()`

Sources: `[lib/collection/src/wal_delta.rs:14-30]()`, `[lib/collection/src/wal_delta.rs:127-149]()`, `[lib/collection/src/shards/local_shard/clock_map.rs:69]()`

---

# Page: Segment Lifecycle and Operations

# Segment Lifecycle and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/operations/config_diff.rs](lib/collection/src/operations/config_diff.rs)
- [lib/edge/src/delete_only/mod.rs](lib/edge/src/delete_only/mod.rs)
- [lib/segment/src/index/struct_payload_index/update_only/mod.rs](lib/segment/src/index/struct_payload_index/update_only/mod.rs)
- [lib/segment/src/index/struct_payload_index/update_only/tests.rs](lib/segment/src/index/struct_payload_index/update_only/tests.rs)
- [lib/segment/src/segment/tests/mod.rs](lib/segment/src/segment/tests/mod.rs)
- [lib/segment/src/segment/update_only/appendable/mod.rs](lib/segment/src/segment/update_only/appendable/mod.rs)
- [lib/segment/src/segment/vector_name_ops.rs](lib/segment/src/segment/vector_name_ops.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs](lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/mod.rs](lib/segment/src/segment_constructor/segment_constructor_base/mod.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/paths.rs](lib/segment/src/segment_constructor/segment_constructor_base/paths.rs)
- [lib/segment/src/types.rs](lib/segment/src/types.rs)
- [tests/openapi/test_payload_indexing.py](tests/openapi/test_payload_indexing.py)

</details>



This page describes the lifecycle of segments from creation through operations and deletion, the builder pattern used to construct segments, appendable/update-only segment handling, and how segments are managed within the segment holder using copy-on-write mechanisms. For information about how segments are used within local shards and update handling, see [Local Shard Architecture](#2.5). For details on the optimization processes that rebuild segments in the background, see [Segment Optimization System](#6.2).

## Purpose and Scope

A **segment** is the fundamental storage unit in Qdrant that contains:
- ID mappings (external point IDs to internal offsets)
- Vector data with optional quantization
- Payload data
- Vector and payload indexes

This page covers:
- The segment creation and loading lifecycle via `create_segment` and `SegmentBuilder`
- Appendable and update-only segment architectures (`AppendableSegment`, `UpdateOnlyStructPayloadIndex`)
- The `ReadSegmentEntry`, `SegmentEntry`, and `StorageSegmentEntry` traits that define all segment operations
- Segment holder management patterns including `ProxySegment` and copy-on-write mechanisms

Sources: [lib/segment/src/segment/mod.rs:41-103](), [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:43-188](), [lib/segment/src/segment/update_only/appendable/mod.rs:30-41]()

## Segment Lifecycle Overview

The segment lifecycle is designed to ensure atomicity during creation and consistency during updates. Segments transition through several internal states from initial building to active operation.

Title: Segment State Transitions
```mermaid
stateDiagram-v2
    [*] --> Building: "SegmentBuilder::new()"
    Building --> TempDirectory: "Create in temp dir"
    TempDirectory --> ComponentAssembly: "create_segment()"
    ComponentAssembly --> Finalization: "Segment::save_state()"
    Finalization --> AtomicMove: "fs::rename()"
    AtomicMove --> Loaded: "load_segment()"
    
    Loaded --> Operating: "Normal operations"
    Operating --> Flushing: "storage.flush()"
    Flushing --> Operating: "Persisted to disk"
    
    Operating --> ProxyWrapped: "ProxySegment::new()"
    ProxyWrapped --> Operating: "swap_new() replacement"
    
    Operating --> Deleted: "drop_data()"
    Deleted --> [*]
```
Sources: [lib/segment/src/segment_constructor/segment_builder.rs:90-151](), [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:43-188](), [lib/segment/src/segment/mod.rs:41-56]()

### Segment States and Types

| State / Type | Description | Key Code Entities |
|-------|-------------|-------------------|
| **Appendable** | Supports in-place updates and point insertions via append-only logs. | `Segment.appendable_flag = true`, `AppendableSegment` |
| **Indexed** | Optimized for search with HNSW or other indexes; typically read-only. | `SegmentType::Indexed`, `StructPayloadIndex` |
| **Proxy** | A wrapper used during optimization to mask deleted points in a background segment. | `ProxySegment`, `LockedSegment` |
| **Loaded** | Segment successfully loaded from disk and initialized. | `create_segment()`, `load_segment()` |

Sources: [lib/segment/src/segment/mod.rs:65-103](), [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:166-187](), [lib/shard/src/proxy_segment/segment_entry.rs:31-125]()

## Segment Construction and Assembly

### Builder Pattern Architecture

Segments are assembled from on-disk components using `create_segment` [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:43-52]() or constructed during optimization via `SegmentBuilder`. Paths are resolved using standard sub-store directories.

Title: Segment Assembly Code Entities
```mermaid
graph TD
    subgraph "Path Resolution [paths.rs]"
        Path["get_vector_storage_path()"]
        PayloadPath["get_payload_index_path()"]
    end
    
    subgraph "Component Creation [create_segment.rs]"
        CreateSeg["create_segment()"]
        PayloadStore["create_payload_storage()"]
        IdTracker["create_segment_id_tracker()"]
        VectorStore["open_vector_storage()"]
        PayloadIndex["StructPayloadIndex::open()"]
    end
    
    Path --> VectorStore
    PayloadPath --> PayloadIndex
    CreateSeg --> PayloadStore
    CreateSeg --> IdTracker
    CreateSeg --> VectorStore
    CreateSeg --> PayloadIndex
```
Sources: [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:43-135](), [lib/segment/src/segment_constructor/segment_constructor_base/paths.rs:39-52]()

### Key Builder Components

The segment assembly pipeline initializes:
- `payload_storage`: Manages JSON object payloads [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:62]().
- `id_tracker`: Maps external point IDs (`PointIdType`) to internal sequential offsets (`PointOffsetType`) [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:78]().
- `vector_storages`: Manages dense and sparse vector data arrays [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:86-122]().
- `payload_index`: Evaluates payload filters using `StructPayloadIndex` [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:126-133]().

Sources: [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:61-135]()

## Appendable and Update-Only Segments

Appendable segments use `AppendableSegment` and `UpdateOnlyStructPayloadIndex` to handle batch writes without rewriting existing blocks.

Title: Appendable Segment Component Architecture
```mermaid
graph TD
    subgraph "lib/segment/src/segment/update_only/appendable/mod.rs"
        AppendableSegment["AppendableSegment"]
        StoreComponents["StoreComponents"]
        VectorComponents["VectorComponents"]
    end
    
    subgraph "lib/segment/src/index/struct_payload_index/update_only/mod.rs"
        UpdateIndex["UpdateOnlyStructPayloadIndex"]
        FieldIndex["UpdateOnlyFieldIndex"]
    end
    
    AppendableSegment --> StoreComponents
    StoreComponents --> VectorComponents
    StoreComponents --> UpdateIndex
    UpdateIndex --> FieldIndex
```
Sources: [lib/segment/src/segment/update_only/appendable/mod.rs:30-51](), [lib/segment/src/index/struct_payload_index/update_only/mod.rs:28-32]()

### Update-Only Payload Indexing

The `UpdateOnlyStructPayloadIndex` opens field index writers corresponding to the active `PayloadConfig`. It appends batches of point payloads in parallel across all indexed fields.

Sources: [lib/segment/src/index/struct_payload_index/update_only/mod.rs:44-87](), [lib/segment/src/index/struct_payload_index/update_only/mod.rs:93-120]()

## Segment Operations (ReadSegmentEntry and SegmentEntry)

Qdrant defines segment behavior through traits to allow both physical segments and proxy segments to be used interchangeably.

### ReadSegmentEntry Trait

The `ReadSegmentEntry` trait defines all non-mutable operations:
- `search_batch()`: Primary vector search interface.
- `retrieve()`: Fetch records by ID.
- `payload()`: Fetch JSON payload for a point.
- `vector()`: Fetch a specific vector for a point.
- `retrieve_raw()`: Returns vectors as storage-native bytes to avoid lossy round-trips during relocation.

Sources: [lib/segment/src/entry/entry_point.rs:35-216]()

### SegmentEntry and StorageSegmentEntry Traits

Mutable operations are defined in `SegmentEntry`:
- `upsert_point()`: Insert or update a point.
- `delete_point()`: Mark a point as deleted.
- `set_payload()`: Update point payload.

Persistence and data management are handled by `StorageSegmentEntry`:
- `flush()`: Synchronize in-memory changes to disk.
- `drop_data()`: Delete all segment files from disk.

Sources: [lib/segment/src/entry/entry_point.rs:244-338]()

## Segment Holder and Proxy Segments

The `SegmentHolder` manages the collection of segments within a shard. During optimization, it uses `ProxySegment` to maintain availability.

Title: Segment Holder and Proxy Architecture
```mermaid
graph TD
    subgraph "SegmentHolder"
        SH_Appendable["appendable_segments: BTreeMap"]
        SH_NonAppendable["non_appendable_segments: BTreeMap"]
    end
    
    subgraph "LockedSegment"
        LS_Original["LockedSegment::Original(Segment)"]
        LS_Proxy["LockedSegment::Proxy(ProxySegment)"]
    end
    
    SH_Appendable --> LS_Original
    SH_NonAppendable --> LS_Proxy
    
    subgraph "ProxySegment"
        PS_Wrapped["wrapped_segment: LockedSegment"]
        PS_Write["write_segment: LockedSegment"]
        PS_Deleted["deleted_points: AHashMap"]
    end
    
    LS_Proxy --> PS_Wrapped
```
Sources: [lib/shard/src/segment_holder/mod.rs:85-138](), [lib/shard/src/proxy_segment/segment_entry.rs:28-30]()

### Copy-on-Write with ProxySegment

When a segment is being optimized (e.g., merging or building an HNSW index), it is wrapped in a `ProxySegment`. This enables **Copy-on-Write** (CoW) semantics:

1. **Read Operations**: The proxy delegates reads to the `wrapped_segment`, but filters out points listed in `deleted_points`.
2. **Update Operations**:
   - If a point in the `wrapped_segment` is updated, it is marked as deleted in the proxy's `deleted_points` map.
   - The new version of the point is written to an active `appendable` segment (`write_segment`).
3. **Version Resolution**: `ProxySegment::point_version` ensures that the version from the wrapped segment is ignored if the point is marked for deletion in the proxy.

Sources: [lib/shard/src/proxy_segment/segment_entry.rs:31-150]()

## Critical Functions Summary

| Function | File | Description |
|----------|------|-------------|
| `create_segment` | [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:43]() | Assembles a `Segment` from its on-disk sub-stores. |
| `UpdateOnlyStructPayloadIndex::par_open` | [lib/segment/src/index/struct_payload_index/update_only/mod.rs:44]() | Opens payload field index writers for update-only segments. |
| `AppendableSegment::store_components` | [lib/segment/src/segment/update_only/appendable/mod.rs:110]() | Opens storage components for write targets. |
| `Segment::create_vector_name_impl` | [lib/segment/src/segment/vector_name_ops.rs:29]() | Core logic for creating a new named vector schema in a segment. |
| `DeleteOnlyEdgeShard::delete_points` | [lib/edge/src/delete_only/mod.rs:110]() | Deletes outdated point copies across segments via id trackers. |

Sources: [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:43-135](), [lib/segment/src/index/struct_payload_index/update_only/mod.rs:44-87](), [lib/segment/src/segment/update_only/appendable/mod.rs:110-166](), [lib/segment/src/segment/vector_name_ops.rs:29-76](), [lib/edge/src/delete_only/mod.rs:110-135]()

---

# Page: Read-Only Segments and Live Reload

# Read-Only Segments and Live Reload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/segment/src/common/flags/read_only_compact_flags.rs](lib/segment/src/common/flags/read_only_compact_flags.rs)
- [lib/segment/src/common/flags/read_only_flags.rs](lib/segment/src/common/flags/read_only_flags.rs)
- [lib/segment/src/common/flags/read_only_roaring_flags.rs](lib/segment/src/common/flags/read_only_roaring_flags.rs)
- [lib/segment/src/entry/entry_point.rs](lib/segment/src/entry/entry_point.rs)
- [lib/segment/src/id_tracker/mutable_id_tracker/read_only/lifecycle.rs](lib/segment/src/id_tracker/mutable_id_tracker/read_only/lifecycle.rs)
- [lib/segment/src/id_tracker/mutable_id_tracker/read_only/live_reload.rs](lib/segment/src/id_tracker/mutable_id_tracker/read_only/live_reload.rs)
- [lib/segment/src/id_tracker/mutable_id_tracker/read_only/mod.rs](lib/segment/src/id_tracker/mutable_id_tracker/read_only/mod.rs)
- [lib/segment/src/id_tracker/mutable_id_tracker/read_only/tests.rs](lib/segment/src/id_tracker/mutable_id_tracker/read_only/tests.rs)
- [lib/segment/src/id_tracker/mutable_id_tracker/update_only/mod.rs](lib/segment/src/id_tracker/mutable_id_tracker/update_only/mod.rs)
- [lib/segment/src/id_tracker/mutable_id_tracker/update_only/tests.rs](lib/segment/src/id_tracker/mutable_id_tracker/update_only/tests.rs)
- [lib/segment/src/id_tracker/point_mappings.rs](lib/segment/src/id_tracker/point_mappings.rs)
- [lib/segment/src/index/field_index/bool_index/read_only_bool_index/lifecycle.rs](lib/segment/src/index/field_index/bool_index/read_only_bool_index/lifecycle.rs)
- [lib/segment/src/index/field_index/bool_index/read_only_bool_index/live_reload.rs](lib/segment/src/index/field_index/bool_index/read_only_bool_index/live_reload.rs)
- [lib/segment/src/index/field_index/bool_index/read_only_bool_index/mod.rs](lib/segment/src/index/field_index/bool_index/read_only_bool_index/mod.rs)
- [lib/segment/src/index/field_index/field_index_base/read_only/lifecycle.rs](lib/segment/src/index/field_index/field_index_base/read_only/lifecycle.rs)
- [lib/segment/src/index/field_index/full_text_index/mutable_text_index/read_only/live_reload.rs](lib/segment/src/index/field_index/full_text_index/mutable_text_index/read_only/live_reload.rs)
- [lib/segment/src/index/field_index/geo_index/mutable_geo_index/read_only/live_reload.rs](lib/segment/src/index/field_index/geo_index/mutable_geo_index/read_only/live_reload.rs)
- [lib/segment/src/index/field_index/map_index/mutable_map_index/read_only/live_reload.rs](lib/segment/src/index/field_index/map_index/mutable_map_index/read_only/live_reload.rs)
- [lib/segment/src/index/field_index/numeric_index/mutable_numeric_index/read_only/live_reload.rs](lib/segment/src/index/field_index/numeric_index/mutable_numeric_index/read_only/live_reload.rs)
- [lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs](lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs)
- [lib/segment/src/segment/entry.rs](lib/segment/src/segment/entry.rs)
- [lib/segment/src/segment/read_only/live_reload.rs](lib/segment/src/segment/read_only/live_reload.rs)
- [lib/segment/src/segment/read_only/read_entry.rs](lib/segment/src/segment/read_only/read_entry.rs)
- [lib/segment/src/segment/read_only/tests.rs](lib/segment/src/segment/read_only/tests.rs)
- [lib/segment/src/segment/read_view/mod.rs](lib/segment/src/segment/read_view/mod.rs)
- [lib/segment/src/segment/update_only/mod.rs](lib/segment/src/segment/update_only/mod.rs)
- [lib/shard/src/proxy_segment/segment_entry.rs](lib/shard/src/proxy_segment/segment_entry.rs)
- [lib/shard/src/proxy_segment/tests.rs](lib/shard/src/proxy_segment/tests.rs)
- [lib/shard/src/retrieve/retrieve_blocking.rs](lib/shard/src/retrieve/retrieve_blocking.rs)
- [lib/shard/src/segment_holder/read_points.rs](lib/shard/src/segment_holder/read_points.rs)
- [lib/sparse/src/index/inverted_index/inverted_index_ram.rs](lib/sparse/src/index/inverted_index/inverted_index_ram.rs)
- [lib/sparse/src/index/posting_list.rs](lib/sparse/src/index/posting_list.rs)

</details>



This page documents Qdrant's read-only segment infrastructure (`ReadOnlySegment`), the unified read abstraction (`SegmentReadView`), load profiles with Universal IO, live preload/reload mechanics for indexes and ID trackers, and specialized update-only and delete-only segment modes used in high-performance and edge environments.

---

## 1. `ReadOnlySegment` and `SegmentReadView` Architecture

To serve search and retrieval requests efficiently without incurring the locking overhead or write-path complexity of appendable segments, Qdrant utilizes `ReadOnlySegment`. A read-only segment operates directly over immutable on-disk files using the universal filesystem abstraction (`CachedReadFs`, `UniversalReadFs`), bypassing memory allocation overhead and permitting lock-free, concurrent query execution.

To eliminate code duplication between mutable segments (`Segment`) and immutable segments (`ReadOnlySegment`), Qdrant introduces `SegmentReadView` (`[lib/segment/src/segment/read_view/mod.rs:36-51]()`). This generic structure abstracts the underlying storage backends, id trackers, and payload/vector indexes, allowing both segment types to share identical query evaluation logic through the `ReadSegmentEntry` trait (`[lib/segment/src/entry/entry_point.rs:35-36]()`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["SegmentEntry"] --> B["Segment"]
    A --> C["ReadOnlySegment"]
    B --> D["SegmentReadViewFor"]
    C --> E["SegmentReadView"]
    D --> F["IdTrackerEnum"]
    D --> G["StructPayloadIndexReadView"]
    D --> H["PayloadStorageEnum"]
    D --> I["VectorData"]
    E --> J["ReadOnlyIdTrackerEnum"]
    E --> K["ReadOnlyStructPayloadIndex"]
    E --> L["ReadOnlyPayloadStorage"]
    E --> M["VectorStorageReadEnum"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Bridge from Natural Language query execution concepts to code entities (`SegmentReadView`, `ReadOnlySegment`, `Segment`).*

Sources: `[lib/segment/src/segment/read_view/mod.rs:36-51]`, `[lib/segment/src/segment/read_only/read_entry.rs:36-39]`, `[lib/segment/src/entry/entry_point.rs:31-36]()`

---

## 2. Load Profiles and Universal IO (`CachedReadFs`, `UniversalReadExt`, `Populate`)

When opening a read-only segment or pre-opening payload indexes, Qdrant inspects payload schemas and user-supplied `LoadProfile` configurations to determine memory placement and pre-population strategies.

The `ReadMode` enum (`[lib/segment/src/index/field_index/field_index_base/read_only/lifecycle.rs:34-40]()`) governs whether an index opens in appendable format or immutable format with specific memory constraints:

```mermaid
graph TD
    subcode["Code Entity Space"]
    RM_New["ReadMode::new"] --> CheckSchema["payload_schema.memory_placement"]
    CheckSchema -->|Appendable| ModeApp["ReadMode::Appendable"]
    CheckSchema -->|Immutable| ModeImm["ReadMode::Immutable { memory }"]
    ModeImm --> Override["Memory::with_populate_override(populate_override)"]
    ModeApp --> OpenApp["ReadOnlyMapIndex::preopen_appendable"]
    ModeImm --> OpenImm["ReadOnlyMapIndex::preopen_immutable"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Lifecycle decision flow for read-only field index loading and pre-opening.*

### Pre-opening and Population

Indexes implement `.preopen()` methods (`[lib/segment/src/index/field_index/field_index_base/read_only/lifecycle.rs:64-89]()`) that schedule background pre-fetching of disk blocks via `CachedReadFs` and `Populate` policies (`Populate::PreferBackground` vs `Populate::No`). This prevents query latency spikes when newly promoted segments or follower shards are brought online.

Sources: `[lib/segment/src/index/field_index/field_index_base/read_only/lifecycle.rs:34-112]()`

---

## 3. Live Preload and Reload of Indexes and ID Trackers

Qdrant supports live reloading and preloading of index components and ID trackers without dropping or re-instantiating the segment handle. This is coordinated via the `LiveReload` trait pattern.

When configuration changes, quantization adjustments, or warm-up commands execute, sub-components (`ReadOnlyIdTracker`, field indexes, and vector storages) swap their internal pointers or reload memory mappings atomically using atomic reference counting (`Arc<AtomicRefCell<...>>`) and internal locking.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Trigger["LiveReload::reload_from_disk"] --> LockCheck["Acquire AtomicRefCell Borrow"]
    LockCheck --> ReadFs["CachedReadFs::load_new_mmap"]
    ReadFs --> SwapPtr["Atomic Swap Internal State"]
    SwapPtr --> Complete["Old Mmap Dropped Safely"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Live reload execution flow across segment sub-components.*

Sources: `[lib/segment/src/common/live_reload.rs]`, `[lib/segment/src/id_tracker/mutable_id_tracker/read_only/live_reload.rs]()`

---

## 4. Update-Only and Delete-Only Segment Modes

In specialized embedded and edge deployment scenarios (such as `qdrant-edge`), segments can operate in restricted mutation modes to conserve memory, eliminate WAL overhead, or restrict write operations.

| Segment Mode | Supported Operations | Primary Use Case |
| :--- | :--- | :--- |
| **Read-Only** | Searches, scrolls, filters, point retrieval | Followers, static indices, immutable snapshots |
| **Update-Only** | Upserts, payload updates, no point deletions | Append-heavy write buffers, ingestion pipelines |
| **Delete-Only** | Point deletions, tombstone markings | Cleanup phases, TTL expiry enforcement |

These modes are enforced at the storage and ID tracker layers (e.g., `update_only` module [lib/segment/src/id_tracker/mutable_id_tracker/update_only/mod.rs](), `delete_only` handlers), preventing unauthorized mutation pathways and tailoring internal data structures (such as bitmap deletion masks and append-only mmap allocators) for maximum throughput.

Sources: `[lib/segment/src/id_tracker/mutable_id_tracker/update_only/mod.rs]`, `[lib/segment/src/segment/update_only/mod.rs]()`

---

# Page: Vector Storage and Indexing

# Vector Storage and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/operations/config_diff.rs](lib/collection/src/operations/config_diff.rs)
- [lib/segment/src/segment/vector_name_ops.rs](lib/segment/src/segment/vector_name_ops.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs](lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/mod.rs](lib/segment/src/segment_constructor/segment_constructor_base/mod.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/paths.rs](lib/segment/src/segment_constructor/segment_constructor_base/paths.rs)
- [lib/segment/src/types.rs](lib/segment/src/types.rs)
- [tests/openapi/test_payload_indexing.py](tests/openapi/test_payload_indexing.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how Qdrant stores, indexes, and searches vector data across segments. It outlines the abstractions responsible for vector persistence, approximate nearest neighbor (ANN) graphs, quantization, sparse representations, GPU acceleration, and I/O backends.

As this is a parent page, deep technical implementations are deferred to the following child pages:
- [Vector Storage Formats](#3.1) — Detailed handling of dense, sparse, and multi-dense vector storage; memory-mapped vs in-memory placement; and underlying storage backends (`mmap`, RocksDB, gridstore/blobstore).
- [HNSW Index Implementation](#3.2) — In-depth architectural details of the HNSW graph structure, build phases, search algorithms (standard and ACORN), additional payload links, and graph link formats.
- [Vector Quantization](#3.3) — Comprehensive breakdown of scalar, product, binary, and `TurboQuant` compression methods, memory-accuracy trade-offs, and scoring dispatchers.
- [Sparse Vector Support](#3.4) — Inverted index implementations, posting list compression, and hybrid search capabilities for sparse vectors.
- [GPU Acceleration](#3.5) — GPU-assisted HNSW index building, device management abstractions, and CPU fallback mechanisms.
- [Universal IO and Object Storage Backends](#3.6) — The `universal_io` abstractions, `io_bridge` object store integrations (S3/AWS append contexts, multipart copy), and segment remote object storage interactions.

---

## Storage and Index Architecture Overview

Vector storage and indexing are implemented within individual `Segment` instances [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:43-52](). The architecture separates raw vector persistence (`VectorStorageEnum`) from index topologies (`VectorIndexEnum`) and compressed representations (`QuantizedVectors`).

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NS_Segment[""Segment Instance""]
        NS_VectorStorage[""Raw Vector Storage""]
        NS_VectorIndex[""Search Index""]
    end

    subgraph "Code_Entity_Space"
        CE_Segment["Segment"]
        CE_VectorData["VectorData"]
        CE_VectorStorage["VectorStorageEnum"]
        CE_VectorIndex["VectorIndexEnum"]
        CE_HNSWIndex["HNSWIndex"]
        CE_PlainIndex["PlainVectorIndex"]
    end

    NS_Segment --> CE_Segment
    CE_Segment --> CE_VectorData
    CE_VectorData --> CE_VectorStorage
    CE_VectorData --> CE_VectorIndex
    CE_VectorIndex --> CE_HNSWIndex
    CE_VectorIndex --> CE_PlainIndex

    CE_VectorStorage -.backed by.-> CE_Segment
    CE_HNSWIndex -.references.-> CE_VectorStorage
```

**Diagram: Mapping Vector Storage Concepts to Code Entities**

Sources: [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:43-52](), [lib/segment/src/segment/vector_name_ops.rs:11-23]()

---

## 3.1 Vector Storage Formats

Qdrant supports distinct vector storage formats tailored for dense, sparse, and multi-dense embeddings [lib/segment/src/types.rs:49](). Storage engines can operate in-memory (volatile) or memory-mapped (`mmap`) via `VectorStorageType` [lib/segment/src/segment/vector_name_ops.rs:21](). Paths for vector data files within segments are managed systematically through `get_vector_storage_path` [lib/segment/src/segment_constructor/segment_constructor_base/paths.rs:39-44]().

For detailed information on dense block layouts, sparse coordinate storage, multi-vector structures, and storage backends (`mmap`, RocksDB, gridstore/blobstore), see [Vector Storage Formats](#3.1).

Sources: [lib/segment/src/segment_constructor/segment_constructor_base/paths.rs:39-44](), [lib/segment/src/segment/vector_name_ops.rs:21]()

---

## 3.2 HNSW Index Implementation

The Hierarchical Navigable Small World (`HNSWIndex`) structure provides sub-linear approximate nearest neighbor search across segment vectors. Graph links, layer assignments, and traversal pools work together with `RawScorer` instances to compute distances under filter constraints.

Configuration parameters such as edge degree `m` and construction beam size `ef_construct` are defined via `HnswConfigDiff` [lib/collection/src/operations/config_diff.rs:38-48]().

For detailed analysis of graph layers, link serialization formats, standard vs ACORN search traversals, and payload-aware link integration, see [HNSW Index Implementation](#3.2).

Sources: [lib/collection/src/operations/config_diff.rs:38-48]()

---

## 3.3 Vector Quantization

To reduce memory consumption and accelerate compute-heavy distance calculations, Qdrant incorporates vector quantization layers managed through `QuantizedVectors` [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:33](). Supported methods include scalar quantization, product quantization, binary quantization, and `TurboQuantization` [lib/collection/src/operations/config_diff.rs:9-11]().

For a complete explanation of compression ratios, quantization training algorithms, and fast distance scoring dispatchers, see [Vector Quantization](#3.3).

Sources: [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:33](), [lib/collection/src/operations/config_diff.rs:9-11]()

---

## 3.4 Sparse Vector Support

Sparse vectors are handled via specialized sparse storage backends and inverted index structures supporting lexical and hybrid search use cases [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:107-114](). 

For full details on sparse storage configurations, posting list compression, and integration into the query pipeline, see [Sparse Vector Support](#3.4).

Sources: [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:107-114]()

---

## 3.5 GPU Acceleration

Qdrant supports hardware acceleration for computationally intensive tasks like HNSW index construction. GPU device management layers coordinate acceleration batches while providing automatic fallback to CPU execution paths if hardware resources are unavailable.

For details on GPU device initialization, kernel invocation parameters, and CPU fallback logic, see [GPU Acceleration](#3.5).

Sources: [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:1-188]()

---

## 3.6 Universal IO and Object Storage Backends

Segment files, memory maps, and caches interact with disk and remote storage through the `universal_io` abstraction layer [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:11](). Additionally, `io_bridge` and `io_bridge_object_store` handle cloud synchronization tasks such as S3 append contexts and multipart copies.

For specifications on the `MmapFs` trait, asynchronous disk interactions, and remote segment loading over object storage, see [Universal IO and Object Storage Backends](#3.6).

Sources: [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:11]()

---

# Page: Vector Storage Formats

# Vector Storage Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/src/grpc/validate.rs](lib/api/src/grpc/validate.rs)
- [lib/blobstore/src/blobstore/gridstore/mod.rs](lib/blobstore/src/blobstore/gridstore/mod.rs)
- [lib/blobstore/src/blobstore/gridstore/reader.rs](lib/blobstore/src/blobstore/gridstore/reader.rs)
- [lib/blobstore/src/blobstore/logstore/mod.rs](lib/blobstore/src/blobstore/logstore/mod.rs)
- [lib/blobstore/src/blobstore/logstore/reader.rs](lib/blobstore/src/blobstore/logstore/reader.rs)
- [lib/blobstore/src/blobstore/logstore/view.rs](lib/blobstore/src/blobstore/logstore/view.rs)
- [lib/blobstore/src/blobstore/mod.rs](lib/blobstore/src/blobstore/mod.rs)
- [lib/segment/src/vector_storage/dense/immutable_dense_vectors.rs](lib/segment/src/vector_storage/dense/immutable_dense_vectors.rs)

</details>



## Purpose and Scope

This document details the vector storage layer in Qdrant, which provides abstractions and concrete implementations for storing and retrieving dense, sparse, and multi-dense vector data. It covers the `VectorStorage` trait hierarchy, memory-mapped versus in-memory strategies, and underlying storage backends such as memory-mapped files via `UniversalRead` / `UniversalWrite` [lib/segment/src/vector_storage/dense/immutable_dense_vectors.rs:13-16]() and the structured blob storage engines `Blobstore` [lib/blobstore/src/blobstore/mod.rs:68-71](), including mutable `Gridstore` [lib/blobstore/src/blobstore/gridstore/mod.rs:39-42]() and append-only `Logstore` [lib/blobstore/src/blobstore/logstore/mod.rs:93-96]().

For related indexing and search features, refer to [HNSW Index Implementation](#3.2), [Vector Quantization](#3.3), and [Sparse Vector Support](#3.4).

---

## Vector Storage Architecture and Code Entities

To bridge high-level storage concepts with concrete implementation details, the following diagram maps storage roles to Qdrant's internal Rust classes and traits.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_Dense["Dense Vector Storage"]
        NS_Sparse["Sparse Vector Storage"]
        NS_Multi["Multi-Dense Storage"]
        NS_Blob["Blob/Grid Storage Engine"]
    end

    subgraph "CodeEntitySpace"
        CE_Immutable["ImmutableDenseVectorData<T, S>"]:::code
        CE_Appendable["AppendableMmapDenseVectorStorage<T>"]:::code
        CE_Sparse["MmapSparseVectorStorage"]:::code
        CE_Multi["AppendableMmapMultiDenseVectorStorage<T>"]:::code
        CE_Blobstore["Blobstore<V, S>"]:::code
        CE_Gridstore["Gridstore<V, S>"]:::code
        CE_Logstore["Logstore<V, S>"]:::code
    end

    NS_Dense --> CE_Immutable
    NS_Dense --> CE_Appendable
    NS_Sparse --> CE_Sparse
    NS_Multi --> CE_Multi
    NS_Blob --> CE_Blobstore
    CE_Blobstore --> CE_Gridstore
    CE_Blobstore --> CE_Logstore
```
**Sources:** [lib/segment/src/vector_storage/dense/immutable_dense_vectors.rs:33-42](), [lib/blobstore/src/blobstore/mod.rs:68-71](), [lib/blobstore/src/blobstore/gridstore/mod.rs:39-42](), [lib/blobstore/src/blobstore/logstore/mod.rs:93-96]()

---

## VectorStorage Trait Hierarchy

The vector storage system uses a structured trait hierarchy to separate read-only vector access from mutation, batch reading, and type-specific vector operations.

```mermaid
graph TB
    subgraph "TraitHierarchy"
        VS_Read["VectorStorageRead<br/>(lib/segment/src/vector_storage/vector_storage_base.rs)"]
        VS_Mut["VectorStorage<br/>(lib/segment/src/vector_storage/vector_storage_base.rs)"]
        VS_Dense["DenseVectorStorage<T>"]
        VS_Sparse["SparseVectorStorage"]
        VS_Multi["MultiVectorStorage<T>"]
    end

    VS_Read --> VS_Mut
    VS_Read --> VS_Dense
    VS_Read --> VS_Sparse
    VS_Read --> VS_Multi
```
**Sources:** [lib/segment/src/vector_storage/vector_storage_base.rs:71-160](), [lib/segment/src/vector_storage/vector_storage_base.rs:207-214]()

### Core Traits and Methods

| Trait | Target Entity | Key Responsibilities |
|-------|---------------|----------------------|
| `VectorStorageRead` | All storages | Provides `get_vector`, `is_deleted_vector`, and deletion bit-slice access. |
| `VectorStorage` | Writable storages | Handles `insert_vector`, `delete_vector`, flushing, and file path reporting. |
| `DenseVectorStorage<T>` | Dense representations | Specialized for fixed-dimension primitive element access (`PrimitiveVectorElement`). |
| `SparseVectorStorage` | Sparse representations | Specialized for non-zero index/value pairs. |
| `MultiVectorStorage<T>` | Multi-dense vectors | Manages many-to-one associations per point (e.g., ColBERT-style embeddings). |

**Sources:** [lib/segment/src/vector_storage/vector_storage_base.rs:71-217]()

---

## Storage Backends: Mmap, Blobstore, and Gridstore/Logstore

Qdrant utilizes pluggable storage backends managed through the universal I/O abstraction layer (`UniversalRead`, `UniversalWrite`, `UniversalAppend`) [lib/blobstore/src/blobstore/mod.rs:13-16]().

### 1. Memory-Mapped Files (Mmap)
Dense and multi-dense vector stores predominantly rely on raw memory-mapped files (`MmapFile`) or immutable data wrappers (`ImmutableDenseVectorData`) [lib/segment/src/vector_storage/dense/immutable_dense_vectors.rs:33-42](). This allows the operating system page cache to handle vector memory transparently without duplicating data in heap memory.

### 2. Blobstore (`Gridstore` & `Logstore`)
For variable-length records (such as sparse vectors or variable payload structures), Qdrant employs `Blobstore`, which operates in two distinct operational modes:
* **Mutable Mode (`Gridstore`)**: Backed by `Gridstore<V, S>`, allowing values to be updated and deleted [lib/blobstore/src/blobstore/gridstore/mod.rs:39-42](). Freed blocks are tracked via a memory-mapped bitmask (`Bitmask<S>`) and region gaps to allow block reuse [lib/blobstore/src/blobstore/gridstore/mod.rs:46-49]().
* **AppendOnly Mode (`Logstore`)**: Backed by `Logstore<V, S>`, optimized for append-only or serverless deployments where files cannot be rewritten in place [lib/blobstore/src/blobstore/logstore/mod.rs:76-84](). Values are packed back-to-back into page files alongside a single tracker file [lib/blobstore/src/blobstore/logstore/mod.rs:79-80]().

**Sources:** [lib/segment/src/vector_storage/dense/immutable_dense_vectors.rs:33-42](), [lib/blobstore/src/blobstore/mod.rs:56-66](), [lib/blobstore/src/blobstore/gridstore/mod.rs:39-49](), [lib/blobstore/src/blobstore/logstore/mod.rs:76-84]()

---

## Dense Vector Storage

Dense vectors are stored as contiguous arrays of primitive elements (`f32`, `f16`, `u8`) satisfying the `PrimitiveVectorElement` trait [lib/segment/src/vector_storage/dense/immutable_dense_vectors.rs:35-36]().

### Immutable vs Appendable Dense Storage
* **`ImmutableDenseVectorData<T, S>`**: Provides typed read-only access to a dense vector blob [lib/segment/src/vector_storage/dense/immutable_dense_vectors.rs:33-42](). It computes data offsets per point using vector dimensions and element sizes [lib/segment/src/vector_storage/dense/immutable_dense_vectors.rs:108-115](), supporting batch prefetching and asynchronous iteration via `for_each_in_batch` [lib/segment/src/vector_storage/dense/immutable_dense_vectors.rs:147-154]().
* **Appendable Dense Storage**: Manages growing vector files using chunked allocations to prevent expensive full-file reallocations.

**Sources:** [lib/segment/src/vector_storage/dense/immutable_dense_vectors.rs:33-154]()

---

## Sparse and Multi-Dense Vector Storage

### Sparse Vector Storage
Sparse vectors are stored using `MmapSparseVectorStorage`, which delegates variable-length index-weight pairs to the `Blobstore` engine. Deletion tracking is maintained separately via bit slices, and updates are committed through transactional blob insertion primitives (`put_value` and `delete_value`).

### Multi-Dense Vector Storage
Multi-dense storage (`AppendableMmapMultiDenseVectorStorage`) coordinates two underlying data structures: an offset tracker (`MultivectorMmapOffset`) storing indices and counts, and a chunked vector store holding the flattened primitive elements [lib/segment/src/vector_storage/multi_dense/appendable_mmap_multi_dense_vector_storage.rs:42-101]().

**Sources:** [lib/blobstore/src/blobstore/mod.rs:166-180](), [lib/segment/src/vector_storage/multi_dense/appendable_mmap_multi_dense_vector_storage.rs:42-101]()

---

# Page: HNSW Index Implementation

# HNSW Index Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/segment/src/index/condition_checker.rs](lib/segment/src/index/condition_checker.rs)
- [lib/segment/src/index/hnsw_index/entry_points.rs](lib/segment/src/index/hnsw_index/entry_points.rs)
- [lib/segment/src/index/hnsw_index/gpu/gpu_graph_builder.rs](lib/segment/src/index/hnsw_index/gpu/gpu_graph_builder.rs)
- [lib/segment/src/index/hnsw_index/gpu/gpu_heap_tests.rs](lib/segment/src/index/hnsw_index/gpu/gpu_heap_tests.rs)
- [lib/segment/src/index/hnsw_index/gpu/gpu_insert_context.rs](lib/segment/src/index/hnsw_index/gpu/gpu_insert_context.rs)
- [lib/segment/src/index/hnsw_index/gpu/gpu_level_builder.rs](lib/segment/src/index/hnsw_index/gpu/gpu_level_builder.rs)
- [lib/segment/src/index/hnsw_index/gpu/gpu_vector_storage/tests.rs](lib/segment/src/index/hnsw_index/gpu/gpu_vector_storage/tests.rs)
- [lib/segment/src/index/hnsw_index/graph_layers.rs](lib/segment/src/index/hnsw_index/graph_layers.rs)
- [lib/segment/src/index/hnsw_index/graph_layers_batched.rs](lib/segment/src/index/hnsw_index/graph_layers_batched.rs)
- [lib/segment/src/index/hnsw_index/graph_layers_builder.rs](lib/segment/src/index/hnsw_index/graph_layers_builder.rs)
- [lib/segment/src/index/hnsw_index/hnsw/build.rs](lib/segment/src/index/hnsw_index/hnsw/build.rs)
- [lib/segment/src/index/hnsw_index/hnsw/build/additional_links.rs](lib/segment/src/index/hnsw_index/hnsw/build/additional_links.rs)
- [lib/segment/src/index/hnsw_index/hnsw/build/additional_links/block.rs](lib/segment/src/index/hnsw_index/hnsw/build/additional_links/block.rs)
- [lib/segment/src/index/hnsw_index/hnsw/build/additional_links/old_blocks.rs](lib/segment/src/index/hnsw_index/hnsw/build/additional_links/old_blocks.rs)
- [lib/segment/src/index/hnsw_index/hnsw/build/additional_links/seeds.rs](lib/segment/src/index/hnsw_index/hnsw/build/additional_links/seeds.rs)
- [lib/segment/src/index/hnsw_index/hnsw/build/main_graph.rs](lib/segment/src/index/hnsw_index/hnsw/build/main_graph.rs)
- [lib/segment/src/index/hnsw_index/hnsw/gpu_build.rs](lib/segment/src/index/hnsw_index/hnsw/gpu_build.rs)
- [lib/segment/src/index/hnsw_index/hnsw/old_index.rs](lib/segment/src/index/hnsw_index/hnsw/old_index.rs)
- [lib/segment/src/index/hnsw_index/hnsw/read_view/dispatch.rs](lib/segment/src/index/hnsw_index/hnsw/read_view/dispatch.rs)
- [lib/segment/src/index/hnsw_index/mod.rs](lib/segment/src/index/hnsw_index/mod.rs)
- [lib/segment/src/index/hnsw_index/point_scorer.rs](lib/segment/src/index/hnsw_index/point_scorer.rs)
- [lib/segment/src/index/hnsw_index/tests/mod.rs](lib/segment/src/index/hnsw_index/tests/mod.rs)
- [lib/segment/src/index/hnsw_index/tests/test_heal_payload_links.rs](lib/segment/src/index/hnsw_index/tests/test_heal_payload_links.rs)
- [lib/segment/tests/integration/gpu_hnsw_test.rs](lib/segment/tests/integration/gpu_hnsw_test.rs)
- [lib/segment/tests/integration/multivector_filtrable_hnsw_test.rs](lib/segment/tests/integration/multivector_filtrable_hnsw_test.rs)
- [lib/segment/tests/integration/tenant_graph_test.rs](lib/segment/tests/integration/tenant_graph_test.rs)

</details>



This document details the technical implementation of the Hierarchical Navigable Small World (HNSW) graph index in Qdrant. HNSW provides fast approximate nearest neighbor (ANN) vector search with tunable recall/latency trade-offs.

---

## Core Architecture and Code Entities

The HNSW implementation is anchored by several core structures in the segment library, coordinating vector storage, compressed vector indices, payload filtering, and multi-layered graph navigation.

Title: **HNSW Code Entity Relationship**
```mermaid
graph TB
    HNSWIndex["HNSWIndex<br/>(hnsw.rs)"]
    GraphLayers["GraphLayers<br/>(graph_layers.rs)"]
    GraphLayersBuilder["GraphLayersBuilder<br/>(graph_layers_builder.rs)"]
    GraphLinks["GraphLinks<br/>(graph_links.rs)"]
    
    VectorStorage["VectorStorageEnum<br/>(vector_storage/mod.rs)"]
    QuantizedVectors["QuantizedVectors<br/>(quantized_vectors.rs)"]
    IdTracker["IdTrackerEnum<br/>(id_tracker.rs)"]
    PayloadIndex["StructPayloadIndex<br/>(struct_payload_index.rs)"]
    
    HNSWIndex -->|contains| GraphLayers
    HNSWIndex -->|references| VectorStorage
    HNSWIndex -->|references| QuantizedVectors
    HNSWIndex -->|references| IdTracker
    HNSWIndex -->|references| PayloadIndex
    
    GraphLayers -->|contains| GraphLinks
    GraphLayers -->|contains| EntryPoints
    GraphLayers -->|contains| HnswM
    
    GraphLayersBuilder -->|converts to| GraphLayers
    
    GraphLinks -->|format options| Plain["GraphLinksFormat::Plain"]
    GraphLinks -->|format options| Compressed["GraphLinksFormat::Compressed"]
    GraphLinks -->|format options| CompressedWithVectors["GraphLinksFormat::CompressedWithVectors"]
```

**Sources**: [lib/segment/src/index/hnsw_index/hnsw.rs:43-53](), [lib/segment/src/index/hnsw_index/graph_layers.rs:73-78](), [lib/segment/src/index/hnsw_index/graph_layers_builder.rs:35-51]()

### Key Structs and Roles

- **`HNSWIndex`**: The top-level index struct. It manages configuration parameters (`HnswGraphConfig`), references vector and quantized storage, and delegates search and update operations to underlying graph layers [lib/segment/src/index/hnsw_index/hnsw.rs:43-53]().
- **`GraphLayers`**: The immutable search-time representation of the hierarchical graph. It provides read-only link access and entry points [lib/segment/src/index/hnsw_index/graph_layers.rs:69-76]().
- **`GraphLayersBuilder`**: The mutable build-time representation supporting thread-safe concurrent point insertion via fine-grained `RwLock` and `AtomicBool` ready lists [lib/segment/src/index/hnsw_index/graph_layers_builder.rs:35-51]().
- **`HnswM`**: Holds connectivity parameters `m` (maximum links per node for levels $> 0$) and `m0` (maximum links for level $0$) [lib/segment/src/index/hnsw_index/mod.rs:34-40]().

**Sources**: [lib/segment/src/index/hnsw_index/hnsw.rs:43-53](), [lib/segment/src/index/hnsw_index/graph_layers.rs:69-76](), [lib/segment/src/index/hnsw_index/graph_layers_builder.rs:35-51](), [lib/segment/src/index/hnsw_index/mod.rs:34-40]()

---

## Graph Link Formats and Storage

Qdrant supports multiple disk residency and encoding formats for graph links to optimize memory footprint and disk I/O.

| File Constant | Description | Format Enum / Backend |
|---------------|-------------|-----------------------|
| `HNSW_LINKS_FILE` (`links.bin`) | Standard uncompressed links | `GraphLinksFormat::Plain` [lib/segment/src/index/hnsw_index/graph_layers.rs:55]() |
| `COMPRESSED_HNSW_LINKS_FILE` (`links_compressed.bin`) | Bitpacked compressed links | `GraphLinksFormat::Compressed` [lib/segment/src/index/hnsw_index/graph_layers.rs:56]() |
| `COMPRESSED_WITH_VECTORS_HNSW_LINKS_FILE` (`links_comp_vec.bin`) | Links embedded with quantized vectors | `GraphLinksFormat::CompressedWithVectors` [lib/segment/src/index/hnsw_index/graph_layers.rs:57]() |

**Sources**: [lib/segment/src/index/hnsw_index/graph_layers.rs:53-58]()

---

## Index Construction Process

Building an HNSW index involves initializing levels probabilistically, constructing the main graph (either single-threaded for initial core connectivity or multi-threaded via Rayon / GPU), and optionally building additional payload-specific subgraphs.

Title: **HNSW Build Pipeline and Execution Flow**
```mermaid
sequenceDiagram
    participant Build as "HNSWIndex::build<br/>(build.rs)"
    participant Builder as "GraphLayersBuilder<br/>(graph_layers_builder.rs)"
    participant CPUBuild as "build_main_graph_on_cpu<br/>(main_graph.rs)"
    participant GPUBuild as "build_hnsw_on_gpu<br/>(gpu_graph_builder.rs)"
    participant AddLinks as "build_additional_links<br/>(additional_links.rs)"

    Build->>Builder: new GraphLayersBuilder(...)
    Note over Build: Assign random levels to points
    
    alt GPU Acceleration Enabled
        Build->>GPUBuild: build_hnsw_on_gpu(...)
        GPUBuild->>GpuInsertContext: upload_links & execute shaders
    else CPU Parallel Build
        Build->>CPUBuild: build_main_graph_on_cpu(...)
    end

    opt Payload M > 0
        Build->>AddLinks: build_additional_links(...)
    end
    
    Build->>Builder: into_graph_layers()
```

**Sources**: [lib/segment/src/index/hnsw_index/hnsw/build.rs:37-191](), [lib/segment/src/index/hnsw_index/gpu/gpu_graph_builder.rs:19-101]()

### GPU Acceleration Integration
When compiled with the `gpu` feature, `build_hnsw_on_gpu` leverages `GpuInsertContext` and Vulkan compute shaders (`build_level_on_gpu`) to execute beam search and neighbor insertion routines across GPU thread groups [lib/segment/src/index/hnsw_index/gpu/gpu_graph_builder.rs:19-101](), [lib/segment/src/index/hnsw_index/gpu/gpu_level_builder.rs:12-39]().

**Sources**: [lib/segment/src/index/hnsw_index/gpu/gpu_graph_builder.rs:19-101](), [lib/segment/src/index/hnsw_index/gpu/gpu_level_builder.rs:12-39]()

---

## Additional Payload Links

For specific indexed payload fields where `enable_hnsw` is configured, Qdrant builds per-payload-block subgraphs (`build_additional_links`) [lib/segment/src/index/hnsw_index/hnsw/build/additional_links.rs:40-106](). 

- **Build Order**: Indexed fields are sorted deterministically using `in_build_order` [lib/segment/src/index/hnsw_index/hnsw/build/additional_links.rs:73-79]().
- **Percolation Sampling**: Connectivity of the global graph is evaluated via `subgraph_connectivity` against a percolation threshold to optimize block linking [lib/segment/src/index/hnsw_index/hnsw/build/additional_links.rs:114-150]().
- **Block Seeds**: Reuses previous index links where available via `BlockSeeds` [lib/segment/src/index/hnsw_index/hnsw/build/additional_links.rs:152-153]().

**Sources**: [lib/segment/src/index/hnsw_index/hnsw/build/additional_links.rs:40-153]()

---

## Search Algorithms

Qdrant provides multiple search variants implemented over the `GraphLayersBase` trait and `GraphLayersBatched` for batched I/O.

### Standard HNSW Search (`search_on_level`)
Implements the greedy beam search from the original HNSW paper:
1. Initialized with entry points or level seeds via `SearchContext` [lib/segment/src/index/hnsw_index/graph_layers.rs:122-123]().
2. Greedily explores unvisited candidate neighbors using `FilteredScorer` [lib/segment/src/index/hnsw_index/graph_layers.rs:128-148]().
3. Terminates when candidate scores fall below the queue's lower bound (`search_context.lower_bound()`) [lib/segment/src/index/hnsw_index/graph_layers.rs:131-133]().

### ACORN-1 Algorithm (`search_on_level_acorn`)
Designed for high-selectivity filtered queries where standard HNSW traversal gets trapped in disconnected components:
- **2-Hop Exploration**: Explores both 1-hop and 2-hop neighbors to bypass filtered-out points [lib/segment/src/index/hnsw_index/graph_layers.rs:162-172]().
- **Dual Visited Lists**: Utilizes separate `hop1_visited_list` and `hop2_visited_list` structures [lib/segment/src/index/hnsw_index/graph_layers.rs:169-174]().

**Sources**: [lib/segment/src/index/hnsw_index/graph_layers.rs:92-182](), [lib/segment/src/index/hnsw_index/graph_layers_batched.rs:79-147]()

---

## Subgraph Connectivity Estimation

`GraphLayersBuilder::subgraph_connectivity` estimates subgraph integrity during index construction:
1. Picks an entry point with the highest level [lib/segment/src/index/hnsw_index/graph_layers_builder.rs:131-146]().
2. Performs a Breadth-First Search (BFS) across layers [lib/segment/src/index/hnsw_index/graph_layers_builder.rs:166-186]().
3. Applies a coin-flip probability `q` (default 0.5) to simulate edge drops and calculates the fraction of reachable nodes [lib/segment/src/index/hnsw_index/graph_layers_builder.rs:109-180]().

**Sources**: [lib/segment/src/index/hnsw_index/graph_layers_builder.rs:110-186]()

---

 కూ Scoring Integration

Graph traversal interacts with `FilteredScorer` and `RawScorer` to evaluate vector distances while enforcing active filter criteria and point deletion masks [lib/segment/src/index/hnsw_index/point_scorer.rs:53-154]().

**Sources**: [lib/segment/src/index/hnsw_index/point_scorer.rs:53-154]()

---

# Page: Vector Quantization

# Vector Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/edge/src/update_only/tests.rs](lib/edge/src/update_only/tests.rs)
- [lib/quantization/benches/binary.rs](lib/quantization/benches/binary.rs)
- [lib/quantization/benches/encode.rs](lib/quantization/benches/encode.rs)
- [lib/quantization/benches/pq.rs](lib/quantization/benches/pq.rs)
- [lib/quantization/src/encoded_vectors.rs](lib/quantization/src/encoded_vectors.rs)
- [lib/quantization/src/encoded_vectors_binary.rs](lib/quantization/src/encoded_vectors_binary.rs)
- [lib/quantization/src/encoded_vectors_pq.rs](lib/quantization/src/encoded_vectors_pq.rs)
- [lib/quantization/src/encoded_vectors_tq.rs](lib/quantization/src/encoded_vectors_tq.rs)
- [lib/quantization/src/encoded_vectors_u8.rs](lib/quantization/src/encoded_vectors_u8.rs)
- [lib/quantization/tests/integration/empty_storage.rs](lib/quantization/tests/integration/empty_storage.rs)
- [lib/quantization/tests/integration/load_validation.rs](lib/quantization/tests/integration/load_validation.rs)
- [lib/quantization/tests/integration/standalone_encoders.rs](lib/quantization/tests/integration/standalone_encoders.rs)
- [lib/quantization/tests/integration/test_binary.rs](lib/quantization/tests/integration/test_binary.rs)
- [lib/quantization/tests/integration/test_binary_encodings.rs](lib/quantization/tests/integration/test_binary_encodings.rs)
- [lib/quantization/tests/integration/test_owned_storage.rs](lib/quantization/tests/integration/test_owned_storage.rs)
- [lib/quantization/tests/integration/test_pq.rs](lib/quantization/tests/integration/test_pq.rs)
- [lib/segment/src/vector_storage/quantized/update_only/mod.rs](lib/segment/src/vector_storage/quantized/update_only/mod.rs)
- [lib/segment/src/vector_storage/turbo/shared.rs](lib/segment/src/vector_storage/turbo/shared.rs)

</details>



## Purpose and Scope

Vector quantization reduces memory consumption by compressing vector data at the cost of some precision. Qdrant supports four quantization methods—Scalar, Product, Binary, and TurboQuant—each offering different tradeoffs between memory savings and accuracy. Quantized vectors are stored alongside original vectors and used during search to reduce memory bandwidth requirements, with optional rescoring using full-precision vectors to improve accuracy.

This page covers the quantization implementation, storage backends (including appendable update-only overlays), and integration with the search pipeline. For information about vector storage formats without quantization, see [Vector Storage Formats](3.1). For HNSW index acceleration using quantization, see [HNSW Index Implementation](3.2).

Sources: [lib/segment/src/vector_storage/quantized/update_only/mod.rs:1-12](), [lib/quantization/src/encoded_vectors.rs:40-60]()

## Quantization Methods

Qdrant implements quantization methods through the `EncodedVectors` trait [lib/quantization/src/encoded_vectors.rs:40-115](), which defines the interface for encoding queries and scoring points. The `QuantizedVectorStorage` enum in the segment library wraps these implementations.

### Method Comparison

| Method | Compression Ratio | Typical Use Case | Implementation Class / Trait |
|--------|------------------|------------------|------------------------------|
| Scalar | 4x | General purpose, balanced quality/compression | `EncodedVectorsU8` [lib/quantization/src/encoded_vectors_u8.rs:32-36]() |
| Product (PQ) | 8x-64x | High compression, acceptable quality loss | `EncodedVectorsPQ` [lib/quantization/src/encoded_vectors_pq.rs:35-40]() |
| Binary | 32x | Maximum compression, specific distance metrics | `EncodedVectorsBin` [lib/quantization/src/encoded_vectors_binary.rs:27-32]() |
| TurboQuant | 8x-32x | High-performance SIMD optimized quantization | `EncodedVectorsTQ` |

**Diagram: Quantization Method Selection and Code Mapping**

```mermaid
graph TB
    subgraph "lib/segment/types::QuantizationConfig"
        QConfig["QuantizationConfig"]
        Scalar["Scalar"]
        PQ["Product"]
        Binary["Binary"]
        TQ["Turbo"]
    end
    
    subgraph "lib/quantization Storage Entities"
        ScalarU8["EncodedVectorsU8<br/>lib/quantization/src/encoded_vectors_u8.rs"]
        PQPQ["EncodedVectorsPQ<br/>lib/quantization/src/encoded_vectors_pq.rs"]
        BinBin["EncodedVectorsBin<br/>lib/quantization/src/encoded_vectors_binary.rs"]
        TQTQ["EncodedVectorsTQ<br/>lib/quantization/src/encoded_vectors_tq.rs"]
    end
    
    QConfig --> Scalar
    QConfig --> PQ
    QConfig --> Binary
    QConfig --> TQ
    
    Scalar --> ScalarU8
    PQ --> PQPQ
    Binary --> BinBin
    TQ --> TQTQ
```

Sources: [lib/segment/src/types.rs](), [lib/quantization/src/encoded_vectors_u8.rs:27-36](), [lib/quantization/src/encoded_vectors_pq.rs:35-40](), [lib/quantization/src/encoded_vectors_binary.rs:27-32]()

### Scalar Quantization

Scalar quantization converts floating-point vector elements to 8-bit integers (`u8`), achieving approximately 4x compression. The `EncodedVectorsU8` type manages the quantization metadata, including `alpha` (scale) and `offset` used for linear mapping [lib/quantization/src/encoded_vectors_u8.rs:32-91]().

The encoding process in `EncodedVectorsU8::encode()` performs the following:
1. **Min/Max Discovery**: Finds the range of values in the input vectors [lib/quantization/src/encoded_vectors_u8.rs:143-159]().
2. **Quantile Adjustment**: If a `quantile` is provided, it narrows the min/max range to exclude outliers using `find_quantile_interval` [lib/quantization/src/encoded_vectors_u8.rs:20-21]().
3. **Parameter Calculation**: Calculates `alpha`, `offset`, and `multiplier` based on the distance metric [lib/quantization/src/encoded_vectors_u8.rs:85-91]().
4. **Quantization**: Maps each `f32` value to a `u8` using `(value - offset) / alpha` [lib/quantization/src/encoded_vectors_u8.rs:95-98]().

Sources: [lib/quantization/src/encoded_vectors_u8.rs:32-135](), [lib/quantization/src/encoded_vectors_u8.rs:143-159]()

### Product Quantization

Product Quantization (PQ) divides vectors into sub-vectors and encodes each using a learned codebook. This achieves high compression (8x-64x). The `EncodedVectorsPQ` type manages the sub-spaces and centroids [lib/quantization/src/encoded_vectors_pq.rs:35-53]().

The process involves:
1. **Sub-vector Division**: The vector dimension is split into sub-vectors based on `chunk_size` [lib/quantization/src/encoded_vectors_pq.rs:75-89]().
2. **Centroid Training**: K-means clustering is performed on each sub-space to create a codebook of centroids via `EncodedVectorsPQ::find_centroids` [lib/quantization/src/encoded_vectors_pq.rs:92-100]().
3. **Index Encoding**: Each sub-vector is replaced by the index of its nearest centroid in the codebook [lib/quantization/src/encoded_vectors_pq.rs:102-111]().

Sources: [lib/quantization/src/encoded_vectors_pq.rs:35-150]()

### Binary Quantization

Binary quantization converts vector elements to bits (0 or 1). It is highly optimized for SIMD operations. Qdrant's implementation in `EncodedVectorsBin` supports several optimizations, including bit-level transposition for query scoring [lib/quantization/src/encoded_vectors_binary.rs:27-75]().

**Transposition Optimization**:
Standard encoding is inefficient for scoring against binary vectors. Qdrant uses a transposition technique where scalar query bits are reorganized to allow parallel XOR operations without extracting individual bits from the stored binary vectors [lib/quantization/src/encoded_vectors_binary.rs:62-107]().

The `BitsStoreType` trait abstracts the underlying storage (e.g., `u8`, `u128`) and provides hardware-accelerated population count implementations [lib/quantization/src/encoded_vectors_binary.rs:27-32]().

Sources: [lib/quantization/src/encoded_vectors_binary.rs:27-110](), [lib/quantization/src/encoded_vectors_binary.rs:112-165]()

### TurboQuant (TQ)

TurboQuant is a high-performance quantization method that uses Hadamard rotations and optimized quantization. It supports multiple bit-widths (4, 8, 16 bits) and operates via `TurboQuantizer` [lib/segment/src/vector_storage/turbo/shared.rs:34-77]().

Key components:
1. **Rotation & Quantization**: Encodes dense vectors using `TurboQuantizer::quantize` with padding and rotation tables [lib/segment/src/vector_storage/turbo/shared.rs:101-109]().
2. **Asymmetric Scoring**: Precomputes queries using `TurboQuantizer::precompute_query` to accelerate distance calculations against encoded bytes [lib/segment/src/vector_storage/turbo/shared.rs:123-151]().

Sources: [lib/segment/src/vector_storage/turbo/shared.rs:10-77](), [lib/segment/src/vector_storage/turbo/shared.rs:118-151]()

## Storage Architecture and Appendable Overlays

Quantized vectors use specialized storage backends. The architecture separates the encoding logic (how to compress) from the storage implementation (where to put bytes). For update-only appendable segments, Binary and TurboQuant quantization support incremental appends via `UpdateOnlyQuantizedVectors` [lib/segment/src/vector_storage/quantized/update_only/mod.rs:1-12]().

**Diagram: Quantized Storage, Scoring, and Update Pipeline**

```mermaid
graph LR
    subgraph "lib/quantization"
        EV["EncodedVectors<br/>lib/quantization/src/encoded_vectors.rs"]
        EVU8["EncodedVectorsU8"]
        EVBin["EncodedVectorsBin"]
        EVPQ["EncodedVectorsPQ"]
        EVTQ["EncodedVectorsTQ"]
    end

    subgraph "lib/segment Storage"
        QVS["QuantizedVectorStorage"]
        UpdateQ["UpdateOnlyQuantizedVectors<br/>lib/segment/src/vector_storage/quantized/update_only/mod.rs"]
    end

    subgraph "lib/segment Scoring"
        QS["QuantizedQueryScorer<br/>lib/segment/src/vector_storage/quantized/quantized_query_scorer.rs"]
        QSB["QuantizedScorerBuilder<br/>lib/segment/src/vector_storage/quantized/quantized_scorer_builder.rs"]
    end

    EVU8 --> QVS
    EVBin --> QVS
    EVPQ --> QVS
    EVTQ --> QVS
    
    UpdateQ --> QVS
    QSB --> QS
    QS --"uses"--> EV
```

Sources: [lib/quantization/src/encoded_vectors.rs:40-115](), [lib/segment/src/vector_storage/quantized/update_only/mod.rs:62-77](), [lib/segment/src/vector_storage/quantized/quantized_query_scorer.rs:1-25]()

### Storage Backends

1. **QuantizedRamStorage**: Stores encoded vectors in memory.
2. **QuantizedMmapStorage**: Uses a memory-mapped file for immutable quantized data.
3. **UpdateOnlyQuantizedVectors**: Reopens an overlay on disk to append encoded rows for Binary and TurboQuant methods without requiring a full segment rebuild [lib/segment/src/vector_storage/quantized/update_only/mod.rs:1-10]().

Sources: [lib/segment/src/vector_storage/quantized/update_only/mod.rs:62-100]()

## Search and Scoring Pipeline

Quantized vectors integrate into the search pipeline via `QuantizedQueryScorer`. When a search is initiated, the system determines if a quantized index is available and constructs a `RawScorer` from it [lib/segment/src/vector_storage/quantized/quantized_scorer_builder.rs:1-50]().

### Scorer Construction

The `QuantizedScorerBuilder` is responsible for selecting the correct metric and storage combination [lib/segment/src/vector_storage/quantized/quantized_scorer_builder.rs:127-200]().

1. **Query Preprocessing**: The raw query vector is preprocessed using the metric's logic [lib/segment/src/vector_storage/quantized/quantized_query_scorer.rs:35-50]().
2. **Encoding**: The query is encoded into the same quantized space as the stored vectors using `encoded_vectors.encode_query` [lib/segment/src/vector_storage/quantized/quantized_query_scorer.rs:40-55]().

### Scoring Execution

The `QuantizedQueryScorer` executes batch scoring across points by invoking `score_points` or `score` on the underlying `EncodedVectors` implementation [lib/segment/src/vector_storage/quantized/quantized_query_scorer.rs:77-104]().

Sources: [lib/segment/src/vector_storage/quantized/quantized_query_scorer.rs:77-104](), [lib/segment/src/vector_storage/quantized/quantized_scorer_builder.rs:127-200]()

## Trade-offs and Rescoring

| Feature | Impact of Quantization |
|---------|-----------------------|
| **Memory** | Reduced by 4x to 32x. |
| **Search Speed** | Increased due to reduced I/O and SIMD-friendly scoring. |
| **Accuracy** | Reduced due to precision loss. |
| **HNSW Navigation** | Performed using quantized distances to save time. |

### Rescoring Logic
To mitigate accuracy loss, Qdrant performs **Rescoring**. The search retrieves a larger candidate set using quantized vectors, then recalculates the exact distance for the top-K results using the original full-precision vectors. This allows the system to benefit from the speed of quantized search while maintaining high precision for final results.

Sources: [lib/quantization/src/encoded_vectors.rs:40-115](), [lib/segment/src/vector_storage/quantized/quantized_query_scorer.rs:77-104]()

---

# Page: Sparse Vector Support

# Sparse Vector Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/segment/src/index/field_index/full_text_index/mutable_text_index/read_only/live_reload.rs](lib/segment/src/index/field_index/full_text_index/mutable_text_index/read_only/live_reload.rs)
- [lib/segment/src/index/field_index/geo_index/mutable_geo_index/read_only/live_reload.rs](lib/segment/src/index/field_index/geo_index/mutable_geo_index/read_only/live_reload.rs)
- [lib/segment/src/index/field_index/map_index/mutable_map_index/read_only/live_reload.rs](lib/segment/src/index/field_index/map_index/mutable_map_index/read_only/live_reload.rs)
- [lib/segment/src/index/field_index/numeric_index/mutable_numeric_index/read_only/live_reload.rs](lib/segment/src/index/field_index/numeric_index/mutable_numeric_index/read_only/live_reload.rs)
- [lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs](lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs)
- [lib/segment/src/segment/read_only/live_reload.rs](lib/segment/src/segment/read_only/live_reload.rs)
- [lib/sparse/src/index/inverted_index/inverted_index_ram.rs](lib/sparse/src/index/inverted_index/inverted_index_ram.rs)
- [lib/sparse/src/index/posting_list.rs](lib/sparse/src/index/posting_list.rs)

</details>



## Purpose and Scope

This document describes Qdrant's sparse vector functionality, including storage formats, indexing mechanisms, configuration options, and search implementation. Sparse vectors enable efficient storage and search of high-dimensional vectors where most values are zero, commonly used for text search with methods like BM25, TF-IDF, or SPLADE embeddings.

The implementation is split between the `lib/sparse` crate (core inverted index logic and posting lists) and the `lib/segment` crate (integration into the segment storage engine, telemetry, read-only structures, and index lifecycle).

Sources: [lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs:33-49](), [lib/sparse/src/index/inverted_index/inverted_index_ram.rs:29-40]()

---

## Overview

Sparse vectors in Qdrant are represented by storing only non-zero values and their corresponding indices. This representation is crucial for text retrieval tasks and hybrid search scenarios where lexical matching complements semantic search.

**Key Features:**
- **Inverted Index Architecture**: Uses posting lists to map dimensions to point IDs and weights.
- **Compression**: Supports bitpacking and half-precision (`f16`) storage to reduce memory footprint.
- **Search Pruning**: Implements WAND-like pruning to skip non-competitive candidates using pre-computed max weights.
- **Flexible Storage**: Supports In-Memory (RAM), Immutable RAM, and Memory-Mapped (Mmap) backends, alongside read-only variants (`ReadOnlySparseVectorIndex`).
- **Hybrid Search**: Integrates with dense vectors via fusion mechanisms.

```mermaid
graph TB
    subgraph "SparseVectorDataFlow"
        API["API Layer REST gRPC"]
        Segment["Segment segment.rs"]
        SparseIndex["SparseVectorIndex sparse_vector_index.rs"]
        InvertedIndex["InvertedIndex Trait mod.rs"]
    end
    
    subgraph "ImplementationVariants"
        RAM["InvertedIndexRam inverted_index_ram.rs"]
        Mmap["InvertedIndexCompressedMmap inverted_index_compressed_mmap.rs"]
        ImmRAM["InvertedIndexCompressedImmutableRam inverted_index_compressed_immutable_ram.rs"]
        RO["ReadOnlySparseVectorIndex mod.rs"]
    end
    
    API --> Segment
    Segment --> SparseIndex
    SparseIndex --> InvertedIndex
    InvertedIndex --> RAM
    InvertedIndex --> Mmap
    InvertedIndex --> ImmRAM
    SparseIndex --> RO
```

**Diagram: Sparse Vector System Architecture**

Sources: [lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs:40-49](), [lib/sparse/src/index/inverted_index/inverted_index_ram.rs:31-40]()

---

## Sparse Vector Representation

### Internal Data Structures

The core representation uses parallel vectors for indices and values. Qdrant distinguishes between external dimension IDs and internal segment-specific offsets.

| Structure | File | Description |
|-----------|------|-------------|
| `SparseVector` | [lib/sparse/src/common/sparse_vector.rs:14-17]() | Public representation using external dimension indices. |
| `RemappedSparseVector` | [lib/sparse/src/common/sparse_vector.rs:37-42]() | Internal representation using segment-local IDs. |
| `ReadOnlySparseVectorIndex` | [lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs:40-49]() | Read-only wrapper parameterizing storage `S` and inverted index `TInvertedIndex`. |

### Posting List Operations
The fundamental unit of the sparse index is the `PostingList` [lib/sparse/src/index/posting_list.rs:11-15](). It maintains elements ordered by record ID, allowing fast binary search (`PostingList::contains`) and sequential fast-paths for upserts [lib/sparse/src/index/posting_list.rs:36-44](), [lib/sparse/src/index/posting_list.rs:67-83]().

Sources: [lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs:40-49](), [lib/sparse/src/index/inverted_index/inverted_index_ram.rs:31-40](), [lib/sparse/src/index/posting_list.rs:11-44]()

---

## Inverted Index Implementation

### Posting Lists and Pruning Weights
Each entry in a posting list is represented by `PostingElementEx`, which includes a record ID, weight, and `max_next_weight` [lib/sparse/src/index/posting_list.rs:12-15](). The `max_next_weight` propagates updates to the left to assist WAND-like pruning [lib/sparse/src/index/posting_list.rs:122-146]().

### Inverted Index Variants

Qdrant provides several implementations of the `InvertedIndex` trait:

| Variant | Type | Persistence | Description |
|---------|------|-------------|-------------|
| `InvertedIndexRam` | Mutable | RAM | Supports `upsert`, `remove`, and dynamic index building (`build_mutable_ram`) [lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs:156-169](), [lib/sparse/src/index/inverted_index/inverted_index_ram.rs:105-126]() |
| `InvertedIndexCompressedMmap` | Immutable | Disk | Optimized for large indices using memory mapping and compression. |
| `InvertedIndexCompressedImmutableRam` | Immutable | RAM | Static index held in memory using compressed format. |

```mermaid
graph TD
    subgraph "InvertedIndexHierarchy"
        Trait["InvertedIndex Trait"]
        
        subgraph "RAMVariants"
            RAM["InvertedIndexRam Mutable"]
            ImmRAM["InvertedIndexCompressedImmutableRam Immutable"]
        end
        
        subgraph "DiskVariants"
            CMmap["InvertedIndexCompressedMmap DiskMmap"]
        end
        
        Trait --> RAM
        Trait --> ImmRAM
        Trait --> CMmap
    end
```

**Diagram: Inverted Index Implementation Hierarchy**

Sources: [lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs:156-169](), [lib/sparse/src/index/inverted_index/inverted_index_ram.rs:31-42](), [lib/sparse/src/index/posting_list.rs:11-15]()

---

## Search and Scoring

### Search Context and Execution
The search context coordinates multiple posting list iterators. For `InvertedIndexRam`, batch retrieval is supported via `get_batch` and `posting_list_len_batch` [lib/sparse/src/index/inverted_index/inverted_index_ram.rs:69-94]().

```mermaid
sequenceDiagram
    participant SVI as ReadOnlySparseVectorIndex
    participant II as InvertedIndexRam
    participant PL as PostingList
    
    SVI->>II: get_batch(ids, arena, callback)
    loop For each dimension ID
        II->>PL: get(id)
        PL-->>II: PostingList reference
        II->>SVI: callback(user_data, iter)
    end
```

**Diagram: Batch Search Retrieval Flow**

Sources: [lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs:120-146](), [lib/sparse/src/index/inverted_index/inverted_index_ram.rs:69-79]()

---

## Configuration and Integration

### Read-Only and Live Reload Architecture
Read-only segments and sparse vector indexes use `ReadOnlySparseVectorIndex::open` to load persisted indices and verify storage versions (`TInvertedIndex::Version::load_universal`) [lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs:80-104](). Live reloading coordinates updates across ID trackers, payload storage, and vector components [lib/segment/src/segment/read_only/live_reload.rs:99-160]().

Sources: [lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs:80-118](), [lib/segment/src/segment/read_only/live_reload.rs:99-160]()

---

## Technical Details

### Memory Management and Rebuilds
`InvertedIndexRam` is never persisted directly; instead, when opening read-only indexes or performing mutable building operations, it is reconstructed from the underlying vector storage (`build_mutable_ram`) [lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs:156-169](), [lib/sparse/src/index/inverted_index/inverted_index_ram.rs:42-54](). Total sparse vector size and vector counts are tracked dynamically to optimize memory reporting [lib/sparse/src/index/inverted_index/inverted_index_ram.rs:35-40]().

Sources: [lib/segment/src/index/sparse_index/sparse_vector_index/read_only/mod.rs:156-169](), [lib/sparse/src/index/inverted_index/inverted_index_ram.rs:35-54]()

---

# Page: GPU Acceleration

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/segment/src/index/hnsw_index/gpu/gpu_graph_builder.rs](lib/segment/src/index/hnsw_index/gpu/gpu_graph_builder.rs)
- [lib/segment/src/index/hnsw_index/gpu/gpu_heap_tests.rs](lib/segment/src/index/hnsw_index/gpu/gpu_heap_tests.rs)
- [lib/segment/src/index/hnsw_index/gpu/gpu_insert_context.rs](lib/segment/src/index/hnsw_index/gpu/gpu_insert_context.rs)
- [lib/segment/src/index/hnsw_index/gpu/gpu_level_builder.rs](lib/segment/src/index/hnsw_index/gpu/gpu_level_builder.rs)
- [lib/segment/src/index/hnsw_index/gpu/gpu_vector_storage/tests.rs](lib/segment/src/index/hnsw_index/gpu/gpu_vector_storage/tests.rs)
- [lib/segment/src/index/hnsw_index/hnsw/build.rs](lib/segment/src/index/hnsw_index/hnsw/build.rs)
- [lib/segment/src/index/hnsw_index/hnsw/build/additional_links.rs](lib/segment/src/index/hnsw_index/hnsw/build/additional_links.rs)
- [lib/segment/src/index/hnsw_index/hnsw/gpu_build.rs](lib/segment/src/index/hnsw_index/hnsw/gpu_build.rs)
- [lib/segment/src/index/hnsw_index/mod.rs](lib/segment/src/index/hnsw_index/mod.rs)

</details>



## Purpose and Scope

This document describes GPU acceleration support in Qdrant, specifically for HNSW (Hierarchical Navigable Small World) index construction. GPU acceleration significantly speeds up the process of building vector indexes by offloading computationally intensive graph construction and similarity scoring to GPU hardware using the Vulkan API.

GPU support is an optional component managed by the `gpu` crate and must be enabled at compile time via the `gpu` feature flag. When active, Qdrant attempts to use available GPU devices for HNSW graph building, with automatic fallback to CPU-based construction if the GPU is unavailable, unsuitable, or encounters an error.

Sources: `[lib/segment/src/index/hnsw_index/hnsw.rs:20-21]()`, `[lib/gpu/Cargo.toml:1-18]()`, `[lib/gpu/src/lib.rs:1-20]()`

---

## System Architecture and Device Management

### Vulkan Instance and Device Lifecycle

The GPU acceleration layer is built on top of Vulkan. The `Instance` struct manages the Vulkan API entry point, validation layers, and physical device enumeration.

```mermaid
graph TD
    subgraph "lib/gpu/src/instance.rs"
        Instance["Instance Struct<br/>(Vulkan Instance)"]
        PhysDev["PhysicalDevice<br/>(Discrete/Integrated)"]
    end

    subgraph "lib/gpu/src/device.rs"
        Device["Device Struct<br/>(Logical Device)"]
        Allocator["gpu_allocator::Allocator<br/>(Memory Management)"]
    end

    subgraph "lib/gpu/src/context.rs"
        Context["Context Struct<br/>(Command Execution)"]
        Queue["vk::Queue<br/>(Compute/Transfer)"]
    end

    Instance --> PhysDev
    PhysDev --> Device
    Device --> Allocator
    Device --> Context
    Context --> Queue
```
**GPU Hardware Abstraction Layer**

Sources: `[lib/gpu/src/instance.rs:16-59]()`, `[lib/gpu/src/device.rs:12-53]()`, `[lib/gpu/src/context.rs:18-36]`, `[lib/segment/src/index/hnsw_index/gpu/gpu_devices_manager.rs:1-20]()`

### GPU Device Acquisition

Devices are accessed via a global `RwLock` singleton. A `LockedGpuDevice` guard ensures exclusive access during index construction to prevent resource contention.

```rust
pub static GPU_DEVICES_MANAGER: RwLock<Option<GpuDevicesManager>> = RwLock::new(None);
```

Sources: `[lib/segment/src/index/hnsw_index/gpu/gpu_devices_manager.rs:10-20]()`, `[lib/segment/src/index/hnsw_index/gpu/gpu_devices_manager.rs:1-60]()`

---

## GPU-Accelerated HNSW Building

### Build Pipeline and Fallback Mechanism

The HNSW build process follows a tiered execution strategy. It first attempts to initialize GPU resources; if successful, it builds the main graph on the GPU (`upload_and_build_main_graph`). If any step fails (e.g., insufficient memory, incompatible vector type), it falls back to the standard CPU-based implementation (`build_graph_on_gpu`).

```mermaid
sequenceDiagram
    participant HNSW as "HNSWIndex::build"
    participant GBuilder as "build_hnsw_on_gpu"
    participant GContext as "GpuInsertContext"
    participant LBuilder as "build_level_on_gpu"
    participant Shader as "ShaderBuilder"

    HNSW->>GBuilder: "Start GPU Build"
    GBuilder->>GContext: "Initialize Context (Buffers/Descriptors)"
    GContext->>Shader: "Compile GLSL to SPIR-V"
    
    loop "For each HNSW Level (High to Low)"
        GBuilder->>GContext: "upload_links(current_level)"
        GBuilder->>LBuilder: "build_level_on_gpu()"
        LBuilder->>GContext: "dispatch(greedy_search/insert)"
        GContext-->>GContext: "Execute Vulkan Compute Kernels"
        GBuilder->>GContext: "download_links(current_level)"
    end

    GBuilder-->>HNSW: "Return GraphLayersBuilder"
    Note over HNSW: "If GPU fails, run CPU link_new_point()"
```
**Natural Language to Code Entity Space: GPU Build Flow**

Sources: `[lib/segment/src/index/hnsw_index/gpu/gpu_graph_builder.rs:19-101]()`, `[lib/segment/src/index/hnsw_index/gpu/gpu_level_builder.rs:12-39]()`, `[lib/segment/src/index/hnsw_index/hnsw/gpu_build.rs:29-110]()`

### GPU Insert Context and Resources

The `GpuInsertContext` manages the lifecycle of GPU-resident buffers and descriptors required for graph operations. It coordinates between `GpuVectorStorage`, `GpuLinks`, and `GpuVisitedFlags`.

| Component | File | Responsibility |
|-----------|------|----------------|
| `GpuVectorStorage` | `gpu_vector_storage/mod.rs` | Stores vectors in GPU memory (f32, f16, u8) |
| `GpuLinks` | `gpu_links.rs` | Manages the HNSW adjacency list on GPU |
| `GpuVisitedFlags` | `gpu_visited_flags.rs` | Tracks visited nodes during graph traversal kernels |
| `GpuInsertResources` | `gpu_insert_context.rs` | Manages Vulkan staging buffers and descriptor sets |

Sources: `[lib/segment/src/index/hnsw_index/gpu/gpu_insert_context.rs:31-47]()`, `[lib/segment/src/index/hnsw_index/gpu/gpu_vector_storage/mod.rs:40-52]()`

### Additional Links on GPU

In addition to the main graph, Qdrant builds payload-specific subgraphs via `build_additional_links` and `build_block_on_gpu`. When GPU support is enabled, these per-payload-block subgraphs are also constructed within segment-sized GPU buffers to maximize throughput.

Sources: `[lib/segment/src/index/hnsw_index/hnsw/build/additional_links.rs:91-166]()`, `[lib/segment/src/index/hnsw_index/hnsw/gpu_build.rs:114-142]()`

---

## Shader Implementation and Data Flow

### Shader Customization

Qdrant uses a `ShaderBuilder` to dynamically inject parameters (like `EF` or `M`) into GLSL code before compilation. This allows kernels to be optimized for specific index configurations, such as switching to linear search if `EF` is small (`MIN_POINTS_FOR_BINARY_HEAP`).

```rust
impl ShaderBuilderParameters for GpuInsertResources {
    fn shader_defines(&self) -> HashMap<String, Option<String>> {
        let mut defines = HashMap::new();
        defines.insert("EF".to_owned(), Some(self.ef.to_string()));
        if self.exact {
            defines.insert("EXACT".to_owned(), None);
        }
        if self.ef < MIN_POINTS_FOR_BINARY_HEAP {
            defines.insert("BHEAP_LINEAR".to_owned(), None);
        }
        defines
    }
}
```

Sources: `[lib/segment/src/index/hnsw_index/gpu/gpu_insert_context.rs:67-97]()`

### Batched Point Processing

To maximize GPU throughput, points are processed in batches. The `BatchedPoints` utility sorts points by their HNSW level and groups them into parallel execution units.

```mermaid
graph LR
    subgraph "Code Entities: Batching"
        BP["BatchedPoints"]
        B["Batch"]
        LP["LinkingPoint"]
    end

    subgraph "Data Flow"
        IDs["Point IDs"] --> BP
        BP -->|"sort_points_by_level"| B
        B -->|"iter_batches"| GBuilder["build_hnsw_on_gpu"]
        GBuilder -->|"dispatch"| Context["gpu::Context"]
    end
```
**Natural Language to Code Entity Space: Batching Mechanism**

Sources: `[lib/segment/src/index/hnsw_index/gpu/gpu_graph_builder.rs:42-46]()`, `[lib/segment/src/index/hnsw_index/gpu/gpu_level_builder.rs:21-31]()`

---

## Configuration and Global State

The GPU subsystem behavior is controlled by several global atomic variables and constants:

| Parameter | Default | Code Symbol | Purpose |
|-----------|---------|-------------|---------|
| Parallelism | 512 | `GPU_GROUPS_COUNT_DEFAULT` | Number of parallel points indexed simultaneously |
| Timeout | 60s | `GPU_TIMEOUT` | Maximum duration for a Vulkan compute operation |
| Visited Factor | 32 | `GPU_MAX_VISITED_FLAGS_FACTOR` | Max points sharing a single visited flag bit |
| Upload Chunk | 64 MB | `UPLOAD_CHUNK_SIZE` | Size of memory chunks for GPU vector transfer |

Sources: `[lib/segment/src/index/hnsw_index/gpu/gpu_vector_storage/mod.rs:36]()`, `[lib/segment/src/index/hnsw_index/gpu/gpu_graph_builder.rs:15()`, `[lib/segment/src/index/hnsw_index/gpu/gpu_insert_context.rs:20-25]()`

---

## Testing and Validation

The GPU implementation includes extensive tests to ensure parity with CPU results:
1. **`basic_gpu_test`**: Verifies general Vulkan instance, device, and context functionality by performing simple buffer additions. `[lib/gpu/src/basic_test.rs:21-174]()`
2. **`test_gpu_vector_storage_sq/bq`**: Validates distance calculations (Cosine, Euclid, etc.) for Scalar and Binary quantization types on GPU. `[lib/segment/src/index/hnsw_index/gpu/gpu_vector_storage/tests.rs:106-239]()`
3. **`test_gpu_hnsw_equivalency`**: Ensures that a graph built on GPU is identical to one built on CPU when the `exact` flag is enabled. `[lib/segment/src/index/hnsw_index/gpu/gpu_graph_builder.rs:170-189]()`
4. **`test_gpu_nearest_heap`**: Tests the GLSL binary heap implementation used for maintaining the `EF` nearest neighbors. `[lib/segment/src/index/hnsw_index/gpu/gpu_heap_tests.rs:52-185]()`

Sources: `[lib/gpu/src/basic_test.rs:21-174]()`, `[lib/segment/src/index/hnsw_index/gpu/gpu_graph_builder.rs:170-189]()`, `[lib/segment/src/index/hnsw_index/gpu/gpu_vector_storage/tests.rs:106-239]()`, `[lib/segment/src/index/hnsw_index/gpu/gpu_heap_tests.rs:52-185]()`

---

# Page: Universal IO and Object Storage Backends

# Universal IO and Object Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/blobstore/src/blobstore/logstore/page.rs](lib/blobstore/src/blobstore/logstore/page.rs)
- [lib/blobstore/src/blobstore/reader.rs](lib/blobstore/src/blobstore/reader.rs)
- [lib/blobstore/src/tracker/append_only.rs](lib/blobstore/src/tracker/append_only.rs)
- [lib/common/common/src/mmap/advice.rs](lib/common/common/src/mmap/advice.rs)
- [lib/common/common/src/universal_io/cached_fs/mod.rs](lib/common/common/src/universal_io/cached_fs/mod.rs)
- [lib/common/common/src/universal_io/disk_cache/cached_slice.rs](lib/common/common/src/universal_io/disk_cache/cached_slice.rs)
- [lib/common/common/src/universal_io/disk_cache/mod.rs](lib/common/common/src/universal_io/disk_cache/mod.rs)
- [lib/common/common/src/universal_io/disk_cache/tests.rs](lib/common/common/src/universal_io/disk_cache/tests.rs)
- [lib/common/common/src/universal_io/error.rs](lib/common/common/src/universal_io/error.rs)
- [lib/common/common/src/universal_io/io_uring/mod.rs](lib/common/common/src/universal_io/io_uring/mod.rs)
- [lib/common/common/src/universal_io/mmap/mod.rs](lib/common/common/src/universal_io/mmap/mod.rs)
- [lib/common/common/src/universal_io/mod.rs](lib/common/common/src/universal_io/mod.rs)
- [lib/common/common/src/universal_io/simple_disk_cache/file/init.rs](lib/common/common/src/universal_io/simple_disk_cache/file/init.rs)
- [lib/common/common/src/universal_io/simple_disk_cache/file/mod.rs](lib/common/common/src/universal_io/simple_disk_cache/file/mod.rs)
- [lib/common/common/src/universal_io/simple_disk_cache/file/read.rs](lib/common/common/src/universal_io/simple_disk_cache/file/read.rs)
- [lib/common/common/src/universal_io/simple_disk_cache/file/reopen.rs](lib/common/common/src/universal_io/simple_disk_cache/file/reopen.rs)
- [lib/common/common/src/universal_io/simple_disk_cache/tests.rs](lib/common/common/src/universal_io/simple_disk_cache/tests.rs)
- [lib/common/common/src/universal_io/traits/read.rs](lib/common/common/src/universal_io/traits/read.rs)
- [lib/common/common/src/universal_io/wrappers/read_only.rs](lib/common/common/src/universal_io/wrappers/read_only.rs)
- [lib/common/common/src/universal_io/wrappers/typed.rs](lib/common/common/src/universal_io/wrappers/typed.rs)
- [lib/common/io_bridge/src/cached/mod.rs](lib/common/io_bridge/src/cached/mod.rs)
- [lib/common/io_bridge/src/file.rs](lib/common/io_bridge/src/file.rs)
- [lib/common/io_bridge_object_store/Cargo.toml](lib/common/io_bridge_object_store/Cargo.toml)
- [lib/common/io_bridge_object_store/src/append/context/aws_tests.rs](lib/common/io_bridge_object_store/src/append/context/aws_tests.rs)
- [lib/common/io_bridge_object_store/src/append/context/mod.rs](lib/common/io_bridge_object_store/src/append/context/mod.rs)
- [lib/common/io_bridge_object_store/src/append/context/native.rs](lib/common/io_bridge_object_store/src/append/context/native.rs)
- [lib/common/io_bridge_object_store/src/append/context/native/tests.rs](lib/common/io_bridge_object_store/src/append/context/native/tests.rs)
- [lib/common/io_bridge_object_store/src/append/context/part_copy.rs](lib/common/io_bridge_object_store/src/append/context/part_copy.rs)
- [lib/common/io_bridge_object_store/src/append/context/part_copy/tests.rs](lib/common/io_bridge_object_store/src/append/context/part_copy/tests.rs)
- [lib/common/io_bridge_object_store/src/append/context/stub.rs](lib/common/io_bridge_object_store/src/append/context/stub.rs)
- [lib/common/io_bridge_object_store/src/append/mod.rs](lib/common/io_bridge_object_store/src/append/mod.rs)
- [lib/common/io_bridge_object_store/src/backends/aws.rs](lib/common/io_bridge_object_store/src/backends/aws.rs)

</details>



This document covers the technical architecture of Qdrant's `universal_io` abstraction layer, the object storage bridging components (`io_bridge` and `io_bridge_object_store`), and how vector segments interact with local and remote object storage (such as AWS S3 and Google Cloud Storage).

---

## 1. The `universal_io` Abstraction Layer

The `universal_io` module defines a unified filesystem and file handle abstraction that decouples storage consumers (such as vector indexes, segments, and payload stores) from underlying operating system primitives or remote storage implementations.

Key traits governing read operations include `UniversalRead` and `UniversalReadFs`, which provide synchronous and asynchronous batch reading, caching, and alignment handling [lib/common/common/src/universal_io/traits/read.rs:39-240]().

### Backend Implementations

*   **Memory Mapping (`mmap`)**: Provides zero-copy access via OS page tables, augmented with memory advice hints (`lib/common/common/src/mmap/advice.rs`).
*   **Asynchronous IO (`io_uring`)**: Utilizes Linux kernel asynchronous submission/completion queues for high-throughput block reads.
*   **Disk Caching (`DiskCache`, `CachedSlice`)**: Manages local disk caching of remote blocks, enabling seamless fallback between local storage and object stores.

```mermaid
graph TD
    Consumer["SegmentReadView / Index"] -->|Calls read| UniversalRead["UniversalRead trait"]
    UniversalRead --> MmapFile["MmapFile"]
    UniversalRead --> IoUringFile["IoUringFile"]
    UniversalRead --> DiskCache["DiskCache / CachedSlice"]
    
    UniversalReadFs["UniversalReadFs trait"] -->|Opens| MmapFile
    UniversalReadFs --> IoUringFile
    UniversalReadFs --> DiskCache
    
    sub5["lib/common/common/src/universal_io/traits/read.rs"] -.-> UniversalRead
    sub6["lib/common/common/src/universal_io/wrappers/read_only.rs"] -.-> ReadOnly["ReadOnly<S> wrapper"]
```
*Figure 1: Universal IO read trait hierarchy mapping to concrete backend implementations.*

Sources: `lib/common/common/src/universal_io/traits/read.rs:39-241` [lib/common/common/src/universal_io/traits/read.rs:39-240](), `lib/common/common/src/universal_io/wrappers/read_only.rs:19-211` [lib/common/common/src/universal_io/wrappers/read_only.rs:19-211]().

---

## 2. Object Store Integration: `io_bridge` & `io_bridge_object_store`

While the standard `object_store` crate provides foundational CRUD operations, Qdrant's `io_bridge_object_store` implements advanced write patterns (such as appends, chunked copies, and multipart optimizations) required for WAL logging and snapshot streaming.

### Append Strategies (`AppendContext`)

Because standard object stores do not natively support file appends, Qdrant implements three distinct strategies encapsulated within the `AppendContext` enum [lib/common/io_bridge_object_store/src/append/context/mod.rs:82-99]():

1.  **`NativeAppend`**: Used by S3-compatible stores supporting write offsets (`PutObject` with `x-amz-write-offset-bytes`), such as AWS S3 Express One Zone or MinIO AiStor [lib/common/io_bridge_object_store/src/append/context/native.rs:1-12]().
2.  **`PartCopyAppend`**: Used by standard S3 stores. Appends are performed via whole-object multipart rewrites using server-side `UploadPartCopy` requests for existing prefix blocks [lib/common/io_bridge_object_store/src/append/context/part_copy.rs:1-115]().
3.  **`ComposeAppend`**: Used for Google Cloud Storage, leveraging server-side `compose` API calls to concatenate temporary objects.

```mermaid
graph TD
    AsyncAppend["AsyncAppend::append"] --> CheckContext{{"AppendContext type"}}
    CheckContext -->|Native| Native["NativeAppend::append"]
    CheckContext -->|PartCopy| PartCopy["PartCopyAppend::append"]
    CheckContext -->|Compose| Compose["ComposeAppend::append"]
    
    Native -->|PutObject + x-amz-write-offset-bytes| S3Express["S3 Express / MinIO AiStor"]
    PartCopy -->|CreateMultipartUpload + UploadPartCopy| S3Standard["AWS S3 Standard"]
    Compose -->|GCS Compose API| GCS["Google Cloud Storage"]
    
    sub1["lib/common/io_bridge_object_store/src/append/mod.rs"] -.-> AsyncAppend
    sub2["lib/common/io_bridge_object_store/src/append/context/native.rs"] -.-> Native
    sub3["lib/common/io_bridge_object_store/src/append/context/part_copy.rs"] -.-> PartCopy
```
*Figure 2: Dispatch flow for `AsyncAppend` across cloud storage providers.*

Sources: `lib/common/io_bridge_object_store/src/append/mod.rs:24-113` [lib/common/io_bridge_object_store/src/append/mod.rs:24-113](), `lib/common/io_bridge_object_store/src/append/context/native.rs:54-82` [lib/common/io_bridge_object_store/src/append/context/native.rs:54-82](), `lib/common/io_bridge_object_store/src/append/context/part_copy.rs:116-143` [lib/common/io_bridge_object_store/src/append/context/part_copy.rs:116-143]().

---

## 3. Segment Reading from Remote Object Storage

Segments running in distributed or cloud-backed configurations read files from remote object stores via caching proxies. 

### Live Preloading and Reloading

To prevent latency spikes during segment updates or shard syncs:
*   `UniversalRead::live_preload` allows asynchronous staging of file fetches prior to activation [lib/common/common/src/universal_io/traits/read.rs:88-95]().
*   `UniversalRead::live_reload` handles growing append-only files (such as WAL logs or segment metadata) by re-statting and adjusting mapped regions [lib/common/common/src/universal_io/traits/read.rs:59-64]().
*   The `ReadOnly<S>` wrapper enforces immutability at the type level while delegating read calls to the underlying cached slice or file handler [lib/common/common/src/universal_io/wrappers/read_only.rs:19-211]().

Sources: `lib/common/common/src/universal_io/traits/read.rs:39-120` [lib/common/common/src/universal_io/traits/read.rs:39-120](), `lib/common/common/src/universal_io/wrappers/read_only.rs:19-211` [lib/common/common/src/universal_io/wrappers/read_only.rs:19-211]().

---

# Page: Payload Indexing and Filtering

# Payload Indexing and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/segment/src/data_types/index.rs](lib/segment/src/data_types/index.rs)
- [lib/segment/src/index/field_index/index_selector.rs](lib/segment/src/index/field_index/index_selector.rs)
- [lib/segment/src/index/struct_payload_index/build.rs](lib/segment/src/index/struct_payload_index/build.rs)
- [lib/segment/src/index/struct_payload_index/mod.rs](lib/segment/src/index/struct_payload_index/mod.rs)
- [lib/segment/tests/append_only_storages.rs](lib/segment/tests/append_only_storages.rs)

</details>



## Purpose and Scope

This document provides an overview of how Qdrant stores, indexes, and filters payload data attached to vector points. Payload is arbitrary JSON metadata associated with each point, and efficient filtering on payload fields is critical for combining semantic search with structured data queries.

This page covers:
- Payload storage architecture and implementations
- Index structure and lifecycle management  
- Filter types and condition evaluation
- Integration with vector search operations

For detailed information about specific field index types, see [Field Index Types](#4.1). For information about index creation strategies and storage backends, see [Index Selection and Storage Backends](#4.2). For nested arrays of objects, see [Nested Payload Indexing](#4.3). For full-text search and BM25 scoring, see [Full-Text Index and BM25 Scoring](#4.4). For text tokenization and analysis, see [Text Tokenization and Analysis](#4.5).

## Payload Storage Architecture

### Payload as JSON Metadata

Every point in Qdrant can have an associated payload - a JSON object containing arbitrary key-value pairs. This payload is stored separately from vector data and can be indexed for efficient filtering [lib/segment/src/payload_storage/payload_storage_enum.rs:19-26](), [lib/segment/src/index/field_index/mod.rs:35-49]().

Title: Payload Storage Entity Relationship
```mermaid
graph TB
    Point["Point<br/>(PointOffsetType)"]
    Vector["Vector Data<br/>(VectorInternal)"]
    Payload["Payload<br/>(serde_json::Map)"]
    PayloadStorage["PayloadStorageEnum<br/>JSON data store"]
    PayloadIndex["StructPayloadIndex<br/>Field indexes"]
    
    Point --> Vector
    Point --> Payload
    Payload --> PayloadStorage
    Payload --> PayloadIndex
    
    PayloadStorage --> InMemory["InMemoryPayloadStorage<br/>(Testing only)"]
    PayloadStorage --> MmapPayload["PayloadStorageImpl<br/>(Mmap/IoUring)"]
    
    PayloadIndex --> StructIndex["StructPayloadIndex<br/>Manages field indexes"]
    StructIndex --> FieldIndex["FieldIndex Enum<br/>(per field type)"]
```

**Sources**: [lib/segment/src/payload_storage/payload_storage_enum.rs:19-26](), [lib/segment/src/index/field_index/mod.rs:35-49](), [lib/segment/src/types.rs:33-47]()

### Storage Implementations

Qdrant provides multiple payload storage implementations optimized for different use cases. The `PayloadStorage` trait defines the interface for interacting with these backends [lib/segment/src/payload_storage/payload_storage_base.rs:1-20]().

| Storage Type | Implementation | Backing Store | Use Case |
|--------------|----------------|---------------|----------|
| **Mmap** | `PayloadStorageImpl` | Memory-mapped files | Default high-performance storage with persistence. [lib/segment/src/payload_storage/payload_storage_enum.rs:23-23]() |
| **IoUring** | `PayloadStorageImpl<IoUringFile>` | Linux io_uring | Optimized asynchronous I/O for Linux systems. [lib/segment/src/payload_storage/payload_storage_enum.rs:25-25]() |
| **In-Memory** | `InMemoryPayloadStorage` | RAM | Used primarily for testing environments. [lib/segment/src/payload_storage/payload_storage_enum.rs:21-22]() |

**Sources**: [lib/segment/src/payload_storage/payload_storage_enum.rs:48-156](), [lib/segment/src/payload_storage/payload_storage_base.rs:1-20]()

### Integration with Segments

Within each segment, payload storage and indexes work together. The `StructPayloadIndex` holds references to the storage and the `IdTracker` to resolve internal point offsets [lib/segment/src/index/struct_payload_index/mod.rs:65-84](). For small segments, a `PlainPayloadIndex` is used, which performs full scans without dedicated field indexes.

Title: Segment Payload Components
```mermaid
graph LR
    Segment["Segment"]
    IDTracker["IdTrackerEnum<br/>External ↔ Internal IDs"]
    PayloadStorage["PayloadStorageEnum<br/>JSON data"]
    PayloadIndex["PayloadIndex trait"]
    
    Segment --> IDTracker
    Segment --> PayloadStorage
    Segment --> PayloadIndex
    
    PayloadIndex -.reads.-> PayloadStorage
    PayloadIndex -.uses.-> IDTracker
    
    PayloadIndex --> StructPayloadIndex["StructPayloadIndex"]
    PayloadIndex --> PlainPayloadIndex["PlainPayloadIndex"]
```

**Sources**: [lib/segment/src/index/plain_payload_index.rs:39-44](), [lib/segment/src/index/payload_index_base.rs:162-180](), [lib/segment/src/index/struct_payload_index/mod.rs:65-84]()

## Payload Index Structure

### Index Management

`StructPayloadIndex` coordinates multiple field indexes [lib/segment/src/index/struct_payload_index/mod.rs:65-84](). It uses an `IndexesMap` (a hash map of `JsonPath` to `Vec<FieldIndex>`) to store the specific indexers for each payload field.

| Component | Role | Source |
|-----------|------|--------|
| `PayloadIndexRead` | Trait defining search operations (cardinality estimation, point querying). | [lib/segment/src/index/payload_index_base.rs:38-153]() |
| `PayloadIndex` | Trait for mutating operations (building and applying indexes). | [lib/segment/src/index/payload_index_base.rs:162-180]() |
| `PlainPayloadIndex` | A non-indexing implementation for small segments. | [lib/segment/src/index/plain_payload_index.rs:39-44]() |

**Sources**: [lib/segment/src/common/utils.rs:15-15](), [lib/segment/src/index/payload_index_base.rs:23-31]()

### FieldIndex: Per-Field Indexing

Each indexed field has one or more `FieldIndex` instances. The `FieldIndex` enum encapsulates different indexing strategies for various data types [lib/segment/src/index/field_index/index_selector.rs:39-132]().

| Index Type | Implementation | Data Types |
|------------|-----------|------------|
| Keyword | `MapIndex<String>` | Strings (Keyword) |
| Numeric | `NumericIndex<T>` | Integer, Float, Datetime |
| Geo | `GeoIndex` | Geo Points (Radius, Box) |
| Full-Text | `FullTextIndex` | Tokenized text |
| Bool | `BoolIndex` | Boolean values |

**Sources**: [lib/segment/src/index/field_index/index_selector.rs:39-132](), [lib/segment/src/index/field_index/mod.rs:8-20]()

## Filter Types and Conditions

### Filter Structure

Qdrant uses a boolean logic filter structure supporting complex queries defined in the `Filter` struct [lib/segment/src/types.rs:33-47]().

Title: Filter Logic Entity Space
```mermaid
graph TB
    Filter["Filter Struct"]
    
    Filter --> Must["must: Option&lt;Vec&lt;Condition&gt;&gt;"]
    Filter --> Should["should: Option&lt;Vec&lt;Condition&gt;&gt;"]
    Filter --> MustNot["must_not: Option&lt;Vec&lt;Condition&gt;&gt;"]
    Filter --> MinShould["min_should: Option&lt;MinShould&gt;"]
    
    Must --> Cond["Condition Enum"]
    
    Cond --> FieldCond["FieldCondition"]
    Cond --> IsEmpty["IsEmptyCondition"]
    Cond --> IsNull["IsNullCondition"]
    Cond --> HasId["HasIdCondition"]
    Cond --> HasVector["HasVectorCondition"]
    Cond --> Nested["NestedCondition"]
    Cond --> FilterCond["Condition::Filter(Filter)"]
```

**Sources**: [lib/segment/src/types.rs:33-47](), [lib/segment/src/payload_storage/query_checker.rs:29-54]()

### Condition Evaluation

Conditions are evaluated either by direct payload inspection or through optimized index lookups. For details on specific field index types, configurations, and storage backends, see [Field Index Types](#4.1) and [Index Selection and Storage Backends](#4.2).

**Sources**: [lib/segment/src/payload_storage/query_checker.rs:128-193](), [lib/segment/src/common/utils.rs:20-33]()

## Filter Execution Pipeline

### Cardinality Estimation

The query estimator calculates the expected number of points matching a filter. This is critical for query planning (e.g., deciding whether to use a payload index or a vector index first) [lib/segment/src/index/query_estimator.rs:133-154]().

Title: Cardinality Estimation Pipeline
```mermaid
graph TB
    Filter["Filter"] --> Estimator["query_estimator.rs"]
    Estimator --> CombineMust["combine_must_estimations()"]
    Estimator --> CombineShould["combine_should_estimations()"]
    Estimator --> CombineMinShould["combine_min_should_estimations()"]
    
    CombineMust --> Result["CardinalityEstimation<br/>(min, exp, max)"]
    
    Result --> Clauses["primary_clauses: Vec&lt;PrimaryCondition&gt;"]
```

**Sources**: [lib/segment/src/index/query_estimator.rs:133-154](), [lib/segment/src/index/query_estimator.rs:187-205](), [lib/segment/src/index/field_index/mod.rs:64-73]()

### Filter Context and Optimization

The `PayloadIndexRead` trait provides a `filter_context` method that returns an optimized filter container [lib/segment/src/index/payload_index_base.rs:78-82](). This object encapsulates the logic for checking points efficiently during search, often leveraging bitmasks or index-specific iterators.

**Sources**: [lib/segment/src/index/payload_index_base.rs:78-82](), [lib/segment/src/index/plain_payload_index.rs:133-144]()

---

# Page: Field Index Types

# Field Index Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/segment/Cargo.toml](lib/segment/Cargo.toml)
- [lib/segment/benches/nested_filtering.rs](lib/segment/benches/nested_filtering.rs)
- [lib/segment/src/index/field_index/field_index_base/field_index_read.rs](lib/segment/src/index/field_index/field_index_base/field_index_read.rs)
- [lib/segment/src/index/field_index/field_index_base/field_index_read_impl.rs](lib/segment/src/index/field_index/field_index_base/field_index_read_impl.rs)
- [lib/segment/src/index/field_index/field_index_base/read_only/read_ops.rs](lib/segment/src/index/field_index/field_index_base/read_only/read_ops.rs)
- [lib/segment/src/index/field_index/full_text_index/mutable_text_index/read_only/lifecycle.rs](lib/segment/src/index/field_index/full_text_index/mutable_text_index/read_only/lifecycle.rs)
- [lib/segment/src/index/field_index/full_text_index/read_only/lifecycle.rs](lib/segment/src/index/field_index/full_text_index/read_only/lifecycle.rs)
- [lib/segment/src/index/field_index/full_text_index/read_only/mod.rs](lib/segment/src/index/field_index/full_text_index/read_only/mod.rs)
- [lib/segment/src/index/field_index/geo_index/mutable_geo_index/read_only/lifecycle.rs](lib/segment/src/index/field_index/geo_index/mutable_geo_index/read_only/lifecycle.rs)
- [lib/segment/src/index/field_index/geo_index/mutable_geo_index/read_only/mod.rs](lib/segment/src/index/field_index/geo_index/mutable_geo_index/read_only/mod.rs)
- [lib/segment/src/index/field_index/geo_index/read_only/lifecycle.rs](lib/segment/src/index/field_index/geo_index/read_only/lifecycle.rs)
- [lib/segment/src/index/field_index/geo_index/read_only/mod.rs](lib/segment/src/index/field_index/geo_index/read_only/mod.rs)
- [lib/segment/src/index/field_index/map_index/mutable_map_index/read_only/lifecycle.rs](lib/segment/src/index/field_index/map_index/mutable_map_index/read_only/lifecycle.rs)
- [lib/segment/src/index/field_index/map_index/read_only/lifecycle.rs](lib/segment/src/index/field_index/map_index/read_only/lifecycle.rs)
- [lib/segment/src/index/field_index/map_index/read_only/mod.rs](lib/segment/src/index/field_index/map_index/read_only/mod.rs)
- [lib/segment/src/index/field_index/numeric_index/read_only/lifecycle.rs](lib/segment/src/index/field_index/numeric_index/read_only/lifecycle.rs)
- [lib/segment/src/index/struct_payload_index/read_view/condition_converter.rs](lib/segment/src/index/struct_payload_index/read_view/condition_converter.rs)
- [lib/segment/src/index/struct_payload_index/read_view/mod.rs](lib/segment/src/index/struct_payload_index/read_view/mod.rs)

</details>



## Purpose and Scope

This page documents the specific field index types available in Qdrant for indexing payload data. Each index type is optimized for different data types and query patterns, providing efficient filtering, cardinality estimation, and text scoring during search operations.

For information about storage backends (Mmap, Gridstore) and how indices are selected and migrated between storage types, see [Index Selection and Storage Backends](4.2). For the overall payload indexing architecture and how these indices are managed, see [Payload Indexing and Filtering](4).

## Field Index Variants

All field index types are represented by the `FieldIndex` enum for mutable/writable segments and `ReadOnlyFieldIndex` for read-only segments. They provide a unified interface via traits like `PayloadFieldIndexRead` and `ValueIndexer` for different specialized index implementations.

**FieldIndex and ReadOnlyFieldIndex Enum Structure**

```mermaid
graph TB
    subgraph "lib/segment/src/index/field_index/"
        FieldIndex["FieldIndex (enum)"]
        ReadOnlyFieldIndex["ReadOnlyFieldIndex&lt;S: UniversalReadExt&gt;<br/>lib/segment/src/index/field_index/field_index_base/read_only/read_ops.rs"]
    end
    
    FieldIndex --> IntIndex["IntIndex<br/>NumericIndex&lt;IntPayloadType, IntPayloadType&gt;"]
    FieldIndex --> DatetimeIndex["DatetimeIndex<br/>NumericIndex&lt;IntPayloadType, DateTimePayloadType&gt;"]
    FieldIndex --> FloatIndex["FloatIndex<br/>NumericIndex&lt;FloatPayloadType, FloatPayloadType&gt;"]
    FieldIndex --> UuidIndex["UuidMapIndex<br/>MapIndex&lt;UuidIntType&gt;"]
    
    FieldIndex --> IntMapIndex["IntMapIndex<br/>MapIndex&lt;i64&gt;"]
    FieldIndex --> KeywordIndex["KeywordIndex<br/>MapIndex&lt;str&gt;"]
    
    FieldIndex --> GeoIndex["GeoIndex<br/>GeoIndex"]
    FieldIndex --> FullTextIndex["FullTextIndex<br/>FullTextIndex"]
    FieldIndex --> BoolIndex["BoolIndex<br/>BoolIndex"]
    FieldIndex --> NullIndex["NullIndex<br/>NullIndex"]

    ReadOnlyFieldIndex --> RoIntIndex["IntIndex(ReadOnlyNumericFieldIndex)"]
    ReadOnlyFieldIndex --> RoKeywordIndex["KeywordIndex(ReadOnlyMapIndex)"]
    ReadOnlyFieldIndex --> RoGeoIndex["GeoIndex(ReadOnlyGeoIndex)"]
    ReadOnlyFieldIndex --> RoFullTextIndex["FullTextIndex(ReadOnlyFullTextIndex)"]
```

Sources: [lib/segment/src/index/field_index/index_selector.rs:48-129](), [lib/segment/src/index/field_index/map_index/mod.rs:35-45](), [lib/segment/src/index/field_index/field_index_base/read_only/read_ops.rs:32-48]()

## Numeric Indices

Numeric indices support range queries and ordering operations on numeric data types. They use histograms internally to enable efficient cardinality estimation.

### Index Types

| Index Variant | Underlying Type | Payload Type | Use Case |
|--------------|----------------|--------------|----------|
| `IntIndex` | `NumericIndex<i64, i64>` | 64-bit integers | Integer range queries |
| `DatetimeIndex` | `NumericIndex<i64, DateTime>` | RFC 3339 datetime | Date/time range queries |
| `FloatIndex` | `NumericIndex<f64, f64>` | 64-bit floats | Float range queries |

Sources: [lib/segment/src/index/field_index/numeric_index/mod.rs:36-42](), [lib/segment/src/index/field_index/index_selector.rs:49-93]()

### Internal Structure

Numeric indices utilize a `NumericIndexInner` enum to switch between mutable (Gridstore) and immutable (Mmap or RAM) storage variants, alongside read-only wrappers (`ReadOnlyNumericFieldIndex`) that interface with `UniversalRead`.

**NumericIndex Architecture**

```mermaid
graph TB
    subgraph "lib/segment/src/index/field_index/numeric_index/"
        NumericIndex["NumericIndex&lt;T, P&gt;"]
        ReadOnlyNumericFieldIndex["ReadOnlyNumericFieldIndex&lt;T, S&gt;"]
    end

    NumericIndex --> Inner["inner: NumericIndexInner&lt;T&gt;"]
    
    subgraph "lib/segment/src/index/field_index/numeric_index/storage.rs"
        Inner --> Mutable["Mutable(MutableNumericIndex&lt;T&gt;)"]
        Inner --> Immutable["Immutable(ImmutableNumericIndex&lt;T&gt;)"]
        Inner --> OnDisk["OnDisk(OnDiskNumericIndex&lt;T&gt;)"]
    end
    
    Mutable --> Hist["Histogram&lt;T&gt;<br/>lib/segment/src/index/field_index/histogram.rs"]
    Mutable --> BTree["BTreeMap&lt;Point&lt;T&gt;, ()&gt;<br/>Range Queries"]
```

Sources: [lib/segment/src/index/field_index/numeric_index/mod.rs:36-42](), [lib/segment/src/index/field_index/numeric_index/storage.rs:27-28](), [lib/segment/src/index/field_index/histogram.rs:29-34]()

## Map Indices

Map indices provide exact-match lookups using hash-based data structures. They are optimized for equality comparisons and faceted search operations.

### Index Types

| Index Variant | Underlying Type | Key Type | Use Case |
|--------------|----------------|----------|----------|
| `KeywordIndex` | `MapIndex<str>` | String (`EcoString`) | Exact keyword matching |
| `IntMapIndex` | `MapIndex<i64>` | Integer (`i64`) | Integer equality |
| `UuidMapIndex` | `MapIndex<u128>` | UUID (`u128`) | UUID equality |

Sources: [lib/segment/src/index/field_index/map_index/mod.rs:35-45](), [lib/segment/src/index/field_index/index_selector.rs:63-117]()

### Internal Structure

Map indices manage data through primary variants: `Mutable` (Gridstore), `Immutable` (RAM-loaded Mmap), and `OnDisk` (Served directly via Mmap). Read-only segments use `ReadOnlyMapIndex<N, S>` which supports `open_appendable` and `open_immutable` over `UniversalRead` [lib/segment/src/index/field_index/map_index/read_only/lifecycle.rs:17-20]().

**MapIndex Implementation**

```mermaid
graph TB
    subgraph "lib/segment/src/index/field_index/map_index/"
        MapIndex["MapIndex&lt;N: MapIndexKey&gt;"]
        ReadOnlyMapIndex["ReadOnlyMapIndex&lt;N, S: UniversalRead&gt;"]
    end
    
    MapIndex --> MutableMap["Mutable(MutableMapIndex&lt;N&gt;)"]
    MapIndex --> ImmutableMap["Immutable(ImmutableMapIndex&lt;N&gt;)"]
    MapIndex --> OnDiskMap["OnDisk(OnDiskMapIndex&lt;N&gt;)"]

    ReadOnlyMapIndex --> RoAppendable["Appendable(ReadOnlyAppendableMapIndex)"]
    ReadOnlyMapIndex --> RoImmutable["Immutable(ImmutableMapIndex)"]
    ReadOnlyMapIndex --> RoOnDisk["OnDisk(OnDiskMapIndex)"]
    
    MutableMap --> Map["map: AHashMap&lt;N::Owned, BTreeSet&lt;PointOffsetType&gt;&gt;"]
    OnDiskMap --> Blob["Blobstore&lt;N&gt;"]
```

Sources: [lib/segment/src/index/field_index/map_index/mod.rs:35-45](), [lib/segment/src/index/field_index/map_index/mutable_map_index.rs:16-20](), [lib/segment/src/index/field_index/map_index/read_only/lifecycle.rs:17-20]()

## Geo Index

The `GeoIndex` enables spatial queries (radius, bounding box, polygon) on geographic coordinates using geohash-based indexing.

### Internal Structure

Coordinates are converted to `GeoHash` strings (base32 encoded, up to 12 characters, packed into a `u64`). Read-only operations are handled by `ReadOnlyGeoIndex<S>` which routes through `ReadOnlyAppendableGeoIndex` or `ImmutableGeoIndex` / `OnDiskGeoIndex` [lib/segment/src/index/field_index/geo_index/read_only/mod.rs:37-44]().

**GeoIndex Architecture**

```mermaid
graph TB
    subgraph "lib/segment/src/index/field_index/geo_index/"
        GeoIndex["GeoIndex (enum)"]
        ReadOnlyGeoIndex["ReadOnlyGeoIndex&lt;S: UniversalRead&gt;"]
    end
    
    GeoIndex --> Mutable["Mutable(MutableGeoIndex)"]
    GeoIndex --> Immutable["Immutable(ImmutableGeoIndex)"]
    GeoIndex --> OnDisk["OnDisk(OnDiskGeoIndex)"]

    ReadOnlyGeoIndex --> RoMutable["Appendable(ReadOnlyAppendableGeoIndex)"]
    ReadOnlyGeoIndex --> RoImmutable["Immutable(ImmutableGeoIndex)"]
    ReadOnlyGeoIndex --> RoOnDisk["OnDisk(OnDiskGeoIndex)"]
    
    subgraph "lib/segment/src/index/field_index/geo_hash.rs"
        GeoHash["GeoHash (u64)"]
    end
    
    Mutable -.uses.-> GeoHash
    RoMutable -.uses.-> GeoHash
```

Sources: [lib/segment/src/index/field_index/geo_index/mod.rs:34-41](), [lib/segment/src/index/field_index/geo_hash.rs:33-34](), [lib/segment/src/index/field_index/geo_index/read_only/mod.rs:37-44]()

## Full-Text Index

The `FullTextIndex` supports tokenized text search with configurable tokenization and inverted index analysis. Read-only segments use `ReadOnlyFullTextIndex<S>` which manages `Appendable`, `Immutable`, and `OnDisk` storage placements without mutation capabilities [lib/segment/src/index/field_index/full_text_index/read_only/mod.rs:38-45]().

**FullTextIndex Architecture**

```mermaid
graph TB
    subgraph "lib/segment/src/index/field_index/full_text_index/"
        FullTextIndex["FullTextIndex (enum)"]
        ReadOnlyFullTextIndex["ReadOnlyFullTextIndex&lt;S: UniversalRead&gt;"]
    end
    
    FullTextIndex --> InvertedIndex["InvertedIndex (trait)"]
    ReadOnlyFullTextIndex --> RoAppendable["Appendable(ReadOnlyAppendableFullTextIndex)"]
    ReadOnlyFullTextIndex --> RoImmutable["Immutable(ImmutableFullTextIndex)"]
    ReadOnlyFullTextIndex --> RoOnDisk["OnDisk(OnDiskFullTextIndex)"]
    
    subgraph "lib/segment/src/index/field_index/full_text_index/inverted_index/"
        InvertedIndex --> MutableInv["MutableInvertedIndex"]
        InvertedIndex --> ImmutableInv["ImmutableInvertedIndex"]
        InvertedIndex --> OnDiskInv["OnDiskInvertedIndex"]
    end
    
    subgraph "lib/segment/src/index/field_index/full_text_index/tokenizers/"
        Tokenizer["Tokenizer (trait)"]
    end
    
    FullTextIndex --> Tokenizer
    RoAppendable -.rebuilds via.-> MutableInv
```

Sources: [lib/segment/src/index/field_index/full_text_index/inverted_index/mod.rs:177-228](), [lib/segment/src/index/field_index/full_text_index/inverted_index/immutable_inverted_index.rs:43-48](), [lib/segment/src/index/field_index/full_text_index/read_only/mod.rs:38-45]()

## Boolean and Null Indices

### Boolean Index
The `BoolIndex` provides efficient filtering for boolean fields using bitsets (Roaring bitmaps).
- **Implementation**: Uses `MutableBoolIndex` for appendable segments and `ImmutableBoolIndex` for optimized read-only segments.
- **Efficiency**: Directly accesses `trues_flags` and `falses_flags` for rapid filtering.

Sources: [lib/segment/src/index/field_index/bool_index/mod.rs:26-29](), [lib/segment/src/index/field_index/bool_index/mod.rs:63-79]()

### Null Index
The `NullIndex` tracks which points have `null` or missing values for a specific field, supporting `IsEmpty` filters.
- **Selection**: Created by the `IndexSelector` when a `NullIndex` is requested or to support existence checks.

Sources: [lib/segment/src/index/field_index/index_selector.rs:119-121](), [lib/segment/src/index/field_index/null_index/mod.rs]()

## Common Index Interfaces

### PayloadFieldIndexRead Trait
Defines the core interface for filtering and cardinality estimation, implemented by both `FieldIndex` and `ReadOnlyFieldIndex` [lib/segment/src/index/field_index/field_index_base/read_only/read_ops.rs:32-48]().
- `filter`: Returns an iterator over points matching a `FieldCondition`.
- `estimate_cardinality`: Provides an estimate of matching points for query optimization.

Sources: [lib/segment/src/index/field_index/mod.rs:56-68](), [lib/segment/src/index/field_index/field_index_base/read_only/read_ops.rs:32-48]()

### ValueIndexer Trait
Defines how values are extracted from JSON payloads and added to the index.
- `add_point`: Extracts values from a `serde_json::Value` and updates the index.
- `remove_point`: Removes all values associated with a point.

Sources: [lib/segment/src/index/field_index/mod.rs:104-128]()

## Schema to Index Type Mapping

The `IndexSelector` maps `PayloadFieldSchema` to specific `FieldIndex` variants.

| Payload Schema Type | Created Index Type | Config Parameters |
|---------------------|--------------------|-------------------|
| `Integer` | `IntIndex` or `IntMapIndex` | `range`, `lookup` |
| `Float` | `FloatIndex` | - |
| `Keyword` | `KeywordIndex` | `prefix` |
| `Datetime` | `DatetimeIndex` | - |
| `Geo` | `GeoIndex` | - |
| `Text` | `FullTextIndex` | `TextIndexParams` |
| `Bool` | `BoolIndex` | - |
| `Uuid` | `UuidMapIndex` | - |

Sources: [lib/segment/src/index/field_index/index_selector.rs:48-129](), [lib/segment/src/data_types/index.rs:68-101]()

---

# Page: Index Selection and Storage Backends

# Index Selection and Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/collection/payload_index_schema.rs](lib/collection/src/collection/payload_index_schema.rs)
- [lib/collection/src/collection/point_ops.rs](lib/collection/src/collection/point_ops.rs)
- [lib/segment/src/common/flags/read_only_compact_flags.rs](lib/segment/src/common/flags/read_only_compact_flags.rs)
- [lib/segment/src/common/flags/read_only_flags.rs](lib/segment/src/common/flags/read_only_flags.rs)
- [lib/segment/src/common/flags/read_only_roaring_flags.rs](lib/segment/src/common/flags/read_only_roaring_flags.rs)
- [lib/segment/src/data_types/index.rs](lib/segment/src/data_types/index.rs)
- [lib/segment/src/index/field_index/bool_index/read_only_bool_index/lifecycle.rs](lib/segment/src/index/field_index/bool_index/read_only_bool_index/lifecycle.rs)
- [lib/segment/src/index/field_index/bool_index/read_only_bool_index/live_reload.rs](lib/segment/src/index/field_index/bool_index/read_only_bool_index/live_reload.rs)
- [lib/segment/src/index/field_index/bool_index/read_only_bool_index/mod.rs](lib/segment/src/index/field_index/bool_index/read_only_bool_index/mod.rs)
- [lib/segment/src/index/field_index/field_index_base/read_only/lifecycle.rs](lib/segment/src/index/field_index/field_index_base/read_only/lifecycle.rs)
- [lib/segment/src/index/field_index/index_selector.rs](lib/segment/src/index/field_index/index_selector.rs)
- [lib/segment/src/index/struct_payload_index/build.rs](lib/segment/src/index/struct_payload_index/build.rs)
- [lib/segment/src/index/struct_payload_index/mod.rs](lib/segment/src/index/struct_payload_index/mod.rs)
- [lib/segment/tests/append_only_storages.rs](lib/segment/tests/append_only_storages.rs)
- [lib/storage/src/content_manager/consensus_state_machine/state/plan.rs](lib/storage/src/content_manager/consensus_state_machine/state/plan.rs)
- [lib/storage/src/content_manager/consensus_state_machine/tests/ops.rs](lib/storage/src/content_manager/consensus_state_machine/tests/ops.rs)
- [lib/storage/tests/integration/payload_index_tests.rs](lib/storage/tests/integration/payload_index_tests.rs)

</details>



## Purpose and Scope

This page explains how field indexes are created and managed within Qdrant's segment architecture, including the transition from schema inference to explicit indexing. It details the various storage backends for payloads and vectors, covering implementation details for mutable, immutable, and memory-mapped (mmap) options, as well as live-reload and read-only lifecycles.

For information about the specific logic of each index type (keyword, numeric, etc.), see [Field Index Types (4.1)](./4.1). For details on how these indexes are utilized during query execution, see [Filtering and Scoring (5.2)](./5.2).

---

## Field Index Lifecycle

Field indexes are managed by the `StructPayloadIndex` (or `PlainPayloadIndex` for small segments), which coordinates between the raw `PayloadStorage` and specific `FieldIndex` implementations.

### Index Creation and Selection

Qdrant requires explicit schema definitions for index creation to ensure predictability. Users provide a `PayloadFieldSchema` which is stored in `PayloadConfig` and managed via consensus or local collection updates `[lib/collection/src/collection/payload_index_schema.rs:32-75]()`.

```mermaid
flowchart TD
    Start["Collection::create_payload_index()"] --> SaveSchema["PayloadIndexSchema::write()"]
    SaveSchema --> SubmitUpdate["Collection::update_all_local()"]
    SubmitUpdate --> ApplyIndex["FieldIndexOperations::CreateIndex"]
    ApplyIndex --> CheckIncompat["drop_index_if_incompatible()"]
    CheckIncompat --> Build["IndexSelector::new_index_with_type()"]
    Build --> Result{"Index Built"}
    Result -->|Success| SaveConfig["PayloadConfig::save()"]
```

**Key Implementation Details:**
- **Compatibility Checking:** Before building, `drop_index_if_incompatible` compares the existing schema in `PayloadConfig` with the new request. If they differ, the old index files are deleted `[lib/segment/src/index/payload_index_base.rs:28-30]()`.
- **Atomic Application:** The `apply_index` method updates the `field_indexes` map and persists the new configuration to `payload_config.json` `[lib/segment/src/index/payload_index_base.rs:172-177]()`.
- **Index Selector:** `IndexSelector` chooses between `NonAppendable` (mmap-based, immutable or memory-mapped) and `Appendable` (gridstore-based) storage structures depending on the field parameters and configuration `[lib/segment/src/index/field_index/index_selector.rs:28-36]()`.
- **Plain Index Fallback:** For small segments, `PlainPayloadIndex` is used. It does not maintain field indexes and performs full scans using a `SimpleConditionChecker` `[lib/segment/src/index/plain_payload_index.rs:39-82]()`.

**Sources:** [lib/segment/src/index/payload_index_base.rs:23-31](), [lib/segment/src/index/payload_index_base.rs:162-180](), [lib/segment/src/index/plain_payload_index.rs:39-82](), [lib/segment/src/index/field_index/index_selector.rs:28-36](), [lib/collection/src/collection/payload_index_schema.rs:32-75]()

---

## Storage Backends

Qdrant utilizes different storage engines depending on the required mutability and performance characteristics.

### Payload Storage Backends

Payloads are accessed via the `PayloadStorageRead` and `PayloadStorage` traits. The `PayloadStorageEnum` acts as a dispatcher for different backends `[lib/segment/src/payload_storage/payload_storage_enum.rs:20-26]()`.

| Backend | Implementation Class | Characteristics |
| :--- | :--- | :--- |
| **In-Memory** | `InMemoryPayloadStorage` | Stores data in an `AHashMap`. Primarily used for testing `[lib/segment/src/payload_storage/in_memory_payload_storage_impl.rs:16-91]()`. |
| **Mmap** | `PayloadStorageImpl` | Uses memory-mapping. Supports `OwnedPayloadRef::Ref` for zero-copy access `[lib/segment/src/payload_storage/payload_storage_enum.rs:23-23]()`. |
| **IoUring** | `PayloadStorageImpl<IoUringFile>` | Optimized asynchronous I/O for Linux systems `[lib/segment/src/payload_storage/payload_storage_enum.rs:25-25]()`. |

**Natural Language to Code Entity Space: Payload Storage**

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        P1["JSON Data"]
        P2["Disk Persistence"]
        P3["Memory Mapping"]
        P4["Async I/O"]
    end

    subgraph "Code Entity Space"
        E1["Payload struct"]
        E2["PayloadStorageEnum"]
        E3["PayloadStorageImpl"]
        E4["InMemoryPayloadStorage"]
        E5["IoUringFile"]
    end

    P1 --> E1
    P2 --> E3
    P3 --> E3
    P4 --> E5
    E1 -.-> E2
    E3 -.-> E2
    E4 -.-> E2
    E5 -.-> E3
    
    style E2 stroke-width:4px
```

**Sources:** [lib/segment/src/payload_storage/payload_storage_enum.rs:20-26](), [lib/segment/src/payload_storage/payload_storage_base.rs:18-71](), [lib/segment/src/payload_storage/in_memory_payload_storage_impl.rs:16-46]()

---

### Vector Storage Backends

Vector storage is categorized into Dense and Sparse types, managed by `VectorIndexEnum` `[lib/segment/src/index/vector_index_base.rs:110-123]()`.

#### Sparse Vector Storage
Sparse vectors leverage inverted index implementations:
- **RAM-based:** `InvertedIndexRam` `[lib/segment/src/index/vector_index_base.rs:114-114]`.
- **Mmap-based:** `InvertedIndexCompressedMmap<T, MmapFile>` `[lib/segment/src/index/vector_index_base.rs:120-122]`.
- **Quantized:** Supports `f32`, `f16`, and `QuantizedU8` precision levels `[lib/segment/src/index/vector_index_base.rs:115-118]`.

**Natural Language to Code Entity Space: Vector Indexing**

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        V1["Vector Values"]
        V2["HNSW Graph"]
        V3["Sparse Inverted Index"]
        V4["Full Scan"]
    end

    subgraph "Code Entity Space"
        S1["VectorIndexEnum"]
        S2["HNSWIndex"]
        S3["PlainVectorIndex"]
        S4["SparseVectorIndex"]
    end

    V1 --> S1
    V2 --> S2
    V3 --> S4
    V4 --> S3
    S2 -.-> S1
    S3 -.-> S1
    S4 -.-> S1
```

**Sources:** [lib/segment/src/index/vector_index_base.rs:110-123](), [lib/segment/src/index/vector_index_base.rs:29-69]()

---

## Index Selection Logic

The system maintains an `IndexesMap` which is an `AHashMap<PayloadKeyType, Vec<FieldIndex>>`.

### Selection for Filtering
During query execution, the `check_payload` function determines if a point satisfies a `Filter`. It uses available field indexes to speed up the check when possible `[lib/segment/src/payload_storage/query_checker.rs:128-193]()`.

1. **Path Resolution:** The query identifies the `PayloadKeyType`.
2. **Index Lookup:** The system retrieves `Vec<FI>` from the `field_indexes` map `[lib/segment/src/payload_storage/query_checker.rs:134-134]`.
3. **Condition Checking:** For nested structures, `select_nested_indexes` filters relevant indexes based on the path prefix `[lib/segment/src/payload_storage/query_checker.rs:110-126]()`.

### Cardinality Estimation
`CardinalityEstimation` is used to decide whether to use a payload index or a vector index first.
- **Primary Clauses:** Indexes provide `PrimaryCondition` objects (e.g., specific IDs or field matches) `[lib/segment/src/index/field_index/mod.rs:45-49]()`.
- **Combination:** Multiple estimations are combined using `combine_must_estimations` (AND logic) or `combine_should_estimations` (OR logic using the complement rule) `[lib/segment/src/index/query_estimator.rs:133-154]`, `[lib/segment/src/index/query_estimator.rs:187-200]()`.

**Sources:** [lib/segment/src/payload_storage/query_checker.rs:128-193](), [lib/segment/src/index/field_index/mod.rs:64-73](), [lib/segment/src/index/query_estimator.rs:119-131]()

---

## Read-Only, Mmap, and Live Reload Lifecycle

For immutable segments, Qdrant uses a `ReadOnlyFieldIndex` stack that is generic over `UniversalRead` `[lib/segment/src/index/field_index/field_index_base/read_only/lifecycle.rs:58-58]()`.

- **Read Modes:** Indexes can be opened as `Appendable` (Gridstore) or `Immutable` (Mmap) via `ReadMode` resolution `[lib/segment/src/index/field_index/field_index_base/read_only/lifecycle.rs:32-61]()`.
- **Populate Strategy:** The `ReadMode::new` and `populate_override` functions determine if the index should be fully loaded into background RAM or lazily read from disk `[lib/segment/src/index/field_index/field_index_base/read_only/lifecycle.rs:42-61]()`.
- **Live Reload & Flags:** Read-only structures support `LiveReload` and `live_preload` via `ReadOnlyFlags`, which dispatches to either `ReadOnlyRoaringFlags` (dynamic mmapped files) or `ReadOnlyCompactFlags` (stored bitmask files) to handle deletions and reloads dynamically `[lib/segment/src/common/flags/read_only_flags.rs:20-81]`, `[lib/segment/src/index/field_index/bool_index/read_only_bool_index/live_reload.rs:10-46]()`.
- **Mmap Persistence:** The `flusher()` method on `PayloadStorageEnum` ensures all pending writes in mmap or io_uring backends are synced to disk `[lib/segment/src/payload_storage/payload_storage_enum.rs:211-220]()`.

**Sources:** [lib/segment/src/index/field_index/field_index_base/read_only/lifecycle.rs:32-61](), [lib/segment/src/common/flags/read_only_flags.rs:20-81](), [lib/segment/src/index/field_index/bool_index/read_only_bool_index/live_reload.rs:10-46](), [lib/segment/src/payload_storage/payload_storage_enum.rs:211-220]()

---

# Page: Nested Payload Indexing

# Nested Payload Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/segment/src/index/field_index/field_index_base/update_only/mod.rs](lib/segment/src/index/field_index/field_index_base/update_only/mod.rs)
- [lib/segment/src/index/field_index/nested_index/builder.rs](lib/segment/src/index/field_index/nested_index/builder.rs)
- [lib/segment/src/index/field_index/nested_index/element_condition_checker.rs](lib/segment/src/index/field_index/nested_index/element_condition_checker.rs)
- [lib/segment/src/index/field_index/nested_index/element_map/immutable.rs](lib/segment/src/index/field_index/nested_index/element_map/immutable.rs)
- [lib/segment/src/index/field_index/nested_index/element_map/lists.rs](lib/segment/src/index/field_index/nested_index/element_map/lists.rs)
- [lib/segment/src/index/field_index/nested_index/element_map/mod.rs](lib/segment/src/index/field_index/nested_index/element_map/mod.rs)
- [lib/segment/src/index/field_index/nested_index/element_map/mutable.rs](lib/segment/src/index/field_index/nested_index/element_map/mutable.rs)
- [lib/segment/src/index/field_index/nested_index/element_map/update_only.rs](lib/segment/src/index/field_index/nested_index/element_map/update_only.rs)
- [lib/segment/src/index/field_index/nested_index/element_points.rs](lib/segment/src/index/field_index/nested_index/element_points.rs)
- [lib/segment/src/index/field_index/nested_index/facet.rs](lib/segment/src/index/field_index/nested_index/facet.rs)
- [lib/segment/src/index/field_index/nested_index/mod.rs](lib/segment/src/index/field_index/nested_index/mod.rs)
- [lib/segment/src/index/field_index/nested_index/numeric.rs](lib/segment/src/index/field_index/nested_index/numeric.rs)
- [lib/segment/src/index/field_index/nested_index/point_runs.rs](lib/segment/src/index/field_index/nested_index/point_runs.rs)
- [lib/segment/src/index/field_index/nested_index/read_only.rs](lib/segment/src/index/field_index/nested_index/read_only.rs)
- [lib/segment/src/index/field_index/nested_index/tests.rs](lib/segment/src/index/field_index/nested_index/tests.rs)
- [lib/segment/src/index/field_index/nested_index/tests/update_only.rs](lib/segment/src/index/field_index/nested_index/tests/update_only.rs)
- [lib/segment/src/index/field_index/nested_index/update_only.rs](lib/segment/src/index/field_index/nested_index/update_only.rs)
- [lib/segment/src/index/struct_payload_index/nested.rs](lib/segment/src/index/struct_payload_index/nested.rs)
- [lib/segment/src/index/struct_payload_index/read_only/lifecycle.rs](lib/segment/src/index/struct_payload_index/read_only/lifecycle.rs)
- [lib/segment/src/index/struct_payload_index/read_view/nested.rs](lib/segment/src/index/struct_payload_index/read_view/nested.rs)

</details>



## Purpose and Scope
This document details Qdrant's nested payload indexing subsystem, which handles payload fields residing inside arrays of objects (e.g., `offers[].price`). It covers the implementation of `NestedFieldIndex`, the point-to-element mapping abstractions (`ElementMap`, `MutableElementMap`, `ImmutableElementMap`), element offset tracking, nested condition checking (`ElementConditionChecker`, `NestedElementChecker`), and specialized views for facets (`NestedFacetView`) and numeric ordering (`NestedNumericView`).

Sources:
- `lib/segment/src/index/field_index/nested_index/mod.rs:1-11`

---

## 1. Core Architecture and Concepts

A `NestedFieldIndex` wraps an underlying payload index (`NestedInnerIndex`) where values are stored under unique **element offsets** rather than point offsets [lib/segment/src/index/field_index/nested_index/mod.rs:1-6](). This structural separation preserves relationship integrity when multiple sub-objects within the same array possess matching keys.

```mermaid
graph TD
    PointStorage["PointOffsetType (Point ID)"] -->|ElementMap| ElementOffsets["ElementOffsetType (Element ID)"]
    ElementOffsets -->|NestedFieldIndex| InnerIndex["NestedInnerIndex (Keyword/Numeric/Geo)"]
    InnerIndex -->|QueryEvaluation| Results["Filtered Point IDs"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Mapping Natural Language Concept to Code Entities (`ElementMap`, `NestedFieldIndex`, `NestedInnerIndex`)*

Sources:
- `lib/segment/src/index/field_index/nested_index/mod.rs:65-141`
- `lib/segment/src/index/field_index/nested_index/element_map/mod.rs:1-12`

---

## 2. Element Mapping Subsystem (`ElementMap`)

The relationship between point offsets and element offsets is governed by `ElementMap`, an enum dispatching between mutable and immutable strategies [lib/segment/src/index/field_index/nested_index/element_map/mod.rs:121-128]().

### Element Map Variants
- **`ImmutableElementMap`**: Built once in point order. Start offsets are delta-encoded, byte-shuffled, and compressed using Zstd into `starts.zstd` [lib/segment/src/index/field_index/nested_index/element_map/immutable.rs:1-6](). Opening does not require scanning the raw index data.
- **`MutableElementMap`**: Held in RAM and persisted per point using an underlying `Blobstore` (`MmapFs`). Offsets freed by updated/deleted points are recycled via a free-list to keep offset ranges compact [lib/segment/src/index/field_index/nested_index/element_map/mutable.rs:1-12]().

```mermaid
graph TD
    ElementMapEnum["ElementMap"] --> MutableVar["ElementMap::Mutable(MutableElementMap)"]
    ElementMapEnum --> ImmutableVar["ElementMap::Immutable(ImmutableElementMap)"]
    
    MutableVar --> BlobStore["blobstore::Blobstore<StoredElements>"]
    ImmutableVar --> ZstdFile["STARTS_FILE (starts.zstd)"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: `ElementMap` Variant Dispatch and Storage Integration*

Sources:
- `lib/segment/src/index/field_index/nested_index/element_map/mod.rs:121-164`
- `lib/segment/src/index/field_index/nested_index/element_map/immutable.rs:1-49`
- `lib/segment/src/index/field_index/nested_index/element_map/mutable.rs:33-40`

---

## 3. Nested Condition Evaluation and Execution Flow

When evaluating a nested filter condition (e.g., matching points where any element in `offers` satisfies multiple field constraints), Qdrant avoids full payload parsing by utilizing `NestedElementChecker` and `ElementConditionChecker` [lib/segment/src/index/struct_payload_index/read_view/nested.rs:1-14]().

```mermaid
sequenceDiagram
    participant QueryEngine as StructPayloadIndexReadView
    participant Checker as NestedElementChecker
    participant Map as ElementMapRead
    participant InnerIndex as NestedFieldIndex

    QueryEngine->>Checker: nested_element_checker(nested_condition)
    Checker->>Map: point_elements(point_id)
    Map-->>Checker: Iterator<ElementOffsetType>
    loop For each element
        Checker->>InnerIndex: filter.check(element_offset)
        InnerIndex-->>Checker: bool (matches)
    end
    Checker-->>QueryEngine: Point Match Result
```
*Figure 3: Execution Data Flow for Nested Filters via `NestedElementChecker`*

### Key Classes for Condition Resolution
- **`NestedElementChecker`**: Iterates over element offsets belonging to a given point ID, running the compiled `OptimizedFilter` against those element offsets [lib/segment/src/index/struct_payload_index/read_view/nested.rs:38-55]().
- **`ElementConditionChecker`**: Translates input element offsets between different field indexes sharing the same nested array scope (`input_offset -> (point, position) -> own_offset`) [lib/segment/src/index/field_index/nested_index/element_condition_checker.rs:7-24]().

Sources:
- `lib/segment/src/index/struct_payload_index/read_view/nested.rs:1-64`
- `lib/segment/src/index/field_index/nested_index/element_condition_checker.rs:7-34`

---

## 4. Facets and Numeric Views

Per-element indexes expose specialized wrapper views that translate element-level operations into point-level expectations for aggregations, faceting, and sorting.

### Facets (`NestedFacetView`)
`NestedFacetView` implements the `FacetIndex` trait [lib/segment/src/index/field_index/nested_index/facet.rs:37-109](). Unlike flattened indexes, it ensures a point is counted at most once per unique facet value, regardless of how many matching elements that point contains.

### Numeric Views (`NestedNumericView`)
`NestedNumericView` implements `NumericFieldIndexRead` [lib/segment/src/index/field_index/nested_index/numeric.rs:25-43](). It bridges range queries and order-by value retrieval by streaming matching element offsets through `PointRuns` to resolve back to parent point IDs.

Sources:
- `lib/segment/src/index/field_index/nested_index/facet.rs:11-64`
- `lib/segment/src/index/field_index/nested_index/numeric.rs:14-43`

---

## 5. Subsystem Initialization and Opening

The initialization sequence for nested payload indexes is coordinated inside `StructPayloadIndex::open_nested_index` [lib/segment/src/index/struct_payload_index/nested.rs:13-60](). It concurrently resolves the storage directory, opens the corresponding `ElementMap` (`Mutable` or `Immutable`), extracts deleted element bitmasks from the `IdTrackerEnum`, and instantiates the wrapped `FieldIndex::Nested`.

Sources:
- `lib/segment/src/index/struct_payload_index/nested.rs:13-60`

---

# Page: Full-Text Index and BM25 Scoring

# Full-Text Index and BM25 Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/tests/integration/text_bm25_query_test.rs](lib/collection/tests/integration/text_bm25_query_test.rs)
- [lib/posting_list/src/iterator.rs](lib/posting_list/src/iterator.rs)
- [lib/posting_list/src/tests.rs](lib/posting_list/src/tests.rs)
- [lib/posting_list/src/visitor.rs](lib/posting_list/src/visitor.rs)
- [lib/segment/src/index/field_index/full_text_index/full_text_index_read.rs](lib/segment/src/index/field_index/full_text_index/full_text_index_read.rs)
- [lib/segment/src/index/field_index/full_text_index/immutable_text_index/lifecycle.rs](lib/segment/src/index/field_index/full_text_index/immutable_text_index/lifecycle.rs)
- [lib/segment/src/index/field_index/full_text_index/immutable_text_index/mod.rs](lib/segment/src/index/field_index/full_text_index/immutable_text_index/mod.rs)
- [lib/segment/src/index/field_index/full_text_index/immutable_text_index/read_ops.rs](lib/segment/src/index/field_index/full_text_index/immutable_text_index/read_ops.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/frequency_cursors.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/frequency_cursors.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/mod.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/mod.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/mutable_cursors.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/mutable_cursors.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/tests.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/tests.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/top_k.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/top_k.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/immutable_inverted_index.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/immutable_inverted_index.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/mod.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/mod.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/mutable_inverted_index.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/mutable_inverted_index.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/mutable_inverted_index_builder.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/mutable_inverted_index_builder.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/on_disk_inverted_index/mod.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/on_disk_inverted_index/mod.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/on_disk_inverted_index/on_disk_postings.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/on_disk_inverted_index/on_disk_postings.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/posting_list.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/posting_list.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/postings_iterator.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/postings_iterator.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/term_frequencies.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/term_frequencies.rs)
- [lib/segment/src/index/field_index/full_text_index/lifecycle.rs](lib/segment/src/index/field_index/full_text_index/lifecycle.rs)
- [lib/segment/src/index/field_index/full_text_index/mutable_text_index/inner.rs](lib/segment/src/index/field_index/full_text_index/mutable_text_index/inner.rs)
- [lib/segment/src/index/field_index/full_text_index/mutable_text_index/read_only/read_ops.rs](lib/segment/src/index/field_index/full_text_index/mutable_text_index/read_only/read_ops.rs)
- [lib/segment/src/index/field_index/full_text_index/mutable_text_index/read_ops.rs](lib/segment/src/index/field_index/full_text_index/mutable_text_index/read_ops.rs)
- [lib/segment/src/index/field_index/full_text_index/on_disk_text_index/lifecycle.rs](lib/segment/src/index/field_index/full_text_index/on_disk_text_index/lifecycle.rs)
- [lib/segment/src/index/field_index/full_text_index/on_disk_text_index/read_ops.rs](lib/segment/src/index/field_index/full_text_index/on_disk_text_index/read_ops.rs)
- [lib/segment/src/index/field_index/full_text_index/read_only/read_ops.rs](lib/segment/src/index/field_index/full_text_index/read_only/read_ops.rs)
- [lib/segment/src/index/field_index/full_text_index/read_ops.rs](lib/segment/src/index/field_index/full_text_index/read_ops.rs)

</details>



## Purpose and Scope

This document details the architecture and implementation of Qdrant’s full-text search indexing engine, posting list compression, term frequency storage, document length normalization, BM25 top-k relevance scoring with MaxScore pruning, and exact phrase matching. 

Qdrant supports three primary inverted index variants (`MutableInvertedIndex`, `ImmutableInvertedIndex`, and `OnDiskInvertedIndex`) to balance memory consumption, build performance, and disk residency across segments.

---

## 1. Inverted Index Variants

Qdrant structures full-text indices using a type hierarchy that transitions from dynamic in-memory construction to compressed, read-only memory-mapped storage.

### MutableInvertedIndex
`MutableInvertedIndex` is used during index building (`FullTextMmapIndexBuilder`) or within mutable segments [lib/segment/src/index/field_index/full_text_index/inverted_index/mutable_inverted_index.rs:16](). It stores posting lists as vectors of `PostingList`, maps string terms to `TokenId` via an in-memory `HashMap<String, TokenId>`, and maintains exact per-point token sets and lengths.

### ImmutableInvertedIndex
`ImmutableInvertedIndex` provides a read-optimized, heap-resident representation [lib/segment/src/index/field_index/full_text_index/inverted_index/immutable_inverted_index.rs:55](). It is created via `ImmutableInvertedIndex::from_mutable` when sealing a mutable index or loading into RAM. Postings are stored using immutable packed types (`ImmutablePostings::Ids` or `ImmutablePostingsWithPositions`).

### OnDiskInvertedIndex
`OnDiskInvertedIndex` is an mmap-backed, immutable inverted index that persists its data across several files in the segment directory [lib/segment/src/index/field_index/full_text_index/inverted_index/on_disk_inverted_index/mod.rs:75]():
* `postings.dat`: Packed posting lists and chunk headers.
* `vocab.dat`: Universal hash map mapping string tokens to `TokenId`.
* `point_to_tokens_count.dat`: Number of unique tokens per point.
* `point_to_doc_len.dat`: Encoded document lengths for BM25 length normalization.
* `term_frequencies.dat`: Bit-packed term frequencies per document [lib/segment/src/index/field_index/full_text_index/inverted_index/mod.rs:50]().

```mermaid
graph TD
    NL["Natural Language Query / Documents"] --> Tokenizer["Tokenizer (tokenizer.rs)"]
    Tokenizer --> MII["MutableInvertedIndex (mutable_inverted_index.rs)"]
    MII -->|"ImmutableInvertedIndex::from_mutable"| III["ImmutableInvertedIndex (immutable_inverted_index.rs)"]
    MII -->|"OnDiskInvertedIndex::create"| ODI["OnDiskInvertedIndex (on_disk_inverted_index/mod.rs)"]
    
    sub:ODI_Files["On-Disk Files"]
    ODI --> PFile["postings.dat"]
    ODI --> VFile["vocab.dat"]
    ODI --> TFFile["term_frequencies.dat"]
    ODI --> DLFile["point_to_doc_len.dat"]
```
*Sources: [lib/segment/src/index/field_index/full_text_index/inverted_index/mutable_inverted_index.rs:16-43](), [lib/segment/src/index/field_index/full_text_index/inverted_index/immutable_inverted_index.rs:55-81](), [lib/segment/src/index/field_index/full_text_index/inverted_index/on_disk_inverted_index/mod.rs:75-122]()*.

---

## 2. Posting Lists and Compression

Posting lists store the document identifiers (point offsets) containing a specific `TokenId`. To optimize memory footprint and disk seek efficiency, posting lists are organized into fixed-size chunks (`CHUNK_LEN`, typically 128 elements).

### Structure and Access
* **`PostingList`**: Manages posting data, utilizing `RoaringBitmap` or chunked compressed arrays.
* **`PostingVisitor`**: Caches the latest decompressed chunk of IDs to optimize sequential and random access [lib/posting_list/src/visitor.rs:9]().
* **`OnDiskPostings`**: Provides zero-copy access to posting lists mapped via `UniversalRead` implementations [lib/segment/src/index/field_index/full_text_index/inverted_index/on_disk_inverted_index/on_disk_postings.rs:29]().

```mermaid
graph LR
    TokenId["TokenId"] --> Header["PostingListHeader (on_disk_postings.rs)"]
    Header --> ChunkIndex["Chunks Index & Block Offsets"]
    ChunkIndex --> Visitor["PostingVisitor (visitor.rs)"]
    Visitor --> Decomp["Decompressed Chunk [PointOffsetType; CHUNK_LEN]"]
```
*Sources: [lib/posting_list/src/visitor.rs:9-48](), [lib/segment/src/index/field_index/full_text_index/inverted_index/on_disk_inverted_index/on_disk_postings.rs:25-34]()*.

---

## 3. Term Frequencies and Document Lengths

### Term Frequencies Storage (`term_frequencies.dat`)
Frequencies are stored separately from postings in `term_frequencies.dat` to allow efficient posting list iteration without faulting frequency data unless scoring [lib/segment/src/index/field_index/full_text_index/inverted_index/term_frequencies.rs:1-12](). 
* Frequencies are stored minus one (since every indexed term occurs $\ge 1$ time) [lib/segment/src/index/field_index/full_text_index/inverted_index/term_frequencies.rs:119-123]().
* Data is partitioned into blocks aligned with posting chunks and compressed using `BitPacker4x` [lib/segment/src/index/field_index/full_text_index/inverted_index/term_frequencies.rs:4-8]().

### Document Lengths Sidecar
BM25 scoring requires document length normalization. Lengths are stored in `point_to_doc_len.dat` using 16-bit encoded values via `encode_doc_len` and `decode_doc_len` [lib/segment/src/index/field_index/full_text_index/inverted_index/on_disk_inverted_index/mod.rs:53](), [lib/segment/src/index/field_index/full_text_index/inverted_index/immutable_inverted_index.rs:17]().

---

## 4. BM25 Top-K Scoring with MaxScore Pruning

Qdrant implements Okapi BM25 scoring with parameter tuning ($k_1, b$) and MaxScore pruning to skip documents that cannot enter the top-$k$ results [lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/mod.rs:32-44]().

### BM25 Formula Implementation
The score for document $D$ given query terms $T$ is computed as:

$$\text{Score}(D, Q) = \sum_{t \in Q} \text{IDF}(t) \cdot \frac{\text{TF}(t, D) \cdot (k_1 + 1)}{\text{TF}(t, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$

### Term Cursors and Scoring Loop
* **`Bm25Query`**: Holds resolved query terms, their IDF values, and average document length (`avg_doc_len`) [lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/mod.rs:171-181]().
* **`FrequencyCursors`**: Cursors over immutable/on-disk posting lists and term frequency blocks.
* **`MutableCursors`**: Cursors over mutable posting lists [lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/mutable_cursors.rs:47]().
* **`score_top_k`**: Driver function executing MaxScore pruning by sorting terms by upper bound and skipping low-contributing posting lists.

```mermaid
graph TD
    Query["Search Query & Bm25Params (mod.rs)"] --> Bm25Query["Bm25Query Struct"]
    Bm25Query --> Cursors["FrequencyCursors / MutableCursors"]
    Cursors --> MaxScore["score_top_k() with MaxScore Pruning"]
    Accept["Bm25Accept (Deletion & Filter Mask)"] --> MaxScore
    MaxScore --> Result["Vec<ScoredPointOffset> Top-K Results"]
```
*Sources: [lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/mod.rs:32-181](), [lib/segment/src/index/field_index/full_text_index/inverted_index/bm25/mutable_cursors.rs:47-85]()*.

---

## 5. Phrase Matching

Phrase matching verifies that a sequence of tokens appears contiguously in a document in the exact specified order.

### Implementation Details
* **`ParsedQuery::Phrase(Document)`**: Represents a phrase query [lib/segment/src/index/field_index/full_text_index/inverted_index/mod.rs:178]().
* **`Document::has_phrase`**: Evaluates window matches over document tokens [lib/segment/src/index/field_index/full_text_index/inverted_index/mod.rs:137-147]().
* **`ARRAY_BOUNDARY_SENTINEL` (`\x00`)**: Inserted between consecutive array elements during tokenization. This prevents phrase queries from erroneously matching across distinct array elements or object boundaries [lib/segment/src/index/field_index/full_text_index/inverted_index/mod.rs:29-34]().

```mermaid
graph LR
    QueryPhrase["ParsedQuery::Phrase(Document)"] --> CheckPhrase["Document::has_phrase()"]
    DocTokens["Document Tokens (with ARRAY_BOUNDARY_SENTINEL)"] --> CheckPhrase
    CheckPhrase --> MatchResult["Boolean Match Result"]
```
*Sources: [lib/segment/src/index/field_index/full_text_index/inverted_index/mod.rs:29-35](), [lib/segment/src/index/field_index/full_text_index/inverted_index/mod.rs:132-148](), [lib/segment/src/index/field_index/full_text_index/inverted_index/mod.rs:168-179]()*.

---

# Page: Text Tokenization and Analysis

# Text Tokenization and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/model_testing/apply/reads.rs](lib/collection/src/model_testing/apply/reads.rs)
- [lib/edge/src/bm25_embed.rs](lib/edge/src/bm25_embed.rs)
- [lib/segment/src/index/field_index/full_text_index/stop_words/mod.rs](lib/segment/src/index/field_index/full_text_index/stop_words/mod.rs)
- [lib/segment/src/index/field_index/full_text_index/tokenizers/code.rs](lib/segment/src/index/field_index/full_text_index/tokenizers/code.rs)
- [lib/segment/src/index/field_index/full_text_index/tokenizers/japanese.rs](lib/segment/src/index/field_index/full_text_index/tokenizers/japanese.rs)
- [lib/segment/src/index/field_index/full_text_index/tokenizers/mod.rs](lib/segment/src/index/field_index/full_text_index/tokenizers/mod.rs)
- [lib/segment/src/index/field_index/full_text_index/tokenizers/tokens_processor.rs](lib/segment/src/index/field_index/full_text_index/tokenizers/tokens_processor.rs)
- [lib/shard/src/query/text.rs](lib/shard/src/query/text.rs)
- [src/common/inference/bm25_inference.rs](src/common/inference/bm25_inference.rs)
- [tests/openapi/test_code_tokenizer_ranking.py](tests/openapi/test_code_tokenizer_ranking.py)

</details>



## Purpose and Scope

This document details the text tokenization and analysis architecture within Qdrant, covering tokenizer types (`WhiteSpaceTokenizer`, `WordTokenizer`, `PrefixTokenizer`, `CodeTokenizer`, `JapaneseTokenizer`, and `MultilingualTokenizer`), the processing pipeline (`TokensProcessor`), stemming, stopwords management (`StopwordsFilter`), and BM25 embedding generation across both the server (`src/common/inference/bm25_inference.rs`) and edge environments (`lib/edge/src/bm25_embed.rs`).

---

## 1. Tokenizer Types and Implementations

Qdrant supports several specialized tokenizers tailored for different text domains, text structures, and languages. All tokenizers integrate with a unified `Tokenizer` wrapper struct defined in [lib/segment/src/index/field_index/full_text_index/tokenizers/mod.rs:163-166]().

### Whitespace and Word Tokenizers
- **`WhiteSpaceTokenizer`**: Splits input text strictly on whitespace boundaries using `text.split_whitespace()`, passing individual tokens through the `TokensProcessor` pipeline [lib/segment/src/index/field_index/full_text_index/tokenizers/mod.rs:22-38]().
- **`WordTokenizer`**: Splits input text on non-alphanumeric characters (`!char::is_alphanumeric(c)`), making it suitable for general natural language processing [lib/segment/src/index/field_index/full_text_index/tokenizers/mod.rs:40-56]().

### Prefix Tokenizer
- **`PrefixTokenizer`**: Extends word-level tokenization by generating character n-grams within configured `min_token_len` and `max_token_len` bounds. During queries (`tokenize_query`), it emits only maximal ngrams without full stopword pruning to allow partial-word search matching [lib/segment/src/index/field_index/full_text_index/tokenizers/mod.rs:58-140]().

### Code Tokenizer
- **`CodeTokenizer`**: Specialized for source code identifiers. It splits on non-alphanumeric characters (and underscores) and further divides identifiers based on code casing conventions:
  - `snake_case` and `SCREAMING_CASE`: split on underscores (`_`).
  - `camelCase` and `PascalCase`: split before uppercase letters following lowercase letters or digits.
  - Digit-letter combinations (e.g., `utf8`, `sha256`) are preserved.
  - Joined lowercase identifiers are generated for ranking queries to ensure exact matches rank higher [lib/segment/src/index/field_index/full_text_index/tokenizers/code.rs:5-72]().

### Japanese Tokenizer
- **`JapaneseTokenizer`**: Utilizes the Vaporetto morphological predictor (`vaporetto::Predictor`) with an embedded BCCWJ model (`bccwj-suw_c1.0.model`) to perform token segmentation on Japanese text, forwarding resulting surface forms to the `TokensProcessor` pipeline [lib/segment/src/index/field_index/full_text_index/tokenizers/japanese.rs:27-74]().

```mermaid
graph TD
    A["RawInputText"] --> B{"TokenizerType"}
    B -->|WhiteSpace| C[WhiteSpaceTokenizer]
    B -->|Word| D[WordTokenizer]
    B -->|Prefix| E[PrefixTokenizer]
    B -->|Code| F[CodeTokenizer]
    B -->|Japanese| G[JapaneseTokenizer]
    
    C --> H[TokensProcessor]
    D --> H[TokensProcessor]
    E --> H[TokensProcessor]
    F --> H[TokensProcessor]
    G --> H[TokensProcessor]
    
    H --> I["ProcessedTokenStream"]

    subgraph "Tokenization Pipeline Code Entities"
    C -.->|"lib/segment/src/index/field_index/full_text_index/tokenizers/mod.rs:22"| H
    D -.->|"lib/segment/src/index/field_index/full_text_index/tokenizers/mod.rs:40"| H
    E -.->|"lib/segment/src/index/field_index/full_text_index/tokenizers/mod.rs:58"| H
    F -.->|"lib/segment/src/index/field_index/full_text_index/tokenizers/code.rs:32"| H
    G -.->|"lib/segment/src/index/field_index/full_text_index/tokenizers/japanese.rs:28"| H
    H -.->|"lib/segment/src/index/field_index/full_text_index/tokenizers/tokens_processor.rs:7"| I
    end
```
*Sources: [lib/segment/src/index/field_index/full_text_index/tokenizers/mod.rs:22-140](), [lib/segment/src/index/field_index/full_text_index/tokenizers/code.rs:5-72](), [lib/segment/src/index/field_index/full_text_index/tokenizers/japanese.rs:27-74](), [lib/segment/src/index/field_index/full_text_index/tokenizers/tokens_processor.rs:7-15]()*.

---

## 2. The `TokensProcessor` Pipeline

The `TokensProcessor` struct coordinates string normalization, filtering, and length constraints on individual tokens [lib/segment/src/index/field_index/full_text_index/tokenizers/tokens_processor.rs:7-15]().

### Processing Steps
1. **Empty Check**: Discards empty tokens [lib/segment/src/index/field_index/full_text_index/tokenizers/tokens_processor.rs:82-84]().
2. **ASCII Folding**: If `ascii_folding` is enabled, accented characters are converted to ASCII equivalents via `fold_to_ascii_cow` [lib/segment/src/index/field_index/full_text_index/tokenizers/tokens_processor.rs:87-89]().
3. **Lowercasing**: If `lowercase` is enabled, tokens are lowercased efficiently without allocating when strings are ASCII and already lowercase [lib/segment/src/index/field_index/full_text_index/tokenizers/tokens_processor.rs:91-94](), [lib/segment/src/index/field_index/full_text_index/tokenizers/tokens_processor.rs:129-139]().
4. **Stopwords Filtering**: Queries `StopwordsFilter` to drop common stop words [lib/segment/src/index/field_index/full_text_index/tokenizers/tokens_processor.rs:96-99]().
5. **Stemming**: Applies language-specific stemming algorithms via `Stemmer` [lib/segment/src/index/field_index/full_text_index/tokenizers/tokens_processor.rs:101-104]().
6. **Length Boundaries**: Discards tokens whose character length is outside `min_token_len` or `max_token_len` bounds [lib/segment/src/index/field_index/full_text_index/tokenizers/tokens_processor.rs:106-112]().

```mermaid
graph TD
    A["RawToken"] --> B["ASCIIFolding"]
    B --> C["LowercaseConversion"]
    C --> D["StopwordsCheck"]
    D --> E["StemmingProcess"]
    E --> F["LengthValidation"]
    F --> G["FinalProcessedToken"]

    subgraph "TokensProcessor Methods"
    B -.->|"TokensProcessor::fold_if_enabled"| C
    C -.->|"TokensProcessor::process_token_cow"| D
    D -.->|"StopwordsFilter::is_stopword"| E
    E -.->|"TokensProcessor::stem_if_enabled"| F
    F -.->|"min_token_len / max_token_len"| G
    end
```
*Sources: [lib/segment/src/index/field_index/full_text_index/tokenizers/tokens_processor.rs:7-126]()*.

---

## 3. Stemming and Stopwords Management

### StopwordsFilter Implementation
`StopwordsFilter` maintains an `AHashSet<String>` containing stopwords for 27 supported languages (Arabic, English, Japanese, Russian, etc.) or custom user-defined sets [lib/segment/src/index/field_index/full_text_index/stop_words/mod.rs:70-74](). 

To optimize memory usage and avoid repeated allocations during per-request query analysis, `StopwordsFilter::shared` maintains a static cache backed by `RwLock` and `Weak` references. This ensures filters are reused across tokenizers sharing identical configurations [lib/segment/src/index/field_index/full_text_index/stop_words/mod.rs:106-132]().

### Sources:
- [lib/segment/src/index/field_index/full_text_index/stop_words/mod.rs:1-185]()

---

## 4. BM25 Embedding in Server and Edge

BM25 scoring and sparse vector embedding are implemented uniformly across Qdrant's storage engine, server inference pipeline, and embedded edge SDK.

### Server-Side Tokenization and BM25 Queries
In `lib/shard/src/query/text.rs`, `TextScoringQuery` tokenizes raw search strings using the payload field's configured tokenizer, initializing query statistics and corpus bounds via `init_text_query_context` [lib/shard/src/query/text.rs:27-134](). Similarly, server-side inference (`Bm25` in `src/common/inference/bm25_inference.rs`) adapts REST `Bm25Config` settings into `bm25::Bm25` sparse embedding vectors [src/common/inference/bm25_inference.rs:20-53]().

### Edge-Side BM25 Library
`EdgeBm25` (`lib/edge/src/bm25_embed.rs`) provides standalone, zero-server-dependency BM25 vector embedding for edge bindings (such as Python). It accepts `EdgeBm25Config`, instantiates `Tokenizer` and `bm25::Bm25`, and produces `SparseVector` objects [lib/edge/src/bm25_embed.rs:54-175]().

```mermaid
graph TD
    A["RawQueryOrDocumentText"] --> B["Tokenizer::tokenize_ranking_query"]
    B --> C["TokensProcessor::process_token"]
    C --> D["bm25::Bm25::embed_query"]
    D --> E["SparseVectorOrVectorPersisted"]

    subgraph "BM25 Embedding Pipeline"
    B -.->|"lib/shard/src/query/text.rs:79"| C
    C -.->|"lib/segment/src/index/field_index/full_text_index/tokenizers/tokens_processor.rs:123"| D
    D -.->|"src/common/inference/bm25_inference.rs:41"| E
    D -.->|"lib/edge/src/bm25_embed.rs:163"| E
    end
```
*Sources: [lib/shard/src/query/text.rs:27-107](), [src/common/inference/bm25_inference.rs:20-53](), [lib/edge/src/bm25_embed.rs:54-175]()*.

---

# Page: Search and Query Processing

# Search and Query Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/collection_manager/segments_searcher.rs](lib/collection/src/collection_manager/segments_searcher.rs)
- [lib/edge/src/read_view/ops/search.rs](lib/edge/src/read_view/ops/search.rs)
- [lib/edge/src/read_view/ops/text.rs](lib/edge/src/read_view/ops/text.rs)
- [lib/segment/src/data_types/query_context.rs](lib/segment/src/data_types/query_context.rs)
- [lib/shard/src/query/query_context.rs](lib/shard/src/query/query_context.rs)

</details>



This page covers the high-level architecture for processing search and query operations in Qdrant, routing requests through cluster topology, preparing query contexts, filtering, scoring, and executing advanced queries. 

For detailed information on the request lifecycle, see [Query Request Flow](#5.1). For filter evaluation, scoring algorithms, and distance metrics, see [Filtering and Scoring](#5.2). For advanced features like prefetching, fusion, and recommendations, see [Advanced Query Features](#5.3). For write operations, see page 6 (Data Updates and Consistency).

## Overview and Request Pipeline

Search and query processing in Qdrant follows a multi-tier pipeline that routes API requests through the cluster dispatcher, collection manager, shard replica sets, local shards, and parallel segment searchers. Before searching segments, query contexts are initialized to gather necessary statistics (such as IDF statistics and text field statistics) across the shard [lib/segment/src/data_types/query_context.rs:18-72](), [lib/shard/src/query/query_context.rs:30-69]().

### Request Flow Architecture

Title: Search Request Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant API as "API Layer"
    participant Dispatcher as "Dispatcher"
    participant ToC as "TableOfContent"
    participant Collection as "Collection"
    participant ReplicaSet as "ShardReplicaSet"
    participant LocalShard as "LocalShard"
    participant Searcher as "SegmentsSearcher"
    participant Segment as "Segment"
    
    Client->>API: "Search Request"
    API->>Dispatcher: "Route Request"
    Dispatcher->>ToC: "Get Collection"
    ToC->>Collection: "Forward Search"
    Collection->>ReplicaSet: "core_search_batch()"
    ReplicaSet->>LocalShard: "core_search()"
    LocalShard->>Searcher: "search()"
    Searcher->>Segment: "search_batch()"
    Segment-->>Searcher: "ScoredPoint"
    Searcher-->>LocalShard: "BatchSearchResult"
    LocalShard-->>ReplicaSet: "ShardQueryResponse"
    ReplicaSet-->>Collection: "Merged Results"
    Collection-->>API: "Final Results"
    API-->>Client: "Response"
```

Sources: [lib/collection/src/collection/search.rs:55-152](), [lib/collection/src/shards/local_shard/shard_ops.rs:54-83](), [lib/collection/src/collection_manager/segments_searcher.rs:54-78]()

For a detailed trace of this flow, see [Query Request Flow](#5.1).

## Query Context and Preparation

Before executing vector or text searches across segments, Qdrant constructs a `QueryContext` to accumulate corpus-level statistics, such as document frequencies for sparse vectors (`idf-dot`) and document lengths for BM25 scoring [lib/segment/src/data_types/query_context.rs:18-72](). 

Batch requests are initialized using `init_query_context` and `init_query_context_with_stopping_flag` to validate query parameters, track cancellation flags, and aggregate statistics across all segments in parallel [lib/shard/src/query/query_context.rs:14-69]().

Sources: [lib/segment/src/data_types/query_context.rs:18-72](), [lib/shard/src/query/query_context.rs:14-69]()

## Filtering and Scoring

Payload filtering conditions are evaluated either during index traversal or post-filtering depending on the query planner and index availability. Scoring is performed using configured distance metrics (Cosine, Dot, Euclidean, Manhattan) or text scoring mechanisms like BM25 with MaxScore pruning.

Title: Filtering and Scoring Pipeline

```mermaid
graph TB
    Filter["Filter Conditions"] --> Evaluator["Filter Evaluator"]
    Evaluator --> CandidateSet["Candidate Point Set"]
    CandidateSet --> Scorer["Distance Scorer / BM25"]
    Scorer --> Aggregator["BatchResultAggregator"]
```

Sources: [lib/edge/src/read_view/ops/search.rs:107-119](), [lib/edge/src/read_view/ops/text.rs:67-76]()

For detailed documentation on filter evaluation, vector distance metrics, and scoring algorithms, see [Filtering and Scoring](#5.2).

## Advanced Query Features

Qdrant supports sophisticated retrieval patterns via the universal query API (`PlannedQuery`), enabling multi-stage search pipelines with prefetching, score fusion (Reciprocal Rank Fusion - RRF, Distribution-Based Score Fusion - DBSF), group-by operations, recommendations, discovery, and formula-based rescoring [lib/collection/src/shards/local_shard/query.rs:37-201]().

Title: Advanced Query Architecture

```mermaid
graph LR
    Query["PlannedQuery"] --> Prefetch["Prefetch Stage"]
    Prefetch --> Fusion["Fusion (RRF/DBSF)"]
    Fusion --> MainQuery["Main Query Execution"]
    MainQuery --> Rescore["Formula Rescore"]
    Rescore --> Final["Result Output"]
```

Sources: [lib/collection/src/shards/local_shard/query.rs:37-201]()

For comprehensive details on advanced query capabilities, see [Advanced Query Features](#5.3).

---

# Page: Query Request Flow

# Query Request Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/collection_manager/segments_searcher.rs](lib/collection/src/collection_manager/segments_searcher.rs)
- [lib/edge/src/read_view/ops/search.rs](lib/edge/src/read_view/ops/search.rs)
- [lib/edge/src/read_view/ops/text.rs](lib/edge/src/read_view/ops/text.rs)
- [lib/segment/src/data_types/query_context.rs](lib/segment/src/data_types/query_context.rs)
- [lib/segment/src/segment/read_view/search.rs](lib/segment/src/segment/read_view/search.rs)
- [lib/shard/src/query/query_context.rs](lib/shard/src/query/query_context.rs)

</details>



## Purpose and Scope

This document describes how search and query requests flow through Qdrant, tracing the execution pipeline from the API layer through the dispatcher, collection manager, local shard, replica sets, and down to segment search and result aggregation. 

The query flow handles vector similarity search, sparse vector search, full-text BM25 search, and advanced universal query plans.

Sources: [lib/edge/src/read_view/ops/search.rs:17-46](), [lib/edge/src/read_view/ops/text.rs:18-24]()

## Query Types and Structure

Queries in Qdrant are structured around batch requests and query contexts that pre-resolve vector names, IDF statistics, and cancellation flags.

```mermaid
graph TB
    subgraph "Query Structures"
        CSR["CoreSearchRequest<br/>shard::search::CoreSearchRequest"]
        TSR["TextSearchRequestInternal<br/>shard::query::text::TextSearchRequestInternal"]
        QC["QueryContext<br/>segment::data_types::query_context::QueryContext"]
    end
    
    subgraph "Execution Units"
        SB["search_batch<br/>EdgeReadView::search_batch"]
        TS["text_search<br/>EdgeReadView::text_search"]
        AG["BatchResultAggregator<br/>shard::search_result_aggregator::BatchResultAggregator"]
    end
    
    CSR --> SB
    TSR --> TS
    SB --> QC
    TS --> QC
    SB --> AG
    TS --> AG
```

Sources: [lib/edge/src/read_view/ops/search.rs:43-129](), [lib/edge/src/read_view/ops/text.rs:18-77](), [lib/segment/src/data_types/query_context.rs:105-130]()

## End-to-End Request Flow Architecture

The end-to-end flow bridges the API transport layer down to the low-level segment read views.

```mermaid
sequenceDiagram
    title "End-to-End Search Request Flow"
    participant Client as "Client"
    participant API as "PointsService<br/>(tonic/actix)"
    participant Dispatcher as "Dispatcher<br/>(storage)"
    participant TOC as "TableOfContent<br/>(storage)"
    participant Shard as "EdgeReadView / LocalShard<br/>(shard)"
    participant Searcher as "SegmentsSearcher<br/>(collection)"
    participant Segment as "SegmentReadView<br/>(segment)"
    
    Client->>API: "Search / Query Request"
    API->>Dispatcher: "query_batch()"
    Dispatcher->>TOC: "query_batch()"
    TOC->>Shard: "search_batch() / text_search_batch()"
    
    Note over Shard: "1. Init Query Context & IDF Stats"
    Shard->>Shard: "init_query_context_with_stopping_flag()"
    
    Note over Shard,Segment: "2. Parallel Segment Search"
    Shard->>Segment: "par_map_segments()"
    Segment->>Segment: "search_batch() / score_bm25()"
    Segment-->>Shard: "Vec<ScoredPoint>"
    
    Note over Shard: "3. Result Aggregation & Postprocessing"
    Shard->>Shard: "BatchResultAggregator::into_topk()"
    Shard-->>TOC: "Vec<Vec<ScoredPoint>>"
    TOC-->>Dispatcher: "Merged Results"
    Dispatcher-->>API: "Final Response"
    API-->>Client: "Results"
```

Sources: [lib/edge/src/read_view/ops/search.rs:43-129](), [lib/edge/src/read_view/ops/text.rs:18-77](), [lib/shard/src/query/query_context.rs:30-69]()

## Query Context Initialization and Statistics Collection

Before searching segments, Qdrant initializes a `QueryContext` structure. This context aggregates point counts, Inverse Document Frequency (`idf`) statistics, and text corpus statistics (`TextFieldStats`) across all participating segments.

- **`init_query_context_with_stopping_flag`**: Validates search parameters (such as verifying that `idf` search parameters map to vectors configured with the `idf` modifier) and seeds query term frequencies. [lib/shard/src/query/query_context.rs:30-69]()
- **`fill_query_context`**: Iterates through segments (in parallel if statistics collection is required) to fold in document counts, term frequencies, and document lengths (`total_tokens`). [lib/edge/src/read_view/ops/search.rs:136-164](), [lib/segment/src/data_types/query_context.rs:55-93]()

Sources: [lib/shard/src/query/query_context.rs:30-69](), [lib/edge/src/read_view/ops/search.rs:136-164](), [lib/segment/src/data_types/query_context.rs:55-93]()

## Shard-Level Execution and Result Aggregation

Once the query context is populated, searches are executed across segments and merged using `BatchResultAggregator`.

```mermaid
graph TB
    subgraph "Code Entity Space: Shard & Search Execution"
        SB["EdgeReadView::search_batch<br/>lib/edge/src/read_view/ops/search.rs"]
        QC["init_query_context_with_stopping_flag<br/>shard/query/query_context.rs"]
        PMS["EdgeReadView::par_map_segments<br/>lib/edge/src/read_view/ops/search.rs"]
        SBE["SegmentReadView::search_batch<br/>segment/src/segment/read_view/search.rs"]
        AGG["BatchResultAggregator<br/>shard/search_result_aggregator.rs"]
    end
    
    SB --> QC
    QC --> PMS
    PMS --> SBE
    SBE --> AGG
```

- **`search_batch`**: Groups batch requests that share common parameters to avoid redundant filter evaluations and index selection overhead. [lib/edge/src/read_view/ops/search.rs:34-46]()
- **`BatchResultAggregator`**: Collects scored points from multiple segments, updates point versions, and extracts the top-$k$ results per request. [lib/edge/src/read_view/ops/search.rs:107-121]()
- **Text Search (`text_search`)**: Evaluates BM25 scoring over text payload indices using `score_bm25` across segments, followed by score threshold cutting. [lib/edge/src/read_view/ops/text.rs:28-77]()

Sources: [lib/edge/src/read_view/ops/search.rs:34-129](), [lib/edge/src/read_view/ops/text.rs:28-77]()

## Record Retrieval and Enrichment

After vector or text similarity scoring yields internal point offsets and scores, Qdrant resolves external point IDs and fetches requested payloads and vectors.

- **`retrieve`**: Resolves external point IDs via `IdTrackerRead` and dispatches to `retrieve_resolved`. [lib/segment/src/segment/read_view/search.rs:38-63]()
- **`retrieve_at`**: Reads records directly by internal offsets (`PointAtOffset`) while validating version consistency and handling deletion markers or deferred visibility. [lib/segment/src/segment/read_view/search.rs:68-105]()
- **`retrieve_raw`**: Bypasses deserialization overhead when returning raw binary storage formats for vectors and payloads. [lib/segment/src/segment/read_view/search.rs:167-172]()

Sources: [lib/segment/src/segment/read_view/search.rs:38-172]()

## Performance Optimizations and Concurrency

- **Batch Grouping**: `group_search_batches` organizes queries so that filter evaluation and index selection happen once per group rather than once per individual request. [lib/edge/src/read_view/ops/search.rs:34-42]()
- **Parallel Segment Mapping**: Segments are searched concurrently using `par_map_segments`, distributing computational load across the shard's thread pool while respecting cancellation guards (`is_stopped`). [lib/edge/src/read_view/ops/search.rs:79-105]()

Sources: [lib/edge/src/read_view/ops/search.rs:34-105]()

---

# Page: Filtering and Scoring

# Filtering and Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/segment/Cargo.toml](lib/segment/Cargo.toml)
- [lib/segment/benches/nested_filtering.rs](lib/segment/benches/nested_filtering.rs)
- [lib/segment/src/index/condition_checker.rs](lib/segment/src/index/condition_checker.rs)
- [lib/segment/src/index/field_index/field_index_base/field_index_read.rs](lib/segment/src/index/field_index/field_index_base/field_index_read.rs)
- [lib/segment/src/index/field_index/field_index_base/field_index_read_impl.rs](lib/segment/src/index/field_index/field_index_base/field_index_read_impl.rs)
- [lib/segment/src/index/field_index/field_index_base/read_only/read_ops.rs](lib/segment/src/index/field_index/field_index_base/read_only/read_ops.rs)
- [lib/segment/src/index/hnsw_index/entry_points.rs](lib/segment/src/index/hnsw_index/entry_points.rs)
- [lib/segment/src/index/hnsw_index/point_scorer.rs](lib/segment/src/index/hnsw_index/point_scorer.rs)
- [lib/segment/src/index/struct_payload_index/read_view/condition_converter.rs](lib/segment/src/index/struct_payload_index/read_view/condition_converter.rs)
- [lib/segment/src/index/struct_payload_index/read_view/mod.rs](lib/segment/src/index/struct_payload_index/read_view/mod.rs)
- [lib/segment/tests/integration/gpu_hnsw_test.rs](lib/segment/tests/integration/gpu_hnsw_test.rs)

</details>



## Purpose and Scope

This page details the segment-level filter evaluation, query context preparation, distance metrics, scoring algorithms, and result aggregation mechanisms in Qdrant. It covers how filter conditions are mapped to optimized index condition checkers (`ConditionCheckerEnum`), how vector distance calculations are performed across different metrics, and how filtered scoring coordinates during graph searches.

Sources: [lib/segment/src/index/condition_checker.rs:41-91](), [lib/segment/src/index/struct_payload_index/read_view/condition_converter.rs:34-40]()

---

## Filter Evaluation Architecture and Condition Checking

Filters are evaluated against point payloads using condition checkers. The `StructPayloadIndexReadView::condition_converter` function transforms high-level `Condition` requests into optimized, type-specific condition checkers (`ConditionCheckerEnum`) [lib/segment/src/index/struct_payload_index/read_view/condition_converter.rs:34-40]().

Title: Condition Conversion and Evaluation Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        Condition["Condition struct (types.rs)"] --> Converter["StructPayloadIndexReadView::condition_converter"]
        Converter --> Enum["ConditionCheckerEnum (condition_checker.rs)"]
        Enum --> BoolCC["BoolConditionChecker (bool_index.rs)"]
        Enum --> RangeCC["RangeConditionChecker (numeric_index.rs)"]
        Enum --> GeoCC["GeoConditionChecker (geo_index.rs)"]
        Enum --> FullTextCC["FullTextConditionChecker (full_text_index.rs)"]
        Enum --> MapCC["MapConditionChecker (map_index.rs)"]
        Enum --> IdsCC["IdsConditionChecker (condition_converter.rs)"]
    end

    subgraph "Natural Language Space"
        NLQuery["User Filter Payload Search"] -.-> Condition
    end
```

Sources: [lib/segment/src/index/struct_payload_index/read_view/condition_converter.rs:34-100](), [lib/segment/src/index/condition_checker.rs:41-91]()

### Condition Checkers and Dispatching
The `ConditionCheckerEnum` unifies various type-specific check implementations (e.g., `BoolImmutable`, `NumericIntRoMmap`, `GeoRadiusWritable`, `FullTextRoMmap`, `MapIntRoMmap`) to provide batched and point-level checks via the `ConditionChecker` trait [lib/segment/src/index/condition_checker.rs:41-145]().
- **Field Conditions**: Handled by typed field index condition checkers supporting range queries, match queries, and geo bounding boxes.
- **HasId**: Uses `IdsConditionChecker` backed by an `AHashSet` resolved through `IdTrackerRead` [lib/segment/src/index/struct_payload_index/read_view/condition_converter.rs:80-90]().
- **HasVector**: Evaluates vector storage presence via `HasVectorConditionChecker` [lib/segment/src/index/struct_payload_index/read_view/condition_converter.rs:91-99]().
- **Nested Conditions**: Evaluates nested objects via per-element indexes (`nested_element_checker`) or falls back to payload inspection (`PayloadConditionChecker`) [lib/segment/src/index/struct_payload_index/read_view/condition_converter.rs:100-150]().

Sources: [lib/segment/src/index/condition_checker.rs:41-145](), [lib/segment/src/index/struct_payload_index/read_view/condition_converter.rs:80-150]()

---

## Cardinality Estimation and Index Selection

Before running searches or scans, Qdrant estimates condition cardinality to decide between index-driven iteration and brute-force bitmap scans.

- **`CardinalityEstimation`**: Reports `min`, `max`, and expected matching points for query planning [lib/segment/src/index/field_index/field_index_read.rs:38-46]() (see also `PayloadFieldIndexRead`).
- **Index Selection**: Payload field indexes (`PayloadFieldIndexRead::estimate_cardinality`) enable early pruning and guide whether HNSW or plain scan execution paths should be preferred.

Sources: [lib/segment/src/index/field_index/field_index_base/read_ops.rs:70-88](), [lib/segment/src/index/field_index/field_index_base/field_index_read_impl.rs:66-84]()

---

## Vector Distance Metrics and Scoring Pipelines

Vector search relies on raw scorers and metrics to compute similarity. 

Title: Vector Scoring Pipeline Execution
```mermaid
graph TD
    subgraph "Code Entity Space"
        VectorIndex["VectorIndexRead (vector_index_base.rs)"] --> RawScorer["RawScorer trait (vector_storage/mod.rs)"]
        RawScorer --> FilteredScorer["FilteredScorer (point_scorer.rs)"]
        FilteredScorer --> QueryScorer["QueryScorerBytes (query_scorer/mod.rs)"]
        QueryScorer --> Metric["Metric (spaces/metric.rs)"]
    end

    subgraph "Natural Language Space"
        SearchQuery["Vector Similarity Query"] -.-> VectorIndex
    end
```

Sources: [lib/segment/src/index/hnsw_index/point_scorer.rs:53-70](), [lib/segment/src/index/hnsw_index/point_scorer.rs:172-182]()

- **Distance Metrics**: Supports Euclidean (`EuclidMetric`), Manhattan (`ManhattanMetric`), Dot Product (`DotProductMetric`), and Cosine (`CosineMetric`) with runtime SIMD dispatch [lib/segment/src/index/hnsw_index/point_scorer.rs:22-41]().
- **`RawScorer`**: Provides batch scoring (`score_points`) and internal point comparison (`score_internal`) over vector storage [lib/segment/src/index/hnsw_index/point_scorer.rs:53-70]().

Sources: [lib/segment/src/index/hnsw_index/point_scorer.rs:22-70]()

---

## Filtered Scoring and HNSW Integration

During HNSW graph traversal or filtered search, `FilteredScorer` combines vector similarity scoring with payload filter verification.

Title: Filtered Scoring Sequence during HNSW Search
```mermaid
sequenceDiagram
    participant HNSW as HNSWIndex
    participant FS as FilteredScorer
    participant SF as ScorerFilters
    participant OF as OptimizedFilter
    participant RS as RawScorer

    HNSW->>FS: score_points(points, limit)
    loop For each point
        FS->>SF: check_vector(point_id)
        SF->>OF: check_infallible(point_id)
        OF-->>SF: matches?
        alt valid and matches
            FS->>RS: score_points([point_id], scores)
            RS-->>FS: similarity score
        else filtered out
            FS->>FS: skip
        end
    end
    FS-->>HNSW: Sorted ScoredPointOffsets
```

Sources: [lib/segment/src/index/hnsw_index/point_scorer.rs:53-140]()

- **`ScorerFilters`**: Implements `ConditionChecker` to verify deletion status (`NotDeletedChecker`) and payload filter satisfaction (`OptimizedFilter`) simultaneously [lib/segment/src/index/hnsw_index/point_scorer.rs:60-170]().
- **Batch Checking**: Utilizes `check_batched` across point candidates to optimize condition evaluation performance [lib/segment/src/index/hnsw_index/point_scorer.rs:142-170]().

Sources: [lib/segment/src/index/hnsw_index/point_scorer.rs:53-170]()

---

## Result Aggregation and Rescoring

After candidate scoring, results are aggregated, truncated by top-$k$ limits, and optionally rescored.

- **Top-K Aggregation**: Priority queues (`FixedLengthPriorityQueue` / `TopK`) maintain top results during graph traversal and segment searches.
- **Formula Rescoring**: Complex scoring formulas evaluate custom expressions against point payloads and prefetch scores using variable retrievers (`VariableRetrieverFn`) [lib/segment/src/index/field_index/field_index_base/field_index_read.rs:53-65]() to produce final rankings.

Sources: [lib/segment/src/index/field_index/field_index_base/field_index_read.rs:53-65]()

---

# Page: Advanced Query Features

# Advanced Query Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/src/rest/conversions.rs](lib/api/src/rest/conversions.rs)
- [lib/collection/src/collection/distance_matrix.rs](lib/collection/src/collection/distance_matrix.rs)
- [lib/collection/src/collection_manager/tests/test_search_aggregation.rs](lib/collection/src/collection_manager/tests/test_search_aggregation.rs)
- [lib/collection/src/grouping/group_by.rs](lib/collection/src/grouping/group_by.rs)
- [lib/collection/src/shards/conversions.rs](lib/collection/src/shards/conversions.rs)
- [lib/collection/src/shards/local_shard/scroll.rs](lib/collection/src/shards/local_shard/scroll.rs)
- [lib/collection/src/shards/resolve.rs](lib/collection/src/shards/resolve.rs)
- [lib/edge/ffi/src/types.rs](lib/edge/ffi/src/types.rs)
- [lib/edge/python/src/types/scored_point.rs](lib/edge/python/src/types/scored_point.rs)
- [lib/edge/src/read_view/ops/query.rs](lib/edge/src/read_view/ops/query.rs)
- [lib/edge/src/requests/query.rs](lib/edge/src/requests/query.rs)

</details>



This page describes advanced querying capabilities that extend beyond basic vector search operations. These features enable complex multi-stage queries, result refinement through rescoring strategies, and efficient query execution through prefetching and merge plans.

For basic search operations and filtering, see [Query Request Flow](5.1). For scoring and result aggregation fundamentals, see [Filtering and Scoring](5.2).

## Overview

Advanced query features are built on the **Universal Query API**, which provides a unified interface for composing complex search operations. The system supports:

- **Prefetching**: Execute multiple search or scroll operations in advance to gather candidate sets.
- **Merge Plans**: Combine results from multiple sources hierarchically.
- **Rescoring Strategies**: Re-rank results using different scoring methods (Fusion, RRF, MMR, Formula, etc.).
- **Multi-stage Queries**: Chain operations where each stage refines the results of previous stages.

The universal query pipeline transforms requests through several representations before execution, with each stage optimizing for the next level of execution.

Sources: [lib/collection/src/operations/universal_query/collection_query.rs:34-47](), [lib/collection/src/operations/universal_query/shard_query.rs:1-16]()

## Universal Query Type Hierarchy

The universal query system uses a pipeline of type transformations to optimize execution across collection and shard layers:

```mermaid
graph TD
    API["API Request"]
    CollectionQuery["CollectionQueryRequest"]
    ShardQuery["ShardQueryRequest"]
    PlannedQuery["PlannedQuery"]
    
    API --> CollectionQuery
    CollectionQuery --> ShardQuery
    ShardQuery --> PlannedQuery
    
    subgraph CollectionLayer["Collection Layer"]
        CollectionQuery
        ShardQuery
    end
    
    subgraph ShardLayer["Shard Layer"]
        PlannedQuery
    end
```

**Diagram: Universal Query Type Pipeline**

| Type | Location | Purpose |
|------|----------|---------|
| `VectorStruct` | [lib/api/src/rest/schema.rs:99-111]() | REST/gRPC request representation of vectors. |
| `CollectionQueryRequest` | [lib/collection/src/operations/universal_query/collection_query.rs:34-47]() | Unified representation with point IDs and nested conditions. |
| `ShardQueryRequest` | [lib/collection/src/operations/universal_query/shard_query.rs:1-16]() | Point IDs resolved into concrete vectors for shard execution. |
| `PlannedQuery` | [lib/edge/src/read_view/ops/query.rs:63-70]() | Optimized execution plan built for local segment traversal. |

Sources: [lib/api/src/rest/schema.rs:99-111](), [lib/collection/src/operations/universal_query/collection_query.rs:34-47](), [lib/collection/src/operations/universal_query/shard_query.rs:1-16](), [lib/edge/src/read_view/ops/query.rs:63-70]()

## Prefetching System

Prefetching allows executing multiple queries in advance, storing their results for later stages. This enables complex query patterns where earlier results constrain later searches.

### Implementation Details

The `Prefetch` struct [lib/edge/src/requests/query.rs:67-81]() allows defining nested sub-requests. These are resolved leaves-first. 

At the edge and collection levels, `stage_load_profile` [lib/edge/src/requests/query.rs:115-121]() computes the `LoadProfile` required for opening read-only segments to serve each query stage, tracking whether sparse indexing, text indexes, or payload variables need pre-loading.

Sources: [lib/edge/src/requests/query.rs:67-121]()

## Rescoring Strategies

Rescoring re-ranks a set of candidate results using a different scoring method. The system supports multiple rescoring strategies through the `ScoringQuery` enum.

### Rescoring Types

```mermaid
graph LR
    ScoringQuery["ScoringQuery"]
    
    Fusion["Fusion"]
    OrderBy["OrderBy"]
    Formula["Formula"]
    Sample["Sample"]
    Vector["Vector"]
    Mmr["Mmr"]
    
    ScoringQuery --> Fusion
    ScoringQuery --> OrderBy
    ScoringQuery --> Formula
    ScoringQuery --> Sample
    ScoringQuery --> Vector
    ScoringQuery --> Mmr
```

**Diagram: Rescoring Strategy Types**

The expected result order (ascending vs descending) is determined by `query_result_order` [lib/collection/src/operations/universal_query/shard_query.rs:8-16](), which inspects the `ScoringQuery` type and collection distance metrics.

Sources: [lib/collection/src/operations/universal_query/shard_query.rs:1-16](), [lib/collection/src/operations/universal_query/collection_query.rs:89-105]()

## Fusion (RRF, DBSF)

Fusion strategies combine multiple ranked lists into a single ranking.

### Reciprocal Rank Fusion (RRF)
RRF combines rankings by summing reciprocal ranks. In Qdrant, the scoring logic is implemented via `rrf_scoring` [lib/edge/src/read_view/ops/query.rs:10]().

### Distribution-Based Score Fusion (DBSF)
DBSF normalizes scores across different result sets before combining them, accounting for different score distributions via `score_fusion` [lib/edge/src/read_view/ops/query.rs:11]().

Sources: [lib/edge/src/read_view/ops/query.rs:10-11]()

## Discovery and Recommendations

### Recommendations
The recommendation system uses positive and negative examples to find relevant points. 
- **Average Strategy**: Calculates a target vector by averaging positive examples and subtracting averaged negative ones.
- **Best Score Strategy**: Points are scored against all examples, and the best score is kept.

### Discovery
Discovery queries balance searching for points close to a target while staying away from negative constraints. This is represented by `DiscoverQuery<T>` [lib/collection/src/operations/universal_query/collection_query.rs:168](), which contains a target and a context of positive/negative pairs.

Sources: [lib/collection/src/operations/universal_query/collection_query.rs:162-171]()

## MMR (Maximal Marginal Relevance)

MMR diversifies search results by balancing relevance with diversity. It iteratively selects points that are relevant to the query but dissimilar to already-selected points.

The implementation uses `mmr_from_points_with_vector` [lib/edge/src/read_view/ops/query.rs:19]() to compute the diversified set. It is configured via the `Mmr` struct, allowing control over the diversity factor (lambda) and candidate limits.

Sources: [lib/edge/src/read_view/ops/query.rs:19]()

## Formula-Based Rescoring

Formula rescoring evaluates custom mathematical expressions on payload fields to compute new scores.

1. **Parsing**: Formulas are parsed into `ParsedFormula` structures [lib/edge/src/read_view/ops/query.rs:14]().
2. **Scoring**: During search, formula contexts evaluate payload variables and conditions per candidate point [lib/edge/src/read_view/ops/query.rs:12]().

Sources: [lib/edge/src/read_view/ops/query.rs:12-14]()

## Distance Matrix

The distance matrix feature calculates distances between a set of sampled points.

- **Sampling**: Points are sampled from the collection using a sampling query `SampleInternal::Random` [lib/collection/src/collection/distance_matrix.rs:180-180]().
- **Computation**: The system computes a matrix of similarities/distances across pairs or offsets via `search_points_matrix` [lib/collection/src/collection/distance_matrix.rs:141-147]().
- **Response Mapping**: Results map into either `SearchMatrixOffsetsResponse` or `SearchMatrixPairsResponse` [lib/collection/src/collection/distance_matrix.rs:63-116]().

Sources: [lib/collection/src/collection/distance_matrix.rs:63-180]()

## Grouping and Batch Operations

### Grouping
Grouping partitions search results by a payload field value using `GroupRequest` [lib/collection/src/grouping/group_by.rs:36-51]().
1. **Aggregator**: Uses `GroupByDriver` to collect points per group [lib/collection/src/grouping/group_by.rs:9]().
2. **Limit Adjustment**: `group_size` and `limit` parameters determine shard-level fetching bounds [lib/collection/src/grouping/group_by.rs:43-47]().

### Batch Operations
Batching is implemented across the stack:
- **Scroll Batching**: `query_scroll_batch` executes parallel batch scrolls across local shards [lib/collection/src/shards/local_shard/scroll.rs:34-39]().
- **Search Aggregation**: `SegmentsSearcher::process_search_result_step1` handles multi-segment score aggregations and re-requests [lib/collection/src/collection_manager/tests/test_search_aggregation.rs:85-89]().

Sources: [lib/collection/src/grouping/group_by.rs:9-51](), [lib/collection/src/shards/local_shard/scroll.rs:34-39](), [lib/collection/src/collection_manager/tests/test_search_aggregation.rs:85-89]()

## Code Entity Mapping: Rescoring and Fusion

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
    RRF["Reciprocal Rank Fusion"]
    DBSF["Distribution-Based Fusion"]
    MMR["Diversity Search"]
    Formula["Formula Rescoring"]
    end

    subgraph CodeSpace["Code Entity Space"]
    RRF_FN["rrf_scoring()"]
    DBSF_FN["score_fusion()"]
    MMR_FN["mmr_from_points_with_vector()"]
    FORM_FN["FormulaContext"]
    end

    RRF --> RRF_FN
    DBSF --> DBSF_FN
    MMR --> MMR_FN
    Formula --> FORM_FN
```

**Diagram: Rescoring and Fusion Mapping**

Sources: [lib/edge/src/read_view/ops/query.rs:10-12](), [lib/edge/src/read_view/ops/query.rs:19]()

## Code Entity Mapping: Advanced Operations

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
    Matrix["Distance Matrix Search"]
    Group["Payload Grouping"]
    ScrollBatch["Batch Scroll Execution"]
    end

    subgraph CodeSpace["Code Entity Space"]
    Matrix_FN["Collection::search_points_matrix()"]
    Group_REQ["GroupRequest"]
    Scroll_FN["LocalShard::query_scroll_batch()"]
    end

    Matrix --> Matrix_FN
    Group --> Group_REQ
    ScrollBatch --> Scroll_FN
```

**Diagram: Advanced Operations Mapping**

Sources: [lib/collection/src/collection/distance_matrix.rs:141-147](), [lib/collection/src/grouping/group_by.rs:36-51](), [lib/collection/src/shards/local_shard/scroll.rs:34-39]()

---

# Page: Data Updates and Consistency

# Data Updates and Consistency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/tests/hw_metrics.rs](lib/collection/src/tests/hw_metrics.rs)
- [lib/collection/src/update_workers/update_worker.rs](lib/collection/src/update_workers/update_worker.rs)
- [lib/common/common/Cargo.toml](lib/common/common/Cargo.toml)
- [lib/common/common/src/ambient/context.rs](lib/common/common/src/ambient/context.rs)
- [lib/common/common/src/ambient/future.rs](lib/common/common/src/ambient/future.rs)

</details>



This page explains how data updates are processed, persisted, and kept consistent across replicas in Qdrant. It covers the complete update pipeline from API request reception through Write-Ahead Log (WAL) recording, worker processing, segment modification, and eventual persistence to disk.

For detailed information about search and query operations, see [Search and Query Processing](#5). For distributed system features including consensus and replication, see [Distributed System Features](#7).

## Overview

Qdrant's update system provides durability, consistency, and efficient processing of write operations across single nodes and distributed clusters. The system consists of three main subsystems:

1.  **Update Processing Pipeline** ([Update Processing Pipeline](#6.1)): WAL-based durability, async worker processing, and segment modification.
2.  **Segment Optimization System** ([Segment Optimization System](#6.2)): Background maintenance tasks including merging, indexing, and vacuum operations.
3.  **Write Consistency and Replication** ([Write Consistency and Replication](#6.3)): Clock-based ordering and replica coordination across multiple consistency levels.

The architecture separates concerns into distinct layers:

| Layer | Component | Purpose |
| :--- | :--- | :--- |
| Durability | `RecoverableWal` | Persist operations before applying them [lib/collection/src/wal_delta.rs:14-30]() |
| Ordering | `ClockMap` | Enable distributed conflict resolution via clock tags [lib/collection/src/shards/local_shard/clock_map.rs:14-20]() |
| Processing | `UpdateWorkers` | Apply operations asynchronously to segments [lib/collection/src/update_workers/mod.rs]() |
| Optimization | `SegmentOptimizer` | Merge segments, build indexes, vacuum deleted points [lib/collection/src/update_handler.rs:34-34]() |
| Persistence | `AppliedSeqHandler` | Periodically persist applied operation numbers to disk [lib/collection/src/update_workers/applied_seq.rs]() |

All update operations flow through these layers to ensure data consistency, recoverability, and optimal performance.

Sources: [lib/collection/src/update_handler.rs:76-138](), [lib/collection/src/wal_delta.rs:14-30](), [lib/collection/src/shards/local_shard/clock_map.rs:14-20]()

## Update Architecture Components

### UpdateHandler Structure

The `UpdateHandler` is the core component that manages the lifecycle of updates and background maintenance within a shard. It orchestrates three primary background workers.

Diagram: UpdateHandler and LocalShard Architecture
```mermaid
graph TB
    subgraph LocalShard["LocalShard"]
        Segments["LockedSegmentHolder"]
        WAL["RecoverableWal"]
        UpdateTracker["UpdateTracker"]
        Clocks["LocalShardClocks"]
    end
    
    subgraph UpdateHandler["UpdateHandler"]
        Optimizers["Arc<Vec<Arc<Optimizer>>>"]
        UpdateWorker["update_worker"]
        OptimWorker["optimizer_worker"]
        FlushWorker["flush_worker"]
    end
    
    UpdateWorker -.->|"applies_ops_to"| Segments
    OptimWorker -.->|"triggers"| Optimizers
    Optimizers -.->|"modifies"| Segments
    FlushWorker -.->|"persists"| Segments
    FlushWorker -.->|"truncates"| WAL
```

**UpdateHandler Components:**

| Component | Type | Purpose |
| :--- | :--- | :--- |
| `wal` | `LockedWal` | Write-ahead log required for recovery and operations [lib/collection/src/update_handler.rs:105-105]() |
| `optimizers` | `Arc<Vec<Arc<Optimizer>>>` | List of configured optimizers (Merge, Indexing, Vacuum, etc.) [lib/collection/src/update_handler.rs:80-80]() |
| `segments` | `LockedSegmentHolder` | Thread-safe access to data segments [lib/collection/src/update_handler.rs:91-91]() |
| `update_worker` | `Option<JoinHandle<...>>` | Process that listens for `UpdateSignal` and performs updates [lib/collection/src/update_handler.rs:94-96]() |
| `optimizer_worker` | `Option<JoinHandle<()>>` | Process that listens for post-update signals and plans optimization [lib/collection/src/update_handler.rs:98-98]() |
| `flush_worker` | `Option<JoinHandle<()>>` | Process that periodically flushes segments and tries to truncate WAL [lib/collection/src/update_handler.rs:99-100]() |

Sources: [lib/collection/src/update_handler.rs:75-137](), [lib/collection/src/shards/local_shard/mod.rs:108-149]()

## Update Processing Pipeline

Updates are initiated by sending a `CollectionUpdateOperations` request. These operations are split by shard if necessary before being processed by the local shard update logic.

Diagram: Update Processing Sequence
```mermaid
sequenceDiagram
    participant API as "API/Request"
    participant Splitter as "SplitByShard"
    participant LocalShard as "LocalShard"
    participant WAL as "RecoverableWal"
    participant Handler as "UpdateHandler"
    participant Worker as "UpdateWorker"

    API->>Splitter: "CollectionUpdateOperations"
    Splitter->>LocalShard: "update(OperationWithClockTag)"
    LocalShard->>WAL: "lock_and_write(&mut operation)"
    WAL-->>LocalShard: "(op_num, wal_lock)"
    LocalShard->>Handler: "send(UpdateSignal::Operation)"
    Handler->>Worker: "update_worker_fn"
    Note right of Worker: "CollectionUpdater::update"
    Worker-->>API: "InternalUpdateResult"
```

**Update Flow Details:**
*   **WAL Durability**: Before being sent to the worker, every update is recorded in the `RecoverableWal` [lib/collection/src/wal_delta.rs:50-72]().
*   **Signaling**: The `UpdateHandler` communicates with the update worker via `UpdateSignal`, which can be a specific `OperationData`, a `Nop` (to trigger optimizers), or a `Plunger` (to ensure previous updates are applied) [lib/collection/src/update_handler.rs:54-61]().
*   **Async Processing**: For performance, updates are typically processed asynchronously. The `UpdateHandler` manages `JoinHandle`s for the workers to ensure lifecycle management [lib/collection/src/update_handler.rs:94-100]().

For details, see [Update Processing Pipeline](#6.1).

Sources: [lib/collection/src/update_handler.rs:54-61](), [lib/collection/src/wal_delta.rs:50-72](), [lib/collection/src/shards/local_shard/mod.rs:108-120]()

## Segment Optimization System

Optimization is a background process that transforms segments to maintain search performance and reclaim storage.

| Optimizer Type | Role | Implementation |
| :--- | :--- | :--- |
| **Merge** | Combines small segments into larger ones to reduce search overhead | `MergeOptimizer` |
| **Indexing** | Builds HNSW or payload indexes once segments reach a size threshold | `IndexingOptimizer` |
| **Vacuum** | Reclaims space by rebuilding segments with high delete ratios | `VacuumOptimizer` |
| **Config Mismatch** | Re-indexes segments if collection parameters change | `ConfigMismatchOptimizer` |

**Optimization Lifecycle:**
1.  The `optimizer_worker` in `UpdateHandler` waits for `OptimizerSignal` [lib/collection/src/update_handler.rs:64-72]().
2.  It calls `plan_optimizations` to identify segments meeting thresholds defined in `OptimizersConfig` [lib/collection/src/shards/local_shard/mod.rs:76-76]().
3.  It respects a `ResourceBudget` (CPU/IO) to prevent background tasks from starving search requests [lib/collection/src/update_handler.rs:85-87]().

For details, see [Segment Optimization System](#6.2).

Sources: [lib/collection/src/update_handler.rs:34-34](), [lib/collection/src/update_handler.rs:64-72](), [lib/collection/src/tests/mod.rs:54-160]()

## Write Consistency and Replication

Qdrant provides tunable consistency for distributed updates. Users can define a `WriteOrdering` to balance performance and reliability.

| Level | Description |
| :--- | :--- |
| `Weak` | Write operations may be reordered; highest performance [lib/collection/src/operations/point_ops.rs:57-57](). |
| `Medium` | Operations go through a dynamically selected leader [lib/collection/src/operations/point_ops.rs:58-58](). |
| `Strong` | Operations go through a permanent leader; highest consistency [lib/collection/src/operations/point_ops.rs:59-59](). |

**Conflict Resolution**: Distributed consistency is maintained using `ClockTag` and `ClockMap`. The `RecoverableWal` uses `advance_clock_and_correct_tag` to ensure that stale updates (those with older clock ticks) are rejected or corrected [lib/collection/src/shards/local_shard/clock_map.rs:59-83](). This mechanism is critical during shard transfers, where `QueueProxyShard` tracks WAL versions to ensure consistency [lib/collection/src/shards/queue_proxy_shard.rs:61-68]().

For details, see [Write Consistency and Replication](#6.3).

Sources: [lib/collection/src/shards/local_shard/clock_map.rs:59-83](), [lib/collection/src/wal_delta.rs:55-65](), [lib/collection/src/shards/queue_proxy_shard.rs:61-68]()

---

# Page: Update Processing Pipeline

# Update Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/collection/payload_index_schema.rs](lib/collection/src/collection/payload_index_schema.rs)
- [lib/collection/src/collection/point_ops.rs](lib/collection/src/collection/point_ops.rs)
- [lib/collection/src/tests/hw_metrics.rs](lib/collection/src/tests/hw_metrics.rs)
- [lib/collection/src/update_workers/update_worker.rs](lib/collection/src/update_workers/update_worker.rs)
- [lib/common/common/Cargo.toml](lib/common/common/Cargo.toml)
- [lib/common/common/src/ambient/context.rs](lib/common/common/src/ambient/context.rs)
- [lib/common/common/src/ambient/future.rs](lib/common/common/src/ambient/future.rs)
- [lib/storage/src/content_manager/consensus_state_machine/state/plan.rs](lib/storage/src/content_manager/consensus_state_machine/state/plan.rs)
- [lib/storage/src/content_manager/consensus_state_machine/tests/ops.rs](lib/storage/src/content_manager/consensus_state_machine/tests/ops.rs)
- [lib/storage/tests/integration/payload_index_tests.rs](lib/storage/tests/integration/payload_index_tests.rs)

</details>



This page documents how data update operations (point upserts, deletes, payload modifications, vector operations) are processed within a local shard. This covers the write path from operation receipt to persistence, including the Write-Ahead Log (WAL), asynchronous worker architecture, and segment updates.

For distributed update coordination and replication across shards, see [6.3 Write Consistency and Replication](). For segment optimization processes that compact and index data, see [6.2 Segment Optimization System]().

---

## Overview

Updates in Qdrant follow an asynchronous pipeline designed to separate durability guarantees from processing latency. Each local shard maintains its own update infrastructure consisting of a WAL for crash recovery, multiple worker pools for parallel processing, and coordination mechanisms for consistency.

### High-Level Update Flow

The following diagram bridges the natural language concepts to the code entities responsible for processing.

**Natural Language to Code Entity Mapping**

```mermaid
flowchart TD
    Client["Client Request"]
    API["API Layer<br/>(api::rest / api::grpc)"]
    Shard["LocalShard::update()<br/>[lib/collection/src/shards/local_shard/shard_ops.rs]"]
    WAL["RecoverableWal::lock_and_write()<br/>[lib/collection/src/wal_delta.rs]"]
    Channel["tokio::sync::mpsc::Sender&lt;UpdateSignal&gt;<br/>[lib/collection/src/update_handler.rs]"]
    UpdateWorker["UpdateWorkers::update_worker_fn()<br/>[lib/collection/src/update_workers/update_worker.rs]"]
    OptimizerWorker["UpdateWorkers::optimization_worker_fn()<br/>[lib/collection/src/update_workers/optimization_worker.rs]"]
    FlushWorker["UpdateHandler::flush_worker_fn()<br/>[lib/collection/src/update_handler.rs]"]
    Segments["CollectionUpdater::update()<br/>[lib/collection/src/collection_manager/collection_updater.rs]"]
    Disk["Persistent Storage<br/>(Segment files + WAL files)"]
    
    Client --> API
    API --> Shard
    Shard --> WAL
    WAL --> Channel
    Channel --> UpdateWorker
    UpdateWorker --> Segments
    UpdateWorker -.trigger.-> OptimizerWorker
    OptimizerWorker --> Segments
    FlushWorker --> Segments
    Segments --> Disk
```

**Sources:** [lib/collection/src/update_handler.rs:94-103](), [lib/collection/src/update_workers/mod.rs:1-7](), [lib/collection/src/wal_delta.rs:50-72]()

---

## UpdateHandler Architecture

The `UpdateHandler` struct is the central coordinator for a shard's write pipeline. It manages the lifecycle of worker tasks and holds references to the WAL and segments.

### Key Components

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Update Worker** | `update_worker` | Processes operations from the queue and applies them to segments. [lib/collection/src/update_handler.rs:94-96]() |
| **Optimizer Worker** | `optimizer_worker` | Monitors segment state and triggers background merges or indexing. [lib/collection/src/update_handler.rs:98-98]() |
| **Flush Worker** | `flush_worker` | Periodically flushes segments to disk and truncates the WAL. [lib/collection/src/update_handler.rs:99-100]() |
| **WAL** | `LockedWal` | Ensures durability by logging operations before application. [lib/collection/src/update_handler.rs:105-105]() |
| **Segments** | `LockedSegmentHolder` | Thread-safe container for all data segments in the shard. [lib/collection/src/update_handler.rs:91-91]() |
| **Applied Seq** | `AppliedSeqHandler` | Persists the last successfully applied operation sequence number. [lib/collection/src/update_handler.rs:136-136]() |

**Sources:** [lib/collection/src/update_handler.rs:75-137](), [lib/collection/src/shards/local_shard/mod.rs:108-149]()

### Update Signals

Workers communicate via signals defined in `UpdateSignal` and `OptimizerSignal`.

```mermaid
classDiagram
    class UpdateSignal {
        <<enumeration>>
        Operation(OperationData)
        Nop
        Plunger(oneshot::Sender)
    }
    class OperationData {
        +SeqNumberType op_num
        +Option~Box~CollectionUpdateOperations~~ operation
        +Option~oneshot::Sender~ sender
        +bool wait_for_deferred
        +Handoff handoff
    }
    class OptimizerSignal {
        <<enumeration>>
        Operation(SeqNumberType)
        Stop
        Nop
    }
    UpdateSignal *-- OperationData
```

**Sources:** [lib/collection/src/update_handler.rs:38-61](), [lib/collection/src/update_handler.rs:65-72]()

---

## The Update Pipeline

### 1. WAL Writing and Queueing
When an update reaches a `LocalShard`, it is first assigned a sequential number (`SeqNumberType`) and written to the `RecoverableWal`. The `lock_and_write` method updates the `ClockMap` to ensure write ordering and idempotency. Once persisted, an `UpdateSignal::Operation` is sent to the `UpdateHandler`'s internal channel.

**Sources:** [lib/collection/src/wal_delta.rs:50-72](), [lib/collection/src/shards/local_shard/clock_map.rs:59-83]()

### 2. Update Worker Execution
The `UpdateWorkers` run a loop that selects signals from the receiver [lib/collection/src/update_workers/update_worker.rs:47-80]().

1. **Read Operation**: If the operation is not provided in the signal (e.g., during recovery), it is read from the WAL [lib/collection/src/update_workers/update_worker.rs:94-131]().
2. **Internal Update**: Calls `CollectionUpdater` to modify the `LockedSegmentHolder` [lib/collection/src/update_workers/update_worker.rs:137-150]().
3. **Notify Optimizer**: Upon successful application, it sends an `OptimizerSignal::Operation` to trigger potential optimizations.
4. **Sequence Tracking**: Updates the `AppliedSeqHandler` to persist the last successfully applied operation number.

**Sources:** [lib/collection/src/update_workers/mod.rs:1-7](), [lib/collection/src/update_handler.rs:136-136]()

### 3. Optimization and Compaction
The `OptimizerWorker` listens for `OptimizerSignal`s. It doesn't run on every update but evaluates the state of segments against configured thresholds using `plan_optimizations`.

- **Merge Optimizer**: Batches segments to reduce total count.
- **Indexing Optimizer**: Builds HNSW or field indexes when segments reach size thresholds.
- **Vacuum Optimizer**: Cleans up soft-deleted points to reclaim space.

**Sources:** [lib/collection/src/collection_manager/optimizers/segment_optimizer.rs:7](), [lib/collection/src/update_handler.rs:34-34](), [lib/collection/src/tests/mod.rs:84-92]()

---

## Consistency and Recovery

### Write Ordering and Clocks
Qdrant uses `ClockMap` and `ClockTag` to handle concurrent updates and ensure consistency across replicas. The `RecoverableWal` maintains `newest_clocks` and `oldest_clocks` to resolve WAL deltas during peer recovery.

**Sources:** [lib/collection/src/wal_delta.rs:14-30](), [lib/collection/src/shards/local_shard/clock_map.rs:14-20]()

### WAL Recovery
During shard loading, the system checks the `applied_seq` stored on disk. If the WAL contains operations beyond this sequence, they are replayed to bring the segments to the latest state.

**Sources:** [lib/collection/src/tests/wal_recovery_test.rs:126-140](), [lib/collection/src/update_workers/applied_seq.rs:1-15]()

---

## Resource Management

The pipeline uses a `ResourceBudget` to limit the impact of background tasks (like optimization) on the search performance.

- **CPU Budget**: `optimizer_resource_budget` limits the number of concurrent cores used for optimization tasks. [lib/collection/src/update_handler.rs:87-87]()
- **Hardware Counter**: Every operation tracks hardware resource usage via `AmbientContext` for telemetry [lib/common/common/src/ambient/context.rs:64-70]().
- **Disk Usage**: `DiskUsageWatcher` monitors available space to prevent shard corruption. [lib/collection/src/shards/local_shard/mod.rs:124-124]()

**Sources:** [lib/collection/src/update_handler.rs:85-87](), [lib/collection/src/shards/local_shard/mod.rs:124-126](), [lib/common/common/src/ambient/context.rs:64-70]()

---

# Page: Segment Optimization System

# Segment Optimization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/operations/config_diff.rs](lib/collection/src/operations/config_diff.rs)
- [lib/segment/src/segment/vector_name_ops.rs](lib/segment/src/segment/vector_name_ops.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs](lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/mod.rs](lib/segment/src/segment_constructor/segment_constructor_base/mod.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/paths.rs](lib/segment/src/segment_constructor/segment_constructor_base/paths.rs)
- [lib/segment/src/types.rs](lib/segment/src/types.rs)
- [lib/segment/tests/integration/hnsw_incremental_build.rs](lib/segment/tests/integration/hnsw_incremental_build.rs)
- [tests/openapi/test_payload_indexing.py](tests/openapi/test_payload_indexing.py)

</details>



The Segment Optimization System runs background maintenance tasks on segments to improve storage efficiency and query performance. The system uses four specialized optimizer types—merge, indexing, vacuum, and config mismatch—each triggered by configurable thresholds. Optimizations run asynchronously while the collection continues to serve requests, using proxy segments to maintain availability during optimization. This system operates independently from the update processing pipeline covered in [6.1]().

For segment lifecycle and types, see [2.6](). For distributed optimization coordination, see [7.2]().

## Overview

The optimization system addresses storage and performance concerns through four specialized optimizers defined in the `shard::optimizers` module:

| Optimizer Type | Purpose | Trigger Condition |
|----------------|---------|-------------------|
| **Merge Optimizer** | Consolidate small segments into larger ones | Multiple small segments exist exceeding `default_segment_number` |
| **Indexing Optimizer** | Build vector indexes (HNSW) on plain segments | Segment size exceeds `indexing_threshold_kb` |
| **Vacuum Optimizer** | Remove soft-deleted points and reclaim space | Deleted ratio exceeds `deleted_threshold` |
| **Config Mismatch Optimizer** | Rebuild segments when collection config changes | Segment HNSW/quantization config differs from current collection config |

Each optimizer produces a `TrackerStatus` indicating progress and runs under resource limits controlled by `max_optimization_threads` and `ResourceBudget`.

Sources: [lib/collection/src/collection_manager/optimizers/segment_optimizer.rs:1-7](), [lib/collection/src/collection_manager/optimizers/indexing_optimizer.rs:1-10](), [lib/collection/src/collection_manager/optimizers/vacuum_optimizer.rs:1-11](), [lib/collection/src/collection_manager/optimizers/config_mismatch_optimizer.rs:1-6]()

## Optimizer Configuration

The `OptimizerThresholds` structure defines the technical limits for triggering background tasks:

```mermaid
graph TB
    Config["OptimizerThresholds<br/>(shard::operations::optimization::OptimizerThresholds)"]
    
    subgraph "Threshold Parameters"
        MaxSegSize["max_segment_size_kb: usize<br/>(Hard limit for merge)"]
        MemmapThresh["memmap_threshold_kb: usize<br/>(Force mmap storage)"]
        IndexingThresh["indexing_threshold_kb: usize<br/>(Trigger HNSW build)"]
        DeferredId["deferred_internal_id: Option<bool>"]
    end
    
    Config --> MaxSegSize
    Config --> MemmapThresh
    Config --> IndexingThresh
    Config --> DeferredId
```

**Diagram: OptimizerThresholds structure bridging configuration types to code structures**

Key configuration logic:
- `indexing_threshold_kb`: If a segment is too large but lacks indexes, the `IndexingOptimizer` is triggered [lib/collection/src/collection_manager/optimizers/indexing_optimizer.rs:5-9]().
- `max_segment_size_kb`: Used by the `MergeOptimizer` to group small segments into batches that do not exceed this total size.

Sources: [lib/collection/src/collection_manager/optimizers/indexing_optimizer.rs:149-154](), [lib/collection/src/collection_manager/optimizers/indexing_optimizer.rs:39-39](), [lib/collection/src/operations/config_diff.rs:130-141]()

## Optimizer Types

### Merge Optimizer

The `MergeOptimizer` reduces the total number of segments. It greedily arranges segments in batches up to the size threshold. To guarantee reduction, it must either merge a batch of at least 3 segments or merge at least two batches simultaneously.

```mermaid
graph TD
    subgraph "Merge Logic Code Entities"
        S_List["Vec<Segment> (Sorted by size)"]
        Batcher["MergeOptimizer::plan_optimizations"]
        SizeCheck["Total Batch Size < max_segment_size_kb"]
        Planner["SegmentOptimizer::optimize"]
    end

    S_List --> Batcher
    Batcher --> SizeCheck
    SizeCheck --> Planner
    Planner -->|"Returns List<SegmentId>"| OptimizerRun["launch_optimization"]
```

**Diagram: Merge optimizer planning flow mapping natural language concepts to code functions**

Sources: [lib/collection/src/collection_manager/optimizers/segment_optimizer.rs:5-7](), [lib/collection/src/shards/local_shard/mod.rs:76-76]()

### Indexing Optimizer

The `IndexingOptimizer` targets segments that have grown large enough to benefit from HNSW or other vector indexes. Index building is CPU-bounded and slow, so it is performed as a segment re-creation process [lib/collection/src/collection_manager/optimizers/indexing_optimizer.rs:5-9]().

Sources: [lib/collection/src/collection_manager/optimizers/indexing_optimizer.rs:1-10](), [lib/collection/src/collection_manager/optimizers/indexing_optimizer.rs:72-79]()

### Vacuum Optimizer

The `VacuumOptimizer` addresses "bit rot" in segments caused by soft-deletions. Over time, point or vector deletions result in fragmented indexes and unnecessary storage usage. This optimizer rebuilds segments to reclaim space and restore index integrity [lib/collection/src/collection_manager/optimizers/vacuum_optimizer.rs:5-10]().

Triggers:
- `deleted_threshold`: Ratio of deleted points to total points [lib/collection/src/collection_manager/optimizers/vacuum_optimizer.rs:76]().
- `min_vectors_number`: Minimum points in segment to consider vacuuming [lib/collection/src/collection_manager/optimizers/vacuum_optimizer.rs:77]().

Sources: [lib/collection/src/collection_manager/optimizers/vacuum_optimizer.rs:1-11](), [lib/collection/src/collection_manager/optimizers/vacuum_optimizer.rs:88-96]()

### Config Mismatch Optimizer

The `ConfigMismatchOptimizer` triggers when collection parameters (like HNSW `m` or `ef_construct`) are changed by the user. Existing segments that were indexed with old parameters are detected and rebuilt to match the new global configuration [lib/collection/src/collection_manager/optimizers/config_mismatch_optimizer.rs:1-6]().

Sources: [lib/collection/src/collection_manager/optimizers/config_mismatch_optimizer.rs:1-6](), [lib/collection/src/collection_manager/optimizers/indexing_optimizer.rs:93-100]()

## Optimization Scheduling

Optimizations are managed by the `UpdateHandler` and the `optimization_worker` thread. The system tries to saturate the available CPU budget by launching concurrent tasks.

### Launching Optimization

The core `UpdateHandler` orchestrates the process:

```mermaid
graph TB
    subgraph "Optimization Runtime Execution"
        UH["UpdateHandler"]
        OW["optimizer_worker JoinHandle"]
        Budget["optimizer_resource_budget: ResourceBudget"]
        Handles["optimization_handles: Arc<Mutex<Vec<StoppableTaskHandle>>>"]
    end

    subgraph "Execution Logic Components"
        Planner["plan_optimizations()"]
        OptLog["optimizers_log: Arc<Mutex<TrackerLog>>"]
        SegHolder["segments: LockedSegmentHolder"]
    end

    UH --> OW
    OW --> Planner
    Planner --> Budget
    Budget --> Handles
    Handles --> OptLog
    Handles --> SegHolder
```

**Diagram: Optimization resource allocation and launch involving UpdateHandler and optimizer_worker**

The `UpdateHandler` maintains the list of active optimizers [lib/collection/src/update_handler.rs:80-80]() and a `TrackerLog` for status reporting [lib/collection/src/update_handler.rs:82-82](). Optimization tasks are tracked via `optimization_handles` [lib/collection/src/update_handler.rs:111-111]().

The number of concurrent optimization tasks is constrained by `max_optimization_threads` [lib/collection/src/update_handler.rs:114-114]() and the `optimizer_resource_budget` [lib/collection/src/update_handler.rs:87-87]().

Sources: [lib/collection/src/update_handler.rs:75-137](), [lib/collection/src/shards/local_shard/mod.rs:115-121]()

### Progress Tracking

Each optimization task reports its state via `TrackerLog`. The current status of all optimizers for a shard can be retrieved via `get_optimization_status` [lib/collection/src/shards/shard.rs:122-135]().

Optimization tasks can be stopped gracefully, which is particularly important during shard transfers where `ProxyShard` or `ForwardProxyShard` might wrap a `LocalShard` [lib/collection/src/shards/proxy_shard.rs:51-55](). The `UpdateHandler` provides a `plunge_async` mechanism to ensure all pending updates are processed before certain optimization-sensitive operations [lib/collection/src/shards/proxy_shard.rs:116-117]().

Sources: [lib/collection/src/shards/shard.rs:122-135](), [lib/collection/src/update_handler.rs:82-82](), [lib/collection/src/shards/proxy_shard.rs:105-108]()

## Segment Builder and Swapping

The actual work of optimization is performed by creating a new segment and then swapping it into the `SegmentHolder`.

1. **Planning**: `plan_optimizations` identifies which segments to merge/index based on current state [lib/collection/src/shards/local_shard/mod.rs:76-76]().
2. **Rebuilding**: A new segment is built in a temporary directory using the target configuration [lib/collection/src/collection_manager/optimizers/indexing_optimizer.rs:76-77]().
3. **Swapping**: Once the new segment is ready, the `LockedSegmentHolder` is updated to replace the old segment IDs with the new one.

During the process, if points are deleted or updated, the system tracks these changes. For example, the `ProxyShard` tracks `changed_points` during transitions to ensure consistency [lib/collection/src/shards/proxy_shard.rs:51-55](). The `UpdateHandler` also maintains a `total_optimized_points` counter for telemetry and monitoring [lib/collection/src/update_handler.rs:84-84]().

Sources: [lib/collection/src/shards/local_shard/mod.rs:76-76](), [lib/collection/src/update_handler.rs:84-84](), [lib/collection/src/shards/proxy_shard.rs:51-55](), [lib/collection/src/collection_manager/optimizers/vacuum_optimizer.rs:123-130]()

---

# Page: Write Consistency and Replication

# Write Consistency and Replication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/collection/clean.rs](lib/collection/src/collection/clean.rs)
- [lib/collection/src/collection/shard_transfer.rs](lib/collection/src/collection/shard_transfer.rs)
- [lib/collection/src/collection/sharding_keys.rs](lib/collection/src/collection/sharding_keys.rs)
- [lib/collection/src/shards/replica_set/mod.rs](lib/collection/src/shards/replica_set/mod.rs)
- [lib/collection/src/shards/shard_holder/mod.rs](lib/collection/src/shards/shard_holder/mod.rs)
- [lib/collection/src/shards/shard_holder/resharding.rs](lib/collection/src/shards/shard_holder/resharding.rs)
- [lib/storage/src/content_manager/consensus_state_machine/action.rs](lib/storage/src/content_manager/consensus_state_machine/action.rs)
- [lib/storage/src/content_manager/toc/action_applier.rs](lib/storage/src/content_manager/toc/action_applier.rs)
- [lib/storage/src/content_manager/toc/create_collection.rs](lib/storage/src/content_manager/toc/create_collection.rs)
- [lib/storage/tests/integration/action_applier_tests.rs](lib/storage/tests/integration/action_applier_tests.rs)
- [lib/storage/tests/integration/alias_tests.rs](lib/storage/tests/integration/alias_tests.rs)

</details>



This page details how Qdrant maintains data consistency across multiple shard replicas when processing write operations. It covers write ordering levels (`WriteOrdering`), consistency factors, logical clock versioning (`ClockTag`), write rate limiting, and replica update coordination implemented primarily within the `ShardReplicaSet` [lib/collection/src/shards/replica_set/mod.rs:91-132]().

For information regarding the low-level update processing pipeline and background segment optimization, see [Update Processing Pipeline](6.1) and [Segment Optimization System](6.2). For cluster consensus metadata updates, see [Raft Consensus Protocol](7.1).

## Overview

Qdrant guarantees replication consistency across shard replicas via three coordinated mechanisms managed by `ShardReplicaSet`:

1.  **Write Ordering** (`WriteOrdering`) - Dictates whether a write can be executed locally or must be coordinated through a designated leader peer (`Weak`, `Medium`, `Strong`) [lib/collection/src/operations/point_ops.rs:13-20]().
2.  **Write Consistency Factor** (`write_consistency_factor`) - Specifies the minimum number of functional replicas that must successfully acknowledge an operation before it is considered committed [lib/storage/src/content_manager/collection_meta_ops.rs:143-151]().
3.  **Clock Tags** (`ClockTag`) - Logical versioning tags attached to mutations to prevent out-of-order writes and handle split-brain or recovery scenarios [lib/collection/src/operations/mod.rs:15-21]().

The core entry point for this coordination is `ShardReplicaSet::update_with_consistency()`, which resolves the leader, locks ordering requirements, generates monotonic ticks via `ClockSet`, and fans out writes concurrently.

```mermaid
graph TB
    subgraph "Code Entity Space: ShardReplicaSet"
        UWC["ShardReplicaSet::update_with_consistency()"]
        UI["ShardReplicaSet::update_impl()"]
        CS["ClockSet::get_clock()"]
        RW["RecoverableWal::lock_and_write()"]
        CM["ClockMap::advance_clock_and_correct_tag()"]
    end
    
    UWC -->|Acquires Write Ordering Lock| UI
    UI -->|Generates Clock Tick| CS
    UI -->|Broadcasts to Replicas| RW
    RW -->|Validates Logical Clock| CM
```

**Sources:** [lib/collection/src/shards/replica_set/mod.rs:91-132](), [lib/collection/src/shards/replica_set/update.rs:145-178](), [lib/storage/src/content_manager/collection_meta_ops.rs:143-151]()

## Write Ordering Levels

Write ordering determines which peer coordinates the execution of an update operation. There are three explicit levels defined in `WriteOrdering`:

```mermaid
graph TB
    subgraph "Write Ordering Levels"
        WEAK["WriteOrdering::Weak<br/>Any peer acts as leader"]
        MEDIUM["WriteOrdering::Medium<br/>Highest alive peer leads"]
        STRONG["WriteOrdering::Strong<br/>Highest peer leads globally"]
    end
    
    subgraph "Code Execution Flow"
        WEAK --> W1["No coordination lock"]
        MEDIUM --> M1["Acquires write_ordering_lock"]
        STRONG --> S1["Acquires write_ordering_lock"]
    end
```

### Write Ordering Comparison

| Level | Leader Selection Function | Synchronization Mechanism | Use Case | Availability |
| :--- | :--- | :--- | :--- | :--- |
| **Weak** | Always `this_peer_id()` | None | High-throughput ingestion, eventual consistency | Highest |
| **Medium** | `highest_alive_replica_peer_id()` | `write_ordering_lock: Mutex<()>` | Balanced consistency and uptime | Medium |
| **Strong** | `highest_replica_peer_id()` | `write_ordering_lock: Mutex<()>` | Strict linearizability across replicas | Lowest |

The ordering lock is acquired in `update_with_consistency()` before propagating updates to ensure serial ordering [lib/collection/src/shards/replica_set/update.rs:172-177]():

```rust
// Medium or Strong ordering lock acquisition
let _write_ordering_lock = match ordering {
    WriteOrdering::Strong | WriteOrdering::Medium => {
        Some(self.write_ordering_lock.lock().await)
    }
    WriteOrdering::Weak => None,
};
```

**Sources:** [lib/collection/src/shards/replica_set/update.rs:150-178](), [lib/collection/src/shards/replica_set/mod.rs:124]()

## Leader Selection Logic

Leader selection resolves the `PeerId` responsible for orchestrating the update sequence across the replica set:

```mermaid
graph TD
    START["ShardReplicaSet::update_with_consistency()"]
    
    ORDERING{WriteOrdering Level?}
    
    WEAK_LEADER["Leader = this_peer_id<br/>No network hop required"]
    MEDIUM_LEADER["Leader = highest_alive_replica_peer_id()<br/>Filtered via peer_can_be_source_of_truth()"]
    STRONG_LEADER["Leader = highest_replica_peer_id()<br/>Evaluates all registered peer IDs"]
    
    IS_LEADER{"Is this peer<br/>the leader?"}
    
    LOCAL_UPDATE["Acquire write_ordering_lock<br/>Execute update_impl()"]
    FORWARD["forward_update() to leader peer via gRPC"]
    
    START --> ORDERING
    
    ORDERING -->|Weak| WEAK_LEADER
    ORDERING -->|Medium| MEDIUM_LEADER
    ORDERING -->|Strong| STRONG_LEADER
    
    WEAK_LEADER --> IS_LEADER
    MEDIUM_LEADER --> IS_LEADER
    STRONG_LEADER --> IS_LEADER
    
    IS_LEADER -->|Yes| LOCAL_UPDATE
    IS_LEADER -->|No| FORWARD
```

### Leader Selection Methods

The following functions coordinate leader validation:
*   `leader_peer_for_update(&self, ordering: WriteOrdering) -> Option<PeerId>` - Entry point for selecting the target peer [lib/collection/src/shards/replica_set/update.rs:156-161]().
*   `highest_replica_peer_id(&self) -> Option<PeerId>` - Evaluates max peer ID from replica set state.
*   `highest_alive_replica_peer_id(&self) -> Option<PeerId>` - Filters out dead or recovering peers using `peer_can_be_source_of_truth()`.

**Sources:** [lib/collection/src/shards/replica_set/update.rs:156-161]()

## Consistency Factor

The consistency factor (`write_consistency_factor`) defines how many shard replicas must acknowledge an update before the operation returns success to the client.

```mermaid
graph TB
    subgraph "Consistency Enforcement in update_impl"
        UI["ShardReplicaSet::update_impl()"]
        COUNT["Count active updatable replicas"]
        CHECK{"consistency_factor > available?"}
        ERR["Return CollectionError::ConsistencyError"]
        
        PARALLEL["FuturesUnordered execution across replicas"]
        LOC["update_local()"]
        REM["RemoteShard::update()"]
        
        AGGR["Aggregate successful acknowledgments"]
        VERIFY{"success_count >= consistency_factor?"}
        
        SUCC["Return UpdateStatus::Completed"]
        PART["Return UpdateStatus::Acknowledged"]
    end
    
    UI --> COUNT --> CHECK
    CHECK -->|Yes| ERR
    CHECK -->|No| PARALLEL
    PARALLEL --> LOC
    PARALLEL --> REM
    LOC --> AGGR
    REM --> AGGR
    AGGR --> VERIFY
    VERIFY -->|Yes| SUCC
    VERIFY -->|No| PART
```

### Enforcement Details
Enforced inside `update_impl()`, writes are dispatched concurrently using `FuturesUnordered` [lib/collection/src/shards/replica_set/update.rs:511](). If the count of successful responses meets or exceeds the `write_consistency_factor`, the operation is marked as `Completed`; otherwise, if sufficient replicas respond, it returns `Acknowledged` [lib/collection/src/shards/replica_set/update.rs:577]().

**Sources:** [lib/collection/src/shards/replica_set/update.rs:419-587]()

## Clock Tags and Versioning

Logical clocks (`ClockTag`) ensure causal consistency and prevent stale updates from overwriting newer entries during network partitions or retries.

```mermaid
sequenceDiagram
    participant Client
    participant ReplicaSet as ShardReplicaSet
    participant ClockSet as ClockSet
    participant LocalShard as LocalShard
    participant Wal as RecoverableWal
    participant Map as ClockMap
    
    Client->>ReplicaSet: update_with_consistency()
    ReplicaSet->>ClockSet: lock().await -> get_clock()
    ClockSet-->>ReplicaSet: ClockGuard
    ReplicaSet->>ClockSet: clock.tick_once() -> u64 tick
    Note over ReplicaSet: Construct OperationWithClockTag
    
    ReplicaSet->>LocalShard: update(OperationWithClockTag, wait, timeout)
    LocalShard->>Wal: lock_and_write(&mut operation)
    Wal->>Map: advance_clock_and_correct_tag(&mut tag)
    
    alt Clock Rejected (tick <= newest_clocks)
        Map-->>Wal: false
        Wal-->>LocalShard: WalError::ClockRejected
        LocalShard-->>ReplicaSet: UpdateResult { status: ClockRejected }
        Note over ReplicaSet: Retry with fresh tick
    else Clock Accepted
        Map-->>Wal: true
        Wal->>Wal: Write to SerdeWal
        Wal-->>LocalShard: (op_num, wal_guard)
        LocalShard-->>ReplicaSet: UpdateResult { status: Completed }
    end
    
    ReplicaSet-->>Client: Return UpdateResult
```

### Retry on Clock Rejection
If a replica rejects an update because its logical clock is behind or stale (`ClockRejected`), `ShardReplicaSet::update()` automatically retries up to `UPDATE_MAX_CLOCK_REJECTED_RETRIES` times with a newly incremented tick [lib/collection/src/shards/replica_set/update.rs:28]().

**Sources:** [lib/collection/src/shards/replica_set/update.rs:28](), [lib/collection/src/shards/replica_set/update.rs:225-233](), [lib/collection/src/wal_delta.rs:50-72](), [lib/collection/src/shards/local_shard/clock_map.rs:59-83]()

## Write Rate Limiting

Qdrant optionally enforces write rate limiting per collection when configured via `strict_mode_config.write_rate_limit`.

### Enforcement Flow
Before writing to an `Active` replica, `update_local()` evaluates the rate limiter:
1. Estimates operation cost via point count (`point_ids().len()`).
2. Checks token bucket capacity in `check_operation_write_rate_limiter()` [lib/collection/src/shards/replica_set/update.rs:589-614]().
3. Rejects writes with a rate-limit error if limits are breached.

**Sources:** [lib/collection/src/shards/replica_set/update.rs:113-116](), [lib/collection/src/shards/replica_set/update.rs:589-614]()

## Replica State and Updatability

Replicas process updates differently depending on their current `ReplicaState`:

| Replica State | Accepts Updates? | Operational Behavior |
| :--- | :--- | :--- |
| `Active` | Yes | Fully functional, subject to rate limits. |
| `Partial` | Yes | Receiving state during active recovery/transfer. |
| `Initializing` | Yes | Bootstrapping phase. |
| `Listener` | Yes | Appends updates exclusively to WAL (`WaitUntil::Wal`). |
| `Resharding` | Yes | Active participant in cluster resharding migrations. |
| `Recovery` | No (unless forced) | Requires explicit override flags. |
| `Dead` | No | Excluded from consistency quorums and updates. |

**Sources:** [lib/collection/src/shards/replica_set/update.rs:69-83]()

## Write-Ahead Log and Durability

The `RecoverableWal` encapsulates the raw WAL to append logical clock tags and enforce ordering guarantees prior to committing data to disk segments.

**Sources:** [lib/collection/src/wal_delta.rs:14-30](), [lib/collection/src/shards/local_shard/clock_map.rs:59-83]()

## Recovery Points and Cutoff

`RecoveryPoint` snapshots track the highest observed clock ticks (`newest_clocks`) versus cleanup cutoffs (`oldest_clocks`) within `RecoverableWal`. These points allow `resolve_wal_delta()` to accurately stream missing log entries during delta-based shard transfers [lib/collection/src/wal_delta.rs:131-149]().

**Sources:** [lib/collection/src/wal_delta.rs:14-30](), [lib/collection/src/wal_delta.rs:131-149](), [lib/collection/src/shards/local_shard/clock_map.rs:163-172]()

## Key Code Entities

### Core Structures

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `ShardReplicaSet` | [lib/collection/src/shards/replica_set/mod.rs:97]() | Manages state coordination across local and remote shard replicas. |
| `ClockSet` | [lib/collection/src/shards/replica_set/clock_set.rs:21]() | Generates monotonic logical clock ticks for operations. |
| `ClockMap` | [lib/collection/src/shards/local_shard/clock_map.rs:14]() | Tracks highest-seen clock metrics per node ID. |
| `RecoverableWal` | [lib/collection/src/wal_delta.rs:14]() | Wraps underlying WAL persistence with clock validation. |

### Key Functions

| Function | File Path | Role |
| :--- | :--- | :--- |
| `update_with_consistency()` | [lib/collection/src/shards/replica_set/update.rs:145]() | Orchestrates distributed consistency, retries, and leader routing. |
| `update_impl()` | [lib/collection/src/shards/replica_set/update.rs:419]() | Executes parallel updates against updatable replicas. |
| `lock_and_write()` | [lib/collection/src/wal_delta.rs:50]() | Validates clock tags and commits operations to storage WAL. |

**Sources:** [lib/collection/src/shards/replica_set/mod.rs](), [lib/collection/src/shards/replica_set/update.rs](), [lib/collection/src/wal_delta.rs](), [lib/collection/src/shards/local_shard/clock_map.rs]()

---

# Page: Distributed System Features

# Distributed System Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/src/grpc/dynamic_channel_pool.rs](lib/api/src/grpc/dynamic_channel_pool.rs)
- [lib/api/src/grpc/transport_channel_pool.rs](lib/api/src/grpc/transport_channel_pool.rs)
- [src/consensus.rs](src/consensus.rs)
- [src/main.rs](src/main.rs)
- [src/settings.rs](src/settings.rs)
- [src/tonic/mod.rs](src/tonic/mod.rs)
- [tests/consensus_tests/auth_tests/test_internal_auth.py](tests/consensus_tests/auth_tests/test_internal_auth.py)

</details>



This page documents Qdrant's distributed deployment capabilities, including cluster coordination, data replication, shard transfers, and fault tolerance mechanisms. For information about individual shard architecture and storage, see [Local Shard Architecture](#2.5).

---

## Overview

Qdrant supports distributed deployment where multiple peers form a cluster to provide horizontal scaling, high availability, and fault tolerance. The distributed system uses a hybrid approach: metadata operations flow through Raft consensus for strong consistency, while data operations use clock-based replication for high throughput.

### Key Characteristics

| Aspect | Approach |
|--------|----------|
| **Metadata Coordination** | Raft consensus (leader-based) |
| **Data Replication** | Clock-tagged updates (leaderless) |
| **Peer Communication** | Internal gRPC on port 6335 |
| **Shard Distribution** | Configurable replication factor |
| **Failure Detection** | Health checks + locally disabled peers |
| **Consistency Levels** | Weak, Medium, Strong write ordering |

### Enabling Distributed Mode

Distributed deployment is enabled via cluster configuration (`ClusterConfig` in `src/settings.rs`) [src/settings.rs:121-141](). When enabled, Qdrant initializes the consensus system and peer-to-peer communication channels via `TransportChannelPool` [lib/api/src/grpc/transport_channel_pool.rs:118-130]() and `DynamicChannelPool` [lib/api/src/grpc/dynamic_channel_pool.rs:35-43](). The `ConsensusManager` handles the state of the Raft consensus, and the internal gRPC services (such as `QdrantInternalServer` and `CollectionsInternalServer` in `src/tonic/mod.rs`) coordinate cluster messaging [src/tonic/mod.rs:19-27]().

**Sources:** [src/settings.rs:121-141](), [src/tonic/mod.rs:19-27](), [lib/api/src/grpc/transport_channel_pool.rs:118-130](), [lib/api/src/grpc/dynamic_channel_pool.rs:35-43]()

---

## Architecture: Metadata vs. Data Flow

The distributed system separates metadata operations (topology changes) from data operations (point updates) for optimal performance.

### Metadata Operations (via Consensus)
Metadata changes like creating collections, adding peers, or changing replica states are encapsulated in `ConsensusOperations` [lib/storage/src/content_manager/consensus_ops.rs](). These must be proposed to the Raft leader (managed via `Consensus` in `src/consensus.rs`) [src/consensus.rs:64-74]() and committed to the log before being applied to the `TableOfContent` via the `ConsensusManager`. Internal cluster authentication ensures that only valid read-write keys or internal tokens are accepted on the P2P gRPC layer (as verified in tests like `tests/consensus_tests/auth_tests/test_internal_auth.py`) [tests/consensus_tests/auth_tests/test_internal_auth.py:1-7]().

### Data Operations (Direct to Shards)
Point updates (upserts, deletes) bypass the global consensus log. Instead, they are coordinated by a `ShardReplicaSet`. Updates are tagged with clocks to ensure idempotent and ordered application across replicas. During resharding, hashing and router mechanisms determine which shard should receive a specific point based on its ID.

**Sources:** [src/consensus.rs:64-74](), [tests/consensus_tests/auth_tests/test_internal_auth.py:1-7]()

---

## Raft Consensus Protocol

Qdrant uses the Raft protocol to maintain a consistent cluster state (metadata). The `Consensus` struct in `src/consensus.rs` manages the Raft node (`RawNode<ConsensusStateRef>`), message broker, and background execution thread [src/consensus.rs:42-74]().

- **Leader Election & Node Lifecycle**: Manages consensus restarts, message queuing via bounded channels (`ConsensusConfig`) [src/settings.rs:180-185](), and bootstrap peers.
- **Internal Authentication**: P2P communication is protected via `PoolInterceptor` [lib/api/src/grpc/transport_channel_pool.rs:80-100]() which attaches the required API keys (`api_key` or `alt_api_key`) to outgoing internal gRPC requests [lib/api/src/grpc/transport_channel_pool.rs:107-115]().

For details, see [Raft Consensus Protocol](#7.1).

**Sources:** [src/settings.rs:180-185](), [src/consensus.rs:42-74](), [lib/api/src/grpc/transport_channel_pool.rs:80-115]()

---

## Shard Transfers and Resharding

### Shard Transfers
Moving data between peers is handled via several methods (such as snapshots, stream records, and WAL deltas) coordinated across nodes using gRPC channels from `TransportChannelPool` [lib/api/src/grpc/transport_channel_pool.rs:118-130]() and `DynamicChannelPool` [lib/api/src/grpc/dynamic_channel_pool.rs:35-43]().

### Resharding
Resharding allows changing the distribution of data by adding or removing shards dynamically while maintaining cluster availability.

For details, see [Shard Transfers and Resharding](#7.2).

**Sources:** [lib/api/src/grpc/transport_channel_pool.rs:118-130](), [lib/api/src/grpc/dynamic_channel_pool.rs:35-43]()

---

## Peer Failure Detection and Recovery

### Failure Detection
The system detects node failures through gRPC transport errors, keepalive timeouts (`DEFAULT_KEEPALIVE_INTERVAL`, `DEFAULT_KEEPALIVE_TIMEOUT`) [lib/api/src/grpc/transport_channel_pool.rs:28-31](), and health check services (`HealthService` in `src/tonic/mod.rs`) [src/tonic/mod.rs:78-94]().

### Recovery
When a peer recovers or reconnects, dynamic channel pools re-establish connectivity using `make_grpc_channel` with robust TCP and HTTP/2 keep-alive settings [lib/api/src/grpc/dynamic_channel_pool.rs:8-33](). Missing state is synchronized via Raft logs or state snapshots.

For details, see [Peer Failure Detection and Recovery](#7.3).

**Sources:** [src/tonic/mod.rs:78-94](), [lib/api/src/grpc/transport_channel_pool.rs:28-31](), [lib/api/src/grpc/dynamic_channel_pool.rs:8-33]()

---

## System Entities Mapping

The following diagrams illustrate the relationship between distributed system concepts and the underlying code structures.

### Cluster Metadata Flow
This diagram maps the flow of a metadata change from the Raft consensus worker to persistent storage and routing components.

Title: Metadata Consensus Application Flow
```mermaid
graph TD
    subgraph "Consensus Layer"
        ConsensusThread["src/consensus.rs::Consensus"]
        RawNode["raft::RawNode<ConsensusStateRef>"]
        ConsOps["storage::content_manager::consensus_ops::ConsensusOperations"]
    end

    subgraph "Transport & Pool Layer"
        TcpPool["api::grpc::transport_channel_pool::TransportChannelPool"]
        DynPool["api::grpc::dynamic_channel_pool::DynamicChannelPool"]
        Channel["tonic::transport::Channel"]
    end

    ConsensusThread -- "drains message_receiver" --> RawNode
    RawNode -- "proposes" --> ConsOps
    ConsensusThread -- "uses" --> TcpPool
    TcpPool -- "manages" --> DynPool
    DynPool -- "instantiates" --> Channel
```
**Sources:** [src/consensus.rs:64-74](), [lib/api/src/grpc/transport_channel_pool.rs:118-130](), [lib/api/src/grpc/dynamic_channel_pool.rs:35-43]()

### Shard Transfer & P2P Architecture
This diagram maps the gRPC services and channel pooling mechanisms used during distributed operations.

Title: Distributed P2P and GRPC Services Architecture
```mermaid
graph LR
    subgraph "Server Services (src/tonic/mod.rs)"
        QdrantInternal["QdrantInternalServer"]
        CollectionsInternal["CollectionsInternalServer"]
        HealthSvc["HealthService"]
    end

    subgraph "Client Pooling (lib/api/src/grpc)"
        PoolInterceptor["TransportChannelPool::PoolInterceptor"]
        MakeChan["dynamic_channel_pool::make_grpc_channel"]
    end

    HealthSvc -- "serves" --> QdrantInternal
    PoolInterceptor -- "injects api_key" --> MakeChan
    MakeChan -- "connects" --> CollectionsInternal
```
**Sources:** [src/tonic/mod.rs:19-27](), [src/tonic/mod.rs:78-94](), [lib/api/src/grpc/transport_channel_pool.rs:80-115](), [lib/api/src/grpc/dynamic_channel_pool.rs:8-33]()

---

# Page: Raft Consensus Protocol

# Raft Consensus Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/collection/collection_ops.rs](lib/collection/src/collection/collection_ops.rs)
- [lib/collection/src/collection/mod.rs](lib/collection/src/collection/mod.rs)
- [lib/collection/src/collection/payload_index_schema.rs](lib/collection/src/collection/payload_index_schema.rs)
- [lib/collection/src/collection/point_ops.rs](lib/collection/src/collection/point_ops.rs)
- [lib/collection/tests/integration/consensus_idempotency_test.rs](lib/collection/tests/integration/consensus_idempotency_test.rs)
- [lib/storage/src/content_manager/consensus_manager.rs](lib/storage/src/content_manager/consensus_manager.rs)
- [lib/storage/src/content_manager/consensus_manager/action_applier.rs](lib/storage/src/content_manager/consensus_manager/action_applier.rs)
- [lib/storage/src/content_manager/consensus_shadow/diff.rs](lib/storage/src/content_manager/consensus_shadow/diff.rs)
- [lib/storage/src/content_manager/consensus_shadow/mod.rs](lib/storage/src/content_manager/consensus_shadow/mod.rs)
- [lib/storage/src/content_manager/consensus_shadow/tests.rs](lib/storage/src/content_manager/consensus_shadow/tests.rs)
- [lib/storage/src/content_manager/consensus_state_machine/state/apply.rs](lib/storage/src/content_manager/consensus_state_machine/state/apply.rs)
- [lib/storage/src/content_manager/consensus_state_machine/state/plan.rs](lib/storage/src/content_manager/consensus_state_machine/state/plan.rs)
- [lib/storage/src/content_manager/consensus_state_machine/tests/ops.rs](lib/storage/src/content_manager/consensus_state_machine/tests/ops.rs)
- [lib/storage/src/content_manager/consensus_state_machine/tests/prop.rs](lib/storage/src/content_manager/consensus_state_machine/tests/prop.rs)
- [lib/storage/src/content_manager/mod.rs](lib/storage/src/content_manager/mod.rs)
- [lib/storage/src/content_manager/toc/collection_container.rs](lib/storage/src/content_manager/toc/collection_container.rs)
- [lib/storage/tests/integration/consensus_action_applier_tests.rs](lib/storage/tests/integration/consensus_action_applier_tests.rs)
- [lib/storage/tests/integration/main.rs](lib/storage/tests/integration/main.rs)
- [lib/storage/tests/integration/payload_index_tests.rs](lib/storage/tests/integration/payload_index_tests.rs)
- [tests/consensus_tests/test_consensus_compaction.py](tests/consensus_tests/test_consensus_compaction.py)

</details>



## Purpose and Scope

This document describes Qdrant's implementation of the Raft consensus protocol for distributed cluster coordination. The Raft protocol is used exclusively for **cluster topology and metadata synchronization**—including peer membership, collection creation/deletion, shard distribution, and configuration changes. It does **not** handle point-level data replication, which uses a separate clock-tag based system (see [Write Consistency and Replication](#6.3)).

For information about shard distribution and data replication across the cluster, see [Shards and Replica Sets](#2.4). For details on cluster failure detection and recovery, see [Peer Failure Detection and Recovery](#7.3).

Sources: [lib/storage/src/content_manager/consensus_manager.rs:86-118]()

## Raft Overview in Qdrant

Qdrant integrates the `raft` crate to manage a consistent, ordered log of cluster metadata operations. Each node runs a Raft state machine, and only the **leader** can propose changes to the cluster state.

### What Goes Through Consensus

Consensus operations are encapsulated in the `ConsensusOperations` enum [lib/storage/src/content_manager/mod.rs:50-72]():

| Operation | Description |
|-----------|-------------|
| `CollectionMeta` | Create/Delete collections, update configs, or manage shard transfers/resharding [lib/storage/src/content_manager/mod.rs:51-51]() |
| `AddPeer` | Register a new peer ID and its P2P URI in the cluster [lib/storage/src/content_manager/mod.rs:52-55]() |
| `RemovePeer` | Evict a peer from the Raft voter/learner set [lib/storage/src/content_manager/mod.rs:56-56]() |
| `UpdatePeerMetadata` | Synchronize arbitrary metadata (e.g., node labels) across the cluster [lib/storage/src/content_manager/mod.rs:57-60]() |
| `UpdateClusterMetadata` | Global key-value storage for cluster-wide settings [lib/storage/src/content_manager/mod.rs:61-64]() |
| `SetQuotaConfig` | Replace cluster-wide resource quota config on every peer [lib/storage/src/content_manager/mod.rs:66-66]() |
| `RequestSnapshot` | Trigger a cluster snapshot request [lib/storage/src/content_manager/mod.rs:67-67]() |
| `ReportSnapshot` | Acknowledge the success or failure of a snapshot installation [lib/storage/src/content_manager/mod.rs:68-71]() |

Sources: [lib/storage/src/content_manager/mod.rs:50-72](), [lib/storage/src/content_manager/consensus_manager.rs:33-35]()

## Consensus Architecture

The consensus system bridges the natural language concepts of "cluster agreement" to code entities like `RawNode`, `ConsensusManager`, and `RaftService`.

### Natural Language to Code Entity Mapping (Architecture)

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UserProposal["User metadata change request"]
        ClusterAgreement["Cluster-wide agreement"]
        NetworkComm["Peer-to-peer communication"]
    end

    subgraph "Code_Entity_Space"
        Dispatcher["Dispatcher (storage/dispatcher.rs)"]
        ConsensusThread["ConsensusLoop (src/consensus.rs)"]
        RaftNode["RawNode<ConsensusState>"]
        StateRef["ConsensusManager (storage/consensus_manager.rs)"]
        RaftService["RaftService (tonic/api/raft_api.rs)"]
        WAL["ConsensusOpWal (storage/consensus/consensus_wal.rs)"]
    end

    UserProposal --> Dispatcher
    Dispatcher -->|"propose_consensus_op"| ConsensusThread
    ConsensusThread -->|"node.propose()"| RaftNode
    RaftNode -->|"Storage trait"| StateRef
    StateRef -->|"append_entries()"| WAL
    RaftNode -->|"Ready::messages"| NetworkComm
    NetworkComm --> RaftService
    RaftService -->|"Message::FromPeer"| ConsensusThread
    
    ClusterAgreement -.->|"apply_entries()"| StateRef
```

Sources: [lib/storage/src/content_manager/consensus_manager.rs:86-118](), [lib/storage/src/content_manager/consensus/consensus_wal.rs:17-45]()

## State Machine Actions, Plan, and Apply

The consensus state machine separates the validation and planning phase from the actual mutation execution phase. When an operation is evaluated, the `ClusterState` produces a set of discrete `Action` items (e.g., `CreateCollection`, `SetReplicaState`, `AddPeer`) [lib/storage/src/content_manager/consensus_state_machine/state/plan.rs:46-106]().

### Planning and Application Flow

```mermaid
graph LR
    subgraph "Planning_Phase"
        Op[ConsensusOperations] --> CS[ClusterState::plan_...]
        CS -->|Result<Actions>| Act[Vec<Action>]
    end

    subgraph "Application_Phase"
        Act --> CM[ConsensusManager::apply_action]
        CM -->|Storage action| TOC[TableOfContent::apply_action]
        CM -->|Persistent metadata| Pers[Persistent Storage]
    end
```

- **Planning (`ClusterState`)**: Validates against current cluster metadata (e.g., checking if a collection already exists or checking max collection limits) and returns a deterministic list of `Action` items [lib/storage/src/content_manager/consensus_state_machine/state/plan.rs:46-106]().
- **Applying (`ConsensusManager` & `TableOfContent`)**: The `ConsensusManager::apply_action` method dispatches each `Action` either to persistent state management (e.g., `AddPeer`, `SetPeerMetadata`) or delegates container-level mutations (e.g., `CreateCollection`, `SetReplicaState`) to the `CollectionContainer` implementation provided by `TableOfContent` [lib/storage/src/content_manager/consensus_manager/action_applier.rs:8-78](), [lib/storage/src/content_manager/toc/collection_container.rs:24-34]().

Sources: [lib/storage/src/content_manager/consensus_state_machine/state/plan.rs:40-106](), [lib/storage/src/content_manager/consensus_manager/action_applier.rs:6-79](), [lib/storage/src/content_manager/toc/collection_container.rs:24-34]()

## Shadow Mode and Validation

To ensure that direct collection metadata operations and consensus-driven actions remain strictly synchronized without risking production stability during upgrades or refactors, Qdrant provides a **Shadow State Machine** (`ShadowStateMachine`) [lib/storage/src/content_manager/consensus_shadow/mod.rs:48-52]().

### Shadow Mode Configurations
- `Disabled`: Shadow validation is turned off [lib/storage/src/content_manager/consensus_shadow/mod.rs:27-28]().
- `Log`: Runs the shadow state machine alongside operations and logs warnings/errors if divergence is detected [lib/storage/src/content_manager/consensus_shadow/mod.rs:29-29](), [lib/storage/src/content_manager/consensus_shadow/mod.rs:119-123]().
- `Panic`: Immediately panics upon detecting any divergence between the operational state and the pure consensus state machine model [lib/storage/src/content_manager/consensus_shadow/mod.rs:30-30](), [lib/storage/src/content_manager/consensus_shadow/mod.rs:111-117]().

Sources: [lib/storage/src/content_manager/consensus_shadow/mod.rs:23-45](), [lib/storage/src/content_manager/consensus_shadow/mod.rs:48-124]()

## Data Flow: Proposing a Change

When a user initiates a metadata change (e.g., creating a collection via REST), the request follows this path:

1. **API Layer**: The request hits the gRPC service or REST/dispatcher layer.
2. **Consensus Propose**: The `ConsensusManager` sends the operation via `propose_sender` (an `OperationSender`) [lib/storage/src/content_manager/consensus_manager.rs:104-107]().
3. **Consensus Thread**: The consensus loop receives the message and calls `node.propose()`.
4. **Persistence**: The `ConsensusManager` writes the entry to the `ConsensusOpWal` via the `Storage` trait implementation [lib/storage/src/content_manager/consensus_manager.rs:91-91](), [lib/storage/src/content_manager/consensus/consensus_wal.rs:17-27]().
5. **Replication**: The node sends `RaftMessage` bytes to other peers via the gRPC raft service.

Sources: [lib/storage/src/content_manager/consensus_manager.rs:86-118](), [lib/storage/src/content_manager/consensus/consensus_wal.rs:17-27]()

## Consensus State Management

The `ConsensusManager` manages the state machine and persistence.

### Persistent State (`raft_state.json`)

Qdrant persists critical Raft state via the `Persistent` struct:
- `RaftState`: Current term, vote, and commit index (`HardState`) and voters/learners (`ConfState`) [lib/storage/src/content_manager/consensus_manager.rs:87-87]().
- `latest_snapshot_meta`: Metadata about the last applied snapshot [lib/storage/src/content_manager/consensus_manager.rs:136-136]().
- `peer_address_by_id`: Mapping of Peer IDs to P2P URIs [lib/storage/src/content_manager/consensus_manager.rs:61-62]().

Sources: [lib/storage/src/content_manager/consensus_manager.rs:86-118]()

## Metadata Synchronization and Snapshots

When a peer lags too far behind or a new node joins a compacted cluster, the leader sends a Raft Snapshot.

### Snapshot Components

The `SnapshotData` struct contains the entire cluster state [lib/storage/src/content_manager/consensus_manager.rs:58-70]():
- `collections_data`: All collection definitions (`collection_state::State`) and aliases [lib/storage/src/content_manager/consensus_manager.rs:60-60]().
- `address_by_id`: The cluster topology mapping IDs to URIs [lib/storage/src/content_manager/consensus_manager.rs:61-62]().
- `metadata_by_id`: Arbitrary peer-specific metadata [lib/storage/src/content_manager/consensus_manager.rs:63-65]().
- `cluster_metadata`: Global key-value settings [lib/storage/src/content_manager/consensus_manager.rs:66-67]().
- `quota_config`: Global resource limits [lib/storage/src/content_manager/consensus_manager.rs:68-70]().

### WAL Compaction

To prevent the WAL from growing indefinitely, Qdrant compacts entries. When a snapshot is applied, the `ConsensusOpWal` is cleared to ensure consistency [lib/storage/src/content_manager/consensus_manager.rs:129-146](). 

Sources: [lib/storage/src/content_manager/consensus_manager.rs:58-70](), [lib/storage/src/content_manager/consensus_manager.rs:129-146]()

## Key Functions and Classes

| Entity | Location | Role |
|--------|----------|------|
| `ConsensusManager` | `lib/storage/src/content_manager/consensus_manager.rs` | Implementation of Raft's `Storage` trait; manages WAL, state, and snapshot application [lib/storage/src/content_manager/consensus_manager.rs:86-118]() |
| `ConsensusOpWal` | `lib/storage/src/content_manager/consensus/consensus_wal.rs` | Disk-backed Write-Ahead Log for Raft entries using the `wal` crate |
| `ShadowStateMachine` | `lib/storage/src/content_manager/consensus_shadow/mod.rs` | Runs parallel state machine execution to detect state divergences and test consistency [lib/storage/src/content_manager/consensus_shadow/mod.rs:48-52]() |
| `ClusterState` | `lib/storage/src/content_manager/consensus_state_machine/state/plan.rs` | Evaluates incoming operations into planned atomic mutations (`Action`) |

Sources: [lib/storage/src/content_manager/consensus_manager.rs:86-118](), [lib/storage/src/content_manager/consensus_shadow/mod.rs:48-52](), [lib/storage/src/content_manager/consensus_state_machine/state/plan.rs:40-45]()

---

# Page: Shard Transfers and Resharding

# Shard Transfers and Resharding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/collection/clean.rs](lib/collection/src/collection/clean.rs)
- [lib/collection/src/collection/shard_transfer.rs](lib/collection/src/collection/shard_transfer.rs)
- [lib/collection/src/collection/sharding_keys.rs](lib/collection/src/collection/sharding_keys.rs)
- [lib/collection/src/operations/cluster_ops.rs](lib/collection/src/operations/cluster_ops.rs)
- [lib/collection/src/operations/conversions.rs](lib/collection/src/operations/conversions.rs)
- [lib/collection/src/shards/replica_set/mod.rs](lib/collection/src/shards/replica_set/mod.rs)
- [lib/collection/src/shards/shard_holder/mod.rs](lib/collection/src/shards/shard_holder/mod.rs)
- [lib/collection/src/shards/shard_holder/resharding.rs](lib/collection/src/shards/shard_holder/resharding.rs)
- [lib/storage/src/content_manager/consensus_state_machine/action.rs](lib/storage/src/content_manager/consensus_state_machine/action.rs)
- [lib/storage/src/content_manager/toc/action_applier.rs](lib/storage/src/content_manager/toc/action_applier.rs)
- [lib/storage/src/content_manager/toc/create_collection.rs](lib/storage/src/content_manager/toc/create_collection.rs)
- [lib/storage/tests/integration/action_applier_tests.rs](lib/storage/tests/integration/action_applier_tests.rs)
- [lib/storage/tests/integration/alias_tests.rs](lib/storage/tests/integration/alias_tests.rs)
- [src/common/collections.rs](src/common/collections.rs)
- [tests/consensus_tests/test_drop_replica_condition.py](tests/consensus_tests/test_drop_replica_condition.py)

</details>



## Purpose and Scope

This document describes the mechanisms for moving shards between peers in a Qdrant cluster and for changing the number of shards through resharding. Shard transfers enable rebalancing data across nodes, creating replicas, and handling failures. Resharding allows scaling the number of shards up or down to adjust data distribution.

For information about the consensus protocol that coordinates these operations, see [Raft Consensus Protocol](7.1). For information about replica state management, see [Shards and Replica Sets](2.4).

---

## Shard Transfer Overview

Shard transfers move shard data from one peer to another. Each transfer is represented by a `ShardTransfer` struct and managed centrally via `ShardHolder`, which persists active transfers to disk [lib/collection/src/shards/shard_holder/mod.rs:68]().

### Transfer Configuration

```mermaid
graph TB
    subgraph "ShardHolder & ShardTransfer [lib/collection/src/shards/shard_holder/mod.rs]"
        SH["ShardHolder"] --> ST_Disk["shard_transfers: SaveOnDisk&lt;HashSet&lt;ShardTransfer&gt;&gt;"]
        ST_Disk --> ST["ShardTransfer"]
    end
    
    subgraph "Transfer Attributes [lib/collection/src/shards/transfer/mod.rs]"
        ST --> shard_id["shard_id: ShardId"]
        ST --> to_shard_id["to_shard_id: Option&lt;ShardId&gt;"]
        ST --> from["from: PeerId"]
        ST --> to["to: PeerId"]
        ST --> method["method: Option&lt;ShardTransferMethod&gt;"]
    end
    
    subgraph "ShardTransferMethod Enum [lib/collection/src/shards/transfer/mod.rs]"
        STM["ShardTransferMethod"]
        STM --> WalDelta["WalDelta"]
        STM --> StreamRecords["StreamRecords"]
        STM --> Snapshot["Snapshot"]
        STM --> ReshardingStreamRecords["ReshardingStreamRecords"]
    end
    
    method -.-> STM
```

**Sources:** [lib/collection/src/shards/shard_holder/mod.rs:68-93](), [lib/collection/src/shards/transfer/mod.rs:100-179]()

### Transfer Lifecycle

The transfer process is orchestrated by consensus actions like `SpawnTransferDriver` and `StopTransferDriver` [lib/storage/src/content_manager/consensus_state_machine/action.rs:167-188](), moving through specific stages defined in `TransferStage`.

```mermaid
stateDiagram-v2
    [*] --> Proxifying: "Setup Proxy Shards"
    Proxifying --> Plunging: "Apply In-flight Updates"
    Plunging --> Transferring: "Data Migration"
    
    state Transferring {
        direction LR
        Snapshot_Method --> Recovering: "Apply Snapshot"
        Stream_Method --> FlushingQueue: "Sync Residual Updates"
    }
    
    Transferring --> WaitingConsensus: "Await Raft Confirmation"
    WaitingConsensus --> Finalizing: "Un-proxify Shards"
    Finalizing --> [*]
```

| Stage | Description |
|-------|-------------|
| `Proxifying` | Setting up queue/forward proxy on source shard [lib/collection/src/shards/transfer/mod.rs:35](). |
| `Plunging` | Waiting for pending operations in the update queue to be processed [lib/collection/src/shards/transfer/mod.rs:37](). |
| `CreatingSnapshot` | Creating snapshot of the shard (snapshot method only) [lib/collection/src/shards/transfer/mod.rs:39](). |
| `Transferring` | Transferring data to remote (snapshot file or record batches) [lib/collection/src/shards/transfer/mod.rs:41](). |
| `Recovering` | Remote is recovering/applying the transferred data [lib/collection/src/shards/transfer/mod.rs:43](). |
| `FlushingQueue` | Transferring queued updates accumulated during transfer [lib/collection/src/shards/transfer/mod.rs:45](). |
| `Finalizing` | Finalizing transfer (un-proxifying) [lib/collection/src/shards/transfer/mod.rs:49](). |

**Sources:** [lib/collection/src/shards/transfer/mod.rs:33-50](), [lib/storage/src/content_manager/consensus_state_machine/action.rs:167-188]()

---

## Transfer Methods

The default transfer method is determined by `Collection::default_shard_transfer_method` [lib/collection/src/collection/shard_transfer.rs:123-128](), defaulting to `Snapshot` for Qdrant 1.18.0+ or `StreamRecords` when legacy optimizations apply.

### WAL Delta Transfer

WAL Delta transfer sends incremental updates from the Write-Ahead Log. This method is preferred when the target replica is already partially synchronized.

**Process:**
1. A `QueueProxyShard` is created wrapping the source local shard [lib/collection/src/shards/queue_proxy_shard.rs:82-91]().
2. The `QueueProxyShard` tracks updates via the WAL of the wrapped shard, avoiding memory overhead [lib/collection/src/shards/queue_proxy_shard.rs:66-68]().
3. `wal_keep_from` is used to prevent the `UpdateHandler` from truncating WAL entries required for the transfer [lib/collection/src/update_handler.rs:106-110]().
4. Batches are sent to the `RemoteShard` using a byte budget or operation count [lib/collection/src/shards/queue_proxy_shard.rs:43-50]().

**Sources:** [lib/collection/src/shards/queue_proxy_shard.rs:59-136](), [lib/collection/src/update_handler.rs:106-110]()

### Stream Records Transfer

Stream Records transfer sends points in batches. It is used when a full re-sync is required without using snapshots.

**Process:**
1. The source shard is wrapped in a `ForwardProxyShard` [lib/collection/src/shards/forward_proxy_shard.rs:107-116]().
2. The `ForwardProxyShard` blocks data updating operations using an `update_lock` while a batch is being transferred to ensure consistency [lib/collection/src/shards/forward_proxy_shard.rs:113-115]().
3. `PreparedTransferBatch` holds the update lock during the gRPC upsert to the remote peer [lib/collection/src/shards/forward_proxy_shard.rs:64-73]().

**Sources:** [lib/collection/src/shards/forward_proxy_shard.rs:101-159](), [lib/collection/src/shards/forward_proxy_shard.rs:64-99]()

### Snapshot Transfer

Snapshot transfer creates a full shard snapshot and transfers it as a single file. Streaming operations enforce `SNAPSHOT_STREAM_WRITE_IDLE_TIMEOUT` (5 minutes) and a buffer size of `SNAPSHOT_STREAM_BUFFER_SIZE` (4 MiB) [lib/collection/src/shards/shard_holder/mod.rs:77-81]().

**Process:**
1. The source node generates a snapshot [lib/collection/src/shards/local_shard/mod.rs:11-12]().
2. The `LocalShard` uses its update lock to block updates during critical sections of snapshot creation [lib/collection/src/shards/local_shard/mod.rs:134-145]().
3. The destination node recovers the snapshot, tracking recovery progress via `RecoveryStage` (Downloading, Unpacking, Restoring) [lib/collection/src/shards/transfer/mod.rs:73-81]().

**Sources:** [lib/collection/src/shards/local_shard/mod.rs:134-145](), [lib/collection/src/shards/transfer/mod.rs:73-91](), [lib/collection/src/shards/shard_holder/mod.rs:77-81]()

### Resharding Stream Records

Used during resharding when points must be re-distributed based on a new hash ring. The initial replica state depends on the resharding direction (Up -> `Resharding`, Down -> `ReshardingScaleDown`) [lib/collection/src/collection/shard_transfer.rs:134-155]().

**Sources:** [lib/collection/src/collection/shard_transfer.rs:134-158](), [lib/collection/src/shards/shard_holder/resharding.rs:13-16]()

---

## Proxy Shards During Transfer

Proxy shards wrap `LocalShard` instances to intercept and handle updates during the transfer process.

### ForwardProxyShard
Used during `StreamRecords` and `ReshardingStreamRecords`. It wraps a `LocalShard` and a `RemoteShard`, forwarding all operations to the remote peer [lib/collection/src/shards/forward_proxy_shard.rs:107-116]().

### QueueProxyShard
Used during `WalDelta` and `Snapshot` transfers. It ensures that updates occurring during the long-running snapshot/transfer process are not lost by keeping them in the WAL [lib/collection/src/shards/queue_proxy_shard.rs:59-68]().

**Sources:** [lib/collection/src/shards/forward_proxy_shard.rs:101-116](), [lib/collection/src/shards/queue_proxy_shard.rs:59-91]()

---

## Resharding Process

Resharding allows changing the shard distribution of a collection. It is managed via `ReshardState` persisted in `RESHARDING_STATE_FILE` inside `ShardHolder` [lib/collection/src/shards/shard_holder/mod.rs:69]().

### Resharding State and Stages

The `ReshardingStage` enum defines the progress of a resharding operation:

| Stage | Description |
|-------|-------------|
| `MigratingPoints` | Initial stage where points are being transferred to new shards. |
| `ReadHashRingCommitted` | Points migration is complete; consensus has switched read operations to the new ring [lib/collection/src/collection/resharding.rs:119](). |
| `WriteHashRingCommitted` | Consensus has switched write operations to the new ring [lib/collection/src/collection/resharding.rs:169](). |

**Sources:** [lib/collection/src/shards/shard_holder/resharding.rs:20-26](), [lib/collection/src/collection/resharding.rs:111-129]()

### Resharding Workflow

```mermaid
graph TD
    subgraph "ShardHolder Component [lib/collection/src/shards/shard_holder/resharding.rs]"
        SH_State["resharding_state: SaveOnDisk&lt;Option&lt;ReshardState&gt;&gt;"]
        SH_Rings["rings: HashMap&lt;Option&lt;ShardKey&gt;, HashRingRouter&gt;"]
    end

    API["Collection::start_resharding()"] --> Check["ShardHolder::check_start_resharding()"]
    Check --> Start["start_resharding_unchecked()"]
    Start --> SetState["ShardHolder::set_resharding_state()"]
    SetState --> Mig["MigratingPoints"]
    Mig --> CRC["commit_read_hashring()"]
    CRC --> CWC["commit_write_hashring()"]
    CWC --> Fin["finish_resharding()"]
```

**Sources:** [lib/collection/src/shards/shard_holder/resharding.rs:37-134](), [lib/collection/src/collection/resharding.rs:25-106]()

### Hash Ring Integration
During resharding, the `HashRingRouter` handles the transition.
- `set_resharding_state`: Validates routing rings, configures active shard placements, and updates consensus stage [lib/collection/src/shards/shard_holder/resharding.rs:43-74]().
- `commit_read_hashring`: Invalidates clean state for shards that points were copied out of to ensure consistency [lib/collection/src/collection/resharding.rs:132-155]().

**Sources:** [lib/collection/src/shards/shard_holder/resharding.rs:43-85](), [lib/collection/src/collection/resharding.rs:108-158]()

---

## Consistency and Safety

### Idempotency
Operations are designed to be idempotent to handle consensus replays. `check_start_resharding` verifies if a matching state is already present before proceeding, allowing partial-apply recovery [lib/collection/src/shards/shard_holder/resharding.rs:86-134]().

### Update Locks
`LocalShard` provides an update operation lock (`RwLock`). Write locks are held for updates, while read locks are held for critical sections like `scroll` operations during resharding to ensure a consistent point-in-time view [lib/collection/src/shards/local_shard/mod.rs:130-145]().

### Rate Limiting
`LocalShard` supports rate limiters to prevent shard transfer operations from overwhelming node resources [lib/collection/src/shards/local_shard/mod.rs:125-126]().

**Sources:** [lib/collection/src/shards/shard_holder/resharding.rs:86-134](), [lib/collection/src/shards/local_shard/mod.rs:125-145](), [lib/collection/src/update_handler.rs:125-131]()

---

# Page: Peer Failure Detection and Recovery

# Peer Failure Detection and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/src/grpc/dynamic_channel_pool.rs](lib/api/src/grpc/dynamic_channel_pool.rs)
- [lib/api/src/grpc/transport_channel_pool.rs](lib/api/src/grpc/transport_channel_pool.rs)
- [lib/collection/src/operations/cluster_ops.rs](lib/collection/src/operations/cluster_ops.rs)
- [lib/collection/src/operations/conversions.rs](lib/collection/src/operations/conversions.rs)
- [src/common/collections.rs](src/common/collections.rs)
- [src/consensus.rs](src/consensus.rs)
- [src/main.rs](src/main.rs)
- [src/settings.rs](src/settings.rs)
- [src/tonic/mod.rs](src/tonic/mod.rs)
- [tests/consensus_tests/auth_tests/test_internal_auth.py](tests/consensus_tests/auth_tests/test_internal_auth.py)
- [tests/consensus_tests/test_drop_replica_condition.py](tests/consensus_tests/test_drop_replica_condition.py)

</details>



## Purpose and Scope

This document describes how Qdrant detects failures in shard replicas across distributed peers and automatically recovers from them. When a replica becomes unresponsive or fails to process updates, the system marks the replica as dead and initiates recovery through shard transfers.

Peer failure detection is tightly integrated with the Raft consensus protocol to ensure cluster metadata consistency, while health checking mechanisms and transport channel pools ensure that individual nodes maintain robust communication channels and report their status accurately.

**Sources**: [lib/collection/src/shards/replica_set/mod.rs:93-122]()

## Overview

Peer failure detection and recovery operates at the `ShardReplicaSet` level, where each replica set maintains its own failure tracking and coordinates recovery through consensus. The system uses a two-phase approach:

1. **Local Detection**: Failed replicas are first detected locally and tracked in a temporary `locally_disabled_peers::Registry` [lib/collection/src/shards/replica_set/locally_disabled_peers.rs:1-20]().
2. **Consensus Notification**: After a configurable delay, failures are reported to consensus through the `notify_peer_failure_cb` callback [lib/collection/src/shards/replica_set/mod.rs:970-985]().

This approach prevents transient network issues from triggering unnecessary cluster-wide state changes while ensuring persistent failures are handled promptly.

**Sources**: [lib/collection/src/shards/replica_set/mod.rs:93-122](), [lib/collection/src/shards/replica_set/mod.rs:101-105]()

## Failure Detection Mechanisms

### Update Failure Detection

The primary mechanism for detecting failures is through failed update operations. When a replica fails to apply an update, the system evaluates whether the failure should trigger deactivation.

Title: **Update Failure Detection Flow**
```mermaid
graph TB
    UPDATE["ShardReplicaSet::update_with_consistency()"]
    EXECUTE["Execute update on all replicas"]
    EVALUATE["Evaluate results"]
    SUFFICIENT{"Sufficient<br/>successes?"}
    HASFAILURES{"Has<br/>failures?"}
    HANDLEFAILURES["handle_failed_replicas()"]
    ADDLOCAL["add_locally_disabled()"]
    NOTIFYDELAY["Schedule consensus<br/>notification"]
    SUCCESS["Return success"]
    ERROR["Return error"]
    
    UPDATE --> EXECUTE
    EXECUTE --> EVALUATE
    EVALUATE --> SUFFICIENT
    SUFFICIENT -->|Yes| HASFAILURES
    SUFFICIENT -->|No| ERROR
    HASFAILURES -->|Yes| HANDLEFAILURES
    HASFAILURES -->|No| SUCCESS
    HANDLEFAILURES --> ADDLOCAL
    ADDLOCAL --> NOTIFYDELAY
    NOTIFYDELAY --> SUCCESS
```

**Sources**: [lib/collection/src/shards/replica_set/update.rs:145-200](), [lib/collection/src/shards/replica_set/update.rs:356-539]()

### Error Type Classification

The system distinguishes between transient and non-transient errors during update execution. Non-transient errors (like malformed requests) are generally not treated as peer failures unless they succeed on some replicas but fail on others, suggesting a state divergence [lib/collection/src/shards/replica_set/update.rs:415-450]().

### Replica State Transitions

Replicas move through various states managed by the `ReplicaSetState`. A failure typically moves a replica from `Active` to `Dead`.

Title: **Replica State Machine**
```mermaid
stateDiagram-v2
    [*] --> Initializing
    Initializing --> Active: Consensus Activate
    Active --> Dead: Update Failure
    Dead --> Partial: Transfer Started
    Partial --> Recovery: Snapshot/WAL Delta
    Recovery --> Active: Transfer Finished
    Active --> Listener: User Promote
    Listener --> Active: User Promote
```

**Sources**: [lib/collection/src/shards/replica_set/mod.rs:55-88](), [lib/collection/src/shards/replica_set/replica_set_state.rs:20-54]()

## Health Checking and Readiness

Qdrant exposes health check endpoints (such as gRPC Health Checking via `HealthService` and internal readiness metrics) to determine whether a node is ready to accept production traffic.

Title: **Health Service Component Space**
```mermaid
graph TD
    CLIENT["Client / Prober"]
    HEALTH_SRV["HealthService<br/>(src/tonic/mod.rs:80)"]
    SERVING["ServingStatus::Serving<br/>(src/tonic/mod.rs:88)"]
    
    CLIENT -->|gRPC HealthCheck| HEALTH_SRV
    HEALTH_SRV --> SERVING
```

**Sources**: [src/tonic/mod.rs:78-94]()

## Transport Channel Pools and Interceptors

Communication between cluster peers utilizes managed gRPC channel pools (`TransportChannelPool` and `DynamicChannelPool`) to optimize network reuse, handle reconnects, and inject authentication headers.

Title: **Transport Channel Pool Architecture**
```mermaid
graph TB
    POOL["TransportChannelPool<br/>(lib/api/src/grpc/transport_channel_pool.rs:121)"]
    MAP["uri_to_pool:<br/>RwLock&lt;HashMap&lt;Uri, DynamicChannelPool&gt;&gt;"]
    DYN_POOL["DynamicChannelPool<br/>(lib/api/src/grpc/dynamic_channel_pool.rs:35)"]
    INTERCEPTOR["PoolInterceptor<br/>(lib/api/src/grpc/transport_channel_pool.rs:82)"]
    CHANNEL["Channel (Tonic)<br/>(lib/api/src/grpc/dynamic_channel_pool.rs:4)"]
    
    POOL --> MAP
    MAP --> DYN_POOL
    DYN_POOL --> CHANNEL
    POOL --> INTERCEPTOR
```

The `PoolInterceptor` automatically attaches the configured API key and sets default timeouts for all outgoing internal gRPC requests [lib/api/src/grpc/transport_channel_pool.rs:82-116](). Additionally, keepalive configurations (`DEFAULT_KEEPALIVE_INTERVAL` and `DEFAULT_KEEPALIVE_TIMEOUT`) prevent intermediate load balancers or NAT layers from silently terminating idle connections [lib/api/src/grpc/transport_channel_pool.rs:28-31]().

**Sources**: [lib/api/src/grpc/transport_channel_pool.rs:82-168](), [lib/api/src/grpc/dynamic_channel_pool.rs:35-106]()

## Locally Disabled Peers Registry

### Registry Structure

Each `ShardReplicaSet` maintains a `locally_disabled_peers` registry that tracks peers marked as dead locally before consensus notification.

Title: **locally_disabled_peers Registry Structure**
```mermaid
graph TB
    ShardReplicaSet["ShardReplicaSet<br/>(replica_set/mod.rs:97)"]
    LocallyDisabledPeers["locally_disabled_peers:<br/>parking_lot::RwLock&lt;Registry&gt;"]
    Registry["Registry<br/>(locally_disabled_peers.rs)"]
    InnerMap["inner:<br/>HashMap&lt;PeerId, Entry&gt;"]
    Entry["Entry {<br/>from_state: Option&lt;ReplicaState&gt;,<br/>added_at: Instant,<br/>notify_after: Duration<br/>}"]
    
    ShardReplicaSet --> LocallyDisabledPeers
    LocallyDisabledPeers --> Registry
    Registry --> InnerMap
    InnerMap --> Entry
```

**Sources**: [lib/collection/src/shards/replica_set/mod.rs:105](), [lib/collection/src/shards/replica_set/locally_disabled_peers.rs:1-108]()

## Consensus Notification and Synchronization

### Synchronization Process

When local failures persist past their threshold (`notify_after`), the collection triggers failure callbacks (`notify_peer_failure_cb`) that submit state transition proposals to the Raft consensus engine.

**Sources**: [lib/collection/src/collection/mod.rs:79-80](), [lib/collection/src/shards/replica_set/mod.rs:964-989]()

### Consensus Operations

Failure detection results in `ConsensusOperations` handled by the Table of Content (`ToC`).

| Operation | Description |
|-----------|-------------|
| `SetShardReplicaState` | Changes the state of a shard replica (e.g., to `Dead`) |
| `TransferShard` | Initiates a shard transfer to recover a dead replica |
| `ReportSnapshot` | Reports the status of a snapshot application during recovery |

**Sources**: [lib/storage/src/content_manager/consensus_manager.rs:156-168]()

## Automatic Recovery Process

### Shard Transfer Methods

Recovery can use different transfer methods depending on the peer versions and configuration:
1. **Snapshot**: A full point-in-time copy of the shard.
2. **WAL Delta**: Transferring only the missing operations from the Write-Ahead Log [tests/consensus_tests/test_shard_wal_delta_transfer.py:79-118]().

### Consensus WAL Clearing
To ensure consistency after a crash during recovery, the `ConsensusManager` checks if the last operation was a snapshot application. If the WAL contains entries older than the snapshot index, it clears the WAL to prevent re-applying stale operations.

**Sources**: [lib/storage/src/content_manager/consensus_manager.rs:113-140]()

## Summary of Key Components

| Component | Role |
|-----------|------|
| `ShardReplicaSet` | Core manager for shard replicas; handles update distribution and failure detection. |
| `DynamicChannelPool` | Pools and manages gRPC connections per target URI with keepalive guards. |
| `PoolInterceptor` | Injects timeouts and cluster authentication headers into outgoing gRPC calls [lib/api/src/grpc/transport_channel_pool.rs:82-116](). |
| `HealthService` | Implements the standard gRPC health check protocol (`HealthCheck`) [src/tonic/mod.rs:78-94](). |
| `ConsensusManager` | Manages Raft state, WAL, and proposes metadata operations. |

**Sources**: [lib/storage/src/content_manager/consensus_manager.rs:82-110](), [lib/api/src/grpc/transport_channel_pool.rs:82-116](), [src/tonic/mod.rs:78-94]()

---

# Page: Snapshots and Recovery

# Snapshots and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/collection/snapshots.rs](lib/collection/src/collection/snapshots.rs)
- [lib/collection/src/operations/snapshot_ops.rs](lib/collection/src/operations/snapshot_ops.rs)
- [lib/storage/src/content_manager/snapshots/mod.rs](lib/storage/src/content_manager/snapshots/mod.rs)

</details>



This page documents the snapshot creation, restoration, distributed versus local mode behaviors, and data consistency verification mechanisms in Qdrant. Snapshots capture the complete state of a shard, collection, or full storage instance at a point in time, enabling data durability, backups, and shard transfers.

As a parent page, this section provides a high-level architectural overview. For detailed technical mechanisms, see the child pages:
- [Snapshot Creation and Storage](#8.1) — Explain how collection and shard snapshots are created, stored locally or in S3, and managed via the snapshot API
- [Snapshot Recovery and Compatibility](#8.2) — Document snapshot restoration process, tar download/unpack, partial snapshots, and version migration

---

## Snapshot Architecture Overview

Qdrant implements a hierarchical snapshot system where higher-level snapshots aggregate lower-level components. The system coordinates operations across the `TableOfContent`, `Collection`, and `ShardReplicaSet` components.

### System Entity Mapping

The following diagram bridges the natural language concepts of snapshots to the specific code entities that manage them.

**Snapshot System-to-Code Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FullSnapshot["FullStorageSnapshot"]
        CollectionSnapshot["CollectionSnapshot"]
        ShardSnapshot["ShardSnapshot"]
        PartialSnapshot["PartialSnapshotDelta"]
    end

    subgraph "CodeEntitySpace"
        TOC["TableOfContent<br/>lib/storage/src/content_manager/toc.rs"]
        Coll["Collection<br/>lib/collection/src/collection/mod.rs"]
        RS["ShardReplicaSet<br/>lib/collection/src/shards/replica_set/mod.rs"]
        LShard["LocalShard<br/>lib/collection/src/shards/local_shard/mod.rs"]
        SnapManager["SnapshotStorageManager<br/>lib/collection/src/common/snapshots_manager.rs"]
    end

    FullSnapshot -- "do_create_full_snapshot" --> TOC
    CollectionSnapshot -- "create_snapshot" --> Coll
    ShardSnapshot -- "create_shard_snapshot" --> Coll
    PartialSnapshot -- "stream_shard_snapshot" --> Coll
    
    TOC -- "Uses" --> SnapManager
    Coll -- "Uses" --> SnapManager
    RS -- "Delegates to" --> LShard
    LShard -- "Writes to" --> Tar["common::tar_ext::BuilderExt"]
```

Sources: [lib/collection/src/collection/snapshots.rs:34-36](), [lib/storage/src/content_manager/snapshots/mod.rs:100-114](), [lib/collection/src/shards/replica_set/snapshots.rs:35-42]()

---

## Snapshot Creation and Storage

Snapshots can be created at the full-instance, collection, or individual shard level. Each level packages underlying data structures, configurations, and write-ahead logs (WAL) into an immutable `.snapshot` archive format.

Storage backends support saving these archives to local directories or remote object storage such as AWS S3 using the universal storage abstractions. Management APIs provide listing, deletion, and streaming capabilities.

For full details on creation pipelines, temporary staging, and storage management, see [Snapshot Creation and Storage](#8.1).

Sources: [lib/collection/src/collection/snapshots.rs:56-165](), [lib/storage/src/content_manager/snapshots/mod.rs:100-193]()

---

## Snapshot Recovery and Compatibility

Restoring a snapshot involves downloading the archive (if remote), verifying its checksum, unpacking the tar contents, and registering collections and shards back into the cluster state via consensus or local initialization.

When restoring in a distributed environment, the `SnapshotPriority` controls conflict resolution between incoming snapshot data and existing cluster replicas:
- **`Snapshot`**: Prefers snapshot data as the source of truth, overwriting current local state [lib/collection/src/operations/snapshot_ops.rs:23-31]().
- **`Replica`**: Prefers existing cluster replicas, using the snapshot only when no state is present [lib/collection/src/operations/snapshot_ops.rs:23-31]().
- **`NoSync`**: Restores locally without triggering cluster-wide synchronization [lib/collection/src/operations/snapshot_ops.rs:23-31]().

For full details on download strategies, tar unpacking, partial recoveries, and storage version migrations, see [Snapshot Recovery and Compatibility](#8.2).

Sources: [lib/collection/src/operations/snapshot_ops.rs:23-31](), [lib/storage/src/content_manager/snapshots/recover.rs:1-58]()

---

## Data Consistency Verification

To ensure data integrity during backups and migrations, Qdrant relies on cryptographic verification. Checksums (typically SHA256 hashes) are computed and stored in companion `.checksum` files alongside snapshot archives [lib/collection/src/operations/snapshot_ops.rs:149-158](). During recovery operations, the system validates the downloaded or local file against the provided checksum before unpacking or applying state changes [lib/storage/src/content_manager/snapshots/recover.rs:123-147]().

Sources: [lib/collection/src/operations/snapshot_ops.rs:149-158](), [lib/storage/src/content_manager/snapshots/recover.rs:123-147]()

---

# Page: Snapshot Creation and Storage

# Snapshot Creation and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/collection/snapshots.rs](lib/collection/src/collection/snapshots.rs)
- [lib/collection/src/operations/snapshot_ops.rs](lib/collection/src/operations/snapshot_ops.rs)
- [lib/collection/src/operations/snapshot_storage_ops.rs](lib/collection/src/operations/snapshot_storage_ops.rs)
- [lib/storage/src/content_manager/snapshots/mod.rs](lib/storage/src/content_manager/snapshots/mod.rs)

</details>



This page details the technical implementation of Qdrant's snapshot system. Snapshots provide a point-in-time backup of collections, individual shards, or the entire storage state. They are essential for disaster recovery, horizontal scaling (via shard transfers), and migrating data between environments.

## Overview

Qdrant supports three levels of snapshots:
1. **Full Snapshots**: A global archive containing all collections, their configurations, and aliases [lib/storage/src/content_manager/snapshots/mod.rs:116-128]().
2. **Collection Snapshots**: An archive of a single collection, including its configuration and all constituent shards [lib/collection/src/collection/snapshots.rs:57-64]().
3. **Shard Snapshots**: A granular archive of a specific shard, often used for internal replication or partial recovery [src/common/snapshots.rs:29-34]().

Snapshots can be stored on the **Local File System** or in **Amazon S3** (and compatible services like MinIO) via the `SnapshotStorageManager` [lib/collection/src/common/snapshots_manager.rs:50-57]().

Sources: [lib/storage/src/content_manager/snapshots/mod.rs:116-128](), [lib/collection/src/collection/snapshots.rs:57-64](), [lib/collection/src/common/snapshots_manager.rs:50-57]()

---

## Snapshot Storage Management

The `SnapshotStorageManager` enum abstracts the underlying storage backend. It routes operations like `store_file`, `list_snapshots`, and `delete_snapshot` to either local filesystem handlers or cloud storage [lib/collection/src/common/snapshots_manager.rs:50-57]().

### S3 Integration and Multipart Uploads
When configured for S3 or compatible object stores, Qdrant leverages the `object_store` crate. It supports multipart uploads for large snapshot files using `multipart_upload` [lib/collection/src/operations/snapshot_storage_ops.rs:102-106](), automatically adjusting chunk sizes via `get_appropriate_chunk_size` to stay within service limits (e.g., min 5 MB, max 5 GB per part, up to 10,000 parts, and a 5 TB maximum upload size) [lib/collection/src/operations/snapshot_storage_ops.rs:76-100](). Concurrency is bounded by resource budgets to prevent network saturation [lib/collection/src/operations/snapshot_storage_ops.rs:119-122]().

| Feature | Local Storage | S3 Storage |
| :--- | :--- | :--- |
| **Pathing** | Standard filesystem paths | S3 Keys (trimmed of `./` prefix) [lib/collection/src/operations/snapshot_storage_ops.rs:15-25]() |
| **Uploads** | Atomic file placement | Multipart Upload with concurrency limits [lib/collection/src/operations/snapshot_storage_ops.rs:102-149]() |
| **Checksums** | Stored in `.checksum` sidecar files [lib/collection/src/operations/snapshot_ops.rs:148-157]() | Managed via S3 object metadata |

Sources: [lib/collection/src/common/snapshots_manager.rs:50-57](), [lib/collection/src/operations/snapshot_storage_ops.rs:76-161](), [lib/collection/src/operations/snapshot_ops.rs:148-157]()

---

## Collection Snapshot Creation Flow

Creating a collection snapshot involves coordinating multiple shards and archiving their data along with collection-level metadata.

### The Creation Process
1. **Initialization**: A temporary file and directory are created within the global temporary path using `tempfile::Builder` [lib/collection/src/collection/snapshots.rs:73-97]().
2. **Shard Snapshotting**: The `Collection` iterates through its `ShardHolder`. For each shard replica set, it executes `replica_set.create_snapshot` asynchronously [lib/collection/src/collection/snapshots.rs:101-118]().
3. **Metadata Bundling**: The current collection version (`CollectionVersion`), `CollectionConfig`, shard key mapping (`ShardKeyMapping`), and payload index schema are serialized into the tar archive via `BuilderExt` [lib/collection/src/collection/snapshots.rs:129-151]().
4. **Finalization**: The archive is moved to its final destination via `SnapshotStorageManager::store_file` [lib/collection/src/collection/snapshots.rs:156-164]().

### Code Entity Space: Collection Snapshotting
```mermaid
graph TD
    subgraph "API Layer"
        A["create_snapshot (src/actix/api/snapshot_api.rs)"] --> B["do_create_snapshot (lib/storage/src/content_manager/snapshots/mod.rs)"]
    end

    subgraph "Storage Layer"
        B --> C["TableOfContent::create_snapshot"]
        C --> D["Collection::create_snapshot (lib/collection/src/collection/snapshots.rs)"]
    end

    subgraph "Shard Layer"
        D --> E["ShardReplicaSet::create_snapshot (lib/collection/src/shards/replica_set/snapshots.rs)"]
        E --> F["LocalShard::get_snapshot_creator (lib/collection/src/shards/local_shard/snapshot.rs)"]
    end

    subgraph "Archive Generation"
        F --> G["BuilderExt (common::tar_ext::BuilderExt)"]
        G --> H["snapshot_all_segments (lib/collection/src/shards/local_shard/snapshot.rs)"]
        H --> I["SnapshotStorageManager::store_file"]
    end
```
Sources: [lib/collection/src/collection/snapshots.rs:57-164](), [lib/collection/src/operations/snapshot_storage_ops.rs:102-161]()

---

## Local Shard Snapshotting

The `LocalShard` represents the physical data storage unit. Snapshotting it requires consistent views of segment storage and the Write-Ahead Log (WAL).

### Implementation Details
- **Flushing**: Pending updates are flushed to ensure durability before archival.
- **Segment Locking**: The `SegmentHolder` is read-locked to prevent concurrent segment merges or deletions during copying.
- **WAL Inclusion**: If `save_wal` is enabled, the WAL and current `applied_seq` are included in the archive [lib/collection/src/collection/snapshots.rs:108-115]().

### Shard Data Flow
```mermaid
graph LR
    subgraph "LocalShard Snapshotting"
        LS["LocalShard"] -- "1. Flush Updates" --> P["Plunger"]
        LS -- "2. Lock Segments" --> SH["SegmentHolder"]
        SH -- "3. Archive Segments" --> TAR["tar::Builder"]
        LS -- "4. Append WAL" --> WAL["WAL + applied_seq"]
        LS -- "5. Append Metadata" --> CLK["LocalShardClocks"]
        WAL --> TAR
        CLK --> TAR
    end
```
Sources: [lib/collection/src/collection/snapshots.rs:107-116](), [lib/collection/src/operations/snapshot_ops.rs:125-147]()

---

## Full Snapshot Creation

Full snapshots aggregate all collections across the entire cluster node. The `TableOfContent` (ToC) orchestrates this process.

1. **ToC Dispatch**: `_do_create_full_snapshot` iterates over all authorized collections [lib/storage/src/content_manager/snapshots/mod.rs:116-127]().
2. **Configuration Generation**: A `SnapshotConfig` is compiled, mapping each collection name to its corresponding snapshot file and documenting collection aliases [lib/storage/src/content_manager/snapshots/mod.rs:132-164]().
3. **Packaging**: Individual collection snapshots and the JSON config manifest are gathered into a single export container [lib/storage/src/content_manager/snapshots/mod.rs:183-193]().

Sources: [lib/storage/src/content_manager/snapshots/mod.rs:116-193]()

---

## Snapshot API, Recovery, and Priorities

Snapshots are managed via comprehensive REST and gRPC API endpoints. 

### Recovery Priorities
During recovery, the `SnapshotPriority` enum determines how conflicts with existing cluster states are resolved [lib/collection/src/operations/snapshot_ops.rs:20-31]():
- `Snapshot`: Overwrite existing data using the snapshot as the absolute source of truth.
- `Replica`: Retain current local replica state and synchronize from peers post-recovery.
- `NoSync`: Restore strictly without triggering synchronization behaviors.
- `ShardTransfer`: Reserved for internal shard migration workflows [lib/collection/src/operations/snapshot_ops.rs:28-30]().

### Code Entity Space: Recovery Pipeline
```mermaid
graph TD
    subgraph "API Layer"
        R1["upload_snapshot (src/actix/api/snapshot_api.rs)"] --> R2["do_save_uploaded_snapshot"]
        R3["recover_from_snapshot (src/tonic/api/snapshots_api.rs)"] --> R4["do_recover_from_snapshot"]
    end

    subgraph "Coordination Layer"
        R4 --> R5["_do_recover_from_snapshot (lib/storage/src/content_manager/snapshots/recover.rs)"]
        R5 --> R6["download_snapshot (lib/storage/src/content_manager/snapshots/download.rs)"]
    end

    subgraph "Execution Layer"
        R6 --> R7["Collection::restore_snapshot (lib/collection/src/collection/snapshots.rs)"]
        R7 --> R8["tar_unpack_file (common::tar_unpack::tar_unpack_file)"]
        R8 --> R9["ShardReplicaSet::restore_snapshot (lib/collection/src/shards/replica_set/snapshots.rs)"]
        R9 --> R10["LocalShard::restore_snapshot"]
    end
```
Sources: [lib/collection/src/operations/snapshot_ops.rs:20-31](), [lib/storage/src/content_manager/snapshots/recover.rs:1-88](), [lib/collection/src/collection/snapshots.rs:170-181]()

---

# Page: Snapshot Recovery and Compatibility

# Snapshot Recovery and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/shards/replica_set/snapshots.rs](lib/collection/src/shards/replica_set/snapshots.rs)
- [lib/common/common/src/tar_unpack.rs](lib/common/common/src/tar_unpack.rs)
- [lib/storage/src/content_manager/snapshots/download_tar.rs](lib/storage/src/content_manager/snapshots/download_tar.rs)
- [tests/consensus_tests/test_partial_snapshot.py](tests/consensus_tests/test_partial_snapshot.py)

</details>



Snapshot recovery in Qdrant is the process of restoring a collection or shard to a previous state using a `.snapshot` archive. This page details the technical implementation of the restoration pipeline, streaming tar downloads, security checks during unpacking, how data integrity is maintained through versioning, and the specialized handling of partial snapshots and distributed consistency.

## Snapshot Recovery Process and Streaming Ingestion

The recovery process is managed by the `TableOfContent` (ToC) and involves a transition from the API request layer down to the internal storage and shard logic. Rather than downloading entire snapshot files to disk before processing, Qdrant implements a streaming download and unpack mechanism.

### Data Flow and Component Interaction

The recovery lifecycle starts with an API call and proceeds through the following layers:

1.  **Request Handling**: The entry point for recovery is `do_recover_from_snapshot` [lib/storage/src/content_manager/snapshots/recover.rs:63-69]() or `recover_shard_snapshot` [src/common/snapshots.rs:159-169]().
2.  **Streaming Download & Unpack**: The `download_and_unpack_tar` function streams the HTTP response directly into the tar extractor using `TimeoutReader`, `CancellableReader`, and `HashingReader` wrappers [lib/storage/src/content_manager/snapshots/download_tar.rs:146-174]().
3.  **Tar Security & Unpacking**: Archives are processed via `tar_unpack_reader` [lib/common/common/src/tar_unpack.rs:19-47](), which validates entry types against allowed file types (directories, regular files, and GNU sparse files) before extraction.
4.  **Restoration Logic**: Core restoration logic resides in `ShardReplicaSet::restore_snapshot` and `LocalShard::restore_snapshot`, unpacking persistent data into the target directory [lib/collection/src/shards/replica_set/snapshots.rs:128-157]().

"Snapshot Recovery Sequence and Code Entities"
```mermaid
sequenceDiagram
    participant API as "RestAPI/gRPC"
    participant TOC as "TableOfContent"
    participant DL as "download_and_unpack_tar"
    participant TU as "tar_unpack_reader"
    participant SRS as "ShardReplicaSet"
    participant LS as "LocalShard"

    API->>TOC: "do_recover_from_snapshot"
    TOC->>DL: "download_and_unpack_tar(client, url, target_dir)"
    DL->>TU: "tar_unpack_reader(reader, dst)"
    TU-->>DL: "Archive Unpacked"
    DL-->>TOC: "Checksum / Success"
    TOC->>SRS: "restore_snapshot(snapshot_path, this_peer_id, is_distributed)"
    SRS->>LS: "LocalShard::restore_snapshot(snapshot_path)"
    LS-->>SRS: "Restored"
    SRS-->>TOC: "Shard Ready"
    TOC-->>API: "RecoveryComplete"
```
Sources: [lib/storage/src/content_manager/snapshots/download_tar.rs:146-174](), [lib/common/common/src/tar_unpack.rs:19-47](), [lib/collection/src/shards/replica_set/snapshots.rs:128-157]()

## Streaming Utilities and Safeguards

To ensure robustness over unreliable networks or large payloads, the streaming tar module implements several custom reader wrappers:

*   `TimeoutReader`: Implements an inactivity timeout (`STREAM_READ_TIMEOUT`) that resets upon successful reads to prevent stalls [lib/storage/src/content_manager/snapshots/download_tar.rs:34-89]().
*   `CancellableReader`: Wraps synchronous read operations to check a `CancellationToken` before executing, enabling immediate cancellation [lib/storage/src/content_manager/snapshots/download_tar.rs:92-110]().
*   `HashingReader`: Incrementally computes the SHA-256 hash of the stream as it is being read [lib/storage/src/content_manager/snapshots/download_tar.rs:112-144]().

"Streaming Ingestion Data Flow"
```mermaid
graph TD
    A["ReqwestResponseStream"] --> B["TimeoutReader"]
    B --> C["CancellableReader"]
    C --> D["HashingReader"]
    D --> E["tar_unpack_reader"]
    E --> F["DiskTargetDirectory"]
```
Sources: [lib/storage/src/content_manager/snapshots/download_tar.rs:34-174](), [lib/common/common/src/tar_unpack.rs:19-47]()

## Partial Snapshots and Shard Transfers

Partial snapshots optimize shard transfers and synchronization in distributed environments by transmitting only modified or new segments since a baseline manifest.

### Implementation and Locking
*   **Recovery Guards**: The system uses `ShardRecoveryGuard` and `ActiveRecoveries` to track progress and prevent concurrent conflicting recoveries [lib/collection/src/shards/shard_holder/mod.rs:100-103]().
*   **Locks**: `take_snapshot_recovery_lock` ensures exclusive, ordered access to a shard during recovery [lib/collection/src/shards/replica_set/snapshots.rs:103-126](). Concurrency for partial snapshots is managed via `try_take_partial_snapshot_recovery_lock` [lib/collection/src/shards/replica_set/snapshots.rs:84-88]().
*   **Test Validation**: Concurrent recovery requests are explicitly validated in test suites like `test_partial_snapshot_recovery_lock` to ensure proper rejection (HTTP 503) of overlapping requests [tests/consensus_tests/test_partial_snapshot.py:118-133]().

### Distributed Activation
After a shard snapshot is restored, it must be activated:
*   **Consensus Proposal**: In distributed mode, `toc.send_set_replica_state_proposal` transitions the shard to `ReplicaState::Active` via Raft [lib/storage/src/content_manager/snapshots/recover.rs:40-46]().
*   **Local Activation**: In standalone mode, `collection.set_shard_replica_state` updates the state locally [lib/storage/src/content_manager/snapshots/recover.rs:53-55]().

Sources: [lib/collection/src/shards/replica_set/snapshots.rs:84-126](), [tests/consensus_tests/test_partial_snapshot.py:118-133](), [lib/storage/src/content_manager/snapshots/recover.rs:28-58]()

## Storage Compatibility and Migration

Qdrant maintains version compatibility by embedding metadata within archives and verifying configurations against current binaries.

### Configuration and Versioning
*   **Version File**: Every snapshot contains a `version.json` file defining the collection version [lib/collection/src/collection/snapshots.rs:129-133]().
*   **Config Validation**: Upon recovery, `CollectionConfigInternal::load` runs, followed by `validate_and_warn` to ensure compatibility with the running binary [lib/storage/src/content_manager/snapshots/recover.rs:169-170]().
*   **Payload Schema**: The `PayloadIndexSchema` is restored from `PAYLOAD_INDEX_CONFIG_FILE` and registered in consensus if required [lib/storage/src/content_manager/snapshots/recover.rs:172-205]().

| Component | Responsibility | File Path |
| :--- | :--- | :--- |
| `SnapshotManifest` | Metadata tracking for partial and full shard snapshots | `lib/shard/src/snapshots/snapshot_manifest.rs` |
| `ShardReplicaSet` | Manages replica state and local replica recovery operations | `lib/collection/src/shards/replica_set/snapshots.rs` |
| `tar_unpack_reader` | Unpacks archive streams with safety checks on entry types | `lib/common/common/src/tar_unpack.rs` |

Sources: [lib/collection/src/collection/snapshots.rs:129-150](), [lib/storage/src/content_manager/snapshots/recover.rs:169-205](), [lib/common/common/src/tar_unpack.rs:19-47]()

## Snapshot Integrity and Failure Handling

Qdrant implements strict safeguards against data corruption during recovery.

1.  **Checksum Verification**: During download, if a checksum hash is supplied, the `HashingReader` output is compared against the expected value [lib/storage/src/content_manager/snapshots/recover.rs:136-147]().
2.  **Initializing Flag**: Before restoring a local replica, an `.initializing` flag file is created on disk [lib/collection/src/shards/replica_set/snapshots.rs:191](). If a crash occurs, this flag signals a failed recovery on startup, prompting the system to clear the corrupted path [lib/collection/src/shards/shard_config.rs:55]().
3.  **Atomic Move**: Unpacking takes place in a temporary directory and is moved to the final path only upon success [lib/storage/src/content_manager/snapshots/recover.rs:151-167]().

"Failure Handling and Cleanup Flow"
5
```mermaid
graph TD
    A["download_and_unpack_tar"] --> B["HashingReader Verify"]
    B --> C["CreateInitializingFlag"]
    C --> D["UnpackToTempDir"]
    D --> E["AtomicMoveToFinalPath"]
    E --> F["RemoveInitializingFlag"]
    B -- "Mismatch" --> G["AbortRecovery"]
    D -- "Crash" --> H["FlagPersistsOnDisk"]
    H --> I["StartupCleanupTriggered"]
```
Sources: [lib/storage/src/content_manager/snapshots/recover.rs:136-167](), [lib/collection/src/shards/replica_set/snapshots.rs:191-210]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [docs/redoc/master/openapi.json](docs/redoc/master/openapi.json)
- [lib/api/src/grpc/proto/collections.proto](lib/api/src/grpc/proto/collections.proto)
- [lib/api/src/grpc/qdrant.rs](lib/api/src/grpc/qdrant.rs)
- [lib/collection/src/common/snapshots_manager.rs](lib/collection/src/common/snapshots_manager.rs)
- [lib/common/common/src/flags.rs](lib/common/common/src/flags.rs)
- [lib/segment/src/data_types/collection_defaults.rs](lib/segment/src/data_types/collection_defaults.rs)
- [lib/storage/src/content_manager/collection_meta_ops.rs](lib/storage/src/content_manager/collection_meta_ops.rs)
- [lib/storage/src/content_manager/consensus_state_machine/mod.rs](lib/storage/src/content_manager/consensus_state_machine/mod.rs)
- [lib/storage/src/content_manager/toc/collection_meta_ops.rs](lib/storage/src/content_manager/toc/collection_meta_ops.rs)
- [lib/storage/src/content_manager/toc/mod.rs](lib/storage/src/content_manager/toc/mod.rs)
- [lib/storage/src/dispatcher.rs](lib/storage/src/dispatcher.rs)

</details>



This document provides a high-level overview of Qdrant's external API interfaces, supporting both REST and gRPC protocols. It outlines the architectural relationship between client requests and internal dispatchers, and introduces the core endpoints, services, and data structures.

For deep technical details, endpoint listings, service definitions, and conversion rules, refer to the child pages:
- [REST API Endpoints](#9.1)
- [gRPC API Services](#9.2)
- [Data Types and Conversions](#9.3)

## API Architecture Overview

Qdrant exposes two parallel API interfaces: a REST API powered by Actix Web and a gRPC API powered by Tonic. Both interfaces translate client requests into internal operations handled by the `Dispatcher` and `TableOfContent` components.

Title: API Layer to Code Entity Mapping
```mermaid
graph TB
    subgraph "Client Interfaces"
        REST_CLIENT["REST Client<br/>(HTTP/JSON)"]
        GRPC_CLIENT["gRPC Client<br/>(Protocol Buffers)"]
    end
    
    subgraph "API Layer - src/actix/"
        ACTIX["Actix Web Server<br/>Port 6333"]
        REST_HANDLERS["REST Handlers<br/>collections_api.rs<br/>points_api.rs<br/>cluster_api.rs"]
    end
    
    subgraph "API Layer - lib/api/"
        TONIC["Tonic gRPC Server<br/>Port 6334"]
        GRPC_SERVICES["gRPC Services<br/>PointsService<br/>CollectionsService<br/>SnapshotsService"]
        CONVERSIONS["conversions.rs<br/>gRPC ↔ Internal Types"]
    end
    
    subgraph "Service Layer - lib/storage/"
        DISPATCHER["Dispatcher<br/>dispatcher.rs"]
        TOC["TableOfContent<br/>Collection Manager"]
    end
    
    REST_CLIENT --> ACTIX
    GRPC_CLIENT --> TONIC
    
    ACTIX --> REST_HANDLERS
    TONIC --> GRPC_SERVICES
    
    REST_HANDLERS --> DISPATCHER
    GRPC_SERVICES --> CONVERSIONS
    CONVERSIONS --> DISPATCHER
    
    DISPATCHER --> TOC
```

**Sources:** [lib/api/src/grpc/conversions.rs:1-60](), [lib/storage/src/dispatcher.rs:25-54](), [docs/redoc/master/openapi.json:1-100]()

---

## 9.1 REST API Endpoints

The REST API provides HTTP/JSON endpoints for collection management, point CRUD, vector search, cluster administration, snapshots, and telemetry. The OpenAPI specification is automatically generated and maintained within the codebase.

For a comprehensive list of all routes, parameters, request bodies, response schemas, and details on the OpenAPI schema generation pipeline in `openapi/` and `tools/schema2openapi`, see [REST API Endpoints](#9.1).

**Sources:** [docs/redoc/master/openapi.json:1-222]()

---

## 9.2 gRPC API Services

The gRPC API provides high-performance, strongly-typed remote procedure calls over HTTP/2 using Protocol Buffers. It includes public services for client interactions as well as internal cluster communication services.

For detailed documentation on the gRPC services (`Collections`, `Points`, `Snapshots`, internal Raft service, and internal collections service), see [gRPC API Services](#9.2).

**Sources:** [lib/api/src/grpc/proto/collections.proto:1-159](), [lib/api/src/grpc/proto/points.proto:1-230]()

---

## 9.3 Data Types and Conversions

Qdrant uses strict data validation and type mapping to convert external representations (JSON objects or protobuf messages) into internal structures (`ExtendedPointId`, `Filter`, `VectorInternal`, etc.). 

Title: PointId Natural Language to Code Mapping
```mermaid
graph LR
    subgraph "External Representations"
        REST_NUM["REST: JSON number<br/>example: 42"]
        REST_UUID["REST: JSON string<br/>example: '550e8400-...'"]
        GRPC_NUM["gRPC: PointId.num<br/>uint64"]
        GRPC_UUID["gRPC: PointId.uuid<br/>string"]
    end
    
    subgraph "Internal Type [lib/segment/src/types.rs]"
        EXTENDED["ExtendedPointId<br/>(enum)"]
        NUMID["NumId(u64)"]
        UUIDID["Uuid(Uuid)"]
    end
    
    REST_NUM --> EXTENDED
    REST_UUID --> EXTENDED
    GRPC_NUM --> EXTENDED
    GRPC_UUID --> EXTENDED
    
    EXTENDED --> NUMID
    EXTENDED --> UUIDID
```

For a full reference on API data types, validation rules, and conversion functions between external and internal representations, see [Data Types and Conversions](#9.3).

**Sources:** [lib/segment/src/types.rs:163-182](), [lib/api/src/grpc/qdrant.rs:99-116]()

---

# Page: REST API Endpoints

# REST API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [config/config.yaml](config/config.yaml)
- [docs/redoc/default_version.js](docs/redoc/default_version.js)
- [docs/redoc/index.html](docs/redoc/index.html)
- [docs/redoc/master/openapi.json](docs/redoc/master/openapi.json)
- [docs/redoc/v1.20.x/openapi.json](docs/redoc/v1.20.x/openapi.json)
- [lib/api/Cargo.toml](lib/api/Cargo.toml)
- [lib/api/src/grpc/proto/collections.proto](lib/api/src/grpc/proto/collections.proto)
- [lib/api/src/grpc/qdrant.rs](lib/api/src/grpc/qdrant.rs)
- [lib/collection/src/common/snapshots_manager.rs](lib/collection/src/common/snapshots_manager.rs)
- [lib/common/common/src/defaults.rs](lib/common/common/src/defaults.rs)
- [lib/common/common/src/flags.rs](lib/common/common/src/flags.rs)
- [lib/segment/src/data_types/collection_defaults.rs](lib/segment/src/data_types/collection_defaults.rs)
- [lib/storage/src/content_manager/collection_meta_ops.rs](lib/storage/src/content_manager/collection_meta_ops.rs)
- [lib/storage/src/content_manager/consensus_state_machine/mod.rs](lib/storage/src/content_manager/consensus_state_machine/mod.rs)
- [lib/storage/src/content_manager/toc/collection_meta_ops.rs](lib/storage/src/content_manager/toc/collection_meta_ops.rs)
- [lib/storage/src/content_manager/toc/mod.rs](lib/storage/src/content_manager/toc/mod.rs)
- [lib/storage/src/dispatcher.rs](lib/storage/src/dispatcher.rs)
- [tools/missed_cherry_picks.sh](tools/missed_cherry_picks.sh)

</details>



This page documents the REST API endpoints exposed by Qdrant, covering collection management, point operations, search queries, cluster control, snapshots, telemetry, and the OpenAPI schema generation pipeline (`openapi/` and `tools/schema2openapi`).

## OpenAPI Schema Generation Pipeline

Qdrant maintains its REST API contract using OpenAPI 3.0 [docs/redoc/master/openapi.json:1-300](). Rather than maintaining the JSON specification manually, the schema is generated from Rust structs decorated with `schemars::JsonSchema` attributes.

The schema generation tooling is housed under `tools/schema2openapi` and integrates with `lib/api/` or top-level schema export commands. This ensures that the generated `openapi.json` [docs/redoc/master/openapi.json:1-300]() perfectly matches the serialization layout expected by `actix-web` handlers.

**Diagram: Natural Language Space to Code Entity Space (Schema Generation)**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_API["APIEndpointDefinitions"]
        NL_MODELS["DataModelsAndTypes"]
    end

    subgraph "CodeEntitySpace"
        SCHEMARS["schemars::JsonSchema"]
        TOOL["tools/schema2openapi"]
        SCHEMA_FILE["docs/redoc/master/openapi.json"]
        REST_API["lib/api/src/rest/"]
    end

    NL_API --> REST_API
    NL_MODELS --> SCHEMARS
    REST_API --> TOOL
    SCHEMARS --> TOOL
    TOOL --> SCHEMA_FILE
```

Sources: [docs/redoc/master/openapi.json:1-300](), [lib/storage/src/content_manager/collection_meta_ops.rs:52-173]()

## REST API Architecture & Request Dispatching

The REST API is implemented using `actix-web` [Cargo.toml:85-87]() and serves incoming client traffic on port `6333` by default. Incoming requests pass through Actix extractors, validation guards via `actix-web-validator` [Cargo.toml:86](), and are translated into internal operation structures before being routed to the `TableOfContent` [lib/storage/src/content_manager/toc/mod.rs:70-114]().

**Diagram: Natural Language Space to Code Entity Space (Request Flow)**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLIENT_REQ["ClientSearchOrUpdateQuery"]
        HTTP_POST["HTTPPayloadJSON"]
    end

    subgraph "CodeEntitySpace"
        ACTIX_HANDLER["src/actix/api/points_api.rs"]
        TOC["lib/storage/src/content_manager/toc/mod.rs::TableOfContent"]
        COLL["lib/collection/src/collection.rs::Collection"]
        DISPATCHER["lib/storage/src/content_manager/toc/dispatcher.rs::TocDispatcher"]
    end

    HTTP_POST --> ACTIX_HANDLER
    CLIENT_REQ --> ACTIX_HANDLER
    ACTIX_HANDLER --> TOC
    TOC --> DISPATCHER
    DISPATCHER --> COLL
```

Sources: [Cargo.toml:85-87](), [lib/storage/src/content_manager/toc/mod.rs:45-114](), [lib/storage/src/content_manager/toc/collection_meta_ops.rs:24-31]()

## Service, Health, and Telemetry Endpoints

- **`GET /`**: Root endpoint returning service identification and status.
- **`GET /healthz`**: Liveness probe returning health check status, mapping to internal health structures [lib/api/src/grpc/conversions.rs:159-166]().
- **`GET /metrics`**: Prometheus-compatible metrics endpoint. Timings are tracked for whitelisted high-performance endpoints (e.g., `/points/search`, `/points/query`, `/points/recommend`) when returning HTTP 200 statuses [src/common/metrics.rs:30-93]().
- **`GET /telemetry`**: Aggregates comprehensive system insight metrics, including hardware usage (`HardwareUsage`), collection distributions, and execution latency histograms [lib/storage/src/content_manager/toc/telemetry.rs]().

Sources: [lib/api/src/grpc/conversions.rs:159-166](), [src/common/metrics.rs:30-93]()

## Collection Management Endpoints

Collections represent isolated vector spaces with homogenous configurations.

- **`PUT /collections/{collection_name}`**: Creates a collection with specified `VectorsConfig` [lib/api/src/grpc/proto/collections.proto:86-91](), distance metrics (`Cosine`, `Euclid`, `Dot`, `Manhattan`) [lib/api/src/grpc/proto/collections.proto:164-170](), sharding options (`Auto` vs `Custom`) [lib/collection/src/config.rs:85-89](), and replication factors [lib/collection/src/config.rs:108-118]().
- **`DELETE /collections/{collection_name}`**: Drops a collection and schedules its underlying storage directories for asynchronous cleanup [lib/storage/src/content_manager/toc/collection_meta_ops.rs:77-80]().
- **`PATCH /collections/{collection_name}`**: Modifies collection configuration parameters at runtime, such as `HnswConfigDiff` or `OptimizersConfigDiff` [lib/collection/src/operations/config_diff.rs:38-146]().

Sources: [lib/api/src/grpc/proto/collections.proto:86-170](), [lib/collection/src/config.rs:85-118](), [lib/storage/src/content_manager/toc/collection_meta_ops.rs:77-80]()

## Point and Search Endpoints

Points represent individual records consisting of an identifier (`PointId`), vectors, and optional JSON payloads.

- **`POST /collections/{collection_name}/points`**: Upserts points into the collection.
- **`POST /collections/{collection_name}/points/search`**: Performs standard vector similarity search with optional payload filtering.
- **`POST /collections/{collection_name}/points/query`**: Universal query API supporting advanced query structures, prefetching, and multi-stage fusion (e.g., RRF).
- **`POST /collections/{collection_name}/points/recommend`**: Recommends points based on positive and negative examples.

Sources: [lib/collection/src/operations/types.rs:15-18](), [lib/segment/src/types.rs:172-179]()

## Cluster, Shard, and Distributed Endpoints

Distributed deployments coordinate via Raft consensus [lib/storage/src/content_manager/consensus_state_machine/mod.rs:1-20]() and custom sharding mechanisms.

- **`PUT /collections/{collection_name}/shards`**: Creates a custom shard key [docs/redoc/master/openapi.json:3-9]().
- **`POST /collections/{collection_name}/shards/delete`**: Drops a custom shard key [docs/redoc/master/openapi.json:176-182]().
- **`GET /cluster`**: Retrieves current cluster status, peer states, and consensus term details.
- **Write Consistency**: Update requests support `WriteOrdering` flags (`Weak`, `Medium`, `Strong`) to control replication coordination [lib/api/src/grpc/proto/points.proto:11-20]().

Sources: [docs/redoc/master/openapi.json:3-182](), [lib/storage/src/content_manager/consensus_state_machine/mod.rs:1-20]()

## Snapshots Endpoints

Snapshots provide backup and recovery capabilities at both the collection and full-storage levels.

- **`POST /collections/{collection_name}/snapshots`**: Creates a collection snapshot, storing it either locally or pushed to an object storage backend (`S3`, `GCS`, `Azure`) [lib/collection/src/common/snapshots_manager.rs:27-44]().
- **`GET /collections/{collection_name}/snapshots`**: Lists existing collection snapshots.
- **`POST /collections/{collection_name}/snapshots/recover`**: Restores a collection from a previously created snapshot archive.

Sources: [lib/collection/src/common/snapshots_manager.rs:27-44](), [lib/storage/src/content_manager/toc/snapshots.rs]()

Sources: [docs/redoc/master/openapi.json:1-300](), [lib/storage/src/content_manager/consensus_state_machine/mod.rs:1-58](), [lib/storage/src/content_manager/toc/collection_meta_ops.rs:24-112](), [lib/collection/src/common/snapshots_manager.rs:27-44](), [src/common/metrics.rs:30-93]()

---

# Page: gRPC API Services

# gRPC API Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/src/grpc/dynamic_channel_pool.rs](lib/api/src/grpc/dynamic_channel_pool.rs)
- [lib/api/src/grpc/proto/points.proto](lib/api/src/grpc/proto/points.proto)
- [lib/api/src/grpc/transport_channel_pool.rs](lib/api/src/grpc/transport_channel_pool.rs)
- [src/consensus.rs](src/consensus.rs)
- [src/main.rs](src/main.rs)
- [src/settings.rs](src/settings.rs)
- [src/tonic/mod.rs](src/tonic/mod.rs)
- [tests/consensus_tests/auth_tests/test_internal_auth.py](tests/consensus_tests/auth_tests/test_internal_auth.py)

</details>



## Purpose and Scope

This document describes the gRPC API services provided by Qdrant, which offer high-performance alternatives to REST endpoints for vector database operations. The gRPC API typically runs on port `6334` for external clients and port `6335` for internal peer-to-peer communication in distributed deployments [src/settings.rs:1-110](), [src/tonic/mod.rs:113-137]().

The gRPC implementation serves as a thin wrapper around the `TableOfContent` and `Dispatcher` components, providing strictly typed interfaces for collection management, point operations, snapshots, consensus synchronization, and internal shard communication [src/tonic/mod.rs:113-131]().

## Service Architecture

Qdrant's gRPC API is defined using Protocol Buffers (`proto3`). The service definitions are compiled into Rust code using `tonic-build` during the build process of the `api` crate [lib/api/build.rs:41-53]().

### Component Interaction

```mermaid
graph TB
    subgraph "External gRPC (Port 6334)"
        PS["PointsService<br/>src/tonic/api/points_api.rs"]
        CS["CollectionsService<br/>src/tonic/api/collections_api.rs"]
        SS["SnapshotsService<br/>src/tonic/api/snapshots_api.rs"]
        SRS["StorageReadService<br/>src/tonic/api/storage_read_api.rs"]
    end
    
    subgraph "Internal gRPC (Port 6335)"
        PIS["PointsInternalService<br/>src/tonic/api/points_internal_api.rs"]
        CIS["CollectionsInternalService<br/>src/tonic/api/collections_internal_api.rs"]
        RS["RaftService<br/>src/tonic/api/raft_api.rs"]
        SshS["ShardSnapshotsService<br/>src/tonic/api/snapshots_api.rs"]
    end

    subgraph "Core Logic"
        Dispatcher["storage::dispatcher::Dispatcher"]
        ToC["storage::content_manager::toc::TableOfContent"]
    end

    PS --> Dispatcher
    CS --> Dispatcher
    SRS --> Dispatcher
    PIS --> ToC
    CIS --> ToC
    RS --> Dispatcher
    SS --> Dispatcher
    SshS --> Dispatcher
```

**Sources:** [src/tonic/mod.rs:19-57](), [src/tonic/api/mod.rs:1-9](), [lib/api/build.rs:41-53]()

## Points Service

The `PointsService` handles all vector and payload operations, including search, recommendation, and discovery. It implements the `Points` trait generated from `points.proto` [lib/api/src/grpc/proto/points.proto:1-5]().

### Request Flow: External vs Internal
External requests go through the `Dispatcher` which handles cluster-wide routing and consistency, while internal requests (P2P) interact directly with the `TableOfContent` (ToC) and usually target a specific `shard_id` [src/tonic/api/points_internal_api.rs:91-119]().

```mermaid
sequenceDiagram
    participant Client
    participant PS as "PointsService<br/>src/tonic/api/points_api.rs"
    participant PIS as "PointsInternalService<br/>src/tonic/api/points_internal_api.rs"
    participant ToC as "storage::content_manager::toc::TableOfContent"
    
    Note over Client, PS: External Request
    Client->>PS: upsert(UpsertPoints)
    PS->>PS: validate()
    PS->>PS: extract_auth()
    PS->>ToC: do_upsert_points()
    
    Note over Client, PIS: Internal P2P Request
    Client->>PIS: upsert_internal(UpsertPointsInternal)
    PIS->>PIS: extract_internal_request()
    PIS->>ToC: upsert() with shard_id
```

**Sources:** [src/tonic/api/points_api.rs:64-89](), [src/tonic/api/points_internal_api.rs:91-119](), [src/tonic/api/update_common.rs:40-92]()

### Internal Update Parameters
Internal gRPC calls use `InternalUpdateParams` to pass cluster-specific metadata like `shard_id` and `clock_tag` for distributed consistency [lib/api/src/grpc/proto/points_internal_service.proto:72-79]().

| Field | Type | Description |
|-------|------|-------------|
| `shard_id` | `Option<u32>` | Target local shard for the operation [lib/api/src/grpc/proto/points_internal_service.proto:73]() |
| `clock_tag` | `Option<ClockTag>` | Vector clock for write ordering [lib/api/src/grpc/proto/points_internal_service.proto:74]() |
| `wait_override` | `Option<bool>` | Overrides the public `wait` parameter [lib/api/src/grpc/proto/points_internal_service.proto:75]() |

**Sources:** [src/common/update.rs:66-89](), [lib/api/src/grpc/proto/points_internal_service.proto:72-79]()

## Collections Internal Service

The `CollectionsInternal` service facilitates shard-level management between nodes, such as initiating shard transfers or checking recovery points [lib/api/src/grpc/proto/collections_internal_service.proto:8-30]().

### Key Methods in `CollectionsInternalService`
- `get`: Retrieves specific shard-level info [src/tonic/api/collections_internal_api.rs:41-62]().
- `initiate`: Calls `toc.initiate_receiving_shard` to prepare a node for an incoming shard transfer [src/tonic/api/collections_internal_api.rs:64-87]().
- `wait_for_shard_state`: Blocks until a local shard reaches a target `ReplicaState` [src/tonic/api/collections_internal_api.rs:89-132]().
- `get_shard_recovery_point`: Retrieves the `RecoveryPoint` (clock tags) for a shard [src/tonic/api/collections_internal_api.rs:134-172]().
- `update_shard_cutoff_point`: Sets the point in time after which updates are ignored for recovery [src/tonic/api/collections_internal_api.rs:174-209]().

**Sources:** [lib/api/src/grpc/proto/collections_internal_service.proto:8-30](), [src/tonic/api/collections_internal_api.rs:33-41]()

## Hardware Usage Reporting

Qdrant tracks hardware resources (CPU, Disk) used during gRPC requests via `RequestHwCounter`.

1. **Initialization**: A `HwMeasurementAcc` is created, linked to the collection's metrics drain via `dispatcher.get_collection_hw_metrics` [src/tonic/api/points_api.rs:53-55]().
2. **Propagation**: The counter is passed through the query/update functions (e.g., `do_core_search_points`) [src/tonic/api/query_common.rs:122-132]().
3. **Response**: Hardware usage is converted to gRPC `HardwareUsage` and included in the response `usage` field [src/tonic/api/query_common.rs:134-138]().

**Sources:** [src/tonic/api/points_api.rs:48-59](), [src/tonic/api/query_common.rs:134-138](), [src/tonic/api/update_common.rs:85-90](), [lib/api/src/grpc/conversions.rs:38-48]()

## Data Conversions and Validation

The gRPC layer performs heavy conversion between Protobuf messages and internal Rust structures using `TryFrom` and `From` implementations in `lib/api/src/grpc/conversions.rs`.

### Validation Framework
Qdrant uses the `validator` crate to enforce constraints on gRPC messages. The `api` build script automatically injects `#[derive(Validate)]` and field attributes into generated code [lib/api/build.rs:136-160]().

- **Collection Names**: Validated for length and character constraints [lib/api/build.rs:142-144]().
- **Numeric Ranges**: Factors like `replication_factor` and `shard_number` must be `>= 1` [lib/api/build.rs:150-152]().

### Shard Selection Logic
The conversion logic determines which shards are targeted based on gRPC parameters [lib/collection/src/shards/conversions.rs:1-16]().

```mermaid
graph TD
    Input["gRPC Request"] --> Choice{"Selector Type"}
    Choice -- "shard_id" --> ShardID["ShardSelectorInternal::ShardId(id)"]
    Choice -- "shard_key_selector" --> ShardKey["ShardSelectorInternal::ShardKey(key)"]
    Choice -- "None" --> All["ShardSelectorInternal::All"]
```

**Sources:** [lib/api/src/grpc/validate.rs:1-20](), [lib/api/src/grpc/conversions.rs:1-50](), [lib/api/build.rs:82-130]()

## Snapshots Service

The `SnapshotsService` manages both collection-level and shard-level snapshots.

- **Collection Snapshots**: Managed via `Snapshots` service, providing `Create`, `List`, `Delete`, and `Recover` [lib/api/src/grpc/proto/snapshots_service.proto:8-28]().
- **Shard Snapshots**: Managed via `ShardSnapshots` service for granular recovery of specific replicas [lib/api/src/grpc/proto/shard_snapshots_service.proto:8-25]().

**Sources:** [src/tonic/api/snapshots_api.rs:1-7](), [lib/api/src/grpc/proto/snapshots_service.proto:1-30](), [lib/api/src/grpc/proto/shard_snapshots_service.proto:1-30]()

---

# Page: Data Types and Conversions

# Data Types and Conversions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/src/grpc/conversions.rs](lib/api/src/grpc/conversions.rs)
- [lib/api/src/rest/conversions.rs](lib/api/src/rest/conversions.rs)
- [lib/collection/src/collection/distance_matrix.rs](lib/collection/src/collection/distance_matrix.rs)
- [lib/collection/src/collection_manager/tests/test_search_aggregation.rs](lib/collection/src/collection_manager/tests/test_search_aggregation.rs)
- [lib/collection/src/grouping/group_by.rs](lib/collection/src/grouping/group_by.rs)
- [lib/collection/src/shards/conversions.rs](lib/collection/src/shards/conversions.rs)
- [lib/collection/src/shards/local_shard/scroll.rs](lib/collection/src/shards/local_shard/scroll.rs)
- [lib/collection/src/shards/resolve.rs](lib/collection/src/shards/resolve.rs)
- [lib/common/common/src/validation.rs](lib/common/common/src/validation.rs)
- [lib/edge/ffi/src/types.rs](lib/edge/ffi/src/types.rs)
- [lib/edge/python/src/types/scored_point.rs](lib/edge/python/src/types/scored_point.rs)
- [lib/edge/src/read_view/ops/query.rs](lib/edge/src/read_view/ops/query.rs)
- [lib/segment/src/index/field_index/full_text_index/inverted_index/doc_len.rs](lib/segment/src/index/field_index/full_text_index/inverted_index/doc_len.rs)
- [lib/segment/src/index/field_index/full_text_index/mutable_text_index/tests.rs](lib/segment/src/index/field_index/full_text_index/mutable_text_index/tests.rs)
- [lib/segment/src/index/field_index/full_text_index/tests/mod.rs](lib/segment/src/index/field_index/full_text_index/tests/mod.rs)
- [tests/openapi/test_named_vector_crud.py](tests/openapi/test_named_vector_crud.py)

</details>



## Purpose and Scope

This document describes the data type system used throughout Qdrant and the conversion mechanisms between external API representations and internal Rust types. It covers:

- Core data types for points, vectors, payloads, and filters
- API type definitions (gRPC protobuf and REST JSON)
- Internal Rust type representations
- Conversion, token length compression, and validation logic
- Type safety mechanisms and error handling

For information about how these types are used in search operations, see [Search and Query Processing](#5). For collection configuration types, see [Configuration System](#10.1).

Sources: [lib/common/common/src/validation.rs:1-41](), [lib/api/src/grpc/conversions.rs:1-76]()

## Type System Architecture

The Qdrant type system consists of three main layers that handle conversions between external API formats and internal storage representations.

Title: Type System Data Flow
```mermaid
graph TB
    subgraph "External_API_Layer"
        GRPC["gRPC Protobuf Types<br/>lib/api/src/grpc/proto/"]
        REST["REST JSON Types<br/>docs/redoc/master/openapi.json"]
    end
    
    subgraph "Conversion_Layer"
        GRPCConv["gRPC Conversions<br/>lib/api/src/grpc/conversions.rs"]
        RESTConv["REST Conversions<br/>lib/api/src/rest/conversions.rs"]
        CollConv["Collection Conversions<br/>lib/collection/src/operations/conversions.rs"]
        Validation["Validation<br/>lib/common/common/src/validation.rs"]
    end
    
    subgraph "Internal_Types_Layer"
        SegmentTypes["Segment Types<br/>lib/segment/src/types.rs"]
        CollectionTypes["Collection Types<br/>lib/collection/src/operations/types.rs"]
        ConfigTypes["Config Types<br/>lib/collection/src/config.rs"]
    end
    
    GRPC --> GRPCConv
    REST --> RESTConv
    GRPCConv --> Validation
    RESTConv --> Validation
    Validation --> CollConv
    CollConv --> SegmentTypes
    CollConv --> CollectionTypes
    CollConv --> ConfigTypes
    
    SegmentTypes -.used_by.-> CollectionTypes
    ConfigTypes -.used_by.-> CollectionTypes
```

Sources: [lib/common/common/src/validation.rs:1-41](), [lib/api/src/grpc/conversions.rs:1-76](), [lib/api/src/rest/conversions.rs:1-30](), [lib/segment/src/types.rs:1-55]()

## Core Data Types

### Point IDs

Point IDs in Qdrant support two formats: numeric IDs and UUIDs. This dual representation allows flexibility while maintaining type safety.

| Type | Size | Format | Use Case |
|------|------|--------|----------|
| `NumId(u64)` | 8 bytes | Unsigned 64-bit integer | Sequential IDs, auto-increment |
| `Uuid` | 16 bytes | UUID v4 | Distributed systems, external IDs |

Title: Point ID Entity Mapping
```mermaid
graph LR
    subgraph "External_Representation"
        ExtPointId["ExtendedPointId<br/>lib/segment/src/types.rs"]
    end
    
    subgraph "Variants"
        NumId["NumId(u64)"]
        UuidId["Uuid(Uuid)"]
    end
    
    subgraph "Protobuf"
        ProtoPointId["PointId<br/>lib/api/src/grpc/qdrant.rs"]
        ProtoNum["Num(u64)"]
        ProtoUuid["Uuid(String)"]
    end
    
    ExtPointId --> NumId
    ExtPointId --> UuidId
    
    ProtoPointId --> ProtoNum
    ProtoPointId --> ProtoUuid
    
    ProtoNum -.converts_to.-> NumId
    ProtoUuid -.converts_to.-> UuidId
```

Sources: [lib/segment/src/types.rs:172-187]()

### Vector Types

Qdrant supports three primary vector formats, each optimized for different use cases.

Title: Vector Type Architecture
```mermaid
graph TB
    subgraph "Vector_Internal_Types"
        VectorStructInternal["VectorStructInternal<br/>lib/segment/src/data_types/vectors.rs"]
    end
    
    subgraph "Dense_Vectors"
        Dense["DenseVector<br/>Vec&lt;f32&gt;"]
        DenseProto["grpc::DenseVector<br/>repeated float data"]
    end
    
    subgraph "Sparse_Vectors"
        Sparse["SparseVector<br/>indices: Vec&lt;u32&gt;<br/>values: Vec&lt;f32&gt;"]
        SparseProto["grpc::SparseVector<br/>repeated uint32 indices<br/>repeated float values"]
    end
    
    subgraph "Multi-Dense_Vectors"
        Multi["MultiDenseVector<br/>Vec&lt;DenseVector&gt;"]
        MultiProto["grpc::MultiDenseVector<br/>repeated DenseVector"]
    end
    
    VectorStructInternal --> Dense
    VectorStructInternal --> Sparse
    VectorStructInternal --> Multi
    
    DenseProto -.converts_to.-> Dense
    SparseProto -.converts_to.-> Sparse
    MultiProto -.converts_to.-> Multi
```

Sources: [lib/segment/src/data_types/vectors.rs](), [lib/segment/src/types.rs:45-47]()

#### Vector Format Specifications

| Format | Structure | Validation | Use Case |
|--------|-----------|------------|----------|
| **Dense** | `Vec<f32>` | Non-empty check [lib/common/common/src/validation.rs:98-104]() | Standard embeddings |
| **Sparse** | `indices: Vec<u32>`, `values: Vec<f32>` | `validate_sparse_vector_impl` [lib/api/src/grpc/conversions.rs:32]() | BM25, SPLADE |
| **Multi-Dense** | `Vec<Vec<f32>>` | `MAX_MULTIVECTOR_FLATTENED_LEN` [lib/common/common/src/validation.rs:9-13]() | ColBERT, Late Interaction |

Sources: [lib/common/common/src/validation.rs:7-14](), [lib/api/src/grpc/conversions.rs:31-33]()

### Payload Types and Document Lengths

Payloads are arbitrary JSON-like data structures attached to points. For full-text search scoring (BM25), document lengths are compressed and stored efficiently using a custom 16-bit minifloat representation [lib/segment/src/index/field_index/full_text_index/inverted_index/doc_len.rs:1-16]().

Title: Document Length Encoding Flow
```mermaid
graph LR
    subgraph "Token_Length"
        RawLen["u32 token length"]
    end
    
    subgraph "Compression_Functions"
        Encode["encode_doc_len<br/>lib/segment/src/index/field_index/full_text_index/inverted_index/doc_len.rs:21-30"]
        Decode["decode_doc_len<br/>lib/segment/src/index/field_index/full_text_index/inverted_index/doc_len.rs:32-40"]
        Round["round_doc_len<br/>lib/segment/src/index/field_index/full_text_index/inverted_index/doc_len.rs:43-45"]
    end
    
    subgraph "Storage"
        Minifloat["u16 stored minifloat"]
    end
    
    RawLen --> Encode --> Minifloat
    Minifloat --> Decode --> Round
```

Sources: [lib/segment/src/index/field_index/full_text_index/inverted_index/doc_len.rs:1-45]()

## Conversion Mechanisms

### API to Internal Conversion Entities

Conversions between gRPC/REST models and segment-level or collection-level internal structures are handled by dedicated conversion modules.

Title: Natural Language to Code Entity Space - Conversions
```mermaid
graph TB
    subgraph "Natural_Language_Concepts"
        NC1["Shard Key Mapping"]
        NC2["Scored Point Transformation"]
        NC3["Vector Output Translation"]
        NC4["Facet Response Translation"]
    end
    
    subgraph "Code_Entity_Space"
        CE1["convert_shard_key_from_grpc<br/>lib/api/src/grpc/conversions.rs:90-96"]
        CE2["From&lt;segment::types::ScoredPoint&gt; for ScoredPoint<br/>lib/api/src/rest/conversions.rs:78-100"]
        CE3["From&lt;VectorInternal&gt; for VectorOutput<br/>lib/api/src/rest/conversions.rs:32-42"]
        CE4["From&lt;segment::data_types::facets::FacetResponse&gt; for FacetResponse<br/>lib/api/src/rest/conversions.rs:165-172"]
    end
    
    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
    NC4 --> CE4
```

Sources: [lib/api/src/grpc/conversions.rs:77-106](), [lib/api/src/rest/conversions.rs:32-172]()

## Type Validation and Error Handling

Input validation is enforced at the API boundaries (both REST and gRPC) to reject malformed payloads, out-of-range sizes, and invalid file system names before reaching storage layers [tests/openapi/test_named_vector_crud.py:118-162]().

Title: Validation Rule Mapping
```mermaid
graph TB
    subgraph "Validation_Rules"
        VR1["Collection Name Validation"]
        VR2["Vector Name Validation"]
        VR3["Vector Size Bounds"]
        VR4["Sparse Turbo Datatype Checks"]
    end
    
    subgraph "Code_Functions"
        CF1["validate_collection_name<br/>lib/common/common/src/validation.rs:154-157"]
        CF2["validate_vector_name<br/>lib/common/common/src/validation.rs:169-176"]
        CF3["validate_range_generic<br/>lib/common/common/src/validation.rs:45-67"]
        CF4["sparse_turbo4_unsupported_error<br/>lib/common/common/src/validation.rs:71-77"]
    end
    
    VR1 --> CF1
    VR2 --> CF2
    VR3 --> CF3
    VR4 --> CF4
```

Sources: [lib/common/common/src/validation.rs:45-176](), [tests/openapi/test_named_vector_crud.py:118-162]()

---

# Page: Configuration and Deployment

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [docs/redoc/master/openapi.json](docs/redoc/master/openapi.json)
- [lib/api/src/grpc/proto/collections.proto](lib/api/src/grpc/proto/collections.proto)
- [lib/api/src/grpc/qdrant.rs](lib/api/src/grpc/qdrant.rs)
- [lib/collection/src/common/snapshots_manager.rs](lib/collection/src/common/snapshots_manager.rs)
- [lib/common/common/src/flags.rs](lib/common/common/src/flags.rs)
- [lib/segment/src/data_types/collection_defaults.rs](lib/segment/src/data_types/collection_defaults.rs)
- [lib/storage/src/content_manager/collection_meta_ops.rs](lib/storage/src/content_manager/collection_meta_ops.rs)
- [lib/storage/src/content_manager/consensus_state_machine/mod.rs](lib/storage/src/content_manager/consensus_state_machine/mod.rs)
- [lib/storage/src/content_manager/toc/collection_meta_ops.rs](lib/storage/src/content_manager/toc/collection_meta_ops.rs)
- [lib/storage/src/content_manager/toc/mod.rs](lib/storage/src/content_manager/toc/mod.rs)
- [lib/storage/src/dispatcher.rs](lib/storage/src/dispatcher.rs)

</details>



This page guides configuring, building, and deploying Qdrant across various environments. It covers the configuration architecture, container deployment strategies, CI/CD and build workflows, and observability setups. 

As a parent page, this document provides a high-level architectural overview. For deep technical details, refer to the child pages:
- For configuration loading precedence, files, environment variables, inference, GPU, audit, quotas, and feature flags, see [Configuration System](#10.1).
- For Docker images (CPU, GPU, unprivileged), multi-stage build processes, and container configurations, see [Docker Deployment](#10.2).
- For build pipelines, feature flags, cross-compilation, GitHub Actions workflows, testing pipelines, and release artifacts, see [Building and CI/CD](#10.3).
- For telemetry collection, metrics endpoints, logging/tracing, hardware counters, and debugging tools, see [Monitoring and Observability](#10.4).

## Configuration Architecture

Qdrant utilizes a hierarchical configuration system that merges compile-time defaults, YAML configuration files, custom paths via CLI flags, and environment variables. The startup sequence instantiates `Settings` inside `Settings::new()` [src/settings.rs:236](), validating options before initializing core services.

### Configuration Hierarchy and Sources

Configuration sources are evaluated in a specific precedence order where later sources override earlier ones. Compile-time defaults are defined via `DEFAULT_CONFIG` [src/settings.rs:22](), followed by `config/config.yaml` [config/config.yaml:1](), environment-specific files, local overrides, custom paths provided by `--config-path` [src/main.rs:113](), and environment variables prefixed with `QDRANT__` [src/settings.rs:286]().

Diagram: Configuration Loading Hierarchy
```mermaid
graph TD
    subgraph "Natural Language Space"
        NC1["Compile-time Defaults"]
        NC2["Main Configuration File"]
        NC3["Environment-specific Config"]
        NC4["Local Overrides"]
        NC5["Custom CLI Config Path"]
        NC6["Environment Variables"]
    end

    subgraph "Code Entity Space"
        CE1["DEFAULT_CONFIG<br/>src/settings.rs:22"]
        CE2["File::with_name('config/config')<br/>src/settings.rs:266"]
        CE3["File::with_name('config/{RUN_MODE}')<br/>src/settings.rs:249"]
        CE4["File::with_name('config/local')<br/>src/settings.rs:271"]
        CE5["--config-path argument<br/>src/main.rs:113"]
        CE6["Environment::with_prefix('QDRANT')<br/>src/settings.rs:286"]
    end

    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
    NC4 --> CE4
    NC5 --> CE5
    NC6 --> CE6

    CE1 --> SETTINGS_NEW["Settings::new()<br/>src/settings.rs:236"]
    CE2 --> SETTINGS_NEW
    CE3 --> SETTINGS_NEW
    CE4 --> SETTINGS_NEW
    CE5 --> SETTINGS_NEW
    CE6 --> SETTINGS_NEW
```
Sources: `src/settings.rs:22-291`, `src/main.rs:113-118`, `config/config.yaml:1-172`

For detailed information on all configuration fields, feature flags in `FeatureFlags` [lib/common/common/src/flags.rs:11](), and environment overrides, see [Configuration System](#10.1).

Sources: `src/settings.rs:214-291`, `lib/common/common/src/flags.rs:1-125`

## Container and Docker Deployment

Qdrant provides official container images supporting CPU-only, NVIDIA GPU (`nvidia/opengl`), and AMD GPU (`rocm/dev-ubuntu-22.04`) architectures. These images are constructed using multi-stage Dockerfiles leveraging `cargo-chef` for efficient dependency caching and `xx` for multi-platform cross-compilation [Dockerfile:1-187]().

Diagram: Deployment and Initialization Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Application Entry Point"]
        NL2["Settings & Feature Flags Initialization"]
        NL3["Runtime Allocation"]
        NL4["Core Storage Engine"]
        NL5["API Dispatcher"]
    end

    subgraph "Code Entity Space"
        CE1["main()<br/>src/main.rs:141"]
        CE2["Settings::new() & init_feature_flags()<br/>lib/common/common/src/flags.rs:1"]
        CE3["runtimes::create_high_cpu_search_runtime()<br/>lib/storage/src/content_manager/toc/mod.rs:139"]
        CE4["TableOfContent::new()<br/>lib/storage/src/content_manager/toc/mod.rs:118"]
        CE5["Dispatcher::new()<br/>lib/storage/src/dispatcher.rs:33"]
    end

    NL1 --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
    CE4 --> CE5
```
Sources: `src/main.rs:141-655`, `lib/storage/src/content_manager/toc/mod.rs:118-144`, `lib/storage/src/dispatcher.rs:25-39`, `lib/common/common/src/flags.rs:1-125`

Containerized deployments configure resource limits, volume mounts for `storage_path` [config/config.yaml:20]() and `snapshots_path` [config/config.yaml:23](), and health check endpoints. For full details on build arguments, rootless/unprivileged containers, and orchestration best practices, see [Docker Deployment](#10.2).

Sources: `Dockerfile:1-187`, `config/config.yaml:18-88`

## Building, CI/CD, and Release Artifacts

The compilation and release pipeline relies on Cargo workspaces, custom feature flags, and GitHub Actions workflows. Optimization tools such as the `mold` linker and `cargo-chef` ensure rapid build iterations and clean caching boundaries across CI agents.

Feature flags (such as those managed in `FeatureFlags` [lib/common/common/src/flags.rs:11]()) gate experimental storage layouts, async IO backends like `io_uring`, and serverless-compatible persistence modes. For specifics on cross-compilation, testing pipelines, and artifact generation, see [Building and CI/CD](#10.3).

Sources: `lib/common/common/src/flags.rs:1-125`, `Dockerfile:19-130`

## Monitoring and Observability

Qdrant exposes comprehensive metrics endpoints, structured logging/tracing, telemetry collectors (`TocTelemetryCollector` [lib/storage/src/content_manager/toc/telemetry/mod.rs]()), and hardware counters (`HwSharedDrain` [lib/storage/src/content_manager/toc/mod.rs:107]()) to track resource utilization, active collections, and slow query executions.

These telemetry subsystems hook into the main service loops to provide visibility into cluster health, Raft consensus status, and storage performance. For comprehensive documentation on metrics schemas, tracing configurations, and debugging utilities, see [Monitoring and Observability](#10.4).

Sources: `lib/storage/src/content_manager/toc/mod.rs:106-114`, `config/config.yaml:1-16`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [docs/redoc/master/openapi.json](docs/redoc/master/openapi.json)
- [lib/api/src/grpc/dynamic_channel_pool.rs](lib/api/src/grpc/dynamic_channel_pool.rs)
- [lib/api/src/grpc/proto/collections.proto](lib/api/src/grpc/proto/collections.proto)
- [lib/api/src/grpc/qdrant.rs](lib/api/src/grpc/qdrant.rs)
- [lib/api/src/grpc/transport_channel_pool.rs](lib/api/src/grpc/transport_channel_pool.rs)
- [lib/collection/src/common/snapshots_manager.rs](lib/collection/src/common/snapshots_manager.rs)
- [lib/common/common/src/flags.rs](lib/common/common/src/flags.rs)
- [lib/segment/src/data_types/collection_defaults.rs](lib/segment/src/data_types/collection_defaults.rs)
- [lib/storage/src/content_manager/collection_meta_ops.rs](lib/storage/src/content_manager/collection_meta_ops.rs)
- [lib/storage/src/content_manager/consensus_state_machine/mod.rs](lib/storage/src/content_manager/consensus_state_machine/mod.rs)
- [lib/storage/src/content_manager/toc/collection_meta_ops.rs](lib/storage/src/content_manager/toc/collection_meta_ops.rs)
- [lib/storage/src/content_manager/toc/mod.rs](lib/storage/src/content_manager/toc/mod.rs)
- [lib/storage/src/dispatcher.rs](lib/storage/src/dispatcher.rs)
- [src/consensus.rs](src/consensus.rs)
- [src/main.rs](src/main.rs)
- [src/settings.rs](src/settings.rs)
- [src/tonic/mod.rs](src/tonic/mod.rs)
- [tests/consensus_tests/auth_tests/test_internal_auth.py](tests/consensus_tests/auth_tests/test_internal_auth.py)

</details>



This page documents Qdrant's configuration system, including the configuration hierarchy, structure, loading process, and how settings are applied throughout the system. For information about deployment options and Docker configuration, see [Docker Deployment](#10.2). For monitoring configuration, see [Monitoring and Observability](#10.4).

## Purpose and Scope

The configuration system manages all runtime parameters for Qdrant, from service ports and storage paths to cluster settings, inference providers, GPU acceleration, auditing, quotas, and feature flags. Configuration can be provided through YAML files, environment variables, or command-line arguments, with a well-defined precedence order.

Sources: [src/settings.rs:25-107](), [config/config.yaml:1-173]()

## Configuration Architecture

**Configuration Source Hierarchy and Loading**

```mermaid
graph TB
    subgraph "Configuration Sources (Precedence: Bottom to Top)"
        DefaultConfig["DEFAULT_CONFIG<br/>(embedded config/config.yaml)<br/>File::from_str()"]
        MainConfig["config/config<br/>File::with_name()"]
        EnvConfig["config/{RUN_MODE}<br/>(e.g., config/development)<br/>File::with_name()"]
        LocalConfig["config/local<br/>(not tracked in git)<br/>File::with_name()"]
        DebConfig["/etc/qdrant/config<br/>(deb package only)<br/>cfg(feature = 'deb')"]
        CustomConfig["--config-path<br/>(custom file)<br/>File::with_name()"]
        EnvVars["QDRANT__*<br/>(environment variables)<br/>Environment::with_prefix()"]
        CLIArgs["CLI Arguments<br/>(Args::parse() via clap)<br/>(--bootstrap, --uri, etc.)"]
    end
    
    subgraph "Configuration Builder [src/settings.rs:251-307]"
        ConfigBuilder["Config::builder()"]
        AddSources["add_source() chain"]
        Build["build()?"]
        Deserialize["try_deserialize::&lt;Settings&gt;()?"]
    end
    
    subgraph "Settings Structure [src/settings.rs:203-233]"
        Settings["Settings"]
        LogLevel["log_level: Option&lt;String&gt;"]
        Storage["storage: StorageConfig"]
        Service["service: ServiceConfig"]
        Cluster["cluster: ClusterConfig"]
        TLS["tls: Option&lt;TlsConfig&gt;"]
        GPU["gpu: Option&lt;GpuConfig&gt;"]
        Inference["inference: Option&lt;InferenceConfig&gt;"]
        FeatureFlags["feature_flags: FeatureFlags"]
        Audit["audit: Option&lt;AuditConfig&gt;"]
    end
    
    DefaultConfig --> AddSources
    MainConfig --> AddSources
    EnvConfig --> AddSources
    LocalConfig --> AddSources
    DebConfig --> AddSources
    CustomConfig --> AddSources
    EnvVars --> AddSources
    
    ConfigBuilder --> AddSources
    AddSources --> Build
    Build --> Deserialize
    Deserialize --> Settings
    
    Settings --> LogLevel
    Settings --> Storage
    Settings --> Service
    Settings --> Cluster
    Settings --> TLS
    Settings --> GPU
    Settings --> Inference
    Settings --> FeatureFlags
    Settings --> Audit
```

Sources: [src/settings.rs:203-307](), [config/config.yaml:1-173](), [src/main.rs:74-140]()

## Configuration Loading Process

The configuration system uses the `config` crate to build a hierarchical configuration from multiple sources, where each layer overrides preceding ones.

**Settings::new() Loading Sequence**

```mermaid
graph LR
    subgraph "Settings::new() [src/settings.rs:251-307]"
        Start["fn new(custom_config_path)"]
        CheckFiles["Check file existence<br/>via File::with_name().collect()"]
        BuildConfig["Config::builder()"]
        AddSources["add_source() chain"]
        BuildAndDeserialize["config.build()?.try_deserialize()?"]
        AttachErrors["settings.load_errors.extend()"]
        ReturnSettings["Return Settings"]
    end
    
    subgraph "Source Priority (Low to High)"
        S1["1. DEFAULT_CONFIG<br/>include_str!('../config/config.yaml')"]
        S2["2. config/config<br/>File::with_name().required(false)"]
        S3["3. config/{RUN_MODE}<br/>env::var('RUN_MODE') or 'development'"]
        S4["4. config/local<br/>File::with_name().required(false)"]
        S5["5. /etc/qdrant/config<br/>cfg(feature = 'deb')"]
        S6["6. Custom --config-path<br/>File::with_name(&path)"]
        S7["7. QDRANT__* env vars<br/>Environment::with_prefix('QDRANT')"]
    end
    
    Start --> CheckFiles
    CheckFiles --> BuildConfig
    BuildConfig --> AddSources
    
    AddSources --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
    S6 --> S7
    
    S7 --> BuildAndDeserialize
    BuildAndDeserialize --> AttachErrors
    AttachErrors --> ReturnSettings
```

Sources: [src/settings.rs:251-307](), [src/settings.rs:22-23]()

### Configuration Precedence Rules

1. **Lowest Priority:** Embedded `DEFAULT_CONFIG` from `config/config.yaml` [src/settings.rs:22]().
2. **Project Configs:** `config/config.yaml` and `config/{RUN_MODE}.yaml` [src/settings.rs:264-273]().
3. **Local Override:** `config/local.yaml` (untracked) [src/settings.rs:275-276]().
4. **System Config:** `/etc/qdrant/config.yaml` (deb packages) [src/settings.rs:278-281]().
5. **Custom Config:** `--config-path` CLI parameter [src/settings.rs:283-285]().
6. **Environment Variables:** `QDRANT__*` with double underscore nesting [src/settings.rs:287-290]().
7. **Highest Priority:** CLI arguments parsed via `Args` [src/main.rs:74-140]().

Sources: [src/settings.rs:251-307](), [src/main.rs:74-140]()

## Main Configuration Structures

### Settings Root Structure

The `Settings` struct serves as the primary container for all subsystem configurations [src/settings.rs:203-233]():

| Field | Type | Description |
| :--- | :--- | :--- |
| `log_level` | `Option<String>` | Global log verbosity level (INFO, DEBUG, WARN, ERROR) |
| `logger` | `LoggerConfig` | File-based logging, format, and buffering options |
| `storage` | `StorageConfig` | Persistence paths, WAL, optimizers, and low memory modes |
| `service` | `ServiceConfig` | REST/gRPC endpoints, security keys, CORS, and limits |
| `cluster` | `ClusterConfig` | Raft consensus, peer management, and p2p parameters |
| `tls` | `Option<TlsConfig>` | Transport Layer Security configuration |
| `debugger` | `DebuggerConfig` | Diagnostic debugger settings |
| `inference` | `Option<InferenceConfig>` | Embedding service and provider configurations |
| `gpu` | `Option<GpuConfig>` | Hardware GPU acceleration options |
| `feature_flags` | `FeatureFlags` | Global experimental/feature toggle states [lib/common/common/src/flags.rs:9-101]() |
| `audit` | `Option<AuditConfig>` | Security audit logging configurations |

Sources: [src/settings.rs:203-233](), [lib/common/common/src/flags.rs:9-101]()

### ServiceConfig Structure

`ServiceConfig` governs HTTP/gRPC transport layers, authentication, and request constraints [src/settings.rs:28-109]().

Sources: [src/settings.rs:28-109](), [config/config.yaml:1-178]()

### StorageConfig Structure

`StorageConfig` handles directory locations, write-ahead log parameters, shard concurrency, and performance tuning [lib/storage/src/types.rs:80-147]().

Sources: [lib/storage/src/types.rs:80-147](), [config/config.yaml:18-178]()

## Advanced Configuration Options

### Inference Configuration

The `InferenceConfig` struct controls server-side embedding models, model providers, integration with collection updates, and query processing pipelines [src/settings.rs:20](). It configures local or remote embedding generation for text, images, and other multi-modal features.

Sources: [src/settings.rs:20]()

### GPU Acceleration

The `GpuConfig` struct configures device indices, memory allocation limits, and CPU fallback mechanisms for accelerated HNSW index building and vector distance computations [src/settings.rs:214]().

Sources: [src/settings.rs:214]()

### Audit Configuration

The `AuditConfig` struct manages security auditing, recording administrative actions, collection mutations, and access control events to disk or designated streams [src/settings.rs:18]().

Sources: [src/settings.rs:18](), [src/common/audit.rs:1-50]()

### Quota Management

Resource quotas enforce cluster-wide limits on storage utilization, memory consumption, request rates, and concurrency per collection or tenant [lib/storage/src/content_manager/toc/mod.rs:54-111](). Quota configurations are synchronized across the cluster via consensus operations (`ConsensusOperations::SetQuotaConfig`) [lib/storage/src/content_manager/consensus_state_machine/mod.rs:113-115]().

Sources: [lib/storage/src/content_manager/toc/mod.rs:54-111](), [lib/storage/src/content_manager/consensus_state_machine/mod.rs:113-115]()

### Feature Flags

Feature flags enable experimental or optional features globally [lib/common/common/src/flags.rs:9-101]().

| Flag | Description | Default |
| :--- | :--- | :--- |
| `incremental_hnsw_building` | Use incremental HNSW graph building | `true` |
| `appendable_quantization` | Use appendable quantization in plain segments | `true` |
| `single_file_mmap_vector_storage` | Use single-file memory mapping for vector storage | `true` |
| `async_payload_storage` | Enable io_uring-based asynchronous payload storage | `true` |
| `async_hnsw_graph` | Allow io_uring-based batched HNSW graph searches | `false` |
| `serverless_compatible` | Enables serverless segment manifest and append-only mutations | `false` |

Flags are initialized at startup via `init_feature_flags` and queried via `feature_flags()` [lib/common/common/src/flags.rs:1-139]().

Sources: [lib/common/common/src/flags.rs:9-139]()

## Configuration Application at Runtime

**main() Initialization Flow**

```mermaid
graph TB
    subgraph "Main Initialization [src/main.rs:188-251]"
        ParseArgs["Args::parse()"]
        LoadSettings["Settings::new(args.config_path)"]
        InitFeatureFlags["init_feature_flags(settings.feature_flags)"]
        SetupLogging["tracing::setup(settings.logger)"]
        ValidateSettings["settings.validate_and_warn()"]
    end
    
    subgraph "Runtime Creation [src/main.rs:253-350]"
        SetMadvise["set_global(settings.storage.mmap_advice)"]
        SetLowMemory["init_low_memory_mode(settings.storage.low_memory_mode)"]
        SearchRuntime["create_search_runtime(max_search_threads)"]
        UpdateRuntime["create_update_runtime(max_optimization_threads)"]
    end
    
    ParseArgs --> LoadSettings
    LoadSettings --> InitFeatureFlags
    InitFeatureFlags --> SetupLogging
    SetupLogging --> ValidateSettings
    
    ValidateSettings --> SetMadvise
    SetMadvise --> SetLowMemory
    SetLowMemory --> SearchRuntime
    SearchRuntime --> UpdateRuntime
```

Sources: [src/main.rs:188-350](), [lib/common/common/src/flags.rs:121-128]()

## Key Configuration Files and Entities

| File Path | Key Entities | Purpose |
| :--- | :--- | :--- |
| [src/settings.rs]() | `Settings`, `ServiceConfig`, `ClusterConfig` | Root configuration structures and hierarchical loading logic |
| [lib/storage/src/types.rs]() | `StorageConfig`, `PerformanceConfig` | Data persistence, optimization policies, and execution performance |
| [lib/common/common/src/flags.rs]() | `FeatureFlags` | Feature flag definitions, normalization, and global state initialization |
| [src/main.rs]() | `Args` | CLI argument parsing and server initialization sequence |

Sources: [src/settings.rs:25-233](), [lib/storage/src/types.rs:38-147](), [lib/common/common/src/flags.rs:9-55](), [src/main.rs:74-140]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/branch-build-and-push/action.yaml](.github/actions/branch-build-and-push/action.yaml)
- [.github/workflows/debug-tools.yml](.github/workflows/debug-tools.yml)
- [.github/workflows/dev-docker-image-build.yml](.github/workflows/dev-docker-image-build.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/edge-py-release.yml](.github/workflows/edge-py-release.yml)
- [.github/workflows/edge-rust-release.yml](.github/workflows/edge-rust-release.yml)

</details>



This document describes Qdrant's Docker containerization strategy, including container image variants (CPU, GPU, unprivileged), build arguments, and CI/CD workflows for building, signing, and publishing container images across multiple architectures. For configuration options within a running container, see [Configuration System](#10.1). For details about build pipelines and release artifacts, see [Building and CI/CD](#10.3).

## Overview

Qdrant provides officially supported Docker images published to Docker Hub (`qdrant/qdrant`) and GitHub Container Registry (`ghcr.io/qdrant/qdrant`). The CI/CD pipelines automate multi-architecture builds (`linux/amd64`, `linux/arm64`), cryptographic signing via `cosign`, and multi-variant tagging [.github/workflows/docker-image.yml:1-80]().

Four primary image variants are maintained:
- **CPU-only** (`qdrant/qdrant:latest`) - Standard image for CPU-based deployments [.github/workflows/docker-image.yml:48-52]().
- **GPU-NVIDIA** (`qdrant/qdrant:gpu-nvidia-latest`) - NVIDIA CUDA support for GPU acceleration [.github/workflows/docker-image.yml:117-121]().
- **GPU-AMD** (`qdrant/qdrant:gpu-amd-latest`) - AMD ROCm support for GPU acceleration [.github/workflows/docker-image.yml:134-135]().
- **Unprivileged** (`qdrant/qdrant:latest-unprivileged`) - Non-root user variant configured via user ID build arguments [.github/workflows/docker-image.yml:65-69]().

Sources: [.github/workflows/docker-image.yml:33-80](), [.github/workflows/docker-image.yml:102-140]()

## CI/CD Build and Publication Pipeline

The Docker image build and deployment process is orchestrated via GitHub Actions workflows `.github/workflows/docker-image.yml` and composite actions `.github/actions/branch-build-and-push/action.yaml`.

### Diagram: Docker CI/CD Pipeline Architecture

```mermaid
graph TB
    subgraph "GitHub Actions Workflows [.github/workflows/docker-image.yml]"
        JOB_BUILD["job: build<br/>Builds CPU & Unprivileged"]
        JOB_GPU["job: build-gpu<br/>Builds GPU NVIDIA & AMD"]
    end

    subgraph "Composite Action [.github/actions/branch-build-and-push/action.yaml]"
        ACTION_EXEC["run: Execution step"]
        FUNC_BUILD["build_image() function<br/>docker buildx build"]
    end

    subgraph "Container Registries & Signing"
        DOCKERHUB["Docker Hub<br/>qdrant/qdrant"]
        GHCR["GitHub Packages<br/>ghcr.io/qdrant/qdrant"]
        COSIGN["Cosign OIDC<br/>Keyless Signing"]
    end

    JOB_BUILD --> ACTION_EXEC
    JOB_GPU --> ACTION_EXEC
    ACTION_EXEC --> FUNC_BUILD
    FUNC_BUILD --> DOCKERHUB
    FUNC_BUILD --> GHCR
    DOCKERHUB --> COSIGN
```

Sources: [.github/workflows/docker-image.yml:9-80](), [.github/workflows/docker-image.yml:81-140](), [.github/actions/branch-build-and-push/action.yaml:31-120]()

### Multi-Architecture and Tagging Flow

The release workflow builds images for `linux/amd64` and `linux/arm64` platforms using `docker buildx` [.github/workflows/docker-image.yml:56](). For unprivileged builds, `USER_ID=1000` is passed as a build argument [.github/workflows/docker-image.yml:73]().

### Diagram: Multi-Platform Build and Tagging Flow

```mermaid
graph LR
    subgraph "Input Triggers"
        TAG["GitHub Tag<br/>push: tags: '*'"]
    end

    subgraph "Buildx Execution [.github/workflows/docker-image.yml]"
        QEMU["multiarch/qemu-user-static<br/>--reset -p yes"]
        BUILDX["docker buildx build<br/>--platform='linux/amd64,linux/arm64'"]
    end

    subgraph "Tagging Strategy"
        TAG_FULL["qdrant/qdrant:release_version"]
        TAG_LATEST["qdrant/qdrant:latest"]
        TAG_MINOR["qdrant/qdrant:minor_version"]
        TAG_MAJOR["qdrant/qdrant:major_version"]
    end

    TAG --> QEMU
    QEMU --> BUILDX
    BUILDX --> TAG_FULL
    BUILDX --> TAG_LATEST
    BUILDX --> TAG_MINOR
    BUILDX --> TAG_MAJOR
```

Sources: [.github/workflows/docker-image.yml:3-8](), [.github/workflows/docker-image.yml:38-56]()

## Container Configuration and Build Arguments

The build process supports multiple build arguments to tailor the resulting container image for specific runtime environments, feature sets, and hardware acceleration backends [.github/actions/branch-build-and-push/action.yaml:82-120]().

### Build Arguments Reference

| Build Argument | Description | Default / Example | Reference |
|----------------|-------------|-------------------|-----------|
| `GIT_COMMIT_ID` | Git commit SHA embedded for build versioning | `${{ github.sha }}` | [.github/workflows/docker-image.yml:56](), [.github/actions/branch-build-and-push/action.yaml:105]() |
| `USER_ID` | Non-root user ID for unprivileged images | `1000` | [.github/workflows/docker-image.yml:73]() |
| `GPU` | Hardware acceleration backend (`nvidia` or `amd`) | `nvidia`, `amd` | [.github/workflows/docker-image.yml:125](), [.github/actions/branch-build-and-push/action.yaml:115-116]() |
| `FEATURES` | Optional Cargo feature flags (e.g., `staging`) | `staging` | [.github/actions/branch-build-and-push/action.yaml:83-88]() |

Sources: [.github/workflows/docker-image.yml:33-80](), [.github/actions/branch-build-and-push/action.yaml:82-120]()

### Development and Branch Builds

Branch builds are handled via `.github/workflows/dev-docker-image-build.yml` and `.github/actions/branch-build-and-push/action.yaml`, which clean up stale buildkit containers, configure multi-platform builders, authenticate against registries, and push branch-specific tags (e.g., `ghcr.io/qdrant/qdrant:${branch}-${GIT_COMMIT_ID}`) [.github/actions/branch-build-and-push/action.yaml:31-74]().

Sources: [.github/workflows/dev-docker-image-build.yml:1-36](), [.github/actions/branch-build-and-push/action.yaml:31-120]()

---

# Page: Building and CI/CD

# Building and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/edge-test.yml](.github/workflows/edge-test.yml)
- [.github/workflows/integration-tests.yml](.github/workflows/integration-tests.yml)
- [.github/workflows/long-e2e-tests.yml](.github/workflows/long-e2e-tests.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/redoc/default_version.js](docs/redoc/default_version.js)
- [docs/redoc/index.html](docs/redoc/index.html)
- [docs/redoc/v1.20.x/openapi.json](docs/redoc/v1.20.x/openapi.json)
- [lib/api/Cargo.toml](lib/api/Cargo.toml)
- [lib/common/common/src/defaults.rs](lib/common/common/src/defaults.rs)
- [tools/missed_cherry_picks.sh](tools/missed_cherry_picks.sh)

</details>



This document describes Qdrant's build system, continuous integration and delivery pipeline, testing infrastructure, and release procedures. It covers the Docker-based build process, GitHub Actions workflows, test execution matrix, feature flag configurations, and artifact generation for multiple platforms.

For information about deployment options and runtime configuration, see [Docker Deployment](#10.2) and [Configuration System](#10.1). For testing frameworks and development practices, see [Testing Framework](#11.1).

---

## Build System Architecture

### Cargo Profile and Feature Configuration

Qdrant uses several Cargo build profiles to balance compilation speed and execution performance. The `Cargo.toml` file defines specific features that control the inclusion of debugging tools, tracing, and hardware acceleration.

| Profile | Purpose | Optimization | Debug Info |
|---------|---------|--------------|------------|
| `release` | Production builds | Full (`opt-level=3`) | Minimal |
| `dev` | Development builds | None (`opt-level=0`) | Full |
| `ci` | CI/CD builds | Balanced (`opt-level=2`) | Line tables |

**Key Feature Flags (`[Cargo.toml:20-41]()`):**
- `service_debug`: Enables deadlock detection via `parking_lot` and internal testing utilities `[Cargo.toml:22]()`.
- `gpu`: Enables GPU acceleration for HNSW and segments `[Cargo.toml:38]()`.
- `staging`: Enables experimental or internal features across `collection`, `storage`, and `shard` crates `[Cargo.toml:40]()`.
- `tracing`: Configures instrumentation across internal workspace crates `[Cargo.toml:23-28]()`.

Sources: `[Cargo.toml:20-41]()`, `[lib/api/Cargo.toml:14-16]()`

### Docker Multi-Stage Build and Build Pipeline

Qdrant utilizes a multi-stage Docker build process to optimize image size and build efficiency. The pipeline leverages `cargo-chef` for dependency caching and supports cross-compilation toolkits.

```mermaid
graph TB
    subgraph "Code Entity Space"
        chef["lukemathwalker/cargo-chef"]
        planner["cargo chef prepare<br/>[.github/workflows/long-e2e-tests.yml:36-44]()"]
        builder["docker/build-push-action<br/>[.github/workflows/long-e2e-tests.yml:37-44]()"]
        recipe["recipe.json"]
        binary["Target Binary<br/>[Cargo.toml:15]()"]
        finalImg["qdrant/qdrant:e2e-tests<br/>[.github/workflows/long-e2e-tests.yml:40]()"]
    end
    
    chef --> planner
    planner --> recipe
    recipe --> builder
    builder --> binary
    binary --> finalImg
```

**Docker Build Arguments (`[.github/workflows/long-e2e-tests.yml:42-44]()`):**
- `PROFILE`: Cargo profile selection (e.g., `ci`, `release`) `[.github/workflows/long-e2e-tests.yml:43]()`.
- `FEATURES`: Enable crate features (e.g., `data-consistency-check,staging`) `[.github/workflows/long-e2e-tests.yml:44]()`.

Sources: `[.github/workflows/long-e2e-tests.yml:36-50]()`, `[Cargo.toml:1-15]()`

---

## CI/CD Pipeline Overview

Qdrant utilizes a comprehensive set of GitHub Actions workflows to ensure code quality and automate testing.

### Test Matrix and Workflows

```mermaid
graph TB
    subgraph "Code Entity Space"
        rustWorkflow[".github/workflows/rust.yml<br/>rust-tests"]
        intWorkflow[".github/workflows/integration-tests.yml<br/>integration-tests"]
        consensusWorkflow[".github/workflows/integration-tests.yml<br/>integration-tests-consensus"]
        coverageWorkflow[".github/workflows/coverage.yml<br/>unit-coverage & integration-coverage"]
    end
    
    subgraph "Execution Target"
        cargoNextest["cargo nextest run<br/>[.github/workflows/rust.yml:109]()"]
        pytestDist["pytest consensus_tests<br/>[.github/workflows/integration-tests.yml:122]()"]
        llvmCov["cargo-llvm-cov<br/>[.github/workflows/coverage.yml:28]()"]
    end
    
    rustWorkflow --> cargoNextest
    intWorkflow --> pytestDist
    consensusWorkflow --> pytestDist
    coverageWorkflow --> llvmCov
```

**Key CI Workflows:**
- **Rust Tests (`[.github/workflows/rust.yml:41-115]()`):** Executes unit and integration tests across Ubuntu, Windows, and macOS using `cargo nextest`.
- **Integration Tests (`[.github/workflows/integration-tests.yml:50-84]()`):** Uses `uv` to manage Python dependencies for running API tests in single or distributed modes.
- **Consensus Tests (`[.github/workflows/integration-tests.yml:85-141]()`):** Targets distributed scenarios with multiple peers and Raft consensus via partitioned `pytest` runs.
- **Coverage Pipeline (`[.github/workflows/coverage.yml:12-78]()`):** Collects `llvm-cov` coverage data from unit and integration tests and merges them into codecov reports.

Sources: `[.github/workflows/rust.yml:41-115]()`, `[.github/workflows/integration-tests.yml:50-141]()`, `[.github/workflows/coverage.yml:12-78]()`

### Flaky Test Management

Qdrant employs an automated system to detect and track flaky tests. The `rust-tests` job produces a JUnit report which is processed by the `process-results` job to identify `flakyFailure` instances `[.github/workflows/rust.yml:119-139]()`. If a flaky test is found, the workflow automatically creates or updates a GitHub Issue to track the failure `[.github/workflows/rust.yml:157-159]()`.

Sources: `[.github/workflows/rust.yml:119-159]()`

---

## Artifacts and Releases

### Docker Image Variants

The release pipeline produces multiple Docker image flavors for each version tag:
1. **Standard:** Multi-arch images supporting `linux/amd64` and `linux/arm64`.
2. **Unprivileged:** Runs as a non-root container user (`USER_ID=1000`).
3. **GPU NVIDIA / AMD:** Hardware-accelerated variants built with appropriate feature flags enabled `[Cargo.toml:38]()`.

### Binary and Package Artifacts

Native binaries and packages are compiled for Linux (`musl` and `gnu`), macOS (`Darwin`), and Windows (`MSVC`), along with Debian package (`.deb`) targets enabled via cargo features `[Cargo.toml:39]()`.

Sources: `[Cargo.toml:38-39]()`, `[.github/workflows/long-e2e-tests.yml:36-45]()`

---

## Versioning and Metadata

Qdrant's versioning follows Semantic Versioning. The current version is defined in the workspace root `Cargo.toml` and propagated to internal crates and library defaults.

- **Version String:** `1.20.0` `[Cargo.toml:3]`, `[lib/common/common/src/defaults.rs:10]()`.
- **User Agent:** Qdrant components construct a standard HTTP user-agent string `Qdrant/1.20.0` for outgoing requests `[lib/common/common/src/defaults.rs:17-18]()`.
- **Concurrency Control:** Default timeouts and retry counts for consensus operations are defined in `[lib/common/common/src/defaults.rs:21-24]()`.

Sources: `[Cargo.toml:1-15]()`, `[lib/common/common/src/defaults.rs:9-25]()`

---

# Page: Monitoring and Observability

# Monitoring and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/profiling/slow_requests_log.rs](lib/collection/src/profiling/slow_requests_log.rs)
- [lib/common/common/src/ambient/handoff.rs](lib/common/common/src/ambient/handoff.rs)
- [lib/common/common/src/ambient/hw/measure.rs](lib/common/common/src/ambient/hw/measure.rs)
- [lib/common/common/src/ambient/hw/metric.rs](lib/common/common/src/ambient/hw/metric.rs)
- [lib/common/common/src/ambient/missing_scope.rs](lib/common/common/src/ambient/missing_scope.rs)
- [lib/common/common/src/ambient/mod.rs](lib/common/common/src/ambient/mod.rs)
- [lib/common/common/src/ambient/slot.rs](lib/common/common/src/ambient/slot.rs)
- [lib/common/common/src/ambient/trace/record.rs](lib/common/common/src/ambient/trace/record.rs)
- [lib/common/common/src/ambient/trace/request.rs](lib/common/common/src/ambient/trace/request.rs)
- [src/common/telemetry.rs](src/common/telemetry.rs)
- [src/tracing/default.rs](src/tracing/default.rs)
- [src/tracing/mod.rs](src/tracing/mod.rs)
- [src/tracing/on_disk.rs](src/tracing/on_disk.rs)
- [src/tracing/test.rs](src/tracing/test.rs)
- [tools/uio-trace-visualizer.html](tools/uio-trace-visualizer.html)

</details>



This page documents Qdrant's monitoring and observability features, including telemetry collection, Prometheus metrics endpoints, logging and tracing subsystems, hardware counters, ambient execution context, slow request logging, and debugging tools. These components provide comprehensive visibility into cluster health, performance metrics, and operational diagnostics.

## Overview of Monitoring Architecture

Qdrant implements a multi-layered observability stack that aggregates low-level hardware metrics, request performance statistics, and cluster-wide consensus states.

```mermaid
graph TD
    subgraph "lib/common/common/src/ambient/"
        AC["AmbientContext"]
        Handoff["Handoff"]
        Scope["Scope"]
    end

    subgraph "Collection & Profiling"
        SRL["SlowRequestsLog"]
        HW["HardwareCounterCell"]
        TC["TelemetryCollector"]
    end

    subgraph "Exposition Layer"
        REST["REST API /telemetry & /metrics"]
        GRPC["gRPC Internal Service"]
        Prom["Prometheus TextEncoder"]
    end

    AC --> HW
    HW --> TC
    SRL --> TC
    TC --> REST
    TC --> GRPC
    TC --> Prom
```

**Sources**: [src/common/telemetry.rs:41-48](), [lib/collection/src/profiling/slow_requests_log.rs:99-105](), [lib/common/common/src/ambient/mod.rs:1-19]()

---

## Telemetry Collection System

The `TelemetryCollector` acts as the central hub for gathering diagnostics across the application instance [src/common/telemetry.rs:41-48]().

### Telemetry Data Structure

The `TelemetryData` struct aggregates system status into distinct modules [src/common/telemetry.rs:52-76]():
- `app`: Build configuration, version, features, and startup metrics [src/common/telemetry_ops/app_telemetry.rs:79-103]()
- `collections`: Collection and shard distribution stats [lib/collection/src/telemetry.rs:22-44]()
- `cluster`: Raft consensus nodes, roles, and P2P connectivity [src/common/telemetry_ops/cluster_telemetry.rs:69-85]()
- `requests`: Request execution counts and latencies for REST and gRPC endpoints [src/common/telemetry_ops/requests_telemetry.rs:20-25]()
- `hardware` / `memory`: Resource usage data [src/common/telemetry_ops/hardware.rs:15-20](), [src/common/telemetry_ops/memory_telemetry.rs:12-16]()
- `quota`: Active resource quotas and enforcement status [src/common/telemetry.rs:74]()

### Data Preparation and Timeout Handling

`TelemetryCollector::prepare_data` spawns a blocking task via general runtime handles to prevent synchronous locks on collection telemetry from blocking asynchronous execution paths [src/common/telemetry.rs:98-146](). It incorporates a `StoppingGuard` and enforces a strict timeout [src/common/telemetry.rs:39-40]().

**Sources**: [src/common/telemetry.rs:41-168](), [lib/collection/src/telemetry.rs:22-113]()

---

## Metrics and Prometheus Integration

Qdrant translates internal telemetry snapshots into Prometheus text format via `MetricsData` [src/common/metrics.rs:95-98]().

```mermaid
graph LR
    Req["GET /metrics"] --> Dispatcher["Dispatcher"]
    Dispatcher --> TC["TelemetryCollector::prepare_data"]
    TC --> MD["MetricsData::new_from_telemetry"]
    MD --> TextEnc["Prometheus TextEncoder"]
    TextEnc --> Response["HTTP 200 Prometheus Output"]
```

**Sources**: [src/common/metrics.rs:95-109](), [src/actix/api/service_api.rs:93-140]()

### Whitelisted Endpoints

To avoid metric cardinality explosions, telemetry aggregation restricts fine-grained latency and request counting to whitelisted REST and gRPC operations, such as search, recommendations, point CRUD operations, and facets [src/common/metrics.rs:29-90]().

**Sources**: [src/common/metrics.rs:1-164](), [src/actix/api/service_api.rs:93-140]()

---

## Hardware Counters, Ambient Context, and Tracing

Request-scoped hardware resource tracking relies on thread-local execution contexts and scopes defined in `lib/common/common/src/ambient/` [lib/common/common/src/ambient/mod.rs:1-19]().

### Core Ambient Execution Entities

- `AmbientContext`: Holds hierarchical request states, tracing sinks, and hardware counters [lib/common/common/src/ambient/context.rs]().
- `Handoff`: Allows capturing the current execution scope to transfer or run it across asynchronous tasks or thread pools (such as `rayon` work-stealing loops) [lib/common/common/src/ambient/handoff.rs:7-19]().
- `Scope`: An RAII guard that manages entry and exit from an ambient scope, restoring outer targets and counters upon drop [lib/common/common/src/ambient/slot.rs:185-194]().
- `HardwareCounterCell`: Thread-local or task-local cell tracking consumption of CPU ticks, vector I/O, and payload I/O [lib/common/common/src/counter/hardware_counter.rs:12-23]().

### Measurement Flow

```mermaid
graph TD
    subgraph "lib/common/common/src/ambient/"
        AC["AmbientContext::measure"] --> SlotMeasure["slot::measure"]
        SlotMeasure --> Target["Target::Measured"]
    end
    subgraph "lib/common/common/src/counter/"
        SlotMeasure --> Bump["HardwareCounterCell::bump"]
        Bump --> HMA["HwMeasurementAcc"]
    end
    HMA --> Drain["Request & Metrics Drains"]
```

**Sources**: [lib/common/common/src/ambient/hw/measure.rs:5-15](), [lib/common/common/src/ambient/slot.rs:43-47](), [lib/common/common/src/counter/hardware_counter.rs:41-117]()

---

## Logging Architecture and Configuration

Qdrant utilizes `tracing` and `tracing_subscriber` for structured logging, supporting concurrent text and JSON formats to stdout or file outputs [src/tracing/mod.rs:1-86]().

### Logger Setup and Ordering

The `setup` function initializes an on-disk logger layer *before* the default console logger [src/tracing/mod.rs:33-56](). This ordering prevents ANSI escape sequences (intended for terminal colorization) from corrupting plain-text on-disk log files [src/tracing/mod.rs:34-46]().

```mermaid
graph TD
    Init["tracing::subscriber::set_global_default"] --> Reg["tracing_subscriber::registry()"]
    Reg --> OnDisk["reload::Layer<on_disk_logger>"]
    OnDisk --> DefaultLog["reload::Layer<default_logger>"]
    DefaultLog --> OptionalFeatures["Console / Tracy Subcribers (Optional)"]
```

**Sources**: [src/tracing/mod.rs:33-86](), [src/tracing/on_disk.rs:44-63]()

### Dynamic Configuration

The logger configuration (`LoggerConfig`) can be inspected and updated dynamically at runtime via REST control endpoints (`GET /logger` and `POST /logger`) without requiring a service restart [src/actix/api/service_api.rs:185-225]().

**Sources**: [src/tracing/mod.rs:1-179](), [src/tracing/on_disk.rs:13-42](), [src/actix/api/service_api.rs:185-225]()

---

## Slow Request Logging

Slow request logging is managed by `SlowRequestsLog` within the collection crate, tracking execution durations using bounded priority queues and probabilistic deduplication [lib/collection/src/profiling/slow_requests_log.rs:99-105]().

### Deduplication and Count-Min Sketch

- `LogEntry`: Stores collection names, request names, request bodies, durations, CPU utilization ratios, and timestamps [lib/collection/src/profiling/slow_requests_log.rs:15-34]().
- `CountMinSketch64`: Estimates request frequency distribution under tight memory bounds [lib/collection/src/profiling/slow_requests_log.rs:7]().
- `try_insert_dedup`: Evaluates incoming requests against existing content hashes, replacing entries only if a newer request takes longer or inserting it into the `FixedLengthPriorityQueue` [lib/collection/src/profiling/slow_requests_log.rs:118-147]().

```mermaid
graph TD
    Req["log_request(...)"] --> CompHash["SlowRequestsLog::content_hash"]
    CompHash --> Inc["CountMinSketch64::increment"]
    CompHash --> CheckQueue["FixedLengthPriorityQueue"]
    CheckQueue --> Dedup{{"Duplicate Content Hash?"}}
    Dedup -->|Yes| CompareDuration{{"New Duration >= Existing?"}}
    CompareDuration -->|Yes| Replace["Replace Entry"]
    CompareDuration -->|No| Discard["Discard"]
    Dedup -->|No| Push["Push into Priority Queue"]
```

**Sources**: [lib/collection/src/profiling/slow_requests_log.rs:99-203]()

---

## Health Checks and Debugging Tools

### Health and Readiness Endpoints
- **`/healthz` / `/livez`**: Returns `200 OK` if the HTTP web server loop is responsive [src/actix/api/service_api.rs:150-159]().
- **`/readyz`**: Invokes the `HealthChecker` to verify that all assigned shards have finished loading and initializing [src/actix/api/service_api.rs:161-176]().

### Debugging Tools and Visualizers
- **`/stacktrace`**: Dumps current stacktraces of all active threads for debugging deadlocks or high CPU bottlenecks [src/actix/api/service_api.rs:142-148]().
- **`uio-trace-visualizer.html`**: A standalone browser-based tool for rendering and interacting with vector I/O execution traces emitted by `ambient::trace` [tools/uio-trace-visualizer.html:1-164]().

**Sources**: [src/actix/api/service_api.rs:142-183](), [tools/uio-trace-visualizer.html:1-15]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)

</details>



## Purpose and Scope

This document provides high-level resources, build instructions, and guidelines for developers contributing to or extending Qdrant. It outlines the development environment setup, workspace layout, build processes, and contribution workflows.

This is a **parent page**. Detailed technical information is delegated to the following child pages:
- [Testing Framework](#11.1) — Detailed guide on unit tests, integration tests, consensus tests, and CI test infrastructure.
- [Code Organization Patterns](#11.2) — Documentation on architectural patterns, module organization, trait usage conventions, and code style guidelines.
- [Security and Authentication](#11.3) — Details on API key authentication, JWT-based access control (RBAC), collection-level permissions, and TLS configuration.
- [Qdrant Edge Library](#11.4) — Information on the embedded/edge deployment library (`lib/edge`), shard runtime, FFI, and Python bindings.
- [Inference Service](#11.5) — Documentation on server-side embedding inference, local BM25 models, and pipeline integration.

Sources: [CLAUDE.md:1-5](), [docs/CONTRIBUTING.md:1-14]()

---

## Workspace Layout and Code Entity Architecture

Qdrant is structured as a Cargo workspace with core logic separated into modular libraries located in `lib/*` and server binaries in `src/` [CLAUDE.md:3-4](). 

### System Architecture to Code Entities

The following diagram bridges the high-level system components to exact code entities and module paths within the codebase.

```mermaid
graph TD
    subgraph "InterfaceLayer"
        REST["src/actix/api/"]
        GRPC["src/tonic/api/"]
    end

    subgraph "StorageAndManagement"
        Dispatcher["lib/storage/src/dispatcher.rs"]
        TOC["lib/storage/src/content_manager/toc/"]
        Raft["lib/storage/src/content_manager/consensus/"]
    end

    subgraph "CollectionLayer"
        Collection["lib/collection/"]
        ShardHolder["lib/collection/src/shards/shard_holder/"]
        ReplicaSet["lib/collection/src/shards/replica_set/"]
    end

    subgraph "EngineLayer"
        LocalShard["lib/shard/"]
        Segment["lib/segment/"]
        WAL["lib/collection/src/wal.rs"]
    end

    REST --> Dispatcher
    GRPC --> Dispatcher
    Dispatcher --> TOC
    TOC --> Collection
    Collection --> ShardHolder
    ShardHolder --> ReplicaSet
    ReplicaSet --> LocalShard
    LocalShard --> Segment
    LocalShard --> WAL
```
Sources: [CLAUDE.md:11-37]()

---

## Development Environment Setup and Build

Developers working on Qdrant need a modern Rust toolchain, Protocol Buffers compiler (`protoc`), and `uv` for Python-based test suites [CLAUDE.md:41-50]().

### Local Compilation Guidelines
- **Formatting**: Run `cargo +nightly fmt --all` prior to committing (requires a nightly toolchain) [CLAUDE.md:41]().
- **Linting**: Execute `cargo clippy --workspace --all-targets -- -D warnings` to catch compile-time lints. Avoid `--all-features` locally to bypass the slow GPU backend compilation [CLAUDE.md:42-44]().
- **Profile Selection**: Avoid `--release` for daily local testing due to heavy fat LTO times. Use `--profile perf` for benchmarks and profiling [CLAUDE.md:45-46]().

Sources: [CLAUDE.md:39-51](), [docs/CONTRIBUTING.md:46-52]()

---

## Sub-System Overviews

For detailed implementation patterns and design guidelines across Qdrant's major subsystems, consult the corresponding child documentation pages:

### Testing and Validation
For information on running unit tests with `cargo nextest`, integration scripts, and Raft consensus validation via pytest, see [Testing Framework](#11.1). For details on code organization conventions, module structures, and style guidelines, see [Code Organization Patterns](#11.2).

Sources: [CLAUDE.md:48-50]()

### Security and Edge Deployment
For details on API keys, RBAC, JWT access control rules, and audit logging, see [Security and Authentication](#11.3). For information regarding the `qdrant-edge` embedded library, shard runtime, and FFI bindings, see [Qdrant Edge Library](#11.4).

Sources: [CLAUDE.md:33-37]()

### Inference and Server Pipelines
For documentation covering server-side embedding inference, input types, and how inference integrates into update and query pipelines, see [Inference Service](#11.5).

Sources: [CLAUDE.md:11-32]()

---

## Contribution Workflow

All code contributions must target the `dev` branch; pulls directed to `master` are rejected [docs/CONTRIBUTING.md:4-5](). 

### API and Schema Synchronization
When modifying REST endpoints or data types, updates must be synchronized across Rust types, OpenAPI specs in `openapi/*ytt.yaml`, schema generation scripts, and code generation routines [CLAUDE.md:53-60](). AI-assisted contributions must explicitly disclose their usage and provide the original prompt context in PR descriptions [CLAUDE.md:76-79]().

Sources: [CLAUDE.md:53-80](), [docs/CONTRIBUTING.md:1-103]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/edge-test.yml](.github/workflows/edge-test.yml)
- [.github/workflows/integration-tests.yml](.github/workflows/integration-tests.yml)
- [.github/workflows/long-e2e-tests.yml](.github/workflows/long-e2e-tests.yml)
- [lib/collection/benches/bm25_text_bench.rs](lib/collection/benches/bm25_text_bench.rs)
- [lib/segment/benches/tokenizers.rs](lib/segment/benches/tokenizers.rs)
- [lib/storage/src/content_manager/consensus_manager.rs](lib/storage/src/content_manager/consensus_manager.rs)
- [lib/storage/src/content_manager/consensus_manager/action_applier.rs](lib/storage/src/content_manager/consensus_manager/action_applier.rs)
- [lib/storage/src/content_manager/consensus_shadow/tests.rs](lib/storage/src/content_manager/consensus_shadow/tests.rs)
- [lib/storage/src/content_manager/mod.rs](lib/storage/src/content_manager/mod.rs)
- [lib/storage/src/content_manager/toc/collection_container.rs](lib/storage/src/content_manager/toc/collection_container.rs)
- [lib/storage/tests/integration/consensus_action_applier_tests.rs](lib/storage/tests/integration/consensus_action_applier_tests.rs)
- [lib/storage/tests/integration/main.rs](lib/storage/tests/integration/main.rs)

</details>



## Purpose and Scope

This document describes the comprehensive testing infrastructure used to validate Qdrant's functionality, performance, and reliability. The testing framework consists of multiple layers, ranging from Rust unit tests to distributed consensus simulations, contract tests, and Docker-based end-to-end (E2E) tests. It ensures code quality across platforms, specialized hardware, and complex distributed scenarios like shard transfers and Raft elections.

---

## Test Architecture Overview

The testing framework is organized into distinct suites, each targeting specific system layers.

Title: Qdrant Test Suite Hierarchy
```mermaid
graph TB
    subgraph "Test Suite Hierarchy"
        UnitTests["Unit Tests<br/>cargo nextest<br/>Internal Logic"]
        IntegrationTests["Integration Tests<br/>pytest + bash<br/>API/Storage"]
        ConsensusTests["Consensus Tests<br/>Python + Multiple Qdrant Binaries<br/>Distributed/Raft"]
        E2ETests["E2E Tests<br/>Docker-based<br/>Compatibility/Recovery"]
        GPUTests["GPU Tests<br/>cargo nextest<br/>Vulkan/HNSW"]
        OpenAPITests["OpenAPI Integration<br/>Schemathesis<br/>Contract Testing"]
        ConsistencyTests["Consistency Checks<br/>gRPC/OpenAPI Sync"]
    end
    
    subgraph "Execution Drivers"
        Nextest["cargo-nextest<br/>Rust Unit/Integration"]
        Pytest["pytest<br/>Python Orchestration"]
        BashScripts["Bash Scripts<br/>Service Lifecycle"]
        Docker["Docker Buildx<br/>Environment Isolation"]
    end

    UnitTests --> Nextest
    GPUTests --> Nextest
    IntegrationTests --> Pytest
    IntegrationTests --> BashScripts
    ConsensusTests --> Pytest
    E2ETests --> Pytest
    OpenAPITests --> Pytest
    ConsistencyTests --> BashScripts
```
Sources: `[.github/workflows/integration-tests.yml:50-84]()`, `[.github/workflows/long-e2e-tests.yml:1-50]()`

---

## Unit and Integration Testing (Rust)

Unit tests validate individual components (e.g., `Segment`, `HNSW`, `WAL`), while Rust integration tests (located in crate `tests/` directories like `lib/storage/tests/integration/main.rs`) validate module interactions. Qdrant uses `cargo-nextest` for parallel execution.

### Consensus Action Applier Tests
Storage-level integration tests verify consensus action application, mapping actions from `ConsensusManager` down to the `TableOfContent` container. For example, `consensus_action_applier_tests.rs` tests peer addition/removal replay and save failure retries `[lib/storage/tests/integration/consensus_action_applier_tests.rs:20-77]().`

Title: Consensus Action Applier and State Machine Code Entities
```mermaid
graph TD
    subgraph "Code Entity Space"
        CM["ConsensusManager<br/>lib/storage/src/content_manager/consensus_manager.rs"]
        TOC["TableOfContent<br/>lib/storage/src/content_manager/toc/collection_container.rs"]
        ActionEnum["Action<br/>lib/storage/src/content_manager/consensus_state_machine.rs"]
        Shadow["ShadowStateMachine<br/>lib/storage/src/content_manager/consensus_shadow/tests.rs"]
    end

    CM -->|"applies action"| ActionEnum
    ActionEnum -->|"delegates collection/shard ops"| TOC
    CM -->|"runs shadow verification"| Shadow
```
Sources: `[lib/storage/tests/integration/consensus_action_applier_tests.rs:1-77](), [lib/storage/src/content_manager/toc/collection_container.rs:24-46](), [lib/storage/src/content_manager/consensus_shadow/tests.rs:1-65]()`

### GPU Testing
Qdrant includes a specialized test suite for GPU-accelerated HNSW indexing, executed in dedicated workflows to validate hardware fallback and GPU device management.

Sources: `[lib/storage/tests/integration/main.rs:1-6](), [lib/storage/tests/integration/consensus_action_applier_tests.rs:1-77]()`

---

## Consensus and Distributed System Tests

Consensus tests are located in `tests/consensus_tests/` and validate Qdrant's behavior in a multi-node cluster environment. These tests use Python and `pytest` to orchestrate multiple Qdrant processes.

### Peer Process Orchestration
The testing framework manages the lifecycle of Qdrant nodes across distributed test shards in GitHub Actions (`integration-tests-consensus` job splits tests across multiple matrix runners) `[.github/workflows/integration-tests.yml:85-141]()`.

Title: Distributed Consensus Test Infrastructure
```mermaid
graph TD
    subgraph "CI & Python Orchestration"
        Workflow[".github/workflows/integration-tests.yml"]
        PytestSplit["pytest-split<br/>--splits 3 --group shard"]
        ConsensusTests["tests/consensus_tests/"]
    end

    subgraph "Qdrant Process Space"
        Peer1["Qdrant Node 1<br/>HTTP/gRPC/P2P"]
        Peer2["Qdrant Node 2<br/>HTTP/gRPC/P2P"]
        Peer3["Qdrant Node 3<br/>HTTP/gRPC/P2P"]
    end

    Workflow --> PytestSplit
    PytestSplit --> ConsensusTests
    ConsensusTests -->|"Spawns/Connects"| Peer1
    ConsensusTests -->|"Spawns/Connects"| Peer2
    ConsensusTests -->|"Spawns/Connects"| Peer3
    Peer1 <== "Raft Consensus" ==> Peer2
    Peer2 <== "Raft Consensus" ==> Peer3
```
Sources: `[.github/workflows/integration-tests.yml:85-141]()`, `[lib/storage/src/content_manager/consensus_manager.rs:86-118]()`

---

## End-to-End (E2E) and Long-running Tests

Long-running end-to-end tests are executed via scheduled workflows (`.github/workflows/long-e2e-tests.yml`) to verify stability under load, large dataset compatibility, and recovery behaviors.

- **Execution:** Runs `pytest` against a built Docker image with tags like `qdrant/qdrant:e2e-tests` `[.github/workflows/long-e2e-tests.yml:36-50]()`.
- **Timeouts & Artifacts:** Configured with extended timeouts (e.g., 50 minutes) and automated log uploads on failure (`tests/e2e_tests/test_*.log`) `[.github/workflows/long-e2e-tests.yml:51-59]()`.

Sources: `[.github/workflows/long-e2e-tests.yml:1-59]()`

---

## API Integration and Edge Testing

Qdrant tests API contracts across multiple client bindings and transport layers:
- **Qdrant Edge Tests:** The `.github/workflows/edge-test.yml` workflow tests the embedded `qdrant-edge` library across Linux, macOS, and Windows, verifying both default and mobile feature sets (`qdrant-edge-ffi`) `[.github/workflows/edge-test.yml:18-138]()`.
- **Python & Rust Examples:** Validates both Python (`py-examples`) and Rust examples as part of continuous integration `[.github/workflows/edge-test.yml:139-154]()`.

Sources: `[.github/workflows/edge-test.yml:1-157]()`

---

## CI/CD Infrastructure and Code Coverage

Qdrant utilizes GitHub Actions for continuous integration, code coverage analysis, and dependency maintenance.

### Code Coverage
Coverage reports are generated via a dedicated workflow (`.github/workflows/coverage.yml`) running daily or via workflow dispatch:
- **Unit Coverage:** Uses `cargo-llvm-cov` with `llvm-tools-preview` to generate LCOV reports for Rust unit tests `[.github/workflows/coverage.yml:12-38]()`.
- **Integration Coverage:** Runs integration test scripts against instrumented binaries (`tools/integration-test-coverage.sh`) `[.github/workflows/coverage.yml:39-78]()`.
- **Merging & Upload:** Combines unit and integration reports using `lcov` and uploads to Codecov `[.github/workflows/coverage.yml:79-106]()`.

### Dependency Management
Dependabot is configured in `.github/dependabot.yml` to track updates for cargo packages, GitHub Actions, and Docker dependencies, grouping cargo minor and patch bumps to optimize CI cache usage `[.github/dependabot.yml:1-26]()`.

Sources: `[.github/workflows/coverage.yml:1-106](), [.github/dependabot.yml:1-26]()`

---

# Page: Code Organization Patterns

# Code Organization Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [lib/segment/src/index/field_index/field_index_base/read_only/mod.rs](lib/segment/src/index/field_index/field_index_base/read_only/mod.rs)
- [lib/segment/src/index/field_index/nested_index/element_map/read_only.rs](lib/segment/src/index/field_index/nested_index/element_map/read_only.rs)

</details>



This page documents the architectural patterns, module organization, trait conventions (`read_only`, `lifecycle`, `update_only`), and code style guidelines used throughout the Qdrant codebase. These patterns enforce type safety, predictable memory management, and clear component boundaries across all crates.

## Workspace and Crate Organization

The Qdrant codebase is structured as a Cargo workspace containing multiple decoupled crates. The core vector storage and search logic reside in library crates under `lib/*`, while the server binary orchestration resides in `src/`.

### Workspace Structure

Title: Qdrant Crate Dependency Graph
```mermaid
graph TB
    Root["qdrant"]
    Storage["lib/storage"]
    Collection["lib/collection"]
    Shard["lib/shard"]
    Segment["lib/segment"]
    API["lib/api"]
    Common["lib/common/common"]
    Sparse["lib/sparse"]
    
    Root --> Storage
    Root --> API
    Storage --> Collection
    Storage --> CollectionShard["lib/shard"]
    Collection --> CollectionSegment["lib/segment"]
    CollectionShard --> CollectionSegment
    CollectionShard --> API
    CollectionSegment --> Common
    CollectionSegment --> Sparse
```
Sources: [Cargo.toml:120-130](), [lib/storage/Cargo.toml:54-61](), [lib/collection/Cargo.toml:71-78](), [lib/segment/Cargo.toml:109-115]()

### Crate Dependency Rules

| Crate | Purpose | Key Dependencies |
|-------|---------|---------------|
| `common` (`lib/common/common`) | Low-level utilities (memory-mapping, bitpacking, CPU detection) | None |
| `api` (`lib/api`) | Protobuf definitions and gRPC service traits | `segment`, `sparse` |
| `segment` (`lib/segment`) | Atomic unit of storage; handles HNSW and payload indexing | `common`, `sparse`, `blobstore` |
| `shard` (`lib/shard`) | Manages local shard logic, segments, query execution, and WAL | `segment`, `api` |
| `collection` (`lib/collection`) | Orchestrates shard distribution, replication sets, and routing | `shard`, `segment`, `api`, `wal` |
| `storage` (`lib/storage`) | High-level node management and Table of Contents (`TableOfContent`) | `collection`, `shard`, `api` |

Sources: [lib/common/common/Cargo.toml:1-56](), [lib/segment/Cargo.toml:1-116](), [lib/collection/Cargo.toml:1-96](), [lib/storage/Cargo.toml:1-71]()

## Module Conventions: Read-Only, Lifecycle, and Update-Only

To support zero-copy loading, read-only segments, and live reloading without lock contention, Qdrant enforces strict module organization conventions within `lib/segment`. Components are often partitioned into separate submodules such as `read_only`, `lifecycle`, and `update_only`.

- **`read_only`**: Contains immutable or read-optimized counterparts of active data structures (e.g., `ReadOnlyFieldIndex`, `ReadOnlyElementMap`). These structs omit write methods like `wipe`, `flusher`, `add_point`, or `remove_point`, and instead expose introspection methods (`files`, `immutable_files`, `ram_usage_bytes`, `is_cold`) and OS page-cache controls (`populate`, `clear_cache`).
- **`lifecycle`**: Manages opening, pre-opening, closing, and background prefetching (`PreloadFuture`) of segment components from disk using universal file system traits.
- **`update_only` / Mutable variants**: Handles incoming point insertions, updates, and deletes, orchestrating delta updates and transactional WAL entries.

Title: Field Index Read-Only and Lifecycle Module Conventions
```mermaid
classDiagram
    class ReadOnlyFieldIndex {
        +files() Vec~PathBuf~
        +immutable_files() Vec~PathBuf~
        +ram_usage_bytes() usize
        +is_cold() bool
    }
    class ReadOnlyElementMap {
        <<enumeration>>
        +Mutable(ReadOnlyMutableElementMap)
        +Immutable(ImmutableElementMap)
        +preopen()
        +open()
        +live_reload()
    }
    class ReadOnlyMutableElementMap {
        -lists: ElementLists
        -storage: BlobstoreReader
    }
    
    ReadOnlyFieldIndex --> ReadOnlyElementMap : "contains"
    ReadOnlyElementMap --> ReadOnlyMutableElementMap : "wraps"
```
Sources: [lib/segment/src/index/field_index/field_index_base/read_only/mod.rs:30-107](), [lib/segment/src/index/field_index/nested_index/element_map/read_only.rs:44-53]()

Sources: [lib/segment/src/index/field_index/field_index_base/read_only/mod.rs:1-107](), [lib/segment/src/index/field_index/nested_index/element_map/read_only.rs:1-179]()

## Universal IO Pattern

Qdrant abstracts disk and memory access through the "Universal IO" pattern. This allows storage engines to seamlessly switch between memory-mapped files (`mmap`), standard file operations, and high-performance asynchronous `io_uring` without altering high-level search or indexing logic.

### UniversalRead and UniversalWrite Traits

The `UniversalRead` and `UniversalWrite` traits define generic interfaces for binary access, bound to `bytemuck::Pod` types for zero-copy casting from byte buffers.

Title: Universal IO Abstraction Hierarchy
```mermaid
classDiagram
    class UniversalRead {
        <<trait>>
        +read(offset, len)
        +read_batch(ranges)
        +len()
    }
    class UniversalWrite {
        <<trait>>
        +write(offset, data)
        +flush()
    }
    class MmapBackend {
        -mmap: Mmap
    }
    class IoUringBackend {
        -ring: IoUring
        -fd: RawFd
    }
    class DiskCache {
        -inner: Box~dyn UniversalRead~
    }

    UniversalRead <|.. MmapBackend
    UniversalRead <|.. IoUringBackend
    UniversalRead <|.. DiskCache
    UniversalWrite <|.. MmapBackend
```
Sources: [lib/common/common/src/universal_io/mod.rs:1-10](), [lib/common/common/src/universal_io/traits/read.rs:1-15](), [lib/common/common/src/universal_io/io_uring/mod.rs:1-20](), [lib/common/common/src/universal_io/mmap/mod.rs:1-15]()

### IO Pipeline Pattern

For high-concurrency execution, Qdrant coordinates asynchronous scheduling using dedicated runtime wrappers:
- **`IoUringRuntime`**: Manages submission and completion queues for asynchronous disk IO [lib/common/common/src/universal_io/io_uring/runtime.rs:10-50]().
- **`DiskCache`**: Wraps `UniversalRead` implementations to cache frequently accessed index blocks [lib/common/common/src/universal_io/disk_cache/mod.rs:5-30]().

Sources: [lib/common/common/src/universal_io/io_uring/runtime.rs:1-100](), [lib/common/common/src/universal_io/disk_cache/mod.rs:1-40]()

## Persistence Patterns

### SaveOnDisk
The `SaveOnDisk<T>` pattern provides a thread-safe wrapper for state structures that must be persisted to disk (typically encoded as JSON or CBOR) upon modification.

- **RAII Persistence**: Combines an `RwLock` with automatic file flushing so that modifications are committed atomically before write locks are released.
- **Atomic Writes**: Relies on the `atomicwrites` crate to write temporary staging files followed by an atomic rename, preventing corruption during system crashes or power failures [lib/common/common/src/save_on_disk.rs:1-40]().

Sources: [lib/common/common/src/save_on_disk.rs:1-45](), [lib/common/common/Cargo.toml:21]()

## Concurrency and Resource Management

### CPU Budgeting
Qdrant dynamically scales thread allocations based on system hardware limits to prevent background tasks (such as HNSW index construction) from starving user search queries.

- **`default_cpu_budget_unallocated`**: Computes unallocated core counts relative to total system capacity [lib/common/common/src/defaults.rs:59-69]().
- **`thread_count_for_hnsw`**: Restricts thread counts during graph generation to prevent excessive lock contention and graph fragmentation [lib/common/common/src/defaults.rs:79-85]().
- **`search_thread_count`**: Overcommits threads for search workloads (using a multiplier factor of 4) to compensate for disk and memory IO latency [lib/common/common/src/defaults.rs:91-103]().

Sources: [lib/common/common/src/defaults.rs:48-103]()

### Hardware Counter Pattern

To track fine-grained execution costs, Qdrant passes a `HardwareCounterCell` reference down the call stack during search and update pipelines.

- **`HardwareCounterCell`**: An atomic performance counter recording low-level metrics such as vector distance computations and block reads [lib/common/common/src/counter.rs:1-10]().
- **Telemetry Integration**: Integrated across `lib/segment` to attribute query expenses and feed telemetry reporting.

Sources: [lib/common/common/src/lib.rs:12](), [lib/common/common/src/counter.rs:1-15]()

## Code Style, Defensive Programming, and Traits

### Trait Usage
Qdrant relies heavily on domain-specific traits to decouple abstract behavior from concrete storage formats:
- **`VectorStorage`**: Abstract interface over dense, sparse, and multi-vector storage layouts.
- **`ConditionChecker`**: Decouples filtering and payload evaluation logic from graph traversal algorithms.

### Defensive Programming and Conventions
To ensure the compiler catches broken assumptions early, contributors follow strict coding guidelines enforced by clippy and code review rules:
- Avoid populating structs using `..Default::default()`; initialize every field explicitly so new fields are never silently defaulted.
- Implement `TryFrom` rather than fallible `From` conversions that rely on fallback defaults.
- Replace generic `bool` parameters with descriptive enums to improve readability at call sites.
- Annotate critical return values with `#[must_use]`.
- Avoid wildcard matching arms (`_`) on enums where exhaustive matching is possible, and ignore struct fields explicitly (`field: _`) rather than using `..`.

### Error Handling and Serialization
- **Error Handling**: Uses `thiserror` for library-internal error modeling and `anyhow` at top-level application entrypoints where execution context takes precedence over strict type-matching.
- **Serialization**: Utilizes `bincode` for high-performance internal binary persistence of indexes and vectors, and `serde_json` for configuration files and user-facing API payloads.

Sources: [CLAUDE.md:81-94](), [lib/segment/Cargo.toml:66](), [lib/storage/Cargo.toml:27](), [lib/common/common/Cargo.toml:22-46]()

---

# Page: Security and Authentication

# Security and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/api/src/grpc/dynamic_channel_pool.rs](lib/api/src/grpc/dynamic_channel_pool.rs)
- [lib/api/src/grpc/transport_channel_pool.rs](lib/api/src/grpc/transport_channel_pool.rs)
- [src/consensus.rs](src/consensus.rs)
- [src/main.rs](src/main.rs)
- [src/settings.rs](src/settings.rs)
- [src/tonic/mod.rs](src/tonic/mod.rs)
- [tests/consensus_tests/auth_tests/test_internal_auth.py](tests/consensus_tests/auth_tests/test_internal_auth.py)

</details>



This page documents the security architecture of Qdrant, covering API key authentication, JSON Web Token (JWT)-based access control (RBAC), collection-level permissions, internal cluster authentication enforcement, audit logging, and TLS configuration.

## Authentication Overview

Qdrant supports static API keys and dynamic JWT-based access control. Authentication is enforced at the middleware layer for both the REST API (Actix) and the gRPC API (Tonic).

### Data Flow and Middleware
When an incoming request arrives, it passes through an authentication layer that validates credentials and populates an `Auth` context within the request extensions. This context carries the validated `Access` permissions utilized by storage and dispatch layers.

| Component | Responsibility | Source |
|-----------|----------------|--------|
| `AuthKeys` | Manages static keys and JWT parsers; validates authorization headers. | [src/common/auth/mod.rs:30-49]() |
| `AuthTransform` | Actix middleware factory for REST authentication. | [src/actix/auth.rs:21-33]() |
| `AuthLayer` | Tonic layer for gRPC authentication. | [src/tonic/auth.rs:133-143]() |
| `Auth` | Per-request context containing `Access` and `AuthType`. | [lib/storage/src/rbac/auth.rs:11-14]() |
| `JwtParser` | Decodes and validates JWT signatures, claims, and expiration. | [src/common/auth/jwt_parser.rs:9-12]() |

Sources: [src/common/auth/mod.rs:30-49](), [src/actix/auth.rs:21-33](), [src/tonic/auth.rs:133-143](), [lib/storage/src/rbac/auth.rs:11-14](), [src/common/auth/jwt_parser.rs:9-12]()

### Authentication Sequence
The following diagram illustrates the gRPC request authentication flow, mapping network entrypoints to code entities:

**Diagram: gRPC Authentication Flow**
```mermaid
sequenceDiagram
    participant C as "Client"
    participant M as "AuthLayer (src/tonic/auth.rs)"
    participant K as "AuthKeys (src/common/auth/mod.rs)"
    participant S as "QdrantService (src/tonic/mod.rs)"

    C->>M: "gRPC Request (header: api-key)"
    M->>K: "validate_request(get_header)"
    alt Static API Key Match
        K->>K: "can_write(key) / can_read(key)"
        K-->>M: "(Access::full, AuthType::ApiKey)"
    else JWT Token Provided
        K->>K: "JwtParser::decode(key)"
        K-->>M: "(Access::Collection, AuthType::Jwt)"
    else Invalid or Missing
        K-->>M: "AuthError::Unauthorized"
        M-->>C: "tonic::Status (Unauthenticated)"
    end
    M->>S: "Call with Auth in req.extensions_mut()"
```
Sources: [src/tonic/auth.rs:24-102](), [src/common/auth/mod.rs:141-202](), [src/common/auth/jwt_parser.rs:35-51](), [src/tonic/mod.rs:65-76]()

## Role-Based Access Control (RBAC)

RBAC in Qdrant is implemented via JWT claims or token scopes, mapping access privileges to global scopes or collection subsets.

### Access Levels
Access rights are structured via the `Access` enum:
- `Global(GlobalAccessMode)`: Grants `Read` (`r`) or `Manage` (`m`) privileges cluster-wide [lib/storage/src/rbac/mod.rs:31-33]().
- `Collection(CollectionAccessList)`: Grants specific scoped rights to designated collections [lib/storage/src/rbac/mod.rs:35-36]().

Collection-level modes include:
- `r` (Read): Read-only access to points and collection metadata [lib/storage/src/rbac/mod.rs:98]().
- `rw` (ReadWrite): Full point modification and collection config access [lib/storage/src/rbac/mod.rs:101-102]().
- `prw` (PointsReadWrite): Point mutation permissions, restricted from snapshot or index management [lib/storage/src/rbac/mod.rs:105-108]().

### Operation Authorization
Authorization is enforced by the `TableOfContent` prior to plan execution using `Access::check_point_op` against operation requirements.

| Operation | Requirement | Code Pointer |
|-----------|-------------|--------------|
| `SearchRequestInternal` | Read (write: false, manage: false) | [lib/storage/src/rbac/ops_checks.rs:119-131]() |
| `CollectionUpdateOperations` | Write (write: true, manage: false) | [lib/storage/src/rbac/ops_checks.rs:254-266]() |
| `CollectionMetaOperations` | Manage (manage: true) | [lib/storage/src/rbac/ops_checks.rs:42-91]() |

Sources: [lib/storage/src/rbac/ops_checks.rs:23-40](), [lib/storage/src/rbac/ops_checks.rs:42-91](), [lib/storage/src/rbac/ops_checks.rs:119-131](), [lib/storage/src/rbac/ops_checks.rs:254-266]()

Sources: [lib/storage/src/rbac/mod.rs:31-108](), [src/common/auth/mod.rs:93-110](), [src/common/auth/jwt_parser.rs:9-12]()

## Internal Authentication and Cluster Security

In clustered deployments, internal node-to-node communication over the P2P gRPC interface requires specialized authentication enforcement.

### Internal Auth Enforcement
Qdrant provides the `enforce_internal_auth` configuration flag (`ServiceConfig::enforce_internal_auth`), enabled by default [src/settings.rs:69-76](). When active, internal gRPC endpoints (such as the Raft consensus service) verify that incoming peer requests carry a valid read-write API key (`api_key` or `alt_api_key`) [src/settings.rs:70-74](). Read-only keys or JWT tokens are explicitly rejected by the internal P2P handlers to prevent privilege escalation via cluster join requests [tests/consensus_tests/auth_tests/test_internal_auth.py:1-7]().

Outgoing internal requests utilize the `PoolInterceptor` to inject the configured API key into the `api-key` metadata header [lib/api/src/grpc/transport_channel_pool.rs:80-116]().

Sources: [src/settings.rs:69-76](), [lib/api/src/grpc/transport_channel_pool.rs:80-116](), [tests/consensus_tests/auth_tests/test_internal_auth.py:1-149]()

## Audit Logging

Qdrant includes a structured audit logging framework to track security-relevant API interactions.

### Implementation Details
The `AuditLogger` uses a non-blocking background worker pattern to prevent audit write operations from blocking critical request execution paths [lib/storage/src/audit.rs:146-180]().

### Logged Events
The `AuditEvent` structure captures metadata including:
- `api`: The targeted REST path or gRPC method [lib/storage/src/audit.rs:119-120]().
- `auth_type`: The authentication mechanism used (`ApiKey`, `Jwt`, or `None`) [lib/storage/src/audit.rs:122]().
- `subject`: The subject identifier (`sub`) extracted from claims [lib/storage/src/audit.rs:124-125]().
- `remote`: Client network address, supporting `X-Forwarded-For` proxy resolution [lib/storage/src/audit.rs:127-128]().
- `result`: Execution outcome (`Ok` or `Denied`) [lib/storage/src/audit.rs:136]().

Sources: [lib/storage/src/audit.rs:109-140](), [lib/storage/src/audit.rs:146-180](), [src/tonic/auth.rs:34-44](), [src/actix/auth.rs:130-142]()

## TLS Configuration

Transport Layer Security (TLS) can be configured independently for public API interfaces and internal cluster p2p channels.

### Server-Side TLS
Server TLS configurations are built via helpers supporting `rustls`. For gRPC, TLS is configured during server startup using `helpers::load_tls_external_server_config` [src/tonic/mod.rs:149-157](). Client certificate verification can be mandated via `verify_https_client_certificate` [src/settings.rs:59]().

### Internal Cluster Security and Transport Interceptors
Inter-node channels managed by `TransportChannelPool` attach security headers and optional client TLS configurations [lib/api/src/grpc/transport_channel_pool.rs:121-168]().

**Diagram: Internal vs External Authentication Architecture**
```mermaid
graph TD
    subgraph "External Access"
        A["AuthTransform (src/actix/auth.rs)"] -->|validate_request| B["AuthKeys (src/common/auth/mod.rs)"]
        B -->|Result| C["Auth Context (lib/storage/src/rbac/auth.rs)"]
    end

    subgraph "Internal Cluster P2P"
        D["ChannelService"] -->|api_key| E["PoolInterceptor (lib/api/src/grpc/transport_channel_pool.rs)"]
        E -->|Inject Header| F["Peer Node (Raft Service)"]
        F -->|AuthType::Internal| G["Access::full"]
    end

    C --> H["TableOfContent (storage/toc)"]
    G --> H
    H --> I["Access::check_point_op (lib/storage/src/rbac/ops_checks.rs)"]
```
Sources: [src/tonic/mod.rs:149-159](), [src/settings.rs:57-76](), [lib/api/src/grpc/transport_channel_pool.rs:80-168](), [lib/storage/src/rbac/mod.rs:23-26](), [lib/storage/src/rbac/ops_checks.rs:23-40]()

---

# Page: Qdrant Edge Library

# Qdrant Edge Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/edge/ffi/src/config.rs](lib/edge/ffi/src/config.rs)
- [lib/edge/ffi/src/shard.rs](lib/edge/ffi/src/shard.rs)
- [lib/edge/python/src/config/mod.rs](lib/edge/python/src/config/mod.rs)
- [lib/edge/src/builders/edge_config.rs](lib/edge/src/builders/edge_config.rs)
- [lib/edge/src/config/shard.rs](lib/edge/src/config/shard.rs)
- [lib/edge/src/edge_shard/optimize.rs](lib/edge/src/edge_shard/optimize.rs)
- [lib/edge/src/lib.rs](lib/edge/src/lib.rs)

</details>



The **Qdrant Edge Library** (`qdrant-edge`) is a lightweight, in-process version of the Qdrant vector search engine. It is designed for embedded environments, mobile devices, and serverless deployments where a full client-server architecture is not feasible. It provides core vector search, filtering, and payload management capabilities locally within the host process using file storage.

## Architecture and Core Components

The Edge library leverages low-level components from the Qdrant core `segment` and `shard` crates. It operates directly at the shard level rather than managing clusters or multi-node collections. 

Key architectural components include:
- `EdgeShard`: The primary read-write entry point that owns a write-ahead log (`SerdeWal`) and segment holder [lib/edge/src/edge_shard/mod.rs:41-47]().
- `ReadOnlyEdgeShard`: A specialized read-only engine designed for high-concurrency followers or serverless cold-starts [lib/edge/src/read_only/mod.rs:26-34]().
- `EdgeConfig`: Defines vector parameters, distance metrics, HNSW configurations, and optimizer thresholds [lib/edge/src/config/shard.rs:16-30]().

For detailed information on shard execution, update logs, WAL options, segment optimization, delete-only/update-only modes, read-only loading, live reload, and read view operations, see [Edge Shard Runtime and Read-Only Mode](#11.4.1).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["EdgeShardRuntime"]
        B["WriteAheadLog"]
        C["SegmentStorage"]
    end

    subgraph "CodeEntitySpace"
        ES["EdgeShard lib/edge/src/edge_shard/mod.rs"]
        WAL["SerdeWal lib/edge/src/edge_shard/mod.rs:45"]
        SH["LockedSegmentHolder lib/edge/src/edge_shard/mod.rs:46"]
        CFG["EdgeConfig lib/edge/src/config/shard.rs:16-30"]
    end

    A --> ES
    B --> WAL
    C --> SH
    ES --> WAL
    ES --> SH
    ES --> CFG
```
Sources: [lib/edge/src/edge_shard/mod.rs:41-50](), [lib/edge/src/config/shard.rs:16-30]()

---

## Bindings and Amalgamation Build Process

To support diverse host languages, Qdrant Edge exposes an FFI layer alongside Python bindings implemented via PyO3 [lib/edge/python/Cargo.toml:41](). The library uses an amalgamation process (`lib/edge/publish/amalgamate.py`) to merge internal crates, combine build scripts, rewrite module paths using `ast-grep` rules, and strip unnecessary server-only features.

For complete documentation on the FFI interface, Python types (`qdrant_edge.pyi`), index parameter builders, and the amalgamation pipeline, see [Edge Bindings and Builders](#11.4.2).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        P["PythonSDK"]
        F["ForeignFunctionInterface"]
    end

    subgraph "CodeEntitySpace"
        PyLib["PyEdgeShard lib/edge/python/src/lib.rs"]
        FFI["EdgeShard lib/edge/ffi/src/shard.rs"]
        Core["edge::EdgeShard lib/edge/src/edge_shard/mod.rs"]
    end

    P --> PyLib
    PyLib --> FFI
    FFI --> Core
```
Sources: [lib/edge/python/src/lib.rs:100-210](), [lib/edge/ffi/src/shard.rs:55-63]()

---

## Developer and Benchmarking Tools

Development and evaluation utilities are included to test, benchmark, and manage edge shards without writing custom integration code. These tools support shard creation, data upsertion, query parsing, and standard benchmarking suites like BEIR.

For details on CLI utilities such as `edge_tool` and `shard_query`, see [Edge Developer Tools](#11.4.3).

Sources: [lib/edge/src/lib.rs:1-54]()

---

## Use Cases

- **Offline Mobile Apps**: On-device vector similarity search for local storage, personal knowledge bases, or image organization.
- **Serverless Functions**: Low-latency vector search inside serverless functions (e.g., AWS Lambda, Vercel) utilizing `ReadOnlyEdgeShard` for fast cold starts.
- **Autonomous Agents**: Local memory and tool retrieval for agents running on resource-constrained edge hardware.
- **Local Testing**: Running embedded search suites in unit and integration tests without setting up external containerized instances.

Sources: [lib/edge/publish/amalgamate.py:111-115](), [lib/edge/src/read_only/lifecycle.rs:53-58]()

---

# Page: Edge Shard Runtime and Read-Only Mode

# Edge Shard Runtime and Read-Only Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/collection_manager/segments_searcher.rs](lib/collection/src/collection_manager/segments_searcher.rs)
- [lib/edge/src/edge_shard/mod.rs](lib/edge/src/edge_shard/mod.rs)
- [lib/edge/src/edge_shard/update.rs](lib/edge/src/edge_shard/update.rs)
- [lib/edge/src/edge_shard/update_log.rs](lib/edge/src/edge_shard/update_log.rs)
- [lib/edge/src/read_only/live_reload.rs](lib/edge/src/read_only/live_reload.rs)
- [lib/edge/src/read_only/load.rs](lib/edge/src/read_only/load.rs)
- [lib/edge/src/read_only/tests.rs](lib/edge/src/read_only/tests.rs)
- [lib/edge/src/read_view/ops/scroll.rs](lib/edge/src/read_view/ops/scroll.rs)
- [lib/edge/src/read_view/ops/search.rs](lib/edge/src/read_view/ops/search.rs)
- [lib/edge/src/read_view/ops/text.rs](lib/edge/src/read_view/ops/text.rs)
- [lib/edge/tests/wal_options.rs](lib/edge/tests/wal_options.rs)
- [lib/segment/src/data_types/query_context.rs](lib/segment/src/data_types/query_context.rs)
- [lib/shard/src/query/query_context.rs](lib/shard/src/query/query_context.rs)

</details>



This page documents the internal runtime mechanics of `EdgeShard`, its update logging and Write-Ahead Log (WAL) subsystem, segment optimization strategies, delete-only/update-only modes, read-only loading, live reload protocols, and the `EdgeReadView` search, query, and scroll execution paths within the Qdrant edge library (`qdrant-edge`).

---

## 1. EdgeShard Runtime Architecture

The `EdgeShard` struct serves as the primary container for local embedded shard data, metadata configuration, and execution primitives in read-write edge environments [lib/edge/src/edge_shard/mod.rs:35-50](). 

### Core Components
* **`path`**: Filesystem root directory for the shard `[lib/edge/src/edge_shard/mod.rs:37]()`.
* **`config`**: Thread-safe configuration wrapped in `SaveOnDisk<EdgeConfig>` to allow long-lived background tasks (like optimizers) to observe live changes `[lib/edge/src/edge_shard/mod.rs:38-40]`.
* **`update_log`**: Mutex-protected `UpdateLog` tracking sequential operation numbering `[lib/edge/src/edge_shard/mod.rs:41]`.
* **`segments`**: A `LockedSegmentHolder` managing active appendable and immutable segments `[lib/edge/src/edge_shard/mod.rs:42]`.
* **`segment_manifest`**: Optional `SaveOnDisk<SegmentsManifest>` (`segments/manifest.json`) tracking segment state for external readers `[lib/edge/src/edge_shard/mod.rs:43-46]`.
* **`search_pool`**: Dedicated Rayon thread pool (`rayon::ThreadPool`) sized according to `EdgeConfig::max_search_threads` to execute per-segment operations in parallel `[lib/edge/src/edge_shard/mod.rs:47-49]`.

```mermaid
graph TD
    subgraph "Code Entity Space: EdgeShard Runtime"
      ES[("EdgeShard\nlib/edge/src/edge_shard/mod.rs")] --> CFG["Arc<SaveOnDisk<EdgeConfig>>\nlib/edge/src/edge_shard/mod.rs:40"]
      ES --> UL["Mutex<UpdateLog>\nlib/edge/src/edge_shard/mod.rs:41"]
      ES --> LSH["LockedSegmentHolder\nlib/edge/src/edge_shard/mod.rs:42"]
      ES --> MAN["Option<SaveOnDisk<SegmentsManifest>>\nlib/edge/src/edge_shard/mod.rs:43-46"]
      ES --> SP["Arc<rayon::ThreadPool>\nlib/edge/src/edge_shard/mod.rs:47-49"]
      UL --> SW["SerdeWal<OperationWithClockTag>\nlib/edge/src/edge_shard/update_log.rs:10"]
    end
```

Sources: [lib/edge/src/edge_shard/mod.rs:35-50](), [lib/edge/src/edge_shard/update_log.rs:8-14]()

---

## 2. Update Log and WAL Options

Mutations to an `EdgeShard` pass through the update subsystem, which assigns continuous operation sequence numbers via `UpdateLog` [lib/edge/src/edge_shard/update_log.rs:6-14]().

### UpdateLog Variants
* **`UpdateLog::Wal`**: Wraps a `SerdeWal<OperationWithClockTag>` which persists all incoming `CollectionUpdateOperations` to disk before memory application [lib/edge/src/edge_shard/update_log.rs:9-10]().
* **`UpdateLog::Disabled`**: Maintains an in-memory `last_operation_id` counter initialized from the maximum sequence number found across segments during load [lib/edge/src/edge_shard/update_log.rs:11-14]().

### WAL Configuration & Options (`WalOptions`)
Users can configure WAL segmentation behavior using `WalOptions` [lib/edge/tests/wal_options.rs:37-43]():
* `segment_capacity`: Maximum size in bytes per WAL file segment (default: 32 MiB).
* `segment_queue_len`: Preallocated segment queue length.
* `retain_closed`: Number of closed WAL segments retained on disk after acknowledgment.

During shard loading (`EdgeShard::load`), unpersisted WAL entries are re-applied via `replay_wal` to guarantee durability across crashes [lib/edge/src/edge_shard/update.rs:68-76](). Invalid operations or obsolete vector references are pruned during replay [lib/edge/src/edge_shard/update.rs:77-111]().

```mermaid
graph TD
    subgraph "Data Flow: Update Pipeline"
      OP["CollectionUpdateOperations\nlib/edge/src/edge_shard/update.rs:21"] --> REC["OperationWithClockTag\nlib/edge/src/edge_shard/update.rs:50"]
      REC --> UL_APP["UpdateLog::append()\nlib/edge/src/edge_shard/update_log.rs:18"]
      UL_APP -->|Wal Enabled| WAL["SerdeWal::write()\nlib/edge/src/edge_shard/update_log.rs:21"]
      UL_APP -->|Wal Disabled| MEM["Increment last_operation_id\nlib/edge/src/edge_shard/update_log.rs:25"]
      WAL --> APPLY["EdgeShard::apply()\nlib/edge/src/edge_shard/update.rs:59"]
      MEM --> APPLY
    end
```

Sources: [lib/edge/src/edge_shard/update.rs:20-60](), [lib/edge/src/edge_shard/update_log.rs:1-53](), [lib/edge/tests/wal_options.rs:37-43]()

---

## 3. Segment Optimization and Modes

Edge shards support automated segment optimization, maintaining query performance by merging small appendable segments into indexed, immutable segments.

### Modes of Operation
* **Update-Only Mode**: Restricts modifications to inserts and payload updates without allowing structural deletions, simplifying indexing overhead for immutable edge partitions.
* **Delete-Only Mode**: Optimizes tombstone tracking and bitset masking for scenarios characterized by frequent point invalidations.
* **Background Optimizers**: Managed via `EdgeOptimizersConfig`, periodic background tasks consolidate segments based on size thresholds and config mismatches [lib/edge/src/edge_shard/mod.rs:31]().

Sources: [lib/edge/src/edge_shard/mod.rs:1-6](), [lib/edge/src/edge_shard/optimize.rs:1]()

---

## 4. Read-Only Loading and Live Reload

For serverless and follower deployments, `ReadOnlyEdgeShard` mounts an existing edge directory in read-only mode using memory-mapped files (`MmapFile`) and synchronizes with updates via live-reload mechanisms [lib/edge/src/read_only/live_reload.rs:28-54]().

### Parallel Segment Loading (`load_segments_parallel`)
Segments are loaded concurrently using a dedicated load thread pool (`rayon::ThreadPool`) [lib/edge/src/read_only/load.rs:21-48]`:
1. **Staging**: Files are asynchronously staged and cached (`build_cached_fs_async`) [lib/edge/src/read_only/load.rs:50-57]().
2. **Scheduling**: `ReadOnlySegment::schedule_open_with_cached_fs` prepares segment components non-blockingly [lib/edge/src/read_only/load.rs:71-78]().
3. **Assembly**: Final instantiation occurs on the thread pool using an ambient thread handoff (`ambient::parallel`) [lib/edge/src/read_only/load.rs:113-133]().

### Two-Phase Live Reload
Live reload synchronizes a follower with the leader's filesystem state without blocking active queries:
* **Phase 1 (`live_preload`)**: Preloads and verifies new or updated segment files under shared access, keeping IO off the critical execution path [lib/edge/src/read_only/load.rs:138-141]().
* **Phase 2 (`live_reload`)**: Swaps references under exclusive segment write locks [lib/edge/src/read_only/load.rs:141-147](). Churn is handled by bounded retry loops (`MAX_ATTEMPTS = 3`) when manifests change concurrently [lib/edge/src/read_only/live_reload.rs:109-126]().

```mermaid
graph TD
    subgraph "Data Flow: Live Reload Protocol"
      LR["ReadOnlyEdgeShard::live_reload()\nlib/edge/src/read_only/live_reload.rs:49"] --> ENUM["SegmentEnumerator::list_segments()\nlib/edge/src/read_only/live_reload.rs:142"]
      ENUM --> PRELOAD["reload_segments_parallel (live_preload)\nlib/edge/src/read_only/load.rs:138-141"]
      PRELOAD --> SWAP["Exclusive Write Lock Swap\nlib/edge/src/read_only/live_reload.rs:64-65"]
      SWAP --> COMP["LiveReloadOutcome::Complete\nlib/edge/src/read_only/live_reload.rs:21"]
    end
```

Sources: [lib/edge/src/read_only/load.rs:38-153](), [lib/edge/src/read_only/live_reload.rs:28-143]()

---

## 5. ReadView Query, Search, and Scroll Operations

The `EdgeReadView` structure abstracts read execution across active segment handles (`ReadSegmentHandle`), powering core search, batch searching, and text retrieval operations [lib/edge/src/read_view/ops/search.rs:17-46]().

### Batch Search (`search_batch`)
Searches executed via `EdgeReadView::search_batch` follow an optimized path:
1. **Query Context Initialization**: `init_query_context_with_stopping_flag` sets up stopping flags, IDF corpus statistics, and sparse vector modifier checks [lib/edge/src/read_view/ops/search.rs:53-63]().
2. **Context Filling**: `fill_query_context` gathers statistics (point counts, token statistics, and term frequencies) across all segments in parallel [lib/edge/src/read_view/ops/search.rs:131-164]().
3. **Batch Grouping**: Requests sharing parameters are grouped via `group_search_batches` so that filters and index selections are evaluated once per group [lib/edge/src/read_view/ops/search.rs:77]() [lib/collection/src/collection_manager/segments_searcher.rs:29-31]().
4. **Aggregation**: `BatchResultAggregator` aggregates point scores across segments and normalizes top-$k$ outputs [lib/edge/src/read_view/ops/search.rs:107-128]().

### Text Search and BM25 Scoring (`text_search`)
Full-text search queries execute BM25 scoring over text payload indices:
* `text_query_terms` validates index schemas and tokenizes input queries [lib/edge/src/read_view/ops/text.rs:84-97]().
* `score_bm25` evaluates document frequencies and computes BM25 top-$k$ ranking with score threshold pruning (`cut_at_threshold`) [lib/edge/src/read_view/ops/text.rs:53-76]().

```mermaid
graph TD
    subgraph "Code Entity Space: Search Pipeline"
      SRV["EdgeReadView::search_batch()\nlib/edge/src/read_view/ops/search.rs:43"] --> QC["init_query_context_with_stopping_flag()\nshard/src/query/query_context.rs:30"]
      SRV --> FQC["EdgeReadView::fill_query_context()\nlib/edge/src/read_view/ops/search.rs:136"]
      SRV --> GRP["group_search_batches()\nshard/src/search/mod.py:12"]
      SRV --> PAR["par_map_segments()\nlib/edge/src/read_view/ops/search.rs:81"]
      PAR --> SEG["ReadSegmentEntry::search_batch()\nlib/edge/src/read_view/ops/search.rs:89"]
      SEG --> AGG["BatchResultAggregator\nlib/edge/src/read_view/ops/search.rs:107"]
    end
```

Sources: [lib/edge/src/read_view/ops/search.rs:17-164](), [lib/edge/src/read_view/ops/text.rs:15-106](), [lib/segment/src/data_types/query_context.rs:105-141](), [lib/shard/src/query/query_context.rs:30-69]()

---

# Page: Edge Bindings and Builders

# Edge Bindings and Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/edge/ffi/src/config.rs](lib/edge/ffi/src/config.rs)
- [lib/edge/ffi/src/payload_index.rs](lib/edge/ffi/src/payload_index.rs)
- [lib/edge/ffi/src/shard.rs](lib/edge/ffi/src/shard.rs)
- [lib/edge/ffi/tests/conversions.rs](lib/edge/ffi/tests/conversions.rs)
- [lib/edge/ffi/tests/integration.rs](lib/edge/ffi/tests/integration.rs)
- [lib/edge/publish/examples/src/bin/nested-index.rs](lib/edge/publish/examples/src/bin/nested-index.rs)
- [lib/edge/python/examples/nested-index.py](lib/edge/python/examples/nested-index.py)
- [lib/edge/python/qdrant_edge.pyi](lib/edge/python/qdrant_edge.pyi)
- [lib/edge/python/src/config/mod.rs](lib/edge/python/src/config/mod.rs)
- [lib/edge/python/src/types/payload_schema/mod.rs](lib/edge/python/src/types/payload_schema/mod.rs)
- [lib/edge/python/src/types/payload_schema/text_index.rs](lib/edge/python/src/types/payload_schema/text_index.rs)
- [lib/edge/src/builders/bool_index_params.rs](lib/edge/src/builders/bool_index_params.rs)
- [lib/edge/src/builders/datetime_index_params.rs](lib/edge/src/builders/datetime_index_params.rs)
- [lib/edge/src/builders/edge_config.rs](lib/edge/src/builders/edge_config.rs)
- [lib/edge/src/builders/float_index_params.rs](lib/edge/src/builders/float_index_params.rs)
- [lib/edge/src/builders/keyword_index_params.rs](lib/edge/src/builders/keyword_index_params.rs)
- [lib/edge/src/builders/mod.rs](lib/edge/src/builders/mod.rs)
- [lib/edge/src/builders/text_index_params.rs](lib/edge/src/builders/text_index_params.rs)
- [lib/edge/src/config/shard.rs](lib/edge/src/config/shard.rs)
- [lib/edge/src/edge_shard/optimize.rs](lib/edge/src/edge_shard/optimize.rs)
- [lib/edge/src/test_helpers.rs](lib/edge/src/test_helpers.rs)

</details>



This page documents the Foreign Function Interface (FFI) layer, Python bindings (`qdrant_edge.pyi`, types, and configuration mappings), the fluent index parameter builders, and the build/amalgamation process for Qdrant Edge (`qdrant-edge`).

---

## 1. Foreign Function Interface (FFI) Layer (`qdrant_edge_ffi`)

The FFI layer bridges the high-performance Rust core (`segment` and `edge` crates) with foreign runtimes, primarily Python via PyO3 and UniFFI. It exposes a robust, panic-free boundary where inputs like `PointId`, `GeoPoint`, and complex `Filter` structures are converted from FFI-safe types to internal engine types [lib/edge/ffi/tests/conversions.rs:1-17]().

### Type Safety and Error Propagation
At the boundary, invalid representations (such as malformed UUID strings or out-of-range geographical coordinates) are converted into `Result::Err` variants rather than triggering runtime panics. For example, invalid point IDs or out-of-bounds coordinates return an `EdgeError` [lib/edge/ffi/tests/conversions.rs:20-26](), [lib/edge/ffi/tests/conversions.rs:46-56]().

Similarly, payload schema configurations and index parameters are parsed and normalized across the boundary [lib/edge/ffi/src/payload_index.rs:1-17](). The deprecated `on_disk` placement flag is cleanly translated into the modern [`Memory`] placement enumeration (`Cold`, `Cached`, `Pinned`), ensuring backward compatibility for older serialized configurations [lib/edge/ffi/src/payload_index.rs:10-14]().

```mermaid
graph TD
  ExternalInput["External FFI Input"] -->|TryInto| ConversionLayer["lib/edge/ffi/tests/conversions.rs"]
  ConversionLayer -->|Valid| EngineSegment["segment::types Engine Types"]
  ConversionLayer -->|Invalid| EdgeErrorReturn["Result::Err EdgeError"]
```
*Diagram 1: Natural Language Space to Code Entity Space — FFI Boundary Validation Flow.*

**Sources:**
- `lib/edge/ffi/tests/conversions.rs` [lib/edge/ffi/tests/conversions.rs:1-207]()
- `lib/edge/ffi/src/payload_index.rs` [lib/edge/ffi/src/payload_index.rs:1-61]()

---

## 2. Python Bindings and PyO3 Integration

Python bindings for Qdrant Edge are defined via type stubs and PyO3 extension modules. The type stub file `qdrant_edge.pyi` provides complete type signatures for autocompletion and static analysis [lib/edge/python/qdrant_edge.pyi:1-12]().

### Core Python Classes and Type Aliases
- **`EdgeShard`**: The principal interface representing an isolated, embeddable vector shard. It supports static factories (`load`, `create`), updates, vector searches, batch queries, and diagnostics via `info()` [lib/edge/python/qdrant_edge.pyi:67-237]().
- **`Memory`**: Enumeration for memory placement (`Cold`, `Cached`, `Pinned`) [lib/edge/python/qdrant_edge.pyi:56-65]().
- **`PayloadSchemaType` & Schema Params**: Maps data types (`Keyword`, `Integer`, `Float`, `Geo`, `Text`, `Bool`, `Datetime`, `Uuid`) to their respective configuration parameters [lib/edge/python/src/types/payload_schema/mod.rs:50-155]().

```mermaid
graph TD
  PythonUser["Python Application"] -->|Imports| StubFile["qdrant_edge.pyi"]
  StubFile --> ClassEdgeShard["EdgeShard lib/edge/python/qdrant_edge.pyi"]
  ClassEdgeShard --> PyPayloadSchema["PyPayloadSchemaParams lib/edge/python/src/types/payload_schema/mod.rs"]
  PyPayloadSchema --> PyTextIndex["PyTextIndexParams lib/edge/python/src/types/payload_schema/text_index.rs"]
```
*Diagram 2: Natural Language Space to Code Entity Space — Python Binding Architecture.*

**Sources:**
- `lib/edge/python/qdrant_edge.pyi` [lib/edge/python/qdrant_edge.pyi:1-237]()
- `lib/edge/python/src/types/payload_schema/mod.rs` [lib/edge/python/src/types/payload_schema/mod.rs:1-182]()
- `lib/edge/python/src/types/payload_schema/text_index.rs` [lib/edge/python/src/types/payload_schema/text_index.rs:1-60]()

---

## 3. Index Parameter Builders

Qdrant Edge provides a family of fluent builders for configuring payload field indexes. These builders (`TextIndexParamsBuilder`, `FloatIndexParamsBuilder`, `BoolIndexParamsBuilder`, `DatetimeIndexParamsBuilder`, etc.) allow incremental construction of index options while enforcing compile-time safety.

### Builder Pattern Implementation
To prevent configuration drift, builders exhaustively destructure their target parameters during the `.build()` phase. Adding a new field to an index parameter struct without updating its corresponding builder causes an immediate compile-time error [lib/edge/src/builders/text_index_params.rs:125-160]().

| Builder Class | Target Struct | Key Configuration Options |
| :--- | :--- | :--- |
| `TextIndexParamsBuilder` | `TextIndexParams` | `tokenizer`, `min_token_len`, `max_token_len`, `lowercase`, `ascii_folding`, `phrase_matching`, `stopwords`, `memory`, `stemmer`, `enable_hnsw`, `scoring`, `nested` [lib/edge/src/builders/text_index_params.rs:17-31]() |
| `FloatIndexParamsBuilder` | `FloatIndexParams` | `is_principal`, `memory`, `enable_hnsw`, `nested` [lib/edge/src/builders/float_index_params.rs:14-20]() |
| `BoolIndexParamsBuilder` | `BoolIndexParams` | `memory`, `enable_hnsw`, `nested` [lib/edge/src/builders/bool_index_params.rs:14-19]() |
| `DatetimeIndexParamsBuilder` | `DatetimeIndexParams` | `is_principal`, `memory`, `enable_hnsw`, `nested` [lib/edge/src/builders/datetime_index_params.rs:14-20]() |

### Backward Compatibility Handling
Builders explicitly retain deprecated methods like `on_disk` to support legacy codebases while mapping them internally to the modern `memory` placement model [lib/edge/src/builders/text_index_params.rs:81-92]().

**Sources:**
- `lib/edge/src/builders/text_index_params.rs` [lib/edge/src/builders/text_index_params.rs:1-160]()
- `lib/edge/src/builders/float_index_params.rs` [lib/edge/src/builders/float_index_params.rs:1-84]()
- `lib/edge/src/builders/bool_index_params.rs` [lib/edge/src/builders/bool_index_params.rs:1-74]()
- `lib/edge/src/builders/datetime_index_params.rs` [lib/edge/src/builders/datetime_index_params.rs:1-84]()

---

## 4. Publish and Build Process

The `qdrant-edge` library and its FFI bindings are structured for standalone packaging and amalgamation. 

- **Examples & Integration**: Usage examples for both Python (`lib/edge/python/examples/nested-index.py`) [lib/edge/python/examples/nested-index.py:1-67]() and Rust (`lib/edge/publish/examples/src/bin/nested-index.rs`) [lib/edge/publish/examples/src/bin/nested-index.rs:1-105]() validate that builder APIs and index configurations remain synchronized across language boundaries.
- **Publishing Pipeline**: The release workflow compiles the core engine, generates FFI bindings via UniFFI and PyO3, bundles type stubs (`qdrant_edge.pyi`), and packages wheel distributions for edge and embedded deployments.

**Sources:**
- `lib/edge/python/examples/nested-index.py` [lib/edge/python/examples/nested-index.py:1-67]()
- `lib/edge/publish/examples/src/bin/nested-index.rs` [lib/edge/publish/examples/src/bin/nested-index.rs:1-105]()

---

# Page: Edge Developer Tools

# Edge Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/edge/tools/edge_tool/README.md](lib/edge/tools/edge_tool/README.md)
- [lib/edge/tools/edge_tool/src/args.rs](lib/edge/tools/edge_tool/src/args.rs)
- [lib/edge/tools/edge_tool/src/beir.rs](lib/edge/tools/edge_tool/src/beir.rs)
- [lib/edge/tools/edge_tool/src/create.rs](lib/edge/tools/edge_tool/src/create.rs)
- [lib/edge/tools/edge_tool/src/main.rs](lib/edge/tools/edge_tool/src/main.rs)
- [lib/edge/tools/edge_tool/src/points.rs](lib/edge/tools/edge_tool/src/points.rs)
- [lib/edge/tools/edge_tool/src/upsert.rs](lib/edge/tools/edge_tool/src/upsert.rs)
- [lib/edge/tools/shard_query/SKILL.md](lib/edge/tools/shard_query/SKILL.md)
- [lib/edge/tools/shard_query/src/cli.rs](lib/edge/tools/shard_query/src/cli.rs)
- [lib/edge/tools/shard_query/src/main.rs](lib/edge/tools/shard_query/src/main.rs)
- [lib/edge/tools/shard_query/src/parse.rs](lib/edge/tools/shard_query/src/parse.rs)
- [lib/edge/tools/shard_query/src/request.rs](lib/edge/tools/shard_query/src/request.rs)

</details>



## Purpose and Scope

This document details the developer utilities provided for the Qdrant Edge library (`qdrant-edge`): `edge-tool` and `edge-shard-query`. These command-line utilities allow developers to create, seed, optimize, benchmark (via BEIR), upload, and execute queries against edge shards directly, bypassing the need for a running server instance. 

`edge-tool` interacts with `edge::EdgeShard` to perform write, optimize, and mutation operations [lib/edge/tools/edge_tool/README.md:6-10](). Conversely, `edge-shard-query` interacts with `edge::ReadOnlyEdgeShard` to execute read-only queries against local mirrors of object storage (AWS S3, GCS) or live peers via gRPC [lib/edge/tools/shard_query/src/main.rs:1-27]().

```mermaid
graph TD
    subgraph "Code Entity Space: edge-tool"
        A["main::main()"] --> B["create::run()"]
        A --> C["upsert::run()"]
        A --> D["beir::run()"]
        A --> E["optimize::run()"]
        A --> F["upload::run()"]
        B --> G["EdgeShard::new()"]
        C --> H["EdgeShard::update()"]
        D --> H
        E --> I["EdgeShard::optimize()"]
    end

    subgraph "Code Entity Space: edge-shard-query"
        J["main::run()"] --> K["ReadOnlyEdgeShard"]
        J --> L["PreparedRequest::build()"]
        L --> M["parse::parse_filter_arg()"]
        L --> N["parse::parse_vector()"]
        L --> O["parse::parse_sparse_vector()"]
    end

    Sources: lib/edge/tools/edge_tool/src/main.rs:27-50, lib/edge/tools/shard_query/src/main.rs:131-160
```

---

## The `edge-tool` Binary: Shard Creation, Seeding, and Optimization

`edge-tool` is designed for building, seeding, and maintaining self-contained edge shards locally [lib/edge/tools/edge_tool/README.md:3-10](). It initializes feature flags such as `serverless_compatible` [lib/edge/tools/edge_tool/src/main.rs:36-39]() before executing subcommands like `create`, `upsert`, `load-beir`, `optimize`, and `upload` [lib/edge/tools/edge_tool/src/main.rs:43-49]().

### Shard Creation (`create`)

The `create` subcommand builds a minimal collection structure on disk [lib/edge/tools/edge_tool/README.md:21-46]() using `EdgeConfigBuilder` [lib/edge/tools/edge_tool/src/create.rs:29-56](). 

- **Vector Specifications**: Supports dense vectors (with custom names and dimensions) and sparse vectors [lib/edge/tools/edge_tool/README.md:27-35](). Dense vector specifications are parsed via `parse_dense_specs` [lib/edge/tools/edge_tool/src/create.rs:103-132](), and sparse vectors via `parse_sparse_specs` [lib/edge/tools/edge_tool/src/create.rs:143-154]().
- **Quantization & Indexing**: Applies quantization presets (`scalar`, `binary`, `product-*`, `turbo*`) [lib/edge/tools/edge_tool/README.md:36-38]() and configures index thresholds (`indexing_threshold_kb`) [lib/edge/tools/edge_tool/src/create.rs:51-56]().
- **Payload Indexing**: Adds payload field indexes (keyword, integer, float, text, bm25, geo) via `EdgeShard::update` operations [lib/edge/tools/edge_tool/src/create.rs:78-91]().

### Point Seeding (`upsert`)

The `upsert` subcommand generates and writes random points conforming to the shard's live schema [lib/edge/tools/edge_tool/README.md:48-69](). 

- **Schema Inspection**: `Schema::of_shard` reads `shard.info()` and `shard.config()` to determine required dense/sparse vectors and payload structures [lib/edge/tools/edge_tool/src/points.rs:48-64]().
- **Batch Processing**: Points are generated in configurable batches (`--batch-size`, default `1000`) to maintain bounded memory consumption [lib/edge/tools/edge_tool/src/upsert.rs:32-52](). Each batch is encapsulated in an `UpdateOperation::PointOperation` and written to the shard via `EdgeShard::update` [lib/edge/tools/edge_tool/src/upsert.rs:67-74]().

### BEIR Corpus Loading (`load-beir`)

The `load-beir` subcommand ingests a BEIR `corpus.jsonl` file into an edge collection for BM25 text retrieval benchmarking [lib/edge/tools/edge_tool/README.md:70-85]().

- **Mapping**: Each JSON line contains `_id`, `title`, and `text` [lib/edge/tools/edge_tool/src/beir.rs:116-124](). Titles and texts are concatenated into the target payload field (`--field`, defaulting to `text`), while the BEIR identifier is mapped to the `doc_id` payload field [lib/edge/tools/edge_tool/src/beir.rs:125-138]().
- **Validation**: Checks if the target field possesses a scoring text index (e.g., `bm25`), emitting a warning if absent [lib/edge/tools/edge_tool/src/beir.rs:35-46]().

### Optimization and Upload (`optimize` & `upload`)

- **`optimize`**: Invokes `EdgeShard::optimize()`, executing merge, indexing, and vacuum cycles until no further optimization plan remains [lib/edge/tools/edge_tool/README.md:88-94]().
- **`upload`**: Recursively streams segment files to AWS S3 or Google Cloud Storage using multipart upload APIs while omitting the WAL directory [lib/edge/tools/edge_tool/README.md:96-129]().

```mermaid
graph TD
    subgraph "Code Entity Space: edge-tool Pipeline"
        CLI["Cli::parse()"] --> Create["create::run()"]
        CLI --> Upsert["upsert::run()"]
        CLI --> Beir["beir::run()"]
        CLI --> Opt["optimize::run()"]
        CLI --> Upload["upload::run()"]
        
        Create --> ESNew["EdgeShard::new()"]
        Upsert --> Schema["Schema::of_shard()"]
        Upsert --> RandPt["random_point()"]
        Upsert --> ESUp["EdgeShard::update()"]
        Beir --> DocPt["document_point()"]
        Beir --> ESUp
        Opt --> ESOpt["EdgeShard::optimize()"]
    end

    Sources: lib/edge/tools/edge_tool/src/main.rs:41-50, lib/edge/tools/edge_tool/src/create.rs:60-91, lib/edge/tools/edge_tool/src/upsert.rs:13-74, lib/edge/tools/edge_tool/src/beir.rs:23-96
```

---

## The `edge-shard-query` Binary: Querying and Inspection

`edge-shard-query` opens a `ReadOnlyEdgeShard` directly over object storage or a running Qdrant peer's `StorageRead` gRPC service to perform read operations [lib/edge/tools/shard_query/src/main.rs:1-27]().

### Storage Backends and Caching

The tool supports three backend types selected via `--backend` [lib/edge/tools/shard_query/SKILL.md:24-31]():
1. **`aws`**: AWS S3 or S3-compatible stores (MinIO, RustFS, LocalStack) [lib/edge/tools/shard_query/SKILL.md:28]()
2. **`gcs`**: Google Cloud Storage [lib/edge/tools/shard_query/SKILL.md:29]()
3. **`uio-grpc`**: Qdrant peer `StorageRead` gRPC service [lib/edge/tools/shard_query/SKILL.md:30]()

Object storage access is wrapped in a `DiskCache` (`io_bridge_object_store`), ensuring remote blocks are fetched once and served from a local mirror directory [lib/edge/tools/shard_query/src/main.rs:23-25, 137-139](). Segments are discovered via the leader's segment manifest [lib/edge/tools/shard_query/src/main.rs:25-27]().

### Query Parsing Helpers

Input arguments, filters, and vectors are parsed using modules in `src/parse.rs`:
- **`read_data_arg`**: Reads raw inline data, files (`@path`), or standard input (`@-`) [lib/edge/tools/shard_query/src/parse.rs:11-26]().
- **`parse_filter_arg`**: Parses JSON filter expressions conforming to Qdrant's filter DSL [lib/edge/tools/shard_query/src/parse.rs:30-34]().
- **`parse_vector`**: Parses dense query vectors from JSON arrays or comma-separated strings [lib/edge/tools/shard_query/src/parse.rs:73-90]().
- **`parse_sparse_vector`**: Parses and validates sparse vectors (`index:value` pairs or JSON objects), automatically sorting indices and checking uniqueness [lib/edge/tools/shard_query/src/parse.rs:96-130]().

### Prepared Read Requests

Subcommands construct a `PreparedRequest` enum which executes repeatedly during live-reload iterations [lib/edge/tools/shard_query/src/request.rs:39-47](). Supported request types include:
- **`Scroll`**: Paginates over points with optional filtering, sorting (`order_by`), and payload/vector retrieval [lib/edge/tools/shard_query/src/request.rs:52-80]().
- **`Search` & `SearchSparse`**: Executes dense or sparse nearest-neighbor searches against named vectors with configurable HNSW parameters (`hnsw_ef`, `exact`) [lib/edge/tools/shard_query/src/request.rs:81-159]().
- **`Text`**: Performs BM25 scoring queries over payload text indexes [lib/edge/tools/shard_query/src/main.rs:12-13]().
- **`Count` & `Facet`**: Computes point counts or unique value aggregations [lib/edge/tools/shard_query/src/main.rs:14-15]().

### Live-Reload Mode

Using `--live-reload <SECONDS>` or `--live-reload-key`, the tool maintains execution after the initial query [lib/edge/tools/shard_query/src/main.rs:91-99](). It repeatedly triggers `ReadOnlyEdgeShard::live_reload`, re-runs the request, and computes diff outputs (`+`, `-`, `~`) against previous results to observe active writes from a leader instance [lib/edge/tools/shard_query/src/main.rs:92-96]().

```mermaid
graph TD
    subgraph "Code Entity Space: shard_query Execution Flow"
        CLIInput["Cli::parse()"] --> RemoteConfig["backend::build_*_config()"]
        RemoteConfig --> CachedFS["build_cached_fs()"]
        CachedFS --> DiskCache["DiskCache"]
        DiskCache --> ROShard["ReadOnlyEdgeShard"]
        
        PrepReq["PreparedRequest::build()"] --> ParseFilter["parse::parse_filter_arg()"]
        PrepReq --> ParseVec["parse::parse_vector()"]
        PrepReq --> ParseSparse["parse::parse_sparse_vector()"]
        
        ROShard --> Exec["Execute Request (Scroll/Search/Text)"]
        Reload["ReloadTrigger::wait()"] --> ROShard
    end

    Sources: lib/edge/tools/shard_query/src/main.rs:121-160, lib/edge/tools/shard_query/src/parse.rs:12-130, lib/edge/tools/shard_query/src/cli.rs:62-88
```

---

## Summary of CLI Commands

| Tool | Subcommand | Target Structure | Primary Function |
| :--- | :--- | :--- | :--- |
| `edge-tool` | `create` | `EdgeShard` | Initialize collection config, vector parameters, and payload indexes [lib/edge/tools/edge_tool/README.md:21-46]() |
| `edge-tool` | `upsert` | `EdgeShard` | Generate and write random points matching schema [lib/edge/tools/edge_tool/README.md:48-69]() |
| `edge-tool` | `load-beir`| `EdgeShard` | Ingest BEIR corpus jsonl files for BM25 testing [lib/edge/tools/edge_tool/README.md:70-85]() |
| `edge-tool` | `optimize` | `EdgeShard` | Execute compaction, indexing, and vacuum sweeps [lib/edge/tools/edge_tool/README.md:88-94]() |
| `edge-tool` | `upload`   | Object Store | Recursively upload segment files via multipart API [lib/edge/tools/edge_tool/README.md:96-129]() |
| `edge-shard-query` | `scroll` | `ReadOnlyEdgeShard` | Paginate and inspect point data and payloads [lib/edge/tools/shard_query/SKILL.md:74-80]() |
| `edge-shard-query` | `search` | `ReadOnlyEdgeShard` | Run dense vector nearest-neighbor queries [lib/edge/tools/shard_query/SKILL.md:81-89]() |
| `edge-shard-query` | `search-sparse` | `ReadOnlyEdgeShard` | Run sparse vector nearest-neighbor queries [lib/edge/tools/shard_query/SKILL.md:90-95]() |
| `edge-shard-query` | `text` | `ReadOnlyEdgeShard` | Execute BM25 text ranking queries [lib/edge/tools/shard_query/SKILL.md:96-100]() |

Sources: [lib/edge/tools/edge_tool/README.md:21-129](), [lib/edge/tools/shard_query/SKILL.md:74-100]()

---

# Page: Inference Service

# Inference Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/model_testing/apply/reads.rs](lib/collection/src/model_testing/apply/reads.rs)
- [lib/edge/src/bm25_embed.rs](lib/edge/src/bm25_embed.rs)
- [lib/segment/src/index/field_index/full_text_index/stop_words/mod.rs](lib/segment/src/index/field_index/full_text_index/stop_words/mod.rs)
- [lib/segment/src/index/field_index/full_text_index/tokenizers/code.rs](lib/segment/src/index/field_index/full_text_index/tokenizers/code.rs)
- [lib/segment/src/index/field_index/full_text_index/tokenizers/mod.rs](lib/segment/src/index/field_index/full_text_index/tokenizers/mod.rs)
- [lib/shard/src/query/text.rs](lib/shard/src/query/text.rs)
- [src/common/inference/bm25_inference.rs](src/common/inference/bm25_inference.rs)
- [tests/openapi/test_code_tokenizer_ranking.py](tests/openapi/test_code_tokenizer_ranking.py)

</details>



The Inference Service in Qdrant provides a server-side abstraction for generating embeddings from raw data such as text, images, and arbitrary objects. It allows Qdrant to handle the transformation from "Natural Language Space" or "Media Space" into "Vector Space" directly during the update and query pipelines. This service supports local models (e.g., BM25) and integration with external inference providers via HTTP.

Sources: [src/common/inference/service.rs:1-40]()

## Architecture and Data Flow

The `InferenceService` is managed as a global singleton stored in a `RwLock<Option<Arc<InferenceService>>>` and initialized during application startup [src/common/inference/service.rs:79-121](). It acts as a dispatcher that routes inference requests to either local model implementations or remote providers based on the model name.

### Component Interaction

The following diagram illustrates how the `InferenceService` bridges high-level API types to internal vector representations using codebase identifiers.

**Natural Language to Code Entity Space: Inference Dispatch**
```mermaid
graph TD
    subgraph api_rest_models ["api::rest Models"]
        A["Document"] -- "wrapped in" --> B["InferenceData"]
        C["Image"] -- "wrapped in" --> B
        D["InferenceObject"] -- "wrapped in" --> B
    end

    subgraph common_inference_service ["common::inference::service"]
        E["InferenceService::infer()"]
        F["local_model::infer_local()"]
        G["InferenceService::infer_remote()"]
    end

    subgraph common_inference_infer_processing ["common::inference::infer_processing"]
        H["BatchAccumInferred"]
    end

    B --> E
    E -->|"if local_model::is_local_model"| F
    E -->|"else"| G
    F --> H
    G --> H
    H --> I["VectorPersisted"]
```
Sources: [src/common/inference/service.rs:52-58](), [src/common/inference/service.rs:136-180](), [src/common/inference/infer_processing.rs:13-15]()

## Supported Input Types

The service handles three primary data variants encapsulated in the `InferenceData` enum [src/common/inference/service.rs:52-58]():

1.  **Document**: Represents text data via the `Document` struct, typically used for text-embedding models or local BM25 [src/common/inference/service.rs:54]().
2.  **Image**: Represents image data via the `Image` struct (e.g., JSON-encoded image references), used for multi-modal models like CLIP [src/common/inference/service.rs:55]().
3.  **Object**: A generic `InferenceObject` for custom JSON inference requirements [src/common/inference/service.rs:56]().

Sources: [src/common/inference/service.rs:52-58]()

## Local BM25 Model and External Inference Provider Integration

The service partitions a single batch of inputs into local and remote groups using `partition_map` [src/common/inference/service.rs:142-156]().

### Local BM25
Qdrant includes a local implementation for BM25 (Best Matching 25) which does not require an external network call. If the model name matches a local model pattern (checked via `local_model::is_local_model`), `local_model::infer_local` is invoked [src/common/inference/service.rs:151-159](). Text preprocessing for local BM25 utilizes `TokensProcessor` [src/common/inference/bm25_inference.rs:28-29]() and the tokenizer pipeline [lib/segment/src/index/field_index/full_text_index/tokenizers/mod.rs:199-202]().

### External Providers
Remote inference is performed via an asynchronous HTTP client (`reqwest::Client`) [src/common/inference/service.rs:74-77](). 
- **Configuration**: Managed via `InferenceConfig`, which defines the provider `address`, `timeout`, and optional `token` [src/common/inference/config.rs:3-8]().
- **Authentication**: Supports passing API keys through headers (e.g., `openai-api-key`) or a dedicated inference token extracted from JWT [src/common/inference/api_keys.rs:10-18](). Headers are converted using `convert_to_reqwest_headers` [src/common/inference/api_keys.rs:109-125]().
- **Request Structure**: Remote requests use the `InferenceRequest` struct, which includes the `inputs` (as `Vec<InferenceInput>`), the `InferenceType` (`Update` or `Search`), and the auth `token` [src/common/inference/service.rs:37-43]().

Sources: [src/common/inference/service.rs:142-210](), [src/common/inference/config.rs:3-8](), [src/common/inference/api_keys.rs:10-125](), [src/common/inference/bm25_inference.rs:28-29]()

## Inference in Update and Query Pipelines

The Inference Service is integrated into both the Search and Update pipelines, allowing users to send raw data instead of pre-computed vectors.

### Update Pipeline
When points are uploaded, `convert_point_struct` or `convert_batch` identify fields requiring inference [src/common/inference/update_requests.rs:17-43]().
1.  **Collection**: `BatchAccum` collects all unique `InferenceData` objects from the request to prevent redundant calls [src/common/inference/batch_processing.rs:10-32]().
2.  **Inference**: The service is called via `BatchAccumInferred::from_batch_accum`, which retrieves the global service and executes `infer` [src/common/inference/infer_processing.rs:63-70]().
3.  **Substitution**: The original raw data in the request is replaced by the generated `VectorPersisted` (Dense, Sparse, or MultiDense) [src/common/inference/update_requests.rs:62-144]().

### Query Pipeline
For search requests, the service processes vectors in `query`, `prefetch`, and `recommend` blocks for both REST and gRPC.

**Inference in Query Request Flow**
```mermaid
graph TD
    subgraph api_converters ["API Converters"]
        R1["grpc::QueryPoints"] -- "uses" --> C1["BatchAccumGrpc"]
        R2["rest::QueryRequestInternal"] -- "uses" --> C2["BatchAccum"]
    end

    subgraph inference_logic ["Inference Logic"]
        C1 --> P1["BatchAccumInferred::from_objects"]
        C2 --> P2["BatchAccumInferred::from_batch_accum"]
        P1 -- "calls" --> S2["InferenceService::infer()"]
        P2 -- "calls" --> S2
    end

    subgraph internal_collection_models ["Internal Collection Models"]
        S2 --> V1["VectorInputInternal"]
        V1 --> Q1["CollectionQueryRequest"]
    end
```
Sources: [src/common/inference/query_requests_grpc.rs:110-147](), [src/common/inference/query_requests_rest.rs:96-103](), [src/common/inference/infer_processing.rs:24-50]()

## Key Classes and Functions

| Entity | Role | Source |
| :--- | :--- | :--- |
| `InferenceService` | Core service managing HTTP clients and dispatching to local/remote logic. | [src/common/inference/service.rs:74]() |
| `BatchAccum` | Accumulator used to deduplicate and batch inference inputs from a REST request. | [src/common/inference/batch_processing.rs:10]() |
| `BatchAccumGrpc` | Accumulator used to deduplicate and batch inference inputs from a gRPC request. | [src/common/inference/batch_processing_grpc.rs:14]() |
| `BatchAccumInferred` | Holds the mapping of original `InferenceData` to the resulting `VectorPersisted`. | [src/common/inference/infer_processing.rs:13]() |
| `InferenceType` | Enum (`Update` or `Search`) allowing providers to optimize for latency or throughput. | [src/common/inference/service.rs:25]() |
| `InferenceParams` | Encapsulates per-request parameters like `InferenceApiKeys` and `timeout`. | [src/common/inference/params.rs:3-7]() |
| `convert_vector_with_inferred` | Utility to swap a raw data input with its corresponding inferred vector. | [src/common/inference/query_requests_rest.rs:152]() |

Sources: [src/common/inference/service.rs:25](), [src/common/inference/service.rs:74](), [src/common/inference/batch_processing.rs:10](), [src/common/inference/infer_processing.rs:13](), [src/common/inference/params.rs:3-7](), [src/common/inference/query_requests_rest.rs:152]()

## Usage Tracking
The service tracks model usage (e.g., token counts) via the `InferenceUsage` struct returned in the `InferenceResponse` [src/common/inference/service.rs:45-50](). This usage data is propagated back through the API responses, allowing users to monitor consumption of remote inference resources. In gRPC, this is handled by converting internal usage to `api::grpc::InferenceUsage` [src/common/inference/query_requests_grpc.rs:106]().

Sources: [src/common/inference/service.rs:45-50](), [src/common/inference/query_requests_grpc.rs:32-106](), [src/common/inference/query_requests_rest.rs:25-33]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [docs/redoc/master/openapi.json](docs/redoc/master/openapi.json)
- [lib/api/src/grpc/proto/collections.proto](lib/api/src/grpc/proto/collections.proto)
- [lib/api/src/grpc/qdrant.rs](lib/api/src/grpc/qdrant.rs)
- [lib/collection/src/collection/clean.rs](lib/collection/src/collection/clean.rs)
- [lib/collection/src/collection/shard_transfer.rs](lib/collection/src/collection/shard_transfer.rs)
- [lib/collection/src/collection/sharding_keys.rs](lib/collection/src/collection/sharding_keys.rs)
- [lib/collection/src/common/snapshots_manager.rs](lib/collection/src/common/snapshots_manager.rs)
- [lib/collection/src/operations/config_diff.rs](lib/collection/src/operations/config_diff.rs)
- [lib/collection/src/shards/replica_set/mod.rs](lib/collection/src/shards/replica_set/mod.rs)
- [lib/collection/src/shards/shard_holder/mod.rs](lib/collection/src/shards/shard_holder/mod.rs)
- [lib/collection/src/shards/shard_holder/resharding.rs](lib/collection/src/shards/shard_holder/resharding.rs)
- [lib/common/common/src/flags.rs](lib/common/common/src/flags.rs)
- [lib/segment/src/data_types/collection_defaults.rs](lib/segment/src/data_types/collection_defaults.rs)
- [lib/segment/src/index/field_index/nested_index/element_map/immutable.rs](lib/segment/src/index/field_index/nested_index/element_map/immutable.rs)
- [lib/segment/src/index/field_index/nested_index/element_map/mod.rs](lib/segment/src/index/field_index/nested_index/element_map/mod.rs)
- [lib/segment/src/index/field_index/nested_index/element_map/mutable.rs](lib/segment/src/index/field_index/nested_index/element_map/mutable.rs)
- [lib/segment/src/index/field_index/nested_index/facet.rs](lib/segment/src/index/field_index/nested_index/facet.rs)
- [lib/segment/src/index/field_index/nested_index/mod.rs](lib/segment/src/index/field_index/nested_index/mod.rs)
- [lib/segment/src/index/field_index/nested_index/numeric.rs](lib/segment/src/index/field_index/nested_index/numeric.rs)
- [lib/segment/src/index/field_index/nested_index/tests.rs](lib/segment/src/index/field_index/nested_index/tests.rs)
- [lib/segment/src/index/struct_payload_index/read_only/lifecycle.rs](lib/segment/src/index/struct_payload_index/read_only/lifecycle.rs)
- [lib/segment/src/segment/vector_name_ops.rs](lib/segment/src/segment/vector_name_ops.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs](lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/mod.rs](lib/segment/src/segment_constructor/segment_constructor_base/mod.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/paths.rs](lib/segment/src/segment_constructor/segment_constructor_base/paths.rs)
- [lib/segment/src/types.rs](lib/segment/src/types.rs)
- [lib/storage/src/content_manager/collection_meta_ops.rs](lib/storage/src/content_manager/collection_meta_ops.rs)
- [lib/storage/src/content_manager/consensus_state_machine/action.rs](lib/storage/src/content_manager/consensus_state_machine/action.rs)
- [lib/storage/src/content_manager/consensus_state_machine/mod.rs](lib/storage/src/content_manager/consensus_state_machine/mod.rs)
- [lib/storage/src/content_manager/toc/action_applier.rs](lib/storage/src/content_manager/toc/action_applier.rs)
- [lib/storage/src/content_manager/toc/collection_meta_ops.rs](lib/storage/src/content_manager/toc/collection_meta_ops.rs)
- [lib/storage/src/content_manager/toc/create_collection.rs](lib/storage/src/content_manager/toc/create_collection.rs)
- [lib/storage/src/content_manager/toc/mod.rs](lib/storage/src/content_manager/toc/mod.rs)
- [lib/storage/src/dispatcher.rs](lib/storage/src/dispatcher.rs)
- [lib/storage/tests/integration/action_applier_tests.rs](lib/storage/tests/integration/action_applier_tests.rs)
- [lib/storage/tests/integration/alias_tests.rs](lib/storage/tests/integration/alias_tests.rs)
- [tests/openapi/test_payload_indexing.py](tests/openapi/test_payload_indexing.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Qdrant repository. It is intended to help onboarding engineers navigate the architectural layers and implementation details.

## Core Entities

### Point
The fundamental unit of data in Qdrant. A point consists of a unique ID, one or more vectors (dense or sparse), and an optional JSON payload.
*   **Code Pointer:** `ExtendedPointId` in [lib/segment/src/types.rs:31-31]().
*   **Implementation:** Points are represented internally by a `PointOffsetType` (a local `u32` index within a segment) which is mapped to the user-facing `ExtendedPointId` by the `IdTracker` [lib/segment/src/index/field_index/nested_index/tests.rs:30-30]().

### Collection
A named set of points with a specific configuration (vector size, distance metric, indexing parameters).
*   **Code Pointer:** `Collection` struct in [lib/collection/src/collection/mod.rs:1-1]().
*   **Implementation:** Managed by the `TableOfContent` component which handles the lifecycle and distribution of collections across the cluster [lib/storage/src/content_manager/toc/mod.rs:1-1]().

### Shard
A horizontal partition of a collection's data. Qdrant supports different shard types depending on their role in the cluster.
*   **Local Shard:** Stores data on the local disk using a WAL and segments [lib/collection/src/shards/local_shard/mod.rs:1-1]().
*   **Remote Shard:** A proxy that forwards requests to a shard located on a different node [lib/collection/src/shards/remote_shard.rs:1-1]().
*   **Replica Set:** A group of shards (replicas) that maintain the same data for high availability [lib/collection/src/shards/replica_set/mod.rs:1-1]().

### Segment
The smallest storage unit within a local shard. Segments are independent "mini-databases" that can be searched and optimized.
*   **Code Pointer:** `Segment` struct in [lib/segment/src/segment.rs:1-1]().
*   **Implementation:** Segments transition through various states, such as appendable or indexed, managed via segment holders [lib/storage/tests/integration/action_applier_tests.rs:34-35]().

**Sources:** [lib/segment/src/types.rs](), [lib/collection/src/shards/local_shard/mod.rs](), [lib/segment/src/segment.rs]().

---

## Architectural Components

### Table of Content (ToC)
The central registry and manager for all collections on a specific node. It handles collection creation, deletion, and serves as the entry point for most API operations.
*   **Code Pointer:** `TableOfContent` struct in [lib/storage/src/content_manager/toc/mod.rs:1-1]().

### WAL (Write-Ahead Log)
A persistent log of all update operations. It ensures data durability before they are applied to the in-memory or on-disk segments.
*   **Code Pointer:** `wal` module configuration in [config/config.yaml:122-132]().

### Update Handler
A background worker responsible for pulling operations from the WAL and applying them to segments. It also triggers the optimization process.
*   **Code Pointer:** `UpdateHandler` struct in [lib/collection/src/update_handler.rs:1-1]().

### Optimizer
Background processes that merge segments, build indexes (HNSW), and reclaim space from deleted points.
*   **Code Pointer:** `OptimizersConfig` in [lib/collection/src/shards/shard_holder/mod.rs:56-56]().

**Sources:** [config/config.yaml](), [lib/collection/src/update_handler.rs](), [lib/storage/src/content_manager/toc/mod.rs]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **HNSW** | Hierarchical Navigable Small World. The primary algorithm for Approximate Nearest Neighbor (ANN) search. | [lib/api/src/grpc/proto/collections.proto:229-248]() |
| **Payload** | Arbitrary JSON metadata associated with a point, used for filtering. | [lib/segment/src/types.rs:58-59]() |
| **Quantization** | Compression techniques (Scalar, Product, Binary) to reduce vector storage size and speed up search. | [lib/api/src/grpc/proto/collections.proto:196-207]() |
| **Raft** | The consensus protocol used for cluster state management (collections, shard distribution). | [lib/storage/src/content_manager/consensus_state_machine/mod.rs:1-1]() |
| **SeqNumber** | A monotonically increasing `u64` representing the version/order of an operation. | [lib/segment/src/types.rs:61-61]() |
| **Shard Key** | A user-defined key used for custom sharding/partitioning. | [lib/segment/src/types.rs:31-31]() |

**Sources:** [lib/segment/src/types.rs](), [lib/api/src/grpc/proto/collections.proto](), [lib/storage/src/content_manager/consensus_state_machine/mod.rs]().

---

## Visualizing Entity Relationships

### Natural Language to Code Entity Space: Data Hierarchy
This diagram maps high-level user concepts to the specific Rust structs and traits that implement them.

Title: Data Hierarchy Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserCollection[""Collection""]
        UserPoint[""Point""]
        UserVector[""Vector""]
    end

    subgraph "CodeEntitySpace"
        TOC["TableOfContent"]
        CollConfig["CollectionConfigInternal"]
        SKey["ShardKey"]
        LShard["ShardReplicaSet"]
        PId["ExtendedPointId"]
        VStruct["VectorStructInternal"]
    end

    UserCollection --> TOC
    TOC --> CollConfig
    CollConfig --> SKey
    SKey --> LShard
    UserPoint --> PId
    UserVector --> VStruct
    LShard --> PId
```
**Sources:** [lib/storage/src/content_manager/toc/mod.rs:1-1](), [lib/segment/src/types.rs:31-31]().

### Natural Language to Code Entity Space: Request Flow
This diagram maps the journey of a request from the API layer down to execution.

Title: Search Request Pipeline
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        API_Req[""SearchAPI""]
        Filter_Logic[""Filtering""]
        Dist_Calc[""DistanceCalculation""]
    end

    subgraph "CodeEntitySpace"
        SearchPoint["SearchPoints"]
        FilterStruct["Filter"]
        MetricTrait["Metric"]
        DistEnum["Distance"]
    end

    API_Req --> SearchPoint
    SearchPoint --> FilterStruct
    Filter_Logic --> FilterStruct
    Dist_Calc --> DistEnum
    DistEnum --> MetricTrait
```
**Sources:** [lib/api/src/grpc/qdrant.rs:128-145](), [lib/api/src/grpc/qdrant.rs:164-170]().

---

## Domain Concepts

### Collection Status
The health state of a collection, visible via the API.
*   **Green:** All segments are ready.
*   **Yellow:** Optimization in process.
*   **Red:** Something went wrong.
*   **Grey:** Optimization is pending.
*   **Code Pointer:** `CollectionStatus` enum in [lib/api/src/grpc/proto/collections.proto:172-182]().

### Distance Metrics
Mathematical functions used to calculate similarity between vectors. Supported metrics include:
*   **Cosine:** Cosine similarity.
*   **Euclid:** Euclidean distance ($L_2$).
*   **Dot:** Dot product.
*   **Manhattan:** Manhattan distance ($L_1$).
*   **Code Pointer:** `Distance` enum in [lib/api/src/grpc/proto/collections.proto:164-170]().

### Memory Placement
Controls how data is held in RAM versus disk.
*   **Cold:** Data is not pre-loaded from disk to RAM; cached with usage.
*   **Cached:** Data is pre-loaded into disk-cache RAM on start, but may be evicted under memory pressure.
*   **Pinned:** Data is loaded in RAM and never evicted.
*   **Code Pointer:** `Memory` enum in [lib/api/src/grpc/proto/collections.proto:23-31]().

**Sources:** [lib/api/src/grpc/proto/collections.proto]().