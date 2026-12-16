<!-- source: DeepWiki mcp.deepwiki.com · repo Graphify-Labs/graphify · page 4 Querying & Serving the Graph · fetched 2026-11-19 -->

# Querying & Serving the Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/cli.py](graphify/cli.py)
- [graphify/rcfile.py](graphify/rcfile.py)
- [graphify/serve.py](graphify/serve.py)
- [tests/bench_query_scoring.py](tests/bench_query_scoring.py)
- [tests/test_cli_help.py](tests/test_cli_help.py)
- [tests/test_explain_cli.py](tests/test_explain_cli.py)
- [tests/test_explain_same_file_tie.py](tests/test_explain_same_file_tie.py)
- [tests/test_language_overrides.py](tests/test_language_overrides.py)
- [tests/test_lookup_exit_codes.py](tests/test_lookup_exit_codes.py)
- [tests/test_path_cli.py](tests/test_path_cli.py)
- [tests/test_query_cli.py](tests/test_query_cli.py)
- [tests/test_query_source_first.py](tests/test_query_source_first.py)
- [tests/test_serve.py](tests/test_serve.py)
- [tests/test_workers_by_work_size.py](tests/test_workers_by_work_size.py)

</details>



## Purpose and Scope

This section provides a high-level overview of how the constructed knowledge graph is interactively queried and served to AI agents and development workflows [graphify/serve.py:1-16](). Graphify features a layered serving architecture that connects the **Code Entity Space** represented by the graph (`graph.json`) to the **Natural Language Space** of AI assistant queries and developer prompts [graphify/cli.py:33-44](). It encompasses a Model Context Protocol (MCP) server [graphify/serve.py:1-16](), an interactive query engine, and specialized modules for PR impact analysis and upstream traversal [graphify/affected.py:12-32]().

As a parent page, this section introduces the core architectural concepts at a high level. For exhaustive technical specifications, algorithms, and parameter tunings, refer to the designated child pages.

Sources:
- `graphify/serve.py:1-16`
- `graphify/cli.py:33-44`
- `graphify/affected.py:12-32`

---

## Interaction Architecture

The core serving layer bridges conceptual user intent with structured program semantics by translating everyday questions into precise graph traversals:

- **Natural Language Space**: Where developers or AI agents (such as Claude via `serve.py`) pose queries through CLI commands (`graphify query`, `graphify explain`, `graphify path`) or tool results [graphify/cli.py:33-44]().
- **Code Entity Space**: The underlying network structure (`networkx` graph loaded from `graph.json`), containing nodes (functions, classes, files) and edges (`calls`, `imports`, `inheritance`) [graphify/serve.py:83-86]().

Graphify executes tokenization (`graphify/serve.py:_search_tokens`) and ranking (`graphify/serve.py:_score_query`), mapping natural language terms onto graph nodes via a trigram index (`graphify/serve.py:_get_trigram_index`) and IDF-based scoring [tests/bench_query_scoring.py:41-48](). Graph traversal functions (`_bfs`, `_dfs`) then extract relevant subgraphs to provide focused context back to the requester [tests/test_serve.py:21-41]().

Title: "Natural Language to Code Entity Mapping Flow"
```mermaid
graph TD
  subgraph "Natural-Language-Space"
    UserQuestion["User Question"]
    AIAgent["AI Agent via graphify/serve.py"]
  end

  subgraph "Serving-Layer-graphify-serve-py"
    SearchTokens["_search_tokens()"]
    ScoreQuery["_score_query()"]
    GetTrigramIndex["_get_trigram_index()"]
    TraverseGraph["_bfs() or _dfs()"]
  end

  subgraph "Code-Entity-Space-graph-json"
    Graph["nx.Graph graph.json"]
    Nodes["Nodes (Functions/Classes/Files)"]
    Edges["Edges (calls, imports, inherits)"]
  end

  UserQuestion --> AIAgent
  AIAgent -- "query_graph tool" --> SearchTokens
  SearchTokens -- "Tokenized keywords" --> ScoreQuery
  ScoreQuery -- "IDF weighting & trigram filtering" --> GetTrigramIndex
  GetTrigramIndex -- "Filtered candidates" --> Nodes
  Nodes -- "Related edges" --> Edges
  Edges -- "Graph traversal" --> TraverseGraph
  TraverseGraph -- "Context text" --> AIAgent
  AIAgent -- "Answer" --> UserQuestion
```

