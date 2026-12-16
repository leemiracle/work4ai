<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · page 1 Introduction to Qdrant · fetched 2026-11-19 -->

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

