<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · extra page Chat Interface · fetched 2026-11-22 -->

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lennys-memory/frontend/src/app/page.tsx](examples/lennys-memory/frontend/src/app/page.tsx)
- [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx](examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx)
- [examples/lennys-memory/frontend/src/components/chat/Message.tsx](examples/lennys-memory/frontend/src/components/chat/Message.tsx)
- [examples/lennys-memory/frontend/src/components/chat/MessageList.tsx](examples/lennys-memory/frontend/src/components/chat/MessageList.tsx)
- [examples/lennys-memory/frontend/src/components/chat/PromptInput.tsx](examples/lennys-memory/frontend/src/components/chat/PromptInput.tsx)
- [examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx](examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx)
- [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx](examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx)
- [examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx](examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx)
- [examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx](examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx)
- [examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx](examples/lennys-memory/frontend/src/components/onboarding/WelcomeModal.tsx)
- [examples/lennys-memory/frontend/src/hooks/useChat.ts](examples/lennys-memory/frontend/src/hooks/useChat.ts)
- [examples/lennys-memory/frontend/src/hooks/useQuickStart.ts](examples/lennys-memory/frontend/src/hooks/useQuickStart.ts)
- [examples/lennys-memory/frontend/tsconfig.tsbuildinfo](examples/lennys-memory/frontend/tsconfig.tsbuildinfo)

</details>



This document describes the frontend chat interface components in the Lenny's Memory demo application, including the main chat container, Server-Sent Events (SSE) stream consumption, sidebar navigation, and memory context panel.

