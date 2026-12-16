<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · page 12 Examples and Documentation · fetched 2026-11-19 -->

# Examples and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/md/FAQ.md](docs/md/FAQ.md)
- [docs/md/SUMMARY.md](docs/md/SUMMARY.md)
- [docs/md/explanation/view/config/windows.md](docs/md/explanation/view/config/windows.md)
- [docs/md/explanation/virtual_servers.md](docs/md/explanation/virtual_servers.md)
- [docs/md/how_to/python/virtual_server.md](docs/md/how_to/python/virtual_server.md)
- [docs/md/how_to/python/virtual_server/custom.md](docs/md/how_to/python/virtual_server/custom.md)
- [docs/md/how_to/python/virtual_server/postgres.md](docs/md/how_to/python/virtual_server/postgres.md)
- [examples/esbuild-remote/package.json](examples/esbuild-remote/package.json)
- [examples/python-postgres-virtual/index.html](examples/python-postgres-virtual/index.html)
- [examples/python-postgres-virtual/package.json](examples/python-postgres-virtual/package.json)
- [examples/python-postgres-virtual/server.py](examples/python-postgres-virtual/server.py)
- [examples/react-example/package.json](examples/react-example/package.json)

</details>



This page documents the example applications and documentation infrastructure in the Perspective repository. Examples demonstrate integration patterns and usage scenarios, while the documentation system provides comprehensive API references and user guides.

For information about building and testing the repository, see [Build and CI/CD](#10). For development workflow and tooling, see [Development Workflow](#4.4).

---

## Purpose and Scope

The Perspective repository includes two primary systems for user education:

1.  **Example Applications** (`examples/` directory) - Working demonstrations of various integration patterns, deployment modes, and feature usage.
2.  **Documentation Site** (`docs/` directory) - Docusaurus-based static site with API documentation, user guides, and interactive demos.

This page covers the structure, purpose, and maintenance of both systems.

---

## Example Applications Overview

The repository contains multiple example applications demonstrating different use cases and integration patterns. These are located in the `examples/` directory and configured as pnpm workspace members. Each example is a self-contained application with its own `package.json` and build configuration.

### Workspace Configuration and Dependencies
Examples use the workspace protocol (`workspace:`) to reference local Perspective packages such as `@perspective-dev/client`, `@perspective-dev/viewer`, and plugins. This ensures that examples always run against the current version of the code in the monorepo.

```mermaid
graph LR
    subgraph "Example App [examples/react-example]"
        Pkg["package.json"]
        Build["build.js"]
    end

    subgraph "Monorepo Packages"
        Client["@perspective-dev/client"]
        Viewer["@perspective-dev/viewer"]
        React["@perspective-dev/react"]
    end

    Pkg -- "workspace:" --> Client
    Pkg -- "workspace:" --> Viewer
    Pkg -- "workspace:" --> React
    Build -- "esbuild" --> Dist["dist/index.js"]
```

**Sources:** [examples/react-example/package.json:13-18](), [examples/esbuild-remote/package.json:11-15]()

---

## Integration Patterns in Examples

The `examples/` directory showcases specific architectural patterns:

*   **Remote Streaming**: The `esbuild-remote` example demonstrates a client and server streaming data via Apache Arrow over WebSockets [examples/esbuild-remote/package.json:5-7]().
*   **Framework Integration**: The `react-example` shows how to use `@perspective-dev/react` and initialize the WASM environment [examples/react-example/package.json:5-18]().
*   **Virtual Servers**: Examples like `python-postgres-virtual` demonstrate connecting the viewer to a backend database (PostgreSQL) where queries are executed natively rather than in Perspective's engine [examples/python-postgres-virtual/package.json:5-8]().

### Virtual Server Example Architecture
The following diagram maps the Python-based virtual server example to its code components.

```mermaid
graph TD
    subgraph "Client [examples/python-postgres-virtual/index.html]"
        WebC["perspective-viewer"]
        ClientJS["perspective.js"]
    end

    subgraph "Server [examples/python-postgres-virtual/server.py]"
        Tornado["PerspectiveTornadoHandler"]
        VS["PostgresVirtualServer"]
        DB["psycopg / PostgreSQL"]
    end

    ClientJS -- "WebSocket (ws://...)" --> Tornado
    Tornado -- "handle_request" --> VS
    VS -- "SQL Query" --> DB
```

**Sources:** [examples/python-postgres-virtual/server.py:89-111](), [examples/python-postgres-virtual/index.html:15-27]()

---

## Documentation Site

The documentation site is built with Docusaurus and organized in the `docs/md` directory. The structure is defined by `SUMMARY.md`, which categorizes content into Concepts, Language-specific guides (JS, Python, Rust), and API References.

### Documentation Content Organization
The site covers core engine concepts like `Table` and `View`, as well as advanced features like `Join` and `Virtual Servers`.

| Section | Key Files / Topics |
| :--- | :--- |
| **Concepts** | Data Architecture, `Table` operations, `View` querying [docs/md/SUMMARY.md:7-30]() |
| **JavaScript** | Bundler integration (Vite/Webpack), WebWorkers, React component [docs/md/SUMMARY.md:33-53]() |
| **Python** | Pandas/Polars integration, `PerspectiveWidget`, Tornado/Starlette handlers [docs/md/SUMMARY.md:57-71]() |
| **Virtual Servers** | DuckDB, ClickHouse, PostgreSQL, and Custom implementations [docs/md/SUMMARY.md:49-52](), [docs/md/how_to/python/virtual_server.md:1-22]() |

**Sources:** [docs/md/SUMMARY.md:1-87](), [docs/md/FAQ.md:1-118]()

---

## API Documentation Generation

Perspective generates comprehensive API documentation from source code across multiple languages.

*   **TypeScript/JS**: Generated for `@perspective-dev/client` and `@perspective-dev/viewer`.
*   **Python**: Documented via docstrings and integrated into the site, covering `Table`, `View`, and `VirtualServerHandler` [docs/md/how_to/python/virtual_server/custom.md:13-64]().
*   **Rust**: Documentation for the underlying crates is typically managed via `cargo doc`.

### Documentation as Code
The project uses its own configuration types to drive documentation. For example, the `get_features()` method in virtual servers serves as a form of self-documentation for what a backend supports (e.g., `group_by`, `split_by`, `filter_ops`) [docs/md/explanation/virtual_servers.md:71-85]().

**Sources:** [docs/md/api_reference.md:1-3](), [docs/md/how_to/python/virtual_server/custom.md:24-37]()

---

## Contributing to Documentation

Contributors are expected to maintain the `docs/md` directory. For FAQ updates, common issues like Python installation failures on specific platforms or bundler-specific WASM loading issues are documented in `FAQ.md`.

**Sources:** [docs/md/FAQ.md:5-29](), [docs/md/FAQ.md:64-75]()

For more details, see the child pages:
*   [Example Applications](#12.1) — Details on blocks, webpack, and server integration patterns.
*   [Documentation Site](#12.2) — Docusaurus structure, plugins, and contribution workflows.
*   [API Documentation Generation](#12.3) — Technical details on how TypeScript, Python, and Rust docs are built.

---

