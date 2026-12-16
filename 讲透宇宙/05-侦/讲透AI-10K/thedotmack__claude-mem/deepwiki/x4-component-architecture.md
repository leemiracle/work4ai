<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Component Architecture · fetched 2026-11-19 -->

# Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/ui/viewer.html](plugin/ui/viewer.html)
- [src/services/worker/PaginationHelper.ts](src/services/worker/PaginationHelper.ts)
- [src/ui/viewer-template.html](src/ui/viewer-template.html)
- [src/ui/viewer/App.tsx](src/ui/viewer/App.tsx)
- [src/ui/viewer/components/Feed.tsx](src/ui/viewer/components/Feed.tsx)
- [src/ui/viewer/components/Header.tsx](src/ui/viewer/components/Header.tsx)
- [src/ui/viewer/components/ObservationCard.tsx](src/ui/viewer/components/ObservationCard.tsx)
- [src/ui/viewer/components/PromptCard.tsx](src/ui/viewer/components/PromptCard.tsx)
- [src/ui/viewer/components/SummaryCard.tsx](src/ui/viewer/components/SummaryCard.tsx)
- [src/ui/viewer/hooks/useSSE.ts](src/ui/viewer/hooks/useSSE.ts)
- [src/ui/viewer/utils/data.ts](src/ui/viewer/utils/data.ts)

</details>



This page documents the React component structure, state management patterns, and data flow in the web viewer UI. It explains how the system bridges real-time updates with historical data browsing using a dual-source architecture.

---

## Purpose and Scope

The web viewer UI is a single-page React application that provides real-time monitoring and configuration of `claude-mem`. This document covers:

- **Component hierarchy** and responsibilities.
- **Custom hooks** for data fetching and state management.
- **Dual data source architecture** (SSE + pagination).
- **Data flow patterns** and merging strategies.
- **Infinite scroll** implementation using the Intersection Observer API.

The viewer is served by the Worker Service as a bundled application using `viewer-template.html` as the entry point [src/ui/viewer-template.html:1-20]().

---

## Component Hierarchy

The application follows a standard React component tree with a clear separation between container logic and presentational components.

```mermaid
graph TD
    App["App<br/>(src/ui/viewer/App.tsx)"]
    Header["Header<br/>(src/ui/viewer/components/Header.tsx)"]
    Feed["Feed<br/>(src/ui/viewer/components/Feed.tsx)"]
    ContextModal["ContextSettingsModal<br/>(src/ui/viewer/components/ContextSettingsModal.tsx)"]
    LogsDrawer["LogsDrawer<br/>(src/ui/viewer/components/LogsModal.tsx)"]
    Welcome["WelcomeCard<br/>(src/ui/viewer/components/WelcomeCard.tsx)"]
    
    subgraph "Header_Children" ["Header Children"]
        ThemeToggle["ThemeToggle"]
        GitHubStars["GitHubStarsButton"]
    end
    
    subgraph "Feed_Children" ["Feed Children"]
        ObsCard["ObservationCard"]
        SumCard["SummaryCard"]
        PromptCard["PromptCard"]
        ScrollTop["ScrollToTop"]
    end
    
    App --> Header
    App --> Feed
    App --> ContextModal
    App --> LogsDrawer
    App --> Welcome
    
    Header --> ThemeToggle
    Header --> GitHubStars
    
    Feed --> ObsCard
    Feed --> SumCard
    Feed --> PromptCard
    Feed --> ScrollTop
```

**Sources:** [src/ui/viewer/App.tsx:96-149](), [src/ui/viewer/components/Header.tsx:19-121](), [src/ui/viewer/components/Feed.tsx:18-97]()

---

## Data Flow Architecture

The viewer implements a dual data source pattern that merges real-time Server-Sent Events (SSE) updates with paginated historical data.

### Dual Data Source Pattern

```mermaid
sequenceDiagram
    participant Browser
    participant App["App (App.tsx)"]
    participant SSE["useSSE (hooks/useSSE.ts)"]
    participant Pagination["usePagination (hooks/usePagination.ts)"]
    participant API["Worker API (Port 37777)"]
    participant Merge["mergeAndDeduplicateByProject (utils/data.ts)"]
    
    Note over Browser,API: INITIALIZATION
    Browser->>App: Mount
    App->>SSE: Initialize EventSource
    SSE->>API: GET /api/stream
    
    App->>Pagination: Load initial items
    Pagination->>API: GET /api/data/observations?limit=50&offset=0
    API-->>Pagination: { items: [...], hasMore: true }
    Pagination-->>App: paginatedObservations
    
    Note over Browser,API: DATA MERGE
    API-->>SSE: new_observation event
    SSE-->>App: observations array updated
    App->>Merge: mergeAndDeduplicateByProject(live, paginated)
    
    App->>Feed: Pass merged data
    Feed->>Browser: Render items
```

**Sources:** [src/ui/viewer/App.tsx:23-84](), [src/ui/viewer/hooks/useSSE.ts:21-91](), [src/ui/viewer/utils/data.ts:2-12]()

### Filtering and Merging Strategy

The `App` component implements a filtering strategy where live and paginated data are filtered by project before being merged into a single stable list.

| Feature | Implementation | Source |
|-------|----------------|----------------|
| **Project Filter** | Filter items where `item.project === currentFilter` | [src/ui/viewer/App.tsx:28-30]() |
| **Deduplication** | Use `Set` of IDs to prevent duplicates between SSE and DB | [src/ui/viewer/utils/data.ts:6-11]() |
| **Project Selection** | Dropdown in Header populates from `projects` list | [src/ui/viewer/components/Header.tsx:101-108]() |

