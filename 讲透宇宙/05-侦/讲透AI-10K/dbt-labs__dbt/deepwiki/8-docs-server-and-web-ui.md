<!-- source: DeepWiki mcp.deepwiki.com · repo dbt-labs/dbt · page 8 Docs Server and Web UI · fetched 2026-11-19 -->

# Docs Server and Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-docs-server/Cargo.toml](crates/dbt-docs-server/Cargo.toml)
- [crates/dbt-docs-server/src/export/bootstrap.rs](crates/dbt-docs-server/src/export/bootstrap.rs)
- [crates/dbt-docs-server/src/export/bootstrap_tests.rs](crates/dbt-docs-server/src/export/bootstrap_tests.rs)
- [crates/dbt-docs-server/src/export/export_tests.rs](crates/dbt-docs-server/src/export/export_tests.rs)
- [crates/dbt-docs-server/src/lib.rs](crates/dbt-docs-server/src/lib.rs)
- [crates/dbt-docs-server/src/server.rs](crates/dbt-docs-server/src/server.rs)
- [crates/dbt-docs-server/web/dist/assets/bootstrap-D0eomn9D.js](crates/dbt-docs-server/web/dist/assets/bootstrap-D0eomn9D.js)

</details>



This section provides a high-level overview of the Docs Server and Web User Interface components of dbt. It covers the architecture and responsibilities of the Rust-based docs server (`dbt-docs-server`) that serves a static site generated from parquet artifacts, as well as the React/Vite single-page application (SPA) frontend included in the distribution. The server and frontend together provide the documentation visualization and exploration experience for dbt projects.

The design emphasizes a static site model where the heavy lifting of querying the dbt artifacts happens client-side, with the server serving static files for the site and its parquet data. This parent page links to child pages that cover backend server implementation and frontend architecture in detail.

---

## Overview

The docs feature is powered by the `dbt-docs-server` crate, implemented in Rust, and complemented by a React/Vite frontend located in the `web/` directory.

- The **docs server** serves a static site built from parquet artifact files produced by dbt's `--write-index` compilation. It can serve either a generated site directory or an embedded SPA bundle baked into the binary at compile time (for example, the committed build from `web/dist/`).
- The **SPA frontend** performs all data querying and filtering in the browser itself using DuckDB-WASM to read parquet files accessed over HTTP. There is no REST API or server-side querying — all intelligence is client-side.
- The server injects build-time bootstrap data (`window.__DBT_DOCS__`) with metadata about the export environment, including dbt version, telemetry consent, distribution type, and the data directory path.
- The server can be launched with `dbt docs serve` and runs asynchronously on Tokio, handling shutdown gracefully.

The architecture supports deployment workflows with Docker and integration in dbt CLI tools.

### Diagram: High-Level Docs Server and Web UI Architecture

```mermaid
graph LR
  subgraph Backend Server - crates/dbt-docs-server
    DS[Docs Server (Rust)]
    Bootstrap[SiteBootstrap (build-time bootstrap payload)]
    StaticFiles[Static assets & parquet files]
  end

  subgraph Frontend Web UI - web/
    SPA[dbt docs SPA (React / Vite)]
    ClientQuery[Queries parquet with DuckDB-WASM]
    BootstrapJS["window.__DBT_DOCS__ bootstrap"]
  end

  DS -->|Serves| StaticFiles
  DS -->|Injects bootstrap| Bootstrap
  Bootstrap --> SPA
  StaticFiles -->|Fetched by browser| ClientQuery
  SPA --> ClientQuery
```

Sources:  
- `crates/dbt-docs-server/src/lib.rs:1-18`  
- `crates/dbt-docs-server/src/server.rs:14-81`  
- `crates/dbt-docs-server/src/export/bootstrap.rs:1-130`  

---

## Docs Server Backend

The docs server, implemented in Rust (`dbt-docs-server` crate), primarily serves static assets comprising the SPA bundle, the parquet data files (information schema), and an embedded bootstrap payload with build metadata. It intentionally has no API; all querying and logic previously performed server-side are now executed client-side via DuckDB-WASM in the browser.

- The main entrypoint is the async function `run_with_args`, which takes server arguments and providers and initializes the application state, including locating the `info_schema` data directory.  
- The server runs on Tokio's async runtime and uses the Axum web framework to set up routes and static file serving fallback.  
- It supports serving a site generated dynamically into a directory (`site_dir`), which overrides the embedded SPA bundle.  
- Graceful shutdown is handled through OS signals, bounded by a grace period (default 25 seconds).  
- The server attempts to auto-open a browser window on startup unless disabled.  
- Key modules include state handling (`AppState`), providers abstraction, and assets serving.

### Diagram: Docs Server Runtime Flow

```mermaid
flowchart TD
  A[run_with_args(args, providers)] --> B[resolve_info_schema_dir(args)]
  B --> C[Create AppState (shared Arc)]
  C --> D[serve(args, state)]
  D --> E[Create Axum Router (empty routes, static fallback)]
  E --> F{args.site_dir?}
  F -->|Yes| G[Serve site_dir files with bootstrap injection]
  F -->|No| H[Serve embedded SPA assets and data]
  G & H --> I[Bind TcpListener to host:port]
  I --> J[Log startup, optionally open browser]
  J --> K[Serve request loop with graceful shutdown]
```

