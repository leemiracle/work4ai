<!-- source: DeepWiki mcp.deepwiki.com · repo tensorzero/tensorzero · page 8 Data Management · fetched 2026-11-19 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/gateway/src/routes/internal.rs](crates/gateway/src/routes/internal.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0050.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0050.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0053.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0053.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/mock_clickhouse_connection_info.rs](crates/tensorzero-core/src/db/clickhouse/mock_clickhouse_connection_info.rs)
- [crates/tensorzero-core/src/db/clickhouse/model_inferences.rs](crates/tensorzero-core/src/db/clickhouse/model_inferences.rs)
- [crates/tensorzero-core/src/db/delegating_connection.rs](crates/tensorzero-core/src/db/delegating_connection.rs)
- [crates/tensorzero-core/src/db/mod.rs](crates/tensorzero-core/src/db/mod.rs)
- [crates/tensorzero-core/src/db/model_inferences.rs](crates/tensorzero-core/src/db/model_inferences.rs)
- [crates/tensorzero-core/src/db/postgres/migrations/20260312120000_model_provider_statistics_count_with_cost.sql](crates/tensorzero-core/src/db/postgres/migrations/20260312120000_model_provider_statistics_count_with_cost.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260313000000_cache_token_columns.sql](crates/tensorzero-core/src/db/postgres/migrations/20260313000000_cache_token_columns.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260327000000_variant_statistics.sql](crates/tensorzero-core/src/db/postgres/migrations/20260327000000_variant_statistics.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260406000000_model_inference_denormalize.sql](crates/tensorzero-core/src/db/postgres/migrations/20260406000000_model_inference_denormalize.sql)
- [crates/tensorzero-core/src/db/postgres/model_inferences.rs](crates/tensorzero-core/src/db/postgres/model_inferences.rs)
- [crates/tensorzero-core/src/db/test_helpers.rs](crates/tensorzero-core/src/db/test_helpers.rs)
- [crates/tensorzero-core/src/endpoints/internal/models/mod.rs](crates/tensorzero-core/src/endpoints/internal/models/mod.rs)
- [crates/tensorzero-core/src/endpoints/internal/models/types.rs](crates/tensorzero-core/src/endpoints/internal/models/types.rs)
- [crates/tensorzero-core/tests/e2e/clickhouse.rs](crates/tensorzero-core/tests/e2e/clickhouse.rs)
- [crates/tensorzero-node/lib/bindings/GetVariantUsageResponse.ts](crates/tensorzero-node/lib/bindings/GetVariantUsageResponse.ts)
- [crates/tensorzero-node/lib/bindings/VariantUsageTimePoint.ts](crates/tensorzero-node/lib/bindings/VariantUsageTimePoint.ts)
- [crates/tensorzero-node/lib/bindings/index.ts](crates/tensorzero-node/lib/bindings/index.ts)
- [docs/deployment/clickhouse.mdx](docs/deployment/clickhouse.mdx)
- [docs/deployment/postgres.mdx](docs/deployment/postgres.mdx)
- [docs/gateway/create-a-prompt-template.mdx](docs/gateway/create-a-prompt-template.mdx)
- [docs/observability/query-historical-inferences.mdx](docs/observability/query-historical-inferences.mdx)
- [docs/operations/organize-your-configuration.mdx](docs/operations/organize-your-configuration.mdx)
- [examples/docs/guides/gateway/create-a-prompt-template/README.md](examples/docs/guides/gateway/create-a-prompt-template/README.md)
- [examples/docs/guides/gateway/create-a-prompt-template/pyproject.toml](examples/docs/guides/gateway/create-a-prompt-template/pyproject.toml)
- [examples/docs/guides/gateway/create-a-prompt-template/uv.lock](examples/docs/guides/gateway/create-a-prompt-template/uv.lock)
- [examples/docs/guides/observability/query-historical-inferences/docker-compose.yml](examples/docs/guides/observability/query-historical-inferences/docker-compose.yml)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/README.md](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/README.md)
- [examples/docs/guides/operations/enforce-custom-rate-limits/postgres/docker-compose.yml](examples/docs/guides/operations/enforce-custom-rate-limits/postgres/docker-compose.yml)
- [examples/docs/guides/operations/enforce-custom-rate-limits/postgres/uv.lock](examples/docs/guides/operations/enforce-custom-rate-limits/postgres/uv.lock)
- [examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/docker-compose.yml](examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/docker-compose.yml)
- [examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/uv.lock](examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/uv.lock)

