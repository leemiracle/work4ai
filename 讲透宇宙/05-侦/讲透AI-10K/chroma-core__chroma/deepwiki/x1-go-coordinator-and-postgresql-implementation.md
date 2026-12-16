<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · extra page Go Coordinator and PostgreSQL Implementation · fetched 2026-11-19 -->

# Go Coordinator and PostgreSQL Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/telemetry/opentelemetry/grpc.py](chromadb/telemetry/opentelemetry/grpc.py)
- [go/Makefile](go/Makefile)
- [go/README.md](go/README.md)
- [go/cmd/coordinator/cmd.go](go/cmd/coordinator/cmd.go)
- [go/go.mod](go/go.mod)
- [go/go.sum](go/go.sum)
- [go/pkg/grpcutils/config.go](go/pkg/grpcutils/config.go)
- [go/pkg/grpcutils/service.go](go/pkg/grpcutils/service.go)
- [go/pkg/sysdb/coordinator/coordinator.go](go/pkg/sysdb/coordinator/coordinator.go)
- [go/pkg/sysdb/coordinator/coordinator_test.go](go/pkg/sysdb/coordinator/coordinator_test.go)
- [go/pkg/sysdb/coordinator/model/collection.go](go/pkg/sysdb/coordinator/model/collection.go)
- [go/pkg/sysdb/coordinator/model/segment.go](go/pkg/sysdb/coordinator/model/segment.go)
- [go/pkg/sysdb/coordinator/model_db_convert.go](go/pkg/sysdb/coordinator/model_db_convert.go)
- [go/pkg/sysdb/coordinator/table_catalog.go](go/pkg/sysdb/coordinator/table_catalog.go)
- [go/pkg/sysdb/coordinator/table_catalog_test.go](go/pkg/sysdb/coordinator/table_catalog_test.go)
- [go/pkg/sysdb/grpc/collection_service.go](go/pkg/sysdb/grpc/collection_service.go)
- [go/pkg/sysdb/grpc/collection_service_test.go](go/pkg/sysdb/grpc/collection_service_test.go)
- [go/pkg/sysdb/grpc/segment_service.go](go/pkg/sysdb/grpc/segment_service.go)
- [go/pkg/sysdb/grpc/server.go](go/pkg/sysdb/grpc/server.go)
- [go/pkg/sysdb/metastore/db/dao/collection.go](go/pkg/sysdb/metastore/db/dao/collection.go)
- [go/pkg/sysdb/metastore/db/dao/collection_test.go](go/pkg/sysdb/metastore/db/dao/collection_test.go)
- [go/pkg/sysdb/metastore/db/dao/common.go](go/pkg/sysdb/metastore/db/dao/common.go)
- [go/pkg/sysdb/metastore/db/dao/segment_test.go](go/pkg/sysdb/metastore/db/dao/segment_test.go)
- [go/pkg/sysdb/metastore/db/dao/test_utils.go](go/pkg/sysdb/metastore/db/dao/test_utils.go)
- [go/pkg/sysdb/metastore/db/dbcore/core.go](go/pkg/sysdb/metastore/db/dbcore/core.go)
- [go/pkg/sysdb/metastore/db/dbmodel/collection.go](go/pkg/sysdb/metastore/db/dbmodel/collection.go)
- [go/pkg/sysdb/metastore/db/dbmodel/mocks/ICollectionDb.go](go/pkg/sysdb/metastore/db/dbmodel/mocks/ICollectionDb.go)
- [go/pkg/sysdb/metastore/s3/impl.go](go/pkg/sysdb/metastore/s3/impl.go)
- [go/shared/otel/main.go](go/shared/otel/main.go)
- [idl/chromadb/proto/garbage_collector.proto](idl/chromadb/proto/garbage_collector.proto)

</details>



This document describes the Go-based coordinator implementation of ChromaDB's System Database (SysDB), which provides metadata management for single-region and distributed deployments. For information about the SQLite-based SysDB implementation, see [SQLite SysDB Implementation](5.1.1). For general SysDB concepts and interfaces, see [System Database (SysDB)](5.1).

## Purpose and Scope

The Go Coordinator is the **primary production implementation** of ChromaDB's metadata layer, managing:

- **Tenants and Databases**: Multi-tenant isolation and database namespacing.
- **Collections and Segments**: Collection metadata, schema, and segment organization.
- **Collection Versioning**: Version files, lineage tracking for forks, and GC metadata.
- **Compaction Coordination**: Log position tracking and segment file path registration.

The coordinator uses **GORM** as an ORM layer and supports multiple database backends, primarily **PostgreSQL** for production. It also integrates with **S3** for version file persistence and supports a **Heap Service** for log service assignment.

