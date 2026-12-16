<!-- source: DeepWiki mcp.deepwiki.com · repo tirth8205/code-review-graph · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/embeddings.py](code_review_graph/embeddings.py)
- [code_review_graph/graph.py](code_review_graph/graph.py)
- [code_review_graph/http_origin_guard.py](code_review_graph/http_origin_guard.py)
- [code_review_graph/incremental.py](code_review_graph/incremental.py)
- [code_review_graph/main.py](code_review_graph/main.py)
- [code_review_graph/parser.py](code_review_graph/parser.py)
- [code_review_graph/tools/docs.py](code_review_graph/tools/docs.py)
- [docs/LEGAL.md](docs/LEGAL.md)
- [tests/fixtures/sample.swift](tests/fixtures/sample.swift)
- [tests/test_embeddings.py](tests/test_embeddings.py)
- [tests/test_graph.py](tests/test_graph.py)
- [tests/test_http_origin_guard.py](tests/test_http_origin_guard.py)
- [tests/test_incremental.py](tests/test_incremental.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_multilang.py](tests/test_multilang.py)
- [tests/test_parser.py](tests/test_parser.py)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used throughout the `code-review-graph` project. It serves as a reference for onboarding engineers to understand the internal mechanics and data models.

## Core Domain Concepts

### Blast Radius
The set of code entities (functions, classes, files) and tests that are transitively affected by a change to a specific source entity. It is calculated using a Breadth-First Search (BFS) over the dependency graph [code_review_graph/graph.py:3-6]().

### Impact Radius
Specifically refers to the result of the `get_impact_radius_tool` which traverses the graph to find all downstream consumers of a modified code block [code_review_graph/graph.py:21-21](). It uses BFS traversal up to a `MAX_IMPACT_DEPTH` to identify affected nodes [code_review_graph/graph.py:22-36]().

### Qualified Name (QName)
A unique string identifier for any code entity in the graph. It typically follows the format `path/to/file.ext::EntityName` or `path/to/file.ext::ClassName.method_name` [code_review_graph/graph.py:57-67](). The `GraphStore` uses this as a unique key in the `nodes` table to prevent duplicate nodes during incremental updates [code_review_graph/graph.py:79-79]().

### Execution Flow
A sequence of function calls representing a logical path through the application, starting from an entry point (e.g., an API handler, CLI command, or test). The system traces call chains from these entry points and identifies affected flows during code reviews [code_review_graph/main.py:40-45]().

### Code Community
A cluster of highly interconnected code entities. The system uses clustering algorithms (like the Leiden algorithm) to detect these communities, which helps in generating architectural overviews and modular documentation [code_review_graph/main.py:54-54]().

### Criticality
A heuristic score assigned to an execution flow or node based on its centrality and presence of security-sensitive keywords. High-criticality nodes are those that handle sensitive data or sit at the intersection of many execution flows [code_review_graph/graph.py:156-162]().

**Sources:** [code_review_graph/graph.py:1-179](), [code_review_graph/main.py:32-64]()

---

## Technical Components

### GraphStore
The core storage engine backed by **SQLite**. It manages three primary tables: `nodes`, `edges`, and `metadata` [code_review_graph/graph.py:74-121](). It uses **WAL (Write-Ahead Logging)** mode to allow concurrent reads while writing [code_review_graph/graph.py:196-196]().

### EmbeddingStore
A specialized storage layer for vector embeddings. It maps `qualified_name` identifiers to high-dimensional vectors to enable semantic search [code_review_graph/embeddings.py:29-30](). It supports local providers like `all-MiniLM-L6-v2` (384-dim) and cloud providers like OpenAI, Google Gemini, MiniMax, or Voyage AI [code_review_graph/embeddings.py:68-200]().

### CodeParser
The Tree-sitter-based engine that converts source code into `NodeInfo` and `EdgeInfo` objects [code_review_graph/parser.py:1-5](). It supports multi-language parsing including Python, TypeScript, Go, Rust, Java, and more [tests/test_multilang.py:1-10]().

### TsconfigResolver
A utility that resolves TypeScript path aliases (e.g., `@/components/Button`) to actual file system paths by reading `tsconfig.json`, ensuring accurate edge extraction in monorepos [code_review_graph/parser.py:43-43]().

**Sources:** [code_review_graph/graph.py:185-220](), [code_review_graph/embeddings.py:1-200](), [code_review_graph/parser.py:1-50]()

---

## Data Structures

### NodeInfo & EdgeInfo
The intermediate data structures used by the parser before they are persisted to the database.

| Class | Purpose |
| :--- | :--- |
| `NodeInfo` | Defines a structural entity (File, Class, Function, Type, Test) [code_review_graph/parser.py:38-38]() |
| `EdgeInfo` | Defines a relationship (CALLS, IMPORTS_FROM, INHERITS, etc.) [code_review_graph/parser.py:38-38]() |

