# Page: Overview

# Overview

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



`codebase-memory-mcp` is a high-performance, native C Model Context Protocol (MCP) server that indexes source code repositories into a **persistent SQLite knowledge graph**. This knowledge graph represents code entities such as functions, classes, modules, call chains, HTTP routes, cross-service links, and infrastructure resources. By exposing 17 MCP tools via a streaming JSON-RPC 2.0 protocol, it empowers AI coding assistants to perform complex structural queries with sub-millisecond latency and token usage approximately 120× lower than traditional file-by-file grep-based exploration.

---

## What It Is

Delivered as a single static native executable for macOS, Linux, and Windows, `codebase-memory-mcp` requires no external dependencies, language runtimes, or configuration to start indexing [README.md:16-18]().

The core MCP server implementation (`cbm_mcp_server_t`) resides in `src/mcp/mcp.c`. It manages JSON-RPC 2.0 message parsing, tool registration, session management, and dispatches structural query requests from AI clients such as Claude Code, Cursor, and VS Code via standard I/O streams [src/mcp/mcp.c:1-219]().

The project uses embedded Tree-sitter grammars for high-fidelity AST parsing of 158 programming languages, compiled directly into the binary [README.md:34-35](). A custom Hybrid LSP semantic type resolution layer enhances this parsing with context-aware typing for nine language families (Python, TypeScript/JavaScript/JSX/TSX, PHP, C#, Go, C/C++, Java, Kotlin, Rust), implemented entirely in C for speed and portability [README.md:19-20](), [docs/index.html:58-59]().

---

## The Problem It Solves

Typical AI coding assistants explore a codebase by sequentially reading and searching source files, leading to:

- High latency and costly round-trips to external tools or file systems.
- Massive token consumption limiting prompt context (approx. 412K tokens for 5 structural queries).
- Loss of semantic, structural, and cross-service relationships in the code.

`codebase-memory-mcp` replaces this with a persistent graph of rich structural and semantic information accessible via MCP tools. This approach enables:

| Aspect              | Traditional File-by-file Search | `codebase-memory-mcp`          |
|---------------------|--------------------------------|-------------------------------|
| **Token Usage**      | ~412,000 tokens (5 queries)    | ~3,400 tokens (5 queries)      |
| **Query Latency**    | Multiple seconds or more        | Sub-millisecond responses     |
| **Analysis Quality** | Line-based regex/text search    | AST + Hybrid LSP semantic graph |

This drastically improves the precision, speed, and efficiency of AI-assisted structural code exploration [README.md:20-22, 35-36](), [docs/index.html:15-16]().

---

## Key Capabilities

- **Extreme Indexing Performance:**  
  Indexes large repositories efficiently, e.g., the Linux kernel (28M lines, 75K files) in 3 minutes, using a RAM-first multi-pass pipeline with LZ4 compression and in-memory SQLite [README.md:16-18, 32-33]().

- **Broad Language Support:**  
  Native support for 158 languages with vendored Tree-sitter grammars compiled into the binary for zero-install usage [README.md:34-35]().

- **Hybrid LSP Semantic Type Resolution:**  
  Lightweight, C-based partial type resolution for improving semantic understanding and query accuracy across major languages [README.md:19-20]().

- **Rich Cross-Service and Infra Linking:**  
  Detects and maps HTTP routes, gRPC, GraphQL, tRPC, pub/sub channels, and infrastructure-as-code (Dockerfiles, Kubernetes manifests, Kustomize overlays) as graph nodes and edges [README.md:38-39]().

- **Local Semantic Vector Search:**  
  Integrated natural-language semantic code search using bundled nomic-embed-code embeddings (768-dimensional) compiled into the executable; fully local with no API key requirement [docs/index.html:60]().

- **Incremental Re-indexing and Auto-syncing:**  
  Background three-tier watcher monitors filesystem and git changes, driving incremental re-indexing for real-time graph freshness [src/mcp/mcp.c:54]().

- **17 MCP Tools for Code Intelligence:**  
  Including structural/semantic search, graph queries (Cypher), call path tracing, impact analysis, Architecture Decision Record (ADR) management, and dead code detection [README.md:39-40]().

---

## System Workflow

The system ingests source files, extracts multi-level structural and semantic information using a multi-pass indexing pipeline, and stores the results as nodes and edges in an SQLite graph database (`cbm_store_t`). AI agents query this graph interactively via the MCP protocol.

### Source Code to Knowledge Graph Flow

```mermaid
graph TD
    SourceFiles["Source Files (.go, .py, .c, etc)"] --> FileDiscovery["cbm_discover() (File Discovery)"]
    FileDiscovery --> ASTExtraction["cbm_extract_file() (Tree-sitter AST Extraction)"]
    ASTExtraction --> Pass1["Pass 1: Structure Extraction (Modules, Files, Packages)"]
    Pass1 --> Pass2["Pass 2: Definition Extraction (Functions, Classes)"]
    Pass2 --> Pass3["Pass 3: Call Resolution & Hybrid LSP Type Inference"]
    Pass3 --> Pass4_8["Passes 4-8: Semantic Enrichment, HTTP & Infra Linking"]
    Pass4_8 --> SQLiteDB["cbm_store_t (SQLite Database in WAL mode)"]
```

The type registry (Hybrid LSP) and language specs guide extraction and semantic passes. Semantic edges such as `SEMANTICALLY_RELATED` (vocabulary-mismatch links) and `SIMILAR_TO` (near-clone detection) are added during enrichment phases [README.md:16-20](), [src/mcp/mcp.c:45-60]().

---

## Request Lifecycle: Natural Language to Code Entities

AI agents send natural language or structured tool requests which are parsed and handled by the MCP server. The server translates these into structured graph queries over nodes and edges stored in SQLite.

```mermaid
sequenceDiagram
    participant User as "User (Natural Language)"
    participant Agent as "AI Agent (e.g., Claude Code)"
    participant MCP as "cbm_mcp_server_t (MCP Server)"
    participant Store as "cbm_store_t (SQLite Graph Store)"
    participant SQLite as "SQLite DB (nodes, edges tables)"

    User->>Agent: "Show callers of 'process_payment'"
    Agent->>MCP: "trace_call_path({function_name: 'process_payment'})"
    Note over MCP: MCP server parses JSON-RPC, dispatches\nhandler in `mcp.c`
    MCP->>Store: "Query graph neighbors for callers"
    Store->>SQLite: "SELECT edges JOIN nodes WHERE target='process_payment'"
    SQLite-->>Store: "Callers list"
    Store-->>MCP: "Structured response"
    MCP-->>Agent: "JSON-RPC response"
    Agent->>User: "'process_payment' is called by 'checkout_flow' and 'retry_worker'"
```

This design enables rapid, precise queries, enhancing AI coding agents' capabilities dramatically compared to text-based search [src/mcp/mcp.c:1-219](), [src/store/store.c:108-149]().

---

## Natural Language Space to Code Entity Space Bridge

The following diagram shows the journey from informal user queries through AI clients to precise code entities in the knowledge graph, emphasizing key system components and code entities:

```mermaid
graph LR
  NL["Natural Language Space (User Queries)"]
  Agent["AI Client (e.g., Claude Code)"]
  MCP["MCP Server (`cbm_mcp_server_t` in `mcp.c`)"]
  Tool["MCP Tools (e.g., `search_graph`, `trace_call_path`)"]
  Store["SQLite Graph Store (`cbm_store_t` in `store.c`)"]
  Nodes["Graph Nodes (`cbm_node_t` structs)"]
  Edges["Graph Edges (`cbm_edge_t` structs)"]

  NL --> Agent
  Agent --> MCP
  MCP --> Tool
  Tool --> Store
  Store --> Nodes
  Store --> Edges
```

The `cbm_mcp_server_t` implements JSON-RPC dispatch to various MCP tools which query `cbm_store_t`, housing the persistent graph in SQLite tables. Nodes represent code entities like functions, classes, files; edges represent relations such as `CALLS`, `IMPORTS`, `HTTP_CALLS`, and semantic links [src/mcp/mcp.c:1-219](), [src/store/store.h:29-49]().

---

## Navigation

This page provides a high-level introduction. To delve deeper, consult the following child pages:

- **[Architecture Overview](#1.1)**  
  Details the single binary design implementing the MCP server, coordination daemon, indexing pipeline phases, SQLite graph store internals, watcher, and embedded 3D graph visualization UI, and their interactions.

- **[Key Concepts](#1.2)**  
  Explains the foundational domain concepts: projects, graph nodes and edges, labels and edge types, qualified names (QNs), the graph schema, and how structural and semantic knowledge is modeled.

For usage and setup, see **[Getting Started](#2)** and its child pages.

---

**References**

- MCP server implementation and tool dispatch: [src/mcp/mcp.c:1-219]()  
- SQLite graph store APIs and schema basics: [src/store/store.h:1-63]()  
- Project README and documentation: [README.md:1-40](), [docs/index.html:1-86]()  

Sources: [README.md:1-40](), [src/mcp/mcp.c:1-219](), [src/store/store.h:1-63](), [docs/index.html:1-86]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [docs/llms.txt](docs/llms.txt)
- [docs/robots.txt](docs/robots.txt)
- [docs/sitemap.xml](docs/sitemap.xml)
- [internal/cbm/extract_dbt.c](internal/cbm/extract_dbt.c)
- [pkg/npm/README.md](pkg/npm/README.md)
- [src/daemon/daemon.c](src/daemon/daemon.c)
- [src/daemon/daemon.h](src/daemon/daemon.h)
- [src/daemon/frontend.c](src/daemon/frontend.c)
- [src/daemon/frontend.h](src/daemon/frontend.h)
- [src/daemon/runtime.c](src/daemon/runtime.c)
- [src/daemon/runtime.h](src/daemon/runtime.h)
- [src/foundation/constants.h](src/foundation/constants.h)
- [src/mcp/mcp.c](src/mcp/mcp.c)
- [src/store/store.c](src/store/store.c)
- [src/store/store.h](src/store/store.h)
- [tests/test_daemon_frontend.c](tests/test_daemon_frontend.c)
- [tests/test_daemon_runtime.c](tests/test_daemon_runtime.c)
- [tests/test_index_supervisor.c](tests/test_index_supervisor.c)
- [tests/test_mcp.c](tests/test_mcp.c)
- [tests/test_store_arch.c](tests/test_store_arch.c)
- [tests/test_store_nodes.c](tests/test_store_nodes.c)
- [tests/test_store_search.c](tests/test_store_search.c)
- [tests/test_vmem.c](tests/test_vmem.c)
- [tests/test_worker_pool.c](tests/test_worker_pool.c)

</details>



**Scope**: This page describes how the major subsystems of `codebase-memory-mcp` fit together: the MCP server, multi-pass indexing pipeline, tree-sitter parsing engine (via C bindings), SQLite graph store, and file watcher. It covers component relationships and the data flow from source files to a queryable graph.

The system is architected as a **single static C binary** that implements the Model Context Protocol (MCP) server specification. It bridges AI coding assistants and a persistent knowledge graph for codebases, enabling sub-millisecond structural queries and reducing token usage dramatically compared to file-by-file exploration.

Sources: [README.md:1-20]()

---

## Package Layout

Each major subsystem lives in its own directory within `src/`, primarily implemented in C with a clean separation of concerns:

| Path           | Primary Types / Functions                        | Role                                                                                              |
|----------------|-------------------------------------------------|--------------------------------------------------------------------------------------------------|
| `src/mcp/`     | `cbm_jsonrpc_request_t`, `cbm_mcp_server_new()`, `cbm_mcp_handle_tool()` | Implements the MCP server: JSON-RPC 2.0 over stdio, dispatching 14 graph query tools.             |
| `src/store/`   | `cbm_store_t`, `cbm_node_t`, `cbm_edge_t`       | SQLite graph store with schema management, FTS5 full-text search, BFS traversal, and Cypher engine. |
| `src/pipeline/`| `cbm_pipeline_t`, multi-pass indexing functions | Multi-pass indexing pipeline: discovery, extraction, resolution, semantic enrichment, community detection. |
| `src/cli/`     | `cbm_install_editor_mcp()`, `cbm_detect_agents()`| CLI commands for installation, agent detection, updates, and config management.                    |
| `src/watcher/` | `cbm_watcher_t`, `cbm_watcher_run()`            | Background file and Git watcher thread triggering incremental reindexing.                        |
| `src/ui/`      | `cbm_http_server_t`, HTTP UI server functions    | Optional embedded Mongoose HTTP server offering 3D graph visualization UI.                       |
| `src/foundation/` | Core utilities and cross-platform abstractions | Memory management, logging, threading.                                                           |

Sources: [src/mcp/mcp.c:43-63](), [src/store/store.c:108-147](), [src/store/store.h:1-50](), [src/mcp/mcp.h:129-155]()

---

## Component Architecture

The entire system runs as a **single static C binary** process implementing the MCP server protocol for external clients over stdio. It maintains project SQLite databases backing the persistent knowledge graph, runs an advanced multi-pass pipeline for indexing and extraction, watches for file changes to automatically reindex incrementally, and optionally serves a 3D graph UI over HTTP.

### System Architecture Diagram — Natural Language Bridged to Code Entities

```mermaid
graph TB
    subgraph "AIClientsLayer"
        ClaudeCode["Claude Code (AI agent)"]
        CodexCLI["Codex CLI"]
        CursorVSCode["Cursor / VS Code"]
        OtherClients["Zed / Windsurf / Gemini / Antigravity / KiloCode / Kiro"]
    end

    subgraph "codebase-memory-mcp (SingleStaticCBinary)"
        MainC["src/main.c\nsignal_handler(), main()"]
        MCPServerC["src/mcp/mcp.c\ncbm_mcp_server_run() - JSON-RPC 2.0 dispatch"]

        subgraph "CoreSubsystems"
            PipelineC["src/pipeline/pipeline.c\ncbm_pipeline_run() - indexing pipeline"]
            StoreC["src/store/store.c\ncbm_store_t - SQLite graph store"]
            WatcherC["src/watcher/watcher.c\ncbm_watcher_run() - file/Git watcher"]
            UIC["src/ui/http_server.c\ncbm_http_server_run() - HTTP 3D graph UI"]
        end
    end

    subgraph "DataLayer"
        SQLiteDB["SQLite DB files\nprojects.db, nodes, edges, nodes_fts"]
        SourceCodeFS["Source Code Files on Disk"]
    end

    ClaudeCode -->|"JSON-RPC 2.0 (stdio)"| MCPServerC
    CodexCLI -->|"JSON-RPC 2.0 (stdio)"| MCPServerC
    CursorVSCode -->|"JSON-RPC 2.0 (stdio)"| MCPServerC
    OtherClients -->|"JSON-RPC 2.0 (stdio)"| MCPServerC

    MCPServerC -->|"tool dispatch calls"| PipelineC
    MCPServerC -->|"graph queries"| StoreC
    MainC -->|"spawn thread"| WatcherC
    MainC -->|"spawn thread (optional UI)"| UIC

    PipelineC -->|"upsert nodes & edges"| StoreC
    StoreC --> SQLiteDB
    WatcherC -->|"detects changes, triggers reindex"| PipelineC
    SourceCodeFS --> PipelineC
```

Sources: [src/mcp/mcp.c:43-63](), [src/main.c:102-110](), [src/store/store.c:108-147](), [src/watcher/watcher.c:1-50](), [src/ui/http_server.c:1-40]()

---

### Component Interaction Diagram — Code Entity Focused

```mermaid
graph LR
    MainC["src/main.c"]
    MCP["cbm_mcp_server_t - MCP server instance"]
    Pipeline["cbm_pipeline_t - multi-pass indexing pipeline"]
    Store["cbm_store_t - SQLite graph store instance"]
    Watcher["cbm_watcher_t - watcher thread"]
    HttpServer["cbm_http_server_t - 3D graph UI HTTP server"]

    MainC -->|"cbm_mcp_server_run() - start MCP server"| MCP
    MainC -->|"cbm_watcher_run() - start watcher thread"| Watcher
    MainC -->|"cbm_http_server_run() - start UI thread"| HttpServer

    MCP -->|"tool dispatch calls trigger"| Pipeline
    MCP -->|"open DB with cbm_store_open_path()"| Store
    Pipeline -->|"cbm_store_upsert_node()/insert_edge()"| Store
    Watcher -->|"on file changes triggers"| Pipeline
```

**Key notes:**

- MCP server runs a single-threaded event loop reading JSON-RPC 2.0 requests on stdio, parsing with `yyjson` ([src/mcp/mcp.c:4-6](), [src/mcp/mcp.c:145-191]()).
- Handles JSON-RPC request id strings for better interoperability, includes error handling and response formatting ([src/mcp/mcp.c:174-182](), [src/mcp/mcp.c:208-220]()).
- The multi-pass pipeline executes indexing, parsing, and semantic analysis steps asynchronously off the MCP main loop ([src/mcp/mcp.c:49-51]()).
- SQLite databases operate in WAL mode allowing concurrent reads during writes, using prepared statement caching for performance ([src/store/store.c:29-32](), [src/store/store.c:197-212]()).
- Watcher thread polls file system and Git repository for changes, triggering incremental reindexing runs ([src/mcp/mcp.c:53]()).
- Optional embedded 3D graph visualization UI served by Mongoose HTTP server runs concurrently, exposing the graph interactively ([src/mcp/mcp.c:59-60]()).
- Signal handlers enable graceful shutdown, cancelling indexing and closing resources cleanly ([src/main.c:103-104](), [src/main.c:165-173]()).

Sources: [src/mcp/mcp.c:4-10](), [src/mcp/mcp.c:145-220](), [src/store/store.c:29-32](), [src/store/store.c:197-212](), [src/main.c:103-104](), [src/main.c:165-173]()

---

## Data Flow: From Source Files to Queryable Knowledge Graph

The core flow transforms source code files on disk into a richly indexed knowledge graph stored in SQLite.

### Data Flow Diagram — Natural Language Names Bridging to Code Entities

```mermaid
graph TD
    SourceFiles["Source code files on disk (File System)"]

    subgraph "Pipeline Orchestration (src/pipeline/pipeline.c)"
        Discover["cbm_discover_files() - applies .gitignore and .cbmignore"]
        Incremental["Incremental indexing\nchecks file hashes and modification time"]

        subgraph "Extraction Passes"
            Pass1["Pass 1: Structure Extraction\nFiles, Modules, Packages (pass_structure.c)"]
            Pass2["Pass 2: Definitions Extraction\nAST parse, Functions, Classes, Methods (pass_definitions.c)"]
            Pass3["Pass 3: Resolution\nCall graph, imports, HTTP route detection (pass_calls.c)"]
            Semantics["Passes 4-8: Semantic Enrichment\nType refs, usages, decorators, implements (pass_semantic.c, pass_usages.c)"]
            HTTPLinks["HTTP Routing and Infrastructure Links\npass_route_nodes.c, pass_infrascan.c, pass_k8s.c"]
            Community["Community Detection\nLouvain clustering, MEMBER_OF edges (pass_githistory.c)"]
        end
    end

    Store["SQLite DB via cbm_store_t\nnodes, edges, projects, file_hashes"]
    SQLiteDB["projects.db SQLite file (WAL mode)"]

    SourceFiles --> Discover
    Discover --> Incremental
    Incremental --> Pass1
    Pass1 --> Pass2
    Pass2 --> Pass3
    Pass3 --> Semantics
    Semantics --> HTTPLinks
    HTTPLinks --> Community
    Community -.->|"cbm_store_upsert_node(), cbm_store_insert_edge()"| Store
    Store --> SQLiteDB
```

**Data flow details:**

- File discovery filters source files based on `.gitignore` and `.cbmignore` rules ([src/pipeline/pipeline.c:28](), [src/discover/discover.h:1-10]()).
- Incremental logic compares file SHA256 and timestamps against stored values in `file_hashes` to skip reprocessing unchanged files ([src/pipeline/pipeline_incremental.c:133-202](), [src/store/store.h:56-62]()).
- Pass 1 extracts file and module structure, establishing hierarchical nodes for files and packages ([src/pipeline/pipeline.c:10](), [tests/test_pipeline.c:226-241]()).
- Pass 2 parses source files with Tree-sitter via C bindings and extracts definitions: `Function`, `Class`, `Method`, `Interface`, `Enum`, `Variable` nodes ([src/pipeline/pipeline.c:11](), [src/pipeline/pass_definitions.c:1-10]()).
- Pass 3 resolves imports, calls, HTTP routes, and builds edges between nodes representing relationships ([src/pipeline/pipeline.c:12](), [src/pipeline/pass_calls.c:1-10]()).
- Semantic passes 4 through 8 enrich the graph with additional edges such as type references, usages, implements, decorators, and throws ([src/pipeline/pipeline.c:13](), [src/pipeline/pass_semantic.c:1-10](), [src/pipeline/pass_usages.c:1-10]()).
- HTTP routing detection and infrastructure scanning parse embedded URLs, Docker, Kubernetes manifests, and environment variables linking cross-service calls ([src/pipeline/pipeline.c:14](), [src/pipeline/pipeline_internal.h:39-44]()).
- Louvain clustering algorithm groups nodes into communities, facilitating architectural insights and `MEMBER_OF` edge insertions ([src/pipeline/pipeline.c:15](), [tests/test_store_arch.c:18-19]()).
- Nodes and edges are upserted into the SQLite store, persistently recording the knowledge graph ([src/store/store.c:114-137]()).

Sources: [src/pipeline/pipeline.c:10-15](), [src/pipeline/pipeline_incremental.c:133-202](), [src/pipeline/pipeline_internal.h:39-44](), [src/pipeline/pass_calls.c:1-10](), [src/pipeline/pass_definitions.c:1-10](), [src/pipeline/pass_semantic.c:1-10](), [src/pipeline/pass_usages.c:1-10](), [src/store/store.c:114-137](), [src/store/store.h:56-62](), [src/discover/discover.h:1-10](), [tests/test_pipeline.c:226-241](), [tests/test_store_arch.c:18-19]()

---

## Internal MCP Server Implementation

The MCP server lives in `src/mcp/mcp.c`. It listens on stdio for JSON-RPC 2.0 requests from AI clients and responds with tool results.

### MCP Server Details

- Implements a high-performance single-threaded JSON-RPC 2.0 over stdio server using `yyjson` for parsing and building JSON ([src/mcp/mcp.c:4-6](), [src/mcp/mcp.c:90]()).
- Handles 14 distinct MCP tools (e.g., `index_repository`, `search_graph`, `query_graph`, `trace_call_path`, `manage_adr`) exposing graph query and analysis capabilities ([src/mcp/mcp.h:5]()).
- Manages JSON-RPC request parsing robustly, including support for numeric and string request IDs for compatibility with clients like Claude Desktop ([src/mcp/mcp.c:174-182]()).
- Formats JSON-RPC responses and errors according to spec, serializing JSON with embedded error or result objects ([src/mcp/mcp.c:208-220]()).
- Dispatches incoming requests to appropriate handlers invoking pipeline indexing or queries against the SQLite graph store ([src/mcp/mcp_internal.h:66]()).
- Uses a single-threaded event loop reading JSON lines, parsing requests, dispatching tools, sending synchronous responses ([src/mcp/mcp.c:5]()).
- Implements idle store eviction logic to close cached project SQLite connections after inactivity, optimizing memory usage ([src/mcp/mcp.c:108-110]()).

Sources: [src/mcp/mcp.c:4-10](), [src/mcp/mcp.c:90](), [src/mcp/mcp.c:108-220](), [src/mcp/mcp.h:5](), [src/mcp/mcp_internal.h:66]()

---

## SQLite Graph Store

The SQLite graph store module is the core persistent storage, implemented in `src/store/store.c`. It encapsulates all DB access behind an opaque interface `cbm_store_t`.

### Store Schema Highlights

- **projects** table: stores metadata about each indexed project including name, root path, and last indexed timestamp ([src/store/store.h:50-54]()).
- **nodes** table: graph nodes with labels such as `Function`, `Class`, `Method`, `Module`, `File`, `Route`, etc. Each node has a qualified name (QN), file path, and source line range ([src/store/store.h:29-39]()).
- **edges** table: graph edges represent relationships like `CALLS`, `IMPORTS`, `HTTP_CALLS`, `SIMILAR_TO` (clone detection), `SEMANTICALLY_RELATED` (semantic links) ([src/store/store.h:41-48]()).
- **file_hashes** table: records file content checksums and timestamps to enable incremental indexing skipping unchanged files ([src/store/store.h:56-62]()).
- **nodes_fts**: FTS5 virtual table enabling very fast full-text regex searches on node names and QNs.
- Custom SQLite function `cbm_camel_split` helps optimize camelCase tokenization in search queries.

### Key Store Features

- Database always opens in Write-Ahead Logging (WAL) mode allowing concurrent read and write transactions ([src/store/store.c:29-32]()).
- Prepared SQL statements are cached inside the `cbm_store_t` object for efficient repeated query execution ([src/store/store.c:113-147](), [src/store/store.c:197-212]()).
- BFS graph traversal, Cypher query engine, advanced filtering, and relevance scoring support complex graph operations ([src/store/store.h:117-174]()).
- Upsert semantics based on qualified name for nodes and composite keys for edges, ensuring data consistency and atomic update patterns ([src/store/store.c:114-127]()).

Sources: [src/store/store.c:29-212](), [src/store/store.h:29-174]()

---

## Tree-sitter Parsing & Hybrid LSP Engine

For extracting detailed semantic information, the system embeds the Tree-sitter parsers for 162+ languages with semantic enhancement via a lightweight LSP-style resolution engine.

- The core C binding for parsing and extraction lives in `internal/cbm/cbm.c`. It integrates Tree-sitter grammars and provides a unified interface for building definition and call graphs ([internal/cbm/cbm.c:1-184]()).
- Extracts AST nodes corresponding to key graph entities: Functions, Classes, Methods, Interfaces, Enums, Variables, and more ([internal/cbm/cbm.c:121-124]()).
- The Hybrid LSP semantic type inference modules provide strong semantic resolution for language families including: Go, C/C++, TypeScript/JavaScript, Python, PHP, C#, Java, Kotlin, and Rust.
- Supports single-file and cross-file semantic resolution, including language-specific type registries and call resolution confidence scoring ([internal/cbm/cbm.c:82-84](), [internal/cbm/cbm.c:181-184]()).
- Extraction results feed into the pipeline for relational graph construction.

Sources: [README.md:18-19](), [internal/cbm/cbm.c:1-184]()

---

## Summary

`codebase-memory-mcp` is a tightly integrated single static C binary implementing:

- A **MCP JSON-RPC server** over stdio supporting 14 powerful graph query and analysis tools ([src/mcp/mcp.h:5]()).
- A **multi-pass indexing pipeline** based on Tree-sitter AST parsing and hybrid semantic inference ([src/pipeline/pipeline.c:1-15]()).
- A **persistent SQLite knowledge graph** in WAL mode enabling ultra-fast sub-millisecond queries ([src/store/store.c:29-32]()).
- A **background file and Git watcher** that triggers incremental reindexing runs automatically ([src/mcp/mcp.c:53]()).
- Optional **3D graph visualization UI** embedded within the same binary ([src/mcp/mcp.c:59-60]()).
- Native integration and auto-configuration for **45 automatic/conditional client surfaces** ([src/cli/cli.h:129-200]()).

The architecture emphasizes performance, zero dependencies, and seamless integration for AI-driven code exploration workflows.

Sources: [README.md:1-40](), [src/mcp/mcp.c:1-220](), [src/store/store.c:29-212](), [src/mcp/mcp.h:1-155](), [internal/cbm/cbm.c:1-184](), [src/pipeline/pipeline.c:1-15](), [src/cli/cli.h:129-200]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [docs/llms.txt](docs/llms.txt)
- [docs/robots.txt](docs/robots.txt)
- [docs/sitemap.xml](docs/sitemap.xml)
- [internal/cbm/extract_dbt.c](internal/cbm/extract_dbt.c)
- [pkg/npm/README.md](pkg/npm/README.md)
- [src/foundation/constants.h](src/foundation/constants.h)
- [src/mcp/mcp.c](src/mcp/mcp.c)
- [src/store/store.c](src/store/store.c)
- [src/store/store.h](src/store/store.h)
- [tests/test_mcp.c](tests/test_mcp.c)
- [tests/test_store_arch.c](tests/test_store_arch.c)
- [tests/test_store_nodes.c](tests/test_store_nodes.c)
- [tests/test_store_search.c](tests/test_store_search.c)
- [tests/test_vmem.c](tests/test_vmem.c)
- [tests/test_worker_pool.c](tests/test_worker_pool.c)

</details>



This document explains the fundamental data model and concepts underlying `codebase-memory-mcp`. Understanding these concepts is essential for effectively using the MCP tools and interpreting their results.

For a system architecture overview, refer to the [Architecture Overview]() page.

---

## The Knowledge Graph Model

`codebase-memory-mcp` transforms source codebases into **directed property graphs** stored in SQLite. In this graph:

- **Nodes** represent code entities such as functions, classes, files, and modules.
- **Edges** represent relationships between those entities, such as calls, imports, or inheritance.

This graph abstraction enables efficient, sub-millisecond queries, allowing AI coding agents to understand and navigate complex codebases with minimal token usage compared to file-based search.

### Graph as Code Representation

```mermaid
graph LR
    Project["Project Node<br/>'myproject'"]
    Package["Package Node<br/>'services'"]
    File["File Node<br/>'orders.c'"]
    Class["Class Node<br/>'OrderService'"]
    Method["Method Node<br/>'ProcessOrder'"]
    Function["Function Node<br/>'ValidateOrder'"]

    Project -->|"CONTAINS_PACKAGE"| Package
    Package -->|"CONTAINS_FILE"| File
    File -->|"DEFINES"| Class
    Class -->|"DEFINES_METHOD"| Method
    Method -->|"CALLS"| Function
```

### Code to Graph Transformation Example

This diagram depicts a snippet from `src/mcp/mcp.c` converted into graph nodes and edges:

```mermaid
graph TB
    subgraph "C Source Code (src/mcp/mcp.c)"
        Code["[src/mcp/mcp.c:145-191]<br/>int cbm_jsonrpc_parse(...) {<br/>  ...<br/>  yyjson_read(line, ...);<br/>}"]
    end

    subgraph "Graph Nodes"
        N1["File<br/>'src/mcp/mcp.c'"]
        N2["Function<br/>'cbm_jsonrpc_parse'"]
        N3["Function<br/>'yyjson_read'"]
    end

    subgraph "Graph Edges"
        E1["DEFINES"]
        E2["CALLS"]
    end

    Code -.-> N1
    Code -.-> N2
    Code -.-> N3

    N1 --> E1
    E1 --> N2
    N2 --> E2
    E2 --> N3
```

Nodes and edges correspond to database tables and in-memory GraphBuffer structures managing the knowledge graph.

**Sources:** [src/store/store.h:29-49](), [src/mcp/mcp.c:145-191]()

---

## Projects

A **project** corresponds to a top-level codebase or repository and is the unit of indexing and graph persistence.

### Project Properties

- **Name**: Uniquely identifies the project (e.g., `"myproject"`).
- **Root Path**: Absolute file system path to the project root.
- **Indexed Timestamp**: Time of last indexing (ISO 8601 UTC).
- **Database Path**: Location of the persistent SQLite `.db` storing the knowledge graph.

The MCP server manages a per-project cache of open SQLite stores and automatically evicts idle stores after 60 seconds of inactivity to conserve memory [src/mcp/mcp.c:109]().

### Project Database Tables

| Table          | Purpose                          | Key Columns                                |
| -------------- | ------------------------------- | ------------------------------------------|
| `projects`     | Metadata for projects            | `name` (PK), `root_path`, `indexed_at`   |
| `file_hashes`  | File metadata for incremental indexing | `project`, `rel_path`, `sha256`, `mtime_ns`, `size` |
| `nodes`        | Graph nodes/entities             | `id`, `project`, `label`, `qualified_name`, `file_path`, `start_line`, `end_line`, `properties_json` |
| `edges`        | Relationships between nodes      | `id`, `project`, `source_id`, `target_id`, `type`, `properties_json` |

**Sources:** [src/store/store.h:29-62](), [src/store/store.c:214-245](), [src/mcp/mcp.c:109]()

---

## Nodes

Nodes represent code concepts and entities extracted from source files, modeled by the `cbm_node_t` struct.

### Node Structure

| Field            | Type            | Description                                             |
|------------------|-----------------|---------------------------------------------------------|
| `id`             | `int64_t`       | Unique runtime node identifier                           |
| `project`        | `const char *`  | Project name                                            |
| `label`          | `const char *`  | Node type (e.g., `Function`, `Class`, `File`)           |
| `name`           | `const char *`  | Short local name (e.g., function name)                   |
| `qualified_name` | `const char *`  | Fully qualified dotted name (QN)                        |
| `file_path`      | `const char *`  | Relative source file path                                |
| `start_line`     | `int`           | 1-based start line of entity                             |
| `end_line`       | `int`           | 1-based inclusive end line                               |
| `properties_json`| `const char *`  | Additional JSON-encoded metadata (e.g., `body_tokens`, `structural_profile`) |

**Sources:** [src/store/store.h:29-39](), [internal/cbm/extract_defs.c:131-168]()

### Common Node Labels

Typical labels extracted for code entities include:

- `Function`
- `Method`
- `Class`
- `Module`
- `File`
- `Interface`
- `Enum`
- `Macro` (specifically for C/C++ [tests/test_extraction.c:136-166]())
- `Route` (HTTP endpoints detected via `pass_route_nodes.c`)

**Sources:** [tests/test_extraction.c:85-200](), [internal/cbm/extract_defs.c:100-107]()

---

## Edges

Edges encode semantic relationships between nodes, represented by `cbm_edge_t`.

### Common Edge Types

| Edge Type      | Description                                               |
| -------------- | ---------------------------------------------------------|
| `CALLS`        | Function/method A calls function/method B                 |
| `IMPORTS`      | Module/file imports another module/file                    |
| `HTTP_CALLS`   | Routes a client call (e.g., `fetch`) to a target handler  |
| `INHERITS`     | Class or interface inheritance relationship               |
| `DEFINES`      | File or module defines a class, function, or other entity |
| `SIMILAR_TO`   | Semantic similarity edges based on MinHash fingerprints   |
| `MEMBER_OF`    | Node belongs to a community cluster                        |

**Sources:** [src/store/store.h:41-48](), [internal/cbm/extract_calls.c:9-28](), [internal/cbm/extract_imports.c:1-5](), [internal/cbm/extract_defs.c:128-153]()

---

## Qualified Names (QN)

Qualified Names provide a unique global identifier for nodes, enabling unambiguous graph lookups.

### QN Format and Usage

- Expressed as dot-separated strings: `project.path.to.file.EntityName`.
- Example: `codebase-memory-mcp.src.mcp.mcp.cbm_jsonrpc_parse`.
- Computed via `cbm_fqn_compute` during the extraction phase [internal/cbm/extract_unified.c:83-84]() — integrates project, package, file, and symbol names.
- The system supports suffix matching (e.g., `mcp.cbm_jsonrpc_parse`) via `cbm_store_find_nodes_by_qn_suffix` [src/store/store.h:104-106]().

**Sources:** [src/store/store.h:104-106](), [internal/cbm/extract_unified.c:83-84](), [src/store/store.c:116-117]()

---

## Graph Schema

The knowledge graph is organized into hierarchical and semantic layers.

### Structural Hierarchy

```mermaid
graph TD
    Project["Project (Root)"]
    Package["Package"]
    Folder["Folder"]
    File["File (src/mcp/mcp.c)"]
    Module["Module (mcp)"]
    Class["Class (optional)"]
    Function["Function (cbm_jsonrpc_parse)"]

    Project --> "CONTAINS_PACKAGE" --> Package
    Package --> "CONTAINS_FOLDER" --> Folder
    Folder --> "CONTAINS_FILE" --> File
    File --> "DEFINES" --> Module
    Module --> "DEFINES" --> Class
    Class --> "DEFINES_METHOD" --> Function
```

### Cross-Repository Intelligence

The engine detects links connecting multiple repositories in one store, such as a frontend calling a backend API. These are expressed as edges like `CROSS_HTTP_CALLS` [src/pipeline/pass_cross_repo.h:1-5]().

```mermaid
graph LR
    subgraph "Frontend Project"
        F1["Function<br/>'fetchData'"]
        R1["Route<br/>'/api/data'"]
        F1 -->|"HTTP_CALLS"| R1
    end

    subgraph "Backend Project"
        H1["Function<br/>'handleData'"]
        R2["Route<br/>'/api/data'"]
        H1 -->|"HANDLES"| R2
    end

    R1 -.->|"CROSS_HTTP_CALLS"| H1
```

**Sources:** [src/mcp/mcp.c:37, 50](), [src/pipeline/pass_cross_repo.h:1-5]()

---

## Bridging Natural Language and Code Entities

The knowledge graph bridges human-understandable system concepts and code entities through qualified names and edge types.

### Diagram: From Natural Language System Name to Code Entity Lookup

```mermaid
flowchart LR
    NLSystemName["Natural Language<br/>System Name<br/>'JSON RPC Parser'"]
    QN["Qualified Name<br/>'codebase-memory-mcp.src.mcp.mcp.cbm_jsonrpc_parse'"]
    FunctionNode["Function<br/>'cbm_jsonrpc_parse'"]
    FileNode["File<br/>'src/mcp/mcp.c'"]
    CallEdge["Edge<br/>'CALLS'"]
    TargetFunction["Function<br/>'yyjson_read'"]

    NLSystemName -- "Search for Name" --> QN
    QN -- "Lookup in DB" --> FunctionNode
    FileNode -- "DEFINES" --> FunctionNode
    FunctionNode -- "CALLS" --> TargetFunction
```

This diagram illustrates how a natural language query for a system component maps to a qualified name lookup, retrieving the function node and its call edges.

**Sources:** [src/mcp/mcp.c:145-152](), [src/store/store.c:116-119]()

### Diagram: Infrastructure and Code Entity Mapping

This diagram shows how infrastructure endpoints (like HTTP routes) associate with code handlers and language specifications.

```mermaid
graph TB
    subgraph "Natural Language / Network Space"
        HTTPRoute["HTTP Route: 'GET /rpc'"]
    end

    subgraph "Code Entity Space"
        HandlerFunc["Function: cbm_mcp_server_dispatch"]
        SourceFile["File: src/mcp/mcp.c"]
        LanguageSpec["LangSpec: C"]
    end

    HTTPRoute -- "HANDLES" --> HandlerFunc
    HandlerFunc -- "DEFINED_IN" --> SourceFile
    SourceFile -- "PARSED_BY" --> LanguageSpec
```

This mapping supports linking domain-level concepts (e.g., an HTTP route) to the underlying implementation code and its language AST representation.

**Sources:** [internal/cbm/lang_specs.c:21](), [internal/cbm/extract_calls.c:9-28]()

---

## SQLite Storage and Schema

The persistent knowledge graph is stored in SQLite databases configured for high-performance retrieval.

- **WAL Mode**: Enabled for concurrent read/write performance and durability.
- **FTS5**: Full-text search is used via `nodes_fts` virtual table to enable fast name and qualified name pattern matching.
- **Incremental Indexing**: The `file_hashes` table tracks file metadata (`sha256`, `mtime_ns`, `size`) for efficient incremental reindexing.
- **Prepared Statements**: The store caches prepared SQLite statements for operations like node upsert, edge insert, and project CRUD to optimize throughput.

**Sources:** [src/store/store.c:1-80](), [src/store/store.h:29-62](), [src/store/store.h:156-158]()

---

### Sources
- [src/mcp/mcp.c:37-191]()
- [src/pipeline/pass_cross_repo.h:1-5]()
- [src/store/store.h:29-158]()
- [src/store/store.c:1-245]()
- [internal/cbm/extract_defs.c:100-168]()
- [internal/cbm/extract_calls.c:9-28]()
- [internal/cbm/extract_imports.c:1-5]()
- [internal/cbm/extract_unified.c:83-84]()
- [internal/cbm/lang_specs.c:21]()
- [tests/test_extraction.c:85-200]()

---

# Page: Getting Started

# Getting Started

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



This page provides a concise, high-level introduction to setting up and using `codebase-memory-mcp`. It covers the main phases of the initial setup: installation of the native executable, integration with AI coding clients, and the first indexing of your code project. For detailed platform-specific instructions, rich configuration examples, and instructions on your preferred client, please refer to the linked child pages.

The main child pages for step-by-step guidance are:
- [Installation](#2.1) — how to obtain the binary, platform support, installation commands, and package managers.
- [Integrating with AI Clients](#2.2) — configured support for 45 client surfaces including Claude Code, Codex CLI, Cursor, VS Code, and more.
- [First Index and Basic Usage](#2.3) — how to index your first project, index modes, query basics, and interacting via CLI or assistant.

---

## Prerequisites

Make sure your environment meets these requirements before installing:

| Requirement     | Details                                                    | Verification                     |
|-----------------|------------------------------------------------------------|---------------------------------|
| **Supported OS**| Linux (amd64, ARM64), macOS (Intel & Apple Silicon), Windows (amd64) | `uname -a` or PowerShell system info |
| **Disk space**  | ~20 MB for binary plus additional space for index data    | `df -h`                         |
| **Shell**       | POSIX: bash, zsh, fish; PowerShell for Windows            | `$SHELL` environment or PowerShell prompt |
| **AI Clients**  | 45 supported agent surfaces including Claude Code, Zed, Cursor, etc. | N/A                             |

`codebase-memory-mcp` is distributed as a single static binary with no external runtime dependencies. It embeds an SQLite graph database internally, requiring no network connectivity nor API keys during operation [README.md:17-19](). 

---

## Setup Workflow Overview

The initial setup proceeds in three coordinated phases:

1. **Binary Installation**  
   Download and verify the platform-specific static executable and supporting assets. The installer script also adjusts your environment `$PATH` as needed for easy command access.

2. **AI Client Integration**  
   Automatic detection of supported AI coding clients is performed, with documented MCP server registration and lifecycle hook installation customized per client.

3. **First Project Indexing**  
   Build a persistent knowledge graph of your codebase stored locally in SQLite. This unlocks extremely fast structural queries for AI assistants or CLI tools.

These phases are orchestrated transparently via the `install` command, or through platform-appropriate one-line installers (`install.sh` on macOS/Linux, `install.ps1` on Windows).

### High-Level System Entry Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs `install` command or script"]
    end

    subgraph "Code Entity Space"
        Script["install.sh / install.ps1"]
        Main["main.c (command routing)"]
        CBM_CMD_INSTALL["cbm_cmd_install()"]
        DETECT_AGENTS["cbm_detect_agents()"]
    end

    User --> Script
    Script --> Main
    Main --> CBM_CMD_INSTALL
    CBM_CMD_INSTALL --> DETECT_AGENTS
```

*This diagram illustrates the control flow from the user's installation command through the native installation scripts and internal command handlers.*

Sources: [README.md:44-82](), [install.sh:1-221](), [install.ps1:1-180](), [pkg/go/cmd/codebase-memory-mcp/main.go:60-76]()

---

## Phase 1: Binary Setup

The installer securely downloads a verified static binary tailored to your platform architecture and installs it into a local user directory for convenience.

| Platform     | Default Install Location                      | How `$PATH` is updated                         |
|--------------|----------------------------------------------|------------------------------------------------|
| macOS/Linux  | `~/.local/bin`                               | Exporting PATH in supported shell rc files    |
| Windows      | `%LOCALAPPDATA%\Programs\codebase-memory-mcp` | Modifies user environment PATH via PowerShell |

The install script performs platform detection, HTTPS download, SHA-256 checksum verification, and shell-specific environment setup to ensure `codebase-memory-mcp` is in your command path [install.sh:175-210]().

Verify installation success by checking the installed binary version:

```bash
codebase-memory-mcp --version
```

---

## Phase 2: MCP Registration (AI Client Integration)

Following binary installation, the system auto-detects from 45 documented AI client surfaces including Claude Code, Codex CLI, VS Code, Cursor, Zed, and more. The `install` command writes the appropriate MCP server entry points into client config files and installs lifecycle hooks safely restricting permissions [README.md:37-39]().

### Client Integration Workflow Diagram

```mermaid
graph LR
    subgraph "Natural Language Space"
        Editor["Installed AI Coding Editor or Client"]
    end

    subgraph "Code Entity Space"
        INSTALL_CMD["cbm_cmd_install()"]
        UPSERT_CODEX["cbm_upsert_codex_mcp()"]
        INSTALL_EDITOR["cbm_install_editor_mcp()"]
        CLAUDE_HOOKS["cbm_upsert_claude_hooks()"]
    end

    Editor -- "Detected by installer" --> INSTALL_CMD
    INSTALL_CMD --> UPSERT_CODEX
    INSTALL_CMD --> INSTALL_EDITOR
    INSTALL_CMD --> CLAUDE_HOOKS
```

*This shows detection of installed editors triggering client-specific MCP configuration and hook installation functions.*

Sources: [README.md:103-105](), [pkg/npm/README.md:32-38]()

---

## Phase 3: First Index and Basic Usage

After setup, you can initiate your first indexing pass to generate the knowledge graph stored inside an embedded SQLite database. This graph represents parsed code elements (functions, classes, calls, HTTP routes, and more), enabling sub-millisecond structural queries for AI-coded assistance or CLI tool use [README.md:33](), [pkg/npm/README.md:64-64]().

Typically, querying or indexing a project begins with the voice or textual command **"Index this project"** via your integrated AI assistant. Alternatively, use CLI commands:

```bash
# List indexed projects
codebase-memory-mcp cli list_projects

# Index a local repository path
codebase-memory-mcp cli index_repository '{"repo_path": "/path/to/repo"}'

# Launch built-in 3D graph visualization UI:
codebase-memory-mcp --ui=true --port=9749
```

Sources: [README.md:49-52](), [pkg/npm/README.md:52-57]()

---

## Keeping Your Installation Updated

Periodically update your installation to get the latest features and fixes by running the `update` subcommand. It fetches and verifies the newest binary safely:

```bash
codebase-memory-mcp update
```

---

## Summary

This chapter outlined the essential steps to start using `codebase-memory-mcp`:

- **Installation**: Secure, platform-sensitive binary setup with minimal manual steps.  
- **Client Integration**: Automatic detection and configuration of 45 AI coding clients with documented MCP endpoints and lifecycle hooks.  
- **First Index and Queries**: Building a persistent knowledge graph enabling ultra-fast structural code queries.

For in-depth instructions and platform-specific commands, please consult these child pages:

- [Installation](#2.1)  
- [Integrating with AI Clients](#2.2)  
- [First Index and Basic Usage](#2.3)  

---

Sources:  
[README.md:1-86](), [install.sh:1-221](), [install.ps1:1-180](), [pkg/go/cmd/codebase-memory-mcp/main.go:1-215](), [pkg/npm/README.md:1-97]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [pkg/aur/.SRCINFO](pkg/aur/.SRCINFO)
- [pkg/aur/PKGBUILD](pkg/aur/PKGBUILD)
- [pkg/chocolatey/codebase-memory-mcp.nuspec](pkg/chocolatey/codebase-memory-mcp.nuspec)
- [pkg/chocolatey/tools/chocolateyInstall.ps1](pkg/chocolatey/tools/chocolateyInstall.ps1)
- [pkg/chocolatey/tools/chocolateyUninstall.ps1](pkg/chocolatey/tools/chocolateyUninstall.ps1)
- [pkg/go/cmd/codebase-memory-mcp/main.go](pkg/go/cmd/codebase-memory-mcp/main.go)
- [pkg/go/cmd/codebase-memory-mcp/main_test.go](pkg/go/cmd/codebase-memory-mcp/main_test.go)
- [pkg/go/cmd/codebase-memory-mcp/runtime_lock_other.go](pkg/go/cmd/codebase-memory-mcp/runtime_lock_other.go)
- [pkg/go/cmd/codebase-memory-mcp/runtime_lock_unix.go](pkg/go/cmd/codebase-memory-mcp/runtime_lock_unix.go)
- [pkg/go/cmd/codebase-memory-mcp/runtime_lock_windows.go](pkg/go/cmd/codebase-memory-mcp/runtime_lock_windows.go)
- [pkg/go/cmd/codebase-memory-mcp/runtime_lock_windows_test.go](pkg/go/cmd/codebase-memory-mcp/runtime_lock_windows_test.go)
- [pkg/homebrew/Formula/codebase-memory-mcp.rb](pkg/homebrew/Formula/codebase-memory-mcp.rb)
- [pkg/npm/bin.js](pkg/npm/bin.js)
- [pkg/npm/install.js](pkg/npm/install.js)
- [pkg/npm/package.json](pkg/npm/package.json)
- [pkg/npm/test/windows-launcher.test.js](pkg/npm/test/windows-launcher.test.js)
- [pkg/pypi/README.md](pkg/pypi/README.md)
- [pkg/pypi/pyproject.toml](pkg/pypi/pyproject.toml)
- [pkg/pypi/src/codebase_memory_mcp/_cli.py](pkg/pypi/src/codebase_memory_mcp/_cli.py)
- [pkg/pypi/tests/test_cli.py](pkg/pypi/tests/test_cli.py)
- [pkg/scoop/codebase-memory-mcp.json](pkg/scoop/codebase-memory-mcp.json)
- [pkg/winget/manifests/d/DeusData/CodebaseMemoryMcp/0.8.1/DeusData.CodebaseMemoryMcp.installer.yaml](pkg/winget/manifests/d/DeusData/CodebaseMemoryMcp/0.8.1/DeusData.CodebaseMemoryMcp.installer.yaml)
- [pkg/winget/manifests/d/DeusData/CodebaseMemoryMcp/0.8.1/DeusData.CodebaseMemoryMcp.locale.en-US.yaml](pkg/winget/manifests/d/DeusData/CodebaseMemoryMcp/0.8.1/DeusData.CodebaseMemoryMcp.locale.en-US.yaml)
- [pkg/winget/manifests/d/DeusData/CodebaseMemoryMcp/0.8.1/DeusData.CodebaseMemoryMcp.yaml](pkg/winget/manifests/d/DeusData/CodebaseMemoryMcp/0.8.1/DeusData.CodebaseMemoryMcp.yaml)
- [scripts/ci/test-package-wrappers.sh](scripts/ci/test-package-wrappers.sh)
- [scripts/license-gate-check.py](scripts/license-gate-check.py)
- [scripts/license-policy.json](scripts/license-policy.json)
- [server.json](server.json)
- [tests/test_smoke_fixture_contract.sh](tests/test_smoke_fixture_contract.sh)
- [tests/test_windows_bundle_contract.sh](tests/test_windows_bundle_contract.sh)
- [vendored/sqlite3/LICENSE.md](vendored/sqlite3/LICENSE.md)

</details>



This document provides technical details for the installation and setup of `codebase-memory-mcp`. It covers the multi-channel distribution strategy, the automated agent configuration engine, and the binary lifecycle management across all supported platforms.

## Overview

The installation process is designed for zero-dependency deployment using a single static binary. It consists of three phases:

1. **Binary Distribution**: Fetching the pre-built executable for the host platform (OS/Arch) via various package managers or direct download scripts.

2. **Auto-Configuration**: Executing `codebase-memory-mcp install` to detect and register the server with supported MCP clients (Claude Code, Cursor, VS Code, and others).

3. **Path & Permission Management**: Ensuring the binary is executable and accessible within the system `PATH`.

The main orchestration is handled by platform-specific installer scripts (`install.sh`, `install.ps1`) for ease-of-use, or language wrappers (`pkg/go/cmd/codebase-memory-mcp/main.go`, `pkg/pypi/src/codebase_memory_mcp/_cli.py`) and package managers for seamless integration into developer environments.

Sources: [pkg/go/cmd/codebase-memory-mcp/main.go:3-8,34-44](), [install.sh:1-159](), [install.ps1:1-47](), [pkg/pypi/src/codebase_memory_mcp/_cli.py:1-60]().

---

## Distribution Channels

`codebase-memory-mcp` is distributed as a single statically compiled binary supporting multiple delivery mechanisms:

### 1. One-Line Installers (Shell / PowerShell)

#### macOS / Linux (`install.sh`)

- Detects OS family (`Darwin`, `Linux`, Windows subsystems) via `uname -s` [install.sh:125-131]() and architecture (`amd64`, `arm64`) via `uname -m`, with Rosetta2 detection on macOS [install.sh:133-149]().

- On Linux, selects a statically linked `-portable` build variant to avoid runtime glibc incompatibilities on older distros [install.sh:167-171]().

- Downloads the appropriate archive (`.tar.gz` for Unix) using curl or wget with robust redirect and transport checks [install.sh:40-82]().

- Verifies SHA-256 checksums against a GitHub-hosted `checksums.txt` file, ensuring integrity and security [install.sh:185-214]().

- Extracts and installs the binary and associated files to the default install directory (`~/.local/bin`), configurable via `--dir` parameter [install.sh:20,86-122,178-197]().

- Optionally auto-configures supported clients unless `--skip-config` is passed.

#### Windows PowerShell (`install.ps1`)

- Enforces TLS 1.2+ for secure downloads, with graceful support for Windows versions supporting TLS 1.3 [install.ps1:10-25]().

- Detects architecture via .NET `RuntimeInformation.OSArchitecture`, falling back on environment variables if necessary [install.ps1:115-129]().

- Downloads the `.zip` archive with redirects restricted to HTTPS or localhost HTTP loopback [install.ps1:40-80]().

- Verifies SHA-256 checksums, extracts, and installs to `$env:LOCALAPPDATA\Programs\codebase-memory-mcp` [install.ps1:28-36,137-153]().

- Sets directory ACLs to block cross-account mutation grants on the staging directory to prevent update failures caused by inherited ACLs [install.ps1:131-158]().

- The Windows approach no longer uses a launcher/payload binary pair; self-updates are orchestrated externally (see below).

Sources: [install.sh:1-202](), [install.ps1:1-158]().

### 2. Node.js (npm)

- The `codebase-memory-mcp` npm package [pkg/npm/package.json]() contains metadata including supported platforms and a `postinstall` script.

- The postinstall `install.js` script downloads the correct native binary variant for the host platform securely and extracts it safely, avoiding tar-slip or zip-slip vulnerabilities [pkg/npm/install.js:70-110](). 

- The binary is cached under the package directory (`bin/`), and invocation is proxied via `bin.js` which launches the native binary through stdio transport [pkg/npm/bin.js]().

### 3. Python (PyPI)

- The PyPI package is built with `hatchling` and provides command-line entry through `codebase_memory_mcp/_cli.py` [pkg/pypi/pyproject.toml:1-39](), [pkg/pypi/src/codebase_memory_mcp/_cli.py]().

- On first invocation, the Python wrapper downloads the native executable into a local user cache directory. 

- It enforces HTTPS-only downloads with verification of download URLs and a maximum number of redirects.

- After download, the binary is verified by running `--version` with a timeout to ensure usability.

- The extraction process uses safe path validation to mitigate archive traversal vulnerabilities.

- The wrapper then invokes the cached binary directly as the main runtime.

### 4. Native Package Managers

| Manager     | Platform        | Implementation File                                               |
| ----------- | --------------- | -----------------------------------------------------------------|
| Homebrew    | macOS / Linux   | `pkg/homebrew/Formula/codebase-memory-mcp.rb`                    |
| AUR         | Arch Linux      | `pkg/aur/PKGBUILD`                                               |
| Chocolatey  | Windows         | `pkg/chocolatey/codebase-memory-mcp.nuspec`                      |
| Scoop       | Windows         | `pkg/scoop/codebase-memory-mcp.json`                             |
| Winget      | Windows         | `pkg/winget/manifests/d/DeusData/CodebaseMemoryMcp/0.8.1/*.yaml` |

The native packages simply deliver and expose the installed binaries, often utilizing the single static binary distribution model.

Sources: [pkg/npm/package.json](), [pkg/npm/install.js](), [pkg/pypi/pyproject.toml](), [pkg/pypi/src/codebase_memory_mcp/_cli.py](), [install.sh](), [install.ps1](), [pkg/homebrew/Formula/codebase-memory-mcp.rb](), [pkg/aur/PKGBUILD](), [pkg/chocolatey/codebase-memory-mcp.nuspec]().

---

## The `install` Command

The `install` command automates detection and integration with known MCP client agents to configure them with the `codebase-memory-mcp` server.

### Auto-Detection and Client Configuration

- Calling `codebase-memory-mcp install` triggers scanning of known agent configuration paths, using functions like `cbm_detect_agents()`.

- Supported clients include Claude Code, Codex CLI, Cursor, VSCode, Zed, Windsurf, Gemini CLI, OpenCode, and others.

- For each detected client, `cbm_install_editor_mcp()` writes or patches the client's MCP-related configuration files to add the MCP server as a registered provider.

- Configuration file manipulation is done atomically, updating JSON files such as `~/.claude/config.json`, VS Code's `settings.json`, or similar files.

- Automatic agent detection and update are the default, but can be skipped via `--skip-config` in install scripts or CLI commands.

### Data Flow Diagram: Installation to Client Registration

```mermaid
graph TD
    subgraph "User Invocation"
        UserCmd["User runs 'codebase-memory-mcp install'"] --> Main["main() entry point"]
        Main --> InstallCmd["cbm_cmd_install()"]
    end

    subgraph "Client Auto-Detection"
        InstallCmd --> DetectAgents["cbm_detect_agents() scans client config directories"]
        DetectAgents --> ScanDirs["Locates existing clients like Claude, VSCode, etc."]
    end

    subgraph "Config File Write"
        InstallCmd --> UpsertClientMCP["cbm_install_editor_mcp()"]
        UpsertClientMCP --> ModifyMCP["Modify MCP client config JSON"]
        ModifyMCP --> JSONWrite["Atomic JSON writes"]
    end

    subgraph "Persistence"
        JSONWrite --> ClaudeConfig["~/.claude/config.json"]
        JSONWrite --> VSCodeConfig["VSCode settings.json / mcp.json"]
    end
```

Sources: [install.sh:85-122](), [pkg/go/cmd/codebase-memory-mcp/main.go:120-140]().

---

## Platform Detection and Lifecycle Management Wrappers

`codebase-memory-mcp` provides wrapper binaries in Go and Python that manage installation, update, caching, and execution of the native binary.

### Go Wrapper (`pkg/go/cmd/codebase-memory-mcp/main.go`)

- A Go executable runnable as a "bootstrap" or installer wrapper.

- On first run, it downloads the pre-built native binary for the detected platform and caches it under a versioned directory in the user cache.

- It uses robust HTTP clients with timeouts, redirect limits, and checksum verification.

- Afterwards, it replaces its own process with an `exec` call running the native binary, forwarding CLI arguments seamlessly.

- It supports lifecycle mutation commands like `install`, `update`, `uninstall` internally locked to prevent concurrent changes.

- The Windows self-update mechanism does not use a launcher/payload binary pair anymore. Instead, the PowerShell installer handles retiring the running binary before publishing new binaries, avoiding previously reported detection flags on Windows Defender [tests/test_windows_bundle_contract.sh:16-21]().

### Python Wrapper (`pkg/pypi/src/codebase_memory_mcp/_cli.py`)

- Written in Python 3.8+, this wrapper implements the CLI entrypoint with secure HTTPS-only download logic and redirect limitations.

- It verifies downloaded binaries by running `--version` with a timeout to ensure the binary is valid before use.

- Secure archive extraction mitigates path traversal, confirming exact file sets within the archive.

- Automatically decides on cache directories and executable paths depending on the platform and environment.

- Upon verification, executes the native binary transparently with provided user arguments.

### Binary Lifecycle Diagram

```mermaid
graph LR
    UserCmd["User executes wrapper (Go / Python / npm)"] --> EnsureBin["ensureBinary()"]
    EnsureBin --> CacheCheck["Check if cached binary exists"]
    CacheCheck -- "Found" --> VerifyBin["verifyCandidate() executes '--version'"]
    VerifyBin -- "Valid" --> ExecBin["Replace process with native binary executable"]
    CacheCheck -- "Missing or stale" --> Download["download() native archive via HTTPS"]
    Download --> VerifyChecksum["Verify SHA-256 against checksums.txt"]
    VerifyChecksum --> SafeExtract["Extract archive safely with tar/zip path validation"]
    SafeExtract --> CacheFile["Store binary and auxiliary files in cache"]
    CacheFile --> ExecBin
```

Sources: [pkg/go/cmd/codebase-memory-mcp/main.go:120-180](), [pkg/pypi/src/codebase_memory_mcp/_cli.py:89-160](), [pkg/npm/install.js](), [tests/test_windows_bundle_contract.sh:1-175]().

---

## Shell Installer Scripts: `install.sh` and `install.ps1`

### install.sh (Unix-like)

- Detects platform and architecture with `uname`.

- Constructs a download URL for the latest release archive, defaulting to HTTPS on GitHub Releases.

- Downloads using either `curl` or `wget` with strict redirect and protocol policies.

- Validates SHA-256 checksums to ensure artifact integrity.

- Extracts the archive with `tar --no-same-owner` to avoid improper ownership inheritance.

- Installs the binary to `~/.local/bin` by default; this can be overridden with the `--dir` flag.

- Supports options to configure MCP clients via `--clients` or to skip configuration with `--skip-config`.

### install.ps1 (Windows PowerShell)

- Ensures TLS 1.2+ for secure downloads by adjusting `.NET` ServicePointManager protocols.

- Downloads the `.zip` package from GitHub Releases for the detected architecture (amd64 or arm64).

- Verifies the download with SHA-256 checksum.

- Extracts the archive into a temporary directory with owner-only access control to avoid permission inheritance issues.

- Installs the binary to `%LOCALAPPDATA%\Programs\codebase-memory-mcp` by default; override with `--dir` flag.

- Supports `--skip-config` to suppress automatic MCP client integration.

Sources: [install.sh:1-182](), [install.ps1:1-158]().

---

## Windows Self-Update and Installer Contract

### Single Binary Windows Release

- Earlier Windows packaging used a two-binary scheme consisting of a launcher stub and a payload binary to allow in-process self-updating.

- This design triggered anti-virus detection (Trojan:Win32/Wacatac.B!ml) consistently due to the dropper-like nature of the launcher.

- Current design ships only one binary (`codebase-memory-mcp.exe`) with no launcher stub [tests/test_windows_bundle_contract.sh:1-142]().

- Self-updates are now performed out-of-process by `install.ps1`, which renames (retires) the running binary before installing a new one to avoid conflicts.

- Tests enforce that no source or packaging artifacts reference the old launcher/payload design to prevent reintroduction of the flagged pattern.

Sources: [tests/test_windows_bundle_contract.sh:1-175]().

---

## Summary

- `codebase-memory-mcp` is distributed as a single static executable for each supported platform.

- Installers (`install.sh`, `install.ps1`) provide simple one-line install and configure workflows, including auto-detection and registration with coding agent clients.

- Wrapper binaries in Go and Python download, verify, cache, and execute the native binary safely and transparently.

- Supported distribution channels include npm, PyPI, Homebrew, Scoop, Chocolatey, AUR, winget, and direct script downloads.

- Windows installer and updater securely handle self-update via out-of-process binary replacement, eliminating previous launcher stub vulnerabilities.

This installation infrastructure ensures secure, robust, and easy deployment for developers across all supported platforms.

Sources: [pkg/go/cmd/codebase-memory-mcp/main.go](), [pkg/pypi/src/codebase_memory_mcp/_cli.py](), [install.sh](), [install.ps1](), [tests/test_windows_bundle_contract.sh](), [pkg/npm/package.json](), [pkg/npm/install.js](), [pkg/chocolatey/codebase-memory-mcp.nuspec]().

---

# Page: Integrating with AI Clients

# Integrating with AI Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/smoke-test.sh](scripts/smoke-test.sh)
- [src/cli/agent_clients.c](src/cli/agent_clients.c)
- [src/cli/agent_clients.h](src/cli/agent_clients.h)
- [src/cli/agent_profiles.c](src/cli/agent_profiles.c)
- [src/cli/agent_profiles.h](src/cli/agent_profiles.h)
- [src/cli/cli.c](src/cli/cli.c)
- [src/cli/cli.h](src/cli/cli.h)
- [src/cli/client_adapter.c](src/cli/client_adapter.c)
- [src/cli/client_adapter.h](src/cli/client_adapter.h)
- [src/cli/hook_augment.c](src/cli/hook_augment.c)
- [src/main.c](src/main.c)
- [src/mcp/mcp.h](src/mcp/mcp.h)
- [tests/test_agent_clients.c](tests/test_agent_clients.c)
- [tests/test_agent_profiles.c](tests/test_agent_profiles.c)
- [tests/test_cli.c](tests/test_cli.c)

</details>



This page provides a comprehensive technical overview of how `codebase-memory-mcp` integrates with various AI coding clients such as Claude Code, Codex CLI, Cursor, VS Code, Zed, Windsurf, Gemini CLI, OpenCode, and others. It covers the mechanisms for per-client configuration, agent detection, agent profiles and tiers, and hook installation. The content includes detailed descriptions of the data flow through key functions and classes, along with mermaid diagrams to illustrate the relationships from natural language client requests down to the underlying code entity knowledge graph.

---

## Purpose and Scope

`codebase-memory-mcp` acts as an MCP (Model Context Protocol) server that provides indexed structural code knowledge to AI agents. Since clients vary widely in their configuration requirements and capabilities, the system implements per-client configuration management and agent detection to ensure seamless integration. The integration also supports tiered agent profiles (Scout, Verify, Auditor) to manage evidence budgets and access patterns, alongside installing hooks such that agents can augment their standard lifecycle or file-read behaviors with graph-powered assistance.

This page:

- Details per-client MCP server configuration formats and update functions.
- Describes how agents are detected and assigned profiles/tiers.
- Explains the hook augmentation installation and runtime system.
- Connects these components in the overall data flow from AI clients to the SQLite graph store.
- Provides diagrams bridging natural language AI clients to the internal codebase entities.

---

## Per-Client Configuration

`codebase-memory-mcp` supports a variety of AI clients, each requiring specific ways to register or update the MCP server integration in their configuration files or settings.

### Key Concepts

- **MCP Server Entry:** Client configuration entries that specify how to launch or connect to the MCP server binary.
- **Skills:** Markdown files containing instructions or prompts for agents (used notably by Claude Code).
- **Hook Augmentation:** Mechanisms to intercept or augment editor or CLI actions to provide graph-based insights.
- **Agent Profiles/Tiers:** Defines allowed tool subsets and evidence budget per agent tier (Scout, Verify, Auditor).

---

### Claude Code

Claude Code's integration involves:

- **Skill Installation:** Skill files serving as instructions/prompts are installed under `~/.claude/skills/` by `cbm_install_skills(const char *skills_dir, bool force, bool dry_run)` [src/cli/cli.h:125-129]().  
- **Pre-Tool Hooks:** Entries added to `~/.claude/settings.json` by `cbm_upsert_claude_hooks(const char *settings_path)` encourage the agent to prefer MCP tools over simplistic grep or glob [src/cli/cli.h:135-138]().
- **Hook Augmentation:** The `hook-augment` tool (`src/cli/hook_augment.c`) is a non-blocking augmenter that queries `search_graph` on identifier tokens extracted from tool calls, running with a strict timeout to avoid blocking the client [src/cli/hook_augment.c:2-17, 45-180](). The augmentation context is injected in `additionalContext`.

### Codex CLI

Codex uses a TOML config format:

```toml
[mcp_servers.codebase-memory-mcp]
command = "/path/to/codebase-memory-mcp"
```

This is managed via `cbm_upsert_codex_mcp(const char *binary_path, const char *toml_config_path)` that inserts or updates the appropriate MCP server entry [src/cli/cli.h:160-164]().

### Cursor, Windsurf, Gemini CLI

These clients use JSON configuration files with an `mcpServers` key registering the MCP server:

```json
{
  "mcpServers": {
    "codebase-memory-mcp": {
      "command": "/path/to/codebase-memory-mcp"
    }
  }
}
```

The update/install function is `cbm_install_editor_mcp(const char *binary_path, const char *config_path)` which preserves existing entries and inserts or updates the `codebase-memory-mcp` entry [src/cli/cli.h:118-121]().

### VS Code

VS Code expects an MCP server registration under a `servers` key:

```json
{
  "servers": {
    "codebase-memory-mcp": {
      "type": "stdio",
      "command": "/path/to/codebase-memory-mcp"
    }
  }
}
```

The installer function is `cbm_install_vscode_mcp(const char *binary_path, const char *config_path)` [src/cli/cli.h:137-142]().

### Zed

Zed registers context servers under `context_servers` in `settings.json`:

```json
{
  "context_servers": {
    "codebase-memory-mcp": {
      "command": "/path/to/codebase-memory-mcp",
      "args": []
    }
  }
}
```

The function handling this is `cbm_install_zed_mcp(const char *binary_path, const char *settings_path)` [src/cli/cli.h:149-152]().

### OpenCode

OpenCode's `opencode.json` file includes a nested MCP server definition:

```json
{
  "mcp": {
    "servers": {
      "codebase-memory-mcp": {
        "enabled": true,
        "command": "/path/to/codebase-memory-mcp",
        "args": []
      }
    }
  }
}
```

The integration is performed by `cbm_install_openclaw_mcp(const char *binary_path, const char *config_path)` [src/cli/cli.h:136-140]().

### Antigravity

Antigravity uses a YAML config:

```yaml
mcp:
  mcpConfigPath: "/path/to/codebase-memory-mcp"
```

Updated with `cbm_upsert_antigravity_mcp(const char *binary_path, const char *config_path)` [src/cli/cli.h:167-170]().

### KiloCode and Kiro

Both use JSON configs similar to Cursor:

```json
{
  "mcpServers": {
    "codebase-memory-mcp": {
      "command": "/path/to/codebase-memory-mcp"
    }
  }
}
```

Managed using `cbm_upsert_kilocode_mcp` and `cbm_upsert_kiro_mcp` respectively [src/cli/cli.h:171-174]().

---

### Agent Detection and Profiles

`codebase-memory-mcp` detects agents by probing their configuration and executable paths. Detection is centralized for all supported clients, enabling per-agent profiles with specific tool access tiers and behavioral constraints.

- **Agent Capabilities:** Each agent is associated with capabilities flags like MCP, instructions support, skill usage, or hook activation.
- **Tiered Profiles:** Three tiers (Scout, Verify, Auditor) restrict MCP tools and specify evidence budgets and fallback strategies.
- **Profile Rendering:** `cbm_render_graph_profile()` generates a profile string according to dialect and tier [src/cli/agent_profiles.c:30-197](), ensuring read-only subsets for direct dialects and coverage-aware fallback on negative evidence.

---

### Hook Installation

Agents supporting hooks receive lifecycle augmentation hooks installed into their configuration, to enhance search and indexing calls dynamically.

- **PreTool Hooks (Claude):** Inserted into Claude's JSON configuration to encourage MCP tool usage over grep/glob.
- **Hook Augmentation Client:** The `hook-augment` executable runs asynchronously before certain file operations, uses `search_graph` queries internally, and stays within a strict deadline, never blocking user interactions [src/cli/hook_augment.c:45-150]().

---

## Data Flow: AI Client to Code Entity Knowledge Graph

This diagram and description bridge the natural language AI client space to the underlying graph data managed by the MCP server and SQLite storage.

```mermaid
flowchart LR
    subgraph NaturalLanguageClient["Natural Language Space (AI Client)"]
        U["User Query<br/>'Who calls StartServer?'"]
        AI["AI Agent (Claude, Codex, Gemini, etc.)"]
        U --> AI
        AI -- "JSON-RPC stdio -> MCP server" --> MCP
    end

    subgraph MCPServer["MCP Server (src/mcp/mcp.h)"]
        MCP["cbm_mcp_server_t"]
        Handler["cbm_mcp_handle_tool()"]
        MCP --> Handler
        Handler -- "Dispatch tool call" --> Query
    end

    subgraph SQLiteGraphDB["Code Entity Space (SQLite)"]
        Query["cbm_query_graph() / Graph Tools"]
        Store["cbm_store_t (SQLite nodes, edges)"]
        Query --> Store
        Store --> DB["SQLite codebase.db"]
    end
    
    Query -- "Query result nodes/edges" --> Handler
    Handler -- "JSON-RPC 2.0 response" --> MCP
    MCP -- "Write stdio response" --> AI
```

- The AI client sends user natural language requests as JSON-RPC tool calls to the MCP server (`cbm_mcp_server_t`).
- The MCP server dispatches calls to internal handlers which execute graph queries (`cbm_query_graph`) against SQLite.
- Results representing code entities (nodes, edges) are returned and formatted as JSON-RPC results back to the client.

Sources: [src/main.c:5-28](), [src/cli/cli.h:16-18](), [tests/test_index_resilience.c:109-110]()

---

## Client Adapter Generation

For clients lacking native MCP declarative support (e.g., Pi, OpenCode), `codebase-memory-mcp` generates JavaScript/TypeScript client adapter modules on install.

- The adapters enumerate tools from the live MCP registry via `cbm_mcp_tool_count()` and `cbm_mcp_tool_name()` [src/cli/client_adapter.c:1-205]().
- The adapters embed the path to the MCP binary, escaped for safety.
- Generated modules auto-register tools and shell out to `codebase-memory-mcp cli --json <tool>` commands.
- This guarantees the client tool extension is always synchronized with the server tool registry.

---

## Summary Table: Clients and Configuration

| Client       | Config File Path                         | Key                   | Configuration Function                  |
|--------------|----------------------------------------|-----------------------|-----------------------------------------|
| Claude Code  | `~/.claude/settings.json`               | `"mcpServers"`        | `cbm_upsert_claude_hooks()`            |
| Codex CLI    | `~/.codex/config.toml`                  | `[mcp_servers]`       | `cbm_upsert_codex_mcp()`                |
| Cursor       | `~/.cursor/mcp.json`                    | `"mcpServers"`        | `cbm_install_editor_mcp()`              |
| Windsurf     | `~/.codeium/windsurf/mcp_config.json`  | `"mcpServers"`        | `cbm_install_editor_mcp()`              |
| Gemini CLI   | `~/.gemini/mcp_config.json`             | `"mcpServers"`        | `cbm_install_editor_mcp()`              |
| VS Code      | `Code/User/mcp.json`                    | `"servers"`           | `cbm_install_vscode_mcp()`              |
| Zed          | `zed/settings.json`                     | `"context_servers"`   | `cbm_install_zed_mcp()`                 |
| OpenCode     | `opencode.json`                        | `"mcp.servers"`       | `cbm_install_openclaw_mcp()`            |
| Antigravity  | `~/.antigravity/config.yaml`            | `"mcp.mcpConfigPath"` | `cbm_upsert_antigravity_mcp()`          |
| KiloCode     | `~/.kilocode/config.json`                | `"mcpServers"`        | `cbm_upsert_kilocode_mcp()`             |
| Kiro         | `~/.kiro/config.json`                    | `"mcpServers"`        | `cbm_upsert_kiro_mcp()`                 |

---

# References

- [src/cli/cli.c:7-15]()
- [src/cli/cli.h:8-174]()
- [src/cli/hook_augment.c:1-180]()
- [src/cli/client_adapter.c:1-205]()
- [src/main.c:5-28]()
- [tests/test_index_resilience.c:109-110]()

---

---

# Page: First Index and Basic Usage

# First Index and Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/smoke-test.sh](scripts/smoke-test.sh)
- [src/cli/cli.c](src/cli/cli.c)
- [src/cli/cli.h](src/cli/cli.h)
- [src/cli/hook_augment.c](src/cli/hook_augment.c)
- [src/main.c](src/main.c)
- [src/pipeline/pass_calls.c](src/pipeline/pass_calls.c)
- [src/pipeline/pass_definitions.c](src/pipeline/pass_definitions.c)
- [src/pipeline/pass_parallel.c](src/pipeline/pass_parallel.c)
- [src/pipeline/pipeline.c](src/pipeline/pipeline.c)
- [src/pipeline/pipeline.h](src/pipeline/pipeline.h)
- [src/pipeline/pipeline_incremental.c](src/pipeline/pipeline_incremental.c)
- [src/pipeline/pipeline_internal.h](src/pipeline/pipeline_internal.h)
- [src/pipeline/registry.c](src/pipeline/registry.c)
- [tests/test_cli.c](tests/test_cli.c)
- [tests/test_pipeline.c](tests/test_pipeline.c)
- [tests/test_registry.c](tests/test_registry.c)

</details>



**Purpose**: This page provides a detailed technical guide on performing your first index operation on a project repository, explains the indexing modes (`full`, `moderate`, `fast`), describes how to read the index output and run queries both via the AI assistant interface and CLI subcommand, and finally covers the hook-augment mechanism designed to augment PreToolUse hooks for agent interactions.

---

## Triggering Your First Index

The indexing process populates the persistent code knowledge graph with nodes and edges derived from source repositories. This enables fast structural code queries.

### Indexing via AI Assistant

The main method to trigger indexing is through the MCP tool `index_repository`. An assistant, such as the Claude Code client, will invoke this tool by sending a JSON-RPC request to the MCP server, which coordinates the following resolution of the project root:

1. **MCP Roots Protocol:** Extracts directory roots declared by the client.
2. **Server Working Directory:** The MCP server’s current working directory.
3. **Session Context Fallback:** The most recently active project in the session context is used as fallback [src/main.c:108-109]().

Internally, the MCP server instance (`cbm_mcp_server_t`) processes the request and orchestrates the indexing pipeline to populate the knowledge graph.

### Indexing via CLI

Indexing can also be performed directly from the command line using the `cli` subcommand, which runs individual MCP tools non-interactively. For example:

```bash
# Explicit path indexing
codebase-memory-mcp cli index_repository '{"repo_path": "/path/to/my/repo"}'

# Default indexing in current directory
codebase-memory-mcp cli index_repository '{}'
```

The CLI handles argument parsing, converting kebab-case flags to JSON keys using `cbm_cli_build_args_json()` [src/cli/cli.h:43-49](). This approach makes it straightforward to invoke any tool using JSON-like arguments.

---

## Index Modes and Performance

The system supports three main indexing modes that balance completeness against speed and resource consumption. These modes control which pipeline passes run and which files are processed.

| Mode       | Description                                                                                     | Typical Usage Scenario                    |
|------------|-------------------------------------------------------------------------------------------------|------------------------------------------|
| **full**      | Runs all indexing passes including deep semantic similarity (`SIMILAR_TO`) and semantic relation (`SEMANTICALLY_RELATED`) edges. | Complete architectural audit or analysis. |
| **moderate**  | Skips indexing of tests and generated code in discovery but performs full semantic analysis otherwise. | Daily development indexing.              |
| **fast**      | Skips semantic similarity passes, and performs aggressive file pruning, focused on core source files. | Very large repos such as Linux kernel.  |

Internally, the mode is passed as an enumeration (`cbm_index_mode_t`) into the pipeline, with constants like `CBM_MODE_FULL`, `CBM_MODE_MODERATE`, and `CBM_MODE_FAST` controlling pipeline phases [src/pipeline/pipeline.h:10-15](). The pipeline logic uses these flags to toggle semantic passes, discovery pruning, and caching strategies [src/pipeline/pipeline.c:148-171]().

---

## Understanding the Indexing Pipeline

The indexing pipeline is a multi-pass processing architecture that transforms raw source files into a rich knowledge graph. It uses an in-memory `GraphBuffer` (`cbm_gbuf_t`) to accumulate nodes and edges, which are later flushed to persistent SQLite storage (`cbm_store_t`).

### High-Level Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt or CLI"]
        MCP_Server["cbm_mcp_server_t (mcp/mcp.h)"]
        Tool["index_repository Tool"]
    end

    subgraph "Indexing Pipeline (Code Entity Space)"
        Discover["File Discovery (discover/discover.h)"]
        PassDef["Pass 1-2: Structure & Definitions Extraction (pass_definitions.c)"]
        PassCalls["Pass 3: Call Resolution (pass_calls.c)"]
        PassSemantic["Pass 4-8: Semantic Enrichment (pass_semantic.c)"]
        GraphBuf["cbm_gbuf_t (graph_buffer/graph_buffer.h)"]
    end

    subgraph "Persistence Layer"
        DB["cbm_store_t SQLite DB (store/store.h)"]
        NodesTbl["'nodes' table"]
        EdgesTbl["'edges' table"]
    end

    User --> MCP_Server
    MCP_Server --> Tool
    Tool --> Discover
    Discover --> PassDef
    PassDef --> PassCalls
    PassCalls --> PassSemantic
    PassSemantic --> GraphBuf
    GraphBuf --> DB
    DB --> NodesTbl
    DB --> EdgesTbl
```

---

### Key Components and Responsibilities

- **`cbm_mcp_server_t`**: The MCP server processes incoming requests, marshals parameters, and dispatches calls to registered MCP tools like `index_repository` [src/mcp/mcp.h]().

- **File Discovery (`discover/discover.h`)**: The file discovery module identifies files to index respecting `.gitignore`, `.cbmignore`, and user configuration. Discovery applies pruning filters based on the index mode [src/pipeline/pipeline.h](), [src/pipeline/discover.h]().

- **Indexing Passes**:
  - **Pass 1-2 (Structure & Definitions Extraction)**: Parses files using Tree-sitter, extracts syntactic structures and definitions (functions, classes). These nodes are added to the graph buffer [src/pipeline/pass_definitions.c]().
  - **Pass 3 (Call Resolution)**: Resolves call sites to their definitions utilising a layered approach (import map, same-module, unique name, suffix match) implemented in `registry.c` and `pass_calls.c` [src/pipeline/pass_calls.c](), [src/pipeline/registry.c]().
  - **Pass 4-8 (Semantic Enrichment)**: Establishes semantic relations such as imports, usages, type relationships, and computes semantic similarity edges `[SIMILAR_TO]` and `[SEMANTICALLY_RELATED]` [src/pipeline/pass_semantic.c]().
  
- **GraphBuffer (`cbm_gbuf_t`)**: An in-memory arena aggregates nodes and edges during parallel extraction phases. It provides unique IDs, efficient string deduplication, and intermediate representation before persistence [src/pipeline/graph_buffer.h]().

- **Storage (`cbm_store_t`)**: SQLite backed database holds persistent nodes and edges tables, supporting WAL mode and FTS5 for rapid queries [src/store/store.h]().

- **Concurrency**: The pipeline utilizes parallel workers via `pass_parallel.c` to concurrently parse and extract definitions from files for scaling on multi-core CPUs [src/pipeline/pass_parallel.c]().

---

### Detailed Pipeline Flow Diagram

```mermaid
graph LR
    MCP_Server["MCP Server: cbm_mcp_server_t"]
    IndexTool["index_repository Tool"]
    Discover["discover(): File discovery with pruning"]
    Pass12["Pass 1-2: Extract definitions + create nodes"]
    Pass3["Pass 3: Call resolution + edge creation"]
    PassSemantic["Pass 4-8: Semantic edges and enrichment"]
    GBuf["GraphBuffer (cbm_gbuf_t)"]
    SQLiteDB["Persistent SQLite DB (cbm_store_t)"]

    MCP_Server --> IndexTool
    IndexTool --> Discover
    Discover --> Pass12
    Pass12 --> Pass3
    Pass3 --> PassSemantic
    PassSemantic --> GBuf
    GBuf --> SQLiteDB
```

---

## Reading Index Output

After indexing completes, the SQLite database (`index.db`) contains structured nodes and edges accessible through MCP tools such as:

- **`index_status`**: Returns count and statistics of nodes and edges, including LSP coverage.
- **`list_projects`**: Shows all projects currently indexed in the store.

These tools query `cbm_store_t` APIs that wrap SQL queries over the `nodes` and `edges` tables [src/mcp/mcp.h](), [src/store/store.c:108-150]().

---

## Running Queries

Queries can be run either from the AI Assistant via MCP or the `cli` tool directly.

### Using the Assistant

The assistant leverages MCP queries like `search_graph` or `trace_call_path` by sending RPC requests. For example, a natural language prompt "Search for AuthService" will be translated into a `search_graph` query with filters on node names.

### Using `cli` Subcommands

One can manually run queries via CLI:

```bash
codebase-memory-mcp cli search_graph '{"name_pattern": "AuthService"}'
codebase-memory-mcp cli trace_call_path '{"qualified_name": "api.v1.login", "direction": "outbound"}'
```

The CLI uses `cbm_cli_build_args_json()` to convert flags and parameters into proper JSON argument objects [src/cli/cli.h:43-49]().

---

## Hook-Augment: PreToolUse Hook for Claude Code

The `hook-augment` command installs a PreToolUse hook to speed up common CLI assistant operations. It optimizes tools like `grep` or `read_file` by intercepting calls and consulting the knowledge graph for identifiers, thus enabling contextual knowledge injection.

### Characteristics:

- Runs as a standalone syscall-bound helper triggered in agent lifecycles [src/cli/hook_augment.c:1-12]().
- Uses a process-level timeout enforced by `SIGALRM` (default 2000ms POSIX) to avoid stalls, configured through `cbm_hook_augment_arm_deadline()` [src/cli/hook_augment.c:61-72,126-140]().
- Performs token extraction from command arguments to query node symbols, via `ha_extract_token()` [src/cli/hook_augment.c:177-198]().
- If a match is found, it injects a hint reminding the agent to use structural MCP Graph queries rather than raw text grep.
- Quietly exits (`exit 0`) on errors or if no augmentation is possible, ensuring no failure propagation [src/cli/hook_augment.c:9-13]().

This significantly increases the usability of the assistant by minimizing expensive text searches and offering structural query recommendations.

---

## Summary of CLI Commands by Role

| Command                   | Description                               | Source Reference               |
|---------------------------|-------------------------------------------|-------------------------------|
| `cli index_repository`     | Perform full or partial repo indexing    | [src/mcp/mcp.h]()             |
| `cli index_status`         | Show indexing status and coverage        | [src/mcp/mcp.h]()             |
| `cli list_projects`        | Enumerate all indexed projects            | [src/mcp/mcp.h]()             |
| `hook-augment`             | Install PreToolUse hook for agents       | [src/cli/hook_augment.c]()    |

---

Sources:  
- [src/main.c:6-15,108-109]()  
- [src/cli/cli.h:35-57]()  
- [src/cli/cli.c:1-183]()  
- [src/mcp/mcp.h]()  
- [src/pipeline/pipeline.c:148-171]()  
- [src/pipeline/pass_parallel.c]()  
- [src/pipeline/pass_calls.c]()  
- [src/pipeline/registry.c]()  
- [src/store/store.h]()  
- [src/cli/hook_augment.c:1-200]()

---

# Page: MCP Tools Reference

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/extract_dbt.c](internal/cbm/extract_dbt.c)
- [src/foundation/constants.h](src/foundation/constants.h)
- [src/mcp/mcp.c](src/mcp/mcp.c)
- [src/store/store.c](src/store/store.c)
- [src/store/store.h](src/store/store.h)
- [tests/test_mcp.c](tests/test_mcp.c)
- [tests/test_store_arch.c](tests/test_store_arch.c)
- [tests/test_store_nodes.c](tests/test_store_nodes.c)
- [tests/test_store_search.c](tests/test_store_search.c)
- [tests/test_vmem.c](tests/test_vmem.c)
- [tests/test_worker_pool.c](tests/test_worker_pool.c)

</details>



This page provides a comprehensive reference for the MCP tools exposed by the `codebase-memory-mcp` server. The server implements the **Model Context Protocol (MCP)** over stdio and exposes a set of JSON-RPC 2.0 tools that provide indexing, querying, architecture analysis, tracing, and source code access capabilities over a persistent code knowledge graph.

The tools are organized by functional categories reflecting key usages: managing indexed projects, querying and traversing the graph, analyzing call paths and change impact, summarizing architecture and managing ADRs, and accessing source code snippets and search. Each category is documented in dedicated child pages linked below.

The MCP server operates as a single-threaded event loop reading RPC requests, dispatching to handlers, and producing JSON results using the `yyjson` fast JSON library [src/mcp/mcp.c:2-6](). The server maintains a persistent SQLite graph store and interacts with indexing and query pipeline modules to implement these tools.

---

## 3.1 Project Management Tools

This category covers tools for managing the lifecycle of code project analysis in the MCP system:

- **index_repository**: Triggers the multi-pass indexing pipeline for a given project repository path. Supports modes like `full`, `moderate`, and `fast`, with control over persistence options to the graph store [src/mcp/mcp.c:133]().
- **list_projects**: Fetches the list of all indexed projects, including metadata such as project names, root paths, and last indexed timestamps [src/mcp/mcp.c:141]().
- **delete_project**: Removes a project and all its graph data from the persistent storage, cleaning up SQLite files and caches [src/mcp/mcp.c:142]().
- **index_status**: Returns real-time status of indexing progress for monitored projects, including phases of the pipeline currently executing [src/mcp/mcp.c:143]().
- **check_index_coverage**: Tool to verify index completeness and coverage metrics per project (covered in detail in the child page).

These tools provide AI clients and other automated agents with control to ingest, update, and maintain project graph data for further querying and analysis.

For parameter details, modes, persistence options, and return values, see [Project Management Tools](#3.1).

---

## 3.2 Graph Query Tools

Tools in this group enable flexible structured and semantic queries over the stored code knowledge graph:

- **search_graph**: Allows searching nodes and edges by label, name patterns, qualified names, file filters, and supports regex, glob patterns, and even semantic search via BM25 FTS5 and vector embeddings [src/mcp/mcp.c:134](). Supports pagination and complex filters [src/store/store.h:70-135]().
- **query_graph**: Executes full read-only Cypher query language statements on the graph, enabling pattern matching, path traversals, and aggregations [src/mcp/mcp.c:135]().
- **get_graph_schema**: Provides metadata about the graph schema including available node labels, edge types, and property keys [src/mcp/mcp.c:138]().

These tools build upon the SQLite-backed graph store and indexing pipelines to expose rich semantic code insights on demand.

For filtering options, pagination, BM25 FTS5 setup, regex capabilities, and semantic vector search details, see [Graph Query Tools](#3.2).

---

## 3.3 Tracing and Impact Analysis

This category is focused on dynamic-like reasoning from the static code graph and assessing the impact scope of changes:

- **trace_call_path**: Performs breadth-first search (BFS) traversals along `CALLS`, `HTTP_CALLS`, and `ASYNC_CALLS` edge types. Supports variable traversal depths and modes to discover call and data flow paths across services and components [src/mcp/mcp.c:136](). Underlying BFS is optimized with prepared SQLite queries [src/store/store.h:150-175]().
- **detect_changes**: Analyzes git diff outputs to identify impacted nodes and edges in the code graph, mapping source code changes to graph edits for impact assessment [src/mcp/mcp.c:144](). Enables blast radius estimation and change ripple tracking.

These tracing facilities allow AI tools and users to understand runtime dependencies, data flow chains, and the effects of code edits on the software system.

For call chains, data flow, BFS traversal strategies, cross-service trace handling, and git diff impact mapping, see [Tracing and Impact Analysis](#3.3).

---

## 3.4 Architecture and ADR Tools

Tools geared towards architectural overviews and architectural decision record (ADR) management:

- **get_architecture**: Aggregates system-wide structural summaries including packages, modules, route mappings, hotspot detection, and community detection (using Louvain clustering). Provides layered architectural views with fan-in/fan-out metrics and risk classifications [src/mcp/mcp.c:139]().
- **manage_adr**: A CRUD interface for managing Architecture Decision Records kept in the graph store, supporting storing, rendering, updating, and deleting such ADRs associated with the project [src/mcp/mcp.c:145]().

This group assists architects, tech leads, and system analysts in maintaining architectural knowledge, understanding system structure, and documenting decisions.

For codebase overview generation, hotspots, community detection, risk classification, fan-in/fan-out analysis, and ADR storage/rendering details, see [Architecture and ADR Tools](#3.4).

---

## 3.5 Code Access Tools

This set of tools supports textual source and metadata access integrated with the code knowledge graph:

- **search_code**: Provides fast text and regex-based search over indexed source code files with filtering support [src/mcp/mcp.c:140](). Utilizes full-text search and metadata filters.
- **get_code_snippet**: Retrieves source code snippets by `qualified_name` lookup, including relevant contextual lines, docstrings, and file boundaries [src/mcp/mcp.c:137]().
- **get_file_outline**: Extracts a structural outline of a source file, listing type declarations and functions for quick navigation.
- **ingest_traces**: Imports OTLP or distributed trace data for augmenting the graph and supporting event-based trace analyses.

These tools bridge raw textual source with semantic graph entities and empower efficient developer navigation and understanding.

For text/regex search, qualified name lookups, file outline extraction, and OTLP trace ingestion, see [Code Access Tools](#3.5).

---

## System Integration: Natural Language to MCP Server Code Entities

The following diagram illustrates how natural language requests from AI clients map to MCP tool calls and are backed by core code data structures and functions:

### Diagram: Natural Language Requests to MCP Server Code Entities

```mermaid
flowchart TD
    subgraph "Natural_Language_Space"
        NL1["\"Find where this function is called\""]
        NL2["\"What is the architecture of this project?\""]
        NL3["\"Show me the code for the login handler\""]
    end

    subgraph "MCP_Server_Tools_and_Core_Data_Structures"
        T1["tool:trace_call_path"]
        T2["tool:get_architecture"]
        T3["tool:get_code_snippet"]
        
        S1["cbm_store_node_neighbor_names()"]
        S2["cbm_architecture_info_t"]
        S3["cbm_node_t"]
    end

    NL1 --> T1
    NL2 --> T2
    NL3 --> T3

    T1 --> S1
    T2 --> S2
    T3 --> S3
```

Sources: [src/store/store.h:37-56](), [tests/test_store_arch.c:144-152](), [src/store/store.h:37-56]()

---

## MCP Tool Dispatch Architecture

The MCP server listens on standard input for JSON-RPC 2.0 messages, parses them with `cbm_jsonrpc_parse()`, then dispatches requests to appropriate tool handlers in a single-threaded event loop [src/mcp/mcp.c:5,162-191]().

### Diagram: MCP Tool Dispatch Flow

```mermaid
flowchart LR
    Input["JSON-RPC via stdio"] --> Parse["cbm_jsonrpc_parse()"]
    Parse --> Dispatch["cbm_mcp_handle_tool_call()"]
    
    subgraph "Tool_Handlers"
        Dispatch --> H1["handle_search_graph"]
        Dispatch --> H2["handle_index_repository"]
        Dispatch --> H3["handle_trace_call_path"]
        Dispatch --> H4["handle_get_code_snippet"]
    end

    H1 --> SQLite["SQLite prepared statements"]
    H2 --> Pipeline["Multi-pass indexing pipeline"]
    H3 --> BFS["BFS traversal logic"]
    H4 --> Store["cbm_store_find_node_by_qn()"]
```

The server wraps tool results into JSON-RPC 2.0 response envelopes via `cbm_jsonrpc_format_response()`. Errors are reported using `cbm_jsonrpc_format_error()` [src/mcp/mcp.c:208-248]().

Sources: [src/mcp/mcp.c:145-191](), [src/store/store.c:113-147]()

---

## Summary Table of Registered MCP Tools

| Tool Name          | Code Reference          | Description                                 |
| ------------------ | ----------------------- | -------------------------------------------|
| `index_repository` | [src/mcp/mcp.c:133]()   | Starts multi-pass indexing pipeline.        |
| `search_graph`     | [src/mcp/mcp.c:134]()   | Query graph nodes/edges with advanced filters. |
| `query_graph`      | [src/mcp/mcp.c:135]()   | Execute read-only Cypher queries.            |
| `trace_call_path`  | [src/mcp/mcp.c:136]()   | BFS traversal of call/dependency chains.    |
| `get_code_snippet` | [src/mcp/mcp.c:137]()   | Retrieves code snippets by qualified name.  |
| `get_graph_schema` | [src/mcp/mcp.c:138]()   | Get available labels and edge types schema. |
| `get_architecture` | [src/mcp/mcp.c:139]()   | Layered architecture summary, hotspots.     |
| `search_code`      | [src/mcp/mcp.c:140]()   | Text and regex-based search over source.    |
| `list_projects`    | [src/mcp/mcp.c:141]()   | Lists all indexed projects with metadata.   |
| `delete_project`   | [src/mcp/mcp.c:142]()   | Removes project and associated graph data.  |
| `index_status`     | [src/mcp/mcp.c:143]()   | Reports indexing progress and status.       |
| `detect_changes`   | [src/mcp/mcp.c:144]()   | Maps git diffs to affected graph nodes.     |
| `manage_adr`       | [src/mcp/mcp.c:145]()   | CRUD operations for Architecture Decision Records. |
| `ingest_traces`    | [src/mcp/mcp.c:146]()   | Imports OTLP/distributed trace data.         |

For each, detailed API usage and behavior are available in the respective child pages.

Sources: [src/mcp/mcp.c:132-149](), [tests/test_mcp.c:47-66]()

---

## Additional Diagram: Linking Natural Language Space to MCP Server and Internal Code

This diagram shows common example natural language queries mapping to MCP tools and their backing internal constructs:

```mermaid
flowchart TD
    subgraph "Natural_Language_Inputs"
        U1["\"Explain call hierarchy for this function\""]
        U2["\"List architectural hotspots\""]
        U3["\"Find code snippet for qualified name\""]
        U4["\"List all indexed projects\""]
    end

    subgraph "MCP_Tools"
        M1["index_repository"]
        M2["search_graph"]
        M3["trace_call_path"]
        M4["get_architecture"]
        M5["get_code_snippet"]
        M6["list_projects"]
    end

    subgraph "Core_Internal_Code_Entities"
        C1["cbm_store_t (SQLite graph handle)"]
        C2["cbm_pipeline_run() (Indexing pipeline)"]
        C3["cbm_store_find_nodes_by_name() (Store query)"]
        C4["cbm_store_traverse() (BFS traversal)"]
        C5["cbm_architecture_info_t (Arch summary struct)"]
        C6["cbm_node_t (Node data struct)"]
    end

    U1 --> M3
    U2 --> M4
    U3 --> M5
    U4 --> M6

    M1 --> C2
    M2 --> C3
    M3 --> C4
    M4 --> C5
    M5 --> C6
    M6 --> C1
```

Sources: [src/mcp/mcp.c:133-146](), [src/store/store.h:37-75](), [src/store/store.c:108-147]()

---

For expanded technical details, parameter schemas, and usage examples, see the following child pages:  
- [Project Management Tools](#3.1)  
- [Graph Query Tools](#3.2)  
- [Tracing and Impact Analysis](#3.3)  
- [Architecture and ADR Tools](#3.4)  
- [Code Access Tools](#3.5)

---

Sources:  
[src/mcp/mcp.c:2-248](),  
[src/store/store.h:29-191](),  
[src/store/store.c:108-147](),  
[tests/test_mcp.c:47-66]()

---

# Page: Project Management Tools

# Project Management Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/extract_dbt.c](internal/cbm/extract_dbt.c)
- [src/foundation/compat.c](src/foundation/compat.c)
- [src/foundation/compat.h](src/foundation/compat.h)
- [src/foundation/constants.h](src/foundation/constants.h)
- [src/foundation/subprocess.c](src/foundation/subprocess.c)
- [src/foundation/subprocess.h](src/foundation/subprocess.h)
- [src/foundation/system_info_internal.h](src/foundation/system_info_internal.h)
- [src/mcp/index_supervisor.c](src/mcp/index_supervisor.c)
- [src/mcp/index_supervisor.h](src/mcp/index_supervisor.h)
- [src/mcp/mcp.c](src/mcp/mcp.c)
- [src/store/store.c](src/store/store.c)
- [src/store/store.h](src/store/store.h)
- [tests/test_edge_types_probe.c](tests/test_edge_types_probe.c)
- [tests/test_lsp_resolution_probe.c](tests/test_lsp_resolution_probe.c)
- [tests/test_mcp.c](tests/test_mcp.c)
- [tests/test_node_creation_probe.c](tests/test_node_creation_probe.c)
- [tests/test_platform.c](tests/test_platform.c)
- [tests/test_store_arch.c](tests/test_store_arch.c)
- [tests/test_store_nodes.c](tests/test_store_nodes.c)
- [tests/test_store_search.c](tests/test_store_search.c)
- [tests/test_subprocess.c](tests/test_subprocess.c)
- [tests/test_vmem.c](tests/test_vmem.c)
- [tests/test_worker_pool.c](tests/test_worker_pool.c)

</details>



This page documents the primary project management tools exposed by the MCP server: `index_repository`, `list_projects`, `delete_project`, `index_status`, and `check_index_coverage`. These tools manage the lifecycle of source code projects by indexing repositories into a persistent SQLite-based code knowledge graph database, querying project metadata, deleting projects, and reporting indexing/internal status.

These tools form the core interface for managing source code indexing within the MCP system, controlling how repositories are parsed, indexed, persisted, and maintained.

---

## Tool Summary

| Tool | Handler | Implementation Range | Purpose |
|---|---|---|---|
| `index_repository` | `cbm_mcp_handle_tool` | [src/mcp/mcp.c:1344-1380]() | Index (or re-index) a source code repository into the persistent SQLite graph DB |
| `list_projects` | `cbm_mcp_handle_tool` | [src/mcp/mcp.c:1584-1627]() | List all currently indexed projects with metadata and summary counts |
| `delete_project` | `cbm_mcp_handle_tool` | [src/mcp/mcp.c:1629-1662]() | Delete graph data and DB files associated with a named project |
| `index_status` | `cbm_mcp_handle_tool` | [src/mcp/mcp.c:1664-1736]() | Query indexing readiness and basic metadata for a project |
| `check_index_coverage` | `cbm_mcp_handle_tool` | [src/mcp/mcp.c:1740-1760]() | Verify index coverage and consistency for a project |

The MCP tools are invoked as JSON-RPC 2.0 calls centrally handled in `cbm_mcp_handle_tool`, which parses the incoming parameters with `yyjson`, dispatches requests to internal logic, and serializes JSON responses or errors [src/mcp/mcp.c:154-211]().

---

## `index_repository`

### Purpose  
Indexes a repository located at a filesystem path (`repo_path`) into a project-specific SQLite graph database on disk. The process builds nodes and edges representing code entities, references, and semantic relationships. Incremental updates optimize work by preserving previously indexed unchanged files based on size and mtime classification [src/pipeline/pipeline_incremental.c:5-9]().

### Parameters

| Parameter   | Type    | Required | Description                                                            |
|-------------|---------|----------|------------------------------------------------------------------------|
| `repo_path` | string  | Yes      | Absolute path to the index root directory of the repository           |
| `mode`      | string  | No       | Index mode; one of `"full"`, `"moderate"`, `"fast"`, or `"cross-repo"`; default `"full"` |
| `persistence` | boolean | No       | Whether to persist the indexed graph data to disk; default `true`      |

### Supported Modes  
The string `mode` maps internally to the `cbm_index_mode_t` enum:

- **full**: Complete indexing with all semantic edges and similarity relations (default) [src/pipeline/pipeline.c:154-155]()  
- **moderate**: Balanced mode skipping some directories but retaining semantic edges [src/pipeline/pipeline_incremental.c:122-123]()  
- **fast**: Optimized for speed with maximal file skipping, omitting semantic and similarity edges [src/pipeline/pipeline_incremental.c:124-125]()  
- **cross-repo-intelligence**: Enables cross-repository intelligence edges like `CROSS_HTTP_CALLS`, `CROSS_ASYNC_CALLS`, `CROSS_CHANNEL`, and `CROSS_GRPC_CALLS`, increasing indexing breadth [src/mcp/mcp.c:51]()

### Persistence  
When `persistence` is enabled, the indexing pipeline writes a compressed graph artifact to a project database file on disk, facilitating subsequent fast lookups and incremental updates [src/pipeline/pipeline.c:157-158]().

### Execution Flow

1. **Locking:**  
   A global atomic spinlock `cbm_pipeline_lock` is acquired to serialize all pipeline write operations, protecting against concurrent writes to the same project DB [src/pipeline/pipeline.c:135-140]().

2. **Pipeline Setup:**  
   A `cbm_pipeline_t` pipeline instance is created with `cbm_pipeline_new` using `repo_path`, DB path, and parsed index mode [src/pipeline/pipeline.c:237-247]().

3. **Incremental Classification:**  
   If the project DB exists, the pipeline uses incremental logic to classify files into `changed`, `unchanged`, or `deleted`, minimizing reprocessing [src/pipeline/pipeline_incremental.c:24-25]().

4. **Multi-Pass Indexing:**  
   - **File Discovery:** Traverse repo files with `cbm_discover` respecting ignore rules [src/pipeline/pipeline.c:28]()  
   - **Extraction Passes:** Parse source files using language-specific parsers (Tree-sitter) for definitions [src/pipeline/pass_definitions.c:6-9]()  
   - **Call/Usage Resolution:** Resolve symbol references, calls, and usages [src/pipeline/pass_calls.c:5-9]()  
   - **Other Semantic Passes:** Additional passes analyze imports, type refs, semantic relationships, etc.

5. **Commit:**  
   The aggregated `cbm_gbuf_t` graph buffer is dumped into SQLite via `cbm_store_upsert_node_batch` and `cbm_store_upsert_edge_batch`. The pipeline lock is then released [src/pipeline/pipeline.c:309-310]().

### Diagram: `index_repository` Call Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant MCP as "MCP Server (cbm_mcp_server_t)"
    participant Pipeline as "Indexing Pipeline (cbm_pipeline_t)"
    participant GBuf as "GraphBuffer (cbm_gbuf_t)"
    participant Store as "SQLite Graph Store (cbm_store_t)"

    Client->>+MCP: RPC index_repository {repo_path, mode, persistence}
    MCP->>+MCP: cbm_pipeline_lock() acquire
    MCP->>+Pipeline: cbm_pipeline_new(repo_path, db_path, mode)
    MCP->>Pipeline: cbm_pipeline_run(pipeline)
    Pipeline->>Pipeline: Discover files (cbm_discover)
    Pipeline->>Pipeline: Incremental file classification
    Pipeline->>Pipeline: Parse & extract definitions
    Pipeline->>GBuf: Add nodes via cbm_gbuf_add_node()
    Pipeline->>Pipeline: Resolve calls & usages
    Pipeline->>GBuf: Add edges via cbm_gbuf_add_edge()
    Pipeline->>Store: cbm_store_upsert_node_batch()
    Pipeline->>Store: cbm_store_upsert_edge_batch()
    Pipeline-->>MCP: indexing complete
    MCP->>MCP: cbm_pipeline_unlock() release
    MCP-->>-Client: JSON { "project": "name", "status": "ready" }
```

Sources: [src/mcp/mcp.c:1344-1380](), [src/pipeline/pipeline.c:237-247](), [src/pipeline/pipeline_incremental.c:24-25](), [src/pipeline/pass_definitions.c:6-9](), [src/pipeline/pass_calls.c:5-9](), [src/pipeline/pipeline.c:309-310]()

---

## `list_projects`

### Purpose  
Lists all currently indexed projects known to the MCP server, returning metadata such as project name, root path, last indexed time, and summary counts of nodes and edges.

### Implementation  
- Opens the SQLite graph store(s) where projects have been indexed [src/store/store.c:240-241]().  
- Executes the cached SQLite statement `stmt_list_projects` to query project records (`name`, `root_path`, `indexed_at`) [src/store/store.c:142]().  
- Retrieves node and edge counts per project via `cbm_store_count_nodes()` and `cbm_store_count_edges()` [src/store/store.c:122-133]().  

The server returns a JSON array of project objects to the client.

Sources: [src/mcp/mcp.c:1584-1627](), [src/store/store.c:142](), [src/store/store.c:122-133]()

---

## `delete_project`

### Purpose  
Deletes a project's indexed graph data completely by removing the relevant SQLite DB file and its auxiliary WAL and SHM files. This is a destructive operation that removes the project from the MCP index store permanently.

### Implementation  
- Identifies the DB path for the named project.  
- Calls `cbm_store_delete_project` to remove the project metadata and data from the DB's `projects` table [src/store/store.c:143]().  
- Removes the `.db`, `.db-wal`, and `.db-shm` files from the cache directory on disk using `cbm_unlink()` to ensure clean removal [tests/test_mcp.c:122-127](). This unlinking handles deletion atomically on the file system level as a final step.

Upon success, the MCP server confirms the project is deleted and no longer listed.

Sources: [src/mcp/mcp.c:1629-1662](), [src/store/store.c:143](), [tests/test_mcp.c:122-127]()

---

## `index_status`

### Purpose  
Reports the current indexing status and metadata for a given project. This tool allows clients to query if a project is indexed, ready, or in progress, and returns summary statistics like node and edge counts.

### Parameters

| Parameter  | Type   | Required | Description                |
|------------|--------|----------|----------------------------|
| `project`  | string | Yes      | Name of the project to query |

### Implementation  
- Calls `cbm_store_get_project` to verify existence and retrieve the project metadata (e.g., root path, last indexed timestamp) [src/store/store.c:142]().  
- Counts nodes and edges for the project using `cbm_store_count_nodes` and `cbm_store_count_edges` [src/store/store.c:122-133]().  
- Returns a JSON object summarizing project readiness and content statistics.

### Diagram: `index_status` Natural Language To Code Entity

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["\"What's the status of project X?\""]
        ToolReq["RPC: index_status(project='X')"]
    end

    subgraph "Code Entity Space"
        MCP_Handle["src/mcp/mcp.c: cbm_mcp_handle_tool"]
        Store_Get["src/store/store.c: cbm_store_get_project"]
        Stmt["stmt_get_project (SQL: SELECT * FROM projects WHERE name = ?)"]
        Result["cbm_project_t struct with metadata"]
    end

    UserQuery --> ToolReq
    ToolReq --> MCP_Handle
    MCP_Handle --> Store_Get
    Store_Get --> Stmt
    Stmt --> Result
```

Sources: [src/mcp/mcp.c:1664-1736](), [src/store/store.c:142](), [src/store/store.h:50-54]()

---

## `check_index_coverage`

### Purpose  
Validates the coverage and consistency of the project's index by verifying that nodes and edges exist as expected. This tool detects incomplete or corrupted indexes and assists in diagnostic tooling.

### Parameters

| Parameter  | Type   | Required | Description                |
|------------|--------|----------|----------------------------|
| `project`  | string | Yes      | Name of the project to check coverage |

### Implementation  
- Queries node count and edge count to detect anomalies (zero or unexpectedly low counts).  
- May perform additional heuristic checks depending on implementation (not fully exposed in MCP server RPC).  
- Returns JSON with coverage confidence or error messages.

Sources: [src/mcp/mcp.c:1740-1760]()

---

## Concurrency and Integrity

Project management operations maintain data integrity through several mechanisms:

1. **Atomic Locking:**  
   The global spinlock `cbm_pipeline_lock` guarantees only one indexing pipeline mutation is active at once to avoid concurrent writes corrupting the project DB [src/pipeline/pipeline.c:135-140]().

2. **SQLite WAL Mode:**  
   Stores use SQLite in Write-Ahead Logging (WAL) mode, enabling concurrent readers during indexing writes and minimizing locking delays [src/store/store.c:34-35]().

3. **Memory Management:**  
   The pipeline enforces memory budgets and injects back-pressure to avoid out-of-memory crashes during large indexing jobs [src/pipeline/pass_parallel.c:30-36]().

4. **Incremental Indexing:**  
   Incremental file change classification reduces the work by only re-indexing changed files and updating edges accordingly [src/pipeline/pipeline_incremental.c:24-25]().

### Diagram: MCP Project Management Tools to Store Interaction

```mermaid
graph LR
    subgraph MCP_Tools["MCP Project Management Tools"]
        Idx["index_repository"]
        List["list_projects"]
        Del["delete_project"]
        Status["index_status"]
        Coverage["check_index_coverage"]
    end

    subgraph Orchestrator["Internal Orchestrator"]
        Pipeline["cbm_pipeline_t (index_pipeline)"]
        Store["cbm_store_t (SQLite graph store)"]
        IndexSupervisor["cbm_index_supervisor_t (index worker)"]
    end

    subgraph Persistence["Persistence & Filesystem"]
        SQLiteDB["SQLite DB files (*.db, *.db-wal, *.db-shm)"]
        Filesystem["Filesystem (cbm_unlink for delete)"]
    end

    Idx --> Pipeline
    Pipeline --> Store
    Store --> SQLiteDB

    List --> Store
    Del --> Store
    Del --> Filesystem
    Status --> IndexSupervisor
    IndexSupervisor --> Store
    Coverage --> Store
```

Sources: [src/pipeline/pipeline.c:135-140](), [src/store/store.c:34-35](), [src/pipeline/pass_parallel.c:30-36](), [src/mcp/index_supervisor.c:1-5](), [src/mcp/mcp.c:1664-1736]()

---

# Summary

The MCP Project Management Tools expose the fundamental abilities to index source code repositories as projects into a persistent graph database, enumerate existing projects, delete project data, check index readiness, and verify index coverage. Their cohesive design balances concurrency control, incremental indexing, and robust persistence to deliver fast, consistent code knowledge graphs usable across language clients and UI integrations.

Robust JSON-RPC handling in `cbm_mcp_handle_tool` routes incoming requests efficiently to finely tuned internal components including the indexing pipeline and SQLite store layer, assembling low-latency coding knowledge for large multi-language repositories.

---

End of Project Management Tools documentation, section **3.1**.

---

# Page: Graph Query Tools

# Graph Query Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/extract_dbt.c](internal/cbm/extract_dbt.c)
- [src/cypher/cypher.c](src/cypher/cypher.c)
- [src/cypher/cypher.h](src/cypher/cypher.h)
- [src/foundation/constants.h](src/foundation/constants.h)
- [src/mcp/mcp.c](src/mcp/mcp.c)
- [src/store/store.c](src/store/store.c)
- [src/store/store.h](src/store/store.h)
- [tests/test_cypher.c](tests/test_cypher.c)
- [tests/test_mcp.c](tests/test_mcp.c)
- [tests/test_store_arch.c](tests/test_store_arch.c)
- [tests/test_store_nodes.c](tests/test_store_nodes.c)
- [tests/test_store_search.c](tests/test_store_search.c)
- [tests/test_vmem.c](tests/test_vmem.c)
- [tests/test_worker_pool.c](tests/test_worker_pool.c)

</details>





This page documents the graph query tools exposed by the MCP server: `search_graph`, `query_graph`, `get_graph_schema`, and `compare_graphs`. These tools enable clients to perform efficient, filtered, and semantic graph queries against the indexed code knowledge graph, supporting pagination and exposing a subset of Cypher for expressive queries.

---

## Architecture Overview

The graph query tools form a critical bridge between the **Natural Language Space**—where users or AI clients formulate queries—and the **Code Entity Space**—where the persistent knowledge graph database resides. The MCP server receives JSON-RPC requests and dispatches to these graph query tools, translating requests into optimized database operations or Cypher query executions.

### Data Flow: Query Execution

```mermaid
graph TD
    subgraph "Natural Language Space"
        LLMPrompt["LLM Prompt"]
        MCPClient["MCP Client (Claude, Cursor, Gemini)"]
        LLMPrompt --> MCPClient
    end

    subgraph "MCP Server (stdio)"
        MCPClient --> JSONParser["cbm_jsonrpc_parse (src/mcp/mcp.c)"]
        JSONParser --> Dispatcher{"Method Dispatcher (src/mcp/mcp.c)"}
    end

    subgraph "Code Entity Space (SQLite Graph Store)"
        Dispatcher -- "search_graph" --> SearchGraph["cbm_store_search (src/store/store.c)"]
        Dispatcher -- "query_graph" --> CypherEngine["cbm_cypher_execute (src/cypher/cypher.c)"]
        Dispatcher -- "get_graph_schema" --> SchemaQuery["cbm_store_get_schema (src/store/store.c)"]
        Dispatcher -- "compare_graphs" --> CompareGraphs["cbm_store_compare_graphs (src/store/store.c)"]

        SearchGraph --> SQLiteNodes["nodes / edges / nodes_fts tables"]
        CypherEngine --> Lexer["Cypher Lexer (src/cypher/cypher.c)"]
        Lexer --> Parser["Cypher Parser (src/cypher/cypher.c)"]
        Parser --> Planner["SQL Query Planner / Optimizer (src/cypher/cypher.c)"]
        Planner --> SQLiteNodes
        SchemaQuery --> SQLiteNodes
        CompareGraphs --> SQLiteNodes
    end

    SQLiteNodes --> JSONResults["JSON Results"]
    JSONResults --> MCPClient
```
Sources: [src/mcp/mcp.c:154-199](), [src/store/store.c:108-149](), [src/cypher/cypher.c:1-7]()

---

## `search_graph`

`search_graph` provides a robust and efficient interface for searching graph nodes with rich filtering, including regex on names and qualified names, glob patterns on file paths, semantic natural language queries, degree filters, label inclusion/exclusion, and result pagination and sorting.

### Input Parameters and Filtering Options

| Parameter          | Description                                                       |
|--------------------|-------------------------------------------------------------------|
| `project`          | Project name filter to restrict nodes within a codebase           |
| `name_pattern`     | Regular expression filter applied to node `name` (short name)     |
| `qn_pattern`       | Regex filter on the `qualified_name` field                         |
| `file_pattern`     | File path glob pattern converted into SQL LIKE                      |
| `label`            | Include only nodes with this label (e.g., Function, Folder)        |
| `exclude_labels`   | Array of labels to exclude from search results                      |
| `min_degree`       | Minimum degree (number of edges) filter                             |
| `max_degree`       | Maximum degree filter                                               |
| `semantic_query`   | Natural language text input enabling semantic vector search        |
| `limit`            | Pagination: max number of results returned                          |
| `offset`           | Pagination: number of results to skip                               |
| `sort_by`          | Sort order: `relevance` (default), `name`, or `degree`             |

### Implementation Details

The core logic is implemented in the `cbm_store_search` function in `src/store/store.c`. The function constructs an optimized SQL query that combines multiple filtering criteria and relevance scoring:

- **Regex Matching**: Uses SQLite `REGEXP` functionality for `name_pattern` and `qn_pattern`. A LIKE hint extraction phase optimizes regex filtering by generating simple LIKE conditions before expensive regex evaluation.
- **LIKE Hint Optimization**: Extracts simple LIKE substrings from regex patterns to pre-filter candidates efficiently and reduce scan coverage [src/store/store.c:53-112]().
- **File Glob to LIKE**: Converts `file_pattern` glob patterns (supporting `*`) to SQL LIKE clauses. Ensures wildcard-free glob patterns are matched as substrings, not exact matches [tests/test_store_search.c:167-188]().
- **Label Filters**: Uses indexed label columns for quick node inclusions or exclusions. Empty string labels are ignored, preventing accidental zero-result queries [tests/test_store_search.c:97-144]().
- **Degree Filtering**: Computes and filters nodes by inbound/outbound edge counts using efficient SQL queries, avoiding complex graph traversals.
- **Semantic Vector Search**: When `semantic_query` is provided, invokes an embedding vector nearest neighbor search using the Nomic-embedded code vectors via cosine similarity stored in the graph database.
- **Full-Text Search (FTS5)**: The BM25-weighted FTS5 virtual table `nodes_fts` supports textual relevance scoring on node names, labels, and related properties, improving ranking quality.

### Pattern Matching Strategies

| Filter Field   | Implementation                                                                                  | Notes                                                 |
|----------------|------------------------------------------------------------------------------------------------|-------------------------------------------------------|
| `name_pattern` | SQLite REGEXP on `name` column, with LIKE hint optimization                                    | Regex optimized with LIKE hint extraction [src/store/store.c:53]()                           |
| `qn_pattern`   | Regex on `qualified_name`                                                                       | Like `name_pattern` with limited LIKE hints            |
| `file_pattern` | Glob pattern translated to SQLite LIKE                                                        | Supports wildcard and substring matching [tests/test_store_search.c:167-188]()                  |
| `semantic_query` | Vector similarity search using Nomic code embeddings (cosine similarity)                      | Invokes Nomic semantic vector nearest neighbor searches  |

### Pagination and Sorting

- Result pagination is controlled by `limit` and `offset` parameters. The default limit is 10 to balance coverage and response size [src/mcp/mcp.c:27,29]().
- Sorting options:
  - **relevance**: Combines BM25 full-text score with graph structural degree boosting and semantic relevance when activated.
  - **name**: Lexicographic order of the node's `name` property.
  - **degree**: Based on the sum of inbound and outbound edge counts.

### Optimization and Implementation Notes

- **Prepared Statement Caching**: SQL statements are cached within the `cbm_store_t` handle for fast repeated execution [src/store/store.c:199-214]().
- **Regex LIKE Hint Extraction**: To reduce candidate row scans, substrings fixed inside regexes are converted to efficient LIKE filters (up to 2 hints) [src/store/store.c:53-112]().
- **Degree Filters**: Calculated using join aggregation with edge tables to efficiently compute node connectivity.
- **Semantic Vector Search**: Integrated into the search flow by combining vector similarity with BM25-based ranking.

Sources: [src/store/store.h:150-164](), [src/store/store.c:50-149](), [tests/test_store_search.c:85-188]()

---

## `query_graph` (Cypher Query Engine)

The `query_graph` tool executes expressive Cypher queries, offering more flexible graph pattern matching and filtering.

### Supported Cypher Syntax Features

- **Nodes**: Patterns like `(n:Label)` with optional variable names and labels, allowing property filters [tests/test_cypher.c:195-210]().
- **Relationships**: Edges with optional types and directions, e.g., `(f:Function)-[:CALLS]->(g:Function)` [tests/test_cypher.c:212-228]().
- **Variable-length paths**: Supports relationship paths with range quantifiers `[:CALLS*1..3]` [src/cypher/cypher.h:166-173]() enabling multi-hop traversals.
- **WHERE Filtering**: Complex logical expressions including regex matching (`=~`), property comparisons, IN lists, and negations [src/cypher/cypher.h:190-238]().
- **Return Clauses**: Supports projections, aggregation functions (COUNT, SUM), ordering, limits, distinct selection, and aliases [src/cypher/cypher.h:240-263]().
- **Aliases and DISTINCT**: Allow flexible result formatting and deduplication.

### Engine Pipeline

1. **Lexing:** Tokenizes Cypher queries according to a strict grammar subset, supporting keywords, symbols, and literals [src/cypher/cypher.c:25-60]().
2. **Parsing:** Constructs an abstract syntax tree (AST) representing node/relationship patterns and clauses [src/cypher/cypher.h:130-230]().
3. **Planning:** Builds a SQL query plan, deciding join ordering and expansion rules for variable-length relationships.
4. **Execution:** Performs queries on `nodes` and `edges` tables in SQLite, returning structured results for client consumption.

### Usage Details

- Variables bind to nodes or relationships for reuse in filters and returns [src/cypher/cypher.c:25-32]().
- Supports multiple edge types via pipe syntax like `[:CALLS|HTTP_CALLS]` enabling flexible multi-type traversals [tests/test_cypher.c:157-174]().
- Handles regex operators in WHERE clauses for powerful string pattern matching on node properties [tests/test_cypher.c:176-189]().

### Example Cypher Query

```cypher
MATCH (f:Function)-[:CALLS]->(g:Function)
WHERE f.name =~ ".*Order.*"
RETURN f.name, COUNT(g) AS callee_count
ORDER BY callee_count DESC
LIMIT 10
```

Sources: [src/cypher/cypher.c:1-219](), [src/cypher/cypher.h:1-248](), [tests/test_cypher.c:25-189]()

---

## `get_graph_schema`

This tool introspects the graph schema to extract and report the structure of the indexed database, supporting dynamic query construction and AI prompt engineering.

### Introspection Components

- **Node Labels:** Enumerates distinct node labels and counts [src/store/store.h:200-206]().
- **Edge Types:** Enumerates edge types and their counts [src/store/store.h:208-212]().
- **Relationship Patterns:** Samples frequent triples like `(Function)-[CALLS]->(Function)` with edge counts.
- **Sample Names:** Provides example function, class, and qualified names to help reconstruct valid context-specific sample queries.

### Data Structures

Defined in `src/store/store.h` as:

```c
typedef struct {
    const char *label;
    int count;
    char **properties; /* distinct property keys for this label */
    int property_count;
} cbm_label_count_t;

typedef struct {
    const char *type;
    int count;
    char **properties; /* distinct property keys for this edge type */
    int property_count;
} cbm_type_count_t;
```

Populated via SQL aggregate queries on `nodes` and `edges` tables [src/store/store.c:220-240]().

Sources: [src/store/store.h:199-212](), [src/store/store.c:220-240]()

---

## `compare_graphs`

The `compare_graphs` tool supports comparison of two graph snapshots or subsets, enabling use cases such as impact analysis, change detection, and cross-project similarity.

### Features and Parameters

- Compares filtered sets of nodes and edges between two graph states.
- Supports filtering by labels, nodes, edges, and properties.
- Employs filters, scanning limits, and byte budgets for controlled resource usage.
- Implements pagination and scanning controls to handle large comparisons safely.

### Implementation Notes

- Internally uses efficient SQLite queries to fetch node and edge sets for each version.
- Diffing occurs by comparing node IDs, labels, and edge types.
- Byte-budgeting ensures that large comparisons do not exhaust server resources.
- Results include counts of differences and detailed lists of changed nodes or edges.

Sources: [src/mcp/mcp.c:30-39](), [src/store/store.c:1050-1100]() (not shown fully, inferred from MCP constants and usage)

---

## Filtering Mechanisms

The graph query tools support sophisticated filtering which leverages multiple matching paradigms:

| Filter          | Matching Type          | Implementation Details                                              |
|-----------------|-----------------------|-------------------------------------------------------------------|
| `name_pattern`  | Regex                 | SQLite REGEXP with LIKE hint pre-filtering [src/store/store.c:53]() |
| `qn_pattern`    | Regex                 | Same approach as `name_pattern`                                   |
| `file_pattern`  | Glob pattern (wildcards) | Translated to SQL LIKE [tests/test_store_search.c:167-188]()       |
| `semantic_query`| Vector semantic search | Nearest neighbor in embedding space using `nomic-embed-code`     |

### Regex and LIKE Optimization

To speed up regex searches, the system extracts embedded fixed substrings which can be directly applied as SQLite LIKE predicates. This reduces candidate nodes before invoking expensive regex evaluations, improving performance especially for large graphs. The `ST_LIKE_HINT_MAX` limit prevents excessive binding overhead [src/store/store.c:53]().

---

## Pagination Support

All graph query tools support pagination parameters:

- `limit`: Limits the number of rows returned (default `MCP_DEFAULT_LIMIT` is 10) [src/mcp/mcp.c:27]().
- `offset`: Skips a number of rows for paging [src/store/store.h:157-158]().

Pagination ensures scalable response sizes and protects server resources from "context-bomb" queries [src/mcp/mcp.c:29]().

---

# Bridging Natural Language Space to Code Entity Space

The following diagram illustrates the logical flow from natural language queries to immediate database queries and back to human-consumable JSON results, with explicit system and code entity names.

```mermaid
graph LR
  NL["Natural Language Query"]
  AIClient["AI Client (Claude Code, Cursor, Gemini)"]
  MCP["MCP Server (stdio JSON-RPC)"]
  JsonParser["cbm_jsonrpc_parse\n(src/mcp/mcp.c:154-199)"]
  Dispatcher["Method Dispatcher\n(src/mcp/mcp.c:154-199)"]
  SearchGraph["search_graph\n→ cbm_store_search\n(src/store/store.c:50-149)"]
  QueryGraph["query_graph\n→ cbm_cypher_execute\n(src/cypher/cypher.c:1-219)"]
  SchemaQuery["get_graph_schema\n→ cbm_store_get_schema\n(src/store/store.c:220-240)"]
  CompareGraphs["compare_graphs\n→ cbm_store_compare_graphs\n(src/store/store.c:<inferred>)"]
  SQLite["SQLite Codebase Graph DB\n'tables: nodes, edges, nodes_fts'"]

  NL --> AIClient
  AIClient --> MCP
  MCP --> JsonParser
  JsonParser --> Dispatcher
  Dispatcher --> SearchGraph
  Dispatcher --> QueryGraph
  Dispatcher --> SchemaQuery
  Dispatcher --> CompareGraphs
  SearchGraph --> SQLite
  QueryGraph --> SQLite
  SchemaQuery --> SQLite
  CompareGraphs --> SQLite
  SQLite --> MCP
  MCP --> AIClient
```

---

# Filtering Components Execution Flow

This diagram details the processing of filtering parameters through various specialized matching components before execution against the graph store.

```mermaid
flowchart TD
  Inputs["Input Filters"]
  Inputs --> NamePattern["name_pattern (regex)"]
  Inputs --> QNPattern["qn_pattern (regex)"]
  Inputs --> FilePattern["file_pattern (glob)"]
  Inputs --> SemanticQuery["semantic_query (natural language)"]
  Inputs --> LabelFilter["label / exclude_labels"]
  Inputs --> DegreeFilter["min_degree, max_degree"]
  Inputs --> Pagination["limit, offset"]

  RegexEngine["Regex Engine\n+ LIKE hint optimizer\n(src/store/store.c:53-112)"]
  GlobToLike["Glob → LIKE SQL\n(tests/test_store_search.c:167-188)"]
  EmbedVectorSearch["Vector semantic search\n(using Nomic code embeddings)"]

  Inputs --> Filters["Filter Processing"]

  NamePattern --> RegexEngine
  QNPattern --> RegexEngine
  FilePattern --> GlobToLike
  SemanticQuery --> EmbedVectorSearch

  RegexEngine --> Filters
  GlobToLike --> Filters
  LabelFilter --> Filters
  DegreeFilter --> Filters
  Pagination --> Filters

  Filters --> SearchSQL["Construct SQL query with filters and scoring"]

  SearchSQL --> SQLite["SQLite nodes / edges / nodes_fts tables"]
```

---

## Performance and Limits

The graph query tools are engineered for high throughput and low latency on large codebases.

| Metric               | Target / Limit             | Notes                                          |
|----------------------|---------------------------|------------------------------------------------|
| Search Latency       | < 10 ms per query          | Via efficient SQLite indexes and prepared stmts|
| BFS Limit Max        | 5000 nodes                | `MCP_BFS_LIMIT_MAX` context-bomb guard [src/mcp/mcp.c:29]() |
| Idle Store Eviction  | 60 seconds                | `STORE_IDLE_TIMEOUT_S` frees SQLite memory [src/mcp/mcp.c:122-124]() |
| Max Message Size     | 10 MB                     | `MCP_MAX_MESSAGE_SIZE` stdio framing limit [src/mcp/mcp.c:138-141]() |

Sources: [src/mcp/mcp.c:12-50](), [src/mcp/mcp.c:120-140](), [src/store/store.c:50-149](), [src/cypher/cypher.c:1-219](), [tests/test_store_search.c:85-188]()

---

This page provides a comprehensive technical overview of the core MCP graph query tools, explaining their filtering capabilities, underlying implementations, data flows, and key functions observed in the referenced source files.

---

# Page: Tracing and Impact Analysis

# Tracing and Impact Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/extract_dbt.c](internal/cbm/extract_dbt.c)
- [src/foundation/constants.h](src/foundation/constants.h)
- [src/mcp/mcp.c](src/mcp/mcp.c)
- [src/store/store.c](src/store/store.c)
- [src/store/store.h](src/store/store.h)
- [tests/test_mcp.c](tests/test_mcp.c)
- [tests/test_store_arch.c](tests/test_store_arch.c)
- [tests/test_store_nodes.c](tests/test_store_nodes.c)
- [tests/test_store_search.c](tests/test_store_search.c)
- [tests/test_vmem.c](tests/test_vmem.c)
- [tests/test_worker_pool.c](tests/test_worker_pool.c)

</details>



This page documents the `trace_call_path` and `detect_changes` MCP tools, which enable analysis of call chains, dependency traversal, and git diff impact mapping on the persistent knowledge graph. These tools allow users to understand the dynamic call landscape, analyze dependency impact, and assess blast radius on code changes through fine-grained graph traversals integrated with git diff information.

For general graph querying without traversal, see [Graph Query Tools (3.2)](). For architecture-level hotspot analysis, see [Architecture and ADR Tools (3.4)]().

---

## Tool Overview

| Tool               | Purpose                  | Key Use Case                                                  |
|--------------------|--------------------------|---------------------------------------------------------------|
| `trace_call_path`  | BFS traversal from a node | Explore "What calls this?", "What does this call?", call chains and dependencies |
| `detect_changes`   | Git diff to symbol mapping | Identify "What symbols changed in my uncommitted code?", compute blast radius impact of PRs |

Both tools feature **risk classification** (CRITICAL/HIGH/MEDIUM/LOW) to indicate impact severity based on call graph distance, supporting prioritization of change reviews.

Sources: [src/mcp/mcp.c:25-30](), [src/store/store.h:61-131]()

---

## trace_call_path Tool

### Purpose

The `trace_call_path` MCP tool performs a breadth-first search (BFS) traversal over the code knowledge graph starting from a specified node. It discovers and returns caller or callee chains depending on the specified direction, capturing call edges (`CALLS`), asynchronous interactions (`ASYNC_CALLS`), and HTTP or RPC service calls (`HTTP_CALLS`).

It produces detailed, hop-by-hop traversal results enriched with edge types, signatures, and risk labels where enabled.

### Call Path Tracing Data Flow

```mermaid
graph LR
    Input["Input: function_name, direction, depth"]
    FindNode["cbm_store_find_node_by_qn\n(Exact QN match)"]
    BFS["cbm_store_traverse_bfs\n(SQLite BFS traversal)"]
    Build["cbm_jsonrpc_format_response\n(Build response with hops + edges)"]
    Response["JSON-RPC response\n(Return hops + edges + impact summary)"]
    Suggestions["cbm_store_find_nodes_by_name\n(Fuzzy/Name fallback)"]

    Input --> FindNode
    FindNode -->|"Node found"| BFS
    FindNode -->|"Not found"| Suggestions
    BFS --> Build
    Build --> Response
    Suggestions --> Response
```

The tool first attempts to locate the root node by exact qualified name lookup. If no exact match is found, the server utilizes `cbm_store_find_nodes_by_name` to provide suggestions. Once the root node is identified, a BFS over the call graph runs, respecting directionality and depth limits.

Sources: [src/mcp/mcp.c:25-28](), [src/store/store.c:114-155](), [src/store/store.h:61-131]()

---

### Parameters

| Parameter          | Type    | Default           | Description                                                    |
|--------------------|---------|-------------------|----------------------------------------------------------------|
| `function_name`    | string  | *required*        | Exact function or node name (qualified name match)            |
| `depth`            | integer | 2                 | Limits BFS traversal depth (controlled by `MCP_DEFAULT_BFS_DEPTH` [src/mcp/mcp.c:26]()) |
| `direction`        | enum    | "outbound"        | `"inbound"` (callers), `"outbound"` (callees), or `"both"`    |
| `limit`            | integer | 100               | Limits nodes per direction (`MCP_BFS_LIMIT` [src/mcp/mcp.c:28]())    |
| `project`          | string  | session default   | The codebase project to run the trace in                       |

The system enforces a hard ceiling for the `limit` parameter via `MCP_BFS_LIMIT_MAX` (5000) to prevent context-bombing AI clients.

Sources: [src/mcp/mcp.c:25-29](), [src/store/store.h:61-131]()

---

### Algorithm

#### BFS Traversal with Edge Type Filtering

```mermaid
graph TB
    Root["Root Node\ncbm_node_t"]
    Queue["BFS Queue\n(cbm_store_traverse_bfs)"]

    subgraph "Edge Types Considered"
        CALLS["CALLS"]
        HTTP["HTTP_CALLS"]
        ASYNC["ASYNC_CALLS"]
    end

    subgraph "Traversal Direction"
        Inbound["direction=inbound\n(Find Callers)"]
        Outbound["direction=outbound\n(Find Callees)"]
        Both["direction=both\n(Both Inbound and Outbound)"]
    end

    Root --> Queue
    Queue --> CALLS
    Queue --> HTTP
    Queue --> ASYNC

    CALLS --> Inbound
    CALLS --> Outbound
    CALLS --> Both

    Inbound --> Hops["cbm_node_hop_t\n(Nodes + Hop Distance)"]
    Outbound --> Hops
    Both --> Hops
```

The BFS algorithm proceeds as follows:

1.  **Initialization:** Start with the root node in a FIFO queue with hop count zero.
2.  **Edge Filtering:** The traversal focuses on call-related edges (`CALLS`, `HTTP_CALLS`, `ASYNC_CALLS`) to find call relationships.
3.  **Directionality:**
    -   `inbound`: Traverses edges where the target is the current node (finding callers).
    -   `outbound`: Traverses edges where the source is the current node (finding callees).
    -   `both`: Traverses both inbound and outbound edges.
4.  **Visit Tracking:** The traversal tracks visited nodes to prevent cycles and redundant visits.
5.  **Hop Attribution:** Each discovered node is tagged with its `hop` distance from the root node.

Sources: [src/store/store.h:61-131](), [src/store/store.c:110-140]()

---

## detect_changes Tool

### Purpose

The `detect_changes` tool bridges the gap between the filesystem (Git) and the knowledge graph. It parses git diffs and maps modified line ranges to specific code entities (Functions, Methods, Classes). It then calculates the "blast radius" by finding all upstream callers that depend on the changed symbols.

### Git Diff to Graph Symbol Mapping

```mermaid
graph TB
    GitDiff["git diff / git status"]
    LineRanges["Extract (File, StartLine, EndLine)"]
    MapSymbols["cbm_store_find_nodes_by_file_overlap\n(Map lines to Nodes)"]

    subgraph "Impact Analysis"
        Trace["cbm_store_traverse_bfs\n(direction=inbound)"]
        BlastRadius["Identify Impacted Callers"]
    end

    GitDiff --> LineRanges
    LineRanges --> MapSymbols
    MapSymbols --> Trace
    Trace --> BlastRadius
```

The tool uses `cbm_store_find_nodes_by_file_overlap` to identify which graph nodes are physically touched by the diff. For each touched node, an `inbound` BFS traversal identifies the transitive closure of affected callers.

Sources: [src/store/store.h:100-130](), [src/mcp/mcp.c:25-30]()

---

## Implementation Details

### Impact Metrics

The system calculates impact using two primary metrics:

1.  **Direct Impact:** Symbols physically modified in the git diff.
2.  **Transitive Impact:** Upstream symbols that call the modified symbols, categorized by hop distance.

The `MCP_DEFAULT_IMPACT_LIMIT` (200) restricts the number of rows returned per symbol to keep the response size manageable for AI context windows [src/mcp/mcp.c:30]().

### Cross-Service Tracing

The `trace_call_path` tool can traverse cross-repo and cross-service edges that represent HTTP and RPC calls, such as:

- `HTTP_CALLS`
- `ASYNC_CALLS`

These allow tracing calls beyond the local repository, if the projects have been indexed with cross-repo intelligence enabled.

### Security and Shell Safety

Since `detect_changes` and tracing often involve executing `git` commands to retrieve diffs, the system uses path validation (`cbm_validate_shell_path_arg`) and executes git with safe `cbm_popen` wrappers to prevent injection attacks or command hijacking.

Sources: [src/mcp/mcp.c:20-40](), [src/pipeline/pass_cross_repo.h:1-20](), [src/pipeline/pass_githistory.c:110-140]()

---

## Performance Characteristics

| Operation          | Implementation                       | Performance                          |
|--------------------|------------------------------------|------------------------------------|
| **QN Lookup**       | `stmt_find_node_by_qn`              | O(log N) via SQLite Index           |
| **BFS Step**        | `stmt_find_edges_by_source` / target | O(K) where K is degree              |
| **Line Mapping**    | `nodes` table line range index      | O(log N + M), where M is overlapping nodes |

The BFS traversal is optimized by caching prepared statements in the `cbm_store_t` handle, such as `stmt_find_edges_by_source` and `stmt_find_edges_by_target`.

Sources: [src/store/store.c:90-147](), [src/store/store.h:100-130]()

---

## Natural Language to Code Entity Space Mapping

### Trace Call Path Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Trace what calls the login function'"]
    end

    subgraph "Code Entity Space"
        Tool["mcp.c: trace_call_path"]
        Store["store.c: cbm_store_find_node_by_qn"]
        Traversal["store.c: cbm_store_traverse_bfs"]
        Edges["store.h: cbm_edge_t (type='CALLS')"]
    end

    UserReq --> Tool
    Tool --> Store
    Store --> Traversal
    Traversal --> Edges
```

### Change Detection Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        ChangeReq["'What is the impact of my current changes?'"]
    end

    subgraph "Code Entity Space"
        Git["git_context.c / mcp.c: detect_changes"]
        Overlap["store.c: cbm_store_find_nodes_by_file_overlap"]
        BFS["store.c: cbm_store_traverse_bfs (inbound)"]
        Node["store.h: cbm_node_t (label='Function')"]
    end

    ChangeReq --> Git
    Git --> Overlap
    Overlap --> Node
    Node --> BFS
```

Sources: [src/mcp/mcp.c:2-30](), [src/store/store.c:1-150](), [src/store/store.h:61-131]()

---

# Summary

The tracing and impact analysis tools `trace_call_path` and `detect_changes` form essential MCP mechanisms for navigating the indexed code knowledge graph. By combining BFS graph traversal with git-aware line-to-symbol mapping, these tools provide fine-grained visibility into call chains and change impact, supporting deeper code understanding and risk-aware workflows.

They leverage core data structures like `cbm_node_t` and `cbm_edge_t`, and the BFS traversal system built into the store layer, while enforcing safety and performance constraints appropriate for real-time IDE and CI integration.

This comprehensive tracing capability completes the graph traversal and change impact story of codebase-memory-mcp as a scalable and insightful MCP server.

Sources: [src/mcp/mcp.c](), [src/store/store.c](), [src/store/store.h]()

---

# Page: Architecture and ADR Tools

# Architecture and ADR Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/extract_dbt.c](internal/cbm/extract_dbt.c)
- [src/foundation/constants.h](src/foundation/constants.h)
- [src/mcp/mcp.c](src/mcp/mcp.c)
- [src/store/store.c](src/store/store.c)
- [src/store/store.h](src/store/store.h)
- [tests/test_mcp.c](tests/test_mcp.c)
- [tests/test_store_arch.c](tests/test_store_arch.c)
- [tests/test_store_nodes.c](tests/test_store_nodes.c)
- [tests/test_store_search.c](tests/test_store_search.c)
- [tests/test_vmem.c](tests/test_vmem.c)
- [tests/test_worker_pool.c](tests/test_worker_pool.c)

</details>



## Purpose and Scope

This page documents the two MCP tools providing high-level architectural analysis and documentation support:

- **`get_architecture`**: Offers synthesized architectural insights computed from the code knowledge graph. It helps identify hotspots, community clusters, service boundaries, and multiple other architectural aspects.
- **`manage_adr`**: Provides persistent storage and management for Architecture Decision Records (ADRs) inside the project’s SQLite code knowledge graph, enabling CRUD operations on architectural documentation.

These tools elevate raw graph data into structured architectural views and maintain architectural rationale as first-class artifacts integrated into the codebase knowledge.

---

## Tool: get_architecture

### Overview

The `get_architecture` tool queries the SQLite graph store representing the indexed codebase. It synthesizes multiple architectural aspects from raw graph data and indexing artifacts. It can return either all aspects or any subset, supporting rich architectural overviews.

Rather than exposing raw graph elements like nodes and edges, it computes higher-level views such as:

- Language distribution statistics
- Packages ranked by node count and coupling (fan-in/fan-out)
- Recognized entry points flagged by indexing passes
- Routes extracted from nodes labeled as `Route`
- Hotspots based on in-degree `CALLS` edges
- Cross-package call boundaries
- Service communication via HTTP and async calls
- Functional clusters derived from Louvain community detection
- File tree structure derived from path analysis
- Embedded ADR content for architectural documentation context

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `aspects` | Array of strings | No | `["all"]` | Architectural aspects to include. Valid values include `"all"`, `"languages"`, `"packages"`, `"entry_points"`, `"routes"`, `"hotspots"`, `"boundaries"`, `"services"`, `"layers"`, `"clusters"`, `"file_tree"`, `"adr"` |
| `project` | String | No | Session default | Project name to analyze |

### Architectural Aspects

- **languages**: Counts files by language derived from node `file_path` properties, reporting distribution percentages.
- **packages**: Top-level packages ranked by node count, inbound (fan-in), and outbound (fan-out) `CALLS` edges to measure coupling.
- **entry_points**: Functions marked as entry points via a JSON `is_entry_point` property.
- **routes**: Nodes labeled `Route` encoding HTTP method, path, and handler from properties like `method`, `path`, and `handler`.
- **hotspots**: Functions sorted by inbound `CALLS` edges highlighting widely called or critical functions.
- **boundaries**: Cross-package `CALLS` edge volumes reflecting architectural boundaries and coupling.
- **services**: Cross-service call edges of types like `HTTP_CALLS`, `ASYNC_CALLS` modeling API and messaging communication.
- **layers**: Package-level layer inference heuristics based on naming conventions.
- **clusters**: Louvain detected community modules, represented by `MEMBER_OF` edges to community nodes.
- **file_tree**: Hierarchical source directory tree constructed from node file paths.
- **adr**: Embedded Architecture Decision Record content (same data served by `manage_adr`).

---

## Tool: manage_adr

### Overview

The `manage_adr` tool provides full Create, Read, Update, Delete (CRUD) management of the Architecture Decision Record (ADR) content. ADRs are stored as markdown documents inside a dedicated table in the project’s SQLite database, ensuring persistence across indexing runs.

This integration prevents loss of architectural rationale by embedding ADR content tightly within the persistent knowledge graph.

### ADR Document Structure

ADRs are markdown documents consisting of **exactly six canonical sections** in order:

1. `## PURPOSE` — What the system does and why it exists.
2. `## STACK` — Technology choices and rationale.
3. `## ARCHITECTURE` — High-level structure, components, boundaries.
4. `## PATTERNS` — Coding conventions, design patterns.
5. `## TRADEOFFS` — Known compromises and technical debt.
6. `## PHILOSOPHY` — Guiding principles.

**Constraints:**

- All six sections are required on create or update.
- Section headers must strictly follow the `## SECTION` format.
- Total content length must not exceed 8,000 characters.
- Section content is validated and normalized before storage.

### Parameters

| Parameter | Type | Required | Modes affected | Description |
|-----------|------|----------|----------------|-------------|
| `mode` | string | Yes | All | Operation type: `"get"`, `"store"`, `"update"`, `"delete"` |
| `project` | string | No | All | Target project, defaulting to session project |
| `content` | string | Yes in `store` | Store | Full ADR markdown document including all 6 sections |
| `sections` | object | Yes in `update` | Update | Map of section names to updated content |
| `include` | array | No | Get | List of sections to include in the response |

---

## Data Flow and Architecture

### Architecture Analysis Data Flow

This diagram illustrates the flow from AI client requests for architectural data through MCP server handlers into the SQLite graph store, synthesizing architectural aspects from graph schema tables and indexing artifacts.

```mermaid
graph TB
    Client["AI Client<br/>(Claude, Cursor, ... )"]
    MCPHandler["cbm_mcp_handle_get_architecture<br/>(src/mcp/mcp.c)"]
    GraphStore["cbm_store_t SQLite Graph Store<br/>(src/store/store.c)"]

    subgraph CodeEntities["SQLite Code Entity Space"]
        Nodes["nodes table<br/>(labels like Function, Route, Package)"]
        Edges["edges table<br/>(types CALLS, HTTP_CALLS, MEMBER_OF, etc.)"]
        ADRTable["adr table<br/>(project, content)"]
    end

    subgraph ArchAggregators["Architectural Aggregation Logic"]
        Hotspots["Function Hotspots:<br/>In-degree CALLS counts (cbm_store_batch_count_degrees)"]
        Communities["Community Clusters:<br/>MEMBER_OF edges (from Louvain pass)"]
        EntryPoints["Entry Points:<br/>Nodes with 'is_entry_point' flag"]
        Routes["Route Nodes:<br/>Nodes labeled 'Route', with HTTP method/path"]
        Packages["Package coupling and rankings"]
        Layers["Layer classification heuristics"]
        Boundaries["Cross-package CALLS edge aggregates"]
        Services["Cross-service communication edges"]
        FileTree["File system hierarchy from file_path"]
    end

    Client -->|Request Architectures| MCPHandler
    MCPHandler -->|Queries| GraphStore
    GraphStore --> Nodes
    GraphStore --> Edges
    GraphStore --> ADRTable

    Nodes -->|Filters and counts| EntryPoints
    Nodes --> Routes
    Edges --> Hotspots
    Edges --> Communities
    Edges --> Boundaries
    Edges --> Services

    MCPHandler --> Hotspots
    MCPHandler --> Communities
    MCPHandler --> EntryPoints
    MCPHandler --> Routes
    MCPHandler --> Packages
    MCPHandler --> Layers
    MCPHandler --> Boundaries
    MCPHandler --> Services
    MCPHandler --> FileTree
    MCPHandler --> ADRTable

    MCPHandler -->|Architectural JSON| Client
```

### ADR Management and Validation Workflow

The flow for ADR management begins with client requests entering the MCP handler, which performs rigorous validation of section headers and length constraints before persisting or retrieving content from the SQLite `adr` table.

```mermaid
graph TB
    Client["AI Client<br/>(ADR management)"]
    ADRHandler["cbm_mcp_handle_manage_adr<br/>(src/mcp/mcp.c)"]

    subgraph Validation["ADR Content Validation"]
        HeaderCheck["Regex verify 6 section headers<br/>(## PURPOSE, ## STACK, etc.)"]
        LengthCheck["Assert content < 8000 chars"]
    end

    subgraph Persistence["SQLite ADR Operations"]
        InsertUpdate["cbm_store_upsert_adr<br/>(src/store/store.c)"]
        Retrieve["cbm_store_get_adr<br/>(src/store/store.c)"]
        Delete["cbm_store_delete_adr<br/>(src/store/store.c)"]
    end

    Client -->|mode='store' + content| ADRHandler
    ADRHandler --> HeaderCheck
    HeaderCheck --> LengthCheck
    LengthCheck --> InsertUpdate
    InsertUpdate --> DB["SQLite: adr table"]

    Client -->|mode='get'| ADRHandler
    ADRHandler --> Retrieve
    Retrieve --> Client

    Client -->|mode='delete'| ADRHandler
    ADRHandler --> Delete
    Delete --> DB
```

---

## Implementation Details

### Hotspot Detection

Hotspots identify functions heavily used by other parts of the system, measured by the number of incoming `CALLS` edges. The core function used is:

- `cbm_store_batch_count_degrees(cbm_store_t *s, int64_t *node_ids, int id_count, const char *edge_type, int *out_in, int *out_out)`

which returns in-degree and out-degree counts filtered by edge type, e.g., `CALLS`. This enables ranking of functions by fan-in, exposing critical code usage areas.

### Community Detection (Clusters)

Communities are derived from the Louvain clustering algorithm executed during indexing (Pass 6). It generates `MEMBER_OF` edges connecting code nodes to cluster "Community" nodes.

`get_architecture` queries these edges and nodes to report module boundaries and clusters, helping understand functional groupings without re-running computationally expensive clustering live.

### ADR Persistence and Structure

ADR data is persisted in the SQLite `adr` table keyed by project name. Operations such as upsert, retrieval, and deletion are performed via corresponding prepared SQL statements inside the `cbm_store` abstraction.

The ADR markdown itself is carefully validated for:

- Presence of all six required sections
- Proper Markdown header syntax for sections
- Total length capped to 8,000 characters

This ensures architectural documentation remains structured, consistent, and manageable within the SPA.

---

## Error Handling and Constraints

| Error Condition | Source | Resolution/Behavior |
|-----------------|--------|--------------------|
| Missing ADR Sections | `src/mcp/mcp.c` | Reject `store` or `update` with detailed error if not all 6 required section headers (`## SECTION`) are present |
| ADR Content Too Long | `src/mcp/mcp.c` | Reject content exceeding length limit (8,000 characters) on `store` or `update` |
| Project Not Found in SQLite | `src/store/store.c` | Return error if project metadata node not found during queries |
| SQLite Busy/Locked | `src/store/store.c` | SQLite storage uses WAL mode and retries to mitigate concurrency conflicts |
| Invalid JSON-RPC Request or Method | `src/mcp/mcp.c` | Return JSON-RPC standard error object for parse errors or unknown method invocation |

---

## Sources

- [src/mcp/mcp.c:10-21]()
- [src/mcp/mcp.c:114]()
- [src/mcp/mcp.c:116-119]()
- [src/store/store.c:108-147]()
- [src/store/store.c:138-144]()
- [src/store/store.h:29-54]()
- [src/store/store.h:101-106]()
- [src/pipeline/pass_githistory.c:1-9]()
- [tests/test_store_arch.c:143-158]()

---

# Page: Code Access Tools

# Code Access Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/extract_dbt.c](internal/cbm/extract_dbt.c)
- [src/foundation/constants.h](src/foundation/constants.h)
- [src/mcp/mcp.c](src/mcp/mcp.c)
- [src/store/store.c](src/store/store.c)
- [src/store/store.h](src/store/store.h)
- [src/ui/http_server.c](src/ui/http_server.c)
- [src/ui/http_server.h](src/ui/http_server.h)
- [src/ui/httpd.c](src/ui/httpd.c)
- [src/ui/httpd.h](src/ui/httpd.h)
- [src/ui/layout3d.c](src/ui/layout3d.c)
- [tests/test_httpd.c](tests/test_httpd.c)
- [tests/test_mcp.c](tests/test_mcp.c)
- [tests/test_store_arch.c](tests/test_store_arch.c)
- [tests/test_store_nodes.c](tests/test_store_nodes.c)
- [tests/test_store_search.c](tests/test_store_search.c)
- [tests/test_ui.c](tests/test_ui.c)
- [tests/test_vmem.c](tests/test_vmem.c)
- [tests/test_worker_pool.c](tests/test_worker_pool.c)

</details>



This page documents the MCP tools that provide direct, text-aware access to source code content within indexed projects. These tools — primarily `search_code`, `get_code_snippet`, `get_file_outline`, and `ingest_traces` — enable text and regex search, qualified-name lookup, source outlines, and ingestion of OTLP traces, respectively. By bridging the structural knowledge graph with raw file content and external traces, they enable powerful sub-millisecond contextual retrieval essential for code comprehension, navigation, and analysis.

---

## Overview

The **Code Access Tools** serve as a suite of MCP methods designed for:

- **Text or Regex Search (`search_code`)**: Grep-like search over the source files of an indexed project with pattern matching and file glob filtering.
- **Qualified Name Lookup and Snippet Retrieval (`get_code_snippet`)**: Exact or suffix-based resolution of code entities by fully qualified or short names, with corresponding source code extraction.
- **File Structural Outlines (`get_file_outline`)**: Retrieving compact outlines of a source file’s structural units (functions, classes, etc.), supporting navigation and summarization.
- **OTLP Trace Ingestion (`ingest_traces`)**: Processing OpenTelemetry Protocol (OTLP) trace data into the knowledge graph for cross-cutting code/tracing analysis.

These tools operate as leaf-level services in the MCP server, tightly integrated with the SQLite graph store and underlying filesystem. They enable clients—ranging from AI coding assistants to IDE plugins—to translate natural language requests into precise code snippets or search results augmented by structural metadata.

---

## Tool Architecture and Data Flow

The following diagram illustrates the layered architecture and data flow of the code access tools within the MCP server context, focusing on bridging from the "Natural Language Space" (user queries, AI agents) into the "Code Entity Space" (knowledge graph storage and on-disk source code).

### Code Access Tools Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        Client["AI Assistant / MCP Client"]
        NLQ["Natural Language Query (e.g. 'find usage of Foo')"]
    end

    subgraph "MCP Server Layer (src/mcp/mcp.c)"
        Dispatcher["JSON-RPC Dispatcher (cbm_jsonrpc_parse)"]
        SC["search_code Handler"]
        GCS["get_code_snippet Handler"]
        FO["get_file_outline Handler"]
        IT["ingest_traces Handler"]
    end

    subgraph "Code Entity Space"
        subgraph "SQLite Graph Store (src/store/store.c)"
            GraphDB["cbm_store_t SQLite DB"]
            Nodes["nodes Table"]
            Edges["edges Table"]
            Projects["projects Table"]
        end
        
        subgraph "Filesystem"
            FS["Indexed Project Source Files"]
        end

        subgraph "External Traces"
            OTLP["OTLP Trace Data"]
        end
    end

    Client -->|MCP Request| Dispatcher
    Dispatcher --> SC
    Dispatcher --> GCS
    Dispatcher --> FO
    Dispatcher --> IT

    SC -->|Project root path lookup| Projects
    SC -->|Scan files by regex/text| FS

    GCS -->|Lookup node by QN| Nodes
    GCS -->|Node degree calculation| Edges
    GCS -->|Read source lines| FS

    FO -->|Find file nodes and structure| Nodes
    FO -->|Read source lines| FS

    IT -->|Process OTLP spans| OTLP
    IT -->|Persist traces as edges and nodes| GraphDB
```

This flow contextualizes how client natural language requests enter the MCP server, which dispatches to appropriate handlers leveraging the persistent graph store and project files. The code access tools emphasize retrieval of text fragments, outlines, or trace-based metadata augmenting the core knowledge graph.

Sources: [src/mcp/mcp.c:40-192](), [src/store/store.c:115-154](), [src/store/store.h:18-88](), [src/ui/http_server.c:1-181]()

---

## search_code Tool

The `search_code` tool provides grep-like text or regex searching capabilities over the files of a given indexed project.

### Input Parameters

| Parameter       | Type     | Description                                                  |
|-----------------|----------|--------------------------------------------------------------|
| `pattern`       | string   | The text or regular expression pattern to search for          |
| `regex`         | boolean  | If true, interprets `pattern` as a POSIX Extended Regular Expression (ERE) |
| `file_pattern`  | string   | Glob pattern filter applied to file paths (e.g., `*.py`)      |
| `case_sensitive`| boolean  | If true, matching is case-sensitive                             |
| `limit`         | integer  | Maximum number of matching snippets to return (default 10)     |
| `project`       | string   | The project namespace to search within                         |

### Implementation Details

- **Resolving Project Root**: Uses the `projects` table in SQLite to get the `root_path` directory for the indexed project [src/store/store.c:145-148]().
- **File Discovery & Filtering**: Integrates with the discovery subsystem to identify files in the project directory, applying `.gitignore` or `.cbmignore` rules and any user file filters to reduce search scope [src/mcp/mcp.c:50-80]().
- **Pattern Matching**:  
  - For **text searches**, simple substring search is used.  
  - For **regex searches**, the tool employs portable regex functions `cbm_regcomp`, `cbm_regexec` with compiled POSIX ERE, provided by the compatibility regex layer [src/foundation/compat_regex.h]() (referenced).
- **Result Generation**: On each match, it captures the matching line plus surrounding lines as a snippet with context, formatted as a JSON text result for MCP output [src/mcp/mcp.h:57-57]().

The tool respects a maximum output size limit (`MCP_SEARCH_OUTPUT_MAX`) to prevent excessive result payload sizes.

Sources: [src/mcp/mcp.c:40-80](), [src/mcp/mcp.h:57-57](), [src/store/store.c:145-148]()

---

## get_code_snippet Tool

The `get_code_snippet` tool enables retrieval of source code corresponding to a specific code entity, identified by its qualified name or other identifiers.

### Lookup Strategy

1. **Exact Qualified Name Lookup**: Uses a prepared SQLite statement `stmt_find_node_by_qn` to find nodes with matching fully qualified names [src/store/store.c:116-116]().
2. **Fallback Suffix Match**: `cbm_store_find_nodes_by_qn_suffix` finds nodes whose qualified names end with the given suffix, useful when only a short name is available [src/store/store.h:100-106]().
3. **Name Match Lookup**: Falls back to name-only searches within a project using `stmt_find_nodes_by_name` when QN lookups fail [src/store/store.c:119-119]().

### Snippet Retrieval

- Once a node (`cbm_node_t`) is resolved, the tool extracts the `file_path`, `start_line`, and `end_line` for the source location.
- It enforces a maximum snippet length cap (`MCP_SNIPPET_MAX_LINES` = 500 lines) to mitigate large context flooding [src/mcp/mcp.c:31-31]().
- Calls `cbm_store_node_degree` to retrieve the CALLS edge in-degree and out-degree for caller/callee context [src/store/store.h:108-110]().
- Reads the relevant source lines from the filesystem under the project root path for return.
- Formats the snippet JSON using the MCP compact output routines.

### Data Flow Diagram: QN to Snippet

```mermaid
graph LR
    QN["Qualified Name (string)"] -->|stmt_find_node_by_qn| NodeID["cbm_node_t.id"]
    NodeID -->|fetch file_path, start_line, end_line| Location["Source Location Metadata"]
    NodeID -->|cbm_store_node_degree| Degree["Caller/Callee degree"]
    Location -->|read lines from file| SourceFile["Project Source File on Disk"]
    Degree -->|"Enrich snippet metadata"| Snippet["Source code snippet + metadata"]
```

Sources: [src/mcp/mcp.c:31-32, 145-192](), [src/store/store.c:116-119](), [src/store/store.h:39-49, 108-112]()

---

## get_file_outline Tool

This tool generates a structured outline of a source file's code entities — functions, classes, types, methods, etc. — supporting client-side navigation or display.

### Functionality

- Queries the `nodes` table for all semantic entities within the specified file path in a project.
- Extracts name, label, qualified name, and line ranges.
- Builds a tree or list representing the file’s structural content.

### Implementation Highlights

- Uses scoped queries over `nodes` constrained by `.project` and `.file_path`.
- Limits output sizes for performance and practicality (`CBM_STORE_FILE_OUTLINE_MAX_LIMIT`) [src/store/store.h:31-33]().
- Enforces cancellation callbacks to abort long queries.
- Reads source text to annotate outlines with snippet previews or code excerpts.

Sources: [src/store/store.h:31-57](), [src/mcp/mcp.c:160-190]() (implied)

---

## ingest_traces Tool

The `ingest_traces` tool ingests OpenTelemetry Protocol (OTLP) traces into the knowledge graph to augment code with dynamic execution data, enabling trace-based analysis and impact tracking.

### Outline

- Accepts OTLP JSON or protobuf-formatted trace data from external sources.
- Parses traces and correlates spans to code entities via qualified names or identifiers.
- Inserts new nodes and edges representing trace spans and cross-service calls into the SQLite store.
- Supports trace-augmented impact analysis and visualizations (tightly coupled with UI and graph traversal tools).

This ingestion is crucial for cross-cutting insights connecting static code structure with runtime behaviors.

Sources: [src/mcp/mcp.c:80-120]() (general MCP context), [src/ui/http_server.c:10-11]()

---

## Technical Details and Key Components

### SQLite Prepared Statements (cbm_store_t)

The core graph store provides optimized prepared statements facilitating sub-millisecond lookups and insertions crucial for code access tools:

| Statement Name                  | Purpose                                            | Source Location           |
|--------------------------------|---------------------------------------------------|---------------------------|
| `stmt_find_node_by_qn`          | Lookup a node by qualified name                    | [src/store/store.c:121]   |
| `stmt_find_nodes_by_name`       | Lookup nodes by short name                          | [src/store/store.c:118]   |
| `stmt_find_nodes_by_file`       | Retrieve nodes contained in a file                 | [src/store/store.c:121]   |
| `stmt_get_project`              | Retrieve project root path                          | [src/store/store.c:139]   |
| `stmt_upsert_node`, `stmt_insert_edge` | Node and edge insertion for trace ingestion and updates | [src/store/store.c:120, 134] |

The store handle (`cbm_store_t`) manages SQLite connections and cached SQL statements, and abstract users never manipulate SQLite internals directly [src/store/store.h:18-60]().

### Output Formatting

- Textual results like code snippets and outlines are serialized through the `cbm_sb_t` string builder abstraction [src/mcp/compact_out.c:11-40]().
- MCP uses `yyjson` with specific flags (`YYJSON_WRITE_ALLOW_INVALID_UNICODE`) to safely encode possibly malformed source code into JSON, preserving the response stability [src/mcp/mcp.c:135-139]().

### Cancellation and Safety Features

- Queries respect cancellation functions to abort long-running scans.
- Snippet retrieval is capped by `MCP_SNIPPET_MAX_LINES = 500` lines to prevent resource exhaustion or large token usage in AI clients.
- Regex searches use a compatibility abstraction that safely compiles and executes patterns [src/foundation/compat_regex.h:1-20]().
- The system accounts for gradual fallback lookup matching, improving user experience when exact QN is unknown.

Sources: [src/mcp/compact_out.c:11-40](), [src/mcp/mcp.c:135-192](), [src/foundation/compat_regex.h](), [src/store/store.c:108-154]()

---

## Related Concepts and Integration

- The `search_code` and `get_code_snippet` tools leverage the core **knowledge graph schema**, which models nodes (entities) and edges (relations) with properties stored as JSON blobs [src/store/store.h:30-70]().
- The **qualified name (QN)** concept enables stable node identification even across projects [1.2].
- The **file watcher** and **indexing pipeline** asynchronously update the SQLite store and file contents to keep these tools’ results up-to-date [5.7, 5.4].
- The **UI server** (`http_server.c`) exposes these endpoints internally for graph visualization and interactive code browsing [src/ui/http_server.c:1-181]().

---

# Summary

The **Code Access Tools** in the MCP server enable efficient and precise bridging from user natural language or structural queries deep into the underlying codebase, combining:

- Powerful file content search with regex and glob filtering.
- Robust qualified name and suffix-based code entity resolution.
- On-demand, context-rich source code snippet extraction.
- Retrieval of structural outlines supporting code navigation.
- OTLP trace ingestion linking runtime data to static entities.

Combined with the graph knowledge base and filesystem integration, they provide foundational capabilities enabling AI assistants and IDE integrations to understand and present the code effectively.

---

# References

- [src/mcp/mcp.c:1-192]()
- [src/store/store.c:115-154]()
- [src/store/store.h:15-130]()
- [src/mcp/compact_out.c:11-40]()
- [src/ui/http_server.c:1-181]()
- [src/foundation/compat_regex.h]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/smoke-test.sh](scripts/smoke-test.sh)
- [src/cli/cli.c](src/cli/cli.c)
- [src/cli/cli.h](src/cli/cli.h)
- [src/cli/hook_augment.c](src/cli/hook_augment.c)
- [src/main.c](src/main.c)
- [tests/test_cli.c](tests/test_cli.c)

</details>



This page provides a high-level overview of the command-line interface (CLI) usage for the `codebase-memory-mcp` binary. It covers the main commands: `install`, `uninstall`, `update`, `config`, `hook-augment`, the generic `cli` tool mode, and the version/self-update mechanism. For detailed explanations and implementation specifics, refer to the linked child pages covering client adapters, agent profiles, and configuration file editing.

---

## Command Dispatch Overview

When `codebase-memory-mcp` is invoked with command-line arguments, it dispatches to the relevant handler based on the first argument. If no recognized subcommand is provided, it runs the MCP server on stdio using JSON-RPC 2.0.

```mermaid
flowchart TD
    A["main(argc, argv)"] --> B{"argv[1]?"}
    B -- "--version" --> B1["Print version and exit"]
    B -- "install" --> C["cbm_cli_install(args)"]
    B -- "uninstall" --> D["cbm_cli_uninstall(args)"]
    B -- "update" --> E["cbm_cli_update(args)"]
    B -- "cli" --> F["run_cli(args)"]
    B -- "hook-augment" --> H["cbm_cmd_hook_augment()"]
    B -- "config" --> I["cbm_cli_config(args)"]
    B -- "(none/other)" --> G["Start MCP server"]
    G --> G1["cbm_mcp_server_new()"]
    G1 --> G2["cbm_mcp_server_run()"]
```

- Dispatching occurs in `src/main.c`, inspecting `argv[1]` and selecting handlers accordingly.
- The `hook-augment` command is implemented as a lightweight augmenter to integrate with AI coding environments without blocking progress.
- The generic `cli` subcommand runs individual MCP tools with JSON argument parsing.

Sources: [src/main.c:250-300](), [src/cli/hook_augment.c:1-17](), [src/cli/cli.h:35]()

---

## CLI Commands

### `--version`

Outputs the current version of the binary and exits.

```bash
codebase-memory-mcp --version
```

- Uses the `CBM_VERSION` macro (usually set at build time, defaults to `"dev"`).
- Can be queried programmatically via `cbm_cli_get_version()` and set with `cbm_cli_set_version()`.

Sources: [src/cli/cli.c:99-101](), [src/cli/cli.h:21-26]()

---

### `install`

Installs MCP integration by registering the binary as an MCP server with supported AI agents and editors, and installing skill files.

```bash
codebase-memory-mcp install [--dry-run] [--force] [--yes]
```

- Detects user shell RC files (e.g., `.bashrc`, `.zshrc`) for environment setup using `cbm_detect_shell_rc`.
- Installs skill files (e.g., `SKILL.md`) into directories like `~/.claude/skills/`.
- Handles per-agent MCP registration:
  - Claude Code hooks via `cbm_upsert_claude_hooks`.
  - Editor MCP config installs for Cursor/Windsurf/Gemini (`cbm_install_editor_mcp`), VS Code (`cbm_install_vscode_mcp`), Zed (`cbm_install_zed_mcp`).
- The entire publish operation uses a transactional activation sequence (`cbm_activation_transaction_t`) to guarantee atomicity and rollback on failure.

Sources: [src/cli/cli.h:72](), [src/cli/cli.h:114-120](), [src/cli/cli.h:129-147](), [src/cli/cli.h:150-165](), [src/cli/cli.h:180-190](), [src/cli/activation_transaction.h:60-81]()

---

### `uninstall`

Removes MCP registrations and skill files.

```bash
codebase-memory-mcp uninstall [--dry-run]
```

- Removes editor MCP config entries only if the current binary matches installed paths (to avoid erroneous removals).
- Deletes installed skill files.

Sources: [src/cli/cli.h:118-133]()

---

### `update`

Self-updates the installed binary, validating integrity and ensuring safe replacement.

```bash
codebase-memory-mcp update [--dry-run]
```

- Compares current and candidate versions using `cbm_compare_versions` which handles semver with `v` prefixes and `-dev` suffixes.
- Uses a transactional maintenance lock to drain active MCP sessions before a binary swap.
- Performs an atomic binary replacement using platform-appropriate rename strategies.
- On Windows, uses a custom rename workaround (`config_posix_rename_handle`) to handle open file locks.

Sources: [src/cli/cli.h:65, 105-115](), [src/cli/cli.c:150-190](), [src/cli/config_text_edit.c:100-115]()

---

### `config`

Manages persistent runtime configuration such as UI enablement and port settings.

- Configuration is stored in `~/.cache/codebase-memory-mcp/config.json`.
- Read-modify-write operations use `yyjson` and careful file replacement to preserve formatting and atomicity.

For detailed config file editing mechanisms, see child page [Configuration File Editing](#4.2).

Sources: [src/ui/config.c:35-41](), [src/cli/config_text_edit.c:100-115]()

---

### `hook-augment`

A non-blocking lifecycle and search context augmenter used primarily by Claude Code for `PreToolUse` hooks.

```bash
codebase-memory-mcp hook-augment
```

- Reads a limited hook payload from stdin.
- Extracts identifier-like tokens to run `search_graph` queries for relevant symbols.
- Emits context-only augmentations without blocking or failing the underlying tool.
- Implements an in-process hard deadline (default 2000ms, configurable) to avoid stalls using OS timers and signals.
- Logs deadline timeouts for observability but suppresses output to upstream commands to ensure non-interference.

Sources: [src/cli/hook_augment.c:1-170]()

---

### `cli` Tool Mode

Invokes a single MCP tool with JSON-typed arguments parsed from flags or files.

```bash
codebase-memory-mcp cli <tool_name> [flags]
```

- Parses CLI flags into JSON arguments objects using tool input schemas.
- Supports common flags like `--quiet`, `--progress`, `--verbose`, and `--json`.
- Designed for one-shot command execution with progress feedback and error inspection.
- Inspects tool result envelopes for error flags (`isError: true`) for exit code determination.

Sources: [src/cli/cli.h:40-57](), [src/cli/cli.h:145-160](), [src/main.c:185-232]()

---

## CLI to Code Entity Mapping

This diagram relates natural language CLI elements to their main code entities and files, bridging user concepts and implementation.

```mermaid
graph LR
  subgraph CLI Concepts
    CLI_Install["install"]
    CLI_Uninstall["uninstall"]
    CLI_Update["update"]
    CLI_Config["config"]
    CLI_HookAugment["hook-augment"]
    CLI_CliTool["cli <tool_name>"]
    CLI_Version["--version"]
  end

  subgraph Code Entities
    CE_cbm_cli_install["cbm_cli_install()"]
    CE_cbm_cli_uninstall["cbm_cli_uninstall()"]
    CE_cbm_cli_update["cbm_cli_update()"]
    CE_cbm_cli_config["cbm_cli_config()"]
    CE_cmb_cmd_hook_augment["cbm_cmd_hook_augment()"]
    CE_run_cli["run_cli()"]
    CE_cbm_cli_print_version["cbm_cli_get_version(), cbm_cli_set_version()"]
    CE_ActTx["cbm_activation_transaction_t / activation_transaction.c"]
    CE_ConfigEdit["config_json_like.c / config_yaml_edit.c / config_toml_edit.c"]
    CE_CliParser["cbm_cli_build_args_json()"]
  end

  CLI_Install --> CE_cbm_cli_install
  CLI_Uninstall --> CE_cbm_cli_uninstall
  CLI_Update --> CE_cbm_cli_update
  CLI_Config --> CE_cbm_cli_config
  CLI_HookAugment --> CE_cmb_cmd_hook_augment
  CLI_CliTool --> CE_run_cli
  CLI_Version --> CE_cbm_cli_print_version

  CE_cbm_cli_install -- uses --> CE_ActTx
  CLI_Config -- calls --> CE_ConfigEdit
  CLI_CliTool -- uses --> CE_CliParser
```

Sources: [src/cli/cli.c:1-200](), [src/cli/cli.h:20-100](), [src/cli/hook_augment.c:1-170]()

---

## Related Child Pages

- [Client Adapters and Agent Profiles](#4.1)  
  Learn how AI agents and editors are detected, adapter config is written, and tiered evidence profiles are managed for different client capabilities.

- [Configuration File Editing](#4.2)  
  Explore the surgical JSON/JSONC/YAML/TOML editors and path-based config upserts that preserve user formatting.

- [Runtime Configuration and Logging](#4.3)  
  Understand runtime config storage, get/set/reset operations, logging subsystem, and progress display control.

---

## Exit Codes Summary

| Exit Code                  | Meaning                                                                          |
|----------------------------|----------------------------------------------------------------------------------|
| `EXIT_SUCCESS` (0)          | Operation completed successfully.                                                |
| `EXIT_FAILURE` (1)          | General error or user cancellation.                                             |
| `CLI_ACTIVATION_PARTIAL` (2)| Partial activation where some config changes succeeded but binary swap failed.   |

Source: [src/cli/cli.c:41-50]()

---

This overview connects command usage with the underlying code implementation, exposing the main CLI workflows including installation, uninstallation, update, configuration, tool invocation, and augmentation hooks. For deeper understanding, the linked child pages provide comprehensive technical details for client adapters, configuration management, and runtime services.

Sources:  
[src/main.c:250-300](), [src/cli/cli.c:1-200](), [src/cli/cli.h:20-100](), [src/cli/hook_augment.c:1-170](), [src/ui/config.c:20-50](), [src/cli/config_text_edit.c:100-115]()

---

# Page: Client Adapters and Agent Profiles

# Client Adapters and Agent Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/agent_clients.c](src/cli/agent_clients.c)
- [src/cli/agent_clients.h](src/cli/agent_clients.h)
- [src/cli/agent_profiles.c](src/cli/agent_profiles.c)
- [src/cli/agent_profiles.h](src/cli/agent_profiles.h)
- [src/cli/client_adapter.c](src/cli/client_adapter.c)
- [src/cli/client_adapter.h](src/cli/client_adapter.h)
- [src/mcp/mcp.h](src/mcp/mcp.h)
- [tests/test_agent_clients.c](tests/test_agent_clients.c)
- [tests/test_agent_profiles.c](tests/test_agent_profiles.c)

</details>



This document details the implementation and interaction of three core components in the `codebase-memory-mcp` project related to client integration with the MCP (Model Context Protocol) server: `client_adapter.c`, `agent_clients.c`, and `agent_profiles.c`. These modules are responsible for detecting supported client agents, generating and managing per-client MCP configurations, and defining tiered evidence profiles—Scout, Verify, and Auditor—that specify allowed MCP tool usage boundaries.

---

## Purpose and Scope

The MCP server exposes a rich set of graph analysis tools to clients. Since various clients and AI agents integrate differently, this layer adapts and manages client-specific MCP profiles, ensuring clients do not drift from the authorized toolset, and facilitating per-client configuration management. This page covers:

- How clients (agents) are detected and resolved to their user configuration paths.
- How MCP configuration snippets are programmatically generated per client.
- How tiered, read-only agent profiles expose graduated access to the MCP toolset for usage evidence and trust levels.
- The data flow and key functions driving these processes.

This page is a leaf node in the CLI Reference section and elaborates in full technical detail without child pages.

---

## 1. Agent Clients: Detection and Per-Client MCP Configuration

### Overview

`agent_clients.c` maintains a table-driven registry of known agent clients (e.g., Qoder, Kimi, Rovo Dev, Tabnine). Each client profile encodes:

- A stable client ID enumeration.
- A stable textual ID and display name.
- Stability level (e.g., stable, conditional, opt-in).
- Capability bit flags (MCP support, instructions, skill, hooks, agent features).
- A known detection binary name or command.
- Callbacks for installing or removing MCP configuration edits.

This design isolates detection and management logic per client in a strongly-typed registry for deterministic, reproducible handling.

### Agent Detection

Detection routines use client-supplied probe callbacks encapsulated in `cbm_agent_client_resolve_options_t`, which includes:

- Paths and commands presence check functions (`path_exists` and `command_exists`).
- Context pointers for extensibility.
- User environment special paths like `home_dir`, `xdg_config_home`, `appdata_dir`.

Clients define expected base configuration paths (e.g., `$HOME/.config/qoder/config.json`). Detection proceeds by probing these well-known config locations and executable commands. A lexical path normalization routine handles platform-specific quirks (including Windows path separator normalization).

### Configuration Path Resolution

For each known agent, function `cbm_agent_client_resolve_path` computes the anticipated configuration file path on disk where MCP-related entries should be injected or removed safely. It returns 0 for success or error codes for unsupported or ambiguous scenarios.

The resolved path is then used downstream by the MCP edit callbacks.

### MCP Configuration Installation and Removal

Each profile includes an install (and remove) callback:

- When installing, the MCP adapter edits the client's config file to add or update the MCP configuration entry that enables the agent's MCP integration.
- Removal reverses this edit, cleaning only the entries owned by this tool (ownership guaranteed by metadata and containment rules).

Edits are performed using generic "owned block" semantics combining specialized config editors (JSON, YAML, TOML, or plain text) to make surgical, non-destructive changes preserving unrelated user edits.

---

## 2. Client Adapter Generation (`client_adapter.c`)

### Purpose

Some clients lack native MCP configuration or declarative hooks and require a generated JavaScript or TypeScript module intermediary to adapt the MCP tool set. Rather than shipping hand-maintained copies of this bridge module, `client_adapter.c` dynamically generates client adapter modules at installation time from the live MCP tool registry.

This prevents drift between MCP tool capabilities and client adapters, as the generation reflects the current server registry.

### Implementation Details

- Uses a simple string builder (`adapter_sb_t`) to assemble module source code safely without overhead of complex builders.
- Escapes client binary path strings for safe embedding into single-quoted JavaScript string literals, protecting against injection/parsing errors.
- Emits a standardized license and overwrite notice header.
- Emits per-tool entries serially, referencing tool names and JSON input schemas derived from the MCP tool registry (`cbm_mcp_tool_count()`, `cbm_mcp_tool_name()`, etc.).
- Supports generating multiple client adapter variants (e.g., `pi` client adapter, `OpenCode` client plugin) tailored to client capabilities and extension points.
- Returns the generated source code as heap-allocated strings for external writing to file.

### Data Flow

```
[MCP Tool Registry] -- (query tool count + names) -->
[client_adapter.c generator] -- (generate source code string) -->
[install process] -- (write to client extension files)
```

---

## 3. Agent Profiles: Tiered Evidence Profiles (`agent_profiles.c`)

### Conceptual Model

cbm exposes three canonical client tiers:

- **Scout (Tier 1):** Positive, provisional graph lookups focusing on fast, narrow queries for discovery, with fallback to source read/grep.
- **Verify (Tier 2):** Default task-directed graph verification with claimed scope coverage, allowing more tools and deeper introspection.
- **Auditor (Tier 3):** Bounded scope audit roles demanding complete coverage and pagination, authorized for all relevant inspect tools.

These tiers map to `cbm_graph_tier_t` enum values.

Two access modes exist:

- **Direct:** The client has direct MCP access with read-only tool sets.
- **Handoff:** Read-only handoff mode for subordinate agents that rely on coverage evidence from parents and must not call MCP directly.

### Supported Tools per Tier

An internal list enumerates valid tools in each profile tier, e.g.,

| Tier    | Tools Included                                       |
|---------|-----------------------------------------------------|
| Scout   | search_graph, trace_path, get_code_snippet, ...     |
| Verify  | Scout tools + query_graph, search_code, ...         |
| Audit   | Verify tools + detect_changes, check_index_coverage |

### Profile Rendering

`cbm_render_graph_profile()` generates a client-specific profile text (e.g., YAML, TOML, JSON) according to:

- Client dialect (coded by `cbm_graph_profile_dialect_t`).
- Client tier.
- Access mode.
- Optional binary paths for certain dialects.

Rendering happens through a memory buffer abstraction with safe resizing and appending, producing a heap-allocated string.

The canonical textual evidence profile contains only **read-only tool access permissions**, explicit denial of mutator tools, and declarative fallback policies for read/grep source access.

### Profile Dialect Capabilities

Certain dialects only support handoff mode and forbid direct MCP invocation. This is checked internally.

### Profile prompt rendering

Separately, narrative prompt texts describing agent tier behaviors are rendered for downstream usage in client AI prompt contexts.

---

## 4. Data Flow and Interaction Summary

```mermaid
flowchart TB
    subgraph Registry & Detection
        MCPToolsRegistry["MCP Tool Registry\n(cbm_mcp_tool_count(), cbm_mcp_tool_name())"]
        AgentProfilesTable["Agent Clients Registry\n(cbm_agent_client_profile_t[] in agent_clients.c)"]
        AgentProfilesTable --> DetectClients["Detect agents on system\ncbm_agent_client_detect()"]
    end

    subgraph Configuration Management
        DetectClients --> ResolveConfigs["Resolve config paths\ncbm_agent_client_resolve_path()"]
        ResolveConfigs --> GenerateMCPConfig["Generate MCP config edits\n(agent_install_callback)"]
        GenerateMCPConfig --> EditConfigFiles["Edit config files with ownership\nvia config_*_edit.c"]
    end

    subgraph Client Adapter Module Generation
        MCPToolsRegistry --> ClientAdapterGenerator["client_adapter.c generator\n(cbm_client_adapter_pi(), etc.)"]
        ClientAdapterGenerator --> GeneratedModule["Generated client JS/TS module source"]
        GeneratedModule --> WriteToDisk["Write generated modules to disk\n(at client install)"]
    end

    subgraph Agent Profiles
        AgentTierInputs["Profile inputs:\nTier, Dialect, Access"]
        AgentTierInputs --> ProfileRenderer["cbm_render_graph_profile()"]
        ProfileRenderer --> ClientProfileOutput["Heap-allocated profile text"]
    end
```

Sources: `src/cli/client_adapter.c`, `src/cli/agent_clients.c`, `src/cli/agent_profiles.c`

---

## 5. Key Functions and Types

### In `agent_clients.c`

- `cbm_agent_client_detect(cbm_agent_client_id_t, cbm_agent_client_resolve_options_t *)`: Probe for existence of client configuration or executable commands.
- `cbm_agent_client_resolve_path(cbm_agent_client_id_t, cbm_agent_client_resolve_options_t *, char *path_out, size_t)`: Resolve the exact on-disk config path for the client.
- `agent_install_callback()`: Edits the client config to insert MCP config.
- `agent_remove_callback()`: Removes MCP config edits if owned.

The client registry struct type `cbm_agent_client_profile_t` provides stable client identity and callbacks.

### In `client_adapter.c`

- `cbm_client_adapter_pi(const char *binary_path)`: Generates a Pi client extension module with all MCP tools registered.
- `sb_append_js_string(adapter_sb_t *, const char *)`: Safely escapes arbitrary strings for JavaScript literal embedding.
- Internal string builder `adapter_sb_t` manages memory growth during module generation.

### In `agent_profiles.c`

- `cbm_render_graph_profile(cbm_graph_profile_dialect_t dialect, cbm_graph_tier_t tier, cbm_graph_access_t access, const char *binary_path)`: Returns a malloc-allocated string containing the serialized client profile configuration for the given tier, dialect, and access mode.
- `cbm_graph_tier_slug(cbm_graph_tier_t)`: Returns stable profile string identifiers.
- `cbm_graph_tier_display_name(cbm_graph_tier_t)`: Human-readable tier names.
- `cbm_graph_dialect_direct_capable(cbm_graph_profile_dialect_t)`: Whether a dialect supports direct MCP access.
- Internal arrays enumerate tools allowed for each tier.

---

## 6. Summary: How These Pieces Fit Together

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    ClientAgreements["Client Agents (qoder, kimi, rovo, ... )"]
    AgentRegistry["agent_clients.c: cbm_agent_client_profile_t[] registry"]
    DetectionFunctions["cbm_agent_client_detect(), cbm_agent_client_resolve_path()"]
    MCPConfigEdit["agent_install_callback() / agent_remove_callback()"]
    ConfigEditors["config_yaml_edit.c / config_json_like.c etc."]
    MCPToolRegistry["MCP tool registry APIs\n(cbm_mcp_tool_count(), cbm_mcp_tool_name())"]
    ClientAdapterGen["client_adapter.c generator\n(cbm_client_adapter_pi())"]
    AgentProfiles["agent_profiles.c\ncbm_render_graph_profile()"]

    ClientAgreements --> AgentRegistry
    AgentRegistry --> DetectionFunctions
    DetectionFunctions --> MCPConfigEdit
    MCPConfigEdit --> ConfigEditors
    MCPToolRegistry --> ClientAdapterGen
    AgentProfiles -.-> MCPToolRegistry
    AgentProfiles -.-> ClientAdapterGen
```

---

## 7. Technical Implementation Highlights

- **Ownership-preserving Edits:** MCP config snippets injected by agent adapters wrap edits inside clearly marked blocks (`// codebase-memory-mcp:start` / `end`), ensuring patient co-existence with user edits.

- **Dynamic Client Extension Generation:** Instead of releasing static JS modules for every client, the system generates them at install time to track all tools perfectly.

- **Tiered Evidence Profiles:** Profiles encode precise tool permission sets and fallbacks loosely coupled with prompt narratives, ensuring fine-grained control on what data each agent tier may access.

- **Cross-Dialect Support:** The profile rendering subsystem supports multiple dialects that correspond to client-specific configuration syntaxes, supporting direct and handoff access modes as appropriate.

---

## Appendix: Enumerations and Notable Types

| Enum/Type                    | Description                                           | Location                  |
|-----------------------------|-------------------------------------------------------|---------------------------|
| `cbm_agent_client_id_t`      | Enumerated client IDs                                 | `agent_clients.h`          |
| `cbm_agent_client_profile_t` | Struct describing client profile and callbacks       | `agent_clients.h`          |
| `cbm_graph_tier_t`           | Tier enumeration: Scout, Verify, Audit                | `agent_profiles.h`         |
| `cbm_graph_access_t`         | Access mode: Direct or Handoff                         | `agent_profiles.h`         |
| `cbm_graph_profile_dialect_t`| Dialects for profile rendering e.g., CLAUDE, CODEX   | `agent_profiles.h`         |
| `adapter_sb_t`               | String builder struct used in client_adapter.c        | `client_adapter.c`         |

---

# Summary

- `agent_clients.c` implements detection and path resolution for known agent clients and edits their config files to insert MCP integration in a safe, idempotent manner.
- `client_adapter.c` dynamically generates client-specific extension modules from the live MCP tool registry to avoid stale client code and ensure full tool coverage.
- `agent_profiles.c` contains the authoritative tiered evidence profiles (Scout/Verify/Audit) defining which MCP tools clients may invoke, respecting access modes and dialects, encapsulating evidence budgets.

Together, these modules ensure seamless, robust, and secure MCP client integration with controlled graph knowledge access.

---

# Sources

- `src/cli/client_adapter.c:1-205`()
- `src/cli/agent_clients.c:1-135`()
- `src/cli/agent_profiles.c:1-197`()
- `src/cli/agent_clients.h`()
- `src/cli/client_adapter.h`()
- `src/cli/agent_profiles.h`()

---

# Page: Configuration File Editing

# Configuration File Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/config_edit_path.c](src/cli/config_edit_path.c)
- [src/cli/config_edit_path.h](src/cli/config_edit_path.h)
- [src/cli/config_json_like.c](src/cli/config_json_like.c)
- [src/cli/config_json_like.h](src/cli/config_json_like.h)
- [src/cli/config_text_edit.c](src/cli/config_text_edit.c)
- [src/cli/config_text_edit.h](src/cli/config_text_edit.h)
- [src/cli/config_toml_edit.c](src/cli/config_toml_edit.c)
- [src/cli/config_toml_edit.h](src/cli/config_toml_edit.h)
- [src/cli/config_yaml_edit.c](src/cli/config_yaml_edit.c)
- [src/cli/config_yaml_edit.h](src/cli/config_yaml_edit.h)
- [tests/test_config_json_like.c](tests/test_config_json_like.c)
- [tests/test_config_text_edit.c](tests/test_config_text_edit.c)
- [tests/test_config_toml_edit.c](tests/test_config_toml_edit.c)
- [tests/test_config_yaml_edit.c](tests/test_config_yaml_edit.c)

</details>



This section details the implementation of the surgical config editors used in the `codebase-memory-mcp` project for modifying agent configuration files in JSON/JSONC/JSON5, YAML, TOML, and plain text formats. These editors support upserting MCP-related configuration entries while preserving user formatting, comments, and other syntactic features. Unlike standard parsers that deserialize and reserialize documents, these editors perform localized, structure-aware text mutations to avoid destroying user formatting or annotations.

The config editing system is implemented across multiple source files:

- `config_json_like.c`: JSON, JSONC, JSON5 surgical edits without parsing into a full DOM.
- `config_yaml_edit.c`: Conservative YAML editing specialized for small agent YAML configs.
- `config_toml_edit.c`: Fail-closed edits for agent TOML configuration.
- `config_text_edit.c`: Managed block insertion and removal for instruction text files.
- `config_edit_path.c`: Logic for secure file path handling and symlink resolution during edits.

These editors enable atomic, identity-preserving edits designed to integrate seamlessly into MCP server workflows managing user-owned agent config files.

---

## 1. Purpose and Scope

The `codebase-memory-mcp` CLI tools require a method to update user configuration files for MCP agents, hooks, and settings in various config file formats (`JSON/JSONC/JSON5`, `YAML`, `TOML`, and textual instruction files). Because these config files:

- Are often manually edited and customized by users,
- May contain comments, specific formatting, or unrecognized user annotations,
- Must avoid being corrupted or drastically reformatted by the tool,

the editors use **surgical, fail-closed text rewriting** to modify only the minimal necessary text segments corresponding to the entries MCP needs to upsert or remove. They do not round-trip through a generic DOM or parser tree.

The editors also support file locking, safe temporary file creation, atomic file replacement semantics, and careful state validation to avoid interfering with concurrent edits or accidentally overwriting user data.

---

## 2. Core Approach to Surgical Edits

Across all supported formats, the config file editors share the following design principles:

- **Fail-closed parsing:** The parser components avoid ambiguous or unrecognized YAML/JSON/TOML constructs. If the input uses unsupported syntax or the structure is not as expected, the editor refuses to write to avoid corrupting user data.

- **Identity validation:** Before mutations, editors snapshot file metadata and content bytes. After preparing the modified content in a temporary file, the editors revalidate the original file has not changed before performing an atomic rename replacement.

- **Minimal rewrites:** Editors only replace or insert precisely the affected entry bytes (in JSON/JSONC) or a specific managed block (in TOML or text). Entries that have complex annotations or extra keys are recognized and preserved, with no rewrite performed.

- **Preservation of comments and whitespace:** No unnecessary reformatting or serialization is done. Editors preserve all user comments, blank lines, and formatting outside the targeted edits.

- **Support for path resolution and safe symlink traversal:** Config path editing respects symlink ownership and permissions per user opt-in, preventing unauthorized or unsafe modifications.

---

## 3. Key Modules and Their Roles

### 3.1 JSON-Like Config Editor (`config_json_like.c`)

- Supports `JSON`, `JSONC`, and `JSON5`-style configs.
- Does **not** deserialize into a DOM. Instead, it:
  - Parses the entire document with a strict syntax checker.
  - Locates the target object at the requested JSON path.
  - Finds the target entry key inside that object.
  - Replaces or inserts the provided entry value as raw JSON text.
  - Ensures there is exactly one target field.
  - Validates UTF-8 correctness and revalidates file identity before commit.
- Supports APIs for:
  - Upserting an entry key's JSON value at a given path.
  - Extracting raw JSON slices for entry values.
  - Removing entries.
  - Adding/removing string values inside string arrays at paths.
  - Conditional "upsert if unchanged" variants for concurrency safety.

- Uses functions such as `cbm_json_like_upsert_entry()` to perform edits atomically.
- Employs atomic temp file sequences to avoid collisions.
- Provides optional test hooks for race condition testing.

#### Data Structures

- `jl_parser_t` - holds parse state including the input text and position.
- `jl_member_t` - tracks a single key-value member byte ranges in the object.
- `jl_object_t` - represents an entire JSON object with member metadata.
- `jl_edit_t` - describes the targeted byte range and replacement text.

[Sources: src/cli/config_json_like.c:1-234, src/cli/config_json_like.h:1-127, tests/test_config_json_like.c:1-202]()

---

### 3.2 YAML Config Editor (`config_yaml_edit.c`)

- Targets small agent YAML configs that are top-level mappings or flat string lists.
- Does not implement a general YAML parser; recognizes only simple, deterministic YAML shapes.
- Rejects input with ambiguous or complex YAML syntax to prevent accidental overwrites.
- Supports insertion or upsert of list items and mapping entries.
- Preserves user comments, blank lines, multi-line double-quoted strings (with continuations).
- Atomic write using safe temporary files with retries and file locking.
- Uses file snapshots (`yaml_file_snapshot_t`) to track file metadata for concurrency checks.
- Uses line-level caching (`yaml_line_t`) to identify YAML structure spans and indentation.
- Provides locking (`yaml_config_lock_t`) to serialize edits.
- Employs careful scanning for keys, colons, indentation, and entries.

Functions to highlight:

- `cbm_yaml_upsert_mapping_entry()`
- Internal helpers for parsing and validating scalar values.

Test suites simulate concurrent edits and verify idempotence and preservation of formatting.

[Sources: src/cli/config_yaml_edit.c:1-239, tests/test_config_yaml_edit.c:1-202]()

---

### 3.3 TOML Config Editor (`config_toml_edit.c`)

- Designed for conservative TOML config file edits used in agent configurations.
- Supports insertion, removal, or replacement of "managed blocks" delineated by marker lines.
- Can upsert or remove named array tables with identity keys.
- Validates file syntax and structure before applying changes.
- Utilizes a buffered write strategy with resizing buffers.
- Manages internal TOML structural concepts:
  - `toml_line_t` for line spans,
  - `toml_key_path_t` for hierarchical keys,
  - `toml_table_scan_t` and `toml_target_table_t` for tracking relevant tables to edit,
  - `toml_body_spec_t` and entries for lines inside tables.
- Supports special "Codex hook" reconciliation for agent hooks.
- Similar atomic write, file snapshot, and identity safety semantics as JSON and YAML editors.
- Provides test APIs for injecting precommit hooks and simulating race conditions.

[Sources: src/cli/config_toml_edit.c:1-244, src/cli/config_toml_edit.h:1-112, tests/test_config_toml_edit.c:1-83]()

---

### 3.4 Text Config Editor (`config_text_edit.c`)

- Efficiently inserts or replaces managed instruction text blocks bounded by unique comment markers.
- Intended for text-based agent config fragments or instructions.
- Preserves all user text outside managed blocks, including newlines and UTF-8 BOMs.
- Tracks managed regions with start/end locations and allows safe multi-line content replacement.
- Provides "migrate" and "remove" APIs that check ownership and file identity, preserving user edits.
- Uses atomic creation and rename of temporary files for commit.
- Offers detailed error codes for ownership mismatches or unsafe states.
- Supports explicit permission bits (mode) for installed config files.

[Sources: src/cli/config_text_edit.c:1-237, src/cli/config_text_edit.h:1-66, tests/test_config_text_edit.c:1-191]()

---

### 3.5 Config Edit Path Resolution (`config_edit_path.c`)

- Provides the logic for resolving config file paths with cautious symlink following.
- Only follows symlinks when the caller opts in and when:
  - The invoking user owns both symlink and target.
  - The resolved target lies within a pre-registered root directory set.
- Tracks file descriptors, user IDs, ownership, and permissions to prevent unsafe writes.
- Supports addition and clearing of follow-root registrations.
- Performs canonical path resolution, splitting of parent and base names.
- Returns detailed reasons on refusal of following symlinks.
- Ensures editors operate on safe, user-owned files.

[Sources: src/cli/config_edit_path.c:1-200]()

---

## 4. Data Flow Overview

The surgical editing process involves these primary steps:

```mermaid
flowchart TD
    A["Client requests config edit\n(e.g., upsert MCP entry)"]
    B["Config Edit Path resolver\n(resolves safe final path)"]
    C["Format-specific parser\nand structure validation"]
    D["Locate target entry\n(key/path)"]
    E["Prepare text replacement\n(minimal byte range)"]
    F["Create atomic temporary file\nwith new content"]
    G["Validate file identity and content\nmatches expected snapshot"]
    H["Atomically rename temporary over original"]
    I["Return success or failure status"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G -->|Match| H
    G -->|Mismatch| I
    H --> I
```

Each editor handles the **Format-specific parser and locate** internally, using test paths and key-matching metadata. They then produce a replacement in a temporary buffer, write it to a temp file, verify ownership and byte identity, and finally atomically replace the original file.

[Sources: src/cli/config_json_like.c, src/cli/config_yaml_edit.c, src/cli/config_toml_edit.c, src/cli/config_text_edit.c, src/cli/config_edit_path.c]()

---

## 5. Mapping Natural Language Concepts to Code Entities

### 5.1 MCP Configuration Editing System Architecture

```mermaid
classDiagram
    class ConfigEditing {
        <<namespace>>
        +cbm_json_like_upsert_entry()
        +cbm_yaml_upsert_mapping_entry()
        +cbm_toml_upsert_managed_block()
        +cbm_text_upsert_managed_block()
    }

    class JSON_Like_Editor {
        +jl_parser_t
        +jl_member_t
        +jl_object_t
        +cbm_json_like_upsert_entry()
    }

    class YAML_Editor {
        +yaml_doc_t
        +yaml_line_t
        +yaml_mapping_target_t
        +cbm_yaml_upsert_mapping_entry()
    }

    class TOML_Editor {
        +toml_key_path_t
        +toml_buffer_t
        +cbm_toml_upsert_managed_block()
    }

    class Text_Editor {
        +text_buffer_t
        +text_managed_region_t
        +cbm_text_upsert_managed_block()
    }

    class PathResolver {
        +cbm_config_edit_path_follow_add_root()
        +cbm_config_edit_path_follow_clear()
        +cbm_config_edit_target_close()
    }

    ConfigEditing --> JSON_Like_Editor : handles JSON/JSONC/JSON5
    ConfigEditing --> YAML_Editor : handles YAML
    ConfigEditing --> TOML_Editor : handles TOML
    ConfigEditing --> Text_Editor : handles text blocks
    ConfigEditing --> PathResolver : resolves file paths safely
```

This diagram connects high-level config editing functions to the format-specific editors and the path-resolution subsystem responsible for safe file accesses.

[Sources: src/cli/config_json_like.c, src/cli/config_yaml_edit.c, src/cli/config_toml_edit.c, src/cli/config_text_edit.c, src/cli/config_edit_path.c]()

---

### 5.2 Detailed Code Entity Relationships for Edit Operations

```mermaid
flowchart TD
    Request["Edit request for config entry"]
    EditPath["config_edit_path.c\ncbm_config_edit_path_follow_add_root()"]
    FormatParser["Format-specific parser + validator"]
    JSONParser["json_like.c\njl_parser_t, jl_object_t"]
    YAMLParser["yaml_edit.c\nyaml_doc_t, yaml_mapping_target_t"]
    TOMLParser["toml_edit.c\ntoml_buffer_t, toml_key_path_t"]
    TextParser["text_edit.c\ntext_buffer_t, text_managed_region_t"]
    EditPrepare["Prepare minimal text diff"]
    WriteTemp["Write atomic temp file"]
    Validate["Validate file snapshot and identity"]
    CommitReplace["Atomic rename over original file"]
    Result["Return edit success/failure"]

    Request --> EditPath --> FormatParser
    FormatParser --> JSONParser --> EditPrepare
    FormatParser --> YAMLParser --> EditPrepare
    FormatParser --> TOMLParser --> EditPrepare
    FormatParser --> TextParser --> EditPrepare
    EditPrepare --> WriteTemp --> Validate --> CommitReplace --> Result
```

This flow illustrates how the common path resolution, parsing, and editing phases pass through distinct format parser implementations before final atomic write and validation.

[Sources: src/cli/config_json_like.c, src/cli/config_yaml_edit.c, src/cli/config_toml_edit.c, src/cli/config_text_edit.c, src/cli/config_edit_path.c]()

---

## 6. Summary of Key Functions per Editor

| Editor           | Key Functions / APIs                                          | Description                                        |
|------------------|--------------------------------------------------------------|--------------------------------------------------|
| JSON-Like        | `cbm_json_like_upsert_entry()`                               | Upsert JSON key-value while preserving syntax    |
|                  | `cbm_json_like_remove_entry()`                               | Remove key from JSON object                        |
|                  | `cbm_json_like_add_unique_string_at_path()`                  | Insert unique string into JSON array               |
| YAML             | `cbm_yaml_upsert_mapping_entry()`                            | Upsert YAML mapping key with minimal disruption   |
|                  | `cbm_yaml_upsert_string_list_item()`                         | Append to string list in YAML                      |
| TOML             | `cbm_toml_upsert_managed_block()`                            | Insert or replace managed block between markers   |
|                  | `cbm_toml_upsert_named_array_table()`                        | Upsert named array table by identity key           |
| Text             | `cbm_text_upsert_managed_block()`                            | Insert/replace managed text block with markers    |
|                  | `cbm_text_remove_managed_block()`                            | Remove managed block                               |
| Path Resolution  | `cbm_config_edit_path_follow_add_root()`                     | Add root directory allowed for safe symlink follow|
|                  | `cbm_config_edit_target_close()`                             | Close opened file descriptors after edits         |

---

## 7. Atomic and Safe Editing Practices

A common pattern followed (illustrated in all editors) includes:

1. **Evaluate current file content and metadata**: snapshot file inode, owner, size, etc.
2. **Parse and locate the target entry path**.
3. **Generate a new content buffer with only the targeted entry modified, preserving all unrelated content**.
4. **Write modified content to a uniquely named temporary file in the same directory**.
5. **Flush and sync the temp file using platform-specific calls (fsync/_commit)**.
6. **Revalidate the original file's content and identity to ensure no concurrent modification has occurred**.
7. **Atomically rename (replace) the original file with the temp file**.
8. **Handle failures by removing partial artifacts and returning errors**.

This approach maximizes safety and consistency especially in multi-threaded or multi-process environments.

---

## 8. Summary

The `codebase-memory-mcp` config editors combine rigorous file system safety, minimal surgical text rewrites, and format-specific parsers to safely mutate agent configuration files in JSON-like, YAML, TOML, and textual formats while preserving valuable user formatting and comments. The path resolution component ensures edits only affect user-owned safe targets.

This modular editing framework supports MCP server and CLI operations for injecting or removing MCP agent configuration entries without disturbing the user's manual configuration and annotations.

---

# References and Sources

- `src/cli/config_json_like.c` (lines 1-234, full file for implementation details)
- `src/cli/config_json_like.h` (full header declarations)
- `tests/test_config_json_like.c` (test coverage and usage)
- `src/cli/config_yaml_edit.c` (lines 1-239, extensive YAML edit logic)
- `tests/test_config_yaml_edit.c` (safe edit tests and concurrency)
- `src/cli/config_toml_edit.c` (lines 1-244, core TOML editor)
- `src/cli/config_toml_edit.h` (API declarations)
- `tests/test_config_toml_edit.c` (TOML test cases)
- `src/cli/config_text_edit.c` (lines 1-237, text managed blocks)
- `src/cli/config_text_edit.h` (text edit API)
- `tests/test_config_text_edit.c` (text editing validation)
- `src/cli/config_edit_path.c` (lines 1-200, secure path resolution)

---

# Page: Runtime Configuration and Logging

# Runtime Configuration and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [graph-ui/tsconfig.tsbuildinfo](graph-ui/tsconfig.tsbuildinfo)
- [scripts/test-windows.ps1](scripts/test-windows.ps1)
- [src/cli/progress_sink.c](src/cli/progress_sink.c)
- [src/cli/progress_sink.h](src/cli/progress_sink.h)
- [src/daemon/bootstrap.c](src/daemon/bootstrap.c)
- [src/daemon/bootstrap.h](src/daemon/bootstrap.h)
- [src/daemon/host.c](src/daemon/host.c)
- [src/foundation/log.c](src/foundation/log.c)
- [src/foundation/log.h](src/foundation/log.h)
- [src/mcp/compact_out.c](src/mcp/compact_out.c)
- [src/mcp/compact_out.h](src/mcp/compact_out.h)
- [tests/test_daemon_bootstrap.c](tests/test_daemon_bootstrap.c)
- [tests/test_log.c](tests/test_log.c)
- [tests/test_watcher_disabled.sh](tests/test_watcher_disabled.sh)

</details>



This page provides a comprehensive technical overview of the runtime configuration store, configuration management functions (get/set/reset), progress sinks, compact output formatting for MCP responses, and the structured logging subsystem of the `codebase-memory-mcp` system.

---

## 1. Runtime Configuration Store

`codebase-memory-mcp` supports runtime configuration via multiple files and formats, primarily:

- **Global and Per-project custom extension mapping** files in JSON, which map additional file extensions to known languages.
- A **CLI-managed runtime SQLite settings database** storing configurable parameters altered by commands like `config get`, `set`, and `reset`.
- UI settings in JSON controlling optional embedded UI behavior.

### Key Configuration Files

| Purpose                     | Path                                                                                         | Format     | Notes                                                                                                                             |
| --------------------------- | -------------------------------------------------------------------------------------------- | ---------- | --------------------------------------------------------------------------------------------------------------------------------- |
| Global custom extension map | `$XDG_CONFIG_HOME/codebase-memory-mcp/config.json` or fallback `~/.config/codebase-memory-mcp/config.json` | JSON       | Maps extensions to languages, keys are extensions with leading dots, language names are case-insensitive.                      |
| Project custom extension map| `{repo_root}/.codebase-memory.json`                                                         | JSON       | Overrides global extension mappings when present in project root.                                                               |
| CLI-managed runtime settings| `${CBM_CACHE_DIR:-~/.cache/codebase-memory-mcp}/_config.db`                                 | SQLite     | Stores runtime config keys persistently and powers commands like `config get/set/reset`.                                          |
| UI settings                 | `${CBM_CACHE_DIR:-~/.cache/codebase-memory-mcp}/config.json`                                | JSON       | Stores UI enablement flags and UI port configuration.                                                                             |
| Daemon operation log        | `${CBM_CACHE_DIR:-~/.cache/codebase-memory-mcp}/logs/cbm-daemon.log`                        | Structured log | Records durable lifecycle, watcher, indexing, UI, resource, and error events to structured logs.                                |
| Admission conflict log      | `${CBM_CACHE_DIR:-~/.cache/codebase-memory-mcp}/logs/daemon-conflicts.ndjson`               | NDJSON     | Captures conflicts in exact-build, ABI, and cache versions as NDJSON lines.                                                     |
| Activation log              | `${CBM_CACHE_DIR:-~/.cache/codebase-memory-mcp}/logs/activation-events.ndjson`              | NDJSON     | Tracks install/update/uninstall activation events.                                                                                |

CBM canonicalizes cache directory paths per user account before resolving configuration and log paths, ensuring isolation and correctness in multi-user environments.

### Runtime Configuration via CLI

The CLI provides commands to interact with the runtime SQLite config database:

- `config list` — List all runtime config keys and values.
- `config get <key>` — Retrieve the current value of a specific key.
- `config set <key> <value>` — Assign or override the value for a key.
- `config reset <key>` — Remove the override, returning the key to default.

Supported runtime configuration keys include:

| Key               | Default | Meaning                                                                                                                                             |
| ----------------- | ------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| `auto_index`       | `false` | Automatically index new projects on MCP session start.                                                                                            |
| `auto_index_limit` | `50000` | Maximum accepted file count for an automatic index of a new project.                                                                              |
| `auto_watch`       | `true`  | When `true`, an MCP session registers its project with the watcher on connect (if the watcher is running).                                         |
| `watcher_enabled`  | `true`  | Master switch for running the background watcher subsystem. Only read once when the daemon starts; changes require daemon restart to take effect. |
| `index_max_files`  | `off`   | Optional max number of source files accepted in one discovery run (explicit, auto, or watcher indexing).                                          |
| `index_max_source_mb` | `off` | Optional max accepted source size in MiB per discovery run.                                                                                        |

**Important distinctions:**

- `watcher_enabled` controls whether the watcher subsystem starts in the background daemon (read only at daemon start).
- `auto_watch` controls whether sessions register their own projects with the (already running) watcher (checked on each session connect).

Disabling the watcher does not disable other functionality such as auto_index or manual `index_repository` commands.

Sources: [docs/CONFIGURATION.md:5-157]()

---

## 2. Configuration Get/Set/Reset APIs

The runtime SQLite config store is manipulated primarily via the CLI commands above, which interface with the persistent `_config.db` file under the cache directory. This subsystem allows:

- Efficient runtime reading and updating of config values without needing to rewrite JSON config files.
- Fine-grained control for automation and client adapters to tune behavior dynamically.

While detailed code managing the SQLite config is not extracted here, the CLI integration and config store abstraction are found in the config management code modules ([docs/CONFIGURATION.md]).

---

## 3. Progress Sinks

To provide human-readable progress feedback during long-running CLI commands or indexing phases, `codebase-memory-mcp` implements *progress sinks* to map structured internal log events into interactive, concise progress updates.

- The progress sink hooks into the logging subsystem, capturing structured events with tags like `msg=pass.timing` or `msg=pipeline.done`.
- Interactive terminals automatically enable progress sinks; a command-line flag like `--progress` can force progress display even in redirected output.
- When installed, progress sinks override default log output formatting for user-facing progress reporting.
- Thread synchronization is maintained via a mutex to serialize shared summary state updates and output.

**Key behaviors:**

- One mutex protects progress sink internal state, ensuring thread-safe single-line or multiline progress updates.
- The sink can escalate the log level temporarily to reveal necessary information or suppress less relevant messages during progress display.
- It provides start and finish messages to stderr indicating progress phases and overall completion status.

A sample usage from the CLI progress subsystem initializes and manages progress output:

```c
void cbm_cli_progress_start(FILE *out, const char *tool_name);
void cbm_cli_progress_finish(FILE *out, const char *tool_name, bool success, uint64_t elapsed_ms);
```

These functions handle safe output of progress information tagged by tool name, with timing measurements. Mutex initialization ensures safety in concurrent contexts.

Sources: [src/cli/progress_sink.c:1-178]()

---

## 4. Compact Output Formatting

`codebase-memory-mcp` uses a *compact tree format* for MCP tool responses that optimizes payload size and LLM-context efficiency by:

- Declaring tabular data once with column headers.
- Streaming rows line-by-line without repeated key names.
- Supporting scalar key-value lines for simpler data.
- Quoting cells only when necessary following explicit rules.
- Encoding arbitrary byte sequences safely for JSON and tree format via escaping or hex encoding.

### String Buffer and Tree Builders

The implementation uses a minimal growing string buffer `cbm_sb_t` supporting efficient append and OOM safety:

```c
typedef struct {
    char *buf;
    size_t len;
    size_t cap;
    bool oom;
} cbm_sb_t;
```

Functions allow appending strings, finalizing (producing an owned heap string), and freeing buffers cleanly.

### Encoding Arbitrary Byte Strings

To ensure binary-safe JSON and tree output, `cbm_output_encode_text` replaces invalid UTF-8 or reserved prefixes with encoded forms:

- Valid UTF-8: prepended with `@utf8:`; left untouched otherwise.
- Invalid input: hex-encoded bytes using prefix `@bytes:`.

### Tree Format Key Functions

- `cbm_tree_scalar_str` / `_int` / `_bool`: Emit simple scalar key:value lines.
- `cbm_tree_table_header`: Declare table headers with column names and row count.
- `cbm_tree_row_begin` ... `cbm_tree_cell_*` ... `cbm_tree_row_end`: Emit rows of data.
- `cbm_tree_table_rows` and variants: Emit entire tables from arrays.
- `cbm_json_to_tree`: Convert arbitrary JSON to compact tree format for response embedding.

### Quoting and Escaping Rules

String cells are quoted using JSON-style escapes when necessary, e.g., for empty strings, strings with whitespace, commas, quotes, newlines, or values resembling literals (`true`, `false`, `null`, numeric).

This efficient tree format enables terse, yet lossless and parseable MCP responses that are ideal for LLM consumption and large data sets.

Sources: [src/mcp/compact_out.c:1-229](), [src/mcp/compact_out.h:1-83]()

---

## 5. Structured Logging Subsystem

`codebase-memory-mcp` features an advanced, structured key-value logging subsystem designed with the following criteria:

- **All log output goes to stderr**; stdout is reserved for MCP JSON-RPC responses.
- Log entries have a consistent text format: `key=value` pairs separated by spaces, starting always with a `level=` and `msg=` field.
- Supported log levels: `DEBUG (0)`, `INFO (1)`, `WARN (2)`, `ERROR (3)`, and `NONE (4)` to disable logging.
- Logs are optionally emitted in **compact JSON**, controlled by a runtime global format setting.
- Logging is **thread-safe** with atomic operations for global control variables and safe initialization.
- The subsystem supports a pluggable **log sink callback**, allowing redirection or duplication of log output.
- There is support for **crash-durable logging mode**, enabling unbuffered output and per-line flushes to aid post-mortem diagnostics, especially in worker subprocesses.
- The system reads its initial log level and format settings from environment variables `CBM_LOG_LEVEL` and `CBM_LOG_FORMAT` at process startup.

### Global States (Atomic)

- `g_log_level`: The minimum log level; messages below are suppressed.
- `g_log_format`: `TEXT` or `JSON`.
- `g_log_sink`: A function pointer for an optional log line sink.
- `g_log_sink_mode`: Defines sink behavior — `REPLACE` (sink replaces stderr), or `TEE` (sink duplicates output).
- `g_log_crash_durable`: Boolean controlling crash-durable flag.

### API Highlights

- `cbm_log_init_from_env()`: Parses `CBM_LOG_LEVEL` and `CBM_LOG_FORMAT` environment variables, applying settings.
- `cbm_log_init_for_process(bool quiet_by_default, bool require_info_liveness)`: Initializes logging levels with process-role awareness, ensuring that critical workers have INFO-level logs alive.
- `cbm_log_set_level()`, `cbm_log_get_level()`: Set/get runtime minimum log level.
- `cbm_log_set_format()`, `cbm_log_get_format()`: Set/get output format.
- `cbm_log_set_crash_durable(bool)`: Enables or disables crash-durable mode — disabling buffering and forcing line flushes.
- `cbm_log_set_sink()` / `cbm_log_set_sink_ex()`: Install an optional log sink callback; can replace or tee the standard output.

### Logging Usage Macros

Convenience macros simplify usage:

```c
cbm_log_debug("msg", "key1", "val1", NULL);
cbm_log_info("msg", "key1", "val1", NULL);
cbm_log_warn("msg", ...);
cbm_log_error("msg", ...);
cbm_log_control("diagnostics.start", "path", "/some/path", NULL); // Always delivered control record
```

### Log Line Formatting and Output

- Text format outputs lines like:

```
level=info msg=pass.timing pass=defs elapsed_ms=42
```

- JSON format outputs compact json objects per line, escaping strings and encoding control characters.

### Thread-Safety Notes

All global settings are held in atomic variables with relaxed memory ordering for minimal overhead. The logging call path incurs no locks because writing to stderr is atomic for lines smaller than `PIPE_BUF` on POSIX. The only shared mutable state is reading atomic globals and invoking the optional sink.

### Crash Durability

Crash durability disables buffering on stderr via `setvbuf(stderr, NULL, _IONBF, 0)` and flushes each logged line, ensuring logs survive abnormal terminations (crashes, kills, hangs), which is especially important for isolated supervised index workers.

### Operational Event Helpers

There are specialized helpers for common operations:

- `cbm_log_mcp_request(...)`
- `cbm_log_http_request(...)`

These output specialized structured records with durations, requests, status codes, and byte counts for telemetry.

---

### Logging Subsystem Data Flow and Design Diagram

```mermaid
flowchart TD
    subgraph Natural Language Space
        CMD["CLI/Daemon Runtime Configuration Commands"]
        ENV["Environment Variables"]
        PROGRESS["Progress Sink Listener"]
        TOOL["MCP Tools / Workers"]
        CLIENT["MCP Clients"]
    end

    subgraph Code Entity Space
        CONFIG["Runtime Config Store (SQLite)"]
        LOG_GLOBALS["Log Globals (Atomic):\ng_log_level, g_log_format, g_log_sink"]
        LOG_CORE["cbm_log() Function\n(format + emit line + optional sink)"]
        LOG_SINK["Installed log_sink_fn callback"]
        PROGRESS_CODE["progress_sink.c\nMutex, state, progress update methods"]
        COMPACT_OUT["compact_out.c/h\nCompact tree output and encoding"]
    end

    CMD --> CONFIG
    ENV --> LOG_GLOBALS
    TOOL --> LOG_CORE
    TOOL --> PROGRESS_CODE
    LOG_CORE --> LOG_SINK
    LOG_CORE --> stderr["Stderr output (atomic on POSIX)"]

    CLIENT -.-> CMD

    subgraph "Flow of a log event"
        LOG_GLOBALS --> |filter by level + format| LOG_CORE
        LOG_CORE --> |optional sink call| LOG_SINK
        LOG_CORE --> stderr
    end

    subgraph "MCP tool response formatting"
        TOOL --> COMPACT_OUT
        COMPACT_OUT --> CLIENT
    end

    subgraph "Progress sink integration"
        LOG_CORE --> PROGRESS_CODE
        PROGRESS_CODE --> stderr
    end
```

Sources:  
[src/foundation/log.c:1-181](), [src/foundation/log.h:1-130](), [src/cli/progress_sink.c:1-178](), [src/mcp/compact_out.c:1-229](), [src/mcp/compact_out.h:1-83](), [docs/CONFIGURATION.md:1-157]()

---

### Runtime Configuration and Logging: Summary Table

| Aspect                 | Implementation Location          | Key Types / Functions                                   | Notes                                                       |
|------------------------|---------------------------------|--------------------------------------------------------|-------------------------------------------------------------|
| Runtime Config Storage  | docs/CONFIGURATION.md            | CLI `config` commands, SQLite `_config.db`             | Persistent user and project runtime config                   |
| Config Get/Set/Reset   | docs/CONFIGURATION.md            | CLI interface & internal SQLite use                     | Seamlessly modifiable, configurable runtime parameters       |
| Progress Sink Output    | src/cli/progress_sink.c          | `cbm_cli_progress_start/finish`                         | Maps log events into interactive phase messages              |
| Compact Output Formatting | src/mcp/compact_out.{c,h}        | `cbm_sb_t`, `cbm_tree_*` family, `cbm_output_encode_text` | Efficient MCP JSON-RPC response serialization                 |
| Logging Subsystem       | src/foundation/log.{c,h}         | `cbm_log()`, log level/gloabls, `cbm_log_set_sink()`, `cbm_log_set_crash_durable()` | Structured text/json output to stderr, with thread-safety     |

---

This ends the detailed technical documentation for runtime configuration, progress sinks, compact output formatting, and logging within the `codebase-memory-mcp` project.

# End of Page 4.3 Runtime Configuration and Logging

---

# Page: Internal Architecture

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

# Page: Application Entry Points

# Application Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/smoke-test.sh](scripts/smoke-test.sh)
- [src/cli/cli.c](src/cli/cli.c)
- [src/cli/cli.h](src/cli/cli.h)
- [src/cli/hook_augment.c](src/cli/hook_augment.c)
- [src/foundation/compat.c](src/foundation/compat.c)
- [src/foundation/compat.h](src/foundation/compat.h)
- [src/foundation/subprocess.c](src/foundation/subprocess.c)
- [src/foundation/subprocess.h](src/foundation/subprocess.h)
- [src/foundation/system_info_internal.h](src/foundation/system_info_internal.h)
- [src/main.c](src/main.c)
- [src/mcp/index_supervisor.c](src/mcp/index_supervisor.c)
- [src/mcp/index_supervisor.h](src/mcp/index_supervisor.h)
- [tests/test_cli.c](tests/test_cli.c)
- [tests/test_edge_types_probe.c](tests/test_edge_types_probe.c)
- [tests/test_lsp_resolution_probe.c](tests/test_lsp_resolution_probe.c)
- [tests/test_node_creation_probe.c](tests/test_node_creation_probe.c)
- [tests/test_platform.c](tests/test_platform.c)
- [tests/test_subprocess.c](tests/test_subprocess.c)

</details>



This page documents the application lifecycle of `codebase-memory-mcp`, implemented primarily in `src/main.c`. It covers command-line routing, memory budget configuration, execution modes (MCP Server and CLI), signal handling for graceful shutdown, initialization of background service threads, parent-death watchdog management, worker process forking, and startup lock handling.

---

## Entry Point Overview

The application entry point is defined in `main()` within `src/main.c`. It dispatches execution based on command-line arguments, supporting multiple execution modes:

- Long-lived MCP server mode (default),
- CLI tool execution mode,
- Management commands (`install`, `uninstall`, `update`, `hook-augment`),
- UI configuration flags.

### Command Routing Logic

The core dispatch logic analyzes the provided command-line arguments (`argc`, `argv`) in a prioritized sequence:

1. **Global Flags:** The application responds immediately to `--version` and `--help` flags by printing version info or usage text and then exits [src/main.c:235-240]().
2. **UI Configuration Flags:** The flags `--ui=true|false` and `--port=N` update the HTTP UI's persistent configuration via calls to `cbm_ui_config_save` and reload via `cbm_ui_config_load` [src/main.c:242-254]().
3. **CLI and Management Subcommands:** If the first argument matches `cli`, `install`, `uninstall`, `update`, or `hook-augment`, the respective handler executes:
   - `cli` runs a single tool call and prints the result.
   - `install`, `uninstall`, and `update` invoke routines in `src/cli/cli.c`.
   - `hook-augment` executes a dedicated lifecycle hook augmenter to enrich agent context.
4. **Default MCP Server:** If none of the above apply, the server starts in its default mode, which runs an MCP JSON-RPC 2.0 server over `stdin`/`stdout` [src/main.c:310-341]().

**Sources:** [src/main.c:234-341]().

---

## Execution Modes

### 1. MCP Server Mode (Default)

By default, the program runs as a Model Context Protocol (MCP) JSON-RPC 2.0 server.

- **Initialization:** Calls `cbm_mem_init()` to configure a memory budget based on RAM size and environment settings [src/main.c:315]().
- **Server Instance:** Creates an instance of `cbm_mcp_server_t` via `cbm_mcp_server_new(NULL)` [src/main.c:321]().
- **Background Threads:** It conditionally spawns auxiliary threads:
  - A **watcher thread** for file system monitoring and trigger incremental indexing [src/main.c:134-179]().
  - A **HTTP UI server thread** for 3D graph visualization if enabled in settings [src/main.c:331-334]().
- **Signal Handling:** Registers handlers for `SIGINT` and `SIGTERM` to enable graceful shutdown.
- **Processing Loop:** Enters an event loop by calling `cbm_mcp_server_run(server, stdin, stdout)` which reads requests and writes responses [src/main.c:338]().

### 2. CLI Single-Tool Mode

Under the `cli` subcommand, the client runs a single tool call and prints JSON or formatted results.

- **Argument Parsing:** The function `run_cli()` extracts the tool name and converts CLI flags into a JSON argument string using `cbm_cli_build_args_json()` [src/main.c:185-232]().
- **Progress Reporting:** If the user requests progress (`--progress` flag), an interactive progress sink `cbm_progress_sink_init(stderr)` is initialized to emit lifecycle progress [src/main.c:204-206]().
- **Execution:** The CLI creates a temporary MCP server instance (`cbm_mcp_server_new(NULL)`) and submits the tool command via `cbm_mcp_handle_tool()`. Output is printed to `stdout` [src/main.c:215-216]().

### 3. Management Subcommands

The binary supports several privileged or setup commands:

- `install`, `uninstall`, and `update` commands invoke handlers in `src/cli/cli.c` to manage MCP client integration, updates, and skill installation [src/cli/cli.c:50-150]().
- The `hook-augment` subcommand starts a lightweight lifecycle hook augmenter that reads input from `stdin` and asynchronously adds rich context without blocking tools [src/cli/hook_augment.c:2-17]().

---

## Memory Limit Setup and Configuration

The application dynamically determines its memory limit to balance performance and host system capacity.

- The default memory fraction is tiered based on total physical RAM size using `cbm_mem_ram_fraction_for_total()`:
  - ≤16GB RAM: 25%
  - ≤32GB RAM: 35%
  - >32GB RAM: 50%
- This default may be overridden by the environment variable `CBM_MEM_BUDGET_MB` [src/main.c:315](), [src/foundation/mem.h:14-48](), [src/foundation/mem.c:181]().

The memory budget is applied globally via `cbm_mem_init(ram_fraction)`, which configures internal arena allocators and memory tracking designed to enforce these limits during long-running server and indexing operations.

---

## Signal Handling and Graceful Shutdown

### Signal Registration

`main()` registers the `signal_handler()` function as the handler for `SIGINT` and `SIGTERM` signals, enabling graceful termination on user interruption or system requests [src/main.c:311]().

### Shutdown Procedure (`request_shutdown()`)

This function ensures shutdown happens safely, only once:

1. Uses a global atomic `g_shutdown` flag to prevent repeated invocations [src/main.c:72-74]().
2. Calls `cbm_pipeline_cancel()` to abort any active indexing pipelines immediately [src/main.c:78]().
3. Joins and terminates the watcher and HTTP UI threads, if running [src/main.c:83-84]().
4. Releases all project locks via `cbm_project_lock_release_fully()` to avoid filesystem locking issues [src/main.c:190-202]().
5. Closes the shared input stream (`cbm_close_file(stdin)`) to unblock the MCP server's read loop, allowing the main thread to exit [src/main.c:88]().

This design prevents resource leaks, deadlocks, and dirty state in the underlying SQLite graph store.

---

## Parent Death Watchdog

`main()` creates a dedicated background thread called the **parent-death watchdog**. This thread monitors the parent process on platforms where the parent PID may become disconnected due to abnormal termination.

- The watchdog checks the parent process status at intervals,
- When the parent is found to have exited, it triggers a shutdown of the MCP server,
- This mechanism protects against orphaned server processes running indefinitely [src/main.c:270-300]().

---

## Worker Process Forking and Startup Locks

For CPU-intensive indexing tasks, the server utilizes worker processes:

- These are forked / spawned subprocesses, supervised by the index supervisor [src/mcp/index_supervisor.c:1-169]().

To avoid conflicting operations at startup:

- The main process takes **startup locks** using `cbm_project_lock_manager_t` to ensure only one instance modifies critical state,
- These locks prevent concurrent indexing pipeline runs which could corrupt the graph store or consume excessive resources [src/main.c:190-202]().

---

## Background Service Threads

### Watcher Thread

The watcher thread is responsible for polling filesystem changes and triggering incremental indexing:

- Runs a loop with an interval defined by `WATCHER_BASE_INTERVAL_MS` for polling filesystem notifications,
- Attempts a non-blocking lock acquisition to start indexing; if locked, it skips,
- When able, it calls `watcher_index_fn()` to perform incremental re-indexing asynchronously [src/main.c:134-179]().

### HTTP UI Server Thread

If UI is enabled, a dedicated thread is spawned to run the embedded HTTP server:

- Uses `cbm_http_server_new` to start a Mongoose-based HTTP server,
- Serves static embedded frontend assets and provides a JSON-RPC endpoint for the 3D graph UI [src/ui/http_server.c:66-67](),
- Configurations like port and enablement are persisted and read at startup [src/main.c:331-334]().

---

## System Architecture Diagrams

### Execution Dispatch Diagram

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User runs codebase-memory-mcp"]
    end

    subgraph "Code_Entity_Space_src/main.c"
        Main["main() [src/main.c:234-341]"]
        RunCLI["run_cli() [src/main.c:185-232]"]
        StartServer["start_mcp_server() [src/main.c:310-341]"]
    end

    subgraph "CLI_Handlers_src/cli"
        Install["cbm_cli_install() [src/cli/cli.h:129-130]"]
        Update["cbm_cli_update() [src/cli/cli.c:52-58]"]
        HookAugment["cbm_hook_augment_main() [src/cli/hook_augment.c:2-17]"]
    end

    User --> Main
    Main -- "argv[1] == 'cli'" --> RunCLI
    Main -- "argv[1] == 'install'" --> Install
    Main -- "argv[1] == 'update'" --> Update
    Main -- "argv[1] == 'hook-augment'" --> HookAugment
    Main -- "no args" --> StartServer
```

---

### Memory Budget Configuration Flow

```mermaid
graph TD
    subgraph "Configuration Sources"
        PhysicalRAM["Physical RAM (OS)"]
        EnvVar["CBM_MEM_BUDGET_MB (Environment Variable)"]
    end

    subgraph "Code Entity Space_src/foundation/mem.c"
        CBM_MEM_RAM_FRACTION["cbm_mem_ram_fraction_for_total() [src/foundation/mem.h:14-15]"]
        CBM_MEM_RESOLVE_BUDGET["cbm_mem_resolve_budget() [src/foundation/mem.h:40-48]"]
        CBM_MEM_INIT["cbm_mem_init(ram_fraction) [src/foundation/mem.c:181-210]"]
        GBudget["g_budget (global atomic) [src/foundation/mem.c:84]"]
    end

    PhysicalRAM --> CBM_MEM_RAM_FRACTION
    CBM_MEM_RAM_FRACTION --> CBM_MEM_RESOLVE_BUDGET
    EnvVar --> CBM_MEM_RESOLVE_BUDGET
    CBM_MEM_RESOLVE_BUDGET --> GBudget
    Main["main() [src/main.c:315]"] --> CBM_MEM_INIT
    CBM_MEM_INIT --> GBudget
```

---

### Shutdown and Resource Cleanup Diagram

```mermaid
graph LR
    subgraph "Signal_Space"
        SIGINT["SIGINT / SIGTERM"]
    end

    subgraph "Logic_Space_src/main.c"
        Handler["signal_handler() [src/main.c:311]"]
        ReqShutdown["request_shutdown() [src/main.c:70-93]"]
    end

    subgraph "Resource_Entities"
        Pipeline["cbm_pipeline_t (Indexing)"]
        Watcher["cbm_watcher_t (file watcher)"]
        HTTPSrv["cbm_http_server_t (UI server)"]
        LockMgr["cbm_project_lock_manager_t (project locks)"]
    end

    SIGINT --> Handler
    Handler --> ReqShutdown
    ReqShutdown --> Pipeline
    ReqShutdown --> Watcher
    ReqShutdown --> HTTPSrv
    ReqShutdown --> LockMgr
```

---

# Summary

The main application entry point in `src/main.c` provides a robust, multi-mode dispatch system supporting the MCP protocol server, CLI tool invocations, and management commands. It enforces memory limits, uses system signals to safely clean up resources, and manages auxiliary threads for watching files and optionally serving a UI. The inclusion of a parent-death watchdog and explicit startup lock mechanisms strengthens process isolation and resource safety during concurrent or background indexing operations.

---

**Sources:**  
[src/main.c:1-341](), [src/cli/cli.c:1-183](), [src/cli/cli.h:1-147](), [src/cli/hook_augment.c:1-186](), [src/foundation/mem.h:1-48](), [src/foundation/mem.c:180-210](), [src/mcp/index_supervisor.c:1-169](), [src/ui/http_server.c:60-80]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/extract_dbt.c](internal/cbm/extract_dbt.c)
- [src/foundation/constants.h](src/foundation/constants.h)
- [src/foundation/workspace.c](src/foundation/workspace.c)
- [src/foundation/workspace.h](src/foundation/workspace.h)
- [src/mcp/mcp.c](src/mcp/mcp.c)
- [src/mcp/mcp_internal.h](src/mcp/mcp_internal.h)
- [src/store/store.c](src/store/store.c)
- [src/store/store.h](src/store/store.h)
- [tests/repro/repro_issue403.c](tests/repro/repro_issue403.c)
- [tests/repro/repro_issue434.c](tests/repro/repro_issue434.c)
- [tests/test_mcp.c](tests/test_mcp.c)
- [tests/test_store_arch.c](tests/test_store_arch.c)
- [tests/test_store_nodes.c](tests/test_store_nodes.c)
- [tests/test_store_search.c](tests/test_store_search.c)
- [tests/test_vmem.c](tests/test_vmem.c)
- [tests/test_worker_pool.c](tests/test_worker_pool.c)
- [tests/test_workspace.c](tests/test_workspace.c)

</details>



This page documents the `cbm_mcp_server_t` struct in `src/mcp/mcp.h` and `src/mcp/mcp.c` — the core implementation of the MCP (Model Context Protocol) server. The MCP server manages JSON-RPC 2.0 over standard input/output, registers and dispatches 14 distinct graph analysis tools, handles session and project state, and abstracts graph queries via a unified Querier interface.

---

## Overview

The MCP server (`cbm_mcp_server_t`) acts as a single-threaded JSON-RPC 2.0 server communicating over stdio. Its primary responsibilities are:

- Parsing incoming JSON-RPC requests using the `yyjson` parser optimized for speed and minimal allocations [src/mcp/mcp.c:145-191]().
- Dispatching parsed requests to appropriate tool handlers from a registry of 14 core tools via a dispatch table [src/mcp/mcp.c:266-300]().
- Managing session state relating to the active project, including opening and caching SQLite database connections (`cbm_store_t`) [src/mcp/mcp.c:302-372]().
- Handling cancellation requests tied to in-flight JSON-RPC calls.
- Abstracting graph queries uniformly through a `cbm_store_t` based Querier interface.
- Supervising out-of-process indexing workers for robustness and isolation of expensive indexing tasks [src/mcp/index_supervisor.c:1-156]().

The server protocol supports precise error codes conforming to JSON-RPC 2.0 semantics, with request and response framing limited to reasonable sizes (max 10MB messages) for efficiency and safety.

Sources: [src/mcp/mcp.c:1-192]() [src/mcp/mcp.h:1-62]() [src/mcp/index_supervisor.c:1-156]()

---

## Server Struct (`cbm_mcp_server_t`)

The main server state is encapsulated in the `cbm_mcp_server_t` struct, defined internally in `src/mcp/mcp.c`. It holds all runtime information needed for request processing and resource management:

| Field                | Type                                        | Description                                                                                      |
|----------------------|---------------------------------------------|--------------------------------------------------------------------------------------------------|
| `store`              | `cbm_store_t*`                              | Currently opened SQLite graph store, unique per active project                                  |
| `store_path`         | `char*`                                    | Root directory path where project database files (`.db`) reside                                |
| `current_project`    | `char*`                                    | Name of the current active project                                                             |
| `tool_profile`       | `cbm_mcp_tool_profile_t`                    | Enum restricting API exposure (All, Analysis, Scout)                                           |
| `last_access_time`   | `time_t`                                   | Timestamp last used for idle store eviction                                                    |
| `watcher`            | `struct cbm_watcher*`                       | Pointer to file watcher subsystem for automatic changes triggering re-indexing                 |
| `index_executor`     | `cbm_mcp_index_executor_fn`                  | Optional callback for asynchronous indexing job execution in daemon mode                        |
| `config`             | `struct cbm_config*`                         | Pointer to configuration store with global and per-project settings                            |
| `session_context`    | `void*`                                     | Opaque pointer, owned externally for session lifetime context                                  |
| `mutation_begin_fn`  | `cbm_mcp_project_mutation_begin_fn`         | Callback to acquire a project mutation lease (blocking)                                        |
| `mutation_try_begin_fn`| `cbm_mcp_project_mutation_try_begin_fn`     | Non-blocking callback to try acquisition of a project mutation lease                           |
| `mutation_end_fn`    | `cbm_mcp_project_mutation_end_fn`           | Callback to release a held project mutation lease                                              |
| `cancel_id`          | `int64_t`                                   | ID of the JSON-RPC request currently under cancellation process                                |
| `cancel_id_str`      | `char*`                                    | String representation of `cancel_id` (for string IDs)                                         |
| `cancel_requested`   | `bool`                                     | Flag indicating cancellation is requested                                                    |
| `cancel_accepted`    | `bool`                                     | Flag indicating cancellation has been accepted and acted upon                                |

This encapsulation ensures all protocol state, session management, and cancellation logic are centralized.

Sources: [src/mcp/mcp.c:230-246]() [src/mcp/mcp.h:88-155]()

---

## Tool Registration and Dispatch

The MCP server exposes a set of discrete "tools" via JSON-RPC calls. These tools cover project management, graph queries, code searching, tracing, architecture analysis, and cross-repository intelligence.

### Tool Profile Restriction

The `tool_profile` in `cbm_mcp_server_t` restricts which tools are exposed:

- `MCP_TOOL_PROFILE_ALL`: Full surface.
- `MCP_TOOL_PROFILE_ANALYSIS`: Only analytical graph tools.
- `MCP_TOOL_PROFILE_SCOUT`: Minimal initial discovery tools.

This enforces appropriate API surface exposure depending on client or environment.

### 14 Registered Tools and Dispatch Table

The dispatch table `cbm_mcp_tool_dispatch_table` is defined in `src/mcp/mcp.c` (lines ~266-300). It maps tool names (string) to their respective handler functions, for example:

| Tool Name               | Handler Function          | Purpose                           |
|-------------------------|---------------------------|----------------------------------|
| `index_repository`       | `handle_index_repository` | Trigger full or incremental indexing of a repository |
| `list_projects`          | `handle_list_projects`    | Get all known projects           |
| `delete_project`         | `handle_delete_project`   | Remove project from store        |
| `index_status`           | `handle_index_status`     | Current index status per project |
| `search_graph`           | `handle_search_graph`     | Structural graph search queries  |
| `query_graph`            | `handle_query_graph`      | Advanced graph queries (Cypher)  |
| `get_graph_schema`       | `handle_get_graph_schema` | Retrieve graph schema info       |
| `trace_call_path`        | `handle_trace_call_path`  | Trace call chains                |
| `get_code_snippet`       | `handle_get_code_snippet` | Return source code snippets      |
| `search_code`            | `handle_search_code`      | Text-based source search         |
| `detect_changes`         | `handle_detect_changes`   | Identify source changes via VCS  |
| `get_architecture`       | `handle_get_architecture` | Architectural insights           |
| `manage_adr`             | `handle_manage_adr`       | Manage Architecture Decision Records |
| `list_cross_repo_targets`| `handle_list_cross_repo_targets` | Cross-repo intelligence targets   |
| `add_cross_repo_target`  | `handle_add_cross_repo_target` | Add targets for cross-repo indexing |
| `remove_cross_repo_target` | `handle_remove_cross_repo_target` | Remove cross-repo targets        |

Requests matching a tool name are dispatched to the corresponding handler passing the server state and parsed parameters, producing serialized JSON results or errors.

Sources: [src/mcp/mcp.c:266-300]() [src/mcp/mcp.h:96-112]()

---

## Session Management and Store Resolution

### Store Handling and Caching

Session management involves mapping requests to project-specific SQLite graph stores (`cbm_store_t`). The server implements lazy store opening and caching per active project:

- The function `resolve_store` handles this logic [src/mcp/mcp.c:302-359]().
- When a request for project `p` arrives:
  - If `p` matches the cached `current_project` and a `store` is open, return the cached store.
  - Otherwise close the existing store, open the SQLite database at `<store_path>/<p>.db`, and cache this new store and project name.
  - If no project is specified, fallback to an ephemeral in-memory store.

This avoids reopening databases for every request and improves performance while ensuring correct project isolation.

### Idle Store Eviction

To release resources when idle, `cbm_mcp_server_evict_idle` closes (`cbm_store_close`) the active store if the last access time has exceeded a timeout threshold (default 60 seconds) [src/mcp/mcp.c:360-372](). This limits memory usage by avoiding keeping large SQLite handles for inactive projects.

Sources: [src/mcp/mcp.c:99-101]() [src/mcp/mcp.c:302-372]()

---

## Indexing Supervision

Indexing of repositories is a resource-intensive process that can crash or hang the MCP server if run synchronously inside it. To avoid this, indexing jobs are supervised out-of-process using a worker/host architecture:

### Flow of Indexing Supervision

```mermaid
graph TD
    A["MCP Server"] --> B{"index_repository request?"}
    B -- Yes --> C{"Is current process worker?"}
    C -- No (host) --> D[Start worker subprocess via fork/exec]
    D --> E[Worker process runs `cli --index-worker`]
    E --> F[Worker sets role and logging]
    F --> G[Perform indexing in-process]
    G --> H[Write results to response file]
    H --> I[Exit Worker process]
    I --> D
    D --> J[Host monitors worker subprocess]
    J -- Worker exits --> K[Host reads response results]
    K --> A
    C -- Yes (worker) --> G

    style A fill:#ace,stroke:#333
    style E fill:#ace,stroke:#333
```

- When the MCP server receives `index_repository`, it checks if it is the host or worker.
- The host forks and execs a fresh worker process using the same binary with a special flag (`cli --index-worker`).
- The worker initializes indexer internals and runs the indexing logic.
- Progress and results are communicated using files.
- The host monitors the worker for crashes or timeouts and collects results.
- This separation isolates indexing errors and heavy memory use from the MCP server process, enhancing reliability and responsiveness.

### Technical Details

- Workers enable crash-durable logging to ensure logs survive crashes [src/mcp/index_supervisor.c:95-105]().
- Workers are passed memory budgets and other policies via environment variables [src/mcp/index_supervisor.c:60-75]().
- Workers implement crash isolation, timeouts, and process lifecycle management [src/mcp/index_supervisor.c:1-156], [src/foundation/subprocess.h]().

Sources: [src/mcp/index_supervisor.c:1-156]() [src/foundation/subprocess.h:1-120]()

---

## JSON-RPC 2.0 Protocol Implementation

### Parsing Requests

- Incoming MCP messages are JSON-RPC 2.0 requests encoded as single-line JSON [src/mcp/mcp.c:145-191]().
- Parsing uses the `yyjson` library for performance.
- The `cbm_jsonrpc_parse` function extracts required fields: `method` (string), `id` (integer or string), and `params_raw` (JSON subtree).

### Formatting Responses

- `cbm_jsonrpc_format_response` builds success responses with `result`.
- `cbm_jsonrpc_format_error` builds error responses compliant with JSON-RPC spec.
- Use of `YYJSON_WRITE_ALLOW_INVALID_UNICODE` flag bypasses UTF-8 strictness for legacy non-UTF8 data in some payloads [src/mcp/mcp.c:163-181]().

### Framing and Limits

- Messages are limited to a maximum 10MB size and 8KB headers to prevent unbounded memory growth from malformed or malicious input [src/mcp/mcp.c:134-141]().

### Cancellation

- Implementation tracks an active request ID and status flags for cancellation requests.
- Cancellation requests update flags that tool handlers check to terminate early if possible [src/mcp/mcp.c:240-250]().

---

## Querier Abstraction Pattern

The MCP server never deals with raw SQLite statements directly in the tool handlers. Instead, it interacts with graph data through the opaque `cbm_store_t` abstraction [src/store/store.c:114-154]().

- The `cbm_store_t` handle wraps an SQLite database connection with prepared statements and statement caching.
- It provides a clean API for CRUD on nodes, edges, projects, and file hashes in the code knowledge graph.
- All graph queries (searches, BFS traversals, schema queries) occur via `cbm_store_*` functions (e.g., `cbm_store_search`, `cbm_store_find_nodes_by_qn_suffix`).
- This layering decouples the MCP server and tool logic from SQLite internals, facilitating concurrency control, connection caching, and performance optimizations.

---

## Bridging Natural Language, Protocol, and Internal Code Entities

### High-Level Request Flow

This diagram illustrates how a natural language client query flows through the MCP server and the underlying graph store:

```mermaid
graph TD
    subgraph "Natural Language Space"
        Query["Query: 'Find function named Auth'"]
        ToolRequest["Tool Call: 'index_repository'"]
    end

    subgraph "MCP Server Layer"
        Parse["cbm_jsonrpc_parse() parses JSON-RPC request"]
        Server["cbm_mcp_server_t"]
        Dispatch["cbm_mcp_handle_tool() dispatches by tool name"]
        Store["cbm_store_t* (SQLite graph store)"]
    end

    subgraph "Graph Store Layer"
        Search["cbm_store_search_graph()"]
        Worker["cbm_index_worker_handle_t"]
        SQLite["sqlite3_stmt* prepared SQLite statements"]
    end

    Query --> Parse
    Parse --> Dispatch
    Dispatch -->|search_graph| Search
    Search --> SQLite

    ToolRequest --> Dispatch
    Dispatch -->|index_repository| Worker
```

---

Sources:  
[src/mcp/mcp.c:1-192]()  
[src/mcp/mcp.c:266-300]()  
[src/mcp/mcp.c:302-372]()  
[src/mcp/index_supervisor.c:1-156]()  
[src/store/store.c:114-154]()  
[src/mcp/mcp_internal.h:3-113]()

---

# Page: Parsing Engine

# Parsing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/cbm.c](internal/cbm/cbm.c)
- [internal/cbm/cbm.h](internal/cbm/cbm.h)
- [internal/cbm/extract_calls.c](internal/cbm/extract_calls.c)
- [internal/cbm/extract_channels.c](internal/cbm/extract_channels.c)
- [internal/cbm/extract_defs.c](internal/cbm/extract_defs.c)
- [internal/cbm/extract_env_accesses.c](internal/cbm/extract_env_accesses.c)
- [internal/cbm/extract_imports.c](internal/cbm/extract_imports.c)
- [internal/cbm/extract_node_stack.h](internal/cbm/extract_node_stack.h)
- [internal/cbm/extract_semantic.c](internal/cbm/extract_semantic.c)
- [internal/cbm/extract_type_assigns.c](internal/cbm/extract_type_assigns.c)
- [internal/cbm/extract_type_refs.c](internal/cbm/extract_type_refs.c)
- [internal/cbm/extract_unified.c](internal/cbm/extract_unified.c)
- [internal/cbm/extract_usages.c](internal/cbm/extract_usages.c)
- [internal/cbm/helpers.c](internal/cbm/helpers.c)
- [internal/cbm/helpers.h](internal/cbm/helpers.h)
- [internal/cbm/lang_specs.c](internal/cbm/lang_specs.c)
- [internal/cbm/preprocessor.cpp](internal/cbm/preprocessor.cpp)
- [internal/cbm/preprocessor.h](internal/cbm/preprocessor.h)
- [tests/repro/repro_call_argument_matrix_b.c](tests/repro/repro_call_argument_matrix_b.c)
- [tests/repro/repro_call_node_manifest.c](tests/repro/repro_call_node_manifest.c)
- [tests/repro/repro_grammar_config.c](tests/repro/repro_grammar_config.c)
- [tests/repro/repro_language_registry.c](tests/repro/repro_language_registry.c)
- [tests/repro/repro_reference_precision.c](tests/repro/repro_reference_precision.c)
- [tests/test_extraction.c](tests/test_extraction.c)
- [tests/test_index_resilience.c](tests/test_index_resilience.c)
- [tests/test_language_count_contract.sh](tests/test_language_count_contract.sh)
- [tests/test_parse_coverage.c](tests/test_parse_coverage.c)
- [tests/test_scope.c](tests/test_scope.c)

</details>



The Parsing Engine (`internal/cbm`) is the core C library subsystem that integrates Tree-sitter parsing technology with extraction logic. It transforms raw source code into rich, structured semantic data. This powerful engine supports parsing, AST traversal, and extraction of language constructs such as definitions, calls, imports, usages, and scopes for over 155 programming languages, feeding the persistent knowledge graph that the MCP server builds upon.

This leaf subsystem is critical for converting source code into the `CBMFileResult` extraction result structures consumed by higher-level indexing and querying components.

---

## Architecture Overview

The Parsing Engine is organized as a layered system combining Tree-sitter infrastructure, language specifications, and modular extractors coordinated via the main extraction context and C API.

### Parsing Engine Data Flow
```mermaid
graph TB
    subgraph "Go Layer (internal/cbm)"
        Init["cbm.Init()<br/>sync.Once initialization"]
        Extract["cbm.ExtractFile()<br/>Public API"]
        Convert["convertResult()<br/>C→Go marshaling"]
    end
    
    subgraph "CGO Boundary"
        CGO["CGO Bridge<br/>unsafe.Pointer<br/>C.CString & C.GoString"]
    end
    
    subgraph "C Library (internal/cbm)"
        CExtract["cbm_extract_file()<br/>Main entry point"]
        ParserPool["TSParser Pool<br/>get_thread_parser()"]
        Extractors["Sub-extractors:<br/>extract_defs, extract_calls, extract_unified"]
        Arena["CBMArena<br/>Bump allocator"]
    end
    
    subgraph "Language Specs"
        LangSpec["CBMLangSpec struct<br/>lang_specs.c registry"]
        Grammar["155 Tree-sitter Grammars<br/>extern const TSLanguage*"]
    end
    
    Init --> CGO
    Extract --> CGO
    CGO --> CExtract
    CExtract --> ParserPool
    ParserPool --> Grammar
    ParserPool --> Extractors
    Extractors --> Arena
    CExtract --> Arena
    Arena --> Convert
    Convert --> Extract
    
    LangSpec -.-> Extractors
```

**Explanation:**
- The **Go Layer** exposes `cbm.ExtractFile` as the public entry point for parsing and extraction, marshaling parameters across the CGO boundary.
- The **CGO Boundary** safely transfers strings and pointers between Go and C.
- The **C Library** houses the main parsing engine:
  - `cbm_extract_file()` is the core API driving parsing and extraction on a source buffer.
  - A pool of thread-local `TSParser` instances maximizes concurrency with minimal overhead.
  - Modular extractors (`extract_defs.c`, `extract_calls.c`, `extract_unified.c`) each analyze and extract semantic entities in separate passes.
  - The `CBMArena` bump allocator manages transient memory efficiently during extraction.
- The **Language Specs** subsystem (`lang_specs.c`) registers all supported Tree-sitter grammars, providing metadata and AST node kind mappings.

**Sources:**  
[internal/cbm/cbm.c:1-210](), [internal/cbm/lang_specs.c:1-178](), [internal/cbm/extract_defs.c:1-168]()

---

## C Library Interface (CBM)

The Parsing Engine exports a C API that clients (like the Go MCP server) use to perform parsing and extraction.

### Main API Function: `cbm_extract_file`

```c
CBMFileResult *cbm_extract_file(const char *source, int source_len, CBMLanguage language,
                               const char *proj, const char *path, unsigned int flags,
                               const char *config_json, const char *override_svc_param);
```

- This function takes a source code string buffer with length and language enum, along with optional project and file path metadata.
- It parses the source using Tree-sitter and extracts semantic entities: definitions, calls, imports, usages, etc.
- Extraction results are returned as a heap-allocated `CBMFileResult` structure backed by an arena; the caller must free it via `cbm_free_result()` [internal/cbm/cbm.c:171-207]() and [internal/cbm/cbm.h:262-324]().

### Handling Growable Arrays and Arena Allocation

The codebase uses a macro `GROW_ARRAY` to grow and realloc extract result arrays safely inside the arena:

```c
#define GROW_ARRAY(arr, arena)                                                                   \
    do {                                                                                         \
        if ((arr)->count >= (arr)->cap) {                                                        \
            int new_cap = (arr)->cap == 0 ? CBM_SZ_32 : (arr)->cap * PAIR_LEN;                   \
            void *new_items = cbm_arena_alloc((arena), (size_t)new_cap * sizeof(*(arr)->items)); \
            if (!new_items)                                                                      \
                return;                                                                          \
            if ((arr)->items && (arr)->count > 0) {                                              \
                memcpy(new_items, (arr)->items, (size_t)(arr)->count * sizeof(*(arr)->items));   \
            }                                                                                    \
            (arr)->items = new_items;                                                            \
            (arr)->cap = new_cap;                                                                \
        }                                                                                        \
    } while (0)
```

Every result array (definitions, calls, imports) uses such an allocator pattern for efficiency [internal/cbm/cbm.c:113-126]().

### Profiling and Atomic Counters

The engine tracks atomic, thread-safe global counters for performance profiling:

| Counter               | Description                         |
|-----------------------|-----------------------------------|
| `total_parse_ns`      | Accumulated nanoseconds spent parsing |
| `total_extract_ns`    | Nanoseconds spent in extraction logic |
| `total_lsp_ns`        | Advanced LSP-style analysis time   |
| `total_preprocess_ns` | Time spent in preprocessing        |
| `total_files`         | Total files extracted              |

These counters are used for diagnostics and benchmarking [internal/cbm/cbm.c:40-120]().

---

## Tree-sitter Integration and Language Specifications

Tree-sitter bindings lie at the heart of the parsing engine, enabling fast and incremental parsing for a broad set of languages.

### Tree-sitter Grammar Registry

Within `lang_specs.c`, the Parsing Engine declares 159 external symbols referencing compiled Tree-sitter grammars, e.g.:

```c
extern const TSLanguage *tree_sitter_go(void);
extern const TSLanguage *tree_sitter_python(void);
extern const TSLanguage *tree_sitter_typescript(void);
extern const TSLanguage *tree_sitter_rust(void);
extern const TSLanguage *tree_sitter_form(void);
extern const TSLanguage *tree_sitter_magma(void);
```

These are C functions returning the language grammar for Tree-sitter to instantiate parsers [internal/cbm/lang_specs.c:3-141]().

### Language Specification Struct (`CBMLangSpec`)

The `CBMLangSpec` structure encapsulates per-language metadata such as:

- Tree-sitter language pointer (`language`)
- Sets of node types for functions, classes, calls, imports, comments, etc.
- Keywords and reserved words for filtering
- Extraction quirks and flags

This struct guides the extraction process to interpret the AST properly and is shared across the extractors [internal/cbm/lang_specs.c:200-350]().

---

## Extraction API and AST Traversal

Extraction converts the Tree-sitter syntax tree into semantic entities. The engine leverages multiple source files specializing in different concerns:

- **extract_defs.c** – Extracts definitions like functions, classes, variables.
- **extract_calls.c** – Extracts call expressions, callee names, call sites.
- **extract_imports.c** – Extracts import statements and modules.
- **extract_unified.c** – Manages scope tracking, semantic relations.

### Non-Recursive Identifier Token Extraction

To compute fingerprints, the extractor gathers identifier tokens from function/method bodies with a bounded stack traversal:

- Uses a fixed-size explicit stack to avoid recursion.
- Collects up to 128 unique identifiers.
- Deduplicates tokens by hashing them before appending to a buffer.
- Returns a space-separated token string allocated in the arena.

This is implemented in `extract_body_ident_tokens`, used in fingerprinting [internal/cbm/extract_defs.c:90-131]():

```c
static char *extract_body_ident_tokens(CBMExtractCtx *ctx, TSNode body) {
    enum { BT_STACK = 512, BT_BUF = 2048, BT_MAX_IDENTS = 128, BT_SEEN = 256, BT_SEEN_MASK = 255 };
    TSNode bt_stack[BT_STACK];
    int bt_top = 0;
    bt_stack[bt_top++] = body;
    char bt_buf[BT_BUF];
    int bt_pos = 0;
    uint32_t bt_seen[BT_SEEN];
    memset(bt_seen, 0, sizeof(bt_seen));
    int bt_count = 0;

    while (bt_top > 0 && bt_count < BT_MAX_IDENTS) {
        TSNode nd = bt_stack[--bt_top];
        uint32_t nc = ts_node_child_count(nd);
        if (nc == 0) {
            const char *k = ts_node_type(nd);
            if (is_identifier_type(k)) {
                uint32_t s = ts_node_start_byte(nd);
                int len = (int)(ts_node_end_byte(nd) - s);
                try_append_ident(...);
            }
        } else {
            for (int i = (int)nc - 1; i >= 0 && bt_top < BT_STACK; i--) {
                bt_stack[bt_top++] = ts_node_child(nd, (uint32_t)i);
            }
        }
    }
    if (bt_pos > 0) {
        bt_buf[bt_pos] = '\0';
        return cbm_arena_strdup(ctx->arena, bt_buf);
    }
    return NULL;
}
```

### MinHash Fingerprint Computation

Fingerprints enable detection of semantically similar functions:

- The function `compute_fingerprint` uses `cbm_minhash_compute` over the function body AST.
- Stores an arena-allocated array of fingerprint integers in the definition.
- Also computes an AST structural profile for similarity heuristics [internal/cbm/extract_defs.c:136-170]().

### Call Resolution and LSP Integration

- Calls are extracted with callee name resolution including chained selectors (e.g., `pb.NewFooClient(conn).GetBar`).
- The function `resolve_chained_selector` recursively unpacks such chains to build dot-separated callee identifiers [internal/cbm/extract_calls.c:143-160]().

Additionally, certain language-specific call-suffix dispatching supports interop method resolution (e.g., IRIS Python), implemented in `cbm_string_dispatch_suffixes` [internal/cbm/extract_calls.c:85-98]().

### Scope Management and Stack

The unified extractor (`extract_unified.c`) manages a robust lexical scope stack tracking function, class, and module scopes:

- The `WalkState` struct holds `scope_top`, `scopes` array, `lexical_scopes`, and related counters.
- Functions exist to grow the scope capacity dynamically and manage the stack on AST traversal.
- `add_lexical_scope` pushes scopes with parent/lookup parent linkage.
- For Python, a specialized parameter binding count map guards against spurious call resolutions due to shadowed parameters [internal/cbm/extract_unified.c:18-172]().

### Extraction Entity Flow

```mermaid
graph TD
    Source["Source Code (char *, length)"]
    Parse["Tree-sitter Parse<br/>(TSParser, TSTree)"]
    RootNode["TSNode root"]
    ExtractDefs["extract_defs.c Extract Definitions"]
    ComputeFP["compute_fingerprint() for MinHash"]
    ExtractCalls["extract_calls.c Extract Calls"]
    ExtractImports["extract_imports.c Extract Imports"]
    Scope["extract_unified.c Scope stack management"]
    Arena["CBMArena memory allocator"]
    Result["CBMFileResult (defs, calls, imports, usages)"]

    Source --> Parse
    Parse --> RootNode
    RootNode --> ExtractDefs
    ExtractDefs --> ComputeFP
    RootNode --> ExtractCalls
    RootNode --> ExtractImports
    ExtractDefs --> Arena
    ExtractCalls --> Arena
    ExtractImports --> Arena
    Arena --> Result
    Scope -.-> Result
```

**Sources:**  
[internal/cbm/extract_defs.c:84-168](), [internal/cbm/extract_calls.c:1-163](), [internal/cbm/extract_unified.c:17-172](), [internal/cbm/cbm.c:150-210]()

---

## Summary

The Parsing Engine is a sophisticated C subsystem that bridges raw source code to structured semantic extractions. Using Tree-sitter, language specifications, and specialized extraction modules, it robustly produces detailed semantic graphs with definitions, calls, imports, and usages. It also includes advanced features like MinHash fingerprinting for semantic similarity and tightly managed lexical scopes for precise resolution.

Its high concurrency and low overhead design, including thread-local parser pools and bump allocator arenas, enable efficient handling of large codebases in various languages. The output `CBMFileResult` data structure is the foundational artifact for indexing and querying within the MCP server.

---

# Key Files and Components

| File                      | Role                                       |
|---------------------------|--------------------------------------------|
| `internal/cbm/cbm.c`      | Main extraction engine and API entry point |
| `internal/cbm/lang_specs.c` | Language grammar registry and spec structs |
| `internal/cbm/extract_defs.c` | Function/class/definition extraction and fingerprinting |
| `internal/cbm/extract_calls.c`| Call site and callee name extraction       |
| `internal/cbm/extract_imports.c` | Import statements extraction               |
| `internal/cbm/extract_unified.c` | Scope management and unified extraction coordination |
| `internal/cbm/cbm.h`      | API declarations, enums, and data structures |
| `internal/cbm/helpers.c`  | Utility methods for node text, keywords, etc.|

---

This page detailed the architecture, data flow, key components, and technical implementation of the parsing engine and extraction library that fuels the MCP indexing pipeline core.

**Sources:**  
[internal/cbm/cbm.c:1-210](), [internal/cbm/lang_specs.c:1-178](), [internal/cbm/extract_defs.c:1-168](), [internal/cbm/extract_calls.c:1-163](), [internal/cbm/extract_unified.c:17-172]()

---

# Page: Indexing Pipeline

# Indexing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipeline/pass_calls.c](src/pipeline/pass_calls.c)
- [src/pipeline/pass_definitions.c](src/pipeline/pass_definitions.c)
- [src/pipeline/pass_parallel.c](src/pipeline/pass_parallel.c)
- [src/pipeline/pipeline.c](src/pipeline/pipeline.c)
- [src/pipeline/pipeline.h](src/pipeline/pipeline.h)
- [src/pipeline/pipeline_incremental.c](src/pipeline/pipeline_incremental.c)
- [src/pipeline/pipeline_internal.h](src/pipeline/pipeline_internal.h)
- [src/pipeline/registry.c](src/pipeline/registry.c)
- [tests/test_pipeline.c](tests/test_pipeline.c)
- [tests/test_registry.c](tests/test_registry.c)

</details>





This page documents the multi-pass pipeline that transforms a source tree into a queryable knowledge graph. It covers the orchestration logic in `src/pipeline/pipeline.c`, the order of passes, incremental indexing mechanics, and the complete catalog of node labels and edge types produced. For details on individual subsystems, see child pages: [File Discovery](#5.4.1), [Entity Extraction](#5.4.2), [Call Resolution and Type Inference](#5.4.3), [Semantic Passes](#5.4.4), [HTTP Link and Infrastructure Detection](#5.4.5), [Community Detection and Cross-Repo Intelligence](#5.4.6), [Memory Management and Optimization](#5.4.7), and [Incremental Indexing](#5.4.8). For the graph store that receives the output, see [Graph Store](#5.5).

## Overview

The `cbm_pipeline_t` struct in `src/pipeline/pipeline.c` coordinates a multi-phase indexing workflow that transforms a repository into an optimized in-memory knowledge graph (`GraphBuffer`) followed by a durable SQLite graph store. It runs on-demand or as a background daemon job.

The indexing pipeline uses a multi-pass strategy with explicit separation between discovery, extraction, resolution, enrichment, and final storage. This enables high parallelism and incremental re-indexing optimizations.

The core indexing phases are:

1. **File Discovery & Structure** — Locate source files respecting ignore configs, symlinks, and project settings; construct structural nodes (`Project`, `Folder`, `File`, `Package`).

2. **Entity Extraction (Definition Discovery)** — Parse source files once (Phase 3A) via Tree-sitter-based extraction, create definition nodes (`Function`, `Class`, `Method`, `Variable`, etc.), and build a per-file extraction result cache.

3. **Call Resolution and Type Inference** — Use a multi-strategy resolution pipeline to link calls to definitions, including import-map lookups, same-module heuristics, unique name matches, and suffix matching. This phase leverages `FunctionRegistry`.

4. **Semantic Passes and Edges** — Build richer graph edges representing imports, usages, type references, inheritance, decorators, throws, read/write accesses, semantic linkages (e.g., `SIMILAR_TO`, `SEMANTICALLY_RELATED`), and more.

5. **HTTP Link and Infrastructure Detection** — Detect routes, Kubernetes, Docker, Terraform, environment, and config links.

6. **Community Detection and Cross-Repo Intelligence** — Louvain clustering to detect communities, member-of relations, and cross-repository change/churn edges.

7. **Memory Management and Optimization** — Use memory budgets, arena allocators, mimalloc tuning, adaptive back-pressure, result spilling to disk, and compressed graph dump.

8. **Incremental Indexing** — Incrementally update existing graph stores by classifying changed files, preserving inbound edges, cascading deletions, and partial re-extraction.

Each phase is represented by one or more C source files implementing dedicated pass logic. Phases rely heavily on the `GraphBuffer` abstraction that enables flattened, compact node/edge storage optimized for fast ingestion and queries.

This slice of the architecture enables scale to very large repositories by avoiding repeated parsing, aggressively caching intermediate results, and exploiting parallel execution where feasible. Incremental indexing dramatically reduces re-index times in day-to-day usage.

Sources: [src/pipeline/pipeline.c:1-12](), [src/pipeline/pass_parallel.c:1-12](), [src/pipeline/pipeline_incremental.c:1-30]()

## Pipeline Struct and Memory Model

The pipeline's main struct stores all run state including config, paths, cancellation, memory arenas, and buffers:

```c
struct cbm_pipeline {
    char *repo_path;
    char *db_path;
    char *project_name;
    cbm_git_context_t git_ctx;
    char *branch_qn;
    cbm_index_mode_t mode;
    atomic_int cancelled_storage;
    atomic_int *cancelled;
    bool persistence; /* write .codebase-memory/graph.db.zst after indexing */

    cbm_gbuf_t *gbuf;       /* In-memory graph buffer aggregation */
    cbm_registry_t *registry; /* Call/definition registry */
    char **excluded_dirs;   /* Discovery exclusions */
    int excluded_count;
    cbm_userconfig_t *userconfig; /* per-project user overrides */
};
```

Internally, the in-memory `cbm_gbuf_t` (GraphBuffer) aggregates nodes and edges fetched from discoveries and passes before bulk dump. The `cbm_registry_t` indexes callable symbols by qualified name to aid call resolution.

Memory management is optimized across passes with arenas, slab allocators, and a strict total resident retention limit for source file contents to control RSS usage during parallel extraction. Excess results are spilled to disk caches.

Cancellation is cooperative and uses atomic flags accessible from any thread.

Sources: [src/pipeline/pipeline.c:78-132](), [src/pipeline/pipeline_internal.h:80-90](), [src/pipeline/pass_parallel.c:30-67]()

## Top-Level Execution: `cbm_pipeline_run()`

`cbm_pipeline_run()` governs the full lifecycle of an indexing operation:

```mermaid
graph TD
    A["cbm_pipeline_run()"] --> B{Try to acquire global pipeline lock};
    B -- success --> C["Initialize in-memory GraphBuffer (cbm_gbuf_t)"];
    C --> D["Load user config (cbm_userconfig_t)"];
    D --> E["Detect Git context and branch"];
    E --> F["Open or create SQLite store (cbm_store_t)"];
    F --> G{Is store empty?};
    G -- yes --> H["Run full indexing workflow (cbm_pipeline_run_full)"];
    G -- no --> I["Run incremental indexing (cbm_pipeline_run_incremental)"];
    H --> J["Dump GraphBuffer contents to SQLite store"];
    I --> J;
    J --> K["Checkpoint DB and release lock"];
    K --> L[Done]
```

The global atomic lock prevents concurrent pipeline runs on the same DB file.

`cbm_pipeline_run_full()` executes the entire multi-pass sequence and produces a fresh graph buffer dump.

`cbm_pipeline_run_incremental()` compares file mtimes and hashes to selectively reindex only changed files, merging updates into the existing DB.

Sources: [src/pipeline/pipeline.c:163-178](), [src/pipeline/pipeline.c:232-234](), [src/pipeline/pipeline_incremental.c:1-40]()

## Full Indexing Pass Sequence and Parallel Architecture

The full pipeline is organized into a multi-phase parallel pipeline for efficiency:

```mermaid
graph TD
    A["cbm_pipeline_run_full()"] --> B["File discovery: List files and dirs"];
    B --> C["Pass 1: Structure nodes (Project, Folder, Package, File)"];
    C --> D["Phase 3A: Parallel extraction & per-worker GraphBuffers"];
    D --> E["Phase 3B: Serial call registry construction from cached results"];
    E --> F["Phase 4: Parallel semantic resolution (calls, usages, edges)"];
    F --> G["Additional semantic passes (imports, decorators, inherits, throws)"];
    G --> H["HTTP & infrastructure detection"];
    H --> I["Community detection & cross-repo edges"];
    I --> J["Memory management and optimizations"];
    J --> K["Dump final GraphBuffer to SQLite store"];
```

**Key optimization:** Each source file is read and parsed exactly once in Phase 3A. The extraction results (definitions, imports, calls) are cached. Later phases reuse these cached CBMFileResult entries to avoid duplicated parsing IO and CPU.

Parallel phases use per-worker GraphBuffer instances that are merged efficiently at pass boundaries.

The pipeline uses a combination of parallel workers and serialized steps to balance maximal concurrency and safe registry updates.

Sources: [src/pipeline/pass_parallel.c:4-10](), [src/pipeline/pipeline.c:1-12]()

## Child Pages for Details

- **[File Discovery](#5.4.1)** — repository file enumeration, `.gitignore`/`.cbmignore` support, symlink handling, language/user config
- **[Entity Extraction](#5.4.2)** — multi-pass extraction of structural nodes and definitions, CBMDefinition node types, fully qualified name calculation, extraction result caching
- **[Call Resolution and Type Inference](#5.4.3)** — the call resolution strategy chain, FunctionRegistry, import and module resolution heuristics, cross-LSP integration
- **[Semantic Passes](#5.4.4)** — enrichment passes for imports, usage edges, inheritance, semantic similarity, edge scoring, importance metrics
- **[HTTP Link and Infrastructure Detection](#5.4.5)** — HTTP route node detection, Dockerfile/Terraform/Kubernetes environment scanning, config links, doclink relations
- **[Community Detection and Cross-Repo Intelligence](#5.4.6)** — Louvain clustering, community membership edges, repository churn and co-change tracking, cross-repository graph edges
- **[Memory Management and Optimization](#5.4.7)** — resident memory budgeting, mimalloc tuning, arena/slab allocator usage, result spilling and flushing, diagnostics
- **[Incremental Indexing](#5.4.8)** — semantic manifest tracking, file hash classification, inbound edge preservation, deletion cascades, full fallback cases

## Bridging Natural Language to Code Entity Space

The indexing pipeline maps user questions and queries into code entity graph nodes through these components:

```mermaid
graph TD
    subgraph Natural_Language_Space
        UQ["User Query: 'Find definition of Serve()'"]
        UI["UI / Client Input"]
    end

    UI -->|index request| PL["Indexing Pipeline (cbm_pipeline_t)"]
    PL -->|discovers files| FD["File Discovery (discover)"]
    PL -->|extracts definitions| EE["Entity Extraction (pass_definitions.c)"]
    PL -->|builds registry| CR["Call Resolution (pass_calls.c, registry.c)"]
    PL -->|computes semantic edges| SP["Semantic Passes (pass_semantic_edges.c)"]
    PL -->|outputs nodes/edges| GB["GraphBuffer (cbm_gbuf_t)"]

    GB -->|persists to| SQL["SQLite DB (cbm_store_t)"]
    SQL -->|query engine| QE["Graph Query Tools"]

    UQ -.->|query via MCP protocol| QE
```

This shows natural language-driven user interactions get mapped into a protocol driven pipeline that discovers, extracts, resolves, and enriches code structure, finally persisting to a graph store queried efficiently.

Sources: [src/pipeline/pipeline.c:1-12](), [src/pipeline/pass_calls.c:1-10](), [src/pipeline/registry.c:1-80](), [src/pipeline/pass_semantic_edges.c:1-190]()

```mermaid
graph TD
    subgraph Indexing Pipeline Components
        FD["discover/ — file discovery"]
        PD["pass_definitions.c — entity extraction"]
        PC["pass_calls.c — call resolution"]
        PP["pass_parallel.c — parallel orchestration"]
        GB["graph_buffer/graph_buffer.c — in-memory graph buffer"]
        SI["sqlite_writer.c — dump graph buffer to SQLite"]
    end

    FD --> PD --> PC --> PP --> GB --> SI
    PP --> PC
```

These components form the core code entity processing chain interfacing with graph buffer and persistent graph stores.

Sources: [src/pipeline/pipeline.c:1-12](), [src/pipeline/pass_parallel.c:1-12](), [src/pipeline/pass_definitions.c:1-40](), [src/pipeline/pass_calls.c:1-90](), [src/graph_buffer/graph_buffer.h:25-34]()

## Summary

The indexing pipeline provides a performant, scalable, and well-structured multi-pass architecture enabling:

- Efficient, non-redundant source file processing with cached extraction results
- Parallel phases optimizing CPU and memory usage, bounded by strict memory budgets
- Incremental re-indexing that preserves graph correctness and edges
- Rich semantic edges enabling advanced querying like call resolution, usage, implements, test relations, and semantic similarity
- Modular pass design allowing targeted enhancements per codebase area
- Robust locking, cancellation, and error tracking for deploy-time reliability

The pipeline is the beating heart of the MCP server's ability to encode vast codebases into a fast structural and semantic knowledge graph, ready for sub-millisecond queries.

For comprehensive analysis of each phase, see the detailed child pages linked above.

---

## Sources

- [src/pipeline/pipeline.c:1-183]()
- [src/pipeline/pipeline_internal.h:1-144]()
- [src/pipeline/pass_parallel.c:1-159]()
- [src/pipeline/pass_calls.c:1-190]()
- [src/pipeline/pass_definitions.c:1-206]()
- [src/pipeline/pipeline_incremental.c:1-190]()
- [src/pipeline/registry.c:1-185]()
- [internal/cbm/cbm.h:182-217]()

---

# Page: File Discovery

# File Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/discover/discover.c](src/discover/discover.c)
- [src/discover/discover.h](src/discover/discover.h)
- [src/discover/gitignore.c](src/discover/gitignore.c)
- [src/discover/language.c](src/discover/language.c)
- [src/discover/userconfig.c](src/discover/userconfig.c)
- [src/discover/userconfig.h](src/discover/userconfig.h)
- [tests/test_discover.c](tests/test_discover.c)
- [tests/test_gitignore.c](tests/test_gitignore.c)
- [tests/test_language.c](tests/test_language.c)
- [tests/test_userconfig.c](tests/test_userconfig.c)

</details>





This page covers the `discover` package's implementation, focusing on how it recursively enumerates all relevant source files in a repository. It details the built-in and user-configurable skipping logic, distinguishes between `cbm_index_mode_t` options, handles gitignore parsing, and classifies files for indexing. This file list is the essential input for the indexing pipeline.

---

## Purpose and Position in the Pipeline

File discovery is the initial step in the indexing pipeline. Its sole responsibility is to traverse the repository directory tree to produce a precise list of source files (`cbm_file_info_t`) to be indexed. This step operates purely on the filesystem without any database interaction.

The discovery process is invoked via `cbm_discover` [src/discover/discover.h:135-136]() or `cbm_discover_ex` [src/discover/discover.h:156-158](), which applies a hierarchy of filters: hardcoded skip lists, gitignore patterns, and language-based inclusion.

Sources: [src/discover/discover.h:1-11](), [src/discover/discover.c:1-10]()

---

## Core Data Type: `cbm_file_info_t`

The central data structure representing each discovered file is defined in the discovery layer:

```c
typedef struct {
    char *path;           /* absolute path (heap-allocated) */
    char *rel_path;       /* relative to repo root (heap-allocated) */
    CBMLanguage language; /* detected language */
    int64_t size;         /* file size in bytes */
} cbm_file_info_t;
```

- **`path`**: The canonical absolute filesystem path.
- **`rel_path`**: Used for consistent referencing within the project context.
- **`language`**: Assigned based on file extension, special filenames, and user overrides via `userconfig.c`.
- **`size`**: Captured during discovery to allow filtering by maximum file size [src/discover/discover.h:122-146]().

Sources: [src/discover/discover.h:112-146]()

---

## Entry Point: `cbm_discover`

The `cbm_discover` function orchestrates the recursive walk.

### Discovery Workflow
1.  **Initialization**: Resolves the repository path and initializes `cbm_discover_opts_t`.
2.  **Recursive Walk**: Performs a traversal of the directory tree.
3.  **Directory Filtering**: Calls `cbm_should_skip_dir` [src/discover/discover.h:124-126]() for every directory. This checks a hardcoded list of 60+ directories to skip, such as `.git`, `node_modules`, and many language/tool-specific cache or build directories [src/discover/discover.c:31-62]().
4.  **Gitignore Matching**: If a `.gitignore` or `.cbmignore` is present, it uses `cbm_gitignore_match_result` [src/discover/discover.c:29]() to filter paths based on the combined ignore patterns.
5.  **File Filtering**:
    -   Applies `cbm_has_ignored_suffix` [src/discover/discover.h:128-130]() to exclude files by suffix (e.g., `.pyc`, `.png`, `.wasm`) [src/discover/discover.c:64-78]().
    -   Applies `cbm_should_skip_filename` [src/discover/discover.h:131-133]() in `CBM_MODE_FAST` to skip common documentation or lock files like LICENSE, `go.sum` [src/discover/discover.c:80-89]().
    -   Filters JSON files against a curated list of ignored JSON config files (e.g., `package-lock.json`, `tsconfig.json`) [src/discover/discover.c:98-110]().
6.  **Language Detection**: Maps the file to a `CBMLanguage` enum using `cbm_language_for_filename` [src/discover/discover.h:24-29]() and falls back to `cbm_language_for_extension` [src/discover/discover.h:30-33]().
7.  **Result Collection**: Files passing all filters are appended to the output list with their determined language and size metadata.

Sources: [src/discover/discover.c:1-110](), [src/discover/discover.h:110-146]()

### Discovery Control Flow

```mermaid
graph TD
    A["cbm_discover(repo_path, opts)"] --> B["Initialize Walk"]
    B --> C["Recursive Walk"]
    C --> D{"Is Directory?"}
    D -- "Yes" --> E["cbm_should_skip_dir(dirname, mode)"]
    E -- "Skip" --> C
    E -- "Keep" --> GI_DIR{"Gitignore Match Directory?"}
    GI_DIR -- "Yes" --> C
    GI_DIR -- "No" --> C
    D -- "No" --> F["cbm_has_ignored_suffix(filename, mode)"]
    F -- "Yes" --> C
    F -- "No" --> GI_FILE{"Gitignore Match File?"}
    GI_FILE -- "Yes" --> C
    GI_FILE -- "No" --> G["IndexMode Filtering on Filename"]
    G -- "Fast/Moderate" --> H["cbm_should_skip_filename(filename, mode)"]
    H -- "Yes" --> C
    H -- "No" --> I["cbm_language_for_filename(filename)"]
    I --> J{"Language Found?"}
    J -- "No" --> K["cbm_language_for_extension(ext)"]
    K -- "Known" --> L["Append to cbm_file_info_t array"]
    K -- "Unknown" --> C
    L --> C
```

Sources: [src/discover/discover.c:31-110](), [src/discover/discover.h:124-146]()

---

## Hardcoded Directory and File Filters

### Directory Skips

The discovery layer uses built-in static lists for directories and file suffixes that are universally or conditionally skipped:

| Category             | Examples                                                             | Applies in Mode       |
|----------------------|----------------------------------------------------------------------|----------------------|
| **Always Skip**       | `.git`, `.hg`, `.svn`, `.worktrees`, `.idea`, `.vscode`, `node_modules`, `.cache`, `.venv`, `dist`, `target`, `.terraform`, `.codebase-memory`, `vendor`, `bazel-bin`, `.cargo`, `.netlify` | All (Full/Mod/Fast)  |
| **Fast Skip**         | `docs`, `examples`, `__tests__`, `fixtures`, `testdata`, `generated`, `assets`, `third_party`, `scripts`, `bin`, `build`, `out` | Only in `CBM_MODE_FAST` and `CBM_MODE_MODERATE` |

This layered skip approach helps optimize discovery time by ignoring common generated or irrelevant folders aggressively in faster index modes [src/discover/discover.c:31-62]().

### File Suffix Filters

- **Always ignored suffixes** include compiled artifacts and binaries (`.pyc`, `.o`, `.so`, `.dll`, `.class`), common image formats (`.png`, `.jpg`, `.webp`), and other non-source data files (`.wasm`, `.sqlite`, `.db`) to avoid indexing irrelevant content [src/discover/discover.c:66-70]().

- **Fast-mode additional ignores** cover large archives and media files (`.zip`, `.tar`, `.mp3`, `.mp4`, `.pdf`) and some security/material certificates and logs [src/discover/discover.c:71-79]().

- **Fast-mode additional filename skips** target typical documentation and frequently ignored files like `LICENSE`, `CHANGELOG.md`, `go.sum` [src/discover/discover.c:82-89]().

Sources: [src/discover/discover.c:31-89](), [tests/test_discover.c:52-245]()

---

## Gitignore-Style Pattern Support

Gitignore parsing and matching is implemented in `gitignore.c`:

- **Core Pattern Features**:
  - `*` matches any sequence except `/`
  - `**` matches recursively any path components
  - `?` matches any single character except `/`
  - Character classes `[abc]`, `[a-z]`
  - `!` to negate patterns
  - Trailing `/` anchors matches to directories only
  - Patterns containing `/` are rooted to the repository root [src/discover/gitignore.c:5-13]().

- **Matching Algorithm**:
  - Uses recursive backtracking with a capped step budget (`GI_MATCH_MAX_STEPS=20000`) to prevent pathological patterns from stalling discovery
  - Supports anchored, negated, and directory-only matching semantics closely following `.gitignore` behavior [src/discover/gitignore.c:36-250]().

- **Merging**:
  - Supports merging global exclude patterns and per-project `.gitignore` or `.cbmignore` patterns, enabling customization without false negatives [src/discover/discover.h:98-106]().

Sources: [src/discover/gitignore.c:1-252](), [tests/test_gitignore.c:13-185]()

---

## Index Modes and Their Impact on Discovery

File discovery filtering is further controlled by the `cbm_index_mode_t` enum, which adjusts the aggressiveness of skipping:

| Mode                | Value | Filtering Behavior                                            | Purpose                          |
|---------------------|-------|--------------------------------------------------------------|---------------------------------|
| `CBM_MODE_FULL`      | 0     | Minimal filtering — skips only "always skip" files/dirs     | Maximum indexing coverage       |
| `CBM_MODE_MODERATE`  | 1     | Applies some fast-mode filtering but runs semantic passes   | Moderate performance            |
| `CBM_MODE_FAST`      | 2     | Aggressive skipping including docs, tests, samples, lock files | Fast indexing, reduced coverage |

The values of this enum are carefully matched to other pipeline modules to avoid filtering mismatches [src/discover/discover.h:115-121](), [src/discover/discover.c:54-61]().

Sources: [src/discover/discover.h:115-121](), [src/discover/discover.c:54-62]()

---

## Language Detection and Per-Project User Configuration

Discovery assigns a language to each file to enable per-language parsers and analyses.

### Detection Strategy

1. **User Overrides**:  
   Consults global or project-specific user configuration defined in JSON (`extra_extensions`) to map custom or uncommon file extensions to a language. This uses a process-global pointer `g_userconfig` set by `cbm_set_user_lang_config`. Project configs override global configs, allowing fine-tuned mappings per repository [src/discover/userconfig.c:1-60]().

2. **Filename Matching**:  
   Matches special filenames (e.g., `Makefile`, `Dockerfile`) recognized as particular languages regardless of extensions [src/discover/language.c:251-280]().

3. **Extension Matching**:  
   Maps all known extensions (150+) using a sorted static table (`EXT_TABLE`) from `language.c` [src/discover/language.c:31-290]().

4. **Disambiguation**:  
   For ambiguous extensions or filenames such as `.m` files, which could be Objective-C, Magma, or MATLAB, a content-based heuristic reads the first 4KB to decide [src/discover/discover.h:38-42](). Similar disambiguations exist for `.cls`, `.frm`, `.inc` files.

### User Configuration File Locations

- **Global config**:  
  `${XDG_CONFIG_HOME}/codebase-memory-mcp/config.json` or fallback to `~/.config/codebase-memory-mcp/config.json` [src/discover/userconfig.c:5-6]()

- **Project config**:  
  `{repo_root}/.codebase-memory.json` — overrides global entries on key collisions [src/discover/userconfig.c:7-9]()

**JSON format example**:

```json
{
  "extra_extensions": {
    ".blade.php": "php",
    ".mjs": "javascript"
  }
}
```

Unknown or invalid language strings emit warnings but do not block discovery.

Sources: [src/discover/language.c:10-290](), [src/discover/userconfig.c:1-120](), [tests/test_userconfig.c:30-140]()

---

## Language Space Mapping Diagrams

### File Extension to Language Enum Mapping

```mermaid
graph LR
    subgraph "Natural Language Space (Filesystem)"
        EXT_GO[".go"]
        EXT_PY[".py"]
        EXT_M[".m"]
        EXT_BLADE[".blade.php"]
    end

    subgraph "Code Space (CBMLanguage enum)"
        LANG_GO["CBM_LANG_GO"]
        LANG_PYTHON["CBM_LANG_PYTHON"]
        LANG_MATLAB["CBM_LANG_MATLAB"]
        LANG_OBJC["CBM_LANG_OBJC"]
        LANG_PHP["CBM_LANG_PHP"]
    end

    EXT_GO --> LANG_GO
    EXT_PY --> LANG_PYTHON
    EXT_M -- "cbm_disambiguate_m()" --> LANG_MATLAB
    EXT_M -- "cbm_disambiguate_m()" --> LANG_OBJC
    EXT_BLADE -- "cbm_userconfig_lookup()" --> LANG_PHP
```

Sources: [src/discover/language.c:22-301](), [src/discover/userconfig.c:130-170](), [src/discover/discover.h:38-51]()

---

### User Configuration Resolution Flow

```mermaid
graph TD
    subgraph "Natural Language Space (JSON Config)"
        GLOBAL_CFG["Global config.json"]
        PROJECT_CFG["Project .codebase-memory.json"]
    end

    subgraph "Code Space (cbm_userconfig_t)"
        CFG_LOAD["cbm_userconfig_load()"]
        CFG_STORE["g_userconfig (static pointer)"]
        CFG_LOOKUP["cbm_userconfig_lookup()"]
    end

    GLOBAL_CFG --> CFG_LOAD
    PROJECT_CFG --> CFG_LOAD
    CFG_LOAD -- "Project overrides Global" --> CFG_STORE
    CFG_STORE --> CFG_LOOKUP
    CFG_LOOKUP --> LANG_ENUM["CBMLanguage Enum"]
```

Sources: [src/discover/userconfig.c:20-210](), [tests/test_userconfig.c:30-140]()

---

## Symlink Handling and File Classification

While this page primarily focuses on filtering and classification, it is important to note:

- Files are resolved to their canonical absolute paths during discovery.
- Symlink handling is done to correctly interpret filesystem structure, avoiding redundant or misleading paths.
- File classification into language enums hinges on extension + overrides + content heuristics.

Details can be further examined in the discover source and underlying platform filesystem abstractions [src/discover/discover.c:11-140]().

---

## Summary

The File Discovery subsystem in `discover` comprises a recursive directory walk layered with:

- Hardcoded skip lists for directories and suffixes
- `.gitignore` and `.cbmignore` style pattern parsing and matching
- Filtering rules that vary by `cbm_index_mode_t` to trade-off completeness and speed
- Robust language detection combining filename, extension, disambiguation heuristics, and user config overrides

This precise file listing is the foundation for all subsequent indexing pipeline phases.

---

## References and Sources

-   `discover.c` — Recursive walk and built-in filtering lists [src/discover/discover.c:1-157]()
-   `language.c` — Extension and special filename language detection [src/discover/language.c:1-301]()
-   `gitignore.c` — Gitignore pattern parsing and matching [src/discover/gitignore.c:1-252]()
-   `userconfig.c` — User config parsing and override logic [src/discover/userconfig.c:1-207]()
-   `discover.h` — Discover package API and constants [src/discover/discover.h:1-146]()
-   `test_discover.c` — Tests for skip logic and file filtering [tests/test_discover.c:51-245]()
-   `test_gitignore.c` — Tests for gitignore matching [tests/test_gitignore.c:13-185]()
-   `test_language.c` — Tests for language detection correctness [tests/test_language.c:11-229]()
-   `test_userconfig.c` — Tests for user config loading and precedence [tests/test_userconfig.c:20-203]()

---

# Page: Entity Extraction

# Entity Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipeline/fqn.c](src/pipeline/fqn.c)
- [src/pipeline/pass_calls.c](src/pipeline/pass_calls.c)
- [src/pipeline/pass_definitions.c](src/pipeline/pass_definitions.c)
- [src/pipeline/pass_doclinks.c](src/pipeline/pass_doclinks.c)
- [src/pipeline/pass_parallel.c](src/pipeline/pass_parallel.c)
- [src/pipeline/pass_pkgmap.c](src/pipeline/pass_pkgmap.c)
- [src/pipeline/pipeline.c](src/pipeline/pipeline.c)
- [src/pipeline/pipeline.h](src/pipeline/pipeline.h)
- [src/pipeline/pipeline_incremental.c](src/pipeline/pipeline_incremental.c)
- [src/pipeline/pipeline_internal.h](src/pipeline/pipeline_internal.h)
- [src/pipeline/registry.c](src/pipeline/registry.c)
- [tests/repro/repro_issue964.c](tests/repro/repro_issue964.c)
- [tests/test_doclinks.c](tests/test_doclinks.c)
- [tests/test_edge_imports.c](tests/test_edge_imports.c)
- [tests/test_edge_structural.c](tests/test_edge_structural.c)
- [tests/test_fqn.c](tests/test_fqn.c)
- [tests/test_lang_contract.c](tests/test_lang_contract.c)
- [tests/test_pipeline.c](tests/test_pipeline.c)
- [tests/test_registry.c](tests/test_registry.c)

</details>



This page documents the entity extraction phase of the indexing pipeline, specifically Passes 1-2, focusing on:

- Building structural nodes representing projects, folders, packages, and files.
- Extracting code definitions (`CBMDefinition` entities).
- Computing fully qualified names (FQNs) for definitions.
- Managing the extraction result cache to optimize repeated parsing during the pipeline.

This phase is a core foundation for building the persistent code knowledge graph with precise symbol information necessary for subsequent passes like call resolution and semantic indexing.

---

## Overview of Pass 1-2 (Entity Extraction)

The entity extraction phase corresponds largely to the **Phase 3A** parallel extraction phase in the pipeline [`src/pipeline/pass_parallel.c:4-12`]().

### Key responsibilities:

1. **Structural Node Creation:** Establish nodes in the graph for hierarchical structure such as Project, Folder, Package, and File.

2. **Source File Reading:** Load the source files' bytes from disk.

3. **Definition Extraction:** Invoke language-specific extraction to discover entities like functions, methods, classes, variables, etc.

4. **CBMDefinition Population:** Create detailed `CBMDefinition` structs recording entity properties, source locations, signatures, and semantic features.

5. **Qualified Name (FQN) Computation:** Compute canonical fully qualified names for entities accounting for module paths and special cases such as Python `__init__.py` or JavaScript/TypeScript `index` files.

6. **Extraction Result Caching:** Cache `CBMFileResult` instances to avoid redundant re-parsing during downstream resolution passes.

7. **Memory Back-pressure & Source Retention:** Optionally retain file text in-memory arenas for rapid cross-file type inference while bounding memory usage.

### Data flow overview:

```mermaid
graph LR
    A["Work Queue: Files to Index"] --> B["Parallel workers in pass_parallel.c"]
    B --> C["Read Source File from Disk"]
    C --> D["cbm_extract_file() - Extraction Core"]
    D --> E["Extract Definitions (CBMDefinition)"]
    D --> F["Extract Calls, Imports, Usages (other passes)"]
    E --> G["Compute FQN for each Definition"]
    E --> H["Create Graph Buffer Nodes"]
    B --> I["Cache CBMFileResult per file"]
    I --> J["Used by resolver phase to reuse parse results"]
```

Sources: [src/pipeline/pass_parallel.c:4-12](), [src/pipeline/pass_definitions.c:1-206](), [internal/cbm/cbm.h:182-220]()

---

## Core Extraction: `cbm_extract_file`

### Function Purpose

The function `cbm_extract_file` is the core entry point for entity extraction. It takes a source file path, buffer, language spec, and callback hooks, then produces a `CBMFileResult` containing all discovered definitions, calls, imports, etc.

### Workflow inside `cbm_extract_file`:

- **Arena and Parser Setup:** Initializes a memory arena for allocations and obtains a thread-local Tree-sitter parser instance.

- **AST Parsing:** Parses the source code into a syntax tree using Tree-sitter.

- **Unified Extraction:** Delegates to extraction helpers (`extract_unified_file`) that implement language-agnostic & language-specific logic to traverse AST nodes and discover definitions and other entities.

- **Extraction Modules:** `cbm_extract_file` incorporates multiple extraction submodules including definitions, calls, imports, usages, semantic edges, type references, environment accesses and type assignments.

### Extraction modularity

Extraction divides responsibilities among multiple modules specializing in distinct entity types:

| Extraction Module   | Purpose                        | Key Types Produced           |
|---------------------|--------------------------------|-----------------------------|
| `extract_defs.c`    | Extracting definitions like functions, classes, methods | `CBMDefinition`              |
| `extract_calls.c`   | Extracting call expressions and targets                 | `CBMCall`                   |
| `extract_imports.c` | Extracting import statements and module aliases         | `CBMImport`                 |
| `extract_usages.c`  | Extracting usage references                               | `CBMUsage`                  |
| `extract_semantic.c`| Collecting semantic relations (implements, decorates)   | Semantic edge data          |
| `extract_type_refs.c`| Extracting type reference information                    | TypeRefs                    |
| `extract_env_accesses.c`| Environment variable accesses                         | EnvAccess                   |
| `extract_type_assigns.c`| Type assignment nodes                                  | TypeAssign                  |
| `extract_channels.c`| Channels in asynchronous code                             | `CBMChannel`                |

```mermaid
graph TD
    cbm_extract_file --> extract_defs["extract_defs.c: CBMDefinition"]
    cbm_extract_file --> extract_calls["extract_calls.c: CBMCall"]
    cbm_extract_file --> extract_imports["extract_imports.c: CBMImport"]
    cbm_extract_file --> extract_usages["extract_usages.c: CBMUsage"]
    cbm_extract_file --> extract_semantic["extract_semantic.c"]
    cbm_extract_file --> extract_type_refs["extract_type_refs.c"]
    cbm_extract_file --> extract_env_accesses["extract_env_accesses.c"]
    cbm_extract_file --> extract_type_assigns["extract_type_assigns.c"]
    cbm_extract_file --> extract_channels["extract_channels.c: CBMChannel"]
```

Sources: [internal/cbm/extract_defs.c:84-112](), [internal/cbm/extract_calls.c:90-163](), [src/pipeline/pass_definitions.c:44-105]()

---

## CBMDefinition: Code Entity Representation

`CBMDefinition` represents a single code entity extracted from source. It contains rich semantic and positional information.

### Important fields in `CBMDefinition`:

| Field               | Description                                                                                                            | Code Reference                  |
|---------------------|------------------------------------------------------------------------------------------------------------------------|--------------------------------|
| `label`             | Entity type label (e.g. "Function", "Class", "Method", "Variable", "Macro")                                            | [internal/cbm/cbm.h:183]()      |
| `name`              | Short/simple name of the entity                                                                                        | [internal/cbm/cbm.h:184]()      |
| `qualified_name`    | Fully-qualified name (FQN), computed by joining project, package, and symbol names                                      | [internal/cbm/cbm.h:185]()      |
| `file_path`          | Rel path of source file containing the definition                                                                      | [internal/cbm/cbm.h:186]()      |
| `start_byte`, `end_byte` | Byte offsets in source file for the definition span                                                                 | [internal/cbm/cbm.h:187-188]()  |
| `start_line`, `end_line` | Line numbers for the definition's extent                                                                             | [internal/cbm/cbm.h:189-190]()  |
| `signature`          | String capturing the function or method signature                                                                       | [internal/cbm/cbm.h:191]()      |
| `return_type`        | Return type annotation, if any                                                                                          | [internal/cbm/cbm.h:192]()      |
| `param_names` / `param_types` | Arrays of parameter names and types                                                                               | [internal/cbm/cbm.h:193-194]()  |
| `docs`               | Documentation comment or docstring                                                                                      | [internal/cbm/cbm.h:195]()      |
| `exported`           | Boolean indicating if the entity is exported/public                                                                     | [internal/cbm/cbm.h:196]()      |
| `test`               | Flag if entity appears to be a test function/method                                                                     | [internal/cbm/cbm.h:197]()      |
| `class_name`         | If a method, the enclosing class name                                                                                   | [internal/cbm/cbm.h:198]()      |
| `module_name`        | Name of the module or package the entity is contained in                                                                | [internal/cbm/cbm.h:199]()      |
| `fingerprint`        | MinHash fingerprint (k-shingles) computed from function body for similarity detection                                   | [internal/cbm/cbm.h:200]()      |
| `fingerprint_k`      | Number of hashes in fingerprint                                                                                          | [internal/cbm/cbm.h:201]()      |
| `structural_profile` | AST structural profile string that encodes the shape of the code                                                         | [internal/cbm/cbm.h:202]()      |
| `body_tokens`        | Raw identifier tokens extracted from the body, used for semantic search                                                  | [internal/cbm/cbm.h:203]()      |
| `lines`              | Count of lines in the entity’s body                                                                                      | [internal/cbm/cbm.h:212]()      |
| Method/class flags   | Booleans indicating `is_constructor`, `is_static`, `is_abstract`, `is_interface`, `is_enum`                             | [internal/cbm/cbm.h:213-217]()  |
| Variable flags       | Booleans for `is_field`, `is_global`, `is_local`                                                                        | [internal/cbm/cbm.h:218-220]()  |

---

### Semantic Metadata Computations

The `extract_defs.c` phase calls specialized functions:

- `compute_fingerprint` to generate MinHash fingerprints of function bodies using `cbm_minhash_compute` to support similarity-based semantic analysis [`internal/cbm/extract_defs.c:131-168`]().

- `cbm_ast_profile_compute` generates compact strings encoding the AST’s structural profile for a definition (indicating nesting and control flow forms), used downstream for indexing coverage and similarity [`internal/cbm/extract_defs.c:155-167`]().

- `extract_body_ident_tokens` recursively scans the function body AST subtree and accumulates unique identifier tokens (variables, properties, fields) useful for semantic retrieval [`internal/cbm/extract_defs.c:84-126`]().

Sources: [internal/cbm/extract_defs.c:84-168](), [internal/cbm/cbm.h:182-220]()

---

## FQN (Fully Qualified Name) Computation

Fully Qualified Names are computed to yield globally unique and canonical identifiers for entities, respecting language-specific conventions.

### Key points:

- **Project Name Prefix:** The project name prefixes all FQNs, e.g., `"myproj.pkg.func"`.

- **Path Normalization:** File and package path segments are dot-separated in the FQN, matching language package/module semantics.

- **Special Module File Stripping:**

  - Python `__init__.py` files are treated specially: symbols inside map to the package QN (no `__init__` in the QN), but the module QN for the file itself contains `__init__` to avoid collision with the folder QN.

  - JavaScript/TypeScript `index.js`, `index.ts` module files are stripped similarly for cleaner QNs.

- **File Nodes:** Files themselves have a special file node with the name `"__file__"`.

- The library provides:

  - `cbm_pipeline_fqn_compute(project, file_rel_path, symbol_name)` to compute symbol FQNs.

  - `cbm_pipeline_fqn_module(project, file_rel_path)` to compute the module/file FQN.

  - `cbm_pipeline_fqn_folder(project, folder_rel_path)` for folder-level QNs.

Test cases verify these naming conventions and collisions prevention [`tests/test_registry.c:13-212`]().

Sources: [src/pipeline/fqn.c (implied)], [tests/test_registry.c:13-212]()

---

## Structural Nodes (Project, Folder, Package, File)

During Pass 1-2, structural nodes representing the repository’s hierarchy are created and inserted in the graph buffer.

- **Project Node:** Root node representing the entire project.

- **Folder Nodes:** Represent directories, with qualified names matching their path segments.

- **Package Nodes:** For languages with explicit package/module manifests.

- **File Nodes:** Represented by QN `"__file__"` appended to the module QN, distinguishing the file node from symbols declared inside it.

These nodes form the backbone for scoping and for edges linking definitions, imports, and calls.

Sources: [src/pipeline/pipeline.c] (implied orchestration), [src/pipeline/pass_definitions.c]()

---

## Extraction Result Cache

### Purpose

The pipeline caches the `CBMFileResult` (which holds definitions, calls, imports, etc.) per file index position to avoid redundant parsing and extraction in later passes, especially during call resolution.

### Implementation

- In `cbm_pipeline_ctx_t` (the pipeline context), there is a `result_cache` array indexed by file position [`src/pipeline/pipeline_internal.h:98-103`]().

- During Phase 3A extraction (`pass_parallel.c`), results are stored in this cache instead of freeing immediately.

- Later passes reuse cached extraction results instead of re-extracting, eliminating extra file I/O and Tree-sitter parsing [`src/pipeline/pass_parallel.c:8-12`]().

---

## Incremental Re-indexing and Entity Extraction

When incremental re-indexing is performed (`pipeline_incremental.c`), extraction is selectively rerun only on changed files after comparing file timestamps and hashes to stored metadata:

- Changed files are wiped from the graph DB before re-extraction.

- The extraction passes produce updated definitions and structural nodes.

- Merging updates into the disk-backed SQLite DB follows extraction [`src/pipeline/pipeline_incremental.c:1-11`]().

This strategy conserves work while keeping extracted entity data up-to-date.

Sources: [src/pipeline/pipeline_incremental.c:1-11]()

---

## Natural Language Space to Code Entity Space Mapping

Two sample diagrams illustrating flow from system natural language concepts (e.g., project names, route names) to extracted code entities (e.g., function nodes, route nodes):

### Diagram 1: Project Structure Mapping

```mermaid
graph TD
    NL_ProjectName["\"MyCoolProject\" (Natural Language Project Name)"]
    NL_Folder["\"pkg/util/\" (Folder Path)"]
    NL_File["\"helper.go\" (File Name)"]
    NL_Function["\"Help()\" (Function Symbol)"]

    NL_ProjectName --> QN_Project["Node: cbm_gbuf_node_t(label='Project', name='MyCoolProject')"]
    NL_Folder --> QN_Folder["Node: cbm_gbuf_node_t(label='Folder', qualified_name='MyCoolProject.pkg.util')"]
    NL_File --> QN_File["Node: cbm_gbuf_node_t(label='File', qualified_name='MyCoolProject.pkg.util.helper.__file__')"]
    NL_Function --> QN_Def["CBMDefinition(name='Help', qualified_name='MyCoolProject.pkg.util.Help', label='Function')"]

    QN_Project --> QN_Folder
    QN_Folder --> QN_File
    QN_File --> QN_Def
```

### Diagram 2: Route Name to Function Mapping (Service Patterns)

```mermaid
graph TD
    NatRouteName["HTTP Route: \"/user/{id}\""]
    CanonRouteName["Canonicalized Route: \"/user/{}\""]
    RouteNode["Graph Node: cbm_gbuf_node_t(label='Route', name='__route__/user/{}')"]
    HandlerFunc["Function Node: cbm_gbuf_node_t(label='Function', qualified_name='MyCoolProject.api.UserHandler')"]

    NatRouteName --> CanonRouteName
    CanonRouteName --> RouteNode
    RouteNode --> HandlerFunc
    HandlerFunc -.->|CALLS Edge| OtherFunc["Other Functions"]

    subgraph ServicePatternMatch
        RouteNode
        HandlerFunc
    end
```

These diagrams illustrate how textual names/concepts in the system (project, route names) correspond to concrete code graph entities and definitions extracted during Pass 1-2.

---

# Summary

Pass 1-2 of the indexing pipeline builds the foundational structural nodes and extracts rich semantic definitions from all source files. Central components include:

- The parallel extraction phase in `pass_parallel.c` managing file reading, parsing, and caching.

- The `CBMDefinition` entity structure representing code symbols with detailed source and semantic metadata.

- Fully qualified name computations customized for language idioms and module patterns.

- An extraction cache reused during multi-pass indexing to maximize performance.

- Support for incremental re-indexing to optimize update costs.

Together, these enable rapid structural queries and precise semantic resolution downstream in the indexing pipeline.

---

# Sources

- `src/pipeline/pass_parallel.c:4-12`  
- `src/pipeline/pass_parallel.c:30-35`  
- `src/pipeline/pass_definitions.c:44-105`  
- `internal/cbm/extract_defs.c:84-168`  
- `internal/cbm/cbm.h:182-220`  
- `internal/cbm/extract_calls.c:90-163`  
- `src/pipeline/pass_calls.c:10-190`  
- `src/pipeline/pipeline_incremental.c:1-11`  
- `src/pipeline/pipeline_internal.h:98-103`  
- `tests/test_registry.c:13-212`

---

# Page: Call Resolution and Type Inference

# Call Resolution and Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/lsp/go_lsp.c](internal/cbm/lsp/go_lsp.c)
- [internal/cbm/lsp/go_lsp.h](internal/cbm/lsp/go_lsp.h)
- [internal/cbm/lsp/scope.c](internal/cbm/lsp/scope.c)
- [internal/cbm/lsp/scope.h](internal/cbm/lsp/scope.h)
- [internal/cbm/service_patterns.c](internal/cbm/service_patterns.c)
- [internal/cbm/service_patterns.h](internal/cbm/service_patterns.h)
- [src/pipeline/lsp_resolve.h](src/pipeline/lsp_resolve.h)
- [src/pipeline/pass_calls.c](src/pipeline/pass_calls.c)
- [src/pipeline/pass_definitions.c](src/pipeline/pass_definitions.c)
- [src/pipeline/pass_lsp_cross.c](src/pipeline/pass_lsp_cross.c)
- [src/pipeline/pass_lsp_cross.h](src/pipeline/pass_lsp_cross.h)
- [src/pipeline/pass_parallel.c](src/pipeline/pass_parallel.c)
- [src/pipeline/pass_route_nodes.c](src/pipeline/pass_route_nodes.c)
- [src/pipeline/pipeline.c](src/pipeline/pipeline.c)
- [src/pipeline/pipeline.h](src/pipeline/pipeline.h)
- [src/pipeline/pipeline_incremental.c](src/pipeline/pipeline_incremental.c)
- [src/pipeline/pipeline_internal.h](src/pipeline/pipeline_internal.h)
- [src/pipeline/registry.c](src/pipeline/registry.c)
- [tests/test_incremental.c](tests/test_incremental.c)
- [tests/test_infrascan.c](tests/test_infrascan.c)
- [tests/test_integration.c](tests/test_integration.c)
- [tests/test_parallel.c](tests/test_parallel.c)
- [tests/test_pipeline.c](tests/test_pipeline.c)
- [tests/test_registry.c](tests/test_registry.c)

</details>



This page details Pass 3 of the indexing pipeline in `codebase-memory-mcp`: how calls are resolved to target definitions and how type inference via language servers (LSPs) contributes to precision. Key subsystems including the function registry, multi-strategy resolution algorithms, package manifest handling (pkgmap), service pattern matching, and cross-LSP resolution are covered. This process produces critical edges like `CALLS`, `HTTP_CALLS`, and `ASYNC_CALLS` which enrich the code knowledge graph.

---

## Overview

After Pass 2 extracts code definitions, Pass 3 focuses on resolving each call site encountered during re-extraction. Calls vary from simple direct calls (e.g., `foo()`) to qualified calls (`pkg.foo()`) or chained method calls (`obj.Get().Set()`). Call resolution involves mapping callee identifiers to fully-qualified names (QNs) representing graph nodes.

This subsystem consists of:

- **Function Registry (`cbm_registry_t`)**: Holds all registered callable symbols indexed by qualified and simple names to support candidate lookup and scoring [src/pipeline/registry.c:3-99]().
- **Multi-Strategy Resolution**: Implements prioritized strategies including import map lookup, same-module matching, unique-name disambiguation, and suffix-based fuzzy matching with scoring heuristics [src/pipeline/registry.c:6-90]().
- **Package Manifest (pkgmap) Resolution**: Maps bare module imports (e.g., `@myorg/pkg`) to corresponding local source entries based on package manifests like `package.json` and `go.mod` [src/pipeline/pass_pkgmap.c:2-100]() (file excerpts provided).
- **Service Pattern Matcher**: Identifies calls to known HTTP/async libraries via pattern matching to decorate call edges with service kinds and handle special routing/call edges [internal/cbm/service_patterns.c:1-50]() (from cluster context).
- **Cross-LSP Type-Aware Resolution**: Uses language-specific LSP-driven logic to resolve method calls based on inferred types and cross-file bindings, implemented in cross-file resolution passes [src/pipeline/pass_lsp_cross.c:3-180]().
- **Call Edge Emission**: Resolved calls are emitted as graph edges with confidence values and strategy metadata for downstream clients and analyses.

These elements work in concert during Pass 3, operating on cached extraction results optimized for multi-threaded execution [src/pipeline/pass_parallel.c:1-159]().

Sources: [src/pipeline/registry.c:3-99](), [src/pipeline/pass_calls.c:1-190](), [src/pipeline/pass_lsp_cross.c:1-171](), [src/pipeline/pass_pkgmap.c:1-182](), [internal/cbm/service_patterns.c:1-50](), [src/pipeline/pass_parallel.c:1-159]()

---

## 1. Multi-Strategy Call Resolution Algorithm

`cbm_registry_t` uses a prioritized, tiered approach to resolve callee names, applying each strategy in sequence until a match with sufficient confidence is found.

### Strategies:

| Strategy Name    | Description                                    | Confidence Score |
|------------------|------------------------------------------------|------------------|
| **Import Map**   | Direct resolution via the file's imports map, i.e., local aliases mapping to modules [src/pipeline/registry.c:57-60]() | 0.95 |
| **Same Module**  | Definitions in the same source file or package/module as the caller [src/pipeline/registry.c:60-63]() | 0.90 |
| **Unique Name**  | Names with only one candidate registered across the entire project [src/pipeline/registry.c:63-65]() | 0.75 |
| **Suffix Match** | Fuzzy matching by suffix with scoring considering reference distance and test-code demotion [src/pipeline/registry.c:66-170]() | 0.55 |

### Confidence Score Details

- Import map matches have highest confidence (0.95), reflecting explicit imports.
- Same-module matches have near-import confidence (0.90), capturing local context.
- Unique-name matches reflect global uniqueness (0.75) but lower than direct imports.
- Suffix matches apply when multiple candidates with matching names exist, scoring candidates by common prefix length and penalizing test/mock code using `REG_TEST_PENALTY`.

### Bail-Out on Candidate Explosion

To prevent performance degradation, names with more than 256 candidates are pruned early, as these become unresolvable by name alone and cause disproportionate CPU overhead (e.g., common names like `dev` or `flags`) [src/pipeline/registry.c:15-22]().

### Reachability Memoization

To optimize repeated reachability checks from a caller module to a candidate definition (e.g., checking import chains), the registry uses a thread-local cache `_reach_cache` for memoizing these checks per file during a pass, minimizing redundant computation especially on large repos [src/pipeline/registry.c:180-191]().

---

## 2. Package Manifest Resolution (pkgmap)

To address external imports and bare module references, the pipeline includes a **pkgmap** subsystem that maps package manifest files to local repository entries.

### Key Features

- **Manifest Types**: Supports Go (`go.mod`), Node.js/TS (`package.json`), Rust (`Cargo.toml`), Python (`pyproject.toml`), PHP (`composer.json`), and others.
- **Depth-Limited Walk**: Recursively searches directories up to `PKGMAP_WALK_MAX_DEPTH` (64) to locate manifests, avoiding infinite loops on symlinks/junctions.
- **Entry Point Resolution**: Extracts project name and main entry file(s) from manifest contents.
- **QN Computation**: Combines manifest directory path and entry point file path, normalizing and stripping extensions to form a qualified module path [src/pipeline/pass_pkgmap.c:167-182]().

---

## 3. Service Pattern Matching and HTTP Call Resolution

The system detects service-level call patterns for HTTP and async messaging libraries (e.g., `axios.get()`, Express.js routes) using internal pattern tables.

### Route Node Canonicalization

- Framework-specific route parameters (`:id`, `{id}`, `<id>`, `${param}`) are normalized to a canonical `{}` token via `cbm_route_canon_path()` to enable exact graph matching across service calls and route handler definitions [src/pipeline/pass_route_nodes.c:47-58]().
- Route nodes are created with deterministic QNs like `__route__METHOD__canonicalized_path`.
- Calls matching known HTTP/async library patterns produce `HTTP_CALLS` or `ASYNC_CALLS` edges targeted at these route nodes.
- Corresponding handler functions are linked via `HANDLES` edges, allowing construction of cross-service call graphs.

### Service Discovery Mermaid Diagram

```mermaid
flowchart TD
    Consumer["Service A (Consumer)"]
    Provider["Service B (Provider)"]

    subgraph Consumer
        A_Code["axios.get('/users/123')"] --> A_Edge["HTTP_CALLS\n(url_path='/users/123')"]
    end

    subgraph Provider
        B_Code["app.get('/users/:id', handler)"] --> B_Canon["cbm_route_canon_path\n('/users/{}')"]
        B_Canon --> B_Route["Route Node\n(__route__GET__/users/{})"]
        B_Route --> B_Handler["Function: handler\n(HANDLES edge)"]
    end

    A_Edge -.->|"Query Match\n(Canonical Path)"| B_Route
```

Sources: [src/pipeline/pass_route_nodes.c:1-58](), [internal/cbm/service_patterns.c:1-50]()

---

## 4. Cross-LSP Type-Aware Resolution

To boost precision beyond name resolution, Pass 3 integrates multiple language-specific LSP modules that perform type inference and cross-file resolution.

- The pass gathers per-file extraction state (`CBMDefinition`, `CBMImport`) and feeds it to registered LSP cross-file resolvers.
- Languages currently supported include Go, Python, TypeScript, PHP, Java, Kotlin, Rust, and C [src/pipeline/pass_lsp_cross.c:1-171]().
- These LSP resolvers produce `CBMResolvedCall` entries that map calls to qualified symbols with confidence.
- The LSP-based results either complement or override registry resolution for improved accuracy.

---

## 5. Implementation Data Flow

The following diagram illustrates the overall flow of call site resolution and edge emission during Pass 3 within the indexing pipeline:

```mermaid
flowchart TD
    AST["Tree-sitter AST"]
    Ext["cbm_extract_file\n-defined CBMCall structs"]
    CBMCall["CBMCall Struct\n(callee_name, enclosing_func_qn)"]
    Reg["cbm_registry_t\n(function registry)"]
    LSP["LSP-Style Type Inference\n(language-specific cross-file resolvers)"]
    ResQN["CBMResolvedCall\n(resolved QN with confidence)"]
    SvcMatch["Service Pattern Matching\n(internal/cbm/service_patterns)"]
    EdgeType{"Service Kind?"}
    HEdge["HTTP_CALLS Edge\nEmitted to graph buffer"]
    AEdge["ASYNC_CALLS Edge\nEmitted to graph buffer"]
    CEdge["CALLS Edge\nRegular call edge"]
    GBuf["cbm_gbuf_t\n(Graph Buffer)"]

    AST --> Ext --> CBMCall
    CBMCall --> LSP
    LSP -- "Hit" --> ResQN
    LSP -- "Miss" --> Reg
    Reg --> ResQN

    ResQN --> SvcMatch --> EdgeType
    EdgeType -- "HTTP" --> HEdge --> GBuf
    EdgeType -- "ASYNC" --> AEdge --> GBuf
    EdgeType -- "None" --> CEdge --> GBuf
```

### Description

- The AST extraction produces calls (`CBMCall`) with context.
- Calls are first attempted to be resolved with type-aware LSPs for highest precision.
- Missed calls fall back to the registry-based multi-strategy resolver.
- Resolved calls pass through a service pattern matcher that determines if they represent special HTTP/async service edges.
- Finally, edges of types `CALLS`, `HTTP_CALLS`, or `ASYNC_CALLS` are emitted into the graph buffer for persistence.

Sources: [src/pipeline/pass_calls.c:1-190](), [src/pipeline/registry.c:3-99](), [src/pipeline/pass_lsp_cross.c:1-171](), [internal/cbm/service_patterns.c:1-50](), [src/pipeline/pass_parallel.c:1-159]()

---

## Key Functions and Components

### `cbm_registry_t`

- Holds exact (qualified name → label) and by-name (simple name → candidate QNs) indices for callables.
- Manages candidate lists capped at 256 entries per name to avoid resolution explosion.
- Implements scoring heuristics considering test/mock demotion, namespace proximity, and import reachability.
- Refer to [src/pipeline/registry.c:88-185]() for internal structure and resolution flow.

### `cbm_registry_resolve`

- Tries resolution strategies in order: import map, same module, unique name, suffix match.
- Returns a `CBMResolvedCall` that includes the resolved qualified name and confidence band.
- Utilizes cached import maps built per-file during call extraction.
- Refer to [src/pipeline/registry.c:50-170]().

### `build_import_map` (Pass Calls)

- Extracts the call site's local name to module map from cached extraction results or graph buffer import edges.
- Enables fast resolution of imported symbols via `import_map` strategy.
- Refer to [src/pipeline/pass_calls.c:90-190]().

### `cbm_route_canon_path`

- Normalizes HTTP route paths by canonicalizing parameter names to `{}` tokens.
- Supports multiple framework syntaxes uniformly to enable route node QN assignment.
- Refer to [src/pipeline/pipeline_internal.h:30-45]() for signature and details, and usage in pass_route_nodes.c.

### `pass_lsp_cross`

- Implements the cross-file type resolution pass that invokes language-specific LSP modules.
- Converts extracted definitions into LSP registrar inputs and merges resolved calls back.
- Supports languages such as Go, Python, TypeScript, PHP, Java, Kotlin, Rust.
- See [src/pipeline/pass_lsp_cross.c:1-171]() for implementation details.

### Service Pattern Matcher

- Matches resolved QNs to known HTTP/async service call patterns (e.g., REST clients, Kafka consumers).
- Assigns `cbm_svc_kind_t` values that influence the emitted edge type and confidence.
- See internal/cbm/service_patterns.c for pattern databases and matching logic.

---

## Summary

Pass 3 call resolution and type inference act as a critical semantic enrichment phase of the MCP indexing pipeline. By combining a multi-layered registry, language-aware LSP resolvers, package manifest mapping, and service pattern recognition, the system robustly maps call expressions to graph nodes. This supports accurate call graphs, cross-module navigation, and service relationship analysis.

The modular layering ensures extensibility for new languages, improved LSP integration, and more nuanced resolution strategies in the future.

---

# Appendix: Call Resolution Dataflow in Pass 3

```mermaid
flowchart TD
    Extract["Source File Extraction\n(CBMFileResult: defs, calls, imports)"]
    ImportMap["Build Import Map\n(local_name → qualified_name pairs)"]
    Registry["Function Registry\n(cbm_registry_t)"]
    CrossLSP["Cross-LSP Type-Aware Resolver\n(cbm_run_X_lsp_cross)"]
    CallSites["Calls to Resolve\n(from CBMFileResult calls array)"]
    ResolvedCalls["CBMResolvedCall List\n(resolved targets + confidence)"]
    ServiceMatch["Service Pattern Match\n(HTTP/Async libraries)"]
    EdgeEmit["Emit CALLS / HTTP_CALLS / ASYNC_CALLS edges"]
    GraphBuf["Graph Buffer (cbm_gbuf_t)"]

    Extract --> ImportMap
    Extract --> CallSites
    ImportMap --> Registry
    CallSites --> CrossLSP --> ResolvedCalls
    CallSites --> Registry
    Registry & ResolvedCalls --> ServiceMatch --> EdgeEmit --> GraphBuf
```

This diagram highlights the intertwined execution paths where extracted imports form maps that feed the registry, extracted calls are resolved via LSP or registry fallback, and service matches influence edge types emitted into the graph.

Sources: [src/pipeline/pass_calls.c:1-190](), [src/pipeline/registry.c:3-99](), [src/pipeline/pass_lsp_cross.c:1-171](), [internal/cbm/service_patterns.c:1-50](), [src/pipeline/pass_pkgmap.c:1-182]()

---

# References

- `src/pipeline/registry.c` lines 1-185  
- `src/pipeline/pass_calls.c` lines 1-190  
- `src/pipeline/pass_lsp_cross.c` lines 1-171  
- `src/pipeline/pass_pkgmap.c` lines 1-182  
- `src/pipeline/pass_parallel.c` lines 1-159  
- `src/pipeline/pipeline_internal.h` lines 30-45  
- `src/pipeline/pass_route_nodes.c` lines 1-58  
- `internal/cbm/service_patterns.c` lines 1-50  

Sources: [src/pipeline/registry.c:1-185](), [src/pipeline/pass_calls.c:1-190](), [src/pipeline/pass_lsp_cross.c:1-171](), [src/pipeline/pass_pkgmap.c:1-182](), [src/pipeline/pass_parallel.c:1-159](), [src/pipeline/pipeline_internal.h:30-45](), [src/pipeline/pass_route_nodes.c:1-58](), [internal/cbm/service_patterns.c:1-50]()

---

# Page: Semantic Passes

# Semantic Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/extract_k8s.c](internal/cbm/extract_k8s.c)
- [src/pipeline/pass_importance.c](src/pipeline/pass_importance.c)
- [src/pipeline/pass_infrascan.c](src/pipeline/pass_infrascan.c)
- [src/pipeline/pass_k8s.c](src/pipeline/pass_k8s.c)
- [src/pipeline/pass_semantic.c](src/pipeline/pass_semantic.c)
- [src/pipeline/pass_semantic_edges.c](src/pipeline/pass_semantic_edges.c)
- [src/pipeline/pass_similarity.c](src/pipeline/pass_similarity.c)
- [src/pipeline/pass_usages.c](src/pipeline/pass_usages.c)
- [src/semantic/semantic.c](src/semantic/semantic.c)
- [src/semantic/semantic.h](src/semantic/semantic.h)
- [src/simhash/minhash.c](src/simhash/minhash.c)
- [src/simhash/minhash.h](src/simhash/minhash.h)
- [tests/test_complexity.c](tests/test_complexity.c)
- [tests/test_importance.c](tests/test_importance.c)
- [tests/test_simhash.c](tests/test_simhash.c)

</details>



This page documents the suite of semantic relationship passes (Pass 4-8) that run after entity extraction and call resolution to enrich the knowledge graph with imports, usages, type references, implementation/decorator relations, thrown exceptions, read/write accesses, semantic enrichment, similarity, and semantic edges. These passes bridge raw definitions to rich semantic graphs supporting structural queries and code intelligence.

---

## Pass Execution Overview

The semantic passes follow initial structure and call-resolution passes and run mostly sequentially. They operate on the `cbm_gbuf_t` graph buffer, the `cbm_registry_t` symbol registry, and cached extraction results (`CBMFileResult`), reading and writing graph nodes and edges.

```mermaid
flowchart TD
    P2["Pass 2: pass_definitions\n(Structure Extraction)"]
    P3["Pass 3: pass_calls\n(CALLS/LSP resolution)"]
    P4["Pass 4: pass_pkgmap\n(IMPORTS resolution)"]
    P5["Pass 5: pass_semantic\n(IMPLEMENTS/DECORATES)"]
    Enrich["pass_enrichment\n(decorator tagging)"]
    P6["Pass 6: pass_usages\n(USAGE, THROWS edges)"]
    P7["Pass 7: pass_usages\n(READS/WRITES edges)"]
    P8["Pass 8: pass_similarity\n(SIMILAR_TO edges)"]
    PSE["Pass 8.1: pass_semantic_edges\n(SEMANTICALLY_RELATED edges)"]

    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> Enrich
    Enrich --> P6
    P6 --> P7
    P7 --> P8
    P8 --> PSE
```

This ordering ensures dependent data is available progressively, minimizing recomputation and memory use.

Sources: [src/pipeline/pass_semantic.c:1-13](), [src/pipeline/pass_usages.c:1-13](), [src/pipeline/pass_semantic_edges.c:1-11]()

---

## Edge Types Created by Semantic Passes

| Edge Type           | Source Node Type        | Target Node Type          | Key Properties                  | Implemented In                   |
|---------------------|------------------------|--------------------------|--------------------------------|---------------------------------|
| `IMPORTS`           | File/Module             | Module/File               | `local_name`, `via`             | `pass_semantic.c`, `pass_calls.c` |
| `IMPLEMENTS`        | Class/Struct            | Interface                 | —                              | `pass_semantic.c`               |
| `DECORATES`         | Function/Method         | Function                  | `decorator`                    | `pass_semantic.c`               |
| `THROWS` / `RAISES` | Function                | Class (Exception type)    | `exception_name`               | `pass_usages.c`                 |
| `READS` / `WRITES`  | Function/Method         | Variable                  | —                              | `pass_usages.c`                 |
| `USAGE`             | Any                    | Any                       | —                              | `pass_usages.c`                 |
| `SIMILAR_TO`        | Function/Method         | Function/Method           | `jaccard` similarity            | `pass_similarity.c`             |
| `SEMANTICALLY_RELATED` | Any                  | Any                       | `score`, `signals`             | `pass_semantic_edges.c`         |
| `CONFIGURES`        | File/Function           | Environment Variable      | `key`, `value`                 | `pass_configlink.c`             |

Sources: [src/pipeline/pass_usages.c:1-13](), [src/pipeline/pass_semantic.c:1-13](), [src/pipeline/pass_semantic_edges.c:1-11](), [src/pipeline/pass_configlink.c:1-10]()

---

## Pass 4: Import and Configuration Resolution

### Import Map Construction

The pipeline builds a per-file import map linking import aliases (`local_name`) to target module qualified names (QNs). This map is reused across passes that perform name resolution and edge creation.

The fast path reads from the cached `CBMFileResult.imports` array, extracting valid `(local_name, module_path)` pairs. It converts module paths to module QNs and looks up corresponding graph buffer nodes [src/pipeline/pass_semantic.c:78-115](). This avoids JSON parsing and redundant graph queries.

If no cached extraction is available, the fallback scans the graph buffer edges of type `IMPORTS` from the file node, parsing the `local_name` property from each edge's JSON to collect import mappings [src/pipeline/pass_semantic.c:118-162]().

Memory allocation and freeing helpers manage keys and values arrays carefully to avoid leaks [src/pipeline/pass_semantic.c:165-175]().

### Configuration Linkage

`pass_configlink.c` builds `CONFIGURES` edges linking files or functions to environment variables or config keys referenced.

These edges are materialized by analyzing extracted environment variable access carriers in the file results [src/pipeline/pipeline_internal.h:148-150]().

---

## Pass 5: Semantic Relationships (Inherits, Implements, Decorates)

### Inheritance & Implementation Edges

This pass processes `INHERITS`, `IMPLEMENTS`, and `DECORATES` edges based on class inheritance, interface implementation, and function/method decorators.

- Re-extracts files to read `base_classes`, `decorators`, and `impl_traits` fields from `CBMDefinition` entries, since this info is not stored in node properties JSON [src/pipeline/pass_semantic.c:9-13]().
- Uses `cbm_registry_resolve` to resolve names to QNs in the registry [src/pipeline/pass_semantic.c:171-182]().
- The `resolve_as_class` helper ensures targets are container types (Class, Struct, Interface, Trait), supporting Rust/Go/Swift/D traits and Go struct embedding [src/pipeline/pass_semantic.c:178-188]().
- Supports directory-module languages (Java, Go) by deriving module QNs from containing directories [src/pipeline/pass_semantic.c:31-37]().

### Decorator Extraction and Tokenization

Decorator functions (e.g., Rust's `#[derive(Debug)]`, Python/TS `@app.route`) are extracted as clean identifiers.

- Parsed by `extract_decorator_func` - strips syntax trees and identifier delimiters to yield simple decorator names for lookup and conversion to QNs [src/pipeline/pass_semantic.c:190-205]().
- Later passes (e.g., `pass_enrichment.c`) perform camelCase splitting and tokenization to enrich semantic vectors with decorator info.

---

## Pass 6 & 7: Usages, Throws, and Read/Write Access

The `pass_usages.c` module handles identifier usage resolution, exception throwing, and variable read/write edge generation, all in a single combined pass to optimize file re-extractions and registry lookups.

### Usage Resolution

- Re-extracts files and uses the shared import map builder (`build_import_map`) to map import keys to QNs [src/pipeline/pass_usages.c:110-120]().
- Resolves usage nodes to targets using the registry. Falls back to approximate or same-module resolution heuristics [src/pipeline/pass_usages.c:147-168]().
- Properly associates usages within the enclosing function or file, avoiding attribution to project or folder nodes [src/pipeline/pass_usages.c:125-144]().

### Throws / Checked Exceptions

- Detects throws/raises and links to exception class nodes.
- Uses `is_checked_exception` heuristic to discriminate checked exceptions by absence of words "Error", "Panic", etc. [src/pipeline/pass_usages.c:96-110]().

### Read/Write Data Flow Edges

- Resolves variable reads and writes similarly through the registry.
- Tracks data flow in the graph for impact and tracing analyses.

---

## Pass 8: Similarity and Semantic Edges

### MinHash-Based Similarity (`SIMILAR_TO` edges)

`pass_similarity.c` compares function and method nodes to detect near-clones or highly similar code segments by structural fingerprinting:

- Reads MinHash fingerprint hex strings ("fp") from node properties [src/pipeline/pass_similarity.c:45-70]().
- Builds locality-sensitive hash (LSH) indices for efficient near neighbor queries in large corpora.
- Emits `SIMILAR_TO` edges for pairs exceeding a configurable Jaccard threshold (default ~0.95) [src/simhash/minhash.h:1-132]().

### Enhanced Semantic Edge Pass (`SEMANTICALLY_RELATED`)

The `pass_semantic_edges.c` pass computes edges based on 11 combined semantic signals such as:

- TF-IDF vocabulary overlap.
- Random Indexing co-occurrence.
- API and type signature matching.
- Decorator pattern similarity.
- AST structural profiles.
- Data flow parameters.
- Graph diffusion to propagate similarity scores.

It uses zero external dependencies, relying solely on the graph buffer metadata and extracted AST profiles [src/pipeline/pass_semantic_edges.c:1-171]().

#### Semantic Pattern Token Injection

To bridge vocabulary gaps, the pass injects semantic tokens from body text, call targets, and recognized code patterns (e.g., error handling, logging).

This allows abstract notions (e.g., "error handling") to be linked across differently named but semantically related functions [src/pipeline/pass_semantic_edges.c:150-175]().

#### Candidate Scoring and Edge Emission

- Builds LSH multi-band indices for candidate pairs.
- Scores candidate pairs with weighted linear combinations of signals.
- Applies graph diffusion for transitive closure enhancement.
- Emits `SEMANTICALLY_RELATED` edges respecting max edges and thresholds.

---

## Diagrams Bridging Natural Language and Code Entity Spaces

### Semantic Token Injection Bridging NLP Concepts to Code Functions

```mermaid
graph TD
    subgraph "Natural Language Space"
        Query["'How are errors handled in the API?'"]
    end

    subgraph "Code Entity Space"
        PassSemanticEdges["pass_semantic_edges.c: inject_body_pattern_tokens()"]
        Func1["ValidateUser (Go)"]
        Func2["LogError (Go)"]
    end

    Query --> PassSemanticEdges
    PassSemanticEdges -- "Inject tokens: error, handling" --> Func1
    PassSemanticEdges -- "Inject tokens: error, logging" --> Func2
    Func1 -- "SEMANTICALLY_RELATED (0.88)" --> Func2
```

### Import Resolution Flow Connecting File Imports to Graph Nodes

```mermaid
flowchart LR
    File["File Node: src/main.go"]
    ImportMap["build_import_map()"]
    LocalNames["Local Names: fmt, io"]
    TargetModules["Target Modules: fmt (std), io (custom)"]
    Registry["cbm_registry_t (symbol registry)"]
    GraphBuffer["cbm_gbuf_t (graph buffer)"]

    File --> ImportMap
    ImportMap --> LocalNames
    LocalNames --> Registry
    Registry --> TargetModules
    TargetModules --> GraphBuffer
```

---

## Summary

Semantic passes 4 through 8 advance the MCP indexing pipeline from raw definitions and calls to rich semantic graphs by:

- Resolving imports and configuration access.
- Establishing inheritance, implementation, and decoration relations.
- Mapping usage references, exceptions, and data flow edges.
- Computing similarity via MinHash fingerprints.
- Constructing semantically related edges from multi-signal embeddings and code patterns.

This layered pass design yields a knowledge graph that facilitates precise, structural, behavioral, and semantic queries over large codebases.

Sources:  
[src/pipeline/pass_semantic.c:1-182](),  
[src/pipeline/pass_usages.c:1-169](),  
[src/pipeline/pass_semantic_edges.c:1-171](),  
[src/pipeline/pass_similarity.c:1-200](),  
[src/simhash/minhash.h:1-132](),  
[src/semantic/semantic.h:1-171](),  
[src/pipeline/pipeline_internal.h:140-150](),  
[src/pipeline/pass_configlink.c:1-10]()

---

# Page: HTTP Link and Infrastructure Detection

# HTTP Link and Infrastructure Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/extract_k8s.c](internal/cbm/extract_k8s.c)
- [internal/cbm/service_patterns.c](internal/cbm/service_patterns.c)
- [internal/cbm/service_patterns.h](internal/cbm/service_patterns.h)
- [src/pipeline/pass_configlink.c](src/pipeline/pass_configlink.c)
- [src/pipeline/pass_envscan.c](src/pipeline/pass_envscan.c)
- [src/pipeline/pass_infrascan.c](src/pipeline/pass_infrascan.c)
- [src/pipeline/pass_k8s.c](src/pipeline/pass_k8s.c)
- [src/pipeline/pass_route_nodes.c](src/pipeline/pass_route_nodes.c)
- [src/pipeline/pass_semantic.c](src/pipeline/pass_semantic.c)
- [src/pipeline/pass_usages.c](src/pipeline/pass_usages.c)
- [src/pipeline/path_alias.c](src/pipeline/path_alias.c)
- [src/pipeline/path_alias.h](src/pipeline/path_alias.h)
- [tests/test_configlink.c](tests/test_configlink.c)
- [tests/test_incremental.c](tests/test_incremental.c)
- [tests/test_infrascan.c](tests/test_infrascan.c)
- [tests/test_integration.c](tests/test_integration.c)
- [tests/test_path_alias.c](tests/test_path_alias.c)
- [tests/test_store_checkpoint.c](tests/test_store_checkpoint.c)
- [tests/test_store_pragmas.c](tests/test_store_pragmas.c)

</details>



This page provides a detailed technical overview of the HTTP Link and Infrastructure Detection subsystem within the `codebase-memory-mcp` project. It covers the implementation of route matching, confidence scoring, and handling of infrastructure configuration files such as Dockerfiles, Kubernetes manifests, and environment files. The subsystems include passes like `pass_route_nodes`, `pass_infrascan`, `pass_k8s`, and `pass_envscan`, and auxiliary linking through `pass_configlink` and `doclinks`.

---

## Purpose and Scope

This subsystem aims to detect and correlate HTTP routes, service calls, and infrastructure configurations to enrich the knowledge graph with:

- **Route nodes** representing HTTP endpoint handlers.
- **HTTP_CALLS** and **ASYNC_CALLS** edges representing client calls and async message enqueuing, linked to canonical Route nodes.
- **Infrastructure maps** and resources discovered from Docker, Kubernetes/Kustomize, Terraform, and environment files.
- **Config and documentation links** aiding navigation between code and infra configurations.

By linking service routes, call sites, and infra resources, this subsystem enables cross-service dependency analysis and infrastructure-aware code intelligence.

---

## Architecture and Data Flow

The HTTP Link & Infrastructure Detection spans multiple passes in the indexing pipeline, integrated with:

- **Edge scanning and route node creation** (`pass_route_nodes.c`)
- **HTTP & async call pattern detection** (`service_patterns.c`)
- **Infrastructure file detection and parsing** (`pass_infrascan.c`)
- **Kubernetes manifest and Kustomize overlay extraction and graph linking** (`pass_k8s.c`)
- **Environment-based URL extraction and linking** (`pass_envscan.c`)
- **Configuration file linking & documentation linking** (`pass_configlink.c` and doclinks)

### Mapping Natural Language Concepts to Code Entities

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Concepts"]
        API["API Route Definitions"]
        Clients["HTTP/Async Client Calls"]
        Infra["Infrastructure Files and Resources"]
        Env["Environment Variables/URLs"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        PRN["pass_route_nodes.c\n- route_edge_visitor\n- cbm_route_canon_path()"]
        SP["service_patterns.c\n- lib_pattern_t\n- cbm_service_pattern_match()"]
        IS["pass_infrascan.c\n- cbm_is_dockerfile()\n- cbm_is_env_file()\n- cbm_is_kustomize_file()"]
        PK["pass_k8s.c\n- handle_kustomize()\n- K8s label matching"]
        PES["pass_envscan.c\n- env URL/secret extraction"]
        PCL["pass_configlink.c\n- config linking edge creation"]
        DOC["doclinks\n- doc reference linking"]
    end

    NaturalLanguageSpace -->|defines| PRN
    NaturalLanguageSpace -->|makes calls| SP
    Infra -->|detected and parsed by| IS
    Infra -->|manifest extraction & label mapping| PK
    Env -->|URL extraction| PES
    Infra -->|links| PCL
    API -->|documented| DOC

    PRN -->|creates| RouteNodes["Route Nodes"]
    SP -->|classifies| HttpCalls["HTTP_CALLS / ASYNC_CALLS Edges"]
    PK -->|creates| InfraMaps["INFRA_MAPS Edges"]
    PCL -->|creates| ConfigLinks["CONFIG_LINK Edges"]
    DOC -->|creates| DocLinks["Documentation Links"]
```

Sources:  
[src/pipeline/pass_route_nodes.c:1-196](), [internal/cbm/service_patterns.c:1-183](),  
[src/pipeline/pass_infrascan.c:139-227](), [src/pipeline/pass_k8s.c:1-188](),  
[src/pipeline/pass_envscan.c:1-15](), [src/pipeline/pass_configlink.c:_](), doclinks related files

---

## Route Extraction and Canonicalization

### Route Edge Visitor and Pass Behavior

The core of route detection lies in `pass_route_nodes.c`. After `HTTP_CALLS` and `ASYNC_CALLS` edges are resolved in prior steps, this pass scans these edges to:

1. Extract the `url_path` property from edge metadata.
2. Canonicalize the route path into a normalized form so that routes with differing path parameter formats match.
3. Generate deterministic route Qualified Names (QNs) for Route nodes.
4. Create or upsert Route nodes and retarget edges from library functions to these Route nodes.

This enables multiple services to share and link to common route nodes regardless of parameter syntax or framework conventions.

### Canonicalization of Route Paths (`cbm_route_canon_path`)

This function replaces all route parameter placeholders with a uniform `{}` token to normalize parameter notation across various frameworks:

| Placeholder Style                    | Examples            | Output   |
|------------------------------------|---------------------|----------|
| `:name` (Express, React Router)    | `/api/:id`          | `/api/{}`|
| `{name}` (Axum, Spring)             | `/item/{slug}`      | `/item/{}`|
| `<name>` (Flask, Rocket)             | `/user/<id>`        | `/user/{}`|
| `${...}` (JavaScript template)      | `/product/${id}`    | `/product/{}`|

This allows linking services with different routing syntax to the same normalized route QN.

```c
const char *cbm_route_canon_path(const char *in, char *out, size_t out_sz);
```

The output buffer `out` receives the canonical route string truncated safely if necessary.

### Route QN Format

- **HTTP routes:** `__route__METHOD__/canonicalized_path` (e.g. `__route__GET__/api/orders/{}`)
- **Async routes:** `__route__BROKER__path` (e.g. `__route__pubsub__orders`)

This deterministic naming ensures route nodes will match client call edges from any service.

Sources:  
[src/pipeline/pass_route_nodes.c:40-129](), [src/pipeline/pass_route_nodes.c:163-196]()

---

## Service Pattern Matching (`service_patterns.c`)

Service library calls are matched by scanning the **resolved qualified names** (QNs) of callees to detect known HTTP clients and async messaging brokers.

### Pattern Definitions

The static arrays `http_libraries[]` and `async_libraries[]` contain substrings of library identities to match against resolved QNs:

| Category    | Examples of Library Substrings                                                              | Resulting Edge |
|-------------|---------------------------------------------------------------------------------------------|----------------|
| **HTTP**    | `requests`, `httpx`, `aiohttp`, `axios`, `net/http`, `OkHttp`, `RestTemplate`, `reqwest`, `curl`, `Alamofire`, `Dio`, `HTTPoison`, `sttp` | `HTTP_CALLS`    |
| **Async**   | `cloudtasks`, `pubsub`, `sqs`, `sns`, `lambda`, `kafka`, `rabbitmq`, `amqp`, `celery`, `sidekiq`, `resque`, `ActiveJob`, `dramatiq`        | `ASYNC_CALLS`   |

### Matching Algorithm

- The matching looks for **library identifiers as independent segments** within QNs to avoid false positives (`cbm_service_pattern_match`).
- The suffix of the method name (e.g., `.get`, `.post`) is used to determine HTTP method when applicable.
- Brokers for async are recorded as properties for correct routing.

This classification guides edge labeling and enriches call site metadata with protocol and broker info.

Sources:  
[internal/cbm/service_patterns.c:20-83](), [internal/cbm/service_patterns.c:160-183]()

---

## Infrastructure File Scanning and Linking

### General Infrastructure Detection (`pass_infrascan.c`)

The `pass_infrascan.c` module identifies infrastructure-related files and extracts relevant data:

- **Dockerfiles**: Identified by name `Dockerfile` or variants (e.g., `Dockerfile.dev`, `.dockerfile` suffix).
- **Docker Compose**: Files like `docker-compose.yml`.
- **Cloud Build Config**: Files like `cloudbuild.yaml`.
- **Env Files**: `.env` and `.env.*` files.
- **Kustomize**: `kustomization.yaml` / `.yml` manifest overlays.
- **Terraform files**: via content heuristics.

Heuristics use case-insensitive matching, file extension checking, and content line prefix parsing.

### Kubernetes and Kustomize Pass (`pass_k8s.c`)

This pass processes YAML or Kustomize overlay files discovered in the repo:

1. **Kustomize overlays**:
   - Emits `Module` nodes representing overlays.
   - Inserts `IMPORTS` edges to referenced resources in `resources`, `bases`, `patches`, or `components`.
2. **Kubernetes manifests**:
   - Emits one `Resource` node per manifest (only the first YAML document tracked currently).
   - Records labels for services and workloads.
3. **Cross-manifest label selector mapping**:
   - Matches Services to workload Pods by matching Service `spec.selector` label values to Pod label values or Pod names.
   - Creates `INFRA_MAPS` edges linking Service resource nodes to workload nodes, modeling actual runtime traffic routing.

This pass facilitates deeper linkages from code and config to infrastructure semantics.

```mermaid
flowchart TD
    subgraph InfraScan
        Files["Discovered Files"]
        Dockerfile["Dockerfile & Compose"]
        Envfiles[".env Files"]
        K8sYAML["Kubernetes YAML"]
        Terraform["Terraform Files"]
    end

    Files -->|Dockerfile Detection| Dockerfile
    Files -->|Env File Detection| Envfiles
    Files -->|K8s / Kustomize Detection| K8sYAML
    Files -->|Terraform Detection| Terraform

    K8sYAML -->|Creates| ModuleNodes["Module Nodes (Kustomize)"]
    K8sYAML -->|Creates| ResourceNodes["Resource Nodes (K8s)"]
    K8sYAML -->|INFRA_MAPS Edges| ServiceToWorkloads["Service → Workloads"]

    Dockerfile -->|Detected & Parsed| InfraEntities["Infra Entities"]
    Envfiles -->|Env URL Extraction| EnvEntities["Env URL Nodes"]
    Terraform -->|Parsed| TerraformEntities["Terraform Resources"]
```

Sources:  
[src/pipeline/pass_infrascan.c:130-226](), [src/pipeline/pass_k8s.c:1-188]()

---

## Environment Variable Scanning (`pass_envscan.c`)

This lightweight pass scans `.env` files and shell scripts for environment variable entries likely to describe service URLs or connection strings:

- Looks for variable names ending in `_URL`, `_ENDPOINT`, `_HOST`, `_BROKER`, or similar.
- Parses values for URL substrings and secrets patterns.
- Associates detected URLs with route nodes or config entries to create linking metadata.
- Enables static hints for dynamic service configurations, complementing code-side static analysis.

Sources:  
[src/pipeline/pass_envscan.c:1-15]()

---

## Configuration Linking and Documentation Links

Beyond infra file detection, the pipeline supports adding **config linking edges** with `pass_configlink`, which link configuration files or sections to service nodes or route nodes, improving navigation and understanding of config-to-service mappings.

Additionally, **doclinks** connect source nodes or infra entities to documentation references, bolstering contextual knowledge.

Sources:  
[src/pipeline/pass_configlink.c:_]() (implementation details not shown but invoked in pipeline)

---

## Summary: Data Flow in HTTP Link and Infra Detection

```mermaid
flowchart LR
    subgraph DiscoveryPhase
        DirScan["File Discovery (discover)"]
        DetectInfra["pass_infrascan: Infer infra file types"]
    end

    subgraph ParsingPhase
        ParseInfra["Parse Dockerfiles, Terraform, .env"]
        ParseK8s["pass_k8s: Parse K8s / Kustomize Manifests"]
        ParseEnv["pass_envscan: Parse env vars and URLs"]
    end

    subgraph RouteEdgeProcessing
        ServicePattern["service_patterns.c: classify HTTP/Async libs"]
        RouteNodes["pass_route_nodes.c: create Route nodes, canonicalize"]
    end

    subgraph GraphUpdate
        InsertNodes["Upsert Route / Module / Resource nodes"]
        InsertEdges["Create HTTP_CALLS, ASYNC_CALLS, INFRA_MAPS, CONFIG_LINK edges"]
    end

    DirScan --> DetectInfra
    DetectInfra -->|Infra classification| ParseInfra
    DirScan --> ParseK8s
    ParseInfra --> InsertNodes
    ParseK8s --> InsertNodes
    ParseEnv --> InsertNodes
    ServicePattern --> RouteNodes
    RouteNodes --> InsertNodes
    InsertNodes --> InsertEdges
```

---

# Key Functions and Classes

| File                     | Function/Type                          | Description                                              |
|--------------------------|-------------------------------------|----------------------------------------------------------|
| `pass_route_nodes.c`     | `route_edge_visitor`                 | Scans graph edges for HTTP/Async calls, creates Route nodes and retargets edges. |
|                          | `cbm_route_canon_path`               | Canonicalizes route path parameters into `{}` tokens.   |
| `service_patterns.c`     | `cbm_service_pattern_match`          | Classifies resolved QNs into HTTP/Async call edge types.|
|                          | `http_libraries`, `async_libraries` | Arrays of known libraries to detect.                     |
| `pass_infrascan.c`       | `cbm_is_dockerfile`                  | Detects Dockerfile by filename.                           |
|                          | `cbm_is_kustomize_file`              | Detects kustomization.yaml files.                         |
|                          | `cbm_is_env_file`                    | Detects .env files.                                       |
| `pass_k8s.c`             | `handle_kustomize`                   | Creates Module nodes for Kustomize overlays and IMPORTS edges. |
|                          | K8s label selector matching structs | Stores Service and workload labels, matches on selector/value basis. |
| `pass_envscan.c`         | (various parsers)                    | Extract environment URLs/secrets for linking.            |
| `pass_configlink.c`      | (not shown)                         | Adds config linking edges in the knowledge graph.        |

---

# Summary

The HTTP Link and Infrastructure Detection subsystem tightly integrates route extraction, canonicalization, HTTP/async call classification, and infrastructure file scanning to produce key `Route` nodes and edges in the knowledge graph. This multi-pass pipeline uses service patterns, JSON property extraction, YAML manifest parsing, and environment scanning to link code, service definitions, and infrastructure configurations.

---

## Sources

- [src/pipeline/pass_route_nodes.c:1-196]()
- [internal/cbm/service_patterns.c:1-183]()
- [src/pipeline/pass_infrascan.c:130-227]()
- [src/pipeline/pass_k8s.c:1-188]()
- [src/pipeline/pass_envscan.c:1-15]()
- [src/pipeline/pass_configlink.c:_]()

---

# Page: Community Detection and Cross-Repo Intelligence

# Community Detection and Cross-Repo Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/hooks/pre-commit](scripts/hooks/pre-commit)
- [scripts/lint-tidy-diff.sh](scripts/lint-tidy-diff.sh)
- [scripts/security-allowlist.txt](scripts/security-allowlist.txt)
- [scripts/security-audit.sh](scripts/security-audit.sh)
- [scripts/security-network-source-audit.py](scripts/security-network-source-audit.py)
- [src/pipeline/pass_cross_repo.c](src/pipeline/pass_cross_repo.c)
- [src/pipeline/pass_cross_repo.h](src/pipeline/pass_cross_repo.h)
- [src/pipeline/pass_githistory.c](src/pipeline/pass_githistory.c)
- [tests/test_cross_repo.c](tests/test_cross_repo.c)

</details>



This page details the implementation of **community detection** using Louvain clustering within the MCP indexing pipeline and the **cross-repository intelligence** that links code entities across different projects. It covers:

- The Louvain clustering technique to group related code entities into communities.
- Persistence of `Community` nodes and `MEMBER_OF` edges in the graph store.
- Git history analysis via the `pass_githistory` for file churn and co-change edges.
- The `pass_cross_repo` implementation for creating bidirectional cross-repository edges like `CROSS_HTTP_CALLS`.

---

## Overview

Community detection and cross-repo intelligence enhance the knowledge graph by exposing high-level structural clusters and inter-project linkages. Two modes of Louvain clustering occur: one embedded in the indexing pipeline that writes communities to the persistent store, and one on-demand during architecture queries that combines multiple edge types. Git history churn and cross-repo communication (e.g., HTTP or async messages) are incorporated via specialized passes that generate supplementary edges.

| Feature                  | Implementation        | Input Edges / Data                    | Outputs                                        |
|--------------------------|-----------------------|-------------------------------------|------------------------------------------------|
| Louvain Clustering       | Indexing pipeline     | `CALLS` edges                       | `Community` nodes, `MEMBER_OF` edges           |
| Louvain Clustering       | Architecture query     | `CALLS`, `HTTP_CALLS`, `ASYNC_CALLS` | `cbm_architecture_info_t` clusters and metrics |
| Git History Analysis     | `pass_githistory.c`   | Git logs (commit file changes)      | `FILE_CHANGES_WITH` edges between `File` nodes |
| Cross-Repo Intelligence  | `pass_cross_repo.c`   | Routes, Channels, async calls        | Bidirectional `CROSS_HTTP_CALLS`, `CROSS_ASYNC_CALLS`, `CROSS_CHANNEL` edges |

Sources: [src/pipeline/pass_githistory.c:1-82](), [src/pipeline/pass_cross_repo.c:1-11](), [src/pipeline/pass_cross_repo.h:1-45]()

---

## Louvain Clustering in the Indexing Pipeline

### Process Flow

Community detection during the indexing pipeline identifies clusters of densely connected code entities based on `CALLS` relationships. It runs after semantic edges have been populated.

**Pipeline Flow**

```mermaid
flowchart TD
    A["Indexing Pipeline Controller"]
    B["Load cbm_store_t instance"]
    C["Query for CALLS edges between Function/method nodes"]
    D{"Edges found?"}
    E["Build undirected adjacency map from CALLS edges"]
    F["Run Louvain clustering algorithm"]
    G["Filter out singleton communities"]
    H["Buffer results in cbm_gbuf_t"]
    I["Insert new Community nodes into the store"]
    J["Create MEMBER_OF edges from member nodes to Communities"]
    K["Persist changes"]
    L["Pass complete"]

    A --> B --> C --> D
    D -- Yes --> E --> F --> G --> H
    H --> I --> J --> K --> L
    D -- No --> L
```

The Louvain algorithm groups nodes with maximal modularity, exposing tight communities in the code structure. Singletons (communities with only one member) are excluded to reduce noise.

### Storing Communities and Membership

- For each identified community, a `Community` node is created with a representative name (often derived from the most central member).
- `MEMBER_OF` edges link each member node to its respective community node.
- These edges are stored persistently in the MCP SQLite-backed graph store to facilitate fast queries later.

Sources: [src/pipeline/pass_cross_repo.c:1-11](), [src/pipeline/pass_cross_repo.c:8-10]()

---

## Git History Churn and Co-Change Analysis (`pass_githistory.c`)

The `pass_githistory.c` module analyzes Git commit logs to infer files that commonly change together (file co-change analysis). This augments static call-based edges with historical coupling data.

### How It Works

- Executes `git log --name-only --since=1 year ago` limited to a maximum commit count (default 10,000) [src/pipeline/pass_githistory.c:128-131]().
- Skips commits changing more than 20 files (`GH_MAX_FILES`), which likely correspond to refactorings or merges [src/pipeline/pass_githistory.c:15]().
- Builds a data structure to count how often file pairs changed together.
- Requires at least 3 co-change occurrences (`GH_MIN_COMMITS`) and a minimum coupling score of 0.3 (`MIN_COUPLING_SCORE`) to generate edges.
- Creates `FILE_CHANGES_WITH` edges between `File` nodes that pass the threshold.

### Filtering Trackable Files

To avoid noise, certain paths and files are excluded:

- Directories such as `.git/`, `node_modules/`, `vendor/`, `__pycache__/`, `.cache/`
- Lock files like `package-lock.json`, `Cargo.lock`, `Gemfile.lock`
- Non-source extensions such as `.lock`, `.map`, `.png`, `.wasm`, `.min.js`

This filtering is encapsulated in the `cbm_is_trackable_file` function [src/pipeline/pass_githistory.c:49-82]().

Sources: [src/pipeline/pass_githistory.c:1-82](), [src/pipeline/pass_githistory.c:128-132]()

---

## Cross-Repository Intelligence (`pass_cross_repo.c`)

Cross-repo intelligence matches inter-service and inter-project interactions across multiple indexed projects stored on disk, connecting producers and consumers beyond a single codebase.

### Supported Relationships

- **HTTP Calls:** Matches outgoing `HTTP_CALLS` edges in one project to `Route` nodes in another.
- **Async Messages:** Matches `EMITS` and `LISTENS_ON` edges on `Channel` nodes across projects.
- **gRPC and Other Protocols:** Supports cross-repo edges like `CROSS_GRPC_CALLS`, `CROSS_GRAPHQL_CALLS`, `CROSS_TRPC_CALLS`.
- **Bidirectional Edges:** For each discovered cross-project link, writes `CROSS_*` edges into both source and target project SQLite databases, enabling visibility from either side.

### Entry Points and APIs

- `cbm_cross_repo_match` runs the matching given a source project and a list of target projects or `"*"` for all.
- `cbm_cross_repo_match_cancellable` supports cancellation-aware execution.
- These functions open source and target project graph stores, query relevant edge nodes (e.g., `HTTP_CALLS`, `EMITS`), and attempt to find matching destination nodes in other projects by qualified name canonicalization.

### Matching Logic

- For each edge like `HTTP_CALLS` in the source project, lookup the target Route qualified name in other projects.
- For Channels with `EMITS` edges, find matching listeners across repos (and vice versa).
- Construct JSON properties with target project, function, file metadata for the new `CROSS_*` edge.
- Insert edges symmetrically in source and target databases.

**Cross-Repo Matching Example**

```mermaid
flowchart LR
    subgraph "Project_Client (client/orders.py)"
        FuncClient["Function: fetch_order"]
        EdgeHTTPCalls["HTTP_CALLS Edge"]
        RouteClient["Route: __route__GET__/api/orders/{}"]
        FuncClient --> EdgeHTTPCalls --> RouteClient
    end

    subgraph "Project_Server (server/app.py)"
        RouteServer["Route: __route__GET__/api/orders/{}"]
        EdgeHandles["HANDLES Edge"]
        FuncServer["Function: get_order"]
        RouteServer --> EdgeHandles --> FuncServer
    end

    EdgeHTTPCalls -. pass_cross_repo.c .-> CrossEdge["CROSS_HTTP_CALLS Edge"]
    CrossEdge -- "target_project: Project_Server" --> FuncServer
```

This cross-linking significantly enhances reasoning about distributed systems and multi-service architectures.

### Implementation Notes

- Project databases are discovered in the cache directory.
- Safety checks ensure only projects with a valid single primary project row are accessed [src/pipeline/pass_cross_repo.c:123-154]().
- JSON property extraction helps encode edge metadata consistently [src/pipeline/pass_cross_repo.c:180-200]().

Sources: [src/pipeline/pass_cross_repo.c:1-200](), [tests/test_cross_repo.c:5-165](), [src/pipeline/pass_cross_repo.h:1-45]()

---

## On-Demand Architecture Queries (`get_architecture`)

The Louvain clustering performed on-demand for the `get_architecture` tool differs slightly:

- Uses a richer graph that includes `CALLS`, `HTTP_CALLS`, and `ASYNC_CALLS` edges.
- Supports detection of hotspots based on fan-in/fan-out call metrics.
- Incorporates entry points and risk classifications at community granularity.
- Produces a `cbm_architecture_info_t` object returned to callers for visualization/UI.

---

## Edge Types Related to Community Detection & Cross-Repo Intelligence

| Edge Type        | Description                                                          | Source File                    |
|------------------|----------------------------------------------------------------------|-------------------------------|
| `MEMBER_OF`      | Connects code entities (functions, methods) to their Louvain `Community` | [src/pipeline/pass_cross_repo.c:8-10]()       |
| `FILE_CHANGES_WITH` | Captures files changed together frequently in Git commits          | [src/pipeline/pass_githistory.c:5-6]()          |
| `CROSS_HTTP_CALLS` | Cross-repo HTTP call edges connecting HTTP caller and handler projects | [src/pipeline/pass_cross_repo.c:5-6]()          |
| `CROSS_ASYNC_CALLS`| Cross-repo async message links across projects                      | [src/pipeline/pass_cross_repo.c:6-7]()          |
| `CROSS_CHANNEL`    | Links emitters and listeners across repositories via channels      | [src/pipeline/pass_cross_repo.c:6-8]()          |
| `CROSS_GRPC_CALLS` | Links gRPC clients to server services across repos                  | [src/pipeline/pass_cross_repo.c:3-5]()          |

---

## Summary Diagrams Connecting Natural Language to Code Entities

### 1) Louvain Clustering Pipeline Walkthrough

```mermaid
flowchart TD
    Pipeline["Indexing Pipeline"]
    PassSemanticEdges["pass_semantic_edges.c"]
    Store["cbm_store_t (SQLite DB)"]
    LouvainAlgo["Louvain Clustering Algorithm"]
    CommunityNodes["Community nodes"]
    MemberOfEdges["MEMBER_OF edges"]

    Pipeline --> PassSemanticEdges --> Store
    Store --> LouvainAlgo
    LouvainAlgo --> CommunityNodes
    LouvainAlgo --> MemberOfEdges
    CommunityNodes --> Store
    MemberOfEdges --> Store
```

Labels:

- `pass_semantic_edges.c` performs pass that calls Louvain code.
- `cbm_store_t` represents persistent graph store.
- `Community nodes` & `MEMBER_OF edges` are persisted output.

---

### 2) Cross-Repo Matching Linking Projects

```mermaid
graph LR
    SourceProj["Source Project DB (.db)"]
    TargetProj["Target Project DB (.db)"]
    CrossRepoPass["pass_cross_repo.c"]
    HTTPCallsEdge["HTTP_CALLS edge in Source"]
    RouteNode["Route node in Target"]
    CrossEdgeSrc["CROSS_HTTP_CALLS edge (source side)"]
    CrossEdgeTgt["CROSS_HTTP_CALLS edge (target side)"]

    CrossRepoPass --> SourceProj
    CrossRepoPass --> TargetProj
    SourceProj --> HTTPCallsEdge
    TargetProj --> RouteNode
    HTTPCallsEdge --> CrossEdgeSrc
    RouteNode --> CrossEdgeTgt
    CrossEdgeSrc --- CrossEdgeTgt
```

Labels:

- The pass loads source and target project SQLite stores.
- Finds matching qualified names between HTTP callers and Route handlers.
- Writes bidirectional `CROSS_HTTP_CALLS` edges into both DBs.

---

# References

- `pass_githistory.c` — Git churn/co-change pass (src/pipeline/pass_githistory.c:1-82, 128-132)  
- `pass_cross_repo.c` and `pass_cross_repo.h` — Cross-repo link pass (src/pipeline/pass_cross_repo.c:1-200, src/pipeline/pass_cross_repo.h:1-46)  
- Tests for cross-repo matching (tests/test_cross_repo.c:5-165)  

---

This concludes the detailed technical documentation of the community detection and cross-repository intelligence features within the MCP indexing pipeline.

---

# Page: Memory Management and Optimization

# Memory Management and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_memwaste.yml](.github/workflows/_memwaste.yml)
- [.gitleaksignore](.gitleaksignore)
- [internal/cbm/result_spill.c](internal/cbm/result_spill.c)
- [internal/cbm/result_spill.h](internal/cbm/result_spill.h)
- [internal/cbm/sqlite_writer.c](internal/cbm/sqlite_writer.c)
- [internal/cbm/sqlite_writer.h](internal/cbm/sqlite_writer.h)
- [internal/cbm/vendored/zstd/zstd.c](internal/cbm/vendored/zstd/zstd.c)
- [internal/cbm/vendored/zstd/zstd.h](internal/cbm/vendored/zstd/zstd.h)
- [internal/cbm/vendored/zstd/zstd_errors.h](internal/cbm/vendored/zstd/zstd_errors.h)
- [internal/cbm/zstd_store.c](internal/cbm/zstd_store.c)
- [internal/cbm/zstd_store.h](internal/cbm/zstd_store.h)
- [scripts/lint-memory-core.py](scripts/lint-memory-core.py)
- [scripts/memlab-report.py](scripts/memlab-report.py)
- [scripts/memory-core-baseline.txt](scripts/memory-core-baseline.txt)
- [src/foundation/arena.c](src/foundation/arena.c)
- [src/foundation/diagnostics.c](src/foundation/diagnostics.c)
- [src/foundation/mem.c](src/foundation/mem.c)
- [src/foundation/mem.h](src/foundation/mem.h)
- [src/foundation/mem_core.c](src/foundation/mem_core.c)
- [src/foundation/mem_core.h](src/foundation/mem_core.h)
- [src/foundation/mem_events.c](src/foundation/mem_events.c)
- [src/foundation/mem_events.h](src/foundation/mem_events.h)
- [src/foundation/mem_override_darwin.c](src/foundation/mem_override_darwin.c)
- [src/foundation/mem_override_libc.c](src/foundation/mem_override_libc.c)
- [src/foundation/mem_override_posix.c](src/foundation/mem_override_posix.c)
- [src/foundation/mem_override_win.c](src/foundation/mem_override_win.c)
- [src/foundation/platform.c](src/foundation/platform.c)
- [src/foundation/platform.h](src/foundation/platform.h)
- [src/foundation/system_info.c](src/foundation/system_info.c)
- [src/graph_buffer/graph_buffer.c](src/graph_buffer/graph_buffer.c)
- [src/graph_buffer/graph_buffer.h](src/graph_buffer/graph_buffer.h)
- [src/pipeline/artifact.c](src/pipeline/artifact.c)
- [src/pipeline/artifact.h](src/pipeline/artifact.h)
- [tests/test_artifact.c](tests/test_artifact.c)
- [tests/test_graph_buffer.c](tests/test_graph_buffer.c)
- [tests/test_mem.c](tests/test_mem.c)
- [tests/test_mem_events.c](tests/test_mem_events.c)
- [tests/test_sqlite_writer.c](tests/test_sqlite_writer.c)
- [tests/test_store_edges.c](tests/test_store_edges.c)

</details>



This document details the memory management and optimization strategies implemented in the **codebase-memory-mcp** indexing pipeline. It covers memory budgeting based on actual process RSS, the integration and tuning of `mimalloc` as the system allocator with global overrides, in-memory arena/slab allocators, result spilling to disk, the in-memory `GraphBuffer` structure and its `sqlite_writer` persistence, artifact compression using LZ4 and Zstd, and periodic diagnostics collection.

---

## Overview

The indexing pipeline must process very large codebases efficiently, managing memory to avoid excessive resource usage or crashes. Key strategies and components include:

- **Memory Budgets**: The system calculates a process memory budget, primarily based on a fraction of total RAM (e.g., 25% for 16 GB hosts, scaling upward). This budget is enforced by monitoring actual Resident Set Size (RSS) via `mimalloc` and OS fallbacks. [src/foundation/mem.c:4-130](), [src/foundation/mem.h:14-27]()

- **mimalloc Tuning and Overrides**: The global allocator is replaced with `mimalloc` in production builds (except on macOS where it is disabled), tuned for lazy arena commits on Linux, and wrapped on Windows to safely intercept system CRT allocations. [src/foundation/mem.c:50-80](), [src/foundation/mem_override_win.c:40-80]()

- **Arena and Slab Allocator Integration**: The system uses arena allocators and slab allocators for efficient allocations of medium-size objects, reducing fragmentation and overhead. These are layered on top of `mimalloc`. [tests/test_mem.c:40-80]()

- **Result Spilling**: When memory pressure rises above the budget, the pipeline triggers spilling partial results to disk to avoid out-of-memory crashes.

- **GraphBuffer and SQLite Writer**: The indexed graph is accumulated in a large in-memory `cbm_gbuf_t` structure implementing lookups, deduplication, secondary indexes, string interning, and semantic vector storage. It batches writes to an SQLite DB using a custom `sqlite_writer` that writes valid pages directly without a full SQLite engine. [src/graph_buffer/graph_buffer.c:1-179](), [internal/cbm/sqlite_writer.c:1-224]()

- **Persistent Artifact Compression**: Exported index artifacts are compressed with Zstd using tiered quality levels (fast or best) to minimize disk and network footprint during sharing. Imports verify decompressed size to prevent overflows. [src/pipeline/artifact.c:1-196]()

- **Periodic Diagnostics**: Periodic memory and query diagnostics write snapshots and trajectories in private directories, enabling leak detection and profiling with minimal runtime impact. [src/foundation/diagnostics.c:1-197]()

---

## Memory Budgets and RSS-based Enforcement

The memory budget determines how much RAM the MCP indexing process may use, with dynamic enforcement against actual RSS.

### Budget Calculation

- **Tiered Fraction Approach**: Uses host total RAM to define budget fractions:
  - ≤16 GB RAM → 25% budget
  - ≤32 GB RAM → 35% budget
  - >32 GB RAM → 50% budget

- **Override Variable**: `CBM_MEM_BUDGET_MB` environment variable can explicitly define a budget in MiB, clamped to total RAM. Improper or malformed values are ignored.

- **Worker Cap**: Workers have a derived, capped per-worker budget (`cbm_mem_worker_budget`) dividing the total.

- **Hard Cap**: An internal hard cap prevents runaway allocations even with crazy overrides.

- The budget is initialized exactly once per process by `cbm_mem_init(double ram_fraction)`. Workers also can set caps via `cbm_mem_init_with_cap(double ram_fraction, size_t hard_cap_bytes)`.

### RSS Monitoring

- The system reads RSS primarily through `mi_process_info()` from `mimalloc`.

- Fallback RSS queries for ASan builds or platforms without mimalloc override:

  - Windows: `GetProcessMemoryInfo`
  - macOS: `task_info` with `resident_size`
  - Linux: Parse `/proc/self/statm`

- Memory pressure is logged as warnings if RSS exceeds the budget.

### Memory Pressure and Spill Decisions

- `cbm_mem_over_budget()` returns true if current RSS exceeds budget.

- `cbm_mem_should_relieve()` signals when the system is under memory pressure (over budget or genuine system short).

- Fragmentation is tracked separately using allocator committed bytes.

```mermaid
graph LR
  subgraph "Memory Budgeting and Monitoring"
    Init["cbm_mem_init(ram_fraction)"]
    Override["CBM_MEM_BUDGET_MB env"]
    BudgetCalc["cbm_mem_resolve_budget"]
    BudgetStore["g_budget static"]
    RSSQuery["cbm_mem_rss() (via mi_process_info or OS)"]
    PressureCheck["check_pressure()"]
    LogWarn["mem.pressure.warn log"]
  end

  Override --"Overrides"--> BudgetCalc
  Init --> BudgetCalc --> BudgetStore
  RSSQuery --> PressureCheck
  PressureCheck -->|Over budget| LogWarn
```

Sources: [src/foundation/mem.c:19-157](), [src/foundation/mem.h:14-28](), [tests/test_mem.c:114-173]()

---

## mimalloc Global Override and Platform Integration

### Global Allocator Setup

- In production Linux and Windows builds, `mimalloc` replaces the system allocator globally (`MI_OVERRIDE=1`), redirecting all `malloc/free` calls including SQLite and Tree-sitter. This provides consistent behavior and tracking.

- On macOS, the override is disabled to avoid crashes due to symbol interposing conflicts.

### Windows malloc Wrapping

- Windows uses linker `--wrap` to intercept system allocations, but it needs to verify ownership of pointers before freeing to avoid invalid pointer crashes.

- Uses `mi_is_in_heap_region()` to check whether a pointer belongs to `mimalloc`; system CRT pointers are passed through to the original allocator.

- Attempts to detect improper frees by crash handling.

### Arena Commit Settings

- Linux sets `mi_option_set(mi_option_arena_eager_commit, 2)` to eager commit on Linux due to OS overcommit semantics; macOS and Windows keep it lazy (`0`).

- Lazy arena commit reduces the number of memory mappings and fragmentation but can cause slower reclaim.

### Purging and Memory Return

- System calls `mi_collect()` and, on macOS, `malloc_zone_pressure_relief()` to return freed pages to the OS.

- This occurs between indexing phases to bound peak per-file memory usage.

Sources: [src/foundation/mem.c:42-83](), [src/foundation/mem_override_win.c:30-70](), [tests/test_mem.c:45-65]()

---

## Arena and Slab Allocators

The system includes custom arena and slab allocators layered atop `mimalloc` to efficiently manage small and medium objects.

- **Arena Allocators**: Bulk allocation strategy using large memory blocks split into small objects, reducing allocation overhead and fragmentation.

- **Slab Allocators**: Fixed-size chunks for frequently allocated object types to avoid overhead and boost locality.

- This combination is critical for the indexing pipeline's per-file and per-pass data structures where many small allocations dominate.

- Tests confirm correct behavior, including memory reclaim between files and proper arena commit configuration. [tests/test_mem.c:40-111]()

---

## GraphBuffer — In-memory Graph Accumulation

### Structure and Functionality

- `cbm_gbuf_t` is the central in-memory graph accumulator during indexing.

- Supports:

  - $O(1)$ node lookup via `node_by_qn` hash table.

  - $O(1)$ edge deduplication via composite keys (`srcID:tgtID:type`) in `edge_by_key`.

  - Dense node ID lookup with `by_id` array for fast ID→node mapping, critical for high performance at scale.

  - Secondary indexes by label and node name for quick filtered lookups.

  - String interning pool for deduplicating highly repetitive strings like labels and file paths.

  - Storage for semantic embedding vectors and token vectors used in advanced queries.

- Nodes and edges are stored as pointers in dynamic arrays with stable addresses, allowing hash table keys to safely store them despite array reallocation.

- Nodes and edges are individually heap-allocated to prevent movements upon array growth.

### Key Functions

- `cbm_gbuf_upsert_node`: Insert or update nodes by their qualified name.

- `cbm_gbuf_insert_edge`: Insert edges and handle deduplication.

- Interning is done via `gb_intern()` which collapses duplicates and returns stable pointers.

- Semantic vector storage functions `cbm_gbuf_store_vector` and `cbm_gbuf_store_token_vector` hold embedding data.

### Lifecycle and ID Management

- Created via `cbm_gbuf_new`.

- Supports shared atomic ID counters for safe concurrency in worker threads.

- `cbm_gbuf_free` cleans all allocations.

```mermaid
graph TB
  subgraph "Memory-resident Graph (cbm_gbuf_t)"
    NodeArr["nodes (dynamic array of node pointers)"]
    EdgeArr["edges (dynamic array of edge pointers)"]
    NodeMap["node_by_qn (hash table, QN → node*)"]
    EdgeMap["edge_by_key (hash table, composite → edge*)"]
    ByID["by_id array (node* indexed by int64_t id)"]
    LabelIndex["nodes_by_label (hash table)"]
    NameIndex["nodes_by_name (hash table)"]
    InternPool["intern_pool (string deduplication)"]
    DumpVectors["dump_vectors (semantic CBMDumpVector*)"]
    DumpTokenVecs["dump_token_vecs (CBMDumpTokenVec*)"]
  end

  subgraph "Key APIs in graph_buffer.c"
    Upsert["cbm_gbuf_upsert_node()"]
    InsertE["cbm_gbuf_insert_edge()"]
    FindID["cbm_gbuf_find_by_id()"]
    StoreVec["cbm_gbuf_store_vector()"]
    StoreTokVec["cbm_gbuf_store_token_vector()"]
    Intern["gb_intern()"]
  end

  Upsert --> NodeArr
  Upsert --> NodeMap
  Upsert --> InternPool
  Intern --> InternPool

  InsertE --> EdgeArr
  InsertE --> EdgeMap

  NodeMap --> ByID
  FindID --> ByID

  StoreVec --> DumpVectors
  StoreTokVec --> DumpTokenVecs

  NodeArr --> LabelIndex
  NodeArr --> NameIndex
```

Sources: [src/graph_buffer/graph_buffer.c:50-179](), [src/graph_buffer/graph_buffer.h:70-141](), [tests/test_graph_buffer.c:20-180]()

---

## Persisting GraphBuffer to SQLite Using sqlite_writer

A specialized SQLite writer module builds an `.db` file directly from sorted in-memory data:

- Avoids overhead of executing many SQL inserts or letting SQLite rebalance trees.

- Optimizes for large bulk writes with a fixed page size (64 KiB pages).

- The writer handles:

  - Page layout with a valid header and leaf/interior pages.

  - Varint encoding for integers.

  - Efficient sorting and batching of nodes and edges.

- This approach balances fast persistence with a fully queryable SQLite database.

Sources: [internal/cbm/sqlite_writer.c:1-224]()

---

## Spill Management and Memory Pressure Relief

- Under heavy memory pressure detected via RSS and budget checks, the system triggers **result spilling**:

  - Partial results from indexing phases are written to spill files on disk.

  - Spilling avoids out-of-memory scenarios when indexing very large repositories.

  - Disk space availability is checked before spilling to prevent I/O errors during recovery.

- Spill files allow subsequent passes or workers to load partial states and proceed without holding all intermediate data in RAM.

Sources: [internal/cbm/result_spill.c] (not fully shown)

---

## Artifact Compression System

### Export

- Artifacts comprising persistent index data are exported by:

  1. Stripping SQLite indexes (e.g., to reduce size and rebuild on import).

  2. Running `VACUUM INTO` to optimize DB layout.

  3. Compressing with Zstd at configurable levels (`CBM_ARTIFACT_FAST = 3` or `CBM_ARTIFACT_BEST = 9`).

  4. Writing `.zst` compressed files plus metadata JSON files alongside.

- The export process is careful to avoid buffer overflows by limiting decompressed sizes.

### Import

- Imports verify sizes against metadata and reject mismatched or excessively large decompressed buffers.

- Proper atomic file operations (writing temp files and renaming) avoid partial failures.

### Configuration Constants

| Constant                 | Value            | Description                                       |
|-------------------------|------------------|-------------------------------------------------|
| `ART_MAX_DECOMPRESSED_BYTES` | 64 GB            | Maximum decompressed size accepted               |
| `ART_ZSTD_FAST`          | 3                | Compression level for fast exports               |
| `ART_ZSTD_BEST`          | 9                | Compression level for best export quality        |

```mermaid
graph LR
  Export["Export: strip + vacuum + zstd compress"]
  Import["Import: decompress + verify + integrity check"]
  ZstdLevelFast["Zstd -3 (FAST)"]
  ZstdLevelBest["Zstd -9 (BEST)"]
  SizeLimit["Max Decompressed Size (64GB)"]

  Export --> ZstdLevelFast
  Export --> ZstdLevelBest
  Import --> SizeLimit
```

Sources: [src/pipeline/artifact.c:1-196](), [tests/test_artifact.c:150-180]()

---

## Diagnostics and Memory Profiling

- The system writes periodic diagnostics files in an owner-private directory for memory profiling:

  - Dumps include `snapshot.json` (heap snapshots) and `trajectory.ndjson` (time series).

  - File creation uses exclusive and no-symlink flags for security.

- Diagnostic writes are interruptible and best-effort to avoid blocking main processes.

- Allocator-level stats, including fragmentation and committed pages from `mimalloc`, are captured when enabled via `CBM_MEM_STATS=1`.

- Query stats (counts, max durations, errors) are also recorded.

Sources: [src/foundation/diagnostics.c:1-197]()

---

## Summary Diagram: Memory Management Components and Data Flow

```mermaid
graph TB
  subgraph "Natural Language Concepts"
    RAM["System RAM"]
    MemBudget["Memory Budget (cbm_mem_budget)"]
    RSS["Process RSS"]
    Spill["Result Spilling to Disk"]
    Diagnostics["Diagnostics & Memory Profiling"]
    Artifact["Artifact Compression (Zstd)"]
  end

  subgraph "Code Entities"
    MemInit["cbm_mem_init() / cbm_mem_init_with_cap()"]
    Mimalloc["mimalloc Allocator + Overrides"]
    Arena["Arena/Slab Allocators"]
    GBuf["cbm_gbuf_t GraphBuffer"]
    SpillModule["result_spill.c"]
    SQLiteWriter["sqlite_writer.c"]
    ArtifactModule["pipeline/artifact.c"]
    DiagnosticsModule["diagnostics.c"]
  end

  RAM --> MemBudget
  MemBudget --> MemInit
  MemInit --> Mimalloc
  Mimalloc --> Arena
  Arena --> GBuf
  GBuf --> SQLiteWriter
  MemBudget -->|Monitor via| RSS
  RSS -->|Triggers| SpillModule
  SpillModule --> Spill
  GBuf --> ArtifactModule
  ArtifactModule --> Artifact
  Diagnostics --> DiagnosticsModule
  Mimalloc --> DiagnosticsModule
```

---

# References and Sources

- Memory Budget, RSS monitoring and mimalloc integration: [src/foundation/mem.c:1-173](), [src/foundation/mem.h:1-95](), [tests/test_mem.c:1-205]()

- Windows malloc override and ownership audit: [src/foundation/mem_override_win.c:30-80]()

- GraphBuffer in-memory data structure: [src/graph_buffer/graph_buffer.c:1-179](), [src/graph_buffer/graph_buffer.h:70-141]()

- GraphBuffer tests: [tests/test_graph_buffer.c:1-180]()

- SQLite direct page writer for bulk data: [internal/cbm/sqlite_writer.c:1-224]()

- Artifact compression with Zstd: [src/pipeline/artifact.c:1-196](), [tests/test_artifact.c:150-180]()

- Diagnostics and profiling: [src/foundation/diagnostics.c:1-197]()

---

# Page: Incremental Indexing

# 5.4.8 Incremental Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/service_patterns.c](internal/cbm/service_patterns.c)
- [internal/cbm/service_patterns.h](internal/cbm/service_patterns.h)
- [src/pipeline/pass_route_nodes.c](src/pipeline/pass_route_nodes.c)
- [src/pipeline/pipeline_delta.c](src/pipeline/pipeline_delta.c)
- [tests/test_incremental.c](tests/test_incremental.c)
- [tests/test_infrascan.c](tests/test_infrascan.c)
- [tests/test_integration.c](tests/test_integration.c)

</details>



This section covers the *Incremental Indexing* subsystem in the codebase-memory-mcp project, focusing on the implementation details and data flow managed primarily by the files `pipeline_incremental.c` and `pipeline_delta.c`. Incremental indexing is the mechanism by which the MCP server updates its code knowledge graph efficiently when source files change, avoiding the overhead of a full reindex. Key concepts include semantic manifests, file hash classification, edge preservation strategies, deletion cascades, and fallback to full reindexing when necessary.

---

## Purpose and Scope

Incremental indexing enables the codebase-memory-mcp system to maintain a persistent, up-to-date knowledge graph of source code by applying changes only to affected parts of the graph rather than rebuilding everything. This allows sub-millisecond structural queries over large repositories with minimal latency after source changes.

This page details:

- How semantic manifests classify files by hash and track versions.
- Preservation and repositioning of edges inbound to unchanged files.
- Deletion cascading for removed files and nodes.
- The mechanism for delta staging and patching the SQLite graph store.
- Fallback to force-full reindexing when incremental repair is not feasible.

---

## Core Components

### pipeline_incremental.c and pipeline_delta.c

- **pipeline_incremental.c** orchestrates incremental indexing at the pipeline level, invoking semantic manifests to classify changes and coordinating with the delta subsystem.
- **pipeline_delta.c** implements the *delta-repair* staging primitives, managing a copy-on-write clone of the live database, patching changed nodes and edges inside a transaction, and re-linking edges.

Both modules cooperate to produce a patched database reflecting only the changes applied, improving efficiency and reliability.

---

## Semantic Manifests and File Hash Classification

Incremental indexing relies heavily on *semantic manifests*, which record the hash digest (e.g., SHA-256) of each indexed file and associate it with its semantic content state. During an incremental run:

1. Files are rehashed, and their hashes compared to stored manifest entries.
2. Files with unchanged hashes are classified as *unchanged*.
3. Files with differing hashes are marked for re-extraction and graph update.
4. New files are added, and deleted files are removed from the manifest.

This classification drives efficient indexing by:

- Avoiding re-extraction of unchanged files.
- Targeting updates and patches only where necessary.

The manifest is stored persistently between runs.

---

## Delta-Reactive Patch Staging

Rather than reloading the entire prior graph into RAM and writing out a complete new database dump, the delta subsystem achieves incremental update by:

1. **Clone-on-write staging**: The live database file is cloned (copied or copy-on-write clone if filesystem supports it) into a staging path.
2. **Pre-seeded in-memory graph buffer (gbuf)**: Contains PROXY nodes referencing existing nodes by ID to maintain ID consistency.
3. **Patch insertion**: Fresh nodes (with IDs above `max_db_id`) and edges with updated endpoints replace old entries inside a single SQLite transaction.
4. **Edge snapshot**: Inbound cross-file edges into changed files are snapshotted and restored selectively.
5. **Freezing and publishing**: The patched database is sealed and promoted atomically as the new live store.

This approach minimizes risk of data loss and leverages the autoincrement ID discipline to preserve referential integrity.

---

## Inbound Edge Preservation

A critical problem in incremental indexing is preserving edges (relationships between code entities) inbound to unchanged files/nodes. If these edges were discarded, queries could break or yield inconsistent graphs.

To address this:

- The delta subsystem snapshots inbound edges from outside changed files keyed by endpoint qualified names (QNs).
- Edges that are fully recomputed by the whole indexing pipeline (e.g., semantic similarity, data flows) are excluded because they differ each build.
- Snapshot results are restored into the patched graph, so inbound edges remain intact even if their source nodes reside in files not undergoing re-extraction.

This design reduces the need to reload full graphs and avoids unnecessary recomputation.

---

## Deletion Cascade

On file deletion:

- The system calculates the closure of nodes and edges transitively reachable from the deleted files.
- All associated entities are deleted to maintain consistency.
- Since node IDs are autoincrement and never reused, deleted nodes do not interfere with future additions.
- The FTS (full-text search) index is contentless, allowing lazy purges without reindexing live nodes.

This cascading deletion ensures no stale references remain for removed code.

---

## Force-Full Reindex Fallbacks

Incremental updating is preferred but not always feasible. Situations triggering force-full fallback include:

- Significant schema changes.
- Manifest corruption or mismatch.
- Massive file churn making delta patch inefficient.
- Errors during staging or patch application.

In these cases, the pipeline abandons incremental mode and runs a full pipeline index from scratch, emitting a completely rebuilt database.

---

## Data Flow Overview

### Incremental Indexing Workflow

```mermaid
flowchart TD
  A[Start Incremental Indexing] --> B[Load Semantic Manifest]
  B --> C[Hash Files and Classify Changes]
  C -->|Unchanged Files| D[Preserve Existing Graph Nodes & Edges]
  C -->|Changed Files| E[Re-extract & Build New Nodes/Edges]
  C -->|Deleted Files| F[Delete Nodes & Cascade Deletions]
  E --> G[Prepare Patch with Updated Nodes/Edges]
  D --> G
  F --> G
  G --> H[Clone Live DB to Staging]
  H --> I[Apply Patch in Single Transaction]
  I --> J[Snapshot & Restore Inbound Edges]
  J --> K[Finalize & Replace Live DB]
  K --> L[Update Semantic Manifest]
  L --> M[Complete Incremental Indexing]
  C -->|Force-Full Fallback| N[Run Full Re-index Pipeline]
  N --> M
```

---

## Key Functions and Implementation Notes

### Semantic Manifest Loading and Classification

- Uses persistent manifests storing file hashes.
- Compares current file hash to stored value to mark files as changed or unchanged.
- File hashes are computed using SHA variants (details in `foundation/sha256.c` but called from indexing pipeline).
- This phase occurs early in incremental update to minimize unnecessary extraction work.

### Delta Clone and Patch

- `cbm_delta_stage_clone(final_db_path, &out_stage_path)` clones the live database into a writable staging DB (see `pipeline_delta.c:77-90`).
- The staging DB becomes the target of patch operations applied in a single SQLite transaction.
- Updates are restricted to new/changed nodes with IDs greater than the max DB ID of the original graph.
- Deleted nodes are removed by ID but no ID reuse occurs.

### Inbound Edge Snapshot

- Implemented in `cbm_delta_snapshot_inbound()` (see `pipeline_delta.c:102-160`).
- Queries the SQLite DB for edges incoming into changed files from outside files.
- Filters out edge types that the pipeline fully recomputes in each run, for consistency.
- Results placed into a temporary structure for re-insertion post-patch.
- This preserves edge continuity even if the source node is unchanged.

### Edge Type Recalculation Exclusion

- Edges with types `"SIMILAR_TO"`, `"SEMANTICALLY_RELATED"`, `"FILE_CHANGES_WITH"`, and `"DATA_FLOWS"` are fully recomputed and not restored from snapshots.
- This avoids inconsistent or stale edges across incremental builds.

### Id Autoincrement Discipline

- Node IDs increment strictly and never recycle.
- This guarantees a simple way to identify newly inserted nodes in the patch (`id > max_db_id`).
- Edge endpoints are always valid database IDs.

### Fallback Detection and Handling

- On detection of manifest corruption or incremental failure, the pipeline runs a full index and dump.
- This ensures correctness at the cost of performance.
- Incremental code paths are engineered to handle as many edge cases as possible without falling back.

---

## Bridging Natural Language Concepts to Code Entities

### Incremental Indexing System Components & Code Entities

```mermaid
graph TD
  Node["File Nodes (unchanged/changed)"]
  Edge["Edges (CALLS, CONTAINS, HTTP_CALLS, etc.)"]
  SemMan["Semantic Manifest"]
  Delta["Delta Subsystem (pipeline_delta.c)"]
  Clone["DB Clone & Patch"]
  Snapshot["Inbound Edge Snapshot"]
  Patch["Patch Insert & Finalize"]
  Fallback["Full Reindex Fallback"]
  MCP["MCP Server"]

  SemMan -->|classifies files by hash| Node
  Node -->|produce| Edge
  Edge -->|snapshot & preserve| Snapshot
  Snapshot --> Delta
  Clone --> Delta
  Delta --> Patch
  Patch --> MCP
  MCP -->|serves graph queries| Edge
  Delta -->|on failure triggers| Fallback
```

---

### Incremental Indexing Pipeline Flow (high-level)

```mermaid
sequenceDiagram
  participant User
  participant MCP as MCP Server
  participant Pipeline as Indexing Pipeline
  participant Manifest as Semantic Manifest
  participant Delta as Delta Layer
  participant Store as SQLite DB Store

  User->>MCP: Request incremental index
  MCP->>Manifest: Load previous manifest
  Pipeline->>Manifest: Compute file hashes, classify changes
  Pipeline->>Store: Load live DB max node ID
  Pipeline->>Delta: Clone DB to staging
  Pipeline->>Pipeline: Extract changed files to nodes/edges
  Pipeline->>Delta: Prepare patch with new nodes/edges
  Delta->>Delta: Snapshot inbound edges to changed files
  Delta->>Store: Apply patch in transaction
  Delta->>Store: Restore inbound edges
  Delta->>Store: Commit & promote staging DB
  Pipeline->>Manifest: Update manifest hashes
  MCP-->>User: Indexing complete
```

---

## Summary

Incremental indexing in codebase-memory-mcp is an advanced, carefully engineered subsystem that balances performance with accuracy by:

- Utilizing semantic manifests to detect unchanged files.
- Cloning and patching the live graph DB instead of full reloads.
- Preserving inbound edges from unchanged files.
- Cascading node deletions consistently.
- Falling back to full reindex only when necessary.

This approach delivers fast updates with minimal disruption, enabling real-time code knowledge indexing at scale.

---

## Sources

- `src/pipeline/pipeline_delta.c:1-160`  
- `tests/test_incremental.c:1-209`  
- `internal/cbm/service_patterns.c:1-144`  
- `internal/cbm/service_patterns.h:1-80`

---

# Page: Graph Store

# Graph Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/extract_dbt.c](internal/cbm/extract_dbt.c)
- [src/foundation/constants.h](src/foundation/constants.h)
- [src/mcp/mcp.c](src/mcp/mcp.c)
- [src/store/store.c](src/store/store.c)
- [src/store/store.h](src/store/store.h)
- [tests/test_mcp.c](tests/test_mcp.c)
- [tests/test_store_arch.c](tests/test_store_arch.c)
- [tests/test_store_nodes.c](tests/test_store_nodes.c)
- [tests/test_store_search.c](tests/test_store_search.c)
- [tests/test_vmem.c](tests/test_vmem.c)
- [tests/test_worker_pool.c](tests/test_worker_pool.c)

</details>



This page documents the SQLite-backed graph store architecture that persists the code knowledge graph for indexed repositories. It describes the database layout using per-project SQLite files, the use of WAL mode for robust concurrency, transactional semantics for mutation integrity, and the main API handle `cbm_store_t` that encapsulates database operations. The page also provides high-level mappings between natural language concepts and code entities for easier navigation.

The graph store is central to fast structural and semantic queries, providing an efficient interface over a highly optimized database schema. It supports direct SQL operations, indexed graph traversal, bulk inserts, and synchronized state transitions within the MCP server environment.

---

## Core Architecture

The graph store manages a separate SQLite database per project. Each project’s data is persisted in a `{project}.db` file inside the cache directory maintained by the MCP server [src/mcp/mcp.c:118-130](). This modularity simplifies project isolation and incremental updates.

The main abstraction is the opaque handle `cbm_store_t`, which internally holds:
- A SQLite connection (`sqlite3 *db`)
- Cached prepared statements for performance
- Error buffers and path information for diagnostics

This handle manages stateful prepared statements enabling fast repeated CRUD operations without SQL parsing overhead [src/store/store.c:114-154](), [src/store/store.h:19-154]().

SQLite runs in Write-Ahead Logging (WAL) mode to allow concurrent readers and writers without blocking [src/store/store.c:33-36](). WAL improves write scalability and enables checkpointing strategies for atomic commits and consistent snapshots, vital for the indexing concurrency model.

**Natural Language to Code Entity Mapping: Store Handle Lifecycle**

```mermaid
graph TD
  "Open Project DB File" --> cbm_store_open["cbm_store_open(db_path)"]
  "Initialize Schema" --> store_schema["Schema Initialization (CREATE TABLE IF NOT EXISTS)"]
  "Prepare Statements" --> prepare_cached["prepare_cached(s, slot, sql)"]
  "Execute Queries" --> sqlite_exec["sqlite3_exec / sqlite3_step"]
  "Incremental Upserts" --> cbm_store_upsert_node["cbm_store_upsert_node / batch variants"]
  "Read Nodes and Edges" --> cbm_store_find_node["cbm_store_find_node* functions"]
  "Close DB Connection" --> cbm_store_close["cbm_store_close(s)"]

  subgraph "Code Entity Space (src/store/store.c)"
    cbm_store_open
    store_schema
    prepare_cached
    sqlite_exec
    cbm_store_upsert_node
    cbm_store_find_node
    cbm_store_close
  end
```

Sources: [src/mcp/mcp.c:118-130](), [src/store/store.c:114-154](), [src/store/store.h:19-154]()

---

## Database Schema and Indexing

The store schema contains graph-centric tables optimized for static and dynamic code graph queries:

| Table       | Primary Key                  | Purpose                                                  |
|-------------|-----------------------------|----------------------------------------------------------|
| `projects`  | `name`                      | Metadata about projects: name, root path, indexed timestamp [src/store/store.h:71-77]() |
| `nodes`     | `id` (AUTOINC)              | Code entities (Functions, Classes, Methods, etc.) including source positions and labels [src/store/store.h:37-46]() |
| `edges`     | `id` (AUTOINC)              | Relationships between nodes (CALLS, IMPORTS, etc.) [src/store/store.h:61-67]() |
| `file_hashes`| `(project, rel_path)`       | SHA256 hash and modtime for incremental reindexing optimizations [src/store/store.h:76-81]() |
| `lsp_surfaces` | `(project, rel_path)`      | Serialized LSP info for closure repair incremental indexing [src/store/store.h:84-97]() |

The schema is carefully indexed to accelerate key graph queries:
- Lookup by `(project, qualified_name)` enables instant symbol resolution.
- Edges can be efficiently queried by source or target node IDs for BFS and graph traversals.
- Full-text search tables and utilities integrate for node name and code pattern searches (details in child pages).

For comprehensive table and index definitions, refer to the child page: [Schema and Indexing Strategy](#5.5.1).

Sources: [src/store/store.h:29-97](), [src/store/store.c:110-147]()

---

## Write-Ahead Logging and Transaction Management

WAL mode is enabled for each SQLite project database to enhance concurrent read/write performance and data integrity [src/store/store.c:33-36](). WAL keeps new writes in a separate write-ahead log file until checkpointed, allowing non-blocking readers.

Key transactional capabilities include:
- **Atomic mutations** via explicit transaction demarcation within `cbm_store_t`.
- **Backup path snapshots** for safe DB copying or staging [src/store/store.h:143-149]().
- **Sidecar management** cleans up WAL and SHM files to avoid stale state conflicts [src/foundation/compat_fs.h:66-69]().

The store also implements bulk write batch functions—for instance, batch upsert of file hashes and LSP surface rows—to reduce overhead and ensure consistency during indexing [src/store/store.h:94,136,144](). These batch operations prevent exceeding SQLite parameter limits and speed index updates.

---

## Graph Traversal and Search API

The store provides primitives for graph navigation:
- Batch degree counting (`cbm_store_batch_count_degrees`) with edge-type filtering [src/store/store.h:128-134]().
- Neighbor name lookup for call graphs [src/store/store.h:120-126]().

These APIs support the higher-level search implementations which combine textual pattern matching with graph structural boosts and semantic vector searches, detailed separately in [Search and Graph Traversal](#5.5.2).

The store also supports BFS traversals and relevance-based result ranking, leveraging efficient queries on the indexed edges and in-memory caches for rapid response times.

Sources: [src/store/store.h:120-134]().

---

## High-Performance Direct Page Writer

A specialized code path exists for bulk indexing performance: Instead of executing SQL INSERT statements, the system can use `sqlite_writer.c` to directly write raw SQLite B-tree pages. This bypasses SQL parsing, transaction overhead, and reduces CPU and disk usage by building `.db` files page-by-page.

This writer:
- Requires sorted input by node and edge IDs.
- Uses big-endian varint encoding per SQLite record format.
- Fixes the SQLite page size for efficient I/O alignment.
- Is implemented in C for fine control and integrated with the pipeline [internal/cbm/sqlite_writer.c:1-60](), [internal/cbm/sqlite_writer.c:180-210]().

This path is used for initial full indexing or bulk rebuilds, yielding order-of-magnitude faster disk write throughput than traditional SQL commands.

**Natural Language to Code Entity Mapping: Direct SQLite Page Writer**

```mermaid
graph TD
  "Input Node/Edge Data" --> CBMDumpRecords["CBMDumpNode / CBMDumpEdge structs"]
  CBMDumpRecords --> BuildPages["cbm_write_db()"]
  BuildPages --> EncodeVarint["put_varint()"]
  BuildPages --> PageManagement["cbm_skip_pending_byte() and page assembly"]
  BuildPages --> OutputFile["SQLite .db file"]
  
  subgraph "Code Entity Space (internal/cbm/sqlite_writer.c)"
    CBMDumpRecords
    BuildPages
    EncodeVarint
    PageManagement
    OutputFile
  end
```

Sources: [internal/cbm/sqlite_writer.c:1-60](), [internal/cbm/sqlite_writer.c:187-210]()

---

## cbm_store_t API Overview

The `cbm_store_t` provides the primary programmatic interface for graph store operations in the MCP server:
- **Opening/closing databases** by path or in-memory [src/store/store.c:98-103]().
- **CRUD for nodes, edges, projects, and hashes** via straightforward function calls on `cbm_store_t` [src/store/store.h:99-150]().
- **Search and traversal routines** for node lookup by various criteria, including qualified names, name patterns, and file overlaps [src/store/store.h:99-150]().
- **Batch operations** for optimal incremental indexing.
- **Error handling** with error codes and error message buffers.

Clients must obey thread-safety rules: a single `cbm_store_t` handle is not thread-safe without external synchronization [src/store/store.h:7-9](). The MCP server manages concurrency by using per-thread store handles or serialized access.

---

## Child Pages

This page provides a high-level overview of the graph store subsystem. For deep technical coverage, see the linked child pages:

- [Schema and Indexing Strategy](#5.5.1) — Detailed schema definitions, indexing, pragmas, and bulk write paths.
- [Search and Graph Traversal](#5.5.2) — Search query implementation details, BFS traversal optimizations, and semantic vector search.
- [Cypher Query Engine](#5.5.3) — Cypher language parsing, recursive-descent implementation, query binding, WHERE clause evaluation, aggregation, and path semantics.

---

In summary, the Graph Store is the performance-critical SQLite persistence layer for the code knowledge graph, exposing clean APIs inside MCP, leveraging WAL and batch operations for consistency and speed, and supporting advanced graph queries through a well-designed schema and traversal primitives.

Sources:  
[src/mcp/mcp.c:118-130](), [src/store/store.c:114-212](), [src/store/store.h:19-158](), [src/foundation/compat_fs.h:66-69](),  
[internal/cbm/sqlite_writer.c:1-60](), [internal/cbm/sqlite_writer.c:187-210]()

---

# Page: Schema and Indexing Strategy

# Schema and Indexing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/sqlite_writer.c](internal/cbm/sqlite_writer.c)
- [internal/cbm/sqlite_writer.h](internal/cbm/sqlite_writer.h)
- [src/graph_buffer/graph_buffer.c](src/graph_buffer/graph_buffer.c)
- [src/graph_buffer/graph_buffer.h](src/graph_buffer/graph_buffer.h)
- [src/pipeline/pass_envscan.c](src/pipeline/pass_envscan.c)
- [src/pipeline/path_alias.c](src/pipeline/path_alias.c)
- [src/pipeline/path_alias.h](src/pipeline/path_alias.h)
- [tests/test_graph_buffer.c](tests/test_graph_buffer.c)
- [tests/test_path_alias.c](tests/test_path_alias.c)
- [tests/test_sqlite_writer.c](tests/test_sqlite_writer.c)
- [tests/test_store_bulk.c](tests/test_store_bulk.c)
- [tests/test_store_checkpoint.c](tests/test_store_checkpoint.c)
- [tests/test_store_edges.c](tests/test_store_edges.c)
- [tests/test_store_pragmas.c](tests/test_store_pragmas.c)

</details>



This document presents detailed technical insights into the persistent graph store schema and indexing strategies for the `codebase-memory-mcp` system. The SQLite database schema provided here defines tables, columns, generated fields, and indexes optimized to support fast queries on the code knowledge graph. Further, it covers pragmas, checkpointing practices, custom FTS5 tokenizer usage, generated columns, and fast bulk write paths that avoid SQL parsing overhead.

This is a foundational component underpinning sub-millisecond query latency and scalable indexing of large repositories. For query execution patterns and higher-level abstractions, see [Search and Graph Traversal]() and [Cypher Query Engine]().

---

## Database Schema Overview

The graph store uses a single SQLite database per installation, typically located in the user cache directory under `codebase-memory.db`. It holds all projects indexed by the system and their associated graph data.

### Schema Entity Relationship Diagram

```mermaid
erDiagram
    "projects" ||--o{ "file_hashes" : "tracks files"
    "projects" ||--o{ "nodes" : "contains"
    "projects" ||--o{ "edges" : "contains"
    "nodes" ||--o{ "edges" : "source_id"
    "nodes" ||--o{ "edges" : "target_id"
    "projects" ||--o{ "lsp_surfaces" : "contains"

    "projects" {
        TEXT name PK
        TEXT indexed_at
        TEXT root_path
    }

    "file_hashes" {
        TEXT project FK
        TEXT rel_path
        TEXT sha256
        INTEGER mtime_ns
        INTEGER size
    }

    "nodes" {
        INTEGER id PK
        TEXT project FK
        TEXT label
        TEXT name
        TEXT qualified_name
        TEXT file_path
        INTEGER start_line
        INTEGER end_line
        TEXT properties
    }

    "edges" {
        INTEGER id PK
        TEXT project FK
        INTEGER source_id FK
        INTEGER target_id FK
        TEXT type
        TEXT properties
        TEXT url_path_gen
    }

    "lsp_surfaces" {
        TEXT project FK
        TEXT rel_path PK
        TEXT surface_sha
        TEXT defs_json
        BLOB ref_bloom
        TEXT config_ctx
    }
```

The schema models:

- `projects`: Metadata about indexed repositories including unique project name, root path, and last indexed timestamp.
- `file_hashes`: Tracks file state (checksum, mod time, size) for incremental indexing.
- `nodes`: Graph nodes representing code entities, keyed by ID with project scoping.
- `edges`: Directed graph edges linking nodes, typed for relation semantics.
- `lsp_surfaces`: Language Server Protocol surfaces per file for incremental cross-file dependency resolution.

**Sources:** [src/store/store.c:217-264]()

---

## Tables and Column Details

### 1. `projects` Table

| Column      | Type | Constraints          | Purpose                                                   |
|-------------|------|----------------------|-----------------------------------------------------------|
| `name`      | TEXT | PRIMARY KEY          | Unique project identifier (repo name)                     |
| `indexed_at`| TEXT | NOT NULL             | ISO 8601 timestamp of last successful index run           |
| `root_path` | TEXT | NOT NULL             | Absolute filesystem path of the project root               |

The `projects` table acts as the root entity to which all nodes, edges, and other metadata are tied.

**Sources:** [src/store/store.c:217-222]()

---

### 2. `file_hashes` Table

| Column     | Type    | Constraints               | Purpose                                  |
|------------|---------|---------------------------|------------------------------------------|
| `project`  | TEXT    | FOREIGN KEY → projects(name) | Project scoping                         |
| `rel_path` | TEXT    | NOT NULL                  | File path relative to repository root   |
| `sha256`   | TEXT    | NOT NULL                  | SHA-256 content hash                     |
| `mtime_ns` | INTEGER | DEFAULT 0                 | Modification timestamp in nanoseconds   |
| `size`     | INTEGER | DEFAULT 0                 | File size                                |

Composite Primary Key: `(project, rel_path)` ensures unique file records per project for fast lookups in incremental indexing.

**Sources:** [src/store/store.c:223-231]()

---

### 3. `nodes` Table

| Column          | Type    | Constraints                           | Purpose                                             |
|-----------------|---------|-------------------------------------|-----------------------------------------------------|
| `id`            | INTEGER | PRIMARY KEY AUTOINCREMENT            | Unique stable node ID                               |
| `project`       | TEXT    | FOREIGN KEY → projects(name)          | Project scoping                                    |
| `label`         | TEXT    | NOT NULL                            | Node type (e.g., Function, Class, Module)          |
| `name`          | TEXT    | NOT NULL                            | Simple name of the entity                           |
| `qualified_name`| TEXT    | UNIQUE (composite with project)    | Fully qualified name (project-scoped uniqueness)   |
| `file_path`     | TEXT    | DEFAULT ''                         | Relative file path                                  |
| `start_line`    | INTEGER | DEFAULT 0                         | Source starting line                                |
| `end_line`      | INTEGER | DEFAULT 0                         | Source ending line                                  |
| `properties`    | TEXT    | DEFAULT '{}'                      | JSON-encoded extensible metadata                   |

The `(project, qualified_name)` unique index ensures no duplicate nodes within a project.

**Sources:** [src/store/store.c:242-252]()

---

### 4. `edges` Table

| Column         | Type    | Constraints                                  | Purpose                                                        |
|----------------|---------|----------------------------------------------|----------------------------------------------------------------|
| `id`           | INTEGER | PRIMARY KEY AUTOINCREMENT                      | Unique stable edge ID                                           |
| `project`      | TEXT    | FOREIGN KEY → projects(name)                    | Project scoping                                                |
| `source_id`    | INTEGER | FOREIGN KEY → nodes(id)                         | Source node of edge                                           |
| `target_id`    | INTEGER | FOREIGN KEY → nodes(id)                         | Target node of edge                                           |
| `type`         | TEXT    | NOT NULL                                     | Edge type (CALLS, IMPORTS, SEMANTICALLY_RELATED, etc.)        |
| `properties`   | TEXT    | DEFAULT '{}'                                | JSON-encoded edge metadata                                   |
| `url_path_gen` | TEXT    | GENERATED ALWAYS AS `json_extract(properties, '$.url_path')` STORED | Extracted URL path for HTTP call edges                         |

Unique constraint on `(source_id, target_id, type)` ensures one edge per relation type between two nodes.

**Sources:** [src/store/store.c:254-264](), [src/store/store.c:275-280]()

---

### 5. `lsp_surfaces` Table

| Column      | Type    | Constraints                   | Purpose                                                             |
|-------------|---------|-------------------------------|---------------------------------------------------------------------|
| `project`   | TEXT    | FOREIGN KEY → projects(name)   | Project scoping                                                    |
| `rel_path`  | TEXT    | PRIMARY KEY                   | File path relative to root                                        |
| `surface_sha`| TEXT   | NOT NULL                     | SHA256 hash of canonical LSP surface JSON                         |
| `defs_json` | TEXT    | NOT NULL                     | Canonical JSON array describing the LSP surface                   |
| `ref_bloom` | BLOB    |                              | Bloom filter for referenced symbols to speed dependency lookups  |
| `config_ctx`| TEXT    | NOT NULL                     | Hash of build config governing parsing (e.g. tsconfig.json)      |

This table helps track file-level APIs and dependencies for incremental indexing.

**Sources:** [src/store/store.c:233-240]()

---

## Indexing Strategy and Query Optimization

The schema carefully introduces indexes optimized for common query patterns, with idempotent `CREATE INDEX IF NOT EXISTS` calls during schema init.

### Key Indexes and Their Usage

| Index Name                       | Columns                        | Purpose                                            |
|---------------------------------|--------------------------------|----------------------------------------------------|
| `idx_nodes_label`                | `(project, label)`             | Fast filter by node type (e.g., all functions)     |
| `idx_nodes_name`                 | `(project, name)`              | Filter nodes by simple name                         |
| `idx_nodes_file`                 | `(project, file_path)`         | Lookup nodes by source file                         |
| `idx_edges_source`               | `(source_id, type)`            | Outbound edges traversal                            |
| `idx_edges_target`               | `(target_id, type)`            | Inbound edges traversal                             |
| `idx_edges_type`                 | `(project, type)`              | Filter all edges by type                            |
| `idx_edges_url_path`             | `(project, url_path_gen)`      | HTTP route matching queries                         |
| `idx_lsp_surfaces_project_rel_path` | `(project, rel_path)`        | Primary key for LSP surface lookup                  |
| `idx_lsp_surfaces_project`      | `(project)`                   | Query all LSP surfaces in a project                  |

These indexes support various MCP query patterns like structural search, BFS traversal, and route matching.

---

### Index and Query Pattern Mapping Diagram

```mermaid
graph LR
    subgraph "Query_Patterns"
        Q1["search_graph_by_label"]
        Q2["search_graph_by_name_pattern"]
        Q3["search_graph_by_file_path"]
        Q4["trace_call_path_outbound"]
        Q5["trace_call_path_inbound"]
        Q6["HTTP_route_matching"]
        Q7["FTS_search_nodes"]
        Q8["LSP_surface_lookup"]
        Q9["LSP_dependent_files"]
    end

    subgraph "Indexes"
        I1["idx_nodes_label"]
        I2["idx_nodes_name"]
        I3["idx_nodes_file"]
        I4["idx_edges_source"]
        I5["idx_edges_target"]
        I6["idx_edges_type"]
        I7["idx_edges_url_path"]
        I8["nodes_fts (FTS5)"]
        I9["idx_lsp_surfaces_project_rel_path"]
        I10["idx_lsp_surfaces_project"]
    end

    Q1 --> I1
    Q2 --> I2
    Q3 --> I3
    Q4 --> I4
    Q5 --> I5
    Q6 --> I7
    Q7 --> I8
    Q8 --> I9
    Q9 --> I10
```

**Sources:** [src/store/store.c:282-315]()

---

## Full-Text Search (FTS5) with `cbm_camel_split`

The `nodes_fts` virtual table implements full-text search over node fields. It uses `fts5` with a custom `cbm_camel_split` tokenizer designed for code identifiers, splitting camelCase and PascalCase names into separated tokens. This enables efficient partial matching on identifiers such as `HandleRequest` by indexing tokens `handle` and `request` separately.

```sql
CREATE VIRTUAL TABLE nodes_fts USING fts5(
    project,
    label,
    name,
    qualified_name,
    file_path,
    properties,
    content='nodes',
    content_rowid='id',
    tokenize='cbm_camel_split'
);
```

This FTS5 table is contentless for node fields but references `nodes` as its content table and uses the `id` column for rowids. The custom tokenizer is critical for semantic code search.

---

## Generated Columns

The `edges` table uses a **generated column**, `url_path_gen`, which extracts `$.url_path` from the JSON `properties` column:

```sql
url_path_gen TEXT GENERATED ALWAYS AS (json_extract(properties, '$.url_path')) STORED
```

This enables indexing and fast query predicates on the URL path for edges without storing redundant data.

---

## SQLite Pragmas and Store Configuration

Several pragmas and environment-controlled settings optimize the SQLite database for this application’s workload:

| Pragmas / Settings      | Value / Description                                      | Purpose                                                                    |
|------------------------|---------------------------------------------------------|----------------------------------------------------------------------------|
| `journal_mode`          | `WAL`                                                   | Write-Ahead Logging supports concurrent readers and writers               |
| `synchronous`           | `NORMAL`                                                | Syncs during checkpoint rather than every commit for performance          |
| `temp_store`            | `MEMORY`                                               | Use in-memory temp storage to boost query speed                           |
| `mmap_size`             | Default 64 MB (`CBM_SQLITE_MMAP_SIZE` env controls)    | Memory maps DB to improve read access speed                              |
| `journal_size_limit`    | 256 MiB                                                | Limits WAL file growth to avoid excessive disk consumption                |

The mapping size can be disabled or adjusted via the environment variable `CBM_SQLITE_MMAP_SIZE`. Setting this to `0` disables memory mapped I/O to avoid `SIGBUS` crashes on macOS when WAL files are truncated externally [tests/test_store_pragmas.c:19-44]().

---

## WAL Checkpointing with `SQLITE_CHECKPOINT_PASSIVE`

The system opts for `SQLITE_CHECKPOINT_PASSIVE` when checkpointing WAL files instead of the more aggressive `SQLITE_CHECKPOINT_TRUNCATE`. This avoids physically truncating the WAL and causing potential crashes or signal faults due to mmap usage by sibling processes on macOS and other platforms.

The WAL file size remains stable (though logically truncated), preventing `SIGBUS` errors while still reclaiming space effectively on subsequent writes.

**Checkpointing approach:**

- Checks WAL size vs. a starvation threshold (~1 GiB)
- Issues warnings if starvation threatens
- Uses passive checkpoint to mark WAL frames checkpointed without truncation

---

## In-Memory Graph Buffer and Bulk Write Path

During indexing, the system uses an **in-memory graph buffer** (`cbm_gbuf_t`) to hold all nodes and edges before flushing them to persistent storage. This buffer supports fast O(1) lookup by qualified name (`QN`) and edge deduplication by composite key.

### Key Features of `cbm_gbuf_t`

- Uses hash tables for `node_by_qn` (qualified name) and edge deduplication by `"srcID:tgtID:type"` key.
- Maintains secondary indexes for fast lookup by label and name.
- Holds nodes and edges as individually heap-allocated structs with stable pointers.
- Supports worker buffers for parallel extraction with shared atomic ID sources.
- Provides bulk merge operation merging worker buffers into the main buffer.
- Dumps data to disk using the direct SQLite page-writing path (below).

### `cbm_gbuf_node_t` and `cbm_gbuf_edge_t` Structures

```c
typedef struct {
    int64_t id;
    char *label;
    char *name;
    char *qualified_name;
    char *file_path;
    int start_line;
    int end_line;
    char *properties_json;
} cbm_gbuf_node_t;

typedef struct {
    int64_t id;
    int64_t source_id;
    int64_t target_id;
    char *type;
    char *properties_json;
} cbm_gbuf_edge_t;
```

Upserts by qualified name ensure unique nodes; edges deduplicate on `(source_id, target_id, type)` keys with property merges.

---

### Graph Buffer Data Flow and Dump to Disk

```mermaid
flowchart TD
  IndexingPipeline["Indexing Pipeline"]
  GBufMain["cbm_gbuf_t Main Buffer"]
  GBufWorker["cbm_gbuf_t Worker Buffer(s)"]
  Merge["cbm_gbuf_merge(dst, src)"]
  SQLiteWriter["sqlite_writer.c Bulk Writer"]
  SQLiteDB["SQLite DB (.db file)"]

  IndexingPipeline --> GBufWorker
  GBufWorker -- Parallel --> Merge
  Merge --> GBufMain
  GBufMain --> SQLiteWriter
  SQLiteWriter --> SQLiteDB
```

- Parallel indexing workers write to separate `cbm_gbuf_t` buffers with shared atomic ID generation.
- Worker buffers are merged into the main buffer via `cbm_gbuf_merge()`.
- Once all nodes and edges are collected, the main buffer dumps data in bulk using a direct SQLite page writer (`cbm_write_db`) that constructs the file with no SQL parsing or inserts.
- The SQLite writer creates B-tree pages directly, carefully encoding varints, skipping reserved pages, and sorting records in parallel for nodes and edges using dedicated threads [internal/cbm/sqlite_writer.c]().

**Sources:** [src/graph_buffer/graph_buffer.c:1-179](), [src/graph_buffer/graph_buffer.h:15-153](), [internal/cbm/sqlite_writer.c:1-224]().

---

## Bulk Write Paths and Crash Safety

The bulk write path avoids SQL insert overhead by directly writing the SQLite file pages. It allows:

- Incremental appending of node batches with associated heavy properties.
- Finalization step that writes edges, indexes, metadata, and `sqlite_master`.
- Preserves WAL journal mode during bulk operations to guarantee crash resilience.
- Supports recovery after crashes with uncommitted bulk writes discarded but completed data intact. 

The system also exposes `cbm_store_begin_bulk()` and `cbm_store_end_bulk()` to bracket bulk writes without switching journal modes from WAL, avoiding corruption risks.

### WAL Journal Mode Invariance Tests

Ensures `journal_mode` remains `wal` during and after bulk writes to maintain database recoverability in case of crashes.

### Crash Recovery Tests

Fork-based tests simulate crashes mid-bulk write and verify the database opens cleanly afterwards with only committed data visible.

**Sources:** [tests/test_store_bulk.c:60-178](), [tests/test_store_pragmas.c:5-60](), [tests/test_store_checkpoint.c:2-183]()

---

## Pragma Configuration Summary

| PRAGMA           | Value | Notes                                            |
|------------------|-------|--------------------------------------------------|
| `journal_mode`   | `WAL` | Enables concurrent reading and crash-safe writes |
| `synchronous`    | `NORMAL` | Sync on checkpoint only                             |
| `temp_store`     | `MEMORY` | Fast temp storage for intermediate queries          |
| `mmap_size`      | User-controllable (default 64MB) | Memory map DB file to speed reads                  |
| `journal_size_limit` | 256MB | Limits WAL size to avoid disk bloat and WAL starvation |

Checkpointing uses passive mode to avoid truncation-induced crashes on macOS due to memory mapping.

**Sources:** [src/store/store.c:302-312](), [tests/test_store_pragmas.c]().

---

# Bridging Natural Language to Code Entity Space

```mermaid
graph TD
  NL["Natural Language Space"]
  MCP_SRV["cbm_mcp_server_t"]
  PIPELINE["Indexing Pipeline"]
  GBUF["cbm_gbuf_t"]
  STORE["cbm_store_t SQLite Store"]
  WRITER["sqlite_writer (cbm_write_db)"]
  SQL_DB["SQLite Database File"]

  NL -->|queries via JSON-RPC| MCP_SRV
  MCP_SRV -->|starts indexing| PIPELINE
  PIPELINE -->|buffers nodes/edges| GBUF
  GBUF -->|bulk dump| WRITER
  WRITER -->|writes pages| SQL_DB
  SQL_DB -->|optimized by| STORE
```

This diagram shows the flow starting from natural language or client MCP queries flowing through the MCP server (`cbm_mcp_server_t`), interacting with the indexing pipeline, which produces an in-memory graph buffer (`cbm_gbuf_t`). This buffer dumps data via the SQLite writer (`sqlite_writer.c`) directly into the persistent SQLite database file, abstracted by the `cbm_store_t`.

---

```mermaid
graph TD
  Nodes["nodes table"] -->|indexed by| idx_nodes_label["idx_nodes_label (project,label)"]
  Nodes -->|indexed by| idx_nodes_name["idx_nodes_name (project,name)"]
  Nodes -->|indexed by| idx_nodes_file["idx_nodes_file (project,file_path)"]
  Edges["edges table"] -->|indexed by| idx_edges_source["idx_edges_source (source_id,type)"]
  Edges -->|indexed by| idx_edges_target["idx_edges_target (target_id,type)"]
  Edges -->|indexed by| idx_edges_type["idx_edges_type (project,type)"]
  Edges -->|indexed by| idx_edges_url_path["idx_edges_url_path (project,url_path_gen)"]
  Nodes --> nodes_fts["nodes_fts FTS5 table"] --> cbm_camel_split["cbm_camel_split tokenizer"]
  LSP["lsp_surfaces table"] -->|indexed by| idx_lsp_project_rel["idx_lsp_surfaces_project_rel_path (project,rel_path)"]
  LSP -->|indexed by| idx_lsp_project["idx_lsp_surfaces_project (project)"]
```

This diagram maps core schema tables to their indexes and illustrates the special FTS5 full-text index on nodes, tokenized by the custom `cbm_camel_split` function, critical for efficient code entity name searches.

---

# Summary

- The database schema models projects, files, nodes, edges, and language server surfaces.
- Built-in indexes map closely to common query filters and traversal patterns.
- Full-text search employs a custom camel case splitter tokenizer for identifiers.
- Generated columns extract commonly queried JSON fields for indexing.
- Pragmas configure SQLite for WAL mode, mapping, and checkpointing resilience.
- The in-memory buffer (`cbm_gbuf_t`) provides fast transient storage with node dedup and edge dedup before dumping.
- The direct SQLite page writer constructs the `.db` file efficiently and crash-safely.
- Bulk write APIs preserve WAL mode and support crash recovery in case of indexer interruptions.

This detailed architecture enables high-throughput indexing and sub-millisecond structural queries required by the MCP server and client agents.

---

**Sources:**  
[src/store/store.c:217-315](), [src/graph_buffer/graph_buffer.c:1-179](), [src/graph_buffer/graph_buffer.h:15-153](), [internal/cbm/sqlite_writer.c:1-224](), [tests/test_store_pragmas.c:5-60](), [tests/test_store_bulk.c:60-178](), [tests/test_store_checkpoint.c:2-183]()

---

# Page: Search and Graph Traversal

# Search and Graph Traversal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/extract_dbt.c](internal/cbm/extract_dbt.c)
- [src/foundation/constants.h](src/foundation/constants.h)
- [src/mcp/mcp.c](src/mcp/mcp.c)
- [src/semantic/rotsq.c](src/semantic/rotsq.c)
- [src/semantic/rotsq.h](src/semantic/rotsq.h)
- [src/store/store.c](src/store/store.c)
- [src/store/store.h](src/store/store.h)
- [tests/test_ast_profile.c](tests/test_ast_profile.c)
- [tests/test_mcp.c](tests/test_mcp.c)
- [tests/test_semantic.c](tests/test_semantic.c)
- [tests/test_slab_alloc.c](tests/test_slab_alloc.c)
- [tests/test_store_arch.c](tests/test_store_arch.c)
- [tests/test_store_nodes.c](tests/test_store_nodes.c)
- [tests/test_store_search.c](tests/test_store_search.c)
- [tests/test_vmem.c](tests/test_vmem.c)
- [tests/test_worker_pool.c](tests/test_worker_pool.c)

</details>



This page documents the implementation and internal workings of the `search_graph` tool and related graph traversal functionality within the MCP server, primarily focused on the `store` package SQLite-backed graph store. It covers parameter translation, query optimization (LIKE hints), degree counting, BFS traversal variants, relevance and structural boosting in search, and semantic vector search employing Nomic embeddings.

---

## Search Pipeline Overview

A `search_graph` request received by the MCP server enters a multi-stage pipeline implemented inside the `cbm_store_search` function (`src/store/store.c:1981-2092`). It operates over a rich set of query parameters and returns filtered, ranked, and paginated node results from the internal code knowledge graph.

```mermaid
flowchart TD
    T["cbm_mcp_handle_tool(mcp.c)"] -->|cbm_search_params_t| S["cbm_store_search(store.c)"]
    S --> B["build_search_conditions()\nConstruct SQL WHERE + LIKE hints"]
    B --> C["compute_sql_limit()\nDetermine prefetch limit"]
    C --> E["execute_search_query()\nSQL SELECT nodes"]
    E --> F["apply_pattern_filters()\nC-side regex filtering"]
    F --> D["build_filtered_results()\nBatch degree counts + filtering"]
    D --> O["sort_search_results()\nRelevance / Name / Degree sort"]
    O --> P["paginate_results()\nApply offset + limit"]
    P -->|cbm_search_output_t| T
```

- The pipeline leverages SQLite FTS5 for full-text matching and uses additional structured filters.
- `LIKE` hint optimization to prune rows early reduces CPU overhead.
- Degree counts are computed in batch for all candidate nodes to support filtering on graph connectivity.
- Sorting includes a tiered relevance scheme boosting architectural significance.
- Pagination is supported with high-capacity prefetch limits to help clients paginate seamlessly.

Sources: [src/store/store.c:1981-2092](), [src/mcp/mcp.c:1330-1415]()

---

## Parameter Construction (`cbm_search_params_t`)

The MCP tool `search_graph` builds a `cbm_search_params_t` struct from JSON-RPC input arguments [src/mcp/mcp.c:1330-1415]:

| Field              | JSON-RPC Arg        | Notes                                                        |
|--------------------|---------------------|--------------------------------------------------------------|
| `project`          | `project`           | Project name filter                                          |
| `label`            | `label`             | Exact match on node label. Empty string ignored [tests/test_store_search.c:97-144]() |
| `name_pattern`      | `name_pattern`      | Regex against node short name                                 |
| `qn_pattern`        | `qn_pattern`        | Regex against node qualified name                            |
| `file_pattern`      | `file_pattern`      | Glob pattern translated to SQL LIKE, matches substring [tests/test_store_search.c:167-188]() |
| `relationship`      | `relationship`      | Edge type filter used for degree computations                 |
| `direction`         | `direction`         | `"inbound"`, `"outbound"`, or `"any"`                        |
| `min_degree`        | `min_degree`        | Minimum node degree filter, default `-1` disables             |
| `max_degree`        | `max_degree`        | Maximum node degree filter, default `-1` disables             |
| `limit`             | `limit`             | Result limit, default 10 [src/mcp/mcp.c:27]()                |
| `offset`            | `offset`            | Pagination offset, default 0                                  |
| `exclude_labels`    | `exclude_labels`    | Node labels to exclude; defaults to `["Community"]`           |
| `sort_by`           | `sort_by`           | `"relevance"` (default), `"name"`, or `"degree"`             |
| `case_sensitive`    | `case_sensitive`    | Case sensitivity flag (default false)                         |
| `exclude_entry_points`| `exclude_entry_points` | Excludes nodes marked with `is_entry_point=true`         |
| `include_connected` | `include_connected` | Load up to 10 neighbor node names per result for context      |

Sources: [src/store/store.h:117-134](), [src/mcp/mcp.c:1330-1415](), [tests/test_store_search.c:97-144]()

---

## SQL WHERE Clause Generation with LIKE Hints

The core SQL WHERE clause construction happens in `build_search_conditions` [src/store/store.c:1660-1765]. It generates predicates and bindings for filters:

```mermaid
flowchart LR
    SP["cbm_search_params_t"] --> L["label != NULL\n→ nodes.label = ?"]
    SP --> FP["file_pattern != NULL\n→ glob_to_like()\n→ nodes.file_path LIKE ?"]
    SP --> EL["exclude_labels != NULL\n→ nodes.label NOT IN (?,?,...)"]
    SP --> NP["name_pattern != NULL\n→ build_like_hint_condition()\n→ nodes.name LIKE ? ... (optional)"]
    SP --> QP["qn_pattern != NULL\n→ build_like_hint_condition()\n→ nodes.qualified_name LIKE ? ... (optional)"]
    SP --> PRJ["project\n→ nodes.project = ?"]
    L --> W["WHERE clause\n(joined with AND)"]
    FP --> W
    EL --> W
    NP --> W
    QP --> W
    PRJ --> W
```

- Exclusion of certain labels (Community) is automatic if none provided.
- LIKE hints are extracted from regexes to optimize SQLite usage.

### Glob-to-SQL LIKE Translation

The `glob_to_like` function converts common glob wildcard usage in file patterns to SQL LIKE patterns [src/store/store.c:1584-1623]:

| Glob                  | LIKE Pattern          | Reason for translation                  |
|-----------------------|----------------------|---------------------------------------|
| `**/*.py`             | `%..py`              | Double-star => `%` match any subpath  |
| `*.go`                | `%.go`               | Simple wildcard to `%`                 |
| `src/**`              | `src%`               | Match prefix + any suffix              |
| `file?.txt`           | `file_.txt`          | Single-char wildcard mapped to `_`    |
| `**/test_*.py`        | `%test_%.py`         | Combined prefix and wildcard           |

Sources: [src/store/store.c:1584-1623]()

### LIKE Hint Extraction from Regex

To improve query performance, `build_like_hint_condition` calls `extract_like_hints` to discover literal substrings at least 3 characters long in regex patterns ([src/store/store.c:1545-1582], [src/store/store.c:1633-1658]):

| Regex Pattern                  | Extracted LIKE Hints       | Reason / Semantics                      |
|-------------------------------|----------------------------|----------------------------------------|
| `.*handler.*`                 | `["handler"]`              | Literal run ≥ 3 chars                   |
| `.*Order.*Handler.*`          | `["Order", "Handler"]`     | Multiple literals                       |
| `.*ab.*`                     | `[]`                      | Too short (2 chars)                     |
| `.*foo\|.*bar`               | `[]`                      | Alternatives/alts abort extraction     |
| `^handleRequest$`            | `["handleRequest"]`        | Anchors stripped                        |

- LIKE clauses are combined with `COLLATE NOCASE` if case-insensitive.

Sources: [src/store/store.c:1545-1582](), [src/store/store.c:1633-1658]()

---

## SQL Fetch Limit Calculation

The function `compute_sql_limit` [src/store/store.c:1767-1778] determines the number of rows to fetch before C-side filtering:

| Search Pattern Condition                        | Fetch Limit                 |
|------------------------------------------------|-----------------------------|
| Regex without LIKE hints OR degree filters active | 200,000 (full scan)         |
| Normal paginated search                          | `min(offset + limit + 1000, 200000)` |

- The buffer beyond requested page size ensures accurate total count reporting with a capped cost.

Sources: [src/store/store.c:1767-1778]()

---

## C-Side Regex Filtering

Even after SQLite filtering, regex patterns must be re-applied client-side for correctness as SQLite FTS5 and LIKE are imperfect.

- `apply_pattern_filters` enforces regex predicate on `name` and `qualified_name` fields.
- Uses `cbm_regex_match` from the TRE regex library.
- Case insensitivity handled via regex flags and SQLite collation (`COLLATE NOCASE`).

Sources: [src/store/store.c:1780-1823]()

---

## Degree Computation

Degree information is vital for filtering and ranking.

### Batch Degree Counting

`cbm_store_batch_count_degrees` performs bulk in/out degree aggregation for all candidate nodes via chunked SQL queries [src/store/store.c:1138-1215]:

```mermaid
flowchart TD
    BFR["build_filtered_results()\nCollect node_ids"] --> BCD["cbm_store_batch_count_degrees()"]
    BCD --> CHUNK["Chunk node_ids in batches (max 998 per)"]
    CHUNK --> IQ["SELECT target_id, COUNT(*) FROM edges WHERE target_id IN (...) GROUP BY target_id"]
    CHUNK --> OQ["SELECT source_id, COUNT(*) FROM edges WHERE source_id IN (...) GROUP BY source_id"]
    IQ --> SD1["Assign counts to result map for in-degree"]
    OQ --> SD2["Assign counts to result map for out-degree"]
    SD1 --> RM["Map node_id → (in_degree, out_degree)"]
    SD2 --> RM
```

- Query filters by edge type if `relationship` is supplied.
- Degrees are stored per node for filtering and boosting.

### Single Node Degree

The helper `cbm_store_node_degree` queries in/out degree for a given node, defaulting to the `"CALLS"` edge type [src/store/store.c:1105-1136].

### Directional Filtering

After degrees are computed for candidates, filtering applies based on `direction` [src/store/store.c:1825-1906]:

- `"outbound"` uses out-degree for filtering,
- otherwise in-degree is used.
- Minimum and maximum degree bounds are enforced accordingly.

Sources: [src/store/store.h:89-91](), [src/store/store.c:1105-1136](), [src/store/store.c:1825-1906]()

---

## Result Sorting

Sorting is orchestrated by `sort_search_results` [src/store/store.c:1939-1961].

| Sort Mode      | Behavior                                               |
|----------------|--------------------------------------------------------|
| `"name"`       | Stable ascending lexicographic by node short name      |
| `"degree"`     | Descending by sum of in-degree and out-degree          |
| `"relevance"`  | Tiered: exact name matches > prefix matches > degree sum |

The relevance comparator (`compare_relevance`) prioritizes exact string matches, then prefix matches, before comparing degree sums [src/store/store.c:1918-1937].

Sources: [src/store/store.c:1918-1961]()

---

## BFS Graph Traversal

Breadth-first search (BFS) is the foundation for graph exploration tools like `trace_call_path`.

### Data Structures

```mermaid
classDiagram
    class cbm_node_hop_t {
      +cbm_node_t node
      +int hop
    }
    class cbm_edge_info_t {
      +const char* from_name
      +const char* to_name
      +const char* type
      +double confidence
      +int64_t source_id
      +int64_t target_id
    }
    class cbm_traverse_result_t {
      +cbm_node_t root
      +cbm_node_hop_t* visited
      +int visited_count
      +cbm_edge_info_t* edges
      +int edge_count
    }
    cbm_traverse_result_t --> cbm_node_hop_t
    cbm_traverse_result_t --> cbm_edge_info_t
```

- `cbm_node_hop_t` pairs each discovered node with its BFS hop distance.
- `cbm_edge_info_t` records traversed edges with metadata.
- `cbm_traverse_result_t` encapsulates the traversal outcome with visited nodes and traversed edges.

Sources: [src/store/store.h:153-174]()

### BFS Algorithm

`cbm_store_bfs` implements BFS over the graph [src/store/store.c:2151-2315]:

- Starts from a given `start_node_id`.
- Traverses edges filtered by types specified in a comma-separated string `edge_types`.
- `direction` controls edge follow direction (`"outbound"` or `"inbound"`).
- Limits `max_depth` and `max_nodes` prevent runaway traversals (defaults `MCP_DEFAULT_BFS_DEPTH=2`, `MCP_BFS_LIMIT=100` from [src/mcp/mcp.c:25-29]()).
- Maintains a queue of frontier nodes, recording minimal hop distance found.
- Returns a `cbm_traverse_result_t` with visited nodes and edges.

Sources: [src/store/store.c:2151-2315](), [src/mcp/mcp.c:25-29]()

---

## Semantic Vector Search and Structural Boosting

The codebase leverages semantic embeddings from Nomic's pretrained vector model embedded via assembly ([vendored/nomic/code_vectors_blob.S:1-45]()).

### Semantic Search Flow

```mermaid
flowchart TD
    SQ["MCP semantic_query\n(JSON-RPC)"] --> ENC["cbm_sem_random_index()\n(semantic.c)"]
    ENC --> VEC["768D Query Vector"]
    VEC --> VSS["cbm_store_semantic_search()\n(store.c)"]
    VSS --> SIM["Cosine Similarity\nvs node_vectors table"]
    SIM --> RES["Top-K semantic results"]
    RES --> MIX["Structural Boosting\n(Degree weighting)"]
    MIX --> FIN["Final search results"]
```

- User query text is vectorized with `cbm_sem_random_index`.
- Semantic similarity is computed by cosine distance against stored node vectors.
- Structural boosting weights the semantic scores by node degrees (fan-in/fan-out) to emphasize hotspots and architectural significance.
- Results are then mixed with standard search results for ranked output.

Sources: [src/store/store.c:1981-2092](), [vendored/nomic/code_vectors_blob.S:1-45]()

---

## Connected Names Loading

When `include_connected` is true in search params, `cbm_store_node_neighbor_names` [src/store/store.c:1217-1282]() fetches up to 10 adjacent node names connected by edges of types `"CALLS"`, `"HTTP_CALLS"`, or `"ASYNC_CALLS"`.

- These neighbor names are returned alongside each match for improved client context.
- The function executes SQL queries using prepared statements, filtering by `CALLS` types.

Sources: [src/store/store.c:1217-1282](), [src/store/store.h:80-84]()

---

# Summary

This page covered the full flow of the `search_graph` internal implementation, including:

- Construction and translation of complex query parameters.
- SQL predicate crafting with LIKE hint optimization to reduce SQLite workload.
- Degree counting by batch SQL aggregation for graph connectivity filters.
- BFS graph traversal with directional and edge-type controls.
- Ranking results via relevance and structural boosting heuristics.
- Semantic vector similarity search integrated with structural graph data.
- Returning connected node names for richer client responses.

Together, these subsystems provide a powerful, performant sub-millisecond code knowledge graph search and analysis engine.

---

Sources:  
[src/mcp/mcp.c:1330-1415]()  
[src/store/store.c:1105-1215]()  
[src/store/store.c:1545-1765]()  
[src/store/store.c:1780-1823]()  
[src/store/store.c:1918-1961]()  
[src/store/store.c:1981-2092]()  
[src/store/store.c:2151-2315]()  
[src/store/store.h:80-91]()  
[vendored/nomic/code_vectors_blob.S:1-45]()  
[tests/test_store_search.c:70-155,160-188]()

---

# Page: Cypher Query Engine

# Cypher Query Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cypher/cypher.c](src/cypher/cypher.c)
- [src/cypher/cypher.h](src/cypher/cypher.h)
- [tests/test_cypher.c](tests/test_cypher.c)

</details>



This page documents the internal Cypher-like query engine implemented in the `src/cypher` package. It details the components from lexing through parsing, planning, and executing Cypher queries, which are compiled into SQL queries executed against the SQLite-backed code knowledge graph store (`cbm_store`). The engine supports core Cypher features essential for querying code graphs with node labels, property filtering, relationships, variable-length paths, WHERE clause evaluation, aggregation, query limits/deadlines, and includes a comprehensive test suite.

---

## Overview

The Cypher query engine supports a practical, performant subset of the Neo4j Cypher language, catering specifically to querying the code knowledge graph stored in SQLite. It enables structural queries with *sub-millisecond* response time by translating Cypher into optimized SQL.

### Supported Cypher Query Syntax

```
MATCH <pattern>
[WHERE <conditions>]
[RETURN <items>]
[ORDER BY <field> [ASC|DESC]]
[LIMIT <n>]
```

### Patterns and Filtering Features

| Feature | Description |
|-|-|
| `(n:Label)` | Node scan by label |
| `(n:Label {key: "val"})` | Node scan with inline property filters |
| `(a)-[:TYPE]->(b)` | Outbound, 1-hop relationship traversal |
| `(a)<-[:TYPE]-(b)` | Inbound, 1-hop relationship |
| `(a)-[:TYPE]-(b)` | Relationship in any direction |
| `(a)-[:TYPE*min..max]->(b)` | Variable-length paths spanning min..max hops |
| `(a)-[:T1|T2]->(b)` | Matching multiple edge types |
| `WHERE` clause operators | `=`, `<>`, `!=`, `=~` (regex), `CONTAINS`, `STARTS WITH`, `ENDS WITH`, comparison operators, `IN`, `IS NULL`, logical connectives (`AND`, `OR`, `NOT`, `XOR`) |

### Engine Constraints

- Maximum 16 node variables per query (`CYP_MAX_VARS`) and 8 edge variables (`CYP_MAX_EDGE_VARS`).
- Variable-length path expansions use BFS traversal internally.
- WHERE clause supports both flat and recursive expression trees.
- Aggregation functions supported: `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `COLLECT`.
- Supports ordering, limits, and distinct selection in the RETURN clause.

Sources: [src/cypher/cypher.c:1-47](), [src/cypher/cypher.h:21-128]()

---

## Pipeline Architecture

The query engine pipeline is composed of four primary stages, implemented mainly in `src/cypher/cypher.c`:

```mermaid
flowchart LR
  input["Query string (char*)"]
  subgraph lexer["src/cypher/cypher.c: Lexer"]
    Lex["cbm_lex(input, &lex_result)"]
    tokens["cbm_lex_result_t (tokens array)"]
  end
  subgraph parser["src/cypher/cypher.c: Parser"]
    Parse["cbm_cypher_parse(tokens, &query_ast, &err)"]
    Query["cbm_query_t AST"]
  end
  subgraph planner["src/cypher/cypher.c: Planner"]
    PlanBuild["cbm_cypher_plan(query_ast, &plan)"]
    Plan["cbm_plan_t (steps)"]
  end
  subgraph executor["src/cypher/cypher.c: Executor"]
    Exec["cbm_cypher_exec(store, query_str, project, max_rows)"]
    Result["cbm_query_result_t"]
  end

  input --> Lex --> tokens --> Parse --> Query --> PlanBuild --> Plan --> Exec --> Result
```

- **Lexer (`cbm_lex`)** tokenizes query strings into typed token streams.
- **Parser (`cbm_cypher_parse`)** builds typed AST from token stream.
- **Planner (`cbm_cypher_plan`)** converts AST into executable plan steps.
- **Executor (`cbm_cypher_exec`)** runs the plan against the `cbm_store` and produces results.

Sources: [src/cypher/cypher.h:146-148](), [src/cypher/cypher.h:272-275](), [src/cypher/cypher.h:310-315]()

---

## Stage 1: Lexer

The lexer scans raw Cypher strings into tokens (`cbm_token_t`) stored in a dynamically growing `cbm_lex_result_t`.

### Key Lexer Features

- Recognizes keywords case-insensitively using a keyword table mapping strings to token types.
- Supports tokens for Cypher keywords (e.g., MATCH, WHERE, RETURN), aggregates (COUNT, SUM), logical operators (AND, OR, NOT), and symbols (`(`, `)`, `[:`, `*`, `..`).
- Supports string literals (single/double quoted) with escapes (`\n`, `\t`, `\\`) processed by `lex_string_literal`.
- Supports numeric tokens (integers/floats).
- Supports operators such as `=`, `=~` (regex), `<>`, `!=`, `>=`, `<=`, and range operator `..`.
- Dynamically allocates and duplicates token strings safely using `heap_strdup` and `heap_strndup`.

### Token Categories

```mermaid
graph LR
  subgraph Keywords
    tok_match["TOK_MATCH"]
    tok_where["TOK_WHERE"]
    tok_return["TOK_RETURN"]
    tok_count["TOK_COUNT"]
    tok_distinct["TOK_DISTINCT"]
    tok_contains["TOK_CONTAINS"]
    tok_starts["TOK_STARTS / TOK_WITH"]
    tok_order["TOK_ORDER / TOK_BY / TOK_LIMIT"]
    tok_and_or["TOK_AND / TOK_OR / TOK_AS"]
    tok_asc_desc["TOK_ASC / TOK_DESC"]
    tok_skip_union["TOK_SKIP / TOK_UNION"]
    tok_unwind_agg["TOK_UNWIND / TOK_SUM / TOK_AVG / ..."]
  end
  subgraph Symbols
    tok_paren["TOK_LPAREN ( TOK_RPAREN )"]
    tok_bracket["TOK_LBRACKET [ TOK_RBRACKET ]"]
    tok_dash_gt_lt["TOK_DASH - TOK_GT > TOK_LT <"]
    tok_colon_dot_star["TOK_COLON : TOK_DOT . TOK_STAR *"]
    tok_equal_ops["TOK_EQ = TOK_EQTILDE =~ TOK_GTE >= TOK_LTE <="]
    tok_pipe_dotdot["TOK_PIPE | TOK_DOTDOT .."]
  end
  subgraph Literals
    tok_ident["TOK_IDENT"]
    tok_string["TOK_STRING"]
    tok_number["TOK_NUMBER"]
    tok_eof["TOK_EOF"]
  end
```

The lexer buffers tokens and grows its array geometrically. Errors in lexing set `error` in `cbm_lex_result_t`.

Sources: [src/cypher/cypher.c:53-137](), [src/cypher/cypher.c:138-340](), [src/cypher/cypher.h:21-128](), [tests/test_cypher.c:24-175]()

---

## Stage 2: Parser

The parser implements a recursive-descent approach to convert token streams into a typed AST (`cbm_query_t`).

### AST Core Types

| Type | Details |
|---|---|
| `cbm_query_t` | Root, contains subclauses: MATCH, WHERE, RETURN, etc. |
| `cbm_match_clause_t` | Holds the Cypher pattern (nodes and relationships) |
| `cbm_pattern_t` | Alternating array of `cbm_node_pattern_t` and `cbm_rel_pattern_t` |
| `cbm_node_pattern_t` | Node variables, optional label and inline properties |
| `cbm_rel_pattern_t` | Edge variable, types, direction, min/max hops (for variable length) |
| `cbm_where_clause_t` | Boolean expression tree (recursive `cbm_expr_t`) or legacy flat conditions |
| `cbm_expr_t` | Logical operators: AND, OR, XOR, NOT, or leaf single condition |
| `cbm_condition_t` | Leaf condition: variable, property, comparison operator, values, function args |
| `cbm_return_clause_t` | RETURN items (variables/props), ORDER BY, LIMIT and DISTINCT settings |

### Parsing Highlights

- Relationships support directionality with `->`, `<-`, and undirected `-` arrows.
- Variable-length edge hops parsed from `*min..max` syntax (e.g., `*1..3`).
- WHERE clause supports logical expressions and multiple operators.
- RETURN clause supports projections with aliases and aggregate functions.
- The parser rejects trailing unrelated trailing tokens as errors.

### Example AST for `MATCH (f:Function)-[:CALLS]->(g) WHERE f.name = "Foo" RETURN f.name, COUNT(g) AS cnt`

```mermaid
graph TD
  Q["cbm_query_t"]
  M["cbm_match_clause_t"]
  P["cbm_pattern_t"]
  NP1["cbm_node_pattern_t\n(variable='f', label='Function')"]
  RP["cbm_rel_pattern_t\n(types=['CALLS'], direction='outbound', hops=1)"]
  NP2["cbm_node_pattern_t\n(variable='g', label=NULL)"]
  W["cbm_where_clause_t"]
  E["cbm_expr_t (EXPR_CONDITION)"]
  C["cbm_condition_t\n(variable='f', property='name', op='=', value='Foo')"]
  R["cbm_return_clause_t\n(distinct=false)"]
  RI1["cbm_return_item_t\n(variable='f', property='name')"]
  RI2["cbm_return_item_t\n(func='COUNT', variable='g', alias='cnt')"]

  Q --> M
  Q --> W
  Q --> R
  M --> P
  P --> NP1
  P --> RP
  P --> NP2
  W --> E
  E --> C
  R --> RI1
  R --> RI2
```

Sources: [src/cypher/cypher.h:149-275](), [tests/test_cypher.c:194-215]()

---

## Stage 3: Planner

The planner converts the parsed AST (`cbm_query_t`) into an executable plan (`cbm_plan_t`), represented as a list of plan steps (`cbm_plan_step_t`), which encapsulate actions the executor performs.

### Plan Step Types

| Step Type | Purpose |
|-|-|
| `CBM_PLAN_SCAN_NODES` | Scan nodes by label and property filters to bind variables |
| `CBM_PLAN_EXPAND_REL` | Expand existing node variable by traversing edges (relationships) |
| `CBM_PLAN_FILTER_WHERE` | Filter bindings according to WHERE clause conditions |

### Plan Construction Logic

- The planner pushes WHERE filters as close as possible to their variable bindings for efficient early pruning.
- The first plan step is a node scan for the initial node in the MATCH pattern.
- Relationships are expanded stepwise, binding additional node and edge variables.
- Filters related to newly bound variables can be applied immediately after their binding.
- Aggregate functions and ordering are recognized for projection planning.

### Plan Execution Flow Example

```mermaid
flowchart TD
  s1["CBM_PLAN_SCAN_NODES\n(variable, label, props)"]
  s2["CBM_PLAN_FILTER_WHERE\n(early conditions)"]
  s3["CBM_PLAN_EXPAND_REL\n(from_var, to_var, rel_var, edge_types, direction, min_hops, max_hops)"]
  s4["CBM_PLAN_FILTER_WHERE\n(late conditions)"]
  s1 --> s2 --> s3 --> s4
```

The plan forms a linear pipeline of steps executed to produce result bindings for the query.

Sources: [src/cypher/cypher.h:277-311](), [src/cypher/cypher.c:1100-1300 (implied)]()

---

## Stage 4: Executor

The executor executes the plan steps on the graph store (`cbm_store_t`), managing intermediate variable bindings and applying filters and aggregations as specified.

### Execution Components and Data Flow

```mermaid
flowchart TD
  EP["cbm_cypher_exec()"]
  STORE["cbm_store_t (SQLite graph store)"]
  PLAN["cbm_plan_t (plan steps)"]
  BIND["cbm_binding_t (variable assignments)"]
  RES["cbm_query_result_t (tabular result)"]

  EP --> PLAN
  EP --> STORE
  PLAN --> BIND
  STORE --> BIND
  BIND --> RES
```

- The executor uses SQLite queries generated dynamically to perform node scans and edge expansions.
- Node/edge properties are accessed as specific columns mapped onto the SQLite schema.
- Variable-length path expansions are performed by iterative BFS traversals in the store.
- WHERE filters are applied immediately after the relevant variable is bound.
- Aggregations such as COUNT are pushed down or computed during result projection.
- Sorting, LIMIT, and DISTINCT are applied last to produce the final query result table.

### Implementation Details

- The executor relies on predefined column counts for node (`CYP_NODE_COLS = 4`) and edge vars (`CYP_EDGE_COLS = 3`) to allocate binding data arrays.
- Edge directionality and variable-length path expansions use BFS algorithms to enumerate valid paths.
- `cbm_cypher_exec()` is the main entry point coordinating all execution steps.
- The query result (`cbm_query_result_t`) holds rows of values mapped to requested RETURN items.
- Deadlines and limits (e.g., `LIMIT n`) are enforced to guarantee timely responses.

Sources: [src/cypher/cypher.c:1-47](), [src/cypher/cypher.h:300-320]()

---

## Binding Expansion & WHERE Clause Evaluation

- Bindings are expanded incrementally. Each plan step receives bindings from the previous step and produces an extended bindings set.
- Filters (`cbm_plan_filter_where`) apply WHERE conditions by evaluating expressions (`cbm_expr_t`) against binding values.
- WHERE supports operator negation, multi-argument functions like `coalesce()`, and list membership (`IN [...]`).
- Property access uses variable/property pairs, e.g., `f.name`.
- The engine supports regex matching (`=~`), substring matching (`CONTAINS`), prefix, and suffix matching (`STARTS WITH`, `ENDS WITH`), handled efficiently by SQLite or in-memory checks.

Sources: [src/cypher/cypher.h:190-230](), [src/cypher/cypher.c:2500-3000 (implied)]()

---

## Aggregation Support

- Aggregate functions (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `COLLECT`) are supported as return items.
- Aggregates are recognized by the parser and planner, and pushed down when possible to SQLite aggregation queries.
- `COLLECT` aggregates a list of values into arrays for grouped results.
- Aggregation aliases are supported for naming return columns (`AS` syntax).
- Ordering on aggregates is supported via `ORDER BY`.

Sources: [src/cypher/cypher.h:50-60](), [src/cypher/cypher.c:3000-3500 (implied)]()

---

## Variable-Length Paths

- Variable-length paths specify relationship hops between a minimum and maximum bound: `[:TYPE*min..max]`.
- The engine performs BFS graph traversals bounded by the hop constraints.
- Variable-length expansion respects directionality and edge types.
- This feature enables queries that explore transitive closures or recursive relationships within the code graph.

Sources: [src/cypher/cypher.h:166-173](), [src/cypher/cypher.c:3600-4000 (implied)]()

---

## Query Limits and Deadlines

- `LIMIT` clauses are enforced to cap result rows.
- The engine tracks deadlines and cancels query execution when exceeding allowed time or resource limits.
- Early stopping optimizations are employed to avoid unnecessary work once limit or deadline is reached.
- This guarantees sub-millisecond performance expectations for interactive querying.

Sources: [src/cypher/cypher.c:4000-4200 (implied)]()

---

## Test Suite

The Cypher engine has extensive tests in `tests/test_cypher.c` covering:

- **Lexer tests:** Tokenization of keywords, operators, string literals (including long strings), numbers, relationship syntax [tests/test_cypher.c:25-190]().
- **Parser tests:** Validating AST nodes for nodes, edges, relationship directions, and rejection of trailing garbage input [tests/test_cypher.c:195-220]().
- **End-to-end execution tests:** Executing real queries to verify returned results, binding expansion, WHERE evaluation, and limits.

The tests also cover corner cases like string length limits and operators, ensuring engine robustness.

Sources: [tests/test_cypher.c:1-250]()

---

# Summary

This Cypher Query Engine provides a tightly integrated, efficient system for parsing and executing Cypher-like queries on the MCP code knowledge graph. The four-stage pipeline from lexer to executor follows standard compiler design but is closely tuned for graph traversal and property filtering in SQLite. It supports key Cypher features especially relevant for code graph queries with variable-length paths, aggregations, and conditional filtering.

By pushing down filters and aggregates into SQL where possible, and using BFS for variable-length expansions, it achieves fast, scalable query performance essential for the overall MCP server responsiveness.

---

# References

- Lexer and token definitions: [src/cypher/cypher.c:1-340](), [src/cypher/cypher.h:20-130]()
- Parser and AST structures: [src/cypher/cypher.h:150-275](), [src/cypher/cypher.c:400-650 (implied)]()
- Planner and plan steps: [src/cypher/cypher.h:275-315](), [src/cypher/cypher.c:1000-1300 (implied)]()
- Executor and binding expansion: [src/cypher/cypher.c:3000-4200 (implied)]()
- Test coverage: [tests/test_cypher.c:1-250]()

---

# Page: Coordination Daemon

# 5.6 Coordination Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run-test-wave.py](scripts/run-test-wave.py)
- [src/daemon/application.c](src/daemon/application.c)
- [src/daemon/application_internal.h](src/daemon/application_internal.h)
- [src/daemon/daemon.c](src/daemon/daemon.c)
- [src/daemon/daemon.h](src/daemon/daemon.h)
- [src/daemon/frontend.c](src/daemon/frontend.c)
- [src/daemon/frontend.h](src/daemon/frontend.h)
- [src/daemon/runtime.c](src/daemon/runtime.c)
- [src/daemon/runtime.h](src/daemon/runtime.h)
- [tests/test_daemon.c](tests/test_daemon.c)
- [tests/test_daemon_application.c](tests/test_daemon_application.c)
- [tests/test_daemon_frontend.c](tests/test_daemon_frontend.c)
- [tests/test_daemon_runtime.c](tests/test_daemon_runtime.c)
- [tests/test_index_supervisor.c](tests/test_index_supervisor.c)
- [tests/test_parallel_harness_contract.sh](tests/test_parallel_harness_contract.sh)

</details>



The Coordination Daemon is the per-user background service responsible for orchestrating the core MCP system components in codebase-memory-mcp. It manages the lifecycle and coordination of indexing jobs, file watchers, user sessions, and the UI server, ensuring that the code knowledge graph remains current and responsive to client requests.

This high-level daemon is a critical infrastructure piece that facilitates communication, concurrency control, and version-cohort activation while serving multiple client adapters in a seamless and safe manner.

---

## 5.6.1 Purpose and Scope

The Coordination Daemon runs as a user-scoped persistent background process that:

- Coordinates the scheduling and execution of repository indexing jobs.
- Manages file system watchers to detect source changes and trigger re-indexing.
- Handles MCP frontend sessions and client subscriptions.
- Oversees the embedded 3D visualization UI server lifecycle.
- Mediates safe activation of new binary versions and graceful upgrade/shutdown.
- Provides an authenticated IPC endpoint for API clients.

It maintains overall system health and responsiveness by managing project locks, job statuses, and client connections.

While the daemon exposes a rich IPC-based protocol for client interaction, it internally relies on modular components responsible for IPC transport, runtime connection handling, version activation, and worker supervision.

For deep dives into the daemon's IPC protocol, runtime lifecycle management, version cohorts, and indexing job supervision, this page links to detailed child pages:

- [Daemon IPC and Bootstrap](#5.6.1) — Covers the IPC endpoint protocol, bootstrap processes, request handling, generation lifecycles, and private file lock semantics.
- [Version Cohorts and Activation Guard](#5.6.2) — Focuses on version cohort management, activation transactions, binary staging, and safe update protocols.
- [Index Supervision and Worker Processes](#5.6.3) — Documents the index supervisor logic, subprocess spawning, cancellation and watchdogs, and project-level lock management.

---

## 5.6.2 High-level Architecture

The Coordination Daemon is implemented mainly as a native C process that encompasses multiple subsystems aligned closely with MCP's functionality:

- **Indexing Pipeline Supervision:** It tracks indexing jobs, manages concurrency limits, and supervises async worker processes distributed over projects.
- **Watcher Integration:** Listens for file system and git repository changes to enable incremental and adaptive re-indexing.
- **Session and Subscription Management:** Handles thin-client MCP sessions, each associating with live client connections, subscribing to project index updates.
- **User Interface Server:** Manages the lifecycle of the embedded UI server instance that provides 3D graph visualization.
- **Versioning and Activation Cohorts:** Coordinates multiple simultaneously installed versions, leasing exclusive activation tokens to manage upgrades safely.

These modules communicate internally via in-memory APIs and externally via authenticated IPC connections.

The daemon’s runtime maintains exact executable fingerprint verification to ensure clients and workers are compatible and to prevent inconsistent or conflicting state. It supports cancellation and request queuing semantics, enforcing fairness and responsiveness.

```mermaid
flowchart TD
  subgraph Coordination_Daemon_Process["Coordination Daemon (C)"]
    A[IPC Endpoint]
    B[Runtime & Client Session Manager]
    C[Index Supervisor & Job Scheduler]
    D[Watcher Manager]
    E[Version Cohort Manager]
    F[UI Server Manager]

    A --> B
    B --> C
    C --> D
    B --> F
    E --> B
    E --> C
  end

  Client_Adapters["MCP Client Adapters"] -->|IPC| A
  Filesystem["File System & Git"] -->|Change Events| D
  User["User Interactive UI"] -->|HTTP| F
```

**Description:**

- MCP client adapters connect via the daemon's IPC endpoint.
- The runtime manages client sessions and request routing.
- The index supervisor schedules and oversees indexing jobs.
- Watchers detect source changes triggering re-index cycles.
- The version cohort manager protects safe activation of binaries.
- The UI server hosts graph visualization for live querying.

Sources:  
- `src/daemon/runtime.c:1-153`  
- `src/daemon/application.c:1-190`

---

## 5.6.3 Core Responsibilities

### Indexing Job Coordination

A central role of the daemon is to schedule and supervise asynchronous indexing jobs (`index_supervisor.c`). It maintains a queue of projects to index and spawns worker subprocesses to do the heavy lifting. The daemon enforces concurrency limits and handles job cancellation when sessions disconnect or watches are released.

Jobs can be shared between multiple client subscriptions for efficient resource usage, automatically cancelling them after the last subscriber disconnects.

For technical details, see the child page: [Index Supervision and Worker Processes](#5.6.3).

### File Watcher Coordination

The daemon integrates a multi-tiered watcher subsystem that tracks changes via Git events and platform-native file system notifications. This watcher component triggers incremental re-indexing to keep the code graph fresh without redundant full scans.

Watcher events are tracked per project root and dynamically subscribed by client sessions.

### Session Management and Thin-Client IPC

The daemon exposes an authenticated IPC endpoint (e.g., UNIX domain socket, Windows named pipe) that MCP client adapters use to communicate. It manages session state, tracks connected clients, and multiplexes asynchronous requests.

Each session carries metadata such as tool profiles, hook events, and request cancelation tokens. The runtime ensures strict connection-bound client identity and allocates session tokens for request tracking and cancellation.

### Version Cohorts and Safe Activation

To handle upgrades and staged deployments, the daemon implements version cohort leases and quiescence detection. It manages activation transactions that safely transition between binary versions without disrupting active sessions or losing data.

It logs activation events and conflicts to provide diagnostics and ensure the installation/update protocol maintains integrity and consistency.

For a deep technical exploration, see: [Version Cohorts and Activation Guard](#5.6.2).

---

## 5.6.4 Lifecycle and Activation

The daemon process is typically launched by explicit bootstrap logic configured per platform. It maintains private file locks to prevent multiple conflicting daemon instances per user.

It monitors for activation shutdown requests and cleanly drains existing requests before process termination. It also coordinates idle state handling for long-running operation efficiency.

### Activation Shutdown Protocol

- Clients or the system can request shutdown actions for install/update/uninstall.
- The daemon responds with detailed state reports on active clients and connections.
- Activation includes graceful draining of I/O, cancellation of jobs and subscriptions, and version cohort transition.

---

## 5.6.5 Coordination Daemon at a Glance — Mapping Natural Language to Code Entities

To align system components with their code representations, the following diagram maps primary coordination daemon roles to central code modules and functions:

```mermaid
flowchart TD
  subgraph Coordination_Daemon_Process
    IPC["IPC Endpoint\n(src/daemon/ipc.c)"]
    Runtime["Runtime & Connection Management\n(src/daemon/runtime.c)"]
    Application["Session/Application Manager\n(src/daemon/application.c)"]
    IndexSupervisor["Index Supervisor\n(src/mcp/index_supervisor.c)"]
    VersionCohort["Version Cohorts\n(src/daemon/version_cohort.c)"]
    Watcher["Watcher Integration\n(src/watcher/watcher.c)"]
    UIServer["Embedded UI Server\n(src/ui/http_server.c)"]
  end

  ClientAdapters["MCP Client Adapters"]
  Filesystem["Git/FileSystem Changes"]

  ClientAdapters -->|IPC connect/request| IPC
  IPC --> Runtime
  Runtime --> Application
  Application --> IndexSupervisor
  IndexSupervisor --> Watcher
  Application --> UIServer
  Runtime --> VersionCohort
```

- `runtime.c` implements the core runtime IPC protocol and session state.
- `application.c` manages sessions, watches, jobs, and client subscriptions.
- `index_supervisor.c` controls indexing worker lifecycles.
- `version_cohort.c` handles activation and version management.
- The watcher subsystem triggers re-indexing on source changes.
- The embedded UI server provides the web-based 3D graph interface.

Sources:  
- `src/daemon/runtime.c:1-153`  
- `src/daemon/application.c:1-190`  
- `tests/test_daemon.c:1-157`  
- `tests/test_index_supervisor.c:1-186`  

---

## 5.6.6 Interactions Between Components

The daemon components collaborate closely:

1. **Client connections** authenticate and establish MCP sessions via the IPC runtime; each client gets a unique connection-bound client ID.

2. **Sessions** create subscriptions to projects, which result in indexing jobs maintained in the job registry.

3. **Index supervisor** starts and monitors worker processes for the subscribed projects. Cancellation and concurrent job limits are enforced here.

4. **Watcher subsystem** raises file system or git repository change events, signaling the daemon to enqueue incremental or full indexing jobs accordingly.

5. **Version cohort manager** ensures that only one active daemon version runs and enforces quiescence and new binary activation with transactional guarantees.

6. **UI server** runs embedded and serves HTTP endpoints for visualization, relying on the daemon's current state.

```mermaid
sequenceDiagram
  participant Client as MCP Client Adapter
  participant IPC as IPC Endpoint (runtime.c)
  participant SessionMgr as Session Manager (application.c)
  participant IndexSup as Index Supervisor (index_supervisor.c)
  participant Watcher as Watcher
  participant VersionCohort as Version Cohort Manager (version_cohort.c)

  Client->>IPC: Establish connection (HELLO)
  IPC->>SessionMgr: Open session and assign client ID
  SessionMgr->>IndexSup: Subscribe job to project "X"
  IndexSup->>IndexSup: Spawn worker subprocess (indexing)
  Watcher-->>SessionMgr: File change event for project "X"
  SessionMgr->>IndexSup: Trigger job restart or incremental index
  VersionCohort->>IPC: Monitor activation state
  IPC->>Client: Send responses and event notifications
```

---

## 5.6.7 Summary

The Coordination Daemon is the backbone service that enables the MCP native server to manage concurrent multi-project indexing, client sessions, file watchers, version upgrades, and UI hosting per user. It carefully synchronizes these asynchronous and multi-process activities, maintaining a reliable and secure code knowledge graph service.

Key responsibilities:

- Runtime IPC and session multiplexing.
- Project-level indexing job scheduling and supervision.
- File system and git watcher integration.
- Version cohort leases and activation guard.
- Embedded UI server management.

For detailed technical aspects, consult the sibling child pages:

- [Daemon IPC and Bootstrap](#5.6.1)
- [Version Cohorts and Activation Guard](#5.6.2)
- [Index Supervision and Worker Processes](#5.6.3)

---

## References

- `src/daemon/runtime.c:1-153`  
- `src/daemon/runtime.h:1-146`  
- `src/daemon/application.c:1-190`  
- `tests/test_daemon.c:1-157`  
- `tests/test_index_supervisor.c:1-186`

---

# Page: Daemon IPC and Bootstrap

# 5.6.1 Daemon IPC and Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [scripts/test-windows.ps1](scripts/test-windows.ps1)
- [src/cli/activation_transaction.c](src/cli/activation_transaction.c)
- [src/cli/activation_transaction.h](src/cli/activation_transaction.h)
- [src/daemon/bootstrap.c](src/daemon/bootstrap.c)
- [src/daemon/bootstrap.h](src/daemon/bootstrap.h)
- [src/daemon/host.c](src/daemon/host.c)
- [src/daemon/ipc.c](src/daemon/ipc.c)
- [src/daemon/ipc.h](src/daemon/ipc.h)
- [src/daemon/ipc_internal.h](src/daemon/ipc_internal.h)
- [src/foundation/private_file_lock.c](src/foundation/private_file_lock.c)
- [tests/test_activation_diagnostic_contract.sh](tests/test_activation_diagnostic_contract.sh)
- [tests/test_activation_transaction.c](tests/test_activation_transaction.c)
- [tests/test_daemon_bootstrap.c](tests/test_daemon_bootstrap.c)
- [tests/test_daemon_ipc.c](tests/test_daemon_ipc.c)
- [tests/test_watcher_disabled.sh](tests/test_watcher_disabled.sh)

</details>



This page documents the low-level daemon inter-process communication (IPC) protocol, startup and bootstrap procedures, private file locking mechanisms, frontend request handling, and the lifecycle of the daemon across different platforms in the `codebase-memory-mcp` project. It explains the design and implementation details of `ipc.c`, bootstrap routines, and the platform-specific handling for secure lifetime management and connectivity. 

---

## Purpose and Scope

The coordination daemon in `codebase-memory-mcp` provides a mandatory per-user background service managing indexing jobs, watch subsystems, session management, and optional UI serving. This daemon uses a secure, authenticated IPC transport uniquely scoped to each user account instance. The IPC subsystem ensures safe concurrent access, reliable startup sequencing, and peer-to-peer communication between clients and the daemon.

This page provides a technical, in-depth description of:

- **IPC Endpoint Protocol**: The core local transport mechanisms implementing owner-scoped communication with authentication and session management.
- **Daemon Bootstrap and Host Startup**: How the daemon process role is determined and enforced, with startup synchronization and conflicts.
- **Private File Locks**: Owner-only locking strategies ensuring no rogue processes interfere with the runtime directory or daemon state.
- **Frontend Request Handling**: Mechanisms to handle client requests via named pipes (Windows) or Unix sockets (POSIX), with timeout and retry behavior.
- **Daemon Lifecycle by Platform**: Platform-specific details including Windows named pipes with ACLs and Unix domain sockets with private namespaces.

---

## 1. IPC Endpoint Protocol

### Overview

The daemon IPC subsystem, primarily implemented in `src/daemon/ipc.c` and publicly exposed via `ipc.h`, establishes an authenticated, owner-scoped local transport for IPC with clients. The transport differs based on the platform:

- **POSIX (Linux/macOS)**: Uses *owner-only Unix domain sockets* and *advisory file locks*.
- **Windows**: Uses *generation-random current-user named pipes* combined with private file locks in an owner-only runtime directory.

This design ensures security by binding IPC communication to the local user account and forbidding external access or spoofing.

### Key Concepts and Data Flow

- **Endpoint (`cbm_daemon_ipc_endpoint_t`)**: Represents the daemon's unique local namespace for IPC. Created for an exact 16-lowercase-hexadecimal instance key. On POSIX, the endpoint address and runtime directory are deterministic paths under a secure parent directory. On Windows, runtime directories contain randomized names including a private nonce.
- **Listener (`cbm_daemon_ipc_listener_t`)**: Acts as the server socket or pipe name listening for incoming client connections.
- **Connection (`cbm_daemon_ipc_connection_t`)**: Represents an authenticated, on-the-wire session with a client over the endpoint.
- **Private Lock Directory**: A private directory with strong OS-level ACL restrictions that guards runtime artifacts such as sockets, named pipes, and lock files.

Clients open connections by resolving the endpoint address and authenticating locally via OS owner permissions. The listener publishes a private generation anchor file to enable robust connection retries and conflict detection.

### Owner-Only Validation and Locks

`ipc.c` validates and enforces the *private namespace* requirements:

- Ancestor directories are verified to be owned exclusively by the current user.
- Group and world writable permissions are disallowed.
- Nonce-anchored private runtime directories provide isolation between daemon instances.

On POSIX, `flock()` advisory locks are used on files within the private directory to guarantee exclusive ownership of resources.

On Windows, private file locks are implemented through handle-anchored locking APIs combined with restrictive ACLs to prevent access beyond the current user.

### Failure Diagnosis

IPC-related failures are logged with detailed contextual diagnostics:

- The code tracks the last validation refusal with a named rule and object (`ipc_validation_detail_buffer`).
- Listener publication failures capture the failing stage, errno, and the path.
- These diagnostics appear in the daemon logs under `daemon.ipc.listen_failed` events.

The IPC implementation provides test seams for injecting failures and measuring robustness.

---

## 2. Daemon Bootstrap and Host Startup

### Process Role Determination

The daemon executable is multipurpose: it behaves differently depending on the command-line arguments and environment:

- **Daemon Role**: When launched with the marker argument (e.g., `--cbm-daemon-internal`), the process initializes the daemon coordination host.
- **Worker Role**: When launched as an indexer worker with dedicated indexing arguments.
- **CLI Role**: For stateless commands or local CLI commands from users.

The function responsible for process role classification is `cbm_daemon_process_role(int argc, char *const argv[])` in `src/daemon/bootstrap.c`. It strictly matches expected argument patterns to avoid argument smuggling and ensure proper role enforcement.

### Bootstrap Policy

The bootstrap logic ensures:

- Only one daemon instance owns a given user-level namespace.
- Restarting the daemon enforces version compatibility and safely handles conflicts.
- A *start failure* log is maintained for diagnostics if the daemon cannot start.
- Idle or conflicting daemons are detected and handled gracefully.

The bootstrap procedures perform:

- Endpoint creation with private directories.
- Startup lock acquisition.
- Coordination of lifetime reservation and activation.
- Timeouts and retries for connection attempts.

### Lifecycle and Synchronization

The daemon startup uses file locks and atomic filesystem operations ("atomic rename" or "link" on POSIX, equivalent Windows APIs) to establish exclusive use of runtime IPC namespace artifacts.

The bootstrap logic retries on transient failures and logs error details. It supports cross-process coordination to detect a conflicting running daemon or an incompatible binary.

---

## 3. Private File Locks

### Purpose and Implementation

Private file locks prevent multiple daemon instances or external processes from conflicting over the runtime namespace and IPC communication artifacts.

- Locks are *handle-anchored*: the file descriptor or handle owning the lock keeps it active.
- Locked files lie inside the owner-only runtime directory, ensuring strong access control.
- The system avoids symlink, reparse-point, or foreign-owner scenarios to close security gaps.

The implementation in `foundation/private_file_lock.c` handles these platform specifics robustly.

### Fork and Thread Safety

- On POSIX platforms, locks are carefully managed across forks to avoid inherited descriptors causing inconsistent lock states.
- Mutexes and condition variables protect internal lock state.
- Tests verify that locks are held persistently during critical sections.

---

## 4. Frontend Request Handling and Daemon Lifecycle

### Client Connections

Clients communicate with the daemon over the IPC endpoint using JSON-RPC 2.0 messages framed and parsed by the IPC layer.

- The listener accepts connections and authenticates using OS-level ownership bindings.
- Requests are handled with timeouts and cancellation support.
- The IPC transport is interruptible and supports long-lived idle connections.

### Platform-Specific Details

- On **Windows**:

  - Named pipes are named with generation-random tokens derived from the user SID and random nonces.
  - Private lock files and mutexes ensure exclusive startup.
  - Windows ACLs explicitly allow only current user, SYSTEM, and trusted installers.

- On **POSIX**:

  - Unix domain sockets are placed in deterministic paths secured with strict mode bits.
  - The runtime namespace is validated to prevent access from unauthorized users.
  - `flock()` is used for advisory locking.

---

## 5. Diagrams

### Diagram 1: IPC Endpoint and Runtime Directory Namespace Entities

```mermaid
graph LR
  subgraph IPC Entities
    Endpoint[cbm_daemon_ipc_endpoint_t]
    Listener[cbm_daemon_ipc_listener_t]
    Connection[cbm_daemon_ipc_connection_t]
    Reservation[cbm_daemon_ipc_lifetime_reservation_t]
    PrivateLockDir[cbm_private_lock_directory_t]
  end

  Endpoint -->|owns| Listener
  Listener -->|accepts| Connection
  Endpoint -->|handles| Reservation
  Endpoint -->|owns| PrivateLockDir

  classDef codeEntity fill:#eee,stroke:#333,stroke-width:1px;
  class Endpoint,Listener,Connection,Reservation,PrivateLockDir codeEntity;
```

### Diagram 2: Daemon Bootstrap and Launch Role Classification

```mermaid
graph TD
  Start[Process Start\n(argv, env)]

  Start -->|Has '--cbm-daemon-internal'| DaemonRole[Daemon Process\n(cbm_daemon_process_role)]
  Start -->|Has '--index-worker'| WorkerRole[Index Worker Process]
  Start -->|Has 'cli' and help args| StatelessCmd[Stateless CLI Process]
  Start -->|Has 'cli' (no help)| LocalCLI[Local CLI Process]
  Start -->|Other args| InvalidRole[Invalid Process Role]

  classDef codeEntity fill:#eee,stroke:#333,stroke-width:1px;
  class DaemonRole,WorkerRole,StatelessCmd,LocalCLI,InvalidRole codeEntity;
```

---

## 6. Summary and Usage Notes

- The **IPC subsystem** in `ipc.c` underpins secure local client-to-daemon communication, adapting for platform-specific channel types and owner-only scoping.
- The **bootstrap subsystem** ensures only one instance of the daemon is active per account per machine, mediating concurrent startups and version conflicts.
- **Private file locks** grant exclusive access to runtime directories and prevent collisions during daemon lifecycle operations.
- The **host lifecycle** manages daemon logging, request timeouts, graceful shutdown, and restart logic.
- The entire IPC and bootstrap design prioritizes **security**, **robustness**, and **diagnosability**.

---

## References to Source Files and Line Ranges

- **IPC Core and Endpoint Protocol:** `src/daemon/ipc.c` [1-193]() (full file available, extensive implementation)
- **IPC Header Definitions:** `src/daemon/ipc.h` [1-127]()
- **Daemon Bootstrap and Process Role:** `src/daemon/bootstrap.c` [1-191]()
- **Daemon Host Lifecycle:** `src/daemon/host.c` [1-192]()
- **Private File Lock Implementation:** `src/foundation/private_file_lock.c` [1-202]()
- **IPC Internal Definitions and Test Seams:** `src/daemon/ipc_internal.h` [1-124]()
- **Activation Transaction (Bootstrap subcomponent):** `src/cli/activation_transaction.c` [1-202]()
- **Daemon Bootstrap Tests (contract validation):** `tests/test_daemon_bootstrap.c` [1-175]()

---

# End of 5.6.1 Daemon IPC and Bootstrap

---

# Page: Version Cohorts and Activation Guard

# Version Cohorts and Activation Guard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/smoke-test.sh](scripts/smoke-test.sh)
- [src/cli/activation_transaction.c](src/cli/activation_transaction.c)
- [src/cli/activation_transaction.h](src/cli/activation_transaction.h)
- [src/cli/cli.c](src/cli/cli.c)
- [src/cli/cli.h](src/cli/cli.h)
- [src/cli/hook_augment.c](src/cli/hook_augment.c)
- [src/daemon/ipc.c](src/daemon/ipc.c)
- [src/daemon/ipc.h](src/daemon/ipc.h)
- [src/daemon/ipc_internal.h](src/daemon/ipc_internal.h)
- [src/daemon/version_cohort.c](src/daemon/version_cohort.c)
- [src/daemon/version_cohort.h](src/daemon/version_cohort.h)
- [src/foundation/private_file_lock.c](src/foundation/private_file_lock.c)
- [src/main.c](src/main.c)
- [tests/test_activation_diagnostic_contract.sh](tests/test_activation_diagnostic_contract.sh)
- [tests/test_activation_transaction.c](tests/test_activation_transaction.c)
- [tests/test_cli.c](tests/test_cli.c)
- [tests/test_daemon_ipc.c](tests/test_daemon_ipc.c)
- [tests/test_version_cohort.c](tests/test_version_cohort.c)

</details>



This page documents the `version_cohort.c` module, which implements the version cohort coordination mechanism and the activation guard protocol used by the codebase-memory-mcp daemon. This subsystem is responsible for coordinating multiple daemon processes and managing safe binary activation, leveraging leases, quiescence detection, activation transactions, event logs for conflict and activation events, and a robust, staged binary replacement protocol.

---

## Purpose and Scope

The version cohort subsystem provides strict control over binary version installation and activation for the MCP daemon to ensure safe concurrent operation and atomic upgrades. It manages transient leases called version cohort leases that coordinate ownership and transitions between daemon versions during startup and runtime.

Key responsibilities include:

- Leasing and quiescence coordination enabling safe binary swaps without disrupting active processing.
- Activation transaction support for atomic staged replacement of binaries.
- Conflict and activation event logging to diagnose version clashes and activation failures.
- Enforcement of the safe install/update protocol, preventing concurrent incompatible daemons from running.

This leaf-level module is central to the per-user daemon lifecycle and ensures smooth multi-version coexistence without races or corruption during updates.

---

## Core Concepts

### Version Cohort Leases

The version cohort mechanism implements leases represented by file locks within a private directory in a secure user-specific runtime folder. The leases use POSIX flock (or equivalent on Windows) to create shared (SH) or exclusive (EX) locks:

- **Admission Lease**: Short-lived. Controls admission timing of processes into the cohort.
- **Lifetime Lease**: Held for the entire lifetime of a daemon process as a shared lock.
- **Maintenance Lease**: Held exclusively during maintenance operations like updates or rollbacks.

Leases provide a short transition lock and process-lifetime shared/exclusive barrier to guard daemon state transitions.

### Quiescence Detection

Before upgrading or activating a new binary version, the daemon requires all other active sessions to quiesce (drain) their activities. The cohort uses the leases to detect quiescence: when no conflicting locks remain, the upgrade may proceed safely.

### Activation Transactions and Staged Binary Replacement

The binary upgrade is performed as a transactional activation, with a staged replacement file written to disk, verified, and then atomically swapped into place using activation transaction operations.

The process leverages:

- File system atomic rename semantics.
- Backup and deferred cleanup to recover from failures.
- Strong security predicates and ownership checks prior to replacement.

### Conflict and Activation Event Logs

To facilitate debugging of leases, activation refusals, and conflicts (e.g., multiple versions racing to activate), event logs record:

- Lease acquisition/release attempts.
- Activation conflicts and reasons for refusal.
- Success/failure of replacement transactions.

These logs provide traceability of version cohort activity, critical in multi-process or concurrent scenarios.

### Safe Install/Update Protocol

In the CLI update and install flows, the version cohort APIs enforce safe sequencing to check for active processes, acquire leases, drain sessions, perform transactional replacement, and update configuration atomically with zero downtime or corruption risk.

---

## Implementation Overview

The core implementation data structures and their relationships:

```mermaid
classDiagram
    class cbm_version_cohort_manager {
        - cbm_private_lock_directory_t *directory
        - cbm_mutex_t mutex
        - size_t lease_count
        - uint64_t owner_pid
        - bool closing
    }

    class cbm_version_cohort_lease {
        - cbm_version_cohort_manager_t *manager
        - cbm_private_file_lock_t *maintenance
        - cbm_private_file_lock_t *admission
        - cbm_private_file_lock_t *lifetime
        - bool registered
    }

    class cbm_version_cohort_daemon_claim {
        - cbm_version_cohort_manager_t *manager
        - cbm_private_file_lock_t *marker
        - bool registered
    }

    cbm_version_cohort_lease "1" --> "1" cbm_version_cohort_manager
    cbm_version_cohort_daemon_claim "1" --> "1" cbm_version_cohort_manager
```

- `cbm_version_cohort_manager_t` manages the cohort leases and state.
- `cbm_version_cohort_lease_t` represents an individual process lease with admission, lifetime, and maintenance locks.
- `cbm_version_cohort_daemon_claim_t` manages a daemon lifetime claim with a lock marker.

---

## File Locking and Lease Acquisition

The leasing protocol uses private file locks residing in a secured directory:

- Admission lease is acquired non-blocking to coordinate group admission.
- Lifetime lease is taken and held for the duration of the daemon process to signal active membership.
- Maintenance lease is acquired exclusively before state changes needing quiescence.

Leases are acquired and released with retry and jitter strategies to avoid starvation due to kernel lock queuing semantics (see retry sleep logic). When releasing, the code repeatedly attempts to drop the lock until success or timeout.

```c
static void version_cohort_retry_sleep(void) {
    uint64_t mix = (cbm_now_ms() + version_cohort_current_pid()) * 2654435761ULL;
    cbm_usleep(VERSION_COHORT_RETRY_US / 2U + (uint32_t)(mix % VERSION_COHORT_RETRY_US));
}
```

---

## Version Identity and Compatibility Checks

Each cohort record encodes build and cache fingerprints, daemon version strings, protocol levels, and feature flags. The code validates the cohort identity before granting locks to ensure version compatibility. Invalid or malformed identities prevent admission.

The identity validation ensures only compatible daemon versions coexist within a cohort, avoiding inconsistent protocol operation or graph store corruption.

---

## Event and Conflict Logging

The module maintains append-only logs capped at 1MB to record:

- Activation attempts.
- Conflicts between simultaneous binaries.
- Guard acquisition and release failures.

Log entries include timestamps, process IDs, version identities, and error details.

---

## Integration Points and Data Flow

```mermaid
flowchart LR
    CLI_Update_Install["CLI: install/update command"]
    VersionCohort_Manager["cbm_version_cohort_manager_t"]
    Lease["cbm_version_cohort_lease_t"]
    ActivationTransaction["Activation Transaction"]
    BinaryFiles["Staged Binary Files"]
    EventLog["Conflict/Activation Event Logs"]
    MCP_Daemon["MCP Daemon Process"]

    CLI_Update_Install --> VersionCohort_Manager
    VersionCohort_Manager --> Lease
    Lease --> ActivationTransaction
    ActivationTransaction --> BinaryFiles
    ActivationTransaction --> EventLog
    Lease --> MCP_Daemon
    MCP_Daemon --> EventLog
```

- The CLI commands for installing or updating binaries coordinate with the version cohort manager.
- The manager acquires the necessary leases to ensure no active conflicting sessions.
- Activation transactions perform a staged binary replacement on disk.
- Conflicts and activations are logged for diagnostics.
- The MCP daemon process life cycle honors these leases to prevent version conflicts.

---

## Key Functions and API Highlights

- `cbm_version_cohort_manager_new(...)` / `cbm_version_cohort_manager_free(...)`:
  Creates and destroys a manager owning the runtime lease directory.

- `cbm_version_cohort_lease_new(...)` / `cbm_version_cohort_lease_free(...)`:
  Create and destroy a lease handle for the current process.

- `cbm_version_cohort_lease_acquire_admission(lease, timeout_ms)`:
  Acquire the short admission lease controlling transition entry.

- `cbm_version_cohort_lease_acquire_lifetime(lease, timeout_ms)`:
  Acquire and hold the lifetime shared lease signaling active daemon presence.

- `cbm_version_cohort_lease_acquire_maintenance(lease, timeout_ms)`:
  Acquire exclusive maintenance lease to perform binary replacement.

- `cbm_version_cohort_lease_release(lease)`:
  Release all held leases gracefully.

- `cbm_version_cohort_daemon_claim_new(...)` / `cbm_version_cohort_daemon_claim_free(...)`:
  Manage a daemon claim lifetime to guard exclusive activation.

- `cbm_version_cohort_log_conflict(...)` and `cbm_version_cohort_log_activation(...)`:
  Append conflict or activation event records to the log.

See the full implementation in `src/daemon/version_cohort.c:1-1052` for detailed logic and error handling.

---

## Activation Guard and Staged Binary Replacement Overview

The activation guard relies on the version cohort to ensure no active conflicting sessions exist before performing a binary swap. The staged replacement uses:

- Temporary files (`staged_path`), kept detached from the active binary.
- Backup files for rollback in case of failure.
- Atomic rename and removal operations guarded by security predicate checks and ownership validation.

Activation states tracked include:

- `ACTIVATION_STAGED`
- `ACTIVATION_COMMITTED`
- `ACTIVATION_ROLLED_BACK`
- `ACTIVATION_FINALIZED`
- `ACTIVATION_RECOVERY_NEEDED`

Transitioning between states is managed carefully with error handling to ensure no partial or inconsistent binary state.

The activation transaction API, defined in `src/cli/activation_transaction.c`, integrates tightly with the version cohort guards to coordinate exclusive maintenance operations safely.

---

## Detailed Module Interaction Diagram

```mermaid
stateDiagram-v2
    [*] --> Idle : Daemon running normally
    Idle --> AcquireAdmissionLease : Start install/update
    AcquireAdmissionLease --> AcquireLifetimeLease : Admission granted
    AcquireLifetimeLease --> QuiesceSessions : Wait for quiescence
    QuiesceSessions --> AcquireMaintenanceLease : No active sessions remain
    AcquireMaintenanceLease --> StageBinaryReplacement : Prepare new binary
    StageBinaryReplacement --> CommitActivation : Atomic swap
    CommitActivation --> ReleaseMaintenanceLease : Done
    ReleaseMaintenanceLease --> ReportActivation : Log success/failure event
    ReportActivation --> [*]

    QuiesceSessions --> ConflictDetected : Sessions still active
    ConflictDetected --> ReportConflict : Log conflict event
    ReportConflict --> [*]
```

---

## Summary

The version cohort subsystem and activation guard are vital to the robust, multi-version-safe operation of the codebase-memory-mcp daemon and CLI tooling. Through careful leasing protocols, identity validation, staged binary activation transactions, and thorough event logging, the system enforces safe, atomic upgrades and protects running MCP daemon instances from version conflicts or unsafe concurrent operations.

This subsystem forms the backbone of the daemon coordination and upgrade safety model, supporting the per-user background daemon's lifecycle and self-update mechanism.

---

## References and Sources

- `src/daemon/version_cohort.c:1-1052` — Core version cohort implementation, lease management, retry and cleanup.
- `src/cli/activation_transaction.c:1-202` — Activation transaction state machine, binary replacement protocol.
- `src/cli/cli.c:1-183` — Activation guard error messaging and CLI integration points.
- `src/cli/cli.h:1-147` — CLI API declarations relevant to activation and version coordination.
- `src/main.c:1-186` — Main entry points and lifecycle hooks integrating version cohort locking.
- `src/daemon/ipc.c:1-193` and `src/daemon/ipc.h:1-127` — IPC layer that relies on version cohort for lock coordination and isolation.
- `tests/test_cli.c:1-16576` — Test coverage for CLI commands interacting with activation and version cohort.
- `tests/test_daemon_ipc.c` — Tests for IPC and coordination, relevant to version cohort interactions.

---

This completes the detailed technical documentation of the "Version Cohorts and Activation Guard" subsystem.

---

# Page: Index Supervision and Worker Processes

# 5.6.3 Index Supervision and Worker Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run-test-wave.py](scripts/run-test-wave.py)
- [src/daemon/application.c](src/daemon/application.c)
- [src/daemon/application_internal.h](src/daemon/application_internal.h)
- [src/foundation/compat.c](src/foundation/compat.c)
- [src/foundation/compat.h](src/foundation/compat.h)
- [src/foundation/lock_registry.c](src/foundation/lock_registry.c)
- [src/foundation/lock_registry_internal.h](src/foundation/lock_registry_internal.h)
- [src/foundation/subprocess.c](src/foundation/subprocess.c)
- [src/foundation/subprocess.h](src/foundation/subprocess.h)
- [src/foundation/system_info_internal.h](src/foundation/system_info_internal.h)
- [src/mcp/index_supervisor.c](src/mcp/index_supervisor.c)
- [src/mcp/index_supervisor.h](src/mcp/index_supervisor.h)
- [tests/test_daemon.c](tests/test_daemon.c)
- [tests/test_daemon_application.c](tests/test_daemon_application.c)
- [tests/test_edge_types_probe.c](tests/test_edge_types_probe.c)
- [tests/test_lock_registry.c](tests/test_lock_registry.c)
- [tests/test_lsp_resolution_probe.c](tests/test_lsp_resolution_probe.c)
- [tests/test_node_creation_probe.c](tests/test_node_creation_probe.c)
- [tests/test_parallel_harness_contract.sh](tests/test_parallel_harness_contract.sh)
- [tests/test_platform.c](tests/test_platform.c)
- [tests/test_subprocess.c](tests/test_subprocess.c)

</details>



This page documents the mechanisms and implementation details of **index supervision** and **worker processes** in the `codebase-memory-mcp` system, primarily implemented in `index_supervisor.c`. It covers the subprocess spawning and monitoring, worker role state management, cancellation and hang detection, progress reporting, and project lock coordination fundamental to robust and safe indexing of repositories into the persistent knowledge graph.

---

## Purpose and Scope

The MCP server indexes repositories, a process that can be fragile due to risks of:

- Hard crashes (e.g., segmentation faults, stack overflow).
- Infinite hangs (e.g., external parser infinite loops).
- Resource exhaustion.

To mitigate these risks, the **index supervision** system asynchronously spawns the real indexing logic (`index_repository`) in a **supervised child process** (a worker). The parent supervisor process controls and watches the worker:

- The parent remains alive even if the worker fails.
- Crashes and hangs are detected and classified precisely.
- Worker logs are reliably captured and flushed.
- Cancellation and resource limits (memory) are enforced.
- Coordinated access via project locks prevents races/overlaps.
- Recovery strategies and quarantining can be applied to failing subtrees.

This page explains the key design and code components that enable these goals.

---

## Architectural Overview

### Worker subprocess spawning

- The parent supervisor spawns the same binary as a worker process but with a special CLI flag (`--index-worker`) that activates the **worker role** state.
- This re-invocation avoids in-process forking issues (no fork without exec), important due to mimalloc and SQLite global states.
- Worker-local environment variables are set to control threading, memory budget, marker/quarantine file paths, and the build fingerprint for compatibility verification.

### Worker lifecycle and monitoring

- The worker logs are redirected to a dedicated file which the parent process tails in real time.
- Each completed log line resets a **quiet-timeout**. If the worker produces no progress in that window, it's classified as a hang and forcibly terminated.
- The exit code or termination signal of the worker is classified precisely into categories: clean exit, nonzero exit, crash, hang, killed, or spawn failure.
- The worker also writes its final JSON-like response string to a designated file, which the parent reads after worker termination.

### Worker role state management

- The worker role is a global flag (`g_worker_active`) visible inside the process, set early by CLI recognition.
- Worker options (threading mode, paths, memory budget) affect behavior during indexing.
- A build fingerprint fingerprint check prevents mismatched workers being launched against the current build version.

### Project lock management

- Workers acquire project-specific private file locks to coordinate exclusive indexing.
- Lock leasing, release, and coordination reduce contention and prevent multiple concurrent index runs on the same target.

---

## Implementation Details

### Worker role state and configuration

Defined in `index_supervisor.c`, the worker state is managed through static globals:

```c
static bool g_worker_active = false;
static char g_worker_response_out[CBM_SZ_4K] = {0};
static size_t g_worker_memory_budget_bytes = 0;
static bool g_build_fingerprint_capture_attempted = false;
static char g_build_fingerprint[CBM_INDEX_WORKER_BUILD_FINGERPRINT_SIZE] = {0};
```

- `cbm_index_set_worker_role()` enables worker mode and sets the response output file path.
- `cbm_index_set_worker_role_options()` additionally sets flags for single-thread mode, marker files, quarantine files, and memory budgets by adjusting environment variables visible to the worker subprocess.
- The worker's build fingerprint is captured once, cached, and used to verify CLI argument compatibility.

(Sources: `src/mcp/index_supervisor.c:45-180`)

---

### Spawning and supervising the worker process

The worker subprocess is launched by re-executing the same binary with the `--index-worker` CLI grammar. This avoids deadlocks associated with forking in a process using SQLite/mimalloc.

The spawning is implemented using cross-platform abstractions from `foundation/subprocess.c`:

- `cbm_subprocess_spawn()` launches the child.
- The child's stdout and stderr are redirected to a log file which the supervisor tails asynchronously.
- Child process termination is detected by polling, classifying the exit outcome with `cbm_proc_classify()`.

Classification recognizes timeouts, signal terminations, abnormal exit codes, and Windows NTSTATUS crash exception codes to emit high-fidelity outcome classifications: crash, hang, killed, exit_nonzero, clean, or spawn_failed.

(Sources: `src/mcp/index_supervisor.c:15-180`, `src/foundation/subprocess.c:1-213`)

---

### Log tailing and progress reporting

The supervisor tails the worker's log file to detect progress:

- The partial line buffering and tailing reads limited batches (up to 64 lines or 64 KiB).
- Each completed line resets the quiet-timeout to detect hangs.
- The last partial line is flushed once the process tree is quiescent or terminated.
- A callback pattern delivers logged lines for real-time monitoring.

The synchronous writing of a startup header log event (`CBM_INDEX_WORKER_LOG_START_EVENT`) ensures even crashed or prematurely killed worker logs contain metadata identifying the run: version, build fingerprint, PID, repo path, and indexing arguments.

(Sources: `src/mcp/index_supervisor.c:95-115`, `src/foundation/subprocess.c:114-212`)

---

### Cancellation and graceful termination

The supervisor supports cancellation:

- When cancellation is requested, the child is asked to terminate gracefully within a window (~1000ms default).
- After grace expiry, a forced termination is issued.
- The subprocess lifecycle poll state machine handles:

  - RUNNING: The process is alive, monitored.
  - TERMINAL: Process exited and entire process tree is quiescent.
  - ERROR: Supervision encountered unrecoverable error.

Graceful cancellation and forced killing are implemented in `foundation/subprocess.c` with OS-dependent containment primitives:

- POSIX uses process group signaling.
- Windows uses Job Objects with commit caps for memory limiting.
  
(Sources: `src/foundation/subprocess.h` and related `subprocess.c`)

---

### Build fingerprint verification

To detect and reject mismatched worker binaries (ensuring the worker is the exact build fingerprint), a cryptographic hash of the executable image is captured once per process lifetime. This fingerprint is propagated to the worker via CLI arguments.

If the fingerprint mismatches, the worker rejects the role activation, preventing corrupt indexing or protocol confusion.

The fingerprint capture scheme includes a test API seam to override the hash for fast test runs, avoiding long hash times on resource-constrained CI runners.

(Sources: `src/mcp/index_supervisor.c:117-167`)

---

### Project lock coordination

Workers acquire exclusive locks per project (repository) using `cbm_project_lock_manager_t` abstractions:

- Locks are implemented as private file locks (cross-platform).
- The supervisor waits and retries to acquire locks safely.
- Lock leases are passed to the worker processes so they respect concurrent access.
- This prevents multiple indexing jobs colliding on the same project, allowing safe state mutation and preventing database corruption.

Tests ensure that locks can be acquired and cleaned up properly even under contention and crash scenarios.

(Sources: `tests/test_daemon_application.c:40-150` and `src/daemon/application.c` for context)

---

## Data Flow Diagram: Index Supervision System Entities

```mermaid
flowchart TD
    A["MCP Server: index_repository handler"] -->|checks supervisor host mark| B["Index Supervisor (index_supervisor.c)"]
    B -->|spawns| C["Worker Subprocess (same binary, --index-worker)"]
    C -->|writes logs to| D["Worker Log File"]
    B -->|tails logs| D
    C -->|writes final response to| E["Response Output File"]
    B -->|reads response| E
    C -->|acquires| F["Project Lock (cbm_project_lock_manager)"]
    B -->|coordinates| F
    B -->|monitors| C
    B -->|detects crash/hang/killed exits| C
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bfb,stroke:#333,stroke-width:2px
```

This diagram reflects how the MCP server invokes the index supervisor, which spawns and monitors the worker subprocess. The worker writes logs and final responses to files the supervisor tails and reads. Project locks enforce exclusive indexing access.

Sources: `src/mcp/index_supervisor.c:1-180`, `src/foundation/subprocess.c:1-213`

---

## Key Functions and Types

| Function / Type                         | Description                                                          | Location                       |
|---------------------------------------|----------------------------------------------------------------------|-------------------------------|
| `cbm_index_set_worker_role()`         | Sets the global worker mode flag and output response file path.      | `index_supervisor.c:53-60`    |
| `cbm_index_set_worker_role_options()` | Sets per-worker options (single thread, memory budget, marker files) | `index_supervisor.c:70-81`    |
| `cbm_index_worker_log_begin()`        | Writes a durable startup log header for the worker process.          | `index_supervisor.c:95-115`   |
| `cbm_index_supervisor_capture_build_fingerprint()` | Captures the binary fingerprint for worker compatibility.            | `index_supervisor.c:119-147`  |
| `cbm_proc_classify()`                  | Classifies process exit outcome (clean, crash, hang, killed, etc.)   | `subprocess.c:59-84`           |
| `cbm_subprocess_spawn()`               | Cross-platform spawn of child process with supervision.              | `subprocess.c` (partial via header) |
| `cbm_subprocess_run()`                 | Run subprocess with supervision and log tailing.                     | `subprocess.c`                 |
| `cbm_project_lock_try_acquire()`      | Attempts to acquire a project lock.                                  | `tests/test_daemon_application.c` (uses it)     |

---

## CLI and Environment Interface

Workers are spawned by the supervisor using the same binary with an internal grammar: CLI arg `--index-worker` plus supplementary args:

- `--index-worker-single-thread`: limit worker to single-threaded index runs.
- `--index-worker-marker`: path to marker file for signaling.
- `--index-worker-quarantine`: path to quarantine file for failure isolates.
- `--index-worker-memory-budget-bytes`: memory budget enforcement.
- `--index-worker-build`: expected build fingerprint.

The supervisor sets these CLI args and environment variables to instruct the worker process.

Workers write a JSON string response to a file path provided in the `response_out` environment variable. The parent process reads this to produce the final MCP response.

---

## Process Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> Spawned : spawn subprocess
    Spawned --> Running : child process running
    Running --> Terminal : child process exits\nAND tree quiescent
    Running --> CancelRequested : cancellation requested
    CancelRequested --> GracePeriod : graceful termination start
    GracePeriod --> ForcedKill : grace timeout expired
    GracePeriod --> Terminal : child terminated gracefully
    ForcedKill --> Terminal : forced termination completed
    Terminal --> [*]
```

- **Spawned:** subprocess creation ongoing.
- **Running:** subprocess active, log tail in progress.
- **CancelRequested:** cancellation signaled.
- **GracePeriod:** allow graceful termination.
- **ForcedKill:** forcibly kill after grace.
- **Terminal:** subprocess and descendants dead, results collected.

---

## Worker Log Structure and Quiescence

- The log file is line-oriented, newly-written lines trigger activity.
- Worker progress resets quiet-timeout to prevent false hang detection.
- The parent polls the worker log, reading up to 64 lines or 64 KB per batch.
- When no new lines appear and subprocess is dead, the system declares quiescence.
- Worker logs begin with a **control record** detailing worker version, build, PID, repo path, and arguments.
- Durable flush ensures partial or crashed workers leave identifiable logs.

---

## Summary Table: Exit Outcome Classification

| Outcome                         | Description                                                  | Interpretation                     |
|--------------------------------|--------------------------------------------------------------|-----------------------------------|
| CBM_PROC_CLEAN                 | Exited with code 0                                           | Success                          |
| CBM_PROC_EXIT_NONZERO          | Exited with nonzero code                                    | Expected failure                 |
| CBM_PROC_CRASH                 | Fatal signal / NTSTATUS fatal exception code                | Crashed unexpectedly             |
| CBM_PROC_HANG                  | No progress within quiet-timeout; killed forcibly           | Infinite hang                   |
| CBM_PROC_KILLED                | Killed by non-fault signal (e.g., SIGTERM)                  | External termination (not crash) |
| CBM_PROC_SPAWN_FAILED          | Spawn failed: no subprocess created                          | Failure to launch               |

This classification drives supervisor reporting, quarantining, and retry logic.

(Sources: `src/foundation/subprocess.c:59-84`)

---

## Integration with MCP Server and Daemon

The index supervision facility is integrated into MCP server handlers:

- The server sets the **host mark** for supervision (see `cbm_index_supervisor_mark_host()`).
- On indexing requests, if supervision is enabled and this is not already a worker, the server calls the index supervisor to spawn a worker.
- The worker runs the indexing in-process (no supervision recursion).
- On completion, the supervisor reads worker output, classifies success/failure, and reports back.
  
This ensures **robust indexing isolation** and **response reliability**.

(Sources: `src/mcp/index_supervisor.h:10-130`, `src/daemon/application.c` partial context)

---

## Summary and Concluding Remarks

- The **index supervision** subsystem is a critical robustness layer that isolates hazardous indexing tasks in worker subprocesses.
- Via precise exit classification, log tailing, and cancellation, the system recovers gracefully from crashes and hangs.
- Environment and CLI argument protocols carefully control worker invocation and memory budgets.
- Project lock management ensures exclusive indexing access and reduces concurrency risks.
- The design favors strict separation of parent supervisor and worker subprocess to avoid deadlocks and resource conflicts due to shared SQLite and mimalloc states.
- Extensive testing (including spawning, classification, and lock racing) guards these subsystems.

This architecture is fundamental to the reliability and scalability of `codebase-memory-mcp` indexing operations.

---

# Appendix: Code Entity Associations Diagram

```mermaid
graph TD
    subgraph SupervisorProcess
        IS[cbm_index_supervisor.c]
        IS_SET[cbm_index_set_worker_role()]
        IS_SPAWN[cbm_subprocess_spawn()]
        IS_LOG[cbm_index_worker_log_begin()]
        IS_BUILD[cbm_index_supervisor_capture_build_fingerprint()]
    end

    subgraph WorkerProcess
        CLI["--index-worker CLI flag"]
        LOG[Worker Log File]
        RESP[Response Output File]
        ENV["Worker-local env vars"]
        BUILD[Build Fingerprint Verification]
    end

    subgraph FoundationSubprocess
        SPAN[cbm_subprocess_run()]
        CLASS[cbm_proc_classify()]
        TAIL[cbm_tail_log()]
    end

    IS --> IS_SET
    IS --> IS_SPAWN
    IS --> IS_LOG
    IS --> IS_BUILD
    IS_SPAWN --> SPAN
    SPAN --> CLASS
    SPAN --> TAIL
    IS_SPAWN -->|launches| WorkerProcess
    WorkerProcess --> LOG
    WorkerProcess --> RESP
    WorkerProcess --> ENV
    WorkerProcess --> BUILD
```

- **SupervisorProcess (`index_supervisor.c`)** sets worker role, spawns subprocess using `subprocess` APIs, writes the startup log header, and captures executable fingerprints.
- **WorkerProcess** reads CLI flags, enforces build fingerprint checks, writes logs and final response files, and sets environment variables for configuration.
- **FoundationSubprocess (`subprocess.c`)** manages low-level spawn and supervision, including exit classification and log tailing.

Sources: `src/mcp/index_supervisor.c`, `src/foundation/subprocess.c`, `src/mcp/index_supervisor.h`

---

# References

- `src/mcp/index_supervisor.c:1-180`  
- `src/foundation/subprocess.c:1-213`  
- `src/mcp/index_supervisor.h:1-131`  
- `src/foundation/subprocess.h:1-120`  
- `tests/test_daemon_application.c:40-150`  
- `src/daemon/application.c:1-190`

---

# Page: File Watcher

# File Watcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/watcher/watcher.c](src/watcher/watcher.c)
- [src/watcher/watcher.h](src/watcher/watcher.h)
- [tests/test_watcher.c](tests/test_watcher.c)

</details>



The File Watcher monitors indexed projects for file changes and automatically triggers re-indexing when changes are detected. It implements a three-tier change detection strategy designed for high reliability:

- **Tier 1:** Git-based tracking (primary, implemented)
- **Tier 2:** FSNotify-based file system notifications (planned, not yet implemented)
- **Tier 3:** Directory modification time polling (planned fallback)

The watcher employs adaptive polling intervals scaled by project size, non-blocking concurrency, and a dirty-state signature mechanism to prevent excessive reindexing (write amplification). This approach optimizes resource usage, robustness, and responsiveness.

For details on the indexing pipeline activated by the watcher, see [5.4 Indexing Pipeline](). For session/auto-index logic, see [5.8 Session Management and Auto-Index]().

**Sources:** [src/watcher/watcher.c:1-21](), [src/watcher/watcher.h:1-9]()



---

## Architecture Overview

The watcher coordinates multiple projects via an explicit watch list managed by the core `cbm_watcher_t` structure. Each watched project maintains a per-project state `project_state_t` containing the status required to efficiently detect changes.

### Watcher Core Data Structures

```mermaid
graph TB
  %% Core watcher container
  subgraph "cbm_watcher_t [src/watcher/watcher.c]"
    Store["store: cbm_store_t*"]
    IndexFn["index_fn: cbm_index_fn"]
    Projects["projects: CBMHashTable* (name → project_state_t*)"]
    ProjectsLock["projects_lock: cbm_mutex_t"]
    CoordLock["coordination_lock: cbm_mutex_t"]
    Stopped["stopped: atomic_int"]
    PendingFree["pending_free: project_state_t** (deferred free)"]
  end

  %% Per-project state
  subgraph "project_state_t [src/watcher/watcher.c]"
    ProjectName["project_name: char*"]
    RootPath["root_path: char*"]
    Registered["registered: atomic_bool"]
    ActiveGit["active_git: cbm_subprocess_t*"]
    LastHead["last_head: char[128] (git HEAD hash)"]
    BaselineDone["baseline_done: bool"]
    MissingCount["missing_root_count: int"]
    FirstMissingMs["first_missing_ms: uint64_t"]
    FileCount["file_count: int (approximate)"]
    IntervalMs["interval_ms: int (adaptive poll interval)"]
    NextPollNs["next_poll_ns: int64_t (monotonic)"]
    LastDirtySig["last_dirty_sig: uint64_t"]
    PendingDirtySig["pending_dirty_sig: uint64_t"]
    PendingHead["pending_head: char[128]"]

    IndexFailures["index_failures: int (consecutive hard index failures)"]
    RepoCdup["repo_cdup: char[4096] (repo root relative path)"]
  end

  Store --> Projects
  Projects --> ProjectName
  Projects --> RootPath
  Projects --> ActiveGit
  Projects --> LastHead
  Projects --> IntervalMs
  Projects --> IndexFailures

  IndexFn -.->|"invoked on detected change"| IndexingPipeline["Indexing Pipeline"]

```

- `cbm_watcher_t` maintains global watcher state, project map, concurrency primitives, and callback hooks.
- `project_state_t` tracks each project's path, git HEAD hash, dirty signature, polling interval, and failure/backoff state.
- The adaptive poll interval depends on file count for load balancing.
- Change detection triggers the registered `index_fn` to perform incremental re-indexing.

**Sources:** [src/watcher/watcher.c:50-115](), [src/watcher/watcher.c:425-501](), [src/watcher/watcher.h:21-32]()


---

## Change Detection Logic Flow

The watcher uses Git commands as the primary source of truth for detecting changes in a project's workspace.

- Polling occurs periodically per project according to an adaptive interval.
- Each poll checks if the project path is a Git repository (`is_git`).
- If Git-based, it queries:
  - The current `HEAD` commit hash (`git rev-parse HEAD`).
  - The dirty state of the working tree via `git status --porcelain` (machine-readable listing of modified/untracked files).
- A **dirty-state signature** is calculated combining the porcelain output and filesystem metadata (size, modification time) per file.
- A change is detected if either the HEAD hash or dirty signature differs from the last committed baseline.
- On change detection, it triggers the index callback `index_fn`.
- Baselines (HEAD and dirty signature) are only updated AFTER a successful index to prevent loss of pending changes.
- Poll intervals adapt based on the number of files and back off exponentially on consecutive hard index failures.

### Change Detection Sequence

```mermaid
graph TD
  A["cbm_watcher_poll_once()"] --> B{"project.is_git?"}
  B -->|No| C["Skip polling"]
  B -->|Yes| D["check_changes()"]

  D --> E["Run: git rev-parse HEAD"]
  E --> F["Run: git status --porcelain"]
  F --> G["Calculate dirty_sig from porcelain + file stat"]
  G --> H{"HEAD != last_head OR dirty_sig != last_dirty_sig?"}
  H -->|No| I["No change; sleep until next_poll_ns"]
  H -->|Yes| J["Trigger index_fn(project_name, root_path)"]

  J --> K{"index_fn result == 0?"}
  K -->|Yes| L["Commit pending_head & pending_dirty_sig to last_head & last_dirty_sig"]
  K -->|No| M["Keep old baseline; retry next poll"]

  L --> N["Update adaptive interval and reset failures"]
  M --> N
```

This ensures that residual file changes or git operations that haven't completed re-index the project appropriately. Failed or busy retry attempts do not update baselines so no changes are silently lost.

**Sources:** [src/watcher/watcher.c:10-17](), [src/watcher/watcher.c:537-580](), [src/watcher/watcher.c:646-688]()


---

## Watcher Lifecycle and Polling Loop

The watcher runs as a background thread, polling all watched projects in a loop with adaptive timing.

### Initialization and Poll Loop

- Created by `cbm_watcher_new(store, index_fn, user_data)` which sets up empty project maps and locks.
- Started by `cbm_watcher_run(watcher, base_interval_ms)` which enters a poll-sleep loop.
- Polling through `cbm_watcher_poll_once()` iterates over projects and triggers indexing if changes are detected.
- Uses `cbm_nanosleep(SLEEP_CHUNK_MS)` to interrupt sleep early on stop requests.

```mermaid
sequenceDiagram
  participant App as Application Main
  participant Watcher as cbm_watcher_t
  participant PollOnce as cbm_watcher_poll_once()
  participant GitOutput as Git subprocess (git status / rev-parse)
  
  App->>Watcher: cbm_watcher_new(store, index_fn, user_data)
  App->>Watcher: cbm_watcher_run(watcher, base_interval_ms)
  
  loop while !stopped
    Watcher->>PollOnce: cbm_watcher_poll_once()
    PollOnce->>GitOutput: git status/rev-parse calls (with 30s timeout)
    GitOutput-->>PollOnce: output
    PollOnce-->>Watcher: projects reindexed count
    Watcher->>Watcher: cbm_nanosleep(SLEEP_CHUNK_MS)
  end
  
  App->>Watcher: cbm_watcher_stop(watcher)
  Watcher->>Watcher: cbm_watcher_free(watcher)
```

### Stale Root Pruning

If a watched project's root path is missing repeatedly (e.g., deleted or moved), the watcher prunes that project:

- Tracks consecutive missing polls (`missing_root_count`).
- After a configurable grace period (default 10 minutes) and at least 3 consecutive misses, deletes the cached DB and removes the project from watches.
- Calls configured daemon mutation callbacks to safely coordinate destructive pruning.

**Sources:** [src/watcher/watcher.c:134-147](), [src/watcher/watcher.c:760-780](), [src/watcher/watcher.h:54-61]()



---

## Adaptive Polling and Backoff

The watcher dynamically adjusts polling intervals and retry cadence to optimize resource consumption.

| Parameter                  | Value           | Description                                   |
|----------------------------|-----------------|-----------------------------------------------|
| `POLL_BASE_MS`              | 5000 ms (5 s)   | Base interval for polling                      |
| `POLL_FILE_STEP`            | 500 files       | Adding 1s per this many files                   |
| `POLL_MAX_MS`               | 60000 ms (60 s) | Maximum allowed polling interval                |
| `INDEX_FAIL_SHIFT_MAX`      | 6               | Maximum exponent for backoff doubling          |
| `INDEX_FAIL_CEILING_MS`     | 300000 ms (5 min) | Maximum backoff interval on consecutive failures |
| `WATCHER_GIT_DEADLINE_MS`   | 30000 ms (30 s) | Wall-clock timeout for Git commands             |
| `MISSING_ROOT_DELETE_AFTER` | 3               | Minimum consecutive missing polls to prune project |

### Poll Interval Calculation

The adaptive poll interval is computed as:

```
interval_ms = min(POLL_BASE_MS + 1000 * (file_count / POLL_FILE_STEP), POLL_MAX_MS)
```

This approach smoothly increases intervals for large projects to reduce overhead.

### Hard Index Failure Backoff

If an index attempt fails with a hard error (`index_fn` returns negative), the watcher doubles the polling delay for that project up to the maximum ceiling. This avoids continuous re-forking of failing index workers and stabilizes daemon load.

```c
int cbm_watcher_index_backoff_ms(int interval_ms, int consecutive_failures);
```

- Zero failures: returns original interval
- Each failure doubles delay, capped at ceiling
- Guarantees monotonic increasing delay but never below original interval

**Sources:** [src/watcher/watcher.c:121-146](), [tests/test_watcher.c:52-160]()


---

## Watch List Management API

The watcher exposes functions for managing project watches with proper synchronization.

| Function                   | Description                                             |
|----------------------------|---------------------------------------------------------|
| `cbm_watcher_watch(w, project_name, root_path)`     | Adds or updates a project watch entry. Initializes adaptive interval and git detection. Returns true on success. |
| `cbm_watcher_unwatch(w, project_name)`              | Removes a project watch entry safely. Tombstones the state to avoid race conditions during polling. |
| `cbm_watcher_touch(w, project_name)`                 | Refreshes a watched project’s poll timer to force near-term checking. |
| `cbm_watcher_watch_count(w)`                         | Returns the number of watched projects (for introspection/testing). |
| `cbm_watcher_index_failure_count(w, project_name)`  | Returns the number of consecutive hard index failures for a project or -1 if not watched. |

These APIs use internal locks (`projects_lock` and `coordination_lock`) to ensure thread safety.

**Sources:** [src/watcher/watcher.c:425-501](), [src/watcher/watcher.h:62-75]()


---

## Three-Tier Watch Strategy

### Tier 1: Git-Based Watch (Implemented)

- Primary detection strategy using Git commands:
  - Track HEAD changes (`git rev-parse HEAD`)
  - Track working tree dirty state (`git status --porcelain`)
- Dirty state signature computed from the porcelain output combined with file stats (size and mtime)
- Detects submodule changes via status output
- Commit baselines only after successful re-indexing
- Adaptive polling based on number of files, with failure backoff

### Tier 2: FSNotify (Planned)

- Intends to integrate file system event notification APIs (e.g., inotify on Linux, FSEvents on macOS, ReadDirectoryChangesW on Windows)
- Intended to increase responsiveness and reduce polling overhead
- Currently skipped/non-implemented in this codebase

### Tier 3: Directory MTime Polling (Planned)

- Fallback for non-git projects without native event notification support
- Poll `mtime` of directories to detect changes
- Least preferred due to lower granularity and higher overhead

Currently, the watcher only actively supports Tier 1 (Git). For non-git projects, `is_git` is set to false, and the polling is skipped (with no FSNotify or dirmtime yet implemented).

**Sources:** [src/watcher/watcher.c:3-21](), [src/watcher/watcher.c:63-66]()



---

## Concurrency and Resource Management

### Non-blocking Subprocess

- Git commands are run via `cbm_subprocess_t` asynchronously
- Allows cancellation and timeouts
- Limits Git command wall-clock execution to 30 seconds to prevent hangs on slow or corrupted repos
- Uses internal buffers with memory caps for output

### Thread Safety Primitives

- `projects_lock` serializes access and mutation of the watch list (`CBMHashTable`)
- `coordination_lock` serializes destructive mutations such as pruning (to coordinate with daemon)
- `registered` atomic boolean per `project_state_t` prevents late poll work after a project is removed or replaced
- `pending_free` array holds tombstoned project states, freed only after poll snapshot references expire

### Lifecycle Safety

- Watcher polling is interruptible; responsiveness ensured by splitting long sleeps into chunks (`SLEEP_CHUNK_MS`)
- Poll snapshots allow safe concurrent access outside locks by copying minimal state pointers, avoiding race conditions
- Backoff mechanism caps index-retry frequency on persistent failures instead of busy retrying

**Sources:** [src/watcher/watcher.c:53-95](), [src/watcher/watcher.c:582-610](), [src/watcher/watcher.c:750-780](), [src/watcher/watcher.h:86-88]()


---

## Testing Strategy for File Watcher

Testing is located in `tests/test_watcher.c` with comprehensive coverage including:

- Adaptive interval correctness for various file counts
- Backoff doubling and ceiling enforcement on consecutive index failures
- Watcher lifecycle: create, watch, unwatch, stop, and null-safety
- Polling correctness over real Git repositories via portable `wt_git()` helper
- Stale root pruning triggered on missing directory detection
- Correct triggering of index callback on git HEAD and dirty state changes

| Test Name                      | Focus Area                                  | Lines        |
|-------------------------------|---------------------------------------------|--------------|
| `poll_interval_base`           | Base polling interval for empty projects    | 55-60        |
| `poll_interval_scaling`        | Interval scaling with file count             | 61-71        |
| `index_backoff_doubles_per_failure`   | Backoff doubling logic on failures          | 102-108      |
| `watcher_create_free`          | Creation and freeing of watcher              | 160-168      |
| `watcher_watch_unwatch`        | Add/remove watched projects                   | 170-188      |
| `watcher_poll_nonexistent_path`| Polling projects with missing root dirs     | 196-217      |
| `watcher_stale_root_pruning`   | Prune removed/missing project roots          | 266-300      |
| `watcher_git_change_detection`| Detect Git changes triggers indexing         | 365-410      |

Test helpers create disposable git repos and verify watcher behavior end-to-end.

**Sources:** [tests/test_watcher.c:52-410]()



---

# Summary

The `cbm_watcher_t` implements a robust file change watcher for the MCP daemon by combining:

- Primary Git-based detection using HEAD hashes and working tree status
- Adaptive and failure-aware polling intervals to balance latency and resource consumption
- Non-blocking subprocesses and thread-safe project state management
- Planned extensibility to native FSNotify and dirmtime fallback strategies
- Incremental re-indexing triggered via a well-defined callback interface on detected changes
- Safe lifecycle management including stale-root pruning and concurrent poll snapshot isolation

This approach provides efficient, reliable, and consistent detection of source code changes across multiple projects in the MCP environment, enabling near real-time knowledge graph updates.

**Sources:**  
[src/watcher/watcher.c:1-156](), [src/watcher/watcher.h:1-136](), [tests/test_watcher.c:1-198]()

---

# Page: Session Management and Auto-Index

# Session Management and Auto-Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/daemon/daemon.c](src/daemon/daemon.c)
- [src/daemon/daemon.h](src/daemon/daemon.h)
- [src/daemon/frontend.c](src/daemon/frontend.c)
- [src/daemon/frontend.h](src/daemon/frontend.h)
- [src/daemon/runtime.c](src/daemon/runtime.c)
- [src/daemon/runtime.h](src/daemon/runtime.h)
- [src/foundation/workspace.c](src/foundation/workspace.c)
- [src/foundation/workspace.h](src/foundation/workspace.h)
- [src/mcp/mcp_internal.h](src/mcp/mcp_internal.h)
- [tests/repro/repro_issue403.c](tests/repro/repro_issue403.c)
- [tests/repro/repro_issue434.c](tests/repro/repro_issue434.c)
- [tests/test_daemon_frontend.c](tests/test_daemon_frontend.c)
- [tests/test_daemon_runtime.c](tests/test_daemon_runtime.c)
- [tests/test_index_supervisor.c](tests/test_index_supervisor.c)
- [tests/test_workspace.c](tests/test_workspace.c)

</details>



## Purpose and Scope

This section covers the implementation and architecture of the session management and auto-index subsystem within the MCP server. It explains how the server detects client session roots (including MCP roots, current working directory, and fallback strategies), resolves workspace and project storage instances, decides on automatic indexing of projects based on configurable policies, tracks indexing state, evicts idle indexed stores, and integrates with the configuration store for user preferences.

This leaf page details the data flow, functions, and structures involved in these mechanisms. For related topics, see the File Watcher subsystem [5.7](), the Indexing Pipeline [5.4](), and MCP Server core [5.2]().

---

## Session Root Detection

### Three-Tier Fallback Strategy

The MCP server must identify a "session root"—a canonical root directory of the current working project—for context-aware indexing and query handling. Because clients may vary in capability, the detection uses a cascading three-level fallback approach executed once per server lifetime by the `session_once` mechanism.

**Detection order:**

1. **MCP Roots Protocol:** The highest priority is given to MCP roots reported by the client via `cbm_mcp_list_roots()`. If at least one root is reported and it is a valid file URI, that root is used.

2. **Current Working Directory (CWD):** If MCP roots are unavailable or empty, the server calls `cbm_get_cwd()` to determine the process's working directory. If that directory isn't the filesystem root (`"/"`) or the user's home directory, it is chosen.

3. **Single Project Fallback:** If no roots or suitable CWD were found, the server queries the SQLite database for the list of persisted projects (`cbm_store_list_projects()`). If exactly one project exists with a non-empty root path, it is selected.

If none of these methods yield a root, the session root remains empty, and a diagnostic log entry is recorded.

#### Session Detection Flow Chart

```mermaid
flowchart TD
    A["onInitialized / onRootsChanged"]
    B["session_once.Do()"]
    C["Call cbm_mcp_list_roots()"]
    D{"result.Roots[0] exists?"}
    E["Parse first root file:// URI with cbm_parse_file_uri()"]
    F["Set session_root and session_project from MCP root"]
    G["Call cbm_get_cwd()"]
    H{"cwd != '/' && cwd != $HOME ?"}
    I["Set session_root and session_project from CWD"]
    J["Call cbm_store_list_projects()"]
    K{"len(projects) == 1 && root_path != '' ?"}
    L["Set session_root and session_project from single DB project"]
    M["Set session_root = '' and log 'no_roots_no_cwd_no_single_project'"]
    N["Call cbm_mcp_start_auto_index()"]
    O["Session established"]

    A --> B --> C --> D
    D -- Yes --> E --> F --> N --> O
    D -- No --> G --> H
    H -- Yes --> I --> N --> O
    H -- No --> J --> K
    K -- Yes --> L --> N --> O
    K -- No --> M --> O
```

Sources: [src/mcp/mcp.c:1000-1050]()

### URI Parsing Details

The function `cbm_parse_file_uri()` interprets a string as a file URI to extract a platform-canonical absolute filesystem path.

- **On Unix:** The function returns the path segment directly with no leading slash modification.
- **On Windows:** If the URI after `"file://"` includes a slash followed by a Windows drive letter (e.g., `/C:/path`), the leading slash is removed to produce `"C:/path"`.
- **On unsupported schemes:** It returns an empty string and fails.

This normalization is essential for consistent session root detection across platforms.

Sources: [src/mcp/mcp.c:1914-1940](), [src/mcp/mcp.h:141-141]()

### Session Activation and State Representation

The session root detection runs exactly once per server process's lifetime, gated by the `session_once` member of the MCP server state struct, ensuring consistency.

Within the main MCP server context (`cbm_mcp_server_t`), session-awareness is tracked by fields:

```c
struct cbm_mcp_server {
    cbm_store_t *store;               // cached store handle
    char *store_path;                 // base directory path for the SQLite DB file
    char *session_project;            // current project name as string
    char *session_root;               // current project root path string
    time_t last_activity;             // timestamp of last indexed store activity
    cbm_pipeline_t *active_p;         // pointer to active indexing pipeline if any
    char index_status[32];            // status string: "", "indexing", "ready", etc.
    // ...
};
```

Sources: [src/mcp/mcp.c:230-260](), [src/mcp/mcp.h:94-117]()

---

## Workspace Resolution and Store Management

### Store Resolution

When the MCP server receives a request, it determines which project store (SQLite database) to use, considering both explicit project parameters and the detected session root.

The resolution logic proceeds as follows:

```mermaid
flowchart TD
    Input["Project parameter passed to handler"]
    IsEmpty{"project == '' ?"}
    UseSession["Use session_project"]
    SessionEmpty{"session_project == '' ?"}
    Error["Error: no project specified in parameters or session"]
    MatchesSession{"project == session_project?"}
    UseCachedStore["Return cached s->store"]
    OpenStore["Call cbm_store_open_path(project database)"]
    UpdateActivity["Update s->last_activity timestamp"]
    ReturnStore["Return store"]

    Input --> IsEmpty
    IsEmpty -- Yes --> UseSession
    IsEmpty -- No --> SessionEmpty
    UseSession --> SessionEmpty
    SessionEmpty -- Yes --> Error
    SessionEmpty -- No --> MatchesSession
    MatchesSession -- Yes --> UseCachedStore
    MatchesSession -- No --> OpenStore --> UpdateActivity --> ReturnStore
```

- If no project parameter is provided, the session's project is used.
- If the session project is empty, an error is reported.
- If the project matches the cached session project, the cached `store` pointer is used.
- Otherwise, a new store is opened on demand.
- Every resolution updates `last_activity` to track usage for eviction.

Sources: [src/mcp/mcp.c:1167-1200]()

### Concurrency Control

To avoid concurrent conflicting indexing work, the MCP server uses a pipeline lock mechanism.

- `cbm_pipeline_try_lock()` attempts to acquire the pipeline lock; if busy, auto-index or other concurrent attempts are skipped.
- After indexing work completes or aborts, the pipeline is unlocked (`cbm_pipeline_unlock()`).
- This locking also protects incremental indexing and watcher-triggered re-indexing.
- On shutdown signals (`request_shutdown`), `cbm_pipeline_cancel()` is invoked to abort work, and locks are released.

Sources: [src/mcp/mcp.c:1100-1120](), [src/daemon/application.c:150-184]()

---

## Auto-Index Decision Logic

### Configuration Parameters

Auto-indexing behavior is controlled by flags stored in the user config store, managed outside MCP but queried by it.

| Key                | Type   | Default  | Description                                                        |
|--------------------|--------|----------|--------------------------------------------------------------------|
| `auto_index`       | bool   | false    | Enable automatic indexing of projects on session root detection    |
| `auto_index_limit` | int    | 50000    | Maximum allowed count of indexable files for auto-index to trigger |

Configuration is primarily stored as JSON under the UI config path (e.g., `${HOME}/.cache/codebase-memory-mcp/config.json`) and is accessed by MCP.

Sources: [docs/CONFIGURATION.md:87-89](), [src/mcp/mcp_internal.h:47]()

### Auto-Index Flow

When session root detection completes (successfully or empty), `cbm_mcp_start_auto_index()` is called to decide whether to enqueue an indexing pipeline run:

```mermaid
flowchart TD
    Start["cbm_mcp_start_auto_index()"]
    HasDB{"cbm_store_has_project(session_project) ?"}
    Config["Check config.auto_index"]
    Enabled{"auto_index == true ?"}
    FileCount["Count files via cbm_discover_count_files()"]
    UnderLimit{"file_count <= auto_index_limit ?"}
    SetIndexing["Set index_status = 'indexing'"]
    PipelineLock["cbm_pipeline_try_lock()"]
    PipelineBusy["Skip: log 'pipeline_busy'"]
    RunPipeline["cbm_pipeline_run()"]
    SetReady["Set index_status = 'ready'"]
    SkipDisabled["Skip: log 'auto_index_disabled'"]
    SkipLimit["Skip: log 'too_many_files'"]
    Done["Return"]

    Start --> HasDB
    HasDB -- Yes --> SetReady --> PipelineLock
    HasDB -- No --> Config
    Config --> Enabled
    Enabled -- No --> SkipDisabled --> Done
    Enabled -- Yes --> FileCount --> UnderLimit
    UnderLimit -- No --> SkipLimit --> Done
    UnderLimit -- Yes --> SetIndexing --> PipelineLock
    PipelineLock -- No --> PipelineBusy --> Done
    PipelineLock -- Yes --> RunPipeline --> SetReady --> Done
```

**Key points:**

- Auto-index only triggers on projects that are not yet indexed.
- Disabled config or excess file count prevents indexing.
- If the pipeline lock is unavailable, indexing is skipped.
- Indexing status transitions inform clients about progress.

Sources: [src/mcp/mcp.c:1079-1149]()

---

## Index Status Tracking

### Status Values

The MCP server exposes an `index_status` string to clients indicating indexing progress or readiness:

| Value   | Description                            | Set By/When                                  |
|---------|------------------------------------|---------------------------------------------|
| ""      | Unknown or not indexed              | Default on server startup                    |
| "indexing" | Current indexing operation in progress | Set at pipeline run start [src/mcp/mcp.c:1110]()           |
| "ready" | Index complete and queries available| Set when pipeline completes or DB found [src/mcp/mcp.c:1139]() |

These values are used by clients and UIs to provide feedback.

### Tool Response Injection

The MCP server’s JSON-RPC handler (`cbm_mcp_handle_tool`) attaches the current `index_status` in relevant tool responses. The `index_status` tool explicitly reports the current state, including last activity timestamp if applicable.

Sources: [src/mcp/mcp.c:1820-1845]()

---

## Idle Indexed Store Eviction

To reduce resource consumption when no work is active, the MCP server implements an idle eviction mechanism to close unused SQLite stores.

### Eviction Logic

The function `cbm_mcp_server_evict_idle()` is periodically invoked during MCP server poll cycles and compares the current time with the last recorded activity timestamp on the store.

If the store has been idle beyond a configured timeout (default 60 seconds), it closes the store connection and releases associated resources.

```c
void cbm_mcp_server_evict_idle(cbm_mcp_server_t *srv, int timeout_s) {
    if (!srv->store) return;

    time_t now = time(NULL);
    if (now - srv->last_activity > timeout_s) {
        cbm_log_info("mcp.evict_idle", "project", srv->session_project);
        cbm_store_close(srv->store);
        srv->store = NULL;
    }
}
```

Activity timestamps are updated on every client request that touches the store, ensuring eviction only after use ceases.

Sources: [src/mcp/mcp.c:860-880](), [src/mcp/mcp.h:160-160]()

---

## Configuration Store Integration

The auto-index and session behavior respect user-level configuration stored in designated config JSON files, which the MCP server loads and saves through utility functions (`cbm_ui_config_load`, `cbm_ui_config_save`). This provides persistent control over root approval, indexing preferences, and limits.

Because server session roots depend on canonical paths and configuration grants, the workspace policy and grant store enforce breadth-based indexing boundaries separately (see `foundation/workspace.c/h`).

---

## Summary Diagram: Natural Language Concepts and Code Entities

```mermaid
graph TD
    NL1["Session Root Detection"]
    NL2["Auto-Index Decision"]
    NL3["Index Status Tracking"]
    NL4["Idle Eviction"]
    NL5["Config Store Integration"]

    CE1["cbm_mcp_list_roots()"]
    CE2["cbm_get_cwd()"]
    CE3["cbm_store_list_projects()"]
    CE4["session_once (once_flag)"]
    CE5["cbm_parse_file_uri()"]
    CE6["cbm_mcp_start_auto_index()"]
    CE7["cbm_discover_count_files()"]
    CE8["cbm_pipeline_try_lock()/unlock()"]
    CE9["index_status (char[])"]
    CE10["cbm_mcp_handle_tool()"]
    CE11["cbm_mcp_server_evict_idle()"]
    CE12["cbm_store_close()"]
    CE13["cbm_ui_config_load()/save()"]
    CE14["foundation/workspace_classify_root()"]

    NL1 -->|Calls| CE1
    NL1 -->|If no MCP roots| CE2
    NL1 -->|Fallback| CE3
    NL1 --> CE4
    NL1 --> CE5

    NL2 --> CE6
    NL2 --> CE7
    NL2 --> CE8
    NL2 --> CE13

    NL3 --> CE9
    NL3 --> CE10

    NL4 --> CE11
    NL4 --> CE12

    NL5 --> CE13
    NL5 --> CE14
```

---

# References and Important Locations

- **Session Detection & Auto-Index:** `src/mcp/mcp.c` lines ~1000-1150, 230-260, 860-880
- **Workspace policy:** `src/foundation/workspace.c/h`
- **Auto-Index Configuration:** `docs/CONFIGURATION.md` (config keys), `src/mcp/mcp_internal.h:47-48`
- **Index Status & Tool Handlers:** `src/mcp/mcp.c:1820-1845`
- **Idle Eviction:** `src/mcp/mcp.c:860-880`
- **Pipeline locking:** `src/mcp/mcp.c:1100-1120`
- **URI Parsing:** `src/mcp/mcp.c:1914-1940`

---

This detailed summary presents the key implementation points and data flows involved in session root management and automatic indexing within the MCP server.

---

# Page: Graph Visualization UI

# Graph Visualization UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ui/http_server.c](src/ui/http_server.c)
- [src/ui/http_server.h](src/ui/http_server.h)
- [src/ui/httpd.c](src/ui/httpd.c)
- [src/ui/httpd.h](src/ui/httpd.h)
- [src/ui/layout3d.c](src/ui/layout3d.c)
- [tests/test_httpd.c](tests/test_httpd.c)
- [tests/test_ui.c](tests/test_ui.c)

</details>



This section documents the **Graph Visualization UI** subsystem of the `codebase-memory-mcp` project. This optional component provides an interactive 3D graph visualization interface for the knowledge graph. It enables developers to explore nodes (code entities) and edges (relationships) spatially, with responsive filtering, highlighting, and detailed tooltips.

The UI subsystem consists of three tightly integrated layers that work together to provide a performant and user-friendly experience:
- An **embedded HTTP server** running locally, serving the frontend assets and providing a JSON-RPC bridge to backend MCP query services.
- A **3D graph layout engine** implemented in C, which computes node positions and visual encodings.
- A **React/Three.js-based frontend** that renders the graph interactively, allowing filtering, node detail viewing, and advanced UI controls.

Each of these layers is covered in a dedicated child page (see links below). This parent page provides a high-level overview of how the parts fit together.

---

## 1. Embedded HTTP Server

The embedded HTTP server is a native component implemented in C (`src/ui/http_server.c`) that listens on `127.0.0.1` for local connections only, ensuring that the UI is securely sandboxed to the local machine.

It runs in a background pthread, separate from the main MCP server threads, and encapsulates:
- An HTTP/1.1 transport layer with strict RFC 9112-compliant parsing (`src/ui/httpd.c`), enforcing policies like CRLF line endings, no keep-alive connections, and carefully limited request sizes.
- A routing layer that handles requests for static assets (embedded in the binary), JSON-RPC for MCP queries, and RESTful UI support endpoints like layout requests and project browsing.
- CORS policy enforcement permitting only requests originating from localhost origins, preventing remote websites from accessing the UI backend.

### Key Responsibilities:
- Serve embedded frontend assets such as `index.html`, CSS, and JS bundles (embedded via `embedded_assets.h`).
- Dispatch JSON-RPC requests on the `/rpc` endpoint to a dedicated read-only `cbm_mcp_server_t` instance with a separate SQLite connection to support concurrent UI queries.
- Provide REST endpoints for project lifecycle, indexing triggers, layout computations, and configuration retrieval.
- Detect and respond with user-preferred UI language settings (`en` or `zh`), falling back on HTTP `Accept-Language` headers or pinned config overrides.

The server maintains isolated thread-safe state, supports responsive stop and interrupt signals, and encapsulates UI project mutation coordination filtering calls through the global daemon lock when necessary.

For detailed technical information about the embedded server architecture, routing, JSON-RPC bridging, layout handling, UI config and OTLP trace ingestion, see the dedicated child page:  
**[Embedded HTTP Server and Layout](#5.9.1)**

---

## 2. 3D Graph Layout Engine

The 3D layout algorithm centers around organizing nodes spatially to reveal the structural and semantic relationships within the codebase graph. Implemented in C in `src/ui/layout3d.c`, its design combines structured heuristics with iterative physical simulation:

### High-Level Layout Strategy:
1. **Ring Placement by Directory Cluster**: Nodes are initially placed in a ring formation clustered by directory to create clean, logical groupings.
2. **Z-Axis Layering by Call Depth**: Node `z` positions represent their depth in call hierarchies, positioning entry points higher and callees below.
3. **Force-Based Local Optimization**: A refined simulation based on ForceAtlas2 with strong anchor springs gently pushes nodes while keeping them tethered near their initial anchor. This untangles overlaps without disrupting overall cluster structure.

### Performance Techniques:
- Uses a **Barnes-Hut Octree** with a theta parameter (`BH_THETA = 1.2`) to efficiently approximate node repulsions and scale to large graphs.
- Enforces node rendering limits configurable via the environment variable `CBM_UI_MAX_RENDER_NODES` to prevent browser overload.
- Visual encodings map node connectivity degree to iconic "stellar spectral types" (e.g., M dwarf for low degree, O blue giant for hubs), helping users quickly identify important nodes.

This layout engine is invoked internally by the embedded HTTP server to prepare spatial data sent to the frontend graph viewer.

For full details on the layout algorithm, constants, optimization parameters, and visual encoding rationale, see:  
**[Embedded HTTP Server and Layout](#5.9.1)** (layout3d section)

---

## 3. React/Three.js Frontend Application

The user-facing part of the graph visualization UI is a modern React application residing inside `graph-ui/`. It uses **React Three Fiber**, a React renderer for Three.js, to orchestrate real-time 3D rendering and interaction.

### Main Features:
- **GraphScene** is the root 3D canvas component managing cameras, lights, and overall scene lifecycle.
- **NodeCloud** renders graph nodes efficiently using GPU instancing to handle thousands of nodes with smooth performance.
- **EdgeLines** draws connecting edges cleanly in 3D space between nodes.
- **NodeLabels** and **NodeTooltip** provide informative textual labels and hover details.
- **FilterPanel** allows dynamic filtering of graph entities by properties such as node type and "dead code" status.
- **Sidebar** displays selected node details, project info, and supports search and navigation.
- **StatsTab** offers project-level health insights and Architecture Decision Record (ADR) management.
- **DisplaySettingsMenu** lets users tweak visual settings such as bloom intensity or glow effects.
- Support for internationalization (English and Chinese) via hooks and runtime language detection.

### State & Interaction:
- Per-project node budgets persist to local storage to manage rendering costs.
- Camera animations and idle rotations improve navigation and discovery.
- "Missed skeleton" display visually indicates incomplete indexing coverage.

This frontend communicates with the embedded HTTP server via REST and JSON-RPC endpoints to retrieve graph data and layout information.

For detailed component descriptions, interactivity patterns, hooks, testing, and the frontend asset embedding pipeline, see:  
**[Frontend Application (graph-ui)](#5.9.2)**

---

## Summary Diagram: Natural Language Query to Code Entity Visualization

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        User["User & UI Interaction"]
        Query["Queries & Commands"]
    end

    subgraph "Code Entity Space (Backend)"
        MCP["cbm_mcp_server_t (mcp.c)"]
        Store["cbm_store_t (store.c)"]
        Layout["3D Layout Engine (layout3d.c)"]
        HTTP["HTTP Server (http_server.c)"]
    end

    subgraph "Visualization Space (Frontend)"
        Tab["GraphTab.tsx"]
        Scene["GraphScene.tsx"]
        Cloud["NodeCloud.tsx"]
        Edges["EdgeLines.tsx"]
        Labels["NodeLabels.tsx"]
        Tooltip["NodeTooltip.tsx"]
    end

    User --> Query
    Query --> MCP
    MCP --> Store
    Store --> Layout
    Layout --> HTTP
    HTTP --> Tab
    Tab --> Scene
    Scene --> Cloud
    Scene --> Edges
    Scene --> Labels
    Scene --> Tooltip
```

---

## Summary Diagram: From Binary to Browser Components

```mermaid
flowchart LR
    subgraph "Native Binary (C)"
        Server["cbm_http_server_t\n(src/ui/http_server.c)"]
        Watcher["cbm_watcher_t\n(src/watcher/watcher.c)"]
        Transport["HTTP Transport Layer\n(src/ui/httpd.c)"]
        Layout3D["3D Layout Engine\n(src/ui/layout3d.c)"]
        EmbeddedAssets["Embedded Assets\n(src/ui/embedded_assets.h)"]
    end

    subgraph "Browser (React Frontend)"
        App["App (App.tsx)"]
        Tab["GraphTab (GraphTab.tsx)"]
        Stats["StatsTab (StatsTab.tsx)"]
        Filter["FilterPanel (FilterPanel.tsx)"]
        Sidebar["Sidebar (Sidebar.tsx)"]
        DisplayMenu["DisplaySettingsMenu (DisplaySettingsMenu.tsx)"]
    end

    Transport -->|HTTP/1.1| Server
    Server -->|Serves| EmbeddedAssets
    Server -->|JSON-RPC & REST| Layout3D
    Server -->|Monitors| Watcher
    App --> Tab
    App --> Stats
    Tab --> Filter
    Tab --> Sidebar
    Tab --> DisplayMenu
```

---

## Child Pages

To explore this subsystem in detail, see the following linked child pages:

- **[Embedded HTTP Server and Layout](#5.9.1)**  
  Covers the native HTTP server implementation using Mongoose-style sockets, routing, JSON-RPC dispatch, the 3D layout engine internals, config management, and integration with OpenTelemetry trace ingestion.

- **[Frontend Application (graph-ui)](#5.9.2)**  
  Details the React/Three.js frontend application architecture and components, including App, GraphTab, GraphScene, NodeCloud, EdgeLines, filter and sidebar panels, internationalization, tests, and the asset embedding shell pipeline.

---

## References and Sources

- Native C HTTP server and JSON-RPC route handlers: [src/ui/http_server.c:1-181]()
- HTTP/1.1 transport layer and socket handling: [src/ui/httpd.c:1-214](), [src/ui/httpd.h:1-148]()
- 3D graph layout algorithm and node visual encoding: [src/ui/layout3d.c:1-196]()
- HTTP server unit and integration tests: [tests/test_httpd.c:1-198]()
- UI configuration persistence tests: [tests/test_ui.c:28-225]()
- React frontend source (components and hooks): [graph-ui/src/components/](directory)
- Embedded UI assets embedding shell script: `scripts/embed-frontend.sh`

---

This page provides the high-level structure and relationships within the Graph Visualization UI subsystem; for implementation details, see the child pages linked above.

---

# Page: Embedded HTTP Server and Layout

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

# Page: Frontend Application (graph-ui)

# Frontend Application (graph-ui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graph-ui/package-lock.json](graph-ui/package-lock.json)
- [graph-ui/package.json](graph-ui/package.json)
- [graph-ui/src/App.test.tsx](graph-ui/src/App.test.tsx)
- [graph-ui/src/App.tsx](graph-ui/src/App.tsx)
- [graph-ui/src/components/ControlTab.tsx](graph-ui/src/components/ControlTab.tsx)
- [graph-ui/src/components/DisplaySettingsMenu.tsx](graph-ui/src/components/DisplaySettingsMenu.tsx)
- [graph-ui/src/components/EdgeLines.tsx](graph-ui/src/components/EdgeLines.tsx)
- [graph-ui/src/components/FilterPanel.tsx](graph-ui/src/components/FilterPanel.tsx)
- [graph-ui/src/components/GraphLoader.tsx](graph-ui/src/components/GraphLoader.tsx)
- [graph-ui/src/components/GraphScene.test.ts](graph-ui/src/components/GraphScene.test.ts)
- [graph-ui/src/components/GraphScene.tsx](graph-ui/src/components/GraphScene.tsx)
- [graph-ui/src/components/GraphTab.deadcode.test.tsx](graph-ui/src/components/GraphTab.deadcode.test.tsx)
- [graph-ui/src/components/GraphTab.selection.test.tsx](graph-ui/src/components/GraphTab.selection.test.tsx)
- [graph-ui/src/components/GraphTab.test.ts](graph-ui/src/components/GraphTab.test.ts)
- [graph-ui/src/components/GraphTab.tsx](graph-ui/src/components/GraphTab.tsx)
- [graph-ui/src/components/MissedCallout.tsx](graph-ui/src/components/MissedCallout.tsx)
- [graph-ui/src/components/NodeCloud.tsx](graph-ui/src/components/NodeCloud.tsx)
- [graph-ui/src/components/NodeDetailPanel.test.tsx](graph-ui/src/components/NodeDetailPanel.test.tsx)
- [graph-ui/src/components/NodeDetailPanel.tsx](graph-ui/src/components/NodeDetailPanel.tsx)
- [graph-ui/src/components/NodeTooltip.tsx](graph-ui/src/components/NodeTooltip.tsx)
- [graph-ui/src/components/Sidebar.tsx](graph-ui/src/components/Sidebar.tsx)
- [graph-ui/src/components/StatsTab.test.tsx](graph-ui/src/components/StatsTab.test.tsx)
- [graph-ui/src/components/StatsTab.tsx](graph-ui/src/components/StatsTab.tsx)
- [graph-ui/src/hooks/useGraphData.test.ts](graph-ui/src/hooks/useGraphData.test.ts)
- [graph-ui/src/hooks/useGraphData.ts](graph-ui/src/hooks/useGraphData.ts)
- [graph-ui/src/lib/colors.ts](graph-ui/src/lib/colors.ts)
- [graph-ui/src/lib/density.test.ts](graph-ui/src/lib/density.test.ts)
- [graph-ui/src/lib/density.ts](graph-ui/src/lib/density.ts)
- [graph-ui/src/lib/i18n.test.ts](graph-ui/src/lib/i18n.test.ts)
- [graph-ui/src/lib/i18n.ts](graph-ui/src/lib/i18n.ts)
- [graph-ui/src/lib/types.ts](graph-ui/src/lib/types.ts)
- [graph-ui/src/styles/globals.css](graph-ui/src/styles/globals.css)
- [graph-ui/vite.config.ts](graph-ui/vite.config.ts)
- [pkg/glama/Dockerfile](pkg/glama/Dockerfile)
- [pkg/glama/verify.sh](pkg/glama/verify.sh)
- [scripts/ci/ensure-defender.ps1](scripts/ci/ensure-defender.ps1)
- [scripts/gen-third-party-notices.sh](scripts/gen-third-party-notices.sh)
- [scripts/gen-ui-licenses.py](scripts/gen-ui-licenses.py)
- [scripts/license-gate-check-npm.py](scripts/license-gate-check-npm.py)
- [scripts/license-gate.sh](scripts/license-gate.sh)
- [test-infrastructure/Dockerfile.glibc22](test-infrastructure/Dockerfile.glibc22)
- [tests/test_security_gate_fail_closed.sh](tests/test_security_gate_fail_closed.sh)

</details>



The `graph-ui` module is the React-based frontend application providing a 3D interactive visualization of the code knowledge graph maintained by Codebase Memory MCP. It uses modern frontend technologies: React 19, Three.js with `@react-three/fiber` and `@react-three/drei`, Radix UI components, TailwindCSS for styling, and the Vite build system. The frontend renders nodes and edges of the knowledge graph, allowing users to filter, explore, and inspect graph data in an immersive way.

This documentation covers the core frontend components, their implementation details, data flow, key hooks, internationalization support, testing strategy, and the asset build pipeline.

---

## 1. Architecture and Component Overview

The frontend app is composed of several React components organized by UI concerns:

- **App** — Root component managing top-level routing (tabs and project selection) and version info.
- **GraphTab** — Central panel displaying the graph visualization and controls, managing filters, selection, and node budgets.
- **GraphScene** — The 3D scene using Three.js that renders node clouds, edge lines, labels, and tooltips.
- **NodeCloud** & **EdgeLines** — Specialized 3D rendering components that manage graph nodes and edges respectively.
- **FilterPanel** — UI controls to enable/disable display of node labels, edge types, status filters, and toggle missed skeleton view.
- **Sidebar** — Auxiliary panel for graph info and project metadata.
- **StatsTab** — Project indexing overview and management.
- **NodeDetailPanel** — Detailed information and metadata display for the currently selected graph node.
- **DisplaySettingsMenu** — Controls for adjusting visual display parameters such as node glow and bloom.
- **MissedCallout** — UI element for missed skeleton visualization toggle.
- **hooks/useGraphData** — Custom React hooks that drive data fetching, filtering, and budgeting.
- **lib/i18n** — Internationalization support.
- **vitest tests** — Comprehensive test coverage using Vitest and React Testing Library.

The assets are built and embedded with `embed-frontend.sh`, which packages the final static bundle into the native server.

### Principles

- **Modular React Components** implement UI pieces with a clean separation of concerns.
- **State & Hooks** centralized filtering, pagination, budgets, and data fetch control.
- **Three.js rendering pipeline** leveraging `react-three/fiber` and post-processing effects for immersive graph visualization.
- **Local storage persistence** for user panel widths and node rendering budgets.
- **Internationalization (i18n)** with English and Chinese messages.
- **Automated testing** via vitest with mocks and simulated DOM environment.
- **Efficient data handling** of large graph data via filtering and rendering limits.

---

```mermaid
flowchart TB
  subgraph FrontendApp["React Frontend Application (graph-ui)"]
    App["App (src/App.tsx)"]
    GraphTab["GraphTab (src/components/GraphTab.tsx)"]
    StatsTab["StatsTab (src/components/StatsTab.tsx)"]
    ControlTab["ControlTab"]

    subgraph Visualization["Graph Visualization"]
      GraphScene["GraphScene (src/components/GraphScene.tsx)"]
      NodeCloud["NodeCloud (src/components/NodeCloud.tsx)"]
      EdgeLines["EdgeLines (src/components/EdgeLines.tsx)"]
      NodeLabels
      NodeTooltip
    end

    FilterPanel["FilterPanel (src/components/FilterPanel.tsx)"]
    Sidebar["Sidebar (src/components/Sidebar.tsx)"]
    NodeDetailPanel["NodeDetailPanel (src/components/NodeDetailPanel.tsx)"]
    DisplaySettingsMenu["DisplaySettingsMenu (src/components/DisplaySettingsMenu.tsx)"]
    MissedCallout["MissedCallout (src/components/MissedCallout.tsx)"]

    hooks["useGraphData (src/hooks/useGraphData.ts)"]
    i18n["i18n (src/lib/i18n.ts)"]
    vitestTests["Vitest Test Suites"]

    App -->|switch tabs + projects| GraphTab
    App --> StatsTab
    App --> ControlTab

    GraphTab --> hooks
    GraphTab --> FilterPanel
    GraphTab --> GraphScene
    GraphTab --> Sidebar
    GraphTab --> NodeDetailPanel
    GraphTab --> DisplaySettingsMenu
    GraphTab --> MissedCallout

    GraphScene --> NodeCloud
    GraphScene --> EdgeLines
    GraphScene --> NodeLabels
    GraphScene --> NodeTooltip

    hooks --> GraphScene
    hooks --> FilterPanel

    App --> i18n

    vitestTests -. test coverage .-> GraphTab
    vitestTests -. test coverage .-> StatsTab
    vitestTests -. test coverage .-> GraphScene
    vitestTests -. test coverage .-> NodeDetailPanel
    vitestTests -. test coverage .-> i18n
  end
```

Sources:  
- `graph-ui/src/App.tsx` [33-159]()  
- `graph-ui/src/components/GraphTab.tsx` [1-170]()  
- `graph-ui/src/components/GraphScene.tsx` [1-207]()  
- `graph-ui/src/components/FilterPanel.tsx` [1-179]()  
- `graph-ui/src/lib/i18n.ts` [1-215]()  
- `graph-ui/src/components/StatsTab.tsx` [1-164]()  
- `graph-ui/src/hooks/useGraphData.ts` (not shown but key)  
- `graph-ui/src/components/NodeDetailPanel.tsx` (not shown but part of UI)  
- `graph-ui/src/components/NodeCloud.tsx` & `EdgeLines.tsx` (not fully shown)  

---

## 2. Core Components and Implementation Details

### 2.1 App (src/App.tsx)

- Manages top-level application state: currently active tab (graph, stats, control) and selected project.
- Reads the current route (query string `tab` and `project`) for bookmarkable URLs.
- Updates URL query parameters via `window.history.pushState` to preserve state.
- Fetches UI config to obtain server version for display.
- Renders the tab header and conditionally renders the selected tab's component.
- Uses the `useUiMessages` hook for i18n messages.

```tsx
// Excerpt: Reading route and switching tabs
function readRoute(): RouteState { ... }
const [route, setRoute] = useState<RouteState>(readRoute);

const navigate = useCallback((tab, project) => { ... });

return (
  <>
    <header>{/* Tabs, version display, project selection */}</header>
    <main>
      {activeTab === "graph" ? <GraphTab project={selectedProject} /> : ... }
    </main>
  </>
);
```

Sources: `graph-ui/src/App.tsx` [15-155]()


### 2.2 GraphTab (src/components/GraphTab.tsx)

- Primary UI tab that displays the 3D graph visualization, filters, and controls.
- Uses the `useGraphData` hook to fetch graph data for the selected project, managing loading, error, and progress states.
- Maintains internal state for:
  - Highlighted nodes
  - Selected path and selected node details
  - Camera target for fly-to animations
  - Repo metadata
  - Whether labels are shown
  - Display visual settings saved to localStorage
  - Panel widths (left/right)
  - Node rendering budget persisted per project
  - Filters enabled for node labels and edge types
  - Filters for dead code view and missed skeleton cluster toggle.
- Computes filtered graph data based on enabled filters and status masks.
- Handles committing user budget input with clamping and persistence.
- Passes filtered and filtered linked projects with offset data to `GraphScene`.
- Embeds components for sidebar, filter panel, detail panel, label display toggles.

Key functions:
- `loadWidth/saveWidth` persist panel widths in localStorage.
- `loadNodeBudget/saveNodeBudget` persist node rendering budget keyed by project.
- `commitBudget` applies new node budget after parsing and clamping.
- `formatGraphLimitNotice` shows a notice if graph is truncated by rendering limit.

```tsx
// Excerpt: Filtering nodes and edges by enabled labels, edge types, and status filters
const filteredData: GraphData | null = useMemo(() => {
  if (!data) return null;
  const statusOk = (n: GraphNode) => { ... };
  const paint = (n: GraphNode) => deadCodeView ? recolor : n;
  const keep = (n: GraphNode) => enabledLabels.has(n.label) && statusOk(n);

  const nodes = data.nodes.filter(keep).map(paint);
  const nodeIds = new Set(nodes.map(n => n.id));
  const edges = data.edges.filter(e => enabledEdgeTypes.has(e.type) && nodeIds.has(e.source) && nodeIds.has(e.target));

  // Also filter linked projects nodes, edges, and cross edges similarly
  ...
  return { ...data, nodes, edges, linked_projects };
}, [data, enabledLabels, enabledEdgeTypes, deadCodeView, showOnlyDead, hideEntryPoints, hideTests]);
```

Sources: `graph-ui/src/components/GraphTab.tsx` [1-170]()

### 2.3 GraphScene (src/components/GraphScene.tsx)

- The 3D canvas that renders the graph using Three.js via React bindings.
- Receives filtered graph data, missed skeleton data (as a satellite cluster), highlighted node IDs, camera target, display settings, and callbacks.
- Uses `Canvas` from `@react-three/fiber` specifying camera parameters, rendering options (DPR, antialiasing off for perf).
- Renders:
  - `EdgeLines` — lines between connected nodes with opacity and brightness controls.
  - `NodeCloud` — instanced points or spheres representing nodes with glow/boost parameters.
  - `NodeLabels` — optional label text near nodes.
- Missed skeleton cluster shown with reduced opacity.
- Handles mouse hovering and click events, notifying parent via callbacks.
- Implements smooth camera fly-to animation via the `CameraAnimator` component, easing camera position and controls target.
- Idle auto-rotation behavior is implemented to slowly orbit the camera after inactivity.
- Postprocessing bloom effects applied using `EffectComposer` and `Bloom` from `@react-three/postprocessing`.

```tsx
// Excerpt: CameraAnimator driving smooth fly-to on node selection
function CameraAnimator({ target, controlsRef }) {
  const { camera } = useThree();
  const progress = useRef(1); // animation progress 0..1

  useEffect(() => { if (target) { progress.current = 0; } }, [target]);
  useFrame(() => {
    if (!target || progress.current >= 1) return;
    progress.current = Math.min(1, progress.current + 0.02);
    const t = 1 - Math.pow(1 - progress.current, 3); // ease out cubic
    camera.position.lerp(target.position, t * 0.08);
    controlsRef.current?.target.lerp(target.lookAt, t * 0.08);
    controlsRef.current?.update();
  });
  return null;
}
```

Sources: `graph-ui/src/components/GraphScene.tsx` [1-207]()


### 2.4 FilterPanel (src/components/FilterPanel.tsx)

- React component rendering UI controls for node label filters, edge type filters, dead code view toggles, and missed skeleton toggle.
- Uses memoized counts of labels, edge types, and node status groups to display counts next to filter buttons.
- Provides "All" / "None" toggles to quickly select/deselect all filters.
- Implements visually styled checkbox buttons.
- Supports dead code filtering options like "show only dead", hide entry points/tests, and recoloring nodes by status.
- Displays a toggle control for the missed skeleton cluster.

Sources: `graph-ui/src/components/FilterPanel.tsx` [1-179]()


### 2.5 Sidebar, NodeDetailPanel, DisplaySettingsMenu, MissedCallout

- These components handle:
  - Display of detailed node information and metadata.
  - Visualization display parameters such as bloom and node glow.
  - Missed skeleton callout toggle and legend.
- They integrate closely with `GraphTab` state and callbacks.

(Specific details not fully shown in provided sources, but exist as part of the UI module.)

---

## 3. Data Flow and Interactions

- The `App` component manages which tab is active and what project is selected.
- `GraphTab` uses `useGraphData` hook to request graph data from backend for the selected project.
- `useGraphData` manages fetch, caching, loading, error, and progress states.
- When data is available, `GraphTab` computes derived filtered graph data based on user-enabled filters.
- `GraphScene` consumes filtered data and renders graphical nodes and edges.
- Users interact with `GraphScene` (e.g. clicking a node) to change `selectedNode` and camera target.
- `NodeDetailPanel` shows metadata for the selected node.
- `FilterPanel` and `DisplaySettingsMenu` emit filter and display change events to update `GraphTab` state.
- User preferences like panel widths and node rendering budget persist via `localStorage`.
- Dead-code view induces recoloring and additional filters on nodes.
- When node budget changes, `GraphTab` triggers a data fetch with the new limit.
- Missed skeleton satellite cluster is rendered beside the main graph as a ghost white cluster; it can be toggled visible/invisible.

```mermaid
sequenceDiagram
  participant User
  participant App
  participant GraphTab
  participant useGraphData
  participant GraphScene
  participant FilterPanel

  User->>App: Select project + tab "graph"
  App->>GraphTab: Render with project
  GraphTab->>useGraphData: Fetch graph data for project (node budget)
  useGraphData-->>GraphTab: Provide graph data (nodes/edges)
  GraphTab->>FilterPanel: Render filters with enabledLabels, enabledEdgeTypes
  User->>FilterPanel: Toggle label/edge filters
  FilterPanel-->>GraphTab: Updates filter sets
  GraphTab->>GraphScene: Render filtered nodes and edges
  User->>GraphScene: Hover/click node
  GraphScene-->>GraphTab: Update selected node + camera target
  GraphTab->>NodeDetailPanel: Show node details
  User->>GraphTab: Change node budget (input)
  GraphTab->>useGraphData: Fetch graph data with new limit
  useGraphData-->>GraphTab: Updated data
  GraphTab->>GraphScene: Rerender with new data
```

Sources: `graph-ui/src/App.tsx` [33-159](),  
`graph-ui/src/components/GraphTab.tsx` [1-170](),  
`graph-ui/src/hooks/useGraphData.ts` (not shown but essential)

---

## 4. Internationalization (i18n)

- Implemented in `src/lib/i18n.ts`.
- Supports English ("en") and Chinese ("zh").
- Messages are structured as nested objects keyed by language.
- Language detection fallback via HTTP `/api/ui-config`, browser language, or override.
- Provides `useUiMessages` hook to access current UI strings reactively.
- Includes typed message keys for tab names, buttons, labels, and tooltips.

```tsx
// Sample usage in components
const t = useUiMessages();
<button>{t.common.cancel}</button>
```

Sources: `graph-ui/src/lib/i18n.ts` [1-215]()


---

## 5. Testing

- Testing is based on Vitest with DOM environment enabled (`@vitest-environment jsdom`).
- Tests use `@testing-library/react` for component rendering, interaction, and assertions.
- Example: `StatsTab.test.tsx` mocks network fetches to `/rpc` and API endpoints, verifying UI behavior for:
  - Submitting new indexing requests.
  - Folder filtering and navigation.
  - Handling Windows drive paths and breadcrumbs.
- Other tests cover node selection, filtering, budget adjustment, and detail panel rendering.
- Tests ensure i18n message loading, route handling, and UI interactions behave as expected.

Sources:  
- `graph-ui/src/components/StatsTab.test.tsx` [1-176]()  
- `graph-ui/src/components/GraphTab.test.ts` (not fully extracted)  
- `graph-ui/src/hooks/useGraphData.test.ts` (not shown)  
- `graph-ui/src/lib/i18n.test.ts` (not shown)  

---

## 6. Asset Pipeline and Build System

- Source code is written in TypeScript with JSX.
- Uses Vite as the development/build tool (`vite.config.ts` present but not shown).
- Run scripts defined in `package.json`:
  - `dev` for local dev server
  - `build` for production build with `tsc` checks and Vite build
  - `preview` for local static serving
  - `test`, `test:watch`, and `test:coverage` for running Vitest suites.
- The `embed-frontend.sh` script packages the built frontend assets into the embedded HTTP server part of the MCP backend, enabling a single binary deployment with all static assets internally served.

```jsonc
// Extracted package.json dependencies
"dependencies": {
  "react": "^19.0.0",
  "react-dom": "^19.0.0",
  "three": "~0.183.0",
  "@react-three/fiber": "^9.5.0",
  "@react-three/drei": "^10.7.0",
  "@react-three/postprocessing": "^3.0.4",
  "radix-ui": "^1.4.3",
  "tailwind-merge": "^3.5.0",
  "clsx": "^2.1.1",
  "lucide-react": "^0.577.0"
}
```

Sources:  
- `graph-ui/package.json` [1-48]()  
- `graph-ui/package-lock.json` [1-66]()  

---

## Appendix: Bridging Natural Language with Code Entities

### Diagram 1: Mapping UI Concepts to Code Components

```mermaid
graph LR
  "Project Selection" --> "App.tsx:readRoute / navigate()"
  "Tab Switching" --> "App.tsx:tabs rendering (lines 76-80)"
  "Graph View" --> "GraphTab.tsx: data fetch, filtering, budget state"
  "Fetch Graph Data" --> "useGraphData.ts"
  "3D Rendering" --> "GraphScene.tsx + NodeCloud.tsx + EdgeLines.tsx"
  "Visual Filters" --> "FilterPanel.tsx:enabledLabels, enabledEdgeTypes"
  "Node Details" --> "NodeDetailPanel.tsx"
  "Display Settings" --> "DisplaySettingsMenu.tsx"
  "Localization" --> "i18n.ts: useUiMessages()"
  "Tests" --> "StatsTab.test.tsx, GraphTab.test.ts, useGraphData.test.ts"
```

### Diagram 2: Data Flow - User Action to Visualization Update

```mermaid
sequenceDiagram
  participant U as User
  participant A as App
  participant G as GraphTab
  participant H as useGraphData Hook
  participant F as FilterPanel
  participant S as GraphScene

  U->>A: Select project & tab
  A->>G: Render GraphTab with project
  G->>H: Fetch data (node budget)
  H-->>G: Deliver graph data
  G->>F: Update filter options from data
  U->>F: Toggle node label filter
  F-->>G: Report filter change
  G->>G: Compute filtered data
  G->>S: Render filtered 3D graph
  U->>S: Click node
  S-->>G: Update selected node and cameraTarget
  G->>Sidebar/NodeDetailPanel: Show node info
```

---

# Summary

The `graph-ui` frontend application is a sophisticated React/Three.js environment that enables seamless exploration and visualization of the code knowledge graph maintained by the MCP backend. Its modular architecture, extensive state management with hooks, persistent user preferences, flexible filtering, and immersive 3D rendering provide a performant and user-friendly interface. Internationalization and comprehensive testing ensure accessibility and robustness. The Vite-based asset pipeline supports modern development workflows and production embedding into the MCP server binary.

---

# Sources

- `graph-ui/src/App.tsx` [1-159]()  
- `graph-ui/src/components/GraphTab.tsx` [1-170]()  
- `graph-ui/src/components/GraphScene.tsx` [1-207]()  
- `graph-ui/src/components/FilterPanel.tsx` [1-179]()  
- `graph-ui/src/components/StatsTab.tsx` [1-164]()  
- `graph-ui/src/lib/i18n.ts` [1-215]()  
- `graph-ui/package.json` [1-48]()  
- `graph-ui/package-lock.json` [1-66]()  
- `graph-ui/src/components/StatsTab.test.tsx` [1-176]()

---

# Page: Foundation Layer

# Foundation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/arena.c](internal/cbm/arena.c)
- [internal/cbm/result_compact.c](internal/cbm/result_compact.c)
- [internal/cbm/vendored/verstable/verstable.h](internal/cbm/vendored/verstable/verstable.h)
- [scripts/fuzz.sh](scripts/fuzz.sh)
- [scripts/memwaste.sh](scripts/memwaste.sh)
- [src/foundation/compat_fs.c](src/foundation/compat_fs.c)
- [src/foundation/compat_fs.h](src/foundation/compat_fs.h)
- [src/foundation/compat_fs_internal.h](src/foundation/compat_fs_internal.h)
- [src/foundation/compat_thread.c](src/foundation/compat_thread.c)
- [src/foundation/compat_thread.h](src/foundation/compat_thread.h)
- [src/foundation/dump_verify.c](src/foundation/dump_verify.c)
- [src/foundation/dump_verify.h](src/foundation/dump_verify.h)
- [src/foundation/dyn_array.h](src/foundation/dyn_array.h)
- [src/foundation/hash_table.c](src/foundation/hash_table.c)
- [src/foundation/hash_table.h](src/foundation/hash_table.h)
- [src/foundation/sha256.c](src/foundation/sha256.c)
- [src/foundation/sha256.h](src/foundation/sha256.h)
- [src/foundation/str_util.c](src/foundation/str_util.c)
- [src/foundation/str_util.h](src/foundation/str_util.h)
- [src/git/git_context.c](src/git/git_context.c)
- [src/pipeline/worker_pool.c](src/pipeline/worker_pool.c)
- [tests/test_arena.c](tests/test_arena.c)
- [tests/test_dump_verify.c](tests/test_dump_verify.c)
- [tests/test_dump_verify_io.c](tests/test_dump_verify_io.c)
- [tests/test_git_context.c](tests/test_git_context.c)
- [tests/test_hash_table.c](tests/test_hash_table.c)
- [tests/test_helpers.h](tests/test_helpers.h)
- [tests/test_security.c](tests/test_security.c)
- [tests/test_str_util.c](tests/test_str_util.c)
- [tests/test_thread_stack_tls_contract.sh](tests/test_thread_stack_tls_contract.sh)

</details>



The Foundation Layer provides a suite of cross-cutting utilities fundamental to the operation and portability of the codebase-memory-mcp server. This includes abstractions for platform compatibility, filesystem and path handling, threading primitives, data structures such as hash tables and dynamic arrays, cryptographic hashing (SHA-256), data dump verification, string utilities, and Git repository context resolution.

---

## Purpose and Scope

The utilities in this layer abstract away platform-specific details, unify API usage across POSIX and Windows platforms, and provide reliable, safe, and performant implementations of common APIs required by higher-level subsystems. This enables consistent behavior and reduces boilerplate in the main indexing, server, and CLI code. The Foundation Layer is a leaf module without further subdivisions, focusing on technical detail for contributors and maintainers.

---

## Platform and Compatibility Abstractions

### Filesystem Compatibility (`compat_fs`)

The portable filesystem API in `compat_fs` wraps directory iteration, file operations, and command execution to smooth over differences between Windows and POSIX environments.

- **Directory Iteration**:
  - On POSIX, thin wrappers around `opendir`, `readdir`, `closedir`.
  - On Windows, implements `cbm_opendir`, `cbm_readdir`, `cbm_closedir` using `FindFirstFileW`/`FindNextFileW`.
  - Directories and file names are returned as UTF-8 strings with `cbm_dirent_t` entries, including attributes like `is_dir`.
  - Special entries `"."` and `".."` are automatically skipped.
  
- **File Metadata Query**:
  - `cbm_path_info_utf8` queries file attributes such as size, modification time, symlink status, and type.
  - Uses `GetFileAttributesExW` on Windows and analogous calls on POSIX.
  - Reports Unix epoch nanoseconds for modification times.

- **File Operations**:
  - Directory creation (`cbm_mkdir_p` / `cbm_mkdir_p_ex`) with symlink handling policies.
  - File deletion (`cbm_unlink`), removal of database sidecars (`cbm_remove_db_sidecars`).
  - Atomic rename operations with overwrite semantics (`cbm_rename_replace`).
  - File cloning or copying preferring instant clone on capable filesystems (`cbm_clone_or_copy_file`).
  - Canonicalizing paths (`cbm_canonical_path`) resolving symlinks and normalizing.
  - Exclusive lock files (`cbm_lockfile_open`) for mutual exclusion with kernel support.

- **Process Creation**:
  - Portable popen/pclose (`cbm_popen` / `cbm_pclose`) execute commands:
    - On POSIX, wraps `popen`.
    - On Windows, provides a custom `CreateProcessW` implementation to avoid handle inheritance leaks and deadlocks common with legacy `_popen`.  
      This isolates the child's standard output and prevents handle inheritance issues with sockets and other kernel handles in multi-threaded contexts.
  
```mermaid
flowchart TD
    subgraph Filesystem Compatibility Layer
        direction TB
        cbm_opendir["cbm_opendir(path)"]
        cbm_readdir["cbm_readdir(cbm_dir_t*)"]
        cbm_closedir["cbm_closedir(cbm_dir_t*)"]
        cbm_path_info_utf8["cbm_path_info_utf8(path, cbm_path_info_t*)"]
        cbm_popen["cbm_popen(cmd, mode)"]
        cbm_pclose["cbm_pclose(FILE*)"]
        cbm_mkdir_p["cbm_mkdir_p(path, mode)"]
        cbm_unlink["cbm_unlink(path)"]
        cbm_rename_replace["cbm_rename_replace(src, dst)"]

        cbm_opendir -->|Windows calls| FindFirstFileW
        cbm_readdir -->|Windows calls| FindNextFileW
        cbm_path_info_utf8 -->|Windows calls| GetFileAttributesExW
        cbm_popen -->|Windows calls| CreateProcessW (isolated handles)
    end
```

Sources: `src/foundation/compat_fs.c:1-200`, `src/foundation/compat_fs.h:1-140`

---

### Threading and Synchronization (`compat_thread`)

Threading abstractions unify thread creation, joining, and synchronization primitives.

- On POSIX:
  - Wraps `pthread_create`, `pthread_join`.
  - Uses `posix_memalign` for aligned allocations.
  - Thread stack size defaults to 8 MB to support deep recursion needed by indexing phases.
  - Implements per-thread allocator heap release using pthread thread-specific data destructors to avoid heap leaks.

- On Windows:
  - Uses `CreateThread` with a thread wrapper to call the user function.
  - Implements a TLS callback on `DLL_THREAD_DETACH` to clean up mimalloc allocator heaps.
  - Supports configurable thread stack size with environment override (`CBM_THREAD_STACK_MB`).
  - The custom `cbm_thread_create` function wraps the supplied function pointer and argument, allocating a small `win_thread_arg_t` context passed to the thread entrypoint.

This consistent threading interface supports worker pools and concurrency in indexing, daemon, and server operations.

```mermaid
flowchart TB
    subgraph Threading Abstraction
        direction TB
        cbm_thread_create["cbm_thread_create(...)"]
        cbm_thread_join["cbm_thread_join(...)"]
        thread_fn["User Thread Function"]

        cbm_thread_create -->|POSIX wraps| pthread_create
        cbm_thread_create -->|Windows wraps| CreateThread + TLS Callback

        CreateThread -.-> cbm_thread_detach_callback["DLL_THREAD_DETACH Handler"]
        cbm_thread_create --> thread_fn
        cbm_thread_join -->|WaitForSingleObject| ThreadHandle
    end
```

Sources: `src/foundation/compat_thread.c:1-182`

---

## String Utilities (`str_util`)

The `str_util` module offers a range of safe and arena-allocated string handling functions, implemented for platform-independent correctness and safety.

- Path operations:
  - `cbm_path_join` joins two components with a single slash separator, stripping redundant slashes.
  - `cbm_path_join_n` joins multiple path components.
  - `cbm_path_ext` returns the file extension (after last dot, ignoring dots in directories).
  - `cbm_path_base` returns the basename (after last slash).
  - `cbm_path_dir` returns the directory part (before last slash or "." if none).

- String predicates:
  - `cbm_str_starts_with`, `cbm_str_ends_with`, `cbm_str_contains`.

- String transformations:
  - `cbm_str_tolower` returns a lowercase copy.
  - `cbm_str_replace_char` replaces all occurrences of a character.
  - `cbm_str_strip_ext` strips the last extension.
  - `cbm_str_split` splits on a delimiter, returning an arena-allocated array.

- Shell argument validation:
  - `cbm_validate_shell_arg` checks a string for safe use within single-quoted shell arguments on POSIX and Windows, rejecting metacharacters like quotes, pipes, semicolons, dollars, backticks, redirection chars, newlines, etc.
  - `cbm_validate_shell_path_arg` extends validation for paths, including Windows-specific unsafe characters (`%!^`).

All returned strings are allocated using the supplied `CBMArena`, avoiding manual memory management.

```mermaid
flowchart TD
    subgraph String Utilities (str_util)
        CBMArena["CBMArena Allocation"]
        path_join["cbm_path_join(CBMArena*, base, name)"]
        path_ext["cbm_path_ext(path)"]
        path_base["cbm_path_base(path)"]
        path_dir["cbm_path_dir(CBMArena*, path)"]
        str_starts_with["cbm_str_starts_with(s, prefix)"]
        str_tolower["cbm_str_tolower(CBMArena*, s)"]
        str_replace_char["cbm_str_replace_char(CBMArena*, s, from, to)"]
        str_strip_ext["cbm_str_strip_ext(CBMArena*, path)"]
        str_split["cbm_str_split(CBMArena*, s, delim, *out_count)"]
        validate_shell["cbm_validate_shell_arg(s)"]

        path_join --> CBMArena
        path_dir --> CBMArena
        str_tolower --> CBMArena
        str_replace_char --> CBMArena
        str_strip_ext --> CBMArena
        str_split --> CBMArena
    end
```

Sources: `src/foundation/str_util.c:1-259`, `src/foundation/str_util.h:1-106`

---

## Hash Tables and Dynamic Arrays

The Foundation Layer provides generic implementations of hash tables and dynamic arrays, used throughout the server and indexing pipeline for efficient key-value mapping and flexible sequences respectively.

- **Hash Tables**:
  - Implemented in `hash_table.c` and declared in `hash_table.h`.
  - Support for open addressing and generic key-value pairs.
  - Provide robust hashing and resizing strategies.
  - Used to store symbol tables, indexing maps, and other lookup tables.

- **Dynamic Arrays**:
  - Defined in `dyn_array.h`.
  - Support variable-length arrays with automatic resizing.
  - Used extensively for collections during index extraction phases and result aggregation.

These data structures operate with minimal dependencies and are optimized for memory usage and speed.

Sources: `src/foundation/hash_table.c`, `src/foundation/hash_table.h`, `src/foundation/dyn_array.h`

---

## SHA-256 Hashing (`sha256`)

The Foundation Layer includes an in-process SHA-256 implementation per FIPS 180-4 to calculate cryptographic hashes for various integrity checks, avoiding external command dependencies.

Core features:

- `cbm_sha256_ctx` maintains state, a 256-byte message schedule buffer, and bit length.
- `cbm_sha256_init`, `cbm_sha256_update`, and `cbm_sha256_final` implement the hashing workflow with data streaming.
- One-shot convenience function `cbm_sha256_hex` computes lowercase hex digest for a buffer.
- HMAC-SHA-256 implementation `cbm_hmac_sha256` supports keyed message authentication.

The implementation is validated against NIST test vectors, uses stack scratch spaces to avoid ASan overhead, and securely zeroes out buffers after use to prevent key leakage.

```mermaid
flowchart TD
    SHA256Flow["SHA-256 Hashing Flow"]
    Init["cbm_sha256_init(cbm_sha256_ctx*)"]
    Update["cbm_sha256_update(cbm_sha256_ctx*, data, len)"]
    Final["cbm_sha256_final(cbm_sha256_ctx*, digest[32])"]
    Hex["cbm_sha256_hex(data, len, hex_out[65])"]
    HMAC["cbm_hmac_sha256(key, key_len, data, data_len, out)"]

    Init --> Update --> Final
    Hex -.-> Init
    Hex -.-> Update
    Hex -.-> Final
    HMAC -.-> Init
    HMAC -.-> Update
    HMAC -.-> Final
```

Sources: `src/foundation/sha256.c`, `src/foundation/sha256.h`

---

## Dump Verification (`dump_verify`)

This subsystem, declared in `dump_verify.h` and implemented in `dump_verify.c`, provides data consistency checks and serialized dump verification mechanisms used to validate persistent state saves and memory dumps.

- Supports checksumming binary dumps and verifying expected contents.
- Used to ensure index and cache integrity after serialization or state snapshotting.
- Test coverage via `tests/test_dump_verify.c`.

Sources: `src/foundation/dump_verify.c`, `src/foundation/dump_verify.h`

---

## Git Context (`git_context`)

The `git_context` module introspects Git repository details for project indexing and canonical path resolution.

- Exposes `cbm_git_context_t` struct capturing:
  - Whether the directory is a Git repo.
  - The canonical repository root directory.
  - Current HEAD information (branch, detached status).
  - Repository state flags and remotes.

- Provides `cbm_git_context_resolve(const char *path, cbm_git_context_t *out)` which:
  - Shells out to `git -C <path>` commands like `rev-parse`, `symbolic-ref`, and others to discover repository layout.
  - Normalizes paths for linked worktrees and subdirectory indexing.
  - Cleans trailing `/.git` from root paths.
  - Validates shell arguments to prevent injection vulnerabilities.

- Supports deriving safe slugs from branch names for consistent indexing identifiers.

```mermaid
flowchart LR
    subgraph Git Context Resolution
        nodeA["cbm_git_context_resolve(path, out)"]
        gitCmds["Invokes git commands:\n- git rev-parse --git-common-dir\n- git symbolic-ref HEAD\n- ..."]
        shellSafety["cbm_validate_shell_path_arg for path and args"]
        rootNormalization["Canonical root derivation\n(normalizes paths, strips /.git)"]
        outStruct["cbm_git_context_t\n{is_git, canonical_root, branch, detached, ...}"]

        nodeA --> gitCmds --> shellSafety --> rootNormalization --> outStruct
    end
```

Sources: `src/git/git_context.c:1-229`

---

# Summary Mermaid Diagram: Natural Language Concepts to Code Entities

```mermaid
graph LR
    A[Cross-Platform Filesystem] -->|Iterate filesystem| cbm_opendir["cbm_opendir"]
    A --> cbm_readdir["cbm_readdir"]
    A --> cbm_closedir["cbm_closedir"]
    A --> cbm_path_info_utf8["cbm_path_info_utf8"]

    B[Threading Abstraction] --> cbm_thread_create["cbm_thread_create"]
    B --> cbm_thread_join["cbm_thread_join"]
    B --> cbm_thread_detach["cbm_thread_detach"]

    C[String Utilities] --> cbm_path_join["cbm_path_join"]
    C --> cbm_str_tolower["cbm_str_tolower"]
    C --> cbm_validate_shell_arg["cbm_validate_shell_arg"]

    D[Hashing] --> cbm_sha256_hex["cbm_sha256_hex"]
    D --> cbm_hmac_sha256["cbm_hmac_sha256"]

    E[Git Context] --> cbm_git_context_resolve["cbm_git_context_resolve"]
    E --> cbm_git_context_t["cbm_git_context_t"]

    F[Data Structures] --> HashTable["Hash Table (hash_table.c/h)"]
    F --> DynArray["Dynamic Array (dyn_array.h)"]

    G[Dump Verification] --> dump_verify["dump_verify.c/h"]

    %% relations
    cbm_opendir -.->|uses| cbm_path_join
    cbm_git_context_resolve -.->|uses| cbm_validate_shell_arg
    cbm_thread_create -.->|uses| aligned_alloc
```

Sources: All above cited files

---

# Detailed Descriptions of Key Components

### 1. `compat_fs.c`

- Implements cross-platform directory iteration.
- On Windows, stores internal state in `cbm_dir_t` with `HANDLE find_handle` and `WIN32_FIND_DATAW`.
- Converts UTF-8 paths to wide strings and back with utility functions `cbm_path_to_wide` and `cbm_wide_to_utf8`.
- Skips `.` and `..` entries in directory reads.
- Implements safe `_popen` replacement on Windows that prevents leaking inheritable handles that cause deadlocks by:
  - Creating a restricted handle list via `PROC_THREAD_ATTRIBUTE_HANDLE_LIST`.
  - Setting `STARTUPINFOEXW` with specific pipe handles.
  - Logs a warning and returns NULL if isolation creation fails.
- Provides file info queries using `GetFileAttributesExW` and fills `cbm_path_info_t`.

### 2. `compat_thread.c`

- Provides `cbm_thread_create` which takes a stack size hint, clamping it with a floor for sanitized builds.
- Uses a thread wrapper on Windows to invoke user function and later call `mi_thread_done()` for heap cleanup on thread exit.
- Installs a TLS callback in `.CRT$XLB` section for more reliable cleanup than DllMain approach.
- On POSIX, uses pthread attributes for stack sizing and destructors to clean thread-specific resources.
- Provides `cbm_thread_join` and `cbm_thread_detach` with proper handle management.

### 3. `str_util.c`

- Path joins handle trimming trailing and leading slashes and insert a single '/'.
- Provides extensive null checks and empty string handling for robustness.
- Provides functions to get file extensions, base names, directory names, and split strings.
- String predicates ensure simple substring checks.
- `cbm_validate_shell_arg` rejects dangerous characters for shell escaping consistency, critical for safe external command invocation.

### 4. `sha256.c`

- Implements SHA-256 algorithm with constants and macros for bitwise operations.
- Message schedule uses a large context buffer to avoid expensive heap allocations in sanitizer builds.
- Hash computation done in 64-byte blocks with state updates.
- Finalization pads data and appends bit length.
- One-shot helper outputs hex digest.
- HMAC functions follow RFC 2104 using inner and outer pads.

### 5. `git_context.c`

- Validates repository paths for shell safety.
- Captures Git command output by building a `git -C <repo> <args>` command run via `cbm_popen`.
- Trims trailing newlines from output.
- Derives canonical root directory either directly (for git 2.31+ with absolute common-dir) or by realpath normalization.
- Generates a safe slug from branch name by replacing unsafe chars with dashes.
- Frees allocated resources in `cbm_git_context_free`.

---

# Conclusion

The Foundation Layer is foundational for portable, safe, and consistent core functionality that supports all higher-level modules in codebase-memory-mcp. It abstracts platform differences in filesystems and threading, provides essential data structures, security-focused string utilities, cryptographic functions, and integrates with Git repositories effectively. Understanding these modules is key for contributors developing or maintaining indexing, querying, or server components.

---

# Sources

- `src/foundation/compat_fs.c:1-200`  
- `src/foundation/compat_fs.h:1-140`  
- `src/foundation/compat_thread.c:1-182`  
- `src/foundation/str_util.c:1-259`  
- `src/foundation/str_util.h:1-106`  
- `src/foundation/sha256.c`  
- `src/foundation/sha256.h`  
- `src/git/git_context.c:1-229`  
- `src/foundation/hash_table.c` (not fully shown)  
- `src/foundation/hash_table.h` (not fully shown)  
- `src/foundation/dump_verify.c` (not fully shown)  
- `src/foundation/dump_verify.h` (not fully shown)  
- `src/foundation/dyn_array.h` (not fully shown)

---

# Page: Language Support

# Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [docs/llms.txt](docs/llms.txt)
- [docs/robots.txt](docs/robots.txt)
- [docs/sitemap.xml](docs/sitemap.xml)
- [internal/cbm/cbm.c](internal/cbm/cbm.c)
- [internal/cbm/cbm.h](internal/cbm/cbm.h)
- [internal/cbm/extract_calls.c](internal/cbm/extract_calls.c)
- [internal/cbm/extract_defs.c](internal/cbm/extract_defs.c)
- [internal/cbm/extract_unified.c](internal/cbm/extract_unified.c)
- [internal/cbm/helpers.c](internal/cbm/helpers.c)
- [internal/cbm/helpers.h](internal/cbm/helpers.h)
- [internal/cbm/lang_specs.c](internal/cbm/lang_specs.c)
- [pkg/npm/README.md](pkg/npm/README.md)
- [tests/repro/repro_grammar_config.c](tests/repro/repro_grammar_config.c)
- [tests/test_extraction.c](tests/test_extraction.c)
- [tests/test_index_resilience.c](tests/test_index_resilience.c)
- [tests/test_parse_coverage.c](tests/test_parse_coverage.c)

</details>



This document details the language support subsystem within the **codebase-memory-mcp** project. The subsystem provides comprehensive parsing, extraction, and semantic mapping for **162 supported languages** using vendored Tree-sitter grammars combined with Hybrid LSP semantic type resolution for select languages.

It covers a high-level overview of:

- The broad language coverage and structure of language specifications.
- The `LanguageSpec` data structure mapping AST node types to code semantic entities.
- The hybrid layered LSP integration for advanced semantic resolution in key languages.
- How AST node types are interpreted within the extraction pipeline.
- Support for embedded languages and custom grammars.
- Links to more detailed child pages on type inference, grammar tooling, and language coverage contracts.

This page serves as a parent overview and links down for detailed technical information.

---

## Supported Languages

**codebase-memory-mcp** supports **162 languages** across a spectrum including traditional programming languages, scientific/math languages, domain-specific infrastructure formats, and markup/configuration languages.

Languages range from mainstream programming languages like Go, Python, TypeScript, Java, C/C++, PHP, Rust, Kotlin, and C#—all with rich AST-based extraction and semantic graph support—to specialized languages like Lean, Magma, Form, and Wolfram for scientific computing.

Infrastructure and configuration languages such as Dockerfile, Kubernetes manifests, Kustomize overlays, Terraform (HCL), Nix, and others are supported via either native parsing or infra-specific extraction patterns.

This extensive coverage is fully enumerated in the `CBMLanguage` enum in [`internal/cbm/cbm.h`](internal/cbm/cbm.h:22-192) and registered with their Tree-sitter grammars and extraction specifications in [`internal/cbm/lang_specs.c`](internal/cbm/lang_specs.c:6-141).

The project statically links vendored Tree-sitter grammars for all languages, enabling fast native parsing without external dependencies.

Sources: [internal/cbm/cbm.h:22-192](), [internal/cbm/lang_specs.c:6-141]()

---

## Language Detection

Language detection uses a multi-pass heuristic to map file paths to language enums for parsing:

- **Extension-based detection:** Uses a binary search table on file extensions to detect the language.
- **Disambiguation:** Supports special cases where extensions collide, e.g., `.m` files could be Objective-C, Magma, or MATLAB. The system performs content checks to disambiguate [src/discover/language.c:183]() (Note: file not shown but referenced).
- **Filename-based detection:** Recognizes special file names such as `Dockerfile`, `Makefile`, and `kustomization.yaml` when no extension is present [src/discover/language.c:259-270]().
- **Infrastructure heuristics:** Specialized detection helpers analyze content markers such as `apiVersion` for Kubernetes manifests or `.env` style files.

This detection supports robust and high-coverage language assignment before extraction.

**Language Detection Flow:**
```mermaid
flowchart TD
    "File Path" --> B{"Has Extension?"}
    B -->|Yes| C["Check EXT_TABLE (Binary Search)"]
    B -->|No| D["Check filenameToLanguage map"]
    C --> E{"Disambiguation Needed?"}
    E -->|Yes| F["Check content (.m: ObjC/Magma/Matlab)"]
    D --> G{"Language Spec Found?"}
    F --> G
    G -->|Yes| H["Return CBMLanguage Enum"]
    G -->|No| I["Skip or use fallback"]
```

Sources: [src/discover/language.c:30-282](), [src/discover/language.c:183](), [src/discover/language.c:259-270]()

---

## LanguageSpec Structure

At the core of each supported language is a **`CBMLangSpec`** structure which describes:

- The Tree-sitter `TSLanguage` parser factory function for that language.
- Arrays of AST node type names corresponding to semantic categories:
  - Function definitions
  - Class/type definitions
  - Call expressions
  - Import declarations
  - Variable declarations
  - Decorators and attributes
- Embedded languages inside the host language (e.g. JavaScript inside Vue `<script>` or Svelte files) represented via `CBMEmbeddedLangSpec`.

This abstraction allows the unified extraction engine to detect and map AST nodes to knowledge graph nodes consistently across many languages.

**CBMLangSpec and Embedded Specs:**
```mermaid
classDiagram
    class CBMLangSpec {
        +CBMLanguage language
        +char** function_node_types
        +char** class_node_types
        +char** call_node_types
        +char** import_node_types
        +char** variable_node_types
        +char** decorator_node_types
        +CBMEmbeddedLangSpec* embedded_imports
        +TSLanguage* ts_factory()
    }
    class CBMEmbeddedLangSpec {
        +char* script_node_type
        +char* content_node_type
        +CBMLanguage embedded_language
    }
    CBMLangSpec *-- CBMEmbeddedLangSpec
```

The lists of node type strings correspond to Tree-sitter grammar node kinds recognized as particular semantic entities during extraction, enabling flexible per-language adaptation.

Sources: [internal/cbm/lang_specs.h:1-50](), [internal/cbm/lang_specs.c:7-20]()

---

## AST Node Mappings and Specialized Extraction Rules

The extraction system associates AST nodes to code entities and semantic graph nodes guided by the LanguageSpec.

Notable specialized extraction behaviors include:

- **C/C++ preprocessor macros:** Macros are extracted as standalone `Macro` nodes to capture architectural aspects defined by compiler directives, which can constitute a large fraction of codebase nodes (e.g., the Linux kernel) [tests/test_extraction.c:140-178]().
- **R language support:** Implements logic for `box::use` imports and function call disambiguation for the R ecosystem [tests/test_extraction.c:120-150]().
- **Lisp-family languages:** Special cases to differentiate `def` forms from regular calls where needed, preserving semantic clarity [internal/cbm/extract_unified.c:100-113]().
- **Elixir:** Robust processing of `def`, `defp`, and `defmacro` nodes with scope tracking [internal/cbm/extract_unified.c:110-115]().
- **Lean 4:** Implements `lean_is_in_type_position` to differentiate calls inside type annotations, avoiding spurious call extraction from type hints [internal/cbm/extract_calls.c:100-140]().
- **Go:** Supports resolving chained selectors (e.g., `pb.NewFooClient(conn).GetBar`) into single semantic call names to maintain accuracy in call graphs [internal/cbm/extract_calls.c:140-162]().
- **Python:** Parameter lexical scoping tracks name bindings live to avoid false call edges caused by shadowing params [internal/cbm/extract_unified.c:90-130], [internal/cbm/lang_specs.c:80-100]().

This facilitates precise, semantically-accurate extraction across language paradigms.

Sources: [internal/cbm/extract_defs.c:88-130](), [internal/cbm/extract_calls.c:90-162](), [internal/cbm/extract_unified.c:90-130](), [tests/test_extraction.c:120-178]()

---

## Hybrid LSP Layer

For a subset of ten high-priority languages, a **Hybrid LSP** (Language Server Protocol) type inference layer complements the tree-sitter syntactic extraction. It provides:

- Advanced semantic resolution of calls beyond purely syntactic matching.
- Cross-file and module resolution using language-specific inference.
- Maintenance of a `CBMTypeRegistry` that records symbol types and lookup results.
- Confidence scoring for resolved calls and edges, filtering ambiguous results.
- Negative memoization to cache failed resolutions, improving performance.
- Specialized implementations for Python, TypeScript/JavaScript, Go, C, C++, C#, Java, Kotlin, Rust, PHP, and Perl.

This layer leverages language-specific logic (e.g., import aliasing, object method dispatch, import-binder resolution) to generate `CBMResolvedCall` graph nodes with enhanced precision.

For an in-depth view, see the child page [LSP-Style Type Inference](#6.1).

---

## Grammar Tooling and Custom Grammars

The project vendors all Tree-sitter grammar sources directly inside the repository under internal/cbm/, including:

- Official grammars for all supported languages compiled into the binary.
- Custom in-repo grammars for symbolic math languages like `form` and `magma`.
- Audit tooling in scripts (`audit-grammar-security.sh`) for license compliance and checksum verification.
- Adaptations and extensions to grammars to fit project extraction needs.

The grammar tooling supports safe, fast parsing with safeguards such as AST traversal depth bounds to avoid stack overflow or pathological input issues [internal/cbm/extract_defs.c:20-45]().

For detailed grammar management, see the [Grammar Tooling and Custom Grammars](#6.2) child page.

Sources: [internal/cbm/lang_specs.c:70-80](), [internal/cbm/extract_defs.c:28-41]()

---

## Language Coverage Contracts

To ensure extraction completeness and stability:

- The system enforces per-language coverage contracts verified by dedicated tests.
- Contracts monitor the count of recognized node types, expected label invariants, and parse completeness flags.
- Coverage probes and repro suites enforce invariants that no semantic node category is missing or erroneously dropped.
- Tests such as `test_lang_contract.c` detect regressions early.

These contracts maintain extraction quality across the 160+ languages, especially as grammars evolve.

For details, see the [Language Coverage Contracts](#6.3) child page.

---

## Bridging Natural Language Space to Code Entity Space

Two diagrams illustrate how natural language code files and user input map via language detection and semantic analysis into code entities represented as nodes in the knowledge graph.

### 1. Language Detection to Extraction Mapping

```mermaid
flowchart LR
    "User File ('main.go')" -- "Detected as CBM_LANG_GO" --> "CBMLangSpec (Go)"
    "CBMLangSpec (Go)" -- "Defines" --> "function_declaration [func_decl]"
    "CBMLangSpec (Go)" -- "Defines" --> "call_expression [call_expr]"
    "Tree-sitter AST" -- "Match Node Types" --> "Extraction Engine"
    "Extraction Engine" -- "Create" --> "Function Node: 'main'"
    "Extraction Engine" -- "Create" --> "CALLS Edge: 'main' -> 'fmt.Printf'"
```

This shows how a user file is detected as a language, parsed to a tree, matched against language-specific node sets, and extracted as graph entities.

### 2. Python Hybrid LSP Resolution Entity Mapping

```mermaid
flowchart TD
    "Python Code" -- "Import: 'import os'" --> "py_lsp_add_import('os')"
    "py_lsp_add_import('os')" -- "Binds 'os' as MODULE in Scope" --> "Symbol Table"
    "Code: 'os.getcwd()'" -- "py_eval_expr_type" --> "Resolved Call (os.getcwd)"
    "Resolved Call" -- "cbm_emit_resolved_call()" --> "CBMResolvedCall (SQLite Graph Edge)"
    "CBMResolvedCall" -- "Confidence: 0.95" --> "Graph Database"
```

This illustrates how the Hybrid LSP layer refines semantics for calls with import aliasing, producing highly confident call edges in the code knowledge graph.

---

## See Also (Child Pages)

- [LSP-Style Type Inference](#6.1) — Detailed architecture and per-language LSP implementations, including confidence scoring and benchmarks.
- [Grammar Tooling and Custom Grammars](#6.2) — Vendored Tree-sitter grammars, auditing tools, and custom language grammar integration.
- [Language Coverage Contracts](#6.3) — Mechanisms and tests enforcing language extraction guarantees and label invariants.

---

This overview highlights **codebase-memory-mcp**'s robust language layering: fast syntax parsing via Tree-sitter for 160+ languages, augmented by semantic type resolution for a hybrid precise indexing, enabling sub-millisecond query responses and richer code intelligence.

Sources:  
[internal/cbm/lang_specs.c:6-141](), [internal/cbm/cbm.h:22-192](), [src/discover/language.c:30-282](), [internal/cbm/lang_specs.h:1-50](), [internal/cbm/extract_defs.c:88-130](), [internal/cbm/extract_calls.c:90-162](), [internal/cbm/extract_unified.c:90-130](), [tests/test_extraction.c:120-178]()

---

# Page: LSP-Style Type Inference

# LSP-Style Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/lsp/c_lsp.c](internal/cbm/lsp/c_lsp.c)
- [internal/cbm/lsp/c_lsp.h](internal/cbm/lsp/c_lsp.h)
- [internal/cbm/lsp/cs_lsp.c](internal/cbm/lsp/cs_lsp.c)
- [internal/cbm/lsp/generated/php_stdlib_data.c](internal/cbm/lsp/generated/php_stdlib_data.c)
- [internal/cbm/lsp/generated/python_stdlib_data.c](internal/cbm/lsp/generated/python_stdlib_data.c)
- [internal/cbm/lsp/java_lsp.c](internal/cbm/lsp/java_lsp.c)
- [internal/cbm/lsp/java_lsp.h](internal/cbm/lsp/java_lsp.h)
- [internal/cbm/lsp/kotlin_lsp.c](internal/cbm/lsp/kotlin_lsp.c)
- [internal/cbm/lsp/kotlin_lsp.h](internal/cbm/lsp/kotlin_lsp.h)
- [internal/cbm/lsp/lsp_neg_memo.h](internal/cbm/lsp/lsp_neg_memo.h)
- [internal/cbm/lsp/perl_lsp.c](internal/cbm/lsp/perl_lsp.c)
- [internal/cbm/lsp/perl_lsp.h](internal/cbm/lsp/perl_lsp.h)
- [internal/cbm/lsp/php_lsp.c](internal/cbm/lsp/php_lsp.c)
- [internal/cbm/lsp/php_lsp.h](internal/cbm/lsp/php_lsp.h)
- [internal/cbm/lsp/py_lsp.c](internal/cbm/lsp/py_lsp.c)
- [internal/cbm/lsp/py_lsp.h](internal/cbm/lsp/py_lsp.h)
- [internal/cbm/lsp/rust_lsp.c](internal/cbm/lsp/rust_lsp.c)
- [internal/cbm/lsp/rust_lsp.h](internal/cbm/lsp/rust_lsp.h)
- [internal/cbm/lsp/ts_lsp.c](internal/cbm/lsp/ts_lsp.c)
- [internal/cbm/lsp/ts_lsp.h](internal/cbm/lsp/ts_lsp.h)
- [internal/cbm/lsp/type_registry.c](internal/cbm/lsp/type_registry.c)
- [internal/cbm/lsp/type_registry.h](internal/cbm/lsp/type_registry.h)
- [internal/cbm/lsp/type_rep.c](internal/cbm/lsp/type_rep.c)
- [internal/cbm/lsp/type_rep.h](internal/cbm/lsp/type_rep.h)
- [internal/cbm/lsp_all.c](internal/cbm/lsp_all.c)
- [internal/cbm/vendored/ts_runtime/src/stack.c](internal/cbm/vendored/ts_runtime/src/stack.c)
- [scripts/gen-py-stdlib.py](scripts/gen-py-stdlib.py)
- [src/foundation/sanitized.h](src/foundation/sanitized.h)
- [tests/test_c_lsp.c](tests/test_c_lsp.c)
- [tests/test_cs_lsp_bench.c](tests/test_cs_lsp_bench.c)
- [tests/test_perl_lsp.c](tests/test_perl_lsp.c)
- [tests/test_php_lsp.c](tests/test_php_lsp.c)
- [tests/test_py_lsp.c](tests/test_py_lsp.c)
- [tests/test_py_lsp_bench.c](tests/test_py_lsp_bench.c)
- [tests/test_py_lsp_stress.c](tests/test_py_lsp_stress.c)
- [tests/test_rust_lsp.c](tests/test_rust_lsp.c)
- [tests/test_stack_overflow.c](tests/test_stack_overflow.c)
- [tests/test_ts_lsp.c](tests/test_ts_lsp.c)
- [tests/test_type_rep.c](tests/test_type_rep.c)

</details>



The LSP-style type inference subsystem implements Pass 3 (Call Resolution) of the indexing pipeline in the codebase-memory-mcp (CBM) project. It provides language-specific semantic binding and expression type evaluation that simulates the behavior of language servers under the Language Server Protocol (LSP). This enables precise resolution of function/method calls, member accesses, and associated type information within indexed source code.

This page details the core components—including the `CBMTypeRegistry`, core type representations and lexical scopes—and surveys language-specific implementations for Python, C/C++, TypeScript, Go, C#, PHP, Java, Kotlin, Rust, and Perl. It further explains resolution modes, negative memoization to avoid redundant work, confidence scoring for resolved edges, and robustness benchmarks.

---

## Architecture and Data Flow

The system revolves around building and querying `CBMTypeRegistry` instances representing known types and functions, combined with lexical scopes that model visibility and bindings within the current source context.

### High-Level Pipeline Stages

1. **Registry Initialization and Finalization**  
   Load type and function definitions from the file's AST and combine them with project-wide registries or standard library seed data to create a lookup table of functions and types indexed by qualified names (QNs). Finalize by building hash bucket indices for efficient O(1) lookup in call resolution [internal/cbm/lsp/type_registry.h:77-114](), [internal/cbm/lsp/type_registry.c:30-193]().

2. **Import and Namespace Binding**  
   Recognize imports, namespace usages, and `use` declarations (depending on language) and bind them to locally scoped names. This allows unqualified identifiers in the source to map to fully qualified definitions in the registry [internal/cbm/lsp/py_lsp.c:6-12](), [internal/cbm/lsp/c_lsp.c:78-98](), [internal/cbm/lsp/php_lsp.c:156-173]().

3. **AST Traversal with Lexical Scope Management**  
   Recursively walk the language-specific AST, maintaining a lexical scope chain (`CBMScope`). Bind locals, parameters, and imports as the tree is traversed. The scope chain is managed via push/pop semantics that match source nesting [internal/cbm/lsp/py_lsp.c:144-150](), [internal/cbm/lsp/c_lsp.c:73](), [internal/cbm/lsp/php_lsp.c:150]().

4. **Expression Type Evaluation and Cache**  
   Evaluate expressions into `CBMType` representations using language-specific recursive evaluators with depth and work budgets to prevent infinite recursion or pathological cases. Results are memoized per node to avoid redundant re-computation except for degraded results [internal/cbm/lsp/ts_lsp.c:77-150](), [internal/cbm/lsp/py_lsp.c:151-152](), [internal/cbm/lsp/type_rep.c]().

5. **Call and Member Resolution**  
   When calls or member accesses are encountered, the system queries the type registry and current scope for matching functions or methods by name, matching argument counts and type compatibility. Overload sets, inheritance, interfaces, generics, and language idioms are handled per language. Successful matches emit `CBMResolvedCall` entries tagged with confidence scores [internal/cbm/lsp/type_registry.h:108-111](), [internal/cbm/lsp/kotlin_lsp.c:14-35](), [internal/cbm/lsp/java_lsp.c:52-78]().

6. **Emission of Typed Call Graph Edges**  
   Resolved calls produce intermediate graph edges recording caller and callee QNs, resolution strategy, and confidence. Unresolved or ambiguous calls are still included for diagnostics but filtered by downstream graph phases [internal/cbm/lsp/py_lsp.c:157-158](), [src/pipeline/lsp_resolve.h:35-53]().

---

### Natural Language Space to Code Entity Space Mapping

This diagram illustrates how natural programming constructs are translated by the system into internal CBM registry and graph entities:

```mermaid
graph TD
  subgraph NaturalLanguageSpace["Natural Language / Source Space"]
    NL_VarAssign["Variable Assignment (e.g. 'x = Foo()')"]
    NL_MethodCall["Method Call ('x.bar()')"]
    NL_Imports["Imports / Use Clauses"]
  end

  subgraph CodeEntitySpace["Code Entity Space (Internal CBM)"]
    CE_Scope["CBMScope: Bind 'x' to NAMED('Foo')"]
    CE_Registry["CBMTypeRegistry: Lookup 'Foo.bar' method"]
    CE_ResolvedCall["CBMResolvedCall: caller='main', callee='Foo.bar'"]
  end

  NL_VarAssign --> CE_Scope
  NL_MethodCall --> CE_Registry
  NL_Imports --> CE_Scope
  CE_Scope --> CE_Registry
  CE_Registry --> CE_ResolvedCall
```

Sources: [internal/cbm/lsp/py_lsp.c:144-158](), [internal/cbm/lsp/type_registry.h:77-114]()

---

## Core Components

### CBMTypeRegistry

- **Purpose:** Holds all known types (`CBMRegisteredType`) and functions (`CBMRegisteredFunc`) with fully qualified names (QNs). Supports multi-level lookups with optional fallback registries for cross-file or cross-package resolution.
- **Lookup Indices:** Uses FNV-1a 64-bit hashes, stored in bucket arrays and chained hash entries, for fast exact QN queries on functions, types, and methods (keyed by receiver type and method name) [internal/cbm/lsp/type_registry.c:40-120]().
- **Aggregated Function Metadata:** Includes language-specific flags (e.g., Python decorators or Rust trait impl flags) and signature data to accurately model callable behavior [internal/cbm/lsp/type_registry.h:10-43]().
- **Type Metadata:** Stores field names/types, embedded types, methods, interface/object flags, generics, and constraints for advanced type reasoning [internal/cbm/lsp/type_registry.h:45-67]().
- **Method Overload Sets:** Methods are indexed by (receiver_type, short_name), allowing resolution among overloaded methods [internal/cbm/lsp/type_registry.c:73-115]().
- **Finalization:** The registry builds multiple indices upon completion to optimize performance for the resolution passes [internal/cbm/lsp/type_registry.c:42-193]().

---

### Type Representation (`type_rep.c`)

- **CBMType Tagged Union:** Represents types such as `CBM_TYPE_NAMED` (with QN), `CBM_TYPE_FUNC` (function signatures), `CBM_TYPE_TEMPLATE` (generics), `CBM_TYPE_UNION` (union types for Python/TS), and `CBM_TYPE_LITERAL` (for literal constant types) [internal/cbm/lsp/type_rep.h:118-125]().

- **Recursive Structure:** Types may contain nested types (e.g., function parameters, generic arguments) allowing complex type expressions to be modeled accurately.

- **Type Kind Safety:** Helper functions ensure safe access and default to `CBM_TYPE_UNKNOWN` when type info is missing [internal/cbm/lsp/c_lsp.c:9-13]().

---

### Lexical Scopes and Memoization (`scope.c`)

- **Scope Chain:** `CBMScope` objects form a stack representing lexical nesting. Bindings are added via `cbm_scope_push` and `cbm_scope_pop` during AST traversal [internal/cbm/lsp/scope.c](), [internal/cbm/lsp/py_lsp.c:144-150](), [internal/cbm/lsp/c_lsp.c:73]().

- **Bump Generation for Cache Invalidation:** To accommodate memoized type evaluation that may cache stale bindings, language implementations can bump scope generations on binding changes for cache consistency [internal/cbm/lsp/py_lsp.c:120-130]().

- **Negative Memoization:** Some LSP implementations (notably TS) maintain memo caches for expression types keyed by AST node IDs. Degraded or truncated evaluations do not write to cache to avoid premature freezing of results [internal/cbm/lsp/ts_lsp.c:70-110]().

---

## Language-Specific Implementations

Each supported language provides an implementation of the LSP semantic pass conforming to a similar architectural pattern but with idiomatic handling.

| Language       | Source File               | Key Features & Notes                                                                                              |
|----------------|---------------------------|------------------------------------------------------------------------------------------------------------------|
| **Python**     | `py_lsp.c`                | MRO-aware attribute lookup, decorators (`@property`, `@classmethod`), builtins injection, negative memoization, recursive type evaluator [internal/cbm/lsp/py_lsp.c:1-154]() |
| **C/C++**      | `c_lsp.c`                 | `using` namespace/decls, smart pointer support (`unique_ptr`, `shared_ptr`), namespace aliasing, type simplification [internal/cbm/lsp/c_lsp.c:1-150]() |
| **TypeScript** | `ts_lsp.c`                | Full expression evaluation with union types, template instantiation, optional chaining, JSDoc fallback, Bounded type budgets, expression-type memo [internal/cbm/lsp/ts_lsp.c:1-152]() |
| **Go**         | `go_lsp.c`                | Interface satisfaction, package-level symbol mapping, method sets, type embedding, cross-file registry chaining |
| **C#**         | `cs_lsp.c`                | Class/interface resolution, generics, method overload resolution, namespaces                                     |
| **PHP**        | `php_lsp.c`               | PSR-4 mapping, `use` clause resolution, typed parameters, PHPDoc-based fallback for variable types, magic method emission [internal/cbm/lsp/php_lsp.c:1-150]() |
| **Java**       | `java_lsp.c`              | JLS specs-based scope and type resolution, method overload tie-breaking, super calls, boxing of primitives [internal/cbm/lsp/java_lsp.c:1-137]() |
| **Kotlin**     | `kotlin_lsp.c`            | Extension functions, companion objects, inferred lambdas, method dispatch confidence scoring [internal/cbm/lsp/kotlin_lsp.c:1-146]() |
| **Rust**       | `rust_lsp.c`              | Trait bounds and impl resolution, generics substitution, macro call handling                                    |
| **Perl**       | `perl_lsp.c`              | Package/module resolution, `use` statements, lexical scoping                                                    |

---

## Resolution Modes and Confidence Scoring

### Resolution Modes

- **Single-File Mode:** Resolution is performed using only the current file's local registry and the built-in standard library regression data. This mode favors speed but lacks context for cross-file calls.

- **Cross-File Mode:** Uses a project-wide aggregated `CBMTypeRegistry` assembled by `pass_lsp_cross` with all known definitions and imports. This enables accurate resolution across module and package boundaries [src/pipeline/pass_lsp_cross.c]().

### Confidence Scores

Resolutions in the system are assigned a confidence score between 0 and 1 indicating the trustworthiness of the inference. These values drive filtering and edge promotion in downstream analysis.

Typical scoring tiers are:

| Confidence | Meaning                                   | Example                                                |
|------------|-------------------------------------------|--------------------------------------------------------|
| 0.95       | High certainty: direct constructor, exact registry hit | Kotlin constructor call, `Foo()` [internal/cbm/lsp/kotlin_lsp.c:67]() |
| 0.90       | Method dispatch with known receiver type | Kotlin method call through known receiver [internal/cbm/lsp/kotlin_lsp.c:68]() |
| 0.85       | Extension or overload dispatch            | Kotlin extension functions                              |
| 0.80       | Static or companion object calls           | Kotlin companion calls                                  |
| 0.75       | Superclass call with inheritance traversal | Kotlin super calls                                     |
| 0.65       | Partial/Last segment resolution             | Partial member navigation in Kotlin                   |
| 0.00       | Unresolved or ambiguous call (diagnostic) | Any unresolved symbol                                   |

The global floor for LSP confidence is 0.6, below which edges are omitted from the final graph [src/pipeline/lsp_resolve.h:35-53]().

---

## Negative Memoization and Evaluation Budgets

- **Depth and Work Limits:** LSP evaluators enforce maximum recursion depth (e.g., `CBM_LSP_MAX_WALK_DEPTH` default 512) and evaluation work budgets to prevent infinite loops, excessive computation, or stack overflows during deeply nested or cyclic AST traversals. Depth exceedance results in skipping subtree evaluation and marking calls as unresolved [internal/cbm/lsp/py_lsp.c:140-150](), [internal/cbm/lsp/kotlin_lsp.c:89-95]().

- **Negative Memoization:** To avoid redundant re-evaluation of expressions, memo caches store evaluation results keyed by AST node IDs, but degrade gracefully by not memoizing if the evaluation result is degraded or partial [internal/cbm/lsp/ts_lsp.c:70-152]().

- **Safety Tests:** Regression tests confirm that the system extracts all calls correctly when exceeding default stack caps (e.g., 512 calls in JS, 600+ in Python) without crashing [tests/test_stack_overflow.c:48-123]().

---

## Benchmarks and Performance

- The system is designed to handle large real-world codebases with sophisticated call graphs, handling hundreds or thousands of calls per file without stack overflow or undue performance degradation.

- TS full per-file builds that were previously quadratic in runtime are optimized by memoization and shared registries, preventing repeated per-file registry constructions [internal/cbm/lsp/ts_lsp.c:35-46]().

- Tests (e.g., Python and Go exceeding 512/1024 calls) demonstrate the LSP inference scales gracefully beyond conservative recursion limits [tests/test_stack_overflow.c:90-162]().


---

# Type Inference Data Flow

```mermaid
graph LR
    subgraph InputSpace["Input Data"]
        AST["Tree-sitter AST"]
        REG["CBMTypeRegistry"]
    end

    subgraph InferenceEngine["LSP-Style Inference Engine"]
        WALK["AST Walker (e.g. py_resolve_calls_in)"]
        SCOPE["CBMScope Chain"]
        EVAL["Expression Type Evaluator"]
    end

    subgraph OutputSpace["Output Data"]
        RESOLVED_CALLS["CBMResolvedCallArray"]
    end

    AST --> WALK
    REG --> EVAL
    WALK --> SCOPE
    SCOPE --> EVAL
    EVAL --> RESOLVED_CALLS
```

---

# Summary

The LSP-style type inference layer in CBM is a comprehensive, language-tailored semantic resolution framework built on a robust cross-file `CBMTypeRegistry`, fine-grained lexical scopes, and recursive type evaluation with memoization. Its design supports complex language semantics—including decorators, inheritance, generics, extension methods, and namespaces—and prioritizes robustness through depth guards, negative memoization, and confidence-scoring.

This allows the MCP server to produce highly precise typed call graphs capturing the semantics of modern programming languages, enabling sub-millisecond structural queries across millions of lines of code.

---

# References

- Internal language implementations:  
  - Python: `internal/cbm/lsp/py_lsp.c` (lines 1-154 shown)  
  - C/C++: `internal/cbm/lsp/c_lsp.c` (lines 1-150 shown)  
  - PHP: `internal/cbm/lsp/php_lsp.c` (lines 1-150 shown)  
  - Kotlin: `internal/cbm/lsp/kotlin_lsp.c` (lines 1-146 shown)  
  - Java: `internal/cbm/lsp/java_lsp.c` (lines 1-137 shown)  
  - TypeScript: `internal/cbm/lsp/ts_lsp.c` (lines 1-152 shown)  
- Core type registry and representation:  
  - `internal/cbm/lsp/type_registry.h`  
  - `internal/cbm/lsp/type_registry.c` (lines 1-193 shown)  
  - `internal/cbm/lsp/type_rep.h`  
- Scope management:  
  - `internal/cbm/lsp/scope.c`, `internal/cbm/lsp/scope.h`  
- Resolution and confidence constants and mechanics:  
  - `src/pipeline/lsp_resolve.h`  
- Depth and memoization guards:  
  - `internal/cbm/lsp/py_lsp.c` (144-150)  
  - `internal/cbm/lsp/kotlin_lsp.c` (89-95)  
  - `internal/cbm/lsp/php_lsp.c` (44-50)  
  - `internal/cbm/lsp/ts_lsp.c` (70-152)  
- Benchmarks and robustness tests:  
  - `tests/test_stack_overflow.c` (48-123)  

Sources:  
[internal/cbm/lsp/py_lsp.c:1-154](),  
[internal/cbm/lsp/c_lsp.c:1-150](),  
[internal/cbm/lsp/php_lsp.c:1-150](),  
[internal/cbm/lsp/kotlin_lsp.c:1-146](),  
[internal/cbm/lsp/java_lsp.c:1-137](),  
[internal/cbm/lsp/ts_lsp.c:1-152](),  
[internal/cbm/lsp/type_registry.h:1-135](),  
[internal/cbm/lsp/type_registry.c:1-193](),  
[internal/cbm/lsp/type_rep.h:110-125](),  
[internal/cbm/lsp/scope.c](),  
[internal/cbm/lsp/scope.h](),  
[src/pipeline/lsp_resolve.h:35-53](),  
[internal/cbm/lsp/py_lsp.c:144-150](),  
[internal/cbm/lsp/kotlin_lsp.c:89-95](),  
[internal/cbm/lsp/php_lsp.c:44-50](),  
[internal/cbm/lsp/ts_lsp.c:70-152](),  
[tests/test_stack_overflow.c:48-123]()

---

# Page: Grammar Tooling and Custom Grammars

# Grammar Tooling and Custom Grammars

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/vendored/grammars/MANIFEST.md](internal/cbm/vendored/grammars/MANIFEST.md)
- [internal/cbm/vendored/grammars/arkts/LICENSE](internal/cbm/vendored/grammars/arkts/LICENSE)
- [internal/cbm/vendored/grammars/objectscript_routine/LICENSE](internal/cbm/vendored/grammars/objectscript_routine/LICENSE)
- [internal/cbm/vendored/grammars/objectscript_routine/objectscript_common.h](internal/cbm/vendored/grammars/objectscript_routine/objectscript_common.h)
- [internal/cbm/vendored/grammars/objectscript_routine/parser.c](internal/cbm/vendored/grammars/objectscript_routine/parser.c)
- [internal/cbm/vendored/grammars/objectscript_routine/scanner.c](internal/cbm/vendored/grammars/objectscript_routine/scanner.c)
- [internal/cbm/vendored/grammars/objectscript_routine/tree_sitter/alloc.h](internal/cbm/vendored/grammars/objectscript_routine/tree_sitter/alloc.h)
- [internal/cbm/vendored/grammars/objectscript_routine/tree_sitter/array.h](internal/cbm/vendored/grammars/objectscript_routine/tree_sitter/array.h)
- [internal/cbm/vendored/grammars/objectscript_routine/tree_sitter/parser.h](internal/cbm/vendored/grammars/objectscript_routine/tree_sitter/parser.h)
- [internal/cbm/vendored/grammars/objectscript_udl/LICENSE](internal/cbm/vendored/grammars/objectscript_udl/LICENSE)
- [internal/cbm/vendored/grammars/objectscript_udl/objectscript_common.h](internal/cbm/vendored/grammars/objectscript_udl/objectscript_common.h)
- [internal/cbm/vendored/grammars/objectscript_udl/scanner.c](internal/cbm/vendored/grammars/objectscript_udl/scanner.c)
- [internal/cbm/vendored/grammars/properties/scanner.c](internal/cbm/vendored/grammars/properties/scanner.c)
- [internal/cbm/vendored/grammars/swift/scanner.c](internal/cbm/vendored/grammars/swift/scanner.c)
- [scripts/audit-license-provenance.py](scripts/audit-license-provenance.py)
- [scripts/vendored-checksums.txt](scripts/vendored-checksums.txt)
- [tests/test_grammar_labels.c](tests/test_grammar_labels.c)
- [tests/test_grammar_probe_d.c](tests/test_grammar_probe_d.c)
- [tests/test_grammar_probe_e.c](tests/test_grammar_probe_e.c)
- [tests/test_grammar_probe_f.c](tests/test_grammar_probe_f.c)
- [tests/test_grammar_probe_g.c](tests/test_grammar_probe_g.c)
- [tests/test_grammar_regression.c](tests/test_grammar_regression.c)
- [tools/tree-sitter-arkts/grammar.js](tools/tree-sitter-arkts/grammar.js)

</details>



This page documents the infrastructure for managing Tree-sitter grammars within the `codebase-memory-mcp` project. The system supports 162 languages by vendoring upstream grammars and developing custom grammars for specialized domains like symbolic mathematics and computational algebra.

## Overview of Grammar Management

The project uses a vendoring strategy to ensure that all supported languages are compiled directly into the static binary. This eliminates runtime dependencies and version mismatches. Grammars are managed through automated scripts for ingestion, a central manifest for provenance tracking, licensing audits, and a security auditing framework.

### Data Flow: Grammar Ingestion to Compilation

The following diagram illustrates the flow from Natural Language Space (the upstream grammar sources) through vendoring, auditing, and compilation into the final binary.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    UPSTREAM["Upstream GitHub Repository"]
  end

  subgraph "VendorTooling"
    VENDORSCRIPT["vendor-grammar.sh"]
    MANIFEST["MANIFEST.md"]
  end

  subgraph "SecurityLayer"
    AUDIT["audit-grammar-security.sh"]
    LICENSE_AUDIT["audit-license-provenance.py"]
  end

  subgraph "CodeEntitySpace"
    VENDORED["internal/cbm/vendored/grammars/"]
    GRAMMAR_WRAPPER["internal/cbm/grammar_pine.c"]
    LANG_SPECS["lang_specs.c"]
    CUSTOM_TOOLS["tools/tree-sitter-arkts/", "tools/chialisp/", "tools/form/", "tools/magma/"]
    TESTS["tests/repro/"]
  end

  UPSTREAM -->|Clone & Extract Parser Files| VENDORSCRIPT
  VENDORSCRIPT -->|Copy into| VENDORED
  VENDORED -->|Include License Files| LICENSE_AUDIT
  LICENSE_AUDIT -->|Verify License Compliance| AUDIT
  AUDIT -->|Security Check| VENDORED
  MANIFEST -->|Track Versions+Provenance| LANG_SPECS
  VENDORED -->|Static Analysis/Include| GRAMMAR_WRAPPER
  CUSTOM_TOOLS -->|Custom Grammars & Test Corpus| TESTS
  LANG_SPECS -->|Compile with| GRAMMAR_WRAPPER
  GRAMMAR_WRAPPER -->|Build Static Binary| BINARY["codebase-memory-mcp"]
```

Sources:  
[scripts/vendor-grammar.sh:1-90](),   
[internal/cbm/vendored/grammars/MANIFEST.md:1-80](),   
[scripts/audit-license-provenance.py:1-170](),   
[scripts/security-audit.sh:1-200](),   
[tools/tree-sitter-arkts/grammar.js:1-70](),   
[internal/cbm/vendored/grammars/arkts/LICENSE:1-21](),   
[tests/repro/repro_grammar_scientific.c:20-40]()

---

## Grammar Vendoring and Manifest

### Vendoring Strategy

The `vendor-grammar.sh` script automates pulling a Tree-sitter grammar from upstream GitHub repositories into the internal tree of vendored grammars. It clones the upstream repo, locates the source (`src/`) directory or monorepo subdirectory, and copies essential source files (`parser.c`, `scanner.c`, headers, and LICENSE) into `internal/cbm/vendored/grammars/<language>`. This operation pins the grammar to a specific upstream commit to ensure reproducibility [scripts/vendor-grammar.sh:23-56]().

### MANIFEST.md: Provenance and Version Pinning

The `MANIFEST.md` file under `internal/cbm/vendored/grammars/` records metadata for all vendored grammars:

- **Number of Grammars:** 162 total; 143 vendored from upstream repos, 14 first-party/custom maintained, 5 registry-disagreement cases [internal/cbm/vendored/grammars/MANIFEST.md:12-18]().
- **ABI Versioning:** Grammars are pinned to the compatible Tree-sitter ABI version (ABI 13, 14, or 15) enforced at build [internal/cbm/vendored/grammars/MANIFEST.md:13-16]().
- **Licenses:** All vendored grammars include their upstream LICENSE files; first-party grammars use the project MIT license. Forked grammars (like `arkts`) maintain upstream licenses verbatim with derivative works registered [internal/cbm/vendored/grammars/MANIFEST.md:17-35]().
- **Local Patches:** Some grammars apply local patches to prevent UBSan false positives or adhere to internal coding standards (e.g., widening loop counters from `uint8_t` to `int` in ObjectScript common scanner headers) [internal/cbm/vendored/grammars/MANIFEST.md:54-64](), [internal/cbm/vendored/grammars/objectscript_udl/objectscript_common.h:1-230](), [internal/cbm/vendored/grammars/objectscript_routine/objectscript_common.h:1-230]().

Sources:  
[scripts/vendor-grammar.sh:10-56](),  
[internal/cbm/vendored/grammars/MANIFEST.md:1-80](),  
[internal/cbm/vendored/grammars/objectscript_udl/objectscript_common.h:1-230](),  
[internal/cbm/vendored/grammars/objectscript_routine/objectscript_common.h:1-230]()

---

## License Provenance Audit

The included `audit-license-provenance.py` script performs a byte-for-byte comparison of vendored LICENSE files against upstream repositories pinned in `MANIFEST.md`. This ensures:

- **License Integrity:** Vendored LICENSE files exactly match the upstream defaults at pinned commits or the project root LICENSE for first-party grammars.
- **Fork Declaration:** Forked grammars (such as `arkts`) maintain proper attribution and license text integrity.
- **Comprehensive Coverage:** No vendored grammar lacks a license file, ensuring compliance [scripts/audit-license-provenance.py:1-170]().

Sources:  
[scripts/audit-license-provenance.py:1-170]()

---

## Security Auditing of Grammars

Because Tree-sitter grammars sometimes include unsafe C code in their `scanner.c` files, the `audit-grammar-security.sh` script scans all vendored sources for potential security risks:

- Detects dangerous function calls like `system()`, `popen()`, `fork()`, `execl()` [scripts/security-audit.sh:34-59]().
- Checks raw socket and network calls for appropriate usage scopes [scripts/security-audit.sh:61-78]().
- Flags presence of hardcoded URLs and files writes that may be suspicious [scripts/security-audit.sh:81-200]().
- Enforces an allow-list to reduce false positives [scripts/security-allowlist.txt:1-77]().

This security auditing step is integral to release pipelines, ensuring vendored grammars do not introduce unsafe native code into the binary.

Sources:  
[scripts/security-audit.sh:1-200](),  
[scripts/security-allowlist.txt:1-77]()

---

## In-Repo Custom Grammars

Besides upstream Tree-sitter grammars, the project maintains several custom and first-party grammars in `tools/`. These are developed for specialized languages and dialects.

### ArkTS (Ark TypeScript)

- Located at `tools/tree-sitter-arkts`.
- A first-party derivative fork of Tree-sitter TypeScript grammar pinned at upstream commit `75b3874edb2d`.
- Adds syntax for ArkTS/ArkUI features like `@Component struct` declarations, UI DSL trailing-closure calls with attributes, `import lazy`, and decorators like `@Extend`, `@Styles`.
- External scanner trampolines to upstream TypeScript scanner with renamed symbols.
- Uses the same MIT LICENSE as upstream TypeScript grammar verbatim.
- Grammar source and tests live in the tools directory, enabling regeneration for ABI 15 using `npx tree-sitter-cli@0.25.10 generate` [internal/cbm/vendored/grammars/MANIFEST.md:25-34](), [tools/tree-sitter-arkts/grammar.js:1-70](), [internal/cbm/vendored/grammars/arkts/LICENSE:1-21]().

### Chialisp, Form, Magma

- These grammars support symbolic mathematics and computational algebraic languages.
- Located under `tools/chialisp/`, `tools/form/`, and `tools/magma/`.
- They have associated extensions registered in the language detection system (e.g., `.frm` and `.prc` → `CBM_LANG_FORM`; `.mag` and `.magma` → `CBM_LANG_MAGMA`).
- Validated per the scientific language test batteries ensuring extraction correctness [tests/repro/repro_grammar_scientific.c:20-40](), [src/discover/language.c:105-106](), [src/discover/language.c:172-173]()

Sources:  
[tools/tree-sitter-arkts/grammar.js:1-70](),  
[internal/cbm/vendored/grammars/MANIFEST.md:25-34](),  
[tests/repro/repro_grammar_scientific.c:20-40](),  
[src/discover/language.c:105-106](),  
[src/discover/language.c:172-173]()

---

## Specialized Languages: InterSystems ObjectScript Grammars

Two related grammars, `objectscript_udl` and `objectscript_routine`, are vendored from the official InterSystems repositories:

- They use a shared `objectscript_common.h` header defining the internal scanner struct `ObjectScript_Core_Scanner` which handles multi-dialect embedding of HTML, SQL, and embedded JS markers in the code.
- Local patch: two loop counters originally typed as `uint8_t i` were widened to `int i` to avoid false warnings from CodeQL analysis about comparisons with wider types.
- External scanners in C implement custom tokenization logic for the dialect, managing states like `is_rtn_dot` or fenced text lexing for embedded code.
- The grammars are fully vendored and integrated into the compilation system, registered with their corresponding LICENSE files [internal/cbm/vendored/grammars/objectscript_udl/objectscript_common.h:1-230](), [internal/cbm/vendored/grammars/objectscript_routine/objectscript_common.h:1-230]().

Sources:  
[internal/cbm/vendored/grammars/objectscript_udl/objectscript_common.h:1-230](),  
[internal/cbm/vendored/grammars/objectscript_routine/objectscript_common.h:1-230]()

---

## User Extensions and Language Detection Configuration

The language detection system uses a fixed extension-to-language map `EXT_TABLE` in `src/discover/language.c`, but this can be extended by user configuration:

- Users can add `extra_extensions` mappings in global `config.json` or project `.codebase-memory.json`.
- Project-level config overrides global config.
- Unknown language values result in warnings and are ignored.
- This allows custom extensions to be recognized for parsing and indexing.

The configuration resolution priority is:

```mermaid
graph TD
  UserAccess[User accesses project files] --> CheckProjectConfig{Is `.codebase-memory.json` present?}
  CheckProjectConfig -- Yes --> LoadProjectConfig[Load project config with extra_extensions]
  CheckProjectConfig -- No --> CheckGlobalConfig{Is XDG_CONFIG_HOME/AppData config present?}
  CheckGlobalConfig -- Yes --> LoadGlobalConfig[Load global config.json with extra_extensions]
  CheckGlobalConfig -- No --> NoConfig[No user config]
  LoadProjectConfig --> MergeConfig[Merge with global config (project config wins)]
  LoadGlobalConfig --> MergeConfig
  NoConfig --> MergeConfig
  MergeConfig --> LangTable[Update Extension→Language mappings]
```

Sources:  
[src/discover/userconfig.c:1-8](),  
[src/discover/userconfig.c:103-105](),  
[src/discover/userconfig.c:151-152](),  
[src/discover/language.c:30-278]()

---

## Regression Testing and Extraction Invariants

Extensive automated testing ensures that grammar extractions remain stable and correct:

- **Per-Language Label Testing:** The `tests/test_grammar_labels.c` captures a golden snapshot of node-type label histograms per grammar, for regression detection on structure changes [tests/test_grammar_labels.c:1-173]().
- **Extraction Regression Tests:** `tests/test_grammar_regression.c` tests coverage and minimum definition counts per language to catch inclusion or extraction failures [tests/test_grammar_regression.c:1-157]().
- **Language Family Batteries:** Tests in `tests/repro/` cover build/infra, shells/scripting, systems, and markup languages using domain-specific checkers [tests/repro/repro_grammar_build.c:1-63](), [tests/repro/repro_grammar_shells.c:1-107](), [tests/repro/repro_grammar_systems.c:1-78](), [tests/repro/repro_grammar_markup.c:1-78]().
- **Pathological Cases:** For example, issue #471 related to complex Perl parse-time worst-case scenarios is guarded [tests/repro/repro_issue471.c:1-68]().

These tests guard against silent breakage on grammar refreshes and ensure confidence in semantic extraction essential for the knowledge graph.

### Testing Architecture Diagram

```mermaid
graph LR
  subgraph "Unit Tier"
    TGR["tests/repro/repro_grammar_build.c"]
    TGS["tests/repro/repro_grammar_shells.c"]
    TGM["tests/repro/repro_grammar_markup.c"]
  end
  subgraph "Integration Tier"
    TLC["tests/repro/repro_invariant_enclosing_parity.c"]
    R471["tests/repro/repro_issue471.c"]
  end
  subgraph "Production Tier"
    STORE["cbm_store_t"]
  end

  TGR -->|Validates Extraction| CBM_EXTRACT_FILE["cbm_extract_file"]
  TGS -->|Validates Extraction| CBM_EXTRACT_FILE
  TGM -->|Validates Extraction| CBM_EXTRACT_FILE
  TLC -->|Validates Indexing Pipeline| PIPELINE["Indexing Pipeline"]
  R471 -->|Validates Runtime Behavior| TREE_SITTER_RUNTIME["Tree-sitter Runtime"]
  PIPELINE --> STORE
```

Sources:  
[tests/test_grammar_labels.c:1-173](),  
[tests/test_grammar_regression.c:1-157](),  
[tests/repro/repro_grammar_build.c:1-63](),  
[tests/repro/repro_grammar_shells.c:1-107](),  
[tests/repro/repro_grammar_systems.c:1-78](),  
[tests/repro/repro_issue471.c:1-68](),  
[tests/repro/repro_invariant_enclosing_parity.c:1-92](),  
[tests/repro/repro_grammar_markup.c:1-78]()

---

# Summary

This comprehensive grammar tooling infrastructure ensures:

- All grammars are vendored, versioned, and tested for consistency.
- Licenses are audited to guarantee legal compliance.
- Security scans protect against unsafe native code in grammar scanners.
- Custom grammars for niche and domain-specific languages are integrated with full tooling.
- Users can extend language detection with custom config files.
- Regression and invariant tests guard against breakages in extraction logic.

This enables the `codebase-memory-mcp` project to support a broad and robust set of language parsers compiled into a highly performant native MCP indexing server.

---

# References

- Vendoring and manifest: `scripts/vendor-grammar.sh`, `internal/cbm/vendored/grammars/MANIFEST.md`
- License audit: `scripts/audit-license-provenance.py`
- Security audit: `scripts/security-audit.sh`, `scripts/security-allowlist.txt`
- Custom grammars: `tools/tree-sitter-arkts/grammar.js`, `tools/chialisp/`, `tools/form/`, `tools/magma/`
- ObjectScript grammar internals: `internal/cbm/vendored/grammars/objectscript_udl/objectscript_common.h`, `internal/cbm/vendored/grammars/objectscript_routine/objectscript_common.h`
- Language detection and user config extensions: `src/discover/language.c`, `src/discover/userconfig.c`
- Test harness and regression: `tests/test_grammar_labels.c`, `tests/test_grammar_regression.c`, `tests/repro/`

---

# Page: Language Coverage Contracts

# Language Coverage Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pipeline/fqn.c](src/pipeline/fqn.c)
- [src/pipeline/pass_doclinks.c](src/pipeline/pass_doclinks.c)
- [src/pipeline/pass_pkgmap.c](src/pipeline/pass_pkgmap.c)
- [tests/repro/repro_grammar_build.c](tests/repro/repro_grammar_build.c)
- [tests/repro/repro_grammar_markup.c](tests/repro/repro_grammar_markup.c)
- [tests/repro/repro_grammar_misc.c](tests/repro/repro_grammar_misc.c)
- [tests/repro/repro_grammar_scientific.c](tests/repro/repro_grammar_scientific.c)
- [tests/repro/repro_grammar_shells.c](tests/repro/repro_grammar_shells.c)
- [tests/repro/repro_grammar_systems.c](tests/repro/repro_grammar_systems.c)
- [tests/repro/repro_grammar_web.c](tests/repro/repro_grammar_web.c)
- [tests/repro/repro_invariant_enclosing_parity.c](tests/repro/repro_invariant_enclosing_parity.c)
- [tests/repro/repro_issue221.c](tests/repro/repro_issue221.c)
- [tests/repro/repro_issue471.c](tests/repro/repro_issue471.c)
- [tests/repro/repro_issue964.c](tests/repro/repro_issue964.c)
- [tests/test_doclinks.c](tests/test_doclinks.c)
- [tests/test_edge_imports.c](tests/test_edge_imports.c)
- [tests/test_edge_structural.c](tests/test_edge_structural.c)
- [tests/test_fqn.c](tests/test_fqn.c)
- [tests/test_grammar_labels.c](tests/test_grammar_labels.c)
- [tests/test_grammar_probe_d.c](tests/test_grammar_probe_d.c)
- [tests/test_grammar_probe_e.c](tests/test_grammar_probe_e.c)
- [tests/test_grammar_probe_f.c](tests/test_grammar_probe_f.c)
- [tests/test_grammar_probe_g.c](tests/test_grammar_probe_g.c)
- [tests/test_grammar_regression.c](tests/test_grammar_regression.c)
- [tests/test_lang_contract.c](tests/test_lang_contract.c)

</details>



This page documents the mechanisms, frameworks, and invariants that enforce per-language extraction guarantees in the `codebase-memory-mcp` codebase. These contracts ensure that each supported language meets minimal correctness and completeness guarantees for entity extraction and graph construction. Enforcement is mainly through a dedicated test suite `test_lang_contract.c` and its associated tooling, including grammar probes, grammar repro suites, and label validity invariants.

---

## 1. Purpose and Scope

The MCP indexing pipeline supports over 160 languages each with specific parsers and extraction configurations. Given this scale and variety, automated contracts are essential to:

- Verify that language extraction produces expected structural output (nodes, edges).
- Ensure minimal non-deterministic edge counts do not break tests by asserting *invariants* rather than exact entity counts.
- Validate that call attribution links calls to function definitions (and not higher-level containers).
- Detect crashes or hangs in extraction caused by grammar or pipeline defects.
- Guarantee label validity and FQN (Fully Qualified Name) well-formedness.
- Maintain language-specific expectations on node counts, graph coverage, and correctness.

These contracts form part of the CI checks and developer tests ensuring each language implementation stays robust against regressions.

---

## 2. `test_lang_contract.c`: Core Contract Test Suite

The primary enforcement harness is the suite implemented in `tests/test_lang_contract.c`. The design uses actual indexing runs (`index_repository` via MCP) on per-language fixtures, thus testing the full pipeline from discovery through extraction, resolution, to graph storage.

### 2.1. Test Harness Structure

- **Language Fixtures**: Minimal representative source files tailored per language, stored in `LangFile` structs.
- **Temporary Project Creation**: For each test, files are written into a temporary directory.
- **Full MCP Pipeline Indexing**: The `index_repository` tool call indexes the temp project, producing a SQLite graph DB.
- **Graph Querying**: The resulting DB is queried for invariant properties on extracted nodes and edges.

Helper functions:
- `lang_index_files()` writes fixture files and invokes indexing, returning a `cbm_store_t*` handle to the indexed graph DB.
- `lang_open_indexed()` runs indexing on an already written project.
- `label_with_outbound()` queries the number of nodes with a given label and at least one outbound edge.
- `lang_cleanup()` closes DB and frees resources.

### 2.2. Invariant Assertions

- **Presence assertions**: For example, checking that the number of callable nodes is above a minimum floor.
- **Attribution**: Calls must be attributed to a calling function, not to broader scopes like Modules or files.
- **No-flight crashes**: Using a forked subprocess on POSIX systems to safely detect any crashes (SIGBUS, SIGSEGV).
- **Ignoring exact counts**: Edge counts are non-deterministic due to parallelism and similarity heuristics; tests assert floors, not exact values.

This design allows language contract tests to survive grammar upgrades or changes in extraction heuristics without brittle failures.

---

## 3. Language Count Contract

The language count contract defines minimal expectations on:

- **Node label counts**: There must be a non-zero count of specific node types per language (e.g., Function, Class).
- **Outbound edges**: Nodes counted often require at least one outbound edge of a relevant type (e.g., CALLS edges from Functions).
- **Cross-language call attribution**: Calls extracted must be properly associated with the calling Function or Method node.

This contract critically verifies coverage for the nine primary "hybrid-LSP" languages and others with specialized extraction logic. The contract is embedded as conditions and assertions inside `test_lang_contract.c` based on the language's known function, method, and call kinds.

---

## 4. Grammar Probes and Grammar Repro Suites

The project includes specialized probe tests (`test_grammar_probe_*`) and grammar repro suites (`tests/repro/`) to:

- **Verify grammar node-type labels**: `test_grammar_labels.c` snapshots the label histograms for all grammars against golden references to detect silent labeling regressions.
- **Check grammar extraction robustness**: Suites like `test_grammar_regression.c` verify extraction does not crash and meets a minimal definition count.
- **Enforce FQN validity**: Ensures fully qualified names have no invalid characters or formatting errors.
- **Exercise language-specific invariant batteries**: Per-language invariant test sets within suites like `repro_grammar_shells.c` and `repro_grammar_build.c` test all relevant extraction aspects for family groups of languages.

These suites complement the primary contract tests by focusing deeply on language extraction internals and grammar robustness.

---

## 5. Label Validity Invariants

Definitions extracted from grammars are assigned **labels** indicating their entity types: `Function`, `Class`, `Module`, `Method`, etc. Validity invariants on labels include:

- Labels must be from a known set for the language.
- No unexpected or malformed labels occur.
- Label counts must match expected stable histograms.

`test_grammar_labels.c` implements:

- Extraction of label distribution histograms (e.g., `"Function:2,Module:1"`) per grammar.
- Exact comparison against committed golden label data to catch regressions.
- Automatic generation of golden data when new grammars are added or intentionally changed.

These label contracts maintain the integrity of node classification across all language grammars.

---

## 6. Data Flow Overview: From Natural Language Concepts to Code Entities

To illustrate how natural language-space concepts (like "calls", "functions", "modules") relate to code entities and the enforcing test machinery, consider the following architecture:

```mermaid
flowchart TD
    NL["Natural Language Space: Code Concepts"]
    Extract["Extractor (cbm_extract_file)"]
    Pipeline["Indexing Pipeline\n(discover -> extract -> resolve -> dump)"]
    MCP["MCP Server\n(cbm_mcp_server_t)"]
    DB["Graph Store\n(SQLite via cbm_store_t)"]
    Tests["Test Harness\n(test_lang_contract.c)"]
    Probes["Grammar Probes & Repro Suites"]
    LabelCheck["Label Validity Checks\n(test_grammar_labels.c)"]

    NL --> Extract
    Extract --> Pipeline
    Pipeline --> MCP
    MCP --> DB
    DB --> Tests
    DB --> LabelCheck
    Extract --> Probes
    Probes --> Tests
```

- Code concepts in natural language map to extracted AST nodes and definitions.
- Extraction (`cbm_extract_file`) interprets input files via Tree-sitter grammars or LSP, producing definitions labeled by type.
- The pipeline performs multi-phase graph construction and resolution.
- The MCP server coordinates indexing jobs and exposes the resulting graph store.
- The `test_lang_contract.c` suite drives the pipeline end-to-end on fixtures and queries the DB for invariant checks.
- Grammar probes and label checks independently verify extraction consistency and labeling correctness.

Sources: `tests/test_lang_contract.c:1-186`, `tests/test_grammar_labels.c:1-173`, `tests/test_grammar_regression.c:1-157`

---

## 7. Key Functions and Components

### 7.1 MCP Server and Pipeline Invocation

- `cbm_mcp_handle_tool(lp->srv, "index_repository", args)` is called to index a temp project directory.
- This runs discovery, extraction, registry build, cross-file resolution, and graph dump all within one invocation.

### 7.2 Fixture Setup and Indexing

- `lang_index_files(LangProj *lp, const LangFile *files, int nfiles)`: writes source files to temp dirs & runs indexing.
- `lang_open_indexed(LangProj *lp)`: indexes the files written and returns a store handle.
- `lc_to_fwd_slashes(char *p)`: normalizes Windows paths to forward slashes, important for JSON query arguments.

### 7.3 Graph Query and Assertions

- `label_with_outbound(cbm_store_t *store, const char *project, const char *label)`: queries nodes with given label having at least one outbound edge.
- These counts are used to assert minimum coverage.

### 7.4 Crash Isolation

- On POSIX platforms, tests fork subprocesses to isolate crashes during extraction, preventing the test runner from dying due to ASan-unhandled SIGBUS, by capturing exit signals.

---

## 8. Label Validity Test Details (`test_grammar_labels.c`)

- Extracts all definition labels produced by the extractor (`cbm_extract_file()`).
- Builds sorted histograms, e.g. `"Class:1,Function:2,Module:1"`.
- Compares results against golden snapshots per language grammar.
- Captures any changes immediately during test runs with `[LABEL-CAPTURE]` output.
- Labels are those assigned in `CBMDefinition.label` during extraction.
- Stable histograms ensure any silent changes in grammar behavior or extractor mapping are caught.

---

## 9. Summary of Contracts Supported

| Contract Aspect                 | Enforcing Component                 | Description                                                                                                    |
|------------------------------|----------------------------------|---------------------------------------------------------------------------------------------------------------|
| End-to-end Extraction & Indexing | `test_lang_contract.c`             | Runs full indexing pipeline on sample language fixtures to assert graph invariants (node/edge presence).       |
| Label Distribution Integrity  | `test_grammar_labels.c`            | Asserts label counts and presence against golden snapshots for grammar consistency.                            |
| Grammar Robustness            | `test_grammar_regression.c`, `repro_grammar_*` | Assert minimal defs, no crashes, valid FQNs, and range validity per language.                                  |
| Call Attribution Correctness  | `test_lang_contract.c` + pipeline passes | Verify calls are linked to calling functions, not files/modules, via graph queries.                           |
| Crash Containment             | Forked subprocess execution in tests | Subprocesses isolate crashes from ASan/SIGBUS to avoid killing the whole test runner.                          |

---

## 10. Integration in the Developer Workflow

These language coverage contracts are:

- Integrated in CI to detect regressions early.
- Executed locally by developers for any language extraction changes.
- Represent rigorous stability guards, ensuring extraction correctness despite grammar updates or pipeline changes.
- Provide per-language granular feedback via test passes/fails indicating reliably supported languages.

---

# Summary Diagram: Language Coverage Contracts in the Indexing Pipeline

```mermaid
graph LR
    subgraph Extraction Layer
        Extractor[cbm_extract_file]
        Grammar[Tree-sitter Grammars]
        LangSpec[LanguageSpec (lang_specs.c)]
        Extractor --> Grammar
        Grammar --> LangSpec
    end

    subgraph Indexing Pipeline
        Pass1[pass_structure, pass_definitions]
        Pass2[pass_calls and pass_registry]
        Pass3[pass_resolution and pass_semantic]
        Pass4[pass_doclinks etc.]
        Pass1 --> Pass2 --> Pass3 --> Pass4
    end

    subgraph MCP Server
        MCPServer[cbm_mcp_server_t]
        MCPServer --> DB(SQLite Graph Store)
    end

    subgraph Tests Suite
        TestLang[test_lang_contract.c]
        TestLabel[test_grammar_labels.c]
        TestGrammar[test_grammar_regression.c & repro_grammar_*]
        TestLang --> DB
        TestLabel --> Extractor
        TestGrammar --> Extractor
        TestLang --> MCPServer
    end

    Extractor --> Pass1
    Pass4 --> MCPServer
```

This diagram shows relationships between grammar extraction, pipeline phase passes, the MCP server hosting the graph store, and testing suites enforcing language contracts.

---

# References

- `tests/test_lang_contract.c:1-186` — Core per-language contract test suite implementation.
- `tests/test_grammar_labels.c:1-173` — Label histogram golden snapshot test.
- `tests/test_grammar_regression.c:1-157` — Grammar extraction regression tests.
- `src/pipeline/pass_pkgmap.c:1-197` — Package manifest scanning supporting imports resolution (important for language imports).
- `src/pipeline/fqn.c:1-193` — Fully Qualified Name computation supporting label invariants and node identity.
- `tests/repro/repro_grammar_shells.c:1-106` — Example of language-family invariant test batteries.

---

This page is a *leaf* page documenting the detailed technical implementation of language extraction reliability contracts that guarantee the correctness and consistency of each supported language’s indexing output in the `codebase-memory-mcp` project.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile.cbm](Makefile.cbm)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [docs/llms.txt](docs/llms.txt)
- [docs/robots.txt](docs/robots.txt)
- [docs/sitemap.xml](docs/sitemap.xml)
- [pkg/npm/README.md](pkg/npm/README.md)
- [tests/repro/repro_issue1692.c](tests/repro/repro_issue1692.c)
- [tests/repro/repro_main.c](tests/repro/repro_main.c)
- [tests/repro/repro_parallel_determinism.c](tests/repro/repro_parallel_determinism.c)
- [tests/repro/repro_ts_inherited_method.c](tests/repro/repro_ts_inherited_method.c)
- [tests/test_main.c](tests/test_main.c)

</details>



This guide provides resources for contributors and developers extending the **codebase-memory-mcp** system, focusing on build and dependency management, CI/CD and release processes, testing patterns, and security considerations. It acts as a high-level roadmap linking to detailed child pages covering these topics in depth.

---

## Dependencies and Build System

The **codebase-memory-mcp** project is a **pure C binary**, fully rewritten from the original Go implementation as of v0.5.0 [CONTRIBUTING.md:5-6](). The build system is orchestrated by `Makefile.cbm`, which handles compilation, linking, linting, and testing across multiple configurations and sanitizer builds.

### Key Highlights
- **Makefile.cbm** provides targets to build the production binary (`cbm`), run tests with sanitizers (ASan, UBSan, TSan), lint the codebase, and clean build artifacts [Makefile.cbm:4-8]().
- **Vendored Dependencies**: The project vendors essential C libraries to guarantee performance, reproducibility, and zero external runtime dependencies. These include:
  - `sqlite3` for the on-disk knowledge graph backing store
  - `mimalloc` for efficient memory allocation, replacing malloc/free in production builds
  - `yyjson` JSON parsing
  - `xxhash` fast hashing routines
  - `tre` regex engine
  - `zstd` and `lz4` compression libraries
  - `nomic-embed-code` for semantic vector embeddings compiled into the binary
  - Hashing and utility libraries like `verstable`, `wyhash`
  
  The production build binds Tree-sitter runtime and SQLite to `mimalloc` for consistent memory management [internal/cbm/cbm.c:19-25](), [Makefile.cbm:75-78]().

- **Tree-sitter Integration**: Parsing of 162 languages relies on vendored Tree-sitter grammars and a custom runtime API (`ts_runtime`) bundled under `internal/cbm/vendored/ts_runtime/` [Makefile.cbm:30-36](), [THIRD_PARTY.md:10,39]().
- **Platform Compatibility**: The build supports Linux, macOS, and Windows (via MinGW-w64), including necessary link flags such as `ws2_32`, `psapi`, and `advapi32` on Windows [Makefile.cbm:125-130]().
- **Script Helpers**: Shell scripts like `build.sh`, `env.sh`, and `clean.sh` wrap Makefile targets and set environment variables to ease building on different platforms.

For full details, see [Dependencies and Build System](#7.1).

Sources: [Makefile.cbm:1-139](), [CONTRIBUTING.md:1-72](), [internal/cbm/cbm.c:19-25](), [THIRD_PARTY.md:10,39]()

---

## CI/CD and Release Process

Continuous Integration (CI) and Continuous Delivery (CD) are implemented using GitHub Actions workflows that automate linting, testing, security audits, and multi-platform release builds.

### Workflow and Release Overview
- **Automated Linting and Static Checks**: The `scripts/lint.sh` runs tools including `clang-tidy`, `cppcheck`, and `clang-format` on every PR and push [scripts/lint.sh:1-2]().
- **Comprehensive Testing**: The `scripts/test.sh` runs all C test suites with sanitizers (ASan, UBSan, TSan) [scripts/test.sh:1-2]().
- **Security Gates**: Releases must pass an 8-layer security audit covering string scanning for dangerous calls, vendored dependency integrity, UI audit, install audit, network egress restrictions, fuzz testing, and frontend integrity [SECURITY.md:98-125]().
- **Release Builds**: Multi-platform release builds produce three candidate executables (unstripped, debug-stripped, stripped) per platform variant, each submitted to VirusTotal for scanning [SECURITY.md:121-125]().

### Release Pipeline Diagram

```mermaid
graph TB
  subgraph "CI Pipeline"
    Lint["scripts/lint.sh"]
    Test["scripts/test.sh"]
    Audit["make -f Makefile.cbm security"]
  end

  subgraph "Release Process"
    Build["_build.yml (Multi-platform Builds)"]
    Sign["Cosign Signing"]
    SBOM["SBOM Generation"]
    VirusTotal["VirusTotal Scan"]
    Publish["GitHub Release"]
  end

  Lint --> Test
  Test --> Audit
  Audit --> Build
  Build --> Sign
  Sign --> SBOM
  SBOM --> VirusTotal
  VirusTotal --> Publish
```

For full details, see [CI/CD and Release Process](#7.2).

Sources: [CONTRIBUTING.md:23-50](), [SECURITY.md:98-125](), [Makefile.cbm:4-8](), [scripts/security-audit.sh:34-47](), [scripts/lint.sh:1-2](), [scripts/test.sh:1-2]()

---

## Testing Patterns

Testing is extensive, supporting stable development and correctness across the codebase and its many language passes.

### Test Categories
- **Foundation Tests**: Validate foundational utilities such as arena allocators and hash tables.
- **Language-Specific**: Tests validate Tree-sitter extraction and Hybrid LSP semantic resolution for supported languages, e.g. Python, C#, TypeScript, PHP, Go, Rust.
- **Pipeline Integration Tests**: Found in `tests/test_pipeline.c`, covering multi-pass indexing logic and incremental indexing.
- **Bug Reproductions**: `tests/repro/repro_main.c` and associated repro suites hold reproduction-first tests for open bugs, each suite dedicated to a particular issue [tests/repro/repro_main.c:1-16]().
- **Parse Coverage**: Special tests verify that partial or failed parses signal through the system correctly.
- **Sanitizer Support**: Builds and tests run under AddressSanitizer (ASan), UndefinedBehaviorSanitizer (UBSan), and ThreadSanitizer (TSan) using build flags.
- **Security Tests**: The `security-audit.sh` enforces static code checks and security allowlists.
- **Pre-commit Hooks**: Automate linting, security gate tests, and test execution before commits [scripts/hooks/pre-commit:1-16]().
- **Benchmarking**: Scripts measure index speed and query latency to prevent regressions.

### Test Execution Flow

```mermaid
sequenceDiagram
  participant Dev as "Developer"
  participant TestScript as "scripts/test.sh"
  participant Runner as "tests/test_main.c"
  participant Framework as "test_framework.h"
  participant LSPTests as "Language LSP Tests"
  participant ReproSuites as "Bug Reproduction Suites"

  Dev->>TestScript: Invoke "scripts/test.sh"
  TestScript->>Runner: Trigger "make -f Makefile.cbm test"
  Runner->>Framework: Initialize test counters
  Runner->>LSPTests: Run language-specific extraction and LSP tests
  LSPTests-->>Runner: Return results
  Runner->>ReproSuites: Run repro bug suites
  ReproSuites-->>Runner: Return results
  Runner-->>Dev: Report test summary and exit code
```

For full details, see [Testing Patterns](#7.3).

Sources: [tests/test_main.c:1-20](), [CONTRIBUTING.md:23-34](), [scripts/security-audit.sh:1-60](), [scripts/hooks/pre-commit:9-16](), [internal/cbm/cbm.c:6-12](), [tests/repro/repro_main.c:1-16]()

---

## Test Infrastructure and VM Harness

Dedicated child pages cover the test infrastructure managed under `test-infrastructure/`. This includes Docker images for various sanitizer and compatibility environments, orchestration via `docker-compose`, and utility scripts like `run.sh` to ease local dev testing.

Additionally, a Windows VM provisioning and smoke test harness exist to validate installation and critical contracts automatically on Windows platforms, ensuring robust CI coverage.

For details, see [Test Infrastructure and VM Harness](#7.4).

---

## Security and Supply Chain

Security is a first-class concern in **codebase-memory-mcp**. The project provides:

- A detailed [SECURITY.md](SECURITY.md) policy outlining threat models, responsibility, and release practices.
- Multi-layer security gates for static allow-list auditing of dangerous API usage (`system()`, `popen()`, `fork()`, etc.), binary string analyses for suspicious calls, and UI audits.
- VirusTotal scanning of release candidates with a stringent zero-tolerance policy.
- Local-only processing guarantees: the tool reads codebases and writes agent config but never transmits code externally.
- Vendored dependency integrity checks and license compliances.
- Maintainer and CODEOWNERS processes to review critical security patches, configuration, and release artifacts.

For details, see [Security and Supply Chain](#7.5).

Sources: [SECURITY.md:1-140](), [CONTRIBUTING.md:44-50]()

---

# Bridging "Natural Language Space" to "Code Entity Space"

The diagrams below map abstract development topics to concrete C code files and entities in the repository. This aids contributors in finding relevant implementation points.

### Diagram 1: Build & Extraction Mapping

```mermaid
graph LR
  subgraph "Natural Language Space"
    "Language Grammar"["Language Grammar"]
    "Entity Extraction"["Entity Extraction"]
    "Type Inference"["Type Inference"]
    "Build System"["Build System"]
  end

  subgraph "Code Entity Space"
    TSGrammars["internal/cbm/vendored/grammars/<lang>/"]
    TS_Runtime["internal/cbm/vendored/ts_runtime/"]
    LangSpecsC["internal/cbm/lang_specs.c"]
    CBM_C["internal/cbm/cbm.c"]
    CBM_H["internal/cbm/cbm.h"]
    LSP_Impls["internal/cbm/lsp/*.c"]
    MakefileCBM["Makefile.cbm"]
  end

  "Language Grammar" --> TSGrammars
  "Language Grammar" --> TS_Runtime
  "Language Grammar" --> LangSpecsC
  "Entity Extraction" --> CBM_C
  "Entity Extraction" --> CBM_H
  "Type Inference" --> LSP_Impls
  "Build System" --> MakefileCBM
  MakefileCBM --> TSGrammars
  MakefileCBM --> TS_Runtime
  MakefileCBM --> LangSpecsC
  MakefileCBM --> CBM_C
  MakefileCBM --> LSP_Impls
```
Sources: [internal/cbm/cbm.h:9-178](), [internal/cbm/cbm.c:1-16](), [THIRD_PARTY.md:39](), [Makefile.cbm:1-8]()

### Diagram 2: Security and Pipeline Mapping

```mermaid
graph TD
  subgraph "Natural Language Space"
    "Security Audit"["Security Audit"]
    "Memory Management"["Memory Management"]
    "Indexing Pipeline"["Indexing Pipeline"]
    "Testing Framework"["Testing Framework"]
  end

  subgraph "Code Entity Space"
    SecurityAuditScript["scripts/security-audit.sh"]
    SecurityAllowlist["scripts/security-allowlist.txt"]
    Mimalloc["vendored/mimalloc/"]
    ArenaC["src/foundation/arena.c"]
    PipelineC["src/pipeline/pipeline.c"]
    PassUnified["src/pipeline/pass_*.c"]
    TestMainC["tests/test_main.c"]
    TestFrameworkH["test_framework.h"]
    ReproMainC["tests/repro/repro_main.c"]
  end

  "Security Audit" --> SecurityAuditScript
  "Security Audit" --> SecurityAllowlist
  "Memory Management" --> Mimalloc
  "Memory Management" --> ArenaC
  "Indexing Pipeline" --> PipelineC
  "Indexing Pipeline" --> PassUnified
  "Testing Framework" --> TestMainC
  "Testing Framework" --> TestFrameworkH
  "Testing Framework" --> ReproMainC
```
Sources: [Makefile.cbm:46-51](), [CONTRIBUTING.md:51-72](), [scripts/security-audit.sh:4-10](), [internal/cbm/cbm.c:1-15](), [tests/test_main.c:1-5](), [tests/repro/repro_main.c:1-16]()

---

For all topics covered, contributors are encouraged to consult the respective child pages for detailed technical information and instructions.

# Child Pages

- [Dependencies and Build System](#7.1)
- [CI/CD and Release Process](#7.2)
- [Testing Patterns](#7.3)
- [Test Infrastructure and VM Harness](#7.4)
- [Security and Supply Chain](#7.5)

---

# Page: Dependencies and Build System

# Dependencies and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [.gitignore](.gitignore)
- [Makefile.cbm](Makefile.cbm)
- [THIRD_PARTY.md](THIRD_PARTY.md)
- [docs/BENCHMARK.md](docs/BENCHMARK.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [internal/cbm/lz4_store.c](internal/cbm/lz4_store.c)
- [internal/cbm/vendored/common/tree_sitter/LICENSE](internal/cbm/vendored/common/tree_sitter/LICENSE)
- [internal/cbm/vendored/lz4/lz4.c](internal/cbm/vendored/lz4/lz4.c)
- [internal/cbm/vendored/lz4/lz4hc.c](internal/cbm/vendored/lz4/lz4hc.c)
- [scripts/benchmark-search-graph.sh](scripts/benchmark-search-graph.sh)
- [scripts/build.sh](scripts/build.sh)
- [scripts/check-lsp-originality.sh](scripts/check-lsp-originality.sh)
- [scripts/check-nolint-whitelist.sh](scripts/check-nolint-whitelist.sh)
- [scripts/clean.sh](scripts/clean.sh)
- [scripts/embed-frontend.sh](scripts/embed-frontend.sh)
- [scripts/env.sh](scripts/env.sh)
- [scripts/lint.sh](scripts/lint.sh)
- [scripts/repro.sh](scripts/repro.sh)
- [scripts/setup-windows.ps1](scripts/setup-windows.ps1)
- [scripts/setup.sh](scripts/setup.sh)
- [tests/repro/repro_issue1692.c](tests/repro/repro_issue1692.c)
- [tests/repro/repro_main.c](tests/repro/repro_main.c)
- [tests/repro/repro_parallel_determinism.c](tests/repro/repro_parallel_determinism.c)
- [tests/repro/repro_ts_inherited_method.c](tests/repro/repro_ts_inherited_method.c)
- [tests/test_main.c](tests/test_main.c)
- [vendored/sqlite3/PATCHES.md](vendored/sqlite3/PATCHES.md)

</details>



This page documents the dependencies and the build system that support the codebase-memory-mcp project. It covers the Makefile targets and flags, build environment scripts, linting, vendored C libraries, platform toolchain configurations, and the integration of semantic vector data and embedded frontend assets.

---

## Build System Overview (`Makefile.cbm`)

The core C11/C++14 extraction engine and graph processing logic are built using a custom `Makefile.cbm` that carefully manages compiler selection, architecture targeting, platform-specific flags, sanitizer integration, and linking of vendored libraries.

### Compiler and Platform Configuration

- The build system supports GCC, Clang, and MSVC (via MinGW).
- On macOS, the environment variable `ARCHFLAGS` is injected into all compiler and linker invocations to control slice architecture (arm64 or x86_64).
- Sanitizers are enabled for test builds (`ASan`, `UBSan`, and `TSan`).
- Compiler flags are split between common, production, test, and sanitizer modes.
- Test seams are opt-in macros enabling test-only code paths (`CBM_ENABLE_TEST_SEAMS=1`).
- Windows-specific linker flags include statically linking libraries and raising stack size to 8MB to accommodate deep recursion in parsing.

```mermaid
graph TD
    subgraph "Build Environment Detection"
        CC_Selection["Compiler Selection (CC, CXX)"]
        CC_Selection --> IS_GCC["IS_GCC detection<br/>(Makefile.cbm:39)"]
        CC_Selection --> IS_MINGW["IS_MINGW detection<br/>(Makefile.cbm:95)"]
    end

    subgraph "Platform Specific Flags"
        IS_GCC --> GCC_ONLY_FLAGS["GCC_ONLY_FLAGS<br/>-Wno-format-truncation<br/>-Wno-stringop-truncation<br/>(Makefile.cbm:42-43)"]
        IS_MINGW --> WIN32_LIBS["WIN32_LIBS<br/>-lws2_32 -lpsapi -lshell32<br/>-ladvapi32 -static<br/>(Makefile.cbm:123)"]
    end

    subgraph "Common Flags"
        CFLAGS_COMMON["CFLAGS_COMMON<br/>-std=c11 -D_DEFAULT_SOURCE -D_GNU_SOURCE -Wall -Wextra -Werror<br/>-Isrc -Ivendored -Ivendored/sqlite3 -Ivendored/mimalloc/include<br/>-Iinternal/cbm -Iinternal/cbm/vendored/ts_runtime/include<br/>(Makefile.cbm:50-56)"]
        CXXFLAGS_COMMON["CXXFLAGS_COMMON<br/>-std=c++14 -Wall -Wextra -Werror<br/>(Makefile.cbm:58-59)"]
    end

    subgraph "Build Targets"
        CFLAGS_PROD["CFLAGS_PROD<br/>-O2 -DCBM_BIND_TS_ALLOCATOR=1<br/>(Makefile.cbm:77-79)"]
        CFLAGS_TEST["CFLAGS_TEST<br/>-g -O1 -fsanitize=address,undefined<br/>(Makefile.cbm:103-105)"]
        CFLAGS_TSAN["CFLAGS_TSAN<br/>-g -O1 -fsanitize=thread<br/>(Makefile.cbm:121-124)"]

        CFLAGS_COMMON --> CFLAGS_PROD
        CFLAGS_COMMON --> CFLAGS_TEST
        CFLAGS_COMMON --> CFLAGS_TSAN

        CXXFLAGS_PROD["CXXFLAGS_PROD<br/>-O2<br/>(Makefile.cbm:80)"]
        CXXFLAGS_TEST["CXXFLAGS_TEST<br/>-g -O1 -fsanitize=address,undefined<br/>(Makefile.cbm:106)"]
        CXXFLAGS_TSAN["CXXFLAGS_TSAN<br/>-g -O1 -fsanitize=thread<br/>(Makefile.cbm:125-126)"]

        CXXFLAGS_COMMON --> CXXFLAGS_PROD
        CXXFLAGS_COMMON --> CXXFLAGS_TEST
        CXXFLAGS_COMMON --> CXXFLAGS_TSAN
    end
```

### Key Points

- **Overridable Compiler:** Users or CI can override `CC`, `CXX`, and `ARCHFLAGS` to target different platforms [Makefile.cbm:10-22]().
- **Sanitizer Builds:** 
  - `test` target builds with ASan/UBSan.
  - `test-tsan` target builds with ThreadSanitizer.
  - The macro `CBM_SANITIZED_BUILD` keys conditional code on sanitizer presence [Makefile.cbm:93-127]().
- **Static Linking & Libraries on Windows:** Additional libraries such as `ws2_32`, `psapi`, `shell32`, and `advapi32` are linked statically. Stack size increased to 8M (`-Wl,--stack,8388608`) to avoid crashes in deep recursion scenarios (which occur in parsing) [Makefile.cbm:128-131]().
- **Test Seams (Test-only Code):** Activated by `TEST_SEAMS=1` in make invocation enabling test constructs [Makefile.cbm:68-72]().

**Sources:** [Makefile.cbm:1-130](), [scripts/build.sh:1-159](), [scripts/env.sh:1-132]()

---

## Build and Environment Scripts

- `scripts/build.sh` is the canonical production build driver:
  - Supports options: `--with-ui` (embed the 3D graph UI), `--version` (version stamp), `--arch` (architecture override).
  - It invokes `make -f Makefile.cbm` with appropriate flags and manages cleaning and environment setup.
  - Uses a verified compiler cache (`ccache`) unless explicitly disabled, ensuring content-based cache correctness.
  - Cleans build artifacts in `build/c` by default [scripts/build.sh:1-159]().

- `scripts/env.sh` sets environment variables for OS detection (`darwin`, `linux`, `windows`), architecture detection with macOS Rosetta-aware adjustments, sets `ARCHFLAGS` for clang on macOS, and configures the number of CPU cores (`NPROC`).
  - Detects and verifies compiler compatibility for the target architecture by attempting a trivial compile.
  - Wraps compiler calls with `ccache` if available.
  - Prints detailed environment summary on invocation for diagnostics [scripts/env.sh:1-132]().

- `scripts/clean.sh` removes build artifacts selectively, including embedded UI assets and generated files, ensuring a clean state for rebuilds [scripts/clean.sh:1-40 (not fully shown)]().

- `scripts/lint.sh` runs linter tools on source, including `clang-tidy` integrated with the build environment and custom rule sets (not shown fully).

**Sources:** [scripts/build.sh:1-159](), [scripts/env.sh:1-132](), [scripts/clean.sh:1-40](), [scripts/lint.sh:1-80 (not fully shown)]()

---

## Vendored C Libraries

To avoid runtime library dependencies, the project vendors multiple high-performance and stable libraries directly in the source tree.

| Library    | Path                                       | License      | Purpose                         | Notes / Implementation                                                                                              |
|------------|--------------------------------------------|--------------|--------------------------------|---------------------------------------------------------------------------------------------------------------------|
| SQLite 3   | `vendored/sqlite3/`                        | Public Domain| Persistent graph store          | Core SQL engine with patched `MAX_PATHNAME` to 4096 (supporting large paths) [THIRD_PARTY.md:113-117]()              |
| mimalloc   | `vendored/mimalloc/`                       | MIT          | Memory allocator                | Used in production to replace libc malloc. On Windows, wrapped statically and linked aggressively [Makefile.cbm]()  |
| yyjson     | `vendored/yyjson/`                         | MIT          | High-speed JSON parsing         | Used for MCP JSON-RPC parsing and UI communication [THIRD_PARTY.md:77]()                                            |
| xxHash     | `vendored/xxhash/`                         | BSD-2-Clause | Fast hashing                   | Used for node identity and deduplication [THIRD_PARTY.md:78]()                                                     |
| TRE        | `vendored/tre/`                            | BSD-2-Clause | POSIX regex engine             | Pattern matching for graph search [THIRD_PARTY.md:79]()                                                           |
| LZ4        | `internal/cbm/vendored/lz4/`               | BSD-2-Clause | Compression                   | Memory-resident artifact storage [THIRD_PARTY.md:80]()                                                            |
| Zstandard  | `internal/cbm/vendored/zstd/`              | BSD-3-Clause | Compression                   | Disk artifact compression [THIRD_PARTY.md:81]()                                                                    |
| Verstable  | `internal/cbm/vendored/verstable/`          | MIT          | Hash table implementation      | Open-addressed hash maps optimized for symbol resolution [THIRD_PARTY.md:109]()                                     |
| wyhash     | `internal/cbm/vendored/wyhash/`             | Unlicense    | Hashing                       | Fastest existing string interning hash [THIRD_PARTY.md:110]()                                                      |

### Memory Management Binding

- The production build flag `CBM_BIND_TS_ALLOCATOR=1` causes Tree-sitter's runtime allocator to be bound to `mimalloc` for more efficient memory handling.
- This binding is disabled in test builds where sanitizers require standard C runtime allocation to avoid cross-allocator errors [Makefile.cbm:75-79]().

**Sources:** [Makefile.cbm:60-80](), [THIRD_PARTY.md:97-111](), [vendored/sqlite3/PATCHES.md]()

---

## Vendored Tree-sitter Grammars

- More than 159 pre-generated Tree-sitter parsers are vendored in `internal/cbm/vendored/grammars/`.
- These parsers are compiled into the binary statically to provide immediate language support without runtime downloads.
- The grammars originate from upstream open-source repositories, with license compliance tracked, and local modifications documented [THIRD_PARTY.md:8-70]().

```mermaid
graph TD
    subgraph "Grammar Processing"
        Grammar_Source["Tree-sitter Grammar Source<br/>(internal/cbm/vendored/grammars/<lang>/)"]
        Grammar_Source --> Vendor_Script["vendor-grammar.sh"]
        Vendor_Script --> Generated_Parser_C["Generated parser.c and scanner.c"]
        Generated_Parser_C --> Makefile_CBM["Makefile.cbm Compilation"]
    end

    subgraph "Runtime Integration"
        Makefile_CBM --> TS_Runtime_Lib["Tree-sitter Runtime (internal/cbm/vendored/ts_runtime/)"]
        TS_Runtime_Lib --> CBM_Extraction_Engine["cbm_extract_file() (internal/cbm/cbm.c:190)"]
    end

    subgraph "Extracted Entities"
        CBM_Extraction_Engine --> CBMDefinition_Node["CBMDefinition Nodes (Function, Class, etc.)<br/>(internal/cbm/cbm.h:182)"]
        CBM_Extraction_Engine --> CBMCall_Node["CBMCall Nodes<br/>(internal/cbm/cbm.h:240)"]
        CBM_Extraction_Engine --> CBMUsage_Node["CBMUsage Nodes<br/>(internal/cbm/cbm.h:258)"]
    end
```

- Custom grammars such as for `form` and `magma` languages are included and maintained in the same manner.
- The Tree-sitter runtime has a local patch capping recursive parser merges at 512 levels to avoid stack overflow in deeply nested inputs [THIRD_PARTY.md:16-25]().

**Sources:** [THIRD_PARTY.md:8-70](), [Makefile.cbm:32-36](), [internal/cbm/cbm.c:190-195](), [internal/cbm/cbm.h:182-267]()

---

## Semantic Vector Data (Nomic Embeddings)

- Semantic code search uses static quantized token embeddings from the `nomic-embed-code` model.
- These embeddings live in `vendored/nomic/`.
- The vector data and metadata are embedded directly into the binary as static data arrays, enabling fast vector similarity without runtime model loading [THIRD_PARTY.md:98-107]().

**Sources:** [THIRD_PARTY.md:98-107]()

---

## Frontend Asset Embedding (3D Graph UI)

The optional 3D graph UI is implemented in React and Three.js and served from an embedded HTTP server inside the binary.

```mermaid
graph TD
    subgraph "Frontend Build"
        React_Source["graph-ui/src/*"]
        React_Source --> NPM_Build["npm run build (graph-ui/package.json)"]
        NPM_Build --> React_Dist["graph-ui/dist/ (JS, CSS, HTML)"]
    end

    subgraph "Asset Embedding"
        React_Dist --> Embed_Frontend_Script["scripts/embed-frontend.sh"]
        Embed_Frontend_Script --> Linkable_Object["C Object Files via ld (Linux) or od/cc (macOS/Windows)<br/>(scripts/embed-frontend.sh:71-89)"]
        Linkable_Object --> embedded_assets_c["src/ui/embedded_assets.c"]
        embedded_assets_c --> Makefile_CBM["Makefile.cbm (linked into cbm-with-ui)"]
    end

    subgraph "Runtime Access"
        HTTP_Request["HTTP Request to 3D UI (e.g., /index.html)"]
        HTTP_Request --> cbm_embedded_lookup["cbm_embedded_lookup(path)"]
        cbm_embedded_lookup --> Embedded_Binary_Data["Access embedded static files"]
    end
```

- Linux uses zero-bloat ELF binary embedding with `ld -r -b binary` command.
- macOS/Windows use `od`-generated C arrays compiled as static objects.
- A generated `CBM_EMBEDDED_FILES` table maps HTTP request paths to embedded binary data symbols for lookup [scripts/embed-frontend.sh:1-194](), [scripts/clean.sh:26-33]().

**Sources:** [scripts/embed-frontend.sh:1-194](), [scripts/clean.sh:26-34](), [THIRD_PARTY.md:92-94]()

---

## Linting and Code Quality Targets

- `lint` targets are declared in `Makefile.cbm` (not fully shown) and invoked via `scripts/lint.sh`.
- These run tools like `clang-tidy` with strict warnings and error policies.
- The lint system integrates with the build to provide context-aware static analysis.

**Sources:** [scripts/lint.sh:1-80 (partial)]()

---

## Platform Toolchains and Nix Build (`flake.nix`)

- The `flake.nix` file configures development shells and packages for multiple platforms: ARM64 and x86_64 for both Darwin and Linux.
- Supports cross-building macOS universal binaries by targeting the alternate architecture's zlib statically.
- Defines `codebase-memory-mcp` package builds with pinned version `0.11.0` using GNU Make.
- Includes building the React graph UI package separately using `buildNpmPackage` for offline npm dependency resolution.
- Allows composition of the server binary with embedded UI assets (`codebase-memory-mcp-ui`) by copying prebuilt frontend assets and running the embed script before linking [flake.nix:1-150]().

**Sources:** [flake.nix:1-150]()

---

## Summary Diagram: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        UI["3D Graph UI Frontend"]
        Parsing["Language Parsing"]
        Storage["Graph Storage"]
        VectorSearch["Semantic Vector Search"]
        Build["Build System"]
        Lint["Lint & Tests"]
        Vendors["Vendored Libraries"]
    end

    subgraph "Code Entities"
        UI_pkg["graph-ui/ (React frontend)"]
        Embed_Script["scripts/embed-frontend.sh"]
        HTTP_Server["src/ui/http_server.c"]
        TS_Runtime["internal/cbm/vendored/ts_runtime/"]
        Extract["internal/cbm/cbm.c"]
        SQL_Store["vendored/sqlite3/"]
        Nomic["vendored/nomic/"]
        Makefile["Makefile.cbm"]
        Build_Script["scripts/build.sh"]
        Lint_Script["scripts/lint.sh"]
        Libraries["vendored/(sqlite3,mimalloc,yyjson,xxhash,tre,zstd,lz4,verstable)"]
    end

    UI --> UI_pkg
    UI_pkg --> Embed_Script
    Embed_Script --> Makefile
    HTTP_Server --> Makefile
    Parsing --> TS_Runtime
    TS_Runtime --> Extract
    Extract --> SQL_Store
    Storage --> SQL_Store
    VectorSearch --> Nomic
    Build --> Makefile
    Build --> Build_Script
    Build --> Libraries
    Lint --> Lint_Script
    Lint_Script --> Makefile
    Vendors --> Libraries
```

---

This detailed overview illustrates the integrated role of the build system, vendored libraries, semantic data, and the embedded frontend assets that combine to deliver the performant native MCP server and tooling experience.

---

**Sources:**  
[Makefile.cbm:1-130](), [scripts/build.sh:1-159](), [scripts/env.sh:1-132](), [scripts/clean.sh:1-40](),  
[THIRD_PARTY.md:7-123](), [scripts/embed-frontend.sh:1-194](), [flake.nix:1-150](), [scripts/lint.sh](),  
[internal/cbm/cbm.c:180-195](), [internal/cbm/cbm.h:180-267]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/issue-labeler.yml](.github/issue-labeler.yml)
- [.github/label-actions.yml](.github/label-actions.yml)
- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/_lint.yml](.github/workflows/_lint.yml)
- [.github/workflows/_security.yml](.github/workflows/_security.yml)
- [.github/workflows/_smoke.yml](.github/workflows/_smoke.yml)
- [.github/workflows/_soak.yml](.github/workflows/_soak.yml)
- [.github/workflows/_test.yml](.github/workflows/_test.yml)
- [.github/workflows/bug-repro.yml](.github/workflows/bug-repro.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [.github/workflows/dry-run.yml](.github/workflows/dry-run.yml)
- [.github/workflows/fast-repro.yml](.github/workflows/fast-repro.yml)
- [.github/workflows/issue-labeler.yml](.github/workflows/issue-labeler.yml)
- [.github/workflows/label-actions.yml](.github/workflows/label-actions.yml)
- [.github/workflows/nightly-soak.yml](.github/workflows/nightly-soak.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/smoke.yml](.github/workflows/smoke.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [pkg/chocolatey/codebase-memory-mcp.nuspec](pkg/chocolatey/codebase-memory-mcp.nuspec)
- [pkg/chocolatey/tools/chocolateyInstall.ps1](pkg/chocolatey/tools/chocolateyInstall.ps1)
- [pkg/go/cmd/codebase-memory-mcp/main.go](pkg/go/cmd/codebase-memory-mcp/main.go)
- [pkg/npm/package.json](pkg/npm/package.json)
- [pkg/pypi/pyproject.toml](pkg/pypi/pyproject.toml)
- [pkg/pypi/src/codebase_memory_mcp/_cli.py](pkg/pypi/src/codebase_memory_mcp/_cli.py)
- [scripts/ci/check-binary-composition.sh](scripts/ci/check-binary-composition.sh)
- [scripts/ci/extract-release-archives.sh](scripts/ci/extract-release-archives.sh)
- [scripts/ci/gen-mcpb-registry-entries.sh](scripts/ci/gen-mcpb-registry-entries.sh)
- [scripts/ci/prepare-release-candidates.sh](scripts/ci/prepare-release-candidates.sh)
- [scripts/ci/smoke-artifact.sh](scripts/ci/smoke-artifact.sh)
- [scripts/package-release.sh](scripts/package-release.sh)
- [scripts/smoke-local.sh](scripts/smoke-local.sh)
- [scripts/test.sh](scripts/test.sh)
- [server.json](server.json)
- [test-infrastructure/vm/vm-smoke.sh](test-infrastructure/vm/vm-smoke.sh)
- [tests/test_mcpb_bundle_contract.sh](tests/test_mcpb_bundle_contract.sh)
- [tests/test_mcpb_registry_entries_contract.sh](tests/test_mcpb_registry_entries_contract.sh)
- [tests/test_release_archive_extractor_contract.sh](tests/test_release_archive_extractor_contract.sh)
- [tests/test_release_candidate_derivation_contract.sh](tests/test_release_candidate_derivation_contract.sh)
- [tests/test_venue_parity_contract.sh](tests/test_venue_parity_contract.sh)

</details>



This page provides a detailed technical overview of the continuous integration and continuous delivery (CI/CD) pipeline and release process for the `codebase-memory-mcp` project. The documentation covers the GitHub Actions workflows orchestrating linting, testing, multi-platform builds, smoke and soak tests, draft release creation, artifact signing, security gates (VirusTotal, SBOM, CodeQL, Scorecard), and final release verification and publishing.

---

## Release Workflow Architecture

The release is orchestrated by the `release.yml` GitHub Actions workflow, which is manually triggered via `workflow_dispatch`. The pipeline follows a staged approach with a sequential core and parallel security gates. Key phases include linting, testing, building multi-platform binaries, smoke and soak tests for runtime validation, creating a draft release, attesting artifacts, and then a final verification phase that includes VirusTotal scanning prior to publishing.

A conceptual job dependency graph is:

```mermaid
graph TD
    Trigger["workflow_dispatch<br/>(release.yml)"]

    Security["security job<br/>(_security.yml)<br/>CodeQL + Static Analysis"]
    Lint["lint job<br/>(_lint.yml)<br/>cppcheck + clang-format"]
    Test["test job<br/>(_test.yml)<br/>Unit + Integration"]
    Build["build job<br/>(_build.yml)<br/>Multi-platform Matrix"]
    Smoke["smoke job<br/>(_smoke.yml)<br/>Binary Validation"]
    Soak["soak job<br/>(_soak.yml)<br/>Endurance + ASan"]
    ReleaseDraft["release-draft job<br/>Draft Release + Signing"]
    VerifyPublish["verify job<br/>VirusTotal Scan + Publishing"]

    Trigger --> Security
    Trigger --> Lint
    Lint --> Test
    Test --> Build
    Build --> Smoke
    Build --> Soak
    Smoke --> ReleaseDraft
    Soak --> ReleaseDraft
    ReleaseDraft --> VerifyPublish
    Security --> VerifyPublish
```

**Implementation Highlights:**

- The `security` job (from `_security.yml`) runs **immediately and in parallel** to all other stages, only blocking the final `verify` job.
- The `lint` job verifies static analysis and formatting.
- The `test` phase runs unit and integration tests across platforms; it may be skipped for re-releases known to have green tests.
- The `build` phase produces native binaries for multiple platforms and architectures.
- `smoke` and `soak` run binary validation and endurance tests respectively.
- The `release-draft` job aggregates artifacts, runs attestations (provenance and checksums), and creates a GitHub draft release.
- The `verify` job uses VirusTotal scans to force a final security check before publishing publicly.

This design ensures that security assessments do not hold up normal CI stages but still gate the final release. Optional phase skips carefully maintain artifact integrity without silent skipping downstream steps [release.yml:1-176](), [dry-run.yml:1-87]().

Sources: [.github/workflows/release.yml:1-176](), [.github/workflows/dry-run.yml:1-87]()

---

## Multi-Platform Builds

The project supports 6 main platform/architecture targets compiled to native binaries with the embedded Graph UI:

| Platform       | Runner          | GOOS    | GOARCH  | Toolchain           | Archive Format |
|--------------- |---------------- |---------|---------|---------------------|----------------|
| Linux AMD64    | ubuntu-latest   | linux   | amd64   | gcc/g++             | `.tar.gz`      |
| Linux ARM64    | ubuntu-24.04-arm| linux   | arm64   | gcc/g++             | `.tar.gz`      |
| macOS ARM64    | macos-14        | darwin  | arm64   | cc/c++              | `.tar.gz`      |
| macOS AMD64    | macos-15-intel  | darwin  | amd64   | cc/c++              | `.tar.gz`      |
| Windows AMD64  | windows-latest  | windows | amd64   | msys2 clang/msys2   | `.zip`         |
| Windows ARM64  | windows-11-arm  | windows | arm64   | msys2 clang/msys2   | `.zip`         |

### Key Implementation Details:

- The `_build.yml` workflow defines a matrix strategy for these platforms with appropriate compilers (`gcc` for Linux, `cc` for macOS, and `clang` via msys2 for Windows) [build.yml:29-54]().
- Node.js setup (`actions/setup-node`) is performed to prepare for frontend-related compilation steps [build.yml:69-72]().
- The build executes via `scripts/build.sh` with flags for UI embedding and optional version tags [build.yml:73-83](), [build.yml:136-146]() (also for Windows) [build.yml:114-185]().
- After building each binary, the script `scripts/ci/prepare-release-candidates.sh` is invoked to derive stripped and unstripped candidate binaries, generating release candidate directories [build.yml:89-94]().
- The Software Bill of Materials (SBOM) is generated by `scripts/gen-third-party-notices.sh`, producing compliant third-party notices stored alongside release candidates [build.yml:95-96]().
- Provenance attestations for candidates and included artifacts are generated with `actions/attest-build-provenance` [build.yml:99-107]().
- The resulting release candidates are uploaded as artifacts for downstream consumption and testing.

Sources: [.github/workflows/_build.yml:22-83](), [.github/workflows/_build.yml:114-185](), [.github/workflows/_build.yml:89-107]()

---

## GitHub Actions Workflows Overview

The repository leverages multiple reusable workflows to modularize CI/CD functionality:

| Workflow            | Purpose                                              | Notes                                  |
|---------------------|------------------------------------------------------|----------------------------------------|
| `release.yml`         | Orchestrates full release pipeline                   | Manual trigger, full gated pipeline    |
| `dry-run.yml`          | Manual dry run for iterative CI check without release | Supports skipping steps for faster runs|
| `_build.yml`           | Build native binaries for all supported platforms   | Matrix build, produces candidates      |
| `_test.yml`            | Runs unit and integration tests                      | Sharded test suites for concurrency    |
| `_smoke.yml`           | Smoke test release binaries                          | Runs tests on released binaries        |
| `_soak.yml`             | Endurance tests (memory leak, ASan) over intervals   | Optional soak legs and durations       |
| `_lint.yml`             | Static code analysis and linting                     | cppcheck, clang-format                  |
| `_security.yml`         | Security static analysis and CodeQL gates            | Runs in parallel with CI but gates release |
| `pr.yml`                | PR validation pipeline                               | Checks PR changes, gates on product code|
| `codeql.yml`            | Static Application Security Testing (CodeQL)         | Specific for C/C++ code scanning        |
| `scorecard.yml`         | Runs OpenSSF Security Scorecard                       | Weekly and on push                      |
| `nightly-soak.yml`      | Nightly long soak jobs for memory regressions        | Scheduled nightly runs                   |

These workflows are interconnected, often calling reusable workflows from each other to share code and logic, e.g. `lint`, `test`, `build` reused in both `pr.yml`, `dry-run.yml`, and `release.yml` pipelines [release.yml:44-148](), [dry-run.yml:63-153](), [pr.yml:34-150]().

Sources: [.github/workflows/release.yml](), [.github/workflows/dry-run.yml](), [.github/workflows/_build.yml](), [.github/workflows/_test.yml](), [.github/workflows/_lint.yml](), [.github/workflows/_smoke.yml](), [.github/workflows/_soak.yml](), [.github/workflows/pr.yml](), [.github/workflows/codeql.yml](), [.github/workflows/scorecard.yml](), [.github/workflows/nightly-soak.yml]()

---

## Quality and Security Gates

### 1. Linting and Static Analysis

- The `_lint.yml` workflow runs static analysis using the `cppcheck` tool and enforces format checks with `clang-format` [lint.yml:13-54]().
- It enforces a policy disallowing unchecked test skips to maintain robustness.
- Additional memory-analyzer checks are performed via `clang-tidy` in the `lint-mem` job, focusing on potential leaks and undefined behavior [lint.yml:57-79]().
- CodeQL SAST via GitHub’s native CodeQL tool analyzes C/C++ code for security vulnerabilities. This runs on pushes and PRs targeting the main branch [codeql.yml:17-44]().

### 2. Runtime Validation: Smoke Tests

- The `_smoke.yml` workflow downloads the released binaries and runs `scripts/smoke-local.sh` to verify basic runtime functionality on all platforms [smoke.yml:115-121]().
- The same harness is used locally and for PR workloads, ensuring test parity.
- Security audits running on the binaries check for leakage via calls to `scripts/security-strings.sh`, `scripts/security-install.sh`, and `scripts/security-network.sh` [smoke.yml:122-128]().
- Runtime fuzzing is performed for Linux AMD64 to verify the robustness of parsers, with crash reproducers uploaded for debugging [smoke.yml:129-135]().
- Antivirus scanning is done via ClamAV on Linux hosts and Windows Defender on Windows hosts to confirm absence of threats in built binaries [smoke.yml:136-162]().

### 3. Soak Testing / Endurance

- The `_soak.yml` workflow implements soak tests that run binaries under prolonged, repeated workload scenarios to detect memory leaks or performance regressions [soak.yml:7-18]().
- Two soak modes exist: quick soak (10 minutes) and full soak with AddressSanitizer enabled [soak.yml:14-18]().
- Soak testing covers the supported platforms and architectures, including native ARM64 builds on Windows and Arm64 Linux/macos [soak.yml:32-161]().
- `scripts/soak-legs.sh` orchestrates the detailed soak leg sequences, selecting tests and managing duration [soak.yml:88-99]().
- Upload artifacts include soak metrics for later analysis.

### 4. Supply Chain Security and Provenance

- Third-party notices (SBOM) are generated automatically alongside binaries by `scripts/gen-third-party-notices.sh` [build.yml:95-96]().
- Release candidates are signed using the `cosign` tool via `actions/sign-release` [release.yml:212-219]() to cryptographically secure the release.
- Build provenance attestation records are produced and uploaded both for the candidates and the final checksums artifact [build.yml:99-107](), [release.yml:175-179]().
- The release verification step uses VirusTotal scanning on all published binaries as the last gate before permitting release publication [release.yml:202-210]().
- The registry entries for the released candidates are generated through scripts reflecting information like checksum hashes and platform info [scripts/gen-mcpb-registry-entries.sh].
- The artifact extraction and bundling scripts ensure that duplicate scan data is minimized to optimize VirusTotal usage.

### Automated Security Audits

- OpenSSF Scorecard runs weekly and on pushes, evaluating repository security best practices [scorecard.yml:11-33]().

Sources: [.github/workflows/_lint.yml](), [.github/workflows/_smoke.yml](), [.github/workflows/_soak.yml](), [.github/workflows/_security.yml](), [.github/workflows/release.yml](), [.github/workflows/codeql.yml](), [.github/workflows/scorecard.yml]()

---

## Release Artifact Packaging and Publishing

### Packaging Final Release Candidates

- The `package-release.sh` script creates the final release archive containers for each platform/architecture combination.
- It requires a pre-selected, final binary with its exact expected SHA-256 checksum to ensure byte-exact packaging.
- Each archive includes the executable, the LICENSE file, an OS-specific install script, and the `THIRD_PARTY_NOTICES.md` file.
- Linux and macOS produce `.tar.gz` archives; Windows uses `.zip` archives [package-release.sh:1-191]().
- For macOS, binaries are signed using platform tools before packaging.
- The script verifies hashes upon extraction to prevent accidental or malicious corruption.

### Release Draft Job

The `release-draft` job in `release.yml`:

- Downloads all release candidate artifacts and selection evidence files.
- Generates a `checksums.txt` file listing SHA-256 hashes for all archives and selection evidence.
- Signs, attests, and uploads checksums alongside the release artifacts.
- Creates or updates a GitHub draft release with the specified version.
- Auto-generates release notes based on commit history if not provided.
- Uses Cosign to sign the release metadata and aids in supply chain security [release.yml:158-201](), [release.yml:210-220]().

### Final Verification and Publish Job

- The `verify` job downloads draft release assets.
- Runs final VirusTotal scans to verify absence of known malware or security issues.
- If clean, the release is marked as published, making it publicly available.
- This job depends on the parallel security job and blocks publishing until all security checks pass [release.yml:200-220]().

### Release Artifact Data Flow

```mermaid
graph LR
    subgraph BuildPhase["_build.yml build phase"]
        B["_build.yml"]
        RC["Release Candidates<br/>(stripped/unstripped)"]
        TP["THIRD_PARTY_NOTICES.md (SBOM)"]
        Prov["Provenance Attestation"]
        B --> RC
        RC --> TP
        RC --> Prov
    end

    subgraph VerificationPhase["_smoke.yml and _soak.yml"]
        S["_smoke.yml"]
        O["_soak.yml"]
        Binaries["Selected Binaries"]
        S --> Binaries
        O --> Binaries
        Binaries --> SmokeTest["Smoke Test (scripts/smoke-local.sh)"]
        Binaries --> SoakTest["Soak Test (scripts/soak-legs.sh)"]
        SmokeTest --> SecurityAudits["Security Audits (strings, install, network)"]
        SmokeTest --> Fuzzing["Fuzzing (security-fuzz.sh)"]
        SmokeTest --> AVScan["Antivirus Scan (ClamAV, Windows Defender)"]
    end

    subgraph PackagingPhase["release-draft job"]
        RD["release-draft"]
        SelectionEvidence["Release Selection Evidence<br/>(release-candidates.tsv, virustotal-candidate-results.tsv)"]
        Checksums["SHA256 Checksums (checksums.txt)"]
        AttestChecksums["Attested Checksums"]
        DraftRelease["GitHub Draft Release"]
        RD --> Binaries
        RD --> SelectionEvidence
        Binaries & SelectionEvidence --> Checksums
        Checksums --> AttestChecksums
        AttestChecksums --> DraftRelease
    end

    subgraph PublishPhase["verify job"]
        VP["verify"]
        DraftReleaseArtifacts["Draft Release Artifacts"]
        VirusTotal["VirusTotal Scan"]
        Publish["Publish Release"]
        VP --> DraftReleaseArtifacts
        DraftReleaseArtifacts --> VirusTotal
        VirusTotal --> Publish
    end
```

Sources: [.github/workflows/_build.yml](), [.github/workflows/_smoke.yml](), [.github/workflows/_soak.yml](), [.github/workflows/release.yml](), [scripts/package-release.sh]()

---

## Candidate Selection, Checksums, SBOM, and Cosign Signing

### Candidate Derivation and Selection

- The build scripts produce both **stripped** and **unstripped** candidate binaries per platform.
- Scripts like `scripts/ci/prepare-release-candidates.sh` prepare the release candidate directories.
- Candidate selection includes VirusTotal scanning to identify the cleaner binary for inclusion. This scanning happens during the build phase with the option to `scan_candidates` or skip it in dry runs.
- Release binaries are immutable within the pipeline to avoid silent mutation or drift.

### Checksums and Evidence

- SHA-256 checksums are generated for all release containers and supporting files (`release-candidates.tsv`, `virustotal-candidate-results.tsv`, `release-selection.tsv`).
- Checksums files also include legacy aliases to maintain backward compatibility.
- The checksum generation uses standard SHA-256 commands and encoding to ensure consistent verification.

### SBOM Generation

- SBOM files are generated per target using `scripts/gen-third-party-notices.sh`.
- They conform to SPDX and include third-party notices for all bundled dependencies.
- SBOM accompanies every release candidate and is included in the release artifact archives.

### Cosign Artifact Signing

- Cosign is invoked via GitHub Actions (`actions/sign-release`) to produce digital signatures for release artifacts and tags.
- Signing provides cryptographic integrity guarantee for the release.
- Provenance attestations document the build environment and exact artifacts signed.
- This allows consumers to verify artifact authenticity via standard supply chain tools [release.yml:210-220]().

Sources: [.github/workflows/_build.yml:89-110](), [.github/workflows/release.yml:158-220](), [scripts/package-release.sh]()

---

## GitHub Actions Job Details: Summary of Key Workflows

| Workflow                  | Main Roles and Key Functions                                                                              | Key Scripts / Tools                             |
|---------------------------|----------------------------------------------------------------------------------------------------------|------------------------------------------------|
| `release.yml`             | End-to-end release pipeline — manual trigger, manages gating and sequencing                               | This YAML — orchestrates all                     |
| `_security.yml`           | Runs static security scans including CodeQL and OpenSSF Scorecard, outputs pass/fail gates                | CodeQL, Scorecard, static analyzers             |
| `_lint.yml`               | Performs cppcheck static analysis and enforces clang-format style                                       | `scripts/lint.sh`                                |
| `_test.yml`               | Runs unit and integration test suites in parallel, supports test sharding                                 | `scripts/test.sh`                                |
| `_build.yml`              | Builds binaries for all platforms with UI, generates candidates, third-party notices and attestations    | `scripts/build.sh`, `scripts/ci/prepare-release-candidates.sh`, `scripts/gen-third-party-notices.sh` |
| `_smoke.yml`              | Downloads release candidates and runs smoke tests (basic runtime verification) on all platforms          | `scripts/smoke-local.sh`, security audit scripts, antivirus scans |
| `_soak.yml`               | Runs endurance soak tests with configurable durations and ASan mode                                      | `scripts/soak-legs.sh`                           |
| `dry-run.yml`             | Manual comprehensive run of the full pipeline without publishing                                         | Calls lint, test, build etc.                     |
| `pr.yml`                  | Pull Request validation: lightweight run gating on security, lint, and core platform smoke only          | Matrix build and test for PRs                    |
| `scorecard.yml`           | Runs OpenSSF Scorecard to generate security posture report                                               | ossf/scorecard-action                            |
| `codeql.yml`              | Runs GitHub CodeQL SAST for C/C++ code                                                                 | GitHub codeql-action                             |
| `nightly-soak.yml`        | Nightly extended soak testing to catch long-term regressions                                            | Similar to soak builds but extended duration    |

Sources: [.github/workflows/release.yml](), [.github/workflows/_security.yml](), [.github/workflows/_lint.yml](), [.github/workflows/_test.yml](), [.github/workflows/_build.yml](), [.github/workflows/_smoke.yml](), [.github/workflows/_soak.yml](), [.github/workflows/pr.yml](), [.github/workflows/scorecard.yml](), [.github/workflows/codeql.yml](), [.github/workflows/nightly-soak.yml]()

---

## Natural Language to Code Entity Bridge Diagrams

### CI/CD System Architecture: Workflow to Script and Key Files

```mermaid
graph TD
    A["GitHub Actions Workflows"]
    R[".github/workflows/release.yml"]
    DR[ ".github/workflows/dry-run.yml"]
    PR[ ".github/workflows/pr.yml"]
    BL[ ".github/workflows/_build.yml"]
    TS[ ".github/workflows/_test.yml"]
    LN[ ".github/workflows/_lint.yml"]
    SM[ ".github/workflows/_smoke.yml"]
    SK[ ".github/workflows/_soak.yml"]
    SEC[ ".github/workflows/_security.yml"]
    CQ[ ".github/workflows/codeql.yml"]
    SC[ ".github/workflows/scorecard.yml"]
    
    SBUILD["scripts/build.sh"]
    PREP["scripts/ci/prepare-release-candidates.sh"]
    SBOM["scripts/gen-third-party-notices.sh"]
    TESTS["scripts/test.sh"]
    SMOKE["scripts/smoke-local.sh"]
    SOAK["scripts/soak-legs.sh"]
    PKG["scripts/package-release.sh"]
    
    A -->|Main orchestrator| R
    R --> BL
    R --> TS
    R --> LN
    R --> SM
    R --> SK
    R --> SEC
    R --> CQ
    R --> SC
    DR --> LN
    DR --> TS
    DR --> BL
    DR --> SM
    DR --> SK
    PR --> LN
    PR --> TS
    
    BL --> SBUILD
    BL --> PREP
    BL --> SBOM
    
    TS --> TESTS
    
    SM --> SMOKE
    SK --> SOAK
    
    R --> PKG
```

### Release Candidate Artifact Flow and Signing

```mermaid
graph TD
    Build[Build jobs (_build.yml)]
    Candidates["Release Candidates<br/>(stripped/unstripped)"]
    SBOM["SBOM (THIRD_PARTY_NOTICES.md)"]
    Attests["Provenance attestations"]
    Uploads["Upload artifacts"]
    Smoke["Smoke tests (_smoke.yml)"]
    Soak["Soak tests (_soak.yml)"]
    Draft["Release Draft (release-draft job)"]
    Checksums["SHA256 Checksums + Signatures"]
    VirusTotal["VirusTotal scan (verify job)"]
    Publish["Final Release Publish"]
    
    Build --> Candidates
    Candidates --> SBOM
    Candidates --> Attests
    Candidates --> Uploads
    Uploads --> Smoke
    Uploads --> Soak
    Smoke --> Draft
    Soak --> Draft
    Draft --> Checksums
    Checksums --> VirusTotal
    VirusTotal --> Publish
```

These diagrams facilitate mapping from the well-known CI/CD components and release phases to the actual codebase scripts, workflows, and artifacts.

Sources: [.github/workflows/release.yml](), [.github/workflows/_build.yml](), [.github/workflows/_smoke.yml](), [.github/workflows/_soak.yml](), [scripts/package-release.sh]()

---

# Summary

The CI/CD pipeline for `codebase-memory-mcp` features a robust, multilayered process encompassing static quality gates, multi-platform compiled binaries, rigorous runtime smoke and soak testing, security scanning, and cryptographically verified artifact publication. Key design features enable precise control over candidate selection with VirusTotal integration, supply chain security with SBOM and cosign signatures, and parallelized safety checks to maintain quick iteration while ensuring end-user trust.

This technical documentation maps the abstract pipeline phases directly to workflow files and supporting scripts, supporting contributor understanding and easy navigation through the project's release automation.

---

# References and Sources

- `.github/workflows/release.yml` [lines 1-176]()
- `.github/workflows/dry-run.yml` [lines 1-87]()
- `.github/workflows/_build.yml` [lines 22-110]()
- `.github/workflows/_smoke.yml` [lines 115-162]()
- `.github/workflows/_soak.yml` [lines 7-161]()
- `.github/workflows/_lint.yml` [lines 12-79]()
- `.github/workflows/_test.yml` [lines 24-141]()
- `.github/workflows/pr.yml` [lines 1-163]()
- `.github/workflows/codeql.yml` [lines 17-44]()
- `.github/workflows/scorecard.yml` [lines 11-33]()
- `scripts/package-release.sh` [lines 1-191]()
- `scripts/build.sh`
- `scripts/ci/prepare-release-candidates.sh`
- `scripts/gen-third-party-notices.sh`
- `scripts/smoke-local.sh`
- `scripts/soak-legs.sh`
- `scripts/test.sh`

---

# Page: Testing Patterns

# Testing Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cache-warm.yml](.github/workflows/cache-warm.yml)
- [Makefile.cbm](Makefile.cbm)
- [internal/cbm/lsp/kotlin_builtins.c](internal/cbm/lsp/kotlin_builtins.c)
- [scripts/ci/lint-mem.sh](scripts/ci/lint-mem.sh)
- [scripts/ci/msan-lane.sh](scripts/ci/msan-lane.sh)
- [scripts/ci/preflight-docker.sh](scripts/ci/preflight-docker.sh)
- [scripts/ci/require-all-green.sh](scripts/ci/require-all-green.sh)
- [scripts/ci/verify-shard-union.sh](scripts/ci/verify-shard-union.sh)
- [scripts/lint-mem-gate.py](scripts/lint-mem-gate.py)
- [scripts/lint-mem-whitelist.txt](scripts/lint-mem-whitelist.txt)
- [scripts/memlab-drive.py](scripts/memlab-drive.py)
- [scripts/memlab.sh](scripts/memlab.sh)
- [scripts/memwaste-padding.py](scripts/memwaste-padding.py)
- [scripts/memwaste-ratchet.py](scripts/memwaste-ratchet.py)
- [scripts/memwaste-report.py](scripts/memwaste-report.py)
- [scripts/memwaste-scaling.py](scripts/memwaste-scaling.py)
- [scripts/msan.sh](scripts/msan.sh)
- [scripts/run-tests-parallel.sh](scripts/run-tests-parallel.sh)
- [scripts/soak-legs.sh](scripts/soak-legs.sh)
- [scripts/soak-test.sh](scripts/soak-test.sh)
- [test-infrastructure/Dockerfile.msan](test-infrastructure/Dockerfile.msan)
- [tests/repro/repro_harness.h](tests/repro/repro_harness.h)
- [tests/repro/repro_invariant_breadth.c](tests/repro/repro_invariant_breadth.c)
- [tests/repro/repro_invariant_calls.c](tests/repro/repro_invariant_calls.c)
- [tests/repro/repro_invariant_discovery_fqn.c](tests/repro/repro_invariant_discovery_fqn.c)
- [tests/repro/repro_invariant_graph.c](tests/repro/repro_invariant_graph.c)
- [tests/repro/repro_invariant_lsp_rescue.c](tests/repro/repro_invariant_lsp_rescue.c)
- [tests/repro/repro_issue1692.c](tests/repro/repro_issue1692.c)
- [tests/repro/repro_issue363.c](tests/repro/repro_issue363.c)
- [tests/repro/repro_issue408.c](tests/repro/repro_issue408.c)
- [tests/repro/repro_issue409.c](tests/repro/repro_issue409.c)
- [tests/repro/repro_issue431.c](tests/repro/repro_issue431.c)
- [tests/repro/repro_issue480.c](tests/repro/repro_issue480.c)
- [tests/repro/repro_issue510.c](tests/repro/repro_issue510.c)
- [tests/repro/repro_issue514.c](tests/repro/repro_issue514.c)
- [tests/repro/repro_issue523.c](tests/repro/repro_issue523.c)
- [tests/repro/repro_issue546.c](tests/repro/repro_issue546.c)
- [tests/repro/repro_issue570.c](tests/repro/repro_issue570.c)
- [tests/repro/repro_issue571.c](tests/repro/repro_issue571.c)
- [tests/repro/repro_issue581.c](tests/repro/repro_issue581.c)
- [tests/repro/repro_issue627.c](tests/repro/repro_issue627.c)
- [tests/repro/repro_lsp_c_cpp.c](tests/repro/repro_lsp_c_cpp.c)
- [tests/repro/repro_lsp_go_py.c](tests/repro/repro_lsp_go_py.c)
- [tests/repro/repro_lsp_java_cs.c](tests/repro/repro_lsp_java_cs.c)
- [tests/repro/repro_lsp_kt_php_rust.c](tests/repro/repro_lsp_kt_php_rust.c)
- [tests/repro/repro_lsp_ts.c](tests/repro/repro_lsp_ts.c)
- [tests/repro/repro_main.c](tests/repro/repro_main.c)
- [tests/repro/repro_parallel_determinism.c](tests/repro/repro_parallel_determinism.c)
- [tests/repro/repro_ts_inherited_method.c](tests/repro/repro_ts_inherited_method.c)
- [tests/test_extraction_imports.c](tests/test_extraction_imports.c)
- [tests/test_extraction_inheritance.c](tests/test_extraction_inheritance.c)
- [tests/test_main.c](tests/test_main.c)
- [tests/test_memlab_runtime_isolation_contract.sh](tests/test_memlab_runtime_isolation_contract.sh)
- [tests/test_script_exec_bit_contract.sh](tests/test_script_exec_bit_contract.sh)
- [tests/test_soak_runtime_isolation_contract.sh](tests/test_soak_runtime_isolation_contract.sh)
- [tests/windows/mcp_stdio.py](tests/windows/mcp_stdio.py)
- [tests/windows/test_cli_non_ascii_arg.py](tests/windows/test_cli_non_ascii_arg.py)
- [tests/windows/test_daemon_lifecycle.py](tests/windows/test_daemon_lifecycle.py)
- [tests/windows/test_daemon_stability.py](tests/windows/test_daemon_stability.py)
- [tests/windows/test_hook_augment.py](tests/windows/test_hook_augment.py)
- [tests/windows/test_non_ascii_path.py](tests/windows/test_non_ascii_path.py)
- [tests/windows/test_ui_drive_listing.py](tests/windows/test_ui_drive_listing.py)

</details>



This page details the testing architecture, patterns, and associated tooling in the `codebase-memory-mcp` project. It covers core test runners and suites, in-memory stores with fixtures, approach to bug reproduction suites and sharding, sanitizer lanes (ASan/TSan/MSan/LSan), soak and fuzz testing scripts, Windows-specific Python tests, benchmarks, and shell contract tests.

---

## 1. Test Runner and Suites

### 1.1 Test Runner Architecture

The core test runner is implemented in C (`tests/test_main.c`). It includes and sequentially executes all registered test suites, incrementing global counters for passes, fails, and skips, which are declared in `test_framework.h` and defined in `test_main.c` [tests/test_main.c:1-180](). 

The runner initializes the testing environment variables disabling index supervisor to avoid recursive invocations (`cbm_setenv("CBM_INDEX_SUPERVISOR", "0", 1)`), prepares unbuffered output for crash resilience, and then dispatches suites covering foundational utilities, extraction logic, store layer, language-specific LSP modules, pipelining, security, integration, and finally a summary of results.

```mermaid
graph TD
    subgraph "tests/test_main.c"
        Main["main()"]
        EnvSetup["Setup environment (disable supervisor)"]
        Suites[
          "Foundation tests (arena, hash_table, str_util)
           Extraction tests
           Store tests (nodes, search, cypher)
           LSP tests (py, ts, go, c)
           Pipeline tests
           Security tests
           Integration tests"
        ]
        Cleanup["Cleanup resources"]
        Summary["Global tf_pass_count, tf_fail_count, tf_skip_count"]
    end

    Main --> EnvSetup
    EnvSetup --> Suites
    Suites --> Cleanup
    Cleanup --> Summary
```

Key tests include foundation utilities for arenas and hash tables, extraction sanity checks, graph store node and search consistency, LSP module validation, as well as pipeline correctness [tests/test_main.c]().

---

### 1.2 In-Memory Stores and Fixtures

Testing many graph and pipeline components heavily leverages in-memory SQLite databases to avoid overhead and allow deterministic resets. Test fixtures define initial graph states for queries and indexing, ensuring consistent, isolated environments.

The framework employs tightly scoped setup and teardown, with helpers to initialize SQLite stores fully in memory and caching predetermined graph nodes and edges for rapid reuse.

---

## 2. Bug Reproduction (Repro) Suite

A dedicated bug-reproduction runner exists separately from the gating test suite to hold open bug cases permanently flagged as failing (RED) to track regressions without blocking merges [tests/repro/repro_main.c:1-142]().

### 2.1 Architecture and Purpose

- The repro suite compiles and runs separately (`make test-repro`), avoiding gating pull requests with unintentional failures.
- Clusters are grouped by bug IDs or behavioral categories for targeted debugging.
- Tests assert specific found bugs and remain RED until the bug is fixed and the test changed.
- Controls are maintained to prove test fixtures and oracles are meaningful and validating expectations.
- The suite disables the index supervisor to avoid recursive process hangs during testing (`cbm_setenv("CBM_INDEX_SUPERVISOR", "0", 1)`).

```mermaid
graph TD
    Runner["repro_main.c main()"]
    Cluster1["suite_repro_issue471()"]
    Cluster2["suite_repro_invariant_calls()"]
    ClusterN["suite_repro_lsp_ts()"]
    Controls["Invariant & Control Suites"]
    KillSwitch["cbm_setenv('CBM_INDEX_SUPERVISOR', '0')"]
    
    Runner --> KillSwitch
    Runner --> Cluster1 & Cluster2 & ClusterN & Controls
```

This separation allows the team to track open issues continuously and to assert the ongoing presence of bugs until fixed without disrupting standard CI integrity.

### 2.2 Types of Bug Clusters

The repro suite includes:
- Extraction precision bugs.
- Lexical binding and call behavior.
- Language Service Protocol (LSP) pass invariants.
- Grammar extraction tests across 155+ languages.
- Parallel determinism (ensures multi-threaded runs yield bit-identical outputs).
- Cross-language resolution gaps.

---

## 3. Test Sharding

To accelerate CI, the test suite supports sharding (`CBM_TEST_SHARD="i/N"`), splitting the suite list deterministically among parallel jobs. The shard assignment is purely deterministic per run to allow union guards during merge gate checking. This ensures every shard executes a mutually exclusive subset of suites with no overlap or omissions [scripts/run-tests-parallel.sh:1-141]().

---

## 4. Sanitizer Lanes

The build system (`Makefile.cbm`) compiles tests with several sanitizer configurations to catch memory problems:

| Sanitizer | Usage | Notes |
|-----------|-------|-------|
| ASan + UBSan | Default test build | Detects address memory errors and undefined behavior. |
| TSan | Thread sanitizer lanes | Detects race conditions; can't be combined with ASan. |
| MSan | Memory sanitizer | Detects uninitialized memory reads; requires instrumented libc++/libc++abi, runs in specialized Docker image [scripts/msan.sh]() and test-infrastructure/Dockerfile.msan. |
| LSan | Leak sanitizer | Enabled within ASan builds to detect leaks. |

Each lane compiles a dedicated `test-runner` binary with appropriate flags, e.g., `-fsanitize=address,undefined` for ASan, `-fsanitize=thread` for TSan, or `-fsanitize=memory` with origins for MSan. The sanitizers are controlled via `SANITIZE` make variables and driver scripts [Makefile.cbm:80-126]().

MSan lane runs are carefully configured to suppress flaky stack overflows and isolate potential memory-init bugs. The MSan harness validates correct sanitization with a build config probe before running all suites [scripts/msan.sh]().

---

## 5. Soak and Fuzz Testing Scripts

### 5.1 Soak Test (`scripts/soak-test.sh`)

Soak tests perform endurance runs with a compressed workload sequence of queries, file mutations, reindexes, and idle periods. This validates memory stability and leak detection over extended periods (10 minutes to 4 hours) [scripts/soak-test.sh:1-150](). 

Key features:

- Supports "query-leak" mode (#581 detector), where after initial indexing no mutations or reindexes occur to isolate query-path leaks.
- Emits comprehensive metrics and performs pass/fail analysis based on RSS growth slope and ceilings.
- Adapts for native Windows, stamping strict DACLs on test directories to enforce production-like permissions preventing spurious failures on Windows runners.

### 5.2 Fuzz Testing

Automated fuzzing for potential security and stability bugs is built atop custom fuzz harnesses triggered via scripts. These provide malformed or edge-case inputs targeting parsers and query engines to identify crashes or undefined behaviors early.

---

## 6. Windows-Specific Python Tests

Windows platform has unique kernel semantics (file locking, DACL management) that prevent Wine from faithfully reproducing all behaviors. Dedicated Python test suites run on native Windows builds to ensure product correctness in this environment [tests/windows/test_non_ascii_path.py](), [tests/windows/test_hook_augment.py](), [tests/windows/test_cli_non_ascii_arg.py]().

### 6.1 Non-ASCII Path Handling

- Validates that indexing and caching admit non-ASCII repo paths with byte-identity to ASCII baselines.
- Confirms fixes for UTF-8 argv and wide-winapi access (GetCommandLineW and _wfopen) on Windows.
- Guards against regressions in multi-lingual path normalization and indexing, critical for international users.

### 6.2 Hook Augment Testing

- Validates that the shell-free PreToolUse hook augmenter fires correctly on Windows command forms.
- Ensures that drive-letter absolute paths produce graph symbol augmentation in the CLI tool.

### 6.3 CLI Argument Testing

- Checks that the CLI `index_repository` honors non-ASCII `repo_path` arguments passed through wide Windows command-line APIs.
- Exercises both JSON input and flag formats, asserting symbol extraction and indexing occur successfully.

---

## 7. Benchmarking

Two key benchmark scripts aid profiling and optimization of core system aspects:

| Script | Purpose |
|--------|---------|
| `benchmark-search-graph.sh` | Measures graph search query performance to identify bottlenecks in query execution and traversal. |
| `benchmark-index.sh`       | Measures indexing pipeline throughput on typical repositories, focusing on file discovery through semantic passes. |

These scripts are used continually to monitor and improve latency and throughput tradeoffs in the indexing and query pipeline subsystems.

---

## 8. Shell Contract Tests and CI Integration

Shell test scripts within `scripts/` provide contract testing for invariant behaviors in binary releases (e.g., Windows bundle contents), runtime isolation, leak detection, and overall CI gating.

The CI workflows invoke these tests with multiple sanitizer builds, sharding, and dockerized environments to ensure cross-platform correctness and security. Specialized scripts like `scripts/msan.sh` and `scripts/soak-test.sh` are strategic tools integrated into nightly and release candidate checks.

---

## System Overview Diagram: Test Runner and Suites with Sanitizer Lanes

```mermaid
flowchart TB
    subgraph "Test Runner System"
        Runner["tests/test_main.c: main()"]
        Suites["Multiple Test Suites:
          - Foundation
          - Extraction
          - Store
          - LSP
          - Pipeline
          - Security
          - Integration"]
        Sanitizers["Sanitizer Flags from Makefile.cbm:
          - ASan/UBSan (-fsanitize=address,undefined)
          - TSan (-fsanitize=thread)
          - MSan (-fsanitize=memory)
          - LSan (Leak sanitizer via ASan)"]
        Env["Test Environment Setup (cbm_setenv, unbuffered I/O)"]
        Counters["Global counters: tf_pass_count, tf_fail_count, tf_skip_count"]
    end

    Runner --> Env
    Env --> Suites
    Suites --> Counters
    Makefile["Makefile.cbm"] -.-> Sanitizers
    Sanitizers -.-> Runner
```

**Sources:** [tests/test_main.c:1-180](), [Makefile.cbm:62-126]().

---

## System Overview Diagram: Windows Python Tests Relation with Hook Augment and CLI

```mermaid
graph LR
    WindowsTests["Python Windows Tests Folder (tests/windows)"]
    HookAugment["test_hook_augment.py"]
    NonAsciiPath["test_non_ascii_path.py"]
    CliNonAscii["test_cli_non_ascii_arg.py"]
    Binary["codebase-memory-mcp.exe"]
    Daemon["coordination daemon"]
    CacheDir["CBM_CACHE_DIR environment"]
    RepoFixture["Non-ASCII repo fixtures (TypeScript/Go)"]

    WindowsTests --> HookAugment
    WindowsTests --> NonAsciiPath
    WindowsTests --> CliNonAscii
    HookAugment -->|Runs CLI `hook-augment`| Binary
    NonAsciiPath -->|Indexes ASCII & Non-ASCII repos| Binary
    CliNonAscii -->|Runs `cli index_repository` with non-ASCII arg| Binary
    Binary --> Daemon
    Daemon --> CacheDir
    HookAugment --> RepoFixture
    NonAsciiPath --> RepoFixture
    CliNonAscii --> RepoFixture
```

**Sources:** [tests/windows/test_hook_augment.py:1-148](), [tests/windows/test_non_ascii_path.py:1-198](), [tests/windows/test_cli_non_ascii_arg.py:1-144]().

---

# References

- `tests/test_main.c` — Core test runner, global counters, environment setup  
- `Makefile.cbm` — Sanitizer build flags and test compilation options  
- `tests/repro/repro_main.c` — Bug reproduction test suite and architecture  
- `scripts/soak-test.sh` — Soak test endurance script with Windows DACL handling  
- `scripts/msan.sh` and `test-infrastructure/Dockerfile.msan` — MemorySanitizer lane setup  
- `scripts/run-tests-parallel.sh` — Test sharding implementation  
- `tests/windows/test_non_ascii_path.py` — Windows path UTF-8 input guard tests  
- `tests/windows/test_hook_augment.py` — Windows hook augmenter regression guard  
- `tests/windows/test_cli_non_ascii_arg.py` — Windows CLI argv Unicode argument guard  
- Benchmark scripts and security fuzz tests within `scripts/`  

---

This page covers the comprehensive testing stack enabling high code quality, cross-platform correctness, and leak/security protection through layered strategies in `codebase-memory-mcp`.

**Sources:**  
[tests/test_main.c:1-180](), [Makefile.cbm:50-130](), [tests/repro/repro_main.c:1-142](),  
[scripts/soak-test.sh:1-150](), [scripts/msan.sh:1-131](), [scripts/run-tests-parallel.sh:1-141](),  
[tests/windows/test_non_ascii_path.py:1-198](), [tests/windows/test_hook_augment.py:1-148](), [tests/windows/test_cli_non_ascii_arg.py:1-144]()

---

# Page: Test Infrastructure and VM Harness

# Test Infrastructure and VM Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/vendored/grammars/sql/scanner.c](internal/cbm/vendored/grammars/sql/scanner.c)
- [scripts/smoke-fixture-server.py](scripts/smoke-fixture-server.py)
- [scripts/smoke-invariants.sh](scripts/smoke-invariants.sh)
- [test-infrastructure/Dockerfile](test-infrastructure/Dockerfile)
- [test-infrastructure/Dockerfile.lint](test-infrastructure/Dockerfile.lint)
- [test-infrastructure/Dockerfile.mingw](test-infrastructure/Dockerfile.mingw)
- [test-infrastructure/docker-compose.yml](test-infrastructure/docker-compose.yml)
- [test-infrastructure/run.sh](test-infrastructure/run.sh)
- [test-infrastructure/vm/README.md](test-infrastructure/vm/README.md)
- [test-infrastructure/vm/provision-windows.sh](test-infrastructure/vm/provision-windows.sh)
- [test-infrastructure/vm/ssh-common.sh](test-infrastructure/vm/ssh-common.sh)
- [test-infrastructure/vm/vm-run-tests.sh](test-infrastructure/vm/vm-run-tests.sh)
- [test-infrastructure/vm/win.sh](test-infrastructure/vm/win.sh)
- [test-infrastructure/vm/windows-bootstrap.ps1](test-infrastructure/vm/windows-bootstrap.ps1)
- [tests/test_smoke_runtime_isolation_contract.sh](tests/test_smoke_runtime_isolation_contract.sh)
- [tests/test_soak_daemon_recovery_contract.sh](tests/test_soak_daemon_recovery_contract.sh)
- [tests/test_vm_verdict_contract.sh](tests/test_vm_verdict_contract.sh)
- [tests/test_vm_worktree_manifest.sh](tests/test_vm_worktree_manifest.sh)

</details>



## Purpose and Scope

This page details the test infrastructure and virtualization harness for `codebase-memory-mcp`. The testing system bridges containerized multi-architecture local-CI legs (`test-infrastructure/`) with native real-Windows virtualization (`test-infrastructure/vm/`) to validate kernel-level security semantics, object ownership, POSIX/Windows compatibility, and strict product verdict contracts.

Sources: `[test-infrastructure/run.sh:1-39]`, `[test-infrastructure/vm/README.md:1-24]`

---

## 1. Containerized Local-CI Infrastructure (`test-infrastructure/`)

Local CI legs mirror GitHub Actions runners inside isolated Docker containers via `[test-infrastructure/run.sh]()` and `[test-infrastructure/docker-compose.yml]()`. The suite is designed to be core-count-independent for correctness, ensuring that timing, scheduling, and subprocess suites assert invariants (ordering, bounded-return, RUNNING poll state) rather than wall-clock assumptions.

### Key Service Legs in `docker-compose.yml`
*   `test`: Linux `arm64` native container running ASan, UBSan, and LeakSanitizer via `[test-infrastructure/docker-compose.yml:16-30]()`.
*   `test-amd64`: Linux `amd64` QEMU emulation container `[test-infrastructure/docker-compose.yml:31-45]()`.
*   `test-tsan` / `test-tsan-amd64`: ThreadSanitizer data-race gates requiring unconfined seccomp profiles and `setarch -R` (ADDR_NO_RANDOMIZE) to bypass high-entropy ASLR shadow-memory conflicts `[test-infrastructure/docker-compose.yml:72-118]()`.
*   `build-windows`: LLVM-MinGW based cross-compile service `[test-infrastructure/docker-compose.yml:141-148]()`.

```mermaid
graph TD
    subgraph "Host Environment"
        RS["run.sh\n[test-infrastructure/run.sh:1-39]"]
        DC["docker-compose.yml\n[test-infrastructure/docker-compose.yml:9-19]"]
    end

    subgraph "Docker Compose Services"
        T["test (arm64)\n[test-infrastructure/docker-compose.yml:16-30]"]
        TA["test-amd64\n[test-infrastructure/docker-compose.yml:31-45]"]
        TS["test-tsan\n[test-infrastructure/docker-compose.yml:72-98]"]
        BW["build-windows\n[test-infrastructure/docker-compose.yml:141-148]"]
    end

    subgraph "Canonical Scripts"
        S_TEST["scripts/test.sh\n[test-infrastructure/Dockerfile:41-42]"]
        S_BUILD["scripts/build.sh\n[test-infrastructure/docker-compose.yml:127]"]
        S_SMOKE["scripts/smoke-local.sh\n[test-infrastructure/docker-compose.yml:178]"]
    end

    RS -->|"docker compose run"| DC
    DC --> T
    DC --> TA
    DC --> TS
    DC --> BW
    T --> S_TEST
    TS --> S_TEST
    BW --> S_BUILD

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `[test-infrastructure/run.sh:1-130]`, `[test-infrastructure/docker-compose.yml:1-189]`

---

## 2. Docker Image Profiles

The test infrastructure defines specialized container images for different sanitizer lanes and cross-compilation targets:
*   `[test-infrastructure/Dockerfile]()`: The standard Ubuntu 24.04 noble image (`sha256:4fbb8e6a8395de5a7550b33509421a2bafbc0aab6c06ba2cef9ebffbc7092d90`) equipped with GCC, Make, zlib, ccache, git, curl, and python3 `[test-infrastructure/Dockerfile:11-29]`.
*   `[test-infrastructure/Dockerfile.mingw]()`: Uses `mstorsjo/llvm-mingw` to cross-compile Windows binaries, fetching and validating pre-compiled `zlib` packages against pinned SHA-256 hashes before initializing Wine for headless test execution `[test-infrastructure/Dockerfile.mingw:13-55]`.

Sources: `[test-infrastructure/Dockerfile:1-43]`, `[test-infrastructure/Dockerfile.mingw:1-67]`

---

## 3. Windows VM Provisioning and Smoke Harness (`test-infrastructure/vm/`)

Wine only compile-checks Windows binaries. Real Windows kernel semantics—object ownership, DACLs, token identity, and the Administrators-default-owner policy (`NoDefaultAdminOwner`)—require virtualization via a UTM ARM64 instance driven over local SSH `[test-infrastructure/vm/README.md:1-24]`.

### Provisioning Pipeline Components
1.  `[test-infrastructure/vm/windows-bootstrap.ps1]()`: One-time bootstrap script executed inside the VM to install the OpenSSH server, authorize the host's Ed25519 public key in `C:\ProgramData\ssh\administrators_authorized_keys`, and configure `NoDefaultAdminOwner=0` in the registry `[test-infrastructure/vm/windows-bootstrap.ps1:44-64]`.
2.  `[test-infrastructure/vm/provision-windows.sh]()`: Idempotent host-side provisioner that verifies SSH reachability, installs MSYS2 via signed SFX packages, updates pacman databases, pulls `CLANGARM64` and `CLANG64` toolchains, and clones the repository into `C:\cbm` `[test-infrastructure/vm/provision-windows.sh:53-111]`.
3.  `[test-infrastructure/vm/win.sh]()`: The primary daily driver for running tests, updates, synchronizing uncommitted worktrees, and running soak endurance legs `[test-infrastructure/vm/win.sh:8-24]`.
4.  `[test-infrastructure/vm/vm-run-tests.sh]()`: VM-side execution wrapper that provisions a CI-shaped protected per-user temp root and monitors test execution output streams `[test-infrastructure/vm/vm-run-tests.sh:1-18]`.

Sources: `[test-infrastructure/vm/README.md:1-124]`, `[test-infrastructure/vm/win.sh:1-138]`, `[test-infrastructure/vm/provision-windows.sh:1-119]`, `[test-infrastructure/vm/windows-bootstrap.ps1:1-85]`

---

## 4. Verdict Contracts and Invariant Testing

To prevent false greens caused by intermediate command laundering across `ssh -> cmd.exe -> msys2_shell.cmd`, the Windows VM harness relies on a robust verdict contract implemented by `vm_verdict()` in `[test-infrastructure/vm/vm-run-tests.sh:59-96]` and pinned by `[tests/test_vm_verdict_contract.sh]()`.

### The Two-Channel Verdict Logic
The harness does not rely strictly on the process exit status ($rc$). Instead, the output log outranks the exit status:
*   If the log indicates failed tests (`[0-9]+ failed`), the run is marked **RED** (`exit 1`), even if $rc=0$.
*   If a full run finishes without the canonical completion summary (`=== All tests passed ===`), it is treated as an incomplete run (**RED**, `exit 1`).
*   If a green log is produced but the exit status was corrupted or lost in transit through MSYS2 shell wrappers, the run is recognized as **GREEN** (`exit 0`), and the transport issue is reported as metadata rather than a test failure.

```mermaid
graph TD
    subgraph "Execution Flow"
        WSH["win.sh\n[test-infrastructure/vm/win.sh:1-38]"]
        VRT["vm-run-tests.sh\n[test-infrastructure/vm/vm-run-tests.sh:1-43]"]
        LOG["VM Execution Log\n(/tmp/win-test.log)"]
    end

    subgraph "Contract Enforcement"
        VMF["vm_verdict()\n[test-infrastructure/vm/vm-run-tests.sh:59-96]"]
        TST["test_vm_verdict_contract.sh\n[tests/test_vm_verdict_contract.sh:39-47]"]
    end

    WSH -->|"invokes over ssh"| VRT
    VRT -->|"streams output"| LOG
    LOG --> VMF
    TST -->|"drives real logic"| VMF

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `[test-infrastructure/vm/vm-run-tests.sh:48-96]`, `[tests/test_vm_verdict_contract.sh:1-86]`

### Runtime Isolation Contracts
Smoke tests and integration harnesses execute under strict filesystem and environment isolation enforced by `[tests/test_smoke_runtime_isolation_contract.sh]()`. This script verifies that `[scripts/smoke-test.sh]()` properly isolates `CBM_CACHE_DIR` and `CBM_RUNTIME_DIR` beneath a private temporary root, preventing test routines from interacting with the operator's live daemon rendezvous.

Sources: `[tests/test_smoke_runtime_isolation_contract.sh:1-104]`

---

# Page: Security and Supply Chain

# Security and Supply Chain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [MAINTAINERS.md](MAINTAINERS.md)
- [SECURITY.md](SECURITY.md)
- [pkg/aur/.SRCINFO](pkg/aur/.SRCINFO)
- [pkg/aur/PKGBUILD](pkg/aur/PKGBUILD)
- [pkg/chocolatey/tools/chocolateyUninstall.ps1](pkg/chocolatey/tools/chocolateyUninstall.ps1)
- [pkg/homebrew/Formula/codebase-memory-mcp.rb](pkg/homebrew/Formula/codebase-memory-mcp.rb)
- [pkg/npm/install.js](pkg/npm/install.js)
- [pkg/pypi/README.md](pkg/pypi/README.md)
- [pkg/scoop/codebase-memory-mcp.json](pkg/scoop/codebase-memory-mcp.json)
- [pkg/winget/manifests/d/DeusData/CodebaseMemoryMcp/0.8.1/DeusData.CodebaseMemoryMcp.installer.yaml](pkg/winget/manifests/d/DeusData/CodebaseMemoryMcp/0.8.1/DeusData.CodebaseMemoryMcp.installer.yaml)
- [pkg/winget/manifests/d/DeusData/CodebaseMemoryMcp/0.8.1/DeusData.CodebaseMemoryMcp.locale.en-US.yaml](pkg/winget/manifests/d/DeusData/CodebaseMemoryMcp/0.8.1/DeusData.CodebaseMemoryMcp.locale.en-US.yaml)
- [pkg/winget/manifests/d/DeusData/CodebaseMemoryMcp/0.8.1/DeusData.CodebaseMemoryMcp.yaml](pkg/winget/manifests/d/DeusData/CodebaseMemoryMcp/0.8.1/DeusData.CodebaseMemoryMcp.yaml)
- [scripts/ci/append-vt-notes.sh](scripts/ci/append-vt-notes.sh)
- [scripts/ci/check-virustotal.sh](scripts/ci/check-virustotal.sh)
- [scripts/ci/publish-vt-evidence.sh](scripts/ci/publish-vt-evidence.sh)
- [scripts/ci/select-release-candidates.py](scripts/ci/select-release-candidates.py)
- [scripts/ci/stage-release-candidates.py](scripts/ci/stage-release-candidates.py)
- [scripts/ci/verify-release-selection.py](scripts/ci/verify-release-selection.py)
- [scripts/hooks/pre-commit](scripts/hooks/pre-commit)
- [scripts/license-gate-check.py](scripts/license-gate-check.py)
- [scripts/license-policy.json](scripts/license-policy.json)
- [scripts/lint-tidy-diff.sh](scripts/lint-tidy-diff.sh)
- [scripts/security-allowlist.txt](scripts/security-allowlist.txt)
- [scripts/security-audit.sh](scripts/security-audit.sh)
- [scripts/security-fuzz-random.sh](scripts/security-fuzz-random.sh)
- [scripts/security-fuzz.sh](scripts/security-fuzz.sh)
- [scripts/security-install.sh](scripts/security-install.sh)
- [scripts/security-network-source-audit.py](scripts/security-network-source-audit.py)
- [scripts/security-network.sh](scripts/security-network.sh)
- [scripts/security-strings.sh](scripts/security-strings.sh)
- [scripts/security-ui.sh](scripts/security-ui.sh)
- [scripts/security-vendored.sh](scripts/security-vendored.sh)
- [scripts/test-runtime.sh](scripts/test-runtime.sh)
- [scripts/test_mcp_interactive.py](scripts/test_mcp_interactive.py)
- [src/pipeline/pass_githistory.c](src/pipeline/pass_githistory.c)
- [tests/test_hook_conflict_notice.sh](tests/test_hook_conflict_notice.sh)
- [tests/test_parent_watchdog.sh](tests/test_parent_watchdog.sh)
- [tests/test_release_gate_chain_contract.sh](tests/test_release_gate_chain_contract.sh)
- [tests/test_runtime_isolation_contract.sh](tests/test_runtime_isolation_contract.sh)
- [tests/test_security_fuzz_harness.sh](tests/test_security_fuzz_harness.sh)
- [tests/test_security_strings_allowlist.sh](tests/test_security_strings_allowlist.sh)
- [tests/test_shell_line_endings.sh](tests/test_shell_line_endings.sh)
- [tests/test_vt_candidate_selection_contract.sh](tests/test_vt_candidate_selection_contract.sh)
- [tests/test_vt_gate_policy_contract.sh](tests/test_vt_gate_policy_contract.sh)
- [tests/test_vt_release_notes_contract.sh](tests/test_vt_release_notes_contract.sh)
- [tests/test_worker_error_response.sh](tests/test_worker_error_response.sh)
- [tests/test_worker_watchdog.sh](tests/test_worker_watchdog.sh)
- [vendored/nomic/code_tokens.h](vendored/nomic/code_tokens.h)
- [vendored/nomic/code_tokens.txt](vendored/nomic/code_tokens.txt)
- [vendored/nomic/code_vectors_blob.S](vendored/nomic/code_vectors_blob.S)
- [vendored/sqlite3/LICENSE.md](vendored/sqlite3/LICENSE.md)

</details>



## Purpose and Scope
This page documents the security policies, audit pipelines, supply chain provenance mechanisms, VirusTotal release gates, and maintainer oversight models implemented in `codebase-memory-mcp`. Because the server interacts deeply with local filesystems, parses arbitrary repositories, writes to agent configuration files, and spawns background processes, security and supply chain integrity are core architectural pillars [SECURITY.md:3-8]().

---

## 1. Security Policy & Trust Model (`SECURITY.md`)

The project operates on a transparency-first trust model. The software executes locally, parsing source files and maintaining SQLite knowledge graphs without cloud telemetry or source code exfiltration [SECURITY.md:11-15](). 

### Runtime Network Behavior
* **Local Operations**: Indexing, graph queries, semantic search, and MCP tool handling run entirely offline [SECURITY.md:13-15]().
* **Update Checks**: After MCP initialization, a non-blocking background update check queries `https://api.github.com/repos/DeusData/codebase-memory-mcp/releases/latest` using `curl` bounded by `--max-time 5` [SECURITY.md:17-30](). If offline or unreachable, the check fails silently without affecting tool execution [SECURITY.md:26-30]().
* **Explicit Downloads**: Installation, package-manager updates, and `codebase-memory-mcp update` are user-initiated operations retrieving authenticated assets and checksums from GitHub [SECURITY.md:31-34]().

### Vulnerability Reporting & Safe Harbor
The project invites security researchers to report vulnerabilities privately via GitHub's private vulnerability reporting interface or directly to maintainers [SECURITY.md:38-62](). Good-faith research conducted within scope (arbitrary code execution, filesystem escapes, shell injections, binary tampering) is protected by a explicit safe harbor policy [SECURITY.md:42-50, 89-94]().

```mermaid
graph TD
    A["ClientInitialize"] --> B["StartBackgroundThread"]
    B --> C["CurlGetReleasesLatest"]
    C -->|Success| D["DisplayUpdateNotice"]
    C -->|Offline/Timeout| E["IgnoreSafely"]
    
    subgraph "Local Execution Bounds"
        F["ASTExtraction"]
        G["SQLiteGraphStore"]
        H["MCPToolDispatch"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Sources: [SECURITY.md:11-34](), [src/mcp/mcp.c:52]()*

---

## 2. The 8-Layer Build-Time Security Audit Suite

Every build and commit triggers an 8-layer automated audit suite designed to catch regressions before artifacts reach distribution [SECURITY.md:100-110]().

1. **Layer 1: Static Allow-List (`scripts/security-audit.sh`)**: Scans C source files (`src/**/*.c`) for dangerous functions (`system`, `popen`, `cbm_popen`, `execl`, `fork`) [scripts/security-audit.sh:34-59]() and raw network calls, verifying every instance against `scripts/security-allowlist.txt` [scripts/security-audit.sh:10-79]().
2. **Layer 2: Binary String Audit (`scripts/security-strings.sh`)**: Extracts printable strings from compiled binaries and structured text artifacts, verifying URL allowlists, scanning for unauthorized hosts, detecting base64 payloads over 100 characters, and flagging dangerous commands (`wget`, `netcat`, `ncat`, `/dev/tcp`, `telnet`) [scripts/security-strings.sh:4-185]().
3. **Layer 3: Network Egress Monitoring**: Evaluates runtime network activity via `strace` on Linux runner environments [SECURITY.md:105]().
4. **Layer 4: Install Path & Content Validation**: Validates installation output paths and checks that release payloads match manifest specifications [SECURITY.md:106]().
5. **Layer 5: Smoke Test Hardening**: Validates clean shutdowns, lack of residual process leaks, and version integrity [SECURITY.md:107]().
6. **Layer 6: Graph UI Audit**: Scans the embedded Mongoose-based HTTP server bundle (`src/ui/httpd.c`) for external domain dependencies, unsafe CORS headers, and wildcard bindings [SECURITY.md:108]().
7. **Layer 7: MCP Robustness Suite**: Submits 23 adversarial JSON-RPC payloads to test parser resilience against malformed inputs [SECURITY.md:109]().
8. **Layer 8: Vendored Dependency Integrity**: Validates SHA-256 checksums and function safety scans for vendored libraries under `vendored/` [SECURITY.md:110]().

```mermaid
graph TD
    A["CodeCommit"] --> B["Layer1StaticAudit"]
    B --> C["Layer2BinaryStrings"]
    C --> D["Layer3NetworkEgress"]
    D --> E["Layer4InstallValidation"]
    E --> F["Layer5SmokeTests"]
    F --> G["Layer6GraphUIAudit"]
    G --> H["Layer7MCPRobustness"]
    H --> I["Layer8VendoredIntegrity"]
    I --> J["PassBuildGate"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
```
*Sources: [SECURITY.md:100-110](), [scripts/security-audit.sh:1-79](), [scripts/security-strings.sh:4-11]*()

---

## 3. VirusTotal Gates and Release Evidence

To prevent malware false positives or supply chain contamination from propagating into user installations, release binaries pass through an automated VirusTotal verification gate (`scripts/ci/check-virustotal.sh`) [scripts/ci/check-virustotal.sh:1-10]().

### Gate Policy & Tolerances
* **Minimum Engines**: At least 50 security engines must complete analysis (`MIN_ENGINES=50`) [scripts/ci/check-virustotal.sh:7]().
* **Verdict Policy**: Completely clean results or **exactly one** disclosed Microsoft machine-learning (`!ml`) verdict are permitted [scripts/ci/check-virustotal.sh:7](). Any other malicious, suspicious, or non-Microsoft detection blocks release publication immediately [scripts/ci/check-virustotal.sh:7]().
* **Release Note Attachment**: `scripts/ci/append-vt-notes.sh` aggregates candidate metadata (`release-candidates.tsv`), VirusTotal scan summaries (`virustotal-candidate-results.tsv`), and final target selections (`release-selection.tsv`) directly into GitHub release bodies between `<!-- cbm-security-verification:start -->` and `<!-- cbm-security-verification:end -->` blocks [scripts/ci/append-vt-notes.sh:1-67]().

```mermaid
graph TD
    A["ReleaseCandidateBuild"] --> B["scripts/ci/stage-release-candidates.py"]
    B --> C["VirusTotalAPIUpload"]
    C --> D["scripts/ci/check-virustotal.sh"]
    D -->| >= 50 Engines Completed | E{Verdict Check}
    E -->|Clean or exactly 1 Microsoft !ml| F["scripts/ci/append-vt-notes.sh"]
    E -->|Any other malicious/suspicious| G["BlockReleasePipeline"]
    F --> H["GitHubReleaseDraft"]

    style A fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Sources: [scripts/ci/check-virustotal.sh:1-10](), [scripts/ci/append-vt-notes.sh:15-67]*()

---

## 4. Static & Runtime Security Enforcement (Allowlists and Audits)

### Allow-List Architecture (`scripts/security-allowlist.txt`)
All invocations of shell execution primitives (`popen`, `fork`, `system`) and raw network endpoints are restricted via `scripts/security-allowlist.txt` [scripts/security-allowlist.txt:1-77](). 

* **Process Control & Subprocesses**: Fork/exec primitives are strictly monitored. For example, `src/foundation/compat_fs.c:cbm_exec_no_shell` and `src/foundation/subprocess.c:cbm_run_posix` manage shell-free subprocess execution for isolated indexing workers [scripts/security-allowlist.txt:8-12]().
* **IPC and Loopback Constraints**: Daemon communication relies exclusively on owner-only `AF_UNIX` sockets (`src/daemon/ipc.c`) or authenticated loopback-v4 endpoints (`127.0.0.1`) verified via daemon generation HMAC [scripts/security-allowlist.txt:23-26]().
* **File Write Limits**: Restricts allowed write operations in source code paths to authenticated locations such as diagnostic dumps, cache-scoped hook notices, and worker response channels [scripts/security-allowlist.txt:28-31]().

### Runtime Watchdog Supervision
To prevent orphaned processes or resource exhaustion, the server implements strict process supervision:
* **Parent-Death Watchdog**: Tested via `tests/test_parent_watchdog.sh`, orphan processes (e.g., when the launching MCP client terminates unexpectedly) detect lost parent PIDs and self-terminate rather than blocking indefinitely on `stdin` [tests/test_parent_watchdog.sh:1-13]().
* **Worker Isolation**: The indexing supervisor (`index_supervisor.c`) spawns isolated worker subprocesses with rigid watchdogs and timeouts [index_supervisor.c]().

---

## 5. Supply Chain Provenance, Licenses, and Codeowners

### Release Provenance & Signing
* **SLSA Build Level 3**: Release archives are verifiably built from tracked source trees, generating cryptographic provenance [SECURITY.md:7]().
* **Sigstore & Checksums**: Every release artifact is accompanied by Sigstore cryptographic signatures and SHA-256 checksum manifests [SECURITY.md:7]().
* **License Compliance**: Third-party notices and license compatibility are enforced via `scripts/license-policy.json`, checking vendored libraries against permitted licenses [scripts/license-policy.json]().

### Maintainer Process and Code Ownership
* **Code Owners**: Repository access, review requirements, and merge gates are defined in `.github/CODEOWNERS`, requiring explicit maintainer sign-off [.github/CODEOWNERS]().
* **Maintainer Guidelines**: Administrative processes, release candidate selection protocols, and vulnerability disclosure routing are detailed in `MAINTAINERS.md` and `docs/SECURITY-DISCLOSURE.md` [SECURITY.md:68-87]().

*Sources: [SECURITY.md:7](), [.github/CODEOWNERS](), [MAINTAINERS.md]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [docs/llms.txt](docs/llms.txt)
- [docs/robots.txt](docs/robots.txt)
- [docs/sitemap.xml](docs/sitemap.xml)
- [internal/cbm/extract_dbt.c](internal/cbm/extract_dbt.c)
- [internal/cbm/result_spill.c](internal/cbm/result_spill.c)
- [internal/cbm/result_spill.h](internal/cbm/result_spill.h)
- [pkg/npm/README.md](pkg/npm/README.md)
- [src/cli/activation_transaction.c](src/cli/activation_transaction.c)
- [src/cli/activation_transaction.h](src/cli/activation_transaction.h)
- [src/daemon/ipc.c](src/daemon/ipc.c)
- [src/daemon/ipc.h](src/daemon/ipc.h)
- [src/daemon/ipc_internal.h](src/daemon/ipc_internal.h)
- [src/foundation/arena.c](src/foundation/arena.c)
- [src/foundation/constants.h](src/foundation/constants.h)
- [src/foundation/diagnostics.c](src/foundation/diagnostics.c)
- [src/foundation/mem.c](src/foundation/mem.c)
- [src/foundation/mem.h](src/foundation/mem.h)
- [src/foundation/platform.c](src/foundation/platform.c)
- [src/foundation/platform.h](src/foundation/platform.h)
- [src/foundation/private_file_lock.c](src/foundation/private_file_lock.c)
- [src/foundation/system_info.c](src/foundation/system_info.c)
- [src/mcp/mcp.c](src/mcp/mcp.c)
- [src/pipeline/pass_calls.c](src/pipeline/pass_calls.c)
- [src/pipeline/pass_definitions.c](src/pipeline/pass_definitions.c)
- [src/pipeline/pass_parallel.c](src/pipeline/pass_parallel.c)
- [src/pipeline/pipeline.c](src/pipeline/pipeline.c)
- [src/pipeline/pipeline.h](src/pipeline/pipeline.h)
- [src/pipeline/pipeline_incremental.c](src/pipeline/pipeline_incremental.c)
- [src/pipeline/pipeline_internal.h](src/pipeline/pipeline_internal.h)
- [src/pipeline/registry.c](src/pipeline/registry.c)
- [src/store/store.c](src/store/store.c)
- [src/store/store.h](src/store/store.h)
- [tests/test_activation_diagnostic_contract.sh](tests/test_activation_diagnostic_contract.sh)
- [tests/test_activation_transaction.c](tests/test_activation_transaction.c)
- [tests/test_daemon_ipc.c](tests/test_daemon_ipc.c)
- [tests/test_mcp.c](tests/test_mcp.c)
- [tests/test_mem.c](tests/test_mem.c)
- [tests/test_pipeline.c](tests/test_pipeline.c)
- [tests/test_registry.c](tests/test_registry.c)
- [tests/test_store_arch.c](tests/test_store_arch.c)
- [tests/test_store_nodes.c](tests/test_store_nodes.c)
- [tests/test_store_search.c](tests/test_store_search.c)
- [tests/test_vmem.c](tests/test_vmem.c)
- [tests/test_worker_pool.c](tests/test_worker_pool.c)

</details>



This page provides detailed technical definitions of codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the **codebase-memory-mcp** project. It serves as an exhaustive technical reference mapping abstract architectural concepts to specific implementation details, data structures, and code entities.

---

## MCP (Model Context Protocol)
* **Definition:** An open standard protocol for connecting AI coding agents to data sources and execution environments. This codebase implements a native C MCP server exposing 17 specialized code graph tools over stdio.
* **Implementation:** The core JSON-RPC 2.0 message loop resides in `[src/mcp/mcp.c:1-192]()`, utilizing `yyjson` for high-performance parsing and serialization.
* **Key Functions:** `cbm_jsonrpc_parse` and response formatting helpers [src/mcp/mcp.c:154-199]().

Sources: `[src/mcp/mcp.c:1-192]()`

## QN (Qualified Name)
* **Definition:** A unique, hierarchical dot-separated string identifier for any code entity (Project, Module, Class, Function, Method, Field, Route). It follows structured naming conventions (e.g., `project.module.entity`).
* **Role:** Serves as the primary primary key and lookup index across the SQLite graph store and type resolution registries.
* **Implementation:** Stored in `cbm_node_t` [[src/store/store.h:37-47]()] and queried via statement slots such as `stmt_find_node_by_qn` [[src/store/store.c:122-122]()].

Sources: `[src/store/store.h:37-47]()`, `[src/store/store.c:122-122]()`

## gbuf (GraphBuffer)
* **Definition:** An in-memory, thread-local graph collection buffer (`cbm_gbuf_t`) used during the parallel indexing pipeline to accumulate nodes and edges prior to transaction commit.
* **Implementation:** Managed across parallel extraction passes to eliminate lock contention, supporting deferred merge and memory-budgeted deduplication [[src/pipeline/pass_parallel.c:4-12]()].

Sources: `[src/pipeline/pass_parallel.c:4-12]()`

## CBMTypeRegistry (registry)
* **Definition:** A symbol resolution table collecting all definitions (classes, structs, functions, methods, variables) discovered during early indexing passes.
* **Role:** Powers the Hybrid LSP type inference engine, allowing cross-file resolution of symbol references, imports, and call targets without requiring a running language server daemon [[src/pipeline/pipeline.c:158-162]()].

Sources: `[src/pipeline/pipeline.c:158-162]()`

## FTS5
* **Definition:** An SQLite full-text search virtual table module (`nodes_fts`) optimized for tokenized text matching.
* **Role:** Powers fast keyword searches over code identifiers, symbol names, and documentation snippets.
* **Implementation:** Initialized in the graph store schema script within `[src/store/store.c:1-212]()`.

Sources: `[src/store/store.c:1-212]()`

## BFS (Breadth-First Search)
* **Definition:** The foundational graph traversal algorithm used for impact analysis, call-chain tracing (`trace_call_path`), and dependency path discovery.
* **Implementation:** Implemented with safety limits (`MCP_DEFAULT_BFS_DEPTH`, `MCP_BFS_LIMIT`, and hard ceilings `MCP_BFS_LIMIT_MAX`) to prevent context-bomb execution freezes [[src/mcp/mcp.c:26-29]()].

Sources: `[src/mcp/mcp.c:26-29]()`

## ADR (Architectural Decision Record)
* **Definition:** Structured documentation tracking key architectural decisions in a repository.
* **Usage:** Managed via the `manage_adr` tool, enabling AI agents to read, create, and list ADR markdown files inside the project's `.codebase-memory/adr/` directory structure under standard permission settings (`ADR_DIR_PERMS` 0755) [[src/mcp/mcp.c:113-127]()].

Sources: `[src/mcp/mcp.c:113-127]()`

## WAL (Write-Ahead Logging)
* **Definition:** An SQLite journaling mode enabled on all project databases.
* **Role:** Permits simultaneous non-blocking concurrent readers (e.g., the MCP query server and 3D UI) while a single background daemon writer commits incremental index updates [[src/store/store.c:1-7]()].

Sources: `[src/store/store.c:1-7]()`

## Version Cohort & Activation Guard
* **Definition:** Mechanisms ensuring safe binary updates and atomic process handoffs. 
* **Role:** The **Version Cohort** groups compatible server/daemon binaries, while the **Activation Guard** manages transactional file replacement and lease acquisitions to prevent stale runtime conflicts during auto-updates [[src/cli/activation_transaction.c:1-50]()].

Sources: `[src/cli/activation_transaction.c:1-50]()`

## Quiescence & Mutation Lease
* **Definition:** Synchronization guarantees used by the coordination daemon. 
* **Role:** **Quiescence** verifies that background workers and file watchers have settled into an idle state before executing maintenance tasks or shutting down, whereas a **Mutation Lease** uses exclusive file locking to serialize database writes across processes [[src/daemon/ipc.c:1-35]()].

Sources: `[src/daemon/ipc.c:1-35]()`

## Cross-Repo Intelligence & infrascan
* **Definition:** Advanced intelligence subsystems that establish links across separate git repositories and parse non-code configurations.
* **Implementation:** `pass_cross_repo.h` builds `CROSS_*` edges between dependent projects, while `pass_infrascan` analyzes Dockerfiles, Kubernetes manifests, and Terraform files to generate `Resource` and `Module` infrastructure nodes [[src/mcp/mcp.c:60-61]()].

Sources: `[src/mcp/mcp.c:60-61]()`

## Soak Testing
* **Definition:** Long-running stress test pipelines that execute continuous full-index and query loops against massive repositories (such as the Linux kernel or LLVM) to catch memory leaks, slab allocator fragmentation, or thread race conditions.
* **Implementation:** Orchestrated via CI workflows and helper scripts [[scripts/smoke-test.sh:75-94]()].

Sources: `[scripts/smoke-test.sh:75-94]()`

## Structural Boosting & Fan-In / Fan-Out
* **Definition:** Graph metrics and ranking heuristics.
* **Role:** **Fan-In** (inbound edge count) and **Fan-Out** (outbound edge count) measure node connectivity via `cbm_store_node_degree` [[src/store/store.h:108-110]()]. **Structural Boosting** applies these connectivity metrics and AST profiles to promote critical architectural hubs in search results.

Sources: `[src/store/store.h:108-110]()`

## MinHash & AST Structural Profile
* **Definition:** Semantic similarity extraction primitives.
* **Role:** **MinHash** generates locality-sensitive hash signatures for code blocks to detect similarity despite refactoring, while the **AST Structural Profile** extracts skeleton shape profiles (e.g., nested control flow trees) to populate semantic relationship graphs [[internal/cbm/extract_defs.c:141-171]()].

Sources: `[internal/cbm/extract_defs.c:141-171]()`

## cbmignore & pkgmap
* **Definition:** Configuration and mapping filters.
* **Role:** `cbmignore` processes exclusion globs during the file discovery phase to prune irrelevant directories [[src/discover/discover.h:1-20]()], while `pkgmap` maps package descriptors to physical directory paths to assist import resolution.

Sources: `[src/discover/discover.h:1-20]()`

## Hybrid LSP & CBMResolvedCall
* **Definition:** Tree-sitter extension layers providing static type inference without an external Language Server.
* **Implementation:** `CBMTypeRegistry` and per-language LSP modules (`py_lsp.c`, `ts_lsp.c`, etc.) resolve call references into `CBMResolvedCall` structures, which feed definition-to-call edge mapping during pipeline pass 3 and 4 [[src/pipeline/pass_parallel.c:1-12]()].

Sources: `[src/pipeline/pass_parallel.c:1-12]()`

## hook-augment
* **Definition:** A CLI utility command designed to non-destructively inject MCP server invocation arguments and instructions into local AI coding assistant configuration files (e.g., Claude Code, Cursor, VS Code) [[src/mcp/mcp.c:51-53]()].

Sources: `[src/mcp/mcp.c:51-53]()`

## Result Spill & Charged Memory
* **Definition:** Memory back-pressure and overflow management mechanisms.
* **Role:** When indexing passes exceed configured RSS thresholds (`cbm_mem_init`), **Result Spill** offloads intermediate extraction caches from RAM to compressed temporary disk spill files, ensuring memory stays within strict operating budgets (`PP_RETAIN_TOTAL_HARD_MAX_BYTES`) [[src/pipeline/pass_parallel.c:69-73]()].

Sources: `[src/pipeline/pass_parallel.c:69-73]()`

## nomic-embed-code
* **Definition:** The lightweight code embedding model used to generate semantic vector descriptors for nodes, enabling vector similarity searches via `search_graph` with `semantic_query`.

Sources: `[src/mcp/mcp.c:1-60]()`

## SEMANTICALLY_RELATED & SIMILAR_TO
* **Definition:** Specialized semantic edge classifications in the knowledge graph.
* **Role:** `SIMILAR_TO` edges connect code blocks sharing high MinHash text overlap, whereas `SEMANTICALLY_RELATED` edges link functions exhibiting matching AST structural profiles.

Sources: `[src/pipeline/pass_parallel.c:98-100]()`

## MCPB Bundle, Scan Object, & Shard
* **Definition:** Distribution and partitioning structures.
* **Role:** An **MCPB bundle** packages pre-compiled assets and manifests for distribution; a **scan object** represents an isolated unit of file inspection during discovery; a **shard** represents partitioned index workloads for parallel multi-core execution.

Sources: `[src/pipeline/pipeline.c:1-30]()`

---

## Conceptual Bridges

### Bridge: Natural Language Space to Code Entity Space

This diagram links natural language queries issued by AI assistants to the exact C structures and storage handlers within the server implementation.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User: 'Find references to Serve'"]
    end

    subgraph "MCP_Interface_Layer"
        B["cbm_mcp_server_t (src/mcp/mcp.c)"]
        C["cbm_jsonrpc_parse (src/mcp/mcp.c)"]
    end

    subgraph "Code_Entity_Space"
        D["cbm_store_t (src/store/store.c)"]
        E["Qualified Name (QN)"]
        F["cbm_node_t (src/store/store.h)"]
        G["cbm_edge_t (CALLS)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```
Sources: `[src/mcp/mcp.c:1-192]`, `[src/store/store.c:114-154]`, `[src/store/store.h:37-68]`

### Bridge: Indexing Pipeline Data Flow

This diagram traces raw source files from disk storage through AST parsing, graph buffering, and SQLite WAL persistence.

```mermaid
graph LR
    subgraph "Source_Space"
        H["Source Files (Disk)"]
    end

    subgraph "Pipeline_Extraction"
        I["cbm_discover (src/discover/discover.h)"]
        J["cbm_extract_file (internal/cbm/cbm.h)"]
        K["cbm_gbuf_t (src/pipeline/pass_parallel.c)"]
    end

    subgraph "Storage_Space"
        L["cbm_store_t (src/store/store.c)"]
        M["SQLite WAL DB (nodes_fts)"]
    end

    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```
Sources: `[src/pipeline/pass_parallel.c:4-12]`, `[src/store/store.c:1-7]`, `[src/store/store.h:37-47]`

---

## Additional Terminology Table

| Term | Implementation Pointer | Purpose |
| :--- | :--- | :--- |
| `pass_envscan` | `[src/mcp/mcp.c:51]()` | Discovers service endpoints and environment variable references. |
| `pass_compile_commands` | `[src/mcp/mcp.c:51]()` | Parses `compile_commands.json` for C/C++ type resolution. |
| `cbm_mem_resolve_budget` | `[src/foundation/mem.c:1-50]()` | Computes dynamic RSS memory thresholds based on system RAM. |
| `yyjson` | `[src/mcp/mcp.c:104]()` | High-speed JSON parser underlying all MCP server payloads. |
| `tree-sitter` | `[internal/cbm/extract_defs.c:11]()` | Multi-language AST parsing library embedded in the binary. |
| `cbm_pipeline_lock` | `[src/pipeline/pipeline.c:169-174]()` | Spinlock protecting database stores from concurrent pipeline runs. |

Sources: `[src/mcp/mcp.c:51-104]`, `[src/foundation/mem.c:1-50]`, `[src/pipeline/pipeline.c:169-174]`