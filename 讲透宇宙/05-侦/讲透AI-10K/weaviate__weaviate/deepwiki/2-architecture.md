<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adapters/handlers/graphql/local/get/get.go](adapters/handlers/graphql/local/get/get.go)
- [adapters/handlers/graphql/local/local.go](adapters/handlers/graphql/local/local.go)
- [adapters/handlers/graphql/local/local_component_test.go](adapters/handlers/graphql/local/local_component_test.go)
- [adapters/handlers/graphql/schema.go](adapters/handlers/graphql/schema.go)
- [adapters/handlers/rest/clusterapi/serve.go](adapters/handlers/rest/clusterapi/serve.go)
- [adapters/handlers/rest/configure_api.go](adapters/handlers/rest/configure_api.go)
- [adapters/handlers/rest/configure_server.go](adapters/handlers/rest/configure_server.go)
- [adapters/handlers/rest/state/state.go](adapters/handlers/rest/state/state.go)
- [adapters/repos/db/index.go](adapters/repos/db/index.go)
- [adapters/repos/db/init.go](adapters/repos/db/init.go)
- [adapters/repos/db/migrator.go](adapters/repos/db/migrator.go)
- [adapters/repos/db/mock_shard_like.go](adapters/repos/db/mock_shard_like.go)
- [adapters/repos/db/replication.go](adapters/repos/db/replication.go)
- [adapters/repos/db/repo.go](adapters/repos/db/repo.go)
- [adapters/repos/db/shard.go](adapters/repos/db/shard.go)
- [adapters/repos/db/shard_accessors.go](adapters/repos/db/shard_accessors.go)
- [adapters/repos/db/shard_accessors_test.go](adapters/repos/db/shard_accessors_test.go)
- [adapters/repos/db/shard_lazyloader.go](adapters/repos/db/shard_lazyloader.go)
- [entities/modulecapabilities/module.go](entities/modulecapabilities/module.go)
- [entities/modulecapabilities/searcher.go](entities/modulecapabilities/searcher.go)
- [modules/qna-transformers/ask.go](modules/qna-transformers/ask.go)
- [modules/qna-transformers/ask/searcher.go](modules/qna-transformers/ask/searcher.go)
- [modules/qna-transformers/dependency/dependency.go](modules/qna-transformers/dependency/dependency.go)
- [modules/qna-transformers/module.go](modules/qna-transformers/module.go)
- [tools/dev/config.runtime-overrides.yaml](tools/dev/config.runtime-overrides.yaml)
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

</details>



This parent page explains the high-level architecture of Weaviate, focusing on its main layered subsystems, database repository hierarchy, storage overview, and component interactions. It establishes a technical mapping between conceptual system components and their code representations.