Sources:  
- `crates/dbt-docs-server/src/server.rs:19-81`  

---

## Web Frontend Architecture

The frontend is a React single-page application built with Vite, committed in `web/dist/` as a static asset bundle embedded optionally into the server binary.

- The SPA fetches parquet files (e.g., `dbt.models.parquet`) directly via HTTP and uses DuckDB-WASM to query them entirely in the browser. The SPA page does not require any further network requests beyond fetching static files.  
- The app initializes using bootstrap data in the global object `window.__DBT_DOCS__`, injected server-side into `index.html`. This bootstrap carries metadata such as the data directory path, dbt version, and telemetry consent flags.  
- This architecture allows for full-featured interactive docs with lineage graphs, search, and detailed node views without any backend API.  
- The build uses the Rust embed feature to optionally embed the frontend assets into the binary, facilitating distribution without external dependencies.  
- The SPA components and routing, search, and visualizations are explained in the child page [Web Frontend Architecture](#8.2).

### Diagram: From Site Generation to Browser Querying

```mermaid
sequenceDiagram
  participant Exporter as Export Site (Rust)
  participant Server as Docs Server (Rust)
  participant Browser as User Browser (SPA)

  Exporter->>Exporter: Generate parquet artifacts (info_schema)
  Exporter->>Exporter: Generate static site + inject bootstrap
  Exporter->>Server: Provide site_dir or embed SPA bundle
  Server->>Browser: Serve static files + index.html with <script> bootstrap
  Browser->>Browser: Init SPA (React/Vite)
  Browser->>Parquet: Fetch parquet files via HTTP
  Browser->>DuckDB-WASM: Query parquet data
  Browser->>Browser: Render docs (lineage, details, search)
```

Sources:  
- `crates/dbt-docs-server/src/lib.rs:1-37`  
- `crates/dbt-docs-server/src/export/bootstrap.rs:1-130`  
- `crates/dbt-docs-server/src/export/bootstrap_tests.rs` (for bootstrap injection details)  

---

## Interrelation of Components

The docs server and frontend are designed as complementary parts:

- The **Rust server** is minimal and static-serving only, focusing on delivering the SPA and parquet data files reliably. It relies on `Providers` traits for any backend integration, but never performs queries or analysis itself.  
- The **frontend SPA** runs entirely client-side, querying parquet artifacts with DuckDB-WASM, thereby decoupling the docs UI from backend complexity and enabling rich interactivity.  
- The **export process** (`export_site`) handles transforming internal parquet artifacts and generating the site directory, including injecting bootstrap data for runtime configuration on the browser.  
- If a generated site directory (`site_dir`) is provided, the docs server serves it with priority; otherwise, it falls back on the embedded SPA bundle.

This separation allows independent development and deployment of backend and frontend, with smooth integration via filesystem artifacts.

### Diagram: Mapping Logical Concepts to Code Entities

```mermaid
classDiagram
  class DocsServeArgs {
    +Option<PathBuf> site_dir
    +String host
    +u16 port
    +bool no_open
  }
  class AppState {
    +data_dir: PathBuf
    +providers: Providers
  }
  class Providers {
    <<trait>>
  }
  class SiteBootstrap {
    +fn script_tag() -> String
    +fn inject(html: &str) -> String
  }
  class Router {
    +Axum router for HTTP serving
  }

  DocsServeArgs --> AppState: Used in
  AppState --> Providers: Holds
  AppState --> Router: State passed to
  SiteBootstrap --> index.html: Injects bootstrap script
  Router --> StaticFiles: Serves SPA and parquet files
```

Sources:  
- `crates/dbt-docs-server/src/lib.rs:22-72`  
- `crates/dbt-docs-server/src/server.rs:14-81`  
- `crates/dbt-docs-server/src/export/bootstrap.rs:36-130`  

---

For deep dives into the detailed Rust server implementation, configuration, routes, and deployment, see [Docs Server Backend](#8.1).

For an in-depth look at the frontend web application structure, routing, search, lineage visualization, and build system, see [Web Frontend Architecture](#8.2).

---

# Summary

- The docs server is a static file server embedded within the dbt CLI toolchain, built in Rust using Axum.
- It serves a static React/Vite SPA bundle and parquet artifacts that the SPA loads and queries in-browser.
- Bootstrap metadata is injected at site export time to configure runtime behavior.
- There is no backend API; all queries happen client-side using DuckDB-WASM.
- The architecture cleanly separates server concerns from the SPA client logic.
- Child pages cover backend server and frontend architecture specifics.

---

# References to source code excerpts

- Docs server main and graceful shutdown: `crates/dbt-docs-server/src/server.rs:14-81`  
- Docs server args, providers, and exports: `crates/dbt-docs-server/src/lib.rs:22-73`  
- Bootstrap payload design and injection: `crates/dbt-docs-server/src/export/bootstrap.rs:1-130`  
- Bootstrap injection tests and payload shape: `crates/dbt-docs-server/src/export/bootstrap_tests.rs`  

---

---