Sources:
- `graphify/serve.py:1-16`
- `graphify/cli.py:33-44`
- `tests/bench_query_scoring.py:41-48`
- `tests/test_serve.py:21-41`

---

## MCP Server & Query Engine

At the center of graph querying is the **Model Context Protocol (MCP)** stdio server (`graphify/serve.py`), which exposes graph query tools directly to AI assistants [graphify/serve.py:1-16](). The server loads and caches parsed graphs in a thread-safe `_GraphContextCache` containing a pinned default project graph alongside an LRU cache of multi-project contexts [graphify/serve.py:141-158]().

Queries are processed using advanced scoring techniques, including trigram pre-filtering, Inverse Document Frequency (IDF) term weighting, source-first node demotion rules, and contextual filters [tests/bench_query_scoring.py:41-48](). Additionally, the system incorporates a learning overlay sidecar that annotates nodes with historical utility metrics and validation verdicts [graphify/serve.py:95-99]().

**For details on MCP tools, trigram indexing, IDF scoring, BFS/DFS traversal mechanics, hub thresholds, context filters, query logging, and the learning overlay, see the child page [MCP Server & Query Engine](#4.1).**

Sources:
- `graphify/serve.py:1-16`
- `graphify/serve.py:95-99`
- `graphify/serve.py:141-158`
- `tests/bench_query_scoring.py:41-48`

---

## PR Triage & Affected Node Analysis

Graphify extends its serving infrastructure to support software development workflows by analyzing the upstream impact of proposed code changes via `graphify/prs.py` and `graphify/affected.py` [graphify/affected.py:12-32](). 

Title: "PR Impact Analysis Flow"
```mermaid
graph LR
  subgraph "Git-Space"
    GitDiff["git diff (changed files)"]
  end

  subgraph "Analysis-Engine-graphify-affected-py"
    ResolveSeed["resolve_seed()"]
    AffectedNodes["affected_nodes()"]
  end

  subgraph "Code-Entity-Space"
    TargetNode["Target Modified Node"]
    UpstreamCallers["Upstream Affected Callers"]
  end

  GitDiff --> ResolveSeed
  ResolveSeed -- "Find graph node for modified file/function" --> TargetNode
  TargetNode -- "Reverse dependency traversal" --> AffectedNodes
  AffectedNodes -- "Affected callers and dependents" --> UpstreamCallers
```

Key capabilities include seed resolution (`resolve_seed()`) to map file paths or symbols to canonical graph nodes, recursive upstream dependency traversal (`affected_nodes()`) across relations like `calls`, `imports`, and `requires`, and dashboard-level triage ranking for conflict detection and blast radius estimation [graphify/affected.py:12-183]().

**For a deep dive on blast radius algorithms, upstream code traversal, community impact metrics, and triage ranking dashboards, see the child page [PR Triage & Affected Node Analysis](#4.2).**

Sources:
- `graphify/affected.py:12-32`
- `graphify/affected.py:138-183`

---

# Summary Diagram: Natural Language Query to Code Entity Interaction

This diagram illustrates how natural language queries and git diff changes converge onto the underlying graph structure to serve AI agents and developers.

Title: "Querying and Serving Architecture Overview"
```mermaid
graph TD
  NL[/"Natural Language Query"/]
  AI[/"AI Agent Interface"/]

  MCPServer["graphify/serve.py MCP Server & Query Engine"]
  GraphDB["graph.json as nx.Graph"]
  PRModules["graphify/prs.py & graphify/affected.py Impact Analysis"]

  NL --> AI
  AI --> MCPServer
  MCPServer --> GraphDB
  PRModules --> GraphDB
  AI --> PRModules
  PRModules --> AI
```

Sources:
- `graphify/serve.py:1-16`
- `graphify/affected.py:12-32`

---

# Link to Child Pages

- **[MCP Server & Query Engine](#4.1)** — Deep dive into `serve.py`: MCP tools, trigram index, IDF scoring, BFS/DFS traversal, hub threshold, context filters, query logging, learning overlay.
- **[PR Triage & Affected Node Analysis](#4.2)** — `graphify/prs.py` graph-aware PR dashboard (blast radius, community impact, conflict detection, triage ranking) and `affected.py` upstream traversal.

---

# References

- `graphify/serve.py`
- `graphify/cli.py`
- `graphify/affected.py`
- `tests/test_serve.py`
- `tests/test_serve_http.py`
- `tests/bench_query_scoring.py`
- `tests/test_affected_cli.py`

---

