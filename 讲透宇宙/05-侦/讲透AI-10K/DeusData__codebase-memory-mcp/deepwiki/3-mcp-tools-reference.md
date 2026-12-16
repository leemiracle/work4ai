<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · page 3 MCP Tools Reference · fetched 2026-11-19 -->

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

