<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/ai-chat-ui · page 3 Architecture · fetched 2026-11-25 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agent/chatbot/server.py](agent/chatbot/server.py)
- [agent/pyproject.toml](agent/pyproject.toml)
- [package.json](package.json)
- [src/Chat.tsx](src/Chat.tsx)

</details>



This document provides a high-level overview of the system architecture for the Pydantic AI Chat UI, explaining how the major components are structured and how they interact. The system is composed of two main layers: a React-based frontend chat interface and a Python backend powered by Pydantic AI.

For detailed information about specific architectural layers, see:
- Frontend component structure and state management: [Frontend Architecture](#3.1)
- Backend server, agent configuration, and tools: [Backend Architecture](#3.2)
- API protocols, streaming, and data persistence: [Communication & Data Flow](#3.3)

## System Components

The system consists of two independent but coordinated applications:

| Component | Technology | Entry Point | Port |
|-----------|-----------|-------------|------|
| **Frontend** | React 19 + Vite 7 | `src/main.tsx` | 5173 (dev) |
| **Backend** | Python + Starlette | `agent/chatbot/server.py` | 38001 |

The frontend communicates with the backend exclusively through HTTP APIs under the `/api` path. During development, Vite proxies these requests to the backend server [vite.config.ts]().

**Sources:** [package.json:1-96](), [agent/pyproject.toml:1-27](), [agent/chatbot/server.py:1-29]()

## High-Level Architecture

```mermaid
graph TB
    subgraph Browser["Browser Environment"]
        MainTsx["main.tsx<br/>Application Entry"]
        AppTsx["App.tsx<br/>Root Component"]
        ChatTsx["Chat.tsx<br/>Main Chat Interface"]
        localStorage["localStorage<br/>Conversation Persistence"]
    end
    
    subgraph ViteDev["Vite Dev Server :5173"]
        ViteProxy["Proxy<br/>/api/* → :38001"]
        StaticAssets["Static Assets<br/>HTML/JS/CSS"]
    end
    
    subgraph PythonBackend["Python Backend :38001"]
        ServerPy["server.py<br/>Starlette App"]
        AgentPy["agent.py<br/>Pydantic AI Agent"]
        ToWeb["agent.to_web()<br/>API Generator"]
    end
    
    subgraph DataSources["Data Layer"]
        LanceDB["LanceDB<br/>Vector Store"]
        LLMProviders["LLM APIs<br/>Anthropic/OpenAI/Google"]
    end
    
    MainTsx --> AppTsx
    AppTsx --> ChatTsx
    ChatTsx --> localStorage
    
    ChatTsx -->|"POST /api/chat"| ViteProxy
    ChatTsx -->|"GET /api/configure"| ViteProxy
    
    ViteProxy --> ServerPy
    StaticAssets --> Browser
    
    ServerPy --> ToWeb
    ToWeb --> AgentPy
    
    AgentPy --> LanceDB
    AgentPy --> LLMProviders
```

**Sources:** [src/Chat.tsx:1-280](), [agent/chatbot/server.py:1-29](), [package.json:21-24]()

## Technology Stack

### Frontend Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Framework** | React 19 | UI component library |
| **Build Tool** | Vite 7 | Development server and bundler |
| **Chat SDK** | `@ai-sdk/react` | Streaming chat interface with `useChat` hook |
| **Data Fetching** | `@tanstack/react-query` | Server state management for `/api/configure` |
| **UI Components** | Radix UI | Accessible component primitives (Dialog, Select, Switch, etc.) |
| **Styling** | TailwindCSS 4 | Utility-first CSS framework |
| **Type Safety** | TypeScript 5.8 | Static type checking |
| **State Persistence** | `localStorage` | Browser-based conversation storage |

### Backend Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Web Framework** | Starlette | ASGI web server |
| **Server** | Uvicorn | ASGI server implementation |
| **Agent Framework** | `pydantic-ai-slim` | AI agent orchestration |
| **Vector Database** | LanceDB | Documentation search via embeddings |
| **Observability** | Logfire | Telemetry and instrumentation |
| **LLM Providers** | Anthropic, OpenAI, Google | Language model APIs |

**Sources:** [package.json:29-63](), [agent/pyproject.toml:5-21]()

## Core Application Flow

```mermaid
sequenceDiagram
    participant User
    participant ChatTsx as "Chat.tsx"
    participant useChat as "useChat hook<br/>@ai-sdk/react"
    participant ViteProxy as "Vite Proxy<br/>:5173/api/*"
    participant ServerPy as "server.py<br/>:38001"
    participant AgentToWeb as "agent.to_web()"
    participant LLM as "LLM Provider"
    
    User->>ChatTsx: "Type message + select model"
    ChatTsx->>ChatTsx: "setInput(value)"
    ChatTsx->>ChatTsx: "setModel(id)"
    
    User->>ChatTsx: "Submit form (handleSubmit)"
    ChatTsx->>ChatTsx: "Generate conversationId = nanoid()"
    ChatTsx->>localStorage: "Save conversation entry"
    
    ChatTsx->>useChat: "sendMessage({text, model, builtinTools})"
    useChat->>ViteProxy: "POST /api/chat"
    ViteProxy->>ServerPy: "Forward request to :38001"
    
    ServerPy->>AgentToWeb: "Handle chat request"
    AgentToWeb->>LLM: "Stream request"
    
    loop "Streaming Response"
        LLM-->>AgentToWeb: "Response chunk"
        AgentToWeb-->>ServerPy: "Stream chunk"
        ServerPy-->>ViteProxy: "Stream chunk"
        ViteProxy-->>useChat: "Stream chunk"
        useChat-->>ChatTsx: "Update messages state"
        ChatTsx->>ChatTsx: "Render new content"
    end
    
    ChatTsx->>localStorage: "Throttled save (500ms)<br/>throttledMessages"
```

**Sources:** [src/Chat.tsx:54-125](), [agent/chatbot/server.py:16-28]()

## Component Responsibilities

### Frontend Components

The frontend application is structured around the `Chat` component [src/Chat.tsx:54-258]() as the central orchestrator:

- **`Chat.tsx`** - Main chat interface that manages:
  - Message state via `useChat` hook [src/Chat.tsx:58]()
  - Model selection via `setModel` state [src/Chat.tsx:56]()
  - Tool configuration via `setEnabledTools` state [src/Chat.tsx:57]()
  - Conversation persistence to `localStorage` [src/Chat.tsx:114-118]()
  
- **`useChat` hook** - Provided by `@ai-sdk/react` [package.json:30](), handles:
  - Sending messages to `/api/chat` endpoint
  - Streaming response chunks
  - Message regeneration
  
- **`useQuery` hook** - Fetches configuration from `/api/configure` [src/Chat.tsx:63-66]()
  - Returns available models and builtin tools
  - Triggers on component mount

- **`localStorage`** - Persists two types of data:
  - Individual conversation messages keyed by `conversationId` [src/Chat.tsx:116]()
  - Conversation list metadata in `conversationIds` key [src/Chat.tsx:265]()

**Sources:** [src/Chat.tsx:1-280](), [package.json:30]()

### Backend Components

The backend is configured in `agent/chatbot/server.py` [agent/chatbot/server.py:1-29]():

- **`app`** - Starlette application generated by `agent.to_web()` [agent/chatbot/server.py:16]()
  - Maps model names to provider model IDs [agent/chatbot/server.py:17-21]()
  - Configures builtin tools: `WebSearchTool`, `CodeExecutionTool`, `ImageGenerationTool` [agent/chatbot/server.py:22-26]()
  
- **`agent`** - Imported from `agent.py` module [agent/chatbot/server.py:10]()
  - Implements documentation Q&A functionality
  - Accesses LanceDB vector store
  
- **Logfire instrumentation** - Configured with `if-token-present` [agent/chatbot/server.py:13]()
  - Instruments both Pydantic AI [agent/chatbot/server.py:14]()
  - Instruments Starlette app [agent/chatbot/server.py:28]()

**Sources:** [agent/chatbot/server.py:1-29]()

## Development Configuration

### Frontend Development

The development server is started with `pnpm run dev` [package.json:21](), which:
- Starts Vite on port 5173
- Sets `BACKEND_PORT=38001` environment variable
- Proxies `/api/*` requests to `http://localhost:38001` [vite.config.ts]()

### Backend Development

The backend server is started with `pnpm run dev:server` [package.json:22](), which:
- Changes to `agent/` directory
- Runs `uv run uvicorn chatbot.server:app --port 38001`
- Uses the `app` object exported from `chatbot.server` module

**Sources:** [package.json:15-24]()

## Data Persistence Strategy

```mermaid
graph LR
    subgraph Frontend["Frontend Persistence"]
        ConvState["Conversation State<br/>localStorage[conversationId]"]
        ConvList["Conversation List<br/>localStorage['conversationIds']"]
    end
    
    subgraph Backend["Backend Persistence"]
        VectorStore["LanceDB Vector Store<br/>Documentation Embeddings"]
    end
    
    ChatComponent["Chat.tsx<br/>Component State"] -->|"throttledMessages<br/>500ms delay"| ConvState
    ChatComponent -->|"saveConversationEntry<br/>on new conversation"| ConvList
    
    AgentPy["agent.py<br/>Documentation Agent"] -->|"search_docs()<br/>get_docs_file()"| VectorStore
```

The system uses a split persistence model:

- **Frontend persistence**: All conversation history is stored client-side in `localStorage` [src/Chat.tsx:116]()
  - Each conversation is keyed by its unique ID (generated with `nanoid()`)
  - Messages are throttled to 500ms before saving to reduce write overhead [src/Chat.tsx:59]()
  - No conversation data is stored on the backend

- **Backend persistence**: Only the documentation knowledge base is persisted
  - LanceDB vector store contains embeddings for documentation search
  - Accessed by the agent through search and retrieval tools

**Sources:** [src/Chat.tsx:59](), [src/Chat.tsx:114-118](), [src/Chat.tsx:264-279]()

## Model and Tool Configuration

The backend exposes a `/api/configure` endpoint that returns a `RemoteConfig` object [src/Chat.tsx:44-47]():

```typescript
interface RemoteConfig {
  models: ModelConfig[]        // Available LLM models
  builtinTools: BuiltinTool[]  // Available tools
}
```

This configuration determines:
- Which models appear in the model selector dropdown [src/Chat.tsx:232-250]()
- Which tools are available for each model [src/Chat.tsx:126-129]()
- Tool enablement UI in the settings dropdown [src/Chat.tsx:189-230]()

The backend configuration maps display names to model provider IDs:
- `'Claude Sonnet 4.5'` → `'anthropic:claude-sonnet-4-5'` [agent/chatbot/server.py:18]()
- `'GPT 5'` → `'openai-responses:gpt-5'` [agent/chatbot/server.py:19]()
- `'Gemini 2.5 Pro'` → `'google-gla:gemini-2.5-pro'` [agent/chatbot/server.py:20]()

**Sources:** [src/Chat.tsx:32-52](), [agent/chatbot/server.py:16-27]()

---

