<!-- source: DeepWiki mcp.deepwiki.com · repo xerj-org/xerj · page 3 Query Engine · fetched 2026-11-19 -->

# Query Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/crates/xerj-api/tests/sort_on_unresolvable_field_http.rs](engine/crates/xerj-api/tests/sort_on_unresolvable_field_http.rs)
- [engine/crates/xerj-engine/src/sql.rs](engine/crates/xerj-engine/src/sql.rs)
- [engine/crates/xerj-engine/tests/multi_match_phrase_positions.rs](engine/crates/xerj-engine/tests/multi_match_phrase_positions.rs)
- [engine/crates/xerj-engine/tests/name_on_bool.rs](engine/crates/xerj-engine/tests/name_on_bool.rs)
- [engine/crates/xerj-engine/tests/sort_on_unresolvable_field.rs](engine/crates/xerj-engine/tests/sort_on_unresolvable_field.rs)
- [engine/crates/xerj-query/src/ast.rs](engine/crates/xerj-query/src/ast.rs)
- [engine/crates/xerj-query/src/executor.rs](engine/crates/xerj-query/src/executor.rs)
- [engine/crates/xerj-query/src/parser.rs](engine/crates/xerj-query/src/parser.rs)
- [engine/crates/xerj-query/src/planner.rs](engine/crates/xerj-query/src/planner.rs)
- [engine/crates/xerj-query/src/rewriter.rs](engine/crates/xerj-query/src/rewriter.rs)
- [engine/crates/xerj-query/src/sort.rs](engine/crates/xerj-query/src/sort.rs)
- [engine/tests/es-compat-yaml/yaml/search/255_rank_feature.yml](engine/tests/es-compat-yaml/yaml/search/255_rank_feature.yml)
- [engine/tests/es-compat-yaml/yaml/search/60_query_string.yml](engine/tests/es-compat-yaml/yaml/search/60_query_string.yml)
- [engine/tests/es-compat-yaml/yaml/search/610_parent_child_unsupported.yml](engine/tests/es-compat-yaml/yaml/search/610_parent_child_unsupported.yml)
- [engine/tests/es-compat-yaml/yaml/vectors/search.vectors/136_knn_nested_num_candidates.yml](engine/tests/es-compat-yaml/yaml/vectors/search.vectors/136_knn_nested_num_candidates.yml)

</details>



The `xerj-query` crate implements a compiler-like pipeline that transforms raw Elasticsearch-compatible JSON requests into executable plans. It handles the full lifecycle of a query: from initial parsing and AST construction to multi-pass optimization, physical planning, and parallel execution.

### Query Pipeline Overview

The engine processes a search request through four distinct stages:

1.  **Parsing**: Converts JSON into a `QueryNode` AST [engine/crates/xerj-query/src/parser.rs:1-7]().
2.  **Rewriting**: Optimizes the AST through recursive simplification passes [engine/crates/xerj-query/src/rewriter.rs:1-6]().
3.  **Planning**: Maps the optimized AST to a physical `ExecutionPlan` based on the index `Schema` [engine/crates/xerj-query/src/planner.rs:1-4]().
4.  **Execution**: Fans out the plan across segments in parallel and merges results into a top-K heap [engine/crates/xerj-query/src/executor.rs:3-12]().

### Data Flow: JSON to Hits

The following diagram illustrates the transformation of a request as it moves through the system components.

**Query Processing Pipeline**
```mermaid
graph TD
    subgraph "Request Space (JSON)"
        A["HTTP Request Body"]
    end

    subgraph "AST Space (xerj-query::ast)"
        B["parser::parse_request"]
        C["QueryNode (AST)"]
    end

    subgraph "Optimization Space (xerj-query::rewriter)"
        D["rewriter::rewrite"]
        E["Optimized QueryNode"]
    end

    subgraph "Physical Space (xerj-query::planner)"
        F["planner::plan_query"]
        G["ExecutionPlan"]
    end

    subgraph "Execution Space (xerj-query::executor)"
        H["executor::execute"]
        I["SegmentExecutor (Parallel)"]
        J["TopKHeap / merge_hits"]
        K["SearchResult (Hits)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```
