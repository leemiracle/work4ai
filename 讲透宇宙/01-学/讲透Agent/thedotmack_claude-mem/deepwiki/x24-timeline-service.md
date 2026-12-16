<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Timeline Service · fetched 2026-11-13 -->

# Timeline Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/skills/mem-search/SKILL.md](plugin/skills/mem-search/SKILL.md)
- [src/servers/mcp-server.ts](src/servers/mcp-server.ts)
- [src/services/context-generator.ts](src/services/context-generator.ts)
- [src/services/worker/FormattingService.ts](src/services/worker/FormattingService.ts)
- [src/services/worker/SearchManager.ts](src/services/worker/SearchManager.ts)
- [src/services/worker/TimelineService.ts](src/services/worker/TimelineService.ts)
- [src/services/worker/http/routes/CloudSyncRoutes.ts](src/services/worker/http/routes/CloudSyncRoutes.ts)
- [src/services/worker/http/routes/MemoryRoutes.ts](src/services/worker/http/routes/MemoryRoutes.ts)
- [tests/context/formatters/agent-formatter.test.ts](tests/context/formatters/agent-formatter.test.ts)
- [tests/hooks/server-client.test.ts](tests/hooks/server-client.test.ts)
- [tests/sqlite/session-store-empty-title.test.ts](tests/sqlite/session-store-empty-title.test.ts)
- [tests/worker/SearchManager.timeline-anchor.test.ts](tests/worker/SearchManager.timeline-anchor.test.ts)
- [tests/worker/http/routes/cloud-sync-routes.test.ts](tests/worker/http/routes/cloud-sync-routes.test.ts)
- [tests/worker/http/routes/data-routes-coercion.test.ts](tests/worker/http/routes/data-routes-coercion.test.ts)
- [tests/worker/http/routes/memory-routes.test.ts](tests/worker/http/routes/memory-routes.test.ts)

</details>



The `TimelineService` provides chronological context construction around anchor points in the observation history. It combines observations, session summaries, and user prompts into a unified timeline, filters by configurable depth windows, and supports the chronological context construction used by the AI agent to understand past workflows.

For search strategy orchestration and result ranking, see [Search Strategies and 3-Layer Workflow](3.5.1). For context injection and MEMORY.md generation, see [Context Generation](3.7).

---

## Core Concepts

The `TimelineService` operates on three key abstractions:

### Timeline Items

A `TimelineItem` is a unified wrapper around the three primary document types stored in SQLite:

| Property | Type | Description |
|----------|------|-------------|
| `type` | `'observation' \| 'session' \| 'prompt'` | Document type discriminator [src/services/worker/TimelineService.ts:5]() |
| `data` | `ObservationSearchResult \| SessionSummarySearchResult \| UserPromptSearchResult` | Underlying record data [src/services/worker/TimelineService.ts:6]() |
| `epoch` | `number` | Creation timestamp (milliseconds since epoch) for chronological sorting [src/services/worker/TimelineService.ts:7]() |

**Sources:** [src/services/worker/TimelineService.ts:4-8]()

### Anchors

An **anchor** is a reference point around which to construct timeline context. In the `SearchManager` implementation, anchors are resolved as follows:

- **Observation ID** (number): Direct reference to an observation record [src/services/worker/TimelineService.ts:22]().
- **Session ID** (string): Session summary identifier prefixed with 'S' (e.g., `"S123"`) [src/services/worker/TimelineService.ts:23-25]().
- **Timestamp fallback**: If no specific ID is found, the service can find the nearest item based on an `anchorEpoch` [src/services/worker/TimelineService.ts:27-28]().

The anchor determines the center of the timeline window. Items before and after are filtered by depth parameters. The `SearchManager` handles the parsing of anchor IDs, including coercing string representations of numeric IDs and `S<id>` session IDs [tests/worker/SearchManager.timeline-anchor.test.ts:147-179]().

### Depth Windows

Depth parameters control how many records to include around an anchor:

