<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · page 13 Virtual Servers · fetched 2026-11-19 -->

# Virtual Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/perspective-client/src/rust/virtual_server/data.rs](rust/perspective-client/src/rust/virtual_server/data.rs)
- [rust/perspective-client/src/rust/virtual_server/features.rs](rust/perspective-client/src/rust/virtual_server/features.rs)
- [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs)
- [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs)
- [rust/perspective-client/src/rust/virtual_server/generic_sql_model/tests.rs](rust/perspective-client/src/rust/virtual_server/generic_sql_model/tests.rs)
- [rust/perspective-client/src/rust/virtual_server/mod.rs](rust/perspective-client/src/rust/virtual_server/mod.rs)
- [rust/perspective-client/src/rust/virtual_server/server.rs](rust/perspective-client/src/rust/virtual_server/server.rs)
- [rust/perspective-js/src/ts/virtual_servers/clickhouse.ts](rust/perspective-js/src/ts/virtual_servers/clickhouse.ts)
- [rust/perspective-js/src/ts/virtual_servers/duckdb.ts](rust/perspective-js/src/ts/virtual_servers/duckdb.ts)
- [rust/perspective-js/test/js/duckdb/setup.js](rust/perspective-js/test/js/duckdb/setup.js)
- [rust/perspective-python/perspective/virtual_servers/clickhouse.py](rust/perspective-python/perspective/virtual_servers/clickhouse.py)
- [rust/perspective-python/perspective/virtual_servers/duckdb.py](rust/perspective-python/perspective/virtual_servers/duckdb.py)
- [rust/perspective-python/src/lib.rs](rust/perspective-python/src/lib.rs)
- [rust/perspective-python/src/server/virtual_server_sync.rs](rust/perspective-python/src/server/virtual_server_sync.rs)

</details>



The **Virtual Server API** allows Perspective to query external data sources—such as **DuckDB**, **ClickHouse**, and **Polars**—without loading the underlying data into Perspective's C++ engine. This architecture enables Perspective to act as a high-performance visualization frontend for multi-terabyte datasets or specialized OLAP engines while maintaining its reactive UI and powerful analytical features.

Perspective treats a Virtual Server as a remote peer that speaks the Perspective protocol. Instead of the engine calculating aggregates or pivots, it translates these requests into the native query language (typically SQL) of the backend.

### System Overview: Virtual Server Bridge

The following diagram illustrates how the `VirtualServer` acts as a protocol bridge between the frontend `Request` messages and the backend-specific `VirtualServerHandler`.

**Perspective Protocol Bridge**
```mermaid
graph TD
    subgraph "Perspective Client"
        A["Request (Protobuf)"]
    end

    subgraph "VirtualServer Bridge [rust/perspective-client/src/rust/virtual_server/server.rs]"
        B["VirtualServer::handle_request()"]
        C["Internal Dispatcher"]
    end

    subgraph "Custom Implementation"
        D["VirtualServerHandler (Trait/Interface)"]
        E["DuckDB / ClickHouse / Polars"]
    end

    A --> B
    B --> C
    C -- "Calls Methods" --> D
    D -- "Executes Query" --> E
    E -- "Returns Data" --> D
    D -- "VirtualDataSlice" --> C
    C -- "Response (Protobuf)" --> A
```
Sources: [rust/perspective-client/src/rust/virtual_server/server.rs:58-101](), [rust/perspective-client/src/rust/virtual_server/handler.rs:32-33]()

---

## Core Components

The Virtual Server implementation is split between a generic protocol handler in Rust and specific language-level interfaces for JavaScript and Python.

### VirtualServer and Handler
The `VirtualServer` struct [rust/perspective-client/src/rust/virtual_server/server.rs:58-63]() is the primary entry point. It decodes `Request` objects [rust/perspective-client/src/rust/virtual_server/server.rs:80-84]() and dispatches them to a `VirtualServerHandler`.

The `VirtualServerHandler` is an interface (a Rust trait, Python class, or JS interface) that must implement operations such as:
- `get_hosted_tables`: Returns available table names [rust/perspective-client/src/rust/virtual_server/handler.rs:38-41]().
- `table_schema`: Returns the column types for a table [rust/perspective-client/src/rust/virtual_server/handler.rs:43-46]().
- `table_make_view`: Creates a "virtual view" based on a `ViewConfig` [rust/perspective-client/src/rust/virtual_server/handler.rs:61-66]().
- `view_get_data`: Fetches a slice of data for rendering [rust/perspective-client/src/rust/virtual_server/handler.rs:105-112]().

