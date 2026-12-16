<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Search Strategies and 3-Layer Workflow · fetched 2026-11-19 -->

# Search Strategies and 3-Layer Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/worker/search/SearchOrchestrator.ts](src/services/worker/search/SearchOrchestrator.ts)
- [src/services/worker/search/strategies/ChromaSearchStrategy.ts](src/services/worker/search/strategies/ChromaSearchStrategy.ts)
- [src/services/worker/search/strategies/HybridSearchStrategy.ts](src/services/worker/search/strategies/HybridSearchStrategy.ts)
- [src/services/worker/search/strategies/SQLiteSearchStrategy.ts](src/services/worker/search/strategies/SQLiteSearchStrategy.ts)
- [src/services/worker/search/types.ts](src/services/worker/search/types.ts)
- [tests/worker/search-manager.test.ts](tests/worker/search-manager.test.ts)
- [tests/worker/search/search-orchestrator.test.ts](tests/worker/search/search-orchestrator.test.ts)
- [tests/worker/search/strategies/chroma-search-strategy.test.ts](tests/worker/search/strategies/chroma-search-strategy.test.ts)

</details>



This page documents the search layer of the `claude-mem` worker service: how `SearchManager` routes queries to the correct backend, how `ChromaSearchStrategy` performs vector-based semantic search, and how the 3-layer progressive disclosure workflow (`search` → `timeline` → `get_observations`) is intended to be used by callers.

---

## SearchManager Overview

`SearchManager` [src/services/worker/SearchManager.ts:35-35]() is the core search orchestration class. It delegates search logic to modular strategy classes and maintains the public interface used by the HTTP API and MCP tools.

The infrastructure it uses is managed via the `SearchOrchestrator` [src/services/worker/SearchOrchestrator.ts:25-25]():

| Class | Role |
|---|---|
| `SearchOrchestrator` | Strategy selection and coordination [src/services/worker/SearchOrchestrator.ts:25-25]() |
| `ChromaSearchStrategy` | Vector-based semantic search [src/services/worker/search/strategies/ChromaSearchStrategy.ts:17-17]() |
| `SQLiteSearchStrategy` | Structured search using SQLite [src/services/worker/search/strategies/SQLiteSearchStrategy.ts:13-13]() |
| `HybridSearchStrategy` | Combines SQLite metadata search with Chroma ranking [src/services/worker/search/strategies/HybridSearchStrategy.ts:14-14]() |
| `TimelineService` | Logic for sorting and depth-filtering items [src/services/worker/TimelineService.ts:6-6]() |
| `FormattingService` | Renders results into Markdown tables for AI consumption [src/services/worker/FormattingService.ts:8-8]() |

`SearchManager` instantiates these components during construction, injecting `SessionSearch`, `SessionStore`, and `ChromaSync` dependencies [src/services/worker/SearchManager.ts:38-50]().

**Sources:** [src/services/worker/SearchManager.ts:35-63]()

---

## Search Routing: Three Paths

The search logic selects an execution path based on the presence of a query string and the availability of the vector database. The `SearchOrchestrator` [src/services/worker/search/SearchOrchestrator.ts:25-25]() is responsible for this decision-making.

**Diagram: Path Decision in SearchOrchestrator**

```mermaid
flowchart TD
    A["SearchOrchestrator.search(args)"] --> B{"options.query\nprovided?"}
    B -- "No" --> C["SQLiteSearchStrategy.search(options)"]
    B -- "Yes" --> D{"chromaStrategy\navailable?"}
    D -- "Yes" --> E["ChromaSearchStrategy.search(options)"]
    E -- "Chroma returns\nempty results" --> C
    D -- "No" --> F["Return empty result\n(Chroma not configured)"]
    C --> G["Return SQLite results"]
    E --> H["Return Chroma results"]
```

**Sources:** [src/services/worker/search/SearchOrchestrator.ts:42-81]()

### Path 1: Filter-Only (No Query Text)
When no `query` is provided, the `SearchOrchestrator` directly uses `SQLiteSearchStrategy` [src/services/worker/search/SearchOrchestrator.ts:51-55](). This path is for structured filtering based on properties like project, platform source, or observation type, without semantic search.

### Path 2: ChromaDB Semantic Search
If a `query` string is present and `ChromaSync` is configured (meaning `chromaStrategy` is available), the `SearchOrchestrator` attempts to use `ChromaSearchStrategy` [src/services/worker/search/SearchOrchestrator.ts:57-65](). This leverages vector-based similarity matching. If Chroma returns zero matches, it falls back to `SQLiteSearchStrategy` [src/services/worker/search/SearchOrchestrator.ts:62-63]().

