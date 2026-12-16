<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · page 7 Distributed System Features · fetched 2026-11-19 -->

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

