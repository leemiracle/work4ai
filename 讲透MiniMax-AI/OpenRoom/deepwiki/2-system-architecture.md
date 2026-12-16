<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenRoom · page 2 System Architecture · fetched 2026-12-14 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)
- [apps/webuiapps/src/components/Shell/index.tsx](apps/webuiapps/src/components/Shell/index.tsx)
- [apps/webuiapps/vite.config.ts](apps/webuiapps/vite.config.ts)

</details>



## Purpose and Scope

This document describes the overall technical architecture of OpenRoom, explaining how the frontend, backend, and AI integration layers connect to deliver an AI-powered desktop simulation. It covers the major architectural components, data flow patterns, and the session-based isolation model that enables multi-character, multi-story experiences.

For detailed information about specific subsystems, see:
- Frontend component hierarchy and React patterns: [Frontend Component Architecture](#2.1)
- Backend API implementation and Vite plugins: [Backend API Layer](#2.2)
- LLM integration and tool execution: [AI Integration Architecture](#2.3)
- Session-scoped state management: [State Management](#2.4)

---

## Architectural Overview

OpenRoom implements a **web-based client-server architecture** where a React frontend communicates with a local Vite dev server that provides API endpoints and proxying capabilities. The system is designed to run locally on port 3000, with no external backend services required beyond LLM API providers.

### System Architecture Diagram

```mermaid
graph TB
    subgraph Browser["Browser (Port 3000)"]
        Shell["Shell Component<br/>(Desktop Environment)"]
        ChatPanel["ChatPanel Component<br/>(AI Interface)"]
        AppWindow["AppWindow Components<br/>(VibeApps in iframes)"]
        LocalStorage["localStorage<br/>(Cache & Fallback)"]
    end
    
    subgraph ViteServer["Vite Dev Server"]
        ReactApp["react()<br/>SWC Plugin"]
        
        subgraph Plugins["Custom Vite Plugins"]
            llmConfigPlugin["llmConfigPlugin<br/>/api/llm-config"]
            sessionDataPlugin["sessionDataPlugin<br/>/api/session-data<br/>/api/session-reset"]
            llmProxyPlugin["llmProxyPlugin<br/>/api/llm-proxy"]
            charactersPlugin["jsonFilePlugin<br/>/api/characters"]
            modsPlugin["jsonFilePlugin<br/>/api/mods"]
            logServerPlugin["logServerPlugin<br/>/api/log"]
        end
    end
    
    subgraph FileSystem["~/.openroom/ Directory"]
        ConfigJSON["config.json<br/>(LLM & ImageGen Config)"]
        CharsJSON["characters.json"]
        ModsJSON["mods.json"]
        SessionsDir["sessions/{charId}/{modId}/<br/>chat.json, apps/, memories/"]
        LogsDir["logs/debug-*.log"]
    end
    
    subgraph External["External Services"]
        LLMProviders["LLM APIs<br/>(OpenAI, Anthropic,<br/>DeepSeek, MiniMax)"]
        ImageProviders["Image Gen APIs<br/>(OpenAI DALL-E, Gemini)"]
    end
    
    Shell --> ChatPanel
    Shell --> AppWindow
    ChatPanel --> llmConfigPlugin
    ChatPanel --> sessionDataPlugin
    ChatPanel --> llmProxyPlugin
    ChatPanel --> charactersPlugin
    ChatPanel --> modsPlugin
    AppWindow --> sessionDataPlugin
    
    llmConfigPlugin <--> ConfigJSON
    sessionDataPlugin <--> SessionsDir
    charactersPlugin <--> CharsJSON
    modsPlugin <--> ModsJSON
    logServerPlugin --> LogsDir
    
    llmProxyPlugin --> LLMProviders
    llmProxyPlugin --> ImageProviders
    
    ChatPanel <-.-> LocalStorage
    
    ReactApp --> Shell
```

**Sources:** [apps/webuiapps/vite.config.ts:1-491](), [apps/webuiapps/src/components/Shell/index.tsx:1-256](), [apps/webuiapps/src/components/ChatPanel/index.tsx:1-1306]()

---

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend Framework** | React 18 with SWC | UI component rendering and state management |
| **Build System** | Vite | Development server, bundling, and custom middleware |
| **Styling** | SCSS Modules | Component-scoped styling with CSS preprocessing |
| **State Management** | React Hooks + `useSyncExternalStore` | Local state with external store synchronization |
| **AI Integration** | OpenAI/Anthropic/DeepSeek/MiniMax APIs | LLM-powered conversation and tool execution |
| **Image Generation** | OpenAI DALL-E / Gemini | AI-powered image synthesis |
| **Persistence** | Filesystem + localStorage | Dual-layer storage strategy |
| **Testing** | Vitest + Playwright | Unit and E2E testing |
| **Package Manager** | pnpm | Efficient dependency management |

**Sources:** [apps/webuiapps/vite.config.ts:1-10](), [apps/webuiapps/package.json]()

---

## Component Layers

### Frontend Layer

The frontend implements a **desktop simulation** environment where users interact with an AI agent through a chat interface while the agent can control applications in windows.

#### Key Components

| Component | Path | Responsibility |
|-----------|------|----------------|
| `Shell` | [apps/webuiapps/src/components/Shell/index.tsx]() | Desktop environment with app icons, window management, and bottom bar controls |
| `ChatPanel` | [apps/webuiapps/src/components/ChatPanel/index.tsx]() | AI chat interface with message display, input handling, and conversation orchestration |
| `AppWindow` | [apps/webuiapps/src/components/AppWindow/index.tsx]() | Window container for VibeApps running in iframes |

The `Shell` component uses `useSyncExternalStore` to subscribe to window state changes managed by the window manager module:

```typescript
function useWindows() {
  return useSyncExternalStore(subscribe, getWindows);
}
```

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:30-32](), [apps/webuiapps/src/components/ChatPanel/index.tsx:292-295]()

### Backend API Layer

The backend is implemented as a **collection of Vite plugins** that intercept HTTP requests and perform file I/O operations. This architecture eliminates the need for a separate backend server.

#### Plugin Architecture Diagram

```mermaid
graph LR
    subgraph ViteMiddleware["Vite Middleware Chain"]
        llmConfig["llmConfigPlugin"]
        sessionData["sessionDataPlugin"]
        characters["charactersPlugin"]
        mods["modsPlugin"]
        proxy["llmProxyPlugin"]
        logs["logServerPlugin"]
    end
    
    subgraph Routes["API Routes"]
        route1["/api/llm-config<br/>GET, POST"]
        route2["/api/session-data<br/>GET, POST, DELETE<br/>?path=...&action=..."]
        route3["/api/session-reset<br/>DELETE ?path=..."]
        route4["/api/characters<br/>GET, POST"]
        route5["/api/mods<br/>GET, POST"]
        route6["/api/llm-proxy<br/>POST"]
        route7["/api/log<br/>POST"]
    end
    
    llmConfig --> route1
    sessionData --> route2
    sessionData --> route3
    characters --> route4
    mods --> route5
    proxy --> route6
    logs --> route7
```

Each plugin implements the `configureServer` hook to register middleware:

```typescript
function llmConfigPlugin(): Plugin {
  return {
    name: 'llm-config',
    configureServer(server) {
      server.middlewares.use('/api/llm-config', (req, res) => {
        // Handle GET/POST for config.json
      });
    },
  };
}
```

**Sources:** [apps/webuiapps/vite.config.ts:20-69](), [apps/webuiapps/vite.config.ts:76-234](), [apps/webuiapps/vite.config.ts:255-319]()

### AI Integration Layer

The AI integration layer coordinates **LLM communication** and **tool execution** to enable the agent to interact with the desktop environment.

#### Conversation Loop Flow

```mermaid
graph TB
    UserInput["User sends message<br/>handleSend()"]
    BuildContext["Build conversation context<br/>buildSystemPrompt()"]
    CallLLM["Call LLM with tools<br/>chat(messages, tools, config)"]
    ProxyAPI["Proxy through /api/llm-proxy<br/>llmProxyPlugin"]
    ExternalLLM["External LLM API<br/>(OpenAI/Anthropic/etc)"]
    ParseResponse["Parse LLM response<br/>extract tool_calls"]
    
    subgraph ToolExecution["Tool Execution<br/>(max 10 iterations)"]
        CheckTools{"Has<br/>tool_calls?"}
        ExecuteTools["Execute each tool:<br/>respond_to_user<br/>finish_target<br/>file_read/write<br/>app_action<br/>generate_image<br/>save_memory"]
        AppendResult["Append tool results<br/>to conversation"]
    end
    
    DisplayMsg["Display message to user<br/>addMessage()"]
    
    UserInput --> BuildContext
    BuildContext --> CallLLM
    CallLLM --> ProxyAPI
    ProxyAPI --> ExternalLLM
    ExternalLLM --> ParseResponse
    ParseResponse --> CheckTools
    CheckTools -->|Yes| ExecuteTools
    ExecuteTools --> AppendResult
    AppendResult --> CallLLM
    CheckTools -->|No| DisplayMsg
```

The `runConversation` function in ChatPanel implements this multi-turn loop:

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906](), [apps/webuiapps/src/lib/llmClient.ts]()

### State Management Layer

State is organized around **session paths** that uniquely identify character-mod combinations:

```typescript
const sessionPath = buildSessionPath(charCollection.activeId, modCollection.activeId);
setSessionPath(sessionPath); // Sets global session context
```

#### Session Path Structure

```
~/.openroom/sessions/
  {charId}/
    {modId}/
      chat.json              # Chat history for this character-mod combo
      apps/                  # App-specific data files
        diary/
          data/
            entries/
              2024-01-15.json
        photos/
          data/
            album1/
              photo1.jpg
      memories/              # Conversational memories
        memory_001.json
        memory_002.json
```

This structure ensures **complete isolation** between different character-mod combinations, allowing the same character to have different storylines without data leakage.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:312-313](), [apps/webuiapps/src/lib/chatHistoryStorage.ts](), [apps/webuiapps/vite.config.ts:76-234]()

---

## Data Flow Patterns

### Configuration Loading Pattern

OpenRoom implements a **dual-layer persistence strategy** for configuration data:

```mermaid
sequenceDiagram
    participant Component
    participant SyncLoader
    participant AsyncLoader
    participant LocalStorage
    participant API
    participant FileSystem
    
    Component->>SyncLoader: loadConfigSync()
    SyncLoader->>LocalStorage: Read cached config
    LocalStorage-->>SyncLoader: Return cached data or null
    SyncLoader-->>Component: Initial state (may be stale)
    
    Component->>AsyncLoader: loadConfig()
    AsyncLoader->>API: GET /api/llm-config
    API->>FileSystem: Read ~/.openroom/config.json
    FileSystem-->>API: File contents
    API-->>AsyncLoader: Fresh config
    AsyncLoader->>LocalStorage: Update cache
    AsyncLoader-->>Component: Update state
```

This pattern is used for:
- LLM configuration: `loadConfigSync()` / `loadConfig()`
- Character collection: `loadCharacterCollectionSync()` / `loadCharacterCollection()`
- Mod collection: `loadModCollectionSync()` / `loadModCollection()`
- Chat history: `loadChatHistorySync()` / `loadChatHistory()`

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:297-327](), [apps/webuiapps/src/components/ChatPanel/index.tsx:432-449]()

