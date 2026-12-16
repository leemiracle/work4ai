<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page Cypher Query Engine · fetched 2026-11-19 -->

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

