<!-- source: DeepWiki mcp.deepwiki.com · repo googleapis/mcp-toolbox · page 5 Prebuilt Configurations · fetched 2026-11-19 -->

# Prebuilt Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ALLOYDBADMIN_README.md](docs/ALLOYDBADMIN_README.md)
- [docs/ALLOYDBPG_README.md](docs/ALLOYDBPG_README.md)
- [docs/BIGQUERY_README.md](docs/BIGQUERY_README.md)
- [docs/CLOUDSQLMSSQLADMIN_README.md](docs/CLOUDSQLMSSQLADMIN_README.md)
- [docs/CLOUDSQLMSSQL_README.md](docs/CLOUDSQLMSSQL_README.md)
- [docs/CLOUDSQLMYSQLADMIN_README.md](docs/CLOUDSQLMYSQLADMIN_README.md)
- [docs/CLOUDSQLMYSQL_README.md](docs/CLOUDSQLMYSQL_README.md)
- [docs/CLOUDSQLPGADMIN_README.md](docs/CLOUDSQLPGADMIN_README.md)
- [docs/CLOUDSQLPG_README.md](docs/CLOUDSQLPG_README.md)
- [docs/LOOKER_README.md](docs/LOOKER_README.md)
- [docs/SPANNER_README.md](docs/SPANNER_README.md)
- [docs/en/integrations/spanner/prebuilt-configs/spanner-googlesql-dialect.md](docs/en/integrations/spanner/prebuilt-configs/spanner-googlesql-dialect.md)
- [docs/en/integrations/spanner/prebuilt-configs/spanner-postgresql-dialect.md](docs/en/integrations/spanner/prebuilt-configs/spanner-postgresql-dialect.md)
- [docs/en/integrations/spanner/tools/spanner-search-catalog.md](docs/en/integrations/spanner/tools/spanner-search-catalog.md)
- [internal/prebuiltconfigs/tools/alloydb-postgres.yaml](internal/prebuiltconfigs/tools/alloydb-postgres.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-mssql-observability.yaml](internal/prebuiltconfigs/tools/cloud-sql-mssql-observability.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-mssql.yaml](internal/prebuiltconfigs/tools/cloud-sql-mssql.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-mysql-observability.yaml](internal/prebuiltconfigs/tools/cloud-sql-mysql-observability.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-mysql.yaml](internal/prebuiltconfigs/tools/cloud-sql-mysql.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-postgres-observability.yaml](internal/prebuiltconfigs/tools/cloud-sql-postgres-observability.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-postgres.yaml](internal/prebuiltconfigs/tools/cloud-sql-postgres.yaml)
- [internal/prebuiltconfigs/tools/firestore.yaml](internal/prebuiltconfigs/tools/firestore.yaml)
- [internal/prebuiltconfigs/tools/mssql.yaml](internal/prebuiltconfigs/tools/mssql.yaml)
- [internal/prebuiltconfigs/tools/mysql.yaml](internal/prebuiltconfigs/tools/mysql.yaml)
- [internal/prebuiltconfigs/tools/postgres.yaml](internal/prebuiltconfigs/tools/postgres.yaml)
- [internal/prebuiltconfigs/tools/spanner-postgres.yaml](internal/prebuiltconfigs/tools/spanner-postgres.yaml)
- [internal/prebuiltconfigs/tools/spanner.yaml](internal/prebuiltconfigs/tools/spanner.yaml)
- [internal/sources/dataplex/searchcatalog/search_catalog.go](internal/sources/dataplex/searchcatalog/search_catalog.go)
- [internal/sources/dataplex/searchcatalog/search_catalog_test.go](internal/sources/dataplex/searchcatalog/search_catalog_test.go)

</details>



The MCP Toolbox provides **Prebuilt Configurations** to simplify deploying Model Context Protocol (MCP) servers customized for common database and service environments. Instead of manually authoring a `tools.yaml` configuration, users can employ the `--prebuilt` flag to load embedded, production-grade YAML configurations optimized for specific databases or Google Cloud services.

## The --prebuilt Flag

The `--prebuilt` flag instructs the MCP Toolbox server to initialize its data sources and tools from YAML configurations embedded in the binary. This facilitates zero-configuration startup without local config files, enabling quick demos or production usage.

Usage examples:

```bash
# Run MCP Toolbox with the BigQuery prebuilt configuration via npx
npx -y @toolbox-sdk/server@latest --prebuilt bigquery --stdio

# Run the compiled binary with PostgreSQL prebuilt config
./toolbox serve --prebuilt postgres
```

The key string passed to `--prebuilt` corresponds to YAML resource files embedded under `internal/prebuiltconfigs/tools`.

## Embedded Configuration Architecture

Prebuilt configurations are stored as YAML files in the `internal/prebuiltconfigs/tools` directory. These files are compiled into the Go binary using Go's embed package and exposed via the `prebuiltconfigs` package [internal/prebuiltconfigs/prebuiltconfigs.go:15-40]().

At runtime, when the `--prebuilt` flag is set, the server calls:

- `GetPrebuiltTool(key string) ([]byte, error)` which loads the raw YAML bytes for the given prebuilt key [internal/prebuiltconfigs/prebuiltconfigs.go:42-50]().

- These YAML documents often contain multiple resources separated by `---`.

- Environment variable placeholders (e.g. `${POSTGRES_HOST}`) are left in the YAML and later substituted dynamically by the server during unmarshalling [internal/server/config.go:167-193]().

### Data Flow: Loading a Prebuilt Configuration

```mermaid
sequenceDiagram
    participant CLI as "CLI (cmd/root.go)"
    participant Prebuilt as "prebuiltconfigs.GetPrebuiltTool"
    participant EmbeddedFS as "Embedded FS (internal/prebuiltconfigs/tools)"
    participant Server as "Server ResourceManager (internal/server)"
    participant Unmarshal as "UnmarshalPrimitiveConfig"

    CLI->>Prebuilt: Request config for key (--prebuilt)
    Prebuilt->>EmbeddedFS: Load <key>.yaml embedded bytes
    EmbeddedFS-->>Prebuilt: Return raw YAML
    Prebuilt-->>CLI: Return raw YAML with env placeholders
    CLI->>Server: InitializeConfigs with YAML
    Server->>Server: Substitute env vars
    Server->>Unmarshal: Parse YAML into sources, tools, groups, etc.
    Unmarshal-->>Server: Config primitives
    Server-->>CLI: Ready MCP Server primitives
```

Sources: [internal/prebuiltconfigs/prebuiltconfigs.go:42-50](), [internal/server/config.go:167-193](), [cmd/root.go:185-190]()

## Available Prebuilt Configurations

The following is a non-exhaustive list of prebuilt keys and their primary intended targets. Each typically defines at least one **Source** resource and multiple **Tool** resources (with optional groups/toolsets) to provide rich functionality.

| Prebuilt Key            | Target Service / Backend           | Key Environment Variables (examples)                                   |
|------------------------|----------------------------------|-----------------------------------------------------------------------|
| `postgres`             | Standard PostgreSQL               | `POSTGRES_HOST`, `POSTGRES_DATABASE`, `POSTGRES_USER` [..postgres.yaml:18-22..]()            |
| `mysql`                | Standard MySQL                   | `MYSQL_HOST`, `MYSQL_DATABASE`, `MYSQL_USER` [..mysql.yaml:18-22..]()                  |
| `mssql`                | Microsoft SQL Server             | `MSSQL_HOST`, `MSSQL_DATABASE`, `MSSQL_USER` [..mssql.yaml:18-22..]()            |
| `bigquery`             | Google BigQuery                  | `BIGQUERY_PROJECT`, `BIGQUERY_LOCATION` [..bigquery.yaml:18-19..]()          |
| `alloydb-postgres`     | Google Cloud AlloyDB (Postgres) | `ALLOYDB_POSTGRES_PROJECT`, `ALLOYDB_POSTGRES_CLUSTER` [..alloydb-postgres.yaml:18-20..]() |
| `cloud-sql-postgres`   | Cloud SQL for PostgreSQL         | `CLOUD_SQL_POSTGRES_INSTANCE`, `CLOUD_SQL_POSTGRES_PROJECT` [..cloud-sql-postgres.yaml:18-20..]() |
| `cloud-sql-mysql`      | Cloud SQL for MySQL              | `CLOUD_SQL_MYSQL_INSTANCE`, `CLOUD_SQL_MYSQL_PROJECT` [..cloud-sql-mysql.yaml:18-20..]()     |
| `cloud-sql-mssql`      | Cloud SQL for MSSQL              | `CLOUD_SQL_MSSQL_INSTANCE`, `CLOUD_SQL_MSSQL_PROJECT` [..cloud-sql-mssql.yaml:18-20..]()     |
| `spanner`              | Cloud Spanner                   | `SPANNER_PROJECT`, `SPANNER_INSTANCE`, `SPANNER_DATABASE` [..spanner.yaml:18-20..]()       |
| `firestore`            | Google Cloud Firestore           | `FIRESTORE_PROJECT`, `FIRESTORE_DATABASE` [..firestore.yaml:18-19..]()                   |
| `clickhouse`           | ClickHouse DB                   | `CLICKHOUSE_HOST`, `CLICKHOUSE_USER`, `CLICKHOUSE_PASSWORD` [internal/prebuiltconfigs/tools/clickhouse.yaml:18-22]() |
| `elasticsearch`        | Elasticsearch                   | `ELASTICSEARCH_ADDRESS`, `ELASTICSEARCH_USER` [internal/prebuiltconfigs/tools/elasticsearch.yaml:18-21]() |