### File Operations Pattern

When the AI agent performs file operations (reading/writing app data), it goes through the session-scoped API:

```mermaid
sequenceDiagram
    participant Agent["AI Agent<br/>(in runConversation)"]
    participant FileTool["executeFileTool()"]
    participant DiskStorage["diskStorage module"]
    participant API["/api/session-data"]
    participant FS["FileSystem<br/>~/.openroom/sessions/"]
    
    Agent->>FileTool: file_write("apps/diary/data/entry.json", content)
    FileTool->>DiskStorage: writeFile(sessionPath, path, content)
    DiskStorage->>API: POST /api/session-data?path={charId}/{modId}/apps/diary/data/entry.json
    API->>FS: fs.writeFileSync()
    FS-->>API: Success
    API-->>DiskStorage: {ok: true}
    DiskStorage-->>FileTool: Success message
    FileTool-->>Agent: Tool result: "File written successfully"
```

All file paths are automatically scoped to the current session path, preventing cross-contamination between character-mod combinations.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:764-788](), [apps/webuiapps/src/lib/fileTools.ts](), [apps/webuiapps/vite.config.ts:76-234]()

### LLM Proxy Pattern

To avoid CORS restrictions and protect API keys, all LLM requests are proxied through the Vite server:

```mermaid
sequenceDiagram
    participant Browser
    participant Proxy["/api/llm-proxy<br/>llmProxyPlugin"]
    participant External["External LLM API"]
    
    Browser->>Proxy: POST /api/llm-proxy<br/>Headers: X-LLM-Target-URL, Authorization, X-Custom-*
    Note over Proxy: Extract target URL<br/>Forward custom headers<br/>Strip internal headers
    Proxy->>External: POST to target URL<br/>with forwarded headers
    External-->>Proxy: Stream response
    Note over Proxy: Stream chunks to browser<br/>Transfer-Encoding: chunked
    Proxy-->>Browser: Streamed response
```

