<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · page 4 Frontend Application · fetched 2026-11-12 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/README.md](frontend/README.md)
- [frontend/bun.lock](frontend/bun.lock)
- [frontend/package.json](frontend/package.json)
- [frontend/src-tauri/Cargo.lock](frontend/src-tauri/Cargo.lock)
- [frontend/src-tauri/Cargo.toml](frontend/src-tauri/Cargo.toml)
- [frontend/src-tauri/capabilities/default.json](frontend/src-tauri/capabilities/default.json)
- [frontend/src-tauri/hooks.nsh](frontend/src-tauri/hooks.nsh)
- [frontend/src-tauri/src/backend.rs](frontend/src-tauri/src/backend.rs)
- [frontend/src-tauri/src/lib.rs](frontend/src-tauri/src/lib.rs)
- [frontend/src-tauri/src/system.rs](frontend/src-tauri/src/system.rs)
- [frontend/src/app/agent/chat.tsx](frontend/src/app/agent/chat.tsx)
- [frontend/src/app/agent/components/agent-view/common-agent-area.tsx](frontend/src/app/agent/components/agent-view/common-agent-area.tsx)
- [frontend/src/hooks/use-sse.ts](frontend/src/hooks/use-sse.ts)
- [frontend/src/lib/sse-client.ts](frontend/src/lib/sse-client.ts)
- [frontend/src/root.tsx](frontend/src/root.tsx)

</details>



## Purpose and Scope

The ValueCell frontend is a **desktop application** built with Tauri that wraps a React/TypeScript web interface. The application provides a native desktop experience while leveraging web technologies for the user interface. It communicates with the Python FastAPI backend through SSE streaming and REST APIs.

The frontend application is responsible for:
- **Desktop lifecycle management**: Tauri runtime manages the Python backend process and application window
- **Real-time agent interaction**: SSE streaming enables live updates from agent responses
- **Hierarchical state management**: Conversations, threads, tasks, and chat items are organized in a normalized structure
- **Dynamic component rendering**: Agent responses render as markdown, tool calls, reports, or custom UI components
- **Strategy trading UI**: Complete interface for creating, monitoring, and managing trading strategies

This page provides an architectural overview of the frontend application. For detailed information on specific subsystems, see:
- **Application Structure** (page 4.1): Tauri integration, routing, and state management architecture
- **Real-time Communication** (page 4.2): SSE client implementation and event processing
- **Strategy Management UI** (page 4.3): Trading strategy creation and monitoring workflows
- **Component Rendering System** (page 4.4): Dynamic component dispatch and custom renderers

**Sources:** [frontend/src-tauri/src/lib.rs:1-71](), [frontend/src-tauri/src/backend.rs:1-303](), [frontend/src/root.tsx:1-70]()

## Architecture Overview

The ValueCell frontend is a **multi-layered desktop application** combining Tauri's Rust runtime with a React/TypeScript web interface. The architecture follows a clean separation between native platform capabilities and web-based UI rendering.

### System Layers

| Layer | Technology | Key Components | Purpose |
|-------|-----------|----------------|---------|
| **Desktop Runtime** | Tauri (Rust) | `BackendManager`, lifecycle hooks | Process management, native APIs, window control |
| **Web UI** | React 19 + TypeScript | Route components, hooks | User interface and interaction |
| **State Management** | Zustand + React Query | `AgentConversationsStore`, query cache | Application state and server cache |
| **Communication** | Fetch API + SSE | `SSEClient`, `useSSE`, API hooks | Backend integration (SSE + REST) |

The frontend employs an **event-driven architecture** where SSE events from agents flow through the `useSSE` hook into state reducers, updating a hierarchical conversation structure (`conversation → thread → task → items`) that drives UI rendering.

### Frontend Application Architecture

