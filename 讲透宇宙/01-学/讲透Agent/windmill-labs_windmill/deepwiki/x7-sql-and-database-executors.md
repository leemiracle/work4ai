<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · extra page SQL and Database Executors · fetched 2026-11-13 -->

# SQL and Database Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/refine/SKILL.md](.claude/skills/refine/SKILL.md)
- [.claude/skills/rust-backend/SKILL.md](.claude/skills/rust-backend/SKILL.md)
- [.claude/skills/svelte-frontend/SKILL.md](.claude/skills/svelte-frontend/SKILL.md)
- [CLAUDE.md](CLAUDE.md)
- [backend/CLAUDE.md](backend/CLAUDE.md)
- [backend/parsers/windmill-parser-sql/src/lib.rs](backend/parsers/windmill-parser-sql/src/lib.rs)
- [backend/parsers/windmill-parser-wasm/pkg/package.json](backend/parsers/windmill-parser-wasm/pkg/package.json)
- [backend/parsers/windmill-parser-wasm/pkg/windmill_parser_wasm.js](backend/parsers/windmill-parser-wasm/pkg/windmill_parser_wasm.js)
- [backend/parsers/windmill-parser-wasm/pkg/windmill_parser_wasm_bg.wasm](backend/parsers/windmill-parser-wasm/pkg/windmill_parser_wasm_bg.wasm)
- [backend/summarize_schema.py](backend/summarize_schema.py)
- [backend/summarized_schema.txt](backend/summarized_schema.txt)
- [backend/windmill-duckdb-ffi-internal/Cargo.lock](backend/windmill-duckdb-ffi-internal/Cargo.lock)
- [backend/windmill-duckdb-ffi-internal/Cargo.toml](backend/windmill-duckdb-ffi-internal/Cargo.toml)
- [backend/windmill-duckdb-ffi-internal/README_DEV.md](backend/windmill-duckdb-ffi-internal/README_DEV.md)
- [backend/windmill-duckdb-ffi-internal/build_dev.sh](backend/windmill-duckdb-ffi-internal/build_dev.sh)
- [backend/windmill-duckdb-ffi-internal/src/lib.rs](backend/windmill-duckdb-ffi-internal/src/lib.rs)
- [backend/windmill-worker/src/bigquery_executor.rs](backend/windmill-worker/src/bigquery_executor.rs)
- [backend/windmill-worker/src/duckdb_executor.rs](backend/windmill-worker/src/duckdb_executor.rs)
- [backend/windmill-worker/src/mssql_executor.rs](backend/windmill-worker/src/mssql_executor.rs)
- [backend/windmill-worker/src/mysql_executor.rs](backend/windmill-worker/src/mysql_executor.rs)
- [backend/windmill-worker/src/oracledb_executor.rs](backend/windmill-worker/src/oracledb_executor.rs)
- [backend/windmill-worker/src/pg_executor.rs](backend/windmill-worker/src/pg_executor.rs)
- [backend/windmill-worker/src/snowflake_executor.rs](backend/windmill-worker/src/snowflake_executor.rs)
- [frontend/CLAUDE.md](frontend/CLAUDE.md)
- [wm-ts-nav/src/indexer.rs](wm-ts-nav/src/indexer.rs)
- [wm-ts-nav/src/main.rs](wm-ts-nav/src/main.rs)

</details>



### Purpose and Scope
This page details the architecture and implementation of SQL and database script execution within the Windmill worker (`windmill-worker`). It covers the unified SQL parsing layer (`windmill-parser-sql`), connection pooling and caching models for PostgreSQL, the isolated FFI runner architecture for DuckDB (`windmill-duckdb-ffi-internal`), and executor implementations for enterprise and cloud data warehouses (MySQL, MS SQL, Snowflake, BigQuery, and Oracle).

---

## 1. SQL Parsing and Argument Binding Architecture

Before any database query is executed, the worker parses the source code using specialized parser crates to extract signatures, inline resource definitions, S3 output modes, and individual statement blocks.

