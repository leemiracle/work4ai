<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Chat Interface · fetched 2026-11-12 -->

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/README.md](frontend/README.md)
- [frontend/src/app/agent/chat.tsx](frontend/src/app/agent/chat.tsx)
- [frontend/src/hooks/use-sse.ts](frontend/src/hooks/use-sse.ts)
- [frontend/src/lib/sse-client.ts](frontend/src/lib/sse-client.ts)

</details>



## Purpose and Scope

This document describes the chat interface implementation in the ValueCell frontend, including the main chat routing component, agent view switching logic, and integration with the real-time SSE streaming system. The chat interface serves as the primary user interaction point where conversations, threads, tasks, and individual message items are rendered hierarchically.

For information about the underlying SSE client implementation, see [4.2.1](#4.2.1). For details on how SSE events are processed and stored, see [4.2.2](#4.2.2). For the dynamic component rendering system that displays different message types, see [4.4](#4.4).

---

## Chat Routing Component

The main entry point for the chat interface is the `AgentChat` component located at [frontend/src/app/agent/chat.tsx:6-23](). This component performs agent-specific view routing based on the URL parameter.

### Routing Logic

```mermaid
graph TB
    URL["URL: /agent/:agentName"]
    AgentChat["AgentChat Component<br/>(chat.tsx)"]
    Validate["Validate agentName param"]
    Switch["Switch on agentName"]
    
    StratView["StrategyAgentArea"]
    CommonView["CommonAgentArea"]
    Navigate["Navigate to /"]
    
    URL --> AgentChat
    AgentChat --> Validate
    Validate -->|"agentName exists"| Switch
    Validate -->|"agentName missing"| Navigate
    
    Switch -->|"'StrategyAgent'"| StratView
    Switch -->|"all other agents"| CommonView
    
    StratView -.->|"includes"| CommonView
    
    style AgentChat fill:#e1f5ff
    style Switch fill:#fff4e1
    style StratView fill:#e8f5e9
    style CommonView fill:#e8f5e9
```

**Sources**: [frontend/src/app/agent/chat.tsx:1-24]()

The `AgentChat` component extracts the `agentName` parameter from the URL using React Router's `useParams` hook [frontend/src/app/agent/chat.tsx:7](). If no agent name is present, it redirects to the home page using `<Navigate to="/" replace />` [frontend/src/app/agent/chat.tsx:9]().

For valid agent names, the component uses a switch statement to determine which agent area to render:

| Agent Name | Rendered Component | Purpose |
|------------|-------------------|---------|
| `StrategyAgent` | `StrategyAgentArea` | Displays trading strategy-specific UI with portfolio views, position tracking, and strategy controls |
| All others | `CommonAgentArea` | Displays standard chat interface with conversation threads and task execution |

**Sources**: [frontend/src/app/agent/chat.tsx:13-20]()

---

## Agent View Components

### CommonAgentArea

The `CommonAgentArea` component provides the standard chat interface for most agents. It receives the `agentName` as a prop [frontend/src/app/agent/chat.tsx:18]() and renders:

- **Conversation list**: All conversations with the selected agent
- **Active conversation view**: Currently selected conversation with thread history
- **Task panels**: Expandable task execution views showing progress and results
- **Message input**: Text area for user queries and agent interactions

This component integrates with the `AgentConversationsStore` (see [4.1.3](#4.1.3)) to access conversation state and with the SSE streaming system (see [4.2.1](#4.2.1)) to receive real-time updates.

**Sources**: [frontend/src/app/agent/chat.tsx:4, 18]()

### StrategyAgentArea

The `StrategyAgentArea` component is rendered specifically for the `StrategyAgent` [frontend/src/app/agent/chat.tsx:16](). This specialized view includes:

- **All CommonAgentArea features**: The base chat interface
- **Strategy list panel**: Grid of active and stopped trading strategies
- **Portfolio positions**: Real-time position tracking and P&L display
- **Strategy creation modal**: Multi-step form for creating new strategies (see [4.3.1](#4.3.1))
- **Strategy controls**: Start, stop, delete, and duplicate actions

The strategy-specific UI components are layered on top of the common chat interface, allowing users to both manage strategies through UI controls and interact conversationally with the agent.

**Sources**: [frontend/src/app/agent/chat.tsx:4, 15-16]()

---

## Chat UI Hierarchy

The chat interface renders data in a four-level hierarchy maintained by the `AgentConversationsStore`:

```mermaid
graph TB
    Store["AgentConversationsStore<br/>(see 4.1.3)"]
    
    subgraph "Data Hierarchy"
        Conv["Conversation<br/>conversationId"]
        Thread["Thread<br/>threadId"]
        Task["Task<br/>taskId"]
        Item["ChatItem<br/>itemId + component_type"]
    end
    
    subgraph "UI Components"
        ConvList["Conversation List"]
        ThreadView["Thread View"]
        TaskPanel["Task Panel"]
        Renderer["Dynamic Renderer<br/>(see 4.4)"]
    end
    
    Store --> Conv
    Conv --> Thread
    Thread --> Task
    Task --> Item
    
    Conv -.->|"renders as"| ConvList
    Thread -.->|"renders as"| ThreadView
    Task -.->|"renders as"| TaskPanel
    Item -.->|"renders as"| Renderer
    
    style Store fill:#e1f5ff
    style Conv fill:#fff4e1
    style Thread fill:#fff4e1
    style Task fill:#fff4e1
    style Item fill:#fff4e1
```

**Sources**: [frontend/src/app/agent/chat.tsx:1-24](), high-level system diagrams

### Hierarchy Levels

| Level | Data Structure | UI Purpose | Example |
|-------|---------------|------------|---------|
| **Conversation** | `{ conversationId, agentName, threads[] }` | Groups all interactions with an agent | "Trading Strategy Discussion" |
| **Thread** | `{ threadId, tasks[], userInput }` | Represents a single user query and its resolution | "Create BTC momentum strategy" |
| **Task** | `{ taskId, agentName, status, items[] }` | Execution unit handled by a specific agent | "StrategyAgent: Initialize runtime" |
| **ChatItem** | `{ itemId, component_type, content, metadata }` | Individual message or UI element | Markdown text, reasoning block, tool call |

Each level is uniquely identified by its ID and maintains references to its children, enabling efficient updates during SSE streaming.

**Sources**: High-level system diagrams, [4.2.2](#4.2.2)

---

## SSE Integration in Chat

The chat interface establishes SSE connections using the `useSSE` hook to receive real-time updates from the backend.

### Connection Flow

```mermaid
sequenceDiagram
    participant User
    participant ChatUI as "Chat UI Component"
    participant useSSE as "useSSE Hook"
    participant SSEClient as "SSEClient<br/>(sse-client.ts)"
    participant Backend as "FastAPI /agent/stream"
    participant Store as "AgentConversationsStore"
    
    User->>ChatUI: "Type message & send"
    ChatUI->>useSSE: "connect(requestBody)"
    useSSE->>SSEClient: "connect(body)"
    
    SSEClient->>Backend: "POST /agent/stream<br/>Accept: text/event-stream"
    Backend-->>SSEClient: "HTTP 200 OK"
    
    SSEClient->>SSEClient: "setReadyState(OPEN)"
    SSEClient->>useSSE: "handlers.onOpen()"
    useSSE->>ChatUI: "isStreaming = true"
    
    loop "For each SSE event"
        Backend->>SSEClient: "data: {...}<br/><br/>"
        SSEClient->>SSEClient: "processEvent(eventBlock)"
        SSEClient->>useSSE: "handlers.onData(sseData)"
        useSSE->>Store: "Update conversation/thread/task"
        Store->>ChatUI: "Trigger re-render"
        ChatUI->>User: "Display updated UI"
    end
    
    Backend->>SSEClient: "Stream complete (done)"
    SSEClient->>useSSE: "handlers.onClose()"
    useSSE->>ChatUI: "isStreaming = false"
```

**Sources**: [frontend/src/hooks/use-sse.ts:1-92](), [frontend/src/lib/sse-client.ts:1-257]()

### useSSE Hook Integration

The `useSSE` hook [frontend/src/hooks/use-sse.ts:29-89]() provides a React-friendly wrapper around the `SSEClient` with three key features:

**1. Connection Management**

The hook maintains a stable `SSEClient` instance using `useRef` [frontend/src/hooks/use-sse.ts:34]() and provides `connect()` and `close()` methods [frontend/src/hooks/use-sse.ts:70-82]().

**2. Streaming State**

The `isStreaming` boolean state [frontend/src/hooks/use-sse.ts:35]() indicates whether the connection is active, derived from `SSEReadyState.CONNECTING` or `SSEReadyState.OPEN` states [frontend/src/hooks/use-sse.ts:45-49]().

**3. Handler Forwarding**

Event handlers (`onData`, `onError`, `onOpen`, `onClose`) are kept in a ref to avoid stale closures [frontend/src/hooks/use-sse.ts:36-42](), ensuring the latest handlers are always invoked when SSE events arrive [frontend/src/hooks/use-sse.ts:54-66]().

**Sources**: [frontend/src/hooks/use-sse.ts:29-89]()

---

## Thread and Task Rendering

### Chat Item Display

Each chat item in a thread or task is rendered using the dynamic component renderer system (see [4.4](#4.4)). The rendering process maps `component_type` values to specific React components:

```mermaid
graph LR
    SSEData["SSEData event<br/>component_type: string"]
    Store["AgentConversationsStore"]
    ChatItem["ChatItem in UI"]
    RendererMap["COMPONENT_RENDERER_MAP"]
    
    Markdown["MarkdownRenderer"]
    Reasoning["ReasoningRenderer"]
    ToolCall["ToolCallRenderer"]
    Report["ReportRenderer"]
    Schedule["ScheduledTaskRenderer"]
    
    SSEData -->|"onData handler"| Store
    Store --> ChatItem
    ChatItem --> RendererMap
    
    RendererMap -->|"'markdown'"| Markdown
    RendererMap -->|"'agent_reasoning'"| Reasoning
    RendererMap -->|"'tool_call'"| ToolCall
    RendererMap -->|"'report'"| Report
    RendererMap -->|"'scheduled_task'"| Schedule
    
    style RendererMap fill:#f0e1ff
    style ChatItem fill:#e1f5ff
```

**Sources**: High-level system diagrams, [4.4](#4.4)

### Task Panel States

Tasks displayed in the chat interface have multiple visual states:

| Status | Visual Indicator | Description |
|--------|-----------------|-------------|
| `pending` | Spinner icon | Task scheduled but not yet executing |
| `running` | Animated progress | Task actively executing with streaming updates |
| `completed` | Checkmark icon | Task finished successfully |
| `failed` | Error icon | Task encountered an error |
| `requires_input` | Input prompt | Task waiting for user clarification (HITL) |

Task panels are collapsible, allowing users to focus on active tasks while preserving completed task history.

**Sources**: High-level system diagrams, [3.1.3](#3.1.3)

---

## User Input Handling

### Message Submission Flow

```mermaid
sequenceDiagram
    participant User
    participant Input as "Message Input Field"
    participant ChatUI as "Chat UI Component"
    participant API as "API Client"
    participant SSE as "useSSE Hook"
    participant Backend as "/agent/stream"
    
    User->>Input: "Type query"
    User->>Input: "Press Enter / Click Send"
    
    Input->>ChatUI: "onSubmit(message)"
    ChatUI->>ChatUI: "Disable input<br/>Show 'Sending...' state"
    
    ChatUI->>API: "Build request body<br/>{ user_input, conversation_id }"
    
    ChatUI->>SSE: "connect(requestBody)"
    SSE->>Backend: "POST /agent/stream"
    
    Backend-->>SSE: "Start SSE stream"
    
    SSE->>ChatUI: "isStreaming = true"
    ChatUI->>Input: "Show streaming state"
    
    loop "Streaming response"
        Backend->>SSE: "SSE events"
        SSE->>ChatUI: "Update UI"
        ChatUI->>User: "Display real-time updates"
    end
    
    Backend->>SSE: "Stream complete"
    SSE->>ChatUI: "isStreaming = false"
    ChatUI->>Input: "Re-enable input<br/>Clear field"
```

**Sources**: [frontend/src/hooks/use-sse.ts:70-82](), [frontend/src/lib/sse-client.ts:73-88]()

### Request Body Structure

When submitting a message, the chat UI constructs a request body containing:

```typescript
{
  user_input: string,           // User's message text
  conversation_id?: string,     // Existing conversation (if continuing)
  agent_name: string,           // Target agent from URL parameter
  thread_id?: string,           // Optional thread to continue
  context?: Record<string, any> // Optional additional context
}
```

This body is passed to `useSSE.connect()` [frontend/src/hooks/use-sse.ts:70-78](), which forwards it to the SSE client [frontend/src/lib/sse-client.ts:73]() for the POST request to `/agent/stream`.

**Sources**: [frontend/src/hooks/use-sse.ts:14, 70-78](), [frontend/src/lib/sse-client.ts:101-112]()

---

## Connection State Management

The chat interface displays different UI states based on the SSE connection status:

### Ready States

The `SSEReadyState` enum [frontend/src/lib/sse-client.ts:33-37]() defines three connection states:

| State | Value | UI Behavior | User Actions |
|-------|-------|-------------|--------------|
| `CONNECTING` | 0 | Show "Connecting..." spinner | Disable input |
| `OPEN` | 1 | Show streaming indicator | Disable input, show stop button |
| `CLOSED` | 2 | Enable input field | Allow new messages |

State transitions trigger the `onStateChange` handler [frontend/src/lib/sse-client.ts:30](), which updates the `isStreaming` boolean in the `useSSE` hook [frontend/src/hooks/use-sse.ts:45-49]().

**Sources**: [frontend/src/lib/sse-client.ts:33-37, 49-54](), [frontend/src/hooks/use-sse.ts:45-49]()

### Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> CLOSED: "Initial state"
    
    CLOSED --> CONNECTING: "connect() called"
    CONNECTING --> OPEN: "HTTP 200 received"
    CONNECTING --> CLOSED: "Timeout / Error"
    
    OPEN --> CLOSED: "Stream ends / close() called"
    OPEN --> CLOSED: "Network error"
    
    CLOSED --> [*]: "Component unmounts"
    
    note right of CONNECTING
        Timeout: 30 seconds
        (configurable)
    end note
    
    note right of OPEN
        Reading stream
        Processing events
    end note
```

**Sources**: [frontend/src/lib/sse-client.ts:33-37, 49-54, 73-151]()

The SSE client manages state transitions internally [frontend/src/lib/sse-client.ts:49-54]() and notifies React components via the `onStateChange` callback. The chat UI responds by updating input field states, showing/hiding loading indicators, and enabling/disabling user interactions.

**Sources**: [frontend/src/lib/sse-client.ts:49-54](), [frontend/src/hooks/use-sse.ts:45-49]()

---

## Error Handling in Chat

### Error Types

The chat interface handles three categories of errors:

**1. Connection Errors**

Occur during SSE handshake or stream reading [frontend/src/lib/sse-client.ts:130-150](). Handled by the `onError` callback [frontend/src/hooks/use-sse.ts:57-59](), which typically displays an error toast to the user.

**2. Timeout Errors**

Triggered if the SSE connection doesn't establish within the timeout period (default 30 seconds) [frontend/src/lib/sse-client.ts:64, 95-98](). The connection is aborted and the error is reported through `onError`.

**3. Parsing Errors**

Occur when SSE event data cannot be parsed as JSON [frontend/src/lib/sse-client.ts:213-223](). These are logged to the console as warnings but don't close the connection.

### Error Recovery

When an error occurs:

1. The SSE state transitions to `CLOSED` [frontend/src/lib/sse-client.ts:132]()
2. The chat UI displays an error message
3. The input field is re-enabled
4. The user can retry by submitting a new message, which establishes a fresh connection

**Sources**: [frontend/src/lib/sse-client.ts:64, 95-98, 130-150, 213-223](), [frontend/src/hooks/use-sse.ts:57-59]()

---

