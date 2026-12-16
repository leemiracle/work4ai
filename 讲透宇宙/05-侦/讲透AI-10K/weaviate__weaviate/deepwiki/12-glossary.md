<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adapters/handlers/rest/clusterapi/grpc/generated/protocol/file_replication_grpc.pb.go](adapters/handlers/rest/clusterapi/grpc/generated/protocol/file_replication_grpc.pb.go)
- [adapters/handlers/rest/configure_api.go](adapters/handlers/rest/configure_api.go)
- [adapters/handlers/rest/doc.go](adapters/handlers/rest/doc.go)
- [adapters/handlers/rest/embedded_spec.go](adapters/handlers/rest/embedded_spec.go)
- [adapters/handlers/rest/operations/schema/schema_objects_indexes_get.go](adapters/handlers/rest/operations/schema/schema_objects_indexes_get.go)
- [adapters/handlers/rest/operations/weaviate_api.go](adapters/handlers/rest/operations/weaviate_api.go)
- [adapters/repos/db/delete_index_unloaded_test.go](adapters/repos/db/delete_index_unloaded_test.go)
- [adapters/repos/db/index.go](adapters/repos/db/index.go)
- [adapters/repos/db/init.go](adapters/repos/db/init.go)
- [adapters/repos/db/lsmkv/bucket.go](adapters/repos/db/lsmkv/bucket.go)
- [adapters/repos/db/lsmkv/bucket_options.go](adapters/repos/db/lsmkv/bucket_options.go)
- [adapters/repos/db/lsmkv/cursor_segment_collection.go](adapters/repos/db/lsmkv/cursor_segment_collection.go)
- [adapters/repos/db/lsmkv/cursor_segment_collection_reusable.go](adapters/repos/db/lsmkv/cursor_segment_collection_reusable.go)
- [adapters/repos/db/lsmkv/cursor_segment_inverted_reusable.go](adapters/repos/db/lsmkv/cursor_segment_inverted_reusable.go)
- [adapters/repos/db/lsmkv/cursor_segment_map.go](adapters/repos/db/lsmkv/cursor_segment_map.go)
- [adapters/repos/db/lsmkv/cursor_segment_replace.go](adapters/repos/db/lsmkv/cursor_segment_replace.go)
- [adapters/repos/db/lsmkv/lazy_segment.go](adapters/repos/db/lsmkv/lazy_segment.go)
- [adapters/repos/db/lsmkv/segment.go](adapters/repos/db/lsmkv/segment.go)
- [adapters/repos/db/lsmkv/segment_collection_strategy.go](adapters/repos/db/lsmkv/segment_collection_strategy.go)
- [adapters/repos/db/lsmkv/segment_fakes_test.go](adapters/repos/db/lsmkv/segment_fakes_test.go)
- [adapters/repos/db/lsmkv/segment_group.go](adapters/repos/db/lsmkv/segment_group.go)
- [adapters/repos/db/lsmkv/segment_group_cleanup.go](adapters/repos/db/lsmkv/segment_group_cleanup.go)
- [adapters/repos/db/lsmkv/segment_group_compaction.go](adapters/repos/db/lsmkv/segment_group_compaction.go)
- [adapters/repos/db/lsmkv/segment_replace_strategy.go](adapters/repos/db/lsmkv/segment_replace_strategy.go)
- [adapters/repos/db/lsmkv/segment_roaring_set_strategy.go](adapters/repos/db/lsmkv/segment_roaring_set_strategy.go)
- [adapters/repos/db/lsmkv/segment_serialization.go](adapters/repos/db/lsmkv/segment_serialization.go)
- [adapters/repos/db/migrator.go](adapters/repos/db/migrator.go)
- [adapters/repos/db/mock_shard_like.go](adapters/repos/db/mock_shard_like.go)
- [adapters/repos/db/replication.go](adapters/repos/db/replication.go)
- [adapters/repos/db/repo.go](adapters/repos/db/repo.go)
- [adapters/repos/db/shard.go](adapters/repos/db/shard.go)
- [adapters/repos/db/shard_accessors.go](adapters/repos/db/shard_accessors.go)
- [adapters/repos/db/shard_accessors_test.go](adapters/repos/db/shard_accessors_test.go)
- [adapters/repos/db/shard_lazyloader.go](adapters/repos/db/shard_lazyloader.go)
- [client/authz/authz_client.go](client/authz/authz_client.go)
- [client/operations/operations_client.go](client/operations/operations_client.go)
- [client/schema/schema_client.go](client/schema/schema_client.go)
- [client/weaviate_client.go](client/weaviate_client.go)
- [cluster/fsm/snapshot.go](cluster/fsm/snapshot.go)
- [cluster/proto/api/message.pb.go](cluster/proto/api/message.pb.go)
- [cluster/proto/api/message.proto](cluster/proto/api/message.proto)
- [cluster/proto/api/message_grpc.pb.go](cluster/proto/api/message_grpc.pb.go)
- [cluster/raft_apply_endpoints.go](cluster/raft_apply_endpoints.go)
- [cluster/raft_query_endpoints.go](cluster/raft_query_endpoints.go)
- [cluster/raft_snapshot_test.go](cluster/raft_snapshot_test.go)
- [cluster/raft_test.go](cluster/raft_test.go)
- [cluster/schema/manager.go](cluster/schema/manager.go)
- [cluster/schema/manager_query.go](cluster/schema/manager_query.go)
- [cluster/schema/manager_query_test.go](cluster/schema/manager_query_test.go)
- [cluster/schema/manager_test.go](cluster/schema/manager_test.go)
- [cluster/schema/meta_class.go](cluster/schema/meta_class.go)
- [cluster/schema/orphan_class_drop_test.go](cluster/schema/orphan_class_drop_test.go)
- [cluster/schema/reader.go](cluster/schema/reader.go)
- [cluster/schema/reader_test.go](cluster/schema/reader_test.go)
- [cluster/schema/reader_with_version.go](cluster/schema/reader_with_version.go)
- [cluster/schema/reload_test.go](cluster/schema/reload_test.go)
- [cluster/schema/schema.go](cluster/schema/schema.go)
- [cluster/schema/schema_test.go](cluster/schema/schema_test.go)
- [cluster/schema/schema_thread_safety_test.go](cluster/schema/schema_thread_safety_test.go)
- [cluster/schema/snapshot.go](cluster/schema/snapshot.go)
- [cluster/schema/versioned_reader.go](cluster/schema/versioned_reader.go)
- [cluster/store.go](cluster/store.go)
- [cluster/store_apply.go](cluster/store_apply.go)
- [cluster/store_query.go](cluster/store_query.go)
- [cluster/store_snapshot.go](cluster/store_snapshot.go)
- [cluster/store_snapshot_test.go](cluster/store_snapshot_test.go)
- [cluster/store_test.go](cluster/store_test.go)
- [entities/models/d_b_user_info.go](entities/models/d_b_user_info.go)
- [entities/models/permission.go](entities/models/permission.go)
- [openapi-specs/schema.json](openapi-specs/schema.json)
- [test/acceptance/authz/roles_test.go](test/acceptance/authz/roles_test.go)
- [test/acceptance/authz/users_test.go](test/acceptance/authz/users_test.go)
- [test/acceptance/schema/namespace_collection_limit_test.go](test/acceptance/schema/namespace_collection_limit_test.go)
- [test/helper/rbac.go](test/helper/rbac.go)
- [tools/dev/config.runtime-overrides.yaml](tools/dev/config.runtime-overrides.yaml)
- [usecases/auth/authorization/authorizer.go](usecases/auth/authorization/authorizer.go)
- [usecases/auth/authorization/conv/casbin_converter.go](usecases/auth/authorization/conv/casbin_converter.go)
- [usecases/auth/authorization/conv/casbin_types.go](usecases/auth/authorization/conv/casbin_types.go)
- [usecases/auth/authorization/conv/casbin_types_test.go](usecases/auth/authorization/conv/casbin_types_test.go)
- [usecases/auth/authorization/rbac/authorizer.go](usecases/auth/authorization/rbac/authorizer.go)
- [usecases/auth/authorization/rbac/authorizer_test.go](usecases/auth/authorization/rbac/authorizer_test.go)
- [usecases/auth/authorization/rbac/enforcer_bench_test.go](usecases/auth/authorization/rbac/enforcer_bench_test.go)
- [usecases/auth/authorization/rbac/manager.go](usecases/auth/authorization/rbac/manager.go)
- [usecases/auth/authorization/rbac/manager_test.go](usecases/auth/authorization/rbac/manager_test.go)
- [usecases/auth/authorization/rbac/model.go](usecases/auth/authorization/rbac/model.go)
- [usecases/auth/authorization/rbac/model_test.go](usecases/auth/authorization/rbac/model_test.go)
- [usecases/auth/authorization/types.go](usecases/auth/authorization/types.go)
- [usecases/auth/authorization/types_test.go](usecases/auth/authorization/types_test.go)
- [usecases/config/config_handler.go](usecases/config/config_handler.go)
- [usecases/config/environment.go](usecases/config/environment.go)
- [usecases/config/environment_test.go](usecases/config/environment_test.go)
- [usecases/config/runtime/manager.go](usecases/config/runtime/manager.go)
- [usecases/config/runtime/manager_test.go](usecases/config/runtime/manager_test.go)
- [usecases/config/runtime/values.go](usecases/config/runtime/values.go)
- [usecases/config/runtime/values_test.go](usecases/config/runtime/values_test.go)
- [usecases/config/runtimeconfig.go](usecases/config/runtimeconfig.go)
- [usecases/config/runtimeconfig_test.go](usecases/config/runtimeconfig_test.go)
- [usecases/config/usage_limits_test.go](usecases/config/usage_limits_test.go)
- [usecases/schema/namespace_create_test.go](usecases/schema/namespace_create_test.go)

