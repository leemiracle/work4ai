<!-- source: DeepWiki mcp.deepwiki.com · repo googleapis/mcp-toolbox · page 3 Sources — Data Connectors · fetched 2026-11-19 -->

# Sources — Data Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/internal/config_test.go](cmd/internal/config_test.go)
- [cmd/internal/imports.go](cmd/internal/imports.go)
- [docs/KNOWLEDGE_CATALOG_README.md](docs/KNOWLEDGE_CATALOG_README.md)
- [docs/en/integrations/knowledge-catalog/prebuilt-configs/knowledge-catalog.md](docs/en/integrations/knowledge-catalog/prebuilt-configs/knowledge-catalog.md)
- [docs/en/integrations/knowledge-catalog/source.md](docs/en/integrations/knowledge-catalog/source.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-create-data-product.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-create-data-product.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-get-data-product.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-get-data-product.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-list-data-products.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-list-data-products.md)
- [internal/prebuiltconfigs/tools/dataplex.yaml](internal/prebuiltconfigs/tools/dataplex.yaml)
- [internal/sources/alloydbpg/alloydb_pg.go](internal/sources/alloydbpg/alloydb_pg.go)
- [internal/sources/alloydbpg/alloydb_pg_test.go](internal/sources/alloydbpg/alloydb_pg_test.go)
- [internal/sources/cloudsqlmssql/cloud_sql_mssql.go](internal/sources/cloudsqlmssql/cloud_sql_mssql.go)
- [internal/sources/cloudsqlmssql/cloud_sql_mssql_test.go](internal/sources/cloudsqlmssql/cloud_sql_mssql_test.go)
- [internal/sources/cloudsqlmysql/cloud_sql_mysql.go](internal/sources/cloudsqlmysql/cloud_sql_mysql.go)
- [internal/sources/cloudsqlmysql/cloud_sql_mysql_test.go](internal/sources/cloudsqlmysql/cloud_sql_mysql_test.go)
- [internal/sources/cloudsqlpg/cloud_sql_pg.go](internal/sources/cloudsqlpg/cloud_sql_pg.go)
- [internal/sources/cloudsqlpg/cloud_sql_pg_test.go](internal/sources/cloudsqlpg/cloud_sql_pg_test.go)
- [internal/sources/dataplex/dataplex.go](internal/sources/dataplex/dataplex.go)
- [internal/sources/dialect.go](internal/sources/dialect.go)
- [internal/sources/ip_type.go](internal/sources/ip_type.go)
- [internal/sources/mssql/mssql.go](internal/sources/mssql/mssql.go)
- [internal/sources/mssql/mssql_test.go](internal/sources/mssql/mssql_test.go)
- [internal/sources/mysql/mysql.go](internal/sources/mysql/mysql.go)
- [internal/sources/mysql/mysql_test.go](internal/sources/mysql/mysql_test.go)
- [internal/sources/neo4j/neo4j_test.go](internal/sources/neo4j/neo4j_test.go)
- [internal/sources/postgres/postgres.go](internal/sources/postgres/postgres.go)
- [internal/sources/postgres/postgres_test.go](internal/sources/postgres/postgres_test.go)
- [internal/sources/spanner/spanner.go](internal/sources/spanner/spanner.go)
- [internal/sources/spanner/spanner_test.go](internal/sources/spanner/spanner_test.go)
- [internal/sources/sqlite/sqlite.go](internal/sources/sqlite/sqlite.go)
- [internal/sources/tidb/tidb.go](internal/sources/tidb/tidb.go)
- [internal/sources/util.go](internal/sources/util.go)
- [internal/sources/util_test.go](internal/sources/util_test.go)
- [internal/sources/yugabytedb/yugabytedb.go](internal/sources/yugabytedb/yugabytedb.go)
- [internal/tools/dataplex/dataplexcreatedataproduct/dataplexcreatedataproduct.go](internal/tools/dataplex/dataplexcreatedataproduct/dataplexcreatedataproduct.go)
- [internal/tools/dataplex/dataplexgetdataasset/dataplexgetdataasset.go](internal/tools/dataplex/dataplexgetdataasset/dataplexgetdataasset.go)
- [internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct.go](internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct.go)
- [internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct_test.go](internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct_test.go)
- [internal/tools/dataplex/dataplexlistdataassets/dataplexlistdataassets.go](internal/tools/dataplex/dataplexlistdataassets/dataplexlistdataassets.go)
- [internal/tools/dataplex/dataplexlistdataproducts/dataplexlistdataproducts.go](internal/tools/dataplex/dataplexlistdataproducts/dataplexlistdataproducts.go)
- [tests/dataplex/dataplex_integration_test.go](tests/dataplex/dataplex_integration_test.go)