The prebuilt configurations commonly define environment-variable-based connection parameters with fallbacks, for example:

```yaml
host: ${POSTGRES_HOST:localhost}
port: ${POSTGRES_PORT:5432}
database: ${POSTGRES_DATABASE}
```

Sources: [internal/prebuiltconfigs/tools/postgres.yaml:15-23](), [internal/prebuiltconfigs/tools/mysql.yaml:15-23](), [internal/prebuiltconfigs/tools/bigquery.yaml:15-25](), [internal/prebuiltconfigs/tools/alloydb-postgres.yaml:15-25]()

## Technical Implementation: Example of BigQuery Prebuilt

The `bigquery` prebuilt config illustrates typical structuring:

- One source named `bigquery-source` of kind `source` and type `bigquery`.
- Multiple tools linked to that source, such as `execute_sql`, `forecast`, and conversational analytics tools.
- Tools are grouped logically into **groups** or **toolsets** to define subsets of functionality, e.g., data querying vs analytics [internal/prebuiltconfigs/tools/bigquery.yaml]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Run a forecast on my BigQuery data'"]
    end

    subgraph "Code Entity Space (bigquery.yaml)"
        PrebuiltKey["--prebuilt bigquery"]
        SourceEntity["bigquery-source (kind: source, type: bigquery)"]
        
        subgraph "Group Entities"
            DataGroup["kind: group (name: data)"]
            AnalyticsGroup["kind: group (name: analytics)"]
        end

        subgraph "Tool Entities"
            ExecSQL["execute_sql (type: bigquery-execute-sql)"]
            Forecast["forecast (type: bigquery-forecast)"]
            AskInsights["ask_data_insights (type: bigquery-conversational-analytics)"]
        end
    end

    UserIntent --> PrebuiltKey
    PrebuiltKey --> SourceEntity
    SourceEntity --> ExecSQL
    SourceEntity --> Forecast
    SourceEntity --> AskInsights
    
    DataGroup --> ExecSQL
    AnalyticsGroup --> Forecast
    AnalyticsGroup --> AskInsights
```

### Configuration Loading Steps

1. `GetPrebuiltTool("bigquery")` returns embedded YAML with `${BIGQUERY_PROJECT}` and other variables.
2. Server substitutes environment variables dynamically.
3. YAML is unmarshalled into server internal structs: `SourceConfig`, `ToolConfig`, and `GroupConfig`.
4. Tools reference the source by name: e.g. `source: bigquery-source`.
5. Groups compile collections of tools for logical organization or UI presentation.

Sources: [internal/prebuiltconfigs/tools/bigquery.yaml:15-53](), [internal/server/config.go:167-193]()

## Advanced Prebuilt: AlloyDB and Cloud SQL Integration

Some modern prebuilts bundle multiple related sources for management and observability beyond simple query execution. For example, `cloud-sql-postgres` includes several sources:

- `cloudsql-pg-source`: The primary PostgreSQL SQL interface.
- `cloud-sql-admin-source`: Interfaces to Cloud SQL Admin APIs for instance management features such as backups and cloning.
- `cloud-monitoring-source`: Provides Cloud Monitoring metrics as tools.

Together these support a broad feature set, from query execution to instance lifecycle and performance monitoring.

```mermaid
graph LR
    subgraph "Cloud SQL Postgres Prebuilt Config"
        direction TB
        S1["Source: cloudsql-pg-source (Postgres SQL)"]
        S2["Source: cloud-sql-admin-source (Admin API)"]
        S3["Source: cloud-monitoring-source (Metrics)"]
    end

    subgraph "Tools"
        T1["execute_sql (postgres-execute-sql)"]
        T2["create_backup (cloud-sql-create-backup)"]
        T3["list_active_queries (postgres-list-active-queries)"]
    end

    S1 --> T1
    S2 --> T2
    S1 --> T3

    subgraph "Backend Services"
        DB[("Cloud SQL Instance")]
        API["Cloud SQL Admin API"]
        Mon["Cloud Monitoring Service"]
    end

    T1 --> DB
    T2 --> API
    T3 --> DB