For deep technical details, refer to the following child pages:
- **Application Initialization and Startup**: See [Application Initialization and Startup](#2.1)
- **Data Organization (Classes, Indexes, and Shards)**: See [Data Organization: Classes, Indexes, and Shards](#2.2)
- **Storage Architecture Overview**: See [Storage Architecture Overview](#2.3)

---

## System Overview

Weaviate is a cloud-native, distributed vector database implemented in Go. The system follows a layered architecture with a clear separation of concerns between API handling, business logic, data access, and storage.

**Key Architectural Layers:**

| Layer | Components | Purpose |
|-------|------------|---------|
| **Client Layer** | Python, JavaScript, Go, Java clients | Client libraries and HTTP/gRPC access |
| **API Gateway** | REST handlers, GraphQL API, gRPC API | Protocol-specific request handling |
| **Business Logic** | Schema Manager, Traverser, Batch Manager, Backup Manager | Core domain logic and orchestration |
| **Data Access** | DB Repository, Migrator, Cluster Service | Abstraction over storage and distribution |
| **Storage** | Shard Manager, Vector Indexes, LSM-KV Store, Inverted Index | Physical data persistence |

### Diagram: Layered System Architecture

```mermaid
graph TB
    subgraph "ClientLayer"
        PY["Python Client"] --> REST["REST API"]
        JS["JS Client"] --> REST
        GO["Go Client"] --> REST
    end

    subgraph "APIGatewayLayer"
        REST_HANDLER["adapters/handlers/rest<br/>REST API"]
        GRPC_HANDLER["gRPC API"]
        GQL_HANDLER["adapters/handlers/graphql<br/>GraphQL API"]
    end

    subgraph "BusinessLogicLayer"
        AUTHZ["auth/authorization/rbac<br/>RBAC Authorization"]
        SCHEMA["usecases/schema<br/>Schema Manager"]
        TRAVERSER["usecases/traverser<br/>Query Traverser"]
        BATCH["usecases/objects<br/>Batch Manager"]
    end

    subgraph "DataAccessLayer"
        DB_REPO["adapters/repos/db<br/>DB Repository"]
        MIGRATOR["adapters/repos/db/migrator<br/>Migrator"]
    end

    subgraph "StorageLayer"
        INDEX["adapters/repos/db/index<br/>Index"]
        SHARD["adapters/repos/db/shard<br/>Shard"]
        VECTOR["Vector Indexes<br/>HNSW/Flat/Dynamic/HFresh"]
        LSM["adapters/repos/db/lsmkv<br/>LSM-KV Store"]
        INV["adapters/repos/db/inverted<br/>Inverted Index"]
    end

    PY --> REST_HANDLER
    REST_HANDLER --> AUTHZ
    GRPC_HANDLER --> AUTHZ
    GQL_HANDLER --> TRAVERSER

    AUTHZ --> SCHEMA
    AUTHZ --> BATCH
    TRAVERSER --> DB_REPO
    SCHEMA --> MIGRATOR
    BATCH --> DB_REPO

    MIGRATOR --> INDEX
    DB_REPO --> INDEX
    INDEX --> SHARD
    SHARD --> VECTOR
    SHARD --> LSM
    SHARD --> INV
```

Sources:
- [adapters/handlers/rest/configure_api.go:56-88]()
- [adapters/repos/db/index.go:34-93]()

---

## Data Organization: DB → Index → Shard Hierarchy

Weaviate organizes persistent data in a hierarchical multi-tenant data structure mapping from database repository (`DB`) down to class `Index` and individual `Shard` units. 

For comprehensive details on class schemas, property validation, index routing, and shard relationships, see [Data Organization: Classes, Indexes, and Shards](#2.2).

### Diagram: Storage Hierarchy and Code Entities

```mermaid
graph TB
    subgraph "CodeEntities"
        DBStruct["DB struct<br/>adapters/repos/db/repo.go"]
        IndexStruct["Index struct<br/>adapters/repos/db/index.go"]
        ShardStruct["Shard struct<br/>adapters/repos/db/shard.go"]
        LazyShard["LazyLoadShard struct<br/>adapters/repos/db/shard_lazyloader.go"]
    end

    DBStruct -->|"indices map[string]*Index"| IndexStruct
    IndexStruct -->|"shards shardMap"| ShardStruct
    IndexStruct -->|"shards shardMap"| LazyShard
    LazyShard -.->|"loads on demand"| ShardStruct
```

Sources:
- [adapters/repos/db/repo.go:60-169]()
- [adapters/repos/db/index.go:154-206]()
- [adapters/repos/db/shard.go:87-124]()
- [adapters/repos/db/shard_lazyloader.go:58-72]()

---

## Storage Architecture Overview

Weaviate combines a pluggable vector index engine, a Log-Structured Merge-tree key-value store (`lsmkv`), and property inverted indexes for high-throughput reads and writes.

For details on the multi-index storage architecture, flushing strategies, memtables, and compaction, see [Storage Architecture Overview](#2.3).

Sources:
- [adapters/repos/db/index.go:34-48]()
- [adapters/repos/db/shard.go:28-41]()

---

## Application Initialization and Startup

Server bootup is orchestrated via configuration parsing from environment variables (`FromEnv`), dependency injection, and state assembly (`MakeAppState`).

For details on the server startup sequence, component initialization order, and service registration, see [Application Initialization and Startup](#2.1).

Sources:
- [adapters/handlers/rest/configure_api.go:14-80]()
- [usecases/config/environment.go:94-121]()

---

## Cluster and Replication

Weaviate relies on **Raft consensus** for cluster state management, schema synchronization, and leader election across distributed nodes. Synchronous and asynchronous replication routines ensure high availability and data durability across replicas.

Sources:
- [usecases/config/environment.go:37-46]()
- [adapters/repos/db/replication.go:83-112]()

---

## Module System

The modular plugin system extends Weaviate's core indexing and query capabilities with vectorizer families (e.g., `text2vec`, `multi2vec`), generative AI integrations, rerankers, and backup object-storage backends (S3, GCS, Azure).

Sources:
- [adapters/handlers/rest/configure_api.go:89-135]()
- [adapters/repos/db/migrator.go:49-55]()

---