```mermaid
graph TB
    subgraph TauriRuntime["Tauri Runtime (Rust)"]
        TauriApp["tauri::App"]
        BackendMgr["BackendManager"]
        ShellPlugin["tauri-plugin-shell"]
        StorePlugin["tauri-plugin-store"]
        
        TauriApp --> BackendMgr
        TauriApp --> ShellPlugin
        TauriApp --> StorePlugin
    end
    
    subgraph ReactApp["React Application (WebView)"]
        subgraph Routes["Route Components"]
            Root["Root (root.tsx)"]
            AgentChat["AgentChat (chat.tsx)"]
            StrategyArea["StrategyAgentArea"]
        end
        
        subgraph StateLayer["State Management"]
            AgentStore["AgentConversationsStore<br/>(Zustand)"]
            QueryClient["QueryClient<br/>(React Query)"]
        end
        
        subgraph CommLayer["Communication Layer"]
            UseSSE["useSSE hook"]
            SSEClient["SSEClient class"]
            APIClient["API Client"]
        end
    end
    
    subgraph Backend["Python Backend Process"]
        FastAPI["FastAPI Server<br/>(port 8000)"]
        AgentStream["/agents/stream"]
        RestAPIs["REST endpoints"]
    end
    
    BackendMgr -->|"spawns & manages"| FastAPI
    
    Root --> AgentChat
    Root --> StrategyArea
    
    AgentChat --> UseSSE
    AgentChat --> AgentStore
    AgentChat --> QueryClient
    
    UseSSE --> SSEClient
    SSEClient -->|"POST /agents/stream"| AgentStream
    APIClient -->|"HTTP requests"| RestAPIs
    
    AgentStream -->|"SSE events"| SSEClient
    RestAPIs -->|"JSON responses"| APIClient
    
    APIClient --> QueryClient
```

**Key Architectural Patterns:**
1. **Tauri manages backend lifecycle**: The Rust `BackendManager` spawns the Python FastAPI process on startup and gracefully shuts it down on exit
2. **SSE for streaming, REST for queries**: Real-time agent responses use Server-Sent Events, while CRUD operations use standard REST APIs
3. **Hierarchical state structure**: Conversations contain threads, threads contain tasks, tasks contain chat items
4. **React Query caching**: Server state (strategies, models, conversations) is cached separately from UI state
5. **Dynamic component rendering**: `COMPONENT_RENDERER_MAP` dispatches chat items to specialized renderers based on `component_type`

**Sources:** [frontend/src-tauri/src/lib.rs:1-71](), [frontend/src-tauri/src/backend.rs:16-303](), [frontend/src/root.tsx:1-70](), [frontend/src/app/agent/chat.tsx:1-23]()

## Component Structure

The frontend is organized around **React Router** route components with specialized agent views and reusable UI components.

### Primary Route Components

| Component | File | Purpose |
|-----------|------|---------|
| **`Root`** | [frontend/src/root.tsx:47-70]() | Application shell with `QueryClientProvider`, `SidebarProvider`, health checks |
| **`AgentChat`** | [frontend/src/app/agent/chat.tsx:6-23]() | Main agent interaction route - dispatches to `CommonAgentArea` or `StrategyAgentArea` |
| **`CommonAgentArea`** | [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:44-289]() | Standard agent chat interface with SSE streaming |
| **`StrategyAgentArea`** | (chat.tsx:16) | Specialized interface for trading strategy management |

### Application Component Hierarchy

```mermaid
graph TB
    Root["Root<br/>(root.tsx)"]
    
    Root --> QueryProvider["QueryClientProvider"]
    Root --> HealthCheck["BackendHealthCheck"]
    Root --> SidebarProvider["SidebarProvider"]
    
    SidebarProvider --> AppSidebar["AppSidebar"]
    SidebarProvider --> Outlet["Router Outlet"]
    
    Outlet --> AgentChat["AgentChat<br/>(chat.tsx)"]
    
    AgentChat -->|"agentName != 'StrategyAgent'"| CommonArea["CommonAgentArea"]
    AgentChat -->|"agentName == 'StrategyAgent'"| StratArea["StrategyAgentArea"]
    
    CommonArea --> ChatHeader["ChatConversationHeader"]
    CommonArea --> ThreadArea["ChatThreadArea"]
    CommonArea --> InputArea["ChatInputArea"]
    CommonArea --> SectionComp["ChatSectionComponent"]
    
    ThreadArea --> RendererMap["COMPONENT_RENDERER_MAP"]
    
    RendererMap --> MDRenderer["MarkdownRenderer"]
    RendererMap --> ReasoningRenderer["ReasoningRenderer"]
    RendererMap --> ToolCallRenderer["ToolCallRenderer"]
    RendererMap --> ReportRenderer["ReportRenderer"]
```

**Component Dispatch Logic:**

The `AgentChat` component ([frontend/src/app/agent/chat.tsx:6-23]()) uses a switch statement to route to specialized views:
```typescript
switch (agentName) {
  case "StrategyAgent":
    return <StrategyAgentArea agentName={agentName} />;
  default:
    return <CommonAgentArea agentName={agentName} />;
}
```

This enables **agent-specific UI customization** while sharing common infrastructure (SSE, state management, API hooks).

**Sources:** [frontend/src/root.tsx:47-70](), [frontend/src/app/agent/chat.tsx:6-23](), [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:44-289]()

## State Management Architecture

The frontend uses a **dual-layer state management strategy**: Zustand for UI state and React Query for server state.