Custom headers can be specified in the LLM configuration and are prefixed with `x-custom-` in transit, then stripped by the proxy before forwarding to the external API.

**Sources:** [apps/webuiapps/vite.config.ts:255-319](), [apps/webuiapps/src/lib/llmClient.ts]()

---

## Application Lifecycle

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Browser
    participant index.tsx
    participant Shell
    participant ChatPanel
    participant API
    participant FS
    
    Browser->>index.tsx: Load application
    index.tsx->>Shell: Render Shell component
    Shell->>ChatPanel: Render ChatPanel (visible=true)
    
    Note over ChatPanel: Synchronous initialization
    ChatPanel->>ChatPanel: loadConfigSync()<br/>loadCharacterCollectionSync()<br/>loadModCollectionSync()<br/>loadChatHistorySync()
    ChatPanel->>ChatPanel: Render with cached/default state
    
    Note over ChatPanel: Asynchronous updates
    ChatPanel->>API: GET /api/llm-config
    API->>FS: Read config.json
    FS-->>API: Config data
    API-->>ChatPanel: Update config state
    
    ChatPanel->>API: GET /api/characters
    API->>FS: Read characters.json
    FS-->>API: Characters data
    API-->>ChatPanel: Update character state
    
    ChatPanel->>API: GET /api/mods
    API->>FS: Read mods.json
    FS-->>API: Mods data
    API-->>ChatPanel: Update mod state
    
    ChatPanel->>API: GET /api/session-data?path={sessionPath}/chat.json
    API->>FS: Read session chat history
    FS-->>API: Chat history or empty
    API-->>ChatPanel: Load or seed prologue
