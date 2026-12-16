<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page Search and Graph Traversal · fetched 2026-11-19 -->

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