</details>



This glossary defines important codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Weaviate repository. It is intended as a technical reference for onboarding engineers, providing detailed mappings from high-level domain ideas to specific code artifacts, data flow explanations, and implementation details.

---

## Core Domain Concepts

### Collection (Class)
The top-level data container in Weaviate, analogous to a relational database table. It defines the schema for its objects, including properties, vectorizer configuration, and indexing strategies.

- **Implementation:** Represented by the Go struct `models.Class` which holds class name, description, properties, vectorizer settings, multi-tenancy config, and replication config.
- **Schema Lifecycle:** Managed by the `schema.Handler` module, which validates class definitions and coordinates schema changes cluster-wide using Raft consensus.
- **Code Pointers:**
  - `models.Class` struct and fields: [openapi-specs/schema.json:390-400]()
  - Schema validation and management: [usecases/schema/class.go:115-120]()

### Property
A specific field defined within a Collection. Properties can be primitive types (string, int, boolean, date, etc.) or can be references to other collections, enabling graph-like links between objects.

- **Implementation:** Represented by `models.Property` struct, describing data type, tokenization, indexing, nested properties, and data validation rules.
- **Rules & Validation:** Enforced during class creation and updates, including checking for reserved suffixes or disallowed configurations.
- **Code Pointers:**
  - `models.Property` struct: [openapi-specs/schema.json:401-411]()
  - Validation during class addition: [usecases/schema/class.go:151-155]()