### Generic SQL Model
Most virtual servers use the `GenericSQLVirtualServerModel` [rust/perspective-client/src/rust/virtual_server/generic_sql_model.rs:173-176](). This component handles the complex task of translating Perspective's `ViewConfig` (pivots, aggregates, filters) into SQL strings compatible with engines like DuckDB. It supports advanced features like window functions [rust/perspective-client/src/rust/virtual_server/generic_sql_model/table_make_view.rs:129-134]() and grouping via `ROLLUP` [rust/perspective-client/src/rust/virtual_server/generic_sql_model/tests.rs:77-80]().

For details on the translation logic and SQL generation, see [Virtual Server Architecture](#13.1).

---

## Language Implementations

Virtual Servers are exposed in both the JavaScript and Python environments, allowing developers to connect Perspective to backends residing in the browser or on a remote server.

### JavaScript Virtual Servers
In JavaScript, Virtual Servers are typically used with **DuckDB-WASM** or the **ClickHouse Web Client**. 
- The `DuckDB` implementation [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:14-22]() maps DuckDB types to Perspective types [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:162-200]() and advertises supported aggregates [rust/perspective-js/src/ts/virtual_servers/duckdb.ts:33-57]().
- The `ClickHouse` implementation [rust/perspective-js/src/ts/virtual_servers/clickhouse.ts:13-22]() provides similar mapping for ClickHouse-specific types and functions.

For implementation details, see [JavaScript Virtual Servers](#13.2).

### Python Virtual Servers
The Python implementation provides pre-built handlers for major data libraries:
- **DuckDB**: `DuckDBVirtualServerHandler` [rust/perspective-python/perspective/virtual_servers/duckdb.py:166-173]().
- **ClickHouse**: `ClickhouseVirtualServerHandler` [rust/perspective-python/perspective/virtual_servers/clickhouse.py:121-130]().
- **Polars**: Native integration for Polars DataFrames.

These are exposed via the `PyVirtualServer` class [rust/perspective-python/src/lib.rs:74](), which wraps the Rust core using PyO3. The `PyServerHandler` [rust/perspective-python/src/server/virtual_server_sync.rs:44-46]() bridges Python calls to the Rust `VirtualServerHandler` trait.

For usage examples and configuration, see [Python Virtual Servers](#13.3).

---

## Data Flow and Serialization

When a `view_get_data` request is made, the Virtual Server must return data in a format Perspective understands. 

1. **Query Execution**: The handler executes a SQL query (e.g., `SELECT ... FROM view_name LIMIT 100`).
2. **Data Population**: The results are populated into a `VirtualDataSlice`.
3. **Column Builders**: Data is written into type-specific `ColumnBuilder` instances (Boolean, String, Float, etc.) [rust/perspective-client/src/rust/virtual_server/data.rs:40-46]().
4. **Arrow Conversion**: The slice is eventually "frozen" into an **Apache Arrow** `RecordBatch` for high-speed transfer to the Perspective viewer [rust/perspective-client/src/rust/virtual_server/data.rs:30-31]().

**Data Marshalling Entity Map**
```mermaid
graph LR
    subgraph "Python/JS Space"
        H["VirtualServerHandler::view_get_data()"]
        D["VirtualDataCell [rust/perspective-client/src/rust/virtual_server/data.rs]"]
    end

    subgraph "Rust Virtual Server Core"
        B["ColumnBuilder [rust/perspective-client/src/rust/virtual_server/data.rs]"]
        S["VirtualDataSlice [rust/perspective-client/src/rust/virtual_server/data.rs]"]
        A["RecordBatch (Arrow)"]
    end

    H --> D
    D -- "write_to()" --> B
    B --> S
    S -- "StreamWriter" --> A
```
Sources: [rust/perspective-client/src/rust/virtual_server/data.rs:40-46](), [rust/perspective-client/src/rust/virtual_server/data.rs:83-92](), [rust/perspective-client/src/rust/virtual_server/data.rs:114-126]()

---

## Features and Limitations

Virtual Servers can opt-in to specific Perspective features by implementing `get_features` [rust/perspective-client/src/rust/virtual_server/handler.rs:36-37]().

| Feature | Description | Supported by SQL Model |
| :--- | :--- | :--- |
| `group_by` | Pivot rows (aggregations) | Yes [rust/perspective-python/perspective/virtual_servers/duckdb.py:177]() |
| `split_by` | Pivot columns | Yes [rust/perspective-python/perspective/virtual_servers/duckdb.py:178]() |
| `sort` | Server-side sorting | Yes [rust/perspective-python/perspective/virtual_servers/duckdb.py:179]() |
| `expressions` | Computed columns | Yes [rust/perspective-python/perspective/virtual_servers/duckdb.py:180]() |
| `filter_ops` | Supported comparison operators | Customizable [rust/perspective-python/perspective/virtual_servers/duckdb.py:183-190]() |

Sources: [rust/perspective-python/perspective/virtual_servers/duckdb.py:175-190](), [rust/perspective-python/perspective/virtual_servers/clickhouse.py:132-166]()

---