For information about visualization components (maps, graphs, entity cards), see [Visualization Components](#4.3.2). For layout and styling details, see [Layout and Styling System](#4.3.3). For backend API routes that power the chat interface, see [API Routes and SSE Streaming](#4.2.2).

---

## Component Architecture

The chat interface is composed of several React components orchestrated by the main `Home` page ([examples/lennys-memory/frontend/src/app/page.tsx:13]()). It utilizes a custom `useChat` hook to manage the lifecycle of conversations and streaming responses.

**Component Hierarchy**

```mermaid
graph TB
    Page["page.tsx (Home)"]
    AppLayout["AppLayout<br/>Shell with navigation"]
    ChatContainer["ChatContainer<br/>Main chat area"]
    Sidebar["Sidebar<br/>Thread management"]
    MemoryContext["MemoryContextPanel<br/>Agent context & help"]
    
    MessageList["MessageList<br/>Scrollable messages"]
    PromptInput["PromptInput<br/>Text input area"]
    Message["Message<br/>Individual role-based message"]
    ToolCallDisplay["ToolCallDisplay<br/>Tool execution UI"]
    
    Page --> AppLayout
    AppLayout --> Sidebar
    Page --> ChatContainer
    Page --> MemoryContext
    
    ChatContainer --> MessageList
    ChatContainer --> PromptInput
    MessageList --> Message
    Message --> ToolCallDisplay
```

**Sources:** [examples/lennys-memory/frontend/src/app/page.tsx:1-87](), [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:1-266]()

---

## ChatContainer Component

The `ChatContainer` ([examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:64]()) manages the core interaction area. It handles the "Empty State" by displaying suggested prompts and manages auto-scrolling as messages arrive.

**Key Features:**
- **Suggested Prompts**: A 2x2 or 2x3 grid of buttons (depending on screen size) that allows users to trigger pre-defined queries ([examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:21-54]()).
- **Auto-Scroll**: Uses a `useRef` and `useEffect` hook to ensure the scroll area stays at the bottom when the `messages` array updates ([examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:79-83]()).
- **Error Display**: Renders a dismissible `Alert` if an error occurs during API communication ([examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:88-107]()).

**Sources:** [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:64-107](), [examples/lennys-memory/frontend/src/components/chat/ChatContainer.tsx:152-208]()

---

## Message Handling and Tool Execution

Messages are rendered via the `Message` component ([examples/lennys-memory/frontend/src/components/chat/Message.tsx:14]()), which supports Markdown rendering for text and specialized UI for tool calls.

### ToolCallDisplay
When the agent executes a tool, the `ToolCallDisplay` component ([examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx:92]()) provides:
1. **Status Indicators**: Shows `pending`, `success`, or `error` badges ([examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx:157-159]()).
2. **Execution Timing**: Displays the `duration_ms` of the tool execution ([examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx:160-164]()).
3. **Argument Previews**: Priority keys like `query`, `entity_name`, or `speaker` are extracted to show a compact summary in the header ([examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx:32-80]()).
4. **Result Cards**: Invokes the `ToolResultCard` registry to render data-specific visualizations (e.g., Maps for location tools) ([examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx:15]()).

**Sources:** [examples/lennys-memory/frontend/src/components/chat/Message.tsx:117-154](), [examples/lennys-memory/frontend/src/components/chat/ToolCallDisplay.tsx:32-164]()

---

## SSE Stream Consumption

The `useChat` hook ([examples/lennys-memory/frontend/src/hooks/useChat.ts:14]()) is responsible for consuming the Server-Sent Events (SSE) stream from the backend `streamChat` function.

**Data Flow: Stream Processing**

```mermaid
sequenceDiagram
    participant useChat["useChat.ts"]
    participant API["api.ts (streamChat)"]
    participant UI["React State (messages)"]

    useChat->>API: POST /api/chat
    loop For each SSEEvent
        API-->>useChat: { type, content/args/result }
        alt type == "token"
            useChat->>UI: Append content to current assistant message
        else type == "tool_call"
            useChat->>UI: Create new ToolCall entry with "pending" status
        else type == "tool_result"
            useChat->>UI: Update ToolCall with "success" and result data
        else type == "error"
            useChat->>UI: Set error state and stop streaming
        end
    end
```

**Implementation Details:**
- **Thread Management**: Automatically creates a new thread via `api.threads.create()` if `threadId` is not present ([examples/lennys-memory/frontend/src/hooks/useChat.ts:197-202]()).
- **Abort Signals**: Uses `AbortController` to cancel in-flight streams if a new message is sent or the conversation is reset ([examples/lennys-memory/frontend/src/hooks/useChat.ts:62-65]()).
- **Map-based Tracking**: Uses an internal `toolCallsMap` to update specific tool results by ID as they arrive asynchronously in the stream ([examples/lennys-memory/frontend/src/hooks/useChat.ts:92-149]()).

**Sources:** [examples/lennys-memory/frontend/src/hooks/useChat.ts:14-226]()

---

## Sidebar and Navigation

The `Sidebar` ([examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:34]()) provides conversation history and branding.

- **Thread Switching**: Users can select previous conversations from the `Quick Start` section ([examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:102-123]()).
- **New Conversation**: Resets the `messages` array and generates a new thread ID ([examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:63-73]()).
- **Responsive Layout**: On mobile, the sidebar is wrapped in a `Drawer` component ([examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:79-107]()).

**Sources:** [examples/lennys-memory/frontend/src/components/layout/Sidebar.tsx:34-124](), [examples/lennys-memory/frontend/src/components/layout/AppLayout.tsx:58-107]()

---

## Memory Context Panel

The `MemoryContextPanel` ([examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx:186]()) acts as a reference guide for the agent's capabilities.

- **Agent Capabilities**: Explains the multi-stage memory architecture (Short-Term, Long-Term, Reasoning) ([examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx:200-243]()).
- **Tool Catalog**: Lists all 19 tools available to the agent, categorized by domain (Podcast, Entities, Locations, Memory) ([examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx:36-108]()).
- **Visualization Reference**: Describes which `ToolCallCard` (e.g., `MapCard`, `GraphCard`) is triggered by specific tool names ([examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx:111-179]()).

**Sources:** [examples/lennys-memory/frontend/src/components/memory/MemoryContext.tsx:36-243]()

---

