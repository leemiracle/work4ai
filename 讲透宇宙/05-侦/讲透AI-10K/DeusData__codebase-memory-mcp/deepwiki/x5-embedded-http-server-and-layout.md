<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page Embedded HTTP Server and Layout · fetched 2026-11-19 -->

# Embedded HTTP Server and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ui/config.c](src/ui/config.c)
- [src/ui/http_server.c](src/ui/http_server.c)
- [src/ui/http_server.h](src/ui/http_server.h)
- [src/ui/httpd.c](src/ui/httpd.c)
- [src/ui/httpd.h](src/ui/httpd.h)
- [src/ui/layout3d.c](src/ui/layout3d.c)
- [tests/test_httpd.c](tests/test_httpd.c)
- [tests/test_ui.c](tests/test_ui.c)

</details>



This page documents the embedded HTTP server and 3D graph layout subsystem within the **codebase-memory-mcp** project. It covers the native C backend components under `src/ui/`, including:

- Mongoose-based HTTP server transport implemented in `httpd.c`
- Endpoint routing and handler logic in `http_server.c`
- JSON-RPC bridge over the `/rpc` endpoint utilizing `cbm_mcp_server_t`
- Force-directed 3D graph layout implemented in `layout3d.c`
- UI configuration persistence via `ui/config.c`
- Support for OpenTelemetry (OTLP) trace ingestion for performance insights

These components combine to provide a performant embedded visualization UI for the MCP knowledge graph, accessible locally via a web frontend served by the server.

---

## 1. Overview and Purpose

The embedded HTTP server serves the graph visualization UI frontend and backend endpoints locally on `127.0.0.1:<port>`. It runs in a dedicated background pthread, isolated from the MCP indexing daemon and main CLI. This design provides a separate read-only SQLite connection to the knowledge graph database for consistent, low-latency queries.

Key responsibilities of the embedded HTTP server subsystem include:

- Serving embedded static assets (HTML, JS, CSS) compiled into the binary
- Dispatching JSON-RPC requests on `/rpc` over HTTP POST for MCP queries and mutations
- Implementing REST-style API endpoints under `/api/` to support UI interactions like layout data, browsing, and indexing control
- Enforcing strict HTTP/1.1 localhost-only transport security (CORS, origin checking)
- Managing HTTP request parsing and response serialization with Mongoose-style custom server in `httpd.c`
- Connecting with the watcher and daemon for project lifecycle events and index scheduling
- Loading and persisting UI configuration such as enabled status and listening port
- Computing and serving force-directed 3D graph layout data for clean visual cluster separation and node positioning

The 3D layout engine first arranges nodes into structural clusters on a ring, assigns call-depth-based `z`-coordinates, and then applies a local optimization via a ForceAtlas2-inspired simulation with anchor springs. This produces visually coherent and navigable graph layouts with minimal overlaps.

---

## 2. HTTP Server Transport: `httpd.c`

The file `src/ui/httpd.c` implements a first-party HTTP/1.1 server transport stack that is designed with strict constraints tailored for the MCP graph UI:

- **Single-threaded sequential request handling**: The listener processes one request at a time. This simplifies synchronization and state management.
- **Localhost-only binding**: The server binds exclusively to `127.0.0.1`, ensuring local access only.
- **Strict HTTP/1.1 compliance**: Only CRLF line endings accepted, no keep-alive connections (Connection: close only).
- **Limited header and body sizes**: Caps request line + headers to 16 KB, body size to 1 MB.
- **Rejects unsupported features**: e.g., chunked Transfer-Encoding is rejected.
- **Explicit Content-Length headers**: Used to delimit requests and responses to detect end-of-message cleanly.

The server's core data structures are:

- `cbm_httpd_t`: The listener/socket state
- `cbm_http_conn_t`: Represents a single accepted connection

Main functions include:

- `cbm_httpd_listen(int port)`: Starts listening on requested port (`0` for ephemeral port)
- `cbm_httpd_accept()`: Accepts new connections with an optional timeout
- `cbm_httpd_read_request()`: Parses a full HTTP request head and body, fills `cbm_http_req_t`
- `cbm_http_replyf()` and `cbm_http_reply_buf()`: Send formatted or binary-safe HTTP responses
- `cbm_httpd_close()`: Gracefully close the listener

The transport uses non-blocking sockets with platform-specific abstractions, timeouts, and race-free interrupt handling for shutdown.

**Security:**

- CORS and origin headers are validated in `http_server.c`
- Only requests from `http://127.0.0.1:<port>` and `http://localhost:<port>` allowed origins
- Preflight `OPTIONS /rpc` handled to support Vite dev server in frontend development
- Strict path matching and rejection of invalid percent encoding or embedded NUL characters ensures safe routing

---

## 3. HTTP Server Routing & Logic: `http_server.c`

`src/ui/http_server.c` builds upon the transport to implement request routing and endpoint logic for the UI server.

### Key responsibilities

- **Serve static embedded assets:**
  - `GET /` returns embedded `index.html`
  - `GET /assets/...` serves embedded JS/CSS files compiled into the binary
