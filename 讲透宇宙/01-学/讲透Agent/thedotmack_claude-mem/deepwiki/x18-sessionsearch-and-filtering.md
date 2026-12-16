<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page SessionSearch and Filtering · fetched 2026-11-13 -->

# SessionSearch and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/handlers/file-context-dedupe.ts](src/cli/handlers/file-context-dedupe.ts)
- [src/cli/handlers/file-context.ts](src/cli/handlers/file-context.ts)
- [src/cli/types.ts](src/cli/types.ts)
- [src/services/sqlite/SessionSearch.ts](src/services/sqlite/SessionSearch.ts)
- [src/services/sqlite/observations/get.ts](src/services/sqlite/observations/get.ts)
- [src/services/sqlite/types.ts](src/services/sqlite/types.ts)
- [src/services/worker/http/routes/DataRoutes.ts](src/services/worker/http/routes/DataRoutes.ts)
- [tests/hooks/file-context.test.ts](tests/hooks/file-context.test.ts)

</details>



The `SessionSearch` class provides structured filtering capabilities for querying observations, session summaries, and user prompts directly from SQLite. While semantic search is primarily handled by ChromaDB, `SessionSearch` is responsible for precise metadata filtering using SQL `WHERE` clauses, including date ranges, observation types, concepts, and file paths.

In the modular search architecture, `SessionSearch` is utilized by the `SearchOrchestrator` for filter-only queries and as a hydration/filtering layer for semantic results.

**Sources:** [src/services/sqlite/SessionSearch.ts:18-22]()

---

## Search Orchestration and Strategy Selection

The `SearchManager` delegates search operations to a `SearchOrchestrator`, which selects the appropriate strategy based on the query parameters. The system follows a **3-Layer Workflow** (Search -> Timeline -> Fetch) defined in the `mem-search` skill to optimize token usage and context relevance.

Title: Search Strategy Selection Logic in SearchManager
```mermaid
graph TD
    ["mcp-server:callWorker"] -- "/api/search" --> ["SearchManager:search"]
    ["SearchManager:search"] --> ["SearchOrchestrator:search"]
    ["SearchOrchestrator:search"] --> PathDecision{"Has query text?"}
    
    PathDecision -- "No (Filter-only)" --> ["SQLiteSearchStrategy:search"]
    PathDecision -- "Yes (Semantic)" --> ChromaCheck{"ChromaSync available?"}
    
    ChromaCheck -- "No" --> ["SQLiteSearchStrategy:search"]
    ChromaCheck -- "Yes" --> ["ChromaSearchStrategy:search"]
    
    ["ChromaSearchStrategy:search"] --> ["ChromaSync:queryChroma"]
    ["ChromaSync:queryChroma"] -- "IDs" --> ["SessionStore:getObservationsByIds"]
```

**Sources:** [src/services/worker/http/routes/DataRoutes.ts:101-103](), [src/services/worker/SearchManager.ts:35-50](), [plugin/skills/mem-search/SKILL.md:18-21](), [src/servers/mcp-server.ts:71-119]()

---

## Filter-Only Query Architecture

When no query text is provided, the system bypasses vector search and uses direct SQLite filtering. This path enables precise temporal and structural filtering via `SessionSearch`.

### Implementation Details

| Filter Type | SQL Technique | Implementation Reference |
|-------------|---------------|-------------------------|
| **Project** | Equality match | `o.project = ?` [src/services/sqlite/SessionSearch.ts:161-164]() |
| **Platform Source** | COALESCE subquery | `COALESCE(NULLIF((SELECT s2.platform_source...), ''), 'claude')` [src/services/sqlite/SessionSearch.ts:172-177]() |
| **Type** | Single or IN clause | `o.type IN (?, ?, ...)` [src/services/sqlite/SessionSearch.ts:179-188]() |
| **Date Range** | Epoch comparison | `o.created_at_epoch >= ?` [src/services/sqlite/SessionSearch.ts:190-202]() |
| **Concepts** | JSON array search | `json_each(o.concepts)` [src/services/sqlite/SessionSearch.ts:204-215]() |

### Concept and File Filtering
Concept filtering utilizes SQLite's JSON support. The `buildFilterClause` method generates `EXISTS` subqueries that iterate through the `json_each` of the `concepts` column to find matches. File filtering similarly checks `files_read` and `files_modified` JSON arrays by iterating through `json_each` [src/services/sqlite/SessionSearch.ts:217-233]().

**Sources:** [src/services/sqlite/SessionSearch.ts:154-215](), [src/services/sqlite/SessionSearch.ts:217-233]()

---

## Semantic Search with ChromaDB

