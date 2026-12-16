<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · page 5 Internal Architecture · fetched 2026-11-19 -->

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [docs/llms.txt](docs/llms.txt)
- [docs/robots.txt](docs/robots.txt)
- [docs/sitemap.xml](docs/sitemap.xml)
- [pkg/npm/README.md](pkg/npm/README.md)

</details>



This page provides a high-level overview of the internal architecture of the **codebase-memory-mcp** project. It introduces the core subsystems, describes how they interact, and links to child pages for detailed technical documentation of each major component. The content targets contributors and advanced users who want to understand the internal structure and the flow inside the system.

---

## Major Subsystems

**codebase-memory-mcp** is a native C application designed for extreme performance and portability. It implements a Model Context Protocol (MCP) server to index source code repositories into a persistent knowledge graph, enabling AI code assistants to answer complex structural queries with minimal token usage. The architecture tightly integrates low-level memory management, fast parsing with Tree-sitter, a multi-pass indexing pipeline, a sophisticated SQLite graph store, and optional user-facing components like a 3D graph UI and a background coordination daemon.

| Layer | Directory | Key Types / Files | Description |
|---|---|---|---|
| **Application Entry** | `src/main.c` | `main()` | Starts the program, parses CLI arguments, configures memory, handles signals, forks workers, and sets startup locks. |
| **MCP Server** | `src/mcp/` | `cbm_mcp_server_t` | Implements JSON-RPC 2.0 over stdio, manages tool registration and dispatch, sessions, and cancellation. |
| **Parsing Engine** | `internal/cbm/` | `cbm_extract_file()` | Tree-sitter bindings with per-language specs, extracting AST nodes and definitions for 162 languages. |
| **Indexing Pipeline** | `src/pipeline/` | `cbm_pipeline_run()` | Multi-pass indexing system with file discovery, entity extraction, call resolution, semantic passes, and incremental updates. |
| **Graph Store** | `src/store/` | `cbm_store_t` | SQLite backend using WAL mode, transactions, and custom extensions for indexing, search, and Cypher query execution. |
| **File Watcher** | `src/watcher/` | `cbm_watcher_t` | Monitors repository changes via Git, FSNotify, and directory modification times; triggers incremental re-indexing. |
| **Session & Auto-Index** | `src/mcp/` | `cbm_mcp_server_evict_idle()` | Auto-detects project roots, manages sessions, tracks index status, and evicts idle project stores for memory efficiency. |
| **Graph Visualization UI** | `src/ui/` | `cbm_ui_server_start()` | Embedded HTTP server serving React/Three.js 3D graph UI with force-directed layout and JSON-RPC bridge. |
| **Foundation Layer** | `src/foundation/` | `cbm_alloc_init()` and others | Cross-cutting utilities for platform abstraction, threading, memory allocators, hashing, file/path handling, and git context. |

Sources: [src/main.c:1-16](), [src/mcp/mcp.c:1-200](), [internal/cbm/cbm.c:1-130](), [src/pipeline/pipeline.c:1-50](), [src/store/store.c:110-160](), [src/watcher/watcher.c:1-30]().

---

## Component Wiring Diagram

This diagram bridges the natural language system names to their main code entities and the data/control flow between them.

### Runtime Component Graph (Code Entity Space)

```mermaid
graph TD
    subgraph "Application Entry (src/main.c)"
        A["main()"]
        A -->|"cbm_alloc_init()"| MEM["mimalloc allocator (foundation/mem.h)"]
        A -->|"dispatch CLI commands" | CLI["cli handlers (src/cli/cli.c)"]
        A -->|"cbm_mcp_server_run()"| MCP["cbm_mcp_server_t (src/mcp/mcp.c)"]
    end

    subgraph "MCP Server & Tools (src/mcp/)"
        MCP -->|"dispatch request" | TOOL["tool_dispatch_table (tools mapping)"]
        TOOL -->|"index_repository" | PIPE["cbm_pipeline_run() (src/pipeline/pipeline.c)"]
        TOOL -->|"search_graph, query_graph" | STORE["cbm_store_t (src/store/store.c)"]
    end

    subgraph "Indexing & Parsing"
        PIPE -->|"extract entities" | EXTRACT["cbm_extract_file() (internal/cbm/cbm.c)"]
        EXTRACT -->|"ts_parser_parse()"| TS["Tree-sitter runtime"]
        EXTRACT -->|"allocate AST nodes" | ARENA["CBMArena (internal/cbm/arena.c)"]
    end

    subgraph "Graph Storage & OS"
        STORE -->|"sqlite3_open_v2()" | DB["SQLite DB file"]
        PIPE -->|"file mmap & timing" | PLATFORM["Platform Abstractions (src/foundation/platform.c)"]
    end

    subgraph "File Watcher & Session Management"
        WATCHER["cbm_watcher_t (src/watcher/watcher.c)"] ---|change events| MCP
        SESSION["Session Management (src/mcp/session.c)"] ---|manage roots & auto-index| MCP
    end

    subgraph "Graph Visualization UI"
        UI["UI Server (src/ui/http_server.c)"] <-- JSON-RPC --> MCP
        UI -->|"React + Three.js Frontend" GRAPHUI["graph-ui/ frontend"]
    end
```