### Shard
A horizontal partition of a Collection's data that encapsulates its own set of indexes. Weaviate distributes data and load by sharding classes into multiple shards.

- **Responsibilities:** Maintains local indexes (vector, inverted, LSM-KV) for objects in its partition. Manages lifecycle states including initialization, lazy loading, read-only mode, and shutdown.
- **Shard Interface:** Represented by interface `ShardLike` describing APIs for object operations, status management, and indexing.
- **State Transitions:** Can be put into read-only mode which also suspends background operations like LSM log compaction.
- **Code Pointers:**
  - `ShardLike` interface and lifecycle: [adapters/repos/db/shard.go:63-124]()
  - Read-only status logic: [adapters/repos/db/lsmkv/segment_group_compaction.go:79-84]()

---

## Storage & Indexing Terms

### LSM-KV (Log-Structured Merge-Tree Key-Value) Storage Engine
The core storage engine used for storing object metadata, property values, inverted indexes, and other document data structures.

- **Structure:**
  - **Bucket:** Logical separation inside the LSM for different data types such as objects, inverted indexes, or shards.
  - **Memtable:** The in-memory write buffer for the LSM-KV; holds "active" and "flushing" memtables.
  - **Segment:** Immutable on-disk files holding persisted data after memtable flush.
- **Features:** Supports flushing, compaction, read locking, and snapshotting. Uses sync primitives to coordinate concurrent access and lifecycle.
- **Code Pointers:**
  - Bucket key class: [adapters/repos/db/lsmkv/bucket.go:85-184]()
  - Segment Group managing multiple segments: [adapters/repos/db/lsmkv/segment_group.go:50-129]()
  - Memtable instances inside Bucket: [adapters/repos/db/lsmkv/bucket.go:89-90]()

### HNSW (Hierarchical Navigable Small World)
The default vector index implementation used for approximate nearest neighbor (ANN) search.

- **Algorithm:** Builds a multi-layer proximity graph where nodes represent vectors, enabling efficient search with logarithmic complexity.
- **Deletion Model:** Uses *tombstones* to logically mark nodes as deleted without immediately restructuring the graph, avoiding expensive relink operations.
- **Entrypoint:** The node in the graph considered the starting point for search. Updated on insertions and deletions to always point to a valid active node.
- **Code Pointers:**
  - HNSW main struct and methods: [adapters/repos/db/vector/hnsw/index.go:45-118]()
  - Tombstones usage: [adapters/repos/db/vector/hnsw/index.go:134]()
  - Entrypoint update logic on deletions: [adapters/repos/db/vector/hnsw/delete.go:87-99]()