The `SearchManager` facilitates semantic queries by interfacing with `ChromaSync`. It applies a recency window to ensure results are relevant to the current project context and timeframe.

Title: Semantic Search Data Flow in SearchManager
```mermaid
graph TB
    ["SearchManager:search"] --> ["SearchManager:hybridSemanticHydrate"]
    ["SearchManager:hybridSemanticHydrate"] --> ["SearchManager:buildDocTypeWhereFilter"]
    ["SearchManager:buildDocTypeWhereFilter"] -- "doc_type & project" --> ["ChromaSync:queryChroma"]
    ["ChromaSync:queryChroma"] -- "Vector Match" --> ["SearchManager:hybridSemanticHydrate"]
    ["SearchManager:hybridSemanticHydrate"] -- "90-day Filter" --> ["SessionStore:getObservationsByIds"]
    ["SessionStore:getObservationsByIds"] -- "Hydrated Rows" --> ["ResultFormatter:format"]
```

**Recency Filtering:** Results from Chroma are filtered against `SEARCH_CONSTANTS.RECENCY_WINDOW_MS` (90 days) before being hydrated from SQLite. This ensures the agent doesn't retrieve stale architectural decisions or bug reports.

**Sources:** [src/services/worker/SearchManager.ts:103-128](), [src/services/worker/SearchManager.ts:80-95](), [src/services/worker/search/index.ts:8]()

---

## File-Based Context Injection

The `fileContextHandler` is an `EventHandler` [src/cli/types.ts:54]() responsible for injecting a timeline of prior observations related to specific files into the agent's context. This is primarily triggered by `PreToolUse` hooks when the agent is about to read a file.

Title: File Context Injection Flow
```mermaid
graph TD
    A[PreToolUse Hook] --> B{fileContextHandler:execute};
    B --> C{Is subagent or project excluded?};
    C -- Yes --> D[Return {continue: true, suppressOutput: true}];
    C -- No --> E{Extract filePaths from toolInput};
    E --> F{buildFileContextTimeline for each path};
    F --> G{deduplicateObservations};
    G --> H{formatFileTimeline};
    H --> I[Return {hookSpecificOutput: {additionalContext: timeline}}];
```

The `fileContextHandler` [src/cli/handlers/file-context.ts:140-178]() performs the following steps:
1.  **Subagent Check**: Skips injection if an `agentId` is present in the `NormalizedHookInput` [src/cli/handlers/file-context.ts:141-149](), preventing redundant context for subagents.
2.  **Path Extraction**: Retrieves `filePaths` from `toolInput` [src/cli/handlers/file-context.ts:151-156]().
3.  **Project Tracking Check**: Verifies if the current working directory (`cwd`) is tracked [src/cli/handlers/file-context.ts:161-164]().
4.  **Timeline Building**: For each candidate file path, it calls `buildFileContextTimeline` [src/cli/handlers/file-context.ts:167-168](). This function fetches relevant observations using the `/api/observations/by-file` endpoint [src/cli/handlers/file-context.ts:200-201]() and then deduplicates and formats them.
5.  **Deduplication**: `deduplicateObservations` [src/cli/handlers/file-context.ts:55-88]() scores observations based on specificity (e.g., if the file was modified, or if few files were involved) and returns a limited set.
6.  **Formatting**: `formatFileTimeline` [src/cli/handlers/file-context.ts:90-138]() structures the observations into a human-readable timeline, grouped by day, including observation IDs, types, and titles.
7.  **Context Injection**: The formatted timeline is returned as `additionalContext` in the `HookResult` [src/cli/types.ts:35-40]().

### File Context Deduplication

To prevent redundant context injection for the same file within a session, a deduplication mechanism is employed using the `file_context_injections` table in the SQLite database.

Title: File Context Injection Deduplication
```mermaid
graph TD
    A[fileContextHandler wants to inject context for (session, file)] --> B{claimFileContextInjection};
    B --> C[openGateDb];
    C -- Success --> D{pruneExpiredRows};
    D --> E{Attempt INSERT/UPDATE on file_context_injections};
    E -- ON CONFLICT (session_id, file_path) DO UPDATE --> F{Check if excluded.observation_epoch > existing.observation_epoch};
    F -- Yes (Newer observation) --> G[Claim successful: Inject context];
    F -- No (Stale or same observation) --> H[Claim failed: Skip injection];
    C -- Failure (DB unavailable) --> G;
    E -- Error --> G;
```