</details>





## Purpose and Scope

This document describes TensorZero's multi-database architecture and data management strategy. TensorZero uses a polyglot persistence approach with three primary storage systems: ClickHouse for high-volume analytics and observability data, Postgres for transactional data requiring ACID guarantees, and object storage (S3/GCS/Minio) for large binary blobs.

For information about specific data types, see:
- ClickHouse integration and batched writers: [ClickHouse Integration](#8.1)
- Dataset and datapoint operations: [Dataset Management](#8.2)
- Feedback collection and queries: [Feedback System](#8.3)

**Sources:** [crates/tensorzero-core/src/db/delegating_connection.rs:1-85](), [crates/gateway/src/routes/internal.rs:1-177]()

## Database Architecture Overview

TensorZero's data architecture separates hot operational paths from cold analytical paths, enabling both low-latency inference and deep analytical capabilities.

```mermaid
graph TB
    subgraph "Application Layer"
        Gateway["Gateway Service<br/>(Axum HTTP)"]
        Clients["Client Libraries<br/>(Rust/Python/Node.js)"]
    end
    
    subgraph "Delegation Layer"
        DelegatingDB["DelegatingDatabaseConnection"]
        PrimaryDatastore["PrimaryDatastore enum<br/>(ClickHouse | Postgres | Disabled)"]
        
        DelegatingDB --> PrimaryDatastore
    end
    
    subgraph "ClickHouse - Analytics Storage"
        CHConn["ClickHouseConnectionInfo"]
        CHClient["ClickHouseClientType"]
        
        CHInferenceTables["Inference Tables:<br/>ChatInference<br/>JsonInference"]
        CHFeedbackTables["Feedback Tables:<br/>BooleanMetricFeedback<br/>FloatMetricFeedback<br/>CommentFeedback<br/>DemonstrationFeedback"]
        CHModelInference["ModelInference<br/>(raw provider data)"]
        CHMigrations["MigrationRecord<br/>(migration tracking)"]
        CHBatching["BatchWriterHandle"]
        
        CHConn --> CHClient
        CHClient --> CHInferenceTables
        CHClient --> CHFeedbackTables
        CHClient --> CHModelInference
        CHClient --> CHMigrations
        CHConn --> CHBatching
    end
    
    subgraph "Postgres - Transactional Storage"
        PGConn["PostgresConnectionInfo"]
        PGPool["PgPool (sqlx)"]
        
        PGAuth["tensorzero_auth schema:<br/>api_keys table"]
        PGRateLimit["tensorzero schema:<br/>rate_limit_tokens"]
        PGConfig["tensorzero schema:<br/>config_snapshots"]
        PGMigrations["_sqlx_migrations"]
        PGBatching["PostgresBatchSender"]
        
        PGConn --> PGPool
        PGPool --> PGAuth
        PGPool --> PGRateLimit
        PGPool --> PGConfig
        PGPool --> PGMigrations
        PGConn --> PGBatching
    end
    
    subgraph "Object Storage"
        ObjectStore["ObjectStoragePointer"]
        S3["S3 / GCS / Minio / Filesystem"]
        LargeFiles["Large Files:<br/>Images, Documents,<br/>Audio, Video"]
        
        ObjectStore --> S3
        S3 --> LargeFiles
    end
    
    Gateway --> DelegatingDB
    Clients --> DelegatingDB
    
    DelegatingDB --> CHConn
    DelegatingDB --> PGConn
    
    Gateway --> ObjectStore
```

**Diagram: TensorZero Database Architecture with Storage Tables**

This architecture enables:
- **High-throughput writes** to ClickHouse for observability data using `BatchWriterHandle` [crates/tensorzero-core/src/db/delegating_connection.rs:19]().
- **ACID guarantees** for authentication and rate limiting using Postgres [docs/deployment/postgres.mdx:6-10]().
- **Efficient blob storage** for large files using object storage or the local filesystem.

**Sources:** [crates/tensorzero-core/src/db/delegating_connection.rs:77-111](), [docs/deployment/postgres.mdx:6-10]()

## Primary Datastore Selection

The `DelegatingDatabaseConnection` routes all data operations to a configured primary datastore, determined by the `PrimaryDatastore` enum.

```mermaid
graph TB
    subgraph "Configuration"
        ObsConfig["ObservabilityConfig"]
        Backend["backend field:<br/>Auto | ClickHouse | Postgres"]
        Enabled["enabled field:<br/>Some(true) | Some(false) | None"]
    end
    
    subgraph "Resolution Logic"
        Resolve["PrimaryDatastore::resolve()"]
        
        Auto["Auto mode:<br/>Use ClickHouse if available,<br/>else Postgres,<br/>else Disabled"]
        Explicit["Explicit mode:<br/>Use specified backend"]
    end
    
    subgraph "Primary Datastore"
        Primary["PrimaryDatastore enum"]
        CH["ClickHouse"]
        PG["Postgres"]
        Disabled["Disabled"]
    end
    
    ObsConfig --> Backend
    ObsConfig --> Enabled
    
    Backend --> Resolve
    Enabled --> Resolve
    
    Resolve --> Auto
    Resolve --> Explicit
    
    Auto --> Primary
    Explicit --> Primary
    
    Primary --> CH
    Primary --> PG
    Primary --> Disabled
```

**Diagram: Primary Datastore Resolution Flow**

The resolution logic is implemented in `PrimaryDatastore::resolve()` [crates/tensorzero-core/src/db/delegating_connection.rs:94-152](). Key behaviors:

| `observability.enabled` | `observability.backend` | Behavior |
|------------------------|------------------------|----------|
| `Some(true)` | `Auto` | **Required**: Use first available (ClickHouse → Postgres), error if neither [crates/tensorzero-core/src/db/delegating_connection.rs:100-108](). |
| `Some(true)` | `ClickHouse` | **Required**: Use ClickHouse, error if unavailable [crates/tensorzero-core/src/db/delegating_connection.rs:126-134](). |
| `Some(true)` | `Postgres` | **Required**: Use Postgres, error if unavailable [crates/tensorzero-core/src/db/delegating_connection.rs:115-125](). |
| `None` | `Auto` | **Opportunistic**: Use first available, fall back to `Disabled` [crates/tensorzero-core/src/db/delegating_connection.rs:142-149](). |
| `Some(false)` | Any | **Disabled**: No observability writes [crates/tensorzero-core/src/db/delegating_connection.rs:150-152](). |

**Sources:** [crates/tensorzero-core/src/db/delegating_connection.rs:77-152]()

## Data Storage by Type

Different data types are stored in different systems based on access patterns and consistency requirements.

### ClickHouse Tables

When ClickHouse is the primary datastore, these tables store observability data:

```
ChatInference              -- Chat function inference records
JsonInference              -- JSON function inference records
ModelInference             -- Raw provider requests/responses
BooleanMetricFeedback      -- Boolean metric values
FloatMetricFeedback        -- Float metric values
CommentFeedback            -- Text comment feedback
DemonstrationFeedback      -- Demonstration examples
ChatInferenceDatapoint     -- Chat dataset datapoints
JsonInferenceDatapoint     -- JSON dataset datapoints
```

Tables are managed via the `MigrationManager` [crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs:1-100]() and sequential migrations (e.g., `Migration0000`, `Migration0002`) [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs:48-95]().

### Postgres Tables

When Postgres is the primary datastore, equivalent tables exist in Postgres schemas. Additionally, Postgres is used for:
- **API Keys**: Stored in `tensorzero_auth.api_keys` [docs/deployment/postgres.mdx:10]().
- **Rate Limiting**: Managed via `pg_cron` and `tensorzero.rate_limit_tokens` [docs/deployment/postgres.mdx:33-41]().
- **Durable Execution**: State for Autopilot workflows [crates/tensorzero-node/lib/bindings/index.ts:26-29]().

**Sources:** [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs:48-95](), [docs/deployment/postgres.mdx:33-41]()

## Write Patterns

TensorZero uses different write patterns optimized for each data type.

### Synchronous Writes
Operations requiring immediate consistency, such as API key management or configuration updates, use synchronous writes to Postgres [docs/deployment/postgres.mdx:6-10]().

### Batched Writes
High-volume observability data (inferences, feedback) uses batched writes to minimize database overhead.
- **ClickHouse**: Rows are accumulated and flushed periodically or when reaching a size threshold [crates/tensorzero-core/src/db/delegating_connection.rs:19]().
- **Postgres**: Uses `PostgresBatchSender` for multi-row inserts [crates/tensorzero-core/src/db/postgres/model_inferences.rs:95-98]().

### Object Storage
Large binary files are stored in object storage (S3-compatible, Filesystem, etc.) and referenced by a `StoragePath` in the database.

**Sources:** [crates/tensorzero-core/src/db/postgres/model_inferences.rs:90-106](), [docs/deployment/postgres.mdx:6-10]()

## Query Traits and Delegation

TensorZero defines query traits for each data domain, implemented by both ClickHouse and Postgres.

```mermaid
graph TB
    subgraph "Query Traits"
        InferenceQ["InferenceQueries"]
        FeedbackQ["FeedbackQueries"]
        DatasetQ["DatasetQueries"]
        ModelInfQ["ModelInferenceQueries"]
        EvalQ["EvaluationQueries"]
    end
    
    subgraph "Implementations"
        CHImpl["ClickHouseConnectionInfo"]
        PGImpl["PostgresConnectionInfo"]
        DelegImpl["DelegatingDatabaseConnection"]
    end
    
    InferenceQ -.implemented by.-> CHImpl
    InferenceQ -.implemented by.-> PGImpl
    InferenceQ -.implemented by.-> DelegImpl
    
    DelegImpl -- delegates to --> CHImpl
    DelegImpl -- delegates to --> PGImpl
```

**Diagram: Query Trait Architecture**

- **InferenceQueries**: Handles listing and counting inferences [crates/tensorzero-core/src/db/delegating_connection.rs:41-46]().
- **FeedbackQueries**: Manages metric collection and performance analysis [crates/tensorzero-core/src/db/delegating_connection.rs:34-40]().
- **DatasetQueries**: Manages datapoints and dataset metadata [crates/tensorzero-core/src/db/delegating_connection.rs:24-27]().
- **ModelInferenceQueries**: Retrieves raw model interaction data [crates/tensorzero-core/src/db/postgres/model_inferences.rs:77-88]().

**Sources:** [crates/tensorzero-core/src/db/delegating_connection.rs:21-65](), [crates/tensorzero-core/src/db/postgres/model_inferences.rs:77-200]()

## Pagination and Filtering

The system implements cursor-based pagination for large datasets, particularly for inferences.
- **Cursors**: Uses UUIDv7 (inference IDs) for `before` and `after` navigation.
- **Filtering**: Supports filtering by `function_name`, `variant_name`, `episode_id`, and experimental search queries.
- **Logic**: Implements a `limit + 1` pattern to detect additional pages.

**Sources:** [docs/observability/query-historical-inferences.mdx:1-10]()

---