### State Layer Responsibilities

| Layer | Technology | Stores | Purpose |
|-------|-----------|--------|---------|
| **UI State** | Zustand | `AgentConversationsStore` | Conversation hierarchy, active threads, sections |
| **Server Cache** | React Query | `QueryClient` cache | Strategies, models, conversation history |

### Conversation State Hierarchy

The `AgentConversationsStore` maintains a deeply nested structure:

```
AgentConversationsStore: Record<conversation_id, ConversationView>
└── ConversationView
    ├── threads: Record<thread_id, ThreadView>
    │   └── ThreadView
    │       └── tasks: Record<task_id, TaskView>
    │           └── TaskView
    │               └── items: ChatItem[]
    └── sections: Record<SectionComponentType, ThreadView>
```

This hierarchy enables:
- **Efficient updates**: Only the affected conversation/thread/task is modified
- **Concurrent conversations**: Multiple agent interactions tracked simultaneously
- **Nested task tracking**: Sub-agents and tool calls maintain separate task contexts
- **Component sections**: Special content (reports, reasoning) renders in separate UI sections

### SSE Event Processing Flow

```mermaid
sequenceDiagram
    participant FastAPI["Backend /agents/stream"]
    participant SSEClient["SSEClient class"]
    participant useSSE["useSSE hook"]
    participant Handler["onData handler"]
    participant Dispatch["dispatchAgentStore"]
    participant Store["AgentConversationsStore"]
    participant UI["React Component"]
    
    FastAPI->>SSEClient: "SSE event chunk"
    SSEClient->>SSEClient: "Parse SSE block<br/>(processEvent)"
    SSEClient->>useSSE: "handlers.onData(SSEData)"
    useSSE->>Handler: "callback(sseData)"
    
    Handler->>Dispatch: "dispatchAgentStore(sseData)"
    
    alt "conversation_started"
        Dispatch->>Store: "Create new ConversationView"
    else "thread_started"
        Dispatch->>Store: "Add ThreadView to conversation"
    else "message_chunk"
        Dispatch->>Store: "Append to ChatItem content"
    else "component_generator"
        Dispatch->>Store: "Add ChatItem to thread/section"
    end
    
    Store->>UI: "State change triggers re-render"
    
    Note over Handler: "Also handles navigation<br/>(conversation_started)<br/>and query invalidation"
```

**State Update Pattern:**

The store uses **immutable updates** via the `mutative` library. Each SSE event is dispatched to actions that return a new state object:
- `conversation_started`: Initializes new `ConversationView`
- `thread_started`: Adds `ThreadView` to `conversation.threads`
- `message_chunk`: Appends text to existing `ChatItem.payload.content`
- `component_generator`: Creates new `ChatItem` with `component_type` for rendering

**Sources:** [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:54-141](), [frontend/src/hooks/use-sse.ts:29-89](), [frontend/src/lib/sse-client.ts:193-223]()

## Real-Time Communication

The frontend implements a **dual-protocol communication strategy**: SSE for streaming agent responses and REST for queries/mutations.

### SSE Streaming Architecture

The SSE implementation consists of three layers:

| Layer | Component | File | Purpose |
|-------|-----------|------|---------|
| **Client Library** | `SSEClient` class | [frontend/src/lib/sse-client.ts:39-254]() | Fetch API + ReadableStream, event parsing |
| **React Hook** | `useSSE` hook | [frontend/src/hooks/use-sse.ts:29-89]() | React lifecycle integration, state management |
| **Component Integration** | `CommonAgentArea` | [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:87-141]() | Event handlers, UI updates |

### SSE Connection State Machine

```mermaid
stateDiagram-v2
    [*] --> CLOSED
    
    CLOSED --> CONNECTING: "connect(body)<br/>POST /agents/stream"
    CONNECTING --> OPEN: "HTTP 200 OK<br/>handlers.onOpen()"
    CONNECTING --> CLOSED: "Timeout (30s)<br/>handlers.onError()"
    CONNECTING --> CLOSED: "Network error"
    
    OPEN --> OPEN: "SSE events<br/>handlers.onData(SSEData)"
    OPEN --> CLOSED: "Stream ends<br/>handlers.onClose()"
    OPEN --> CLOSED: "close() called"
    OPEN --> CLOSED: "Read error"
    
    CLOSED --> [*]
```

**State Management:**
- `SSEReadyState` enum ([frontend/src/lib/sse-client.ts:33-37]()): `CONNECTING (0)`, `OPEN (1)`, `CLOSED (2)`
- `useSSE` hook exposes `isStreaming` boolean derived from state
- `onStateChange` handler updates React state for UI responsiveness