The `claimFileContextInjection` function [src/cli/handlers/file-context-dedupe.ts:140-159]() manages this gate:
*   It opens a dedicated SQLite database handle for the gate [src/cli/handlers/file-context-dedupe.ts:90-120]().
*   It prunes expired rows from the `file_context_injections` table to prevent unbounded growth [src/cli/handlers/file-context-dedupe.ts:122-125]().
*   It attempts an `INSERT` or `UPDATE` operation on the `file_context_injections` table [src/cli/handlers/file-context-dedupe.ts:49-58]().
    *   If the (session, file) pair is new, it's inserted, and the claim succeeds.
    *   If the pair exists, it's updated only if the `newestObservationEpoch` is greater than the stored `observation_epoch`. This ensures context is only re-injected if new relevant observations have occurred.
*   If the database is unavailable or an error occurs, the claim "fails open," meaning injection proceeds without deduplication, ensuring the agent always receives context, even if it's occasionally redundant [src/cli/handlers/file-context-dedupe.ts:107-115]().

**Sources:** [src/cli/handlers/file-context.ts:140-178](), [src/cli/handlers/file-context.ts:55-88](), [src/cli/handlers/file-context.ts:90-138](), [src/cli/handlers/file-context-dedupe.ts:1-159](), [src/cli/handlers/file-context-dedupe.ts:49-58](), [src/cli/handlers/file-context-dedupe.ts:90-120](), [src/cli/handlers/file-context-dedupe.ts:122-125](), [src/cli/handlers/file-context-dedupe.ts:140-159](), [src/cli/types.ts:35-40](), [src/cli/types.ts:54](), [src/services/sqlite/observations/get.ts:7-11]()

---

## Timeline and Context Generation

The `TimelineService` builds a chronological view around a specific "anchor" (an observation or session ID). This provides the "Layer 2" context in the 3-layer workflow, allowing the agent to see what happened immediately before and after a specific event.

### Timeline Builder Logic
1.  **Locate Anchor:** Finds the `anchorId` in the provided `TimelineItem[]`. It supports numeric IDs for observations and "S{id}" strings for sessions [src/services/worker/TimelineService.ts:21-29]().
2.  **Apply Depth:** Slices the array based on `depth_before` and `depth_after` parameters [src/services/worker/TimelineService.ts:33-35]().
3.  **Rendering:** The `SearchManager` renders these items into grouped Markdown tables, using `formatDate` for day headers and interleaving session summaries [src/services/worker/SearchManager.ts:143-192]().

**Sources:** [src/services/worker/TimelineService.ts:10-37](), [src/services/worker/SearchManager.ts:143-192](), [plugin/skills/mem-search/SKILL.md:51-65]()

---

## Formatting and Token Estimation

The `FormattingService` prepares search results for AI consumption, prioritizing token efficiency. It estimates "Read Tokens" based on a character-to-token ratio (approx. 4 chars/token) to help the agent decide which observations are worth fetching in full.

| Component | Format | Token Efficiency |
|-----------|--------|------------------|
| **Index Row** | `| #ID | Time | T | Title | ~Tokens |` | ~50-100 tokens |
| **Full Observation** | Narrative, Facts, Concepts, Files | ~500-1000 tokens |

The `formatObservationSearchRow` and `formatObservationIndex` methods calculate these estimates by summing the lengths of the title, subtitle, narrative, and facts [src/services/worker/FormattingService.ts:30-49]().

**Sources:** [src/services/worker/FormattingService.ts:8-49](), [src/services/worker/FormattingService.ts:81-94](), [plugin/skills/mem-search/SKILL.md:122-128]()

---

## Legacy FTS5 Support

`SessionSearch` maintains FTS5 virtual tables for backward compatibility and as a fallback for text search when ChromaDB is unavailable.

### Trigger Synchronization
Triggers ensure that the `observations_fts` and `session_summaries_fts` tables stay in sync with the primary tables.

| Trigger Name | Event | Action |
|--------------|-------|--------|
| `observations_ai` | AFTER INSERT | Inserts content into `observations_fts` [src/services/sqlite/SessionSearch.ts:97-100]() |
| `observations_ad` | AFTER DELETE | Removes content from `observations_fts` [src/services/sqlite/SessionSearch.ts:102-105]() |
| `observations_au` | AFTER UPDATE | Deletes old and inserts new content in `observations_fts` [src/services/sqlite/SessionSearch.ts:107-112]() |

The `ensureFTSTables` method checks for FTS5 availability at runtime and skips creation if the platform's SQLite build does not support it [src/services/sqlite/SessionSearch.ts:41-63]().

**Sources:** [src/services/sqlite/SessionSearch.ts:41-63](), [src/services/sqlite/SessionSearch.ts:76-152]()

---

