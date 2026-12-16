<!-- source: DeepWiki mcp.deepwiki.com · repo Narcooo/inkos · page 10 Studio Web Workbench · fetched 2026-11-12 -->

# Studio Web Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/index.ts
- packages/studio/src/api/server.test.ts
- packages/studio/src/api/server.ts
- packages/studio/src/components/Sidebar.tsx
- packages/studio/src/components/chat/ToolExecutionSteps.tsx
- packages/studio/src/components/chat/__tests__/ToolExecutionSteps.test.ts
- packages/studio/src/hooks/use-i18n.ts
- packages/studio/src/pages/BookDetail.tsx
- packages/studio/src/pages/ChatPage.tsx
- packages/studio/src/pages/chat-page-state.test.ts
- packages/studio/src/pages/chat-page-state.ts
- packages/studio/src/store/chat/message-policy.test.ts
- packages/studio/src/store/chat/message-policy.ts

</details>



The **Studio Web Workbench** (`packages/studio`) is the primary graphical interface for InkOS, designed as an "Atmospheric Literary Workbench" [packages/studio/src/index.css:1-5](). It provides a high-level orchestration layer over the InkOS core engine, allowing users to manage books, configure LLM services, monitor the multi-agent writing pipeline in real-time, and interact with the system via a specialized chat interface.

## System Integration & Architecture

The Studio is composed of two primary layers: a **Hono-based API Server** that wraps the InkOS core logic, and a **React/Vite Frontend** that provides the user interface.

### Data Flow & Communication
The Studio integrates with the core engine by instantiating the `StateManager`, `PipelineRunner`, and `createLLMClient` [packages/studio/src/api/server.ts:6-10](). It maintains a real-time connection with the frontend using **Server-Sent Events (SSE)** via `streamSSE` to stream agent progress, log entries, and LLM generation events [packages/studio/src/api/server.ts:3-4]().

#### System Interaction Diagram
This diagram illustrates how the Studio Web Workbench maps high-level UI actions to specific code entities in the `packages/core` and `packages/studio` packages.

```mermaid
graph TD
  subgraph "Studio_Frontend_(React)"
    UI["App.tsx"]
    Store["useChatStore / useServiceStore"]
    SSE_H["useSSE_Hook"]
  end

  subgraph "Studio_API_Server_(Hono)"
    Router["createStudioServer"]
    SSE_S["streamSSE"]
    Safety["isSafeBookId"]
    BookCreator["buildStudioBookConfig"]
  end

  subgraph "InkOS_Core"
    PR["PipelineRunner"]
    SM["StateManager"]
    LLM["createLLMClient"]
    Cfg["loadProjectConfig"]
    Play["PlayRunner"]
  end

  UI -- "REST_API_(fetchJson/postApi)" --> Router
  Router -- "calls" --> PR
  Router -- "calls" --> SM
  Router -- "calls" --> Play
  PR -- "updates" --> SM
  PR -- "yields_events" --> SSE_S
  SSE_S -- "SSE_Stream" --> SSE_H
  SSE_H -- "state_update" --> UI
  Router -- "loads" --> Cfg
  Cfg -- "configures" --> LLM
  Router -- "uses" --> Safety
  Router -- "uses" --> BookCreator
```
Sources: [packages/studio/src/api/server.ts:1-110](), [packages/studio/src/hooks/use-api.ts:1-24](), [packages/studio/src/store/chat/index.ts:1-50](), [packages/core/src/index.ts:1-104]()

## Core Capabilities

### 1. Book & Library Management
The Studio provides a dashboard for managing multiple book projects and interactive stories [packages/studio/src/pages/Dashboard.tsx:27-35]().
- **Book Creation**: Orchestrates the `architect` agent pipeline stages, including generating base settings and initial snapshots [packages/studio/src/api/server.ts:119-122]().
- **Library View**: Lists all books with metadata like `chaptersWritten`, `genre`, and `status` via the `BookSummary` interface [packages/studio/src/components/Sidebar.tsx:65-71]().
- **Book Deletion & Export**: Provides safe deletion via `ConfirmDialog` and text/epub export via the `/api/v1/books/:id/export` endpoint [packages/studio/src/pages/BookDetail.tsx:186-202]().