### SSE Event Processing

The `SSEClient.processEvent` method ([frontend/src/lib/sse-client.ts:193-223]()) parses raw SSE blocks:

```
data: {"event": "message_chunk", "data": {...}}
data: 
```

Each complete event block is parsed as JSON and passed to the `onData` handler. The frontend handles 15+ event types including:
- **Lifecycle**: `conversation_started`, `thread_started`, `task_started`, `done`
- **Content**: `message`, `message_chunk`, `component_generator`
- **Planning**: `plan_started`, `plan_require_user_input`, `plan_failed`
- **Tool Calls**: `tool_call_started`, `tool_call_completed`
- **Errors**: `task_failed`, `system_failed`

**Request Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Component["CommonAgentArea"]
    participant useSSE["useSSE hook"]
    participant SSEClient["SSEClient"]
    participant Backend["FastAPI /agents/stream"]
    
    User->>Component: "Type message + send"
    Component->>useSSE: "connect(JSON body)"
    useSSE->>SSEClient: "connect(body)"
    SSEClient->>Backend: "POST /agents/stream<br/>body: AgentStreamRequest"
    
    Backend->>SSEClient: "HTTP 200 + SSE stream"
    SSEClient->>useSSE: "onOpen()"
    
    loop "While streaming"
        Backend->>SSEClient: "SSE event chunk"
        SSEClient->>SSEClient: "Parse & decode"
        SSEClient->>useSSE: "onData(SSEData)"
        useSSE->>Component: "handlers.onData"
        Component->>Component: "dispatchAgentStore"
        Component->>Component: "Re-render with new state"
    end
    
    Backend->>SSEClient: "Stream ends"
    SSEClient->>useSSE: "onClose()"
