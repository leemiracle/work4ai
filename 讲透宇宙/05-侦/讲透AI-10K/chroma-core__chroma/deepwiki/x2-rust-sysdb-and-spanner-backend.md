<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · extra page Rust SysDB and Spanner Backend · fetched 2026-11-19 -->

# Rust SysDB and Spanner Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [k8s/distributed-chroma/templates/rust-sysdb-service.yaml](k8s/distributed-chroma/templates/rust-sysdb-service.yaml)
- [rust/rust-sysdb/Cargo.toml](rust/rust-sysdb/Cargo.toml)
- [rust/rust-sysdb/src/backend.rs](rust/rust-sysdb/src/backend.rs)
- [rust/rust-sysdb/src/config.rs](rust/rust-sysdb/src/config.rs)
- [rust/rust-sysdb/src/lib.rs](rust/rust-sysdb/src/lib.rs)
- [rust/rust-sysdb/src/server.rs](rust/rust-sysdb/src/server.rs)
- [rust/rust-sysdb/src/spanner.rs](rust/rust-sysdb/src/spanner.rs)
- [rust/rust-sysdb/src/types.rs](rust/rust-sysdb/src/types.rs)
- [rust/spanner-migrations/Cargo.toml](rust/spanner-migrations/Cargo.toml)
- [rust/spanner-migrations/migrations/0012-insert_default_tenant.spanner.sql](rust/spanner-migrations/migrations/0012-insert_default_tenant.spanner.sql)
- [rust/spanner-migrations/migrations/0013-insert_default_database.spanner.sql](rust/spanner-migrations/migrations/0013-insert_default_database.spanner.sql)
- [rust/spanner-migrations/migrations/0014-create-databases-list-index.spanner.sql](rust/spanner-migrations/migrations/0014-create-databases-list-index.spanner.sql)
- [rust/spanner-migrations/migrations/0015-add_tenant_to_compaction_cursors.spanner.sql](rust/spanner-migrations/migrations/0015-add_tenant_to_compaction_cursors.spanner.sql)
- [rust/spanner-migrations/migrations/0016-add_database_id_to_compaction_cursors.spanner.sql](rust/spanner-migrations/migrations/0016-add_database_id_to_compaction_cursors.spanner.sql)
- [rust/spanner-migrations/migrations/0017-create_sysdb_cdc_change_stream.spanner.sql](rust/spanner-migrations/migrations/0017-create_sysdb_cdc_change_stream.spanner.sql)
- [rust/spanner-migrations/migrations/0018-add_is_deleted_to_compaction_cursors.spanner.sql](rust/spanner-migrations/migrations/0018-add_is_deleted_to_compaction_cursors.spanner.sql)
- [rust/spanner-migrations/migrations/migrations.sum](rust/spanner-migrations/migrations/migrations.sum)
- [rust/spanner-migrations/src/bootstrap.rs](rust/spanner-migrations/src/bootstrap.rs)
- [rust/spanner-migrations/src/config.rs](rust/spanner-migrations/src/config.rs)
- [rust/spanner-migrations/src/main.rs](rust/spanner-migrations/src/main.rs)
- [rust/spanner-migrations/src/migrations.rs](rust/spanner-migrations/src/migrations.rs)
- [rust/spanner-migrations/src/runner.rs](rust/spanner-migrations/src/runner.rs)

</details>



The Rust-native System Database (`rust-sysdb`) is a high-performance implementation of Chroma's metadata management layer. It is designed to support multi-cloud, multi-region (MCMR) deployments using Google Cloud Spanner as its primary distributed backend. It provides a gRPC interface that mirrors the SysDB requirements of the coordinator and frontend services.

## Architecture Overview

The `rust-sysdb` crate is structured to decouple the gRPC service layer from the underlying storage implementation. It uses an "Assignable/Runnable" pattern to route requests to the appropriate backend based on the data's topology.

### Data Flow and Entity Mapping

The following diagram illustrates how a gRPC request is transformed into a Spanner operation.

**Diagram: Request to Spanner Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["gRPC Request"]
        B["Request Routing"]
        C["Database Operation"]
    end

    subgraph "Code Entity Space"
        A1["SysDbServer (server.rs)"]
        B1["Assignable Trait (backend.rs)"]
        B2["BackendFactory (backend.rs)"]
        C1["SpannerBackend (spanner.rs)"]
        C2["google-cloud-spanner Client"]
    end

    A1 -- "calls assign()" --> B1
    B1 -- "queries" --> B2
    B2 -- "returns" --> C1
    C1 -- "executes Statement" --> C2
