<!-- source: DeepWiki mcp.deepwiki.com · repo bowenliang123/dsh-context · page 8 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [src/client/components/browser.tsx](src/client/components/browser.tsx)
- [src/client/components/contextModal.tsx](src/client/components/contextModal.tsx)
- [src/client/components/contextView.tsx](src/client/components/contextView.tsx)
- [src/client/components/fileCard.tsx](src/client/components/fileCard.tsx)
- [src/client/components/trendChart.tsx](src/client/components/trendChart.tsx)
- [src/client/fileActivity.ts](src/client/fileActivity.ts)
- [src/client/historyPage.ts](src/client/historyPage.ts)
- [src/client/i18n.ts](src/client/i18n.ts)
- [src/client/styles/trendChart.css](src/client/styles/trendChart.css)
- [src/host/fold.ts](src/host/fold.ts)
- [src/host/headers.ts](src/host/headers.ts)
- [src/host/timeline.ts](src/host/timeline.ts)
- [src/shared/types.ts](src/shared/types.ts)
- [tests/client/components/browser.spec.ts](tests/client/components/browser.spec.ts)
- [tests/client/components/contextView.spec.ts](tests/client/components/contextView.spec.ts)
- [tests/client/components/fileCard.spec.ts](tests/client/components/fileCard.spec.ts)
- [tests/client/components/trendChart.spec.ts](tests/client/components/trendChart.spec.ts)
- [tests/client/fileActivity.spec.ts](tests/client/fileActivity.spec.ts)
- [tests/client/historyPage.spec.ts](tests/client/historyPage.spec.ts)
- [tests/client/services.spec.ts](tests/client/services.spec.ts)
- [tests/host/headers.spec.ts](tests/host/headers.spec.ts)
- [tests/host/index.spec.ts](tests/host/index.spec.ts)

</details>



This page defines the technical terms, domain concepts, and architectural abbreviations specific to the `dsh-context` codebase.

## Core Domain Concepts

### Context Timeline
The primary data structure representing the evolution of an LLM session's context window. It is a sequence of **Request Records** and **Context Events** that describe what was sent to the model and how the context was modified over time [src/shared/types.ts:21-28]().

### Session Projection
A reactive data unit managed by the DeepSeek Harness (DSH) framework. The host-side plugin defines a projection unit that "folds" (reduces) the raw session event log into a structured view for the client [src/host/timeline.ts:1-13]().
*   **Host-side state**: `TimelineState` [src/host/fold.ts:64-145]().
*   **Client-side wire value**: `ContextTimeline` (aliased to `Snapshot`) [src/shared/types.ts:131-134]().

### Fold / Folding
The process of replaying a session's durable event log into a stateful timeline. The function `applyTimeline` acts as the state machine's transition function, taking the current `TimelineState` and a `TimelineEvent` to produce a new state [src/host/fold.ts:1-9]().

### Surface Node
A discrete "block" of content currently visible to the model (e.g., a system prompt, a tool schema, or a message).
*   **Pinned Nodes**: Injected content (like system instructions) that stays at the head of the context [src/shared/types.ts:103-107]().
*   **Archived Nodes**: Nodes removed from the active surface (via compaction or pruning) but kept in a bounded buffer to allow the Context Browser to reconstruct historical requests [src/host/fold.ts:87-93]().

### Epoch (Header Epoch)
A versioned snapshot of "header" content (system prompts and tool schemas). Since these are large but change infrequently, they are tracked via `contextHeaders` separate from the main timeline to reduce bandwidth [src/shared/types.ts:29-37]().

---

## Architectural Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DSH** | DeepSeek Harness, the agent framework this plugin extends. | [AGENTS.md:7-11]() |
| **PTC** | Program-Targeted Code (or Code-Mode). Refers to recursive tool executions where an agent runs scripts to manipulate files. | [src/client/components/fileCard.tsx:118-121]() |
| **Seq** | Sequence number. A monotonically increasing integer identifying a specific event in the session log. | [src/host/fold.ts:47-47]() |
| **Turn** | A high-level conversation round, usually starting with a user message and ending after one or more model steps. | [src/client/components/trendChart.tsx:35-49]() |
| **Step** | A single model interaction (request/response cycle) within a turn. A turn may contain multiple steps if tools are called. | [src/client/i18n.ts:64-64]() |
| **Shadow Price** | The token count of nodes removed during a compaction, used to calculate the net "freed" space. | [src/host/fold.ts:129-134]() |