</details>



The MCP Toolbox utilizes a standardized abstraction layer to connect to a vast array of data backends. By decoupling the connection logic (**Sources**) from the executable actions (**Tools**), the Toolbox allows a single database connection to power multiple specialized tools while maintaining consistent authentication, pooling, and telemetry.

## Source Abstraction & Lifecycle

Every data connector in the Toolbox implements a set of core interfaces that define its configuration and runtime behavior. This modularity allows the server to treat a local SQLite file and a massive BigQuery dataset through a unified management interface.

### Core Interfaces

The system relies on two primary interfaces defined in `internal/sources/sources.go`:

* **`SourceConfig`**: Represents the static configuration of a source (e.g., host, port, credentials). It includes an `Initialize` method that produces a live `Source` object [internal/sources/sources.go:28-32]().
* **`Source`**: Represents an active, initialized connection pool or client. It provides methods to identify its type and access the underlying driver (e.g., `PostgresPool()` or `MySQLPool()`) [internal/sources/sources.go:34-39]().

### Registration Pattern

Sources use a factory registration pattern. Each source package (e.g., `alloydbpg`, `postgres`, `mysql`) contains an `init()` function that registers its `SourceType` and a `newConfig` factory function with the global source registry [internal/sources/alloydbpg/alloydb_pg.go:38-42](), [internal/sources/postgres/postgres.go:39-43](), [internal/sources/mysql/mysql.go:38-42]().

This registration mechanism is centralized via side-effect imports in `cmd/internal/imports.go`, which imports all source packages to ensure their registration on server startup [cmd/internal/imports.go:15-74]().

### Connection Lifecycle

The following diagram illustrates how a raw YAML configuration is transformed into an active database connection within the server's ResourceManager.

```mermaid
%% Diagram: Source Initialization Flow mapping code entities
graph TD
    A["tools.yaml (kind: source)"] -->|Decode| B["SourceConfig (e.g., postgres.Config, alloydbpg.Config)"]
    B -->|Initialize(ctx, tracer)| C["Source (e.g., postgres.Source, alloydbpg.Source)"]
    C -->|Ping| D[("External Backend DB/Service")]
    C -->|Register| E["ResourceManager"]
    E -->|Provide with| F["Tool (ToolConfig uses a Source)"]

    subgraph "Code Entities"
    B
    C
    E
    F
    end
```

**Sources:** [internal/sources/sources.go:28-39](), [internal/sources/postgres/postgres.go:74-90](), [internal/sources/alloydbpg/alloydb_pg.go:38-42](), [cmd/internal/imports.go:15-74]()

---

## Configuration Schema

In the v1.0.0 "flat" configuration format, a source is defined by setting `kind: source`. The `type` field determines which backend driver is utilized.

| Field       | Description                                                                                       |
|-------------|-------------------------------------------------------------------------------------------------|
| `kind`      | Must be `source` to be processed by the configuration loader.                                   |
| `name`      | A unique identifier used by tools to reference this source.                                     |
| `type`      | The specific driver (e.g., `cloud-sql-postgres`, `mysql`, `dataplex`).                          |
| *Other fields* | Backend-specific parameters such as host, port, project, instance, user, password, IP type, etc.|

