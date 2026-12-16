<!-- source: DeepWiki mcp.deepwiki.com · repo openchamber/openchamber · page 4 State Management · fetched 2026-11-19 -->

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/chat/ModelControls.tsx](packages/ui/src/components/chat/ModelControls.tsx)
- [packages/ui/src/components/chat/ModelControls.variant.behavior.test.tsx](packages/ui/src/components/chat/ModelControls.variant.behavior.test.tsx)
- [packages/ui/src/components/chat/__tests__/issue-2903-subagent-status-line-only.test.tsx](packages/ui/src/components/chat/__tests__/issue-2903-subagent-status-line-only.test.tsx)
- [packages/ui/src/lib/opencode/client.test.ts](packages/ui/src/lib/opencode/client.test.ts)
- [packages/ui/src/lib/opencode/client.ts](packages/ui/src/lib/opencode/client.ts)
- [packages/ui/src/lib/opencode/events.test.ts](packages/ui/src/lib/opencode/events.test.ts)
- [packages/ui/src/lib/opencode/events.ts](packages/ui/src/lib/opencode/events.ts)
- [packages/ui/src/lib/sessionEvents.ts](packages/ui/src/lib/sessionEvents.ts)
- [packages/ui/src/stores/DOCUMENTATION.md](packages/ui/src/stores/DOCUMENTATION.md)
- [packages/ui/src/stores/useConfigStore.test.ts](packages/ui/src/stores/useConfigStore.test.ts)
- [packages/ui/src/stores/useConfigStore.ts](packages/ui/src/stores/useConfigStore.ts)
- [packages/ui/src/sync/DOCUMENTATION.md](packages/ui/src/sync/DOCUMENTATION.md)
- [packages/ui/src/sync/__tests__/issue-2039.test.ts](packages/ui/src/sync/__tests__/issue-2039.test.ts)
- [packages/ui/src/sync/__tests__/session-switch-resync.test.ts](packages/ui/src/sync/__tests__/session-switch-resync.test.ts)
- [packages/ui/src/sync/event-pipeline.test.ts](packages/ui/src/sync/event-pipeline.test.ts)
- [packages/ui/src/sync/event-pipeline.ts](packages/ui/src/sync/event-pipeline.ts)
- [packages/ui/src/sync/session-actions.test.ts](packages/ui/src/sync/session-actions.test.ts)
- [packages/ui/src/sync/session-actions.ts](packages/ui/src/sync/session-actions.ts)
- [packages/ui/src/sync/session-ui-store.test.js](packages/ui/src/sync/session-ui-store.test.js)
- [packages/ui/src/sync/session-ui-store.ts](packages/ui/src/sync/session-ui-store.ts)
- [packages/ui/src/sync/sync-context.tsx](packages/ui/src/sync/sync-context.tsx)

</details>



