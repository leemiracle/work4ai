<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/ml-intern · page 6 Web Frontend · fetched 2026-11-19 -->

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/index.html](frontend/index.html)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/components/Layout/AppLayout.tsx](frontend/src/components/Layout/AppLayout.tsx)
- [frontend/src/components/RetirementPage.tsx](frontend/src/components/RetirementPage.tsx)
- [frontend/src/components/WelcomeScreen/WelcomeScreen.tsx](frontend/src/components/WelcomeScreen/WelcomeScreen.tsx)
- [frontend/src/theme.ts](frontend/src/theme.ts)
- [frontend/vite.config.ts](frontend/vite.config.ts)
- [tests/unit/test_retired_web_app.py](tests/unit/test_retired_web_app.py)

</details>



The `ml-intern` web frontend is a React application built with TypeScript, Vite, Material UI (MUI), and Zustand [frontend/src/components/Layout/AppLayout.tsx:35-47](). It provides a multi-panel workspace supporting real-time streaming via Server-Sent Events (SSE), code inspection, session state management, and custom theme handling [frontend/src/theme.ts:35-106](). 

As part of the project's archival and retirement path, the UI also features a retirement landing component pointing users toward HuggingChat [frontend/src/components/RetirementPage.tsx:6-121]().

### Core Technologies
*   **Framework & Bundler:** React 18 with TypeScript, built using Vite [frontend/vite.config.ts:1-30]().
*   **UI Component Library:** Material UI (MUI) 6 with a custom design system and dark/light token palettes [frontend/src/theme.ts:35-106]().
*   **State Management:** Zustand stores (`sessionStore`, `agentStore`, `layoutStore`, `usageStore`) for global and per-session reactivity [frontend/src/components/Layout/AppLayout.tsx:21-29]().
*   **Streaming & Transport:** Vercel AI SDK (`@ai-sdk/react`) integrated with a custom SSE transport layer for agent message streams [frontend/src/components/SessionChat.tsx:4-7]().

Sources: [frontend/src/components/Layout/AppLayout.tsx:21-47](), [frontend/src/theme.ts:35-106](), [frontend/vite.config.ts:1-30]().

## Component Hierarchy and Layout

The application layout is orchestrated by `AppLayout`, which handles responsive breakpoints, sidebar toggles, and resizable split-pane widths for code panels [frontend/src/components/Layout/AppLayout.tsx:35-65]().

### Major Layout Regions
1.  **Session Sidebar (`SessionSidebar`):** Manages historical agent sessions, creation of new sessions, and navigation [frontend/src/components/Layout/AppLayout.tsx:24]().
2.  **Chat Interface (`SessionChat`):** Renders the active conversation thread, message list input, and status bars [frontend/src/components/SessionChat.tsx:4-7]().
3.  **Code and Research Panel (`CodePanel`):** A resizable side pane used for displaying generated scripts, file content, and research execution steps [frontend/src/components/Layout/AppLayout.tsx:26, 57-65]().
4.  **Welcome Screen & Retirement View (`WelcomeScreen` / `RetirementPage`):** Onboarding workflows and notices guiding users to migrate to HuggingChat [frontend/src/components/WelcomeScreen/WelcomeScreen.tsx:182-216](), [frontend/src/components/RetirementPage.tsx:6-121]().

### Component Architecture

```mermaid
graph TD
    subgraph "React Component Hierarchy"
        ROOT["App (App.tsx)"] --> RET["RetirementPage (RetirementPage.tsx)"]
        ROOT --> LAYOUT["AppLayout (AppLayout.tsx)"]
        LAYOUT --> SIDEBAR["SessionSidebar (SessionSidebar.tsx)"]
        LAYOUT --> CHAT["SessionChat (SessionChat.tsx)"]
        LAYOUT --> CODE["CodePanel (CodePanel.tsx)"]
        LAYOUT --> WELCOME["WelcomeScreen (WelcomeScreen.tsx)"]
    end

    subgraph "State Management Stores"
        AS["agentStore (agentStore.ts)"]
        SS["sessionStore (sessionStore.ts)"]
        LS["layoutStore (layoutStore.ts)"]
    end

    LAYOUT -- "reads/writes" --> AS
    LAYOUT -- "reads/writes" --> SS
    LAYOUT -- "reads/writes" --> LS
```
Sources: [frontend/src/App.tsx:1-7](), [frontend/src/components/Layout/AppLayout.tsx:21-29](), [frontend/src/components/RetirementPage.tsx:6-121]()

## System Integration & Theming

### Theming and Design Tokens
The application supports both dark and light modes through a custom MUI theme configuration defined in `frontend/src/theme.ts` [frontend/src/theme.ts:35-106](). CSS variables such as `--bg`, `--panel`, `--text`, `--accent-yellow`, and `--border` are injected into `:0` / `:root` to maintain consistent styling across native elements and MUI components [frontend/src/theme.ts:109-143]().

### Lifecycle and Cleanup
`AppLayout` monitors backend LLM health on mount via `/api/health/llm` [frontend/src/components/Layout/AppLayout.tsx:90-110]() and automatically sends beacon requests to tear down active remote sandboxes (`/api/session/{sessionId}/sandbox/teardown`) when the browser window unloads [frontend/src/components/Layout/AppLayout.tsx:130-159]().

### Data Flow and Communication
```mermaid
sequenceDiagram
    participant UI as "SessionChat (SessionChat.tsx)"
    participant SDK as "useAgentChat hook"
    participant API as "FastAPI /api/chat"
    participant AGENT as "AgentSession (Backend)"

    UI->>SDK: "handleSubmit(message)"
    SDK->>API: "POST /api/chat/{session_id}"
    API->>AGENT: "submission_queue.put()"
    AGENT-->>API: "SSE Stream (text, tool_call, status)"
    API-->>SDK: "SSE Response Stream"
    SDK->>UI: "Update MessageList & State Stores"
```
Sources: [frontend/src/components/Layout/AppLayout.tsx:130-159](), [frontend/src/components/SessionChat.tsx:4-7]()

## Child Pages

For detailed technical specifications of the frontend subsystems, refer to the following child pages:

*   **[Chat Interface Components](#6.1)** — Covers `SessionChat`, `MessageList`, `MessageBubble`, `MarkdownContent`, `ChatInput`, `ActivityStatusBar`, and the message rendering pipeline.
*   **[Tool Call UI and Approval Workflow](#6.2)** — Covers `ToolCallGroup`, batch approval logic, `InlineApproval`, `ResearchSteps` display, `CodePanel`, and localStorage persistence.
*   **[State Management and Data Flow](#6.3)** — Covers the three-layer Zustand architecture (`agentStore`, `sessionStore`, `layoutStore`), `useAgentChat`, and the visibility/sleep recovery mechanism.

Sources: [frontend/src/components/Layout/AppLayout.tsx:21-29]()

---

