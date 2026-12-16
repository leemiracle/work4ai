<!-- source: DeepWiki mcp.deepwiki.com · repo tirth8205/code-review-graph · page 7 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/graph.py](code_review_graph/graph.py)
- [code_review_graph/http_origin_guard.py](code_review_graph/http_origin_guard.py)
- [code_review_graph/main.py](code_review_graph/main.py)
- [docs/architecture.md](docs/architecture.md)
- [docs/schema.md](docs/schema.md)
- [tests/test_graph.py](tests/test_graph.py)
- [tests/test_http_origin_guard.py](tests/test_http_origin_guard.py)
- [tests/test_main.py](tests/test_main.py)

</details>



This document provides a technical deep dive into code-review-graph's internal architecture, covering the system's three-tier design, component interactions, and key implementation patterns. It is intended for contributors and advanced users who want to understand how the system works internally.

For user-facing guides on using the system, see [Getting Started](#2). For detailed API documentation of individual tools, see [MCP Tools Reference](#5). For information on specific architectural subsystems, see:
- [System Architecture Overview](#7.1) — High-level architecture: three-tier design (MCP server, core engine, storage), component interactions, and data flow
- [Parser System](#7.2) — Tree-sitter integration: language detection, AST traversal, node/edge extraction, and EXTENSION_TO_LANGUAGE mapping
- [Graph Storage Layer](#7.3) — SQLite database schema: nodes table, edges table, metadata table, indexes, qualified_name as unique identifier, WAL mode, and schema migrations
- [MCP Server Implementation](#7.4) — FastMCP server: stdio transport, tool registration, portable uvx-based configuration, and integration with Claude Code

## Overview

code-review-graph implements a three-tier architecture:

1.  **MCP Server Layer** — `FastMCP`-based server that exposes tools and prompts to MCP clients like Claude Code [code_review_graph/main.py:89-96]().
2.  **Core Engine Layer** — Multi-language parsing via Tree-sitter, impact analysis, and execution flow detection [docs/architecture.md:37-40]().
3.  **Storage Layer** — SQLite database (WAL mode) with NetworkX caching for graph algorithms [code_review_graph/graph.py:185-208]().

The system achieves significant token reduction (6.8x-49x) by transforming traditional "read all files" approaches into targeted graph queries. Instead of sending entire files to the LLM, it constructs a persistent knowledge graph and uses weighted traversal to identify only the relevant blast radius of changes [docs/architecture.md:64-71]().

## Three-Tier Architecture

**System Component Hierarchy**

```mermaid
graph TB
    subgraph "Tier 1: MCP Server Layer [FastMCP]"
        ["FastMCP_mcp"] -- "registers" --> ["build_or_update_graph_tool"]
        ["FastMCP_mcp"] -- "registers" --> ["query_graph_tool"]
        ["FastMCP_mcp"] -- "uses" --> ["stdio_transport"]
    end
    
    subgraph "Tier 2: Core Engine Layer [CodeParser]"
        ["build_or_update_graph_tool"] -- "calls" --> ["build_or_update_graph"]
        ["get_impact_radius_tool"] -- "calls" --> ["get_impact_radius"]
        ["build_or_update_graph"] -- "uses" --> ["CodeParser"]
    end
    
    subgraph "Tier 3: Storage Layer [GraphStore]"
        ["GraphStore"] -- "manages" --> ["sqlite3_conn"]
        ["GraphStore"] -- "caches" --> ["_nxg_cache"]
    end
    
    ["FastMCP_mcp"] --> ["build_or_update_graph_tool"]
    ["CodeParser"] -- "persists_to" --> ["GraphStore"]
    ["get_impact_radius"] -- "queries" --> ["GraphStore"]
```

Sources: [docs/architecture.md:7-47](), [code_review_graph/main.py:89-108](), [code_review_graph/graph.py:185-210]()

### Layer Responsibilities

**Tier 1: MCP Server Layer** — Handles communication with AI clients via the Model Context Protocol (MCP). The server registers ~30 tools and 5 prompts, supporting transport over stdio or localhost HTTP with an `Origin` guard [code_review_graph/main.py:32-64](), [code_review_graph/http_origin_guard.py:128-140]().

**Tier 2: Core Engine Layer** — Implements business logic for graph building, querying, and analysis. Key components include:
*   **Parser System**: Uses Tree-sitter grammars to extract ASTs and identify structural nodes (classes, functions) and edges (calls, inheritance) [docs/architecture.md:95-104]().
*   **Incremental Engine**: Uses VCS metadata to identify changed files and their dependents, updating only affected rows in the database [docs/architecture.md:58-62]().
*   **Analysis Engines**: Handles execution flows, community detection, and risk-scored impact analysis [docs/architecture.md:26-30]().

**Tier 3: Storage Layer** — Manages persistence and caching. The system uses SQLite in WAL mode for concurrent read/write access [code_review_graph/graph.py:196-197](). Data is organized into tables for `nodes`, `edges`, `metadata`, `flows`, and `communities` [code_review_graph/graph.py:74-121](), [docs/architecture.md:74-83]().

## Data Flow Architecture

**End-to-End Data Flow: Source Code to LLM Context**

```mermaid
flowchart LR
    ["Source_Files"] -- "git_ls-files" --> ["File_Collector"]
    ["File_Collector"] -- "parse_file" --> ["CodeParser"]
    ["CodeParser"] -- "extracts" --> ["NodeInfo_EdgeInfo"]
    ["NodeInfo_EdgeInfo"] -- "upsert_node/edge" --> ["GraphStore"]
    ["GraphStore"] -- "INSERT" --> ["nodes_table"]
    
    ["get_impact_radius_tool"] -- "traversal" --> ["GraphStore"]
    ["GraphStore"] -- "NetworkX_Cache" --> ["Impacted_Nodes"]
    ["Impacted_Nodes"] -- "get_review_context" --> ["LLM_Context"]
```

Sources: [docs/architecture.md:49-71](), [code_review_graph/graph.py:74-121](), [code_review_graph/graph.py:208-210]()

### Data Models

The system uses specific node and edge types for structural representation:

**Node Types (`GraphNode`)**:
*   `File`: Source code files (identified by absolute path).
*   `Class`: Classes, structs, interfaces, or modules.
*   `Function`: Functions, methods, or constructors.
*   `Type`: Type definitions.
*   `Test`: Specialized node for test functions [code_review_graph/graph.py:77](), [docs/schema.md:3-61]().

**Edge Types (`GraphEdge`)**:
*   `CALLS`: Function-to-function calls.
*   `IMPORTS_FROM`: Module/file dependencies.
*   `INHERITS` / `IMPLEMENTS`: Class hierarchy.
*   `CONTAINS`: Structural nesting.
*   `TESTED_BY`: Relationship between source and test code [code_review_graph/graph.py:96](), [docs/schema.md:71-152]().

## Core Components

### Graph Storage
The storage layer utilizes `GraphStore` to maintain the structural graph in SQLite [code_review_graph/graph.py:185-188](). It uses `qualified_name` as a unique identifier to resolve references across files. For example, a function is identified as `file_path::function_name` [code_review_graph/graph.py:66-67]().

### CodeParser
The `CodeParser` system leverages Tree-sitter for language-agnostic AST access. It pattern-matches on node types (language-specific mappings) to extract names, parameters, and return types [docs/architecture.md:95-105]().

### Incremental Update System
Instead of full rebuilds, the system uses file hashes and VCS diffs to detect changes. It then performs a "dependency cascade" by finding all files that import the changed files, ensuring the graph remains consistent with minimal re-parsing [docs/architecture.md:58-62]().

## Key Design Patterns

### Qualified Name System
Nodes are uniquely identified by a `qualified_name`. This allows the system to resolve references even when multiple files contain functions with the same name.
*   **Files**: Absolute path (e.g., `/repo/src/auth.py`).
*   **Methods**: `file_path::ClassName.method_name` [docs/architecture.md:91-93]().
*   **Windows Compatibility**: The system POSIX-normalizes path components in qualified names to ensure cross-platform consistency [code_review_graph/graph.py:57-67]().

### Impact Analysis Algorithm
The system performs a traversal from "seed nodes" (nodes within changed files). It follows forward and reverse edges up to a configurable depth, using weighted scores (edge kind weight × depth decay) rather than a plain BFS [docs/architecture.md:64-71]().

## Performance Characteristics

| Operation | Complexity | Implementation |
| :--- | :--- | :--- |
| **Node Lookup** | O(1) | SQLite index `idx_nodes_qualified` [code_review_graph/graph.py:114]() |
| **Impact Analysis** | O(V + E) | NetworkX `_nxg_cache` traversal [code_review_graph/graph.py:208]() |
| **Update** | O(Δ Files) | Incremental hash-based update [docs/architecture.md:58-62]() |
| **Search** | O(log N) | FTS5 Full-Text Search on virtual tables [docs/architecture.md:82]() |

Sources: [code_review_graph/graph.py:112-120](), [docs/architecture.md:72-87]()

---