### Path 3: ChromaDB Unavailable / FTS Fallback
If `ChromaSync` is not configured, `chromaStrategy` will be `null` [src/services/worker/search/SearchOrchestrator.ts:37-40](), and the `SearchOrchestrator` will return an empty result for semantic queries, indicating Chroma is not available [src/services/worker/search/SearchOrchestrator.ts:75-80](). For filter-only queries, it would still use `SQLiteSearchStrategy`.

The `findByFile` operation, which is distinct from general `search`, uses `HybridSearchStrategy` if available, otherwise falls back to `SQLiteSearchStrategy` [src/services/worker/search/SearchOrchestrator.ts:96-101]().

**Sources:** [src/services/worker/search/SearchOrchestrator.ts:42-101]()

---

## ChromaSearchStrategy Internals

`ChromaSearchStrategy` [src/services/worker/search/strategies/ChromaSearchStrategy.ts:17-17]() implements vector-based semantic search by querying ChromaDB and then hydrating the resulting IDs from the SQLite `SessionStore` [src/services/worker/search/strategies/ChromaSearchStrategy.ts:19-20]().

**Diagram: ChromaSearchStrategy.executeChromaSearch() Pipeline**

```mermaid
sequenceDiagram
    participant "SearchOrchestrator" as orchestrator
    participant "ChromaSearchStrategy" as css
    participant "ChromaSync" as chroma
    participant "SessionStore" as sqlite

    orchestrator->>css: "search(options)"
    css->>css: "buildWhereFilter(searchType, project, platformSource)"
    css->>chroma: "queryChroma(query, CHROMA_BATCH_SIZE, whereFilter)"
    chroma-->>css: "{ids[], metadatas[]}"
    css->>css: "filterByRecency(chromaResults, dateRange)"
    css->>css: "categorizeByDocType(recentItems, options)"
    css->>sqlite: "getObservationsByIds(obsIds, obsOptions)"
    css->>sqlite: "getSessionSummariesByIds(sessionIds, sessionOptions)"
    css->>sqlite: "getUserPromptsByIds(promptIds, promptOptions)"
    sqlite-->>css: "Hydrated Rows"
    css-->>orchestrator: "StrategySearchResult"
```

**Sources:** [src/services/worker/search/strategies/ChromaSearchStrategy.ts:63-139]()

### Step 1: Build Where Filter
Constructs a metadata filter for `doc_type`, `project`, and `platform_source` [src/services/worker/search/strategies/ChromaSearchStrategy.ts:141-178](). This ensures that vector results are scoped to the correct context. It also supports `merged_into_project` scoping [src/services/worker/search/strategies/ChromaSearchStrategy.ts:162-162]().

### Step 2: Recency Filter
The strategy filters results to ensure they fall within a specific time window, typically defined by `SEARCH_CONSTANTS.RECENCY_WINDOW_MS` (90 days) by default, or a custom `dateRange` [src/services/worker/search/strategies/ChromaSearchStrategy.ts:180-217]().

### Step 3: Hydrate from SQLite
ChromaDB stores embeddings and minimal metadata. To return a useful result to the AI, the strategy retrieves the full text and structured fields from `SessionStore` using the `sqlite_id` returned by Chroma [src/services/worker/search/strategies/ChromaSearchStrategy.ts:103-132](). The hydration calls also pass through `project` and `platformSource` for further filtering at the SQLite level [src/services/worker/search/strategies/ChromaSearchStrategy.ts:110-112](). Importantly, when hydrating Chroma results, the `orderBy` parameter is set to `'relevance'` to preserve the ranking provided by Chroma, rather than re-sorting by date [tests/worker/search-manager.test.ts:146-147]().

**Sources:** [src/services/worker/search/strategies/ChromaSearchStrategy.ts:19-20](), [src/services/worker/search/strategies/ChromaSearchStrategy.ts:103-132](), [src/services/worker/search/strategies/ChromaSearchStrategy.ts:141-178](), [src/services/worker/search/strategies/ChromaSearchStrategy.ts:180-217](), [tests/worker/search-manager.test.ts:146-147]()

---

## SQLiteSearchStrategy Internals

`SQLiteSearchStrategy` [src/services/worker/search/strategies/SQLiteSearchStrategy.ts:13-13]() performs searches directly against the SQLite database using `SessionSearch` [src/services/worker/search/strategies/SQLiteSearchStrategy.ts:14-14](). This strategy is used for filter-only queries or as a fallback when Chroma is unavailable or returns no results.

**Diagram: SQLiteSearchStrategy.search() Pipeline**

