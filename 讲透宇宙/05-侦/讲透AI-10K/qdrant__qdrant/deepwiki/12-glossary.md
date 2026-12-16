<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · page 12 Glossary · fetched 2026-11-19 -->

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