This page provides an overview of the Zustand-based store architecture in the OpenChamber `packages/ui` package. It describes which stores exist, their responsibilities, and key architectural patterns such as store splitting, selector hygiene, and the sync layer’s two-scope model managing directory-scoped and global session state. For detailed documentation of session and message state, see [Session and Message State](#4.1), and for UI and configuration state, see [UI and Configuration State](#4.2).

---

## Overview

All client-side UI state is managed using Zustand stores. The architecture divides state between **Standalone UI Stores**, which handle persisted visual preferences and configuration, and the **Sync Layer**, which connects incremental real-time session and domain data to the UI stores via an event pipeline.

The Sync Layer maintains two distinct scopes of session data:

- **Directory-scoped sync stores**: Per-directory state for sessions, messages, parts, permissions, and questions scoped to the current working directory (project or worktree). These are created lazily and backed by Server-Sent Events (SSE) or directory-scoped polling for live updates [packages/ui/src/sync/DOCUMENTATION.md:7-14]().

- **Global sessions cache**: Holds a broader, app-wide view of active and archived sessions used for the session sidebar and session retention cleanup [packages/ui/src/sync/DOCUMENTATION.md:15-24]().

This approach balances efficient live updates with comprehensive global awareness, reflecting different UI concerns [packages/ui/src/sync/DOCUMENTATION.md:7-40](), [packages/ui/src/sync/session-ui-store.ts:1-13]().

Sources:
- [packages/ui/src/sync/DOCUMENTATION.md:7-40]()
- [packages/ui/src/sync/session-ui-store.ts:1-13]()

---

## Store Inventory

| Store Name | Type | Scope | Responsibility |
|---|---|---|---|
| `useUIStore` | Standalone | Global | Manages theme, sidebar visibility, typography settings, and transient visual preferences [packages/ui/src/sync/session-ui-store.ts:64-64]() |
| `useConfigStore` | Standalone | Global | Holds AI providers, agent/model selection, TTS/STT and summarization settings [packages/ui/src/stores/useConfigStore.ts:51-66]() |
| `useInputStore` | Sync | App UI | Draft input text, attached files, synthetic parts, and input state management [packages/ui/src/sync/DOCUMENTATION.md:104-105]() |
| `useSessionUIStore` | Sync Facade | Global | Tracks active session, draft lifecycle, viewport anchors, abort prompts, and worktree metadata [packages/ui/src/sync/session-ui-store.ts:1-13]() |
| `useGlobalSessionsStore` | Sync | Global | Global authoritative session lists (active and archived) and session indexing for the sidebar UI [packages/ui/src/sync/DOCUMENTATION.md:15-24]() |
| `useDirectoryStore` | Standalone | Directory | Manages the active project directory and associated metadata [packages/ui/src/sync/session-ui-store.ts:30-30]() |
| `useSelectionStore` | Sync | App UI | Chooses models, agents, and variant selections for sessions and inputs [packages/ui/src/sync/session-ui-store.ts:92-92]() |
| `useSessionWorktreeStore` | Sync | Global | Authoritative for session-to-worktree attachments and metadata routing [packages/ui/src/sync/session-ui-store.ts:94-94]() |

Each store isolates clearly scoped concerns, facilitating modularity and performance [packages/ui/src/sync/session-ui-store.ts:1-13](), [packages/ui/src/sync/DOCUMENTATION.md:41-47](), [packages/ui/src/stores/useConfigStore.ts:51-66]().

Sources:
- [packages/ui/src/sync/session-ui-store.ts:1-13]()
- [packages/ui/src/sync/DOCUMENTATION.md:41-47]()
- [packages/ui/src/stores/useConfigStore.ts:51-66]()

---

## Store Splitting and Performance Patterns

The OpenChamber UI employs a store splitting pattern to minimize re-renders and improve responsiveness, which is critical when streaming large amounts of token data in real time:

- **Domain data stores** (sessions, messages, parts, permissions, questions) live in the sync child stores and are updated via the event pipeline [packages/ui/src/sync/DOCUMENTATION.md:7-14]().
- **Ephemeral UI state stores** (draft inputs, selections, viewport anchors) are separate and updated independently [packages/ui/src/sync/DOCUMENTATION.md:104-106]().
- **Selector hygiene** mandates that UI components subscribe only to narrowly scoped slices of a store to avoid unnecessary updates [packages/ui/src/sync/sync-context.tsx:2-4]().

Other important patterns include batched streaming updates, memory limits and eviction policies, bootstrap concurrency control via `ChildStoreManager`, and optimistic UI updates for session mutations [packages/ui/src/sync/session-actions.ts:1-5](), [packages/ui/src/sync/DOCUMENTATION.md:41-47]().

### Diagram: Event Handling to Store Update Flow

```mermaid
graph TD
    subgraph Natural_Language_Space
        EV[""SSEEventsOrWebSockets""]
        DIR[""DirectoryBootstrap""]
        INP[""UserInputAndAttachments""]
    end

    subgraph Code_Entity_Space
        SDK[""opencodeClient""]
        UIS[""useInputStore""]
        EP[""createEventPipeline""]
        CSM[""ChildStoreManager""]
    end

    EV -->|"Delivers event data"| SDK
    SDK -->|"Feeds events"| EP
    EP -->|"Updates sessions/messages"| CSM
    DIR -->|"Triggers directory store init"| CSM
    INP -->|"Manages user draft inputs"| UIS
```

Sources:
- [packages/ui/src/sync/sync-context.tsx:2-4]()
- [packages/ui/src/sync/session-actions.ts:1-5]()
- [packages/ui/src/sync/DOCUMENTATION.md:7-47]()
- [packages/ui/src/lib/opencode/client.ts:1-15]()

---

## The Sync Layer Two-Scope Model

To handle multiple open projects or worktrees efficiently, OpenChamber separates live session state into two scopes within the client:

- **Directory-scoped Sync Stores (Child Store per Directory)**: Each directory bootstraps an independent child store holding live sessions, messages, parts, permissions, questions, and session UI state relevant to that directory. These are created lazily only for directories currently opened or active in the runtime. This scope uses SSE/topic subscriptions from the backend scoped to the directory to minimize extraneous data [packages/ui/src/sync/DOCUMENTATION.md:7-14]().

- **Global Sessions Cache**: Maintains a comprehensive overview of all sessions opened at any time during application runtime with indexing for active, archived, and directory-organized sessions. This cache supports the session sidebar UI and global session retention rules [packages/ui/src/sync/DOCUMENTATION.md:15-24]().

- **Materialization and Reconciliation**: Incoming event deltas from SSE are applied through the event pipeline to directory-scoped stores using materialization, ensuring local UI consistency with the server event log [packages/ui/src/sync/sync-context.tsx:17-21]().

Sources:
- [packages/ui/src/sync/DOCUMENTATION.md:7-24]()
- [packages/ui/src/sync/sync-context.tsx:17-21]()

---

## Configuration and Environment Adaptation

The `useConfigStore` centralizes management of AI providers, model variants, agent selections, and runtime configuration. It adapts based on the runtime environment (Web, Desktop, VS Code) and interacts with persistence layers to save and load user and environment defaults [packages/ui/src/stores/useConfigStore.ts:51-66]().

- **Runtime API Bridges**: In VS Code, a webview-extension host bridge enables sync stores to call host services transparently [packages/ui/src/sync/session-ui-store.ts:42-42]().
- **Action Routing and SDK Calls**: Session and message actions, including slash command expansion and optimistic updates, are funneled through centralized functions that incorporate directory resolution and runtime key handling [packages/ui/src/sync/session-actions.ts:1-10]().

### Diagram: Configuration Resolution Flow

```mermaid
graph LR
    subgraph Natural_Language_Space
        VSC[""VSCodeRuntime""]
        WEB[""WebAPIRoutes""]
        DSK[""DesktopShell""]
    end

    subgraph Code_Entity_Space
        SUI[""useSessionUIStore""]
        ACT[""session-actions""]
        CLI[""opencodeClient""]
    end

    VSC --> SUI
    WEB --> SUI
    DSK --> SUI
    SUI --> ACT
    ACT --> CLI
```

Sources:
- [packages/ui/src/stores/useConfigStore.ts:51-66]()
- [packages/ui/src/sync/session-ui-store.ts:42-42]()
- [packages/ui/src/sync/session-actions.ts:1-10]()
- [packages/ui/src/lib/opencode/client.ts:1-15]()

---

## See Also

- [Session and Message State](#4.1) — Deep dive into sync domain stores (`useSessionStore`, `useMessageStore`), streaming batching, permission and question handling, session attention, event pipeline internals, and child store eviction.
- [UI and Configuration State](#4.2) — Detailed description of standalone UI stores (`useUIStore`, `useConfigStore`), contextual stores (`useProjectsStore`), and per-directory/global selection and display state stores.

---

Sources:
- [packages/ui/src/sync/session-ui-store.ts:1-13]()
- [packages/ui/src/sync/sync-context.tsx:1-25]()
- [packages/ui/src/sync/DOCUMENTATION.md:1-40]()
- [packages/ui/src/sync/session-actions.ts:1-15]()
- [packages/ui/src/stores/useConfigStore.ts:51-66]()
- [packages/ui/src/lib/opencode/client.ts:1-15]()

---