```mermaid
sequenceDiagram
    participant "SearchOrchestrator" as orchestrator
    participant "SQLiteSearchStrategy" as sss
    participant "SessionSearch" as sqliteSearch

    orchestrator->>sss: "search(options)"
    sss->>sqliteSearch: "searchObservations(query, obsOptions)"
    sss->>sqliteSearch: "searchSessions(query, baseOptions)"
    sss->>sqliteSearch: "searchUserPrompts(query, baseOptions)"
    sqliteSearch-->>sss: "Results"
    sss-->>orchestrator: "StrategySearchResult"
```

`SQLiteSearchStrategy` directly calls `sessionSearch.searchObservations`, `sessionSearch.searchSessions`, and `sessionSearch.searchUserPrompts` based on the `searchType` option [src/services/worker/search/strategies/SQLiteSearchStrategy.ts:78-86](). It passes through all relevant filtering and ordering options, including `project`, `platformSource`, `dateRange`, and `orderBy` [src/services/worker/search/strategies/SQLiteSearchStrategy.ts:47-47]().

**Sources:** [src/services/worker/search/strategies/SQLiteSearchStrategy.ts:13-102]()

---

## HybridSearchStrategy Internals

`HybridSearchStrategy` [src/services/worker/search/strategies/HybridSearchStrategy.ts:14-14]() is specifically designed for `findByFile` operations. It combines the structured filtering capabilities of SQLite with the semantic ranking of Chroma.

**Diagram: HybridSearchStrategy.findByFile() Pipeline**

```mermaid
sequenceDiagram
    participant "SearchOrchestrator" as orchestrator
    participant "HybridSearchStrategy" as hss
    participant "SessionSearch" as sqliteSearch
    participant "ChromaSync" as chroma
    participant "SessionStore" as sqliteStore

    orchestrator->>hss: "findByFile(filePath, options)"
    hss->>sqliteSearch: "findByFile(filePath, filterOptions)"
    sqliteSearch-->>hss: "{observations[], sessions[]}"
    alt Observations found in SQLite
        hss->>hss: "rankAndHydrateForFile(...)"
        hss->>chroma: "queryChroma(filePath, CHROMA_BATCH_SIZE, whereFilter)"
        chroma-->>hss: "{ids[], metadatas[]}"
        hss->>hss: "intersectWithRanking(metadataIds, chromaIds)"
        hss->>sqliteStore: "getObservationsByIds(rankedIds, {orderBy: 'relevance', ...})"
        sqliteStore-->>hss: "Hydrated Observations"
    else No observations in SQLite
        hss-->>orchestrator: "{observations: [], sessions, usedChroma: false}"
    end
    hss-->>orchestrator: "{observations, sessions, usedChroma}"
```

The strategy first uses `SessionSearch.findByFile` to get all observations and sessions associated with the given `filePath` from SQLite [src/services/worker/search/strategies/HybridSearchStrategy.ts:34-35](). If observations are found, it then queries ChromaDB using the `filePath` as the query, filtering by `doc_type: 'observation'` and other project/platform filters [src/services/worker/search/strategies/HybridSearchStrategy.ts:53-56](). The `intersectWithRanking` method then combines the SQLite-found IDs with the Chroma-ranked IDs, prioritizing Chroma's ranking [src/services/worker/search/strategies/HybridSearchStrategy.ts:58-58](). Finally, the observations are hydrated from `SessionStore` in the new relevance order [src/services/worker/search/strategies/HybridSearchStrategy.ts:62-67]().

**Sources:** [src/services/worker/search/strategies/HybridSearchStrategy.ts:21-122]()

---

## The 3-Layer Progressive Disclosure Workflow

The search system enforces a 3-layer workflow to optimize token consumption and context window efficiency [plugin/skills/mem-search/SKILL.md:18-20](). This workflow is designed to allow the AI to progressively request more detail as needed, rather than receiving a large, token-heavy response upfront.

| Layer | Tool | Token Efficiency | Purpose |
|---|---|---|---|
| **1. Search** | `search` | ~50-100 tokens/result | Survey the memory index and identify relevant IDs [plugin/skills/mem-search/SKILL.md:22-30]() |
| **2. Context** | `timeline` | Variable | Get chronological context around an interesting result [plugin/skills/mem-search/SKILL.md:51-65]() |
| **3. Details** | `get_observations` | ~500-1000 tokens/result | Fetch full narratives and facts for specific IDs [plugin/skills/mem-search/SKILL.md:75-85]() |

This workflow is explicitly documented in the `SKILL.md` provided to the AI model [plugin/skills/mem-search/SKILL.md:18-85]() and enforced via the `__IMPORTANT` MCP tool [docs/public/architecture/search-architecture.mdx:96-107]().