```

**Sources:** [apps/webuiapps/src/index.tsx](), [apps/webuiapps/src/components/Shell/index.tsx:70-155](), [apps/webuiapps/src/components/ChatPanel/index.tsx:296-449]()

### Window Management

The window management system uses a **pub-sub pattern** with an external store:

```typescript
// Window manager module maintains state
let windows: WindowState[] = [];
const listeners = new Set<() => void>();

function openWindow(appId: number) {
  windows = [...windows, { appId, zIndex: Date.now() }];
  listeners.forEach(fn => fn()); // Notify subscribers
}

function subscribe(callback: () => void) {
  listeners.add(callback);
  return () => listeners.delete(callback);
}

// Shell component subscribes to changes
const windows = useSyncExternalStore(subscribe, getWindows);
```

This pattern enables multiple components to react to window state changes without prop drilling.

**Sources:** [apps/webuiapps/src/lib/windowManager.ts](), [apps/webuiapps/src/components/Shell/index.tsx:30-32]()

---

## Key Architectural Decisions

### 1. Vite Plugin-Based Backend

Instead of a traditional Express/Koa backend, OpenRoom uses **Vite plugins as API endpoints**. This decision:
- Eliminates the need for a separate backend server
- Simplifies deployment (single `npm run dev` command)
- Leverages Vite's hot module replacement for development
- Keeps all code in one repository

**Trade-off:** Limited to development server features; production requires the Vite dev server or a custom server implementation.

**Sources:** [apps/webuiapps/vite.config.ts:371-491]()

### 2. Session-Based Isolation

Every character-mod combination gets a **unique session path** that scopes all data (chat history, app files, memories). This architecture:
- Prevents data leakage between storylines
- Enables the same character to participate in multiple independent stories
- Simplifies data management (delete a session directory to reset)

**Trade-off:** Cannot share memories or app data across mods for the same character without explicit tools.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:312-313](), [apps/webuiapps/src/lib/sessionPath.ts]()

### 3. Dual-Layer Persistence

Configuration and chat history are stored in **both filesystem and localStorage**:
- **Filesystem** (`~/.openroom/`) provides durability across browser sessions
- **localStorage** provides offline capability and instant initial render

The system loads from localStorage synchronously for immediate display, then fetches from the filesystem asynchronously to update with fresh data.

**Trade-off:** Must maintain synchronization between two storage layers; localStorage has size limits (~5MB).

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:297-327](), [apps/webuiapps/src/lib/chatHistoryStorage.ts]()

### 4. Tool-Based AI Interaction

The AI agent **must use tools** to interact with the system (respond to user, control apps, manipulate files). Direct text output is discouraged:

```typescript
// System prompt instructs:
"You MUST use the respond_to_user tool to send all messages to the user. 
Do NOT output plain text responses."
```

This architectural decision:
- Ensures structured, parseable agent actions
- Enables rich UI updates (emotion display, suggested replies)
- Allows tracking of agent behavior for debugging

**Trade-off:** Increased token usage; requires tool-compatible LLM providers.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208](), [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906]()

---

## Build and Deployment Configuration

The Vite configuration adapts based on environment:

| Environment | Base Path | Build Target | Features |
|------------|-----------|--------------|----------|
| **Development** | `/` | Modern browsers | HMR, source maps, all plugins |
| **Test** | `/{bizProjectName}/` | Modern browsers | No legacy polyfills |
| **Production** | CDN or `/{bizProjectName}/` | Chrome 80+ | Legacy polyfills, Sentry, minification |

Build output structure:
```
dist/
  assets/
    styles/       # CSS files with hash
    images/       # Image assets with hash
    fonts/        # Font files with hash
  index.html      # Entry point
  manifest.json   # Build manifest
```

**Sources:** [apps/webuiapps/vite.config.ts:371-488]()

---