```

This multi-source approach allows tooling for both data queries and administrative operations within a single MCP server instance.

Sources: [internal/prebuiltconfigs/tools/cloud-sql-postgres.yaml:15-90](), [internal/prebuiltconfigs/tools/cloud-sql-mysql.yaml:90-100](), [internal/sources/cloudsqladmin/cloud_sql_admin.go:32-52]()

### Example: Complex SQL Tools for Observability

Within `cloud-sql-postgres`, sophisticated SQL queries are embedded as tools, such as `list_memory_configurations` which runs a combined query to get memory settings from PostgreSQL system tables:

```yaml
kind: tool
name: list_memory_configurations
type: postgres-sql
source: cloudsql-pg-source
description: List PostgreSQL memory-related configurations from pg_settings.
statement: |
  (
      SELECT
      name,
      pg_size_pretty((setting::bigint * 1024)::bigint) setting
      FROM pg_settings
      WHERE name IN ('work_mem', 'maintenance_work_mem')
  )
  UNION ALL
  (
      SELECT
      name,
      pg_size_pretty((((setting::bigint) * 8) * 1024)::bigint)
      FROM pg_settings
      WHERE name IN ('shared_buffers', 'wal_buffers', 'effective_cache_size', 'temp_buffers')
  )
  ORDER BY 1 DESC;
```

This tool exemplifies embedding complex logic for database insight in a prebuilt tool.

Sources: [internal/prebuiltconfigs/tools/cloud-sql-postgres.yaml:95-115]()

## Summary

The prebuilt configurations system in MCP Toolbox is a key convenience and productivity feature enabling fast startup and standardized, robust tooling sets for popular databases and Google Cloud services:

- Embedded YAML configs under `internal/prebuiltconfigs/tools` are accessed by key name via `GetPrebuiltTool`.
- Environment variable substitution supports flexible deployment without YAML editing.
- Prebuilt definitions include sources for database connections and rich toolsets for querying, observability, administration, analytics, and management.
- Groups or toolsets organize tools into logical collections.
- Popular prebuilts cover PostgreSQL, MySQL, MSSQL, BigQuery, AlloyDB, Cloud SQL variants, Spanner, Firestore, Elasticsearch, ClickHouse, Looker, and others.

This design allows users to quickly launch MCP server instances with battle-tested default skills and extend or override them with custom YAML as needed.

Sources:  
[internal/prebuiltconfigs/prebuiltconfigs.go:1-60](),  
[internal/prebuiltconfigs/tools/postgres.yaml:1-175](),  
[internal/prebuiltconfigs/tools/mysql.yaml:1-86](),  
[internal/prebuiltconfigs/tools/cloud-sql-postgres.yaml:1-173](),  
[internal/prebuiltconfigs/tools/bigquery.yaml:1-104](),  
[internal/prebuiltconfigs/tools/alloydb-postgres.yaml:1-199](),  
[internal/prebuiltconfigs/tools/spanner.yaml:1-71](),  
[internal/prebuiltconfigs/tools/firestore.yaml:1-102](),  
[internal/prebuiltconfigs/tools/cloud-sql-mysql.yaml:1-139](),  
[internal/prebuiltconfigs/tools/mssql.yaml:1-40](),  
[internal/server/config.go:167-193](),  
[cmd/root.go:185-190](),  
[internal/sources/cloudsqladmin/cloud_sql_admin.go:32-52]()

---