- **`depth_before`**: Number of timeline items to include *before* the anchor [src/services/worker/TimelineService.ts:15]().
- **`depth_after`**: Number of timeline items to include *after* the anchor [src/services/worker/TimelineService.ts:16]().

Example: With `depth_before=5` and `depth_after=5`, the timeline shows 5 items preceding the anchor, the anchor itself, and 5 items following it (total: 11 items) [plugin/skills/mem-search/SKILL.md:113]().

---

## Timeline Generation Logic

The `TimelineService` is utilized by the `SearchManager` to provide the "Layer 2" workflow described in the `SKILL.md` documentation [plugin/skills/mem-search/SKILL.md:51-65]().

### Depth Filtering Logic

The `filterByDepth` method implements the windowing logic [src/services/worker/TimelineService.ts:11-36]():

1.  **Index Resolution**: It finds the `anchorIndex` in the provided array of `TimelineItem` objects by matching the `anchorId` or finding the closest `epoch` [src/services/worker/TimelineService.ts:20-29]().
2.  **Slicing**: It calculates the `startIndex` (clamped to 0) and `endIndex` (clamped to array length) based on the requested depths [src/services/worker/TimelineService.ts:33-34]().
3.  **Extraction**: Returns a slice of the items representing the chronological window [src/services/worker/TimelineService.ts:35]().

### Rendering and Formatting

While `TimelineService` handles the filtering, the `SearchManager` performs the final rendering into Markdown via its private `renderTimeline` method [src/services/worker/SearchManager.ts:143-147]():

-   **Grouping**: Items are grouped by date using `formatDate` [src/services/worker/SearchManager.ts:150-157]().
-   **Interleaving**: Observations, Sessions (`🎯`), and Prompts (`💬`) are interleaved chronologically [src/services/worker/SearchManager.ts:173-195]().
-   **Anchor Marking**: The specific anchor item is highlighted with an `<- **ANCHOR**` marker [src/services/worker/SearchManager.ts:189]().

---

## System Architecture Bridge

The following diagram bridges the Natural Language requests from the AI Agent to the specific code entities in the Timeline system.

```mermaid
graph LR
    subgraph "Natural Language Space (AI Agent)"
        PromptNL["'What happened before we fixed the auth bug?'"]
        ToolCallNL["timeline(anchor=11131, depth_before=5)"]
    end

    subgraph "Code Entity Space (claude-mem)"
        SM[SearchManager.ts]
        TS[TimelineService.ts]
        SS[SessionSearch.ts]
        FS[FormattingService.ts]
        DB[(SQLite: observations, sessions, user_prompts)]
        MCP[mcp-server.ts]
    end

    PromptNL --> ToolCallNL
    ToolCallNL --> MCP: "MCP Tool Call: timeline"
    MCP --> SM: "SM.timeline() call"
    SM -- "getObservationsByEpochRange" --> SS
    SM -- "getSessionsByEpochRange" --> SS
    SM -- "getUserPromptsByEpochRange" --> SS
    SS -- "query DB" --> DB
    DB -- "rows" --> SS
    SS -- "results" --> SM
    SM -- "filterByDepth(TimelineItem[])" --> TS
    TS -- "filtered items" --> SM
    SM -- "renderTimeline(filteredItems)" --> SM
    SM -- "formatObservationSearchRow" --> FS
    SM -- "formatSessionSearchRow" --> FS
    SM -- "formatUserPromptSearchRow" --> FS
    FS -- "markdown row" --> SM
    SM -- "formatted timeline string" --> MCP
    MCP -- "response" --> ToolCallNL
```
Sources: [src/services/worker/SearchManager.ts:35-50](), [src/services/worker/TimelineService.ts:10-37](), [src/services/worker/FormattingService.ts:81-94](), [plugin/skills/mem-search/SKILL.md:51-73](), [src/servers/mcp-server.ts:11-42]()

---

## Data Structures

### TimelineItem Interface

Unified representation used throughout the service [src/services/worker/TimelineService.ts:4-8]():

