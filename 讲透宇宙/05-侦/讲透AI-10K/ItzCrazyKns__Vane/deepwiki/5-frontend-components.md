<!-- source: DeepWiki mcp.deepwiki.com · repo ItzCrazyKns/Vane · page 5 Frontend Components · fetched 2026-11-19 -->

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [next-env.d.ts](next-env.d.ts)
- [src/components/Chat.tsx](src/components/Chat.tsx)
- [src/components/MessageInput.tsx](src/components/MessageInput.tsx)

</details>



This document provides an overview of Vane's frontend architecture, focusing on the React component structure, state management patterns, and client-side data flow. The frontend is built with Next.js 14 using the App Router and implements real-time streaming updates through Server-Sent Events (SSE).

For detailed information about specific subsystems:
- Chat state management and message lifecycle: see [Chat Interface](#5.1)
- Message rendering with citations and blocks: see [Message Rendering](#5.2)
- Settings UI and model configuration: see [Settings and Configuration UI](#5.3)
- Widget components and empty states: see [Widgets and Empty States](#5.4)

## Architecture Overview

Vane's frontend follows a centralized state management pattern using React Context. The `useChat` hook provides a single source of truth for all chat-related state, while individual components handle presentation and user interaction. The architecture prioritizes real-time responsiveness through streaming updates and optimistic UI patterns.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Next.js Pages"
        HomePage["page.tsx<br/>Route: /"]
        ChatPage["c/[chatId]/page.tsx<br/>Route: /c/:chatId"]
    end
    
    subgraph "Context Provider"
        ChatProvider["ChatProvider<br/>Context boundary"]
        useChat["useChat()<br/>State hook"]
    end
    
    subgraph "Main Components"
        ChatWindow["ChatWindow<br/>Main container"]
        EmptyChat["EmptyChat<br/>Initial state"]
        Chat["Chat<br/>Conversation view"]
        Navbar["Navbar<br/>Top navigation"]
        Sidebar["Sidebar<br/>Navigation bar"]
    end
    
    subgraph "Message Components"
        MessageBox["MessageBox<br/>Individual message"]
        MessageBoxLoading["MessageBoxLoading<br/>Loading skeleton"]
        MessageInput["MessageInput<br/>Follow-up input"]
        EmptyChatMessageInput["EmptyChatMessageInput<br/>Initial input"]
    end
    
    subgraph "Input Actions"
        Optimization["Optimization<br/>Mode selector"]
        Sources["Sources<br/>Source selector"]
        Attach["Attach<br/>File upload"]
        ChatModelSelector["ChatModelSelector<br/>Model picker"]
    end
    
    HomePage --> Sidebar
    ChatPage --> Sidebar
    Sidebar --> ChatWindow
    
    ChatWindow --> ChatProvider
    ChatProvider --> useChat
    
    useChat --> ChatWindow
    ChatWindow --> EmptyChat
    ChatWindow --> Chat
    ChatWindow --> Navbar
    
    Chat --> MessageBox
    Chat --> MessageBoxLoading
    Chat --> MessageInput
    
    EmptyChat --> EmptyChatMessageInput
    
    MessageInput --> Attach
    EmptyChatMessageInput --> Optimization
    EmptyChatMessageInput --> Sources
    EmptyChatMessageInput --> ChatModelSelector
    EmptyChatMessageInput --> Attach
```

**Sources:**
- [src/components/Sidebar.tsx:29-134]()
- [src/components/ChatWindow.tsx:1-76]()
- [src/components/Chat.tsx:9-108]()
- [src/lib/hooks/useChat.tsx:270-842]()

## State Management with useChat

The `useChat` hook centralizes all chat-related state and provides a consistent interface for components to interact with chat functionality. It manages message history, streaming updates, model configuration, and file attachments. For details, see [Chat Interface](#5.1).

### ChatContext Interface

| State Property | Type | Purpose |
|----------------|------|---------|
| `messages` | `Message[]` | Raw message data from backend |
| `sections` | `Section[]` | Computed sections with parsed content |
| `chatHistory` | `[string, string][]` | Conversation history for LLM context |
| `files` | `File[]` | Attached files metadata |
| `sources` | `string[]` | Selected search sources (web, academic, etc.) |
| `optimizationMode` | `string` | Research mode (speed, balanced, quality) |
| `loading` | `boolean` | Message submission in progress |
| `messageAppeared` | `boolean` | First content block received |
| `isReady` | `boolean` | App initialized and ready |
| `chatModelProvider` | `ChatModelProvider` | Selected chat model |

**Sources:**
- [src/lib/hooks/useChat.tsx:31-62]()
- [src/lib/hooks/useChat.tsx:316-403]()

### Data Flow: User Input to UI Update

```mermaid
sequenceDiagram
    participant User
    participant Input["MessageInput"]
    participant Hook["useChat hook"]
    participant API["POST /api/chat"]
    participant SSE["SSE Stream"]
    participant Handler["getMessageHandler"]
    participant State["React State"]
    participant UI["MessageBox"]
    
    User->>Input: "Type message & submit"
    Input->>Hook: "sendMessage(content)"
    
    Note over Hook: "Create optimistic message"
    Hook->>State: "setMessages([...prev, newMsg])"
    State->>UI: "Render loading state"
    
    Hook->>API: "POST /api/chat"
    API-->>SSE: "Open SSE connection"
    
    loop "For each SSE event"
        SSE->>Handler: "data event"
        
        alt "type: 'block'"
            Handler->>State: "setMessages(add/update block)"
        else "type: 'updateBlock'"
            Handler->>State: "applyPatch(blockId, patch)"
        else "type: 'messageEnd'"
            Handler->>State: "setMessages(status='completed')"
            Handler->>State: "setLoading(false)"
        end
    end
    
    UI-->>User: "Display complete response"
```

**Sources:**
- [src/lib/hooks/useChat.tsx:714-806]()
- [src/lib/hooks/useChat.tsx:550-712]()
- [src/components/MessageInput.tsx:49-62]()

## Core Components

### ChatWindow

The root component that coordinates the overall chat interface. It handles three states: loading, error, and ready with conditional rendering based on message presence. It wraps the application logic in the `ChatProvider`.

**Sources:**
- [src/components/ChatWindow.tsx:36-76]()

### Chat Component

The `Chat` component, defined in [src/components/Chat.tsx](), is responsible for rendering the main conversation history. It iterates over the `sections` provided by the `useChat` hook to display individual `MessageBox` components. This component also manages the auto-scrolling behavior to keep the latest messages in view and dynamically adjusts the `MessageInput` width.

**Key Features:**
- Maps `sections` to `MessageBox` components [src/components/Chat.tsx:63-79]().
- Implements auto-scroll to the latest message via `messageEnd` ref [src/components/Chat.tsx:46-59]().
- Dynamically calculates `dividerWidth` to ensure the input field aligns with the chat content [src/components/Chat.tsx:17-44]().

**Sources:**
- [src/components/Chat.tsx:9-108]()

### MessageBox

The primary container for displaying an individual message and its associated metadata (sources, steps, answer, widgets). For details, see [Message Rendering](#5.2).

**Key Features:**
- **Markdown Rendering**: Uses `markdown-to-jsx` with custom overrides for `CodeBlock`, `Citation`, and `ThinkBox` [src/components/MessageBox.tsx:77-104]().
- **Source Display**: Renders source blocks at the top of the assistant's response [src/components/MessageBox.tsx:119-129]().
- **Research Steps**: Displays the internal thought process via `AssistantSteps` [src/components/MessageBox.tsx:131-144]().
- **Widget Dispatch**: Uses the `Renderer` component to display dynamic widgets (weather, stocks, etc.) [src/components/MessageBox.tsx:160]().

**Sources:**
- [src/components/MessageBox.tsx:42-234]()

### Message Input Components

Vane uses two distinct input components depending on context:

| Component | Usage | Features |
|-----------|-------|----------|
| `EmptyChatMessageInput` | Initial message in new chat | Multi-line textarea, all action buttons (Optimization, Sources, ModelSelector, Attach) |
| `MessageInput` | Follow-up messages | Adaptive single/multi-line mode, minimal UI (only Attach) [src/components/MessageInput.tsx:63-66]() |

The `MessageInput` component, located at [src/components/MessageInput.tsx](), handles user input for follow-up messages. It integrates with the `useChat` hook to send messages and manages its own internal state for the input field. It dynamically switches between single-line and multi-line modes based on content, and includes an `AttachSmall` component for file attachments.

**Sources:**
- [src/components/MessageInput.tsx:1-102]()

### Navbar and Sidebar

- **Sidebar**: Provides persistent navigation between Home, Discover, and Library [src/components/Sidebar.tsx:33-52](). It also contains the `SettingsButton` [src/components/Sidebar.tsx:104]().
- **Navbar**: Displays the current chat title and provides export options (Markdown, PDF) [src/components/Navbar.tsx:30-197]().

**Sources:**
- [src/components/Sidebar.tsx:29-134]()
- [src/components/Navbar.tsx:199-310]()

## Message State and Lifecycle

### Message and Section Types

The frontend distinguishes between raw message data and computed sections for rendering:

```typescript
// Raw message from backend
interface Message {
  messageId: string;
  chatId: string;
  backendId: string;
  query: string;
  responseBlocks: Block[];
  status: 'answering' | 'completed' | 'error';
  createdAt: Date;
}

// Computed section for rendering (derived via useMemo)
interface Section {
  message: Message;
  widgets: Widget[];
  parsedTextBlocks: string[];
  speechMessage: string;
  thinkingEnded: boolean;
}
```

**Sources:**
- [src/lib/hooks/useChat.tsx:22-29]()
- [src/lib/hooks/useChat.tsx:316-403]()

## Real-Time Streaming Updates

### SSE Event Handling

The `getMessageHandler` function processes SSE events. It uses RFC 6902 JSON patches for efficient partial updates to research blocks and message content.

| Event Type | Action |
|------------|--------|
| `block` | Appends a new data block to the message [src/lib/hooks/useChat.tsx:578-611](). |
| `updateBlock` | Applies a JSON patch to an existing block [src/lib/hooks/useChat.tsx:613-630](). |
| `messageEnd` | Finalizes the message and triggers follow-up suggestions [src/lib/hooks/useChat.tsx:645-699](). |

**Sources:**
- [src/lib/hooks/useChat.tsx:550-712]()

## Configuration Management

### Model Provider Selection

The frontend fetches available providers from the backend and manages user preferences in `localStorage`. For details, see [Settings and Configuration UI](#5.3).

- **Provider Sync**: `checkConfig` fetches active providers and validates stored selections [src/lib/hooks/useChat.tsx:80-172]().
- **Persistence**: Selections are saved to `localStorage` to persist across sessions [src/lib/hooks/useChat.tsx:463-471]().

**Sources:**
- [src/lib/hooks/useChat.tsx:80-172]()
- [src/lib/hooks/useChat.tsx:463-471]()

---

