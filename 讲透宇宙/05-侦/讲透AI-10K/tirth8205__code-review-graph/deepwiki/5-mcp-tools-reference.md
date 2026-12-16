<!-- source: DeepWiki mcp.deepwiki.com · repo tirth8205/code-review-graph · page 5 MCP Tools Reference · fetched 2026-11-19 -->

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/http_origin_guard.py](code_review_graph/http_origin_guard.py)
- [code_review_graph/main.py](code_review_graph/main.py)
- [code_review_graph/tools/query.py](code_review_graph/tools/query.py)
- [tests/test_agent_transparency.py](tests/test_agent_transparency.py)
- [tests/test_http_origin_guard.py](tests/test_http_origin_guard.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_tools.py](tests/test_tools.py)

</details>



This page provides a complete reference for the MCP (Model Context Protocol) tools exposed by `code-review-graph`. These tools enable Claude Code and other MCP clients to query and manipulate the code knowledge graph through a standardized JSON-RPC interface.

For detailed usage examples within Claude Code workflows, see [Claude Code Integration](#4.2). For implementation details of the MCP server, see [MCP Server Implementation](#7.4). For the sub-categories of tools:
- Graph management: see [Graph Management Tools](#5.1)
- Querying: see [Query Tools](#5.2)
- Impact analysis: see [Impact Analysis Tools](#5.3)
- Review context: see [Review Context Tools](#5.4)
- Semantic search: see [Semantic Search Tools](#5.5)
- Utility & Advanced tools: see [Utility Tools](#5.6) and [Advanced Analysis Tools](#5.7)

---

## Tool Ecosystem Overview

The MCP server exposes **30 tools** that form a cohesive API for graph-based code analysis [code_review_graph/main.py:99-640](). These tools are registered with the `FastMCP` server to provide structural context to LLMs while minimizing token usage [code_review_graph/main.py:89-96]().

| Tool Name | Category | Primary Purpose | File Reference |
|-----------|----------|-----------------|----------------|
| `get_minimal_context_tool` | Context | Ultra-compact (~100 tokens) task entry point | [code_review_graph/main.py:191-220]() |
| `build_or_update_graph_tool` | Management | Parse codebase and construct/update graph | [code_review_graph/main.py:99-148]() |
| `run_postprocess_tool` | Management | Run flows, communities, and FTS indexing | [code_review_graph/main.py:151-188]() |
| `get_impact_radius_tool` | Analysis | Calculate blast radius of changes via BFS | [code_review_graph/main.py:246-278]() |
| `query_graph_tool` | Query | Execute predefined graph traversal patterns | [code_review_graph/main.py:281-314]() |
| `get_review_context_tool` | Review | Generate review-optimized context snippets | [code_review_graph/main.py:339-368]() |
| `detect_changes_tool` | Review | Risk-scored change impact analysis | [code_review_graph/main.py:598-618]() |
| `semantic_search_nodes_tool` | Search | Find nodes by semantic similarity or keywords | [code_review_graph/main.py:317-336]() |
| `list_flows_tool` | Advanced | List execution flows sorted by criticality | [code_review_graph/main.py:441-452]() |
| `list_communities_tool` | Advanced | List detected code communities (Leiden algorithm) | [code_review_graph/main.py:491-502]() |

Sources: [code_review_graph/main.py:32-64](), [code_review_graph/main.py:99-640]()

---

## MCP Protocol Integration

### Tool Invocation via FastMCP Server

```mermaid
graph TB
    subgraph "Natural Language Space (Claude Code)"
        User["User Input<br/>'Review my changes'"]
        ClaudeSkill["Skill Orchestration<br/>review-delta / review-pr"]
        MinContext["get_minimal_context_tool<br/>(Task Routing)"]
    end
    
    subgraph "MCP Protocol Layer"
        StdIO["stdio Transport<br/>JSON-RPC 2.0"]
        MCPConfig[".mcp.json<br/>uvx code-review-graph serve"]
    end
    
    subgraph "Code Entity Space (FastMCP Server)"
        ToolRegistry["Tool Registry<br/>30 Registered Tools"]
        ToolDispatcher["Tool Dispatcher<br/>Parameter Validation"]
        
        subgraph "Logic Implementations"
            T_Build["build_or_update_graph"]
            T_Impact["get_impact_radius"]
            T_Query["query_graph"]
            T_Flows["list_flows / get_flow"]
        end
    end
    
    subgraph "Storage & Parsing"
        GraphStore["GraphStore<br/>.code-review-graph/graph.db"]
        SQLiteWAL["SQLite WAL Mode<br/>(High Concurrency)"]
        TreeSitter["CodeParser<br/>Tree-sitter AST"]
    end
    
    User --> ClaudeSkill
    ClaudeSkill --> MinContext
    MinContext --> StdIO
    StdIO --> ToolRegistry
    ToolRegistry --> ToolDispatcher
    
    ToolDispatcher --> T_Build & T_Impact & T_Query & T_Flows
    
    T_Build --> TreeSitter
    TreeSitter --> GraphStore
    T_Impact --> GraphStore
    GraphStore --> SQLiteWAL
```

**MCP Protocol Integration Architecture**

The server is implemented using `FastMCP` and communicates via `stdio` transport by default [code_review_graph/main.py:1-9](), [code_review_graph/main.py:89-96](). The server process manages a `GraphStore` which uses a SQLite database in WAL mode for persistent storage [code_review_graph/graph.py:50-58](). Long-running tools like `build_or_update_graph_tool` and `run_postprocess_tool` are executed in background threads via `asyncio.to_thread` to keep the MCP event loop responsive, particularly on Windows [code_review_graph/main.py:148-148](), [tests/test_main.py:150-172]().

Sources: [code_review_graph/main.py:1-188](), [code_review_graph/graph.py:50-80](), [tests/test_main.py:150-181]()

---

## Common Parameter Patterns

All tools follow consistent parameter conventions to ensure interoperability and token efficiency:

### Token Optimization Parameters
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `detail_level` | `str` | `"standard"` | Use `"minimal"` for compact output to reduce token usage [code_review_graph/tools/query.py:124-124](). |
| `task` | `str` | `""` | Natural language task description for tool routing in `get_minimal_context` [code_review_graph/main.py:193-193](). |

### Repository & Git Parameters
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `repo_root` | `str \| None` | `None` | Auto-detected; explicit path wins over CLI flag [code_review_graph/main.py:73-86](). |
| `base` | `str` | `"HEAD~1"` | Git ref for diffing and incremental updates [code_review_graph/main.py:103-103](). |
| `postprocess` | `str` | `"full"` | `"full"`, `"minimal"`, or `"none"` to control build speed [code_review_graph/main.py:104-104](). |

Sources: [code_review_graph/main.py:73-137](), [code_review_graph/tools/query.py:107-124](), [tests/test_main.py:34-64]()

---

## Response Structure Patterns

### Node Schema
All tools returning code entities use a structure derived from the graph schema [code_review_graph/graph.py:158-181]():

```json
{
  "kind": "Function",          // File, Class, Function, Type, Test, etc.
  "name": "login",
  "qualified_name": "/repo/auth.py::AuthService.login",
  "file_path": "/repo/auth.py",
  "line_start": 10,
  "line_end": 20,
  "language": "python"
}
```

### Edge Schema
Relationships represent the structural dependencies between nodes [code_review_graph/graph.py:184-197]():

```json
{
  "kind": "CALLS",             // CALLS, IMPORTS_FROM, INHERITS, CONTAINS
  "source": "/repo/main.py::process",
  "target": "/repo/auth.py::AuthService.login",
  "line": 10
}
```

Sources: [code_review_graph/graph.py:158-197](), [tests/test_tools.py:45-90]()

---

## Tool Composition Patterns

### Workflow: Task Initialization to Review

```mermaid
graph LR
    subgraph "Natural Language Input"
        Task["Task: 'Review PR'"]
    end
    
    subgraph "Context Strategy"
        MinCtx["get_minimal_context_tool<br/>(~100 tokens)"]
    end
    
    subgraph "Entity Analysis"
        Detect["detect_changes_tool<br/>(Risk Scoring)"]
        Flows["get_affected_flows_tool<br/>(Impact Tracing)"]
    end
    
    subgraph "Source Context"
        Review["get_review_context_tool<br/>(Focused Snippets)"]
    end
    
    Task --> MinCtx
    MinCtx -- "Suggests" --> Detect
    Detect --> Flows
    Flows --> Review
```

**Tool Composition for Token-Efficient Reviews**
The recommended entry point is `get_minimal_context_tool`, which analyzes the task and returns graph stats, risk scores, and suggested next tools in a single compact response [code_review_graph/main.py:191-220](). For reviews, agents should follow the sequence from change detection to affected flow analysis before requesting source snippets [code_review_graph/tools/review.py:15-50]().

Sources: [code_review_graph/main.py:191-220](), [code_review_graph/tools/review.py:15-80]()

---

## Query Patterns Quick Reference

The `query_graph_tool` implements multiple predefined traversal patterns [code_review_graph/tools/query.py:26-43]():

| Pattern | Description | Use Case |
|---------|-------------|----------|
| `callers_of` | Find functions calling the target | Find breaking changes in API consumers |
| `callees_of` | Find functions called by target | Understand implementation dependencies |
| `imports_of` | Find what the target imports | Analyze module dependencies |
| `importers_of` | Find files importing the target | Map internal library usage |
| `children_of` | Find nodes in a file or class | Structural exploration |
| `tests_for` | Find tests for the target | Verify test coverage for a change |
| `inheritors_of` | Find classes inheriting from target | Analyze polymorphism impact |
| `file_summary` | Get all nodes in a file | High-level file overview |

Sources: [code_review_graph/tools/query.py:26-43](), [code_review_graph/main.py:281-314]()

---

## Complete Tool Listing

### 1. Graph Management Tools
**Purpose:** Initialize or refresh the graph. Performs incremental updates by default using file hashes.
- `build_or_update_graph_tool`: Primary build entry point [code_review_graph/main.py:99-148]().
- `run_postprocess_tool`: Independent execution of flows, communities, and FTS [code_review_graph/main.py:151-188]().
**For details, see [Graph Management Tools](#5.1)**

### 2. Query & Analysis Tools
**Purpose:** Structural exploration and dependency analysis.
- `get_minimal_context_tool`: Ultra-compact task entry point [code_review_graph/main.py:191-220]().
- `get_impact_radius_tool`: BFS-based dependency analysis [code_review_graph/main.py:246-278]().
- `query_graph_tool`: Relationship traversal patterns [code_review_graph/main.py:281-314]().
**For details, see [Query Tools](#5.2) and [Impact Analysis Tools](#5.3)**

### 3. Review & Search Tools
**Purpose:** Focused context generation and semantic retrieval.
- `get_review_context_tool`: Focused source snippets for reviews [code_review_graph/main.py:339-368]().
- `semantic_search_nodes_tool`: Hybrid keyword + vector search [code_review_graph/main.py:317-336]().
- `embed_graph_tool`: Vector generation for search [code_review_graph/main.py:371-389]().
**For details, see [Review Context Tools](#5.4) and [Semantic Search Tools](#5.5)**

### 4. Advanced Analysis Tools
**Purpose:** Architectural insights, flows, and community detection.
- `list_flows_tool` / `get_flow_tool`: Execution flow tracing [code_review_graph/main.py:441-463]().
- `list_communities_tool` / `get_community_tool`: Module clustering [code_review_graph/main.py:491-513]().
- `get_architecture_overview_tool`: High-level community-based overview [code_review_graph/main.py:516-525]().
- `detect_changes_tool`: Risk-scored change impact analysis [code_review_graph/main.py:598-618]().
- `refactor_tool`: Rename preview and dead code analysis [code_review_graph/main.py:621-640]().
**For details, see [Advanced Analysis Tools](#5.7)**

Sources: [code_review_graph/main.py:32-64](), [code_review_graph/main.py:99-640]()

---