### BM25 (Best Matching 25)
A classical ranking function used for keyword-based search within inverted indexes.

- **Implementation Detail:** To optimize scoring, Weaviate caches *average property length* statistics at segment level to avoid recalculation during queries.
- **Code Pointers:**
  - Average property length caching (`avgPropLengthStats`) and update: [adapters/repos/db/lsmkv/segment_group.go:127-135]()

### Vector Quantization & Compression
Techniques applied to reduce the memory footprint of vectors while retaining approximate accuracy for ANN search.

- **Types Supported:**
  - PQ: Product Quantization
  - BQ: Binary Quantization
  - SQ: Scalar Quantization
  - RQ: Residual Quantization
- **Usage:** Configurable in HNSW indexing to compress vectors on write and decompress on read.
- **Code Pointers:**
  - Quantization configs and compression calls: [adapters/repos/db/vector/hnsw/index.go:185-189]()
  - RQ compressor used on inserts: [adapters/repos/db/vector/hnsw/insert.go:121-128]()

---

## Architecture & Coordination

### Raft Consensus
Used as the distributed consensus protocol for schema management and cluster-wide configuration consistency.

- **Role:** Coordinates controlled schema updates, membership, and leader election. Ensures all nodes share the same view of the schema.
- **Code Pointers:**
  - Manager coordinating Raft state: [cluster/schema/manager.go:24-30]()

---

## Security & Authorization

### RBAC (Role-Based Access Control)
A security model defining permissions attached to roles, which are assigned to users and groups.

- **Permissions:** Define authorized actions on resources such as `backups`, `data`, `nodes`, and `users`.
- **Roles:** Bundles of permissions which simplify user management.
- **Code Pointers:**
  - Permissions and roles defined in OpenAPI spec: [openapi-specs/schema.json:154-215]()

---

## Data Flow: Object Write Path

The following diagram maps the flow of a write operation (e.g. object creation) going from API layer down to physical storage.

### Diagram: Object Ingestion Flow Through Modules and Storage Components
```mermaid
sequenceDiagram
    participant API as "rest.Handlers"
    participant SCH as "schema.Handler"
    participant AUTH as "AuthZ Authorizer"
    participant VEC as "Vectorizer Module"
    participant HNSW as "hnsw.hnsw Vector Index"
    participant LSM as "lsmkv.Bucket (LSM-KV Storage)"

    API->>AUTH: Authorize write request
    API->>SCH: Validate schema / class
    SCH->>VEC: Vectorize object property data
    VEC->>HNSW: Add vector data via AddBatch
    HNSW->>HNSW: growIndexToAccomodateNode + compress vectors
    API->>LSM: Put object metadata and inverted index data
    LSM->>LSM: Write to active memtable buffer
    LSM->>Disk: Flush memtable to segment asynchronously
```
**Sources:** [usecases/schema/class.go:115-143](), [adapters/repos/db/vector/hnsw/insert.go:188-240](), [adapters/repos/db/lsmkv/bucket.go:85-115]()

---

## Natural Language to Code Entity Mapping Diagrams

To assist understanding how natural language concepts correlate to system components and code entities, the following diagrams map namespaces, modules, handlers, and storage layers.

### Diagram 1: API Layer to Internal Logic and Storage Code Entities
```mermaid
graph TD
    subgraph "API Layer"
        REST["REST API Handlers"]
        OPENAPI["OpenAPI Spec"]
    end
    subgraph "Logic Layer"
        SCHEMA["Schema Handler"]
        AUTHZ["RBAC Authorization System"]
    end
    subgraph "Storage Layer"
        HNSW["HNSW Vector Index"]
        LSM["LSM-KV Bucket"]
        SEGMENT["Segment Group"]
    end

    REST --> SCHEMA
    REST --> AUTHZ
    SCHEMA --> SEGMENT
    HNSW --> LSM
    SEGMENT --> LSM
    OPENAPI --> REST
```
- REST API handlers govern external client requests and route them into schema and authorization logic.
- Schema handler manipulates underlying shard segments and LSM storage.
- HNSW vector index depends on LSM-KV storage as backing persistence.

**Sources:** [adapters/handlers/rest/operations/weaviate_api.go](), [usecases/schema/handler.go](), [adapters/repos/db/vector/hnsw/index.go](), [adapters/repos/db/lsmkv/bucket.go](), [adapters/repos/db/lsmkv/segment_group.go]()

---