Sources: [engine/crates/xerj-query/src/parser.rs:9-14](), [engine/crates/xerj-query/src/rewriter.rs:34-46](), [engine/crates/xerj-query/src/planner.rs:171-179](), [engine/crates/xerj-query/src/executor.rs:1-12]()

---

### Query DSL Parser and AST
The parser transforms `serde_json::Value` into the `QueryNode` enum. Unlike traditional object-oriented engines, XERJ uses a flat enum for all query variants, ensuring exhaustive compiler checks and simplified rewriters [engine/crates/xerj-query/src/ast.rs:3-10]().

*   **Security Guards**: The parser enforces a `MAX_QUERY_DEPTH` of 64 and a `MAX_CLAUSE_COUNT` of 1,024 to prevent stack-overflow or CPU-exhaustion DoS attacks [engine/crates/xerj-query/src/parser.rs:40-59]().
*   **Capability Manifest**: Supported types (e.g., `bool`, `knn`, `match`) and rejected types (e.g., `has_child`) are defined in a central manifest to prevent documentation drift [engine/crates/xerj-query/src/parser.rs:140-156]().

For details, see [Query DSL Parser and AST](#3.1).

### Query Rewriting, Planning, and Execution
XERJ employs a sophisticated optimization and execution strategy designed for high-performance retrieval.

*   **Rewriter**: Performs up to 16 passes to achieve convergence. It handles **Boolean flattening**, **MatchAll removal**, and **Filter push-down** (moving scoring-free clauses from `must` to `filter`) [engine/crates/xerj-query/src/rewriter.rs:8-21]().
*   **Planner**: Assigns unitless costs to operations (e.g., `Term` = 1, `MatchAll` = 1000) to select the most efficient scan strategy, such as using HNSW for `VectorScan` or FST for `PrefixScan` [engine/crates/xerj-query/src/planner.rs:6-23]().
*   **Single-Pass Executor**: Unlike the standard two-phase "query then fetch" model, XERJ hydrates `_source` during the initial scan to reduce latency [engine/crates/xerj-query/src/executor.rs:3-12](). It also includes a "torn-read" fix ensuring `_seq_no` and `_source` are read from the same version-map entry [engine/crates/xerj-query/src/executor.rs:53-58]().

For details, see [Query Rewriting, Planning, and Execution](#3.2).

### SQL Translation and Painless Scripting
The engine provides alternative interfaces and scripting capabilities for complex logic.

*   **SQL Translator**: A minimal `parse_sql` function maps standard SQL (SELECT, WHERE, GROUP BY) directly into `QueryNode` trees and aggregations [engine/crates/xerj-engine/src/sql.rs:1-18]().
*   **Painless Scripting**: Integrated support for scripts within `function_score` and `terms_set` queries, with enforcement of CPU budgets and recursion limits [engine/crates/xerj-query/src/ast.rs:103-110]().

For details, see [SQL Translation and Painless Scripting](#3.3).

---

### Component Mapping

The following table bridges high-level query concepts to the specific code entities responsible for them.

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **AST Root** | `QueryNode` | [engine/crates/xerj-query/src/ast.rs:113]() |
| **Request Parser** | `parse_request` | [engine/crates/xerj-query/src/parser.rs:13]() |
| **Optimization Pass** | `rewrite_once` | [engine/crates/xerj-query/src/rewriter.rs:49]() |
| **Cost Estimator** | `ExecutionPlan::cost` | [engine/crates/xerj-query/src/planner.rs:147]() |
| **Parallel Execution** | `SegmentExecutor` | [engine/crates/xerj-query/src/executor.rs:8]() |
| **SQL Entry Point** | `parse_sql` | [engine/crates/xerj-engine/src/sql.rs:186]() |

Sources: [engine/crates/xerj-query/src/ast.rs](), [engine/crates/xerj-query/src/parser.rs](), [engine/crates/xerj-query/src/rewriter.rs](), [engine/crates/xerj-query/src/planner.rs](), [engine/crates/xerj-query/src/executor.rs](), [engine/crates/xerj-engine/src/sql.rs]()

---