### cell_index
In Jupyter or Databricks notebooks (`.ipynb`), the `cell_index` tracks which specific code cell an entity belongs to, allowing the graph to point to precise locations within a notebook [code_review_graph/parser.py:46-51]().

**Sources:** [code_review_graph/parser.py:38-51](), [code_review_graph/graph.py:124-154]()

---

## Search & Optimization

### FTS5 (Full-Text Search)
A SQLite virtual table module used for high-performance keyword matching across node names and content. The system utilizes FTS for efficient text-based queries [code_review_graph/main.py:153-160]().

### RRF (Reciprocal Rank Fusion)
An algorithm used to merge results from different search strategies (e.g., combining keyword search from FTS5 with semantic vector search) to produce a single ranked list of relevant code entities.

### Debounce
A mechanism used in `watch` mode to delay graph updates until a user has stopped typing for a short duration, preventing excessive re-parsing during active development [code_review_graph/incremental.py:31-37]().

**Sources:** [code_review_graph/main.py:153-160](), [code_review_graph/incremental.py:1-40]()

---

## System Architecture Diagrams

### From Natural Language to Code Entity Space
This diagram illustrates how a user's natural language request is resolved into specific code entities stored in the `GraphStore`.

```mermaid
graph TD
    "User_Claude_CLI" -- "Find callers of 'login'" --> "FastMCP_Server[main.py]"
    "FastMCP_Server[main.py]" -- "query_graph_tool()" --> "GraphStore[graph.py]"
    "GraphStore[graph.py]" -- "SELECT * FROM nodes WHERE name='login'" --> "SQLite_graph.db"
    "SQLite_graph.db" -- "Qualified Name: auth.py::login" --> "GraphStore[graph.py]"
    "GraphStore[graph.py]" -- "SELECT source_qualified FROM edges WHERE target_qualified=..." --> "SQLite_graph.db"
    "SQLite_graph.db" -- "Results: [api.py::handle_auth]" --> "GraphStore[graph.py]"
    "GraphStore[graph.py]" -- "GraphNode(kind='Function', name='handle_auth')" --> "FastMCP_Server[main.py]"
    "FastMCP_Server[main.py]" -- "Found callers: api.py" --> "User_Claude_CLI"
```
Sources: [code_review_graph/graph.py:185-220](), [code_review_graph/main.py:58-64]()

### Parser Data Flow: Code to Graph
This diagram shows how the `CodeParser` translates raw source files into the structured entities defined in the `Glossary`.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        "Source_File[.py / .ts / .rs]"
    end

    subgraph "Code_Entity_Space"
        "Tree-sitter_AST"
        "CodeParser[parser.py]"
        "NodeInfo_Node"
        "EdgeInfo_Edge"
        "GraphStore[graph.py]"
    end

    "Source_File[.py / .ts / .rs]" --> "CodeParser[parser.py]"
    "CodeParser[parser.py]" -- "detect_language()" --> "Tree-sitter_AST"
    "Tree-sitter_AST" -- "AST Traversal" --> "CodeParser[parser.py]"
    "CodeParser[parser.py]" -- "Instantiate" --> "NodeInfo_Node"
    "CodeParser[parser.py]" -- "Instantiate" --> "EdgeInfo_Edge"
    "NodeInfo_Node" --> "GraphStore[graph.py]"
    "EdgeInfo_Edge" --> "GraphStore[graph.py]"
    "GraphStore[graph.py]" -- "upsert_node()" --> "SQLite_nodes_table"
```
Sources: [code_review_graph/parser.py:1-5](), [code_review_graph/graph.py:198-218]()

---

## Miscellaneous Jargon

*   **SFC (Single File Component):** Specifically refers to Vue components where the parser handles `<script>` and `<template>` blocks [tests/test_multilang.py:1-10]().
*   **TOCTOU (Time-of-Check to Time-of-Use):** A race condition concern addressed by the `GraphStore` using WAL mode and transactional integrity [code_review_graph/graph.py:193-196]().
*   **SECURITY_KEYWORDS:** A list of sensitive strings (e.g., `password`, `secret`) used to flag potentially dangerous execution flows.
*   **file_hash:** A hash of a file's content, stored in the `nodes` table to detect if a file has changed since the last build [code_review_graph/graph.py:89-89]().
*   **schema_version:** An integer in the `metadata` table used to track database migrations [code_review_graph/graph.py:200-207]().
*   **WAL (Write-Ahead Logging):** A SQLite journaling mode that improves concurrency by allowing readers to proceed while a writer is active [code_review_graph/graph.py:196-196]().

**Sources:** [code_review_graph/graph.py:74-207](), [code_review_graph/parser.py:46-51]()