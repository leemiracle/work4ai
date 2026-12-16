<!-- source: DeepWiki mcp.deepwiki.com · repo manticoresoftware/manticoresearch · page 3 Query Processing · fetched 2026-11-19 -->

# Query Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ddl.l](src/ddl.l)
- [src/ddl.y](src/ddl.y)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/indexer.cpp](src/indexer.cpp)
- [src/searchd.cpp](src/searchd.cpp)
- [src/searchdddl.cpp](src/searchdddl.cpp)
- [src/searchdddl.h](src/searchdddl.h)
- [src/searchdsql.cpp](src/searchdsql.cpp)
- [src/searchdsql.h](src/searchdsql.h)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxql.l](src/sphinxql.l)
- [src/sphinxql.y](src/sphinxql.y)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)

</details>



## Purpose and Scope

Query processing encompasses the complete lifecycle of a search query in Manticore Search, from initial reception through parsing, optimization, execution, and final result delivery. This page provides an overview of the architecture and data flow through the query processing system.

For detailed information about specific subsystems:
- [SQL Parsing (SphinxQL and DDL)](#3.1) — The SQL parser architecture: `sphinxql.y` and `ddl.y` grammars, lexical analysis, and statement structures.
- [Query Execution Pipeline](#3.2) — Complete query execution flow: tokenization, dictionary lookup, hit collection, filtering, and expression evaluation.
- [Ranking and Sorting](#3.3) — Ranking algorithms (BM25, proximity), sorting mechanisms (`ISphMatchSorter`), and match queue implementations.
- [Snippet Generation and Highlighting](#3.4) — `SnippetBuilder_c` architecture, `SNIPPET()` and `HIGHLIGHT()` functions, and text highlighting.

## Query Entry Points and Protocol Handlers

Queries enter the system through protocol handlers that convert protocol-specific formats into an internal representation. The `searchd` daemon manages these listeners and dispatches requests to appropriate handlers.

### Code-to-Logic Mapping: Protocol Entry

The following diagram bridges the network listeners to the internal parsing entities.

```mermaid
graph TD
    Client["Client Application"]
    
    subgraph "searchd Listeners [src/searchd.cpp]"
        MySQL_Port["MySQL Port (9306)<br/>g_dListeners"]
        HTTP_Port["HTTP Port (9308)<br/>g_dListeners"]
        Binary_Port["Binary Port (9312)<br/>g_dListeners"]
    end
    
    subgraph "Parsing Logic"
        MySQL_Handler["SqlParser_c<br/>[src/sphinxql.y]"]
        HTTP_Handler["JsonQueryParser<br/>[src/sphinxjsonquery.h]"]
        Binary_Handler["HandleCommandSearch()<br/>[src/searchd.cpp]"]
    end
    
    SqlStmt["SqlStmt_t<br/>Parsed statement"]
    CSphQuery_Obj["CSphQuery<br/>[src/sphinx.h]"]
    
    Client --> MySQL_Port
    Client --> HTTP_Port
    Client --> Binary_Port
    
    MySQL_Port --> MySQL_Handler
    HTTP_Port --> HTTP_Handler
    Binary_Port --> Binary_Handler
    
    MySQL_Handler --> SqlStmt
    SqlStmt --> CSphQuery_Obj
    HTTP_Handler --> CSphQuery_Obj
    Binary_Handler --> CSphQuery_Obj
```

**Sources:** [src/searchd.cpp:133-134](), [src/sphinxql.y:13-16](), [src/sphinxint.h:18-19]()

### Protocol-Specific Handling

*   **MySQL Protocol:** Uses the SphinxQL dialect parser generated from `src/sphinxql.y` [src/sphinxql.y:1-15](). The parser produces `SqlStmt_t` structures. The main parsing entry point is `yyparse()` which processes the token stream from the lexer.
*   **HTTP Protocol:** Handled via the JSON query parser which converts JSON query syntax into `CSphQuery` objects [src/sphinxint.h:19]().
*   **Binary Protocol:** Legacy SphinxAPI protocol processed through internal command handlers in `searchd.cpp`.

## CSphQuery: The Central Query Object

All query protocols converge to the `CSphQuery` class (and related structures), which serves as the unified internal representation for search requests.

**Key Components in Query Representation:**
*   **Match Modes:** Defines how full-text queries are matched (e.g., `SPH_MATCH_EXTENDED`).
*   **Rankers:** Ranking algorithms such as `SPH_RANK_PROXIMITY_BM25`, `SPH_RANK_BM25`, or expression-based ranking `SPH_RANK_EXPR` [src/sphinx.cpp:194-207]().
*   **Filters:** Array of `CSphFilterSettings` for attribute filtering, supporting ranges, MVA values, and geo-distances [src/sphinxint.h:17]().
*   **KNN:** Configuration for K-Nearest Neighbors vector search [src/searchd.cpp:35-37]().

**Sources:** [src/sphinx.cpp:194-207](), [src/sphinxint.h:17](), [src/searchd.cpp:35-37]()

## Query Optimization and Routing

After parsing, queries are routed based on the index type. Manticore supports local execution (plain, RT, percolate) and distributed execution (remote agents).

### Execution Flow Diagram

```mermaid
graph TD
    CSphQuery["CSphQuery<br/>Parsed query object"]
    
    IndexType{"Index Type<br/>Routing Decision"}
    
    subgraph "Local Execution"
        PlainIndex["CSphIndex_VLN<br/>Plain Disk Index"]
        RTIndex["RtIndex_c<br/>[src/sphinxrt.cpp]"]
    end
    
    subgraph "Distributed Execution"
        DistrExec["MultiAgentDesc_c<br/>HA Agent Selection"]
        RemoteQuery["Remote searchd nodes"]
    end
    
    MergeResults["Result Merging<br/>[src/sphinxsort.cpp]"]
    
    CSphQuery --> IndexType
    IndexType -->|Local| PlainIndex
    IndexType -->|Local| RTIndex
    IndexType -->|Distributed| DistrExec
    DistrExec --> RemoteQuery
    
    PlainIndex --> MergeResults
    RTIndex --> MergeResults
    RemoteQuery --> MergeResults
```

**Sources:** [src/sphinxrt.cpp:1-50](), [src/sphinxsort.cpp:188-215](), [src/searchd.cpp:16-18]()

## Query Execution Pipeline

The core execution pipeline involves transforming the query string into a stream of matching documents.

### Pipeline Components

1.  **Tokenization:** The query string is tokenized using `ISphTokenizer` [src/indexer.cpp:26]().
2.  **Dictionary Lookup:** Tokens are converted to word IDs via `GetWordID()` in the dictionary subsystem [src/indexer.cpp:216-218]().
3.  **Hit Collection:** The engine iterates through documents using `GetNextDoc()` and `AdvanceTo()` [src/sphinxsearch.cpp:56-70]().
4.  **Ranking:** `ExtRanker_c` calculates relevance based on the selected mode [src/sphinxsearch.cpp:139-163]().
5.  **Filtering & Expressions:** Attributes are checked via `ISphFilter` and expressions evaluated via `ISphExpr` [src/sphinxexpr.cpp:141-147]().

**Sources:** [src/indexer.cpp:26](), [src/sphinxsearch.cpp:56-70](), [src/sphinxsearch.cpp:139-163](), [src/sphinxexpr.cpp:141-147]()

## Result Collection and Sorting

Results are managed by the `ISphMatchSorter` interface [src/sphinxsort.cpp:180]().

*   **CSphMatchQueue:** A binary heap-based priority queue for top-K selection [src/sphinxsort.cpp:87-100]().
*   **Flattening:** Once execution finishes, `Flatten()` extracts the sorted matches into the final result set [src/sphinxsort.cpp:117-137]().
*   **Grouping:** Aggregation and group-wise sorting are handled through the grouper and priority queue logic [src/sphinxsort.cpp:102-114]().

**Sources:** [src/sphinxsort.cpp:87-100](), [src/sphinxsort.cpp:117-137](), [src/sphinxsort.cpp:180]()

## Performance and Constraints

Manticore includes several mechanisms to ensure query performance:

*   **Query Cache:** `QcacheEntry_c` stores results to bypass execution for identical queries [src/sphinxsearch.cpp:180-181]().
*   **Timeouts:** Execution can be interrupted via `sphInterruptNow()` or `sphInterrupted()` checks [src/sphinx.h:81-84]().
*   **Early Termination:** The engine uses predicted costs to manage execution time limits [src/sphinxint.h:58-64]().

**Sources:** [src/sphinx.h:81-84](), [src/sphinxint.h:58-64](), [src/sphinxsearch.cpp:180-181]()

---