**Sources:** [plugin/skills/mem-search/SKILL.md:18-85]()

---

## Timeline Tool

`TimelineService` [src/services/worker/TimelineService.ts:6-6]() constructs a chronological window around an "anchor" observation or session [src/services/worker/TimelineService.ts:6-7]().

**Diagram: Timeline Retrieval Flow**

```mermaid
flowchart TD
    A["SearchManager.timeline(args)"] --> B{"anchor ID or query?"}
    B -- "query" --> C["SearchManager.searchChromaForTimeline(query)"]
    B -- "anchor ID" --> D["SessionStore.getObservationsByIds([anchor])"]
    C --> E["TimelineService.buildTimeline()"]
    D --> E
    E --> F["renderTimeline()"]
    F --> G["FormattingService.formatObservationSearchRow()"]
```

**Sources:** [src/services/worker/SearchManager.ts:130-134](), [src/services/worker/SearchManager.ts:143-147](), [src/services/worker/FormattingService.ts:81-94]()

### Anchor Selection
If an `anchor` ID is not provided, the `SearchManager` performs a semantic search via `searchChromaForTimeline` to find the most relevant "anchor" observation for the given query [src/services/worker/SearchManager.ts:130-134](). This search also uses the `orderBy: 'relevance'` option to ensure the top-ranked Chroma result is chosen as the anchor [tests/worker/search-manager.test.ts:158-163]().

### Chronological Rendering
The `renderTimeline` method groups items by date and renders them as markdown tables [src/services/worker/SearchManager.ts:143-167](). It uses `formatDate` and `formatTime` utilities to provide a readable chronological flow [src/services/worker/SearchManager.ts:152-156]().

**Sources:** [src/services/worker/SearchManager.ts:130-167](), [tests/worker/search-manager.test.ts:158-163]()

---

## Class Map

**Diagram: Search subsystem class relationships**

```mermaid
classDiagram
    class SearchManager {
        -orchestrator: SearchOrchestrator
        -formatter: FormattingService
        -timelineService: TimelineService
        +search(args)
        +timeline(args)
    }
    class SearchOrchestrator {
        -chromaStrategy: ChromaSearchStrategy
        -sqliteStrategy: SQLiteSearchStrategy
        -hybridStrategy: HybridSearchStrategy
        +search(options)
        +findByFile(filePath, options)
    }
    class ChromaSearchStrategy {
        -chromaSync: ChromaSync
        -sessionStore: SessionStore
        +search(options)
    }
    class SQLiteSearchStrategy {
        -sessionSearch: SessionSearch
        +search(options)
        +findByFile(filePath, options)
    }
    class HybridSearchStrategy {
        -chromaSync: ChromaSync
        -sessionStore: SessionStore
        -sessionSearch: SessionSearch
        +findByFile(filePath, options)
    }
    class SessionSearch {
        -db: Database
        +ensureFTSTables()
        +buildFilterClause()
        +searchObservations()
        +searchSessions()
        +searchUserPrompts()
        +findByFile()
    }
    class SessionStore {
        +getObservationsByIds()
        +getSessionSummariesByIds()
        +getUserPromptsByIds()
    }
    class FormattingService {
        +formatObservationSearchRow()
        +formatSearchTips()
    }
    class ChromaSync {
        +queryChroma()
    }
    class TimelineService {
        +buildTimeline()
    }

    SearchManager --> SearchOrchestrator
    SearchManager --> FormattingService
    SearchManager --> TimelineService

    SearchOrchestrator --> ChromaSearchStrategy
    SearchOrchestrator --> SQLiteSearchStrategy
    SearchOrchestrator --> HybridSearchStrategy

    ChromaSearchStrategy --> ChromaSync
    ChromaSearchStrategy --> SessionStore

    SQLiteSearchStrategy --> SessionSearch

    HybridSearchStrategy --> ChromaSync
    HybridSearchStrategy --> SessionStore
    HybridSearchStrategy --> SessionSearch

    TimelineService --> SessionStore
    TimelineService --> SessionSearch
    TimelineService --> ChromaSync
```

**Sources:** [src/services/worker/SearchManager.ts:35-50](), [src/services/worker/search/SearchOrchestrator.ts:25-40](), [src/services/worker/search/strategies/ChromaSearchStrategy.ts:17-21](), [src/services/worker/search/strategies/SQLiteSearchStrategy.ts:13-14](), [src/services/worker/search/strategies/HybridSearchStrategy.ts:14-19](), [src/services/worker/FormattingService.ts:8-125](), [src/services/sqlite/SessionSearch.ts:18-35](), [src/services/sqlite/SessionStore.ts:18-20]()

---

