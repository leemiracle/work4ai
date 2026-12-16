<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/ai-chat-ui · page 4 Frontend Development · fetched 2026-11-25 -->

# Frontend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package.json](package.json)
- [src/Chat.tsx](src/Chat.tsx)
- [vite.config.ts](vite.config.ts)

</details>



## Purpose and Scope

This document provides a comprehensive guide to the frontend development aspects of the Pydantic AI Chat UI. It covers the React-based chat interface, including the build system, component architecture, styling approach, and state management patterns. The frontend is a single-page application (SPA) that provides an interactive chat interface for communicating with Pydantic AI agents.

For backend development topics, see [Backend Development](#5). For specific deployment and build process details, see [Build Process](#7.1).

## Technology Stack

The frontend is built using modern web technologies centered around React 19 and TypeScript. The following table summarizes the core technologies and their purposes:

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 19.2.1 | UI framework for component-based interface |
| TypeScript | ~5.8.3 | Type-safe development |
| Vite | 7.2.6 | Build tool and dev server |
| @ai-sdk/react | 2.0.106 | AI chat integration with streaming support |
| @tanstack/react-query | 5.90.11 | Data fetching and caching |
| Radix UI | Various | Accessible UI primitives |
| TailwindCSS | 4.1.17 | Utility-first CSS framework |
| Zod | 4.1.13 | Runtime type validation |

**Sources:** [package.json:1-96]()

## Development Environment

### Running the Development Server

The frontend development server is managed through pnpm scripts defined in [package.json:15-24](). The primary command is:

```bash
pnpm run dev
```

This starts Vite on port 5173 (default) with the `BACKEND_PORT` environment variable set to 38001. Vite automatically proxies all `/api/*` requests to the backend server running on that port.

To run the backend simultaneously:

```bash
pnpm run dev:server
```

### Build and Type Checking

| Command | Purpose |
|---------|---------|
| `pnpm run typecheck` | Run TypeScript compiler without emitting files |
| `pnpm run build` | Compile TypeScript and build production bundle |
| `pnpm run preview` | Preview production build locally |
| `pnpm run lint` | Run ESLint on codebase |
| `pnpm run format` | Format code with Prettier |

**Sources:** [package.json:15-24]()

## Frontend Architecture Overview

The following diagram shows how the frontend components and systems relate to each other:

```mermaid
graph TB
    subgraph "Entry Point"
        index_html["index.html"]
        main_tsx["src/main.tsx"]
    end
    
    subgraph "Root Component"
        App_tsx["App.tsx<br/>Root Component"]
        Providers["QueryClientProvider<br/>ThemeProvider<br/>SidebarProvider"]
    end
    
    subgraph "Main Layout"
        AppSidebar["AppSidebar.tsx<br/>Conversation History"]
        Chat_tsx["Chat.tsx<br/>Main Chat Interface"]
    end
    
    subgraph "Chat Sub-Components"
        PromptInput["PromptInput<br/>User Input System"]
        Conversation["Conversation<br/>Message Display"]
        Part_tsx["Part.tsx<br/>Message Part Renderer"]
    end
    
    subgraph "State & Data"
        useChat["useChat Hook<br/>@ai-sdk/react"]
        useQuery["useQuery Hook<br/>@tanstack/react-query"]
        localStorage["localStorage<br/>Persistence"]
        conversationIdHook["useConversationIdFromUrl<br/>URL-based routing"]
    end
    
    subgraph "API Layer"
        api_chat["/api/chat<br/>Streaming endpoint"]
        api_configure["/api/configure<br/>Models & Tools"]
    end
    
    index_html --> main_tsx
    main_tsx --> App_tsx
    App_tsx --> Providers
    Providers --> AppSidebar
    Providers --> Chat_tsx
    
    Chat_tsx --> PromptInput
    Chat_tsx --> Conversation
    Conversation --> Part_tsx
    
    Chat_tsx --> useChat
    Chat_tsx --> useQuery
    Chat_tsx --> conversationIdHook
    Chat_tsx --> localStorage
    
    useChat --> api_chat
    useQuery --> api_configure
    
    AppSidebar --> localStorage
```

**Sources:** [src/Chat.tsx:1-280]()

## Request Proxying and API Integration

During development, Vite proxies API requests to the backend server. The configuration is defined in [vite.config.ts:17-24]():

```mermaid
sequenceDiagram
    participant Browser
    participant ViteDev["Vite Dev Server<br/>localhost:5173"]
    participant Backend["Backend Server<br/>localhost:38001"]
    
    Browser->>ViteDev: "GET /api/configure"
    ViteDev->>Backend: "Proxy to localhost:38001/api/configure"
    Backend-->>ViteDev: "JSON response"
    ViteDev-->>Browser: "JSON response"
    
    Browser->>ViteDev: "POST /api/chat"
    ViteDev->>Backend: "Proxy to localhost:38001/api/chat"
    Backend-->>ViteDev: "Stream response chunks"
    ViteDev-->>Browser: "Stream response chunks"
```

The `BACKEND_PORT` environment variable (default 38001) configures the proxy target. In production, the frontend is served from a CDN and makes requests directly to the deployed backend.

**Sources:** [vite.config.ts:1-26](), [package.json:21]()

## Core Component Architecture

The frontend follows a component-based architecture with clear separation of concerns:

### Component Hierarchy

```mermaid
graph TD
    App["App.tsx"]
    
    App --> AppSidebar["AppSidebar<br/>components/AppSidebar.tsx"]
    App --> SidebarInset["SidebarInset<br/>Layout wrapper"]
    
    SidebarInset --> SidebarTrigger["SidebarTrigger<br/>Toggle button"]
    SidebarInset --> Chat["Chat.tsx<br/>Main interface"]
    
    Chat --> Conversation_comp["Conversation<br/>ai-elements/conversation"]
    Chat --> PromptInput_comp["PromptInput<br/>ai-elements/prompt-input"]
    
    Conversation_comp --> ConversationContent["ConversationContent<br/>Message container"]
    Conversation_comp --> ConversationScrollButton["ConversationScrollButton<br/>Auto-scroll control"]
    
    ConversationContent --> Part["Part.tsx<br/>Message renderer"]
    
    Part --> UserMessage["UserMessage<br/>ai-elements/user-message"]
    Part --> AssistantMessage["AssistantMessage<br/>ai-elements/assistant-message"]
    Part --> Reasoning_comp["Reasoning<br/>ai-elements/reasoning"]
    Part --> ToolCall["ToolCall<br/>ai-elements/tool-call"]
    
    PromptInput_comp --> PromptInputTextarea["Textarea<br/>Input field"]
    PromptInput_comp --> PromptInputToolbar["Toolbar<br/>Controls"]
    
    PromptInputToolbar --> PromptInputModelSelect["ModelSelect<br/>Model picker"]
    PromptInputToolbar --> PromptInputTools["Tools<br/>Tool toggles"]
    PromptInputToolbar --> PromptInputSubmit["Submit<br/>Send button"]
```

**Sources:** [src/Chat.tsx:1-280]()

## State Management Patterns

The frontend uses multiple state management approaches depending on the data type and lifecycle:

### State Management Overview

| State Type | Management Approach | Storage Location | Purpose |
|------------|---------------------|------------------|---------|
| Chat Messages | `useChat` hook | Memory + localStorage | Current conversation state |
| Remote Configuration | `useQuery` hook | React Query cache | Models and tools configuration |
| UI State | `useState` hooks | Component memory | Input values, selections, toggles |
| Conversation ID | Custom hook + URL | URL pathname | Active conversation routing |
| Conversation List | localStorage | Browser storage | Conversation history |

### Chat State Flow

```mermaid
graph LR
    subgraph "User Actions"
        UserInput["User types message"]
        UserSubmit["User submits form"]
    end
    
    subgraph "Chat Component State"
        input_state["input: string<br/>useState"]
        model_state["model: string<br/>useState"]
        tools_state["enabledTools: string[]<br/>useState"]
        messages_state["messages<br/>useChat"]
    end
    
    subgraph "Persistence Layer"
        throttled["throttledMessages<br/>useThrottle 500ms"]
        localStorage_save["localStorage.setItem<br/>conversationId"]
    end
    
    subgraph "API Communication"
        sendMessage["sendMessage()<br/>POST /api/chat"]
        streaming["Streaming response"]
    end
    
    UserInput --> input_state
    UserSubmit --> sendMessage
    
    input_state --> sendMessage
    model_state --> sendMessage
    tools_state --> sendMessage
    
    sendMessage --> streaming
    streaming --> messages_state
    
    messages_state --> throttled
    throttled --> localStorage_save
```

The `useChat` hook from `@ai-sdk/react` manages the core chat functionality including message streaming, error handling, and regeneration. Messages are throttled with a 500ms delay before persisting to localStorage to avoid excessive writes during streaming.

**Sources:** [src/Chat.tsx:54-124]()

## Component Communication Patterns

### Configuration Loading

The frontend fetches available models and tools from the backend at startup:

```mermaid
sequenceDiagram
    participant Chat["Chat.tsx"]
    participant useQuery["useQuery Hook"]
    participant API["/api/configure"]
    participant Backend["Backend Server"]
    
    Chat->>useQuery: "queryKey: ['models']"
    useQuery->>API: "GET /api/configure"
    API->>Backend: "Request config"
    Backend-->>API: "RemoteConfig JSON"
    API-->>useQuery: "Cache response"
    useQuery-->>Chat: "configQuery.data"
    
    Chat->>Chat: "Set default model<br/>from config.models[0]"
    Chat->>Chat: "Filter availableTools<br/>based on model"
```

The `RemoteConfig` interface defines the configuration structure:

- `models`: Array of `ModelConfig` with `id`, `name`, and `builtinTools`
- `builtinTools`: Array of `BuiltinTool` with `name` and `id`

**Sources:** [src/Chat.tsx:32-52](), [src/Chat.tsx:63-72]()

### Conversation Persistence

Conversations are stored in localStorage using two mechanisms:

1. **Message Storage**: Full message arrays stored by conversation ID
2. **Conversation Index**: List of conversations with metadata in `conversationIds` key

```mermaid
graph TB
    subgraph "localStorage Keys"
        conversationIds["conversationIds<br/>Array of ConversationEntry"]
        conv1["/{nanoid}<br/>Message array"]
        conv2["/{nanoid}<br/>Message array"]
        conv3["/{nanoid}<br/>Message array"]
    end
    
    subgraph "ConversationEntry Structure"
        entry_structure["id: string<br/>firstMessage: string<br/>timestamp: number"]
    end
    
    conversationIds --> entry_structure
    conversationIds -.->|"references"| conv1
    conversationIds -.->|"references"| conv2
    conversationIds -.->|"references"| conv3
```

When starting a new conversation, the system:
1. Generates a new conversation ID using `nanoid()`
2. Updates the URL to `/{conversationId}`
3. Saves a `ConversationEntry` to the `conversationIds` array
4. Dispatches a `local-storage-change` event for sidebar updates

**Sources:** [src/Chat.tsx:86-112](), [src/Chat.tsx:264-279]()

## Key Hooks and Utilities

### useChat Hook Integration

The `useChat` hook from `@ai-sdk/react` provides the core chat functionality:

```typescript
const { messages, sendMessage, status, setMessages, regenerate, error } = useChat()
```

Key methods and properties:
- `messages`: Array of message objects with `id`, `role`, and `parts`
- `sendMessage(text, options)`: Sends a message with custom body parameters
- `status`: Current state (`'idle'`, `'submitted'`, `'streaming'`, `'error'`)
- `setMessages()`: Directly set the message array (used for localStorage loading)
- `regenerate({ messageId })`: Regenerate a specific message
- `error`: Error object if request fails

**Sources:** [src/Chat.tsx:58]()

### useConversationIdFromUrl Hook

Custom hook that manages the conversation ID based on URL pathname:

```typescript
const [conversationId, setConversationId] = useConversationIdFromUrl()
```

This hook synchronizes the conversation state with the browser URL, enabling:
- Direct linking to conversations
- Browser back/forward navigation
- URL-based conversation loading

**Sources:** [src/Chat.tsx:60]()

## Component Structure Deep Dive

### Chat Component Responsibilities

The `Chat` component ([src/Chat.tsx:54-258]()) serves as the main orchestrator with these responsibilities:

1. **State Management**: Manages input, model selection, enabled tools, and messages
2. **Configuration Loading**: Fetches models and tools via `useQuery`
3. **Message Persistence**: Saves messages to localStorage with throttling
4. **Form Handling**: Processes user submissions and creates new conversations
5. **Rendering**: Composes UI from sub-components (`Conversation`, `PromptInput`, `Part`)

### Message Rendering with Part Component

The `Part` component handles rendering different message part types. Each message can contain multiple parts:

```mermaid
graph TD
    Message["Message Object"]
    
    Message --> UserPart["role: 'user'<br/>→ UserMessage"]
    Message --> AssistantPart["role: 'assistant'"]
    
    AssistantPart --> TextPart["type: 'text'<br/>→ AssistantMessage"]
    AssistantPart --> ToolCallPart["type: 'tool-call'<br/>→ ToolCall"]
    AssistantPart --> ToolResultPart["type: 'tool-result'<br/>→ ToolCall"]
    AssistantPart --> ReasoningPart["type: 'reasoning'<br/>→ Reasoning"]
    AssistantPart --> SourcePart["type: 'source-url'<br/>→ Sources"]
```

**Sources:** [src/Chat.tsx:139-164]()

## Subsection Overview

This document provides a high-level overview of frontend development. For detailed information on specific topics:

- **Build System Configuration**: See [Build System](#4.1) for Vite configuration, TypeScript setup, and build optimization
- **Main Chat Interface**: See [Main Chat Interface](#4.2) for detailed explanation of the Chat component implementation
- **UI Component Library**: See [UI Component Library](#4.3) for documentation of reusable components and patterns
- **Styling & Theming**: See [Styling & Theming](#4.4) for TailwindCSS configuration, theme system, and CSS utilities
- **State Management**: See [State Management](#4.5) for in-depth coverage of state management patterns and hooks

---

