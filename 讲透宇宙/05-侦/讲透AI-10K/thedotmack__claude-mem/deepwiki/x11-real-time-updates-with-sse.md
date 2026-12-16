<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Real-time Updates with SSE · fetched 2026-11-19 -->

# Real-time Updates with SSE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/ui/viewer.html](plugin/ui/viewer.html)
- [src/services/worker/PaginationHelper.ts](src/services/worker/PaginationHelper.ts)
- [src/services/worker/events/SessionEventBroadcaster.ts](src/services/worker/events/SessionEventBroadcaster.ts)
- [src/services/worker/session/SessionCompletionHandler.ts](src/services/worker/session/SessionCompletionHandler.ts)
- [src/ui/viewer-template.html](src/ui/viewer-template.html)
- [src/ui/viewer/App.tsx](src/ui/viewer/App.tsx)
- [src/ui/viewer/components/Feed.tsx](src/ui/viewer/components/Feed.tsx)
- [src/ui/viewer/components/Header.tsx](src/ui/viewer/components/Header.tsx)
- [src/ui/viewer/components/ObservationCard.tsx](src/ui/viewer/components/ObservationCard.tsx)
- [src/ui/viewer/components/PromptCard.tsx](src/ui/viewer/components/PromptCard.tsx)
- [src/ui/viewer/components/SummaryCard.tsx](src/ui/viewer/components/SummaryCard.tsx)
- [src/ui/viewer/hooks/useSSE.ts](src/ui/viewer/hooks/useSSE.ts)
- [src/ui/viewer/utils/data.ts](src/ui/viewer/utils/data.ts)
- [tests/services/sqlite/session-store-mark-completed.test.ts](tests/services/sqlite/session-store-mark-completed.test.ts)

</details>



**Purpose**: This page documents the Server-Sent Events (SSE) implementation that provides real-time updates to the claude-mem web viewer, enabling live observation feeds, processing status indicators, and automatic UI synchronization without polling.

**Scope**: Covers the SSE stream architecture, event types, connection management, auto-reconnection logic, and integration with the React frontend. For the web viewer component architecture, see [3.8.1](). For the HTTP API routes that serve the SSE endpoint, see [3.2.1]().

## Architecture Overview

The SSE system provides unidirectional real-time communication from the `WorkerService` to connected web viewers, broadcasting new observations, summaries, user prompts, and processing status updates as they occur.

**SSE System — Code Entity Map**

```mermaid
graph TD
    subgraph "Worker Service"
        W[("WorkerService")]
        SSEB[("SSEBroadcaster")]
        SEB[("SessionEventBroadcaster")]
        DBM[("DatabaseManager")]
        PH[("PaginationHelper")]
    end

    subgraph "HTTP Layer"
        SRV[("Server")]
        STREAM_ENDPOINT["GET /api/stream"]
        PAGINATION_ENDPOINTS["GET /api/observations, /api/summaries, /api/prompts"]
    end

    subgraph "React UI"
        APP[("App.tsx")]
        USE_SSE[("useSSE() hook")]
        USE_PAGINATION[("usePagination() hook")]
        HEADER[("Header component")]
        FEED[("Feed component")]
        OBS_CARD[("ObservationCard")]
        SUM_CARD[("SummaryCard")]
        PROMPT_CARD[("PromptCard")]
    end

    subgraph "Browser"
        ES[("EventSource (Web API)")]
    end

    W -- "initializes" --> SSEB
    W -- "initializes" --> SEB
    W -- "initializes" --> DBM
    W -- "initializes" --> PH

    SEB -- "broadcasts events" --> SSEB
    SSEB -- "sends events to" --> STREAM_ENDPOINT
    STREAM_ENDPOINT -- "streams data" --> ES

    ES -- "receives events" --> USE_SSE
    USE_SSE -- "updates state" --> APP

    APP -- "fetches historical data via" --> USE_PAGINATION
    USE_PAGINATION -- "requests data from" --> PAGINATION_ENDPOINTS
    PAGINATION_ENDPOINTS -- "queries via" --> DBM
    DBM -- "retrieves data using" --> PH

    APP -- "passes live/paginated data" --> FEED
    APP -- "passes processing status" --> HEADER

    FEED -- "renders" --> OBS_CARD
    FEED -- "renders" --> SUM_CARD
    FEED -- "renders" --> PROMPT_CARD

    HEADER -- "displays status" --> W
```

**Sources**: [src/ui/viewer/App.tsx:23-26](), [src/ui/viewer/hooks/useSSE.ts:6-13](), [src/ui/viewer/hooks/useSSE.ts:26-27](), [src/services/worker/events/SessionEventBroadcaster.ts:6-9](), [src/services/worker/PaginationHelper.ts:9-12]()

---

## Event Types

The SSE stream sends several distinct event types that allow the UI to react to backend activities. These are handled in the frontend by the `useSSE` hook.