This architecture shows how the process starts in `main()`, sets up memory management and CLI commands, or runs the MCP server which dispatches tools for indexing or querying. The indexing pipeline invokes the parsing engine, which uses Tree-sitter and an AST arena allocator for efficient extraction. The graph store backed by SQLite persists nodes and edges. The watcher triggers incremental re-indexing, the session layer manages indexing lifecycle, and the optional UI server presents a 3D interactive graph UI.

Sources: [src/main.c:1-16](), [src/mcp/mcp.c:100-200](), [src/pipeline/pipeline.c:1-50](), [internal/cbm/cbm.c:1-130](), [src/store/store.c:110-160](), [src/watcher/watcher.c:1-30](), [src/ui/http_server.c:1-50]().

---

## Bridging Natural Language to Code Entities

The following diagrams clarify how natural language system names relate specifically to code types, functions, and files in the codebase-memory-mcp project. These will help contributors locate implementation and understand data flow between modules.

### Mapping "Natural Language Space" to Code Entities (Part 1)

```mermaid
graph TD
    NATURAL["Natural Language Subsystems"]
    APPENTRY["Application Entry Points"]
    MCP_SERV["MCP Server"]
    PARSE["Parsing Engine"]
    PIPELINE["Indexing Pipeline"]
    
    NATURAL --> APPENTRY
    NATURAL --> MCP_SERV
    NATURAL --> PARSE
    NATURAL --> PIPELINE
    
    APPENTRY -->|"main()"| MC_MAIN["src/main.c"]
    MCP_SERV -->|"cbm_mcp_server_t" | MC_SERVER["src/mcp/mcp.c"]
    PARSE -->|"cbm_extract_file()" | PARSE_CBM["internal/cbm/cbm.c"]
    PIPELINE -->|"cbm_pipeline_run()" | PIPE_C["src/pipeline/pipeline.c"]
    
    MC_MAIN -.-> MC_SERVER
    MC_SERVER -.-> PIPE_C
    PIPE_C -.-> PARSE_CBM
```

This diagram maps natural language subsystem names on the left to their canonical code representations on the right, linking layers in the call chain.

### Mapping "Natural Language Space" to Code Entities (Part 2)

```mermaid
graph TD
    GRAPH_STORE["Graph Store"]
    FILE_WATCHER["File Watcher"]
    SESSION_MGMT["Session Management and Auto-Index"]
    UI["Graph Visualization UI"]
    FOUNDATION["Foundation Layer"]
    
    GRAPH_STORE -->|"cbm_store_t" | STORE_C["src/store/store.c"]
    FILE_WATCHER -->|"cbm_watcher_t" | WATCHER_C["src/watcher/watcher.c"]
    SESSION_MGMT -->|"evict_idle" | SESSION_C["src/mcp/mcp.c (session mgmt)"]
    UI -->|"UI HTTP Server + Frontend" | UI_C["src/ui/http_server.c + graph-ui/"]
    FOUNDATION -->|"memalloc/hooks/compat" | FOUNDATION_C["src/foundation/"]

    NATURAL2["Natural Language Subsystems"]
    NATURAL2 --> GRAPH_STORE
    NATURAL2 --> FILE_WATCHER
    NATURAL2 --> SESSION_MGMT
    NATURAL2 --> UI
    NATURAL2 --> FOUNDATION
```

This diagram completes the natural language to code mapping for storage, watcher, UI, session, and foundation components.

Sources: [src/main.c](), [src/mcp/mcp.c](), [internal/cbm/cbm.c](), [src/pipeline/pipeline.c](), [src/store/store.c](), [src/watcher/watcher.c](), [src/ui/http_server.c](), [src/foundation/mem.c]().

---

## Summary of Internal Subsystems

### Application Entry Points

The application's start-up phase implemented in `src/main.c` handles routing commands, setting resource limits, signal handling, security checks, and starting server or CLI operations. It sets memory limits via `cbm_alloc_init` using the mimalloc allocator for efficient memory use. Worker processes are forked as needed, and startup locks ensure singleton patterns to avoid race conditions.