**Sources:** [src/ui/viewer/App.tsx:38-54](), [src/ui/viewer/utils/data.ts:2-12]()

---

## Component Responsibilities

### App Component (`App.tsx`)

The root component orchestrates all major UI concerns and data sources.

**Key Responsibilities:**
- Initializes custom hooks: `useSSE`, `useSettings`, `usePagination`, `useTheme` [src/ui/viewer/App.tsx:23-26]().
- Manages global UI state: `currentFilter`, `contextPreviewOpen`, `logsModalOpen` [src/ui/viewer/App.tsx:15-17]().
- Triggers data reloads when the project filter changes by clearing paginated state and calling `handleLoadMore` [src/ui/viewer/App.tsx:86-92]().

**Sources:** [src/ui/viewer/App.tsx:14-150]()

### Header Component (`Header.tsx`)

Renders the top navigation bar with controls and status indicators.

- **Spinning Favicon:** Uses `useSpinningFavicon` to provide visual feedback during background processing [src/ui/viewer/components/Header.tsx:31]().
- **Queue Depth:** Displays a bubble over the logomark if `queueDepth > 0` [src/ui/viewer/components/Header.tsx:39-44]().
- **Project Filter:** Provides a select dropdown populated with project names received via SSE `initial_load` [src/ui/viewer/components/Header.tsx:101-108]().

**Sources:** [src/ui/viewer/components/Header.tsx:19-121](), [src/ui/viewer/hooks/useSSE.ts:51-56]()

### Feed Component (`Feed.tsx`)

The main content area that renders a chronologically sorted feed of diverse item types.

- **Sorting:** Combines observations, summaries, and prompts into a single array sorted by `created_at_epoch` descending [src/ui/viewer/components/Feed.tsx:51-59]().
- **Infinite Scroll:** Implements `IntersectionObserver` on a sentinel `div` at the bottom of the feed [src/ui/viewer/components/Feed.tsx:27-49]().
- **Threshold:** Uses `UI.LOAD_MORE_THRESHOLD` to determine when to trigger `onLoadMore` [src/ui/viewer/components/Feed.tsx:38]().

**Sources:** [src/ui/viewer/components/Feed.tsx:18-97]()

---

## Card Components

### ObservationCard (`ObservationCard.tsx`)
Displays an observation with toggleable views for "facts" and "narrative" [src/ui/viewer/components/ObservationCard.tsx:58-91]().
- **Path Stripping:** Shortens absolute file paths using `stripProjectRoot` to keep the UI clean [src/ui/viewer/components/ObservationCard.tsx:9-26]().
- **Metadata:** Displays ID, timestamp, source (e.g., `claude`), and associated concepts/files [src/ui/viewer/components/ObservationCard.tsx:117-145]().

### SummaryCard (`SummaryCard.tsx`)
Renders session summaries with distinct sections for `investigated`, `learned`, `completed`, and `next_steps` [src/ui/viewer/components/SummaryCard.tsx:12-17]().
- **Animation:** Staggers the entrance of sections using `animationDelay` [src/ui/viewer/components/SummaryCard.tsx:39]().

### PromptCard (`PromptCard.tsx`)
Renders the raw text of user prompts captured by the lifecycle hooks [src/ui/viewer/components/PromptCard.tsx:13-29]().

**Sources:** [src/ui/viewer/components/ObservationCard.tsx:28-148](), [src/ui/viewer/components/SummaryCard.tsx:9-65](), [src/ui/viewer/components/PromptCard.tsx:9-31]()

---

## Data Retrieval & Configuration

### useSSE Hook (`useSSE.ts`)

Manages the real-time event stream from the worker via the `API_ENDPOINTS.STREAM` endpoint [src/ui/viewer/hooks/useSSE.ts:26]().

- **Event Handling:** Processes `initial_load`, `new_observation`, `new_summary`, `new_prompt`, and `processing_status` events [src/ui/viewer/hooks/useSSE.ts:50-89]().
- **Reconnection Logic:** Implements a delay for reconnections using `TIMING.SSE_RECONNECT_DELAY_MS` if the stream is interrupted [src/ui/viewer/hooks/useSSE.ts:40-45]().

**Sources:** [src/ui/viewer/hooks/useSSE.ts:6-113]()

### Pagination Backend (`PaginationHelper.ts`)

While the UI manages the view, the `PaginationHelper` in the worker service provides the underlying data using SQL queries that support offsets and project-based filtering.

- **Observations:** Fetches from the `observations` table, stripping project paths from file lists [src/services/worker/PaginationHelper.ts:55-112]().
- **Summaries:** Joins `session_summaries` with `sdk_sessions` to retrieve platform source and project context [src/services/worker/PaginationHelper.ts:114-166]().
- **Prompts:** Retrieves user prompts while applying a deduplication window defined by `USER_PROMPT_DEDUPE_WINDOW_MS` [src/services/worker/PaginationHelper.ts:168-233]().

**Sources:** [src/services/worker/PaginationHelper.ts:9-233]()

### Infinite Scroll Implementation

The `Feed` component utilizes the `IntersectionObserver` API to detect when the user has scrolled to the bottom of the list [src/ui/viewer/components/Feed.tsx:31-41](). When the sentinel element enters the viewport, it triggers the `onLoadMore` callback provided by the `usePagination` hook in the `App` component [src/ui/viewer/App.tsx:64-84]().

**Sources:** [src/ui/viewer/components/Feed.tsx:27-49](), [src/ui/viewer/App.tsx:64-84]()

---