Sources: [go/pkg/sysdb/coordinator/coordinator.go:21-29](), [go/pkg/sysdb/coordinator/table_catalog.go:30-45](), [idl/chromadb/proto/coordinator.proto:11-138]()

## Architecture Overview

### System Architecture

The Go Coordinator sits between the API frontend (Python/Rust) and the underlying metadata storage (PostgreSQL and S3).

```mermaid
graph TB
    subgraph "Client Layer"
        Frontend["Frontend Service<br/>(Rust/FastAPI)"]
        Compaction["Compaction Service"]
        Worker["Query Worker"]
    end
    
    subgraph "Go Coordinator (sysdb service)"
        GrpcServer["gRPC Server<br/>(grpc/server.go)"]
        Coord["Coordinator<br/>(coordinator.go)"]
        Catalog["Table Catalog<br/>(table_catalog.go)"]
        Heap["Heap Client<br/>(heap_client.go)"]
    end
    
    subgraph "Storage Layer"
        Postgres[("PostgreSQL<br/>(SysDB Metadata)")]
        S3Store[("S3 / MinIO<br/>(Version Files)")]
    end
    
    Frontend -->|"gRPC"| GrpcServer
    Compaction -->|"gRPC"| GrpcServer
    Worker -->|"gRPC"| GrpcServer
    
    GrpcServer --> Coord
    Coord --> Catalog
    Coord --> Heap
    
    Catalog --> Postgres
    Catalog --> S3Store
```
Sources: [go/pkg/sysdb/coordinator/coordinator.go:24-29](), [go/pkg/sysdb/grpc/server.go:22-35](), [go/pkg/sysdb/coordinator/table_catalog.go:31-36]()

### Code Entity Mapping

This diagram maps system components to specific Go classes and interfaces.

```mermaid
graph LR
    subgraph "Logic Layer"
        ICoord["Coordinator struct"]
        ICatalog["Catalog struct"]
    end

    subgraph "Data Access Layer (DAO)"
        ICollDb["ICollectionDb interface"]
        ISegDb["ISegmentDb interface"]
        ITenantDb["ITenantDb interface"]
        IDbDb["IDatabaseDb interface"]
        ICollMetaDb["ICollectionMetadataDb interface"]
        ISegMetaDb["ISegmentMetadataDb interface"]
    end

    subgraph "Persistence"
        GORM["gorm.DB"]
        S3Int["S3MetaStoreInterface"]
    end

    ICoord["Coordinator"] -->|"uses"| ICatalog["Catalog"]
    ICatalog["Catalog"] -->|"uses"| ICollDb["ICollectionDb"]
    ICatalog["Catalog"] -->|"uses"| ISegDb["ISegmentDb"]
    ICatalog["Catalog"] -->|"uses"| ITenantDb["ITenantDb"]
    ICatalog["Catalog"] -->|"uses"| IDbDb["IDatabaseDb"]
    ICatalog["Catalog"] -->|"uses"| ICollMetaDb["ICollectionMetadataDb"]
    ICatalog["Catalog"] -->|"uses"| ISegMetaDb["ISegmentMetadataDb"]
    ICatalog["Catalog"] -->|"uses"| S3Int["S3MetaStoreInterface"]

    ICollDb["ICollectionDb"] -->|"implemented by"| GORM["gorm.DB"]
    ISegDb["ISegmentDb"] -->|"implemented by"| GORM["gorm.DB"]
    ITenantDb["ITenantDb"] -->|"implemented by"| GORM["gorm.DB"]
    IDbDb["IDatabaseDb"] -->|"implemented by"| GORM["gorm.DB"]
    ICollMetaDb["ICollectionMetadataDb"] -->|"implemented by"| GORM["gorm.DB"]
    ISegMetaDb["ISegmentMetadataDb"] -->|"implemented by"| GORM["gorm.DB"]
    S3Int["S3MetaStoreInterface"] -->|"implemented by"| S3MetaStore["S3MetaStore"]
```
Sources: [go/pkg/sysdb/coordinator/coordinator.go:24-29](), [go/pkg/sysdb/coordinator/table_catalog.go:31-36](), [go/pkg/sysdb/metastore/db/dbmodel/collection.go:56-81](), [go/pkg/sysdb/metastore/s3/impl.go:92-99]()

## Core Components

### Coordinator Struct
The `Coordinator` is the top-level entry point, managing the lifecycle of the catalog and optional heap client for log service discovery.

**Key Responsibilities:**
- Initializing the `Catalog` with database transactions and S3 storage [go/pkg/sysdb/coordinator/coordinator.go:54-56]().
- Managing the `HeapClient` for log service assignment if enabled [go/pkg/sysdb/coordinator/coordinator.go:59-80]().
- Providing high-level wrappers for Database, Tenant, and Collection operations [go/pkg/sysdb/coordinator/coordinator.go:89-181]().

