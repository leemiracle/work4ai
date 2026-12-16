<!-- source: DeepWiki mcp.deepwiki.com · repo heider-x/vela · page 3 Frontend State Management (Zustand Stores) · fetched 2026-11-12 -->

# Frontend State Management (Zustand Stores)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/App.tsx

</details>



Vela utilizes **Zustand** as its primary state management library in the renderer process. The architecture follows a layered, multi-store approach where each store is responsible for a specific domain of the IDE (e.g., project lifecycle, LLM interactions, or UI layout). These stores interact with the Electron main process via IPC and communicate with each other through a centralized event bus to maintain decoupling.

### Store Architecture Overview

The stores are initialized during the application bootstrap in `App.tsx` [src/App.tsx:51-65](). This initialization sequence ensures that themes, LLM configurations, and project metadata are loaded before the UI renders.

The following diagram illustrates the relationship between the UI components, the Zustand stores, and the underlying services.

**Store Interaction Map**
```mermaid
graph TD
    subgraph "UI Layer (React)"
        [App.tsx] --> [EditorArea.tsx]
        [App.tsx] --> [Sidebar.tsx]
        [App.tsx] --> [AIPanel.tsx]
    end

    subgraph "State Layer (Zustand Stores)"
        [useLayoutStore]
        [useProjectStore]
        [useEditorStore]
        [useLLMStore]
        [useWorkflowStore]
        [useAgentStore]
    end

    subgraph "Service & IPC Layer"
        [ipc-client.ts]
        [globalEventBus.ts]
        [project-service.ts]
    end

    [App.tsx] -- "selects state" --> [useLayoutStore]
    [App.tsx] -- "calls init" --> [useLLMStore]
    [App.tsx] -- "calls init" --> [useProjectStore]
    
    [useProjectStore] -- "invokes" --> [ipc-client.ts]
    [useWorkflowStore] -- "emits/listens" --> [globalEventBus.ts]
    [project-service.ts] -- "syncs" --> [useProjectStore]

    style [useLayoutStore] stroke-dasharray: 5 5
    style [useProjectStore] stroke-dasharray: 5 5
```
Sources: [src/App.tsx:3-8](), [src/App.tsx:51-65](), [src/shared/event-bus.ts:1-10]()

### Layered Store Categories

The state management is divided into three functional groups, each detailed in its respective child page.

#### 1. Core IDE Infrastructure
This group manages the foundational state required to run the IDE. It handles the filesystem abstraction, the tabbed editor interface, and the visibility of various UI panels.
*   **Project Store**: Manages `openProject`, `createProject`, and the hierarchical file tree.
*   **Editor Store**: Tracks open tabs, `EditorTab` types, and "dirty" (unsaved) states.
*   **Layout Store**: Controls `sidebarOpen`, `aiPanelOpen`, and specific view states like `rightView`.

For details, see **[Project & Editor Stores](#3.1)**.

#### 2. AI & Execution Engines
These stores manage the "intelligence" of Vela. They handle asynchronous communication with LLM providers and track the progress of complex multi-step writing workflows.
*   **LLM Store**: Handles model selection, token usage tracking, and `generateStream` calls.
*   **Workflow Store**: Manages `WorkflowRun` and `WorkflowStep` objects, supporting concurrent execution and step-by-step debugging.
*   **Agent & MCP Stores**: Tracks `AgentConversation` history and manages connections to Model Context Protocol (MCP) servers.

For details, see **[LLM, Workflow & Agent Stores](#3.2)**.

#### 3. Content & Personalization
This group focuses on the creative data and the visual appearance of the application.
*   **Character Store**: Manages character cards and snapshots used for AI context.
*   **Draft Store**: Lists and finalizes novel drafts.
*   **Theme Store**: Injects CSS variables and manages the transition between light, dark, galaxy, and paper themes.

For details, see **[Character, Draft & Theme Stores](#3.3)**.

### Global Coordination
While stores manage local state, the `globalEventBus` [src/shared/event-bus.ts:26-26]() is used to decouple services from the UI. For example, when a workflow completes, the `WorkflowStore` doesn't directly trigger a UI toast; instead, it emits an event that `App.tsx` listens for to display an `actionToast` [src/App.tsx:68-77]().

**Entity Mapping: UI to State**
| UI Component | Primary Store | Key State/Action |
| :--- | :--- | :--- |
| `TitleBar` | `useLayoutStore` | `toggleSidebar` |
| `EditorArea` | `useEditorStore` | `activeTabId`, `closeTab` |
| `AIPanel` | `useAgentStore` | `messages`, `sendMessage` |
| `StatusBar` | `useLLMStore` | `totalTokens`, `selectedModel` |

Sources: [src/App.tsx:33-49](), [src/App.tsx:135-163](), [src/shared/event-bus.ts:1-10]()

---

