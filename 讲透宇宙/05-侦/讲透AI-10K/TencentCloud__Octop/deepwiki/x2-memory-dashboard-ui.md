<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/Octop · extra page Memory Dashboard UI · fetched 2026-11-19 -->

# Memory Dashboard UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/pages/Agent/Memory/JournalList.test.tsx](dashboard/src/pages/Agent/Memory/JournalList.test.tsx)
- [dashboard/src/pages/Agent/Memory/Overview.module.less](dashboard/src/pages/Agent/Memory/Overview.module.less)
- [dashboard/src/pages/Agent/Memory/RawEventsList.test.tsx](dashboard/src/pages/Agent/Memory/RawEventsList.test.tsx)
- [dashboard/src/pages/Agent/Memory/RawEventsList.tsx](dashboard/src/pages/Agent/Memory/RawEventsList.tsx)
- [dashboard/src/pages/Agent/Memory/index.module.less](dashboard/src/pages/Agent/Memory/index.module.less)
- [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx](dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx)
- [dashboard/src/pages/Control/TokenUsage/UsageStats.test.tsx](dashboard/src/pages/Control/TokenUsage/UsageStats.test.tsx)
- [dashboard/src/pages/Control/TokenUsage/UsageStats.tsx](dashboard/src/pages/Control/TokenUsage/UsageStats.tsx)
- [dashboard/src/pages/Control/TokenUsage/index.module.less](dashboard/src/pages/Control/TokenUsage/index.module.less)
- [dashboard/src/pages/Control/TokenUsage/index.tsx](dashboard/src/pages/Control/TokenUsage/index.tsx)

</details>



The Memory Dashboard UI is a comprehensive subsystem within the React/TypeScript SPA frontend [dashboard/src/pages/Agent/Memory/index.tsx:75-76]() designed to inspect, audit, and manage an agent's multi-tier memory pipeline. It bridges captured raw conversation events, LLM-generated candidates, consolidated memory atoms, and system operation journals.

---

## 1. MemoryPage Component Structure & Overview Stats

The `MemoryPage` component serves as the composition root for the memory management interface [dashboard/src/pages/Agent/Memory/index.tsx:75-76](). It implements a tab-based navigation shell managing state via `activeTab` and `libraryView` [dashboard/src/pages/Agent/Memory/index.tsx:79-80](). Pending candidate counts are dynamically polled and displayed using badge counters fetched via `memoryDashboardApi.statsCounts` [dashboard/src/pages/Agent/Memory/index.tsx:89-106]().

The overview tab presents high-level pipeline metrics, health statistics, and user dossier previews, summarizing the active memory footprint across L0 (raw events), L1 (candidates), and L2 (atoms).

Sources: [dashboard/src/pages/Agent/Memory/index.tsx:31-106](), [dashboard/src/pages/Agent/Memory/index.tsx:163-215]()

---

## 2. MemoryLayerView Generic Pattern

To maintain a consistent UI layout across distinct memory layers, Octop utilizes the `MemoryLayerView` generic component (`MemoryLayerView.tsx`) [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:59](). This wrapper extracts common boilerplate and standardizes the following UX elements:

*   **Pagination Shell:** Integrates antd `Pagination` bound to configurable page sizes [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:118-125]().
*   **Detail Drawer:** Provides a responsive side drawer container (`Drawer`) that adapts to mobile viewports (`useIsMobile`) for inspecting record payloads [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:10-136]().
*   **Loading & Empty States:** Manages skeleton loaders and guided empty components (`emptyContent`) [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:91-115]().

Sources: [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:9-57](), [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:59-139]()

---

## 3. Core List & Tree Components

### AtomsList (L2 Memory)
`AtomsList` renders consolidated memory units ("atoms"). It maps backend taxonomy enums to structured badges (e.g., Fact, Decision, Preference) [dashboard/src/pages/Agent/Memory/AtomsList.tsx:37-44]() and supports importance rating visualization along with manual deprecation flows via `confirmDeprecateAtom` [dashboard/src/pages/Agent/Memory/AtomsList.tsx:90-160]().

### MemoryTree
`MemoryTree` provides a hierarchical view grouping consolidated memory by detected entities (such as people, projects, or locations), structuring unstructured facts into navigable topological trees.

### RawEventsList (L0 Material)
`RawEventsList` renders paginated raw conversation materials captured from user chats and tool executions [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:2-8](). 
*   It supports filtering by `event_type` (`user_message`, `assistant_message`, `tool_call`) and full-text queries [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:28-89]().
*   Timestamps are localized and formatted using the server timezone hook (`useServerTimezone`, `formatServerIsoDateTime`) [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:73-174]().

### JournalList Audit Log
`JournalList` displays an audit log of pipeline executions and administrative actions [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:1-8](). It aggregates `extract_run` audit payloads to summarize metrics such as events considered, candidates generated, and memory items promoted [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:79-95]().

Sources: [dashboard/src/pages/Agent/Memory/AtomsList.tsx:37-160](), [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:2-174](), [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:79-95]()

---

## 4. Vector Search Configuration

The `VectorSearchConfig` component and its corresponding API bindings allow administrators and power users to configure embedding search parameters, distance metrics, top-$k$ retrieval thresholds, and hybrid search weights used during semantic memory queries.

Sources: [dashboard/src/api/modules/memoryDashboard.ts:1-182]()

---

## 5. Architecture & Data Flow

### Memory Pipeline UI Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Conversation Material"]
        B["Memory Drafts"]
        C["Consolidated Facts"]
        D["Operation History"]
    end

    subgraph "Code Entity Space (Frontend)"
        A --> E["RawEventsList.tsx"]
        B --> F["CandidatesReview.tsx"]
        C --> G["AtomsList.tsx"]
        D --> H["JournalList.tsx"]
    end

    subgraph "API Layer (memoryDashboard.ts)"
        E -- "listRawEvents" --> I["/api/agents/{aid}/memory/raw-events"]
        F -- "listCandidates" --> J["/api/agents/{aid}/memory/candidates"]
        G -- "listAtoms" --> K["/api/agents/{aid}/memory/atoms"]
        H -- "listJournal" --> L["/api/agents/{aid}/memory/journal"]
    end
```
Sources: [dashboard/src/api/modules/memoryDashboard.ts:1-182](), [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:71]()

### Component Interaction Flow
```mermaid
sequenceDiagram
    participant U as "User"
    participant MP as "MemoryPage"
    participant API as "memoryDashboardApi"
    participant LV as "MemoryLayerView"

    U->>MP: "Switch to Library (Tree View)"
    MP->>API: "statsCounts(agentId)"
    API-->>MP: "{ candidates_pending: 5 }"
    MP->>MP: "Render Tab Badge (5)"
    
    U->>MP: "Click Atom in List"
    MP->>LV: "onItemClick(atom)"
    LV->>LV: "Set selected = atom"
    LV->>U: "Open Drawer (renderDrawer)"
```
Sources: [dashboard/src/pages/Agent/Memory/index.tsx:89-106](), [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:59-136]()

---