**Example: PostgreSQL Source**

```yaml
kind: source
name: main_db
type: postgres
host: localhost
port: "5432"
user: "admin"
password: "password123"
database: "inventory"
```

**Sources:** [internal/sources/postgres/postgres.go:53-68](), [cmd/internal/imports.go:15-74]()

---

## Supported Backends

The Toolbox categorizes sources into three main families. Each family shares common connection logic, such as IAM authentication for Google Cloud or standard DSN formats for relational databases.

### 1. Google Cloud Database Sources

These sources leverage Google Cloud's native security and connectivity features, including **Application Default Credentials (ADC)** for IAM-based authentication and the **Cloud SQL Auth Proxy** logic (via Go Dialers). They support multiple IP types (`public`, `private`, `psc`) to direct connections appropriately.

* **Key Backends:** AlloyDB Postgres, Cloud SQL (Postgres, MySQL, SQL Server), Spanner, BigQuery, Bigtable, Firestore, Dataplex, Data Lineage, Database Insights, Cloud GDA, Cloud Monitoring, Serverless Spark, Dataproc, AlloyDB/Cloud SQL Admin.
* **Features:**
  - Automatic IAM principal resolution with `GetIAMPrincipalEmailFromADC` [internal/sources/util.go:~]().
  - Dialers that support IP type selection, e.g., [internal/sources/alloydbpg/alloydb_pg.go:147-164]() shows IP type options and [internal/sources/cloudsqlpg/cloud_sql_pg.go:180-202]() uses Cloud SQL Dialers.
  - Connection pooling built with `pgxpool` (for Postgres-based backends) or `sql.DB` for other databases.
  - Optional `readOnly` flags to enable session-level constraints where supported.
  - SQL commenter integration for query telemetry [internal/sources/sqlcommenter/sqlcommenter.go:~]().