```typescript
export interface TimelineItem {
  type: 'observation' | 'session' | 'prompt';
  data: ObservationSearchResult | SessionSummarySearchResult | UserPromptSearchResult;
  epoch: number;
}
```

### Formatting Rows

The `FormattingService` provides specialized row formatting for the timeline tables [src/services/worker/FormattingService.ts:81-124]():

| Method | Target Type | Icon |
|--------|-------------|------|
| `formatObservationSearchRow` | `ObservationSearchResult` | Dynamic (based on mode) [src/services/worker/FormattingService.ts:84]() |
| `formatSessionSearchRow` | `SessionSummarySearchResult` | `🎯` [src/services/worker/FormattingService.ts:99]() |
| `formatUserPromptSearchRow` | `UserPromptSearchResult` | `💬` [src/services/worker/FormattingService.ts:113]() |

---

## Timeline API Flow

The `TimelineService` logic is triggered via the `SearchManager` after a semantic or keyword search identifies an anchor.

```mermaid
sequenceDiagram
    participant Client as MCP Client / HTTP
    participant SM as SearchManager
    participant SS as SessionSearch
    participant TS as TimelineService
    participant FS as FormattingService
    
    Client->>SM: timeline(query, anchor, depth_before, depth_after, project)
    
    alt Anchor provided (ID or S<ID>)
        SM->>TS: resolveAnchor(anchor, project)
        TS-->>SM: anchorId, anchorEpoch
    else Query provided
        SM->>SM: searchChromaForTimeline(query, project)
        SM->>SS: getObservationsByIds(chroma_ids)
        SS-->>SM: ObservationSearchResult[]
        SM->>TS: resolveAnchorFromQuery(observations)
        TS-->>SM: anchorId, anchorEpoch
    end
    
    SM->>SS: getObservationsByEpochRange(anchorEpoch, depth_before, depth_after, project)
    SS-->>SM: ObservationSearchResult[]
    
    SM->>SS: getSessionsByEpochRange(anchorEpoch, depth_before, depth_after, project)
    SS-->>SM: SessionSummarySearchResult[]
    
    SM->>SS: getUserPromptsByEpochRange(anchorEpoch, depth_before, depth_after, project)
    SS-->>SM: UserPromptSearchResult[]
    
    SM->>TS: buildTimelineItems(observations, sessions, prompts)
    TS-->>SM: Unfiltered TimelineItem[]
    
    SM->>TS: filterByDepth(items, anchorId, depth_before, depth_after)
    TS-->>SM: Filtered TimelineItem[]
    
    SM->>SM: renderTimeline(filteredItems, anchorId, cwd)
    SM->>FS: formatObservationSearchRow(obs)
    SM->>FS: formatSessionSearchRow(session)
    SM->>FS: formatUserPromptSearchRow(prompt)
    FS-->>SM: markdown row
    
    SM-->>Client: formatted timeline markdown
```
Sources: [src/services/worker/SearchManager.ts:130-195](), [src/services/worker/TimelineService.ts:11-36](), [src/services/worker/FormattingService.ts:81-124](), [tests/worker/SearchManager.timeline-anchor.test.ts:130-202]()

---

## Token Economics

The `TimelineService` facilitates the 3-Layer Workflow by providing low-token-density context. This ensures the agent only fetches high-density full details (`get_observations`) for relevant IDs [plugin/skills/mem-search/SKILL.md:18-21]().

| Feature | Tokens (Estimate) | Source |
|---------|-------------------|--------|
| Timeline/Search Row | ~50-100 tokens | [plugin/skills/mem-search/SKILL.md:30]() |
| Full Observation | ~500-1000 tokens | [plugin/skills/mem-search/SKILL.md:94]() |
| Token Estimation | `Math.ceil(size / 4)` | [src/services/worker/FormattingService.ts:35]() |

**Sources:** [src/services/worker/FormattingService.ts:30-36](), [plugin/skills/mem-search/SKILL.md:122-128]()

---