### Key Parser Functions
- `parse_pgsql_sig` / `parse_pgsql_sig_with_typed_schema`: Extracts argument signatures and optional type annotations from PostgreSQL blocks [backend/parsers/windmill-parser-sql/src/lib.rs:59-62]().
- `parse_db_resource`: Locates inline database resource attachments using regex matching [backend/parsers/windmill-parser-sql/src/lib.rs:150-153]().
- `parse_s3_mode`: Parses S3 stream-mode annotations (`-- s3 prefix=... storage=... format=...`) [backend/parsers/windmill-parser-sql/src/lib.rs:160-194]().
- `parse_sql_blocks`: Splits multi-statement SQL scripts into discrete execution units based on semicolon boundaries and dollar-quote tracking [backend/parsers/windmill-parser-sql/src/lib.rs:196-216]().
- `sanitize_and_interpolate_unsafe_sql_args`: Sanitizes and binds user parameters into raw SQL strings when native parameter binding is unavailable or unsafe [backend/windmill-worker/src/sanitized_sql_params.rs]() (referenced across executors).

```mermaid
graph TD
    A["JobPayload"] --> B["parse_sql_blocks"]
    A --> C["parse_db_resource"]
    A --> D["parse_s3_mode"]
    A --> E["parse_pgsql_sig"]
    B --> F["do_pg / do_mysql / do_duckdb"]
    C --> G["AuthedClient::get_resource_value_interpolated"]
    D --> H["s3_stream_and_upload_with_logs"]
    E --> I["sanitize_and_interpolate_unsafe_sql_args"]
```
*Sources: `backend/parsers/windmill-parser-sql/src/lib.rs:59-216`*, `backend/windmill-worker/src/pg_executor.rs:105-122`

---

## 2. PostgreSQL Executor and Connection Caching

The PostgreSQL executor (`backend/windmill-worker/src/pg_executor.rs`) implements a sophisticated connection caching and pooling mechanism (`PgConnectionCache`) designed to optimize execution latency across short-lived script runs while preventing connection leaks behind session-mode poolers like PgBouncer or RDS Proxy [backend/windmill-worker/src/pg_executor.rs:58-94]().

### Connection Caching Invariants
- **Idle Connections**: Maintained in an LRU list (`idle`) per pool scope [backend/windmill-worker/src/pg_executor.rs:96-102]().
- **Pool Scope (`pg_pool_scope`)**: Isolates connection pools by lowercased hostname, port, database name, and login name [backend/windmill-worker/src/pg_executor.rs:145-155]().
- **Stall Protections**: If a job runs on its own dedicated connection longer than `PG_OWN_CONNECTION_STALL` (5 seconds), the cache evicts idle connections in that scope to prevent pooler deadlocks [backend/windmill-worker/src/pg_executor.rs:67-77]().
- **Session Reset (`PG_SESSION_RESET`)**: Prior to reusing a cached connection, the executor executes `RESET ALL; RESET SESSION AUTHORIZATION; UNLISTEN *; CLOSE ALL; SELECT pg_advisory_unlock_all();` to wipe session state [backend/windmill-worker/src/pg_executor.rs:78-94]().

```mermaid
graph TD
    subgraph "Connection Cache Manager"
        A["register_own"] --> B["PgConnectionCache.own"]
        C["PgConnectionCache.idle"] --> D["Probe & Reset Session"]
        D --> E["Client Execution"]
    end
    subgraph "PostgreSQL Target"
        E --> F["pg_pool_scope"]
    end
```
*Sources: `backend/windmill-worker/src/pg_executor.rs:58-155`*

---

## 3. DuckDB FFI Runner and Worker Integration

DuckDB execution is isolated via a dedicated runner binary (`windmill_duckdb_runner`) communicating with the `windmill_duckdb_ffi_internal` crate [backend/windmill-duckdb-ffi-internal/src/lib.rs:1-4](). This separation prevents libc++ collisions between the bundled DuckDB engine and `deno_core` within the main worker process [backend/windmill-duckdb-ffi-internal/src/lib.rs:1-4]().

### Core FFI Interface
- `run`: Executes script blocks sequentially on an in-memory DuckDB connection, applying resource limits, argument bindings, and result collectors [backend/windmill-duckdb-ffi-internal/src/lib.rs:34-55]().
- `prepare`: Analyzes query block schemas using `DESCRIBE` or query planning without full execution [backend/windmill-duckdb-ffi-internal/src/lib.rs:58-67]().
- `MaterializeExec`: Manages asset materialization (`// materialize`) and schema drift handling (`on_schema_change`) [backend/windmill-worker/src/duckdb_executor.rs:37-67]().

```mermaid
graph TD
    A["duckdb_executor.rs"] -->|"Spawns FFI Runner"| B["windmill_duckdb_runner"]
    B --> C["windmill_duckdb_ffi_internal::run"]
    C --> D["Config Resource Limits"]
    C --> E["Execute DuckDB Blocks"]
    E --> F["Return Serialized JSON Rows"]
```
*Sources: `backend/windmill-worker/src/duckdb_executor.rs:37-140`*, `backend/windmill-duckdb-ffi-internal/src/lib.rs:34-67`*

