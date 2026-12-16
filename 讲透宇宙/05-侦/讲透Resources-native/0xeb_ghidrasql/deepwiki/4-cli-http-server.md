<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/ghidrasql · page 4 CLI & HTTP Server · fetched 2026-11-16 -->

# CLI & HTTP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/main.cpp](src/cli/main.cpp)
- [src/lib/src/http.cpp](src/lib/src/http.cpp)

</details>



GhidraSQL provides two primary interfaces for interacting with Ghidra data: a versatile **Command-Line Interface (CLI)** and an embedded **HTTP REST API**. These interfaces share a common backend driven by the `QueryEngine`, allowing users to perform complex analysis either manually via a terminal or programmatically through web services.

### Interface Architecture

The system is designed to be flexible in how it connects to Ghidra. The CLI can either launch a headless Ghidra instance or connect to an existing one, while the HTTP server exposes the `QueryEngine` to external tools like AI agents or web dashboards.

#### System Interface Map
The following diagram illustrates how the user-facing components in `main.cpp` and `http.cpp` interact with the core library and the `LibGhidraHost` extension.

```mermaid
graph TD
    subgraph "User Space"
        CLI["ghidrasql binary"]
        WebClient["HTTP Client / AI Agent"]
    end

    subgraph "Interface Layer (src/cli, src/lib/src/http.cpp)"
        REPL["REPL / Interactive Mode"]
        REST["HttpServer (cpp-httplib)"]
    end

    subgraph "Code Entity Space"
        QE["ghidrasql::QueryEngine"]
        SH["libghidra::HeadlessHost"]
        LC["libghidra::HttpRpcClient"]
    end

    CLI --> REPL
    CLI --> REST
    WebClient -- "POST /query" --> REST
    
    REPL -- "executes" --> QE
    REST -- "query_fn" --> QE
    
    QE -- "requests data" --> LC
    REPL -- "manages lifecycle" --> SH
    SH -- "spawns" --> LC
```
**Sources:** [src/cli/main.cpp:47-91](), [src/lib/src/http.cpp:105-139](), [src/lib/src/http.cpp:65-98]()

---

### Command-Line Interface (CLI)

The `ghidrasql` binary is the entry point for most users. It supports two distinct operational modes:

1.  **Headless Mode:** Uses `--ghidra <path>` to locate a Ghidra installation. It automatically manages the lifecycle of a background Ghidra process using `libghidra::HeadlessHost` [src/cli/main.cpp:58-59]().
2.  **Connect Mode:** Uses `--url <url>` to connect to an already running `LibGhidraHost` instance (e.g., inside the Ghidra GUI or a remote server) [src/cli/main.cpp:57]().

The CLI provides an **Interactive REPL** (Read-Eval-Print Loop) with support for multi-line SQL, output formatting (Table or JSON), and special dot-commands for session management.

| Feature | Description | Flags |
| :--- | :--- | :--- |
| **Execution** | Run a single query or a whole `.sql` file. | `-q`, `--query`, `-f`, `--file` |
| **Analysis** | Toggle auto-analysis of imported binaries. | `--analyze`, `--no-analyze` |
| **Persistence** | Control if changes are saved to the Ghidra project. | `--shutdown <save\|discard\|none>` |
| **Formatting** | Switch between human-readable tables and machine-readable JSON. | `--format <table\|json>` |

For a full reference of all flags and REPL commands, see [Command-Line Interface](#4.1).

**Sources:** [src/cli/main.cpp:154-190](), [src/cli/main.cpp:47-84]()

---

### HTTP REST API

GhidraSQL includes an embedded HTTP server (based on `cpp-httplib`) that allows external applications to query Ghidra via a RESTful interface. This is particularly useful for AI agents or custom visualization tools that cannot link directly against C++ libraries.

The server is started via the `--http` flag [src/cli/main.cpp:170](). It provides endpoints for executing SQL, checking system health, and managing the Ghidra backend state.

#### Request/Response Flow
The diagram below shows how an HTTP request is processed through the `HttpServer` and mapped to the `QueryEngine`.

```mermaid
sequenceDiagram
    participant C as External Client
    participant H as ghidrasql::HttpServer
    participant Q as ghidrasql::QueryEngine
    participant S as ghidrasql::Source

    C->>H: POST /query (SQL Body)
    Note over H: active_queries.fetch_add(1)
    H->>Q: execute_query(sql)
    Q->>S: read_rows() / write_rows()
    S-->>Q: Data Results
    Q-->>H: QueryResult object
    H->>H: query_result_to_json()
    Note over H: active_queries.fetch_sub(1)
    H-->>C: JSON Response
```
**Sources:** [src/lib/src/http.cpp:130-140](), [src/lib/src/http.cpp:19-37](), [src/lib/src/http.cpp:169-180]()

#### Key Endpoints
*   `POST /query`: The primary endpoint for executing one or more SQL statements [src/lib/src/http.cpp:73]().
*   `GET /health/deep`: A readiness probe that monitors the `active_queries_` counter and `latest_query_started_at_ms_` to detect if the Ghidra backend is wedged [src/lib/src/http.cpp:169-180]().
*   `GET /status`: Returns server and Ghidra program metadata [src/lib/src/http.cpp:74]().

For detailed documentation on JSON schemas and endpoint behavior, see [HTTP REST API](#4.2).

**Sources:** [src/lib/src/http.cpp:65-98](), [src/lib/src/http.cpp:105-150]()

---