### 2. LLM Service Orchestration
The Studio acts as a configuration hub for LLM providers, supporting over 30 endpoint groups [packages/studio/src/api/server.test.ts:92-105]().
- **Model Discovery**: Probes endpoints via `listModelsForService` and `probeModelsFromUpstream` to list available models for services like OpenAI, Anthropic, or DeepSeek [packages/studio/src/api/server.ts:33-36]().
- **Service Configuration**: Allows users to manage secrets (API keys) and endpoint presets through `loadSecrets` and `saveSecrets` [packages/studio/src/api/server.ts:31-32]().
- **Preference Matching**: Automatically selects suitable models based on service availability and user preference via `pickModelSelection` [packages/studio/src/pages/chat-page-state.ts:64-105]().

### 3. Real-time Pipeline Monitoring
The Studio visualizes the internal stages of the writing pipeline to provide transparency during long-running AI tasks.
- **Stage Tracking**: Defines granular stages for `writer` (e.g., "撰写章节草稿"), `architect`, and `reviser` [packages/studio/src/api/server.ts:113-128]().
- **Tool Labels**: Translates internal tool calls like `sub_agent`, `short_fiction_run`, or `play_start` into human-readable labels [packages/studio/src/api/server.ts:135-151]().
- **Progress Rendering**: The `ToolExecutionSteps` component displays status badges (running, completed, error) and elapsed time for each stage [packages/studio/src/components/chat/ToolExecutionSteps.tsx:21-52]().

## Interaction Kernel Mapping
The Studio shares the same interaction logic as the CLI/TUI by utilizing the `processProjectInteractionRequest` and `runAgentSession` utilities from the core interaction kernel [packages/studio/src/api/server.ts:15-25]().

```mermaid
graph LR
  subgraph "Interaction_Interface"
    Studio["Studio ChatPage"]
    TUI["InkTuiApp"]
    Sidebar["Sidebar_Session_List"]
  end

  subgraph "Core_Interaction_Kernel"
    PPIR["processProjectInteractionRequest"]
    RAS["runAgentSession"]
    Tools["createInteractionToolsFromDeps"]
    Session["loadBookSession / loadProjectSession"]
  end

  Studio -- "InteractionRequest" --> PPIR
  TUI -- "InteractionRequest" --> PPIR
  Sidebar -- "Session_Switch" --> Session
  PPIR --> RAS
  RAS --> Tools
  Session --> PPIR
```
Sources: [packages/studio/src/api/server.ts:10-25](), [packages/studio/src/pages/ChatPage.tsx:78-86](), [packages/studio/src/components/Sidebar.tsx:99-108](), [packages/core/src/index.ts:207-215]()

## Child Pages

For detailed technical documentation on the Studio sub-systems, refer to the following pages:

### [Studio Architecture & API](#10.1)
Covers the Hono server implementation, REST endpoints for book management and agent interaction, the SSE event bus mechanism, and the safety layer for file system access.
- **Key Entities**: `createStudioServer`, `PIPELINE_STAGES`, `streamSSE`, `isSafeBookId`, `ApiError`.

### [Studio Frontend](#10.2)
Covers the React application structure, the Zustand-based state management (`useChatStore`), the atmospheric styling system using Tailwind and custom serif fonts, and individual pages like `ChatPage`, `BookDetail`, and `ServiceListPage`.
- **Key Entities**: `App.tsx`, `useSSE`, `useApi`, `useChatStore`, `ChatPageProps`, `AssistantMessageParts`.

## Configuration Precedence
The Studio utilizes core configuration models to resolve settings. It manages the `ProjectConfig` and respects the distinction between global environment variables and Studio-managed `secrets.json` [packages/studio/src/api/server.ts:31-32]().

| Setting | Source: Environment | Source: Studio Managed |
| :--- | :--- | :--- |
| **API Keys** | `GLOBAL_ENV_PATH` [packages/studio/src/api/server.ts:45]() | `secrets.json` via `saveSecrets` |
| **Model Selection** | `INKOS_DEFAULT_MODEL` | `ProjectConfig.llm` via `useServiceStore` |
| **Language** | `INKOS_DEFAULT_LANGUAGE` | `project.language` via `use-i18n.ts` [packages/studio/src/hooks/use-i18n.ts:89]() |
| **Session IDs** | N/A | `localStorage` (e.g., `inkos.project-chat.session-id`) [packages/studio/src/pages/chat-page-state.ts:24]() |

Sources: [packages/studio/src/api/server.ts:31-45](), [packages/studio/src/pages/chat-page-state.ts:23-44](), [packages/studio/src/hooks/use-i18n.ts:1-90]()

---