---

## 4. Cloud Data Warehouse & Enterprise DB Executors

Windmill supports multiple remote database backends through dedicated executor modules. Each handles authentication, signature parsing, parameter injection, and pagination natively.

### Enterprise Database Executors

| Executor Module | Driver / Client | Auth Mechanisms | Parameter Style | Key Source File |
| :--- | :--- | :--- | :--- | :--- |
| **MySQL** | `mysql_async` | Password, SSL options | `:named` or positional | `backend/windmill-worker/src/mysql_executor.rs` [backend/windmill-worker/src/mysql_executor.rs:1-45]() |
| **SQL Server** | `tiberius` | SQL Auth, AAD Token, Kerberos/SSPI, Azure Workload Identity | `@P1`, named params | `backend/windmill-worker/src/mssql_executor.rs` [backend/windmill-worker/src/mssql_executor.rs:40-62]() |
| **Snowflake** | `reqwest` (REST API v2) | Keypair JWT (`KEYPAIR_JWT`), OAuth | `:binding` / positional | `backend/windmill-worker/src/snowflake_executor.rs` [backend/windmill-worker/src/snowflake_executor.rs:32-50]() |
| **BigQuery** | `reqwest` (Google Cloud REST API) | GCP Service Account / Application Default Credentials | `@name` | `backend/windmill-worker/src/bigquery_executor.rs` [backend/windmill-worker/src/bigquery_executor.rs:31-79]() |
| **Oracle** | `oracle` / custom | Database credentials | `:named` | `backend/windmill-worker/src/oracledb_executor.rs` |

### Snowflake Asynchronous Polling
The Snowflake executor initiates queries against the REST API v2 endpoints and polls handle statuses when queries exceed synchronous execution thresholds [backend/windmill-worker/src/snowflake_executor.rs:91-110]().

```mermaid
graph TD
    A["do_snowflake_inner"] -->|"POST /api/v2/statements"| B["Snowflake API"]
    B --> C{"Status ACCEPTED?"}
    C -- Yes --> D["poll_snowflake_async_query"]
    D -->|"GET /api/v2/statements/{handle}"| B
    C -- No --> E["Parse ResultSetMetaData & Rows"]
```
*Sources: `backend/windmill-worker/src/snowflake_executor.rs:91-160`*

---

## 5. S3 Stream Mode and Result Collection Strategies

All SQL executors support streaming large result sets directly to object storage via S3 mode annotations (`-- s3 prefix=...`) [backend/parsers/windmill-parser-sql/src/lib.rs:160-194]().

### Collection Strategies (`SqlResultCollectionStrategy`)
- `AllStatementsAllRows`: Default legacy collection returning arrays of row objects for every executed statement [backend/windmill-worker/src/pg_executor.rs]() (referenced in annotations).
- `LastStatementAllRows`: Returns results solely from the final statement block.
- **S3 Streaming Mode**: Pipes asynchronous row streams directly into object storage via `s3_stream_and_upload_with_logs`, returning a metadata reference object instead of buffering results in memory [backend/windmill-worker/src/mysql_executor.rs:113-124]().

```mermaid
graph TD
    A["SQL Query Execution"] --> B{"S3 Mode Enabled?"}
    B -- Yes --> C["Stream Rows Async"]
    C --> D["s3_stream_and_upload_with_logs"]
    D --> E["Return S3Object Reference"]
    B -- No --> F["Collect Rows into Vec<Value>"]
    F --> G["Serialize to RawValue"]
```
*Sources: `backend/windmill-worker/src/mysql_executor.rs:76-124`*, `backend/parsers/windmill-parser-sql/src/lib.rs:160-194`*

---
Sources: 
- `backend/windmill-worker/src/pg_executor.rs`
- `backend/windmill-worker/src/duckdb_executor.rs`
- `backend/windmill-duckdb-ffi-internal/src/lib.rs`
- `backend/windmill-worker/src/mysql_executor.rs`
- `backend/windmill-worker/src/mssql_executor.rs`
- `backend/windmill-worker/src/snowflake_executor.rs`
- `backend/windmill-worker/src/bigquery_executor.rs`
- `backend/parsers/windmill-parser-sql/src/lib.rs`

---