### Diagram 2: Vector Search Path - From Query to Storage Index
```mermaid
graph TD
    subgraph "Query API"
        GRPC["gRPC API Layer"]
        REST["REST / GraphQL Handlers"]
    end

    subgraph "Search Logic"
        TRAVERSER["Traverser/Explorer"]
        MODULES["Module Vectorizers"]
    end

    subgraph "Vector Index"
        HNSW["hnsw.hnsw Index"]
        FLAT["flat.Flat Index"]
        DYNAMIC["dynamic.Dynamic Index"]
    end

    subgraph "Storage Backend"
        LSM["LSM-KV Bucket"]
    end

    GRPC --> TRAVERSER
    REST --> TRAVERSER
    TRAVERSER --> MODULES
    MODULES --> HNSW
    TRAVERSER --> FLAT
    TRAVERSER --> DYNAMIC
    HNSW --> LSM
    FLAT --> LSM
    DYNAMIC --> LSM
```
- REST and gRPC layers forward vector search queries to the Traverser.
- Traverser invokes module vectorizers and dispatches searches to vector index implementations (HNSW, Flat, Dynamic).
- Vector indexes interact with LSM-KV buckets for storage.

**Sources:** [adapters/repos/db/vector/hnsw/index.go](), [usecases/schema/class.go](), [adapters/repos/db/lsmkv/bucket.go]()

---

## Terminology & Definitions Table

| Term                         | Definition                                                                                       | Code Pointer                                                         |
|------------------------------|-------------------------------------------------------------------------------------------------|----------------------------------------------------------------------|
| **AllowList**                | A bitset-based list used to filter candidate nodes during HNSW search.                          | `helpers.AllowList` [adapters/repos/db/vector/hnsw/search.go:81]()   |
| **Tombstone**                | Logical deletion marker in HNSW graphs to avoid immediate physical node removal.                | `h.tombstones` [adapters/repos/db/vector/hnsw/index.go:134]()       |
| **Memtable**                 | The in-memory store for LSM-KV writes before flushing to disk segments.                         | `Bucket.active` [adapters/repos/db/lsmkv/bucket.go:89-90]()         |
| **Segment**                  | Immutable on-disk files forming persistent storage in LSM-KV.                                  | `SegmentGroup.segments` [adapters/repos/db/lsmkv/segment_group.go:50]() |
| **Quantization**             | Vector compression techniques (PQ, BQ, SQ, RQ) to reduce RAM usage.                             | `h.pqConfig` [adapters/repos/db/vector/hnsw/index.go:185-189]()     |
| **UserTypeInput**            | Defines user origin type: `db` = Weaviate internal user, `oidc` = external OIDC user.           | `UserTypeInput` [openapi-specs/schema.json:8-15]()                   |
| **DBUserInfo**               | Metadata and status about database-managed users, roles, active state, and API key info.       | `DBUserInfo` [openapi-specs/schema.json:59-120]()                    |
| **FilterStrategy**           | Algorithms for filtered HNSW search: `SWEEPING`, `ACORN`, `RRE` strategies.                    | `FilterStrategy` [adapters/repos/db/vector/hnsw/search.go:38-44]()  |
| **Flat Search**              | Brute-force vector search fallback when filtering is restrictive or small vectors set.         | `h.flatSearch` [adapters/repos/db/vector/hnsw/search.go:90]()       |
| **Replication Config**       | Configuration controlling synchronous/asynchronous replication per class and cluster node.     | `models.Class.ReplicationConfig` [openapi-specs/schema.json:400]()   |
| **ShardLike**                | Interface defining the shard operations, including object CRUD, status, indexing, and lifecycle| [adapters/repos/db/shard.go:87-124]()                               |

---

## Summary

This glossary combines definitions of core domain concepts, architecture components, storage interfaces, vector index algorithms, and security models. It provides precise references to implementation artifacts and code locations, enabling engineers to map natural language domain concepts to actual code. The included sequence and component diagrams visually bridge the natural language and code entity spaces for key workflows such as object ingestion and vector search.

---

**Sources:**  
[openapi-specs/schema.json](), [usecases/schema/class.go](), [adapters/repos/db/shard.go](), [adapters/repos/db/lsmkv/bucket.go](), [adapters/repos/db/lsmkv/segment_group.go](), [adapters/repos/db/vector/hnsw/index.go](), [adapters/repos/db/vector/hnsw/delete.go](), [adapters/repos/db/vector/hnsw/search.go](), [usecases/schema/handler.go](), [cluster/schema/manager.go](), [adapters/handlers/rest/operations/weaviate_api.go](), [adapters/repos/db/lsmkv/segment_group_compaction.go]()