| Event Type | Purpose | `useSSE` Handler Action |
|------------|---------|-------------------------|
| `initial_load` | Syncs existing state on connect | Populates `projects` list [src/ui/viewer/hooks/useSSE.ts:51-56]() |
| `new_observation` | Live observation capture | Prepend to `observations` state and update projects [src/ui/viewer/hooks/useSSE.ts:58-64]() |
| `new_summary` | Session completion summary | Prepend to `summaries` state and update projects [src/ui/viewer/hooks/useSSE.ts:66-72]() |
| `new_prompt` | User input tracking | Prepend to `prompts` state and update projects [src/ui/viewer/hooks/useSSE.ts:74-80]() |
| `processing_status` | Queue activity updates | Updates `isProcessing` and `queueDepth` [src/ui/viewer/hooks/useSSE.ts:82-88]() |

**Data Structures**:
- **StreamEvent**: A type containing the payload for the SSE stream, including optional fields for `observation`, `summary`, and `prompt` [src/ui/viewer/hooks/useSSE.ts:48-50]().
- **Status Updates**: Includes the current `queueDepth`, visually represented as a bubble over the logo in the UI [src/ui/viewer/components/Header.tsx:38-42]().

**Sources**: [src/ui/viewer/hooks/useSSE.ts:50-90](), [src/ui/viewer/components/Header.tsx:38-42]()

---

## Client-Side Implementation

### useSSE Hook

The `useSSE()` hook ([src/ui/viewer/hooks/useSSE.ts:6]()) encapsulates the browser's `EventSource` lifecycle. It maintains the connection to the worker service and updates local React state when messages arrive.

**State values returned** to `App.tsx`:
- `observations`, `summaries`, `prompts`: Live data arrays [src/ui/viewer/hooks/useSSE.ts:106-108]().
- `projects`: List of active projects discovered via stream [src/ui/viewer/hooks/useSSE.ts:109]().
- `isProcessing`, `queueDepth`: Status indicators that drive UI animations [src/ui/viewer/hooks/useSSE.ts:110-111]().

**Reconnection Logic**:
The hook implements an automatic reconnection strategy. If the connection fails (`onerror`), it closes the existing source and waits for `TIMING.SSE_RECONNECT_DELAY_MS` before attempting to reconnect [src/ui/viewer/hooks/useSSE.ts:36-45]().

**Sources**: [src/ui/viewer/hooks/useSSE.ts:1-113](), [src/ui/viewer/App.tsx:23]()

---

### Data Merging Strategy

The `App` component merges real-time SSE data with paginated historical data fetched from the SQLite database.

**Deduplication Logic**:
The utility `mergeAndDeduplicateByProject` combines `live` (SSE) and `paginated` (API) arrays [src/ui/viewer/utils/data.ts:2-12](). It uses a `Set` of IDs to ensure that an item received via SSE that is also returned by a subsequent pagination call is only rendered once [src/ui/viewer/utils/data.ts:6-11]().

**Implementation in App.tsx**:
```typescript
const allObservations = useMemo(() => {
  const live = observations.filter(matchesSelection);
  const paginated = paginatedObservations.filter(matchesSelection);
  return mergeAndDeduplicateByProject(live, paginated);
}, [observations, paginatedObservations, matchesSelection]);
```
[src/ui/viewer/App.tsx:38-42]()

**Sources**: [src/ui/viewer/App.tsx:38-54](), [src/ui/viewer/utils/data.ts:2-12]()

---

## Connection Management

### Connection Lifecycle and UI Feedback

The connection status and processing state are visually represented in the `Header` component [src/ui/viewer/components/Header.tsx:19-29]().

1.  **Active Processing**: When `isProcessing` is true, the `logomark` image receives the `spinning` CSS class [src/ui/viewer/components/Header.tsx:37]().
2.  **Queue Depth**: If `queueDepth > 0`, a `queue-bubble` is rendered over the logo to show how many items are pending in the worker queue [src/ui/viewer/components/Header.tsx:38-42]().
3.  **Favicon Animation**: The `useSpinningFavicon` hook is triggered by the `isProcessing` state to provide a visual cue in the browser tab [src/ui/viewer/components/Header.tsx:30]().

**Sources**: [src/ui/viewer/components/Header.tsx:30-45](), [src/ui/viewer/App.tsx:96-109]()

---

### Feed Integration

The `Feed` component receives the merged items and sorts them by `created_at_epoch` descending [src/ui/viewer/components/Feed.tsx:51-59]().

**Intersection Observer for Infinite Scroll**:
To handle the transition from live SSE data to historical data, the `Feed` uses an `IntersectionObserver` on a `loadMoreRef` element [src/ui/viewer/components/Feed.tsx:27-49](). When the user scrolls to the bottom, `onLoadMore` is triggered to fetch the next page of results, which are then merged with the live SSE buffer in the `App` component [src/ui/viewer/App.tsx:64-84]().

**Sources**: [src/ui/viewer/components/Feed.tsx:18-59](), [src/ui/viewer/App.tsx:64-84](), [src/ui/viewer/App.tsx:26]()

---