---

## Data Flow: From Log to UI

The following diagram bridges the **Natural Language Space** (concepts like "History" or "Usage") to the **Code Entity Space** (specific classes and interfaces).

### Context Projection Pipeline
"How a raw event becomes a bar in the Trend Chart."

```mermaid
graph TD
    subgraph "Host Space (Node.js)"
        A["SessionEvent (Raw Log)"] -- "consumed by" --> B["applyTimeline()"]
        B -- "updates" --> C["TimelineState"]
        C -- "transformed by" --> D["buildTimelineView()"]
        D -- "validated by" --> E["contextTimelineSchema"]
    end

    subgraph "Wire Space (JSON)"
        E -- "pushed as" --> F["ContextTimeline (Snapshot)"]
    end

    subgraph "Client Space (Browser)"
        F -- "read via" --> G["useProjection('contextTimeline')"]
        G -- "passed to" --> H["makeContextView()"]
        H -- "orchestrates" --> I["TrendChart"]
        H -- "orchestrates" --> J["ContextBrowser"]
    end
```
**Sources:** [src/host/timeline.ts:1-18](), [src/host/fold.ts:1-20](), [src/client/components/contextView.tsx:46-66](), [src/shared/types.ts:21-28]().

---

## UI Components & Logic

### Trend Chart Modes
*   **Total Mode**: Plots the cumulative composition of the context window at each request [src/client/components/trendChart.tsx:107-109]().
*   **Delta Mode**: Plots the *change* (positive or negative) in token counts relative to the previous request [src/client/components/trendChart.tsx:116-129]().

### File Activity Tracking
*   **Activity Engine**: The `activityOf` utility parses `SurfaceNode` objects to detect file operations [src/client/components/contextView.tsx:15-16]().
*   **FileEntry**: A record of all operations (read, write, search) performed on a specific file path within a given step range [src/client/components/fileCard.tsx:71-77]().

### Token Pricing Model
*   **Heuristic Estimation**: Used for live UI updates where provider-reported counts aren't yet available (approx. 4 chars ≈ 1 token) [src/client/i18n.ts:140-140]().
*   **Actual Usage**: Provider-reported billed tokens (prompt, cache hit, output) attached to `RequestRecord` once a request completes [src/host/timeline.ts:57-59]().

### Visual Mapping: UI to Code
"Associating UI elements with their implementation components."

```mermaid
graph LR
    subgraph "Context Tab UI"
        T["Trend Bars"] --- TC["TrendChart component"]
        B["Step Details"] --- RD["RequestDetail component"]
        F["File List"] --- FC["FileCard component"]
        G["Agent Network"] --- AG["AgentGraph component"]
    end

    subgraph "Logic & Services"
        TC -- "uses" --> AT["aggregateByTurn()"]
        FC -- "uses" --> AO["activityOf()"]
        RD -- "uses" --> BN["briefNodes()"]
    end
```
**Sources:** [src/client/components/contextView.tsx:52-65](), [src/client/components/trendChart.tsx:35-49](), [src/client/fileActivity.ts:15-16](), [src/client/brief.ts:8-8]().

---

## Technical Abbreviations in Code

*   **`cat`**: Category. One of `user`, `inject`, `assistant`, or `tool` [src/shared/types.ts:45-45]().
*   **`ms`**: Milliseconds. Used in `TimingTotals` for performance tracking [src/host/timeline.ts:105-112]().
*   **`lm`**: Language Model. Specifically used in `lmMs` (time spent waiting for model responses) [src/host/timeline.ts:110-110]().
*   **`kit`**: ViewKit. A dependency-injection object containing translation functions (`t`), formatters (`fmt`), and shared UI primitives [src/client/components/contextView.tsx:48-48]().

**Sources:**
*   `src/shared/types.ts` [1-160]()
*   `src/host/fold.ts` [1-145]()
*   `src/host/timeline.ts` [1-171]()
*   `src/client/components/contextView.tsx` [1-118]()
*   `src/client/components/trendChart.tsx` [1-153]()
*   `src/client/components/fileCard.tsx` [1-135]()
*   `src/client/i18n.ts` [1-155]()