- **JSON-RPC over `POST /rpc`:**
  - Uses its own read-only `cbm_mcp_server_t` instance with a separate SQLite WAL reader connection
  - Handles MCP JSON-RPC requests for queries and mutations
- **UI backend API endpoints under `/api/`:**
  - e.g., `/api/layout`, `/api/index`, `/api/browse`, returning JSON responses to support UI actions
- **OPTIONS preflight handlers for CORS**
- **404 fallback for unknown routes**

### HTTP server runs in a background pthread

- Runs an event loop calling `cbm_httpd_accept()` on the listener socket
- Processes each request sequentially, dispatching handlers according to method & path
- Uses static buffers safely due to single-threaded handling per connection

### CORS Handling

To ensure security and only allow requests from UI origins, CORS headers are dynamically set per request by validating the `Origin` header matches the expected `127.0.0.1` or `localhost` with the bound port.

### UI Configuration Endpoint

The handler at `/api/config` returns UI configuration including:

- Language preference (inferred from `Accept-Language` header or pinned in config)
- UI version string
- Upstream issue reporting URL (hardcoded backend response for security audit compliance)

This config is loaded from `~/.cache/codebase-memory-mcp/config.json` by `ui/config.c`.

---

## 4. UI Configuration Persistence: `config.c`

The UI server's persistent configuration is managed in `src/ui/config.c`. It provides an API to load and save immutable UI settings stored as a JSON file:

#### Config file: `~/.cache/codebase-memory-mcp/config.json`

Format example:
```json
{
  "ui_enabled": false,
  "ui_port": 9749
}
```

### Main functions

- `cbm_ui_config_load(cbm_ui_config_t *cfg)`

  Loads the config from disk. If the file is not present or corrupted JSON, returns defaults:
  - `ui_enabled` default: `false`
  - `ui_port` default: `9749`

  The UI enables itself automatically if embedded frontend assets exist.

- `cbm_ui_config_save(const cbm_ui_config_t *cfg)`

  Atomically writes JSON config to disk with temp file replacement to avoid partial writes.

### Platform differences

- Windows uses Windows API for file reading/writing with Unicode support
- POSIX platforms use standard libc file I/O

### Thread Safety / Atomicity

The saving implementation ensures atomic replacement of the config file to prevent race conditions between reading and writing.

---

## 5. 3D Graph Layout Engine: `layout3d.c`

The 3D layout engine produces spatial coordinates for the graph visualization nodes to support the UI frontend in representing large graphs clearly.

### Strategy Summary

The layout process has three consecutive phases:

```mermaid
flowchart TD
    A["Place nodes on ring by directory cluster key"]
    B["Assign z from call depth (entry points at top, callees at depth below)"]
    C["Run local ForceAtlas2-inspired optimization with anchor springs"]

    A --> B --> C
```

1. **Ring placement by cluster key**:

    - Nodes are categorized by directory cluster key (a structural grouping).
    - Placed around a ring evenly for clean cluster separation.

2. **Z-coordinate by call depth**:

    - Assigns a vertical stack dimension based on the call depth (distance from entry point).
    - Entry points appear on top layers, callees deeper below.

3. **Local force-directed refinement**:

    - Uses a ForceAtlas2-like algorithm with gentle local repulsion and attraction.
    - Strong anchor springs pull nodes near their initial positions for stability.
    - This untangles overlaps and produces smooth visuals while preserving structure.

### Dead Code and Entry Point Flags

- Nodes carry flags for entry points, test status, export status, and routing info parsed from JSON per-node properties.
- E.g., `is_entry`, `is_test`, `is_route`

### Visual Attributes

- Nodes are colored using a stellar spectrum based on their degree in the graph (number of edges), from "red dwarfs" (low degree) to "blue giants" (mega-hubs).
- Node size depends on its label type (Project, Package, File, Method, etc.)

### Limits and Performance

- The layout is constrained by environmental variables such as `CBM_UI_MAX_RENDER_NODES`.
- Caps are in place to prevent excessive memory and CPU on very large graphs.
- Layout uses Barnes-Hut octrees and chunks large node sets for degree calculation and force computation.

---

## 6. Data Flow Diagram: HTTP Server Components and Interactions

```mermaid
graph TD
    subgraph "Embedded HTTP Server"
        direction TB
        HTTPD["httpd.c \n HTTP/1.1 Transport Layer"]
        HTTPC["http_server.c \n Routing + Endpoint Handlers"]
        JSONRPC["JSON-RPC Bridge /rpc\n(cbm_mcp_server_t)"]
        UIConfig["UI Config\n(ui/config.c)"]
        Layout3D["3D Graph Layout\n(layout3d.c)"]
    end

    subgraph "External"
        Frontend["React/Three.js UI Frontend"]
        Daemon["Coordination Daemon\n(watcher/IPC)"]
        GraphDB["SQLite Knowledge Graph\n(WAL read-only connection)"]
    end

    Frontend -->|HTTP| HTTPD
    HTTPD --> HTTPC
    HTTPC --> JSONRPC
    JSONRPC --> GraphDB
    HTTPC --> UIConfig
    HTTPC --> Layout3D
    Daemon -->|Control & Indexing| HTTPC
```