```

**Sources:** [frontend/src/lib/sse-client.ts:39-254](), [frontend/src/hooks/use-sse.ts:29-89](), [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:87-141]()

### REST API Communication

React Query hooks provide **server state caching** with automatic background refetching:
- `useGetAgentInfo`: Agent metadata (name, icon, description)
- `useGetConversationHistory`: Historical chat items (loaded once on mount)
- `usePollTaskList`: Scheduled tasks (polls every 30s)
- Strategy CRUD hooks: Create, list, update, delete strategies

These hooks automatically invalidate queries when SSE events indicate data changes (e.g., `conversation_started` invalidates conversation list).

**Sources:** [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:61-84](), [frontend/src/root.tsx:29-41]()

## Technology Stack

### Core Technologies

| Technology | Version | Purpose | Key Integration Points |
|------------|---------|---------|------------------------|
| **Tauri** | 2.x | Desktop runtime, backend lifecycle | [frontend/src-tauri/src/lib.rs:10-70]() |
| **React** | 19.x | UI framework | All `.tsx` components |
| **TypeScript** | 5.9.x | Type safety | All `.ts/.tsx` files |
| **Bun** | 1.3.x | Package manager, dev server | [frontend/package.json:96]() |
| **React Router** | 7.x | Client-side routing | [frontend/src/root.tsx:2]() |
| **React Query** | 5.x | Server state caching | [frontend/src/root.tsx:29-41]() |
| **Zustand** | 5.x | UI state management | Agent store |
| **Tailwind CSS** | 4.x | Styling framework | Component styles |

### Tauri Desktop Integration

The Rust `BackendManager` ([frontend/src-tauri/src/backend.rs:17-303]()) provides:
- **Process management**: Spawns `uv run -m valuecell.server.main` on startup
- **Graceful shutdown**: Writes `__EXIT__` command, waits 3s, then force kills
- **Dependency installation**: Runs `uv sync` with geo-specific PyPI mirrors
- **Log streaming**: Captures stdout/stderr to `backend.log`

**Tauri Plugin Usage:**

```rust
// frontend/src-tauri/src/lib.rs
.plugin(tauri_plugin_shell::init())          // Backend process spawning
.plugin(tauri_plugin_store::Builder::new())  // Persistent key-value store
.plugin(tauri_plugin_single_instance::init)  // Prevent multiple instances
.plugin(tauri_plugin_updater::Builder::new()) // Auto-update support
```

**Sources:** [frontend/src-tauri/src/lib.rs:10-70](), [frontend/src-tauri/src/backend.rs:17-303](), [frontend/package.json:20-90]()

### Frontend Dependencies

**UI Components:**
- `@radix-ui/*`: Accessible primitives (dialogs, dropdowns, tooltips)
- `lucide-react`: Icon library
- `framer-motion`: Animations
- `echarts`: Charting library for strategy performance
- `react-markdown`: Markdown rendering with `remark-gfm` and `rehype-raw`

**Data Management:**
- `zustand`: Lightweight state management (agent conversations)
- `@tanstack/react-query`: Server state synchronization
- `mutative`: Immutable updates for Zustand

**Utilities:**
- `dayjs`: Date/time formatting
- `zod`: Runtime type validation
- `sonner`: Toast notifications
- `best-effort-json-parser`: Fault-tolerant JSON parsing for SSE

**Sources:** [frontend/package.json:20-72]()

### Development Tooling

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **Biome** | Linting & formatting | `@biomejs/biome@^2.3.3` |
| **Vite** | Build tool & dev server | Rolldown-based fork |
| **TypeScript** | Type checking | `typescript@^5.9.3` |
| **Tailwind** | CSS compilation | `@tailwindcss/vite@^4.1.16` |

**Sources:** [frontend/package.json:74-89]()

## Backend Integration

The frontend integrates with the Python FastAPI backend through multiple channels:

### Tauri Backend Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Tauri["Tauri App (Rust)"]
    participant BackendMgr["BackendManager"]
    participant UV["uv (Python)"]
    participant FastAPI["FastAPI Server"]
    
    User->>Tauri: "Launch application"
    Tauri->>BackendMgr: "new(app_handle)"
    BackendMgr->>BackendMgr: "Resolve backend path"
    
    Tauri->>BackendMgr: "start_all()"
    BackendMgr->>UV: "uv sync --frozen"
    UV-->>BackendMgr: "Dependencies ready"
    
    BackendMgr->>UV: "uv run -m valuecell.server.main"
    UV->>FastAPI: "Start server (port 8000)"
    FastAPI-->>BackendMgr: "Server running"
    
    BackendMgr->>BackendMgr: "Stream logs to backend.log"
    
    Note over Tauri,FastAPI: "Application running normally"
    
    User->>Tauri: "Close window / Quit"
    Tauri->>BackendMgr: "stop_all()"
    BackendMgr->>FastAPI: "Write '__EXIT__' to stdin"
    BackendMgr->>BackendMgr: "Wait 3 seconds"
    
    alt "Process still running"
        BackendMgr->>FastAPI: "kill() + kill descendants"
    end
    
    FastAPI-->>BackendMgr: "Process terminated"
```

The `BackendManager` ([frontend/src-tauri/src/backend.rs:28-303]()) ensures clean shutdown by:
1. Sending `__EXIT__` command to backend stdin
2. Waiting 3 seconds for graceful termination
3. Force killing the process tree if still running

**Sources:** [frontend/src-tauri/src/lib.rs:32-49](), [frontend/src-tauri/src/backend.rs:97-137]()

### SSE Agent Communication

The frontend sends `AgentStreamRequest` to `/agents/stream`:

```typescript
{
  query: string,           // User's message
  agent_name: string,      // Target agent (e.g., "StrategyAgent")
  conversation_id?: string // Resume existing conversation
}
```

The backend responds with an SSE stream of events. The frontend dispatches these to the `AgentConversationsStore`, updating the UI incrementally as responses arrive.

**Sources:** [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:144-164]()

### REST API Integration

React Query hooks provide cached access to backend resources:

| Hook | Endpoint | Purpose | Caching |
|------|----------|---------|---------|
| `useGetAgentInfo` | `GET /agents/{agentName}` | Agent metadata | 5 min stale time |
| `useGetConversationHistory` | `GET /conversations/{id}/history` | Historical messages | 5 min stale time |
| `usePollTaskList` | `GET /tasks?conversation_id={id}` | Scheduled tasks | 30s refetch interval |
| Strategy hooks | `/strategies/*` | CRUD operations | Invalidated on mutations |

The `QueryClient` ([frontend/src/root.tsx:29-41]()) provides:
- **Automatic retries**: 2 retries on query failures, 1 on mutations
- **Stale-while-revalidate**: Serves cached data while fetching updates
- **Query invalidation**: SSE events trigger refetches when data changes

**Sources:** [frontend/src/root.tsx:29-41](), [frontend/src/app/agent/components/agent-view/common-agent-area.tsx:61-84]()

## Development Workflow

The frontend development server runs via:
```bash
cd frontend
npm install
npm run dev
```

The Vite dev server provides:
- Hot Module Replacement (HMR) for instant feedback
- TypeScript type checking in watch mode
- Automatic proxy configuration to backend at `localhost:8000`

Build production assets with:
```bash
npm run build
```

For deployment details, see [Deployment and Operations](#4).

**Sources:** Project structure and standard Vite configuration

---