```
**Sources:** [rust/rust-sysdb/src/server.rs:63-120](), [rust/rust-sysdb/src/backend.rs:5-61](), [rust/rust-sysdb/src/spanner.rs:108-152]()

## Spanner Backend Implementation

The `SpannerBackend` struct in `rust/rust-sysdb/src/spanner.rs` is the core implementation of the SysDB interface for Google Cloud Spanner. It manages connection pools, region-aware reads/writes, and transaction lifecycle.

### Key Components
- **Client Management**: Wraps `google_cloud_spanner::client::Client` and configures session pools and channels [rust/rust-sysdb/src/spanner.rs:108-119](). The `to_session_config` and `to_channel_config` functions convert internal configuration types to the `google-cloud-spanner` library's `SessionConfig` and `ChannelConfig` respectively [rust/rust-sysdb/src/spanner.rs:39-56]().
- **Multi-Region Awareness**: The backend tracks all `regions` in its topology for multi-region writes and a `local_region` for optimized local reads [rust/rust-sysdb/src/spanner.rs:113-116]().
- **Transaction Handling**: Uses `read_write_transaction` for atomic operations, such as checking for existing tenants before insertion [rust/rust-sysdb/src/spanner.rs:165-180]().

### CRUD Operations
The backend implements standard metadata operations, converting protobuf types to internal types defined in `rust/rust-sysdb/src/types.rs` before processing.
- **Tenant Operations**: `create_tenant`, `get_tenants`, `set_tenant_resource_name` [rust/rust-sysdb/src/spanner.rs:158-200]().
- **Database Operations**: `create_database`, `get_database`, `list_databases` [rust/rust-sysdb/src/spanner.rs:202-250]().
- **Collection Operations**: `create_collection`, `get_collections`, `update_collection`, and `finish_collection_deletion` [rust/rust-sysdb/src/spanner.rs:252-350]().

**Sources:** [rust/rust-sysdb/src/spanner.rs:108-152](), [rust/rust-sysdb/src/spanner.rs:165-180](), [rust/rust-sysdb/src/spanner.rs:39-56](), [rust/rust-sysdb/src/types.rs:90-195]()

## gRPC Server and Service Layer

The `SysdbService` implements the `SysDb` trait defined in Chroma's protobuf definitions. It acts as the entry point for all system metadata requests.

| Component | Responsibility | File Reference |
| :--- | :--- | :--- |
| `SysdbService` | Manages the gRPC server lifecycle and backend factory. | [rust/rust-sysdb/src/server.rs:63-77]() |
| `SysDbServer` | Tonic-generated wrapper for the SysDB gRPC service. | [rust/rust-sysdb/src/server.rs:15]() |
| `BackendFactory` | Holds a mapping of `TopologyName` to `SpannerBackend` instances. | [rust/rust-sysdb/src/backend.rs:88-91]() |
| `Assignable` | Trait implemented by request types to determine which backend to use. | [rust/rust-sysdb/src/backend.rs:18-21]() |

### Service Lifecycle
The service initializes by loading a `RootConfig`, setting up OpenTelemetry tracing, and starting the gRPC server on the configured port (default `50051`) [rust/rust-sysdb/src/lib.rs:15-35](). It handles `SIGTERM` and `SIGINT` signals to gracefully close backend connections [rust/rust-sysdb/src/server.rs:103-115](). The `SysdbService` is configured using the `Configurable` trait, allowing it to be instantiated from a `RootConfig` [rust/rust-sysdb/src/server.rs:140-152]().

**Sources:** [rust/rust-sysdb/src/server.rs:63-120](), [rust/rust-sysdb/src/lib.rs:15-35](), [rust/rust-sysdb/src/config.rs:26-58](), [rust/rust-sysdb/src/server.rs:140-152]()

## Schema Migrations

The `spanner-migrations` crate manages the evolution of the Spanner schema. It uses a versioned approach with checksum validation to ensure consistency across distributed environments.

**Diagram: Migration Execution Logic**
```mermaid
graph LR
    subgraph "Migration Management"
        M1["MigrationRunner (runner.rs)"]
        M2["MigrationDir (migrations.rs)"]
        M3["SQL Files (migrations/*.sql)"]
    end

    subgraph "Spanner State"
        S1["migrations table"]
        S2["System Tables (tenants, etc)"]
    end

    M1 -- "reads" --> M3
    M1 -- "validates checksum" --> S1
    M1 -- "executes DDL" --> S2
    M1 -- "updates version" --> S1
```

### Migration Process
1. **Source Discovery**: Migrations are embedded in the binary using `rust-embed` and discovered via `MigrationDir` [rust/spanner-migrations/src/migrations.rs:12]().
2. **Checksum Validation**: Each migration has a SHA256 hash stored in `migrations.sum`. The runner validates that applied migrations match the source hashes [rust/spanner-migrations/migrations/migrations.sum:1-23]().
3. **Execution**: The `MigrationRunner` applies unapplied SQL files in sequence using the Spanner Admin API (`UpdateDatabaseDdlRequest`) [rust/spanner-migrations/src/runner.rs:146-182]().
4. **Legacy Hash Migration**: A mechanism exists to remap legacy migration hashes to the new rolling hash format for backwards compatibility [rust/spanner-migrations/src/runner.rs:68-75](). This is run as part of `apply_all_migrations` [rust/spanner-migrations/src/runner.rs:175-178]().

**Sources:** [rust/spanner-migrations/src/runner.rs:29-35](), [rust/spanner-migrations/src/runner.rs:146-182](), [rust/spanner-migrations/migrations/migrations.sum:1-23](), [rust/spanner-migrations/src/runner.rs:68-75](), [rust/spanner-migrations/src/runner.rs:175-178]()

## Multi-Region Deployment

In a distributed Kubernetes environment, the `rust-sysdb-service` is deployed as a `Deployment` with a corresponding `Service` [k8s/distributed-chroma/templates/rust-sysdb-service.yaml:21-102]().

### Configuration
The service is configured via a `config.yaml` injected through a `ConfigMap`. This configuration defines the `regions_and_topologies`, which maps cloud regions to specific Spanner instances [rust/rust-sysdb/src/config.rs:35-37](). The `CONFIG_PATH` environment variable points to this mounted configuration file [k8s/distributed-chroma/templates/rust-sysdb-service.yaml:69-71]().

### Health Checks
The service implements the gRPC Health Checking Protocol. Kubernetes readiness probes target the `chroma.SysDB` service on port `50051` [k8s/distributed-chroma/templates/rust-sysdb-service.yaml:50-55]().

**Sources:** [k8s/distributed-chroma/templates/rust-sysdb-service.yaml:1-102](), [rust/rust-sysdb/src/config.rs:26-37](), [k8s/distributed-chroma/templates/rust-sysdb-service.yaml:69-71]()

---