- The HTTP transport (`httpd.c`) accepts raw requests from the UI frontend.
- `http_server.c` parses & routes requests, serves embedded assets, and directs JSON-RPC and REST API calls.
- JSON-RPC requests are serviced by `cbm_mcp_server_t` with read-only SQLite snapshot.
- UI config settings are loaded/saved via `ui/config.c`.
- The 3D layout engine computes graph node coordinates dynamically or on request.
- The frontend is React/Three.js, accessing data over these endpoints.
- Coordination daemon manages indexing lifecycle and synchronization with the watcher.

Sources: `src/ui/httpd.c`, `src/ui/http_server.c`, `src/ui/config.c`, `src/ui/layout3d.c`, `src/ui/http_server.h`

---

## 7. Interaction Model: Client to Server Endpoint Example

```mermaid
sequenceDiagram
    participant UI as Browser/UI Frontend
    participant HTTP as Embedded HTTP Server
    participant JSONRPC as JSON-RPC Handler
    participant DB as SQLite Read-only DB

    UI->>HTTP: GET / (index.html)
    HTTP-->>UI: Serve embedded index.html

    UI->>HTTP: POST /rpc (JSON-RPC request)
    HTTP->>JSONRPC: Dispatch JSON-RPC command (search_graph, query_graph, etc)
    JSONRPC->>DB: Query SQLite knowledge graph
    DB-->>JSONRPC: Return result
    JSONRPC-->>HTTP: Respond JSON-RPC result
    HTTP-->>UI: JSON-RPC response

    UI->>HTTP: GET /api/layout?... 
    HTTP->>Layout3D: Compute 3D node positions
    Layout3D-->>HTTP: Return layout JSON
    HTTP-->>UI: JSON layout data
```

- Frontend loads static assets directly from the server.
- Data queries and mutations happen via JSON-RPC over `/rpc`.
- Specialized UI support endpoints (like layout) communicate via JSON REST calls.
- All responses encapsulate CORS headers protecting localhost origin.

Sources: `src/ui/http_server.c`, `src/ui/layout3d.c`

---

## 8. OTLP Trace Ingestion Support (Brief Overview)

The embedded HTTP server also supports OpenTelemetry Protocol (OTLP) trace ingestion to collect performance and usage telemetry.

- Trace ingestion enables detailed internal tracing analysis within the MCP graph UI.
- Although not detailed extensively in this page, the server integrates OTLP ingestion hooks to accept spans over HTTP and process them into the knowledge graph.

This feature helps in impact analysis and tracing components across indexed repositories.

Source: `src/ui/http_server.c`

---

# Summary Tables

| Component               | Description                                                          | Key Functions / Files                                  |
|------------------------|----------------------------------------------------------------------|-------------------------------------------------------|
| HTTP Transport          | Single-threaded HTTP/1.1 server with strict localhost binding and parsing | `src/ui/httpd.c`, `cbm_httpd_listen()`, `cbm_httpd_read_request()` |
| HTTP Routing & Handlers | Route paths, serve embedded assets, implement `/rpc` JSON-RPC bridge | `src/ui/http_server.c`, dispatchers for GET, POST, OPTIONS |
| JSON-RPC Bridge        | Dispatches JSON-RPC requests to MCP server read-only instance          | `cbm_mcp_server_t`, JSON parsing and dispatch in `http_server.c` |
| UI Config Persistence  | Load and save UI config JSON with atomic file replacement              | `src/ui/config.c`, `cbm_ui_config_load()`, `cbm_ui_config_save()` |
| 3D Graph Layout Engine | Force-directed layout with initial ring cluster + call-depth layering  | `src/ui/layout3d.c`, `parse_node_flags()`, `stellar_color()` |
| OTLP Trace Ingestion   | Accept tracing spans over HTTP for analysis                            | Integrated in `src/ui/http_server.c`                   |

---

# Conclusion

The embedded HTTP server and graph layout system provide the backbone for the interactive 3D codebase visualization UI in **codebase-memory-mcp**. The design ensures robust security and performance by strictly controlling local HTTP transport, efficient JSON-RPC query execution, and carefully computed visual layout. Persistent UI configuration guarantees reproducible startup behavior. Combined with OTLP trace ingestion, the subsystem aids developers in understanding large code repositories through structural graphs rendered in 3D.

---

# References and Sources

- `src/ui/http_server.c:1-181`  
- `src/ui/httpd.c:1-214`  
- `src/ui/httpd.h:1-148`  
- `src/ui/http_server.h:1-109`  
- `src/ui/config.c:1-219`  
- `src/ui/layout3d.c:1-196`  
- `tests/test_ui.c:1-226` (for additional UI config tests)  
- `tests/test_httpd.c:1-198` (for HTTP server integration tests)

---

