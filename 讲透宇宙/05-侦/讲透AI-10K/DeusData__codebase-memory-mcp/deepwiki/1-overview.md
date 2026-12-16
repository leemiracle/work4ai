<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · page 1 Overview · fetched 2026-11-19 -->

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