Sources: [go/pkg/sysdb/coordinator/coordinator.go:24-29](), [go/pkg/sysdb/coordinator/coordinator.go:47-83]()

### Table Catalog
The `Catalog` implementation (`table_catalog.go`) contains the core business logic, orchestrating database transactions across multiple DAOs.

**Key Logic:**
- **State Reset**: `ResetState` wipes metadata and initializes default tenant/database [go/pkg/sysdb/coordinator/table_catalog.go:47-103]().
- **Atomic Creation**: `CreateCollectionAndSegments` ensures that a collection and its initial segments are created within a single database transaction [go/pkg/sysdb/coordinator/table_catalog.go:1074-1213]().
- **Soft Deletion**: Implements logic to mark collections as deleted before final cleanup [go/pkg/sysdb/coordinator/table_catalog.go:189-217]().

Sources: [go/pkg/sysdb/coordinator/table_catalog.go:31-45](), [go/pkg/sysdb/coordinator/coordinator.go:47-83]()

## PostgreSQL Implementation (DAOs)

The system uses GORM-based DAOs to interact with PostgreSQL. The `dbmodel` package defines the Go structs that map to database tables, and the `dao` package provides the data access objects.

### Collection DAO
The `collectionDb` struct ([go/pkg/sysdb/metastore/db/dao/collection.go:20-23]()) handles complex queries for collection discovery and metadata retrieval. It implements the `dbmodel.ICollectionDb` interface [go/pkg/sysdb/metastore/db/dbmodel/collection.go:56-81]().

| Function | Description |
|----------|-------------|
| `GetCollections` | Retrieves collections by ID, name, tenant, and database, with options for soft-deleted items [go/pkg/sysdb/metastore/db/dao/collection.go:64-72](). |
| `GetCollectionByResourceName` | Finds a collection using the unique resource name assigned to a tenant, database, and collection name [go/pkg/sysdb/metastore/db/dao/collection.go:74-95](). |
| `ListCollectionsToGc` | Identifies collections eligible for version garbage collection based on `cutoffTimeSecs` and `minVersionsIfAlive`. It groups by fork "trees" to ensure proper GC of related collections [go/pkg/sysdb/metastore/db/dao/collection.go:97-144](). |
| `UpdateLogPositionVersionTotalRecordsAndLogicalSize` | Updates a collection's log position, version, total records, and size after compaction [go/pkg/sysdb/metastore/db/dao/collection.go:509-530](). |
| `UpdateLogPositionAndVersionInfo` | Performs an optimistic update of collection metadata, ensuring the version hasn't changed since the read [go/pkg/sysdb/metastore/db/dao/collection.go:532-574](). |
| `LockCollectionRow` | Acquires a row-level lock on a collection to prevent concurrent modifications [go/pkg/sysdb/metastore/db/dao/collection.go:600-607](). |

### Segment DAO
Segments are sub-units of collections (e.g., vector index, metadata store). The `segmentDb` manages their file paths and scopes.
- **File Paths**: Segments track their physical location in storage via a `map[string][]string` [go/pkg/sysdb/grpc/collection_service.go:96-100]().
- **Scopes**: Defines whether a segment is for vector search, metadata, or record storage [idl/chromadb/proto/coordinator.proto:97-102]().

Sources: [go/pkg/sysdb/metastore/db/dao/collection.go:20-25](), [go/pkg/sysdb/metastore/db/dbmodel/collection.go:56-81](), [go/pkg/sysdb/grpc/collection_service.go:96-100]()

## gRPC Service Interface

The coordinator implements the `SysDB` gRPC service defined in `coordinator.proto`. The `grpc/server.go` file defines the `Server` struct which embeds `coordinatorpb.UnimplementedSysDBServer` and handles incoming gRPC requests.

### Key RPC Methods

- **Collection Management**:
    - `CreateCollection`: Handles `get_or_create` logic and segment initialization. It converts the protobuf request to internal models and calls the `Coordinator`'s `CreateCollectionAndSegments` method [go/pkg/sysdb/grpc/collection_service.go:60-135]().
    - `GetCollection`: Retrieves a collection by ID or name, converting the result from the `Coordinator` to a protobuf response [go/pkg/sysdb/grpc/collection_service.go:137-162]().
    - `GetCollections`: Retrieves multiple collections based on various filters [go/pkg/sysdb/grpc/collection_service.go:164-207]().
    - `CheckCollections`: Returns log positions and deletion status for a list of IDs [idl/chromadb/proto/coordinator.proto:229-236]().
- **Compaction & Maintenance**:
    - `FlushCollectionCompaction`: Updates SysDB after a compaction job completes, including new file paths and log positions [idl/chromadb/proto/coordinator.proto:310-321]().
    - `ResetState`: Resets the entire system to a clean state (primarily used in testing) [go/pkg/sysdb/grpc/collection_service.go:20-29]().