For details, see **[Google Cloud Database Sources](#3.1)**.

### 2. Relational Database Sources (Non-Cloud)

Standard SQL connectors that use traditional connection strings and drivers. These are suitable for on-premises databases, local development, or standard cloud-hosted instances not using specialized IAM proxies.

* **Key Backends:** PostgreSQL, MySQL, MSSQL, Oracle, SQLite, MariaDB, TiDB, OceanBase, YugabyteDB, SingleStore, Snowflake, Trino, CockroachDB, MindsDB, Firebird.
* **Features:**
  - Connection strings/URLs built with careful IP address formatting (e.g., `BuildPostgresURL` ensures RFC 3986 bracketed IPv6) [internal/sources/postgres/postgres.go:184-204]().
  - Query execution modes for PostgreSQL, e.g., `simple_protocol` vs `cache_statement`, for driver performance tuning [internal/sources/postgres/postgres.go:185-209]().
  - Connection pooling with `pgxpool.Pool` (Postgres family) or `sql.DB` (MySQL/MSSQL) [internal/sources/postgres/postgres.go:75-90](), [internal/sources/mysql/mysql.go:69-85](), [internal/sources/cloudsqlmssql/cloud_sql_mssql.go:40-108]().
  - SQL commenter integration at query time.

For connection string formats and dialect handling, see **[Relational Database Sources (Non-Cloud)](#3.2)**.

### 3. NoSQL, Graph & Specialized Sources

Connectors for non-relational data models, specialized analytics platforms, and protocol proxies.

* **Key Backends:** MongoDB, Redis, Valkey, Cassandra/ScyllaDB, Couchbase, Neo4j, FalkorDB, Dgraph, Elasticsearch, ClickHouse, Looker, HTTP, Cloud Storage, ArcadeDB, and other non-relational sources.
* **Features:**
  - May provide custom client libraries.
  - Usually do not use SQL connection pooling, but maintain their own connection management.
  - Frequently support specialized query languages (e.g., Cypher for Neo4j, CQL for Cassandra).

For details, see **[NoSQL, Graph & Specialized Sources](#3.3)**.

---

## IP Types and Connection Pooling

Several Google Cloud sources use an IP type abstraction (`public`, `private`, `psc`) to select how the TCP connection is established (direct public address, private VPC IP, or Private Service Connect). This affects how the dialers are configured.

Example from AlloyDB Postgres source connection options:

```go
switch strings.ToLower(ipType) {
case "private":
	opts = append(opts, alloydbconn.WithDefaultDialOptions(alloydbconn.WithPrivateIP()))
case "public":
	opts = append(opts, alloydbconn.WithDefaultDialOptions(alloydbconn.WithPublicIP()))
case "psc":
	opts = append(opts, alloydbconn.WithDefaultDialOptions(alloydbconn.WithPSC()))
default:
	return nil, fmt.Errorf("invalid ipType %s", ipType)
}
```

Connection pooling is provided via idiomatic Go packages:
- `pgxpool.Pool` for Postgres-compatible sources like AlloyDB, Cloud SQL Postgres, and standard PostgreSQL [internal/sources/alloydbpg/alloydb_pg.go:29-116](), [internal/sources/postgres/postgres.go:29-114]().
- `sql.DB` for MySQL, MSSQL, and similar [internal/sources/mysql/mysql.go:19-111](), [internal/sources/cloudsqlmssql/cloud_sql_mssql.go:19-113]().

Pooling initialization involves:
- Creating an underlying connection string or dialer with appropriate options.
- Applying user agent strings for telemetry.
- Using helper functions like `GetIAMPrincipalEmailFromADC` to support IAM identity-based connections for Google Cloud databases [internal/sources/util.go:~]().

---

## Mapping Natural Language Concepts to Code Entities

```mermaid
%% Diagram bridging natural language to code for Source abstraction
graph TD
    NL1["Source configuration (YAML)"]
    NL2["SourceConfig interface"]
    NL3["Source interface (runtime)"]
    NL4["Registration via init() in source package"]
    NL5["Connection pooling (pgxpool, sql.DB)"]
    NL6["IP type (public, private, psc)"]
    NL7["IAM authentication (ADC, GetIAMPrincipalEmailFromADC)"]

    C1["YAML parsed to concrete Config struct"]
    C2["Config.Initialize(ctx, tracer) → Source instance"]
    C3["Source methods: SourceType(), RunSQL(), ToConfig()"]
    C4["sources.Register(SourceType, newConfig) called in init()"]
    C5["pgxpool.Pool or sql.DB held in Source struct"]
    C6["IPType type and usage in dialers"]
    C7["Internal util function: GetIAMPrincipalEmailFromADC"]

    NL1 --> C1
    C1 --> C2
    C2 --> C3
    C4 --> C2
    NL4 --> C4
    NL5 --> C5
    NL6 --> C6
    NL7 --> C7
```

**Sources:** [internal/sources/alloydbpg/alloydb_pg.go:33-116](), [internal/sources/postgres/postgres.go:34-143](), [internal/sources/util.go:~](), [internal/sources/ip_type.go:~](), [cmd/internal/imports.go:15-74]()

---

## Supported Backend Source Types (High-Level Listing)

| Family                         | Example Source Types                         | Backend Features                        | Details Page       |
|-------------------------------|---------------------------------------------|---------------------------------------|--------------------|
| **Google Cloud Database Sources** | `alloydb-postgres`, `cloud-sql-postgres`, `cloud-sql-mysql`, `cloud-sql-mssql`, `spanner`, `bigquery`, `bigtable`, `firestore`, `dataplex` | IAM + ADC Integration, Cloud IAM Dialers, IP type selection, pooling | See [Google Cloud Database Sources](#3.1) |
| **Relational Database Sources (Non-Cloud)** | `postgres`, `mysql`, `mssql`, `oracle`, `sqlite`, `mariadb`, `tidb`, `snowflake`, `trino` | Standard SQL drivers, connection strings, dialect handling, pooling | See [Relational Database Sources (Non-Cloud)](#3.2) |
| **NoSQL, Graph & Specialized Sources** | `mongodb`, `redis`, `valkey`, `cassandra`, `neo4j`, `elasticsearch`, `clickhouse`, `looker`, `http`, `cloudstorage` | Specialized client libraries, diverse data models, custom APIs | See [NoSQL, Graph & Specialized Sources](#3.3) |

---

## Developer: Adding a New Source

To add a new database backend connector, developers must implement the standardized registration pattern, including configuration, initialization, and runtime source interfaces.

### Steps for Adding a New Source

1. Define a `Config` struct implementing the `SourceConfig` interface including the `Initialize()` method which returns a `Source` instance [internal/sources/postgres/postgres.go:53-90]().

2. Define a `Source` struct implementing the `Source` interface with methods such as `SourceType()`, `RunSQL()`, and `ToConfig()`. The struct typically holds a database connection pool or client [internal/sources/mysql/mysql.go:90-185]().

3. Register the source type and factory function in the package's `init()` function by calling `sources.Register(SourceType, newConfig)` [internal/sources/alloydbpg/alloydb_pg.go:38-42]().

4. Wire the new source package into the core import list via side-effect import in `cmd/internal/imports.go` [cmd/internal/imports.go:15-74]().

5. Use helpers such as `GetIAMPrincipalEmailFromADC` if supporting Google IAM authentication [internal/sources/util.go:~]().

6. Write unit and integration tests, including YAML parsing tests [internal/sources/postgres/postgres_test.go:29-153]().

```mermaid
%% Diagram: Mapping natural language to code for adding new source
graph TD
    NLConfig["SourceConfig interface + YAML schema"]
    NLRuntime["Source interface (active connection)"]
    NLRegister["Register SourceType & Factory in init()"]
    NLWiring["Include package import in imports.go"]

    CConfig["type Config struct {...}\nfunc (c Config) Initialize(...) (Source, error)"]
    CRuntime["type Source struct {...}\nfunc (s Source) RunSQL(...)"]
    CRegister["func init() { sources.Register(SourceType, newConfig) }"]
    CWiring["Add '_ \"pkg/internal/sources/mynewsource\"' in imports.go"]

    NLConfig --> CConfig
    NLRuntime --> CRuntime
    NLRegister --> CRegister
    NLWiring --> CWiring
```

**Sources:** [Adding a New Source or Tool](#11.1), [internal/sources/alloydbpg/alloydb_pg.go:38-42](), [cmd/internal/imports.go:15-74]()

---

# Summary

This page provided a high-level overview of the **Source** abstraction — the MCP Toolbox's method of connecting to external data backends. It covered:

- Core interfaces and lifecycle of Sources
- Registration via import wiring and factory pattern
- Configuration schema and example
- Categorization of supported backend source families
- Key connection features like IP types and IAM authentication
- How to add a new source integration, bridging natural language and code.

For detailed backend-specific information, please refer to the child pages:

- [Google Cloud Database Sources](#3.1)
- [Relational Database Sources (Non-Cloud)](#3.2)
- [NoSQL, Graph & Specialized Sources](#3.3)

---

**Sources:**  
[internal/sources/sources.go:28-39](),  
[internal/sources/alloydbpg/alloydb_pg.go:33-116](),  
[internal/sources/postgres/postgres.go:34-209](),  
[internal/sources/mysql/mysql.go:15-185](),  
[internal/sources/cloudsqlpg/cloud_sql_pg.go:15-203](),  
[internal/sources/cloudsqlmssql/cloud_sql_mssql.go:15-202](),  
[internal/sources/dataplex/dataplex.go:15-217](),  
[cmd/internal/imports.go:15-74](),  
[internal/sources/ip_type.go:~](),  
[internal/sources/util.go:~](),  
[internal/sources/postgres/postgres_test.go:29-153]()

---