For complete details, see [Application Entry Points](#5.1).

Sources: [src/main.c:1-16](), [src/main.c:102-200]().

### MCP Server

The MCP server, in `src/mcp/mcp.c`, implements the JSON-RPC 2.0 protocol over standard IO, supporting 17 tools accessible by clients. It registers tools in a dispatch table, manages client sessions and timeouts, and handles JSON parsing with `yyjson`. It abstracts querying the graph store and indexing requests, enforcing per-session cancellation and concurrency.

For in-depth coverage, see [MCP Server](#5.2).

Sources: [src/mcp/mcp.c:1-200]().

### Parsing Engine

The core parsing engine integrates Tree-sitter parsers wrapped with efficient memory arenas. Language specifications in `internal/cbm/lang_specs.c` declare AST node mappings and extraction rules for 162 languages. The main API `cbm_extract_file` produces `CBMFileResult` containing discovered code entities and constructs partial ASTs with scoped definitions and references.

For details, see [Parsing Engine](#5.3).

Sources: [internal/cbm/cbm.c:1-130](), [internal/cbm/lang_specs.c](), [internal/cbm/extract_*.c]().

### Indexing Pipeline

The multi-pass indexing pipeline in `src/pipeline/` orchestrates several transformation stages over source files, including discovery (gitignore and user config), entity extraction, call resolution using symbol registries and suffix matching, semantic enrichment passes (usages, implements, throws, cross-service links), and memory management. It incorporates incremental delta processing based on file hashes and inbound edge preservation.

For full pipeline and pass-level details, see [Indexing Pipeline](#5.4).

Sources: [src/pipeline/pipeline.c](), [src/pipeline/pass_*.c]().

### Graph Store

The SQLite-based graph store in `src/store/` offers persistent storage with WAL for concurrency. It implements tables for nodes, edges, projects, and file hashes with careful indexing and FTS5 full-text search enhanced by custom SQL functions for camelCase splitting and relevance boosting. The store provides a Cypher query engine for complex graph traversals and supports backup and restore operations.

For schema and query internals, see [Graph Store](#5.5).

Sources: [src/store/store.c:110-160](), [src/store/store.h](), [src/cypher/cypher.c]().

### File Watcher

Implemented in `src/watcher/watcher.c`, the watcher monitors repositories for changes using layered strategies: Git diffs, FSNotify events, and directory modification time polling. It adapts polling frequency based on activity and triggers incremental pipeline runs via non-blocking concurrency to keep indexes updated without blocking client operations.

For watcher internals, see [File Watcher](#5.7).

Sources: [src/watcher/watcher.c]().

### Session Management and Auto-Index

This subsystem manages indexing sessions, discovers project roots (MCP roots, current working directory fallbacks), resolves workspace overlays, and triggers auto-index decisions. It tracks index status and implements idle store eviction to conserve resources. Configuration integration ensures proper project and agent settings are respected.

For full behavior, see [Session Management and Auto-Index](#5.8).

Sources: [src/mcp/mcp.c:100-110](), [src/mcp/mcp.c:80-90]().

### Graph Visualization UI

The optional UI subsystem provides a 3D graph exploration interface. It embeds an HTTP server implemented with Mongoose (`src/ui/http_server.c`) serving a React and Three.js frontend (`graph-ui/`). The UI supports JSON-RPC proxying for queries and layout computation via a force-directed 3D algorithm. OTLP trace ingestion is also integrated.

For UI design details, see [Graph Visualization UI](#5.9).

Sources: [src/ui/http_server.c](), [graph-ui/](), [src/main.c:70-80]().

### Foundation Layer

Cross-cutting utilities in `src/foundation/` provide platform abstraction for system calls, memory allocators, hash tables, dynamic arrays, threading, string manipulation, SHA-256 hashing, file and path manipulation, and git context support. This layer ensures portability and consistent behavior across supported platforms: macOS, Linux, and Windows.

For utility functions and abstractions, see [Foundation Layer](#5.10).

Sources: [src/foundation/mem.c](), [src/foundation/platform.c](), [src/foundation/hash.c]().

---

This overview outlines the key architectural building blocks of **codebase-memory-mcp**. In-depth technical information and module-specific designs are available in the linked child pages for contributors and maintainers.

For detailed technical documentation, navigate to:

- [Application Entry Points](#5.1)
- [MCP Server](#5.2)
- [Parsing Engine](#5.3)
- [Indexing Pipeline](#5.4)
- [Graph Store](#5.5)
- [Coordination Daemon](#5.6)
- [File Watcher](#5.7)
- [Session Management and Auto-Index](#5.8)
- [Graph Visualization UI](#5.9)
- [Foundation Layer](#5.10)

---

**Sources:**  
[src/main.c:1-16](), [src/mcp/mcp.c:1-200](), [internal/cbm/cbm.c:1-130](), [src/pipeline/pipeline.c:1-50](), [src/store/store.c:110-160](), [src/watcher/watcher.c:1-30](), [src/ui/http_server.c:1-50](), [src/foundation/mem.c](), [src/foundation/platform.c]()

---