### Data Flow: CreateCollection

```mermaid
sequenceDiagram
    participant Client
    participant GrpcServer as "grpc.Server"
    participant Coordinator as "coordinator.Coordinator"
    participant Catalog as "coordinator.Catalog"
    participant MetaDomain as "dbmodel.IMetaDomain"
    participant CollectionDb as "dbmodel.ICollectionDb"
    participant CollectionMetadataDb as "dbmodel.ICollectionMetadataDb"
    participant SegmentDb as "dbmodel.ISegmentDb"
    participant SegmentMetadataDb as "dbmodel.ISegmentMetadataDb"
    participant TxImpl as "dbmodel.ITransaction"
    participant Postgres as "PostgreSQL (GORM)"

    Client->>GrpcServer: CreateCollection(req *coordinatorpb.CreateCollectionRequest)
    GrpcServer->>Coordinator: CreateCollectionAndSegments(ctx, createCollectionModel, createSegmentsModel)
    Coordinator->>Catalog: CreateCollectionAndSegments(ctx, createCollectionModel, createSegmentsModel, ts)
    Catalog->>TxImpl: Transaction(ctx, func(txCtx context.Context) error)
    activate TxImpl
    TxImpl->>Postgres: BEGIN TRANSACTION
    Catalog->>MetaDomain: CollectionDb(txCtx)
    MetaDomain->>CollectionDb: Insert(dbCollection)
    CollectionDb->>Postgres: INSERT INTO collections (...)
    Catalog->>MetaDomain: CollectionMetadataDb(txCtx)
    MetaDomain->>CollectionMetadataDb: Insert(dbCollectionMetadata)
    CollectionMetadataDb->>Postgres: INSERT INTO collection_metadata (...)
    Catalog->>MetaDomain: SegmentDb(txCtx)
    MetaDomain->>SegmentDb: Insert(dbSegment)
    SegmentDb->>Postgres: INSERT INTO segments (...)
    Catalog->>MetaDomain: SegmentMetadataDb(txCtx)
    MetaDomain->>SegmentMetadataDb: Insert(dbSegmentMetadata)
    SegmentMetadataDb->>Postgres: INSERT INTO segment_metadata (...)
    TxImpl->>Postgres: COMMIT TRANSACTION
    deactivate TxImpl
    Catalog-->>Coordinator: (collection, created, err)
    Coordinator-->>GrpcServer: (collection, created, err)
    GrpcServer-->>Client: CreateCollectionResponse
```
Sources: [go/pkg/sysdb/grpc/collection_service.go:60-135](), [go/pkg/sysdb/coordinator/table_catalog.go:1074-1213](), [go/pkg/sysdb/metastore/db/dbmodel/collection.go:56-81](), [go/pkg/sysdb/metastore/db/dbmodel/mocks/ICollectionDb.go:1-10](), [go/pkg/sysdb/coordinator/table_catalog_test.go:27-70]()

## Collection Versioning and GC

The Go implementation includes support for tracking collection versions, specifically for forking and garbage collection.

- **Forking**: Collections can be forked, creating a lineage. The `Catalog` tracks the `root_collection_id` and `lineage_file_name` to manage these relationships [go/pkg/sysdb/metastore/db/dbmodel/collection.go:23-24](), [go/pkg/sysdb/coordinator/table_catalog.go:1214-1432]().
- **Garbage Collection**: The system tracks `oldest_version_ts` and `num_versions`. The `ListCollectionsToGc` query groups by fork "trees" to identify candidates for deletion [go/pkg/sysdb/metastore/db/dao/collection.go:97-144](). The `CollectionToGc` model [go/pkg/sysdb/coordinator/model/collection.go:34-41]() is used to represent collections eligible for GC.
- **Version Files**: When `versionFileEnabled` is true (configured via `CoordinatorConfig.VersionFileEnabled` [go/pkg/sysdb/coordinator/coordinator.go:37]()), collection state is also persisted as version files in S3 via `S3MetaStore` [go/pkg/sysdb/coordinator/table_catalog.go:34-36](). The `S3MetaStore` provides methods like `GetVersionFile` and `PutVersionFile` to interact with these files [go/pkg/sysdb/metastore/s3/impl.go:95-96]().

Sources: [go/pkg/sysdb/metastore/db/dbmodel/collection.go:9-32](), [go/pkg/sysdb/metastore/db/dao/collection.go:97-144](), [go/pkg/sysdb/coordinator/table_catalog.go:1214-1432](), [go/pkg/sysdb/coordinator/model/collection.go:34-41](), [go/pkg/sysdb/coordinator/coordinator.go:37](), [go/pkg/sysdb/metastore/s3/impl.go:95-96]()

---

