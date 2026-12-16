# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/claude-review.yml](.github/workflows/claude-review.yml)
- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)
- [apps/webuiapps/src/components/Shell/index.tsx](apps/webuiapps/src/components/Shell/index.tsx)
- [apps/webuiapps/src/lib/diskStorage.ts](apps/webuiapps/src/lib/diskStorage.ts)
- [apps/webuiapps/src/lib/llmClient.ts](apps/webuiapps/src/lib/llmClient.ts)
- [apps/webuiapps/src/lib/modManager.ts](apps/webuiapps/src/lib/modManager.ts)

</details>



This page describes the purpose and high-level structure of the **OpenRoom** repository. It explains what the project is, the two primary systems it contains, and how the repository is organized at the directory level. For details on any specific system, follow the links to the relevant child pages.

---

## What is OpenRoom?

OpenRoom is a monorepo that provides both a **runtime platform for AI-driven micro-frontend applications** (called VibeApps) and an **AI-powered development workflow** for generating those applications using Claude. The two systems are co-located because the workflow generates code that targets the runtime, so they share conventions, rules, and type contracts.

The runtime platform hosts VibeApps as isolated `iframe` micro-frontends inside a single parent React application. An external Agent (LLM) communicates with each app at runtime through a structured `postMessage`-based action system.

The AI workflow provides the `/vibe` Claude command, which drives a multi-stage pipeline that produces a complete, production-quality VibeApp from a plain-language description.

---

## Repository Structure

**Top-Level Directory Map**

```mermaid
graph TD
    REPO["OpenRoom/"]

    REPO --> SRC["src/\n(Vibe runtime platform)"]
    REPO --> CLAUDE[".claude/\n(AI development workflow)"]
    REPO --> TOOLCHAIN["toolchain config\n(.eslintrc, .husky/, .github/)"]

    SRC --> ROUTERS["src/routers/\n(route registration)"]
    SRC --> LIB["src/lib/\n(postMessage wrapper, appRegistry.ts)"]
    SRC --> PAGES["src/pages/{AppName}/\n(VibeApp source code)"]

    CLAUDE --> COMMANDS[".claude/commands/vibe.md\n(orchestrator entry point)"]
    CLAUDE --> STAGES[".claude/workflow/stages/\n(per-stage instructions)"]
    CLAUDE --> RULES[".claude/workflow/rules/\n(code generation constraints)"]
    CLAUDE --> THINKING[".claude/thinking/{AppName}/\n(per-app state, gitignored)"]

    TOOLCHAIN --> ESLINT[".eslintrc\nlint-staged"]
    TOOLCHAIN --> HUSKY[".husky/\npre-commit, commit-msg"]
    TOOLCHAIN --> CI[".github/workflows/ci.yml\n.github/dependabot.yml"]
```

Sources: [.gitignore:1-30](), [.claude/commands/vibe.md:1-20]()

---

## The Two Main Systems

### System 1 — Vibe Runtime Platform

The runtime platform is a React + TypeScript + Vite single-page application located under `src/`. Its role is to:

- Register and route to VibeApps via `src/lib/appRegistry.ts` and `src/routers/`
- Render each VibeApp inside an isolated `iframe`
- Broker all communication between the external Agent and each VibeApp via `postMessage` through the `@/lib` module

Each VibeApp lives under `src/pages/{AppName}/` and follows a strict directory contract. The app exposes its lifecycle through `index.tsx` (using `reportLifecycle`) and communicates with the Agent using `reportAction` and `useAgentActionListener`, both from `@/lib`.

See [Vibe Platform](#2) and [VibeApp Runtime Model](#2.1) for full details.

**Runtime Communication Model**

```mermaid
graph LR
    AGENT["Agent\n(external LLM)"]

    subgraph "Host Browser"
        HOST["Vibe Host App\nsrc/routers/, src/lib/"]
        REGISTRY["APP_STATIC_REGISTRY\nsrc/lib/appRegistry.ts"]

        subgraph "iframe per VibeApp"
            IDX["index.tsx\nreportLifecycle()"]
            COMPS["React Components\nreportAction()\nuseAgentActionListener()"]
            REPOS["repositories/\ncreateAppFileApi()"]
            LIB["@/lib\n(postMessage wrapper)"]
        end
    end

    NAS["NAS Storage\napps/{AppName}/data/"]

    AGENT <-->|"dispatches / receives actions"| LIB
    HOST <-->|"postMessage"| LIB
    HOST --> REGISTRY
    IDX --> LIB
    COMPS --> LIB
    REPOS --> LIB
    REPOS <-->|"relative file paths"| NAS
```

Sources: [.claude/workflow/rules/app-definition.md:1-98]()

---

### System 2 — AI Development Workflow

The workflow system is driven by a single Claude command defined in [.claude/commands/vibe.md:1-166](). The entry point is `/vibe {AppName} [Description]`.

The command orchestrates two pipelines depending on the state tracked in `.claude/thinking/{AppName}/workflow.json`:

| Mode | Trigger | Stages |
|------|---------|--------|
| **Creation** | `workflow.json` does not exist | 6 stages: analysis → architecture → planning → codegen → assets → integration |
| **Resume** | `workflow.json` exists, no new description | Continues from `currentStage` |
| **Change** | `workflow.json` exists, all stages completed, new description provided | 4 stages: change-analysis → change-planning → change-codegen → change-verification |

The `--from=XX` flag resets any stage and all subsequent stages to `pending`, enabling targeted reruns.

See [AI Development Workflow](#3) and [Workflow Orchestrator](#3.1) for full details.

**Workflow Mode Selection and Pipelines**

```mermaid
flowchart TD
    CMD["/vibe AppName args"]
    CHECK{"workflow.json\nexists?"}

    CMD --> CHECK

    CHECK -->|"No"| CREATE["Creation Mode\nmode = create\n.claude/commands/vibe.md:50-53"]
    CHECK -->|"Yes, no Description"| RESUME["Resume Mode\nread currentStage\n.claude/commands/vibe.md:61-63"]
    CHECK -->|"Yes + Description"| DONE{"All stages\ncompleted?"}
    DONE -->|"No"| RESUME
    DONE -->|"Yes"| CHANGE["Change Mode\nmode = change\n.claude/commands/vibe.md:55-59"]

    CREATE --> P1["01-analysis\n02-architecture\n03-planning\n04-codegen\n05-assets\n06-integration"]
    CHANGE --> P2["01-change-analysis\n02-change-planning\n03-change-codegen\n04-change-verification"]
    RESUME --> REWIND["--from=XX flag:\nreset target + subsequent\nstages to pending"]
```

Sources: [.claude/commands/vibe.md:14-22](), [.claude/commands/vibe.md:46-65]()

---

### System 3 — Developer Toolchain

Standard developer tooling enforces code quality and CI without AI involvement:

| Tool | Config File | Purpose |
|------|-------------|---------|
| ESLint + Prettier | `.eslintrc` | Code style and quality linting |
| Husky | `.husky/pre-commit`, `.husky/commit-msg` | Git hook enforcement |
| lint-staged | `package.json` | Per-staged-file lint on commit |
| commitlint | `.commitlintrc` | Enforce conventional commit types |
| GitHub Actions | `.github/workflows/ci.yml` | `pnpm lint` + `pnpm build` on push/PR |
| Dependabot | `.github/dependabot.yml` | Weekly npm and Actions updates |

See [Developer Toolchain](#6) for full details.

---

## Key Conventions Shared Between Systems

The AI workflow generates code that runs on the Vibe platform. Several conventions are shared as a contract between them:

- **`APP_ID`**: Each VibeApp has a unique kebab-case string identifier registered in `src/lib/appRegistry.ts` and embedded in the app's `meta/meta.yaml`.
- **`@/lib`**: All platform APIs (`reportLifecycle`, `reportAction`, `useAgentActionListener`, `createAppFileApi`) are accessed through this path alias. The workflow rules prohibit direct calls to `@gui/vibe-container`.
- **`workflow.json`**: Persisted at `.claude/thinking/{AppName}/workflow.json`, tracks the stage state for a given VibeApp across invocations. This directory is gitignored ([.gitignore:25]()).
- **Rule files**: `.claude/workflow/rules/` contains Markdown rule files (e.g., `app-definition.md`, `data-interaction.md`) that are injected as context into each pipeline stage. See [Development Rules](#4).

**Code Entity Map: Workflow Output → Runtime Target**

```mermaid
graph LR
    subgraph "AI Workflow outputs"
        WF["workflow.json\n.claude/thinking/{AppName}/"]
        RB["requirement-breakdown.json\noutputs/"]
        SD["solution-design.json\noutputs/"]
        AM["asset-manifest.json\noutputs/"]
    end

    subgraph "Runtime code generated"
        APPDIR["src/pages/{AppName}/\n(components, actions, repositories)"]
        ROUTE["src/routers/index.tsx\n(route entry)"]
        REG["src/lib/appRegistry.ts\n(APP_STATIC_REGISTRY entry)"]
        META["src/pages/{AppName}/meta/\nguide.md + meta.yaml"]
        SEED["src/pages/{AppName}/data/\n(seed JSON)"]
    end

    SD -->|"drives codegen"| APPDIR
    SD -->|"06-integration registers"| ROUTE
    SD -->|"06-integration registers"| REG
    RB -->|"informs"| META
    AM -->|"informs asset placement"| APPDIR
    WF -->|"tracks stage status"| SEED
```

Sources: [.claude/commands/vibe.md:66-104](), [.claude/workflow/rules/app-definition.md:56-78]()

---

# Page: System Architecture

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

# Page: Frontend Component Architecture

# Frontend Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/index.html](apps/webuiapps/index.html)
- [apps/webuiapps/public/favicon.png](apps/webuiapps/public/favicon.png)
- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)
- [apps/webuiapps/src/components/Shell/index.module.scss](apps/webuiapps/src/components/Shell/index.module.scss)
- [apps/webuiapps/src/components/Shell/index.tsx](apps/webuiapps/src/components/Shell/index.tsx)

</details>



This document describes the React component architecture of the OpenRoom frontend, including the component hierarchy, composition patterns, state management within components, and data flow. For backend API details, see [Backend API Layer](#2.2). For state persistence mechanisms, see [State Management](#2.4).

## Overview

The OpenRoom frontend is a React-based single-page application structured around two primary components: `Shell` (the desktop environment) and `ChatPanel` (the AI chat interface). The application follows a component-based architecture with clear separation of concerns, unidirectional data flow, and session-scoped state isolation.

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:1-256](), [apps/webuiapps/src/components/ChatPanel/index.tsx:1-100]()

---

## Application Bootstrap

The application entry point follows a standard React initialization pattern:

```mermaid
graph LR
    HTML["index.html"] --> Root["div#root"]
    HTML --> Script["src/index.tsx"]
    Script --> ReactDOM["ReactDOM.createRoot"]
    ReactDOM --> ShellMount["<Shell />"]
    ShellMount --> Desktop["Desktop Environment"]
    ShellMount --> ChatPanel["Chat Interface"]
```

| File | Role |
|------|------|
| `index.html` | Root HTML document with `#root` mount point |
| `src/index.tsx` | React entry point, renders `<Shell />` component |
| `src/components/Shell/index.tsx` | Top-level application component |

The bootstrap sequence:
1. Browser loads [apps/webuiapps/index.html:1-24]()
2. Module script loads [apps/webuiapps/index.html:21]()
3. React mounts `Shell` component into `#root` div [apps/webuiapps/index.html:20]()

**Sources:** [apps/webuiapps/index.html:1-24](), [apps/webuiapps/src/components/Shell/index.tsx:1-10]()

---

## Component Hierarchy

The component tree follows a strict parent-child structure with the `Shell` as the root UI component:

```mermaid
graph TB
    Shell["Shell Component<br/>(Shell/index.tsx)"]
    
    Desktop["Desktop Area<br/>(iconGrid)"]
    BottomBar["Bottom Bar<br/>(bottomBar)"]
    ChatPanel["ChatPanel Component<br/>(ChatPanel/index.tsx)"]
    Windows["AppWindow[]<br/>(windows.map)"]
    VideoPIP["Video PIP<br/>(videoPip)"]
    
    ChatMessages["Messages Display<br/>(messages)"]
    ChatInput["Input Area<br/>(inputArea)"]
    Settings["SettingsModal"]
    CharPanel["CharacterPanel"]
    ModPanel["ModPanel"]
    SuggestedReplies["Suggested Replies<br/>(suggestedReplies)"]
    CharAvatar["Character Avatar<br/>(avatarSide)"]
    
    Shell --> Desktop
    Shell --> BottomBar
    Shell --> ChatPanel
    Shell --> Windows
    Shell --> VideoPIP
    
    ChatPanel --> CharAvatar
    ChatPanel --> ChatMessages
    ChatPanel --> SuggestedReplies
    ChatPanel --> ChatInput
    ChatPanel --> Settings
    ChatPanel --> CharPanel
    ChatPanel --> ModPanel
```

### Component File Structure

| Component | Path | Lines | Purpose |
|-----------|------|-------|---------|
| `Shell` | `components/Shell/index.tsx` | 256 | Desktop environment container |
| `ChatPanel` | `components/ChatPanel/index.tsx` | 1600+ | AI chat interface and conversation loop |
| `AppWindow` | Referenced in Shell | - | Individual app window wrapper |
| `CharacterPanel` | Imported in ChatPanel | - | Character selection/management UI |
| `ModPanel` | Imported in ChatPanel | - | Story mod selection/progress UI |
| `SettingsModal` | Inline in ChatPanel | - | LLM and image gen config UI |

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:1-256](), [apps/webuiapps/src/components/ChatPanel/index.tsx:1-100]()

---

## Shell Component Architecture

The `Shell` component [apps/webuiapps/src/components/Shell/index.tsx:70-255]() implements the desktop environment metaphor.

### Shell State Management

```mermaid
graph LR
    ShellState["Shell Local State"]
    
    ChatOpen["chatOpen: boolean"]
    ReportEnabled["reportEnabled: boolean"]
    Lang["lang: 'en' | 'zh'"]
    LiveWallpaper["liveWallpaper: boolean"]
    Wallpaper["wallpaper: string (URL)"]
    PipPos["pipPos: {x, y} | null"]
    
    ShellState --> ChatOpen
    ShellState --> ReportEnabled
    ShellState --> Lang
    ShellState --> LiveWallpaper
    ShellState --> Wallpaper
    ShellState --> PipPos
    
    Windows["windows (external)"]
    useWindows["useWindows() hook"]
    WindowManager["windowManager module"]
    
    Windows --> useWindows
    useWindows --> WindowManager
```

The Shell maintains UI state through React `useState` hooks:

| State Variable | Type | Purpose | Default |
|----------------|------|---------|---------|
| `chatOpen` | `boolean` | Chat panel visibility | `true` |
| `reportEnabled` | `boolean` | User action reporting toggle | `true` |
| `lang` | `'en' \| 'zh'` | UI language | `'en'` |
| `liveWallpaper` | `boolean` | Video wallpaper enabled | `false` |
| `wallpaper` | `string` | Wallpaper URL | `VIDEO_WALLPAPER` const |
| `pipPos` | `{x: number; y: number} \| null` | PIP video position | Calculated on mount |

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:71-83]()

### Shell Sub-Components

#### Desktop Icon Grid

The desktop area [apps/webuiapps/src/components/Shell/index.tsx:181-204]() renders app icons from `DESKTOP_APPS` registry:

```typescript
// Derived from APP_REGISTRY, filtered for desktop display
const DESKTOP_APPS = getDesktopApps().map((app) => ({
  ...app,
  IconComp: ICON_MAP[app.icon] || Circle,
}));
```

Each icon triggers window opening on double-click [apps/webuiapps/src/components/Shell/index.tsx:188-192]():
- Calls `openWindow(app.appId)` from `windowManager`
- Reports OS action via `reportUserOsAction('OPEN_APP', {app_id})`

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:50-53](), [apps/webuiapps/src/components/Shell/index.tsx:181-204]()

#### Bottom Bar Controls

The bottom bar [apps/webuiapps/src/components/Shell/index.tsx:214-250]() provides system controls:

| Button | Function | Visual State |
|--------|----------|--------------|
| Video toggle | `setLiveWallpaper()` | Shows `Video` or `VideoOff` icon |
| Language toggle | `handleToggleLang()` | Displays "EN" or "ZH" |
| Report toggle | `handleToggleReport()` | Pulses when enabled |
| Chat toggle | `setChatOpen()` | Opens/closes chat panel |

The bar shifts left when chat is open [apps/webuiapps/src/components/Shell/index.module.scss:172-175]():
```scss
&.chatOpen {
  transform: translateX(calc(-50% - 160px));
}
```

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:214-250](), [apps/webuiapps/src/components/Shell/index.module.scss:155-176]()

#### Video PIP (Picture-in-Picture)

The video PIP [apps/webuiapps/src/components/Shell/index.tsx:166-179]() displays live wallpaper when enabled:

- Draggable via mouse [apps/webuiapps/src/components/Shell/index.tsx:102-125]()
- Positioned above bottom bar by default [apps/webuiapps/src/components/Shell/index.tsx:91-100]()
- Constrained to viewport bounds during drag [apps/webuiapps/src/components/Shell/index.tsx:112-114]()

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:166-179](), [apps/webuiapps/src/components/Shell/index.tsx:102-125]()

---

## ChatPanel Component Architecture

The `ChatPanel` [apps/webuiapps/src/components/ChatPanel/index.tsx:292-1090]() is the central AI interaction component, handling conversation state, tool execution, and character/mod integration.

### ChatPanel State Structure

```mermaid
graph TB
    CPState["ChatPanel State"]
    
    CharState["Character State"]
    ModState["Mod State"]
    ChatState["Chat State"]
    UIState["UI State"]
    ConfigState["Config State"]
    
    CPState --> CharState
    CPState --> ModState
    CPState --> ChatState
    CPState --> UIState
    CPState --> ConfigState
    
    CharState --> CharCollection["charCollection:<br/>CharacterCollection"]
    CharState --> Character["character: CharacterConfig<br/>(derived)"]
    CharState --> CurrentEmotion["currentEmotion: string"]
    
    ModState --> ModCollection["modCollection:<br/>ModCollection"]
    ModState --> ModManager["modManager:<br/>ModManager"]
    
    ChatState --> Messages["messages:<br/>CharacterDisplayMessage[]"]
    ChatState --> ChatHistory["chatHistory:<br/>ChatMessage[]"]
    ChatState --> SuggestedReplies["suggestedReplies:<br/>string[]"]
    ChatState --> Memories["memories:<br/>MemoryEntry[]"]
    
    UIState --> Input["input: string"]
    UIState --> Loading["loading: boolean"]
    UIState --> ShowSettings["showSettings: boolean"]
    UIState --> ShowCharPanel["showCharacterPanel:<br/>boolean"]
    UIState --> ShowModPanel["showModPanel: boolean"]
    
    ConfigState --> Config["config:<br/>LLMConfig | null"]
    ConfigState --> ImageGenConfig["imageGenConfig:<br/>ImageGenConfig | null"]
```

### State Initialization Pattern

The ChatPanel uses a dual-initialization pattern for persistent state:

1. **Synchronous initialization** for immediate render [apps/webuiapps/src/components/ChatPanel/index.tsx:297-330]():
```typescript
const [charCollection, setCharCollection] = useState<CharacterCollection>(
  () => loadCharacterCollectionSync() ?? DEFAULT_CHAR_COLLECTION,
);
```

2. **Asynchronous override** for file system data [apps/webuiapps/src/components/ChatPanel/index.tsx:432-449]():
```typescript
useEffect(() => {
  loadCharacterCollection().then((col) => {
    if (col) setCharCollection(col);
  });
}, []);
```

This pattern ensures the component renders immediately with cached data, then updates if fresh file system data differs.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:297-330](), [apps/webuiapps/src/components/ChatPanel/index.tsx:432-449]()

### Session-Scoped State

Chat state is isolated per character-mod combination using session paths:

```mermaid
graph LR
    CharCollection["charCollection.activeId"]
    ModCollection["modCollection.activeId"]
    SessionPath["sessionPath<br/>(buildSessionPath)"]
    
    CharCollection --> SessionPath
    ModCollection --> SessionPath
    
    SessionPath --> Messages["messages state"]
    SessionPath --> ChatHistory["chatHistory state"]
    SessionPath --> Memories["memories state"]
    SessionPath --> AppData["app data files"]
    
    SetSessionPath["setSessionPath()<br/>(global)"]
    SessionPath --> SetSessionPath
```

Session path construction [apps/webuiapps/src/components/ChatPanel/index.tsx:312-313]():
```typescript
const sessionPath = buildSessionPath(charCollection.activeId, modCollection.activeId);
setSessionPath(sessionPath); // Sets global session context
```

This scopes all file operations to `~/.openroom/sessions/{charId}/{modId}/`.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:312-313](), [apps/webuiapps/src/components/ChatPanel/index.tsx:396-426]()

---

## State Management Patterns

### Custom Hooks

The application uses custom hooks for external store subscription:

#### useWindows Hook

```mermaid
graph LR
    useWindows["useWindows()<br/>(Shell/index.tsx:30)"]
    useSyncExternalStore["useSyncExternalStore<br/>(React)"]
    Subscribe["subscribe<br/>(windowManager)"]
    GetWindows["getWindows<br/>(windowManager)"]
    
    useWindows --> useSyncExternalStore
    useSyncExternalStore --> Subscribe
    useSyncExternalStore --> GetWindows
    
    WindowState["Window[]<br/>state"]
    GetWindows --> WindowState
```

Implementation [apps/webuiapps/src/components/Shell/index.tsx:30-32]():
```typescript
function useWindows() {
  return useSyncExternalStore(subscribe, getWindows);
}
```

This hook subscribes to window manager changes and triggers re-renders when windows open/close.

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:30-32]()

### Ref Pattern for Async Operations

The ChatPanel uses refs to access current state in async callbacks, avoiding stale closures:

```mermaid
graph TB
    State["State (useState)"]
    Ref["Ref (useRef)"]
    AsyncCallback["Async Callback<br/>(runConversation)"]
    
    State --> Ref
    Ref --> AsyncCallback
    
    ConfigState["config state"] --> ConfigRef["configRef.current"]
    MMState["modManager state"] --> MMRef["modManagerRef.current"]
    MemState["memories state"] --> MemRef["memoriesRef.current"]
    
    ConfigRef --> AsyncCallback
    MMRef --> AsyncCallback
    MemRef --> AsyncCallback
```

Example pattern [apps/webuiapps/src/components/ChatPanel/index.tsx:510-519]():
```typescript
const configRef = useRef(config);
configRef.current = config;
// ... later in async function
const cfg = configRef.current; // Always current value
```

This ensures async operations (LLM calls, tool execution) always access the latest state.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:510-519](), [apps/webuiapps/src/components/ChatPanel/index.tsx:628-629]()

### Debounced Persistence

Chat history is saved with a 500ms debounce to avoid excessive I/O:

```mermaid
graph LR
    StateChange["messages/chatHistory<br/>change"]
    UseEffect["useEffect"]
    ClearTimer["clearTimeout<br/>(previous)"]
    SetTimer["setTimeout(500ms)"]
    SaveCall["saveChatHistory()"]
    
    StateChange --> UseEffect
    UseEffect --> ClearTimer
    ClearTimer --> SetTimer
    SetTimer --> SaveCall
```

Implementation [apps/webuiapps/src/components/ChatPanel/index.tsx:358-372]():
```typescript
useEffect(() => {
  if (messages.length === 0 && chatHistory.length === 0) return;
  if (saveTimerRef.current) clearTimeout(saveTimerRef.current);
  saveTimerRef.current = setTimeout(() => {
    saveChatHistory(sessionPathRef.current, messagesRef.current, 
                    chatHistoryRef.current, suggestedRepliesRef.current);
  }, 500);
}, [messages, chatHistory, suggestedReplies]);
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:358-372]()

---

## Component Communication

### Parent-Child Props

The Shell passes callbacks to ChatPanel for coordination:

```mermaid
graph TB
    Shell["Shell"]
    ChatPanel["ChatPanel"]
    
    Shell -->|"onClose: () => void"| ChatPanel
    Shell -->|"visible: boolean"| ChatPanel
    
    ChatPanel -->|"calls onClose()"| SetChatOpen["setChatOpen(false)"]
    Shell -->|"controls visibility"| ChatPanel
```

Implementation [apps/webuiapps/src/components/Shell/index.tsx:212]():
```typescript
<ChatPanel onClose={() => setChatOpen(false)} visible={chatOpen} />
```

The ChatPanel conditionally renders based on `visible` prop [apps/webuiapps/src/components/ChatPanel/index.tsx:915]():
```typescript
if (!visible) return null;
```

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:212](), [apps/webuiapps/src/components/ChatPanel/index.tsx:915]()

### Event-Based Communication

External events flow through subscription patterns:

```mermaid
graph TB
    OSEvent["OS Events<br/>(wallpaper changes)"]
    UserAction["User Actions<br/>(from apps)"]
    
    OnOSEvent["onOSEvent()<br/>(vibeContainerMock)"]
    OnUserAction["onUserAction()<br/>(vibeContainerMock)"]
    
    ShellEffect["Shell useEffect"]
    ChatEffect["ChatPanel useEffect"]
    
    OSEvent --> OnOSEvent
    OnOSEvent --> ShellEffect
    ShellEffect --> SetWallpaper["setWallpaper()"]
    
    UserAction --> OnUserAction
    OnUserAction --> ChatEffect
    ChatEffect --> ActionQueue["actionQueueRef"]
    ActionQueue --> ProcessQueue["processActionQueue()"]
    ProcessQueue --> RunConversation["runConversation()"]
```

#### Shell OS Event Listener

[apps/webuiapps/src/components/Shell/index.tsx:148-154]():
```typescript
useEffect(() => {
  return onOSEvent((event) => {
    if (event.type === 'SET_WALLPAPER' && typeof event.wallpaper_url === 'string') {
      setWallpaper(event.wallpaper_url);
    }
  });
}, []);
```

#### ChatPanel User Action Listener

[apps/webuiapps/src/components/ChatPanel/index.tsx:552-580]():
```typescript
useEffect(() => {
  const unsubscribe = onUserAction((event: unknown) => {
    // ... extract app action
    actionQueueRef.current.push(actionMsg);
    processActionQueue();
  });
  return unsubscribe;
}, [processActionQueue]);
```

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:148-154](), [apps/webuiapps/src/components/ChatPanel/index.tsx:552-580]()

---

## ChatPanel Sub-Components

### Character Avatar Display

The avatar area [apps/webuiapps/src/components/ChatPanel/index.tsx:921-950]() dynamically renders character emotion media:

```mermaid
graph TB
    CurrentEmotion["currentEmotion state"]
    ResolveMedia["resolveEmotionMedia()<br/>(characterManager)"]
    
    CurrentEmotion --> ResolveMedia
    DefaultEmotion["'default'<br/>(fallback)"] --> ResolveMedia
    
    Media["Media object"]
    ResolveMedia --> Media
    
    Media --> CheckType{"media.type"}
    CheckType -->|"'video'"| VideoElement["<video> element<br/>autoPlay, loop/onEnded"]
    CheckType -->|"'image'"| ImgElement["<img> element"]
    
    IsIdle{"currentEmotion<br/>is null?"}
    IsIdle -->|"true"| Loop["loop=true"]
    IsIdle -->|"false"| OnEnded["onEnded:<br/>setCurrentEmotion(undefined)"]
```

Video emotions play once and return to idle [apps/webuiapps/src/components/ChatPanel/index.tsx:944]():
```typescript
onEnded={isIdle ? undefined : () => setCurrentEmotion(undefined)}
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:921-950]()

### Messages Display

The messages area [apps/webuiapps/src/components/ChatPanel/index.tsx:1000-1031]() renders each message with role-specific styling:

| Message Role | CSS Class | Special Rendering |
|--------------|-----------|-------------------|
| `user` | `styles.user` | Plain text |
| `assistant` | `styles.assistant` | `renderMessageContent()` for emotion markup |
| `tool` | `styles.toolInfo` | Plain text |

Assistant messages support emotion markup via `renderMessageContent()` [apps/webuiapps/src/components/ChatPanel/index.tsx:214-227](), which renders text in parentheses (e.g., `(smiles)`) as styled emotion spans.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:1000-1031](), [apps/webuiapps/src/components/ChatPanel/index.tsx:214-227]()

### ActionsTaken Collapsible

The `ActionsTaken` component [apps/webuiapps/src/components/ChatPanel/index.tsx:267-286]() displays tool calls made before a response:

```mermaid
graph LR
    ToolCalls["msg.toolCalls:<br/>string[]"]
    ActionsTaken["<ActionsTaken>"]
    Toggle["Toggle button"]
    List["Collapsible list"]
    
    ToolCalls --> ActionsTaken
    ActionsTaken --> Toggle
    Toggle --> Open["open state"]
    Open --> List
```

Implementation:
```typescript
const ActionsTaken: React.FC<{ calls: string[] }> = ({ calls }) => {
  const [open, setOpen] = useState(false);
  if (calls.length === 0) return null;
  // ... render toggle and collapsible list
};
```

Tool calls are accumulated in `pendingToolCallsRef` during `runConversation()` [apps/webuiapps/src/components/ChatPanel/index.tsx:649]() and attached to the final assistant message.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:267-286](), [apps/webuiapps/src/components/ChatPanel/index.tsx:649]()

### Suggested Replies

Suggested replies [apps/webuiapps/src/components/ChatPanel/index.tsx:1034-1042]() render as clickable buttons below messages:

```typescript
{suggestedReplies.length > 0 && !loading && (
  <div className={styles.suggestedReplies}>
    {suggestedReplies.map((reply, i) => (
      <button onClick={() => handleSend(reply)}>
        {reply}
      </button>
    ))}
  </div>
)}
```

Replies are set by the AI agent via `respond_to_user` tool [apps/webuiapps/src/components/ChatPanel/index.tsx:696-707]() or from mod config opening replies.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:1034-1042](), [apps/webuiapps/src/components/ChatPanel/index.tsx:696-707]()

---

## Component Lifecycle and Effects

### ChatPanel Initialization Sequence

```mermaid
sequenceDiagram
    participant Mount
    participant SyncInit
    participant AsyncLoad
    participant SessionLoad
    participant UIReady
    
    Mount->>SyncInit: useState with sync loaders
    SyncInit->>SyncInit: loadCharacterCollectionSync()
    SyncInit->>SyncInit: loadModCollectionSync()
    SyncInit->>SyncInit: loadChatHistorySync(sessionPath)
    SyncInit->>UIReady: Initial render with cached data
    
    Mount->>AsyncLoad: useEffect([])
    AsyncLoad->>AsyncLoad: loadCharacterCollection()
    AsyncLoad->>AsyncLoad: loadModCollection()
    AsyncLoad->>AsyncLoad: loadConfig()
    AsyncLoad->>UIReady: Update state if data differs
    
    Mount->>SessionLoad: useEffect([sessionPath])
    SessionLoad->>SessionLoad: loadChatHistory(sessionPath)
    SessionLoad->>SessionLoad: loadMemories(sessionPath)
    SessionLoad->>UIReady: Update chat state
```

The initialization sequence ensures:
1. Immediate render with cached data (no loading spinner)
2. File system data overrides if different
3. Session-specific data loads when session changes

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:297-330](), [apps/webuiapps/src/components/ChatPanel/index.tsx:396-449]()

### Effect Dependencies

Key `useEffect` hooks and their dependencies:

| Effect | Dependencies | Purpose |
|--------|--------------|---------|
| Config load | `[]` | One-time file system load |
| Session load | `[sessionPath, modCollection, seedPrologue]` | Reload chat when session changes |
| Chat save | `[messages, chatHistory, suggestedReplies]` | Debounced persistence |
| User action listener | `[processActionQueue]` | Subscribe to app actions |
| Auto-scroll | `[messages, loading]` | Scroll to bottom on new messages |

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:358-580]()

---

## Component Styling Architecture

### SCSS Module Pattern

Both Shell and ChatPanel use SCSS modules for scoped styling:

```mermaid
graph LR
    TSX["Component.tsx"]
    SCSS["Component.module.scss"]
    Styles["styles object"]
    
    TSX -->|"import styles from"| SCSS
    SCSS -->|"compiled to"| Styles
    Styles -->|"className={styles.xxx}"| Elements["JSX elements"]
```

Example usage in Shell [apps/webuiapps/src/components/Shell/index.tsx:28]():
```typescript
import styles from './index.module.scss';
// ... later
<div className={styles.shell}>
```

### Conditional Styling

Dynamic classes applied based on state:

[apps/webuiapps/src/components/Shell/index.tsx:214]():
```typescript
<div className={`${styles.bottomBar} ${chatOpen ? styles.chatOpen : ''}`}>
```

[apps/webuiapps/src/components/Shell/index.tsx:216-220]():
```typescript
<button className={`${styles.barBtn} ${liveWallpaper ? styles.liveOn : styles.liveOff}`}>
```

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:28](), [apps/webuiapps/src/components/Shell/index.tsx:214-240](), [apps/webuiapps/src/components/Shell/index.module.scss:1-257]()

---

## Summary Table: Component Responsibilities

| Component | Primary Responsibility | Key State | Key Interactions |
|-----------|------------------------|-----------|------------------|
| `Shell` | Desktop environment container | `chatOpen`, `windows`, `wallpaper` | Opens apps, toggles chat, handles OS events |
| `ChatPanel` | AI chat interface | `messages`, `chatHistory`, `character`, `modManager` | Runs conversation loop, executes tools, manages session |
| `AppWindow` | Individual app window wrapper | Window position, size | Renders app iframe, handles window controls |
| `CharacterPanel` | Character selection UI | Character collection | Updates active character |
| `ModPanel` | Mod/stage progress UI | Mod collection, stage state | Shows objectives, updates active mod |
| `SettingsModal` | Config management UI | LLM/ImageGen configs | Saves API keys and provider settings |

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:70-255](), [apps/webuiapps/src/components/ChatPanel/index.tsx:292-1090]()

---

# Page: Backend API Layer

# Backend API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/lib/__tests__/chatHistoryStorage.test.ts](apps/webuiapps/src/lib/__tests__/chatHistoryStorage.test.ts)
- [apps/webuiapps/src/lib/chatHistoryStorage.ts](apps/webuiapps/src/lib/chatHistoryStorage.ts)
- [apps/webuiapps/vite.config.ts](apps/webuiapps/vite.config.ts)

</details>



The Backend API Layer provides HTTP endpoints for persistence, configuration, file operations, and LLM proxying. It is implemented as custom Vite plugins that intercept specific routes during development, with the primary storage location being the filesystem at `~/.openroom/`. This layer enables the frontend to read/write data without exposing API keys in the browser, and maintains compatibility with browser localStorage as a cache and offline fallback.

For information about how the frontend consumes these APIs, see [State Management](#2.4). For details on the dual-persistence strategy and cache behavior, see [Data Persistence](#6).

---

## Architecture Overview

The backend is implemented through Vite's plugin system, where each custom plugin registers middleware to intercept specific API routes during development. All plugins are instantiated in the Vite configuration and execute within the Vite development server process.

### Plugin-Based API Architecture

```mermaid
graph TB
    subgraph ViteDevServer["Vite Dev Server Process"]
        ViteCore["Vite Core<br/>Port 3000"]
        
        subgraph CustomPlugins["Custom Vite Plugins"]
            LLMConfigPlugin["llmConfigPlugin()<br/>Plugin Instance"]
            SessionPlugin["sessionDataPlugin()<br/>Plugin Instance"]
            CharPlugin["jsonFilePlugin('characters')<br/>Plugin Instance"]
            ModPlugin["jsonFilePlugin('mods')<br/>Plugin Instance"]
            ProxyPlugin["llmProxyPlugin()<br/>Plugin Instance"]
            LogPlugin["logServerPlugin()<br/>Plugin Instance"]
        end
        
        subgraph PluginHooks["Plugin Hooks"]
            ConfigServer["configureServer(server)"]
            Middleware["server.middlewares.use()"]
        end
    end
    
    subgraph FilesystemStorage["Filesystem: ~/.openroom/"]
        ConfigJSON["config.json"]
        CharsJSON["characters.json"]
        ModsJSON["mods.json"]
        SessionsDir["sessions/{charId}/{modId}/"]
        LogsDir["logs/debug-*.log"]
    end
    
    subgraph ClientRequests["Client HTTP Requests"]
        GetConfig["GET /api/llm-config"]
        PostSession["POST /api/session-data"]
        ProxyReq["POST /api/llm-proxy"]
        LogReq["POST /api/log"]
    end
    
    ViteCore --> LLMConfigPlugin
    ViteCore --> SessionPlugin
    ViteCore --> CharPlugin
    ViteCore --> ModPlugin
    ViteCore --> ProxyPlugin
    ViteCore --> LogPlugin
    
    LLMConfigPlugin --> ConfigServer
    SessionPlugin --> ConfigServer
    ProxyPlugin --> ConfigServer
    
    ConfigServer --> Middleware
    
    GetConfig --> Middleware
    PostSession --> Middleware
    ProxyReq --> Middleware
    LogReq --> Middleware
    
    Middleware --> ConfigJSON
    Middleware --> SessionsDir
    Middleware --> CharsJSON
    Middleware --> ModsJSON
    Middleware --> LogsDir
```

**Sources:** [apps/webuiapps/vite.config.ts:1-491]()

Each plugin implements the `Plugin` interface and registers route handlers via the `configureServer` hook. The middleware intercepts matching routes before Vite's default handlers, allowing custom logic for file I/O, proxying, and logging.

---

## API Endpoints

The following table summarizes all backend API endpoints and their purposes:

| Endpoint | Methods | Purpose | Plugin Function | File Path |
|----------|---------|---------|-----------------|-----------|
| `/api/llm-config` | GET, POST | LLM & ImageGen configuration | `llmConfigPlugin()` | `~/.openroom/config.json` |
| `/api/characters` | GET, POST | Character collection data | `jsonFilePlugin('characters', ...)` | `~/.openroom/characters.json` |
| `/api/mods` | GET, POST | Mod collection data | `jsonFilePlugin('mods', ...)` | `~/.openroom/mods.json` |
| `/api/session-data` | GET, POST, DELETE | Session file operations | `sessionDataPlugin()` | `~/.openroom/sessions/{path}` |
| `/api/session-reset` | DELETE | Session directory reset | `sessionDataPlugin()` | `~/.openroom/sessions/{path}` |
| `/api/llm-proxy` | POST | LLM request proxy | `llmProxyPlugin()` | N/A (proxies to external) |
| `/api/log` | POST | Debug log collection | `logServerPlugin()` | `logs/debug-*.log` |

**Sources:** [apps/webuiapps/vite.config.ts:14-17](), [apps/webuiapps/vite.config.ts:394-399]()

---

## Configuration APIs

Three configuration endpoints use a shared implementation pattern for JSON file persistence: `/api/llm-config`, `/api/characters`, and `/api/mods`.

### LLM Configuration Plugin

The `llmConfigPlugin` manages LLM and image generation settings stored at `~/.openroom/config.json`.

```mermaid
sequenceDiagram
    participant Client
    participant Middleware as "server.middlewares.use('/api/llm-config')"
    participant FS as "fs (Node.js)"
    participant File as "~/.openroom/config.json"
    
    rect rgb(250, 250, 250)
        Note over Client,File: GET Request Flow
        Client->>Middleware: GET /api/llm-config
        Middleware->>FS: existsSync(LLM_CONFIG_FILE)
        alt File exists
            FS->>Middleware: true
            Middleware->>FS: readFileSync(path, 'utf-8')
            FS->>Middleware: JSON content
            Middleware->>Client: 200 OK, content
        else File does not exist
            FS->>Middleware: false
            Middleware->>Client: 200 OK, "{}"
        end
    end
    
    rect rgb(250, 250, 250)
        Note over Client,File: POST Request Flow
        Client->>Middleware: POST /api/llm-config<br/>Body: JSON config
        Middleware->>Middleware: Collect chunks
        Middleware->>Middleware: JSON.parse(body)
        alt Valid JSON
            Middleware->>FS: mkdirSync('~/.openroom', {recursive})
            Middleware->>FS: writeFileSync(path, body)
            Middleware->>Client: 200 OK, {ok: true}
        else Invalid JSON
            Middleware->>Client: 500 Error
        end
    end
```

**Sources:** [apps/webuiapps/vite.config.ts:19-69]()

**Implementation Details:**

- **GET:** Returns file contents if it exists, otherwise returns empty object `{}`
- **POST:** Validates JSON before writing, creates directory if needed
- **Error Handling:** Returns HTTP 500 with error message on failure
- **Content-Type:** Always `application/json`

### Generic JSON File Plugin

The `jsonFilePlugin` factory creates plugins for `characters.json` and `mods.json` using identical logic to `llmConfigPlugin`.

```mermaid
graph LR
    Factory["jsonFilePlugin(name, apiPath, filePath)"]
    
    CharInstance["Plugin Instance:<br/>name='characters'<br/>apiPath='/api/characters'<br/>filePath=CHARACTERS_FILE"]
    
    ModInstance["Plugin Instance:<br/>name='mods'<br/>apiPath='/api/mods'<br/>filePath=MODS_FILE"]
    
    CharFile["~/.openroom/<br/>characters.json"]
    ModFile["~/.openroom/<br/>mods.json"]
    
    Factory --> CharInstance
    Factory --> ModInstance
    
    CharInstance --> CharFile
    ModInstance --> ModFile
```

**Sources:** [apps/webuiapps/vite.config.ts:321-369](), [apps/webuiapps/vite.config.ts:398-399]()

The factory pattern eliminates code duplication while allowing each plugin to maintain its own file path and route.

---

## Session Data API

The `sessionDataPlugin` implements hierarchical file storage under `~/.openroom/sessions/{charId}/{modId}/`, supporting read, write, delete, and directory listing operations.

### Session Path Structure

```mermaid
graph TB
    Sessions["~/.openroom/sessions/"]
    
    CharDir1["{charId}/"]
    CharDir2["{charId}/"]
    
    ModDir1["{modId}/"]
    ModDir2["{modId}/"]
    ModDir3["{modId}/"]
    
    ChatDir["chat/"]
    AppsDir["apps/"]
    MemDir["memories/"]
    
    ChatJSON["chat.json"]
    AppFiles["*.json, *.txt, ..."]
    MemFiles["*.json"]
    
    Sessions --> CharDir1
    Sessions --> CharDir2
    
    CharDir1 --> ModDir1
    CharDir1 --> ModDir2
    CharDir2 --> ModDir3
    
    ModDir1 --> ChatDir
    ModDir1 --> AppsDir
    ModDir1 --> MemDir
    
    ChatDir --> ChatJSON
    AppsDir --> AppFiles
    MemDir --> MemFiles
```

**Sources:** [apps/webuiapps/vite.config.ts:15](), [apps/webuiapps/src/lib/chatHistoryStorage.ts:26-28]()

Each character-mod combination receives an isolated directory, enabling multiple storylines per character without data leakage.

### Request Flow and Path Sanitization

```mermaid
sequenceDiagram
    participant Client
    participant API as "/api/session-data Middleware"
    participant Sanitize as "Path Sanitization"
    participant FS as "File System"
    
    Client->>API: GET /api/session-data?path=char1/mod1/chat/chat.json
    API->>API: Parse URL params
    API->>Sanitize: relPath = "char1/mod1/chat/chat.json"
    Sanitize->>Sanitize: Replace [^a-zA-Z0-9_\-./] → '_'
    Sanitize->>Sanitize: Replace '..' → ''
    Sanitize->>API: safePath = "char1/mod1/chat/chat.json"
    API->>FS: filePath = join(SESSIONS_DIR, safePath)
    FS->>API: Absolute path verified
    API->>FS: Read file
    FS->>Client: File content or {}
```

**Sources:** [apps/webuiapps/vite.config.ts:76-234](), [apps/webuiapps/vite.config.ts:93-95]()

**Path Sanitization Rules:**
- Only allows alphanumeric, underscore, hyphen, dot, forward slash
- Removes `..` to prevent directory traversal attacks
- All other characters replaced with `_`

### Supported Operations

#### File Read (GET)

```mermaid
graph TB
    GetReq["GET /api/session-data?path={path}"]
    CheckExists{"File exists?"}
    CheckType{"Binary or Text?"}
    
    ReadBinary["Read as Buffer<br/>fs.readFileSync(path)"]
    ReadText["Read as UTF-8<br/>fs.readFileSync(path, 'utf-8')"]
    
    BinaryMimes["Check extension:<br/>png, jpg, gif, webp<br/>mp4, webm, etc."]
    
    ReturnBinary["Set Content-Type: image/*<br/>Return binary"]
    ReturnText["Set Content-Type: application/json<br/>Return text"]
    ReturnEmpty["Return '{}'"]
    
    GetReq --> CheckExists
    CheckExists -->|Yes| CheckType
    CheckExists -->|No| ReturnEmpty
    
    CheckType --> BinaryMimes
    BinaryMimes -->|Binary| ReadBinary
    BinaryMimes -->|Text| ReadText
    
    ReadBinary --> ReturnBinary
    ReadText --> ReturnText
```

**Sources:** [apps/webuiapps/vite.config.ts:120-152]()

The API auto-detects binary files by extension and sets appropriate Content-Type headers.

#### File Write (POST)

**Request:**
```
POST /api/session-data?path=char1/mod1/apps/diary.json
Content-Type: application/json

{"entries": [...]}
```

**Implementation:**
1. Collects request body chunks via `req.on('data')`
2. Checks `Content-Type` header
3. Creates parent directory with `fs.mkdirSync(dir, {recursive: true})`
4. Writes buffer (binary) or string (text) to file
5. Returns `{ok: true}`

**Sources:** [apps/webuiapps/vite.config.ts:154-180]()

#### File Delete (DELETE)

Removes a single file if it exists:

```
DELETE /api/session-data?path=char1/mod1/apps/temp.txt
```

**Sources:** [apps/webuiapps/vite.config.ts:182-194]()

#### Directory Listing (GET + action=list)

Returns all files and subdirectories within a path:

```
GET /api/session-data?action=list&path=char1/mod1/apps
```

**Response Format:**
```json
{
  "files": [
    {"path": "char1/mod1/apps/diary.json", "type": 0, "size": 1234},
    {"path": "char1/mod1/apps/images/", "type": 1, "size": 0}
  ],
  "not_exists": false
}
```

**Field Definitions:**
- `type`: `0` = file, `1` = directory
- `size`: File size in bytes (0 for directories)
- `not_exists`: `true` if the directory doesn't exist

**Sources:** [apps/webuiapps/vite.config.ts:97-118]()

### Session Reset Endpoint

The `/api/session-reset` endpoint provides bulk deletion of entire session directories:

```
DELETE /api/session-reset?path=char1/mod1
```

This recursively removes the directory and all contents using `fs.rmSync(targetDir, {recursive: true, force: true})`.

**Sources:** [apps/webuiapps/vite.config.ts:200-231]()

---

## LLM Proxy API

The `llmProxyPlugin` enables the frontend to communicate with external LLM providers without exposing API keys in the browser. It forwards requests with custom header transformation.

### Request Flow

```mermaid
sequenceDiagram
    participant Frontend
    participant Proxy as "/api/llm-proxy"
    participant Transform as "Header Transformation"
    participant External as "External LLM API<br/>(OpenAI/Anthropic/etc.)"
    
    Frontend->>Proxy: POST /api/llm-proxy<br/>X-LLM-Target-URL: https://api.openai.com/v1/chat/completions<br/>X-Custom-Authorization: Bearer sk-...<br/>Body: {...}
    
    Proxy->>Proxy: Extract X-LLM-Target-URL
    Proxy->>Proxy: Collect body chunks
    
    Proxy->>Transform: Forward headers
    Transform->>Transform: Skip: host, connection, content-length
    Transform->>Transform: Remove 'x-custom-' prefix:<br/>X-Custom-Authorization → Authorization
    Transform->>Proxy: Transformed headers
    
    Proxy->>External: POST to targetUrl<br/>Headers: {Authorization: Bearer sk-...}<br/>Body: {...}
    
    External-->>Proxy: Streaming response
    
    loop Stream chunks
        Proxy-->>Frontend: Transfer-Encoding: chunked<br/>Write chunk
    end
    
    Proxy-->>Frontend: End response
```

**Sources:** [apps/webuiapps/vite.config.ts:254-319]()

### Header Transformation Logic

The proxy implements a header transformation strategy to work around browser security restrictions:

1. **Target URL Extraction:** The `X-LLM-Target-URL` header specifies the destination API endpoint
2. **Custom Header Unwrapping:** Headers prefixed with `x-custom-` are unwrapped:
   - `X-Custom-Authorization` → `Authorization`
   - `X-Custom-Content-Type` → `Content-Type` (if needed)
3. **Skip Headers:** `host`, `connection`, `content-length`, `x-llm-target-url` are filtered out
4. **Forwarding:** All other headers pass through unchanged

**Sources:** [apps/webuiapps/vite.config.ts:272-282]()

This design allows the frontend to send API keys securely while the Vite server handles the actual external requests.

### Streaming Response Handling

The proxy preserves streaming responses from LLM providers:

```javascript
// From vite.config.ts:295-306
const reader = (fetchRes.body as ReadableStream<Uint8Array>).getReader();
const pump = async () => {
  let done = false;
  while (!done) {
    const result = await reader.read();
    done = result.done;
    if (!done) res.write(result.value);
  }
  res.end();
};
```

This enables real-time token-by-token streaming from models like GPT-4 or Claude.

**Sources:** [apps/webuiapps/vite.config.ts:295-306]()

---

## Debug Log Server

The `logServerPlugin` accepts log messages from the browser and writes them to local files for debugging.

### Log File Naming

```mermaid
graph LR
    GenName["generateLogFileName()"]
    Timestamp["Date.now()"]
    Format["Format: 'debug-{timestamp}.log'"]
    LogDir["logs/"]
    FullPath["logs/debug-1234567890.log"]
    
    GenName --> Timestamp
    Timestamp --> Format
    Format --> LogDir
    LogDir --> FullPath
```

**Sources:** [apps/webuiapps/vite.config.ts:238-251](), [apps/webuiapps/src/lib/logPlugin.ts:1-13]() (inferred)

### Request Format

```
POST /api/log
Content-Type: application/json

{
  "level": "info",
  "message": "User clicked send button",
  "timestamp": 1234567890,
  "context": {...}
}
```

Log entries are appended to the current day's log file with newline delimiters.

**Sources:** [apps/webuiapps/vite.config.ts:236-252]()

---

## Chat History Persistence

While the session data API handles generic file operations, chat history has a dedicated client-side wrapper in `chatHistoryStorage.ts`.

### Storage Architecture

```mermaid
graph TB
    ChatPanel["ChatPanel Component"]
    
    SaveFunc["saveChatHistory(sessionPath, messages, chatHistory)"]
    LoadFunc["loadChatHistory(sessionPath)"]
    
    SessionAPI["/api/session-data?path={sessionPath}/chat/chat.json"]
    
    FileOnDisk["~/.openroom/sessions/<br/>{charId}/{modId}/chat/chat.json"]
    
    DataStructure["ChatHistoryData {<br/>  version: 1<br/>  savedAt: number<br/>  messages: DisplayMessage[]<br/>  chatHistory: ChatMessage[]<br/>  suggestedReplies?: string[]<br/>}"]
    
    ChatPanel --> SaveFunc
    ChatPanel --> LoadFunc
    
    SaveFunc --> SessionAPI
    LoadFunc --> SessionAPI
    
    SessionAPI --> FileOnDisk
    
    FileOnDisk --> DataStructure
```

**Sources:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:1-88]()

### Data Structure

The `ChatHistoryData` interface defines the persisted format:

```typescript
interface ChatHistoryData {
  version: 1;              // Schema version
  savedAt: number;         // Unix timestamp
  messages: DisplayMessage[];     // UI display messages
  chatHistory: ChatMessage[];     // LLM conversation history
  suggestedReplies?: string[];    // Optional quick replies
}
```

**Sources:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:17-23]()

### API Helper Functions

| Function | Purpose | HTTP Method |
|----------|---------|-------------|
| `buildSessionPath(charId, modId)` | Constructs `{charId}/{modId}` path | N/A |
| `loadChatHistory(sessionPath)` | Loads chat data from API | GET |
| `saveChatHistory(sessionPath, messages, chatHistory, suggestedReplies)` | Saves chat data to API | POST |
| `clearChatHistory(sessionPath)` | Deletes chat data | DELETE |

**Sources:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:25-87]()

All functions build the API URL using:
```typescript
function apiUrl(sessionPath: string, file: string): string {
  return `/api/session-data?path=${encodeURIComponent(`${sessionPath}/chat/${file}`)}`;
}
```

**Sources:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:32-34]()

---

## Filesystem Directory Layout

The complete directory structure managed by the backend:

```
~/.openroom/
├── config.json                    # LLM & ImageGen config (llmConfigPlugin)
├── characters.json                # Character collection (charactersPlugin)
├── mods.json                      # Mod collection (modsPlugin)
└── sessions/
    └── {charId}/
        └── {modId}/
            ├── chat/
            │   └── chat.json      # Chat history (sessionDataPlugin)
            ├── apps/
            │   ├── diary/
            │   │   └── entries.json
            │   └── canvas/
            │       └── drawings.json
            └── memories/
                └── *.json

Project Root:
└── logs/
    ├── debug-1234567890.log       # Debug logs (logServerPlugin)
    └── debug-1234567891.log
```

**Sources:** [apps/webuiapps/vite.config.ts:14-17]()

Each file/directory is managed by specific plugin middleware, with session data scoped to character-mod pairs.

---

## Error Handling

All plugins follow a consistent error handling pattern:

| Scenario | HTTP Status | Response Body |
|----------|-------------|---------------|
| Success | 200 | `{ok: true}` or file content |
| Missing required parameter | 400 | `{error: "Missing path parameter"}` |
| Method not allowed | 405 | `{error: "Method not allowed"}` |
| File system error | 500 | `{error: "..."}` |
| External API error (proxy) | 502 | `{error: "..."}` |

Error messages are serialized using `String(err)` for safety, and operations fail gracefully without crashing the server.

**Sources:** [apps/webuiapps/vite.config.ts:38-40](), [apps/webuiapps/vite.config.ts:64-65](), [apps/webuiapps/vite.config.ts:311-314]()

---

## Summary

The Backend API Layer provides a lightweight, plugin-based HTTP interface for all persistence and external communication needs. By implementing everything as Vite middleware, the system avoids the complexity of a separate backend server while maintaining clear separation between client and server responsibilities. The dual-persistence strategy (filesystem + localStorage) ensures data durability while enabling offline operation.

**Sources:** [apps/webuiapps/vite.config.ts:1-491]()

---

# Page: AI Integration Architecture

# AI Integration Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)
- [apps/webuiapps/src/lib/imageGenClient.ts](apps/webuiapps/src/lib/imageGenClient.ts)
- [apps/webuiapps/src/lib/llmClient.ts](apps/webuiapps/src/lib/llmClient.ts)

</details>



## Purpose and Scope

This document describes the AI integration layer that enables OpenRoom to communicate with external LLM and image generation services. The architecture supports multiple AI providers through a unified abstraction layer, implements secure API proxying, and orchestrates the tool execution system that enables the AI agent to interact with the desktop environment.

For information about the tool definitions and execution logic, see [Tool Execution System](#5.2). For character-specific prompt construction, see [Character System](#4.3). For the conversation loop that orchestrates multi-turn tool use, see [Conversation Loop](#4.2).

---

## Multi-Provider LLM Architecture

OpenRoom supports four LLM providers through a unified client interface: OpenAI, Anthropic, DeepSeek, and MiniMax. Each provider implements a different API format, which the system abstracts behind a common interface.

### Provider Configuration

The `LLMConfig` interface defines the configuration structure for all providers:

```typescript
interface LLMConfig {
  provider: 'openai' | 'anthropic' | 'deepseek' | 'minimax';
  apiKey: string;
  baseUrl: string;
  model: string;
  customHeaders?: string;
}
```

Default configurations are defined for each provider in [apps/webuiapps/src/lib/llmClient.ts:73-86]():

| Provider | Base URL | Default Model |
|----------|----------|---------------|
| OpenAI | `https://api.openai.com` | `gpt-5.3-chat-latest` |
| Anthropic | `https://api.anthropic.com` | `claude-opus-4-6` |
| DeepSeek | `https://api.deepseek.com` | `deepseek-chat` |
| MiniMax | `https://api.minimax.io/anthropic` | `MiniMax-M2.5` |

### Provider Abstraction Layer

The `chat()` function in [apps/webuiapps/src/lib/llmClient.ts:152-170]() routes requests to provider-specific implementations:

```mermaid
graph TD
    ChatRequest["chat(messages, tools, config)"]
    ProviderCheck{"config.provider"}
    OpenAIFlow["chatOpenAI()"]
    AnthropicFlow["chatAnthropic()"]
    
    ChatRequest --> ProviderCheck
    ProviderCheck -->|"openai / deepseek"| OpenAIFlow
    ProviderCheck -->|"anthropic / minimax"| AnthropicFlow
    
    OpenAIFlow --> OpenAIFormat["OpenAI Format<br/>tools array<br/>tool_calls response"]
    AnthropicFlow --> AnthropicFormat["Anthropic Format<br/>tool_use blocks<br/>tool_result messages"]
    
    OpenAIFormat --> ProxyAPI["/api/llm-proxy"]
    AnthropicFormat --> ProxyAPI
    
    ProxyAPI --> UnifiedResponse["LLMResponse<br/>{content, toolCalls[]}"]
```

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:152-170](), [apps/webuiapps/src/lib/llmClient.ts:172-232](), [apps/webuiapps/src/lib/llmClient.ts:234-352]()

---

## API Proxy Architecture

The system implements a critical security layer by proxying all LLM and image generation requests through the backend. This architecture prevents API keys from being exposed in the browser and enables custom header forwarding.

### Proxy Request Flow

```mermaid
sequenceDiagram
    participant ChatPanel as "ChatPanel Component"
    participant LLMClient as "llmClient.chat()"
    participant ProxyAPI as "/api/llm-proxy<br/>(Vite Plugin)"
    participant External as "External LLM API<br/>(OpenAI/Anthropic/etc)"
    
    ChatPanel->>LLMClient: "chat(messages, tools, config)"
    LLMClient->>LLMClient: "Build provider-specific<br/>request body"
    LLMClient->>ProxyAPI: "POST /api/llm-proxy<br/>X-LLM-Target-URL header<br/>Authorization/x-api-key"
    ProxyAPI->>ProxyAPI: "Extract target URL<br/>Forward custom headers"
    ProxyAPI->>External: "Forward request to<br/>actual API endpoint"
    External-->>ProxyAPI: "API response"
    ProxyAPI-->>LLMClient: "Proxy response"
    LLMClient->>LLMClient: "Parse provider-specific<br/>response format"
    LLMClient-->>ChatPanel: "LLMResponse<br/>{content, toolCalls[]}"
```

### Custom Header Forwarding

The proxy implements a security mechanism for custom headers. Headers specified in configuration are prefixed with `x-custom-` before being sent to the proxy, which strips the prefix and forwards the original header to the target API:

[apps/webuiapps/src/lib/llmClient.ts:17-32]() parses custom headers from the configuration string format (`"Key: Value"` per line) and prefixes them with `x-custom-`. The backend proxy plugin then strips this prefix and forwards the headers to the external API.

**Target URL Header:** The special header `X-LLM-Target-URL` tells the proxy which external endpoint to forward the request to, enabling a single proxy endpoint to serve multiple providers.

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:17-32](), [apps/webuiapps/src/lib/llmClient.ts:196-205](), [apps/webuiapps/src/lib/llmClient.ts:304-314]()

---

## OpenAI-Format Request/Response

OpenAI and DeepSeek use the same API format, implemented in [apps/webuiapps/src/lib/llmClient.ts:172-232]().

### Request Structure

```typescript
{
  model: "gpt-5.3-chat-latest",
  messages: [
    { role: "system", content: "..." },
    { role: "user", content: "..." },
    { role: "assistant", content: "...", tool_calls: [...] },
    { role: "tool", content: "...", tool_call_id: "..." }
  ],
  tools: [
    {
      type: "function",
      function: {
        name: "respond_to_user",
        description: "...",
        parameters: { type: "object", properties: {...}, required: [...] }
      }
    }
  ]
}
```

### Response Parsing

The response from OpenAI-format APIs contains tool calls directly in the assistant message:

```typescript
{
  choices: [{
    message: {
      content: "...",
      tool_calls: [
        { id: "call_123", type: "function", function: { name: "...", arguments: "..." } }
      ]
    }
  }]
}
```

The client extracts `tool_calls` from the first choice and normalizes them into the unified `LLMResponse` format.

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:172-232]()

---

## Anthropic-Format Request/Response

Anthropic (and MiniMax, which uses Anthropic's API format) require message format conversion, implemented in [apps/webuiapps/src/lib/llmClient.ts:234-352]().

### Message Format Conversion

Anthropic uses a different message structure that requires conversion:

```mermaid
graph LR
    subgraph "OpenAI Format (Internal)"
        OAISystem["system message<br/>role: 'system'"]
        OAIToolMsg["tool message<br/>role: 'tool'<br/>tool_call_id"]
        OAIAssistant["assistant with tools<br/>role: 'assistant'<br/>tool_calls[]"]
    end
    
    subgraph "Anthropic Format (External)"
        AnthSystem["system parameter<br/>top-level field"]
        AnthToolResult["user message<br/>content: [tool_result]<br/>tool_use_id"]
        AnthAssistant["assistant message<br/>content: [text, tool_use]"]
    end
    
    OAISystem -->|"Extract to<br/>system field"| AnthSystem
    OAIToolMsg -->|"Convert to<br/>tool_result block"| AnthToolResult
    OAIAssistant -->|"Convert to<br/>tool_use blocks"| AnthAssistant
```

### Tool Format Conversion

Tools are also converted from OpenAI format to Anthropic format:

**OpenAI format:**
```typescript
{
  type: "function",
  function: {
    name: "respond_to_user",
    description: "...",
    parameters: { type: "object", properties: {...}, required: [...] }
  }
}
```

**Anthropic format:**
```typescript
{
  name: "respond_to_user",
  description: "...",
  input_schema: { type: "object", properties: {...}, required: [...] }
}
```

The conversion happens in [apps/webuiapps/src/lib/llmClient.ts:275-279]().

### Response Parsing

Anthropic responses contain content blocks that include both text and tool use:

```typescript
{
  content: [
    { type: "text", text: "..." },
    { type: "tool_use", id: "...", name: "...", input: {...} }
  ]
}
```

The client iterates through content blocks in [apps/webuiapps/src/lib/llmClient.ts:328-341](), extracting text content and converting tool_use blocks back into the unified `ToolCall[]` format.

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:234-352]()

---

## Image Generation Integration

OpenRoom supports two image generation providers: OpenAI (DALL-E) and Gemini. The integration follows the same proxy-based architecture as LLM integration.

### Image Generation Configuration

```mermaid
graph TB
    ImageGenConfig["ImageGenConfig"]
    
    ImageGenConfig --> Provider["provider<br/>'openai' | 'gemini'"]
    ImageGenConfig --> APIKey["apiKey: string"]
    ImageGenConfig --> BaseURL["baseUrl: string"]
    ImageGenConfig --> Model["model: string"]
    ImageGenConfig --> CustomHeaders["customHeaders?: string"]
    
    Provider --> OpenAIDefault["OpenAI defaults<br/>api.openai.com<br/>gpt-image-1.5"]
    Provider --> GeminiDefault["Gemini defaults<br/>generativelanguage.googleapis.com<br/>gemini-3.1-flash-image-preview"]
```

Default configurations are defined in [apps/webuiapps/src/lib/imageGenClient.ts:26-37]().

### Request Flow by Provider

```mermaid
sequenceDiagram
    participant Tool as "generate_image tool"
    participant GenClient as "imageGenClient"
    participant Proxy as "/api/llm-proxy"
    participant API as "External API"
    
    Tool->>GenClient: "generateImage(prompt, config)"
    GenClient->>GenClient: "Check config.provider"
    
    alt OpenAI Provider
        GenClient->>Proxy: "POST /v1/images/generations<br/>{model, prompt, n: 1,<br/>response_format: 'b64_json'}"
        Proxy->>API: "Forward to OpenAI"
        API-->>Proxy: "{data: [{b64_json: '...'}]}"
    else Gemini Provider
        GenClient->>Proxy: "POST /v1beta/models/X:generateContent<br/>{contents, generationConfig:<br/>{responseModalities: ['IMAGE']}}"
        Proxy->>API: "Forward to Gemini"
        API-->>Proxy: "{candidates: [{content:<br/>{parts: [{inlineData}]}}]}"
    end
    
    Proxy-->>GenClient: "Provider-specific response"
    GenClient->>GenClient: "Extract base64 + mimeType"
    GenClient-->>Tool: "ImageGenResult<br/>{base64, mimeType}"
```

### OpenAI Image Generation

[apps/webuiapps/src/lib/imageGenClient.ts:115-148]() implements OpenAI's DALL-E API:

- Target endpoint: `{baseUrl}/v1/images/generations`
- Request format: `{ model, prompt, n: 1, response_format: 'b64_json' }`
- Authorization: `Bearer {apiKey}` header
- Response extraction: `data[0].b64_json`

### Gemini Image Generation

[apps/webuiapps/src/lib/imageGenClient.ts:150-189]() implements Gemini's image generation API:

- Target endpoint: `{baseUrl}/v1beta/models/{model}:generateContent`
- Request format: `{ contents: [{ parts: [{ text: prompt }] }], generationConfig: { responseModalities: ['IMAGE'] } }`
- Authorization: `x-goog-api-key: {apiKey}` header
- Response extraction: `candidates[0].content.parts.find(p => p.inlineData)`

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:96-189]()

---

## Tool Execution Integration

The AI integration architecture includes a tool execution framework that bridges LLM responses to system actions. The framework defines how tools are described to the LLM and how their results are fed back into the conversation.

### Tool Definition Structure

All tools follow a standard definition format:

```typescript
interface ToolDef {
  type: 'function';
  function: {
    name: string;
    description: string;
    parameters: {
      type: 'object';
      properties: Record<string, unknown>;
      required: string[];
    };
  };
}
```

### Tool Registry and Execution Flow

```mermaid
graph TB
    subgraph "Tool Registration"
        RespondTool["respond_to_user<br/>getRespondToUserToolDef()"]
        FinishTarget["finish_target<br/>getFinishTargetToolDef()"]
        ListApps["list_apps<br/>getListAppsToolDefinition()"]
        AppAction["app_action<br/>getAppActionToolDefinition()"]
        FileTools["File tools<br/>getFileToolDefinitions()"]
        MemoryTools["Memory tools<br/>getMemoryToolDefinitions()"]
        ImageTools["generate_image<br/>getImageGenToolDefinitions()"]
    end
    
    subgraph "Tool Execution"
        ToolArray["tools[] array"]
        LLMRequest["LLM API Request"]
        ToolCalls["LLM returns tool_calls[]"]
        ExecuteLoop["For each tool call"]
        ExecuteSwitch{"Tool name"}
        
        ToolArray --> LLMRequest
        LLMRequest --> ToolCalls
        ToolCalls --> ExecuteLoop
        ExecuteLoop --> ExecuteSwitch
        
        ExecuteSwitch -->|"respond_to_user"| RespondExec["Update UI<br/>Display message<br/>Set emotion"]
        ExecuteSwitch -->|"finish_target"| TargetExec["modManager.finishTarget()<br/>Update mod state"]
        ExecuteSwitch -->|"list_apps"| ListExec["executeListApps()<br/>Return app registry"]
        ExecuteSwitch -->|"app_action"| AppExec["dispatchAgentAction()<br/>postMessage to iframe"]
        ExecuteSwitch -->|"file_*"| FileExec["executeFileTool()<br/>diskStorage operations"]
        ExecuteSwitch -->|"save_memory"| MemExec["executeMemoryTool()<br/>Save to session"]
        ExecuteSwitch -->|"generate_image"| ImgExec["executeImageGenTool()<br/>Call image API"]
    end
    
    RespondTool --> ToolArray
    FinishTarget --> ToolArray
    ListApps --> ToolArray
    AppAction --> ToolArray
    FileTools --> ToolArray
    MemoryTools --> ToolArray
    ImageTools --> ToolArray
```

### Tool Execution in Conversation Loop

The conversation loop in [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906]() integrates tool execution:

1. **Tool Collection** ([apps/webuiapps/src/components/ChatPanel/index.tsx:630-638]()): All available tool definitions are gathered into a single array
2. **LLM Invocation** ([apps/webuiapps/src/components/ChatPanel/index.tsx:653]()): The `chat()` function is called with messages, tools, and config
3. **Tool Call Iteration** ([apps/webuiapps/src/components/ChatPanel/index.tsx:680-901]()): Each returned tool call is executed based on its name
4. **Result Injection** ([apps/webuiapps/src/components/ChatPanel/index.tsx:716-718]()): Tool results are added as tool-role messages back into the conversation
5. **Loop Continuation** ([apps/webuiapps/src/components/ChatPanel/index.tsx:651-669]()): The loop continues up to 10 iterations until the LLM calls `respond_to_user`

### Tool Result Handling

Different tools return different types of results:

| Tool Category | Result Format | Injection Method |
|---------------|---------------|------------------|
| `respond_to_user` | Message delivered confirmation | Added as tool message ([apps/webuiapps/src/components/ChatPanel/index.tsx:715-718]()) |
| `finish_target` | Target completion status JSON | Added as tool message ([apps/webuiapps/src/components/ChatPanel/index.tsx:739-741]()) |
| File operations | Success message or file contents | Added as tool message ([apps/webuiapps/src/components/ChatPanel/index.tsx:773-776]()) |
| `generate_image` | Image URL or error | Added as tool message, image displayed separately ([apps/webuiapps/src/components/ChatPanel/index.tsx:806-809]()) |
| Memory operations | Confirmation message | Added as tool message ([apps/webuiapps/src/components/ChatPanel/index.tsx:833-836]()) |
| App actions | Action result from iframe | Added as tool message ([apps/webuiapps/src/components/ChatPanel/index.tsx:879-881]()) |

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906](), [apps/webuiapps/src/components/ChatPanel/index.tsx:103-165]()

---

## Configuration Management

The AI integration layer implements a dual-persistence strategy for storing configuration data, ensuring both durability and offline capability.

### Configuration Structure

```mermaid
graph TB
    PersistedConfig["PersistedConfig<br/>(on disk)"]
    
    PersistedConfig --> LLMConfig["llm: LLMConfig"]
    PersistedConfig --> ImageGenConfig["imageGen?: ImageGenConfig"]
    
    LLMConfig --> LLMProvider["provider: LLMProvider"]
    LLMConfig --> LLMKey["apiKey: string"]
    LLMConfig --> LLMBase["baseUrl: string"]
    LLMConfig --> LLMModel["model: string"]
    LLMConfig --> LLMHeaders["customHeaders?: string"]
    
    ImageGenConfig --> IGProvider["provider: ImageGenProvider"]
    ImageGenConfig --> IGKey["apiKey: string"]
    ImageGenConfig --> IGBase["baseUrl: string"]
    ImageGenConfig --> IGModel["model: string"]
    ImageGenConfig --> IGHeaders["customHeaders?: string"]
```

Both LLM and image generation configurations can be stored atomically in a single persisted config object.

### Load Strategy with Fallback

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant LoadFunc as "loadConfig() /<br/>loadImageGenConfig()"
    participant API as "/api/llm-config"
    participant LocalStorage as "localStorage"
    
    Component->>LoadFunc: "Load configuration"
    LoadFunc->>API: "GET /api/llm-config"
    
    alt API Available (Dev Mode)
        API-->>LoadFunc: "PersistedConfig from ~/.openroom/"
        LoadFunc->>LocalStorage: "Cache config"
        LoadFunc-->>Component: "Config from file"
    else API Unavailable (Offline/Production)
        API--xLoadFunc: "Network error / 404"
        LoadFunc->>LocalStorage: "Read cached config"
        LocalStorage-->>LoadFunc: "Cached config"
        LoadFunc-->>Component: "Cached config or null"
    end
```

The load functions [apps/webuiapps/src/lib/llmClient.ts:97-116]() and [apps/webuiapps/src/lib/imageGenClient.ts:49-63]() implement this fallback strategy:

1. Attempt to load from file via `/api/llm-config` (primary source)
2. If successful, cache in `localStorage` and return
3. If API fails, fall back to `localStorage` cache
4. Return `null` if no configuration exists

### Save Strategy with Dual Write

```mermaid
sequenceDiagram
    participant Component as "SettingsModal"
    participant SaveFunc as "saveConfig(config, imageGenConfig)"
    participant LocalStorage as "localStorage"
    participant API as "/api/llm-config"
    
    Component->>SaveFunc: "Save updated config"
    SaveFunc->>LocalStorage: "Immediate synchronous write"
    LocalStorage-->>SaveFunc: "Written"
    SaveFunc->>API: "POST /api/llm-config<br/>{llm, imageGen?}"
    
    alt API Available
        API-->>SaveFunc: "200 OK (written to disk)"
    else API Unavailable
        API--xSaveFunc: "Network error"
        Note over SaveFunc: "Continue silently<br/>(localStorage already written)"
    end
    
    SaveFunc-->>Component: "Save complete"
```

The save function [apps/webuiapps/src/lib/llmClient.ts:122-137]() writes to both locations:

1. Write to `localStorage` immediately (synchronous)
2. Write to persistent file via API (best-effort, async)
3. If file write fails, the app continues with `localStorage` data

This ensures the UI always has configuration data available, even when the backend API is unavailable.

### Synchronous Load Helper

For initialization and React component rendering, synchronous config access is needed. The `loadConfigSync()` and `loadImageGenConfigSync()` functions ([apps/webuiapps/src/lib/llmClient.ts:139-147](), [apps/webuiapps/src/lib/imageGenClient.ts:65-73]()) read directly from `localStorage`, assuming the async load has already populated the cache.

**Usage pattern:**
```typescript
// Component initialization
const [config, setConfig] = useState<LLMConfig | null>(loadConfigSync);

// Later: async refresh
useEffect(() => {
  loadConfig().then(fileConfig => {
    if (fileConfig) setConfig(fileConfig);
  });
}, []);
```

This pattern appears in [apps/webuiapps/src/components/ChatPanel/index.tsx:327-330]() and [apps/webuiapps/src/components/ChatPanel/index.tsx:432-448]().

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:97-147](), [apps/webuiapps/src/lib/imageGenClient.ts:49-77](), [apps/webuiapps/src/components/ChatPanel/index.tsx:327-330](), [apps/webuiapps/src/components/ChatPanel/index.tsx:432-448]()

---

## Integration with ChatPanel

The `ChatPanel` component serves as the integration point where all AI systems come together:

### Initialization and State Management

```mermaid
graph TB
    ChatPanelMount["ChatPanel component mounts"]
    
    ChatPanelMount --> SyncLoad["Synchronous state init<br/>loadConfigSync()<br/>loadImageGenConfigSync()"]
    ChatPanelMount --> AsyncLoad["useEffect: Async load<br/>loadConfig()<br/>loadImageGenConfig()"]
    
    SyncLoad --> InitialState["Initial state from cache<br/>config, imageGenConfig"]
    AsyncLoad --> UpdateState["Update state if file<br/>config differs from cache"]
    
    UpdateState --> SettingsUI["Settings Modal<br/>displays current config"]
    
    SettingsUI --> UserEdit["User edits config"]
    UserEdit --> SaveBoth["saveConfig(llm, imageGen)<br/>Writes to both storage layers"]
    SaveBoth --> StateUpdate["Update React state<br/>setConfig(), setImageGenConfig()"]
```

This initialization pattern in [apps/webuiapps/src/components/ChatPanel/index.tsx:327-449]() ensures:
- Instant rendering with cached data
- Graceful degradation if backend is unavailable  
- File-based config takes precedence when available
- Seamless offline operation

### Message Send and AI Response Flow

```mermaid
sequenceDiagram
    participant User
    participant ChatPanel as "ChatPanel.handleSend()"
    participant RunConv as "runConversation()"
    participant BuildSP as "buildSystemPrompt()"
    participant LLMClient as "chat()"
    participant ToolExec as "Tool Executors"
    participant UI as "UI Update"
    
    User->>ChatPanel: "Type message & send"
    ChatPanel->>ChatPanel: "Add user message to state"
    ChatPanel->>RunConv: "runConversation(newHistory, config)"
    RunConv->>BuildSP: "Build system prompt<br/>character + mod + memories"
    BuildSP-->>RunConv: "System prompt text"
    RunConv->>LLMClient: "chat([system, ...history], tools[], config)"
    LLMClient-->>RunConv: "LLMResponse {content, toolCalls[]}"
    
    loop For each tool call (max 10 iterations)
        RunConv->>ToolExec: "Execute tool by name"
        ToolExec-->>RunConv: "Tool result"
        RunConv->>LLMClient: "Continue conversation<br/>with tool results"
        LLMClient-->>RunConv: "Next response"
    end
    
    RunConv->>UI: "respond_to_user called:<br/>display message, emotion"
    UI->>User: "Show AI response"
```

The flow in [apps/webuiapps/src/components/ChatPanel/index.tsx:583-620]() (message send) and [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906]() (conversation loop) demonstrates how the AI integration components work together to produce a complete interaction cycle.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:327-449](), [apps/webuiapps/src/components/ChatPanel/index.tsx:583-906]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/lib/__tests__/chatHistoryStorage.test.ts](apps/webuiapps/src/lib/__tests__/chatHistoryStorage.test.ts)
- [apps/webuiapps/src/lib/characterManager.ts](apps/webuiapps/src/lib/characterManager.ts)
- [apps/webuiapps/src/lib/chatHistoryStorage.ts](apps/webuiapps/src/lib/chatHistoryStorage.ts)
- [apps/webuiapps/src/lib/diskStorage.ts](apps/webuiapps/src/lib/diskStorage.ts)
- [apps/webuiapps/src/lib/modManager.ts](apps/webuiapps/src/lib/modManager.ts)

</details>



State management in OpenRoom coordinates multiple interrelated data systems that enable isolated, session-based AI interactions. This page documents how character configurations, story progression, chat history, and application data are organized, stored, and synchronized across localStorage and filesystem persistence layers.

For AI agent context management and memory tools, see [Memory and Context Management](#5.4). For the persistence APIs that store this state, see [Data Persistence](#6).

---

## Overview

OpenRoom implements a **session-based state isolation model** where each combination of character and mod creates a unique session context. This architecture enables the same character to participate in multiple storylines (mods) without data leakage, and allows users to switch between different character-mod pairs while maintaining independent state.

State is organized into four primary domains:

| Domain | Manager | Persistence Path | Scope |
|--------|---------|-----------------|-------|
| Characters | `CharacterCollection` | `~/.openroom/characters.json` | Global |
| Mods | `ModCollection` | `~/.openroom/mods.json` | Global |
| Chat History | `ChatHistoryData` | `~/.openroom/sessions/{charId}/{modId}/chat.json` | Per-session |
| App Files | File operations | `~/.openroom/sessions/{charId}/{modId}/apps/` | Per-session |

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:1-378](), [apps/webuiapps/src/lib/modManager.ts:1-528](), [apps/webuiapps/src/lib/chatHistoryStorage.ts:1-88](), [apps/webuiapps/src/lib/diskStorage.ts:1-150]()

---

## Session Path Architecture

### Session Path Computation

The session path is the fundamental isolation boundary in OpenRoom's state management. It is computed from the active character ID and active mod ID:

```
sessionPath = "{characterId}/{modId}"
```

This path prefix scopes all session-specific data including chat history, application files, and memories. The session path is used throughout the system to construct filesystem paths and API URLs.

**Session Path Usage Diagram**

```mermaid
graph TB
    CharCollection["CharacterCollection<br/>(activeId)"]
    ModCollection["ModCollection<br/>(activeId)"]
    SessionPath["Session Path<br/>charId/modId"]
    
    ChatHistoryPath["Chat History<br/>{charId}/{modId}/chat.json"]
    AppFilesPath["App Files<br/>{charId}/{modId}/apps/"]
    MemoriesPath["Memories<br/>{charId}/{modId}/memories/"]
    
    CharCollection -->|"activeId"| SessionPath
    ModCollection -->|"activeId"| SessionPath
    
    SessionPath --> ChatHistoryPath
    SessionPath --> AppFilesPath
    SessionPath --> MemoriesPath
    
    GetSessionPath["getSessionPath()<br/>lib/sessionPath.ts"]
    GetSessionPath -.->|"computes"| SessionPath
```

The `getSessionPath()` function (referenced in [apps/webuiapps/src/lib/diskStorage.ts:14]()) computes this path dynamically based on the currently active character and mod selections.

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:8-29](), [apps/webuiapps/src/lib/chatHistoryStorage.ts:25-28]()

---

## Character State Management

### CharacterCollection Data Structure

Characters are managed through a collection structure that maintains a global registry of all character configurations and tracks which character is currently active.

```typescript
interface CharacterCollection {
  activeId: string;                        // Currently selected character
  items: Record<string, CharacterConfig>;  // All character configurations
}

interface CharacterConfig {
  id: string;
  character_name: string;
  character_gender_desc: string;
  character_desc: string;                  // Full personality/backstory
  character_emotion_list: readonly string[];
  character_meta_info?: CharacterMetaInfo; // Media assets
}
```

**Character State Flow Diagram**

```mermaid
graph LR
    API["/api/characters"]
    LocalStorage["localStorage<br/>key: 'openroom_characters'"]
    FileSystem["~/.openroom/<br/>characters.json"]
    
    Load["loadCharacterCollection()"]
    Save["saveCharacterCollection()"]
    
    CharCollection["CharacterCollection<br/>(in memory)"]
    
    Helpers["Collection Helpers<br/>• getActiveCharacter()<br/>• addCharacter()<br/>• updateCharacter()<br/>• removeCharacter()<br/>• setActiveCharacter()"]
    
    Load -->|"1. fetch"| API
    API <-->|"read/write"| FileSystem
    Load -->|"2. fallback"| LocalStorage
    
    Load --> CharCollection
    CharCollection --> Helpers
    Helpers --> CharCollection
    
    CharCollection --> Save
    Save -->|"1. write"| LocalStorage
    Save -->|"2. POST"| API
```

### Character Persistence Operations

| Function | Purpose | Primary Storage | Fallback |
|----------|---------|----------------|----------|
| `loadCharacterCollection()` | Async load from API | `/api/characters` → filesystem | `localStorage` |
| `loadCharacterCollectionSync()` | Sync load from cache | `localStorage` | Migration from old format |
| `saveCharacterCollection()` | Write to both layers | `localStorage` + POST to API | Silently ignore API errors |

The character manager implements a migration path from the legacy single-character format (`openroom_character_config` key) to the new collection format, ensuring backward compatibility.

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:46-163](), [apps/webuiapps/src/lib/characterManager.ts:166-236](), [apps/webuiapps/src/lib/characterManager.ts:239-286]()

### Character Media Resolution

Character visual presentation uses an emotion-based media resolution system:

```typescript
interface CharacterMetaInfo {
  base_image_url?: string;
  emotion_images?: Record<string, string>;      // emotion → image URL
  emotion_videos?: Record<string, string[]>;    // emotion → video URLs
  avatar_img_url?: string;
  // ... other image URLs
}
```

The `resolveEmotionMedia()` function implements a priority system:
1. Random selection from `emotion_videos[emotion]` (cached to prevent flashing)
2. Fallback to `emotion_images[emotion]`
3. Fallback to `emotion_videos['default']`
4. Final fallback to `base_image_url`

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:22-44](), [apps/webuiapps/src/lib/characterManager.ts:312-368]()

---

## Mod State Management

### ModCollection Data Structure

Mods (story scenarios) are managed similarly to characters, with each mod containing both configuration (stages, targets) and runtime state (current stage, completed targets).

```typescript
interface ModCollection {
  activeId: string;
  items: Record<string, ModEntry>;
}

interface ModEntry {
  config: ModConfig;  // Static story definition
  state: ModState;    // Runtime progression state
}

interface ModConfig {
  id: string;
  mod_name: string;
  stage_count: number;
  stages: Record<number, Stage>;  // stage_index → Stage
  prologue?: string;
  opening_rec_replies?: Array<{ reply_text: string }>;
}

interface ModState {
  current_stage_index: number;
  total_stage_count: number;
  is_finished: boolean;
  completed_targets: number[];
}
```

**Mod Progression State Machine**

```mermaid
stateDiagram-v2
    [*] --> Stage0: "Initialize mod"
    
    state "Stage N" as StageN {
        [*] --> PendingTargets
        PendingTargets --> ExecutingTarget: "User/Agent interaction"
        ExecutingTarget --> CheckComplete: "finishTarget(targetIds)"
        CheckComplete --> PendingTargets: "Targets remain"
        CheckComplete --> StageComplete: "All targets done"
    }
    
    Stage0 --> StageN
    StageN --> Stage1: "Auto-advance"
    Stage1 --> StageN
    StageN --> Finished: "current_stage_index >= stage_count"
    Finished --> [*]
    
    note right of CheckComplete
        ModManager.finishTarget()
        validates target IDs,
        updates completed_targets[],
        checks stage completion
    end note
```

### ModManager Runtime Logic

The `ModManager` class encapsulates mod progression logic and provides the interface for the AI agent to interact with story state.

**Key Methods:**

| Method | Return Type | Purpose |
|--------|------------|---------|
| `getCurrentTargets()` | `StageTarget[]` | Returns only pending (not completed) targets |
| `getCurrentTargetsDescription()` | `string` | Formatted list for system prompt |
| `finishTarget(targetIds: number[])` | `{message, stageCompleted, progressInfo}` | Marks targets complete, auto-advances stage |
| `buildStageReminder()` | `string` | Generates context for AI system prompt |

**Stage Advancement Logic:**

When `finishTarget()` is called:
1. Validates target IDs against current stage's `stage_targets`
2. Adds newly completed targets to `state.completed_targets[]`
3. Checks if all targets in current stage are complete
4. If complete, increments `current_stage_index`
5. If `current_stage_index >= stage_count`, sets `is_finished = true`
6. Returns progression metadata including next stage info

**Sources:** [apps/webuiapps/src/lib/modManager.ts:12-68](), [apps/webuiapps/src/lib/modManager.ts:359-527]()

### Mod Persistence Operations

```mermaid
graph LR
    API["/api/mods"]
    LocalStorage["localStorage<br/>key: 'openroom_mods'"]
    FileSystem["~/.openroom/<br/>mods.json"]
    
    LoadSync["loadModCollectionSync()"]
    LoadAsync["loadModCollection()"]
    Save["saveModCollection()"]
    
    LoadAsync -->|"fetch"| API
    API <-->|"read/write"| FileSystem
    LoadSync --> LocalStorage
    LoadAsync -->|"cache"| LocalStorage
    
    Save -->|"write"| LocalStorage
    Save -->|"POST"| API
```

The mod manager also implements migration from the legacy separate `openroom_mod_config` and `openroom_mod_state` keys to the unified collection format.

**Sources:** [apps/webuiapps/src/lib/modManager.ts:190-263](), [apps/webuiapps/src/lib/modManager.ts:267-315]()

---

## Chat History State

### ChatHistoryData Structure

Chat history maintains two parallel arrays: display messages (for UI rendering) and chat messages (for LLM context).

```typescript
interface ChatHistoryData {
  version: 1;
  savedAt: number;
  messages: DisplayMessage[];      // UI presentation
  chatHistory: ChatMessage[];      // LLM context
  suggestedReplies?: string[];
}

interface DisplayMessage {
  id: string;
  role: 'user' | 'assistant' | 'tool';
  content: string;
  imageUrl?: string;
}

interface ChatMessage {
  role: 'system' | 'user' | 'assistant' | 'tool';
  content: string | Array<{type: string, text?: string, image_url?: {url: string}}>;
  name?: string;
  tool_calls?: ToolCall[];
  tool_call_id?: string;
}
```

**Chat History Storage Architecture**

```mermaid
graph TB
    subgraph "Runtime State"
        Messages["messages: DisplayMessage[]<br/>(UI state)"]
        ChatHistory["chatHistory: ChatMessage[]<br/>(LLM context)"]
        SuggestedReplies["suggestedReplies: string[]"]
    end
    
    subgraph "Persistence Layer"
        API["/api/session-data"]
        FileSystem["~/.openroom/sessions/<br/>{charId}/{modId}/chat/chat.json"]
    end
    
    LoadFunc["loadChatHistory(sessionPath)"]
    SaveFunc["saveChatHistory(sessionPath, messages, chatHistory, suggestedReplies)"]
    ClearFunc["clearChatHistory(sessionPath)"]
    
    LoadFunc -->|"GET"| API
    API -->|"read"| FileSystem
    
    SaveFunc --> Messages
    SaveFunc --> ChatHistory
    SaveFunc --> SuggestedReplies
    
    SaveFunc -->|"POST"| API
    API -->|"write"| FileSystem
    
    ClearFunc -->|"DELETE"| API
    API -->|"remove"| FileSystem
```

### Chat History Persistence Flow

The chat history is persisted after each conversation turn completes:

1. User sends message → added to both `messages[]` and `chatHistory[]`
2. AI responds (potentially with multiple tool calls) → tool executions added to `chatHistory[]`, final response added to `messages[]`
3. `saveChatHistory()` called with session path → writes to `{charId}/{modId}/chat/chat.json`

Note: The synchronous load function `loadChatHistorySync()` is deprecated and always returns `null`, as chat history loading now requires async API calls to the filesystem-backed session-data endpoint.

**Sources:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:1-88]()

---

## File Storage State

### Session-Scoped File Operations

Application files are isolated per session using the `diskStorage` module, which wraps the `/api/session-data` endpoint with automatic session path prefixing.

**File Path Resolution:**

```typescript
// Given filePath "diary/note.txt" and sessionPath "aoi/space_adventure"
// diskStorage resolves to: "aoi/space_adventure/apps/diary/note.txt"
```

All file operations automatically prefix paths with `{sessionPath}/apps/` unless the path already contains `apps/`:

**File Storage API Mapping**

| Function | HTTP Method | Purpose | Full Path Example |
|----------|-------------|---------|-------------------|
| `listFiles(dirPath)` | GET + `?action=list` | List directory contents | `{session}/apps/diary/` |
| `getFile(filePath)` | GET | Read file (auto-parses JSON) | `{session}/apps/diary/note.txt` |
| `putTextFilesByJSON(files)` | POST | Write multiple text files | Multiple paths |
| `putBinaryFile(path, base64, mime)` | POST | Write binary file (e.g., image) | `{session}/apps/images/photo.png` |
| `deleteFilesByPaths(paths)` | DELETE | Remove files | Multiple paths |
| `searchFiles(query)` | GET + filter | Search by filename | Root directory + filter |

**File Storage Flow Diagram**

```mermaid
graph TB
    VibeApp["VibeApp<br/>(in iframe)"]
    DiskStorage["diskStorage module"]
    API["/api/session-data"]
    
    GetSessionPath["getSessionPath()"]
    ApiUrl["apiUrl(filePath, action)"]
    
    FileSystem["~/.openroom/sessions/<br/>{charId}/{modId}/apps/"]
    
    VibeApp -->|"file operation"| DiskStorage
    DiskStorage --> GetSessionPath
    GetSessionPath -->|"charId/modId"| ApiUrl
    ApiUrl -->|"full path + query"| API
    API <-->|"read/write/delete"| FileSystem
    
    DiskStorage -->|"listFiles()<br/>getFile()<br/>putTextFilesByJSON()<br/>deleteFilesByPaths()"| API
```

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:1-150]()

---

## State Persistence Strategy

### Dual-Layer Architecture

OpenRoom implements a two-tier persistence strategy that balances durability with performance:

**Persistence Layers:**

```mermaid
graph TB
    subgraph "Application Layer"
        CharMgr["CharacterManager"]
        ModMgr["ModManager"]
        ChatHistory["Chat History"]
        FileOps["File Operations"]
    end
    
    subgraph "Cache Layer (Fast)"
        LS["localStorage<br/>• openroom_characters<br/>• openroom_mods"]
    end
    
    subgraph "Persistence Layer (Durable)"
        VitePlugins["Vite Plugins"]
        CharAPI["/api/characters"]
        ModAPI["/api/mods"]
        SessionAPI["/api/session-data"]
        
        FileSystem["~/.openroom/<br/>• characters.json<br/>• mods.json<br/>• sessions/{charId}/{modId}/"]
    end
    
    CharMgr -->|"write"| LS
    ModMgr -->|"write"| LS
    
    CharMgr -->|"POST"| CharAPI
    ModMgr -->|"POST"| ModAPI
    ChatHistory -->|"POST/DELETE"| SessionAPI
    FileOps -->|"GET/POST/DELETE"| SessionAPI
    
    CharAPI <--> FileSystem
    ModAPI <--> FileSystem
    SessionAPI <--> FileSystem
    
    VitePlugins -.->|"implements"| CharAPI
    VitePlugins -.->|"implements"| ModAPI
    VitePlugins -.->|"implements"| SessionAPI
```

### Write Strategy

**Characters and Mods:**
1. **Immediate:** Write to `localStorage` (synchronous)
2. **Asynchronous:** POST to API endpoint (fire-and-forget)
3. **Error Handling:** API errors are silently ignored; `localStorage` serves as fallback

**Chat History and Files:**
1. **Only:** Write to API endpoint → filesystem
2. **No localStorage caching:** Chat history and app files are too large and session-specific
3. **Error Handling:** Silently ignore errors (no user-facing failures)

### Load Strategy

**Characters and Mods:**
1. **Async load:** Try API endpoint first
2. **Cache update:** On successful API load, update `localStorage`
3. **Fallback:** If API fails, read from `localStorage`
4. **Migration:** Check for legacy format and migrate if needed

**Chat History and Files:**
1. **API only:** Always load from API endpoint (no localStorage cache)
2. **Fallback:** Return `null` or empty on API failure

### State Migration

Both character and mod managers implement migration from legacy storage formats:

**Character Migration:**
- Old key: `openroom_character_config` (single character)
- New key: `openroom_characters` (collection with `activeId` + `items`)
- Trigger: Detected on first sync load

**Mod Migration:**
- Old keys: `openroom_mod_config` + `openroom_mod_state` (separate config/state)
- New key: `openroom_mods` (collection with `activeId` + `items[].config/state`)
- Trigger: Detected on first sync load

After migration, old keys are removed from `localStorage`.

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:172-194](), [apps/webuiapps/src/lib/modManager.ts:197-221]()

---

## State Synchronization Patterns

### Collection Update Pattern

Both character and mod collections follow an immutable update pattern:

```typescript
// Example: Updating active mod's state
function updateModState(collection: ModCollection, newState: ModState): ModCollection {
  const activeEntry = collection.items[collection.activeId];
  const updatedEntry = { ...activeEntry, state: newState };
  return {
    ...collection,
    items: { ...collection.items, [collection.activeId]: updatedEntry }
  };
}
```

This pattern ensures:
- Immutability for React state management
- No accidental mutations
- Clear data flow in UI updates

### Session Switch Pattern

When switching between character-mod combinations:

1. **Save current session state:**
   - Call `saveChatHistory()` with current session path
   - App file operations auto-persist immediately

2. **Update active IDs:**
   - `setActiveCharacter(newCharId)` → updates `CharacterCollection.activeId`
   - `setActiveMod(newModId)` → updates `ModCollection.activeId`
   - Both trigger saves to `localStorage` and API

3. **Load new session state:**
   - Compute new session path from active IDs
   - Call `loadChatHistory(newSessionPath)`
   - File operations automatically use new session path via `getSessionPath()`

4. **Reset UI state:**
   - Clear messages display
   - Reload character emotion state
   - Update mod stage reminder in system prompt

This pattern maintains complete isolation between sessions while enabling seamless switching.

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:280-286](), [apps/webuiapps/src/lib/modManager.ts:312-315]()

---

## State Dependencies and Data Flow

### Cross-Module Dependencies

```mermaid
graph TB
    SessionPath["sessionPath<br/>getSessionPath()"]
    
    CharCollection["CharacterCollection<br/>characterManager.ts"]
    ModCollection["ModCollection<br/>modManager.ts"]
    
    ChatHistory["ChatHistory<br/>chatHistoryStorage.ts"]
    DiskStorage["diskStorage<br/>diskStorage.ts"]
    
    CharCollection -->|"activeId"| SessionPath
    ModCollection -->|"activeId"| SessionPath
    
    SessionPath --> ChatHistory
    SessionPath --> DiskStorage
    
    RunConversation["runConversation()<br/>ChatPanel"]
    
    RunConversation -->|"loads config"| CharCollection
    RunConversation -->|"loads config/state"| ModCollection
    RunConversation -->|"loads/saves"| ChatHistory
    RunConversation -->|"tool: file operations"| DiskStorage
    
    SystemPrompt["buildSystemPrompt()"]
    
    CharCollection -->|"getCharacterPromptContext()"| SystemPrompt
    ModCollection -->|"buildStageReminder()"| SystemPrompt
```

### State Initialization Sequence

On application startup:

1. **Load character collection:** `loadCharacterCollection()` or sync fallback
2. **Load mod collection:** `loadModCollection()` or sync fallback  
3. **Compute session path:** `getSessionPath()` from active IDs
4. **Load chat history:** `loadChatHistory(sessionPath)`
5. **Initialize ModManager:** `new ModManager(activeModEntry.config, activeModEntry.state)`
6. **Build system prompt:** Combine character context + mod stage reminder + tool definitions

This sequence ensures all state dependencies are resolved before the first AI conversation turn.

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:196-210](), [apps/webuiapps/src/lib/modManager.ts:223-237](), [apps/webuiapps/src/lib/chatHistoryStorage.ts:36-49]()

---

# Page: Desktop Environment

# Desktop Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/Shell/index.module.scss](apps/webuiapps/src/components/Shell/index.module.scss)
- [apps/webuiapps/src/components/Shell/index.tsx](apps/webuiapps/src/components/Shell/index.tsx)

</details>



The Desktop Environment provides the primary user interface for OpenRoom, simulating a desktop operating system with app icons, window management, and system controls. Implemented as the `Shell` component, it serves as the container for all visual elements including the desktop area, application windows, chat interface, and system controls.

This document covers the visual desktop simulation layer. For window lifecycle management, see [Window Management](#3.2). For communication between the desktop and AI agent, see [Event System](#3.3). For the chat interface that overlays the desktop, see [Chat Interface and AI Interaction](#4).

---

## Component Architecture

The Shell component serves as the root container for the entire desktop environment, orchestrating multiple subsystems into a cohesive interface.

### Shell Component Structure

```mermaid
graph TB
    Shell["Shell Component<br/>(index.tsx)"]
    Desktop["Desktop Area<br/>(.desktop)"]
    IconGrid["Icon Grid<br/>(.iconGrid)"]
    AppIcons["App Icons<br/>DESKTOP_APPS"]
    Windows["App Windows<br/>AppWindow[]"]
    ChatPanel["ChatPanel<br/>(always mounted)"]
    BottomBar["Bottom Bar<br/>(.bottomBar)"]
    VideoPIP["Video PIP<br/>(.videoPip)"]
    
    Shell --> Desktop
    Shell --> Windows
    Shell --> ChatPanel
    Shell --> BottomBar
    Shell --> VideoPIP
    
    Desktop --> IconGrid
    IconGrid --> AppIcons
    
    BottomBar --> WallpaperBtn["Wallpaper Toggle<br/>(Video/VideoOff)"]
    BottomBar --> LangBtn["Language Toggle<br/>(EN/ZH)"]
    BottomBar --> ReportBtn["Report Toggle<br/>(Radio)"]
    BottomBar --> ChatBtn["Chat Toggle<br/>(MessageCircle)"]
```

**Shell Component Responsibilities:**

| Responsibility | Implementation |
|---------------|----------------|
| Background rendering | Static or video wallpaper via CSS `backgroundImage` |
| Desktop icon display | Grid of clickable app icons from `getDesktopApps()` |
| Window orchestration | Renders `AppWindow` components for each open window |
| Chat panel mounting | Always-mounted `ChatPanel` with visibility toggle |
| System controls | Bottom bar with wallpaper, language, reporting, chat toggles |
| Video PIP management | Draggable picture-in-picture video overlay |

Sources: [apps/webuiapps/src/components/Shell/index.tsx:70-255]()

---

## State Management

The Shell component maintains several pieces of local state to control the desktop environment's appearance and behavior.

### State Variables and Hooks

```mermaid
graph LR
    subgraph "State Variables"
        chatOpen["chatOpen<br/>(boolean)<br/>default: true"]
        reportEnabled["reportEnabled<br/>(boolean)<br/>default: true"]
        lang["lang<br/>('en' | 'zh')<br/>default: 'en'"]
        liveWallpaper["liveWallpaper<br/>(boolean)<br/>default: false"]
        wallpaper["wallpaper<br/>(string)<br/>default: VIDEO_WALLPAPER"]
        pipPos["pipPos<br/>({x, y} | null)<br/>calculated on mount"]
    end
    
    subgraph "External State"
        useWindows["useWindows()<br/>useSyncExternalStore"]
        windowManager["windowManager<br/>(subscribe, getWindows)"]
    end
    
    useWindows --> windowManager
    windowManager --> WindowsArray["windows: WindowState[]"]
```

**State Synchronization:**

The Shell uses `useSyncExternalStore` to subscribe to window state changes from the window manager:

```typescript
function useWindows() {
  return useSyncExternalStore(subscribe, getWindows);
}
```

This pattern ensures the Shell re-renders whenever windows are opened, closed, or modified, keeping the UI synchronized with the window manager's state. See [Window Management](#3.2) for details on the `windowManager` module.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:30-32](), [apps/webuiapps/src/components/Shell/index.tsx:70-83]()

---

## Desktop Area and App Icons

The desktop area displays a grid of application icons that users can double-click to launch applications.

### App Icon System

```mermaid
graph TB
    getDesktopApps["getDesktopApps()<br/>from appRegistry"]
    DESKTOP_APPS["DESKTOP_APPS<br/>Array<AppConfig & IconComp>"]
    ICON_MAP["ICON_MAP<br/>Record<string, LucideIcon>"]
    
    getDesktopApps --> AppConfigs["AppConfig[]<br/>{appId, icon, displayName, color}"]
    AppConfigs --> MapIcons["Map icon names<br/>to components"]
    ICON_MAP --> MapIcons
    MapIcons --> DESKTOP_APPS
    
    DESKTOP_APPS --> Render["Render icon grid"]
    
    Render --> IconButton["<button className='appIcon'><br/>onDoubleClick handler"]
    IconButton --> IconCircle["<div className='iconCircle'><br/>colored border & background"]
    IconButton --> IconLabel["<span className='iconLabel'><br/>displayName"]
    
    IconCircle --> LucideIcon["<IconComp size={24}/>"]
```

**Icon Mapping Process:**

The Shell maps string icon names from the app registry to Lucide React components:

| Icon Name | Component | Common Apps |
|-----------|-----------|-------------|
| `Twitter` | `Twitter` | Social media apps |
| `Music` | `Music` | Music player |
| `BookOpen` | `BookOpen` | Diary, reading apps |
| `Image` | `Image` | Gallery apps |
| `Mail` | `Mail` | Email apps |
| `Circle` | `Circle` | Default/fallback |

**Double-Click Interaction:**

When a user double-clicks an app icon:

1. `openWindow(app.appId)` is called to create a window
2. `reportUserOsAction('OPEN_APP', { app_id: String(app.appId) })` reports the action to the AI agent

Sources: [apps/webuiapps/src/components/Shell/index.tsx:34-53](), [apps/webuiapps/src/components/Shell/index.tsx:183-202]()

### Desktop Layout

The desktop uses CSS Grid for icon layout with vertical wrapping:

```
┌─────────────────────────────────────┐
│ ┌──┐  ┌──┐  ┌──┐                   │
│ │ 1│  │ 5│  │ 9│ ...               │
│ └──┘  └──┘  └──┘                   │
│ ┌──┐  ┌──┐  ┌──┐                   │
│ │ 2│  │ 6│  │10│ ...               │
│ └──┘  └──┘  └──┘                   │
│ ┌──┐  ┌──┐  ┌──┐                   │
│ │ 3│  │ 7│  │11│ ...               │
│ └──┘  └──┘  └──┘                   │
│ ┌──┐  ┌──┐                         │
│ │ 4│  │ 8│  ...                    │
│ └──┘  └──┘                         │
└─────────────────────────────────────┘
```

The `.iconGrid` class uses `flex-direction: column` with `flex-wrap: wrap` to create vertical columns that wrap horizontally.

Sources: [apps/webuiapps/src/components/Shell/index.module.scss:94-101](), [apps/webuiapps/src/components/Shell/index.module.scss:103-125]()

---

## Bottom Bar Controls

The bottom bar provides system-level controls positioned at the bottom center of the screen.

### Bottom Bar Component Diagram

```mermaid
graph LR
    BottomBar["bottomBar<br/>(fixed position)"]
    
    BottomBar --> WallpaperToggle["barBtn liveOn/liveOff<br/>Video/VideoOff icon<br/>toggles liveWallpaper state"]
    BottomBar --> LangToggle["barBtn langBtn<br/>EN/ZH text<br/>toggles i18next language"]
    BottomBar --> ReportToggle["barBtn reportOn/reportOff<br/>Radio icon with pulse<br/>toggles setReportUserActions()"]
    BottomBar --> ChatToggle["barBtn chatBtn<br/>MessageCircle icon<br/>toggles chatOpen state"]
```

### Control Button Details

| Button | State | Visual Indicator | Action |
|--------|-------|------------------|--------|
| **Wallpaper** | ON | Purple background, `Video` icon | Shows video PIP |
| **Wallpaper** | OFF | Gray, `VideoOff` icon | Hides video PIP |
| **Language** | EN | Yellow background, "EN" text | Switches to Chinese |
| **Language** | ZH | Yellow background, "ZH" text | Switches to English |
| **Reporting** | ON | Blue background, pulsing `Radio` icon | User actions sent to agent |
| **Reporting** | OFF | Gray, static `Radio` icon | User actions not reported |
| **Chat** | — | Yellow background, `MessageCircle` icon | Toggles chat panel visibility |

**Dynamic Positioning:**

The bottom bar shifts left when the chat panel is open to remain centered relative to the visible desktop area:

```scss
.bottomBar {
  transform: translateX(-50%);  /* Default: centered */
  
  &.chatOpen {
    transform: translateX(calc(-50% - 160px));  /* Shift left by half of chat width */
  }
}
```

Sources: [apps/webuiapps/src/components/Shell/index.tsx:214-250](), [apps/webuiapps/src/components/Shell/index.module.scss:155-246]()

### Language Toggle Implementation

The language toggle uses i18next for internationalization:

```typescript
const handleToggleLang = useCallback(() => {
  setLang((prev) => {
    const next = prev === 'en' ? 'zh' : 'en';
    i18next.changeLanguage(next);
    return next;
  });
}, []);
```

This updates both local state and the i18next language, triggering re-renders of all translated components.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:135-141]()

### User Action Reporting Toggle

The reporting toggle controls whether user interactions are sent to the AI agent:

```typescript
const handleToggleReport = useCallback(() => {
  setReportEnabled((prev) => {
    const next = !prev;
    setReportUserActions(next);  // Global flag from @/lib
    return next;
  });
}, []);
```

When enabled, the `Radio` icon pulses via CSS animation to indicate active monitoring.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:127-133](), [apps/webuiapps/src/components/Shell/index.module.scss:206-215](), [apps/webuiapps/src/components/Shell/index.module.scss:248-256]()

---

## Video PIP System

The Video PIP (Picture-in-Picture) provides a draggable overlay for displaying live video wallpapers.

### PIP Architecture

```mermaid
graph TB
    WallpaperState["wallpaper state<br/>(string URL)"]
    LiveState["liveWallpaper state<br/>(boolean)"]
    
    WallpaperState --> CheckVideo["isVideoUrl()<br/>Check file extension"]
    CheckVideo --> IsVideo{".mp4, .webm,<br/>.mov, .ogg?"}
    
    IsVideo -->|Yes| VideoBranch["Video wallpaper"]
    IsVideo -->|No| StaticBranch["Static image"]
    
    VideoBranch --> BgImage["backgroundImage:<br/>STATIC_WALLPAPER"]
    StaticBranch --> BgImage2["backgroundImage:<br/>wallpaper URL"]
    
    LiveState --> ShowPIP{"liveWallpaper<br/>&& isVideo?"}
    ShowPIP -->|Yes| RenderPIP["Render .videoPip<br/><video> element"]
    ShowPIP -->|No| NoPIP["No PIP shown"]
    
    RenderPIP --> VideoElement["<video src={wallpaper}<br/>autoPlay loop muted>"]
    RenderPIP --> CloseBtn["Close button<br/>sets liveWallpaper=false"]
    RenderPIP --> DragHandler["Mouse drag handler<br/>updates pipPos"]
```

**Wallpaper URL Constants:**

- `VIDEO_WALLPAPER`: Default video URL from CDN (`.mp4` file)
- `STATIC_WALLPAPER`: Fallback static image for background when video is playing in PIP

When a video wallpaper is selected:
1. Background shows `STATIC_WALLPAPER` (static image)
2. If `liveWallpaper` is true, video plays in draggable PIP overlay
3. If `liveWallpaper` is false, video is hidden (only static background visible)

Sources: [apps/webuiapps/src/components/Shell/index.tsx:55-68](), [apps/webuiapps/src/components/Shell/index.tsx:85-86]()

### PIP Drag Behavior

The PIP window is draggable with position clamping to keep it within viewport bounds:

```mermaid
sequenceDiagram
    participant User
    participant PIP as "PIP Element"
    participant Handler as "handlePipMouseDown"
    participant State as "pipPos state"
    
    User->>PIP: mousedown (not on button)
    PIP->>Handler: e.clientX, e.clientY
    Handler->>Handler: Store dragRef<br/>{startX, startY, origX, origY}
    Handler->>Window: addEventListener('mousemove')
    
    loop While dragging
        User->>Window: mousemove
        Window->>Handler: Calculate dx, dy
        Handler->>Handler: Clamp to viewport<br/>x: [0, width-PIP_W]<br/>y: [0, height-PIP_H]
        Handler->>State: setPipPos({x, y})
        State->>PIP: Update style.left, style.top
    end
    
    User->>Window: mouseup
    Window->>Handler: Clear dragRef
    Handler->>Window: removeEventListener
```

**Position Initialization:**

On mount, the PIP is positioned above the bottom bar:

```typescript
useEffect(() => {
  if (!pipPos && barRef.current) {
    const bar = barRef.current.getBoundingClientRect();
    const barCenterX = bar.left + bar.width / 2;
    setPipPos({
      x: barCenterX - PIP_W / 2,  // Center horizontally above bar
      y: bar.top - PIP_H - 16,    // Position above bar with 16px gap
    });
  }
}, [pipPos]);
```

Sources: [apps/webuiapps/src/components/Shell/index.tsx:88-125](), [apps/webuiapps/src/components/Shell/index.tsx:166-178]()

---

## Wallpaper Management

The Shell supports both static image and video wallpapers, with dynamic updates via OS events.

### Wallpaper System Flow

```mermaid
graph TB
    OSEvent["OS Event System<br/>onOSEvent()"]
    EventListener["useEffect listener<br/>(line 148-154)"]
    
    OSEvent --> EventListener
    EventListener --> CheckType{event.type === 'SET_WALLPAPER'?}
    CheckType -->|Yes| UpdateState["setWallpaper(event.wallpaper_url)"]
    CheckType -->|No| Ignore["Ignore event"]
    
    UpdateState --> WallpaperState["wallpaper state"]
    WallpaperState --> IsVideoCheck["isVideoUrl(wallpaper)"]
    
    IsVideoCheck -->|Video| VideoPath["showVideo = true<br/>bgWallpaper = STATIC_WALLPAPER"]
    IsVideoCheck -->|Image| ImagePath["showVideo = false<br/>bgWallpaper = wallpaper"]
    
    VideoPath --> RenderBg["Render background<br/>+ optional PIP"]
    ImagePath --> RenderBg
```

**OS Event Integration:**

The Shell subscribes to OS events to receive wallpaper change commands from the AI agent:

```typescript
useEffect(() => {
  return onOSEvent((event) => {
    if (event.type === 'SET_WALLPAPER' && typeof event.wallpaper_url === 'string') {
      setWallpaper(event.wallpaper_url);
    }
  });
}, []);
```

This allows the AI agent to change the desktop wallpaper by emitting `SET_WALLPAPER` events, enabling dynamic theming based on conversation context or story progression.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:147-154](), [apps/webuiapps/src/components/Shell/index.tsx:61-68]()

---

## Window and Chat Integration

The Shell orchestrates the rendering of application windows and the chat panel.

### Component Rendering Order

```mermaid
graph TB
    Shell["Shell render"]
    
    Shell --> Layer1["Layer 1 (z-index: 1)<br/>Desktop background + icons"]
    Shell --> Layer2["Layer 2 (z-index: varies)<br/>AppWindow components"]
    Shell --> Layer3["Layer 3 (z-index: 10000)<br/>ChatPanel"]
    Shell --> Layer4["Layer 4 (z-index: 10001)<br/>Video PIP"]
    Shell --> Layer5["Layer 5 (z-index: 9999)<br/>Bottom Bar"]
    
    subgraph "AppWindow Rendering"
        WindowsLoop["windows.map(win => <AppWindow>)"]
        WindowsArray["windows from useWindows()"]
        WindowsArray --> WindowsLoop
    end
    
    subgraph "ChatPanel Mounting"
        ChatMount["ChatPanel always mounted"]
        ChatVisible["visible={chatOpen} prop"]
        ChatMount --> ChatVisible
    end
    
    Layer2 --> WindowsLoop
    Layer3 --> ChatMount
```

**Window Rendering:**

The Shell renders all open windows from the window manager:

```typescript
{windows.map((win) => (
  <AppWindow key={win.appId} win={win} />
))}
```

Each `AppWindow` receives a `WindowState` object containing the app configuration and window metadata.

**ChatPanel Persistence:**

The ChatPanel is always mounted but visibility is controlled via props:

```typescript
<ChatPanel onClose={() => setChatOpen(false)} visible={chatOpen} />
```

This preserves chat history and state even when the panel is hidden, preventing data loss when toggling the chat interface.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:206-212]()

---

## Initialization and Lifecycle

The Shell performs initialization tasks on mount to prepare the desktop environment.

### Mount Sequence

```mermaid
sequenceDiagram
    participant React
    participant Shell
    participant seedMetaFiles
    participant onOSEvent
    participant useWindows
    
    React->>Shell: Mount component
    Shell->>useWindows: Subscribe to window state
    useWindows->>Shell: Return initial windows[]
    
    Shell->>seedMetaFiles: useEffect (line 143-145)
    Note over seedMetaFiles: Initialize meta files<br/>for desktop simulation
    
    Shell->>onOSEvent: useEffect (line 148-154)
    Note over onOSEvent: Subscribe to OS events<br/>(wallpaper changes, etc.)
    
    Shell->>Shell: Initialize pipPos<br/>useEffect (line 91-100)
    Note over Shell: Position PIP above bottom bar
    
    Shell->>React: Render complete
```

**Meta Files Seeding:**

The `seedMetaFiles()` call initializes system files required for the desktop simulation:

```typescript
useEffect(() => {
  seedMetaFiles();
}, []);
```

This runs once on mount to ensure necessary configuration and metadata files exist.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:143-145](), [apps/webuiapps/src/components/Shell/index.tsx:91-100](), [apps/webuiapps/src/components/Shell/index.tsx:147-154]()

---

## Visual Design and Styling

The Shell uses a layered visual design with glassmorphism effects and gradient overlays.

### Background Rendering

The desktop background uses a multi-layer approach:

1. **Base layer**: CSS `backgroundImage` set to wallpaper URL
2. **Gradient overlay**: `.desktop` element with gradient from dark edges to transparent center
3. **Icons layer**: App icons rendered on top of gradient

**Gradient Configuration:**

```scss
background: linear-gradient(
  to right,
  rgba(0, 0, 0, 0.7) 0%,      // Dark left edge
  rgba(0, 0, 0, 0.3) 14%,
  rgba(0, 0, 0, 0.05) 35%,    // Nearly transparent center
  rgba(0, 0, 0, 0.05) 70%,
  rgba(0, 0, 0, 0.3) 90%,
  rgba(0, 0, 0, 0.65) 100%    // Dark right edge
);
```

This creates a subtle vignette effect that makes icons more readable against varying wallpaper colors.

Sources: [apps/webuiapps/src/components/Shell/index.module.scss:73-92]()

### Glassmorphism Effects

UI elements use backdrop blur and semi-transparent backgrounds:

| Element | Background | Backdrop Blur | Border |
|---------|-----------|---------------|--------|
| Bottom bar | `rgba(0, 0, 0, 0.45)` | `blur(16px)` | `rgba(255, 255, 255, 0.1)` |
| App icon circles | `rgba(0, 0, 0, 0.45)` | `blur(16px)` | Color-coded per app |
| Video PIP | `#000` (video background) | None | `rgba(255, 255, 255, 0.12)` |
| PIP close button | `rgba(0, 0, 0, 0.5)` | `blur(8px)` | None |

Sources: [apps/webuiapps/src/components/Shell/index.module.scss:155-176](), [apps/webuiapps/src/components/Shell/index.module.scss:127-138](), [apps/webuiapps/src/components/Shell/index.module.scss:11-43](), [apps/webuiapps/src/components/Shell/index.module.scss:45-71]()

---

## Summary

The Desktop Environment (Shell component) provides the foundational interface layer for OpenRoom, implementing:

- **Desktop simulation** with icon grid and dynamic wallpapers
- **Window orchestration** for application rendering
- **System controls** via bottom bar (wallpaper, language, reporting, chat)
- **Video PIP** for live wallpaper display with drag support
- **Event integration** for AI agent-driven desktop changes
- **Persistent chat mounting** to preserve conversation state

The Shell coordinates multiple subsystems—window management, chat interface, app registry, and OS events—into a cohesive desktop experience that the AI agent can observe and manipulate.

---

# Page: Shell Components

# Shell Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/Shell/index.module.scss](apps/webuiapps/src/components/Shell/index.module.scss)
- [apps/webuiapps/src/components/Shell/index.tsx](apps/webuiapps/src/components/Shell/index.tsx)

</details>



This document details the Shell component's internal structure, including the desktop area, bottom bar controls, video PIP (picture-in-picture) feature, and styling architecture. The Shell provides the visual container for the desktop simulation.

For window lifecycle and management logic, see [Window Management](#3.2). For OS event communication and user action reporting, see [Event System](#3.3).

---

## Component Structure

The Shell component is implemented in [apps/webuiapps/src/components/Shell/index.tsx]() and serves as the top-level container for the desktop environment. It composes several distinct visual areas and manages their interaction.

**Shell Component Composition**

```mermaid
graph TB
    Shell["Shell Component<br/>(index.tsx)"]
    
    subgraph "Visual Layers (z-index order)"
        BgImage["Background Image<br/>backgroundImage style"]
        Desktop["Desktop Area<br/>.desktop"]
        Windows["App Windows<br/>AppWindow components"]
        VideoPIP["Video PIP<br/>.videoPip (z-index: 10001)"]
        Chat["ChatPanel<br/>(z-index in ChatPanel)"]
        BottomBar["Bottom Bar<br/>.bottomBar (z-index: 9999)"]
    end
    
    subgraph "Desktop Contents"
        IconGrid[".iconGrid"]
        AppIcons["App Icons<br/>.appIcon buttons"]
    end
    
    subgraph "Bottom Bar Contents"
        WallpaperBtn["Wallpaper Toggle<br/>.liveOn/.liveOff"]
        LangBtn["Language Toggle<br/>.langBtn"]
        ReportBtn["Report Toggle<br/>.reportOn/.reportOff"]
        ChatBtn["Chat Toggle<br/>.chatBtn"]
    end
    
    subgraph "State Hooks"
        useWindowsHook["useWindows()<br/>useSyncExternalStore"]
        LocalState["Local State<br/>chatOpen, reportEnabled,<br/>lang, liveWallpaper,<br/>wallpaper, pipPos"]
    end
    
    subgraph "External Dependencies"
        WindowManager["windowManager<br/>getWindows(), subscribe(),<br/>openWindow()"]
        AppRegistry["appRegistry<br/>getDesktopApps()"]
        VibeContainer["vibeContainerMock<br/>reportUserOsAction(),<br/>onOSEvent()"]
    end
    
    Shell --> BgImage
    Shell --> Desktop
    Shell --> Windows
    Shell --> VideoPIP
    Shell --> Chat
    Shell --> BottomBar
    
    Desktop --> IconGrid
    IconGrid --> AppIcons
    
    BottomBar --> WallpaperBtn
    BottomBar --> LangBtn
    BottomBar --> ReportBtn
    BottomBar --> ChatBtn
    
    Shell --> useWindowsHook
    Shell --> LocalState
    
    useWindowsHook --> WindowManager
    AppIcons --> AppRegistry
    AppIcons --> WindowManager
    AppIcons --> VibeContainer
    VideoPIP --> VibeContainer
```

Sources: [apps/webuiapps/src/components/Shell/index.tsx:70-255]()

---

## Desktop Area

The desktop area displays a grid of application icons that users can double-click to launch. The icons are sourced from the app registry and rendered with custom styling.

**Desktop Icon System**

```mermaid
graph TB
    getDesktopApps["getDesktopApps()<br/>from appRegistry"]
    DESKTOP_APPS["DESKTOP_APPS constant<br/>line 50-53"]
    ICON_MAP["ICON_MAP<br/>Lucide icon mapping<br/>line 35-48"]
    
    subgraph "Icon Data Structure"
        AppData["App Object<br/>{appId, displayName,<br/>icon, color, ...}"]
        IconComp["IconComp property<br/>Lucide component"]
    end
    
    subgraph "Rendering"
        IconGrid[".iconGrid container<br/>flex column wrap"]
        AppIcon[".appIcon button<br/>for each app"]
        IconCircle[".iconCircle div<br/>colored background"]
        IconLabel[".iconLabel span<br/>app displayName"]
        LucideIcon["<app.IconComp /><br/>size=24"]
    end
    
    subgraph "Interaction"
        DoubleClick["onDoubleClick handler"]
        OpenWindow["openWindow(appId)"]
        ReportAction["reportUserOsAction('OPEN_APP')"]
    end
    
    getDesktopApps --> DESKTOP_APPS
    ICON_MAP --> DESKTOP_APPS
    DESKTOP_APPS --> AppData
    ICON_MAP --> IconComp
    
    AppData --> AppIcon
    IconComp --> LucideIcon
    
    IconGrid --> AppIcon
    AppIcon --> IconCircle
    AppIcon --> IconLabel
    IconCircle --> LucideIcon
    
    AppIcon --> DoubleClick
    DoubleClick --> OpenWindow
    DoubleClick --> ReportAction
```

### Icon Rendering Logic

App icons are mapped from string identifiers to Lucide icon components via the `ICON_MAP` object [apps/webuiapps/src/components/Shell/index.tsx:35-48](). The mapping includes:

| Icon String | Component | Common Usage |
|-------------|-----------|--------------|
| `Twitter` | Twitter icon | Social apps |
| `Music` | Music icon | Media apps |
| `BookOpen` | BookOpen icon | Reading apps |
| `Image` | Image icon | Photo apps |
| `Mail` | Mail icon | Email apps |
| `Circle` | Circle icon | Fallback default |

Each icon is rendered with:
- A colored circular background (`.iconCircle`) with the app's theme color [apps/webuiapps/src/components/Shell/index.tsx:195-198]()
- Semi-transparent background using the pattern `${app.color}22`
- A text label below showing `app.displayName` [apps/webuiapps/src/components/Shell/index.tsx:200]()

### Desktop Layout

The desktop uses a vertical flex column layout with wrapping [apps/webuiapps/src/components/Shell/index.module.scss:94-101]():

```
.iconGrid {
  display: flex;
  flex-direction: column;
  flex-wrap: wrap;
  gap: 16px;
  max-height: calc(100vh - 64px);
  align-content: flex-start;
}
```

This creates a grid that flows top-to-bottom, then wraps to create new columns to the right.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:50-53](), [apps/webuiapps/src/components/Shell/index.tsx:181-204](), [apps/webuiapps/src/components/Shell/index.module.scss:94-152]()

---

## Bottom Bar Controls

The bottom bar provides four primary controls positioned at the bottom-center of the screen. When the chat panel is open, the bar shifts left to remain centered in the visible desktop area.

**Bottom Bar Button System**

```mermaid
graph LR
    subgraph "Button Components"
        WallpaperToggle["Wallpaper Button<br/>Video/VideoOff icon<br/>line 215-222"]
        LangToggle["Language Button<br/>EN/ZH text<br/>line 224-231"]
        ReportToggle["Report Button<br/>Radio icon<br/>line 233-240"]
        ChatToggle["Chat Button<br/>MessageCircle icon<br/>line 242-249"]
    end
    
    subgraph "State Variables"
        liveWallpaper["liveWallpaper: boolean<br/>line 74"]
        lang["lang: 'en' | 'zh'<br/>line 73"]
        reportEnabled["reportEnabled: boolean<br/>line 72"]
        chatOpen["chatOpen: boolean<br/>line 71"]
    end
    
    subgraph "Handlers"
        ToggleLiveWallpaper["setLiveWallpaper(prev => !prev)<br/>line 217"]
        ToggleLang["handleToggleLang<br/>i18next.changeLanguage<br/>line 135-141"]
        ToggleReport["handleToggleReport<br/>setReportUserActions<br/>line 127-133"]
        ToggleChat["setChatOpen(!chatOpen)<br/>line 244"]
    end
    
    subgraph "CSS Classes"
        liveOn[".liveOn - purple theme"]
        liveOff[".liveOff - dimmed"]
        reportOn[".reportOn - blue + pulse"]
        reportOff[".reportOff - dimmed"]
        langBtn[".langBtn - yellow theme"]
        chatBtn[".chatBtn - yellow bg"]
    end
    
    WallpaperToggle --> liveWallpaper
    LangToggle --> lang
    ReportToggle --> reportEnabled
    ChatToggle --> chatOpen
    
    liveWallpaper --> ToggleLiveWallpaper
    lang --> ToggleLang
    reportEnabled --> ToggleReport
    chatOpen --> ToggleChat
    
    liveWallpaper --> liveOn
    liveWallpaper --> liveOff
    reportEnabled --> reportOn
    reportEnabled --> reportOff
```

### Button States and Styling

Each button has distinct visual states defined in [apps/webuiapps/src/components/Shell/index.module.scss:178-246]():

| Button | Active State | Inactive State | Special Features |
|--------|-------------|----------------|------------------|
| Wallpaper | `.liveOn` - purple (`#a78bfa`) | `.liveOff` - dimmed | Icon changes: `Video` / `VideoOff` |
| Language | `.langBtn` - yellow (`#faea5f`) | N/A (always styled) | Text content: `EN` / `ZH` |
| Report | `.reportOn` - blue (`#2ea7ff`) | `.reportOff` - dimmed | Pulsing animation when active |
| Chat | `.chatBtn` - yellow background | N/A (always styled) | Larger size (38px vs 36px) |

### Report Button Animation

When user action reporting is enabled, the radio icon pulses continuously using the `pulse-radio` animation [apps/webuiapps/src/components/Shell/index.module.scss:248-256]():

```css
@keyframes pulse-radio {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}
```

### Bottom Bar Positioning

The bar uses CSS transforms to stay centered. When `chatOpen` is true, it shifts left by 160px to account for the 320px-wide chat panel [apps/webuiapps/src/components/Shell/index.module.scss:172-175]():

```scss
&.chatOpen {
  transform: translateX(calc(-50% - 160px));
}
```

Sources: [apps/webuiapps/src/components/Shell/index.tsx:214-250](), [apps/webuiapps/src/components/Shell/index.module.scss:155-256]()

---

## Video PIP (Picture-in-Picture)

The Video PIP displays a floating, draggable video player when live wallpaper mode is enabled. It appears above all other desktop elements except the bottom bar.

**Video PIP System**

```mermaid
graph TB
    subgraph "State Management"
        liveWallpaperState["liveWallpaper: boolean<br/>line 74"]
        wallpaperState["wallpaper: string<br/>line 76"]
        pipPosState["pipPos: {x, y} | null<br/>line 77"]
    end
    
    subgraph "Video Detection"
        isVideoUrl["isVideoUrl(url)<br/>line 61-68"]
        showVideo["showVideo = liveWallpaper<br/>&& isVideoUrl(wallpaper)<br/>line 86"]
    end
    
    subgraph "Position Calculation"
        useEffect["useEffect - initial position<br/>line 91-100"]
        barRef["barRef.current<br/>bottom bar element"]
        InitialPos["Center above bottom bar:<br/>x = barCenterX - PIP_W/2<br/>y = bar.top - PIP_H - 16"]
    end
    
    subgraph "Drag System"
        handlePipMouseDown["handlePipMouseDown<br/>line 102-125"]
        dragRef["dragRef.current<br/>{startX, startY,<br/>origX, origY}"]
        MouseMove["window.addEventListener<br/>('mousemove', onMove)"]
        MouseUp["window.addEventListener<br/>('mouseup', onUp)"]
        Constrain["Constrain to viewport:<br/>Math.max(0, Math.min(...))"]
    end
    
    subgraph "Rendering"
        VideoPipDiv[".videoPip div<br/>z-index: 10001"]
        VideoElement["<video> element<br/>autoPlay loop muted"]
        CloseButton[".pipClose button<br/>X icon"]
    end
    
    subgraph "OS Events"
        onOSEvent["onOSEvent listener<br/>line 148-154"]
        SetWallpaper["SET_WALLPAPER event<br/>updates wallpaper state"]
    end
    
    liveWallpaperState --> showVideo
    wallpaperState --> isVideoUrl
    isVideoUrl --> showVideo
    
    showVideo --> VideoPipDiv
    wallpaperState --> VideoElement
    pipPosState --> VideoPipDiv
    
    barRef --> InitialPos
    InitialPos --> pipPosState
    
    VideoPipDiv --> handlePipMouseDown
    handlePipMouseDown --> dragRef
    dragRef --> MouseMove
    dragRef --> MouseUp
    MouseMove --> Constrain
    Constrain --> pipPosState
    
    CloseButton --> liveWallpaperState
    
    onOSEvent --> SetWallpaper
    SetWallpaper --> wallpaperState
```

### Video URL Detection

The `isVideoUrl` function [apps/webuiapps/src/components/Shell/index.tsx:61-68]() checks file extensions to determine if a URL points to a video:

```typescript
function isVideoUrl(url: string): boolean {
  try {
    const pathname = new URL(url).pathname.toLowerCase();
    return /\.(mp4|webm|mov|ogg)$/.test(pathname);
  } catch {
    return false;
  }
}
```

### Initial Positioning

On first render, the PIP is positioned centered above the bottom bar [apps/webuiapps/src/components/Shell/index.tsx:91-100]():

1. Get the bottom bar's bounding rectangle via `barRef.current.getBoundingClientRect()`
2. Calculate horizontal center: `bar.left + bar.width / 2`
3. Position PIP: `x = barCenterX - PIP_W/2`, `y = bar.top - PIP_H - 16`

### Drag-and-Drop Implementation

The PIP drag system uses vanilla DOM event listeners [apps/webuiapps/src/components/Shell/index.tsx:102-125]():

1. **Mouse Down**: Store initial mouse position and current PIP position in `dragRef.current`
2. **Mouse Move**: Calculate delta from start position, apply to original PIP position, constrain to viewport bounds
3. **Mouse Up**: Clear `dragRef.current` and remove event listeners

Position constraints ensure the PIP stays within the viewport:
```typescript
x: Math.max(0, Math.min(window.innerWidth - PIP_W, dragRef.current.origX + dx))
y: Math.max(0, Math.min(window.innerHeight - PIP_H, dragRef.current.origY + dy))
```

### PIP Styling

The `.videoPip` class [apps/webuiapps/src/components/Shell/index.module.scss:11-43]() provides:
- Fixed dimensions: 200px × 280px
- Border radius: 16px
- High z-index: 10001 (above app windows)
- Cursor states: `grab` (idle), `grabbing` (dragging)
- Close button (`.pipClose`) that fades in on hover

### Wallpaper Change Events

The Shell listens for OS events via `onOSEvent` [apps/webuiapps/src/components/Shell/index.tsx:148-154](). When the AI agent triggers a `SET_WALLPAPER` event with a `wallpaper_url` property, the wallpaper state updates automatically.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:55-90](), [apps/webuiapps/src/components/Shell/index.tsx:102-154](), [apps/webuiapps/src/components/Shell/index.tsx:166-178](), [apps/webuiapps/src/components/Shell/index.module.scss:11-71]()

---

## Background Wallpaper System

The Shell manages two wallpaper layers: a static background image and an optional video PIP overlay.

**Wallpaper Rendering Logic**

```mermaid
graph TB
    subgraph "Wallpaper State"
        wallpaper["wallpaper: string<br/>default: VIDEO_WALLPAPER<br/>line 76"]
        liveWallpaper["liveWallpaper: boolean<br/>default: false<br/>line 74"]
    end
    
    subgraph "Constants"
        VIDEO_WALLPAPER["VIDEO_WALLPAPER<br/>.mp4 URL<br/>line 55-56"]
        STATIC_WALLPAPER["STATIC_WALLPAPER<br/>.jpg URL<br/>line 58-59"]
    end
    
    subgraph "Rendering Decision"
        isVideoCheck["isVideoUrl(wallpaper)"]
        bgWallpaper["bgWallpaper = isVideo ?<br/>STATIC_WALLPAPER : wallpaper<br/>line 85"]
        showVideo["showVideo = liveWallpaper<br/>&& isVideoUrl(wallpaper)<br/>line 86"]
    end
    
    subgraph "Visual Output"
        ShellBg["Shell background image<br/>backgroundImage style<br/>line 161"]
        VideoPIP["Video PIP overlay<br/>if showVideo<br/>line 166-178"]
    end
    
    VIDEO_WALLPAPER --> wallpaper
    STATIC_WALLPAPER --> bgWallpaper
    
    wallpaper --> isVideoCheck
    isVideoCheck --> bgWallpaper
    
    liveWallpaper --> showVideo
    isVideoCheck --> showVideo
    
    bgWallpaper --> ShellBg
    showVideo --> VideoPIP
    wallpaper --> VideoPIP
```

### Wallpaper URL Constants

Two default wallpapers are defined [apps/webuiapps/src/components/Shell/index.tsx:55-59]():
- `VIDEO_WALLPAPER`: `.mp4` file for live wallpaper mode
- `STATIC_WALLPAPER`: `.jpg` fallback image

### Background Image Logic

When the wallpaper URL is a video file, the static background (`bgWallpaper`) uses `STATIC_WALLPAPER` instead [apps/webuiapps/src/components/Shell/index.tsx:85](). This prevents the background from being blank while the video plays in the PIP overlay.

The background is applied via inline styles [apps/webuiapps/src/components/Shell/index.tsx:160-164]():
```tsx
style={{
  backgroundImage: `url(${bgWallpaper})`,
  backgroundSize: 'cover',
  backgroundPosition: 'center',
}}
```

### Desktop Gradient Overlay

The `.desktop` div applies a gradient overlay over the background [apps/webuiapps/src/components/Shell/index.module.scss:82-90]() to improve icon legibility:
```scss
background: linear-gradient(
  to right,
  rgba(0, 0, 0, 0.7) 0%,
  rgba(0, 0, 0, 0.3) 14%,
  rgba(0, 0, 0, 0.05) 35%,
  rgba(0, 0, 0, 0.05) 70%,
  rgba(0, 0, 0, 0.3) 90%,
  rgba(0, 0, 0, 0.65) 100%
);
```

This creates darker regions on the left and right edges where icons are displayed.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:55-59](), [apps/webuiapps/src/components/Shell/index.tsx:85-86](), [apps/webuiapps/src/components/Shell/index.tsx:160-164](), [apps/webuiapps/src/components/Shell/index.module.scss:73-92]()

---

## State Management

The Shell component manages local state for UI controls and integrates with external state management systems.

**Shell State Architecture**

```mermaid
graph TB
    subgraph "Local State (useState)"
        chatOpen["chatOpen: boolean<br/>default: true<br/>line 71"]
        reportEnabled["reportEnabled: boolean<br/>default: true<br/>line 72"]
        lang["lang: 'en' | 'zh'<br/>default: 'en'<br/>line 73"]
        liveWallpaper["liveWallpaper: boolean<br/>default: false<br/>line 74"]
        wallpaper["wallpaper: string<br/>default: VIDEO_WALLPAPER<br/>line 76"]
        pipPos["pipPos: {x, y} | null<br/>default: null<br/>line 77"]
    end
    
    subgraph "Derived State"
        bgWallpaper["bgWallpaper<br/>computed from wallpaper<br/>line 85"]
        showVideo["showVideo<br/>computed from liveWallpaper<br/>line 86"]
    end
    
    subgraph "External State (useWindows)"
        useWindowsHook["useWindows()<br/>useSyncExternalStore<br/>line 30-32"]
        windowManagerSub["subscribe() from<br/>windowManager<br/>line 31"]
        getWindowsFn["getWindows() from<br/>windowManager<br/>line 31"]
        windows["windows: WindowState[]<br/>line 83"]
    end
    
    subgraph "Refs"
        dragRef["dragRef: {startX, startY,<br/>origX, origY} | null<br/>line 78-80"]
        pipRef["pipRef: HTMLDivElement<br/>line 81"]
        barRef["barRef: HTMLDivElement<br/>line 82"]
    end
    
    subgraph "Side Effects"
        seedMetaEffect["seedMetaFiles()<br/>line 143-145"]
        osEventEffect["onOSEvent listener<br/>line 148-154"]
        pipPosEffect["Initial PIP position<br/>line 91-100"]
    end
    
    chatOpen --> bgWallpaper
    liveWallpaper --> showVideo
    wallpaper --> bgWallpaper
    wallpaper --> showVideo
    
    useWindowsHook --> windowManagerSub
    useWindowsHook --> getWindowsFn
    getWindowsFn --> windows
    
    barRef --> pipPosEffect
    pipPosEffect --> pipPos
    
    osEventEffect --> wallpaper
```

### Custom Hooks

The `useWindows` hook [apps/webuiapps/src/components/Shell/index.tsx:30-32]() subscribes to the window manager:
```typescript
function useWindows() {
  return useSyncExternalStore(subscribe, getWindows);
}
```

This hook:
- Calls `getWindows()` to get the current window state
- Subscribes to changes via the `subscribe` function
- Re-renders the component when window state changes

### Toggle Handlers

Each bottom bar button has a corresponding toggle handler:

| Handler | Action | Side Effects |
|---------|--------|--------------|
| `handleToggleLang` [line 135-141]() | Toggle `lang` between `'en'` and `'zh'` | Calls `i18next.changeLanguage()` |
| `handleToggleReport` [line 127-133]() | Toggle `reportEnabled` | Calls `setReportUserActions()` from lib |
| Wallpaper toggle [line 217]() | Toggle `liveWallpaper` | Direct state update |
| Chat toggle [line 244]() | Toggle `chatOpen` | Direct state update |

### Initialization Effects

Three `useEffect` hooks run on mount:

1. **Meta file seeding** [apps/webuiapps/src/components/Shell/index.tsx:143-145](): Calls `seedMetaFiles()` to ensure required files exist
2. **OS event listener** [apps/webuiapps/src/components/Shell/index.tsx:148-154](): Subscribes to wallpaper change events
3. **PIP positioning** [apps/webuiapps/src/components/Shell/index.tsx:91-100](): Calculates initial PIP position when `barRef` is available

Sources: [apps/webuiapps/src/components/Shell/index.tsx:30-32](), [apps/webuiapps/src/components/Shell/index.tsx:71-83](), [apps/webuiapps/src/components/Shell/index.tsx:91-154]()

---

## Styling Architecture

The Shell uses CSS Modules for component-scoped styling with a consistent design system.

### Style File Structure

All styles are defined in [apps/webuiapps/src/components/Shell/index.module.scss]() and imported as `styles` [apps/webuiapps/src/components/Shell/index.tsx:28]().

**Shell Style Classes**

| Class | Element | Purpose |
|-------|---------|---------|
| `.shell` | Root container | Full viewport, background image |
| `.desktop` | Desktop area | Icon container with gradient overlay |
| `.iconGrid` | Icon layout | Vertical flex column with wrapping |
| `.appIcon` | App icon button | Individual clickable app icon |
| `.iconCircle` | Icon background | Colored circular container for icon |
| `.iconLabel` | Icon text | App name label below icon |
| `.videoPip` | Video PIP | Floating draggable video container |
| `.pipClose` | Close button | X button for closing video PIP |
| `.bottomBar` | Bottom toolbar | Control buttons container |
| `.barBtn` | Toolbar button | Base style for all buttons |
| `.liveOn` / `.liveOff` | Wallpaper states | Active/inactive wallpaper button |
| `.reportOn` / `.reportOff` | Report states | Active/inactive report button |
| `.langBtn` | Language button | Language toggle button |
| `.chatBtn` | Chat button | Chat panel toggle button |
| `.chatOpen` | Bottom bar modifier | Shifts bar left when chat is open |

### Z-Index Hierarchy

```mermaid
graph BT
    Desktop["Desktop (.desktop)<br/>z-index: 1"]
    Windows["App Windows<br/>z-index: varies"]
    BottomBar["Bottom Bar (.bottomBar)<br/>z-index: 9999"]
    VideoPIP["Video PIP (.videoPip)<br/>z-index: 10001"]
    
    Desktop --> Windows
    Windows --> BottomBar
    BottomBar --> VideoPIP
```

The video PIP has the highest z-index (10001) to ensure it floats above all desktop elements except modals.

### Color System

Colors are defined using RGBA values for consistency:

| Element | Color | Usage |
|---------|-------|-------|
| Base background | `#121214` | Shell background color |
| White text | `rgba(255, 255, 255, 0.9)` | Primary text |
| Wallpaper button (active) | `#a78bfa` (purple) | Live wallpaper on |
| Report button (active) | `#2ea7ff` (blue) | User reporting on |
| Language button | `#faea5f` (yellow) | Language toggle |
| Chat button | `#faea5f` (yellow) | Chat toggle background |

### Backdrop Filters

Several elements use `backdrop-filter: blur()` for frosted glass effects:
- Icon circles [line 135](): `backdrop-filter: blur(16px)`
- Bottom bar [line 167](): `backdrop-filter: blur(16px)`
- PIP close button [line 54](): `backdrop-filter: blur(8px)`

### Responsive Behavior

The icon grid constrains its height to prevent overflow [apps/webuiapps/src/components/Shell/index.module.scss:99]():
```scss
max-height: calc(100vh - 64px);
```

The bottom bar repositions when chat opens [apps/webuiapps/src/components/Shell/index.module.scss:172-175]() to remain centered in the visible area.

Sources: [apps/webuiapps/src/components/Shell/index.module.scss:1-257]()

---

# Page: Window Management

# Window Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/Shell/index.tsx](apps/webuiapps/src/components/Shell/index.tsx)

</details>



## Purpose and Scope

This document describes the window management system in OpenRoom's desktop environment. Window management handles the creation, display, lifecycle, and state tracking of application windows that run within the Shell's desktop area. Each window hosts a VibeApp iframe, providing visual chrome (title bars, close buttons) and supporting user interactions like dragging and focus management.

For information about the apps that run inside these windows, see [VibeApp Runtime Model](#7.1). For details on how app windows communicate with the AI agent, see [App Lifecycle and Communication](#7.2). For the broader desktop environment that contains the window manager, see [Desktop Environment](#3).

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:1-256]()

---

## Window Manager Architecture

The window management system follows a **store pattern** with external subscription support, enabling reactive updates across the component tree without prop drilling. The core module `windowManager` maintains a centralized window registry and exposes functions for window lifecycle operations.

### Core Module Structure

```mermaid
graph TB
    subgraph "windowManager Module"
        WindowStore["Window Store<br/>(Internal State)"]
        GetWindows["getWindows()<br/>Returns WindowInfo[]"]
        Subscribe["subscribe(callback)<br/>Register listeners"]
        OpenWindow["openWindow(appId)<br/>Create window"]
        CloseWindow["closeWindow(appId)<br/>Remove window"]
        FocusWindow["focusWindow(appId)<br/>Update z-index"]
    end
    
    subgraph "React Components"
        ShellComp["Shell Component"]
        UseWindowsHook["useWindows()<br/>useSyncExternalStore"]
        AppWindowComp["AppWindow Component"]
    end
    
    subgraph "Desktop Interaction"
        DesktopIcons["Desktop App Icons"]
        DoubleClick["onDoubleClick Event"]
    end
    
    WindowStore --> GetWindows
    WindowStore --> Subscribe
    WindowStore <-- OpenWindow
    WindowStore <-- CloseWindow
    WindowStore <-- FocusWindow
    
    UseWindowsHook --> Subscribe
    UseWindowsHook --> GetWindows
    
    ShellComp --> UseWindowsHook
    ShellComp --> AppWindowComp
    
    DesktopIcons --> DoubleClick
    DoubleClick --> OpenWindow
    
    UseWindowsHook -.->|"Reactive updates"| ShellComp
    ShellComp -.->|"Render each window"| AppWindowComp
    
    OpenWindow -.->|"Notifies subscribers"| Subscribe
    CloseWindow -.->|"Notifies subscribers"| Subscribe
    FocusWindow -.->|"Notifies subscribers"| Subscribe
```

**Window Manager Functions**

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `getWindows()` | Retrieve current window array snapshot | `WindowInfo[]` |
| `subscribe(callback)` | Register listener for window state changes | `() => void` (unsubscribe) |
| `openWindow(appId)` | Create and display a window for the specified app | `void` |
| `closeWindow(appId)` | Close and remove a window | `void` |
| `focusWindow(appId)` | Bring window to front (update z-index) | `void` |

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:22](), [apps/webuiapps/src/components/Shell/index.tsx:30-32]()

---

## Window State Data Structure

Each window in the system is represented by a `WindowInfo` object containing metadata about the application instance and its display state.

### WindowInfo Interface

```typescript
interface WindowInfo {
  appId: string;          // Unique identifier for the app/window
  displayName: string;    // Human-readable app name
  url: string;            // iframe source URL
  zIndex: number;         // Layering order (higher = on top)
  focused: boolean;       // Whether window currently has focus
  position?: {            // Window position (if supported)
    x: number;
    y: number;
  };
  size?: {                // Window dimensions (if supported)
    width: number;
    height: number;
  };
}
```

The window manager maintains an internal array of `WindowInfo` objects, updated through lifecycle operations and accessible via the `getWindows()` function.

**Sources:** Inferred from [apps/webuiapps/src/components/Shell/index.tsx:22]() and [apps/webuiapps/src/components/Shell/index.tsx:207-209]()

---

## Reactive Window State Hook

The `useWindows` hook provides React components with reactive access to window state. It leverages React 18's `useSyncExternalStore` API to subscribe to the window manager's store and automatically re-render when windows are opened, closed, or modified.

### useWindows Implementation

[apps/webuiapps/src/components/Shell/index.tsx:30-32]()

```typescript
function useWindows() {
  return useSyncExternalStore(subscribe, getWindows);
}
```

This hook:
1. **Subscribes** to window state changes via the `subscribe` function
2. **Reads** current state via the `getWindows` snapshot function
3. **Re-renders** component automatically when the store notifies subscribers
4. **Unsubscribes** automatically on component unmount

### Usage in Shell Component

[apps/webuiapps/src/components/Shell/index.tsx:83]()

```typescript
const windows = useWindows();
```

The Shell component calls `useWindows()` to receive the current window array, which updates reactively when windows are opened or closed.

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:30-32](), [apps/webuiapps/src/components/Shell/index.tsx:83]()

---

## Window Lifecycle

Windows transition through distinct lifecycle states from creation to removal. The lifecycle is managed entirely by the `windowManager` module and triggered by user interactions or AI agent commands.

### Window Lifecycle State Diagram

```mermaid
stateDiagram-v2
    [*] --> Closed: "Initial state"
    
    Closed --> Opening: "openWindow(appId)"
    Opening --> Open: "Window added to store"
    Open --> Focused: "User clicks or focusWindow()"
    Focused --> Open: "Another window focused"
    Open --> Closing: "closeWindow(appId)"
    Focused --> Closing: "closeWindow(appId)"
    Closing --> Closed: "Window removed from store"
    
    Closed --> [*]
    
    note right of Opening
        Window created with:
        - Unique appId
        - Initial zIndex
        - focused = true
        - iframe URL from app registry
    end note
    
    note right of Focused
        Focused window has:
        - focused = true
        - Highest zIndex
        - Visual focus indicator
    end note
```

### Lifecycle Operations

**Opening a Window**

Windows are opened via the `openWindow(appId)` function, typically triggered by:
- User double-clicking a desktop app icon ([apps/webuiapps/src/components/Shell/index.tsx:188-191]())
- AI agent executing an `app_action` tool with `action: "open"`

The window manager:
1. Checks if a window with the same `appId` already exists (avoids duplicates)
2. Creates a new `WindowInfo` object with the app's metadata
3. Assigns an appropriate z-index (higher than all existing windows)
4. Sets `focused: true` for the new window
5. Adds the window to the internal store
6. Notifies all subscribers of the state change

**Closing a Window**

Windows are closed via the `closeWindow(appId)` function, triggered by:
- User clicking the window's close button in the `AppWindow` component
- AI agent executing an `app_action` tool with `action: "close"`

The window manager:
1. Removes the window from the internal store
2. Notifies all subscribers
3. The `AppWindow` component unmounts, cleaning up the iframe

**Focus Management**

Windows can be brought to the front via `focusWindow(appId)`:
1. Sets `focused: true` on the target window
2. Sets `focused: false` on all other windows
3. Assigns the highest z-index to the focused window
4. Notifies subscribers to update rendering

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:188-191]()

---

## Window Rendering

The Shell component renders all open windows by mapping over the `windows` array returned by `useWindows()`. Each window is rendered as an `AppWindow` component that handles the visual presentation and user interactions.

### Window Rendering in Shell

[apps/webuiapps/src/components/Shell/index.tsx:206-209]()

```typescript
{/* App windows */}
{windows.map((win) => (
  <AppWindow key={win.appId} win={win} />
))}
```

### AppWindow Component Integration

```mermaid
graph TB
    subgraph "Shell Component"
        WindowsArray["windows: WindowInfo[]<br/>(from useWindows)"]
        MapWindows["windows.map(win => ...)"]
    end
    
    subgraph "AppWindow Component"
        WindowProps["Props: { win: WindowInfo }"]
        WindowChrome["Window Chrome<br/>Title bar, close button"]
        IframeContainer["iframe Container"]
        IframeElement["<iframe src={win.url} />"]
        DragHandlers["Drag Handlers<br/>onMouseDown/Move/Up"]
        CloseHandler["Close Handler<br/>onClick -> closeWindow"]
    end
    
    subgraph "Window State"
        ZIndex["z-index: win.zIndex"]
        Position["position: absolute<br/>top: win.position.y<br/>left: win.position.x"]
        FocusStyle["focused className"]
    end
    
    WindowsArray --> MapWindows
    MapWindows --> WindowProps
    
    WindowProps --> WindowChrome
    WindowProps --> IframeContainer
    WindowProps --> DragHandlers
    WindowProps --> CloseHandler
    
    IframeContainer --> IframeElement
    IframeElement --> Position
    IframeElement --> ZIndex
    
    WindowChrome --> FocusStyle
    
    CloseHandler -.->|"Calls closeWindow(win.appId)"| windowManager["windowManager Module"]
    DragHandlers -.->|"Updates position state"| windowManager
```

**AppWindow Responsibilities:**

1. **Visual Chrome:** Renders title bar with app name and close button
2. **Iframe Hosting:** Creates `<iframe>` element with `src={win.url}` to load the app
3. **Positioning:** Applies CSS positioning based on `win.position` (if available)
4. **Z-Index Management:** Applies `z-index: win.zIndex` for layering
5. **Focus Indication:** Applies visual styling when `win.focused === true`
6. **Drag Support:** Handles mouse events to enable window dragging
7. **Close Action:** Calls `closeWindow(win.appId)` when close button clicked

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:206-209]()

---

## Desktop Integration

The window manager integrates with the desktop area through app icons. Users interact with app icons to open windows, creating the familiar desktop metaphor.

### Desktop Icon to Window Flow

```mermaid
sequenceDiagram
    participant User
    participant DesktopIcon as "Desktop App Icon<br/>(Button)"
    participant WindowMgr as "windowManager"
    participant Store as "Window Store"
    participant Subscribers as "React Subscribers<br/>(useWindows)"
    participant Shell as "Shell Component"
    participant AppWindow as "AppWindow Component"
    
    User->>DesktopIcon: Double-click app icon
    DesktopIcon->>WindowMgr: openWindow(appId)
    WindowMgr->>WindowMgr: Check if window exists
    WindowMgr->>Store: Add new WindowInfo
    WindowMgr->>Subscribers: Notify state change
    Subscribers->>Shell: Re-render with new windows array
    Shell->>AppWindow: Render <AppWindow win={...} />
    AppWindow->>AppWindow: Create iframe with app URL
    AppWindow-->>User: Window appears on screen
```

### Desktop Icon Implementation

Desktop app icons are rendered in the Shell's desktop area. Each icon registers a double-click handler that opens the corresponding window.

[apps/webuiapps/src/components/Shell/index.tsx:183-202]()

Key aspects:
- **Double-click activation:** Prevents accidental opens with single clicks
- **Window creation:** Calls `openWindow(app.appId)` on activation
- **User action reporting:** Reports `OPEN_APP` event to the AI agent (see [Event System](#3.3))
- **Visual feedback:** Title attribute shows "Double-click to open {appName}"

**App Icon Rendering:**

```typescript
<button
  key={app.appId}
  className={styles.appIcon}
  data-testid={`app-icon-${app.appId}`}
  onDoubleClick={() => {
    openWindow(app.appId);
    reportUserOsAction('OPEN_APP', { app_id: String(app.appId) });
  }}
  title={`Double-click to open ${app.displayName}`}
>
  {/* Icon visual components */}
</button>
```

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:183-202](), [apps/webuiapps/src/components/Shell/index.tsx:188-191]()

---

## Window Deduplication

The window manager implements deduplication logic to prevent multiple windows of the same app from being opened simultaneously. This ensures a clean desktop experience and prevents resource waste.

### Deduplication Behavior

When `openWindow(appId)` is called:
1. Check if a window with the same `appId` already exists in the store
2. If exists:
   - Call `focusWindow(appId)` to bring existing window to front
   - Do not create a new window
3. If not exists:
   - Create and add new window normally

This pattern ensures that double-clicking an app icon multiple times will simply focus the existing window rather than creating duplicates.

**Sources:** Inferred from standard window management patterns and [apps/webuiapps/src/components/Shell/index.tsx:189]()

---

## Agent-Controlled Window Management

The AI agent can control windows programmatically through the `app_action` tool, which interfaces with the window manager. This enables the agent to open, close, and manage application windows as part of task execution.

### Agent Tool Integration

```mermaid
graph LR
    subgraph "AI Agent Tool System"
        AppActionTool["app_action Tool"]
        ToolParams["Parameters:<br/>app_id<br/>action (open/close)"]
    end
    
    subgraph "Window Manager"
        OpenWin["openWindow(appId)"]
        CloseWin["closeWindow(appId)"]
    end
    
    subgraph "Desktop Response"
        WindowAppears["Window Opens"]
        WindowDisappears["Window Closes"]
        OSEvent["OS Event Reported"]
    end
    
    AppActionTool --> ToolParams
    ToolParams -->|"action='open'"| OpenWin
    ToolParams -->|"action='close'"| CloseWin
    
    OpenWin --> WindowAppears
    CloseWin --> WindowDisappears
    
    WindowAppears --> OSEvent
    WindowDisappears --> OSEvent
```

**Agent Workflow Example:**

1. User asks: "Can you open my diary app?"
2. Agent executes `app_action` tool with `{ app_id: "diary", action: "open" }`
3. Window manager creates diary window
4. Agent receives success response in tool result
5. Agent uses `respond_to_user` tool to confirm: "I've opened your diary app."

For details on the `app_action` tool definition and execution, see [Tool Execution System](#5.2).

**Sources:** Referenced in context of window management's role in the broader system

---

## Z-Index Management

Windows use CSS `z-index` to control layering order, ensuring focused windows appear on top. The window manager automatically manages z-index values based on focus state and window creation order.

### Z-Index Strategy

| Window State | Z-Index Value | Behavior |
|--------------|---------------|----------|
| Newly opened | `maxZIndex + 1` | Appears on top of all existing windows |
| Focused (via click) | `maxZIndex + 1` | Brought to front, becomes topmost |
| Unfocused | Original z-index | Remains in current layer position |
| Background windows | Lower values | Stacked below focused window |

### Focus Click Behavior

When a user clicks on any part of an `AppWindow`:
1. `AppWindow` detects the click event
2. Calls `focusWindow(win.appId)`
3. Window manager updates z-index to be highest
4. Window manager sets `focused: true` on clicked window
5. Other windows have `focused: false`
6. React re-renders with updated window order

This ensures that clicking any window brings it to the front, matching expected desktop behavior.

**Sources:** Inferred from standard window management patterns and the reactive update system

---

## Key Architectural Decisions

### Store Pattern with External Subscription

The window manager uses a **store pattern** rather than React Context or props for several advantages:

1. **Performance:** Avoids re-rendering unrelated components when window state changes
2. **Simplicity:** Clean separation between state management and UI components
3. **Framework agnostic:** Window manager logic can be tested independently of React
4. **Selective updates:** Only components using `useWindows()` re-render on changes

### useSyncExternalStore for React 18

The `useSyncExternalStore` hook ([apps/webuiapps/src/components/Shell/index.tsx:31]()) provides:
- **Concurrent mode safety:** Prevents tearing during concurrent renders
- **SSR compatibility:** Works correctly with server-side rendering (if needed)
- **Standard API:** Follows React's recommended pattern for external stores

### Single Window Per App

The deduplication strategy (one window per `appId`) simplifies:
- **State management:** No need to track multiple instances
- **User experience:** Prevents desktop clutter
- **App communication:** Agent can reference apps by ID without ambiguity

**Sources:** [apps/webuiapps/src/components/Shell/index.tsx:30-32]()

---

## Related Systems

- **[Shell Components](#3.1):** Desktop area, bottom bar, and visual elements that host the window system
- **[Event System](#3.3):** User action reporting when windows are opened, including `OPEN_APP` events
- **[VibeApp Runtime Model](#7.1):** The iframe-based apps that run inside windows
- **[App Lifecycle and Communication](#7.2):** How apps inside windows communicate with the AI agent
- **[Tool Execution System](#5.2):** The `app_action` tool that allows the agent to control windows

**Sources:** Cross-referenced from system architecture

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/Shell/index.tsx](apps/webuiapps/src/components/Shell/index.tsx)
- [apps/webuiapps/src/lib/fileTools.ts](apps/webuiapps/src/lib/fileTools.ts)
- [apps/webuiapps/src/lib/vibeContainerMock.ts](apps/webuiapps/src/lib/vibeContainerMock.ts)

</details>



## Purpose and Scope

The Event System provides bidirectional communication between the desktop environment, applications (VibeApps), and the AI agent. It consists of three independent event buses that enable:

1. **User Action Reporting** — User interactions in the desktop and apps are reported to the AI agent for context awareness
2. **Agent Action Dispatch** — AI agent tool calls are translated into actions and delivered to apps or the desktop
3. **OS Event Broadcasting** — System-level changes (e.g., wallpaper updates) are broadcast to UI components

For information about how the AI agent executes tools that trigger these actions, see [Tool Execution System](#5.2). For details on VibeApp communication protocols, see [App Lifecycle and Communication](#7.2).

---

## Event Architecture Overview

The event system is implemented as a publish-subscribe architecture with three separate event buses. All buses are centralized in the `vibeContainerMock` module, which serves as the communication hub.

**Event Flow Architecture**

```mermaid
graph TB
    subgraph "User Interaction Layer"
        ShellUI["Shell Component"]
        AppUI["VibeApp UI<br/>(in iframe)"]
    end
    
    subgraph "Event Buses (vibeContainerMock.ts)"
        UserBus["userActionCallbacks<br/>Set&lt;UserActionCallback&gt;"]
        AgentBus["agentMessageCallbacks<br/>Set&lt;AgentMessageCallback&gt;"]
        OSBus["osEventCallbacks<br/>Set&lt;OSEventCallback&gt;"]
    end
    
    subgraph "AI Agent Layer"
        ChatPanel["ChatPanel<br/>runConversation"]
        ToolExec["Tool Execution<br/>app_action tool"]
    end
    
    ShellUI -->|"reportUserOsAction()"| UserBus
    AppUI -->|"sendAgentMessage()"| UserBus
    
    ChatPanel -->|"onUserAction()"| UserBus
    
    ToolExec -->|"dispatchAgentAction()"| AgentBus
    
    AgentBus -->|"onAgentMessage()"| AppUI
    AgentBus -->|"dispatchAgentAction()"| ShellUI
    
    ToolExec -->|"SET_WALLPAPER"| OSBus
    
    OSBus -->|"onOSEvent()"| ShellUI
```

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:49-68](), [apps/webuiapps/src/lib/vibeContainerMock.ts:216-235](), [apps/webuiapps/src/components/Shell/index.tsx:24]()

---

## User Action Reporting

### Purpose

User action reporting enables the AI agent to observe user behavior and respond contextually. When users interact with the desktop or applications, these actions are captured and sent to the agent as structured events.

### Reporting Toggle

User action reporting can be enabled or disabled via the bottom bar toggle in the Shell. This is controlled by the `reportEnabled` state and the `setReportUserActions()` function.

**Toggle Control Flow:**

| Component | Function | State |
|-----------|----------|-------|
| Shell | `handleToggleReport()` | `reportEnabled` (local state) |
| Shell | `setReportUserActions(enabled)` | Sets global flag |
| vibeContainerMock | `isReportUserActionsEnabled()` | Checks global flag before dispatching |

When disabled, user-initiated actions are blocked in `sendAgentMessage()`, while agent action results continue to flow (needed for tool execution feedback).

Sources: [apps/webuiapps/src/components/Shell/index.tsx:127-133](), [apps/webuiapps/src/lib/vibeContainerMock.ts:283-296]()

### OS-Level Action Reporting

The Shell reports OS-level actions directly using `reportUserOsAction()`. These actions have `app_id: 1` to indicate they are system-level rather than app-specific.

**Example: Opening an App**

```mermaid
sequenceDiagram
    participant User
    participant Shell
    participant reportUserOsAction
    participant userActionCallbacks
    participant ChatPanel
    
    User->>Shell: "Double-click app icon"
    Shell->>Shell: "openWindow(appId)"
    Shell->>reportUserOsAction: "('OPEN_APP', {app_id: '2'})"
    reportUserOsAction->>reportUserOsAction: "Check isReportUserActionsEnabled()"
    alt Reporting Enabled
        reportUserOsAction->>userActionCallbacks: "forEach(cb => cb(event))"
        userActionCallbacks->>ChatPanel: "User opened app 2"
    else Reporting Disabled
        reportUserOsAction->>reportUserOsAction: "Return early (no-op)"
    end
```

Sources: [apps/webuiapps/src/components/Shell/index.tsx:188-191](), [apps/webuiapps/src/lib/vibeContainerMock.ts:222-235]()

**Reported OS Actions:**

| Action Type | Parameters | Trigger |
|-------------|-----------|---------|
| `OPEN_APP` | `{ app_id: string }` | User double-clicks app icon |
| `CLOSE_APP` | `{ app_id: string }` | User closes app window (future) |

### App-Level Action Reporting

VibeApps report user interactions via the mock `sendAgentMessage()` function, which broadcasts to all registered callbacks.

**Event Structure:**

```typescript
{
  app_action: {
    app_id: number,        // App identifier
    action_type: string,   // e.g., "CREATE_POST", "DELETE_ARTICLE"
    params: Record<string, string>,
    trigger_by: 1,         // 1 = User, 2 = Agent
    action_id?: number,
    timestamp_ms?: number
  }
}
```

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:283-296]()

---

## Agent Action Dispatch

### Purpose

Agent action dispatch translates AI tool calls (specifically the `app_action` tool) into concrete actions delivered to applications or the desktop. This enables the agent to control app state and trigger UI updates.

### Dispatch Flow

The `dispatchAgentAction()` function orchestrates the complete flow from tool call to app response.

**Agent Action Dispatch Sequence**

```mermaid
sequenceDiagram
    participant ChatPanel
    participant dispatchAgentAction
    participant translateActionParams
    participant WindowManager
    participant AgentBus
    participant App
    participant AppHandler
    
    ChatPanel->>dispatchAgentAction: "app_action tool call"
    dispatchAgentAction->>translateActionParams: "Translate LLM params"
    translateActionParams-->>dispatchAgentAction: "Translated params"
    
    dispatchAgentAction->>WindowManager: "Check if app is open"
    alt App Not Open
        dispatchAgentAction->>WindowManager: "openWindow(appId)"
        Note over dispatchAgentAction: "Wait 1500ms for mount"
    end
    
    dispatchAgentAction->>dispatchAgentAction: "Create fullAction object"
    dispatchAgentAction->>AgentBus: "Notify agentMessageCallbacks"
    AgentBus->>App: "onAgentMessage callback"
    App->>AppHandler: "Process action"
    AppHandler->>App: "Return result"
    App->>dispatchAgentAction: "sendAgentMessage(action_result)"
    dispatchAgentAction-->>ChatPanel: "Promise resolves with result"
```

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:104-211]()

### OS Action Handling

Actions with `app_id: 1` are handled directly by the dispatch function without involving apps:

| Action Type | Parameters | Behavior |
|-------------|-----------|----------|
| `OPEN_APP` | `{ app_id: string }` | Calls `openWindow(targetAppId)` |
| `CLOSE_APP` | `{ app_id: string }` | Calls `closeWindow(targetAppId)` |
| `SET_WALLPAPER` | `{ wallpaper_url: string }` | Writes to `/wallpaper/state.json`, broadcasts OS event |

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:111-138]()

### Parameter Translation

The `translateActionParams()` function transforms LLM-friendly parameters into app-expected formats. Currently implemented as a pass-through, as file operations are now handled via dedicated file tools rather than action parameters.

**Historical Context:**

Earlier versions wrote files during translation (e.g., converting `content` to `filePath`). The current architecture separates concerns:
- **File Tools** (`file_write`, `file_read`) — Modify data
- **Actions** — Notify apps to refresh UI

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:87-93]()

### Auto-Opening Apps

When an agent action targets a closed app, `dispatchAgentAction()` automatically opens the app window and delays dispatch by 1500ms to allow the component to mount and register its `onAgentMessage` handler.

**Auto-Open Logic:**

```typescript
const wins2 = getWins();
const isOpen = wins2.some((w) => w.appId === action.app_id);
if (!isOpen) {
  openWindow(action.app_id);
}
// ...
const delay = isOpen ? 0 : 1500;
setTimeout(dispatch, delay);
```

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:143-209]()

### Response Timeout

Each action dispatch waits up to 10 seconds (plus mount delay) for the app to respond via `sendAgentMessage()`. If no response is received, the promise resolves with `"timeout: no response from app"`.

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:173-178]()

---

## OS Event Bus

### Purpose

The OS event bus broadcasts system-level state changes to interested UI components. Unlike user/agent action buses (which are request/response patterns), the OS event bus is purely publish-subscribe for state synchronization.

### Event Structure

```typescript
{
  type: string,              // Event type identifier
  [key: string]: unknown     // Type-specific payload
}
```

### Wallpaper Change Event

Currently, the primary use case is wallpaper updates triggered by the agent's `SET_WALLPAPER` action.

**Wallpaper Change Flow:**

```mermaid
graph LR
    Agent["AI Agent<br/>app_action tool"] -->|"SET_WALLPAPER"| Dispatch["dispatchAgentAction"]
    Dispatch -->|"Write state.json"| Storage["diskStorage<br/>/wallpaper/state.json"]
    Dispatch -->|"Broadcast event"| OSBus["osEventCallbacks.forEach"]
    OSBus -->|"onOSEvent callback"| Shell["Shell Component"]
    Shell -->|"setWallpaper(url)"| ShellState["wallpaper state"]
    ShellState -->|"Re-render"| Background["Desktop background"]
```

**Event Payload:**

```typescript
{
  type: 'SET_WALLPAPER',
  wallpaper_url: string  // Full URL to wallpaper image/video
}
```

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:122-135](), [apps/webuiapps/src/components/Shell/index.tsx:147-154]()

### Registering OS Event Listeners

Components subscribe to OS events using `onOSEvent()`, which returns a cleanup function:

```typescript
useEffect(() => {
  return onOSEvent((event) => {
    if (event.type === 'SET_WALLPAPER' && typeof event.wallpaper_url === 'string') {
      setWallpaper(event.wallpaper_url);
    }
  });
}, []);
```

The cleanup function automatically removes the listener when the component unmounts.

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:65-68](), [apps/webuiapps/src/components/Shell/index.tsx:148-154]()

---

## Event Bus Implementation Details

### Callback Storage

All three event buses use `Set<CallbackType>` for callback storage, providing O(1) add/remove operations:

| Bus | Storage | Type |
|-----|---------|------|
| User Actions | `userActionCallbacks` | `Set<UserActionCallback>` |
| Agent Messages | `agentMessageCallbacks` | `Set<AgentMessageCallback>` |
| OS Events | `osEventCallbacks` | `Set<OSEventCallback>` |

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:51-60]()

### Subscription Pattern

All buses follow the same subscription pattern:

```typescript
export function onEventType(callback: CallbackType): () => void {
  callbacks.add(callback);
  return () => callbacks.delete(callback);
}
```

This pattern enables automatic cleanup in React's `useEffect`:

```typescript
useEffect(() => {
  return onEventType(handleEvent);  // Cleanup on unmount
}, []);
```

### Broadcasting Pattern

All buses use `forEach` to broadcast events synchronously:

```typescript
callbacks.forEach((cb) => cb(event));
```

This ensures all listeners receive events in registration order before control returns to the caller.

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:65-68](), [apps/webuiapps/src/lib/vibeContainerMock.ts:216-219]()

---

## Integration with File Tools

The event system complements the file tool system ([File System API](#6.4)) by separating data modification from UI notification:

**Workflow Pattern:**

1. **Agent modifies data** — Uses `file_write` tool to update app data files
2. **Agent triggers UI refresh** — Uses `app_action` tool to notify app
3. **App receives action** — Reads updated files via `getFile()` and re-renders

**Example: Updating a Social Media Post**

```mermaid
sequenceDiagram
    participant Agent
    participant FileWrite
    participant Storage
    participant AppAction
    participant SocialApp
    
    Agent->>FileWrite: "file_write('/apps/social/posts/123.json')"
    FileWrite->>Storage: "putTextFilesByJSON()"
    Storage-->>FileWrite: "success"
    
    Agent->>AppAction: "app_action(app_id: 2, type: 'REFRESH')"
    AppAction->>SocialApp: "onAgentMessage(REFRESH)"
    SocialApp->>Storage: "listFiles('/apps/social/posts')"
    Storage-->>SocialApp: "Updated file list"
    SocialApp->>SocialApp: "Re-render with new data"
```

This separation ensures that:
- File operations are atomic and type-checked (JSON validation in `file_write`)
- Apps only re-fetch data when explicitly notified
- Multiple file changes can be batched before triggering a single refresh

Sources: [apps/webuiapps/src/lib/fileTools.ts:87-179](), [apps/webuiapps/src/lib/vibeContainerMock.ts:104-211]()

---

## Code Entity Reference

**Core Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `reportUserOsAction()` | [vibeContainerMock.ts:224-235]() | Report OS-level user actions to agent |
| `onUserAction()` | [vibeContainerMock.ts:216-219]() | Subscribe to user action events |
| `dispatchAgentAction()` | [vibeContainerMock.ts:104-211]() | Dispatch agent actions to apps/desktop |
| `onAgentMessage()` | [vibeContainerMock.ts:298-301]() | Subscribe to agent action events (in apps) |
| `sendAgentMessage()` | [vibeContainerMock.ts:284-296]() | Send user actions to agent (from apps) |
| `onOSEvent()` | [vibeContainerMock.ts:65-68]() | Subscribe to OS state change events |

**Callback Collections:**

| Variable | Type | Purpose |
|----------|------|---------|
| `userActionCallbacks` | `Set<UserActionCallback>` | User action event subscribers |
| `agentMessageCallbacks` | `Set<AgentMessageCallback>` | Agent action event subscribers |
| `osEventCallbacks` | `Set<OSEventCallback>` | OS event subscribers |

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:51-60](), [apps/webuiapps/src/lib/vibeContainerMock.ts:104-330]()

---

# Page: Chat Interface and AI Interaction

# Chat Interface and AI Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)

</details>



## Purpose and Scope

This document covers the ChatPanel component, which provides the user-facing chat interface for interacting with AI characters in OpenRoom. It explains how the panel manages conversation state, integrates with character and mod systems, and coordinates AI responses through tool execution.

For detailed information about specific subsystems:
- Chat UI component structure and rendering → see [Chat UI Components](#4.1)
- The `runConversation` multi-turn loop → see [Conversation Loop](#4.2)
- Character personas and emotion display → see [Character System](#4.3)
- Story progression with mods and stages → see [Story Progression System](#4.4)
- LLM provider configuration and API calls → see [LLM Integration](#5.1)
- Tool execution details → see [Tool Execution System](#5.2)

---

## Component Architecture

The `ChatPanel` component ([apps/webuiapps/src/components/ChatPanel/index.tsx:292-1109]()) serves as the central hub for AI chat interactions. It manages multiple concerns: conversation state, character/mod selection, LLM configuration, and tool execution orchestration.

### ChatPanel State Structure

```mermaid
graph TB
    subgraph "ChatPanel Component"
        Props["Props<br/>{onClose, visible}"]
        
        subgraph "Configuration State"
            LLMConfig["config: LLMConfig | null<br/>(provider, apiKey, baseUrl, model)"]
            ImageGenConfig["imageGenConfig: ImageGenConfig | null<br/>(provider, apiKey, model)"]
        end
        
        subgraph "Character & Mod State"
            CharCollection["charCollection: CharacterCollection<br/>(activeId, items)"]
            ActiveChar["character: CharacterConfig<br/>getActiveCharacter()"]
            ModCollection["modCollection: ModCollection<br/>(activeId, items)"]
            ModManager["modManager: ModManager | null<br/>(stage tracking, targets)"]
        end
        
        subgraph "Session State"
            SessionPath["sessionPath: string<br/>buildSessionPath(charId, modId)"]
            Messages["messages: CharacterDisplayMessage[]<br/>(role, content, emotion, toolCalls)"]
            ChatHistory["chatHistory: ChatMessage[]<br/>(role, content, tool_calls)"]
            Memories["memories: MemoryEntry[]<br/>(title, content, timestamp)"]
        end
        
        subgraph "UI State"
            Input["input: string"]
            Loading["loading: boolean"]
            ShowSettings["showSettings: boolean"]
            SuggestedReplies["suggestedReplies: string[]"]
            CurrentEmotion["currentEmotion: string | undefined"]
            ShowCharPanel["showCharacterPanel: boolean"]
            ShowModPanel["showModPanel: boolean"]
        end
        
        CharCollection --> ActiveChar
        ModCollection --> ModManager
        CharCollection --> SessionPath
        ModCollection --> SessionPath
        SessionPath --> Messages
        SessionPath --> ChatHistory
        SessionPath --> Memories
    end
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:297-349]()

---

## Session-Based Isolation

The ChatPanel implements session-based isolation where each unique combination of character and mod creates a separate conversation context. This ensures that different storylines with the same character remain independent.

### Session Path Composition

| Component | Source | Example |
|-----------|--------|---------|
| Character ID | `charCollection.activeId` | `"char_alice"` |
| Mod ID | `modCollection.activeId` | `"mod_mystery"` |
| Session Path | `buildSessionPath(charId, modId)` | `"char_alice/mod_mystery"` |
| Chat History File | `~/.openroom/sessions/{sessionPath}/chat.json` | `~/.openroom/sessions/char_alice/mod_mystery/chat.json` |
| App Data | `~/.openroom/sessions/{sessionPath}/apps/` | `~/.openroom/sessions/char_alice/mod_mystery/apps/diary/data/` |
| Memories | `~/.openroom/sessions/{sessionPath}/memories/` | `~/.openroom/sessions/char_alice/mod_mystery/memories/` |

The session path is established on component mount ([apps/webuiapps/src/components/ChatPanel/index.tsx:312-313]()) and passed to `setSessionPath()` to scope all file operations:

```typescript
const sessionPath = buildSessionPath(charCollection.activeId, modCollection.activeId);
setSessionPath(sessionPath);
```

When the active character or mod changes, the effect at [apps/webuiapps/src/components/ChatPanel/index.tsx:396-426]() reloads the session-specific chat history and memories.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:312-313](), [apps/webuiapps/src/components/ChatPanel/index.tsx:396-426](), [apps/webuiapps/src/lib/chatHistoryStorage.ts]()

---

## Message Flow and Conversation Lifecycle

### User Message Flow

```mermaid
sequenceDiagram
    participant User
    participant ChatPanel
    participant handleSend
    participant runConversation
    participant chat_llmClient
    participant ToolExecutors
    participant Messages_State
    
    User->>ChatPanel: "Type message + Enter"
    ChatPanel->>handleSend: "input text"
    handleSend->>Messages_State: "Add user DisplayMessage"
    handleSend->>handleSend: "chatHistory.push({role: 'user', content})"
    handleSend->>runConversation: "runConversation(newHistory, config)"
    
    loop "Multi-turn (max 10 iterations)"
        runConversation->>runConversation: "Build system prompt<br/>(character + mod + memories)"
        runConversation->>chat_llmClient: "chat(messages, tools, config)"
        chat_llmClient-->>runConversation: "response with toolCalls[]"
        
        alt "Has tool_calls"
            loop "For each tool_call"
                runConversation->>ToolExecutors: "Execute tool<br/>(file/memory/app/image/etc)"
                ToolExecutors-->>runConversation: "Tool result"
                runConversation->>runConversation: "Append tool message to context"
            end
            runConversation->>runConversation: "Continue loop with updated context"
        else "respond_to_user called"
            runConversation->>Messages_State: "Add assistant DisplayMessage<br/>(content, emotion, suggestedReplies)"
            runConversation->>ChatPanel: "Update suggestedReplies state"
            runConversation->>ChatPanel: "Update currentEmotion state"
            runConversation-->>handleSend: "Complete"
        end
    end
    
    handleSend->>ChatPanel: "setLoading(false)"
    ChatPanel->>User: "Display response + emotion"
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:583-620](), [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906]()

### Key Functions in Message Flow

| Function | Location | Purpose |
|----------|----------|---------|
| `handleSend` | [apps/webuiapps/src/components/ChatPanel/index.tsx:583-620]() | Validates input, adds user message to state, initiates conversation |
| `runConversation` | [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906]() | Multi-turn loop that calls LLM and executes tools until `respond_to_user` is called |
| `addMessage` | [apps/webuiapps/src/components/ChatPanel/index.tsx:506-508]() | Appends a `CharacterDisplayMessage` to the messages array for UI rendering |
| `buildSystemPrompt` | [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208]() | Constructs system prompt from character, mod stage, available tools, and memories |

---

## Tool System Integration

The ChatPanel provides the AI agent with a comprehensive tool suite for interacting with the desktop environment, managing data, and controlling the narrative experience.

### Available Tool Categories

```mermaid
graph LR
    subgraph "Tool Definitions in ChatPanel"
        RespondTool["respond_to_user<br/>getRespondToUserToolDef()"]
        TargetTool["finish_target<br/>getFinishTargetToolDef()"]
        ListApps["list_apps<br/>getListAppsToolDefinition()"]
        AppAction["app_action<br/>getAppActionToolDefinition()"]
        FileTools["File Tools<br/>getFileToolDefinitions()"]
        MemoryTools["Memory Tools<br/>getMemoryToolDefinitions()"]
        ImageTools["Image Gen Tools<br/>getImageGenToolDefinitions()"]
    end
    
    subgraph "Tool Execution Handlers"
        RespondHandler["Display message + emotion<br/>[index.tsx:688-720]"]
        TargetHandler["ModManager.finishTarget()<br/>[index.tsx:722-750]"]
        ListAppsHandler["executeListApps()<br/>[index.tsx:753-761]"]
        FileHandler["executeFileTool()<br/>[index.tsx:764-788]"]
        MemoryHandler["executeMemoryTool()<br/>[index.tsx:824-848]"]
        ImageHandler["executeImageGenTool()<br/>[index.tsx:791-821]"]
        AppActionHandler["dispatchAgentAction()<br/>[index.tsx:851-894]"]
    end
    
    RespondTool --> RespondHandler
    TargetTool --> TargetHandler
    ListApps --> ListAppsHandler
    AppAction --> AppActionHandler
    FileTools --> FileHandler
    MemoryTools --> MemoryHandler
    ImageTools --> ImageHandler
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:103-165](), [apps/webuiapps/src/components/ChatPanel/index.tsx:630-638]()

### Mandatory Response Tool

Unlike typical chat systems, OpenRoom **requires** the AI to use the `respond_to_user` tool to send messages. This ensures structured responses with emotion and suggested replies:

```typescript
function getRespondToUserToolDef() {
  return {
    type: 'function' as const,
    function: {
      name: 'respond_to_user',
      description: 'Send a message to the user as the character. ALWAYS use this tool to respond — never output plain text.',
      parameters: {
        type: 'object' as const,
        properties: {
          character_expression: {
            type: 'object',
            properties: {
              content: { type: 'string', description: 'The message text (dialogue with optional action descriptions in parentheses)' },
              emotion: { type: 'string', description: 'Character emotion: happy, shy, peaceful, depressing, angry' }
            },
            required: ['content']
          },
          user_interaction: {
            type: 'object',
            properties: {
              suggested_replies: { type: 'array', items: { type: 'string' }, description: 'List of 3 suggested user replies (under 25 chars each)' }
            }
          }
        },
        required: ['character_expression']
      }
    }
  };
}
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:103-143]()

---

## User Action Queue

The ChatPanel listens for user actions from VibeApps and queues them for processing. This allows apps to trigger AI responses when users interact with them.

### User Action Processing Flow

```mermaid
graph TB
    AppWindow["App Window<br/>(VibeApp in iframe)"]
    UserClick["User clicks in app"]
    PostMessage["postMessage to parent"]
    VibeContainer["vibeContainerMock.ts<br/>onUserAction()"]
    ChatPanel["ChatPanel<br/>onUserAction listener"]
    ActionQueue["actionQueueRef.current[]<br/>(action messages)"]
    ProcessQueue["processActionQueue()"]
    RunConversation["runConversation()"]
    
    AppWindow -->|User interaction| UserClick
    UserClick --> PostMessage
    PostMessage --> VibeContainer
    VibeContainer --> ChatPanel
    ChatPanel --> ActionQueue
    ActionQueue --> ProcessQueue
    ProcessQueue --> RunConversation
    
    ProcessQueue -->|Sequential processing| ProcessQueue
```

The listener at [apps/webuiapps/src/components/ChatPanel/index.tsx:552-580]() formats user actions as messages:

```
[User performed action in Diary (appName: diary)] action_type: VIEW, params: {"entry_id": "123"}
```

These messages are queued and processed sequentially to prevent race conditions, with each action triggering a full conversation cycle.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:521-580]()

---

## State Persistence

The ChatPanel implements debounced persistence for chat history, saving to both the filesystem (via `/api/session-data`) and localStorage as a cache.

### Persistence Mechanism

| State | Save Trigger | Destination | Debounce |
|-------|-------------|-------------|----------|
| `messages` | State change | `saveChatHistory(sessionPath, messages, chatHistory, suggestedReplies)` | 500ms |
| `chatHistory` | State change | Same as above | 500ms |
| `suggestedReplies` | State change | Same as above | 500ms |
| `config` | User saves settings | `saveConfig(config, imageGenConfig)` | Immediate |
| `charCollection` | User selects character | `saveCharacterCollection(collection)` | Immediate |
| `modCollection` | Target completion | `saveModCollection(collection)` | Immediate |

The debounce timer is managed at [apps/webuiapps/src/components/ChatPanel/index.tsx:358-372]():

```typescript
useEffect(() => {
  if (messages.length === 0 && chatHistory.length === 0) return;
  if (saveTimerRef.current) clearTimeout(saveTimerRef.current);
  saveTimerRef.current = setTimeout(() => {
    saveChatHistory(sessionPathRef.current, messagesRef.current, chatHistoryRef.current, suggestedRepliesRef.current);
  }, 500);
  return () => {
    if (saveTimerRef.current) clearTimeout(saveTimerRef.current);
  };
}, [messages, chatHistory, suggestedReplies]);
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:352-372]()

---

## Settings Modal

The `SettingsModal` component ([apps/webuiapps/src/components/ChatPanel/index.tsx:1115-1303]()) provides configuration for both LLM and image generation services.

### Configurable Parameters

**LLM Settings:**
- `provider`: `'openai' | 'anthropic' | 'deepseek' | 'minimax'`
- `apiKey`: API key for the selected provider
- `baseUrl`: API endpoint (defaults vary by provider)
- `model`: Model name (e.g., `"gpt-4o"`, `"claude-3-5-sonnet-20241022"`)
- `customHeaders`: Optional headers in `Key: Value` format (one per line)

**Image Generation Settings:**
- `provider`: `'openai' | 'gemini'`
- `apiKey`: API key
- `baseUrl`: API endpoint
- `model`: Model name (e.g., `"dall-e-3"`, `"gemini-2.0-flash-exp"`)
- `customHeaders`: Optional headers

When the user saves settings, both configurations are persisted via `saveConfig()` and `saveImageGenConfig()`, which write to `~/.openroom/config.json` and update localStorage cache.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:1115-1303]()

---

## Session Reset and Clear Operations

The ChatPanel provides two distinct operations for managing conversation state:

### Clear Chat History

The `handleClearHistory` function ([apps/webuiapps/src/components/ChatPanel/index.tsx:451-454]()) removes all messages while preserving app data and memories. It then re-seeds the prologue from the active mod's configuration.

### Reset Session

The `handleResetSession` function ([apps/webuiapps/src/components/ChatPanel/index.tsx:456-500]()) performs a complete reset:

1. Calls `/api/session-reset?path={sessionPath}` to delete server-side session directory
2. Clears localStorage cache for the session
3. Resets all state: messages, chatHistory, suggestedReplies, memories, currentEmotion
4. Closes all open app windows via `closeAllWindows()`
5. Resets mod progress via `modManager.reset()`
6. Re-seeds prologue and opening suggested replies
7. Re-seeds meta files via `seedMetaFiles()`

This operation is destructive and cannot be undone—it returns the session to its initial state as if the user had never started the conversation.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:451-500]()

---

## Character and Mod Panel Integration

The ChatPanel renders two additional modal panels for managing characters and mods:

### CharacterPanel

Rendered when `showCharacterPanel` is true ([apps/webuiapps/src/components/ChatPanel/index.tsx:1082-1092]()), this panel allows:
- Viewing all available characters in the collection
- Switching the active character
- Editing character properties (name, prompt, emotions)

Clicking the character name in the header ([apps/webuiapps/src/components/ChatPanel/index.tsx:956-962]()) opens this panel.

### ModPanel

Rendered when `showModPanel` is true ([apps/webuiapps/src/components/ChatPanel/index.tsx:1094-1106]()), this panel allows:
- Viewing all available mods (storylines)
- Switching the active mod
- Viewing current stage progress and targets

Clicking the stage indicator ([apps/webuiapps/src/components/ChatPanel/index.tsx:964-966]()) opens this panel.

Both panels use a callback pattern: on save, they update their respective collections and persist changes to disk, then close the modal.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:1082-1106](), [apps/webuiapps/src/components/ChatPanel/index.tsx:956-966]()

---

## Extended DisplayMessage Structure

The ChatPanel uses an extended message type that includes character-specific fields:

```typescript
interface CharacterDisplayMessage extends DisplayMessage {
  emotion?: string;           // Character emotion for this message
  suggestedReplies?: string[]; // Up to 3 suggested user replies
  toolCalls?: string[];        // Collapsed summary of tool calls taken
}
```

This structure allows the UI to:
- Display appropriate character emotions (via video/image media)
- Show suggested reply buttons below the message
- Reveal tool execution details in a collapsible "Actions taken" section

The `toolCalls` array is populated from `pendingToolCallsRef.current` when `respond_to_user` is called ([apps/webuiapps/src/components/ChatPanel/index.tsx:698-706]()), capturing all intermediate tool executions that occurred during that conversation turn.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:93-97](), [apps/webuiapps/src/components/ChatPanel/index.tsx:698-706]()

---

## Render Structure

The ChatPanel renders a two-column layout:

```mermaid
graph TB
    Panel["div.panel"]
    
    subgraph "Left Column"
        AvatarSide["div.avatarSide"]
        EmotionMedia["video or img<br/>(character emotion)"]
    end
    
    subgraph "Right Column"
        ChatSide["div.chatSide"]
        Header["Header<br/>(character name, stage, actions)"]
        MessagesArea["Messages area<br/>(chat bubbles)"]
        SuggestedRepliesArea["Suggested replies<br/>(buttons)"]
        InputArea["Input area<br/>(textarea + send button)"]
    end
    
    Panel --> AvatarSide
    Panel --> ChatSide
    AvatarSide --> EmotionMedia
    ChatSide --> Header
    ChatSide --> MessagesArea
    ChatSide --> SuggestedRepliesArea
    ChatSide --> InputArea
```

The avatar side ([apps/webuiapps/src/components/ChatPanel/index.tsx:921-950]()) displays the character's current emotion as video (with auto-play and loop control) or static image, using `resolveEmotionMedia()` to find the appropriate asset.

The chat side contains:
- **Header** ([apps/webuiapps/src/components/ChatPanel/index.tsx:954-998]()): Character name (clickable), stage indicator (clickable), reset/clear/settings buttons
- **Messages** ([apps/webuiapps/src/components/ChatPanel/index.tsx:1000-1031]()): Scrollable message list with role-based styling
- **Suggested Replies** ([apps/webuiapps/src/components/ChatPanel/index.tsx:1033-1042]()): Up to 3 buttons for quick responses
- **Input Area** ([apps/webuiapps/src/components/ChatPanel/index.tsx:1044-1063]()): Textarea with Enter-to-send and send button

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:917-1065]()

---

# Page: Chat UI Components

# Chat UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)

</details>



This document describes the visual components and user interface elements of the ChatPanel, including message display, input handling, settings configuration, character emotion display, and UI controls. For the underlying conversation loop and tool execution, see [Conversation Loop](#4.2). For character persona details, see [Character System](#4.3). For story progression UI integration, see [Story Progression System](#4.4).

## Component Architecture

The ChatPanel is the primary user interface for interacting with the AI agent. It consists of a two-column layout with a character avatar on the left and chat interface on the right, along with several modal dialogs for configuration.

### Component Hierarchy

```mermaid
graph TB
    ChatPanel["ChatPanel Component"]
    
    subgraph "Left Column"
        AvatarSide["avatarSide div"]
        AvatarMedia["Character Avatar<br/>(video or image)"]
    end
    
    subgraph "Right Column"
        ChatSide["chatSide div"]
        Header["header div"]
        HeaderLeft["Character Name + Icon"]
        HeaderActions["Action Buttons"]
        StageIndicator["StageIndicator Component"]
        
        MessagesArea["messages div"]
        MessagesList["Message List"]
        MessageItem["message div (user/assistant)"]
        ActionsTaken["ActionsTaken Component"]
        LoadingIndicator["loading div"]
        
        SuggestedReplies["suggestedReplies div"]
        ReplyButton["suggestedReply button"]
        
        InputArea["inputArea div"]
        InputTextarea["textarea"]
        SendButton["sendBtn button"]
    end
    
    subgraph "Modal Dialogs"
        SettingsModal["SettingsModal Component"]
        CharacterPanel["CharacterPanel Component"]
        ModPanel["ModPanel Component"]
    end
    
    ChatPanel --> AvatarSide
    ChatPanel --> ChatSide
    ChatPanel --> SettingsModal
    ChatPanel --> CharacterPanel
    ChatPanel --> ModPanel
    
    AvatarSide --> AvatarMedia
    
    ChatSide --> Header
    ChatSide --> MessagesArea
    ChatSide --> SuggestedReplies
    ChatSide --> InputArea
    
    Header --> HeaderLeft
    Header --> HeaderActions
    HeaderActions --> StageIndicator
    
    MessagesArea --> MessagesList
    MessagesList --> MessageItem
    MessagesList --> ActionsTaken
    MessagesArea --> LoadingIndicator
    
    SuggestedReplies --> ReplyButton
    
    InputArea --> InputTextarea
    InputArea --> SendButton
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:918-1065]()

## Main Layout Structure

The ChatPanel renders a split-pane layout with the character avatar occupying the left side and the chat interface on the right.

### Layout Components

| Component | CSS Class | Purpose |
|-----------|-----------|---------|
| `panel` | `styles.panel` | Root container with two-column layout |
| `avatarSide` | `styles.avatarSide` | Left column for character avatar display |
| `chatSide` | `styles.chatSide` | Right column containing chat UI |
| `header` | `styles.header` | Top bar with character name and controls |
| `messages` | `styles.messages` | Scrollable message history container |
| `inputArea` | `styles.inputArea` | Bottom bar with text input and send button |

The layout structure is defined at [apps/webuiapps/src/components/ChatPanel/index.tsx:918-1065](), with the avatar side at [apps/webuiapps/src/components/ChatPanel/index.tsx:920-950]() and chat side at [apps/webuiapps/src/components/ChatPanel/index.tsx:952-1064]().

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:918-1065]()

## Message Display System

Messages are rendered in a scrollable area with distinct styling for user and assistant messages. The system supports text, images, emotion markers, and collapsible tool call summaries.

### Message Data Structure

```mermaid
graph LR
    CharacterDisplayMessage["CharacterDisplayMessage"]
    DisplayMessage["DisplayMessage (base)"]
    
    CharacterDisplayMessage --> DisplayMessage
    
    DisplayMessage --> id["id: string"]
    DisplayMessage --> role["role: user/assistant/tool"]
    DisplayMessage --> content["content: string"]
    DisplayMessage --> imageUrl["imageUrl?: string"]
    
    CharacterDisplayMessage --> emotion["emotion?: string"]
    CharacterDisplayMessage --> suggestedReplies["suggestedReplies?: string[]"]
    CharacterDisplayMessage --> toolCalls["toolCalls?: string[]"]
```

The `CharacterDisplayMessage` interface extends the base `DisplayMessage` type with character-specific fields defined at [apps/webuiapps/src/components/ChatPanel/index.tsx:93-97]().

### Message Rendering

Messages are rendered in the `messages` div at [apps/webuiapps/src/components/ChatPanel/index.tsx:1000-1031](). The rendering logic includes:

1. **Empty State**: Shows a placeholder when no messages exist [apps/webuiapps/src/components/ChatPanel/index.tsx:1001-1007]()
2. **Message List**: Maps over `messages` array and renders each with role-based styling [apps/webuiapps/src/components/ChatPanel/index.tsx:1008-1028]()
3. **Emotion Markers**: Text in parentheses is parsed and styled specially [apps/webuiapps/src/components/ChatPanel/index.tsx:214-227]()
4. **Images**: Generated images are displayed inline [apps/webuiapps/src/components/ChatPanel/index.tsx:1020-1022]()
5. **Tool Actions**: Collapsible list of actions taken [apps/webuiapps/src/components/ChatPanel/index.tsx:1024-1026]()
6. **Loading Indicator**: Shows "Thinking..." during AI processing [apps/webuiapps/src/components/ChatPanel/index.tsx:1029]()

### Emotion Marker Parsing

The `renderMessageContent` function at [apps/webuiapps/src/components/ChatPanel/index.tsx:214-227]() parses text containing parenthetical expressions and renders them with special styling. For example, `"Hello! (waves enthusiastically)"` renders "Hello!" normally and "(waves enthusiastically)" with the `styles.emotion` class.

### Actions Taken Component

The `ActionsTaken` component [apps/webuiapps/src/components/ChatPanel/index.tsx:267-286]() displays a collapsible list of tool calls executed during a conversation turn.

```mermaid
stateDiagram-v2
    [*] --> Collapsed: Initial state
    Collapsed --> Expanded: User clicks toggle
    Expanded --> Collapsed: User clicks toggle
    
    note right of Collapsed
        Shows: "Actions taken >"
        Displays call count
    end note
    
    note right of Expanded
        Shows: "Actions taken v"
        Lists each tool call
    end note
```

The component receives a `calls` array of tool call summaries (e.g., `"list_apps"`, `"file_read({...})"`) and renders them as a dropdown list.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:93-97](), [apps/webuiapps/src/components/ChatPanel/index.tsx:214-227](), [apps/webuiapps/src/components/ChatPanel/index.tsx:267-286](), [apps/webuiapps/src/components/ChatPanel/index.tsx:1000-1031]()

## User Input Components

The input area provides text entry and suggested reply shortcuts for user interaction.

### Input Area Structure

```mermaid
graph LR
    InputArea["inputArea div"]
    Textarea["textarea element"]
    SendButton["sendBtn button"]
    
    InputArea --> Textarea
    InputArea --> SendButton
    
    Textarea --> value["value: input state"]
    Textarea --> onChange["onChange: setInput"]
    Textarea --> onKeyDown["onKeyDown: Enter submits"]
    Textarea --> disabled["disabled: loading state"]
    
    SendButton --> onClick["onClick: handleSend"]
    SendButton --> disabled2["disabled: loading or empty"]
```

The input area is defined at [apps/webuiapps/src/components/ChatPanel/index.tsx:1044-1063]().

### Input Handling

| Interaction | Handler | Behavior |
|-------------|---------|----------|
| Type text | `onChange` | Updates `input` state [apps/webuiapps/src/components/ChatPanel/index.tsx:1048]() |
| Press Enter | `onKeyDown` | Submits message if not holding Shift [apps/webuiapps/src/components/ChatPanel/index.tsx:908-913]() |
| Click Send | `onClick` | Calls `handleSend()` [apps/webuiapps/src/components/ChatPanel/index.tsx:1057]() |
| Click suggested reply | `onClick` | Calls `handleSend(reply)` with preset text [apps/webuiapps/src/components/ChatPanel/index.tsx:1037]() |

The `handleSend` function [apps/webuiapps/src/components/ChatPanel/index.tsx:583-620]() processes user input by:
1. Validating input and API key configuration
2. Creating a user display message
3. Updating chat history
4. Invoking the conversation loop via `runConversation()`

### Suggested Replies

Suggested replies are displayed above the input area when available [apps/webuiapps/src/components/ChatPanel/index.tsx:1034-1042](). These are provided by the AI agent through the `respond_to_user` tool and stored in the `suggestedReplies` state array.

The suggestions are cleared when the user sends a message [apps/webuiapps/src/components/ChatPanel/index.tsx:593]() and updated when the agent calls `respond_to_user` [apps/webuiapps/src/components/ChatPanel/index.tsx:707]().

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:583-620](), [apps/webuiapps/src/components/ChatPanel/index.tsx:908-913](), [apps/webuiapps/src/components/ChatPanel/index.tsx:1034-1063]()

## Settings Modal

The `SettingsModal` component [apps/webuiapps/src/components/ChatPanel/index.tsx:1115-1303]() provides configuration for LLM and image generation services.

### Settings Structure

```mermaid
graph TB
    SettingsModal["SettingsModal"]
    
    subgraph "LLM Configuration"
        LLMProvider["Provider Select<br/>(openai/anthropic/deepseek/minimax)"]
        LLMApiKey["API Key Input"]
        LLMBaseUrl["Base URL Input"]
        LLMModel["Model Input"]
        LLMHeaders["Custom Headers Textarea"]
    end
    
    subgraph "Image Generation Configuration"
        IGProvider["Provider Select<br/>(openai/gemini)"]
        IGApiKey["API Key Input"]
        IGBaseUrl["Base URL Input"]
        IGModel["Model Input"]
        IGHeaders["Custom Headers Textarea"]
    end
    
    Actions["Cancel / Save Buttons"]
    
    SettingsModal --> LLMProvider
    SettingsModal --> LLMApiKey
    SettingsModal --> LLMBaseUrl
    SettingsModal --> LLMModel
    SettingsModal --> LLMHeaders
    SettingsModal --> IGProvider
    SettingsModal --> IGApiKey
    SettingsModal --> IGBaseUrl
    SettingsModal --> IGModel
    SettingsModal --> IGHeaders
    SettingsModal --> Actions
```

### Configuration Fields

**LLM Settings** (lines [apps/webuiapps/src/components/ChatPanel/index.tsx:1158-1213]()):

| Field | Type | Purpose |
|-------|------|---------|
| Provider | Select | Chooses LLM provider (OpenAI, Anthropic, DeepSeek, MiniMax) |
| API Key | Password input | Authentication token |
| Base URL | Text input | API endpoint URL |
| Model | Text input | Model identifier |
| Custom Headers | Textarea | Additional HTTP headers (format: `Key: Value`) |

**Image Generation Settings** (lines [apps/webuiapps/src/components/ChatPanel/index.tsx:1215-1269]()):

| Field | Type | Purpose |
|-------|------|---------|
| Provider | Select | Chooses image gen provider (OpenAI, Gemini) |
| API Key | Password input | Authentication token |
| Base URL | Text input | API endpoint URL |
| Model | Text input | Model identifier |
| Custom Headers | Textarea | Additional HTTP headers |

### Provider Change Behavior

When a provider is selected, the modal automatically updates Base URL and Model fields with provider-specific defaults:
- LLM provider change: [apps/webuiapps/src/components/ChatPanel/index.tsx:1141-1146]()
- Image gen provider change: [apps/webuiapps/src/components/ChatPanel/index.tsx:1148-1153]()

The save action [apps/webuiapps/src/components/ChatPanel/index.tsx:1277-1294]() constructs `LLMConfig` and `ImageGenConfig` objects and passes them to the parent component for persistence.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:1115-1303]()

## Character Display

The left side of the ChatPanel displays the character avatar as either a video or image, with dynamic emotion-based media selection.

### Avatar Rendering Logic

```mermaid
graph TD
    Start["Render Avatar"] --> CheckEmotion{"Has currentEmotion?"}
    CheckEmotion -->|Yes| UseEmotion["activeEmotion = currentEmotion"]
    CheckEmotion -->|No| UseIdle["activeEmotion = 'default'<br/>isIdle = true"]
    
    UseEmotion --> ResolveMedia["resolveEmotionMedia(character, activeEmotion)"]
    UseIdle --> ResolveMedia
    
    ResolveMedia --> HasMedia{"media exists?"}
    HasMedia -->|No| Placeholder["Show placeholder<br/>(first letter of name)"]
    HasMedia -->|Yes| CheckType{"media.type?"}
    
    CheckType -->|video| RenderVideo["Render video element"]
    CheckType -->|image| RenderImage["Render img element"]
    
    RenderVideo --> CheckLoop{"isIdle?"}
    CheckLoop -->|Yes| Loop["autoPlay + loop"]
    CheckLoop -->|No| Once["autoPlay + onEnded"]
    
    Once --> OnEnded["onEnded: setCurrentEmotion(undefined)"]
```

The avatar rendering logic is at [apps/webuiapps/src/components/ChatPanel/index.tsx:920-950](). Key behaviors:

1. **Emotion Selection**: Uses `currentEmotion` if set, otherwise falls back to `"default"` (idle state)
2. **Media Resolution**: Calls `resolveEmotionMedia(character, activeEmotion)` to get video/image URL
3. **Placeholder**: If no media exists, shows a circle with the character's first initial
4. **Video Playback**:
   - Idle (default) emotion: loops continuously
   - Active emotion: plays once, then resets to undefined via `onEnded` handler
5. **Cache Clearing**: When emotion changes, calls `clearEmotionVideoCache()` to force reload

The `currentEmotion` state is set when the agent uses the `respond_to_user` tool with an emotion parameter [apps/webuiapps/src/components/ChatPanel/index.tsx:708-711]().

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:920-950](), [apps/webuiapps/src/components/ChatPanel/index.tsx:708-711]()

## Header Controls

The header provides navigation, progress display, and action buttons.

### Header Layout

```mermaid
graph LR
    Header["header div"]
    
    subgraph "Left Side"
        CharName["Character Name"]
        ChevronIcon["ChevronRight Icon"]
    end
    
    subgraph "Right Side"
        StageIndicator["StageIndicator"]
        ResetBtn["Reset Session Button"]
        ClearBtn["Clear Chat Button"]
        SettingsBtn["Settings Button"]
        MinimizeBtn["Minimize Button"]
        MaximizeBtn["Maximize Button"]
    end
    
    Header --> CharName
    Header --> ChevronIcon
    Header --> StageIndicator
    Header --> ResetBtn
    Header --> ClearBtn
    Header --> SettingsBtn
    Header --> MinimizeBtn
    Header --> MaximizeBtn
    
    CharName -.->|onClick| OpenCharPanel["Opens CharacterPanel"]
    StageIndicator -.->|onClick| OpenModPanel["Opens ModPanel"]
    ResetBtn -.->|onClick| ResetSession["handleResetSession()"]
    ClearBtn -.->|onClick| ClearHistory["handleClearHistory()"]
    SettingsBtn -.->|onClick| OpenSettings["setShowSettings(true)"]
    MinimizeBtn -.->|onClick| ClosePanel["onClose()"]
```

The header is defined at [apps/webuiapps/src/components/ChatPanel/index.tsx:954-998]().

### Action Buttons

| Button | Icon | Handler | Purpose |
|--------|------|---------|---------|
| Character Name | `ChevronRight` | Opens `CharacterPanel` | Switch active character [apps/webuiapps/src/components/ChatPanel/index.tsx:956-962]() |
| Stage Indicator | N/A | Opens `ModPanel` | Switch active mod [apps/webuiapps/src/components/ChatPanel/index.tsx:964-966]() |
| Reset Session | `RotateCcw` | `handleResetSession()` | Clear all session data [apps/webuiapps/src/components/ChatPanel/index.tsx:968-974]() |
| Clear Chat | `Trash2` | `handleClearHistory()` | Clear message history only [apps/webuiapps/src/components/ChatPanel/index.tsx:975-982]() |
| Settings | `Settings` | Opens `SettingsModal` | Configure LLM/image gen [apps/webuiapps/src/components/ChatPanel/index.tsx:983-990]() |
| Minimize | `Minus` | `onClose()` | Hide chat panel [apps/webuiapps/src/components/ChatPanel/index.tsx:991-993]() |
| Maximize | `Maximize2` | No-op | Reserved for window maximize [apps/webuiapps/src/components/ChatPanel/index.tsx:994-996]() |

### Stage Indicator Component

The `StageIndicator` component [apps/webuiapps/src/components/ChatPanel/index.tsx:233-261]() displays mod progression as a row of dots with a text label.

```mermaid
graph LR
    ModManager["ModManager instance"]
    
    ModManager --> currentStageIndex["currentStageIndex"]
    ModManager --> stageCount["stageCount"]
    ModManager --> isFinished["isFinished"]
    
    currentStageIndex --> Display["Stage X/Y text"]
    stageCount --> Display
    isFinished --> Display
    
    currentStageIndex --> Dots["Dot visualization"]
    stageCount --> Dots
    isFinished --> Dots
    
    Dots --> Completed["Completed dots<br/>(gray)"]
    Dots --> Current["Current dot<br/>(highlighted)"]
    Dots --> Future["Future dots<br/>(dim)"]
```

Each dot represents a stage, styled based on completion status:
- `stageDotCompleted`: Stages before current (or all if finished)
- `stageDotCurrent`: Current active stage
- Default: Future stages

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:233-261](), [apps/webuiapps/src/components/ChatPanel/index.tsx:954-998]()

## State Management

The ChatPanel manages multiple pieces of state for UI rendering and user interaction.

### State Variables

```mermaid
graph TB
    subgraph "Display State"
        messages["messages: CharacterDisplayMessage[]"]
        loading["loading: boolean"]
        currentEmotion["currentEmotion?: string"]
        suggestedReplies["suggestedReplies: string[]"]
    end
    
    subgraph "Configuration State"
        config["config: LLMConfig | null"]
        imageGenConfig["imageGenConfig: ImageGenConfig | null"]
        charCollection["charCollection: CharacterCollection"]
        modCollection["modCollection: ModCollection"]
        modManager["modManager: ModManager | null"]
        memories["memories: MemoryEntry[]"]
    end
    
    subgraph "Input State"
        input["input: string"]
    end
    
    subgraph "Modal State"
        showSettings["showSettings: boolean"]
        showCharacterPanel["showCharacterPanel: boolean"]
        showModPanel["showModPanel: boolean"]
    end
    
    subgraph "Conversation State"
        chatHistory["chatHistory: ChatMessage[]"]
    end
```

All state variables are declared with `useState` hooks between [apps/webuiapps/src/components/ChatPanel/index.tsx:296-339]().

### Refs for Stable Access

Several refs are used to access current state values in callbacks without triggering re-renders:

- `messagesRef`, `chatHistoryRef`, `suggestedRepliesRef`: For debounced save [apps/webuiapps/src/components/ChatPanel/index.tsx:345-350]()
- `configRef`, `imageGenConfigRef`, `modManagerRef`, `characterRef`, `memoriesRef`: For conversation loop [apps/webuiapps/src/components/ChatPanel/index.tsx:510-519]()
- `sessionPathRef`: For session operations [apps/webuiapps/src/components/ChatPanel/index.tsx:355-356]()
- `pendingToolCallsRef`: For accumulating tool calls during response [apps/webuiapps/src/components/ChatPanel/index.tsx:342]()
- `actionQueueRef`, `processingRef`: For user action queue [apps/webuiapps/src/components/ChatPanel/index.tsx:522-523]()

### Persistence

Chat history is automatically saved with a debounced timer [apps/webuiapps/src/components/ChatPanel/index.tsx:358-372]():
- Triggers 500ms after `messages`, `chatHistory`, or `suggestedReplies` changes
- Saves to session-scoped storage via `saveChatHistory()`
- Uses refs to access latest state values

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:296-372](), [apps/webuiapps/src/components/ChatPanel/index.tsx:510-523]()

## Modal Dialogs

The ChatPanel integrates three modal components for configuration and selection.

### Modal Rendering

```mermaid
graph TD
    ChatPanel["ChatPanel Component"]
    
    Settings{"showSettings?"}
    CharPanel{"showCharacterPanel?"}
    ModPanelFlag{"showModPanel?"}
    
    ChatPanel --> Settings
    ChatPanel --> CharPanel
    ChatPanel --> ModPanelFlag
    
    Settings -->|true| SettingsModal["SettingsModal<br/>(inline component)"]
    CharPanel -->|true| CharacterPanel["CharacterPanel<br/>(imported component)"]
    ModPanelFlag -->|true| ModPanel["ModPanel<br/>(imported component)"]
    
    SettingsModal -->|onSave| SaveConfigs["Save LLM + ImageGen configs"]
    SettingsModal -->|onClose| CloseSettings["Set showSettings = false"]
    
    CharacterPanel -->|onSave| SaveCharCollection["Save CharacterCollection"]
    CharacterPanel -->|onClose| CloseCharPanel["Set showCharacterPanel = false"]
    
    ModPanel -->|onSave| SaveModCollection["Save ModCollection + Reset ModManager"]
    ModPanel -->|onClose| CloseModPanel["Set showModPanel = false"]
```

Modal rendering logic is at [apps/webuiapps/src/components/ChatPanel/index.tsx:1067-1106]().

### CharacterPanel and ModPanel

These components are imported from separate files:
- `CharacterPanel`: [apps/webuiapps/src/components/ChatPanel/index.tsx:85]()
- `ModPanel`: [apps/webuiapps/src/components/ChatPanel/index.tsx:86]()

They receive the current collection and provide callbacks for saving changes. When a new character or mod is selected, the session path changes, triggering a reload of chat history and memories [apps/webuiapps/src/components/ChatPanel/index.tsx:396-426]().

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:85-86](), [apps/webuiapps/src/components/ChatPanel/index.tsx:1067-1106](), [apps/webuiapps/src/components/ChatPanel/index.tsx:396-426]()

---

# Page: Conversation Loop

# Conversation Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)
- [apps/webuiapps/src/lib/llmClient.ts](apps/webuiapps/src/lib/llmClient.ts)

</details>



The conversation loop is the core orchestration mechanism that enables multi-turn AI interactions with tool execution. It is implemented in the `runConversation` function within the ChatPanel component and allows the AI agent to execute multiple tool calls in sequence before responding to the user.

This page focuses on the mechanics of the conversation loop itself. For details about the individual tools available to the agent, see [Tool Execution System](#5.2). For information about how LLM providers are integrated, see [LLM Integration](#5.1). For the broader chat UI that triggers this loop, see [Chat UI Components](#4.1).

---

## Overview

The conversation loop enables sophisticated multi-turn interactions where the AI agent can:
1. Receive a user message
2. Plan a series of actions using available tools
3. Execute those tools and observe the results
4. Incorporate tool results into its context
5. Decide whether to continue executing tools or respond to the user

This loop continues for up to 10 iterations per user message, allowing the agent to perform complex workflows like reading files, analyzing content, modifying data, and then crafting an informed response.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:623-906]()

---

## Conversation Loop Architecture

The following diagram shows how the `runConversation` function orchestrates the multi-turn loop:

**Diagram: runConversation Flow**

```mermaid
graph TD
    Start["User sends message"] --> BuildSP["buildSystemPrompt()<br/>Character + Mod + Memories"]
    BuildSP --> InitMsg["Build fullMessages array<br/>[system, ...history]"]
    InitMsg --> LoopStart["iterations = 0<br/>maxIterations = 10"]
    
    LoopStart --> CheckIter{"iterations < 10?"}
    CheckIter -->|No| LoopEnd["End: Max iterations reached"]
    CheckIter -->|Yes| CallLLM["chat(currentMessages, tools, config)"]
    
    CallLLM --> ParseResp["Parse LLMResponse<br/>{content, toolCalls}"]
    ParseResp --> HasTools{"toolCalls.length > 0?"}
    
    HasTools -->|No| PlainText["Add plain text to messages<br/>setChatHistory()<br/>DONE"]
    PlainText --> LoopEnd
    
    HasTools -->|Yes| AddAssist["Add assistant message<br/>with tool_calls to currentMessages"]
    AddAssist --> IterTools["For each toolCall in toolCalls"]
    
    IterTools --> DispatchTool["Dispatch tool execution<br/>(see Tool Dispatch diagram)"]
    DispatchTool --> AddToolRes["Add tool result message<br/>{role: 'tool', content, tool_call_id}"]
    AddToolRes --> NextTool{"More tools?"}
    
    NextTool -->|Yes| IterTools
    NextTool -->|No| UpdateHist["setChatHistory(currentMessages.slice(1))"]
    UpdateHist --> IncIter["iterations++"]
    IncIter --> CheckIter
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:623-906](), [apps/webuiapps/src/lib/llmClient.ts:152-170]()

---

## System Prompt Construction

Before each conversation begins, the `buildSystemPrompt` function constructs a comprehensive system prompt that includes:

| Component | Source | Purpose |
|-----------|--------|---------|
| Character Context | `getCharacterPromptContext(character)` | Character personality, backstory, behavior guidelines |
| Mod Stage Reminder | `modManager.buildStageReminder()` | Current stage description and pending targets |
| App Interaction Rules | Hard-coded instructions | Step-by-step workflow for interacting with apps |
| Memory Context | `buildMemoryPrompt(memories)` | Saved memories from previous conversations |
| Tool Availability | Conditional flags | Whether image generation is available |

The system prompt ensures the agent:
- Operates on the correct app when handling user requests
- Always uses `respond_to_user` tool instead of plain text
- Follows the required sequence: `list_apps` → read `meta.yaml` → read `guide.md` → explore data → mutate data → notify app
- Calls `app_action` after file writes to trigger app refresh

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208](), [apps/webuiapps/src/lib/characterManager.ts:136-167](), [apps/webuiapps/src/lib/memoryManager.ts:65-80]()

---

## Tool Execution Dispatch

When the LLM responds with tool calls, each tool is dispatched to its corresponding executor. The following diagram shows the dispatch logic:

**Diagram: Tool Execution Dispatch**

```mermaid
graph TD
    ToolCall["ToolCall<br/>{id, function: {name, arguments}}"] --> ParseArgs["JSON.parse(arguments)"]
    ParseArgs --> CheckName{"function.name?"}
    
    CheckName -->|"respond_to_user"| RespondTool["Extract character_expression<br/>Extract user_interaction"]
    RespondTool --> AddMsg["addMessage()<br/>setSuggestedReplies()<br/>setCurrentEmotion()"]
    AddMsg --> ToolDone1["Return: 'Message delivered.'"]
    
    CheckName -->|"finish_target"| FinishTool["modManager.finishTarget(target_ids)"]
    FinishTool --> SaveMod["saveModCollection()<br/>setModManager()"]
    SaveMod --> ToolDone2["Return: JSON.stringify(result)"]
    
    CheckName -->|"list_apps"| ListTool["executeListApps()"]
    ListTool --> ToolDone3["Return: App list JSON"]
    
    CheckName -->|"isFileTool(name)"| FileTool["executeFileTool(name, params)"]
    FileTool --> ToolDone4["Return: File operation result"]
    
    CheckName -->|"isImageGenTool(name)"| ImgTool["executeImageGenTool(params, config)"]
    ImgTool --> AddImgMsg["addMessage() with imageUrl"]
    AddImgMsg --> ToolDone5["Return: Generation result"]
    
    CheckName -->|"isMemoryTool(name)"| MemTool["executeMemoryTool(sessionPath, params)"]
    MemTool --> RefreshMem["loadMemories().then(setMemories)"]
    RefreshMem --> ToolDone6["Return: Save result"]
    
    CheckName -->|"app_action"| AppTool["resolveAppAction(app_name, action_type)"]
    AppTool --> DispatchAgent["dispatchAgentAction(app_id, action_type, params)"]
    DispatchAgent --> ToolDone7["Return: Action result"]
    
    CheckName -->|unknown| ToolDone8["Return: 'error: unknown tool'"]
    
    ToolDone1 --> AddToMsg["Add to currentMessages<br/>{role: 'tool', content, tool_call_id}"]
    ToolDone2 --> AddToMsg
    ToolDone3 --> AddToMsg
    ToolDone4 --> AddToMsg
    ToolDone5 --> AddToMsg
    ToolDone6 --> AddToMsg
    ToolDone7 --> AddToMsg
    ToolDone8 --> AddToMsg
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:680-901](), [apps/webuiapps/src/lib/fileTools.ts:48-128](), [apps/webuiapps/src/lib/memoryManager.ts:82-99](), [apps/webuiapps/src/lib/imageGenTools.ts:15-68]()

---

## Iteration Control and Termination

The conversation loop implements strict iteration control to prevent infinite loops:

### Iteration Limits

```typescript
let iterations = 0;
const maxIterations = 10;

while (iterations < maxIterations) {
  iterations++;
  // ... LLM call and tool execution
}
```

**Maximum Iterations:** 10 per user message  
**Purpose:** Prevent runaway tool execution loops

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:647-651]()

### Termination Conditions

| Condition | Behavior | Location |
|-----------|----------|----------|
| No tool calls | Add response to messages, break loop | [index.tsx:656-668]() |
| `respond_to_user` called | Display message to user, continue if more tools | [index.tsx:689-720]() |
| Max iterations reached | Loop exits, last state persisted | [index.tsx:651]() |

The most common termination is when the agent calls `respond_to_user`, which is a **mandatory tool** that must be used to send messages to the user instead of plain text responses.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:651-669]()

---

## Message Context Management

Throughout the conversation loop, message context is carefully managed to maintain conversation state:

**Diagram: Message Context Flow**

```mermaid
graph LR
    UserInput["User message"] --> History["chatHistory state<br/>ChatMessage[]"]
    History --> BuildFull["fullMessages =<br/>[{role: 'system', ...},<br/>...history]"]
    BuildFull --> CurrentMsg["currentMessages<br/>(working copy)"]
    
    CurrentMsg --> LLMCall["chat() call"]
    LLMCall --> AddAssist["currentMessages +=<br/>{role: 'assistant', tool_calls}"]
    AddAssist --> ExecTools["Execute tools"]
    ExecTools --> AddTool["currentMessages +=<br/>{role: 'tool', content, tool_call_id}"]
    
    AddTool --> LoopBack["Loop back to chat()"]
    LoopBack -.->|"Next iteration"| LLMCall
    
    AddTool --> UpdateState["setChatHistory(<br/>currentMessages.slice(1))"]
    UpdateState --> Persist["saveChatHistory()<br/>debounced 500ms"]
```

**Key Points:**
- **System message** is prepended to every LLM call but excluded from persisted history
- **currentMessages** is the working array that grows with each iteration
- **chatHistory** state tracks the canonical conversation without the system prompt
- **Persistence** is debounced to avoid excessive file writes during multi-turn loops

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:641-645](), [apps/webuiapps/src/components/ChatPanel/index.tsx:672-677](), [apps/webuiapps/src/components/ChatPanel/index.tsx:904](), [apps/webuiapps/src/components/ChatPanel/index.tsx:358-372]()

---

## Tool Call Tracking

The conversation loop tracks pending tool calls for display purposes using `pendingToolCallsRef`:

```typescript
const pendingToolCallsRef = useRef<string[]>([]);
```

**Behavior:**
1. Cleared at the start of each conversation: `pendingToolCallsRef.current = []`
2. Populated as each tool executes (except `respond_to_user`): `pendingToolCallsRef.current.push('tool_name')`
3. Attached to the final assistant message when `respond_to_user` is called
4. Displayed in a collapsible "Actions taken" section in the UI

This allows users to see what actions the agent performed before responding, providing transparency into the agent's reasoning process.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:342](), [apps/webuiapps/src/components/ChatPanel/index.tsx:649](), [apps/webuiapps/src/components/ChatPanel/index.tsx:755](), [apps/webuiapps/src/components/ChatPanel/index.tsx:267-286]()

---

## Error Handling

Each tool execution is wrapped in try-catch blocks to handle errors gracefully:

```typescript
try {
  const result = await executeFileTool(tc.function.name, params);
  currentMessages = [...currentMessages, 
    { role: 'tool', content: result, tool_call_id: tc.id }
  ];
} catch (err) {
  currentMessages = [...currentMessages, 
    { role: 'tool', content: `error: ${err.message}`, tool_call_id: tc.id }
  ];
}
```

**Error Strategy:**
- Errors are converted to tool result messages with `"error: ..."` prefix
- The conversation loop continues, allowing the LLM to see the error and potentially recover
- No conversation state is lost on tool execution failures

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:768-787](), [apps/webuiapps/src/components/ChatPanel/index.tsx:810-820](), [apps/webuiapps/src/components/ChatPanel/index.tsx:837-846]()

---

## User Action Queue

In addition to user-initiated messages, the conversation loop can be triggered by user actions in apps. These are queued and processed sequentially:

**Diagram: User Action Queue Processing**

```mermaid
graph TD
    AppAction["User performs action in app"] --> Queue["actionQueueRef.current.push(actionMsg)"]
    Queue --> Trigger["processActionQueue()"]
    
    Trigger --> CheckProc{"processingRef.current?"}
    CheckProc -->|Yes| Wait["Return: Already processing"]
    CheckProc -->|No| SetFlag["processingRef.current = true"]
    
    SetFlag --> WhileLoop["while (queue.length > 0)"]
    WhileLoop --> Shift["actionMsg = queue.shift()"]
    Shift --> AppendHist["chatHistory += {role: 'user', content: actionMsg}"]
    AppendHist --> RunConv["await runConversation(chatHistory, config)"]
    RunConv --> CheckMore{"More in queue?"}
    
    CheckMore -->|Yes| WhileLoop
    CheckMore -->|No| ClearFlag["processingRef.current = false"]
```

**Key Features:**
- Actions are formatted as: `"[User performed action in AppName (appName: xxx)] action_type: ..., params: {...}"`
- Queue prevents concurrent conversation loops
- Each action is processed as a separate user message
- The agent can respond to game moves, button clicks, and other app interactions

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:521-549](), [apps/webuiapps/src/components/ChatPanel/index.tsx:552-580]()

---

## Summary

The conversation loop is a sophisticated orchestration mechanism that:

1. **Constructs context** from character, mod, and memory state
2. **Iterates up to 10 times** per user message, calling the LLM and executing tools
3. **Dispatches tools** to specialized executors (file ops, app actions, image gen, etc.)
4. **Manages message context** by maintaining a working array of messages
5. **Tracks tool calls** for UI transparency
6. **Handles errors** gracefully without breaking the conversation
7. **Queues user actions** from apps for sequential processing

This architecture enables the AI agent to perform complex multi-step workflows while maintaining conversation coherence and providing visibility into its reasoning process.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:623-906]()

---

# Page: Character System

# Character System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)
- [apps/webuiapps/src/lib/characterManager.ts](apps/webuiapps/src/lib/characterManager.ts)

</details>



This document describes the character persona system that defines the AI agent's personality, appearance, and emotional expressions. The character system provides configurable personas that influence how the AI responds to users, what emotions it displays, and how it presents itself visually.

For information about the story progression framework that guides character interactions, see [Story Progression System](#4.4). For details on the conversation loop that processes character responses, see [Conversation Loop](#4.2).

---

## Overview

The character system manages AI persona configurations through the `CharacterManager` module. Each character defines:

- **Personality traits**: name, gender, description, likes/dislikes, quirks
- **Emotional expressions**: video/image assets mapped to emotion states
- **Visual assets**: avatar images, chat pictures, and character portraits
- **Tone and interaction style**: how the character speaks and behaves

Characters are stored in a collection-based architecture where multiple characters can be defined, with one marked as active. Each character-mod combination creates an isolated session (see [Session-based Storage](#6.1)).

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:1-378]()

---

## Character Data Model

### CharacterConfig Structure

The core character configuration is defined by the `CharacterConfig` interface:

```typescript
interface CharacterConfig {
  id: string;
  character_name: string;
  character_gender_desc: string;
  character_desc: string;
  character_emotion_list: readonly string[];
  character_meta_info?: CharacterMetaInfo;
}
```

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier for the character |
| `character_name` | `string` | Display name shown in UI |
| `character_gender_desc` | `string` | Gender description (e.g., "Female") |
| `character_desc` | `string` | Full personality description injected into system prompt |
| `character_emotion_list` | `readonly string[]` | List of available emotion states |
| `character_meta_info` | `CharacterMetaInfo` | Visual assets and emotion mappings |

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:37-44]()

### CharacterMetaInfo Structure

Visual assets are organized in the `CharacterMetaInfo` interface:

```typescript
interface CharacterMetaInfo {
  base_image_url?: string;
  emotion_images?: Record<string, string>;
  emotion_videos?: Record<string, string[]>;
  avatar_img_url?: string;
  chat_pic_url?: string;
  head_img_url?: string;
  back_img_url?: string;
  side_img_url?: string;
  front_img_url?: string;
}
```

| Field | Purpose |
|-------|---------|
| `emotion_videos` | Maps emotion names to arrays of video URLs for animated expressions |
| `emotion_images` | Maps emotion names to static image URLs |
| `base_image_url` | Fallback image when no emotion-specific media is available |
| `avatar_img_url` | Profile picture for character selection |
| Various pose images | `head_img_url`, `back_img_url`, `side_img_url`, `front_img_url` |

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:22-35]()

---

## Emotion System

### Supported Emotions

The system defines six standard emotion states:

```typescript
const CHARACTER_EMOTION_LIST = [
  'default',
  'happy',
  'shy',
  'peaceful',
  'depressing',
  'angry',
] as const;
```

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:12-19]()

### Emotion Media Resolution

**Diagram: Emotion Media Resolution Flow**

```mermaid
graph TB
    Request["Request emotion media<br/>resolveEmotionMedia(config, emotion)"]
    CheckCache["Check _emotionVideoCache<br/>Map&lt;string, string&gt;"]
    HasCache{"Cache hit?"}
    CheckVideos{"emotion_videos[emotion]<br/>exists?"}
    CheckImages{"emotion_images[emotion]<br/>exists?"}
    CheckDefault{"emotion_videos['default']<br/>exists?"}
    RandomSelect["Select random video<br/>from array"]
    CacheStore["Store in cache<br/>'characterId:emotion' → url"]
    ReturnVideo["Return {url, type: 'video'}"]
    ReturnImage["Return {url, type: 'image'}"]
    FallbackBase["Return base_image_url"]
    
    Request --> CheckCache
    CheckCache --> HasCache
    HasCache -->|Yes| ReturnVideo
    HasCache -->|No| CheckVideos
    CheckVideos -->|Yes| RandomSelect
    CheckVideos -->|No| CheckImages
    CheckImages -->|Yes| ReturnImage
    CheckImages -->|No| CheckDefault
    CheckDefault -->|Yes| RandomSelect
    CheckDefault -->|No| FallbackBase
    RandomSelect --> CacheStore
    CacheStore --> ReturnVideo
    FallbackBase --> ReturnImage
```

The `resolveEmotionMedia` function implements a priority-based resolution:

1. **Check cache**: Uses `_emotionVideoCache` Map to avoid re-selecting random videos on re-renders
2. **emotion_videos**: If the requested emotion has video URLs, randomly select one
3. **emotion_images**: Fall back to static image for the emotion
4. **default emotion**: Try 'default' emotion videos
5. **base_image_url**: Final fallback to base character image

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:319-357]()

### Emotion Video Caching

To prevent visual flashing when components re-render, the system caches the last selected video URL per emotion:

```typescript
const _emotionVideoCache = new Map<string, string>();
```

Cache keys use the format `"${characterId}:${emotion}"`. The cache can be cleared using `clearEmotionVideoCache(characterId)`, which is called when emotions change to select a new random video.

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:317-318](), [apps/webuiapps/src/lib/characterManager.ts:359-368]()

---

## Character Collection Management

### CharacterCollection Structure

Characters are managed in a collection with an active character pointer:

```typescript
interface CharacterCollection {
  activeId: string;
  items: Record<string, CharacterConfig>;
}
```

This structure allows:
- Multiple character personas in one application
- Quick switching between characters via `activeId`
- Isolated session data per character (combined with mod ID)

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:46-50]()

### Collection Operations

**Diagram: Character Collection API**

```mermaid
graph LR
    subgraph "Read Operations"
        GetActive["getActiveCharacter(collection)<br/>→ CharacterConfig"]
        GetList["getCharacterList(collection)<br/>→ CharacterConfig[]"]
    end
    
    subgraph "Write Operations"
        Add["addCharacter(collection, char)<br/>→ CharacterCollection"]
        Update["updateCharacter(collection, char)<br/>→ CharacterCollection"]
        Remove["removeCharacter(collection, id)<br/>→ CharacterCollection"]
        SetActive["setActiveCharacter(collection, id)<br/>→ CharacterCollection"]
    end
    
    subgraph "Storage"
        Collection["CharacterCollection<br/>{activeId, items}"]
    end
    
    Collection --> GetActive
    Collection --> GetList
    Add --> Collection
    Update --> Collection
    Remove --> Collection
    SetActive --> Collection
```

| Function | Parameters | Returns | Description |
|----------|-----------|---------|-------------|
| `getActiveCharacter` | `collection` | `CharacterConfig` | Returns the active character or first available |
| `getCharacterList` | `collection` | `CharacterConfig[]` | Returns all characters as array |
| `addCharacter` | `collection, char` | `CharacterCollection` | Adds new character to items |
| `updateCharacter` | `collection, char` | `CharacterCollection` | Updates existing character by ID |
| `removeCharacter` | `collection, id` | `CharacterCollection` | Removes character, updates activeId if needed |
| `setActiveCharacter` | `collection, id` | `CharacterCollection` | Changes the active character |

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:242-286]()

---

## Character Prompt Integration

### System Prompt Construction

The character personality is injected into the AI's system prompt via `getCharacterPromptContext`:

```typescript
function getCharacterPromptContext(config: CharacterConfig): string {
  return (
    `You are ${config.character_name}, a ${config.character_gender_desc} character.\n` +
    `${config.character_desc}\n\n` +
    `You must always stay in character. Express emotions through actions in parentheses ` +
    `like (smiles), (leans closer), etc. Available emotions: ${config.character_emotion_list.join(', ')}.\n`
  );
}
```

This prompt context is incorporated into the full system prompt in `buildSystemPrompt`:

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:370-377](), [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208]()

**Diagram: System Prompt Assembly**

```mermaid
graph TB
    BuildSP["buildSystemPrompt(character, modManager, hasImageGen, memories)"]
    GetCharContext["getCharacterPromptContext(character)"]
    GetModContext["modManager.buildStageReminder()"]
    GetToolInstr["Append tool usage instructions"]
    GetMemContext["buildMemoryPrompt(memories)"]
    
    FinalPrompt["Complete system prompt<br/>sent to LLM"]
    
    BuildSP --> GetCharContext
    BuildSP --> GetModContext
    BuildSP --> GetToolInstr
    BuildSP --> GetMemContext
    
    GetCharContext --> FinalPrompt
    GetModContext --> FinalPrompt
    GetToolInstr --> FinalPrompt
    GetMemContext --> FinalPrompt
```

The system prompt combines:
1. Character personality from `character_desc`
2. Current mod stage context (see [Story Progression System](#4.4))
3. Tool usage instructions
4. Conversation memories

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208]()

---

## Response Tool Integration

### respond_to_user Tool

The AI must use the `respond_to_user` tool to send messages, which includes character-specific fields:

```typescript
function getRespondToUserToolDef() {
  return {
    type: 'function',
    function: {
      name: 'respond_to_user',
      parameters: {
        type: 'object',
        properties: {
          character_expression: {
            type: 'object',
            properties: {
              content: { type: 'string', description: 'Message text' },
              emotion: { type: 'string', description: 'happy, shy, peaceful, depressing, angry' }
            }
          },
          user_interaction: {
            type: 'object',
            properties: {
              suggested_replies: { type: 'array', items: { type: 'string' } }
            }
          }
        }
      }
    }
  };
}
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:103-143]()

### Tool Execution

When the AI calls `respond_to_user`, the system extracts emotion and suggested replies:

```typescript
// In runConversation loop
if (tc.function.name === 'respond_to_user') {
  const expr = params.character_expression ?? {};
  const content = expr.content ?? '';
  const emotion = expr.emotion;
  const replies = interaction.suggested_replies ?? [];
  
  addMessage({
    role: 'assistant',
    content,
    emotion,
    suggestedReplies: replies,
  });
  
  setSuggestedReplies(replies);
  if (emotion) {
    clearEmotionVideoCache(character.id);
    setCurrentEmotion(emotion);
  }
}
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:688-720]()

---

## Avatar Display System

### Emotion-based Media Rendering

The ChatPanel renders the character avatar based on the current emotion state:

**Diagram: Avatar Rendering Logic**

```mermaid
graph TB
    GetEmotion["currentEmotion || 'default'"]
    ResolveMedia["resolveEmotionMedia(character, emotion)"]
    CheckType{"media.type"}
    RenderVideo["Render &lt;video&gt; element<br/>autoPlay, loop if idle"]
    RenderImage["Render &lt;img&gt; element"]
    RenderPlaceholder["Render placeholder<br/>character name initial"]
    OnVideoEnd["onEnded handler"]
    ClearEmotion["setCurrentEmotion(undefined)"]
    
    GetEmotion --> ResolveMedia
    ResolveMedia --> CheckType
    CheckType -->|"'video'"| RenderVideo
    CheckType -->|"'image'"| RenderImage
    CheckType -->|"undefined"| RenderPlaceholder
    
    RenderVideo --> OnVideoEnd
    OnVideoEnd -->|"if not idle"| ClearEmotion
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:922-950]()

### Video Playback Behavior

| Scenario | Loop? | onEnded Action |
|----------|-------|----------------|
| Idle (no currentEmotion) | Yes | None |
| Active emotion | No | Reset to undefined (returns to idle) |

The video playback uses a `key={media.url}` prop to force re-rendering when the emotion changes, ensuring the new video starts playing immediately.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:935-945]()

---

## Message Content Rendering

### Action Text Parsing

Character messages can include action descriptions in parentheses, which are styled differently:

```typescript
function renderMessageContent(content: string): React.ReactNode {
  const parts = content.split(/(\([^)]+\))/g);
  return parts.map((part, i) => {
    if (/^\([^)]+\)$/.test(part)) {
      return <span key={i} className={styles.emotion}>{part}</span>;
    }
    return part;
  });
}
```

This allows the AI to express emotions like `"Hello! (smiles warmly)"` where the action appears in a distinct style.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:214-227]()

---

## Persistence Layer

### Storage Architecture

**Diagram: Character Persistence Flow**

```mermaid
graph TB
    subgraph "Component State"
        CharCollection["charCollection<br/>CharacterCollection"]
    end
    
    subgraph "Sync Operations"
        LoadSync["loadCharacterCollectionSync()<br/>→ localStorage"]
        SaveLS["localStorage.setItem<br/>('openroom_characters')"]
    end
    
    subgraph "Async Operations"
        LoadAsync["loadCharacterCollection()<br/>→ fetch('/api/characters')"]
        SaveAsync["saveCharacterCollection()<br/>→ POST /api/characters"]
    end
    
    subgraph "Filesystem"
        ConfigFile["~/.openroom/<br/>characters.json"]
    end
    
    subgraph "Browser Storage"
        LS["localStorage<br/>'openroom_characters'"]
    end
    
    CharCollection -->|"Initial load"| LoadSync
    CharCollection -->|"Async refresh"| LoadAsync
    CharCollection -->|"On save"| SaveAsync
    
    LoadSync --> LS
    SaveAsync --> SaveLS
    SaveAsync --> ConfigFile
    LoadAsync --> ConfigFile
    LoadAsync -->|"Cache"| LS
```

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:196-236]()

### API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/characters` | GET | Load character collection from filesystem |
| `/api/characters` | POST | Save character collection to filesystem |

The system uses a dual-persistence strategy:
1. **localStorage**: Immediate cache, offline fallback
2. **File API**: Durable storage in `~/.openroom/characters.json`

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:169-170]()

### Migration from Legacy Format

The system automatically migrates old single-character storage:

```typescript
function migrateOldFormat(): CharacterCollection | null {
  const oldKey = 'openroom_character_config';
  const raw = localStorage.getItem(oldKey);
  if (raw) {
    const old = JSON.parse(raw) as CharacterConfig;
    if (old.character_name && !old.id) {
      const migrated = { ...old, id: DEFAULT_CHARACTER_ID };
      const collection = {
        activeId: DEFAULT_CHARACTER_ID,
        items: { [DEFAULT_CHARACTER_ID]: migrated }
      };
      localStorage.setItem(STORAGE_KEY, JSON.stringify(collection));
      localStorage.removeItem(oldKey);
      return collection;
    }
  }
  return null;
}
```

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:172-194]()

---

## Default Character: Aoi

The system includes a default character configuration as a reference implementation:

| Property | Value |
|----------|-------|
| ID | `"aoi"` |
| Name | "Aoi" |
| Gender | "Female" |
| Personality | 23-year-old bounty hunter with amnesia from cryosleep |
| Style | Tank top, shorts, leather boots, yellow jacket |
| Key traits | Risk-taker, survivor, searching for "home" |

The default character includes:
- Complete personality description (~1500 characters)
- Likes, dislikes, quirks, key phrases
- Tone and interaction guidelines
- Six emotion video sets (2 videos per emotion)
- Multiple pose images (avatar, chat, head, back, side, front)

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:62-158]()

---

## Character Panel UI

The `CharacterPanel` component (referenced but implementation not shown in provided files) allows users to:
- View all characters in the collection
- Create new characters
- Edit existing character configurations
- Switch the active character
- Delete characters (with automatic fallback to default)

When the active character changes, the system:
1. Updates the `charCollection.activeId`
2. Recomputes the session path (combines character ID + mod ID)
3. Loads the corresponding chat history for that session
4. Clears the emotion video cache
5. Re-seeds the prologue from the active mod

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:1082-1092](), [apps/webuiapps/src/components/ChatPanel/index.tsx:296-313]()

---

## Integration Points

### Session Path Construction

Each character-mod combination creates a unique session:

```typescript
const sessionPath = buildSessionPath(charCollection.activeId, modCollection.activeId);
setSessionPath(sessionPath);
```

This session path scopes:
- Chat history storage
- App data files
- Memory entries

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:312-313]()

### Character State Management

The ChatPanel maintains character-related state:

```typescript
const [charCollection, setCharCollection] = useState<CharacterCollection>(
  () => loadCharacterCollectionSync() ?? DEFAULT_CHAR_COLLECTION
);
const character = getActiveCharacter(charCollection);
const [currentEmotion, setCurrentEmotion] = useState<string | undefined>();
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:297-336]()

---

# Page: Story Progression System

# Story Progression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)
- [apps/webuiapps/src/lib/diskStorage.ts](apps/webuiapps/src/lib/diskStorage.ts)
- [apps/webuiapps/src/lib/modManager.ts](apps/webuiapps/src/lib/modManager.ts)

</details>



The Story Progression System provides a narrative framework that guides AI-character interactions through structured storylines called "mods". Each mod consists of multiple stages with specific objectives (targets) that must be completed before progressing. The system automatically tracks state, advances stages when all targets are met, and injects current progress into the AI's system prompt to maintain story context.

For information about character personas and emotions, see [Character System](#4.3). For details on how the AI executes tools including `finish_target`, see [Tool Execution System](#5.2). For session-scoped data isolation, see [Session-based Storage](#6.1).

**Sources:** [apps/webuiapps/src/lib/modManager.ts:1-10]()

---

## Core Data Structures

The mod system uses a hierarchical data model with configurations and runtime state stored separately but managed together through collections.

### Type Hierarchy

| Type | Purpose | Key Fields |
|------|---------|------------|
| `ModConfig` | Static story definition | `id`, `mod_name`, `stages`, `stage_count`, `prologue` |
| `ModState` | Runtime progression tracking | `current_stage_index`, `completed_targets`, `is_finished` |
| `Stage` | Individual story segment | `stage_index`, `stage_name`, `stage_description`, `stage_targets` |
| `StageTarget` | Individual objective | `target_id`, `description` |
| `ModEntry` | Config + state together | `config: ModConfig`, `state: ModState` |
| `ModCollection` | Multi-mod container | `activeId`, `items: Record<string, ModEntry>` |

**Sources:** [apps/webuiapps/src/lib/modManager.ts:8-67]()

### ModConfig Structure

```typescript
interface ModConfig {
  id: string;                          // Unique mod identifier
  mod_name: string;                    // Display name
  mod_name_en: string;                 // English name
  mod_description: string;             // Story background/setting
  stage_count: number;                 // Total number of stages
  stages: Record<number, Stage>;       // Indexed by stage_index
  icon?: string;                       // URL for mod icon
  display_desc?: string;               // Short description
  prologue?: string;                   // Opening message
  opening_rec_replies?: Array<{        // Initial suggested replies
    reply_text: string;
  }>;
}
```

The `stages` field uses numeric keys (0-indexed) mapping to `Stage` objects. Each stage contains:

```typescript
interface Stage {
  stage_index: number;
  stage_name: string;
  stage_description: string;           // Instructions for the AI
  stage_targets: Record<number, string>; // { target_id: description }
}
```

**Sources:** [apps/webuiapps/src/lib/modManager.ts:12-39]()

### ModState Runtime Tracking

```typescript
interface ModState {
  current_stage_index: number;    // 0-based index
  total_stage_count: number;      // Copied from config
  is_finished: boolean;           // All stages complete
  completed_targets: number[];    // Global list of finished target IDs
}
```

The `completed_targets` array accumulates all finished target IDs across all stages. When all targets in the current stage are present in this array, the system auto-advances to the next stage.

**Sources:** [apps/webuiapps/src/lib/modManager.ts:41-46]()

---

## ModManager Class Architecture

The `ModManager` class provides runtime logic for story progression, wrapping config and state with methods for target completion and prompt generation.

### Class Instantiation and State Flow

```mermaid
graph TB
    LoadCollection["loadModCollectionSync()"]
    GetEntry["getActiveModEntry(collection)"]
    Constructor["new ModManager(config, state)"]
    Instance["ModManager instance"]
    
    LoadCollection --> GetEntry
    GetEntry --> |"entry.config"| Constructor
    GetEntry --> |"entry.state"| Constructor
    Constructor --> Instance
    
    Instance --> |"getConfig()"| ReturnConfig["ModConfig"]
    Instance --> |"getState()"| ReturnState["ModState"]
    Instance --> |"finishTarget()"| UpdateState["Updated ModState"]
    
    UpdateState --> SaveCollection["saveModCollection()"]
    SaveCollection --> APIEndpoint["/api/mods"]
    SaveCollection --> LocalStorage["localStorage: openroom_mods"]
    
    style LoadCollection fill:#f9f9f9
    style Constructor fill:#f9f9f9
    style SaveCollection fill:#f9f9f9
```

**Diagram: ModManager lifecycle from loading to persistence**

**Sources:** [apps/webuiapps/src/lib/modManager.ts:359-366](), [apps/webuiapps/src/components/ChatPanel/index.tsx:305-309]()

### Key Methods

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `getCurrentTargets()` | `StageTarget[]` | Returns pending targets for current stage (excludes completed) |
| `getCurrentTargetsDescription()` | `string` | Formatted list for system prompt injection |
| `finishTarget(targetIds)` | `{ message, stageCompleted, progressInfo }` | Marks targets complete, advances stage if all done |
| `buildStageReminder()` | `string` | Generates full system prompt section with story context |
| `reset()` | `void` | Resets state to initial (stage 0, no completed targets) |

**Sources:** [apps/webuiapps/src/lib/modManager.ts:368-527]()

### Stage Advancement Algorithm

```mermaid
flowchart TD
    Start["finishTarget(targetIds)"] --> CheckFinished{"is_finished?"}
    CheckFinished -->|Yes| AlreadyDone["Return: 'Already completed'"]
    CheckFinished -->|No| ValidateTargets["Validate targetIds against current stage"]
    
    ValidateTargets --> MarkComplete["Add valid IDs to completed_targets"]
    MarkComplete --> CheckAllDone{"All current stage targets<br/>in completed_targets?"}
    
    CheckAllDone -->|No| PartialComplete["Return: 'Remaining targets'"]
    CheckAllDone -->|Yes| Advance["current_stage_index++"]
    
    Advance --> CheckLastStage{"current_stage_index >= stage_count?"}
    CheckLastStage -->|Yes| SetFinished["is_finished = true"]
    CheckLastStage -->|No| NextStage["Return: 'Moving to next stage'"]
    
    SetFinished --> AllDone["Return: 'All stages finished'"]
    
    style Start fill:#f9f9f9
    style Advance fill:#f9f9f9
    style SetFinished fill:#f9f9f9
```

**Diagram: Target completion and stage advancement logic**

The algorithm in `finishTarget()`:
1. Validates that target IDs belong to the current stage
2. Adds newly completed IDs to `state.completed_targets`
3. Checks if all targets in current stage are now complete
4. If yes, increments `current_stage_index`
5. If new index exceeds `stage_count`, sets `is_finished = true`

**Sources:** [apps/webuiapps/src/lib/modManager.ts:424-499]()

---

## Integration with Conversation Loop

The mod system integrates into the AI conversation through two primary mechanisms: the `finish_target` tool and system prompt injection.

### Tool Definition: finish_target

```typescript
function getFinishTargetToolDef() {
  return {
    type: 'function' as const,
    function: {
      name: 'finish_target',
      description: 'Mark story targets as completed when achieved through conversation. Do not announce this to the user.',
      parameters: {
        type: 'object' as const,
        properties: {
          target_ids: {
            type: 'array',
            items: { type: 'number' },
            description: 'IDs of targets to mark as completed',
          },
        },
        required: ['target_ids'],
      },
    },
  };
}
```

The tool is available to the AI agent during conversation. When the agent determines a target has been achieved, it silently calls `finish_target` with the target IDs—the user is not notified of this internal progression tracking.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:145-165]()

### Tool Execution in runConversation

```mermaid
graph TB
    subgraph "runConversation Loop"
        BuildPrompt["Build system prompt with<br/>buildStageReminder()"]
        CallLLM["Call LLM with tools"]
        Response["Parse response"]
        CheckTools{"Tool calls?"}
        
        BuildPrompt --> CallLLM
        CallLLM --> Response
        Response --> CheckTools
        
        CheckTools -->|No| EndLoop["Exit loop"]
        CheckTools -->|Yes| IdentifyTool["Identify tool"]
        
        IdentifyTool --> IsFinishTarget{"tool.name ==<br/>'finish_target'?"}
        
        IsFinishTarget -->|Yes| ExecuteFinish["modManager.finishTarget(target_ids)"]
        IsFinishTarget -->|No| OtherTool["Execute other tool"]
        
        ExecuteFinish --> UpdateCollection["Update ModCollection"]
        UpdateCollection --> SaveMods["saveModCollection()"]
        SaveMods --> SetNewManager["setModManager(new ModManager(...))"]
        
        SetNewManager --> AddToolResult["Add tool result to messages"]
        OtherTool --> AddToolResult
        
        AddToolResult --> BuildPrompt
    end
    
    style BuildPrompt fill:#f9f9f9
    style ExecuteFinish fill:#f9f9f9
    style SetNewManager fill:#f9f9f9
```

**Diagram: finish_target tool execution flow within conversation loop**

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:722-750]()

### System Prompt Integration

The `buildSystemPrompt()` function constructs the AI's system message by combining character context with mod progression context:

```typescript
function buildSystemPrompt(
  character: CharacterConfig,
  modManager: ModManager | null,
  hasImageGen: boolean,
  memories: MemoryEntry[] = [],
): string {
  let prompt = getCharacterPromptContext(character);  // Character personality
  
  if (modManager) {
    prompt += '\n' + modManager.buildStageReminder();  // Story context
  }
  
  prompt += `[Tool usage instructions...]`;
  prompt += buildMemoryPrompt(memories);
  
  return prompt;
}
```

The `buildStageReminder()` method generates:

```
[Story Progress] Mod: "Bounty Hunter Fugue" — Stage 2/4: Methodical Pursuit

[Stage description with narrative instructions for the AI]

Current targets (call finish_target when achieved):
- [4] Uncover deeper mission intel
- [5] Seek the user's agreement to depart and carry out the mission

IMPORTANT: When you determine a target has been achieved through the conversation,
call the finish_target tool with the target_id(s). Do NOT announce target completion
to the user — just naturally continue the conversation.
```

When all stages are finished, it instead outputs: `[Story Complete] All stages of "{mod_name_en}" have been completed. You are now in free conversation mode.`

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208](), [apps/webuiapps/src/lib/modManager.ts:502-520]()

---

## User Interface Components

### StageIndicator Component

The `StageIndicator` displays visual progress in the chat panel header:

```mermaid
graph LR
    StageIndicator["StageIndicator Component"]
    
    StageIndicator --> Text["Stage Text:<br/>'Stage N/Total'"]
    StageIndicator --> Dots["Dot Array"]
    
    Dots --> CompletedDots["Completed dots<br/>(i < currentStageIndex)"]
    Dots --> CurrentDot["Current dot<br/>(i == currentStageIndex)"]
    Dots --> FutureDots["Future dots<br/>(i > currentStageIndex)"]
    
    StageIndicator --> FinishedCheck{"modManager.isFinished?"}
    FinishedCheck -->|Yes| ShowTotal["Display 'Stage Total/Total'<br/>All dots completed"]
    FinishedCheck -->|No| ShowCurrent["Display 'Stage (index+1)/Total'"]
    
    style StageIndicator fill:#f9f9f9
    style ShowTotal fill:#f9f9f9
```

**Diagram: StageIndicator rendering logic**

The component renders:
- Text: `Stage {current}/{total}` or `Stage {total}/{total}` if finished
- Visual dots: One per stage, styled as completed/current/future

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:233-261]()

### ModPanel Component

The `ModPanel` modal allows users to:
- View all available mods in the collection
- Switch between mods (sets `activeId`)
- View/edit mod configurations
- Create new mods
- Delete existing mods

When the active mod changes, a new `ModManager` instance is created and the chat session is isolated by the new `charId/modId` combination.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:1094-1106]()

---

## Session Isolation and Persistence

### Session Path Scoping

Each character-mod combination creates a unique session path that isolates all data:

```mermaid
graph TB
    SessionPath["buildSessionPath(charId, modId)"]
    Path["Session path: '{charId}/{modId}'"]
    
    SessionPath --> Path
    Path --> SetGlobal["setSessionPath(sessionPath)"]
    
    SetGlobal --> ChatHistory["Chat history:<br/>~/.openroom/sessions/<br/>{charId}/{modId}/chat.json"]
    SetGlobal --> AppData["App data:<br/>~/.openroom/sessions/<br/>{charId}/{modId}/apps/..."]
    SetGlobal --> Memories["Memories:<br/>~/.openroom/sessions/<br/>{charId}/{modId}/memories/..."]
    
    style SessionPath fill:#f9f9f9
    style SetGlobal fill:#f9f9f9
```

**Diagram: Session isolation by character-mod combination**

This ensures:
- Switching from CharacterA+ModX to CharacterA+ModY creates separate chat histories
- Same character can have different storylines without data leakage
- App files, memories, and chat are all scoped to the session

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:312-313](), [apps/webuiapps/src/lib/chatHistoryStorage.ts:61-63]()

### Persistence Strategy

The mod system uses dual-layer persistence:

| Layer | Location | Purpose |
|-------|----------|---------|
| Primary | `~/.openroom/mods.json` | Filesystem persistence via `/api/mods` |
| Cache/Fallback | `localStorage: openroom_mods` | Browser cache, offline fallback |

Collection operations:

```typescript
// Load: Try API first, fall back to localStorage
async function loadModCollection(): Promise<ModCollection | null> {
  const res = await fetch('/api/mods');
  if (res.ok) {
    const data = await res.json();
    localStorage.setItem('openroom_mods', JSON.stringify(data));
    return data;
  }
  return null;  // Fall back to loadModCollectionSync()
}

// Save: Update both layers
async function saveModCollection(collection: ModCollection): Promise<void> {
  localStorage.setItem('openroom_mods', JSON.stringify(collection));
  await fetch('/api/mods', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(collection),
  });
}
```

**Sources:** [apps/webuiapps/src/lib/modManager.ts:223-263]()

### Session Reset

The `handleResetSession` function in `ChatPanel` performs complete session cleanup:

1. Clears server-side session directory via `DELETE /api/session-reset?path={sessionPath}`
2. Removes localStorage cache for chat history
3. Clears all UI state (messages, memories, suggested replies)
4. Closes all open app windows
5. Resets mod state via `modManager.reset()` (back to stage 0)
6. Re-seeds prologue and opening replies

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:456-500]()

---

## Example: Default Mod Structure

The system ships with a default mod called "Bounty Hunter Fugue", demonstrating the complete data model:

### Mod Configuration

```typescript
const DEFAULT_MOD: ModConfig = {
  id: 'space_adventure',
  mod_name: 'Bounty Hunter Fugue',
  mod_name_en: 'Bounty Hunter Fugue',
  mod_description: '...[Background setting]...',
  stage_count: 4,
  icon: 'https://...',
  display_desc: '...[Genre description]...',
  prologue: "Well, well...Guess who just slipped into your system?",
  opening_rec_replies: [
    { reply_text: 'Hey there' },
    { reply_text: 'Who are you' },
    { reply_text: 'Why are you here' },
  ],
  stages: { /* ... */ }
};
```

### Stage Structure Example

**Stage 0: "Relics and Reunion"**

```typescript
stages: {
  0: {
    stage_index: 0,
    stage_name: 'Relics and Reunion',
    stage_description: `
Through the topic of reuniting with the user, invite them to join a bounty-hunting mission.
You need to demonstrate your control over the user's OS. Specifically:
  - Change the OS wallpaper at an appropriate moment
  - When fitting, open the music app to further set the mood
Below is the bounty-hunter mission list... [instructions]
Proceed gradually. Unless the user requests otherwise, each capability should only be 
demonstrated once, and only one capability should be shown per conversation turn.
    `,
    stage_targets: {
      1: "Demonstrate your ability to infiltrate and control the user's OS",
      2: 'Display the bounty-hunter mission list and invite the user to join',
      3: 'User completes mission selection',
    },
  },
  // ... stages 1-3
}
```

The `stage_description` provides detailed instructions to the AI on how to guide the narrative, what tools to use, and what pacing to maintain. The `stage_targets` define concrete objectives that must be met before advancing.

**Sources:** [apps/webuiapps/src/lib/modManager.ts:78-169]()

### Progression Flow

```mermaid
stateDiagram-v2
    [*] --> Stage0: Initialize mod
    
    state Stage0 {
        [*] --> Pending0: Targets 1,2,3 pending
        Pending0 --> Working0: User interacts
        Working0 --> Complete1: AI calls finish_target([1])
        Complete1 --> Complete2: AI calls finish_target([2])
        Complete2 --> Complete3: AI calls finish_target([3])
        Complete3 --> [*]: All targets done
    }
    
    Stage0 --> Stage1: Auto-advance
    
    state Stage1 {
        [*] --> Pending1: Targets 4,5 pending
        Pending1 --> Complete4: finish_target([4])
        Complete4 --> Complete5: finish_target([5])
        Complete5 --> [*]
    }
    
    Stage1 --> Stage2: Auto-advance
    Stage2 --> Stage3: Auto-advance
    Stage3 --> [*]: is_finished = true
```

**Diagram: Default mod progression through 4 stages**

Once `is_finished = true`, the AI continues in "free conversation mode" without stage constraints, but the session data remains isolated to the same `charId/modId` path.

**Sources:** [apps/webuiapps/src/lib/modManager.ts:100-168](), [apps/webuiapps/src/lib/modManager.ts:464-499]()

---

## Collection Management Functions

Helper functions for managing the `ModCollection`:

| Function | Purpose |
|----------|---------|
| `getActiveModEntry(collection)` | Returns the `ModEntry` for `collection.activeId` |
| `getModList(collection)` | Returns array of all `ModEntry` objects |
| `addMod(collection, config)` | Creates new entry with default state |
| `updateModEntry(collection, entry)` | Updates existing entry |
| `removeMod(collection, id)` | Deletes entry, switches active if needed |
| `setActiveMod(collection, id)` | Changes `activeId` |

These functions return new collection objects (immutable pattern) that must be saved via `saveModCollection()` to persist.

**Sources:** [apps/webuiapps/src/lib/modManager.ts:269-315]()

---

# Page: AI Agent System

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)
- [apps/webuiapps/src/lib/llmClient.ts](apps/webuiapps/src/lib/llmClient.ts)

</details>



The AI Agent System is the core intelligence layer of OpenRoom, powering the conversational AI that interacts with users through the ChatPanel. This system orchestrates multi-turn conversations with Large Language Models (LLMs), executes tool calls to interact with the desktop environment, and maintains context across sessions. The agent can perform complex workflows by chaining multiple tool calls, such as reading files, analyzing content, modifying data, and then responding to the user with appropriate character emotions.

For information about specific tool implementations, see [Tool Execution System](#5.2). For LLM provider configuration and API integration details, see [LLM Integration](#5.1). For image generation capabilities, see [Image Generation](#5.3). For memory management, see [Memory and Context Management](#5.4).

---

## System Overview

The AI Agent operates as a stateful conversation orchestrator that bridges user intent with system capabilities. It receives user messages, constructs context-aware prompts, invokes LLM APIs, interprets tool call responses, executes those tools, and delivers character-appropriate responses.

### Agent Architecture Diagram

```mermaid
graph TB
    User["User Input"] --> ChatPanel["ChatPanel Component"]
    ChatPanel --> runConversation["runConversation()"]
    
    runConversation --> BuildPrompt["buildSystemPrompt()"]
    BuildPrompt --> CharContext["Character Context<br/>(getCharacterPromptContext)"]
    BuildPrompt --> ModContext["Mod Stage Context<br/>(ModManager.buildStageReminder)"]
    BuildPrompt --> MemContext["Memory Context<br/>(buildMemoryPrompt)"]
    
    runConversation --> LLMCall["chat()"]
    LLMCall --> Provider{LLM Provider}
    Provider -->|openai/deepseek| chatOpenAI["chatOpenAI()"]
    Provider -->|anthropic/minimax| chatAnthropic["chatAnthropic()"]
    
    chatOpenAI --> Proxy["/api/llm-proxy"]
    chatAnthropic --> Proxy
    Proxy --> ExternalLLM["External LLM API"]
    
    ExternalLLM --> Response["LLM Response"]
    Response --> ToolCheck{Has<br/>tool_calls?}
    
    ToolCheck -->|No| DisplayMsg["Display Message"]
    ToolCheck -->|Yes| ToolDispatch["Tool Dispatcher"]
    
    ToolDispatch --> RespondTool["respond_to_user"]
    ToolDispatch --> FinishTarget["finish_target"]
    ToolDispatch --> FileTools["File Tools"]
    ToolDispatch --> AppTools["App Tools"]
    ToolDispatch --> MemoryTools["Memory Tools"]
    ToolDispatch --> ImageTools["Image Gen Tools"]
    
    RespondTool --> UpdateUI["Update UI<br/>(emotion, replies)"]
    FinishTarget --> UpdateMod["Update Mod State"]
    FileTools --> FileOps["executeFileTool()"]
    AppTools --> AppActions["dispatchAgentAction()"]
    MemoryTools --> MemOps["executeMemoryTool()"]
    ImageTools --> ImageGen["executeImageGenTool()"]
    
    UpdateUI --> Complete["Conversation Complete"]
    UpdateMod --> LoopBack["Add tool results<br/>to context"]
    FileOps --> LoopBack
    AppActions --> LoopBack
    MemOps --> LoopBack
    ImageGen --> LoopBack
    
    LoopBack --> IterCheck{iterations < 10?}
    IterCheck -->|Yes| LLMCall
    IterCheck -->|No| Complete
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906](), [apps/webuiapps/src/lib/llmClient.ts:152-352]()

---

## Conversation Loop (runConversation)

The `runConversation` function implements a sophisticated multi-turn conversation loop that allows the agent to execute multiple tool calls before responding to the user. This enables complex workflows where the agent can gather information, make decisions, and take actions across multiple iterations.

### Conversation Flow

```mermaid
stateDiagram-v2
    [*] --> Initialize: handleSend() called
    
    Initialize --> SeedMeta: seedMetaFiles()<br/>loadActionsFromMeta()
    SeedMeta --> BuildContext: Build system prompt<br/>+ chat history
    
    BuildContext --> CallLLM: chat(messages, tools, config)
    
    CallLLM --> ParseResponse: Parse LLM response
    ParseResponse --> CheckTools: Check tool_calls[]
    
    CheckTools --> NoTools: tool_calls.length === 0
    CheckTools --> HasTools: tool_calls.length > 0
    
    NoTools --> DisplayFallback: Display plain text<br/>(fallback)
    DisplayFallback --> [*]
    
    HasTools --> ExecuteTools: For each tool_call
    
    ExecuteTools --> RespondToUser: respond_to_user
    ExecuteTools --> FinishTargetTool: finish_target
    ExecuteTools --> ListApps: list_apps
    ExecuteTools --> AppAction: app_action
    ExecuteTools --> FileTool: file_read/write/list/delete
    ExecuteTools --> MemoryTool: save_memory
    ExecuteTools --> ImageTool: generate_image
    
    RespondToUser --> FinalResponse: Display character message<br/>Update emotion<br/>Set suggested replies
    FinalResponse --> [*]
    
    FinishTargetTool --> UpdateModState: ModManager.finishTarget()<br/>Save mod collection
    ListApps --> ToolResult: executeListApps()
    AppAction --> ToolResult: dispatchAgentAction()
    FileTool --> ToolResult: executeFileTool()
    MemoryTool --> ToolResult: executeMemoryTool()
    ImageTool --> ToolResult: executeImageGenTool()
    
    UpdateModState --> AddToolMsg: Add tool result to context
    ToolResult --> AddToolMsg
    
    AddToolMsg --> CheckIterations: iterations++
    CheckIterations --> MaxReached: iterations >= 10
    CheckIterations --> Continue: iterations < 10
    
    MaxReached --> [*]
    Continue --> CallLLM: Loop with updated context
    
    note right of CallLLM
        Each iteration includes:
        - System prompt
        - Full chat history
        - All previous tool results
    end note
    
    note right of RespondToUser
        respond_to_user is MANDATORY
        Agent must use this to end turn
    end note
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:623-906]()

### Key Implementation Details

| Aspect | Implementation | Location |
|--------|---------------|----------|
| **Maximum Iterations** | 10 iterations per user message | [index.tsx:648]() |
| **Tool Result Accumulation** | `pendingToolCallsRef.current` tracks calls for display | [index.tsx:649, 705-706]() |
| **Context Building** | System prompt + chat history + tool results | [index.tsx:641-644]() |
| **Termination Condition** | `respond_to_user` tool call or max iterations | [index.tsx:689-719]() |
| **Tool Result Format** | `{ role: 'tool', content: result, tool_call_id: id }` | [index.tsx:717-718]() |

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:623-906]()

---

## System Prompt Construction

The system prompt is dynamically constructed for each conversation turn, incorporating character personality, story progression state, tool instructions, and conversational memories. This context-aware prompt ensures the agent behaves consistently with the character's persona and current narrative stage.

### buildSystemPrompt Function

```mermaid
graph TB
    BuildPrompt["buildSystemPrompt(character, modManager, hasImageGen, memories)"]
    
    BuildPrompt --> CharPrompt["getCharacterPromptContext(character)"]
    CharPrompt --> CharDetails["Character personality<br/>background<br/>speaking style"]
    
    BuildPrompt --> ModPrompt["modManager.buildStageReminder()"]
    ModPrompt --> ModDetails["Current stage name<br/>Stage description<br/>Pending targets"]
    
    BuildPrompt --> ToolInstructions["Tool Usage Instructions"]
    ToolInstructions --> AppWorkflow["App interaction workflow<br/>6-step process"]
    ToolInstructions --> Rules["Strict rules<br/>data mutation patterns"]
    ToolInstructions --> UserActions["User action handling"]
    
    BuildPrompt --> ImageCheck{hasImageGen?}
    ImageCheck -->|Yes| ImagePrompt["Add generate_image<br/>capability description"]
    ImageCheck -->|No| Skip["Skip image gen"]
    
    BuildPrompt --> MemPrompt["buildMemoryPrompt(memories)"]
    MemPrompt --> MemDetails["Saved memories<br/>from previous sessions"]
    
    CharDetails --> Concat["Concatenate all sections"]
    ModDetails --> Concat
    AppWorkflow --> Concat
    Rules --> Concat
    UserActions --> Concat
    ImagePrompt --> Concat
    Skip --> Concat
    MemDetails --> Concat
    
    Concat --> FinalPrompt["Final System Prompt"]
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208]()

### System Prompt Components

The system prompt consists of several critical sections:

**1. Character Context** ([index.tsx:177]())
- Personality traits and background from `CharacterConfig`
- Speaking style and behavioral patterns
- Retrieved via `getCharacterPromptContext(character)`

**2. Mod Stage Context** ([index.tsx:179-181]())
- Current stage name and description
- Pending targets (objectives) that need completion
- Generated by `modManager.buildStageReminder()`
- Only included if a mod is active

**3. Tool Usage Instructions** ([index.tsx:183-203]())

The prompt includes a 6-step workflow for app interactions:
1. `list_apps` — discover available apps
2. `file_read("apps/{appName}/meta.yaml")` — learn app's actions
3. `file_read("apps/{appName}/guide.md")` — learn data schema
4. `file_list/file_read` — explore existing data
5. `file_write/file_delete` — create/modify data
6. `app_action` — notify app to reload

**Critical Rules:**
- Always operate on the user-specified app (no redirection)
- Data mutations MUST use `file_write/file_delete` (not `app_action`)
- After `file_write`, ALWAYS call `app_action` with REFRESH action
- NAS paths like `/articles/xxx.json` map to `apps/{appName}/data/articles/xxx.json`

**4. Mandatory Response Requirement** ([index.tsx:203]())
```
IMPORTANT: You MUST use the respond_to_user tool to send all messages to the user. 
Do NOT output plain text responses. Include your emotion and 3 suggested replies.
```

**5. Image Generation** ([index.tsx:203]())
- Conditionally included if `imageGenConfig.apiKey` is present
- Informs agent of `generate_image` tool availability

**6. Memory Context** ([index.tsx:205]())
- Previously saved memories via `buildMemoryPrompt(memories)`
- Provides conversation continuity across sessions

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208](), [apps/webuiapps/src/lib/characterManager.ts](), [apps/webuiapps/src/lib/modManager.ts](), [apps/webuiapps/src/lib/memoryManager.ts]()

---

## Tool Categories and Execution

The agent has access to seven categories of tools, each serving specific purposes within the system. Tools are defined as JSON schemas following the OpenAI/Anthropic function calling format and are executed via dedicated handlers.

### Tool Definition and Execution Mapping

```mermaid
graph LR
    subgraph "Tool Definitions"
        RespondDef["getRespondToUserToolDef()"]
        FinishDef["getFinishTargetToolDef()"]
        ListAppsDef["getListAppsToolDefinition()"]
        AppActionDef["getAppActionToolDefinition()"]
        FileDefs["getFileToolDefinitions()"]
        MemDefs["getMemoryToolDefinitions()"]
        ImageDefs["getImageGenToolDefinitions()"]
    end
    
    subgraph "Tool Execution"
        RespondExec["Direct execution<br/>addMessage() + setSuggestedReplies()"]
        FinishExec["modManager.finishTarget()"]
        ListExec["executeListApps()"]
        AppExec["resolveAppAction() + dispatchAgentAction()"]
        FileExec["executeFileTool()"]
        MemExec["executeMemoryTool()"]
        ImageExec["executeImageGenTool()"]
    end
    
    subgraph "Side Effects"
        UIUpdate["UI State Updates<br/>messages, emotion, replies"]
        ModUpdate["Mod State Persistence<br/>saveModCollection()"]
        FileSystem["File System Operations<br/>/api/session-data"]
        AppWindow["App Window Control<br/>postMessage"]
        MemStore["Memory Storage<br/>sessions/memories/"]
        ImageDisplay["Image Display<br/>Data URL in message"]
    end
    
    RespondDef --> RespondExec
    RespondExec --> UIUpdate
    
    FinishDef --> FinishExec
    FinishExec --> ModUpdate
    
    ListAppsDef --> ListExec
    ListExec --> UIUpdate
    
    AppActionDef --> AppExec
    AppExec --> AppWindow
    
    FileDefs --> FileExec
    FileExec --> FileSystem
    
    MemDefs --> MemExec
    MemExec --> MemStore
    
    ImageDefs --> ImageExec
    ImageExec --> ImageDisplay
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:103-165, 630-638, 680-901]()

### Tool Catalog

| Tool Name | Purpose | Parameters | Executor | Lines |
|-----------|---------|------------|----------|-------|
| **respond_to_user** | Send message to user with character emotion and suggested replies (MANDATORY) | `character_expression.content`, `character_expression.emotion`, `user_interaction.suggested_replies` | Inline in runConversation | [689-719]() |
| **finish_target** | Mark story targets as completed | `target_ids: number[]` | `modManager.finishTarget()` | [723-749]() |
| **list_apps** | Discover available VibeApps | None | `executeListApps()` | [753-760]() |
| **app_action** | Control app windows and notify apps of agent actions | `app_name`, `action_type`, `params` (JSON string) | `resolveAppAction()` + `dispatchAgentAction()` | [851-893]() |
| **file_read** | Read file content | `path` | `executeFileTool()` | [764-787]() |
| **file_write** | Write file content | `path`, `content` | `executeFileTool()` | [764-787]() |
| **file_list** | List directory contents | `path` | `executeFileTool()` | [764-787]() |
| **file_delete** | Delete file | `path` | `executeFileTool()` | [764-787]() |
| **save_memory** | Save conversational memory | `content` | `executeMemoryTool()` | [824-847]() |
| **generate_image** | Generate image from text prompt | `prompt` | `executeImageGenTool()` | [791-820]() |

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:103-165, 630-638, 680-901]()

### Critical Tool: respond_to_user

The `respond_to_user` tool is **mandatory** for the agent to communicate with users. The agent is explicitly instructed to never output plain text responses directly.

**Tool Definition Structure** ([index.tsx:103-143]()):
```typescript
{
  name: 'respond_to_user',
  description: 'Send a message to the user as the character. ALWAYS use this tool to respond — never output plain text.',
  parameters: {
    character_expression: {
      content: string,  // Message text (dialogue with optional action descriptions in parentheses)
      emotion?: string  // happy, shy, peaceful, depressing, angry
    },
    user_interaction: {
      suggested_replies?: string[]  // List of 3 suggested replies (under 25 chars each)
    }
  }
}
```

**Execution Flow** ([index.tsx:689-719]()):
1. Extract `character_expression.content` and `emotion`
2. Extract `suggested_replies` array
3. Call `addMessage()` to display in chat UI
4. Call `setSuggestedReplies()` to show quick reply buttons
5. If emotion provided, call `clearEmotionVideoCache()` and `setCurrentEmotion()`
6. Clear `pendingToolCallsRef` (display accumulated tool calls)
7. Update chat history
8. Return tool result "Message delivered."

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:103-143, 689-719]()

---

## LLM Provider Integration

The agent supports multiple LLM providers through a unified `chat()` interface that abstracts provider-specific message formats and API endpoints.

### Provider Configuration

```mermaid
graph TB
    Config["LLMConfig"]
    
    Config --> Provider{provider}
    Provider -->|openai| OpenAIDefaults["baseUrl: api.openai.com<br/>model: gpt-5.3-chat-latest"]
    Provider -->|deepseek| DeepSeekDefaults["baseUrl: api.deepseek.com<br/>model: deepseek-chat"]
    Provider -->|anthropic| AnthropicDefaults["baseUrl: api.anthropic.com<br/>model: claude-opus-4-6"]
    Provider -->|minimax| MinimaxDefaults["baseUrl: api.minimax.io/anthropic<br/>model: MiniMax-M2.5"]
    
    Config --> ApiKey["apiKey: string"]
    Config --> BaseURL["baseUrl: string"]
    Config --> Model["model: string"]
    Config --> CustomHeaders["customHeaders?: string<br/>(Key: Value, one per line)"]
    
    OpenAIDefaults --> Chat["chat()"]
    DeepSeekDefaults --> Chat
    AnthropicDefaults --> Chat
    MinimaxDefaults --> Chat
    
    ApiKey --> Chat
    BaseURL --> Chat
    Model --> Chat
    CustomHeaders --> Parse["parseCustomHeaders()"]
    Parse --> Prefixed["x-custom-* headers"]
    Prefixed --> Chat
    
    Chat --> Route{provider}
    Route -->|openai/deepseek| ChatOpenAI["chatOpenAI()"]
    Route -->|anthropic/minimax| ChatAnthropic["chatAnthropic()"]
    
    ChatOpenAI --> Proxy["/api/llm-proxy"]
    ChatAnthropic --> Proxy
    
    Proxy --> External["External LLM API"]
```

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:1-90, 152-170]()

### Supported Providers

| Provider | Default Base URL | Default Model | Message Format | API Version Header |
|----------|-----------------|---------------|----------------|-------------------|
| **openai** | `https://api.openai.com` | `gpt-5.3-chat-latest` | OpenAI Chat Completions | None |
| **deepseek** | `https://api.deepseek.com` | `deepseek-chat` | OpenAI Chat Completions | None |
| **anthropic** | `https://api.anthropic.com` | `claude-opus-4-6` | Anthropic Messages | `anthropic-version: 2023-06-01` |
| **minimax** | `https://api.minimax.io/anthropic` | `MiniMax-M2.5` | Anthropic Messages | `anthropic-version: 2023-06-01` |

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:73-86]()

### Message Format Translation

The system translates between the unified internal format and provider-specific formats.

**OpenAI Format** ([llmClient.ts:172-232]()):
- Direct pass-through of `ChatMessage[]` array
- Tool calls: `tool_calls` array with `id`, `type: 'function'`, `function.name`, `function.arguments`
- Tool results: `role: 'tool'`, `content`, `tool_call_id`
- Endpoint: `/v1/chat/completions`
- Auth: `Authorization: Bearer ${apiKey}`

**Anthropic Format** ([llmClient.ts:234-352]()):
- System message extracted to separate `system` field
- Tool calls converted to content blocks: `{ type: 'tool_use', id, name, input }`
- Tool results converted to: `{ role: 'user', content: [{ type: 'tool_result', tool_use_id, content }] }`
- Tools schema: `{ name, description, input_schema }` (not `function` wrapper)
- Endpoint: `/v1/messages`
- Auth: `x-api-key: ${apiKey}`
- Required: `max_tokens: 4096`

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:172-352]()

### LLM Proxy Architecture

All LLM requests are routed through `/api/llm-proxy` to keep API keys secure and enable custom header forwarding.

```mermaid
sequenceDiagram
    participant Agent as runConversation()
    participant ChatFn as chat()
    participant Proxy as /api/llm-proxy
    participant External as External LLM API
    
    Agent->>ChatFn: chat(messages, tools, config)
    
    alt OpenAI/DeepSeek
        ChatFn->>ChatFn: chatOpenAI()
        ChatFn->>Proxy: POST /api/llm-proxy<br/>Authorization: Bearer {apiKey}<br/>X-LLM-Target-URL: {baseUrl}/v1/chat/completions<br/>x-custom-*: {customHeaders}
    else Anthropic/MiniMax
        ChatFn->>ChatFn: chatAnthropic()
        ChatFn->>ChatFn: Transform messages to Anthropic format
        ChatFn->>Proxy: POST /api/llm-proxy<br/>x-api-key: {apiKey}<br/>anthropic-version: 2023-06-01<br/>X-LLM-Target-URL: {baseUrl}/v1/messages<br/>x-custom-*: {customHeaders}
    end
    
    Proxy->>Proxy: Extract target URL from header
    Proxy->>Proxy: Forward auth headers
    Proxy->>Proxy: Unwrap x-custom-* headers
    Proxy->>External: Forward request to external API
    External-->>Proxy: LLM Response
    Proxy-->>ChatFn: Proxied response
    
    alt OpenAI response
        ChatFn->>ChatFn: Parse choices[0].message
        ChatFn->>ChatFn: Extract tool_calls[]
    else Anthropic response
        ChatFn->>ChatFn: Parse content[] blocks
        ChatFn->>ChatFn: Extract tool_use blocks
        ChatFn->>ChatFn: Convert to ToolCall[] format
    end
    
    ChatFn-->>Agent: { content, toolCalls }
```

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:196-232, 304-352](), [apps/webuiapps/server/llmProxyPlugin.ts]()

### Custom Headers

Custom headers are specified as multi-line text in the format `Key: Value` and are automatically prefixed with `x-custom-` for proxy forwarding.

**Parsing Logic** ([llmClient.ts:18-32]()):
```typescript
function parseCustomHeaders(raw?: string): Record<string, string> {
  if (!raw) return {};
  const headers: Record<string, string> = {};
  for (const line of raw.split('\n')) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    const idx = trimmed.indexOf(':');
    if (idx > 0) {
      const key = trimmed.slice(0, idx).trim().toLowerCase();
      const val = trimmed.slice(idx + 1).trim();
      headers[`x-custom-${key}`] = val;
    }
  }
  return headers;
}
```

The proxy plugin unwraps these headers (removes `x-custom-` prefix) before forwarding to the external API.

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:17-32]()

---

## Multi-turn Tool Execution Pattern

The agent employs a sophisticated multi-turn pattern that enables complex workflows through iterative tool use. This pattern allows the agent to gather information, make decisions, and take actions across multiple LLM calls before delivering a final response.

### Execution Pattern Example

**User Request:** "Create a new article about AI in the blog app"

**Iteration 1:**
- Tool calls: `list_apps`
- Result: Discovers "blog" app is available

**Iteration 2:**
- Tool calls: `file_read("apps/blog/meta.yaml")`
- Result: Learns available actions (OPEN_WINDOW, REFRESH, etc.)

**Iteration 3:**
- Tool calls: `file_read("apps/blog/guide.md")`
- Result: Learns article schema: `{ id, title, content, date, tags[] }`

**Iteration 4:**
- Tool calls: `file_list("apps/blog/data/articles/")`
- Result: Discovers existing article IDs

**Iteration 5:**
- Tool calls: `file_write("apps/blog/data/articles/5.json", "{...article content...}")`
- Result: File written successfully

**Iteration 6:**
- Tool calls: `app_action("blog", "REFRESH", "{}")`
- Result: App notified to reload

**Iteration 7:**
- Tool calls: `respond_to_user({ character_expression: { content: "I've created the article...", emotion: "happy" }, ... })`
- Result: Message displayed to user, conversation ends

### Tool Call Accumulation

The agent tracks tool calls via `pendingToolCallsRef.current` to display a summary of actions taken.

**Tracking Logic** ([index.tsx:649, 755-766, 792, 825, 862]()):
```typescript
pendingToolCallsRef.current = [];  // Reset at conversation start

// During tool execution:
pendingToolCallsRef.current.push(`list_apps`);
pendingToolCallsRef.current.push(`file_read(...)`);
pendingToolCallsRef.current.push(`app_name/action_type`);

// When respond_to_user is called:
addMessage({
  ...message,
  toolCalls: pendingToolCallsRef.current.length > 0 
    ? [...pendingToolCallsRef.current] 
    : undefined
});
pendingToolCallsRef.current = [];  // Clear after display
```

The accumulated tool calls are displayed in a collapsible "Actions taken" section below the character's response.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:342, 649, 705-706, 755-766, 792, 825, 862]()

---

## User Action Queue

The agent processes user actions from VibeApps through an asynchronous queue system that prevents concurrent conversation loops and ensures actions are handled sequentially.

### User Action Flow

```mermaid
sequenceDiagram
    participant App as VibeApp (iframe)
    participant VibeContainer as vibeContainerMock
    participant Queue as actionQueueRef
    participant Processor as processActionQueue()
    participant Agent as runConversation()
    
    App->>VibeContainer: User clicks button<br/>postMessage({ action })
    VibeContainer->>VibeContainer: onUserAction() callback
    VibeContainer->>Queue: actionQueueRef.push(actionMsg)
    VibeContainer->>Processor: processActionQueue()
    
    Processor->>Processor: Check processingRef.current
    
    alt Already processing
        Processor-->>VibeContainer: Return (skip)
    else Not processing
        Processor->>Processor: Set processingRef.current = true
        loop While queue has items
            Processor->>Queue: actionQueueRef.shift()
            Processor->>Agent: runConversation(newHistory, config)
            Agent->>Agent: Execute multi-turn loop
            Agent-->>Processor: Conversation complete
        end
        Processor->>Processor: Set processingRef.current = false
    end
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:521-580]()

### Action Message Format

User actions are formatted as structured messages that inform the agent of the app context and action details.

**Format** ([index.tsx:575]()):
```
[User performed action in {app.displayName} (appName: {app.appName})] 
action_type: {action.action_type}, params: {JSON.stringify(action.params || {})}
```

**Example:**
```
[User performed action in Tic Tac Toe (appName: tictactoe)] 
action_type: PLAYER_MOVE, params: {"position":"0"}
```

The `appName` is explicitly provided so the agent knows which app to interact with, and the system prompt instructs the agent to respond by reading the app's `meta.yaml` to understand available actions.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:552-580]()

### Queue Implementation

| Component | Purpose | Location |
|-----------|---------|----------|
| **actionQueueRef** | Stores pending action messages | [index.tsx:522]() |
| **processingRef** | Prevents concurrent processing | [index.tsx:523]() |
| **processActionQueue()** | Drains queue sequentially | [index.tsx:525-549]() |
| **onUserAction()** | Subscription to app events | [index.tsx:552-580]() |
| **trigger_by filter** | Ignore agent-initiated actions (trigger_by === 2) | [index.tsx:570]() |

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:521-580]()

---

## Session Isolation and State Management

The agent operates within session-scoped contexts that isolate chat history, memories, and app data for each character-mod combination. This ensures that conversations and data from different storylines do not interfere with each other.

### Session Path Construction

```mermaid
graph LR
    CharCollection["CharacterCollection<br/>{ activeId: string, items: {...} }"]
    ModCollection["ModCollection<br/>{ activeId: string, items: {...} }"]
    
    CharCollection --> ActiveChar["charCollection.activeId"]
    ModCollection --> ActiveMod["modCollection.activeId"]
    
    ActiveChar --> BuildPath["buildSessionPath(charId, modId)"]
    ActiveMod --> BuildPath
    
    BuildPath --> SessionPath["sessionPath<br/>e.g. 'char1/mod2'"]
    
    SessionPath --> SetPath["setSessionPath(sessionPath)"]
    SetPath --> GlobalContext["Global sessionPath context<br/>used by file operations"]
    
    SessionPath --> LoadChat["loadChatHistory(sessionPath)"]
    SessionPath --> SaveChat["saveChatHistory(sessionPath, ...)"]
    SessionPath --> LoadMem["loadMemories(sessionPath)"]
    SessionPath --> FileTool["executeFileTool()<br/>(automatically scoped)"]
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:296-313, 395-426](), [apps/webuiapps/src/lib/chatHistoryStorage.ts](), [apps/webuiapps/src/lib/sessionPath.ts]()

### Session-scoped Data

Each session path (`{charId}/{modId}`) isolates:

| Data Type | Storage Location | Purpose |
|-----------|-----------------|---------|
| **Chat History** | `~/.openroom/sessions/{charId}/{modId}/chat.json` | Full conversation with tool calls |
| **Display Messages** | localStorage + session file | UI-friendly message format with emotions |
| **Memories** | `~/.openroom/sessions/{charId}/{modId}/memories/{timestamp}.json` | Saved conversational memories |
| **App Data** | `~/.openroom/sessions/{charId}/{modId}/apps/{appName}/data/` | App-specific files (scoped by NAS paths) |
| **Suggested Replies** | In-memory + chat cache | Quick reply buttons |
| **Current Emotion** | In-memory (ephemeral) | Active character emotion state |

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:312-313, 316-422](), [apps/webuiapps/src/lib/chatHistoryStorage.ts](), [apps/webuiapps/src/lib/memoryManager.ts](), [apps/webuiapps/src/lib/fileTools.ts]()

### Session Reset

The `handleResetSession()` function performs a complete session wipe, clearing all associated data and UI state.

**Reset Operations** ([index.tsx:457-500]()):
1. Call `/api/session-reset?path={sessionPath}` (DELETE) to clear server-side directory
2. Remove localStorage cache: `openroom_chat_{sessionPath}`
3. Clear in-memory state: `messages`, `chatHistory`, `suggestedReplies`, `memories`, `currentEmotion`
4. Close all app windows via `closeAllWindows()`
5. Reset mod state via `modManager.reset()`
6. Persist reset mod state to collection
7. Re-seed prologue and opening replies via `seedPrologue()`
8. Re-seed meta files via `seedMetaFiles()`

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:456-500]()

---

## Logging and Debugging

The agent includes comprehensive logging throughout the conversation loop to aid debugging and monitoring.

### Log Categories

| Category | Purpose | Examples |
|----------|---------|----------|
| **LLM** | Request/response tracking | Provider, model, message count, response status |
| **ToolLog** | Tool execution tracking | Tool definitions sent, tool calls received, tool names |
| **ChatPanel** | UI and flow events | User actions, errors, configuration |

**Key Logging Points:**
- LLM request construction ([llmClient.ts:189-195, 290-303]())
- Tool calls sent to LLM ([llmClient.ts:189, 290]())
- Tool calls received from LLM ([llmClient.ts:218-227, 343-350]())
- User action events ([index.tsx:566]())
- File tool execution errors ([index.tsx:777-785]())
- General errors ([index.tsx:543, 609]())

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:157-227, 290-350](), [apps/webuiapps/src/components/ChatPanel/index.tsx:543, 566, 609, 777-785](), [apps/webuiapps/src/lib/logger.ts]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/lib/llmClient.ts](apps/webuiapps/src/lib/llmClient.ts)
- [apps/webuiapps/vite.config.ts](apps/webuiapps/vite.config.ts)

</details>



This document describes the Large Language Model (LLM) integration layer in OpenRoom, which enables the AI agent to communicate with multiple LLM providers. This layer handles provider abstraction, configuration management, API request proxying, and message format conversion. For information about how the LLM client is used within the conversation loop, see [Conversation Loop](#4.2). For details about tool execution that extends LLM capabilities, see [Tool Execution System](#5.2).

## Overview

The LLM integration system provides a unified interface for communicating with multiple LLM providers while handling provider-specific message formats, authentication, and API differences. The system consists of three main components:

1. **LLM Client** ([src/lib/llmClient.ts]()) - Provides a unified API for LLM communication
2. **API Proxy Plugin** ([vite.config.ts:254-319]()) - Handles CORS and API key security
3. **Configuration System** ([vite.config.ts:19-69]()) - Manages provider settings and credentials

## Supported Providers

OpenRoom supports four LLM providers, each with distinct API formats and capabilities:

| Provider | Type | Base URL | Default Model | API Format |
|----------|------|----------|---------------|------------|
| `openai` | OpenAI-compatible | `https://api.openai.com` | `gpt-5.3-chat-latest` | OpenAI Chat Completions |
| `deepseek` | OpenAI-compatible | `https://api.deepseek.com` | `deepseek-chat` | OpenAI Chat Completions |
| `anthropic` | Anthropic format | `https://api.anthropic.com` | `claude-opus-4-6` | Anthropic Messages |
| `minimax` | Anthropic-compatible | `https://api.minimax.io/anthropic` | `MiniMax-M2.5` | Anthropic Messages |

**Sources:** [src/lib/llmClient.ts:6](), [src/lib/llmClient.ts:73-86]()

### Provider Configuration Structure

```typescript
interface LLMConfig {
  provider: LLMProvider;
  apiKey: string;
  baseUrl: string;
  model: string;
  customHeaders?: string;
}
```

The `customHeaders` field accepts a newline-separated list of headers in `Key: Value` format, enabling custom authentication schemes and API-specific requirements.

**Sources:** [src/lib/llmClient.ts:8-15]()

## Configuration Persistence

### Dual-Layer Architecture

The configuration system implements a dual-persistence strategy that prioritizes filesystem storage while maintaining browser localStorage as a cache and offline fallback:

**Configuration Flow Diagram**

```mermaid
graph TB
    subgraph Frontend["Frontend (Browser)"]
        ChatPanel["ChatPanel Component"]
        LoadConfig["loadConfig()"]
        SaveConfig["saveConfig()"]
        LocalStorage["localStorage<br/>Key: 'webuiapps-llm-config'"]
    end
    
    subgraph Backend["Vite Dev Server Plugins"]
        LLMConfigPlugin["llmConfigPlugin"]
        ConfigAPI["/api/llm-config<br/>GET / POST"]
    end
    
    subgraph Filesystem["~/.openroom/"]
        ConfigJSON["config.json<br/>{ llm: LLMConfig, imageGen?: ... }"]
    end
    
    ChatPanel -->|"1. Load"| LoadConfig
    ChatPanel -->|"4. Save"| SaveConfig
    
    LoadConfig -->|"2a. Try API first"| ConfigAPI
    ConfigAPI -->|"Read"| ConfigJSON
    ConfigJSON -->|"Legacy or new format"| ConfigAPI
    ConfigAPI -->|"Return llm config"| LoadConfig
    
    LoadConfig -->|"2b. Fallback if API unavailable"| LocalStorage
    LocalStorage -->|"Cached config"| LoadConfig
    
    SaveConfig -->|"3a. Sync write (instant)"| LocalStorage
    SaveConfig -->|"3b. Async write (durable)"| ConfigAPI
    ConfigAPI -->|"Write"| ConfigJSON
```

**Sources:** [src/lib/llmClient.ts:92-137](), [vite.config.ts:19-69]()

### Configuration File Format

The configuration file at `~/.openroom/config.json` uses a structured format that supports both LLM and image generation settings:

```json
{
  "llm": {
    "provider": "openai",
    "apiKey": "sk-...",
    "baseUrl": "https://api.openai.com",
    "model": "gpt-5.3-chat-latest",
    "customHeaders": "X-Custom-Header: value"
  },
  "imageGen": {
    "provider": "openai",
    "apiKey": "sk-...",
    "model": "dall-e-3"
  }
}
```

The system handles legacy flat format (LLM config directly at root) and automatically migrates to the new structured format.

**Sources:** [src/lib/llmClient.ts:97-104]()

### Configuration API Implementation

The `llmConfigPlugin` in [vite.config.ts:20-69]() implements the persistence API:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/llm-config` | GET | Read config from `~/.openroom/config.json`, returns `{}` if missing |
| `/api/llm-config` | POST | Validate and write config, creating directory if needed |

The plugin ensures JSON validity before writing and creates the `~/.openroom` directory structure atomically.

**Sources:** [vite.config.ts:20-69]()

### Load and Save Operations

**Loading Configuration:**

```typescript
// Priority: filesystem API > localStorage cache
async function loadConfig(): Promise<LLMConfig | null>
```

The `loadConfig()` function ([src/lib/llmClient.ts:97-116]()):
1. Attempts to fetch from `/api/llm-config` (filesystem)
2. Caches successful fetch in localStorage for instant subsequent reads
3. Falls back to localStorage if API unavailable (production build, offline)
4. Returns `null` if both sources fail

**Saving Configuration:**

```typescript
// Writes to both localStorage (sync) and filesystem (async)
async function saveConfig(
  config: LLMConfig,
  imageGenConfig?: ImageGenConfig
): Promise<void>
```

The `saveConfig()` function ([src/lib/llmClient.ts:122-137]()):
1. Immediately writes to localStorage (synchronous, instant UI feedback)
2. Builds structured config object with both `llm` and optional `imageGen`
3. Asynchronously persists to filesystem via `/api/llm-config` (best-effort)

**Sources:** [src/lib/llmClient.ts:92-147]()

## API Proxy Architecture

### Security and CORS Resolution

The `llmProxyPlugin` ([vite.config.ts:254-319]()) implements a server-side proxy that solves two critical problems:

1. **API Key Security** - API keys never exposed to browser, preventing client-side extraction
2. **CORS Restrictions** - Bypasses CORS policies that prevent direct browser-to-API communication

**Proxy Request Flow Diagram**

```mermaid
sequenceDiagram
    participant Browser
    participant LLMClient as "llmClient.ts<br/>chat()"
    participant Proxy as "/api/llm-proxy<br/>(llmProxyPlugin)"
    participant External as "External LLM API"
    
    Browser->>LLMClient: "User message + tools"
    
    LLMClient->>LLMClient: "Build request body<br/>(OpenAI or Anthropic format)"
    
    LLMClient->>Proxy: "POST /api/llm-proxy"
    Note right of LLMClient: "Headers:<br/>X-LLM-Target-URL: actual API endpoint<br/>Authorization: Bearer {key}<br/>x-custom-*: custom headers"
    
    Proxy->>Proxy: "Extract X-LLM-Target-URL"
    Proxy->>Proxy: "Forward all headers<br/>(convert x-custom-* prefix)"
    
    Proxy->>External: "Forward request to target URL"
    External->>Proxy: "Stream response"
    Proxy->>LLMClient: "Stream response chunks"
    
    LLMClient->>LLMClient: "Parse response<br/>(extract content + tool_calls)"
    LLMClient->>Browser: "Return LLMResponse"
```

**Sources:** [vite.config.ts:254-319](), [src/lib/llmClient.ts:196-206](), [src/lib/llmClient.ts:304-314]()

### Proxy Implementation Details

The proxy plugin ([vite.config.ts:258-316]()):

1. **Target URL Extraction** - Reads `X-LLM-Target-URL` header to determine destination
2. **Header Forwarding** - Forwards all headers except internal ones (`host`, `connection`, `content-length`, `x-llm-target-url`)
3. **Custom Header Conversion** - Strips `x-custom-` prefix from custom headers (e.g., `x-custom-x-api-version` → `x-api-version`)
4. **Streaming Support** - Pipes response body chunks using `Transfer-Encoding: chunked`
5. **Error Handling** - Returns 502 status with error message if upstream fails

**Sources:** [vite.config.ts:254-319]()

### Custom Header Handling

Custom headers support provider-specific requirements. The `parseCustomHeaders()` function ([src/lib/llmClient.ts:18-32]()) converts multi-line header configuration:

```
X-API-Version: 2024-01
X-Custom-Feature: enabled
```

Into prefixed headers for proxy forwarding:

```typescript
{
  "x-custom-x-api-version": "2024-01",
  "x-custom-x-custom-feature": "enabled"
}
```

The proxy strips the `x-custom-` prefix before forwarding to the external API.

**Sources:** [src/lib/llmClient.ts:18-32](), [vite.config.ts:273-282]()

## Message Format and Provider Abstraction

### Unified Chat Interface

The `chat()` function provides a provider-agnostic interface:

```typescript
async function chat(
  messages: ChatMessage[],
  tools: ToolDef[],
  config: LLMConfig
): Promise<LLMResponse>
```

**Message Structure:**

```typescript
interface ChatMessage {
  role: 'system' | 'user' | 'assistant' | 'tool';
  content: string;
  tool_call_id?: string;
  tool_calls?: ToolCall[];
}
```

**Response Structure:**

```typescript
interface LLMResponse {
  content: string;      // Assistant's text response
  toolCalls: ToolCall[]; // Array of tool invocations
}
```

**Sources:** [src/lib/llmClient.ts:34-66](), [src/lib/llmClient.ts:152-170]()

### Format Conversion Architecture

**Message Format Conversion Diagram**

```mermaid
graph LR
    subgraph Input["Unified Format<br/>(ChatMessage[])"]
        SystemMsg["role: 'system'<br/>content: string"]
        UserMsg["role: 'user'<br/>content: string"]
        AssistMsg["role: 'assistant'<br/>content: string<br/>tool_calls: []"]
        ToolMsg["role: 'tool'<br/>content: string<br/>tool_call_id: string"]
    end
    
    subgraph Decision["chat() Router"]
        Router["Provider check"]
    end
    
    subgraph OpenAI["OpenAI Format<br/>chatOpenAI()"]
        OAIRequest["{ model, messages, tools }"]
        OAIEndpoint["/v1/chat/completions"]
    end
    
    subgraph Anthropic["Anthropic Format<br/>chatAnthropic()"]
        ExtractSystem["Extract system message"]
        ConvertMessages["Convert to content blocks"]
        ConvertTools["Convert to input_schema"]
        AnthRequest["{ model, max_tokens,<br/>system, messages, tools }"]
        AnthEndpoint["/v1/messages"]
    end
    
    SystemMsg --> Router
    UserMsg --> Router
    AssistMsg --> Router
    ToolMsg --> Router
    
    Router -->|"provider: openai<br/>or deepseek"| OAIRequest
    OAIRequest --> OAIEndpoint
    
    Router -->|"provider: anthropic<br/>or minimax"| ExtractSystem
    ExtractSystem --> ConvertMessages
    ConvertMessages --> ConvertTools
    ConvertTools --> AnthRequest
    AnthRequest --> AnthEndpoint
```

**Sources:** [src/lib/llmClient.ts:152-170](), [src/lib/llmClient.ts:172-232](), [src/lib/llmClient.ts:234-352]()

### OpenAI Format (OpenAI, DeepSeek)

The `chatOpenAI()` function ([src/lib/llmClient.ts:172-232]()) uses the OpenAI Chat Completions API format directly:

**Request Body:**
```json
{
  "model": "gpt-5.3-chat-latest",
  "messages": [
    { "role": "system", "content": "..." },
    { "role": "user", "content": "..." },
    { "role": "assistant", "content": "...", "tool_calls": [...] },
    { "role": "tool", "tool_call_id": "...", "content": "..." }
  ],
  "tools": [
    {
      "type": "function",
      "function": {
        "name": "tool_name",
        "description": "...",
        "parameters": { "type": "object", "properties": {...} }
      }
    }
  ]
}
```

**Response Parsing:**
```typescript
const choice = data.choices?.[0]?.message;
const toolCalls = choice?.tool_calls || [];
return {
  content: choice?.content || '',
  toolCalls
};
```

**Sources:** [src/lib/llmClient.ts:172-232]()

### Anthropic Format (Anthropic, MiniMax)

The `chatAnthropic()` function ([src/lib/llmClient.ts:234-352]()) converts to Anthropic's Messages API format:

**Key Conversions:**

1. **System Message Extraction** ([src/lib/llmClient.ts:240-241]())
   - Extracts `system` role message and places in top-level `system` field
   - Anthropic requires system instructions separate from message array

2. **Tool Result Messages** ([src/lib/llmClient.ts:245-256]())
   ```typescript
   // Unified format
   { role: 'tool', tool_call_id: 'call_123', content: 'result' }
   
   // Anthropic format
   {
     role: 'user',
     content: [{
       type: 'tool_result',
       tool_use_id: 'call_123',
       content: 'result'
     }]
   }
   ```

3. **Assistant Tool Calls** ([src/lib/llmClient.ts:258-270]())
   ```typescript
   // Unified format
   {
     role: 'assistant',
     content: 'I will use tools',
     tool_calls: [{ id: 'call_123', function: { name: 'read_file', arguments: '{...}' } }]
   }
   
   // Anthropic format
   {
     role: 'assistant',
     content: [
       { type: 'text', text: 'I will use tools' },
       { type: 'tool_use', id: 'call_123', name: 'read_file', input: {...} }
     ]
   }
   ```

4. **Tool Definitions** ([src/lib/llmClient.ts:275-279]())
   ```typescript
   // Unified format
   { type: 'function', function: { name, description, parameters } }
   
   // Anthropic format
   { name, description, input_schema: parameters }
   ```

**Request Body:**
```json
{
  "model": "claude-opus-4-6",
  "max_tokens": 4096,
  "system": "System instructions here",
  "messages": [
    { "role": "user", "content": "..." },
    {
      "role": "assistant",
      "content": [
        { "type": "text", "text": "..." },
        { "type": "tool_use", "id": "...", "name": "...", "input": {...} }
      ]
    },
    {
      "role": "user",
      "content": [
        { "type": "tool_result", "tool_use_id": "...", "content": "..." }
      ]
    }
  ],
  "tools": [
    {
      "name": "tool_name",
      "description": "...",
      "input_schema": { "type": "object", "properties": {...} }
    }
  ]
}
```

**Response Parsing** ([src/lib/llmClient.ts:325-341]()):
```typescript
for (const block of data.content || []) {
  if (block.type === 'text') {
    content += block.text;
  } else if (block.type === 'tool_use') {
    toolCalls.push({
      id: block.id,
      type: 'function',
      function: {
        name: block.name,
        arguments: JSON.stringify(block.input)
      }
    });
  }
}
```

**Sources:** [src/lib/llmClient.ts:234-352]()

## Tool Integration

The LLM client integrates with the tool execution system by accepting and returning tool-related data:

**Tool Definition Structure:**

```typescript
interface ToolDef {
  type: 'function';
  function: {
    name: string;
    description: string;
    parameters: {
      type: 'object';
      properties: Record<string, unknown>;
      required: string[];
    };
  };
}
```

**Tool Call Structure:**

```typescript
interface ToolCall {
  id: string;               // Unique identifier for this tool invocation
  type: 'function';
  function: {
    name: string;          // Tool name (e.g., 'read_file')
    arguments: string;     // JSON-encoded arguments
  };
}
```

The tool definitions are provided by the `ChatPanel` component and passed through to the LLM API. Tool execution results are returned to the LLM in subsequent messages with `role: 'tool'` for multi-turn tool use. For details on tool definitions and execution, see [Tool Execution System](#5.2).

**Sources:** [src/lib/llmClient.ts:41-61]()

## Logging and Debugging

The LLM client includes comprehensive logging for debugging LLM interactions:

**Log Categories:**

| Category | Events Logged |
|----------|---------------|
| `LLM` | Request/response details, status codes, model/provider info |
| `ToolLog` | Tool count, tool names, tool call results |

**Example Log Output:**

```
[LLM] chat() called, provider: openai, model: gpt-5.3-chat-latest, messages: 5
[ToolLog] LLM Request: toolCount= 8, toolNames= ['respond_to_user', 'read_file', ...]
[LLM] Response status: 200
[ToolLog] LLM Response: toolCalls count= 2, calledNames= ['read_file', 'respond_to_user']
```

**Sources:** [src/lib/llmClient.ts:157-165](), [src/lib/llmClient.ts:186-196](), [src/lib/llmClient.ts:207-228]()

## Error Handling

The system implements multiple layers of error handling:

1. **Configuration Loading** - Gracefully falls back to localStorage if filesystem API unavailable
2. **Proxy Errors** - Returns 502 status with error message if upstream API fails
3. **API Errors** - Throws descriptive errors with status codes and response bodies
4. **Format Validation** - Validates JSON before persisting configuration

**Error Response Example:**

```typescript
// Proxy error (network failure)
{ error: "Failed to fetch" }

// API error (authentication)
throw new Error(`LLM API error 401: {"error": {"message": "Invalid API key"}}`)

// Anthropic API error
throw new Error(`Anthropic API error 400: {"error": {"type": "invalid_request_error"}}`)
```

**Sources:** [src/lib/llmClient.ts:211-213](), [src/lib/llmClient.ts:317-321](), [vite.config.ts:311-314]()

---

# Page: Tool Execution System

# Tool Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)
- [apps/webuiapps/src/lib/fileTools.ts](apps/webuiapps/src/lib/fileTools.ts)
- [apps/webuiapps/src/lib/imageGenClient.ts](apps/webuiapps/src/lib/imageGenClient.ts)
- [apps/webuiapps/src/lib/vibeContainerMock.ts](apps/webuiapps/src/lib/vibeContainerMock.ts)

</details>



The Tool Execution System enables the AI agent to perform actions in the OpenRoom environment. It provides a structured way for the LLM to interact with the desktop environment through function calling, allowing it to read and write files, control applications, generate images, manage memories, and track story progression.

For information about how the LLM client integrates with various providers, see [LLM Integration](#5.1). For details on memory storage and retrieval, see [Memory and Context Management](#5.4).

---

## System Overview

The tool execution system operates within the `runConversation` loop in the ChatPanel component. Each conversation turn can involve multiple LLM calls (up to 10 iterations), allowing the agent to gather information, make decisions, and take actions before responding to the user. This multi-turn capability enables complex workflows like reading multiple files, analyzing content, making changes, and then providing a summary to the user.

All tool definitions are registered before each conversation turn, and the LLM selects which tools to call based on the user's input and system prompt context. Tool calls are executed sequentially, with results fed back into the conversation context for the next LLM invocation.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906]()

---

## Tool Architecture

### Tool Registration and Invocation Flow

```mermaid
graph TB
    subgraph "ChatPanel runConversation"
        BuildTools["Build Tool Array<br/>(lines 630-638)"]
        BuildMessages["Build Context Messages<br/>(lines 641-644)"]
        LLMCall["chat() with tools<br/>(line 653)"]
        Response["LLM Response<br/>(toolCalls[])"]
        CheckTools{"Has<br/>tool_calls?"}
        ExecuteLoop["Execute Each Tool<br/>(lines 680-901)"]
        AddToContext["Add tool results<br/>to currentMessages"]
        LoopCheck{"iterations <<br/>maxIterations?"}
    end
    
    subgraph "Tool Definitions"
        RespondDef["getRespondToUserToolDef()<br/>(lines 103-143)"]
        FinishDef["getFinishTargetToolDef()<br/>(lines 145-165)"]
        ListAppsDef["getListAppsToolDefinition()"]
        AppActionDef["getAppActionToolDefinition()"]
        FileDefs["getFileToolDefinitions()"]
        MemoryDefs["getMemoryToolDefinitions()"]
        ImageDefs["getImageGenToolDefinitions()"]
    end
    
    subgraph "Tool Executors"
        RespondHandler["respond_to_user handler<br/>(lines 689-720)"]
        FinishHandler["finish_target handler<br/>(lines 723-750)"]
        ListAppsHandler["list_apps executor<br/>(lines 753-761)"]
        AppActionHandler["app_action handler<br/>(lines 851-894)"]
        FileHandler["executeFileTool()<br/>(lines 764-788)"]
        MemoryHandler["executeMemoryTool()<br/>(lines 824-848)"]
        ImageHandler["executeImageGenTool()<br/>(lines 791-821)"]
    end
    
    BuildTools --> RespondDef
    BuildTools --> FinishDef
    BuildTools --> ListAppsDef
    BuildTools --> AppActionDef
    BuildTools --> FileDefs
    BuildTools --> MemoryDefs
    BuildTools --> ImageDefs
    
    BuildTools --> BuildMessages
    BuildMessages --> LLMCall
    LLMCall --> Response
    Response --> CheckTools
    
    CheckTools -->|"No"| Done["Return"]
    CheckTools -->|"Yes"| ExecuteLoop
    
    ExecuteLoop --> RespondHandler
    ExecuteLoop --> FinishHandler
    ExecuteLoop --> ListAppsHandler
    ExecuteLoop --> AppActionHandler
    ExecuteLoop --> FileHandler
    ExecuteLoop --> MemoryHandler
    ExecuteLoop --> ImageHandler
    
    RespondHandler --> AddToContext
    FinishHandler --> AddToContext
    ListAppsHandler --> AddToContext
    AppActionHandler --> AddToContext
    FileHandler --> AddToContext
    MemoryHandler --> AddToContext
    ImageHandler --> AddToContext
    
    AddToContext --> LoopCheck
    LoopCheck -->|"Yes"| LLMCall
    LoopCheck -->|"No"| Done
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906]()

---

## Tool Definition Structure

Tools are defined using the OpenAI function calling format, which is compatible with most modern LLM providers. Each tool definition includes:

- `type`: Always `"function"`
- `function.name`: The tool identifier used in execution routing
- `function.description`: Natural language description guiding the LLM on when and how to use the tool
- `function.parameters`: JSON Schema defining the tool's input parameters

### Example Tool Definition

The `respond_to_user` tool demonstrates the standard structure:

```typescript
{
  type: 'function' as const,
  function: {
    name: 'respond_to_user',
    description: 'Send a message to the user as the character. ALWAYS use this tool to respond — never output plain text.',
    parameters: {
      type: 'object' as const,
      properties: {
        character_expression: {
          type: 'object',
          properties: {
            content: { type: 'string', description: 'The message text (dialogue with optional action descriptions in parentheses)' },
            emotion: { type: 'string', description: 'Character emotion: happy, shy, peaceful, depressing, angry' }
          },
          required: ['content']
        },
        user_interaction: {
          type: 'object',
          properties: {
            suggested_replies: { 
              type: 'array', 
              items: { type: 'string' }, 
              description: 'List of 3 suggested user replies (under 25 chars each)' 
            }
          }
        }
      },
      required: ['character_expression']
    }
  }
}
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:103-143]()

---

## Tool Categories

### Communication Tools

#### respond_to_user (Mandatory)

The `respond_to_user` tool is the primary mechanism for the agent to communicate with the user. It is marked as mandatory in the system prompt, ensuring the agent always uses structured responses rather than plain text.

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `character_expression.content` | string | Yes | The message text to display to the user |
| `character_expression.emotion` | string | No | Character emotion state (happy, shy, peaceful, depressing, angry) |
| `user_interaction.suggested_replies` | string[] | No | Up to 3 suggested quick replies (≤25 chars each) |

**Execution behavior:**
- Adds a new assistant message to the chat UI
- Updates the character's emotion display if emotion is provided
- Sets suggested reply buttons in the input area
- Clears the pending tool calls accumulator
- Adds the message content to chat history

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:103-143](), [apps/webuiapps/src/components/ChatPanel/index.tsx:689-720]()

---

### Story Progression Tools

#### finish_target

The `finish_target` tool allows the agent to mark story objectives (targets) as completed. This integrates with the ModManager to track narrative progress through stages.

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `target_ids` | number[] | Yes | Array of target IDs to mark as completed |

**Execution behavior:**
- Calls `modManager.finishTarget(targetIds)` to update mod state
- Automatically advances to the next stage if all targets in the current stage are complete
- Persists updated mod state to the ModCollection
- Updates the system prompt context for subsequent turns

The agent is instructed to use this tool silently (not announcing completions to the user), allowing natural conversation flow while tracking progress in the background.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:145-165](), [apps/webuiapps/src/components/ChatPanel/index.tsx:723-750]()

---

### Application Control Tools

Application control tools enable the agent to discover and interact with VibeApps running in the desktop environment.

#### list_apps

Returns a list of all available applications with their display names and app names. This is typically called as the first step in any app interaction workflow.

**Parameters:** None

**Returns:** A formatted string listing all registered apps from `APP_REGISTRY`.

**Sources:** [apps/webuiapps/src/lib/appRegistry.ts](), [apps/webuiapps/src/components/ChatPanel/index.tsx:753-761]()

#### app_action

Executes actions on VibeApps by dispatching events to the target app's iframe. The available actions for each app are defined in its `meta.yaml` file.

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `app_name` | string | Yes | The app's identifier (e.g., "diary", "music") |
| `action_type` | string | Yes | Action name from the app's meta.yaml |
| `params` | string | No | JSON string of action parameters |

**Execution flow:**

```mermaid
graph TD
    Validate["Validate app_name<br/>& action_type<br/>(line 853)"]
    Resolve["resolveAppAction()<br/>Get appId & normalized action<br/>(line 853)"]
    CheckWindow{"App window<br/>open?"}
    OpenWindow["openWindow(appId)<br/>(line 147)"]
    Delay["Wait 1500ms<br/>for mount<br/>(line 169)"]
    Dispatch["dispatchAgentAction()<br/>(line 874)"]
    PostMessage["Send via postMessage<br/>to iframe"]
    WaitResponse["Wait for action_result<br/>timeout: 10s<br/>(lines 173-178)"]
    Return["Return result string"]
    
    Validate --> Resolve
    Resolve --> CheckWindow
    CheckWindow -->|"No"| OpenWindow
    CheckWindow -->|"Yes"| Dispatch
    OpenWindow --> Delay
    Delay --> Dispatch
    Dispatch --> PostMessage
    PostMessage --> WaitResponse
    WaitResponse --> Return
```

**Important constraint:** The `app_action` tool only notifies the app to refresh or perform UI actions. It **cannot** write data. All data mutations must be performed through file tools (`file_write`, `file_delete`) before calling `app_action` to trigger a UI refresh.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:851-894](), [apps/webuiapps/src/lib/vibeContainerMock.ts:104-211]()

---

### File Operation Tools

File tools provide direct access to the session-scoped file system, enabling the agent to read, write, list, and delete files. All file paths are relative to the workspace root and automatically scoped to the current session (`~/.openroom/sessions/{charId}/{modId}/`).

#### Tool Definitions Mapping

| Tool Name | Function | Description |
|-----------|----------|-------------|
| `file_read` | Read file content | Returns the content of a single file |
| `file_write` | Create/update file | Writes content to a file, creating parent directories as needed |
| `file_list` | List directory | Returns a formatted list of files and subdirectories |
| `file_delete` | Delete file | Removes a file from storage |

**Common path patterns:**
- App metadata: `apps/{appName}/meta.yaml`
- App guide: `apps/{appName}/guide.md`
- App data: `apps/{appName}/data/{resource}/{id}.json`
- Wallpaper state: `wallpaper/state.json`

#### file_read

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `file_path` | string | Yes | File path relative to workspace root |

**Returns:** The file content as a string. For JSON files, returns formatted JSON. Returns `"error: file not found"` if the file doesn't exist.

#### file_write

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `file_path` | string | Yes | File path relative to workspace root |
| `content` | string | Yes | Content to write (plain text or JSON string) |

**Special handling for JSON files:**
- Extracts JSON from markdown code blocks using `extractJson()`
- Validates JSON syntax before writing
- Returns validation error if JSON is malformed, prompting the LLM to regenerate valid JSON

#### file_list

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `directory` | string | Yes | Directory path relative to workspace root. Use "/" or "" for root. |

**Returns:** Formatted list of entries, each prefixed with `[dir]` or `[file]`. Returns `"empty directory"` if no entries exist.

#### file_delete

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `file_path` | string | Yes | File path relative to workspace root |

**Returns:** `"success"` on successful deletion, or an error message.

**Sources:** [apps/webuiapps/src/lib/fileTools.ts:89-179](), [apps/webuiapps/src/lib/fileTools.ts:192-267]()

---

### JSON Extraction for file_write

The `extractJson()` function handles common LLM output formatting issues when writing JSON files:

```mermaid
graph TD
    Input["Raw LLM output"]
    TryParse1{"Valid JSON?"}
    Return1["Return as-is"]
    
    TryCodeBlock["Extract from<br/>markdown code block<br/>```json...```"]
    TryParse2{"Valid JSON?"}
    Return2["Return extracted"]
    
    TryExtract["Extract first<br/>{ ... } or [ ... ]<br/>structure"]
    TryParse3{"Valid JSON?"}
    Return3["Return extracted"]
    
    Fallback["Log warning<br/>Return raw content"]
    
    Input --> TryParse1
    TryParse1 -->|"Yes"| Return1
    TryParse1 -->|"No"| TryCodeBlock
    TryCodeBlock --> TryParse2
    TryParse2 -->|"Yes"| Return2
    TryParse2 -->|"No"| TryExtract
    TryExtract --> TryParse3
    TryParse3 -->|"Yes"| Return3
    TryParse3 -->|"No"| Fallback
```

**Sources:** [apps/webuiapps/src/lib/fileTools.ts:13-85]()

---

### Image Generation Tools

#### generate_image

The `generate_image` tool enables the agent to create images from text prompts. It integrates with either OpenAI DALL-E or Gemini Image generation APIs, depending on the configured provider.

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `prompt` | string | Yes | Text description of the image to generate |

**Execution flow:**
1. Call `executeImageGenTool()` with prompt and image generation config
2. Proxy the request through `/api/llm-proxy` to the configured provider
3. Receive base64-encoded image data
4. Convert to data URL and display in chat as a separate message
5. Return success message to the LLM

**Provider-specific behavior:**

| Provider | API Format | Response Format |
|----------|------------|-----------------|
| OpenAI | `/v1/images/generations` with `response_format: "b64_json"` | `data[0].b64_json` |
| Gemini | `/v1beta/models/{model}:generateContent` with `responseModalities: ["IMAGE"]` | `candidates[0].content.parts[].inlineData` |

The generated image is automatically added to the chat UI as a separate assistant message with `imageUrl` set to the data URL.

**Sources:** [apps/webuiapps/src/lib/imageGenTools.ts](), [apps/webuiapps/src/lib/imageGenClient.ts:96-189](), [apps/webuiapps/src/components/ChatPanel/index.tsx:791-821]()

---

### Memory Management Tools

Memory tools enable the agent to store and retrieve conversational context across multiple turns. Memories are session-scoped and automatically injected into the system prompt.

#### save_memory

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `title` | string | Yes | Short descriptive title for the memory |
| `content` | string | Yes | The memory content to store |

**Execution behavior:**
- Saves memory to `{sessionPath}/memories/{timestamp}_{sanitized_title}.json`
- Refreshes the memories array for next turn's system prompt injection
- Returns success confirmation

Memory entries are structured as:

```typescript
interface MemoryEntry {
  title: string;
  content: string;
  timestamp: number;
}
```

#### list_memories

**Parameters:** None

**Returns:** Formatted list of all stored memories with titles and timestamps.

**System prompt injection:** Memories are automatically injected into the system prompt via `buildMemoryPrompt()`, providing context like:

```
You have the following memories from previous conversations:
- [timestamp] Title: content
- [timestamp] Title: content
...
```

**Sources:** [apps/webuiapps/src/lib/memoryManager.ts](), [apps/webuiapps/src/components/ChatPanel/index.tsx:824-848]()

---

## Tool Execution Loop

The `runConversation` function implements a multi-turn execution loop that enables complex agent workflows:

### Loop Structure

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize: Build system prompt<br/>Load tools & memories<br/>(lines 623-644)
    
    Initialize --> CallLLM
    CallLLM: chat(messages, tools)<br/>(line 653)
    
    CallLLM --> CheckResponse
    CheckResponse: response.toolCalls.length > 0?
    
    CheckResponse --> NoTools: No tool calls
    CheckResponse --> HasTools: Has tool calls
    
    NoTools --> [*]: Return<br/>(fallback text response)
    
    state HasTools {
        [*] --> AddAssistantMsg
        AddAssistantMsg: Add assistant message<br/>with tool_calls<br/>(lines 672-677)
        
        AddAssistantMsg --> ExecuteTools
        ExecuteTools: For each tool call...<br/>(lines 680-901)
        
        state ExecuteTools {
            [*] --> RouteByName
            RouteByName: Switch on tool name
            
            RouteByName --> RespondHandler: respond_to_user
            RouteByName --> FinishHandler: finish_target
            RouteByName --> ListAppsHandler: list_apps
            RouteByName --> FileHandler: file_read/write/list/delete
            RouteByName --> ImageHandler: generate_image
            RouteByName --> MemoryHandler: save_memory/list_memories
            RouteByName --> AppActionHandler: app_action
            
            RespondHandler --> AddToolResult
            FinishHandler --> AddToolResult
            ListAppsHandler --> AddToolResult
            FileHandler --> AddToolResult
            ImageHandler --> AddToolResult
            MemoryHandler --> AddToolResult
            AppActionHandler --> AddToolResult
            
            AddToolResult: Append tool message<br/>to currentMessages
            AddToolResult --> [*]
        }
        
        ExecuteTools --> CheckIterations
        CheckIterations: iterations < 10?
        
        CheckIterations --> CallLLM: Continue loop
        CheckIterations --> [*]: Max iterations<br/>reached
    }
```

### Key Loop Behaviors

**Iteration limit:** Maximum 10 iterations (`maxIterations`) prevent infinite loops [apps/webuiapps/src/components/ChatPanel/index.tsx:648]()

**Tool call batching:** All tool calls in a single LLM response are executed sequentially before the next LLM call [apps/webuiapps/src/components/ChatPanel/index.tsx:680-901]()

**Context accumulation:** Each tool result is appended to `currentMessages` as a tool role message, building up context for the next LLM invocation [apps/webuiapps/src/components/ChatPanel/index.tsx:715-718]()

**Early termination:** The loop terminates immediately when `respond_to_user` is called, as this signals the agent is ready to return control to the user [apps/webuiapps/src/components/ChatPanel/index.tsx:689-720]()

**Pending tool calls tracking:** The `pendingToolCallsRef` accumulates tool call summaries during the loop, which are displayed as "Actions taken" in the final message UI [apps/webuiapps/src/components/ChatPanel/index.tsx:649](), [apps/webuiapps/src/components/ChatPanel/index.tsx:663]()

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906]()

---

## Tool Execution Workflow Example

The following illustrates a typical multi-turn workflow where the agent reads multiple files, makes decisions, writes data, and then responds:

```mermaid
sequenceDiagram
    participant U as User
    participant Loop as runConversation
    participant LLM as LLM API
    participant FS as File System
    participant App as VibeApp
    
    U->>Loop: "Add a diary entry<br/>about today"
    
    Loop->>LLM: Turn 1: system + user message
    LLM->>Loop: tool_calls: [list_apps]
    Loop->>Loop: executeListApps()
    Loop->>Loop: Add tool result to context
    
    Loop->>LLM: Turn 2: system + history + tool result
    LLM->>Loop: tool_calls: [file_read("apps/diary/meta.yaml")]
    Loop->>FS: getFile("apps/diary/meta.yaml")
    FS->>Loop: YAML content
    Loop->>Loop: Add tool result to context
    
    Loop->>LLM: Turn 3: system + history + tool result
    LLM->>Loop: tool_calls: [file_read("apps/diary/guide.md")]
    Loop->>FS: getFile("apps/diary/guide.md")
    FS->>Loop: Schema documentation
    Loop->>Loop: Add tool result to context
    
    Loop->>LLM: Turn 4: system + history + tool result
    LLM->>Loop: tool_calls: [file_write("apps/diary/data/entries/entry-20240115.json", {...})]
    Loop->>FS: putTextFilesByJSON(...)
    FS->>Loop: success
    Loop->>Loop: Add tool result to context
    
    Loop->>LLM: Turn 5: system + history + tool result
    LLM->>Loop: tool_calls: [app_action("diary", "REFRESH")]
    Loop->>App: dispatchAgentAction(...)
    App->>Loop: success
    Loop->>Loop: Add tool result to context
    
    Loop->>LLM: Turn 6: system + history + tool result
    LLM->>Loop: tool_calls: [respond_to_user({content: "I've added your diary entry...", emotion: "happy"})]
    Loop->>U: Display message with emotion
    Loop->>Loop: Exit loop (respond_to_user called)
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906]()

---

## Error Handling

Tool execution includes comprehensive error handling at multiple levels:

### Tool-level Error Handling

Each tool executor wraps operations in try-catch blocks and returns error messages as tool results:

```typescript
try {
  const result = await executeFileTool(tc.function.name, params);
  currentMessages = [
    ...currentMessages,
    { role: 'tool', content: result, tool_call_id: tc.id }
  ];
} catch (err) {
  currentMessages = [
    ...currentMessages,
    { 
      role: 'tool', 
      content: `error: ${err instanceof Error ? err.message : String(err)}`,
      tool_call_id: tc.id 
    }
  ];
}
```

**Error propagation:** Errors are returned as tool results rather than throwing exceptions, allowing the LLM to see the error and potentially recover or provide a meaningful explanation to the user.

### JSON Validation for file_write

Special validation for JSON files prevents corrupt data from being written:

```typescript
if (filePath.endsWith('.json')) {
  content = extractJson(content);
  try {
    JSON.parse(content);
  } catch (e) {
    return `error: invalid JSON — ${String(e)}. Please regenerate valid JSON.`;
  }
}
```

The error message explicitly instructs the LLM to regenerate valid JSON, creating a self-correction opportunity.

### Timeout Handling for app_action

Application actions have a 10-second timeout to prevent hanging on unresponsive apps:

```typescript
const timeout = setTimeout(() => {
  if (!resolved) {
    resolved = true;
    resolve('timeout: no response from app');
  }
}, 10000 + delay);
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:769-787](), [apps/webuiapps/src/lib/fileTools.ts:217-224](), [apps/webuiapps/src/lib/vibeContainerMock.ts:173-178]()

---

## System Prompt Integration

Tools are contextually explained in the system prompt to guide the LLM on proper usage patterns. The system prompt includes:

### Tool Usage Rules

The system prompt at [apps/webuiapps/src/components/ChatPanel/index.tsx:183-203]() provides explicit workflow instructions:

1. **App interaction workflow:**
   - Step 1: `list_apps` — discover available apps
   - Step 2: `file_read("apps/{appName}/meta.yaml")` — learn available actions
   - Step 3: `file_read("apps/{appName}/guide.md")` — learn data schema
   - Step 4: `file_list`/`file_read` — explore existing data
   - Step 5: `file_write`/`file_delete` — create/modify/delete data
   - Step 6: `app_action` — notify app to reload

2. **Critical constraints:**
   - Always operate on the app the user specified
   - Data mutations MUST use file tools; `app_action` only notifies
   - After `file_write`, ALWAYS call `app_action` with REFRESH action
   - Do NOT skip step 5 (file writing)
   - NAS paths map to `apps/{appName}/data/...` file paths

3. **Mandatory tool usage:**
   - MUST use `respond_to_user` for all user-facing messages
   - Never output plain text responses
   - Always include emotion and suggested replies

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208]()

---

## Tool Call Display

Tool calls are tracked and displayed in the chat UI through a collapsible "Actions taken" component:

### Pending Tool Calls Accumulation

```typescript
pendingToolCallsRef.current = [];  // Reset at start of turn

// During file operations:
pendingToolCallsRef.current.push(`${tc.function.name}(${JSON.stringify(params).slice(0, 60)})`);

// During app actions:
pendingToolCallsRef.current.push(`${strParams.app_name}/${strParams.action_type}`);

// When respond_to_user is called:
addMessage({
  ...message,
  toolCalls: pendingToolCallsRef.current.length > 0 
    ? [...pendingToolCallsRef.current] 
    : undefined
});
pendingToolCallsRef.current = [];  // Reset for next turn
```

### UI Component

The `ActionsTaken` component provides a collapsible view of tool calls:

- Initially collapsed with count indicator
- Expands to show all tool call summaries
- Only displayed when tool calls were made before the final response

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:267-286](), [apps/webuiapps/src/components/ChatPanel/index.tsx:649](), [apps/webuiapps/src/components/ChatPanel/index.tsx:705]()

---

# Page: Image Generation

# Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/lib/imageGenClient.ts](apps/webuiapps/src/lib/imageGenClient.ts)
- [apps/webuiapps/vite.config.ts](apps/webuiapps/vite.config.ts)

</details>



This document describes the image generation subsystem that enables the AI agent to create images using external APIs. The system supports multiple providers (OpenAI DALL-E and Gemini) and integrates with the LLM proxy for API communication.

For information about how the AI agent invokes image generation as a tool, see [Tool Execution System](#5.2). For LLM provider configuration and API proxy details, see [LLM Integration](#5.1).

---

## Overview

The image generation system provides a unified interface for creating images through different AI providers. The implementation is located in [apps/webuiapps/src/lib/imageGenClient.ts:1-190]() and uses the same proxy architecture as LLM requests to handle CORS and API key security.

**Key Features:**
- Multi-provider support: OpenAI DALL-E and Gemini
- Configuration persistence via dual-layer storage (filesystem + localStorage)
- Base64 image data return format
- Custom header forwarding for provider-specific requirements
- CORS-free API communication via `/api/llm-proxy`

---

## Architecture

### System Components

```mermaid
graph TB
    subgraph "Frontend - ChatPanel"
        ToolExec["Tool Execution<br/>generate_image tool"]
        GenCall["generateImage()<br/>imageGenClient.ts:96"]
    end
    
    subgraph "Image Generation Client"
        ConfigLoad["loadImageGenConfig()<br/>imageGenClient.ts:49"]
        ProviderSwitch{"Provider?"}
        OpenAIGen["generateImageOpenAI()<br/>imageGenClient.ts:115"]
        GeminiGen["generateImageGemini()<br/>imageGenClient.ts:150"]
    end
    
    subgraph "Configuration Storage"
        ConfigAPI["/api/llm-config<br/>llmConfigPlugin"]
        FileConfig["~/.openroom/config.json<br/>{imageGen: {...}}"]
        LocalStore["localStorage<br/>webuiapps-imagegen-config"]
    end
    
    subgraph "Vite Backend"
        ProxyAPI["/api/llm-proxy<br/>llmProxyPlugin<br/>vite.config.ts:255"]
    end
    
    subgraph "External APIs"
        OpenAIAPI["OpenAI API<br/>/v1/images/generations"]
        GeminiAPI["Gemini API<br/>/v1beta/models/{model}:generateContent"]
    end
    
    ToolExec --> GenCall
    GenCall --> ConfigLoad
    ConfigLoad --> ConfigAPI
    ConfigLoad --> LocalStore
    ConfigAPI --> FileConfig
    
    GenCall --> ProviderSwitch
    ProviderSwitch -->|"openai"| OpenAIGen
    ProviderSwitch -->|"gemini"| GeminiGen
    
    OpenAIGen --> ProxyAPI
    GeminiGen --> ProxyAPI
    
    ProxyAPI --> OpenAIAPI
    ProxyAPI --> GeminiAPI
    
    OpenAIGen -.->|"ImageGenResult"| ToolExec
    GeminiGen -.->|"ImageGenResult"| ToolExec
```

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:1-190](), [apps/webuiapps/vite.config.ts:254-319]()

---

## Configuration

### Configuration Data Structure

The image generation configuration is stored as part of the persisted LLM configuration file at `~/.openroom/config.json`:

| Field | Type | Description |
|-------|------|-------------|
| `provider` | `'openai' \| 'gemini'` | Provider identifier |
| `apiKey` | `string` | API authentication key |
| `baseUrl` | `string` | Provider base URL |
| `model` | `string` | Image generation model name |
| `customHeaders` | `string` (optional) | Custom headers in `key: value` format (one per line) |

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:6-14]()

### Default Provider Configurations

```mermaid
graph LR
    subgraph "DEFAULT_CONFIGS"
        OpenAIDef["openai<br/>baseUrl: api.openai.com<br/>model: gpt-image-1.5"]
        GeminiDef["gemini<br/>baseUrl: generativelanguage.googleapis.com<br/>model: gemini-3.1-flash-image-preview"]
    end
    
    GetDefault["getDefaultImageGenConfig()<br/>imageGenClient.ts:39"]
    
    GetDefault --> OpenAIDef
    GetDefault --> GeminiDef
```

The system provides sensible defaults for each provider via the `DEFAULT_CONFIGS` constant at [apps/webuiapps/src/lib/imageGenClient.ts:26-37]().

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:26-43]()

### Configuration Loading Strategy

The configuration loading follows a dual-layer persistence pattern with fallback:

1. **Primary:** Load from `~/.openroom/config.json` via `/api/llm-config` endpoint
2. **Cache:** Write to `localStorage` key `webuiapps-imagegen-config`
3. **Fallback:** If API unavailable, read from `localStorage` cache

```mermaid
sequenceDiagram
    participant Client
    participant LoadFunc as "loadImageGenConfig()"
    participant API as "/api/llm-config"
    participant FS as "~/.openroom/config.json"
    participant LS as "localStorage"
    
    Client->>LoadFunc: Request config
    LoadFunc->>API: GET /api/llm-config
    API->>FS: Read config.json
    
    alt API available
        FS-->>API: Return config
        API-->>LoadFunc: persisted.imageGen
        LoadFunc->>LS: Cache to localStorage
        LoadFunc-->>Client: ImageGenConfig
    else API unavailable
        API--xLoadFunc: Error
        LoadFunc->>LS: loadImageGenConfigSync()
        LS-->>LoadFunc: Cached config
        LoadFunc-->>Client: ImageGenConfig or null
    end
```

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:49-73]()

---

## API Integration

### Provider-Specific Request Flow

Each provider has a dedicated generation function that handles API-specific formatting:

#### OpenAI DALL-E Request Format

```mermaid
graph TB
    GenOpenAI["generateImageOpenAI()<br/>imageGenClient.ts:115"]
    BuildReq["Build Request Body<br/>{model, prompt, n: 1,<br/>response_format: 'b64_json'}"]
    ProxyReq["POST /api/llm-proxy<br/>Headers:<br/>- Authorization: Bearer {apiKey}<br/>- X-LLM-Target-URL<br/>- Custom headers"]
    TargetURL["Target:<br/>{baseUrl}/v1/images/generations"]
    
    GenOpenAI --> BuildReq
    BuildReq --> ProxyReq
    ProxyReq --> TargetURL
    
    Response["Response:<br/>{data: [{b64_json: '...'}]}"]
    Extract["Extract base64 from<br/>data[0].b64_json"]
    Result["Return ImageGenResult<br/>{base64, mimeType: 'image/png'}"]
    
    TargetURL --> Response
    Response --> Extract
    Extract --> Result
```

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:115-148]()

#### Gemini Request Format

```mermaid
graph TB
    GenGemini["generateImageGemini()<br/>imageGenClient.ts:150"]
    BuildReq["Build Request Body<br/>{contents: [{parts: [{text: prompt}]}],<br/>generationConfig: {responseModalities: ['IMAGE']}}"]
    ProxyReq["POST /api/llm-proxy<br/>Headers:<br/>- x-goog-api-key: {apiKey}<br/>- X-LLM-Target-URL<br/>- Custom headers"]
    TargetURL["Target:<br/>{baseUrl}/v1beta/models/{model}:generateContent"]
    
    GenGemini --> BuildReq
    BuildReq --> ProxyReq
    ProxyReq --> TargetURL
    
    Response["Response:<br/>{candidates: [{content: {parts: [...]}}]}"]
    Find["Find part with<br/>inlineData property"]
    Extract["Extract from<br/>inlineData.data and<br/>inlineData.mimeType"]
    Result["Return ImageGenResult<br/>{base64, mimeType}"]
    
    TargetURL --> Response
    Response --> Find
    Find --> Extract
    Extract --> Result
```

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:150-189]()

### Custom Headers Processing

Custom headers are parsed and forwarded with the `x-custom-` prefix:

```mermaid
graph LR
    Input["customHeaders string<br/>'header-name: value\nheader2: value2'"]
    Parse["parseCustomHeaders()<br/>imageGenClient.ts:80"]
    Split["Split by newline<br/>Parse 'key: value' pairs"]
    Prefix["Add x-custom- prefix<br/>to each key"]
    Output["Headers object<br/>{'x-custom-header-name': 'value',<br/>'x-custom-header2': 'value2'}"]
    
    Input --> Parse
    Parse --> Split
    Split --> Prefix
    Prefix --> Output
```

The `llmProxyPlugin` at [apps/webuiapps/vite.config.ts:277-278]() strips the `x-custom-` prefix before forwarding to the external API.

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:80-94](), [apps/webuiapps/vite.config.ts:277-278]()

---

## Image Generation Workflow

### Complete Request Flow

```mermaid
sequenceDiagram
    participant Agent as "AI Agent Tool"
    participant GenImg as "generateImage()"
    participant Provider as "Provider Function"
    participant Proxy as "/api/llm-proxy"
    participant ExtAPI as "External API"
    
    Agent->>GenImg: generateImage(prompt, config)
    GenImg->>GenImg: Log request details
    
    alt Provider is gemini
        GenImg->>Provider: generateImageGemini()
    else Provider is openai
        GenImg->>Provider: generateImageOpenAI()
    end
    
    Provider->>Provider: Build request body
    Provider->>Provider: parseCustomHeaders()
    Provider->>Proxy: POST with headers:<br/>- Authorization/x-goog-api-key<br/>- X-LLM-Target-URL<br/>- Custom headers
    
    Proxy->>Proxy: Extract target URL from header
    Proxy->>Proxy: Forward all headers (strip x-custom- prefix)
    Proxy->>ExtAPI: Forward request
    
    ExtAPI-->>Proxy: Stream response
    Proxy-->>Provider: Stream chunks
    Provider->>Provider: Parse JSON response
    Provider->>Provider: Extract base64 image data
    Provider-->>GenImg: ImageGenResult {base64, mimeType}
    GenImg-->>Agent: Return result
```

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:96-189](), [apps/webuiapps/vite.config.ts:259-316]()

---

## Data Structures

### ImageGenConfig Interface

Represents the complete configuration for an image generation provider:

```typescript
interface ImageGenConfig {
  provider: 'openai' | 'gemini';
  apiKey: string;
  baseUrl: string;
  model: string;
  customHeaders?: string;
}
```

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:8-14]()

### ImageGenResult Interface

The return type for image generation requests:

```typescript
interface ImageGenResult {
  base64: string;      // Base64-encoded image data
  mimeType: string;    // MIME type (e.g., 'image/png')
}
```

This standardized format allows the agent to handle images from different providers uniformly.

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:16-19]()

---

## Proxy Integration

The image generation system uses the same LLM proxy mechanism for API communication. The proxy provides several critical functions:

| Feature | Implementation |
|---------|----------------|
| **CORS Bypass** | Proxies requests through backend server |
| **API Key Security** | Keeps API keys server-side, not exposed to browser |
| **Header Forwarding** | Forwards all headers except internal ones |
| **Custom Headers** | Strips `x-custom-` prefix and forwards to API |
| **Streaming Support** | Streams response chunks back to client |

The proxy is implemented at [apps/webuiapps/vite.config.ts:254-319]() as the `llmProxyPlugin()` Vite plugin.

**Sources:** [apps/webuiapps/vite.config.ts:254-319]()

---

## Error Handling

Both provider implementations follow a consistent error handling pattern:

```mermaid
graph TB
    Request["Send API Request"]
    CheckStatus{"Response OK?"}
    ParseJSON["Parse JSON Response"]
    CheckData{"Has Image Data?"}
    Return["Return ImageGenResult"]
    Error["Throw Error with<br/>status and message"]
    
    Request --> CheckStatus
    CheckStatus -->|"No"| ReadText["Read response text"]
    ReadText --> Error
    
    CheckStatus -->|"Yes"| ParseJSON
    ParseJSON --> CheckData
    CheckData -->|"No"| Error
    CheckData -->|"Yes"| Return
```

Error messages include the HTTP status code and response body for debugging:
- OpenAI: `"Image API error {status}: {text}"` [apps/webuiapps/src/lib/imageGenClient.ts:140]()
- Gemini: `"Gemini Image API error {status}: {text}"` [apps/webuiapps/src/lib/imageGenClient.ts:175]()

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:138-147](), [apps/webuiapps/src/lib/imageGenClient.ts:173-188]()

---

## Configuration Persistence

### Storage Keys and Locations

| Storage Location | Key/Path | Purpose |
|-----------------|----------|---------|
| Filesystem | `~/.openroom/config.json` | Primary persistent storage |
| localStorage | `webuiapps-imagegen-config` | Cache and offline fallback |

The configuration is stored within the larger persisted config object under the `imageGen` property.

### Save Operation

```mermaid
graph LR
    SaveFunc["saveImageGenConfig(config)"]
    Serialize["JSON.stringify(config)"]
    LocalStorage["localStorage.setItem()<br/>Key: webuiapps-imagegen-config"]
    
    SaveFunc --> Serialize
    Serialize --> LocalStorage
```

The `saveImageGenConfig()` function at [apps/webuiapps/src/lib/imageGenClient.ts:75-77]() only writes to localStorage. The configuration is persisted to the filesystem when the entire LLM configuration is saved (which includes the `imageGen` property).

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:75-77](), [apps/webuiapps/src/lib/imageGenClient.ts:24]()

---

# Page: Memory and Context Management

# Memory and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)
- [apps/webuiapps/src/lib/diskStorage.ts](apps/webuiapps/src/lib/diskStorage.ts)
- [apps/webuiapps/src/lib/modManager.ts](apps/webuiapps/src/lib/modManager.ts)

</details>



This document describes the memory and context management system that enables the AI agent to store and retrieve conversational memories, and how these memories are integrated into the system prompt to maintain context across conversation turns.

For information about the broader conversation loop and tool execution, see [Conversation Loop](#4.2). For details about session-based storage architecture, see [Session-based Storage](#6.1).

## Overview

The memory system provides two key capabilities:

1. **Long-term Memory Storage**: The AI agent can save important facts, events, and observations about the user and conversation to persistent storage using the `save_memory` tool
2. **Context Injection**: Stored memories are automatically loaded and injected into the system prompt on each conversation turn, giving the agent continuous access to accumulated knowledge

Memories are session-scoped, meaning each character-mod combination maintains its own isolated memory store under `~/.openroom/sessions/{charId}/{modId}/memories/`.

**Sources**: [apps/webuiapps/src/components/ChatPanel/index.tsx:42-49]()

## Memory Storage Architecture

The following diagram shows how memories are persisted and retrieved through the session-scoped file system:

### Memory Persistence Flow

```mermaid
graph TB
    subgraph "ChatPanel Component"
        runConversation["runConversation()"]
        executeMemoryTool["executeMemoryTool(sessionPath, params)"]
        loadMemories["loadMemories(sessionPath)"]
        setMemories["setMemories(memories)"]
    end
    
    subgraph "Memory Manager Module"
        saveMemory["save_memory tool"]
        listMemories["list_memories tool"]
        buildMemoryPrompt["buildMemoryPrompt(memories)"]
    end
    
    subgraph "Session Data API"
        sessionDataAPI["/api/session-data"]
        memoryDir["~/.openroom/sessions/{charId}/{modId}/memories/"]
    end
    
    subgraph "System Prompt"
        buildSystemPrompt["buildSystemPrompt(char, mm, hasImageGen, memories)"]
        fullMessages["ChatMessage[] with system prompt"]
    end
    
    runConversation --> executeMemoryTool
    executeMemoryTool --> sessionDataAPI
    sessionDataAPI --> memoryDir
    
    executeMemoryTool --> loadMemories
    loadMemories --> sessionDataAPI
    sessionDataAPI --> setMemories
    
    setMemories --> buildMemoryPrompt
    buildMemoryPrompt --> buildSystemPrompt
    buildSystemPrompt --> fullMessages
    fullMessages --> runConversation
    
    style runConversation fill:#f9f9f9
    style sessionDataAPI fill:#f9f9f9
    style buildSystemPrompt fill:#f9f9f9
```

**Sources**: [apps/webuiapps/src/components/ChatPanel/index.tsx:824-847](), [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208]()

## Memory Data Structure

The memory system uses the `MemoryEntry` type to represent stored memories. While the exact structure is defined in the memory manager module, memories are referenced throughout the ChatPanel component:

| Property | Type | Description |
|----------|------|-------------|
| sessionPath | `string` | Session identifier (`{charId}/{modId}`) |
| memories | `MemoryEntry[]` | Array of stored memory entries |
| timestamp | (inferred) | When the memory was created |
| content | (inferred) | The memory text/data |

Memories are stored as files in the session-scoped directory structure and loaded as an array for system prompt injection.

**Sources**: [apps/webuiapps/src/components/ChatPanel/index.tsx:48-49](), [apps/webuiapps/src/components/ChatPanel/index.tsx:339]()

## Memory Tools

The AI agent interacts with the memory system through tool calls during the conversation loop. The following diagram shows the tool execution flow:

### Memory Tool Execution Flow

```mermaid
graph TB
    subgraph "LLM Response"
        toolCall["tool_calls: [{ name: 'save_memory', arguments: {...} }]"]
    end
    
    subgraph "Tool Dispatch"
        isMemoryTool["isMemoryTool(tc.function.name)"]
        executeMemoryTool["executeMemoryTool(sessionPath, params)"]
        pendingToolCalls["pendingToolCallsRef.current.push('save_memory')"]
    end
    
    subgraph "Memory Manager"
        saveMemoryImpl["save_memory implementation"]
        fileWrite["Write to memories/ directory"]
    end
    
    subgraph "State Update"
        loadMemoriesCall["loadMemories(sessionPath).then(setMemories)"]
        memoriesState["memories state updated"]
    end
    
    subgraph "Next Turn"
        nextSystemPrompt["buildSystemPrompt(char, mm, hasImageGen, updatedMemories)"]
    end
    
    toolCall --> isMemoryTool
    isMemoryTool -->|true| executeMemoryTool
    executeMemoryTool --> pendingToolCalls
    executeMemoryTool --> saveMemoryImpl
    saveMemoryImpl --> fileWrite
    
    executeMemoryTool --> loadMemoriesCall
    loadMemoriesCall --> memoriesState
    memoriesState --> nextSystemPrompt
    
    style toolCall fill:#f9f9f9
    style executeMemoryTool fill:#f9f9f9
    style nextSystemPrompt fill:#f9f9f9
```

The memory tools are defined through `getMemoryToolDefinitions()` and include:
- `save_memory`: Store a new memory entry
- `list_memories`: Retrieve existing memories (if implemented)

**Sources**: [apps/webuiapps/src/components/ChatPanel/index.tsx:824-847](), [apps/webuiapps/src/components/ChatPanel/index.tsx:636]()

## Context Building Process

The system prompt construction integrates multiple context sources to provide the AI agent with complete situational awareness:

### System Prompt Construction

```mermaid
graph TB
    subgraph "Context Sources"
        character["CharacterConfig<br/>character persona & rules"]
        modManager["ModManager<br/>current stage & targets"]
        memories["MemoryEntry[]<br/>stored memories"]
        hasImageGen["hasImageGen<br/>capability flags"]
    end
    
    subgraph "Prompt Building Functions"
        getCharacterPromptContext["getCharacterPromptContext(character)"]
        buildStageReminder["modManager.buildStageReminder()"]
        buildMemoryPrompt["buildMemoryPrompt(memories)"]
        toolInstructions["Tool usage instructions"]
    end
    
    subgraph "Final System Prompt"
        systemPrompt["System prompt string<br/>- Character personality<br/>- Mod stage context<br/>- Memory context<br/>- Tool instructions"]
    end
    
    subgraph "Message Array"
        fullMessages["ChatMessage[]<br/>[{ role: 'system', content: systemPrompt }, ...history]"]
    end
    
    character --> getCharacterPromptContext
    modManager --> buildStageReminder
    memories --> buildMemoryPrompt
    
    getCharacterPromptContext --> systemPrompt
    buildStageReminder --> systemPrompt
    buildMemoryPrompt --> systemPrompt
    toolInstructions --> systemPrompt
    hasImageGen --> toolInstructions
    
    systemPrompt --> fullMessages
    
    style systemPrompt fill:#f9f9f9
    style fullMessages fill:#f9f9f9
```

The `buildSystemPrompt()` function constructs the full context in this order:

1. **Character Context**: Personality, speaking style, and behavioral rules
2. **Mod Context**: Current story stage description and pending targets
3. **Tool Instructions**: Detailed instructions for app control, file operations, and memory management
4. **Memory Context**: Previously stored memories injected at the end

**Sources**: [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208](), [apps/webuiapps/src/components/ChatPanel/index.tsx:640-644]()

## Memory Context Injection

The `buildMemoryPrompt()` function formats stored memories for inclusion in the system prompt. Memories are appended to the prompt to ensure the AI agent has access to accumulated knowledge:

```typescript
// Memory loading on session change
useEffect(() => {
  loadChatHistory(sessionPath).then((data) => {
    // ... load messages and chat history ...
  });
  // Load memories for system prompt injection
  loadMemories(sessionPath).then(setMemories);
}, [sessionPath, modCollection, seedPrologue]);
```

The memories are then passed to `buildSystemPrompt()` every time the conversation loop runs, ensuring the AI always has access to the latest memory context.

**Sources**: [apps/webuiapps/src/components/ChatPanel/index.tsx:395-426](), [apps/webuiapps/src/components/ChatPanel/index.tsx:205]()

## Session-Scoped Memory Isolation

Memories are stored in session-scoped directories to maintain isolation between different character-mod combinations:

| Session Component | Value | Storage Path |
|------------------|-------|--------------|
| Character ID | `charCollection.activeId` | `{charId}/` |
| Mod ID | `modCollection.activeId` | `{modId}/` |
| Memory Directory | Fixed | `memories/` |
| Full Path | Combined | `~/.openroom/sessions/{charId}/{modId}/memories/` |

### Session Path Construction

```mermaid
graph LR
    subgraph "ChatPanel State"
        charCollection["charCollection<br/>{ activeId: 'char_123' }"]
        modCollection["modCollection<br/>{ activeId: 'space_adventure' }"]
    end
    
    subgraph "Path Building"
        buildSessionPath["buildSessionPath(charId, modId)"]
        sessionPath["sessionPath:<br/>'char_123/space_adventure'"]
        setSessionPath["setSessionPath(sessionPath)"]
    end
    
    subgraph "Memory Operations"
        loadMemories["loadMemories(sessionPath)"]
        executeMemoryTool["executeMemoryTool(sessionPath, params)"]
    end
    
    subgraph "File System"
        memoryPath["~/.openroom/sessions/<br/>char_123/space_adventure/memories/"]
    end
    
    charCollection --> buildSessionPath
    modCollection --> buildSessionPath
    buildSessionPath --> sessionPath
    sessionPath --> setSessionPath
    
    setSessionPath --> loadMemories
    setSessionPath --> executeMemoryTool
    
    loadMemories --> memoryPath
    executeMemoryTool --> memoryPath
    
    style buildSessionPath fill:#f9f9f9
    style memoryPath fill:#f9f9f9
```

This isolation ensures that:
- Different characters maintain separate memories
- The same character can have different memory contexts in different mods
- Changing character or mod switches to a completely different memory store

**Sources**: [apps/webuiapps/src/components/ChatPanel/index.tsx:312-313](), [apps/webuiapps/src/lib/diskStorage.ts:13-29]()

## Memory Lifecycle in Conversation Loop

The conversation loop integrates memory operations with other tool executions:

### Memory Tool Execution in runConversation

```mermaid
sequenceDiagram
    participant Loop as runConversation Loop
    participant LLM as LLM API
    participant MemTool as Memory Tool Handler
    participant FS as File System
    participant State as Component State
    
    Loop->>LLM: chat(messages, tools, config)
    LLM-->>Loop: response with tool_calls
    
    Loop->>Loop: Check isMemoryTool(tc.name)
    Loop->>MemTool: executeMemoryTool(sessionPath, params)
    MemTool->>FS: Write to memories/ directory
    FS-->>MemTool: Success
    MemTool-->>Loop: result
    
    Loop->>Loop: Add to pendingToolCallsRef
    Loop->>State: loadMemories(sessionPath).then(setMemories)
    State-->>Loop: Memories updated
    
    Note over Loop: On next iteration
    Loop->>Loop: buildSystemPrompt(char, mm, hasImageGen, updatedMemories)
    Loop->>LLM: chat with updated memories in system prompt
```

The key steps are:

1. **Tool Call Detection**: `isMemoryTool(tc.function.name)` identifies memory operations ([line 824]())
2. **Tool Execution**: `executeMemoryTool(sessionPath, params)` performs the save ([line 827-830]())
3. **State Refresh**: `loadMemories(sessionPath).then(setMemories)` reloads all memories ([line 832]())
4. **Next Iteration**: Updated memories are included in the next system prompt via `buildSystemPrompt()` ([line 642]())

**Sources**: [apps/webuiapps/src/components/ChatPanel/index.tsx:824-847](), [apps/webuiapps/src/components/ChatPanel/index.tsx:622-649]()

## Memory State Management

The ChatPanel component maintains memory state through React hooks:

```typescript
// Memories loaded for system prompt injection
const [memories, setMemories] = useState<MemoryEntry[]>([]);

// Reference for access during tool execution
const memoriesRef = useRef(memories);
memoriesRef.current = memories;
```

The component uses both state and refs to ensure:
- UI reactivity when memories change (via `useState`)
- Access to current memories during async tool execution (via `useRef`)
- Automatic reloading when session path changes (via `useEffect`)

### Memory Refresh Triggers

| Trigger | Code Location | Purpose |
|---------|--------------|---------|
| Session change | [useEffect at line 395-426]() | Load memories for new character-mod combination |
| Memory tool execution | [after executeMemoryTool at line 832]() | Refresh memories after agent saves new ones |
| Session reset | [handleResetSession at line 456-500]() | Clear memories (via session-reset API) |

**Sources**: [apps/webuiapps/src/components/ChatPanel/index.tsx:339](), [apps/webuiapps/src/components/ChatPanel/index.tsx:518-519](), [apps/webuiapps/src/components/ChatPanel/index.tsx:470]()

## Integration with Disk Storage

Memory operations use the session-scoped file system API. The `diskStorage` module provides the underlying file operations:

| Operation | Function | Description |
|-----------|----------|-------------|
| Read memory files | `getFile(filePath)` | Fetch memory content from disk |
| List memories | `listFiles(dirPath)` | List all memory files in directory |
| Write memory | `putTextFilesByJSON()` | Save new memory entry |
| Delete memory | `deleteFilesByPaths()` | Remove memory entries |

All paths are automatically prefixed with the current session path via `apiUrl()`, ensuring memories are stored in the correct session directory.

**Sources**: [apps/webuiapps/src/lib/diskStorage.ts:13-29](), [apps/webuiapps/src/lib/diskStorage.ts:54-68]()

## System Prompt Template

The system prompt includes memory context in this format:

```
[Character Context from getCharacterPromptContext]

[Mod Stage Context from modManager.buildStageReminder]

You can interact with apps on the user's device using tools.
[...detailed tool instructions...]

[Memory Context from buildMemoryPrompt(memories)]
```

The memory section provides the AI agent with:
- Previously saved facts about the user
- Important events from past conversations
- Observations and notes the agent has recorded
- Contextual information that persists across sessions

This ensures continuity and allows the agent to reference past interactions, creating a more coherent long-term conversation experience.

**Sources**: [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208]()

---

# Page: Data Persistence

# Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/lib/__tests__/chatHistoryStorage.test.ts](apps/webuiapps/src/lib/__tests__/chatHistoryStorage.test.ts)
- [apps/webuiapps/src/lib/chatHistoryStorage.ts](apps/webuiapps/src/lib/chatHistoryStorage.ts)
- [apps/webuiapps/vite.config.ts](apps/webuiapps/vite.config.ts)

</details>



OpenRoom implements a dual-layer persistence strategy that combines filesystem-based storage with browser localStorage caching. All data is stored in the `~/.openroom/` directory on the host filesystem, with localStorage serving as both a cache for faster access and an offline fallback mechanism. Custom Vite plugins act as the backend API layer, intercepting HTTP requests and performing file I/O operations.

For information about how the AI agent interacts with stored data, see [Tool Execution System](#5.2). For details about how session paths isolate data between different character-mod combinations, see [Session-based Storage](#6.1).

---

## Storage Architecture Overview

The persistence layer is implemented as a set of custom Vite plugins that expose REST-like API endpoints to the frontend. Each plugin handles a specific data domain (configuration, characters, mods, session files) and performs file operations on the host filesystem.

### Dual-Layer Persistence Strategy

```mermaid
graph TB
    subgraph Frontend["Frontend Layer"]
        Components["React Components"]
        Hooks["State Management Hooks"]
    end
    
    subgraph Cache["Browser Cache Layer"]
        LS["localStorage"]
        LSConfig["llm-config cache"]
        LSChars["characters cache"]
        LSMods["mods cache"]
        LSChat["chat history cache"]
    end
    
    subgraph VitePlugins["Vite Plugin API Layer"]
        LLMConfigAPI["/api/llm-config<br/>llmConfigPlugin()"]
        CharsAPI["/api/characters<br/>jsonFilePlugin()"]
        ModsAPI["/api/mods<br/>jsonFilePlugin()"]
        SessionAPI["/api/session-data<br/>sessionDataPlugin()"]
        ResetAPI["/api/session-reset<br/>sessionDataPlugin()"]
    end
    
    subgraph Filesystem["Host Filesystem"]
        OpenRoomDir["~/.openroom/"]
        ConfigJSON["config.json"]
        CharsJSON["characters.json"]
        ModsJSON["mods.json"]
        SessionsDir["sessions/{charId}/{modId}/"]
        ChatJSON["chat.json"]
        AppsDir["apps/"]
        MemoriesDir["memories/"]
    end
    
    Components --> Hooks
    Hooks -->|"fetch()"| VitePlugins
    Hooks <-->|"Read/Write"| Cache
    
    VitePlugins <-->|"fs.readFileSync()<br/>fs.writeFileSync()"| Filesystem
    
    Cache -.->|"Fallback on<br/>API failure"| Components
    
    OpenRoomDir --> ConfigJSON
    OpenRoomDir --> CharsJSON
    OpenRoomDir --> ModsJSON
    OpenRoomDir --> SessionsDir
    SessionsDir --> ChatJSON
    SessionsDir --> AppsDir
    SessionsDir --> MemoriesDir
    
    LLMConfigAPI --> ConfigJSON
    CharsAPI --> CharsJSON
    ModsAPI --> ModsJSON
    SessionAPI --> SessionsDir
    ResetAPI --> SessionsDir
```

**Sources:** [apps/webuiapps/vite.config.ts:14-17](), [apps/webuiapps/vite.config.ts:393-399]()

---

## Filesystem Directory Structure

All persistent data is stored under the `~/.openroom/` directory in the user's home directory. The structure is organized hierarchically to separate configuration data from session-specific data.

### Directory Layout

| Path | Purpose | Managed By |
|------|---------|------------|
| `~/.openroom/config.json` | LLM and image generation configuration | `llmConfigPlugin()` |
| `~/.openroom/characters.json` | Character collection definitions | `jsonFilePlugin('characters', ...)` |
| `~/.openroom/mods.json` | Mod (story) collection definitions | `jsonFilePlugin('mods', ...)` |
| `~/.openroom/sessions/{charId}/{modId}/chat.json` | Chat history for specific character-mod session | `sessionDataPlugin()` |
| `~/.openroom/sessions/{charId}/{modId}/apps/` | Application-specific files scoped to session | `sessionDataPlugin()` |
| `~/.openroom/sessions/{charId}/{modId}/memories/` | AI agent memories for session | `sessionDataPlugin()` |
| `~/.openroom/logs/debug-*.log` | Debug logs from browser | `logServerPlugin()` |

**Sources:** [apps/webuiapps/vite.config.ts:14-17]()

---

## Vite Plugin API Architecture

The backend API layer is implemented as custom Vite plugins that intercept HTTP requests during development. Each plugin registers middleware handlers for specific route patterns.

### Plugin Registration and Initialization

```mermaid
graph TB
    ViteCore["Vite Dev Server<br/>Port 3000"]
    
    subgraph PluginFactory["Plugin Factory Functions"]
        llmConfigPlugin["llmConfigPlugin()<br/>Returns Plugin"]
        sessionDataPlugin["sessionDataPlugin()<br/>Returns Plugin"]
        jsonFilePlugin["jsonFilePlugin(name, apiPath, filePath)<br/>Generic factory"]
        logServerPlugin["logServerPlugin()<br/>Returns Plugin"]
        llmProxyPlugin["llmProxyPlugin()<br/>Returns Plugin"]
    end
    
    subgraph PluginInstances["Plugin Instances"]
        LLMConfig["llm-config plugin<br/>Route: /api/llm-config"]
        SessionData["session-data plugin<br/>Routes: /api/session-data<br/>/api/session-reset"]
        Characters["characters plugin<br/>Route: /api/characters"]
        Mods["mods plugin<br/>Route: /api/mods"]
        LogServer["log-server plugin<br/>Route: /api/log"]
        LLMProxy["llm-proxy plugin<br/>Route: /api/llm-proxy"]
    end
    
    ViteConfig["vite.config.ts<br/>plugins array"]
    
    ViteConfig --> llmConfigPlugin
    ViteConfig --> sessionDataPlugin
    ViteConfig --> jsonFilePlugin
    ViteConfig --> logServerPlugin
    ViteConfig --> llmProxyPlugin
    
    llmConfigPlugin --> LLMConfig
    sessionDataPlugin --> SessionData
    jsonFilePlugin --> Characters
    jsonFilePlugin --> Mods
    logServerPlugin --> LogServer
    llmProxyPlugin --> LLMProxy
    
    LLMConfig --> ViteCore
    SessionData --> ViteCore
    Characters --> ViteCore
    Mods --> ViteCore
    LogServer --> ViteCore
    LLMProxy --> ViteCore
```

**Sources:** [apps/webuiapps/vite.config.ts:393-399](), [apps/webuiapps/vite.config.ts:20-69](), [apps/webuiapps/vite.config.ts:76-234]()

### Plugin Middleware Pattern

Each plugin implements a `configureServer` hook that registers Express-style middleware:

| Plugin Method | Signature | Purpose |
|---------------|-----------|---------|
| `configureServer(server)` | `(server: ViteDevServer) => void` | Registers middleware during Vite startup |
| `server.middlewares.use(route, handler)` | `(route: string, handler: RequestHandler) => void` | Adds route handler to middleware stack |

The handler receives `(req, res)` and must:
1. Parse the request (query params, body, headers)
2. Perform file operations using Node.js `fs` module
3. Send response with appropriate status code and content type

**Sources:** [apps/webuiapps/vite.config.ts:23-67](), [apps/webuiapps/vite.config.ts:79-232]()

---

## Configuration Persistence

Three types of configuration data are persisted as JSON files in the `~/.openroom/` directory:

### LLM Configuration Plugin

The `llmConfigPlugin()` handles LLM and image generation configuration at `/api/llm-config`.

**API Endpoints:**

| Method | Route | File Path | Operation |
|--------|-------|-----------|-----------|
| GET | `/api/llm-config` | `~/.openroom/config.json` | Read configuration, returns `{}` if not exists |
| POST | `/api/llm-config` | `~/.openroom/config.json` | Write configuration (validates JSON) |

**Implementation Details:**

```mermaid
sequenceDiagram
    participant Frontend
    participant Plugin as "llmConfigPlugin middleware"
    participant FS as "Node.js fs module"
    participant Disk as "~/.openroom/config.json"
    
    Note over Frontend,Disk: GET /api/llm-config
    Frontend->>Plugin: fetch('/api/llm-config')
    Plugin->>FS: fs.existsSync(LLM_CONFIG_FILE)
    alt File exists
        Plugin->>FS: fs.readFileSync(LLM_CONFIG_FILE, 'utf-8')
        FS->>Disk: Read file
        Disk-->>FS: JSON content
        FS-->>Plugin: JSON string
        Plugin-->>Frontend: 200 OK + JSON
    else File not exists
        Plugin-->>Frontend: 200 OK + "{}"
    end
    
    Note over Frontend,Disk: POST /api/llm-config
    Frontend->>Plugin: fetch('/api/llm-config', {method: 'POST', body: JSON})
    Plugin->>Plugin: Accumulate request body chunks
    Plugin->>Plugin: JSON.parse(body) - Validate
    Plugin->>FS: fs.mkdirSync('~/.openroom', {recursive: true})
    Plugin->>FS: fs.writeFileSync(LLM_CONFIG_FILE, body, 'utf-8')
    FS->>Disk: Write file
    Plugin-->>Frontend: 200 OK + {"ok": true}
```

**Sources:** [apps/webuiapps/vite.config.ts:14](), [apps/webuiapps/vite.config.ts:20-69]()

### Generic JSON File Plugin

The `jsonFilePlugin()` factory creates plugins for `characters.json` and `mods.json` using the same pattern:

**Factory Signature:**
```typescript
function jsonFilePlugin(name: string, apiPath: string, filePath: string): Plugin
```

**Usage:**
- `jsonFilePlugin('characters', '/api/characters', CHARACTERS_FILE)` → Manages `~/.openroom/characters.json`
- `jsonFilePlugin('mods', '/api/mods', MODS_FILE)` → Manages `~/.openroom/mods.json`

**API Operations:**
- GET: Read JSON file, return `{}` if not exists
- POST: Validate and write JSON file
- Other methods: 405 Method Not Allowed

**Sources:** [apps/webuiapps/vite.config.ts:16-17](), [apps/webuiapps/vite.config.ts:321-369](), [apps/webuiapps/vite.config.ts:398-399]()

---

## Session-Based Data Isolation

The session data plugin implements a hierarchical storage system where each character-mod combination gets an isolated directory for all session-specific data.

### Session Path Construction

Session paths follow the pattern: `{charId}/{modId}`

The `buildSessionPath()` helper constructs these paths:

**Source:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:26-28]()

```typescript
export function buildSessionPath(charId: string, modId: string): string {
  return `${charId}/${modId}`;
}
```

### Session Data Plugin API

The `sessionDataPlugin()` exposes two routes for session file operations:

| Route | Methods | Purpose |
|-------|---------|---------|
| `/api/session-data?path={sessionPath}/...` | GET, POST, DELETE | File operations within session directory |
| `/api/session-data?path={sessionPath}/...&action=list` | GET | List directory contents |
| `/api/session-reset?path={sessionPath}` | DELETE | Recursively delete entire session directory |

### Session File Operations Flow

```mermaid
graph TB
    Request["HTTP Request<br/>?path=charId/modId/apps/file.json"]
    
    ParseURL["Parse URL<br/>Extract 'path' query param"]
    
    Sanitize["Sanitize Path<br/>Remove special chars<br/>Replace '..' with ''<br/>Result: safePath"]
    
    BuildPath["Build Filesystem Path<br/>join(SESSIONS_DIR, safePath)"]
    
    subgraph Operations["Operation by HTTP Method"]
        GET["GET: Read File<br/>Return binary for images/videos<br/>Return text for others"]
        POST["POST: Write File<br/>Create directories if needed<br/>Handle binary/text based on Content-Type"]
        DELETE["DELETE: Remove File<br/>fs.unlinkSync(filePath)"]
        LIST["GET + action=list:<br/>List Directory<br/>Return array of {path, type, size}"]
    end
    
    Response["HTTP Response<br/>200 OK or 500 Error"]
    
    Request --> ParseURL
    ParseURL --> Sanitize
    Sanitize --> BuildPath
    BuildPath --> Operations
    Operations --> Response
```

**Sources:** [apps/webuiapps/vite.config.ts:76-198]()

### Path Sanitization

The plugin sanitizes all paths to prevent directory traversal attacks:

```typescript
// Only allow alphanumeric, underscore, hyphen, dot, forward slash
const safePath = relPath.replace(/[^a-zA-Z0-9_\-./]/g, '_').replace(/\.\./g, '');
const filePath = join(SESSIONS_DIR, safePath);
```

**Source:** [apps/webuiapps/vite.config.ts:94-95]()

### Directory Listing Implementation

When `action=list` is specified, the plugin returns directory contents as JSON:

**Response Structure:**
```typescript
{
  files: Array<{
    path: string,      // Full path relative to sessions dir
    type: 0 | 1,       // 0 = file, 1 = directory
    size: number       // Size in bytes (0 for directories)
  }>,
  not_exists: boolean  // true if directory doesn't exist
}
```

**Sources:** [apps/webuiapps/vite.config.ts:98-117]()

### Binary File Support

The plugin detects binary files by extension and serves them with appropriate MIME types:

| Extension | MIME Type |
|-----------|-----------|
| `.png` | `image/png` |
| `.jpg`, `.jpeg` | `image/jpeg` |
| `.gif` | `image/gif` |
| `.webp` | `image/webp` |
| `.svg` | `image/svg+xml` |
| `.mp4` | `video/mp4` |
| `.webm` | `video/webm` |

**Sources:** [apps/webuiapps/vite.config.ts:123-138]()

### Session Reset Operation

The `/api/session-reset` route provides atomic deletion of entire session directories:

**Request:**
```http
DELETE /api/session-reset?path={charId}/{modId}
```

**Implementation:**
```typescript
fs.rmSync(targetDir, { recursive: true, force: true });
```

**Sources:** [apps/webuiapps/vite.config.ts:200-231]()

---

## Chat History Persistence

Chat history is stored per session in `~/.openroom/sessions/{charId}/{modId}/chat.json`. The data structure includes both display messages (UI representation) and chat history (LLM conversation context).

### Chat History Data Structure

```mermaid
classDiagram
    class ChatHistoryData {
        +number version
        +number savedAt
        +DisplayMessage[] messages
        +ChatMessage[] chatHistory
        +string[] suggestedReplies
    }
    
    class DisplayMessage {
        +string id
        +string role
        +string content
        +string imageUrl
    }
    
    class ChatMessage {
        +string role
        +string content
        +ToolCall[] tool_calls
        +string tool_call_id
        +string name
    }
    
    ChatHistoryData --> DisplayMessage : "UI display list"
    ChatHistoryData --> ChatMessage : "LLM context"
```

**Type Definitions:**

| Type | Fields | Purpose |
|------|--------|---------|
| `DisplayMessage` | `id`, `role`, `content`, `imageUrl?` | User-facing message display in chat UI |
| `ChatMessage` | `role`, `content`, `tool_calls?`, `tool_call_id?`, `name?` | LLM API conversation history format |
| `ChatHistoryData` | `version`, `savedAt`, `messages`, `chatHistory`, `suggestedReplies?` | Complete session state snapshot |

**Sources:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:10-23]()

### Chat History API Functions

The `chatHistoryStorage` module provides async functions for persistence:

```mermaid
graph LR
    subgraph Module["chatHistoryStorage.ts"]
        buildSessionPath["buildSessionPath(charId, modId)<br/>Returns: string"]
        loadChatHistory["loadChatHistory(sessionPath)<br/>Returns: Promise&lt;ChatHistoryData | null&gt;"]
        saveChatHistory["saveChatHistory(sessionPath, messages, chatHistory, suggestedReplies?)<br/>Returns: Promise&lt;void&gt;"]
        clearChatHistory["clearChatHistory(sessionPath)<br/>Returns: Promise&lt;void&gt;"]
    end
    
    subgraph API["Backend API"]
        SessionDataAPI["/api/session-data<br/>?path={sessionPath}/chat/chat.json"]
    end
    
    loadChatHistory -->|"GET"| SessionDataAPI
    saveChatHistory -->|"POST"| SessionDataAPI
    clearChatHistory -->|"DELETE"| SessionDataAPI
```

**Sources:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:26-87]()

### Load Chat History Implementation

The `loadChatHistory()` function fetches data from the backend API:

**Flow:**
1. Construct API URL: `/api/session-data?path={sessionPath}/chat/chat.json`
2. Send GET request
3. If response is OK and version is 1, return parsed data
4. Otherwise return `null`

**Source:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:36-49]()

### Save Chat History Implementation

The `saveChatHistory()` function persists the complete session state:

**Flow:**
1. Construct `ChatHistoryData` object with current timestamp
2. Send POST request with JSON body
3. Silently ignore failures (graceful degradation)

**Source:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:56-79]()

### Clear Chat History Implementation

The `clearChatHistory()` function removes the chat history file:

**Flow:**
1. Send DELETE request to API
2. Silently ignore failures

**Source:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:81-87]()

---

## LocalStorage Caching Strategy

While the Vite plugins provide the authoritative source of truth on the filesystem, localStorage serves as a browser-side cache and offline fallback mechanism. This dual-layer approach provides:

1. **Performance:** Fast synchronous reads from localStorage for initial page load
2. **Offline Support:** Application continues functioning when API is unavailable
3. **Resilience:** Graceful degradation if filesystem operations fail

### Cache Synchronization Pattern

The typical pattern used throughout the codebase:

1. **Load:** Try API first, fall back to localStorage if unavailable
2. **Save:** Write to both localStorage (synchronous) and API (asynchronous)
3. **Clear:** Remove from both localStorage and API

This pattern ensures that:
- UI remains responsive during API operations
- Data persists across browser restarts
- Changes are eventually consistent with filesystem

**Sources:** Based on patterns observed in [apps/webuiapps/src/lib/chatHistoryStorage.ts]() and overall architecture

---

## Error Handling and Resilience

All persistence operations follow a fail-safe pattern:

### Error Handling Principles

| Scenario | Behavior | Rationale |
|----------|----------|-----------|
| API unavailable on load | Return cached data from localStorage | Offline-first: app should work without backend |
| API unavailable on save | Write to localStorage only | Changes preserved in browser, sync when API returns |
| Invalid JSON in stored data | Return `null` or default value | Prevent crashes from corrupted data |
| Path traversal attempt | Sanitize path, reject invalid chars | Security: prevent filesystem access outside sessions |
| File not found on GET | Return `{}` or empty response | Treat missing data as initialization state |

### Validation and Safety

The plugin layer validates data before persistence:

**JSON Validation:**
```typescript
// Parse before writing to catch malformed JSON
JSON.parse(body);
fs.writeFileSync(filePath, body, 'utf-8');
```

**Path Sanitization:**
```typescript
const safePath = relPath.replace(/[^a-zA-Z0-9_\-./]/g, '_').replace(/\.\./g, '');
```

**Directory Creation:**
```typescript
fs.mkdirSync(dir, { recursive: true });
```

**Sources:** [apps/webuiapps/vite.config.ts:50-53](), [apps/webuiapps/vite.config.ts:94](), [apps/webuiapps/vite.config.ts:161]()

---

## Storage Capacity and Limits

The dual-layer architecture has different constraints:

### Filesystem Storage
- **Limit:** Constrained by disk space (typically gigabytes)
- **Best For:** Large files, long-term persistence, binary assets
- **Location:** `~/.openroom/` directory

### LocalStorage
- **Limit:** ~5-10 MB per origin (browser-dependent)
- **Best For:** Configuration, small state caching, fallback data
- **Considerations:** Can fill up quickly with chat histories and image URLs

The session-based isolation naturally prevents unbounded growth by:
1. Each character-mod combination gets its own directory
2. Users typically interact with one session at a time
3. Session reset operation provides cleanup mechanism

**Sources:** Based on web standards and architecture analysis

---

# Page: Session-based Storage

# Session-based Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/lib/__tests__/chatHistoryStorage.test.ts](apps/webuiapps/src/lib/__tests__/chatHistoryStorage.test.ts)
- [apps/webuiapps/src/lib/chatHistoryStorage.ts](apps/webuiapps/src/lib/chatHistoryStorage.ts)
- [apps/webuiapps/src/lib/diskStorage.ts](apps/webuiapps/src/lib/diskStorage.ts)
- [apps/webuiapps/src/lib/modManager.ts](apps/webuiapps/src/lib/modManager.ts)
- [apps/webuiapps/vite.config.ts](apps/webuiapps/vite.config.ts)

</details>



## Purpose and Scope

Session-based storage is the core isolation mechanism in OpenRoom that ensures data from different character-mod combinations remains separate and organized. Each unique pairing of a character and a mod creates an isolated session with its own chat history, application files, and memories stored in a dedicated directory structure.

This page documents how session paths are constructed, the directory structure used, and how the session data API enables persistence. For information about the dual-layer persistence strategy (filesystem + localStorage), see [Configuration Management](#6.2). For details on chat history format and operations, see [Chat History Persistence](#6.3). For app-specific file storage patterns, see [Data Storage and Repositories](#7.3).

---

## Session Path Format

A session path uniquely identifies a character-mod combination using the format `{charId}/{modId}`. This path becomes the root directory for all session-scoped data.

### Session Path Construction

The `buildSessionPath` function creates session identifiers by concatenating character and mod IDs:

```
{charId}/{modId}
```

For example:
- Character ID: `char_default_001`
- Mod ID: `space_adventure`
- Session path: `char_default_001/space_adventure`

This path is used consistently across the application to scope data operations.

**Sources:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:25-28]()

---

## Directory Structure

### Filesystem Hierarchy

All session data is stored under `~/.openroom/sessions/` with the following structure:

**Directory Structure Diagram**

```mermaid
graph TB
    root["~/.openroom/sessions/"]
    
    session1["{charId}/{modId}/"]
    session2["{charId}/{modId}/"]
    
    chat1["chat/"]
    apps1["apps/"]
    memories1["memories/"]
    
    chatjson["chat.json"]
    appfiles["App-specific files"]
    memfiles["Memory files"]
    
    root --> session1
    root --> session2
    
    session1 --> chat1
    session1 --> apps1
    session1 --> memories1
    
    chat1 --> chatjson
    apps1 --> appfiles
    memories1 --> memfiles
```

**Sources:** [apps/webuiapps/vite.config.ts:15](), [apps/webuiapps/src/lib/chatHistoryStorage.ts:32-34]()

### Directory Purpose

| Directory | Purpose | Access Pattern |
|-----------|---------|----------------|
| `{charId}/{modId}/chat/` | Chat history and conversation state | Read/write via `/api/session-data` |
| `{charId}/{modId}/apps/` | Application-specific files (notes, images, etc.) | Read/write/delete via `/api/session-data` |
| `{charId}/{modId}/memories/` | AI agent memories and context | Read/write via memory tools |

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:12-29](), [apps/webuiapps/vite.config.ts:95]()

---

## Session Data API

### API Endpoints

The `sessionDataPlugin` implements file operations for session-scoped data through two primary endpoints:

| Endpoint | Methods | Purpose |
|----------|---------|---------|
| `/api/session-data` | GET, POST, DELETE | Read, write, and delete files |
| `/api/session-reset` | DELETE | Remove entire session directory |

**Sources:** [apps/webuiapps/vite.config.ts:76-234]()

### Session Data Plugin Implementation

**API Request Flow Diagram**

```mermaid
graph TB
    client["Client Request"]
    middleware["sessionDataPlugin Middleware"]
    
    parseUrl["Parse URL Parameters<br/>?path={charId}/{modId}/..."]
    sanitize["Sanitize Path<br/>Strip dangerous characters"]
    buildPath["Build Filesystem Path<br/>~/.openroom/sessions/ + path"]
    
    checkMethod{"HTTP Method?"}
    
    getHandler["GET Handler"]
    postHandler["POST Handler"]
    deleteHandler["DELETE Handler"]
    listHandler["LIST Handler<br/>?action=list"]
    
    readFile["fs.readFileSync()"]
    writeFile["fs.writeFileSync()"]
    unlinkFile["fs.unlinkSync()"]
    readdirSync["fs.readdirSync()"]
    
    response["HTTP Response"]
    
    client --> middleware
    middleware --> parseUrl
    parseUrl --> sanitize
    sanitize --> buildPath
    buildPath --> checkMethod
    
    checkMethod -->|"GET + action=list"| listHandler
    checkMethod -->|"GET"| getHandler
    checkMethod -->|"POST"| postHandler
    checkMethod -->|"DELETE"| deleteHandler
    
    listHandler --> readdirSync
    getHandler --> readFile
    postHandler --> writeFile
    deleteHandler --> unlinkFile
    
    readdirSync --> response
    readFile --> response
    writeFile --> response
    unlinkFile --> response
```

**Sources:** [apps/webuiapps/vite.config.ts:76-234]()

### Path Sanitization

The session data API sanitizes all paths to prevent directory traversal attacks:

```javascript
// Only allow alphanumeric, underscore, hyphen, dot, forward slash
const safePath = relPath.replace(/[^a-zA-Z0-9_\-./]/g, '_').replace(/\.\./g, '');
```

This ensures paths like `../../etc/passwd` are converted to safe alternatives.

**Sources:** [apps/webuiapps/vite.config.ts:94]()

### File Operations

#### Read Operations (GET)

**Directory Listing:**
```
GET /api/session-data?path=char_001/mod_001/apps&action=list
```

Returns:
```json
{
  "files": [
    { "path": "char_001/mod_001/apps/diary.txt", "type": 0, "size": 1024 },
    { "path": "char_001/mod_001/apps/photos", "type": 1, "size": 0 }
  ],
  "not_exists": false
}
```

**File Content:**
```
GET /api/session-data?path=char_001/mod_001/chat/chat.json
```

Returns file content with appropriate MIME type based on extension.

**Sources:** [apps/webuiapps/vite.config.ts:98-152]()

#### Write Operations (POST)

Text and JSON files:
```javascript
await fetch('/api/session-data?path=char_001/mod_001/apps/note.txt', {
  method: 'POST',
  headers: { 'Content-Type': 'text/plain' },
  body: 'Note content'
});
```

Binary files (images, videos):
```javascript
await fetch('/api/session-data?path=char_001/mod_001/apps/photo.png', {
  method: 'POST',
  headers: { 'Content-Type': 'image/png' },
  body: binaryData
});
```

The plugin automatically creates parent directories if they don't exist.

**Sources:** [apps/webuiapps/vite.config.ts:154-180]()

#### Delete Operations (DELETE)

Single file deletion:
```javascript
await fetch('/api/session-data?path=char_001/mod_001/apps/old.txt', {
  method: 'DELETE'
});
```

**Sources:** [apps/webuiapps/vite.config.ts:182-194]()

### Session Reset

The `/api/session-reset` endpoint provides atomic session deletion:

```javascript
await fetch('/api/session-reset?path=char_001/mod_001', {
  method: 'DELETE'
});
```

This recursively removes the entire session directory and all contained files using `fs.rmSync()` with `{ recursive: true, force: true }`.

**Sources:** [apps/webuiapps/vite.config.ts:200-231]()

---

## Data Isolation by Type

### Chat History Storage

Chat history is stored at `{sessionPath}/chat/chat.json` with the following structure:

```typescript
interface ChatHistoryData {
  version: 1;
  savedAt: number;
  messages: DisplayMessage[];
  chatHistory: ChatMessage[];
  suggestedReplies?: string[];
}
```

**Chat History API Flow:**

```mermaid
graph LR
    component["ChatPanel Component"]
    
    buildPath["buildSessionPath()<br/>{charId}/{modId}"]
    apiUrl["apiUrl()<br/>{sessionPath}/chat/chat.json"]
    
    load["loadChatHistory()"]
    save["saveChatHistory()"]
    clear["clearChatHistory()"]
    
    api["/api/session-data"]
    disk["~/.openroom/sessions/<br/>{charId}/{modId}/chat/chat.json"]
    
    component --> buildPath
    buildPath --> apiUrl
    
    component --> load
    component --> save
    component --> clear
    
    load --> api
    save --> api
    clear --> api
    
    api --> disk
```

**Sources:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:1-88]()

### Application Files Storage

The `diskStorage` module provides session-scoped file operations for VibeApps. All file paths are automatically prefixed with `{sessionPath}/apps/`:

**diskStorage API Wrapping:**

```mermaid
graph TB
    app["VibeApp Component"]
    
    getFile["getFile('diary.txt')"]
    putFile["putTextFilesByJSON()"]
    deleteFile["deleteFilesByPaths()"]
    listFile["listFiles('/')"]
    
    apiUrl["apiUrl()<br/>Prefix: {sessionPath}/apps/"]
    
    sessionData["/api/session-data"]
    
    disk["~/.openroom/sessions/<br/>{charId}/{modId}/apps/diary.txt"]
    
    app --> getFile
    app --> putFile
    app --> deleteFile
    app --> listFile
    
    getFile --> apiUrl
    putFile --> apiUrl
    deleteFile --> apiUrl
    listFile --> apiUrl
    
    apiUrl --> sessionData
    sessionData --> disk
```

The `apiUrl` function automatically constructs the full path:

```javascript
function apiUrl(filePath: string, action?: string): string {
  const session = getSessionPath();  // e.g., "char_001/mod_001"
  const cleaned = filePath.startsWith('/') ? filePath.slice(1) : filePath;
  const fullPath = session ? `${session}/apps/${cleaned}` : `apps/${cleaned}`;
  return `${API_PATH}?path=${encodeURIComponent(fullPath)}`;
}
```

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:1-150]()

### File Operation Helpers

**diskStorage Module API:**

| Function | Purpose | Example |
|----------|---------|---------|
| `getFile(filePath)` | Read file content | `await getFile('notes/diary.txt')` |
| `putTextFilesByJSON(data)` | Write multiple text files | `await putTextFilesByJSON({ files: [...] })` |
| `putBinaryFile(path, base64, mime)` | Write binary file | `await putBinaryFile('photo.png', base64Data, 'image/png')` |
| `deleteFilesByPaths(data)` | Delete multiple files | `await deleteFilesByPaths({ file_paths: [...] })` |
| `listFiles(dirPath)` | List directory contents | `await listFiles('/')` |
| `searchFiles(data)` | Search files by name | `await searchFiles({ query: 'diary' })` |

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:35-149]()

---

## Session Path Propagation

### Cross-Module Session Path Usage

The session path is computed from the active character and mod, then propagated through various modules:

**Session Path Usage Diagram:**

```mermaid
graph TB
    shell["Shell Component"]
    
    activeChar["Active Character ID"]
    activeMod["Active Mod ID"]
    
    buildSession["buildSessionPath()<br/>{charId}/{modId}"]
    
    setSession["setSessionPath()"]
    getSession["getSessionPath()"]
    
    chatHistory["chatHistoryStorage.ts<br/>loadChatHistory(sessionPath)"]
    diskStorage["diskStorage.ts<br/>apiUrl() uses getSessionPath()"]
    memoryMgr["Memory Manager<br/>Session-scoped memories"]
    
    shell --> activeChar
    shell --> activeMod
    
    activeChar --> buildSession
    activeMod --> buildSession
    
    buildSession --> setSession
    
    chatHistory --> getSession
    diskStorage --> getSession
    memoryMgr --> getSession
    
    setSession -.->|"Stored in module"| getSession
```

**Sources:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:25-28](), [apps/webuiapps/src/lib/diskStorage.ts:8-29]()

### Session Switching

When the user switches characters or mods, the session path changes, causing all subsequent data operations to read from and write to the new session directory:

```javascript
// Old session: char_001/mod_001
// User switches to different mod
// New session: char_001/mod_002

// Chat history automatically loads from new session
const history = await loadChatHistory('char_001/mod_002');

// App files read from new session
const file = await getFile('diary.txt');  // Reads from char_001/mod_002/apps/diary.txt
```

This ensures complete isolation between different storylines.

**Sources:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:36-49](), [apps/webuiapps/src/lib/diskStorage.ts:12-29]()

---

## Binary File Handling

### MIME Type Detection

The session data API automatically detects binary files based on extension and serves them with appropriate MIME types:

**Supported Binary Extensions:**

| Extension | MIME Type |
|-----------|-----------|
| `.png` | `image/png` |
| `.jpg`, `.jpeg` | `image/jpeg` |
| `.gif` | `image/gif` |
| `.webp` | `image/webp` |
| `.svg` | `image/svg+xml` |
| `.mp4` | `video/mp4` |
| `.webm` | `video/webm` |

Text files (`.txt`, `.json`, `.md`, etc.) are served as UTF-8 text by default.

**Sources:** [apps/webuiapps/vite.config.ts:124-142]()

### Binary Write Detection

When writing files, the plugin detects binary content types through the `Content-Type` header:

```javascript
const ct = (req.headers['content-type'] || '').toLowerCase();
if (ct.startsWith('image/') || 
    ct.startsWith('video/') || 
    ct === 'application/octet-stream') {
  fs.writeFileSync(filePath, buf);  // Binary write
} else {
  fs.writeFileSync(filePath, buf.toString(), 'utf-8');  // Text write
}
```

**Sources:** [apps/webuiapps/vite.config.ts:163-171]()

---

## Error Handling and Fallbacks

### Graceful Degradation

All session data operations include error handling to prevent application crashes:

- **File Not Found:** Returns empty object `{}` or `null` instead of throwing
- **Network Errors:** Silently ignored, allowing offline operation with stale data
- **Invalid Paths:** Sanitized to safe alternatives
- **Missing Directories:** Automatically created during write operations

**Example from diskStorage:**

```javascript
export async function getFile(filePath: string): Promise<unknown> {
  try {
    const res = await fetch(apiUrl(filePath));
    if (!res.ok) return null;
    const text = await res.text();
    try {
      return JSON.parse(text);
    } catch {
      return text;
    }
  } catch (e) {
    console.warn('[diskStorage] getFile failed:', e);
    return null;
  }
}
```

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:54-68](), [apps/webuiapps/vite.config.ts:120-152]()

---

## Session Data Flow Summary

**Complete Session Data Flow:**

```mermaid
graph TB
    subgraph "Frontend Components"
        chatPanel["ChatPanel"]
        vibeApp["VibeApp"]
    end
    
    subgraph "Storage Modules"
        chatHistoryMod["chatHistoryStorage.ts"]
        diskStorageMod["diskStorage.ts"]
    end
    
    subgraph "Session Path"
        buildPath["buildSessionPath()<br/>{charId}/{modId}"]
    end
    
    subgraph "Vite Middleware"
        sessionPlugin["sessionDataPlugin<br/>/api/session-data"]
    end
    
    subgraph "Filesystem"
        chatFile["~/.openroom/sessions/<br/>{charId}/{modId}/chat/chat.json"]
        appFiles["~/.openroom/sessions/<br/>{charId}/{modId}/apps/*"]
    end
    
    chatPanel --> chatHistoryMod
    vibeApp --> diskStorageMod
    
    chatHistoryMod --> buildPath
    diskStorageMod --> buildPath
    
    buildPath --> sessionPlugin
    
    sessionPlugin --> chatFile
    sessionPlugin --> appFiles
```

**Sources:** [apps/webuiapps/vite.config.ts:76-234](), [apps/webuiapps/src/lib/chatHistoryStorage.ts:1-88](), [apps/webuiapps/src/lib/diskStorage.ts:1-150]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/lib/characterManager.ts](apps/webuiapps/src/lib/characterManager.ts)
- [apps/webuiapps/src/lib/diskStorage.ts](apps/webuiapps/src/lib/diskStorage.ts)
- [apps/webuiapps/src/lib/imageGenClient.ts](apps/webuiapps/src/lib/imageGenClient.ts)
- [apps/webuiapps/src/lib/llmClient.ts](apps/webuiapps/src/lib/llmClient.ts)
- [apps/webuiapps/src/lib/modManager.ts](apps/webuiapps/src/lib/modManager.ts)

</details>



## Purpose and Scope

This document describes how OpenRoom manages configuration data for LLM providers, image generation services, character personas, and story mods. It covers the data structures, persistence mechanisms, load/save workflows, and the dual-layer storage strategy that enables both offline caching and durable filesystem persistence.

For information about session-scoped data (chat history, app files), see [Session-based Storage](#6.1). For details on the backend API implementation, see [Backend API Layer](#2.2).

---

## Configuration Types Overview

OpenRoom manages four distinct categories of configuration data:

| Configuration Type | Storage Key | API Endpoint | Filesystem Location |
|-------------------|-------------|--------------|---------------------|
| LLM Config | `webuiapps-llm-config` | `/api/llm-config` | `~/.openroom/config.json` |
| Image Generation Config | `webuiapps-imagegen-config` | `/api/llm-config` | `~/.openroom/config.json` |
| Character Collection | `openroom_characters` | `/api/characters` | `~/.openroom/characters.json` |
| Mod Collection | `openroom_mods` | `/api/mods` | `~/.openroom/mods.json` |

Each configuration type follows the same dual-layer persistence pattern but has different data structures and semantics.

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:71-72](), [apps/webuiapps/src/lib/imageGenClient.ts:24](), [apps/webuiapps/src/lib/characterManager.ts:169-170](), [apps/webuiapps/src/lib/modManager.ts:194-195]()

---

## Dual-Layer Persistence Architecture

### Storage Strategy

```mermaid
graph TB
    subgraph "Application Layer"
        LoadFunc["loadConfig() / loadCollection()"]
        SaveFunc["saveConfig() / saveCollection()"]
        SyncFunc["loadConfigSync() / loadCollectionSync()"]
    end
    
    subgraph "Storage Layer 1: Filesystem"
        API["/api/llm-config<br/>/api/characters<br/>/api/mods"]
        FileSystem["~/.openroom/<br/>config.json<br/>characters.json<br/>mods.json"]
    end
    
    subgraph "Storage Layer 2: Browser Cache"
        LocalStorage["localStorage<br/>Cache & Offline Fallback"]
    end
    
    subgraph "Default Data"
        Defaults["DEFAULT_CONFIGS<br/>DEFAULT_CHARACTER<br/>DEFAULT_MOD"]
    end
    
    LoadFunc -->|"1. Try API first"| API
    API -->|"Success"| FileSystem
    FileSystem -->|"Write to cache"| LocalStorage
    LoadFunc -->|"2. Fallback if API fails"| LocalStorage
    LocalStorage -->|"3. Final fallback"| Defaults
    
    SaveFunc -->|"Write immediately"| LocalStorage
    SaveFunc -->|"Best-effort write"| API
    API -->|"Persist"| FileSystem
    
    SyncFunc -->|"Read from cache"| LocalStorage
    
    style API fill:#f5f5f5
    style FileSystem fill:#e8f5e9
    style LocalStorage fill:#e1f5ff
    style Defaults fill:#fff4e1
```

**Persistence Priority (Load Operations):**
1. **Filesystem (via API)** - Primary source of truth, durable across browser sessions
2. **localStorage** - Cache layer, enables offline functionality
3. **Hardcoded defaults** - Fallback if no persisted data exists

**Persistence Flow (Save Operations):**
- **Synchronous:** Write to `localStorage` immediately (instant, always succeeds)
- **Asynchronous:** Best-effort write to filesystem via API (may fail if server unavailable)

This architecture ensures the application remains functional even when the backend API is unavailable (e.g., production builds without dev server, network failures).

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:97-116](), [apps/webuiapps/src/lib/imageGenClient.ts:49-63](), [apps/webuiapps/src/lib/characterManager.ts:196-210](), [apps/webuiapps/src/lib/modManager.ts:223-237]()

---

## LLM Configuration

### Data Structure

```typescript
interface LLMConfig {
  provider: 'openai' | 'anthropic' | 'deepseek' | 'minimax';
  apiKey: string;
  baseUrl: string;
  model: string;
  customHeaders?: string;  // "Key: Value" format, one per line
}
```

The `customHeaders` field allows users to specify additional HTTP headers for API requests. Headers are parsed and prefixed with `x-custom-` before being forwarded by the LLM proxy (e.g., `Authorization: Bearer xyz` becomes `x-custom-authorization: Bearer xyz`).

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:8-15]()

### Default Configurations

Each provider has a predefined default configuration:

| Provider | Base URL | Default Model |
|----------|----------|---------------|
| `openai` | `https://api.openai.com` | `gpt-5.3-chat-latest` |
| `deepseek` | `https://api.deepseek.com` | `deepseek-chat` |
| `anthropic` | `https://api.anthropic.com` | `claude-opus-4-6` |
| `minimax` | `https://api.minimax.io/anthropic` | `MiniMax-M2.5` |

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:73-86]()

### Load/Save Functions

**Load Workflow:**

```mermaid
sequenceDiagram
    participant App
    participant loadConfig
    participant API as /api/llm-config
    participant LS as localStorage
    participant Defaults
    
    App->>loadConfig: await loadConfig()
    loadConfig->>API: GET /api/llm-config
    alt API Success
        API-->>loadConfig: { llm: {...} }
        loadConfig->>LS: localStorage.setItem(key, config)
        loadConfig-->>App: LLMConfig
    else API Failed
        loadConfig->>LS: localStorage.getItem(key)
        alt Cache Hit
            LS-->>loadConfig: cached config
            loadConfig-->>App: LLMConfig
        else Cache Miss
            loadConfig->>Defaults: getDefaultConfig()
            Defaults-->>loadConfig: null
            loadConfig-->>App: null
        end
    end
```

**Save Workflow:**

```mermaid
sequenceDiagram
    participant App
    participant saveConfig
    participant LS as localStorage
    participant API as /api/llm-config
    participant FS as ~/.openroom/config.json
    
    App->>saveConfig: await saveConfig(config)
    saveConfig->>LS: localStorage.setItem(key, config)
    Note over LS: Immediate, synchronous
    saveConfig->>API: POST /api/llm-config
    API->>FS: Write to file
    alt Write Success
        FS-->>API: OK
        API-->>saveConfig: 200
    else Write Failed
        API-->>saveConfig: Error (ignored)
    end
    saveConfig-->>App: void
```

**Functions:**
- `loadConfig(): Promise<LLMConfig | null>` - Async load with API priority [apps/webuiapps/src/lib/llmClient.ts:97-116]()
- `loadConfigSync(): LLMConfig | null` - Sync read from localStorage cache [apps/webuiapps/src/lib/llmClient.ts:140-147]()
- `saveConfig(config, imageGenConfig?): Promise<void>` - Save to both layers [apps/webuiapps/src/lib/llmClient.ts:122-137]()

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:97-147]()

---

## Image Generation Configuration

### Data Structure

```typescript
interface ImageGenConfig {
  provider: 'openai' | 'gemini';
  apiKey: string;
  baseUrl: string;
  model: string;
  customHeaders?: string;
}
```

Image generation uses the same custom headers mechanism as LLM configuration.

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:8-14]()

### Default Configurations

| Provider | Base URL | Default Model |
|----------|----------|---------------|
| `openai` | `https://api.openai.com` | `gpt-image-1.5` |
| `gemini` | `https://generativelanguage.googleapis.com` | `gemini-3.1-flash-image-preview` |

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:26-37]()

### Unified Config File Format

Both LLM and image generation configurations are stored in the same file (`~/.openroom/config.json`) with this structure:

```typescript
interface PersistedConfig {
  llm?: LLMConfig;
  imageGen?: ImageGenConfig;
}
```

The `saveConfig()` function in `llmClient.ts` can optionally accept an `imageGenConfig` parameter to save both atomically to the unified file.

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:122-137](), [apps/webuiapps/src/lib/imageGenClient.ts:49-63]()

### Load/Save Functions

- `loadImageGenConfig(): Promise<ImageGenConfig | null>` - Async load with API priority [apps/webuiapps/src/lib/imageGenClient.ts:49-63]()
- `loadImageGenConfigSync(): ImageGenConfig | null` - Sync read from localStorage [apps/webuiapps/src/lib/imageGenClient.ts:66-73]()
- `saveImageGenConfig(config): void` - Sync write to localStorage only [apps/webuiapps/src/lib/imageGenClient.ts:75-77]()

Note that `saveImageGenConfig()` only writes to localStorage. To persist to the filesystem, use `llmClient.saveConfig(llmConfig, imageGenConfig)`.

**Sources:** [apps/webuiapps/src/lib/imageGenClient.ts:49-77]()

---

## Character Configuration

### Data Structure

Characters use a **collection-based storage model** where multiple character configurations are stored together with an `activeId` indicating which character is currently selected.

```typescript
interface CharacterConfig {
  id: string;                              // Unique identifier
  character_name: string;
  character_gender_desc: string;
  character_desc: string;                  // Detailed personality description
  character_emotion_list: readonly string[];
  character_meta_info?: CharacterMetaInfo;
}

interface CharacterMetaInfo {
  base_image_url?: string;
  emotion_images?: Record<string, string>;    // emotion → image URL
  emotion_videos?: Record<string, string[]>;  // emotion → video URLs
  avatar_img_url?: string;
  chat_pic_url?: string;
  head_img_url?: string;
  back_img_url?: string;
  side_img_url?: string;
  front_img_url?: string;
}

interface CharacterCollection {
  activeId: string;                        // ID of currently active character
  items: Record<string, CharacterConfig>;  // id → CharacterConfig
}
```

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:38-50](), [apps/webuiapps/src/lib/characterManager.ts:22-35]()

### Collection Management

```mermaid
graph TB
    subgraph "CharacterCollection"
        ActiveId["activeId: 'aoi'"]
        Items["items: Record<string, CharacterConfig>"]
    end
    
    subgraph "Collection Operations"
        GetActive["getActiveCharacter(collection)"]
        GetList["getCharacterList(collection)"]
        Add["addCharacter(collection, char)"]
        Update["updateCharacter(collection, char)"]
        Remove["removeCharacter(collection, id)"]
        SetActive["setActiveCharacter(collection, id)"]
    end
    
    subgraph "Persistence"
        LoadColl["loadCharacterCollection()"]
        SaveColl["saveCharacterCollection(collection)"]
        LoadSync["loadCharacterCollectionSync()"]
    end
    
    ActiveId --> GetActive
    Items --> GetActive
    Items --> GetList
    
    GetActive -.->|"Returns CharacterConfig"| App["Application"]
    GetList -.->|"Returns CharacterConfig[]"| App
    
    Add -.->|"Returns new collection"| SaveColl
    Update -.->|"Returns new collection"| SaveColl
    Remove -.->|"Returns new collection"| SaveColl
    SetActive -.->|"Returns new collection"| SaveColl
    
    LoadColl -->|"Reads from API/localStorage"| ActiveId
    LoadColl -->|"Reads from API/localStorage"| Items
    SaveColl -->|"Writes to API/localStorage"| Storage["/api/characters<br/>localStorage"]
    LoadSync -->|"Reads from localStorage"| ActiveId
    LoadSync -->|"Reads from localStorage"| Items
```

**Helper Functions:**
- `getActiveCharacter(collection): CharacterConfig` - Get currently selected character [apps/webuiapps/src/lib/characterManager.ts:242-246]()
- `getCharacterList(collection): CharacterConfig[]` - Get all characters [apps/webuiapps/src/lib/characterManager.ts:248-250]()
- `addCharacter(collection, char): CharacterCollection` - Add new character [apps/webuiapps/src/lib/characterManager.ts:252-257]()
- `updateCharacter(collection, char): CharacterCollection` - Update existing [apps/webuiapps/src/lib/characterManager.ts:259-264]()
- `removeCharacter(collection, id): CharacterCollection` - Remove character [apps/webuiapps/src/lib/characterManager.ts:266-278]()
- `setActiveCharacter(collection, id): CharacterCollection` - Change active [apps/webuiapps/src/lib/characterManager.ts:280-286]()

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:242-286]()

### Default Character

The system includes a default character with ID `'aoi'`:

```typescript
const DEFAULT_CHARACTER_ID = 'aoi';
const DEFAULT_CHARACTER: CharacterConfig = {
  id: DEFAULT_CHARACTER_ID,
  character_name: 'Aoi',
  character_gender_desc: 'Female',
  character_desc: '...',  // Extensive personality description
  character_emotion_list: ['default', 'happy', 'shy', 'peaceful', 'depressing', 'angry'],
  character_meta_info: { /* URLs for images and videos */ }
};
```

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:61-158]()

### Migration Logic

The system includes backward compatibility for the old single-character format:

```mermaid
flowchart TD
    Start["Application starts"]
    CheckNew["Check localStorage<br/>for 'openroom_characters'"]
    CheckOld["Check localStorage<br/>for 'openroom_character_config'"]
    Migrate["migrateOldFormat()"]
    Parse["Parse old CharacterConfig"]
    AddId["Add id field if missing"]
    CreateColl["Create CharacterCollection"]
    SaveNew["Save to new key"]
    DeleteOld["Delete old key"]
    Return["Return collection"]
    
    Start --> CheckNew
    CheckNew -->|"Found"| Return
    CheckNew -->|"Not found"| CheckOld
    CheckOld -->|"Not found"| Return
    CheckOld -->|"Found"| Migrate
    Migrate --> Parse
    Parse --> AddId
    AddId --> CreateColl
    CreateColl --> SaveNew
    SaveNew --> DeleteOld
    DeleteOld --> Return
```

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:172-194]()

### Load/Save Functions

- `loadCharacterCollection(): Promise<CharacterCollection | null>` - Async load with API priority [apps/webuiapps/src/lib/characterManager.ts:196-210]()
- `loadCharacterCollectionSync(): CharacterCollection | null` - Sync read with migration [apps/webuiapps/src/lib/characterManager.ts:212-223]()
- `saveCharacterCollection(collection): Promise<void>` - Save to both layers [apps/webuiapps/src/lib/characterManager.ts:225-236]()

**Backward-compatible wrappers** for single-character operations:
- `loadCharacterConfig(): Promise<CharacterConfig | null>` [apps/webuiapps/src/lib/characterManager.ts:292-295]()
- `loadCharacterConfigSync(): CharacterConfig | null` [apps/webuiapps/src/lib/characterManager.ts:297-300]()
- `saveCharacterConfig(config): Promise<void>` [apps/webuiapps/src/lib/characterManager.ts:302-306]()

**Sources:** [apps/webuiapps/src/lib/characterManager.ts:196-306]()

---

## Mod Configuration

### Data Structure

Mods (story scenarios) also use a collection-based storage model similar to characters:

```typescript
interface ModConfig {
  id: string;
  mod_name: string;
  mod_name_en: string;
  mod_description: string;
  stage_count: number;
  stages: Record<number, Stage>;         // stage_index → Stage
  icon?: string;
  display_desc?: string;
  prologue?: string;
  opening_rec_replies?: Array<{ reply_text: string }>;
}

interface Stage {
  stage_index: number;
  stage_name: string;
  stage_description: string;
  stage_targets: Record<number, string>; // target_id → description
}

interface ModState {
  current_stage_index: number;
  total_stage_count: number;
  is_finished: boolean;
  completed_targets: number[];
}

interface ModEntry {
  config: ModConfig;
  state: ModState;
}

interface ModCollection {
  activeId: string;
  items: Record<string, ModEntry>;       // id → ModEntry
}
```

Unlike characters, each mod entry includes both configuration (`config`) and runtime state (`state`). The state tracks progression through stages and completed targets.

**Sources:** [apps/webuiapps/src/lib/modManager.ts:24-67]()

### Collection Management

Mod collections work similarly to character collections:

- `getActiveModEntry(collection): ModEntry` [apps/webuiapps/src/lib/modManager.ts:269-277]()
- `getModList(collection): ModEntry[]` [apps/webuiapps/src/lib/modManager.ts:279-281]()
- `addMod(collection, config): ModCollection` [apps/webuiapps/src/lib/modManager.ts:283-291]()
- `updateModEntry(collection, entry): ModCollection` [apps/webuiapps/src/lib/modManager.ts:293-298]()
- `removeMod(collection, id): ModCollection` [apps/webuiapps/src/lib/modManager.ts:300-310]()
- `setActiveMod(collection, id): ModCollection` [apps/webuiapps/src/lib/modManager.ts:312-315]()

**Sources:** [apps/webuiapps/src/lib/modManager.ts:269-315]()

### Default Mod

The system includes a default mod `'space_adventure'` (Bounty Hunter Fugue story) with 4 stages and multiple targets per stage.

```typescript
const DEFAULT_MOD_ID = 'space_adventure';
const DEFAULT_MOD: ModConfig = {
  id: DEFAULT_MOD_ID,
  mod_name: 'Bounty Hunter Fugue',
  stage_count: 4,
  stages: {
    0: { /* Relics and Reunion stage */ },
    1: { /* Methodical Pursuit stage */ },
    2: { /* Frontline Support stage */ },
    3: { /* Epilogue stage */ }
  }
};
```

**Sources:** [apps/webuiapps/src/lib/modManager.ts:78-169]()

### Migration Logic

Mods support migration from the old separate `config`/`state` format to the unified collection format:

```typescript
function migrateOldFormat(): ModCollection | null {
  const cfgRaw = localStorage.getItem('openroom_mod_config');
  const stRaw = localStorage.getItem('openroom_mod_state');
  if (cfgRaw) {
    const cfg = JSON.parse(cfgRaw) as ModConfig;
    if (cfg.mod_name && !cfg.id) {
      const migrated: ModConfig = { ...cfg, id: DEFAULT_MOD_ID };
      const st = stRaw ? JSON.parse(stRaw) : defaultState(migrated);
      const collection: ModCollection = {
        activeId: DEFAULT_MOD_ID,
        items: { [DEFAULT_MOD_ID]: { config: migrated, state: st } }
      };
      // Save to new format and remove old keys
    }
  }
}
```

**Sources:** [apps/webuiapps/src/lib/modManager.ts:198-221]()

### Load/Save Functions

- `loadModCollection(): Promise<ModCollection | null>` [apps/webuiapps/src/lib/modManager.ts:223-237]()
- `loadModCollectionSync(): ModCollection | null` [apps/webuiapps/src/lib/modManager.ts:239-250]()
- `saveModCollection(collection): Promise<void>` [apps/webuiapps/src/lib/modManager.ts:252-263]()

**Backward-compatible wrappers:**
- `loadModConfig(): Promise<ModConfig | null>` [apps/webuiapps/src/lib/modManager.ts:321-324]()
- `loadModConfigSync(): ModConfig | null` [apps/webuiapps/src/lib/modManager.ts:326-329]()
- `saveModConfig(config): Promise<void>` [apps/webuiapps/src/lib/modManager.ts:331-336]()
- `loadModState(): Promise<ModState | null>` [apps/webuiapps/src/lib/modManager.ts:338-341]()
- `loadModStateSync(): ModState | null` [apps/webuiapps/src/lib/modManager.ts:343-346]()
- `saveModState(state): Promise<void>` [apps/webuiapps/src/lib/modManager.ts:348-353]()

**Sources:** [apps/webuiapps/src/lib/modManager.ts:223-353]()

---

## Configuration Load Priority and Caching

### Priority Resolution

```mermaid
flowchart TB
    Start["Application needs config"]
    TryAPI["Attempt API load<br/>(filesystem source)"]
    APISuccess{"API<br/>success?"}
    WriteCache["Write to localStorage cache"]
    TryCache["Try localStorage cache"]
    CacheHit{"Cache<br/>exists?"}
    UseDefault["Use hardcoded defaults"]
    ReturnConfig["Return configuration"]
    ReturnNull["Return null"]
    
    Start --> TryAPI
    TryAPI --> APISuccess
    APISuccess -->|"Yes"| WriteCache
    WriteCache --> ReturnConfig
    
    APISuccess -->|"No (server unavailable)"| TryCache
    TryCache --> CacheHit
    CacheHit -->|"Yes"| ReturnConfig
    CacheHit -->|"No"| UseDefault
    UseDefault --> ReturnNull
    
    style TryAPI fill:#f5f5f5
    style TryCache fill:#e1f5ff
    style UseDefault fill:#fff4e1
```

### Synchronous Cache Access

Applications can use synchronous accessor functions after the initial async load:

```typescript
// Initial load (async, tries API first)
const llmConfig = await loadConfig();
const charCollection = await loadCharacterCollection();

// Later access (sync, reads from cache)
const cachedLlm = loadConfigSync();
const cachedChars = loadCharacterCollectionSync();
```

This pattern enables:
- **Fast re-renders** without awaiting API calls
- **Offline functionality** when server is unavailable
- **Reduced API load** by caching frequently accessed data

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:140-147](), [apps/webuiapps/src/lib/characterManager.ts:212-223](), [apps/webuiapps/src/lib/modManager.ts:239-250]()

---

## API Endpoint Specification

### Configuration Endpoints

| Endpoint | Method | Purpose | Request Body | Response Body |
|----------|--------|---------|--------------|---------------|
| `/api/llm-config` | GET | Load LLM/ImageGen config | - | `PersistedConfig` |
| `/api/llm-config` | POST | Save LLM/ImageGen config | `PersistedConfig` | `{ ok: true }` |
| `/api/characters` | GET | Load character collection | - | `CharacterCollection` |
| `/api/characters` | POST | Save character collection | `CharacterCollection` | `{ ok: true }` |
| `/api/mods` | GET | Load mod collection | - | `ModCollection` |
| `/api/mods` | POST | Save mod collection | `ModCollection` | `{ ok: true }` |

### Filesystem Mapping

Each endpoint maps to a specific file in `~/.openroom/`:

```mermaid
graph LR
    subgraph "API Endpoints"
        LLMConfigAPI["/api/llm-config"]
        CharsAPI["/api/characters"]
        ModsAPI["/api/mods"]
    end
    
    subgraph "Filesystem"
        ConfigJSON["~/.openroom/config.json"]
        CharsJSON["~/.openroom/characters.json"]
        ModsJSON["~/.openroom/mods.json"]
    end
    
    LLMConfigAPI -.->|"GET/POST"| ConfigJSON
    CharsAPI -.->|"GET/POST"| CharsJSON
    ModsAPI -.->|"GET/POST"| ModsJSON
    
    ConfigJSON -->|"Contains"| LLMContent["{ llm?: LLMConfig,<br/> imageGen?: ImageGenConfig }"]
    CharsJSON -->|"Contains"| CharsContent["{ activeId: string,<br/> items: Record<string, CharacterConfig> }"]
    ModsJSON -->|"Contains"| ModsContent["{ activeId: string,<br/> items: Record<string, ModEntry> }"]
```

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:69](), [apps/webuiapps/src/lib/characterManager.ts:169](), [apps/webuiapps/src/lib/modManager.ts:194]()

---

## Unified Config File Structure

The `~/.openroom/config.json` file combines both LLM and image generation configurations:

```json
{
  "llm": {
    "provider": "openai",
    "apiKey": "sk-...",
    "baseUrl": "https://api.openai.com",
    "model": "gpt-5.3-chat-latest",
    "customHeaders": "X-Custom-Header: value"
  },
  "imageGen": {
    "provider": "openai",
    "apiKey": "sk-...",
    "baseUrl": "https://api.openai.com",
    "model": "gpt-image-1.5"
  }
}
```

This unified format enables atomic saves where both configurations are written together, preventing inconsistent states.

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:122-137]()

---

## Custom Headers Mechanism

Both LLM and image generation configurations support custom headers that are forwarded by the LLM proxy:

### Header Format

Users specify headers in a multi-line string format:
```
Header-Name: value
Another-Header: another value
```

### Parsing and Forwarding

```mermaid
flowchart LR
    Input["User Input:<br/>'Authorization: Bearer xyz\nX-Org: myorg'"]
    Parse["parseCustomHeaders()"]
    Prefix["Add x-custom- prefix"]
    Headers["Headers Object:<br/>{ 'x-custom-authorization': 'Bearer xyz',<br/> 'x-custom-x-org': 'myorg' }"]
    Proxy["LLM Proxy"]
    Forward["Forward to LLM API"]
    
    Input --> Parse
    Parse --> Prefix
    Prefix --> Headers
    Headers --> Proxy
    Proxy --> Forward
```

The `x-custom-` prefix ensures custom headers don't conflict with standard HTTP headers and allows the proxy to identify which headers to forward.

**Implementation:**
- `parseCustomHeaders(raw?: string): Record<string, string>` in [apps/webuiapps/src/lib/llmClient.ts:18-32]()
- Similar implementation in [apps/webuiapps/src/lib/imageGenClient.ts:80-94]()

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:18-32](), [apps/webuiapps/src/lib/imageGenClient.ts:80-94]()

---

## Error Handling and Graceful Degradation

All configuration load/save operations use try-catch blocks to ensure the application remains functional even when:

- **Dev server is not running** (production builds)
- **Filesystem permissions are denied**
- **Network requests fail**
- **localStorage is full or disabled**

### Load Error Handling

```mermaid
flowchart TD
    Load["loadConfig() / loadCollection()"]
    TryAPI["try { fetch(API) }"]
    APIError["catch { /* ignore */ }"]
    TryCache["try { localStorage.getItem() }"]
    CacheError["catch { return null }"]
    Migrate["migrateOldFormat()"]
    Return["Return config or null"]
    
    Load --> TryAPI
    TryAPI -->|"Throws"| APIError
    TryAPI -->|"Success"| Return
    APIError --> TryCache
    TryCache -->|"Throws"| CacheError
    TryCache -->|"Success"| Return
    CacheError --> Migrate
    Migrate --> Return
```

### Save Error Handling

Save operations always succeed in writing to localStorage, but silently ignore filesystem write failures:

```typescript
export async function saveConfig(config: LLMConfig): Promise<void> {
  // Always write localStorage (synchronous, guaranteed to work)
  localStorage.setItem(CONFIG_KEY, JSON.stringify(config));
  
  // Best-effort write to filesystem
  try {
    await fetch('/api/llm-config', {
      method: 'POST',
      body: JSON.stringify(config)
    });
  } catch {
    // Ignore filesystem write errors
  }
}
```

This ensures save operations never fail from the user's perspective, even if durable persistence is temporarily unavailable.

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:122-137](), [apps/webuiapps/src/lib/characterManager.ts:225-236](), [apps/webuiapps/src/lib/modManager.ts:252-263]()

---

## Configuration Initialization Flow

### Application Startup

```mermaid
sequenceDiagram
    participant App
    participant LLMClient
    participant CharMgr as CharacterManager
    participant ModMgr as ModManager
    participant API
    participant FS as Filesystem
    participant LS as localStorage
    
    Note over App: Application starts
    
    App->>LLMClient: loadConfig()
    LLMClient->>API: GET /api/llm-config
    API->>FS: Read ~/.openroom/config.json
    FS-->>API: { llm, imageGen }
    API-->>LLMClient: config data
    LLMClient->>LS: Cache config
    LLMClient-->>App: LLMConfig
    
    App->>CharMgr: loadCharacterCollection()
    CharMgr->>API: GET /api/characters
    API->>FS: Read ~/.openroom/characters.json
    FS-->>API: CharacterCollection
    API-->>CharMgr: collection data
    CharMgr->>LS: Cache collection
    CharMgr-->>App: CharacterCollection
    
    App->>ModMgr: loadModCollection()
    ModMgr->>API: GET /api/mods
    API->>FS: Read ~/.openroom/mods.json
    FS-->>API: ModCollection
    API-->>ModMgr: collection data
    ModMgr->>LS: Cache collection
    ModMgr-->>App: ModCollection
    
    Note over App: All configs cached,<br/>app ready to run
```

After initialization, all subsequent reads use `loadConfigSync()` / `loadCollectionSync()` to access cached data without async overhead.

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:97-116](), [apps/webuiapps/src/lib/characterManager.ts:196-210](), [apps/webuiapps/src/lib/modManager.ts:223-237]()

---

# Page: Chat History Persistence

# Chat History Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/lib/__tests__/chatHistoryStorage.test.ts](apps/webuiapps/src/lib/__tests__/chatHistoryStorage.test.ts)
- [apps/webuiapps/src/lib/chatHistoryStorage.ts](apps/webuiapps/src/lib/chatHistoryStorage.ts)

</details>



This document describes the chat history persistence system, which stores conversation data for each character-mod session in both the filesystem (via backend API) and browser localStorage. The system maintains two parallel data structures: `DisplayMessage[]` for rendering the UI and `ChatMessage[]` for maintaining LLM conversation context.

For information about other session-scoped data (app files, memories), see [File System API](#6.4). For details on how chat history is used during AI conversations, see [Conversation Loop](#4.2).

---

## Data Structures

The chat history persistence system uses two primary data structures to store conversation state.

### ChatHistoryData Structure

The top-level persistent data structure is `ChatHistoryData`, which wraps all chat-related state for a single session:

| Field | Type | Description |
|-------|------|-------------|
| `version` | `number` | Schema version (currently `1`) |
| `savedAt` | `number` | Timestamp of last save (Unix milliseconds) |
| `messages` | `DisplayMessage[]` | UI-friendly message list for rendering |
| `chatHistory` | `ChatMessage[]` | LLM-compatible conversation history |
| `suggestedReplies` | `string[]` (optional) | Agent-suggested quick replies |

### DisplayMessage Structure

The `DisplayMessage` type represents individual messages in the UI:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique message identifier |
| `role` | `'user' \| 'assistant' \| 'tool'` | Message source |
| `content` | `string` | Message text content |
| `imageUrl` | `string` (optional) | URL for generated images |

### Relationship to ChatMessage

The `ChatMessage` type (imported from `llmClient`) represents messages in the format required by LLM APIs. While `DisplayMessage` is optimized for UI rendering with IDs and image URLs, `ChatMessage` maintains the exact structure needed for API calls, including tool calls and function results.

**Data Structure Relationships**

```mermaid
graph TB
    CHD["ChatHistoryData<br/>(Persistent Container)"]
    DM["DisplayMessage[]<br/>(UI Rendering)"]
    CM["ChatMessage[]<br/>(LLM Context)"]
    SR["suggestedReplies[]<br/>(Quick Replies)"]
    
    CHD --> DM
    CHD --> CM
    CHD --> SR
    
    DM --> |"each has"| DMFields["id: string<br/>role: 'user'|'assistant'|'tool'<br/>content: string<br/>imageUrl?: string"]
    
    CM --> |"imported from"| LLMClient["llmClient.ts<br/>ChatMessage type"]
    
    CHD --> |"metadata"| Meta["version: 1<br/>savedAt: number"]
```

Sources: [apps/webuiapps/src/lib/chatHistoryStorage.ts:8-23]()

---

## Session-Based Isolation

Chat history is isolated per session using a session path constructed from character and mod IDs.

### Session Path Construction

The `buildSessionPath` function creates a unique identifier for each character-mod combination:

```typescript
function buildSessionPath(charId: string, modId: string): string {
  return `${charId}/${modId}`;
}
```

This session path is used to namespace all chat data, ensuring that different character-mod combinations maintain independent conversation histories.

### File System Location

Chat history files are stored in the following filesystem location:

```
~/.openroom/sessions/{charId}/{modId}/chat/chat.json
```

For example:
- Character: `aria`, Mod: `default` → `~/.openroom/sessions/aria/default/chat/chat.json`
- Character: `aria`, Mod: `adventure` → `~/.openroom/sessions/aria/adventure/chat/chat.json`

**Session Path Structure**

```mermaid
graph LR
    Root["~/.openroom/sessions/"]
    
    CharDir1["{charId}/"]
    CharDir2["{charId}/"]
    
    ModDir1["{modId}/"]
    ModDir2["{modId}/"]
    ModDir3["{modId}/"]
    
    ChatDir1["chat/"]
    ChatDir2["chat/"]
    ChatDir3["chat/"]
    
    ChatFile1["chat.json<br/>(ChatHistoryData)"]
    ChatFile2["chat.json<br/>(ChatHistoryData)"]
    ChatFile3["chat.json<br/>(ChatHistoryData)"]
    
    Root --> CharDir1
    Root --> CharDir2
    CharDir1 --> ModDir1
    CharDir1 --> ModDir2
    CharDir2 --> ModDir3
    ModDir1 --> ChatDir1
    ModDir2 --> ChatDir2
    ModDir3 --> ChatDir3
    ChatDir1 --> ChatFile1
    ChatDir2 --> ChatFile2
    ChatDir3 --> ChatFile3
```

Sources: [apps/webuiapps/src/lib/chatHistoryStorage.ts:26-28](), [apps/webuiapps/src/lib/chatHistoryStorage.ts:32-34]()

---

## Persistence Strategy

The system implements a dual-layer persistence strategy similar to other OpenRoom configuration data (see [Configuration Management](#6.2)).

### Dual Persistence Layers

| Layer | Location | Purpose | Priority |
|-------|----------|---------|----------|
| **Primary** | Filesystem (via API) | Durable storage in `~/.openroom/` | Source of truth |
| **Secondary** | Browser `localStorage` | Cache and offline fallback | Read fallback |

### API Endpoint

All chat history operations use the `/api/session-data` endpoint with query parameters:

```
/api/session-data?path={sessionPath}/chat/chat.json
```

The `apiUrl` helper function constructs these URLs:

```typescript
function apiUrl(sessionPath: string, file: string): string {
  return `${API_PATH}?path=${encodeURIComponent(`${sessionPath}/chat/${file}`)}`;
}
```

Where:
- `API_PATH` = `/api/session-data`
- `sessionPath` = `{charId}/{modId}`
- `file` = `chat.json`

**Persistence Architecture**

```mermaid
graph TB
    ChatPanel["ChatPanel Component"]
    
    subgraph "chatHistoryStorage Module"
        LoadFn["loadChatHistory(sessionPath)"]
        SaveFn["saveChatHistory(sessionPath, ...)"]
        ClearFn["clearChatHistory(sessionPath)"]
    end
    
    subgraph "API Layer"
        SessionDataAPI["/api/session-data<br/>Vite Plugin"]
    end
    
    subgraph "Storage Layers"
        FS["~/.openroom/sessions/<br/>{charId}/{modId}/chat/chat.json"]
        LS["localStorage<br/>(Cache)"]
    end
    
    ChatPanel --> LoadFn
    ChatPanel --> SaveFn
    ChatPanel --> ClearFn
    
    LoadFn --> |"GET"| SessionDataAPI
    SaveFn --> |"POST"| SessionDataAPI
    ClearFn --> |"DELETE"| SessionDataAPI
    
    SessionDataAPI --> FS
    
    LoadFn -.-> |"fallback read"| LS
    SaveFn -.-> |"cache write"| LS
    ClearFn -.-> |"cache clear"| LS
```

Sources: [apps/webuiapps/src/lib/chatHistoryStorage.ts:30-34]()

---

## Load Operation

The `loadChatHistory` function retrieves chat history for a session, attempting the API first and falling back to localStorage.

### Load Flow

```mermaid
graph TD
    Start["loadChatHistory(sessionPath)"]
    FetchAPI["Fetch GET<br/>/api/session-data?path=..."]
    CheckOK{"Response<br/>OK?"}
    ParseJSON["Parse JSON"]
    CheckVersion{"version === 1?"}
    ReturnAPI["Return ChatHistoryData<br/>from API"]
    CatchError["Catch Exception"]
    ReturnNull["Return null"]
    
    Start --> FetchAPI
    FetchAPI --> CheckOK
    CheckOK --> |"Yes"| ParseJSON
    CheckOK --> |"No"| ReturnNull
    ParseJSON --> CheckVersion
    CheckVersion --> |"Yes"| ReturnAPI
    CheckVersion --> |"No"| ReturnNull
    FetchAPI -.-> |"Network Error"| CatchError
    CatchError --> ReturnNull
```

### Implementation Details

The load function implements the following logic:

1. **Attempt API fetch**: Issue a GET request to `/api/session-data?path={sessionPath}/chat/chat.json`
2. **Validate response**: Check if response is OK and data has `version: 1`
3. **Return data**: If valid, return the parsed `ChatHistoryData`
4. **Handle errors**: Catch any exceptions (network failures, CORS, etc.)
5. **Return null**: If API fails or data is invalid, return `null`

The function signature:

```typescript
async function loadChatHistory(sessionPath: string): Promise<ChatHistoryData | null>
```

### Deprecated Synchronous Load

A deprecated function `loadChatHistorySync` exists for backward compatibility but always returns `null`:

```typescript
/** @deprecated kept for backward compat, always returns null now */
function loadChatHistorySync(_sessionPath: string): ChatHistoryData | null {
  return null;
}
```

Sources: [apps/webuiapps/src/lib/chatHistoryStorage.ts:36-49](), [apps/webuiapps/src/lib/chatHistoryStorage.ts:51-54]()

---

## Save Operation

The `saveChatHistory` function persists chat state to the backend API (which writes to the filesystem).

### Save Flow

```mermaid
graph TD
    Start["saveChatHistory(sessionPath,<br/>messages, chatHistory, suggestedReplies)"]
    BuildData["Build ChatHistoryData<br/>version: 1<br/>savedAt: Date.now()"]
    FetchPost["POST to /api/session-data<br/>Content-Type: application/json<br/>Body: JSON.stringify(data)"]
    Success["Save Complete"]
    CatchError["Catch Exception<br/>(silently ignore)"]
    
    Start --> BuildData
    BuildData --> FetchPost
    FetchPost --> Success
    FetchPost -.-> |"Network Error"| CatchError
    CatchError --> Success
```

### Implementation Details

The save function:

1. **Constructs payload**: Creates a `ChatHistoryData` object with current timestamp
2. **Issues POST**: Sends JSON to `/api/session-data?path={sessionPath}/chat/chat.json`
3. **Ignores errors**: If the POST fails (network error, API unavailable), the error is silently ignored

The function signature:

```typescript
async function saveChatHistory(
  sessionPath: string,
  messages: DisplayMessage[],
  chatHistory: ChatMessage[],
  suggestedReplies?: string[],
): Promise<void>
```

### Error Handling

Save operations use a fire-and-forget pattern with silent error suppression. This design decision ensures that network failures do not interrupt the user experience. The try-catch block at [apps/webuiapps/src/lib/chatHistoryStorage.ts:70-78]() catches all exceptions and continues execution.

Sources: [apps/webuiapps/src/lib/chatHistoryStorage.ts:56-79]()

---

## Clear Operation

The `clearChatHistory` function removes all chat history for a session.

### Clear Flow

```mermaid
graph TD
    Start["clearChatHistory(sessionPath)"]
    FetchDelete["DELETE to /api/session-data<br/>?path={sessionPath}/chat/chat.json"]
    Success["Clear Complete"]
    CatchError["Catch Exception<br/>(silently ignore)"]
    
    Start --> FetchDelete
    FetchDelete --> Success
    FetchDelete -.-> |"Network Error"| CatchError
    CatchError --> Success
```

### Implementation Details

The clear function:

1. **Issues DELETE**: Sends DELETE request to `/api/session-data?path={sessionPath}/chat/chat.json`
2. **Ignores errors**: If the DELETE fails, the error is silently ignored

The function signature:

```typescript
async function clearChatHistory(sessionPath: string): Promise<void>
```

Like the save operation, the clear operation uses silent error suppression to ensure robustness.

Sources: [apps/webuiapps/src/lib/chatHistoryStorage.ts:81-87]()

---

## API Integration

The chat history storage module integrates with the session data API endpoint provided by the Vite plugin backend.

### HTTP Methods

| Method | URL Pattern | Purpose | Request Body |
|--------|-------------|---------|--------------|
| GET | `/api/session-data?path={sessionPath}/chat/chat.json` | Load history | None |
| POST | `/api/session-data?path={sessionPath}/chat/chat.json` | Save history | `ChatHistoryData` JSON |
| DELETE | `/api/session-data?path={sessionPath}/chat/chat.json` | Clear history | None |

### Request/Response Examples

**Load Request (GET)**
```
GET /api/session-data?path=aria%2Fdefault%2Fchat%2Fchat.json
```

**Save Request (POST)**
```
POST /api/session-data?path=aria%2Fdefault%2Fchat%2Fchat.json
Content-Type: application/json

{
  "version": 1,
  "savedAt": 1704067200000,
  "messages": [...],
  "chatHistory": [...],
  "suggestedReplies": [...]
}
```

**Clear Request (DELETE)**
```
DELETE /api/session-data?path=aria%2Fdefault%2Fchat%2Fchat.json
```

**Code-to-API Mapping**

```mermaid
graph TB
    subgraph "chatHistoryStorage.ts Functions"
        BuildSession["buildSessionPath(charId, modId)<br/>→ '{charId}/{modId}'"]
        ApiURL["apiUrl(sessionPath, 'chat.json')<br/>→ '/api/session-data?path=...'"]
        Load["loadChatHistory(sessionPath)<br/>→ GET request"]
        Save["saveChatHistory(sessionPath, ...)<br/>→ POST request"]
        Clear["clearChatHistory(sessionPath)<br/>→ DELETE request"]
    end
    
    subgraph "Backend API"
        SessionDataPlugin["/api/session-data<br/>sessionDataPlugin<br/>(Vite Plugin)"]
    end
    
    subgraph "Filesystem"
        ChatFile["~/.openroom/sessions/<br/>{charId}/{modId}/chat/chat.json"]
    end
    
    BuildSession --> ApiURL
    ApiURL --> Load
    ApiURL --> Save
    ApiURL --> Clear
    
    Load --> |"GET"| SessionDataPlugin
    Save --> |"POST"| SessionDataPlugin
    Clear --> |"DELETE"| SessionDataPlugin
    
    SessionDataPlugin --> ChatFile
```

Sources: [apps/webuiapps/src/lib/chatHistoryStorage.ts:26-34]()

---

## Usage Patterns

The chat history storage module is primarily used by the ChatPanel component to maintain conversation state across sessions.

### Typical Usage Flow

1. **On session mount**: Call `loadChatHistory(sessionPath)` to restore previous conversation
2. **After each message**: Call `saveChatHistory(sessionPath, messages, chatHistory, suggestedReplies)` to persist state
3. **On session reset**: Call `clearChatHistory(sessionPath)` to wipe conversation history

### Integration Points

The following components and modules interact with chat history storage:

| Component/Module | Usage |
|------------------|-------|
| ChatPanel | Loads history on mount, saves after messages, clears on reset |
| runConversation | Appends new messages to `chatHistory` array before saving |
| Character System | Session path includes `charId` for character isolation |
| Mod System | Session path includes `modId` for mod isolation |

Sources: [apps/webuiapps/src/lib/chatHistoryStorage.ts:1-87]()

---

## Testing

The test suite validates all persistence operations including API success cases, failure handling, and localStorage fallback behavior.

### Test Coverage

| Test Category | Coverage |
|---------------|----------|
| Load operations | API success, API failure, localStorage fallback, empty state |
| Save operations | API success, API failure, localStorage persistence |
| Clear operations | API success, API failure, localStorage removal |
| Session paths | Path construction, URL encoding |
| Version validation | Schema version checking, invalid version rejection |

### Key Test Scenarios

The test file [apps/webuiapps/src/lib/__tests__/chatHistoryStorage.test.ts]() verifies:

- **Load with API success**: Data loaded from API
- **Load with API failure**: Falls back to localStorage (if previously cached)
- **Load with both unavailable**: Returns `null`
- **Save success**: Data persisted to both API and localStorage
- **Save with API failure**: Data still saved to localStorage
- **Clear success**: Data removed from both locations
- **Clear with API failure**: Data still removed from localStorage

Sources: [apps/webuiapps/src/lib/__tests__/chatHistoryStorage.test.ts:1-181]()

---

# Page: File System API

# File System API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/lib/diskStorage.ts](apps/webuiapps/src/lib/diskStorage.ts)
- [apps/webuiapps/src/lib/modManager.ts](apps/webuiapps/src/lib/modManager.ts)
- [apps/webuiapps/vite.config.ts](apps/webuiapps/vite.config.ts)

</details>



## Purpose and Scope

The File System API provides session-scoped file storage operations for VibeApps and the AI agent. It consists of a client-side module (`diskStorage.ts`) and a server-side API endpoint (`/api/session-data`) that persist files to `~/.openroom/sessions/{charId}/{modId}/apps/`. All file operations are automatically scoped to the current session, ensuring data isolation between different character-mod combinations.

For information about how sessions are identified and structured, see [Session-based Storage](#6.1). For the broader persistence architecture, see [Data Persistence](#6).

---

## Architecture Overview

The File System API implements a client-server architecture where the client module abstracts HTTP requests to the backend API, which performs actual file I/O operations.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer - diskStorage.ts"
        Client["diskStorage Module"]
        ListFiles["listFiles(dirPath)"]
        GetFile["getFile(filePath)"]
        PutText["putTextFilesByJSON(files)"]
        PutBinary["putBinaryFile(path, base64, mime)"]
        DeleteFiles["deleteFilesByPaths(paths)"]
        SearchFiles["searchFiles(query)"]
        
        Client --> ListFiles
        Client --> GetFile
        Client --> PutText
        Client --> PutBinary
        Client --> DeleteFiles
        Client --> SearchFiles
    end
    
    subgraph "API Layer - vite.config.ts"
        SessionAPI["/api/session-data"]
        SessionReset["/api/session-reset"]
        
        ListAction["GET ?action=list"]
        ReadAction["GET ?path=..."]
        WriteAction["POST ?path=..."]
        DeleteAction["DELETE ?path=..."]
        ResetAction["DELETE /api/session-reset"]
        
        SessionAPI --> ListAction
        SessionAPI --> ReadAction
        SessionAPI --> WriteAction
        SessionAPI --> DeleteAction
        SessionReset --> ResetAction
    end
    
    subgraph "Storage Layer - Filesystem"
        SessionDir["~/.openroom/sessions/"]
        CharModDir["{charId}/{modId}/"]
        AppsDir["apps/"]
        Files["user files"]
        
        SessionDir --> CharModDir
        CharModDir --> AppsDir
        AppsDir --> Files
    end
    
    ListFiles -->|"HTTP GET"| ListAction
    GetFile -->|"HTTP GET"| ReadAction
    PutText -->|"HTTP POST"| WriteAction
    PutBinary -->|"HTTP POST"| WriteAction
    DeleteFiles -->|"HTTP DELETE"| DeleteAction
    SearchFiles -->|"HTTP GET + filter"| ListAction
    
    ListAction -->|"fs.readdirSync()"| AppsDir
    ReadAction -->|"fs.readFileSync()"| Files
    WriteAction -->|"fs.writeFileSync()"| Files
    DeleteAction -->|"fs.unlinkSync()"| Files
    ResetAction -->|"fs.rmSync(recursive)"| CharModDir
```

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:1-150](), [apps/webuiapps/vite.config.ts:76-234]()

---

## File Operations

The API supports six primary operations, each mapped to specific HTTP methods and actions.

### Operations Table

| Operation | Function | HTTP Method | Action Param | Purpose |
|-----------|----------|-------------|--------------|---------|
| List Directory | `listFiles(dirPath)` | GET | `action=list` | Enumerate files in a directory |
| Read File | `getFile(filePath)` | GET | - | Read file contents (text or JSON) |
| Write Text | `putTextFilesByJSON(files)` | POST | - | Write one or more text files |
| Write Binary | `putBinaryFile(path, base64, mime)` | POST | - | Write binary file from base64 |
| Delete Files | `deleteFilesByPaths(paths)` | DELETE | - | Remove files |
| Search Files | `searchFiles(query)` | GET | `action=list` | Find files by name pattern |

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:32-149](), [apps/webuiapps/vite.config.ts:80-198]()

### Operation Details

#### List Files

Lists all files and subdirectories in a given directory path.

**Client Function:** [apps/webuiapps/src/lib/diskStorage.ts:35-49]()
```typescript
listFiles(dirPath: string): Promise<{
  files: Array<{ path: string; type: number; size?: number }>;
  not_exists: boolean;
}>
```

**Server Implementation:** [apps/webuiapps/vite.config.ts:98-118]()

Returns an array of entries where `type` is `1` for directories and `0` for files. The `path` field contains the full relative path from the apps directory.

#### Read File

Reads file contents and automatically parses JSON if the content is valid JSON.

**Client Function:** [apps/webuiapps/src/lib/diskStorage.ts:54-68]()
```typescript
getFile(filePath: string): Promise<unknown>
```

**Server Implementation:** [apps/webuiapps/vite.config.ts:120-152]()

For binary files (images, videos), the server detects the file extension and sets appropriate MIME types [apps/webuiapps/vite.config.ts:124-142](). Binary content is returned as a Buffer, while text content is UTF-8 decoded.

#### Write Text Files

Batch writes multiple text files in a single operation.

**Client Function:** [apps/webuiapps/src/lib/diskStorage.ts:74-91]()
```typescript
putTextFilesByJSON(data: {
  files: Array<{ path?: string; name?: string; content?: string }>;
}): Promise<void>
```

**Server Implementation:** [apps/webuiapps/vite.config.ts:154-180]()

Creates parent directories automatically using `fs.mkdirSync(dir, { recursive: true })` [apps/webuiapps/vite.config.ts:161]().

#### Write Binary File

Writes binary data (images, videos) from base64-encoded content.

**Client Function:** [apps/webuiapps/src/lib/diskStorage.ts:99-114]()
```typescript
putBinaryFile(filePath: string, base64: string, mimeType: string): Promise<void>
```

Decodes base64 to binary before sending [apps/webuiapps/src/lib/diskStorage.ts:104-108](). The server detects binary content by checking the `Content-Type` header [apps/webuiapps/vite.config.ts:162-171]().

#### Delete Files

Deletes multiple files by path.

**Client Function:** [apps/webuiapps/src/lib/diskStorage.ts:116-125]()
```typescript
deleteFilesByPaths(data: { file_paths: string[] }): Promise<void>
```

**Server Implementation:** [apps/webuiapps/vite.config.ts:182-194]()

Silently ignores missing files [apps/webuiapps/vite.config.ts:184-186]().

#### Search Files

Searches files by name pattern (case-insensitive substring match).

**Client Function:** [apps/webuiapps/src/lib/diskStorage.ts:130-149]()
```typescript
searchFiles(data: { query: string }): Promise<unknown[]>
```

Implementation lists all files and filters by query string [apps/webuiapps/src/lib/diskStorage.ts:133-144]().

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:32-149](), [apps/webuiapps/vite.config.ts:80-198]()

---

## Path Scoping and Sanitization

All file paths are automatically scoped to the current session and sanitized to prevent directory traversal attacks.

### Path Transformation Flow

```mermaid
graph LR
    subgraph "Client - diskStorage.ts"
        UserPath["User provides path<br/>e.g., 'notes/file.txt'"]
        GetSession["getSessionPath()<br/>→ '{charId}/{modId}'"]
        BuildURL["apiUrl() function<br/>constructs API URL"]
    end
    
    subgraph "Path Construction Logic"
        StripSlash["Strip leading '/'"]
        CheckPrefix["Check if starts<br/>with 'apps/'"]
        AddPrefix["Add 'apps/' prefix<br/>if needed"]
        FullPath["Full path:<br/>'{charId}/{modId}/apps/notes/file.txt'"]
    end
    
    subgraph "Server - sessionDataPlugin"
        ExtractPath["Extract 'path' param<br/>from query string"]
        Sanitize["Sanitize path:<br/>- Allow [a-zA-Z0-9_-./<br/>- Strip '..' sequences"]
        JoinPath["join(SESSIONS_DIR, safePath)"]
        FinalPath["~/.openroom/sessions/<br/>{charId}/{modId}/apps/notes/file.txt"]
    end
    
    UserPath --> GetSession
    GetSession --> BuildURL
    BuildURL --> StripSlash
    StripSlash --> CheckPrefix
    CheckPrefix -->|"No 'apps/' prefix"| AddPrefix
    CheckPrefix -->|"Has 'apps/' prefix"| FullPath
    AddPrefix --> FullPath
    
    FullPath -->|"HTTP request"| ExtractPath
    ExtractPath --> Sanitize
    Sanitize --> JoinPath
    JoinPath --> FinalPath
```

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:12-29](), [apps/webuiapps/vite.config.ts:83-95]()

### Path Construction Details

#### Client-Side Path Building

The `apiUrl()` function [apps/webuiapps/src/lib/diskStorage.ts:13-29]() constructs API URLs with session scoping:

1. **Get Session Path:** Calls `getSessionPath()` to retrieve `{charId}/{modId}` [apps/webuiapps/src/lib/diskStorage.ts:14]()
2. **Strip Leading Slash:** Normalizes user input [apps/webuiapps/src/lib/diskStorage.ts:16]()
3. **Check Prefix:** Detects if path already starts with `apps/` [apps/webuiapps/src/lib/diskStorage.ts:18]()
4. **Add Prefix:** Prepends `apps/` if not present [apps/webuiapps/src/lib/diskStorage.ts:20-25]()
5. **Encode:** URL-encodes the final path [apps/webuiapps/src/lib/diskStorage.ts:26]()

#### Server-Side Sanitization

The server sanitizes paths to prevent security vulnerabilities [apps/webuiapps/vite.config.ts:93-95]():

```typescript
const safePath = relPath.replace(/[^a-zA-Z0-9_\-./]/g, '_').replace(/\.\./g, '');
const filePath = join(SESSIONS_DIR, safePath);
```

- **Character Whitelist:** Only allows alphanumeric, underscore, hyphen, dot, and forward slash
- **Directory Traversal Prevention:** Strips all `..` sequences
- **Path Join:** Uses Node.js `path.join()` to construct absolute path safely

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:12-29](), [apps/webuiapps/vite.config.ts:83-95]()

---

## Binary vs Text File Handling

The API differentiates between text and binary files based on MIME types and file extensions.

### File Type Detection

```mermaid
graph TB
    subgraph "Write Operations"
        WriteRequest["POST /api/session-data"]
        CheckContentType["Check Content-Type header"]
        IsBinary{"Starts with<br/>'image/' or 'video/'<br/>or 'application/octet-stream'?"}
        WriteBinary["fs.writeFileSync(path, buffer)"]
        WriteText["fs.writeFileSync(path, string, 'utf-8')"]
        
        WriteRequest --> CheckContentType
        CheckContentType --> IsBinary
        IsBinary -->|"Yes"| WriteBinary
        IsBinary -->|"No"| WriteText
    end
    
    subgraph "Read Operations"
        ReadRequest["GET /api/session-data"]
        GetExtension["Extract file extension"]
        CheckExtension{"Extension in<br/>binaryMimes?"}
        ReadBinary["Read as Buffer<br/>Set image/video MIME"]
        ReadText["Read as UTF-8 string"]
        
        ReadRequest --> GetExtension
        GetExtension --> CheckExtension
        CheckExtension -->|"Yes"| ReadBinary
        CheckExtension -->|"No"| ReadText
    end
```

**Sources:** [apps/webuiapps/vite.config.ts:120-180]()

### Binary MIME Types

The server recognizes the following binary file extensions [apps/webuiapps/vite.config.ts:124-133]():

| Extension | MIME Type |
|-----------|-----------|
| `png` | `image/png` |
| `jpg`, `jpeg` | `image/jpeg` |
| `gif` | `image/gif` |
| `webp` | `image/webp` |
| `svg` | `image/svg+xml` |
| `mp4` | `video/mp4` |
| `webm` | `video/webm` |

**Write Operations:** Server checks `Content-Type` header to determine binary vs text [apps/webuiapps/vite.config.ts:162-171]()

**Read Operations:** Server sets appropriate `Content-Type` and returns raw Buffer for binary files [apps/webuiapps/vite.config.ts:135-142]()

**Sources:** [apps/webuiapps/vite.config.ts:124-142](), [apps/webuiapps/vite.config.ts:162-171]()

---

## Session Reset

The API provides a session reset endpoint to delete all files for a specific character-mod combination.

**Endpoint:** `/api/session-reset`  
**Method:** `DELETE`  
**Parameters:** `path={charId}/{modId}`

**Implementation:** [apps/webuiapps/vite.config.ts:200-231]()

This endpoint recursively removes the entire session directory using `fs.rmSync(targetDir, { recursive: true, force: true })` [apps/webuiapps/vite.config.ts:223](). This is called when starting a new chat session to ensure clean state.

**Sources:** [apps/webuiapps/vite.config.ts:200-231]()

---

## Error Handling

All operations implement graceful error handling with fallback behavior.

### Error Handling Patterns

| Operation | Error Behavior |
|-----------|----------------|
| `listFiles()` | Returns `{ files: [], not_exists: true }` on failure [apps/webuiapps/src/lib/diskStorage.ts:44]() |
| `getFile()` | Returns `null` on failure [apps/webuiapps/src/lib/diskStorage.ts:66]() |
| `putTextFilesByJSON()` | Logs warning, continues with other files [apps/webuiapps/src/lib/diskStorage.ts:87]() |
| `putBinaryFile()` | Throws exception (not caught) |
| `deleteFilesByPaths()` | Silently ignores failures [apps/webuiapps/src/lib/diskStorage.ts:121]() |
| `searchFiles()` | Returns empty array on failure [apps/webuiapps/src/lib/diskStorage.ts:147]() |

**Server Errors:** All server endpoints return HTTP 500 with JSON error object: `{ error: String(err) }` [apps/webuiapps/vite.config.ts:114-115](), [apps/webuiapps/vite.config.ts:148-150](), [apps/webuiapps/vite.config.ts:175-177]()

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:1-150](), [apps/webuiapps/vite.config.ts:76-234]()

---

## Usage Context

The File System API is used by:

1. **VibeApps:** Store app-specific data (see [Data Storage and Repositories](#7.3))
2. **AI Agent Tools:** File operation tools (`read_file`, `write_file`, etc.) use this API (see [Tool Execution System](#5.2))
3. **Image Generation:** Save generated images to session storage (see [Image Generation](#5.3))

All operations are automatically scoped to the active session path (see [Session-based Storage](#6.1)), ensuring data isolation between different character-mod combinations.

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:1-8]()

---

# Page: VibeApp Platform

# VibeApp Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/lib/fileTools.ts](apps/webuiapps/src/lib/fileTools.ts)
- [apps/webuiapps/src/lib/vibeContainerMock.ts](apps/webuiapps/src/lib/vibeContainerMock.ts)

</details>



The VibeApp Platform is the micro-frontend architecture that enables independent mini-applications (VibeApps) to run in isolated iframes within the OpenRoom desktop environment. Each VibeApp is a self-contained React application that communicates with the AI agent through a structured message-passing system.

This page introduces the platform architecture, isolation model, and core contracts that all VibeApps must satisfy.

For detailed implementation, see the child pages:
- Runtime isolation, iframe architecture, and app registration → Page 7.1
- Lifecycle state machine and postMessage-based communication → Page 7.2
- Repository pattern and file storage integration → Page 7.3

For the AI workflow that generates VibeApp code, see Page 8.

## Development Modes

The VibeApp Platform supports two development modes through the `vibeContainerMock` system.

### Standalone Mode

VibeApps can run independently outside the Shell for faster development iteration:
- File operations delegated to `diskStorage` (IndexedDB)
- Actions communicate via local event bus
- No iframe isolation (runs in main window)
- `initVibeApp()` returns `mockManager` instead of real SDK

### Integrated Mode

Production mode where apps run inside the Shell:
- Full iframe isolation with `postMessage` communication
- Real `@gui/vibe-container` SDK integration
- Session-scoped file storage
- Window lifecycle managed by Shell

The mock system transparently handles both modes, allowing apps to be developed and tested standalone before integration into the Shell.

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:1-11](), [apps/webuiapps/src/lib/vibeContainerMock.ts:237-331]()

---

## Platform Architecture

The VibeApp Platform implements a micro-frontend architecture where each app runs in a separate `iframe` with complete runtime isolation. The host application (Shell) manages window lifecycle, routing, and message brokering between apps and the AI agent.

### Isolation Model

Each VibeApp has:
- **Independent JavaScript runtime** — No shared global state with the host
- **Separate DOM tree** — Complete CSS isolation
- **Own React instance** — Independent component lifecycle
- **Scoped file storage** — Data isolated by character and mod context

### Communication Model

All cross-boundary communication uses `postMessage` through the `@/lib` abstraction layer. VibeApps communicate with:
- **The AI Agent** — Through action dispatching and agent action listeners
- **The Host Shell** — Through lifecycle reporting and window control
- **File Storage** — Through the repository pattern with session-scoped paths

Direct imports from `@gui/vibe-container` are prohibited. The `@/lib` module provides the only sanctioned API surface.

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:1-331]()

---

## Host and App Structure

**VibeApp Platform: Host, Registry, and Communication Flow**

```mermaid
graph TB
    subgraph Shell["Shell (Host Application)"]
        WindowMgr["WindowManager\nopenWindow/closeWindow"]
        Registry["APP_STATIC_REGISTRY\nappRegistry.ts"]
        Router["Route Table\nrouters/index.tsx"]
        
        WindowMgr --> Registry
        WindowMgr --> Router
    end
    
    subgraph Agent["AI Agent (ChatPanel)"]
        RunConv["runConversation\nmulti-turn tool loop"]
        ToolExec["Tool Execution\napp_action tool"]
        DispatchAction["dispatchAgentAction\nvibeContainerMock.ts:104-211"]
        
        RunConv --> ToolExec
        ToolExec --> DispatchAction
    end
    
    subgraph IframeA["iframe: VibeApp (e.g., Diary)"]
        IndexA["index.tsx\nreportLifecycle"]
        ComponentsA["React Components\nUI + State"]
        RepositoriesA["repositories/\nCRUD wrappers"]
        ActionsA["actions/\nconstants.ts + handlers"]
        LibA["@/lib\nvibeContainerMock wrapper"]
        
        IndexA --> LibA
        ComponentsA --> LibA
        RepositoriesA --> LibA
        ActionsA --> LibA
    end
    
    subgraph FileSystem["Session Storage"]
        DiskStorage["diskStorage (IndexedDB)\ngetFile/putTextFilesByJSON"]
        SessionPath["~/.openroom/sessions/\n{charId}/{modId}/apps/{AppName}/"]
    end
    
    WindowMgr -->|"iframe src route"| IndexA
    DispatchAction -->|"postMessage\n{action_type, params}"| LibA
    LibA -->|"sendAgentMessage\n{action_result}"| DispatchAction
    
    RepositoriesA -->|"createAppFileApi"| DiskStorage
    DiskStorage -->|"scoped to session"| SessionPath
    
    IndexA -->|"AppLifecycle enum\nLOADING→DOM_READY→LOADED"| WindowMgr
```

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:15-22](), [apps/webuiapps/src/lib/vibeContainerMock.ts:104-211](), [apps/webuiapps/src/lib/vibeContainerMock.ts:70-73]()

---

## Core Contracts

Every VibeApp must satisfy three platform-level contracts.

### 1. Lifecycle Reporting

The app's `index.tsx` must report lifecycle states using the `AppLifecycle` enum through `reportLifecycle` from `@/lib`. The state machine follows this sequence:

```
LOADING (1) → DOM_READY (2) → LOADED (3)    [success path]
LOADING (1) → DOM_READY (2) → ERROR (4)      [error path]
```

Additional states exist for cleanup: `UNLOADING (5)` and `DESTROYED (6)`.

Only `index.tsx` may call `reportLifecycle`. No other component should access this API.

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:15-22]()

### 2. Action System

Each app defines a unique `APP_ID` in `actions/constants.ts`. This identifier scopes all bidirectional communication:

| Direction | API | Purpose |
|---|---|---|
| App → Agent | `reportAction(APP_ID, actionType, params?)` | Notify Agent of user interactions |
| Agent → App | `useAgentActionListener(APP_ID, handler)` | Receive and handle Agent commands |

The action flow uses an event bus pattern:

**Agent → App Flow**
1. Agent calls `app_action` tool with `{app_id, action_type, params}`
2. `dispatchAgentAction` translates parameters and routes to app
3. `onAgentMessage` callbacks in the app's iframe receive the action
4. App handler processes the action and returns a result
5. `sendAgentMessage` sends `{action_result}` back to Agent

**App → Agent Flow**
1. User interacts with app UI
2. App calls `reportAction` to notify Agent
3. `sendAgentMessage` emits the user action
4. `userActionCallbacks` in the host forward to ChatPanel
5. Agent receives the action in the next conversation turn

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:49-68](), [apps/webuiapps/src/lib/vibeContainerMock.ts:104-211](), [apps/webuiapps/src/lib/vibeContainerMock.ts:216-219]()

### 3. File Storage via Repository Pattern

Apps store data as JSON files at session-scoped paths: `~/.openroom/sessions/{charId}/{modId}/apps/{AppName}/data/`. 

All file access must use `createAppFileApi(appName)` from `@/lib`, which handles path prefixing automatically. The file API supports four operations:

| Operation | Tool Name | Implementation |
|---|---|---|
| Read file | `file_read` | `getFile(file_path)` |
| Write file | `file_write` | `putTextFilesByJSON({files})` |
| List directory | `file_list` | `listFiles(path)` |
| Delete file | `file_delete` | `deleteFilesByPaths({file_paths})` |

Each app's `repositories/` directory wraps these primitives into typed CRUD interfaces. Components never call `@/lib` file APIs directly.

Sources: [apps/webuiapps/src/lib/fileTools.ts:89-179](), [apps/webuiapps/src/lib/vibeContainerMock.ts:244-281]()

---

## Key Boundaries

## Communication Boundaries

**Permitted and Prohibited Communication Patterns**

```mermaid
graph TB
    subgraph Prohibited["❌ Prohibited"]
        DirectVibe["Direct @gui/vibe-container imports"]
        RawPostMsg["Raw window.postMessage calls"]
        PathConcat["Manual path construction\n/nas/{AppName}/..."]
    end
    
    subgraph Allowed["✓ Required (@/lib APIs)"]
        ReportLC["reportLifecycle\n(AppLifecycle enum)"]
        ReportAct["reportAction\n(APP_ID, type, params)"]
        ListenAct["useAgentActionListener\n(APP_ID, handler)"]
        FileAPI["createAppFileApi\n(appName)"]
        VibeInfo["fetchVibeInfo\n(user/character/settings)"]
    end
    
    subgraph Runtime["Runtime Flow"]
        AgentTool["Agent\napp_action tool"]
        MockMgr["vibeContainerMock\nmockManager"]
        DiskStore["diskStorage\nIndexedDB"]
        
        AgentTool -->|"dispatchAgentAction"| MockMgr
        MockMgr -->|"onAgentMessage callbacks"| ListenAct
        ListenAct --> AppHandler["App Action Handler"]
        
        AppHandler --> ReportAct
        ReportAct -->|"sendAgentMessage"| MockMgr
        MockMgr -->|"userActionCallbacks"| AgentTool
        
        FileAPI -->|"getFile/putTextFilesByJSON"| DiskStore
        ReportLC -->|"lifecycle state"| MockMgr
    end
```

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:237-331](), [apps/webuiapps/src/lib/fileTools.ts:1-268]()

---

## Standard Directory Structure

Each VibeApp follows a standardized directory layout under `apps/webuiapps/src/pages/{AppName}/`:

| Path | Role | Required |
|---|---|---|
| `index.tsx` | Entry point; calls `reportLifecycle` only | ✓ |
| `components/` | React UI components | ✓ |
| `pages/` | Multi-page routing (optional) | |
| `store/` | State management (Context/Reducer) | ✓ |
| `actions/constants.ts` | `APP_ID` and action type definitions | ✓ |
| `actions/handlers.ts` | Action handler registration | ✓ |
| `repositories/` | Typed file CRUD wrappers | ✓ |
| `styles/` | CSS variables and CSS Modules | ✓ |
| `i18n/en.ts`, `i18n/zh.ts` | Translations (English + Chinese) | ✓ |
| `mock/` | TypeScript mock data for development | |
| `data/` | JSON seed data (deployed to session storage) | |
| `meta/guide.md` | App documentation (bilingual) | ✓ |
| `meta/meta.yaml` | App metadata (name, description, prompts) | ✓ |
| `types.ts` | Shared TypeScript type definitions | |

### Critical Files

**`actions/constants.ts`**
```typescript
export const APP_ID = 5; // Unique identifier
export const APP_NAME = 'Diary';

export const ACTION_TYPES = {
  CREATE_ENTRY: 'CREATE_ENTRY',
  UPDATE_ENTRY: 'UPDATE_ENTRY',
  // ...
};
```

**`repositories/{Collection}Repository.ts`**
```typescript
import { createAppFileApi } from '@/lib';

const fileAPI = createAppFileApi('Diary');

export async function createEntry(entry: DiaryEntry) {
  await fileAPI.writeFile(`data/entries/${entry.id}.json`, entry);
}
```

Sources: [apps/webuiapps/src/lib/vibeContainerMock.ts:244-281]()

---

## App Registration

Every VibeApp must be registered in two places in the host project before it is reachable:

1. **`src/lib/appRegistry.ts`** — An entry in `APP_STATIC_REGISTRY` describing the app's `APP_ID`, display name, description, and other metadata.
2. **`src/routers/index.tsx`** — A route entry that maps a URL path to the app's `index.tsx` component.

Registration is the final step of the [Creation Pipeline](#3.2) (Stage 06-integration) when an app is generated via the AI workflow.

Sources: [.claude/workflow/rules/app-definition.md:56-78]()

---

# Page: VibeApp Runtime Model

# VibeApp Runtime Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/lib/fileTools.ts](apps/webuiapps/src/lib/fileTools.ts)
- [apps/webuiapps/src/lib/vibeContainerMock.ts](apps/webuiapps/src/lib/vibeContainerMock.ts)

</details>



This page describes how VibeApps are structured and hosted: the isolation guarantees each app receives, how the host and apps exchange messages, and the two registration steps that make an app visible to the system. This page does not cover the app lifecycle state machine or the Agent communication protocol — those are in [App Lifecycle and Agent Communication](#2.2). Data storage and the repository pattern are covered in [Data Storage and Repositories](#2.3).

---

## Isolation Model

Every VibeApp runs inside a dedicated `iframe`. The host application renders one iframe per app. This boundary provides three independent isolation layers:

| Isolation Layer | What It Prevents |
|---|---|
| **JavaScript runtime** | Global variable collisions, prototype pollution across apps |
| **DOM** | Event listener leakage, DOM queries reaching outside the app |
| **Style scope** | CSS class names and CSS variable overrides from one app affecting another |

Apps have no programmatic mechanism to escape this boundary. Direct imports from `@gui/vibe-container` inside app code are prohibited; all host interaction must go through the `@/lib` wrapper, which mediates communication via `postMessage`.

Sources: [.claude/workflow/rules/app-definition.md:7-9]()

---

## The `@/lib` Communication Boundary

The following diagram maps runtime actors to their concrete code counterparts.

**Diagram: iframe Communication — Runtime Actors to Code Entities**

```mermaid
graph TD
    subgraph HOST["Host Browser (src/routers/, src/lib/)"]
        HOST_APP["Host Application"]
        REGISTRY["APP_STATIC_REGISTRY\n(src/lib/appRegistry.ts)"]
        ROUTER["routerList\n(src/routers/index.tsx)"]
        HOST_APP --> REGISTRY
        HOST_APP --> ROUTER
    end

    subgraph IFRAME["iframe per VibeApp (src/pages/{AppName}/)"]
        IDX["index.tsx\n(lifecycle entry point)"]
        COMP["React Components\n+ Hooks"]
        REPOS["repositories/\n(CRUD via createAppFileApi)"]
        ACTIONS["actions/\n(Agent-callable handlers)"]
        LIB["@/lib\n(postMessage wrapper)"]

        IDX -->|"reportLifecycle"| LIB
        COMP -->|"reportAction"| LIB
        COMP -->|"useAgentActionListener"| LIB
        REPOS --> LIB
        ACTIONS --> LIB
    end

    AGENT["Agent (External LLM)"]
    NAS["NAS Storage\n(apps/{AppName}/data/)"]

    HOST_APP <-->|"postMessage"| LIB
    AGENT <-->|"dispatches / receives actions"| LIB
    REPOS <-->|"createAppFileApi"| NAS
```

The key constraint is that **app code never imports from `@gui/vibe-container` directly**. Any call to lifecycle reporting, action dispatch, or file I/O must pass through `@/lib`. This enforces a single controlled boundary for all host interaction.

Sources: [.claude/workflow/rules/app-definition.md:7-9]()

---

## App Directory Layout

Each VibeApp lives entirely under `src/pages/{AppName}/`. The directory structure is prescribed:

```
src/pages/{AppName}/
├── components/         # UI components
├── pages/              # Sub-pages (optional)
├── store/              # Context / Reducer state management
├── actions/            # Agent-callable action definitions and handlers
├── styles/             # CSS variables and CSS Modules
├── i18n/               # Translations: index.ts + en.ts + zh.ts
├── mock/               # TypeScript mock data (dev only)
├── data/               # Seed data (pure JSON, deployed to NAS)
├── meta/               # guide.md + meta.yaml (bilingual)
├── index.tsx           # Entry point (lifecycle reporting only)
├── index.module.scss   # Entry styles
└── types.ts            # TypeScript type definitions
```

Key rules enforced by this layout:

- `index.tsx` is the **only file** that calls `reportLifecycle`. Components do not call it.
- Components do not call `@/lib` directly. All file I/O goes through `repositories/`.
- `data/` contains only pure JSON. `mock/` contains TypeScript exports for development use.
- The app must not display its own name internally — the host system renders that.

Sources: [.claude/workflow/rules/app-definition.md:56-78]()

---

## App Registry

The `APP_STATIC_REGISTRY` in `src/lib/appRegistry.ts` is the system-wide registry of all apps. Without an entry here, an app will not appear on the desktop, Agent actions will not be routed to it, and `OPEN_APP` will not list it.

Each entry has the following fields:

| Field | Type | Description |
|---|---|---|
| `appId` | `number` | Monotonically incrementing integer; determines action routing |
| `appName` | `string` | camelCase; **must match `APP_NAME` constant** in `actions/constants.ts` |
| `route` | `string` | kebab-case path; must match the route registered in `src/routers/index.tsx` |
| `displayName` | `string` | Human-readable name shown on the desktop |
| `sourceDir` | `string` | PascalCase; matches the directory name under `src/pages/` |
| `icon` | `string` | Lucide icon name (e.g. `'CheckSquare'`, `'Music'`) |
| `color` | `string` | Hex color for the desktop icon |
| `defaultSize` | `{ width: number, height: number }` | Default iframe dimensions |

The `appId` is assigned by incrementing from the last existing entry in `APP_STATIC_REGISTRY`. The `appName` value must be identical to `APP_NAME` in `actions/constants.ts` because the host uses it to route incoming Agent actions to the correct iframe.

Sources: [.claude/workflow/stages/06-integration.md:38-53]()

---

## Route Registration

Apps are loaded lazily. The route is registered in `src/routers/index.tsx` using `React.lazy`:

```typescript
const {AppName} = lazy(() => import('@/pages/{AppName}'));
// Added to routerList:
{ path: '/{app-name}', element: <React.Suspense fallback={<div>Loading...</div>}><{AppName} /></React.Suspense> }
```

Naming conventions:

| Item | Convention | Example |
|---|---|---|
| Route path | kebab-case | `/task-manager` |
| Component identifier | PascalCase | `TaskManager` |
| `appRegistry.route` | must match route path | `/task-manager` |
| `appRegistry.sourceDir` | must match `src/pages/` dir | `TaskManager` |

Sources: [.claude/workflow/stages/06-integration.md:26-34]()

---

## Registration Flow

The following diagram traces the two-step registration process that connects a new VibeApp to the runtime platform.

**Diagram: VibeApp Registration — Code Entities Involved**

```mermaid
flowchart TD
    SRCDIR["src/pages/{AppName}/\n(app source directory)"]

    STEP1["Step 1: Route Registration\nsrc/routers/index.tsx"]
    STEP2["Step 2: Registry Registration\nsrc/lib/appRegistry.ts\n→ APP_STATIC_REGISTRY"]

    SRCDIR --> STEP1
    SRCDIR --> STEP2

    STEP1 -->|"path: /{app-name}\ncomponent: {AppName}"| ROUTER["React Router\nlazy-loaded iframe entry"]
    STEP2 -->|"appId, appName, route\ndisplayName, sourceDir\nicon, color, defaultSize"| EFFECTS["Effects"]

    EFFECTS --> E1["Desktop icon visible"]
    EFFECTS --> E2["Agent actions routed via appId"]
    EFFECTS --> E3["OPEN_APP includes this app"]
    EFFECTS --> E4["appName matches APP_NAME\nin actions/constants.ts"]
```

Both registrations must be consistent: the `route` string in `APP_STATIC_REGISTRY` must be identical to the path in `routerList`, and `appName` must match `APP_NAME` exported from the app's `actions/constants.ts`.

Sources: [.claude/workflow/stages/06-integration.md:26-53]()

---

## i18n Requirement

No user-visible text may be hardcoded. All strings are surfaced through the `t()` function provided by the app's i18n namespace:

- Language is synchronized automatically via `fetchVibeInfo()`. Calling `i18n.changeLanguage()` manually is prohibited.
- Minimum required locales: `en.ts` and `zh.ts` under `i18n/`.
- Translation keys use nested namespaces (e.g., `player.play`).

The namespace identifier passed to `useTranslation('{appName}')` must match the app's camelCase name.

Sources: [.claude/workflow/rules/app-definition.md:82-98]()

---

# Page: App Lifecycle and Communication

# App Lifecycle and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)
- [apps/webuiapps/src/lib/fileTools.ts](apps/webuiapps/src/lib/fileTools.ts)
- [apps/webuiapps/src/lib/vibeContainerMock.ts](apps/webuiapps/src/lib/vibeContainerMock.ts)

</details>



This page documents the lifecycle states of VibeApps and the communication mechanisms that enable bidirectional interaction between apps and the AI agent. For information about the iframe-based runtime architecture, see [VibeApp Runtime Model](#7.1). For details on how apps persist and retrieve data, see [Data Storage and Repositories](#7.3).

---

## Overview

VibeApps operate within an event-driven communication model where:

1. **Apps run in isolated iframes** and communicate through a message-passing interface
2. **The AI agent** can trigger app actions via tool calls (agent-to-app direction)
3. **Apps can report user interactions** back to the agent (app-to-agent direction)
4. **OS-level events** (e.g., wallpaper changes) are broadcast to interested listeners

All communication is handled through the `vibeContainerMock` module, which implements a local event bus that replaces the real vibe-container SDK when apps run in standalone mode.

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:1-331]()

---

## App Lifecycle States

Apps progress through a defined set of lifecycle states tracked by the `AppLifecycle` enum:

| State | Value | Description |
|-------|-------|-------------|
| `LOADING` | 1 | Initial state when app iframe is being created |
| `DOM_READY` | 2 | DOM is ready, scripts are loading |
| `LOADED` | 3 | App is fully initialized and ready |
| `ERROR` | 4 | App encountered a fatal error during initialization |
| `UNLOADING` | 5 | App is being closed, cleanup in progress |
| `DESTROYED` | 6 | App iframe has been removed from DOM |

The lifecycle follows this typical flow:

```mermaid
stateDiagram-v2
    [*] --> LOADING: "Window opened"
    LOADING --> DOM_READY: "DOM initialized"
    DOM_READY --> LOADED: "App ready"
    DOM_READY --> ERROR: "Init failed"
    LOADED --> UNLOADING: "Window closed"
    ERROR --> UNLOADING: "Window closed"
    UNLOADING --> DESTROYED: "Cleanup complete"
    DESTROYED --> [*]
```

**Diagram: App Lifecycle State Transitions**

The lifecycle states are primarily used by the app framework itself. The main application (Shell and ChatPanel) does not directly track these states but interacts with apps through the communication layer regardless of lifecycle phase.

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:15-22]()

---

## Communication Architecture

The communication system is built on three independent event buses:

```mermaid
graph TB
    subgraph "ChatPanel (Agent Controller)"
        RunConv["runConversation<br/>(line 623)"]
        DispatchAction["dispatchAgentAction<br/>(line 874)"]
        UserActionListener["onUserAction listener<br/>(lines 552-580)"]
    end
    
    subgraph "vibeContainerMock Event Buses"
        AgentBus["agentMessageCallbacks<br/>Set&lt;AgentMessageCallback&gt;<br/>(line 54)"]
        UserBus["userActionCallbacks<br/>Set&lt;UserActionCallback&gt;<br/>(line 55)"]
        OSBus["osEventCallbacks<br/>Set&lt;OSEventCallback&gt;<br/>(line 60)"]
    end
    
    subgraph "App Iframe"
        AppLogic["App Component"]
        SendAgent["sendAgentMessage<br/>(line 284)"]
        OnAgent["onAgentMessage<br/>(line 298)"]
    end
    
    subgraph "OS Components"
        WinMgr["Window Manager"]
        OSActions["reportUserOsAction<br/>(line 224)"]
    end
    
    RunConv -->|"app_action tool"| DispatchAction
    DispatchAction -->|"dispatch(fullAction)"| AgentBus
    AgentBus -->|"notify"| OnAgent
    OnAgent --> AppLogic
    
    AppLogic -->|"user interaction"| SendAgent
    SendAgent --> UserBus
    UserBus -->|"notify"| UserActionListener
    UserActionListener -->|"process action"| RunConv
    
    WinMgr -->|"OPEN_APP/CLOSE_APP"| OSActions
    OSActions --> UserBus
    
    DispatchAction -->|"SET_WALLPAPER"| OSBus
```

**Diagram: Communication Flow Between Agent, Apps, and OS**

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:49-68](), [apps/webuiapps/src/components/ChatPanel/index.tsx:552-580, 850-894]()

---

## Agent-to-App Communication

### Action Dispatch Flow

When the AI agent executes an `app_action` tool call, the following sequence occurs:

1. **Tool execution** in `runConversation` extracts parameters and calls `resolveAppAction`
2. **Action resolution** looks up the app and validates the action type against `meta.yaml`
3. **Dispatch** calls `dispatchAgentAction` with the resolved action
4. **Window management** opens the target app window if not already open
5. **Parameter translation** transforms agent-friendly params to app-expected format (currently pass-through)
6. **Event broadcast** triggers all registered `onAgentMessage` callbacks with the action payload
7. **Result awaiting** waits up to 10 seconds for the app to call `sendAgentMessage` with `action_result`

```mermaid
sequenceDiagram
    participant Agent as "AI Agent<br/>(runConversation)"
    participant Registry as "appRegistry<br/>(resolveAppAction)"
    participant Dispatch as "dispatchAgentAction"
    participant WinMgr as "Window Manager"
    participant EventBus as "agentMessageCallbacks"
    participant App as "App Iframe"
    
    Agent->>Registry: "app_action tool call<br/>{app_name, action_type}"
    Registry-->>Agent: "{appId, actionType}"
    Agent->>Dispatch: "dispatchAgentAction({app_id, action_type, params})"
    
    Dispatch->>WinMgr: "Check if window open"
    alt "Window closed"
        WinMgr->>WinMgr: "openWindow(appId)"
        Note over Dispatch: "Wait 1500ms for mount"
    end
    
    Dispatch->>Dispatch: "translateActionParams()"
    Dispatch->>EventBus: "Broadcast action payload"
    EventBus->>App: "onAgentMessage callback"
    App->>App: "Process action"
    App->>EventBus: "sendAgentMessage({action_result})"
    EventBus-->>Dispatch: "Return result"
    Dispatch-->>Agent: "success/error message"
```

**Diagram: Agent-to-App Action Dispatch Sequence**

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:850-894](), [apps/webuiapps/src/lib/vibeContainerMock.ts:104-211]()

### OS-Level Actions

Actions with `app_id: 1` are handled directly by the communication layer without dispatching to apps:

| Action Type | Parameters | Behavior |
|-------------|-----------|----------|
| `OPEN_APP` | `{app_id: number}` | Calls `openWindow(targetAppId)` |
| `CLOSE_APP` | `{app_id: number}` | Calls `closeWindow(targetAppId)` |
| `SET_WALLPAPER` | `{wallpaper_url: string}` | Writes to `/wallpaper/state.json` and broadcasts OS event |

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:111-138]()

### Window Auto-Opening

The dispatch mechanism automatically opens app windows if they are not already visible when an action is targeted at them. This ensures the agent can interact with apps without requiring explicit `OPEN_APP` calls:

```typescript
// If the target App window is not open, automatically open it
const wins2 = getWins();
const isOpen = wins2.some((w) => w.appId === action.app_id);
if (!isOpen) {
  openWindow(action.app_id);
}
```

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:143-148]()

---

## App-to-Agent Communication

### User Action Reporting

Apps report user interactions by calling `sendAgentMessage` with an action payload. The ChatPanel listens for these events and queues them for processing:

```mermaid
graph LR
    subgraph "App Iframe"
        UserInput["User clicks/types"]
        AppLogic["App logic"]
        SendMsg["sendAgentMessage({<br/>app_action: {<br/>app_id, action_type,<br/>params, trigger_by: 1<br/>}})<br/>(line 284)"]
    end
    
    subgraph "vibeContainerMock"
        CheckToggle["Check isReportUserActionsEnabled()"]
        UserBus["userActionCallbacks"]
    end
    
    subgraph "ChatPanel"
        ActionQueue["actionQueueRef<br/>(line 522)"]
        Processor["processActionQueue<br/>(line 525)"]
        RunConv["runConversation"]
    end
    
    UserInput --> AppLogic
    AppLogic --> SendMsg
    SendMsg --> CheckToggle
    CheckToggle -->|"enabled"| UserBus
    CheckToggle -->|"disabled"| Discard["Discard (line 290)"]
    UserBus --> ActionQueue
    ActionQueue --> Processor
    Processor --> RunConv
```

**Diagram: App-to-Agent User Action Flow**

The reporting mechanism includes a global toggle (`isReportUserActionsEnabled()`) that allows disabling action reports during testing or when the agent should not be interrupted.

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:284-296](), [apps/webuiapps/src/components/ChatPanel/index.tsx:522-580]()

### Action Queue Processing

User actions from apps are queued and processed sequentially to prevent race conditions:

```typescript
const processActionQueue = useCallback(async () => {
  if (processingRef.current) return;
  processingRef.current = true;

  while (actionQueueRef.current.length > 0) {
    const actionMsg = actionQueueRef.current.shift()!;
    const cfg = configRef.current;
    if (!cfg?.apiKey) break;

    const newHistory: ChatMessage[] = [
      ...chatHistoryRef.current,
      { role: 'user', content: actionMsg },
    ];
    setChatHistory(newHistory);
    setLoading(true);
    try {
      await runConversation(newHistory, cfg);
    } catch (err) {
      logger.error('ChatPanel', 'User action error:', err);
    } finally {
      setLoading(false);
    }
  }
  processingRef.current = false;
}, []);
```

Each user action is converted to a formatted message like:
```
[User performed action in Notes (appName: notes)] action_type: CREATE_NOTE, params: {"title":"New Note"}
```

This message is added to the conversation history, triggering the agent to respond appropriately.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:525-549, 566-577]()

### Trigger Source Identification

Actions include a `trigger_by` field to distinguish their source:

| Value | Source | Description |
|-------|--------|-------------|
| `1` | User | Action was initiated by user interaction in the app |
| `2` | Agent | Action was dispatched by the AI agent |

This allows apps to handle actions differently based on their origin. For example, agent-triggered actions typically update the UI silently, while user-triggered actions generate reports back to the agent.

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:165, 230](), [apps/webuiapps/src/components/ChatPanel/index.tsx:570]()

---

## OS Event System

OS-level events are broadcast through a separate event bus for system-wide notifications:

```mermaid
graph TB
    subgraph "Event Sources"
        WallpaperAction["SET_WALLPAPER action<br/>(line 122)"]
        OtherOS["Future OS events"]
    end
    
    subgraph "vibeContainerMock"
        OSBus["osEventCallbacks<br/>Set&lt;OSEventCallback&gt;"]
        Broadcast["osEventCallbacks.forEach(cb => cb(event))"]
    end
    
    subgraph "Event Listeners"
        VideoPIP["VideoPIP Component"]
        Shell["Shell Component"]
        OtherListeners["Other UI components"]
    end
    
    WallpaperAction --> Broadcast
    OtherOS -.-> Broadcast
    Broadcast --> OSBus
    OSBus --> VideoPIP
    OSBus --> Shell
    OSBus --> OtherListeners
```

**Diagram: OS Event Broadcasting System**

Components subscribe to OS events using `onOSEvent`:

```typescript
export function onOSEvent(callback: OSEventCallback): () => void {
  osEventCallbacks.add(callback);
  return () => osEventCallbacks.delete(callback);
}
```

Currently, the only OS event is `SET_WALLPAPER`, which triggers when the agent changes the desktop wallpaper:

```typescript
osEventCallbacks.forEach((cb) => cb({ type: 'SET_WALLPAPER', wallpaper_url: url }));
```

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:58-68, 134]()

---

## Action Parameter Translation

The communication layer includes a translation mechanism to bridge between LLM-friendly parameter formats and app-expected formats. Currently, this is implemented as a pass-through:

```typescript
function translateActionParams(action: {
  app_id: number;
  action_type: string;
  params?: Record<string, string>;
}): Record<string, string> | undefined {
  return action.params;
}
```

### Historical Context

The translation layer was originally designed to handle cases where the LLM would provide high-level parameters (e.g., `{content: "...", title: "..."}`) and the translation would:

1. Write data to disk storage using file operations
2. Replace params with `{filePath: "apps/{appName}/data/xxx.json"}`
3. Append generated IDs to the action result

However, this approach was replaced with a clearer separation of concerns where:

- **File operations** (create, update, delete) are handled exclusively via file tools (`file_write`, `file_delete`)
- **Actions** are only used to notify apps to refresh their UI after file changes

The translation layer remains as a potential extension point for future parameter transformations.

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:75-93, 141, 150-157]()

---

## Mock Manager Implementation

The `mockManager` object provides a unified interface that mimics the real vibe-container SDK:

```mermaid
classDiagram
    class mockManager {
        +handshake() Promise
        +ready() Promise
        +listFiles(data) Promise~T~
        +getFile(data) Promise~T~
        +putTextFilesByJSON(data) Promise
        +deleteFilesByPaths(data) Promise
        +searchFiles(data) Promise~T~
        +sendAgentMessage(event) void
        +onAgentMessage(callback) Function
        +getUserInfo() Promise~UserInfoResponse~
        +getCharacterInfo() Promise~CharacterInfoResponse~
        +getSystemSettings() Promise~SystemSettingsResponse~
    }
    
    class diskStorage {
        +listFiles(path) Promise
        +getFile(filePath) Promise
        +putTextFilesByJSON(data) Promise
        +deleteFilesByPaths(data) Promise
        +searchFiles(data) Promise
    }
    
    class EventBuses {
        agentMessageCallbacks Set
        userActionCallbacks Set
        osEventCallbacks Set
    }
    
    mockManager --> diskStorage: "delegates file ops"
    mockManager --> EventBuses: "manages callbacks"
```

**Diagram: Mock Manager Structure**

Apps initialize the mock manager via:

```typescript
import { initVibeApp, getClientComManager } from '@/lib/vibeContainerMock';

// Initialize (returns mockManager)
const vibe = initVibeApp();

// Or get singleton instance
const manager = getClientComManager();
```

Both functions return the same `mockManager` instance, which routes all file operations to `diskStorage` and all messages to the event bus system.

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:239-331]()

### Audio URL Patching

The mock manager includes special handling for music app seed data, replacing local file paths with real streaming URLs:

```typescript
const AUDIO_URL_MAP: Record<string, string> = {
  '/music/midnight-dreams.mp3': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3',
  '/music/ocean-waves.mp3': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3',
  // ...
};
```

This patching occurs transparently during `putTextFilesByJSON` calls, ensuring apps receive valid audio URLs without needing external file hosting.

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:254-276]()

---

## Integration with Tool Execution

The communication system integrates with the AI agent's tool execution pipeline in the `runConversation` loop:

```mermaid
graph TB
    Start["Tool call: app_action"] --> Resolve["resolveAppAction(app_name, action_type)"]
    Resolve -->|"Error"| ReturnError["Return error to tool context"]
    Resolve -->|"Success"| Parse["Parse params JSON"]
    Parse --> Dispatch["dispatchAgentAction({<br/>app_id, action_type, params<br/>})"]
    Dispatch --> Wait["Await Promise (max 10s)"]
    Wait -->|"App responds"| AppendResult["Append result to tool context"]
    Wait -->|"Timeout"| TimeoutMsg["Return 'timeout: no response'"]
    AppendResult --> Continue["Continue conversation loop"]
    TimeoutMsg --> Continue
    ReturnError --> Continue
```

**Diagram: app_action Tool Execution Flow**

The implementation in ChatPanel handles `app_action` tool calls:

```typescript
// ---- app_action ----
if (tc.function.name === 'app_action') {
  const strParams = params as Record<string, string>;
  const resolved = resolveAppAction(strParams.app_name, strParams.action_type);
  if (typeof resolved === 'string') {
    currentMessages = [
      ...currentMessages,
      { role: 'tool', content: resolved, tool_call_id: tc.id },
    ];
    continue;
  }

  pendingToolCallsRef.current.push(`${strParams.app_name}/${strParams.action_type}`);

  let actionParams: Record<string, string> = {};
  if (strParams.params) {
    try {
      actionParams = JSON.parse(strParams.params);
    } catch {
      // empty
    }
  }

  try {
    const result = await dispatchAgentAction({
      app_id: resolved.appId,
      action_type: resolved.actionType,
      params: actionParams,
    });
    currentMessages = [
      ...currentMessages,
      { role: 'tool', content: result, tool_call_id: tc.id },
    ];
  } catch (err) {
    currentMessages = [
      ...currentMessages,
      {
        role: 'tool',
        content: `error: ${err instanceof Error ? err.message : String(err)}`,
        tool_call_id: tc.id,
      },
    ];
  }
  continue;
}
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:850-894]()

---

## Summary

The app lifecycle and communication system provides a clean event-driven architecture for bidirectional interaction between the AI agent and VibeApps:

- **Lifecycle states** track app initialization and teardown
- **Agent-to-app** actions flow through `dispatchAgentAction` and the agent message bus
- **App-to-agent** user actions flow through `sendAgentMessage` and the user action bus
- **OS events** broadcast system-wide notifications like wallpaper changes
- **The mock manager** provides a unified SDK interface that routes to local storage and event buses

This architecture enables the agent to control apps through tool calls while allowing apps to autonomously report user interactions, creating a responsive and interactive desktop simulation experience.

---

# Page: Data Storage and Repositories

# Data Storage and Repositories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/lib/diskStorage.ts](apps/webuiapps/src/lib/diskStorage.ts)
- [apps/webuiapps/src/lib/fileTools.ts](apps/webuiapps/src/lib/fileTools.ts)
- [apps/webuiapps/src/lib/modManager.ts](apps/webuiapps/src/lib/modManager.ts)
- [apps/webuiapps/src/lib/vibeContainerMock.ts](apps/webuiapps/src/lib/vibeContainerMock.ts)

</details>



This document explains the data storage architecture for VibeApps, including the repository pattern used by apps, the session-scoped file system, and how both apps and the AI agent access stored data. For information about app lifecycle and communication mechanisms, see [App Lifecycle and Communication](#7.2). For details on the backend API implementation, see [Backend API Layer](#2.2).

## Purpose and Scope

VibeApps store all data in a session-scoped file system located at `~/.openroom/sessions/{charId}/{modId}/apps/`. This page documents:

- The session-scoped storage architecture and directory structure
- The `diskStorage` module that provides file operations through the backend API
- The repository pattern used by apps to organize their data
- File tools available to the AI agent for manipulating app data
- Data isolation mechanisms that prevent cross-contamination between sessions

## Storage Architecture Overview

**Diagram: VibeApp Data Storage Layers**

```mermaid
graph TB
    subgraph "App Layer"
        App["VibeApp Component"]
        AppRepo["App Repository<br/>(e.g. DiaryRepository)"]
    end
    
    subgraph "SDK Layer"
        VibeContainer["vibeContainerMock<br/>initVibeApp()"]
        DiskStorage["diskStorage module<br/>listFiles()<br/>getFile()<br/>putTextFilesByJSON()"]
    end
    
    subgraph "API Layer"
        SessionDataAPI["/api/session-data<br/>GET/POST/DELETE"]
        SessionPath["getSessionPath()<br/>{charId}/{modId}"]
    end
    
    subgraph "File System"
        SessionDir["~/.openroom/sessions/<br/>{charId}/{modId}/apps/"]
        AppDirs["App directories:<br/>/diary/data/<br/>/music/data/<br/>/twitter/data/"]
    end
    
    subgraph "Agent Tools"
        FileTools["fileTools module<br/>file_read<br/>file_write<br/>file_list<br/>file_delete"]
    end
    
    App --> AppRepo
    AppRepo --> VibeContainer
    VibeContainer --> DiskStorage
    DiskStorage --> SessionDataAPI
    SessionDataAPI --> SessionPath
    SessionPath --> SessionDir
    SessionDir --> AppDirs
    
    FileTools --> DiskStorage
    
    style DiskStorage fill:#f9f9f9
    style SessionDataAPI fill:#f9f9f9
    style FileTools fill:#f9f9f9
```

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts](), [apps/webuiapps/src/lib/vibeContainerMock.ts](), [apps/webuiapps/src/lib/fileTools.ts]()

## Session-Scoped File System

All VibeApp data is stored in session-scoped directories that isolate data based on the active character and mod combination.

### Directory Structure

```
~/.openroom/sessions/
└── {charId}/
    └── {modId}/
        └── apps/
            ├── diary/
            │   └── data/
            │       └── entries/
            │           ├── entry-001.json
            │           └── entry-002.json
            ├── music/
            │   └── data/
            │       └── tracks/
            │           └── track-001.json
            └── twitter/
                └── data/
                    └── posts/
                        └── post-001.json
```

Each app organizes its data under `apps/{appName}/data/`, creating subdirectories as needed for different data types (entries, tracks, posts, etc.).

### Session Path Resolution

The `diskStorage` module automatically prefixes all file paths with the current session path:

**Diagram: Path Resolution Flow**

```mermaid
graph LR
    AppPath["App requests:<br/>/diary/data/entries/entry-001.json"]
    CleanPath["Clean path:<br/>diary/data/entries/entry-001.json"]
    CheckPrefix{"Already has<br/>apps/ prefix?"}
    AddPrefix["Add apps/ prefix:<br/>apps/diary/data/..."]
    SessionPrefix["Add session prefix:<br/>{charId}/{modId}/apps/..."]
    FullPath["Full API path:<br/>{charId}/{modId}/apps/diary/data/..."]
    
    AppPath --> CleanPath
    CleanPath --> CheckPrefix
    CheckPrefix -->|No| AddPrefix
    CheckPrefix -->|Yes| SessionPrefix
    AddPrefix --> SessionPrefix
    SessionPrefix --> FullPath
```

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:12-29]()

The `apiUrl()` function in `diskStorage` handles this path resolution:

```typescript
function apiUrl(filePath: string, action?: string): string {
  const session = getSessionPath();
  const cleaned = filePath.startsWith('/') ? filePath.slice(1) : filePath;
  const alreadyPrefixed = cleaned.startsWith('apps/') || cleaned === 'apps';
  const fullPath = session
    ? alreadyPrefixed
      ? `${session}/${cleaned}`
      : `${session}/apps/${cleaned}`
    : alreadyPrefixed
      ? cleaned
      : `apps/${cleaned}`;
  // ...
}
```

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:12-29]()

## Repository Pattern for Apps

Apps use a repository pattern to abstract data access and provide type-safe interfaces to their data stores.

### Repository Interface

**Diagram: Repository Pattern Architecture**

```mermaid
graph TB
    subgraph "App Component"
        Component["DiaryApp Component"]
        useState["useState(entries)"]
    end
    
    subgraph "Repository Layer"
        Repo["DiaryRepository"]
        LoadMethod["loadEntries()"]
        SaveMethod["saveEntry()"]
        DeleteMethod["deleteEntry()"]
    end
    
    subgraph "SDK Layer"
        VibeMock["vibeContainerMock"]
        ListFiles["listFiles()"]
        GetFile["getFile()"]
        PutFiles["putTextFilesByJSON()"]
        DeleteFiles["deleteFilesByPaths()"]
    end
    
    Component --> useState
    Component --> Repo
    Repo --> LoadMethod
    Repo --> SaveMethod
    Repo --> DeleteMethod
    
    LoadMethod --> ListFiles
    LoadMethod --> GetFile
    SaveMethod --> PutFiles
    DeleteMethod --> DeleteFiles
    
    ListFiles --> VibeMock
    GetFile --> VibeMock
    PutFiles --> VibeMock
    DeleteFiles --> VibeMock
```

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:239-331]()

### Example: Diary Repository Pattern

A typical repository implementation:

1. **List files** in the data directory
2. **Read** each file to load data
3. **Write** files with new/updated data
4. **Delete** files as needed

The `vibeContainerMock` provides these operations through the SDK interface:

| Operation | SDK Method | Delegates To | API Endpoint |
|-----------|------------|--------------|--------------|
| List | `listFiles({ path })` | `idb.listFiles()` | `/api/session-data?action=list` |
| Read | `getFile({ file_path })` | `idb.getFile()` | `/api/session-data` (GET) |
| Write | `putTextFilesByJSON({ files })` | `idb.putTextFilesByJSON()` | `/api/session-data` (POST) |
| Delete | `deleteFilesByPaths({ file_paths })` | `idb.deleteFilesByPaths()` | `/api/session-data` (DELETE) |
| Search | `searchFiles({ query })` | `idb.searchFiles()` | N/A (client-side filter) |

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:244-281]()

## Disk Storage Module

The `diskStorage` module provides the core file operations that underpin all data access.

### File Operations API

**Function: `listFiles(dirPath: string)`**

Lists all files in a directory.

```typescript
export async function listFiles(dirPath: string): Promise<{
  files: Array<{ path: string; type: number; size?: number }>;
  not_exists: boolean;
}>;
```

Returns an object with:
- `files`: Array of file metadata (type: 1=directory, 2=file)
- `not_exists`: Boolean indicating if the directory doesn't exist

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:35-49]()

---

**Function: `getFile(filePath: string)`**

Reads a file and returns its content as parsed JSON or string.

```typescript
export async function getFile(filePath: string): Promise<unknown>;
```

Returns:
- Parsed JSON object if the file contains valid JSON
- String content if not JSON
- `null` if file not found

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:54-68]()

---

**Function: `putTextFilesByJSON(data)`**

Writes one or more text files.

```typescript
export async function putTextFilesByJSON(data: {
  files: Array<{ path?: string; name?: string; content?: string }>;
}): Promise<void>;
```

Each file is specified with:
- `path`: Directory path (optional)
- `name`: File name
- `content`: File content as string

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:74-91]()

---

**Function: `deleteFilesByPaths(data)`**

Deletes multiple files by path.

```typescript
export async function deleteFilesByPaths(data: { 
  file_paths: string[] 
}): Promise<void>;
```

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:116-125]()

---

**Function: `searchFiles(data)`**

Searches for files by name query (case-insensitive substring match).

```typescript
export async function searchFiles(data: { 
  query: string 
}): Promise<unknown[]>;
```

Returns array of matching files with metadata.

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:130-149]()

### Binary File Support

For image uploads and other binary data:

**Function: `putBinaryFile(filePath, base64, mimeType)`**

```typescript
export async function putBinaryFile(
  filePath: string,
  base64: string,
  mimeType: string,
): Promise<void>;
```

Converts base64 data to binary and writes it to storage.

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:99-114]()

## Agent File Tools

The AI agent can directly manipulate app data through file tools, enabling it to read, write, and manage files without app-specific actions.

### File Tool Definitions

**Diagram: Agent File Tool Flow**

```mermaid
graph TB
    subgraph "Agent"
        LLM["LLM Response"]
        ToolCall["file_write tool call"]
    end
    
    subgraph "Tool Executor"
        FileTools["fileTools module"]
        ExecuteTool["executeFileTool()"]
        ExtractJSON["extractJson()"]
        Validate["JSON.parse()"]
    end
    
    subgraph "Storage"
        DiskStorage["diskStorage"]
        PutFiles["putTextFilesByJSON()"]
    end
    
    subgraph "API"
        SessionAPI["/api/session-data"]
    end
    
    LLM --> ToolCall
    ToolCall --> FileTools
    FileTools --> ExecuteTool
    ExecuteTool --> ExtractJSON
    ExtractJSON --> Validate
    Validate --> DiskStorage
    DiskStorage --> PutFiles
    PutFiles --> SessionAPI
    SessionAPI -->|Success| ExecuteTool
```

**Sources:** [apps/webuiapps/src/lib/fileTools.ts:89-179](), [apps/webuiapps/src/lib/fileTools.ts:192-267]()

### Available Tools

| Tool Name | Description | Parameters |
|-----------|-------------|------------|
| `file_read` | Read file content | `file_path` |
| `file_write` | Write/create file | `file_path`, `content` |
| `file_list` | List directory contents | `directory` |
| `file_delete` | Delete a file | `file_path` |

**Sources:** [apps/webuiapps/src/lib/fileTools.ts:89-179]()

### Tool Execution Details

**`file_write` Tool**

The file write tool includes JSON extraction and validation for `.json` files:

1. **Extract JSON** from LLM output using `extractJson()` function
   - Handles markdown code blocks: ` ```json ... ``` `
   - Extracts first valid `{ ... }` or `[ ... ]` structure
   - Strips extraneous text around JSON

2. **Validate JSON** for `.json` files
   - Attempts `JSON.parse()` on extracted content
   - Returns error message if invalid, prompting LLM to regenerate

3. **Write file** through `diskStorage.putTextFilesByJSON()`

**Sources:** [apps/webuiapps/src/lib/fileTools.ts:13-85](), [apps/webuiapps/src/lib/fileTools.ts:211-236]()

### JSON Extraction Algorithm

The `extractJson()` function handles common LLM output patterns:

```mermaid
graph TD
    Input["Raw LLM output"]
    TryParse1{"Valid JSON<br/>as-is?"}
    ReturnRaw["Return raw"]
    
    ExtractBlock["Extract from<br/>```json ... ```"]
    TryParse2{"Valid JSON<br/>in block?"}
    ReturnBlock["Return block content"]
    
    FindBrace["Find first { or ["]
    TrackDepth["Track bracket depth"]
    FindClose["Find matching close"]
    TryParse3{"Valid JSON<br/>in range?"}
    ReturnRange["Return extracted range"]
    
    Fallback["Log warning,<br/>return raw"]
    
    Input --> TryParse1
    TryParse1 -->|Yes| ReturnRaw
    TryParse1 -->|No| ExtractBlock
    ExtractBlock --> TryParse2
    TryParse2 -->|Yes| ReturnBlock
    TryParse2 -->|No| FindBrace
    FindBrace --> TrackDepth
    TrackDepth --> FindClose
    FindClose --> TryParse3
    TryParse3 -->|Yes| ReturnRange
    TryParse3 -->|No| Fallback
```

**Sources:** [apps/webuiapps/src/lib/fileTools.ts:13-85]()

## Data Isolation and Security

### Session-Based Isolation

Each character-mod combination creates a completely isolated data context:

**Diagram: Data Isolation Model**

```mermaid
graph TB
    subgraph "Character A + Mod 1"
        Session1["charA/mod1/apps/"]
        Diary1["diary/data/entries/"]
        Music1["music/data/tracks/"]
    end
    
    subgraph "Character A + Mod 2"
        Session2["charA/mod2/apps/"]
        Diary2["diary/data/entries/"]
        Music2["music/data/tracks/"]
    end
    
    subgraph "Character B + Mod 1"
        Session3["charB/mod1/apps/"]
        Diary3["diary/data/entries/"]
        Music3["music/data/tracks/"]
    end
    
    SameChar["Same character,<br/>different stories"]
    SameStory["Same story,<br/>different characters"]
    Complete["Complete<br/>isolation"]
    
    Session1 -.->|No data sharing| Session2
    Session1 -.->|No data sharing| Session3
    Session2 -.->|No data sharing| Session3
    
    Session1 --> SameChar
    Session2 --> SameChar
    Session1 --> SameStory
    Session3 --> SameStory
    Session1 --> Complete
    Session2 --> Complete
    Session3 --> Complete
```

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:12-29]()

### Path Sanitization

All file paths are sanitized to prevent directory traversal:

1. Leading slashes are stripped: `/diary/...` → `diary/...`
2. Session prefix is automatically prepended
3. Paths are URL-encoded when sent to API

**Sources:** [apps/webuiapps/src/lib/diskStorage.ts:12-29]()

### Read-Only vs Read-Write Access

| Actor | Access Method | Capabilities |
|-------|---------------|-------------|
| App Component | `vibeContainerMock` SDK | Read, Write, Delete (own data) |
| AI Agent | File tools | Read, Write, Delete (all app data) |
| User | UI interactions | Indirect through app or agent |

The agent has broader access than individual apps, allowing it to coordinate data across multiple apps (e.g., reading diary entries and posting them to Twitter).

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:244-281](), [apps/webuiapps/src/lib/fileTools.ts:192-267]()

## Special Handling: Music Seed Data

The `vibeContainerMock` includes special handling for music app seed data to replace invalid local file paths with working URLs:

```typescript
const AUDIO_URL_MAP: Record<string, string> = {
  '/music/midnight-dreams.mp3': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3',
  '/music/ocean-waves.mp3': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3',
  // ...
};
```

This interception happens in `putTextFilesByJSON()` before writing to disk, ensuring apps receive playable URLs.

**Sources:** [apps/webuiapps/src/lib/vibeContainerMock.ts:254-276]()

## Summary

The VibeApp data storage system provides:

- **Session-scoped isolation**: Each character-mod combination has its own data space
- **Repository pattern**: Apps use structured repositories for type-safe data access
- **Dual access paths**: Apps use the SDK, agents use file tools
- **Backend persistence**: All data is stored on disk via `/api/session-data`
- **Automatic path resolution**: Session paths are transparently prepended to all operations

This architecture ensures data consistency, prevents cross-contamination, and enables both apps and the AI agent to manipulate data effectively.

---

# Page: Development Automation

# Development Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/claude-review.yml](.github/workflows/claude-review.yml)
- [CLAUDE.md](CLAUDE.md)

</details>



Development Automation in OpenRoom encompasses AI-assisted systems that accelerate the development workflow while maintaining quality standards. This includes automated code review on pull requests using Claude, and the `/vibe` command system that orchestrates end-to-end VibeApp creation and modification through multi-stage pipelines.

This document covers the automation infrastructure and workflows. For details on the VibeApp runtime environment that these tools create, see [VibeApp Platform](#7). For build system configuration, see [Build System and Testing](#9).

---

## Overview

OpenRoom features two complementary automation systems that work together to streamline development:

| System | Trigger | Purpose | Implementation |
|--------|---------|---------|----------------|
| **Claude Code Review** | Pull request events, `@claude` mentions | AI-powered code review and Q&A | GitHub Actions workflow |
| **/vibe Command** | `/vibe {AppName} {Description}` | Automated VibeApp development | Multi-stage workflow orchestrator |

Both systems enforce strict quality requirements: unit tests must pass, code coverage must exceed 90% on changed lines, and E2E tests must cover affected user flows. The systems share a common rule base in `.claude/rules/` to ensure consistency across all automated development activities.

Sources: [CLAUDE.md:1-171](), [.github/workflows/claude-review.yml:1-72]()

---

## GitHub Actions Integration

### Workflow Configuration

The Claude Code Review system is implemented as a GitHub Actions workflow in `.github/workflows/claude-review.yml`. It responds to two categories of events:

**Automatic Review Events:**
- `pull_request` with types `[opened, synchronize]` on the `main` branch
- Triggers the `auto-review` job automatically

**Interactive Events:**
- `issue_comment` with type `[created]` containing `@claude`
- `pull_request_review_comment` with type `[created]` containing `@claude`
- Triggers the `interactive` job on-demand

```yaml
permissions:
  contents: read
  pull-requests: write
  issues: write
  id-token: write
```

Sources: [.github/workflows/claude-review.yml:3-16]()

### Auto-Review Job

The `auto-review` job executes automatically when a pull request is opened or updated:

```yaml
auto-review:
  if: github.event_name == 'pull_request'
  runs-on: ubuntu-latest
  timeout-minutes: 10
  concurrency:
    group: claude-review-${{ github.event.pull_request.number }}
    cancel-in-progress: true
```

**Key Configuration:**
- Uses `anthropics/claude-code-action@v1`
- Model: `MiniMax-M2.5` (via MiniMax API proxy)
- Max turns: 20
- Allowed tools: `Bash(git:*)`, `Bash(gh:*)`, `Read`, `Glob`, `Grep`, `WebFetch`, `Write`
- Concurrency: One review per PR at a time, cancels in-progress reviews on new pushes

**Review Focus Areas:**
1. Code correctness and potential bugs
2. TypeScript type safety
3. React best practices and performance
4. Security concerns
5. Code style consistency

The job instructs Claude to retrieve the PR diff using `gh pr diff $PR_NUMBER`, analyze changes, and post findings as a PR comment using `gh pr comment $PR_NUMBER --body-file /tmp/review.md`.

Sources: [.github/workflows/claude-review.yml:19-51]()

### Interactive Job

The `interactive` job provides on-demand Q&A when developers mention `@claude` in PR comments:

```yaml
interactive:
  if: |
    (github.event_name == 'issue_comment' && contains(github.event.comment.body, '@claude')) ||
    (github.event_name == 'pull_request_review_comment' && contains(github.event.comment.body, '@claude'))
  runs-on: ubuntu-latest
  timeout-minutes: 15
```

**Differences from Auto-Review:**
- Timeout: 15 minutes (vs. 10 for auto-review)
- Additional tool: `Edit` (allows Claude to modify files)
- Triggered only by explicit mentions
- Concurrency key includes comment ID to handle multiple conversations

This mode enables developers to ask Claude questions about specific code sections, request explanations, or get help with implementation decisions during code review.

Sources: [.github/workflows/claude-review.yml:53-71]()

---

## Workflow Orchestrator Architecture

### Command Entry Point

The `/vibe` command serves as the single entry point to the workflow orchestrator:

**Syntax:**
```
/vibe {AppName} {Description}          # Create or modify
/vibe {AppName}                        # Resume existing workflow
/vibe {AppName} --from=04-codegen      # Re-run from specific stage
```

The orchestrator automatically detects whether to run in **creation mode** (6 stages) or **change mode** (4 stages) based on whether the target app already exists at `src/pages/{AppName}/`.

**Auto-Detection:**
- If the app directory doesn't exist → Creation mode
- If the app directory exists → Change mode
- Detection logic is in `.claude/commands/vibe.md`

Sources: [CLAUDE.md:7-14]()

### Directory Structure

The workflow system is organized in the `.claude/` directory:

```
.claude/
├── commands/
│   └── vibe.md                    # Orchestrator entry point
├── workflow/
│   ├── stages/                    # Stage definitions (loaded on-demand)
│   │   ├── 01-analysis.md         # Create: Requirement Analysis
│   │   ├── 02-architecture.md     # Create: Architecture Design
│   │   ├── 03-planning.md         # Create: Task Planning
│   │   ├── 04-codegen.md          # Create: Code Generation
│   │   ├── 05-assets.md           # Create: Asset Generation
│   │   ├── 06-integration.md      # Create: Project Integration
│   │   ├── 01-change-analysis.md       # Change: Impact Analysis
│   │   ├── 02-change-planning.md       # Change: Task Planning
│   │   ├── 03-change-codegen.md        # Change: Code Implementation
│   │   └── 04-change-verification.md   # Change: Verification
│   └── rules/                     # Stage-specific rules
│       ├── app-definition.md
│       ├── responsive-layout.md
│       ├── guide-md.md
│       └── meta-yaml.md
└── rules/                         # Global rules (always loaded)
    ├── data-interaction.md
    ├── design-tokens.md
    ├── concurrent-execution.md
    └── post-task-check.md
```

**Workflow State Storage:**
```
.claude/thinking/{AppName}/
├── workflow.json                  # Current stage, mode, status
├── 01-requirement-analysis.md     # Stage outputs
├── 02-architecture-design.md
├── 03-task-planning.md
└── outputs/                       # Structured artifacts
    ├── requirement-breakdown.json
    ├── solution-design.json
    └── workflow-todolist.json
```

Sources: [CLAUDE.md:45-82]()

### Workflow State Diagram

**Workflow Orchestration Flow:**

```mermaid
stateDiagram-v2
    [*] --> ParseCommand: "/vibe {AppName} {Desc}"
    
    ParseCommand --> DetectMode: "Load .claude/commands/vibe.md"
    
    state DetectMode <<choice>>
    DetectMode --> CreationMode: "App not exists at\nsrc/pages/{AppName}/"
    DetectMode --> ChangeMode: "App exists"
    DetectMode --> ResumeMode: "workflow.json exists\nNo new description"
    
    state CreationMode {
        [*] --> Stage01: "01-analysis.md"
        Stage01 --> Stage02: "02-architecture.md"
        Stage02 --> Stage03: "03-planning.md"
        Stage03 --> Stage04: "04-codegen.md"
        Stage04 --> Stage05: "05-assets.md"
        Stage05 --> Stage06: "06-integration.md"
        Stage06 --> [*]
    }
    
    state ChangeMode {
        [*] --> ChangeStage01: "01-change-analysis.md"
        ChangeStage01 --> ChangeStage02: "02-change-planning.md"
        ChangeStage02 --> ChangeStage03: "03-change-codegen.md"
        ChangeStage03 --> ChangeStage04: "04-change-verification.md"
        ChangeStage04 --> [*]
    }
    
    state ResumeMode {
        [*] --> LoadState: "Read workflow.json"
        LoadState --> ContinueStage: "Resume from\nlast_completed_stage + 1"
        ContinueStage --> [*]
    }
    
    CreationMode --> SaveState: "Update .claude/thinking/{AppName}/"
    ChangeMode --> SaveState
    ResumeMode --> SaveState
    
    SaveState --> RunTests: "Enforce quality bar"
    
    state RunTests {
        [*] --> UnitTests: "cd apps/webuiapps &&\npnpm test"
        UnitTests --> Coverage: "pnpm test:coverage\nRequire >90%"
        Coverage --> E2ETests: "pnpm test:e2e"
        E2ETests --> [*]
    }
    
    RunTests --> [*]: "All pass"
```

Sources: [CLAUDE.md:7-14](), [CLAUDE.md:45-82]()

---

## Creation Pipeline Stages

The 6-stage creation pipeline generates a complete VibeApp from requirements:

| Stage | File | Input | Output | Purpose |
|-------|------|-------|--------|---------|
| **01** | `01-analysis.md` | User description | `requirement-breakdown.json` | Parse requirements into functional modules |
| **02** | `02-architecture.md` | Requirements | `solution-design.json` | Design component hierarchy and data flow |
| **03** | `03-planning.md` | Architecture | `workflow-todolist.json` | Break down into concrete implementation tasks |
| **04** | `04-codegen.md` | Task list | Source files in `src/pages/{AppName}/` | Generate React components and TypeScript code |
| **05** | `05-assets.md` | Component needs | Image assets in `assets/` directory | Generate visual assets (icons, illustrations) |
| **06** | `06-integration.md` | Complete app | Updated project files | Integrate app into Shell, update routing |

### Stage Output Structure

Each stage produces two types of outputs:
1. **Markdown documentation** in `.claude/thinking/{AppName}/0X-stage-name.md`
2. **Structured JSON artifacts** in `.claude/thinking/{AppName}/outputs/`

**Example workflow.json:**
```json
{
  "app_name": "MusicPlayer",
  "mode": "create",
  "current_stage": "04-codegen",
  "last_completed_stage": "03-planning",
  "stages_completed": ["01-analysis", "02-architecture", "03-planning"],
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T11:45:00Z"
}
```

Sources: [CLAUDE.md:12-13](), [CLAUDE.md:45-82]()

---

## Change Pipeline Stages

The 4-stage change pipeline modifies existing VibeApps:

| Stage | File | Input | Output | Purpose |
|-------|------|-------|--------|---------|
| **01** | `01-change-analysis.md` | Change description | Impact analysis | Identify affected files and components |
| **02** | `02-change-planning.md` | Impact analysis | Task list | Plan specific modifications |
| **03** | `03-change-codegen.md` | Task list | Modified source files | Implement changes |
| **04** | `04-change-verification.md` | Modified code | Test results | Validate changes work correctly |

**Change Detection Logic:**

The orchestrator enters change mode when:
- Explicit target: "add lyrics feature to MusicApp"
- Implicit target: User says "add lyrics display" when only one app exists
- App directory already exists at `src/pages/{AppName}/`

**Cases that do NOT trigger:**
- Fine-grained modifications: "change this button color to red"
- Questions or chat: "how does the MusicPlayer work?"
- Explicit `/vibe` command with `--from` flag (handled separately)

Sources: [CLAUDE.md:12-13](), [CLAUDE.md:109-123]()

---

## Development Rules System

### Global Rules

Four global rules in `.claude/rules/` apply to all stages and all development:

| Rule File | Purpose | Key Requirements |
|-----------|---------|------------------|
| `data-interaction.md` | Data persistence patterns | Use repository pattern, Cloud NAS via `@/lib`, session-scoped storage |
| `design-tokens.md` | Visual consistency | Follow design token system, use CSS variables, maintain brand colors |
| `concurrent-execution.md` | Task scheduling | Batch independent tasks, respect dependencies, parallel execution when safe |
| `post-task-check.md` | Quality gates | Unit tests pass, >90% coverage, E2E tests complete, validation report |

These rules are **always loaded** by the orchestrator and apply to both creation and change modes.

Sources: [CLAUDE.md:84-93]()

### Stage-Specific Rules

Additional rules in `.claude/workflow/rules/` are loaded on-demand by specific stages:

| Rule File | Used By | Purpose |
|-----------|---------|---------|
| `app-definition.md` | Stage 01 (Analysis) | Define app structure requirements |
| `responsive-layout.md` | Stage 04 (Codegen) | Ensure mobile-first responsive design |
| `guide-md.md` | Stage 06 (Integration) | Format user guide documentation |
| `meta-yaml.md` | Stage 06 (Integration) | Structure app metadata files |

Sources: [CLAUDE.md:62-66](), [CLAUDE.md:95-96]()

### Quality Bar Enforcement

**Post-Task Completion Checklist:**

Before declaring any task complete, the following must be satisfied:

1. **Unit Tests Pass**
   ```bash
   cd apps/webuiapps && pnpm test
   ```
   All tests for affected package(s) must pass.

2. **Code Coverage >90%**
   ```bash
   cd apps/webuiapps && pnpm test:coverage
   ```
   Coverage on changed code must exceed 90%, regardless of existing config thresholds.

3. **E2E Coverage Complete**
   ```bash
   pnpm test:e2e
   ```
   Primary user paths, state transitions, and behavior assertions must be tested. Prefer `data-testid` selectors over fragile class/text selectors.

4. **Validation Report**
   Report exact commands run, pass/fail results, and any known gaps.

**Minimum Expectation:**
No task is "done" if unit tests are red, coverage is below 90% on changed code, or E2E coverage is missing.

Sources: [CLAUDE.md:150-170]()

---

## Testing Integration

### Unit Testing

**Framework:** Vitest  
**Location:** `apps/webuiapps/`

```bash
cd apps/webuiapps && pnpm test        # Single run
cd apps/webuiapps && pnpm test:watch  # Watch mode
cd apps/webuiapps && pnpm test:coverage  # With coverage report
```

Unit tests are run from the `webuiapps` package and test individual components, hooks, and utilities in isolation.

Sources: [CLAUDE.md:125-133]()

### E2E Testing

**Framework:** Playwright  
**Location:** `e2e/` (repository root)  
**Config:** `playwright.config.ts`

```bash
pnpm test:e2e          # Headless, Chromium only
pnpm test:e2e:ui       # Interactive UI mode
```

**Key Features:**
- Dev server auto-starts on port 3000 (or reuses if already running)
- Only Chromium configured by default
- Tests cover full user workflows across the application
- Run after code changes affecting UI or routing

Sources: [CLAUDE.md:135-148]()

### Pull Request Checklist

The PR template enforces quality checks before merge:

```markdown
## Checklist

- [ ] `pnpm run lint` passes
- [ ] `pnpm build` passes
- [ ] Documentation updated (if applicable)
- [ ] Self-reviewed the code changes
- [ ] AI code review passed (auto-triggered on PR)
```

Sources: [.github/pull_request_template.md:13-19]()

---

## Auto-Trigger Detection

The workflow orchestrator can automatically activate when users describe requirements in natural language, without explicitly using the `/vibe` command.

### Creating New Apps

**Detection Rules:**
- User message contains explicit new app requirement
  - Examples: "build a XX app", "I need a XX", "help me develop XX"
- AppName automatically extracted in PascalCase format
- Description is the user's full requirement text
- Equivalent to: `/vibe {AppName} {Description}`

### Modifying Existing Apps

**Detection Rules:**
- User message targets existing app with change request
  - Examples: "add lyrics feature to MusicApp", "MusicApp needs to support XX"
- Includes cases where app name inferred from context
  - Example: Only one app exists, user says "add a lyrics display feature"
- AppName automatically identified
- Description is the change requirement text
- Equivalent to: `/vibe {AppName} {ChangeDescription}`

### Non-Triggering Cases

Auto-trigger is **disabled** for:
- Questions or general chat: "how does this work?"
- Fine-grained code modifications: "change this button color to red"
- Explicit `/vibe` commands (handled directly)
- Resume or re-run requests (requires explicit command)

Sources: [CLAUDE.md:97-123]()

---

## Development Automation Architecture

**Integration of Claude Review and /vibe System:**

```mermaid
graph TB
    subgraph "Developer Actions"
        CreatePR["Create/Update PR<br/>(push to main)"]
        CommentPR["Comment with @claude<br/>(ask questions)"]
        VibeCmd["Execute /vibe command<br/>(in chat)"]
        NaturalReq["Describe requirement<br/>(natural language)"]
    end
    
    subgraph "GitHub Actions Workflows"
        AutoReview["auto-review job<br/>claude-review.yml:19-51"]
        Interactive["interactive job<br/>claude-review.yml:53-71"]
        
        ClaudeAction["anthropics/claude-code-action@v1<br/>Model: MiniMax-M2.5<br/>Tools: Bash, Read, Glob, Grep, Write"]
        
        PostComment["gh pr comment<br/>--body-file /tmp/review.md"]
        ReplyComment["gh pr reply<br/>(conversation mode)"]
    end
    
    subgraph "Workflow Orchestrator"
        VibeEntry[".claude/commands/vibe.md<br/>Entry point"]
        ModeDetect{"App exists at<br/>src/pages/{AppName}/?"}
        
        CreatePipeline["Creation Pipeline<br/>6 stages"]
        ChangePipeline["Change Pipeline<br/>4 stages"]
        ResumePipeline["Resume from<br/>workflow.json"]
        
        Stage01["01-analysis.md"]
        Stage02["02-architecture.md"]
        Stage03["03-planning.md"]
        Stage04["04-codegen.md"]
        Stage05["05-assets.md"]
        Stage06["06-integration.md"]
        
        ChangeStage01["01-change-analysis.md"]
        ChangeStage02["02-change-planning.md"]
        ChangeStage03["03-change-codegen.md"]
        ChangeStage04["04-change-verification.md"]
    end
    
    subgraph "Global Rules"
        DataRule[".claude/rules/<br/>data-interaction.md"]
        DesignRule["design-tokens.md"]
        ConcurrentRule["concurrent-execution.md"]
        CheckRule["post-task-check.md"]
    end
    
    subgraph "Testing & Validation"
        UnitTests["pnpm test<br/>(Vitest)"]
        Coverage["pnpm test:coverage<br/>(>90% required)"]
        E2E["pnpm test:e2e<br/>(Playwright)"]
        ValidationReport["Validation Report<br/>(commands + results)"]
    end
    
    subgraph "Outputs"
        PRReview["PR Review Comment"]
        CodeChanges["Modified Source Files<br/>src/pages/{AppName}/"]
        WorkflowState[".claude/thinking/{AppName}/<br/>workflow.json + artifacts"]
        IntegratedApp["Integrated VibeApp<br/>(in Shell)"]
    end
    
    %% GitHub Actions flow
    CreatePR --> AutoReview
    CommentPR --> Interactive
    AutoReview --> ClaudeAction
    Interactive --> ClaudeAction
    ClaudeAction --> PostComment
    ClaudeAction --> ReplyComment
    PostComment --> PRReview
    ReplyComment --> PRReview
    
    %% Workflow orchestrator flow
    VibeCmd --> VibeEntry
    NaturalReq --> VibeEntry
    VibeEntry --> ModeDetect
    ModeDetect -->|"No"| CreatePipeline
    ModeDetect -->|"Yes"| ChangePipeline
    ModeDetect -->|"workflow.json exists"| ResumePipeline
    
    CreatePipeline --> Stage01
    Stage01 --> Stage02
    Stage02 --> Stage03
    Stage03 --> Stage04
    Stage04 --> Stage05
    Stage05 --> Stage06
    
    ChangePipeline --> ChangeStage01
    ChangeStage01 --> ChangeStage02
    ChangeStage02 --> ChangeStage03
    ChangeStage03 --> ChangeStage04
    
    %% Rules enforcement
    DataRule -.->|"Enforces"| Stage04
    DataRule -.->|"Enforces"| ChangeStage03
    DesignRule -.->|"Enforces"| Stage04
    ConcurrentRule -.->|"Applies to"| Stage03
    CheckRule -.->|"Validates"| Stage06
    CheckRule -.->|"Validates"| ChangeStage04
    
    %% Testing flow
    Stage06 --> UnitTests
    ChangeStage04 --> UnitTests
    UnitTests --> Coverage
    Coverage --> E2E
    E2E --> ValidationReport
    
    %% Final outputs
    Stage06 --> CodeChanges
    ChangeStage04 --> CodeChanges
    Stage06 --> WorkflowState
    ChangeStage04 --> WorkflowState
    Stage06 --> IntegratedApp
    ValidationReport --> IntegratedApp
```

Sources: [.github/workflows/claude-review.yml:1-72](), [CLAUDE.md:1-171]()

---

## Technical Stack Reference

### Claude Code Review Dependencies

**GitHub Action:** `anthropics/claude-code-action@v1`

**Configuration:**
- Base URL: `https://api.minimax.io/anthropic` (MiniMax proxy)
- API Key: `${{ secrets.MINIMAX_API_KEY }}`
- Model: `MiniMax-M2.5`
- Max turns: 20
- Checkout depth: 0 (full history for `git` commands)

**Available CLI Tools:**
- `gh`: GitHub CLI (for PR operations)
- `git`: Git commands (for diff inspection)

Sources: [.github/workflows/claude-review.yml:27-51](), [.github/workflows/claude-review.yml:62-71]()

### /vibe System Tech Stack

**Frontend Framework:**
- React 18 + TypeScript + Vite
- Tailwind CSS (for H5 pages)
- CSS Modules (for components)
- Lucide React (icons, no emoji)

**Data Layer:**
- Cloud NAS via `@/lib` (repository pattern)
- Session-scoped storage: `~/.openroom/sessions/{charId}/{modId}/apps/`

**Communication:**
- `postMessage` API via `@/lib` (app-to-agent communication)

**File Structure Convention:**
```
src/pages/{AppName}/
├── components/       # UI Components
├── pages/            # Sub-pages (H5 templates)
├── data/             # Seed data (JSON only)
├── assets/           # Generated images
├── mock/             # Dev mock data (TypeScript)
├── store/            # Context/Reducer
├── actions/          # Action definitions
├── styles/           # CSS variables
├── i18n/             # en.ts + zh.ts
├── meta/
│   ├── meta_cn/      # guide.md + meta.yaml
│   └── meta_en/      # guide.md + meta.yaml
├── index.tsx         # Entry point (lifecycle reports only)
├── index.module.scss
└── types.ts
```

Sources: [CLAUDE.md:16-43]()

---

## Summary

The Development Automation system in OpenRoom combines AI-powered code review with workflow orchestration to accelerate development:

**Claude Code Review** provides continuous quality feedback through automatic PR analysis and interactive Q&A, helping developers catch issues early and make informed decisions.

**The /vibe Command** automates the full lifecycle of VibeApp development—from requirement analysis through code generation, asset creation, and project integration—reducing multi-hour tasks to minutes while maintaining strict quality standards.

Both systems enforce a rigorous quality bar: unit tests must pass, coverage must exceed 90% on changed code, and E2E tests must verify affected user flows. This combination of automation and quality enforcement enables rapid development without sacrificing reliability.

Sources: [.github/workflows/claude-review.yml:1-72](), [CLAUDE.md:1-171]()

---

# Page: Claude Code Review

# Claude Code Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/claude-review.yml](.github/workflows/claude-review.yml)

</details>



## Purpose and Scope

The Claude Code Review system provides automated AI-powered code review for pull requests using Anthropic's Claude model. This GitHub Actions workflow analyzes code changes, identifies potential issues, and provides feedback on correctness, type safety, React best practices, security, and style consistency. The system operates in two modes: automatic review on PR creation/updates and interactive Q&A via comment mentions.

For information about the broader development automation ecosystem, including the `/vibe` command system, see [Workflow Orchestrator](#8.2).

---

## Workflow Architecture

The Claude Code Review system is implemented as a GitHub Actions workflow with two independent jobs that serve different purposes in the code review process.

### Workflow Trigger Events

The workflow responds to three types of GitHub events:

| Event Type | Trigger Condition | Job Activated |
|-----------|------------------|---------------|
| `pull_request` | `opened`, `synchronize` on `main` branch | `auto-review` |
| `issue_comment` | Comment contains `@claude` | `interactive` |
| `pull_request_review_comment` | Comment contains `@claude` | `interactive` |

**Sources:** [.github/workflows/claude-review.yml:3-10]()

### Concurrency Control

Each job implements concurrency groups to prevent redundant executions:

- **Auto-review:** Grouped by `claude-review-${{ github.event.pull_request.number }}` with cancel-in-progress enabled
- **Interactive:** Grouped by PR/issue number and comment ID to allow parallel conversations

**Sources:** [.github/workflows/claude-review.yml:23-25](), [.github/workflows/claude-review.yml:59-60]()

### Workflow Execution Diagram

```mermaid
graph TB
    subgraph "GitHub Events"
        PR["pull_request<br/>(opened/synchronize)"]
        IssueComment["issue_comment<br/>(contains @claude)"]
        ReviewComment["pull_request_review_comment<br/>(contains @claude)"]
    end
    
    subgraph "claude-review.yml Workflow"
        AutoReview["auto-review Job<br/>Timeout: 10 min"]
        Interactive["interactive Job<br/>Timeout: 15 min"]
    end
    
    subgraph "Concurrency Control"
        AutoGroup["Group: claude-review-{PR}<br/>Cancel in progress: true"]
        InteractiveGroup["Group: claude-interactive-{PR}-{comment}<br/>Cancel in progress: false"]
    end
    
    subgraph "Job Execution"
        Checkout["actions/checkout@v4<br/>fetch-depth: 0"]
        ClaudeAction["anthropics/claude-code-action@v1"]
        
        ReviewPrompt["Prompt:<br/>Review PR diff<br/>Focus on bugs/types/React/security"]
        InteractivePrompt["Prompt:<br/>User question from comment"]
        
        ReviewTools["Tools:<br/>Bash(git:*), Bash(gh:*)<br/>Read, Glob, Grep<br/>WebFetch, Write"]
        InteractiveTools["Tools:<br/>Bash(git:*), Bash(gh:*)<br/>Read, Glob, Grep<br/>WebFetch, Edit, Write"]
    end
    
    subgraph "Output"
        PostComment["gh pr comment<br/>Post review findings"]
        ReplyComment["gh comment reply<br/>Answer user question"]
    end
    
    PR --> AutoReview
    IssueComment --> Interactive
    ReviewComment --> Interactive
    
    AutoReview --> AutoGroup
    Interactive --> InteractiveGroup
    
    AutoGroup --> Checkout
    InteractiveGroup --> Checkout
    
    Checkout --> ClaudeAction
    
    ClaudeAction --> ReviewPrompt
    ClaudeAction --> InteractivePrompt
    
    ReviewPrompt --> ReviewTools
    InteractivePrompt --> InteractiveTools
    
    ReviewTools --> PostComment
    InteractiveTools --> ReplyComment
```

**Sources:** [.github/workflows/claude-review.yml:1-72]()

---

## Auto-Review Job

The `auto-review` job executes automatically when pull requests are opened or synchronized (new commits pushed). This job performs a comprehensive analysis of code changes and posts findings as a PR comment.

### Job Configuration

```yaml
# Key settings from workflow
runs-on: ubuntu-latest
timeout-minutes: 10
condition: github.event_name == 'pull_request'
```

**Sources:** [.github/workflows/claude-review.yml:19-22]()

### Review Process

The auto-review process follows a structured workflow:

```mermaid
sequenceDiagram
    participant GH as "GitHub PR Event"
    participant Job as "auto-review Job"
    participant Claude as "Claude Code Action"
    participant Tools as "Allowed Tools"
    participant API as "MiniMax API"
    participant PR as "Pull Request"
    
    GH->>Job: "PR opened/synchronized"
    Job->>Job: "Checkout repo<br/>fetch-depth: 0"
    Job->>Claude: "Initialize with prompt"
    
    Claude->>Tools: "gh pr list --state open"
    Tools-->>Claude: "PR number"
    
    Claude->>Tools: "gh pr diff $PR_NUMBER"
    Tools-->>Claude: "Code diff"
    
    Claude->>API: "Analyze changes<br/>Model: MiniMax-M2.5"
    API-->>Claude: "Review findings"
    
    Claude->>Tools: "Write /tmp/review.md"
    Tools-->>Claude: "File written"
    
    Claude->>Tools: "gh pr comment $PR_NUMBER<br/>--body-file /tmp/review.md"
    Tools-->>PR: "Post review comment"
```

**Sources:** [.github/workflows/claude-review.yml:26-51]()

### Review Focus Areas

The review prompt instructs Claude to focus on five key areas:

| Focus Area | Description |
|-----------|-------------|
| Code correctness | Potential bugs, logic errors, edge cases |
| TypeScript type safety | Type errors, unsafe type assertions, missing types |
| React best practices | Component design, hooks usage, performance optimizations |
| Security concerns | XSS vulnerabilities, unsafe operations, credential exposure |
| Code style consistency | Deviations from established patterns (excluding linter-covered issues) |

The prompt explicitly instructs Claude to "be concise and actionable" and avoid "style nitpicks already covered by linters."

**Sources:** [.github/workflows/claude-review.yml:38-46]()

### Tool Permissions

The auto-review job has access to a restricted set of tools:

```
Bash(git:*)     - Git commands for repository inspection
Bash(gh:*)      - GitHub CLI for PR operations
Read            - Read file contents
Glob            - Pattern-based file discovery
Grep            - Search file contents
WebFetch        - Fetch external resources
Write           - Write review to temporary file
```

Note that the `Edit` tool is intentionally excluded to prevent code modifications.

**Sources:** [.github/workflows/claude-review.yml:51]()

### Comment Posting Requirement

The prompt includes explicit instructions for posting the review:

1. Write review findings to `/tmp/review.md` using the Write tool
2. Get PR number via `gh pr list --state open --json number --jq '.[0].number'`
3. Execute `gh pr comment $PR_NUMBER --body-file /tmp/review.md`

**Sources:** [.github/workflows/claude-review.yml:48-50]()

---

## Interactive Q&A Job

The `interactive` job provides on-demand AI assistance through comment mentions. Users can invoke Claude by including `@claude` in any PR comment or issue comment.

### Trigger Conditions

```yaml
# Activates when either condition is true
if: |
  (github.event_name == 'issue_comment' && contains(github.event.comment.body, '@claude')) ||
  (github.event_name == 'pull_request_review_comment' && contains(github.event.comment.body, '@claude'))
```

**Sources:** [.github/workflows/claude-review.yml:54-56]()

### Enhanced Tool Access

Unlike auto-review, the interactive job includes the `Edit` tool, allowing Claude to make code modifications when requested:

```
Bash(git:*), Bash(gh:*), Read, Glob, Grep, WebFetch, Edit, Write
```

This enables workflows like:
- Implementing suggested changes
- Refactoring code based on discussion
- Fixing bugs identified in review

**Sources:** [.github/workflows/claude-review.yml:71]()

### Turn Limits

Both jobs use `--max-turns 20`, allowing up to 20 back-and-forth exchanges between Claude and the tool execution environment. This supports complex multi-step operations like:

1. Searching codebase for similar patterns
2. Reading multiple related files
3. Analyzing dependencies
4. Formulating comprehensive responses

**Sources:** [.github/workflows/claude-review.yml:51](), [.github/workflows/claude-review.yml:71]()

---

## Model and API Configuration

### MiniMax API Integration

The workflow uses MiniMax's Claude-compatible API endpoint rather than direct Anthropic API:

```yaml
env:
  ANTHROPIC_BASE_URL: https://api.minimax.io/anthropic
with:
  anthropic_api_key: ${{ secrets.MINIMAX_API_KEY }}
```

This configuration allows the workflow to use MiniMax's infrastructure while maintaining compatibility with the Anthropic API format.

**Sources:** [.github/workflows/claude-review.yml:33-35](), [.github/workflows/claude-review.yml:68-70]()

### Model Selection

The workflow uses the `MiniMax-M2.5` model:

```
--model MiniMax-M2.5
```

This is specified in the `claude_args` parameter for both jobs.

**Sources:** [.github/workflows/claude-review.yml:51](), [.github/workflows/claude-review.yml:71]()

### GitHub Permissions

The workflow requires specific GitHub token permissions:

| Permission | Access Level | Purpose |
|-----------|-------------|---------|
| `contents` | `read` | Access repository code |
| `pull-requests` | `write` | Post PR comments |
| `issues` | `write` | Reply to issue comments |
| `id-token` | `write` | OIDC authentication |

**Sources:** [.github/workflows/claude-review.yml:12-16]()

---

## Integration with Development Workflow

### Pull Request Template Integration

The PR template includes a checklist item for AI code review:

```markdown
- [ ] AI code review passed (auto-triggered on PR)
```

This reminds developers that code review is automatically performed and should be addressed before merging.

**Sources:** [.github/pull_request_template.md:19]()

### Review Quality Expectations

The checklist also requires:

- Linting passes (`pnpm run lint`)
- Build succeeds (`pnpm build`)
- Self-review completed
- Documentation updated

The AI review complements these manual checks by focusing on deeper issues like logic errors, type safety, and architectural concerns.

**Sources:** [.github/pull_request_template.md:15-19]()

### Workflow Execution Flow

```mermaid
graph LR
    subgraph "Developer Actions"
        CreatePR["Create/Update PR"]
        MentionClaude["Comment with @claude"]
        SelfReview["Complete self-review"]
    end
    
    subgraph "Automated Checks"
        Lint["pnpm run lint"]
        Build["pnpm build"]
        AutoReview["Claude auto-review"]
    end
    
    subgraph "Interactive Assistance"
        ClaudeQA["Claude Q&A"]
        CodeChanges["Optional code edits"]
    end
    
    subgraph "Review Outcome"
        AddressFindings["Address review findings"]
        Merge["Merge PR"]
    end
    
    CreatePR --> AutoReview
    CreatePR --> Lint
    CreatePR --> Build
    CreatePR --> SelfReview
    
    MentionClaude --> ClaudeQA
    ClaudeQA --> CodeChanges
    
    AutoReview --> AddressFindings
    Lint --> AddressFindings
    Build --> AddressFindings
    SelfReview --> AddressFindings
    CodeChanges --> AddressFindings
    
    AddressFindings --> Merge
```

**Sources:** [.github/workflows/claude-review.yml:1-72](), [.github/pull_request_template.md:1-20]()

---

## Configuration Summary

### Auto-Review Job Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Model | `MiniMax-M2.5` | AI model for code analysis |
| Max Turns | `20` | Maximum tool execution cycles |
| Timeout | `10 minutes` | Job execution time limit |
| Tools | `Bash(git:*), Bash(gh:*), Read, Glob, Grep, WebFetch, Write` | Available operations |
| Concurrency | Cancel in progress | Prevents redundant reviews |

**Sources:** [.github/workflows/claude-review.yml:19-51]()

### Interactive Job Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Model | `MiniMax-M2.5` | AI model for Q&A |
| Max Turns | `20` | Maximum tool execution cycles |
| Timeout | `15 minutes` | Extended time for complex questions |
| Tools | `Bash(git:*), Bash(gh:*), Read, Glob, Grep, WebFetch, Edit, Write` | Includes Edit capability |
| Concurrency | No cancellation | Allows parallel conversations |

**Sources:** [.github/workflows/claude-review.yml:53-71]()

---

# Page: Workflow Orchestrator

# Workflow Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)

</details>



This page documents the `vibe` command — the single entry point for the AI development workflow — covering argument parsing, mode determination, the `workflow.json` state schema, the stage execution loop, dependency loading, and error recovery.

For the individual stages that the orchestrator dispatches to, see the Creation Pipeline ([3.2](#3.2)) and Change Pipeline ([3.3](#3.3)). For an overview of the broader AI workflow system, see [3](#3).

---

## Entry Point

The orchestrator is defined in [.claude/commands/vibe.md](.claude/commands/vibe.md)(). It is invoked as a Claude slash command:

```
/vibe {AppName} [Description]
/vibe {AppName} [--from=XX]
```

All orchestration logic — mode selection, state initialization, stage dispatch, and artifact management — runs from this single file.

---

## Argument Parsing

[.claude/commands/vibe.md:5-11]()

The `$ARGUMENTS` variable is parsed as `{AppName} [Description]`. The table below maps argument combinations to their resulting modes:

| Arguments | `workflow.json` state | Resulting mode |
|---|---|---|
| `AppName Description` | File does not exist | **Creation mode** |
| `AppName Description` | Exists, all stages completed | **Change mode** |
| `AppName Description` | Exists, not fully completed | **Resume mode** (Description ignored) |
| `AppName` (no Description) | Exists | **Resume mode** |
| `AppName --from=XX` | Exists | **Resume mode** (rewound to stage XX) |

---

## Mode Determination Logic

[.claude/commands/vibe.md:13-22]()

The orchestrator reads `.claude/thinking/{AppName}/workflow.json` to determine which mode to enter. The full decision tree:

**Mode Determination — `.claude/thinking/{AppName}/workflow.json`**

```mermaid
flowchart TD
    START[""/vibe AppName args""]
    READ{"\"Read\n.claude/thinking/{AppName}/workflow.json\""}
    START --> READ

    READ -->|"\"File does not exist\""| CREATE["\"Creation Mode\nInitialize 6-stage pipeline\nmode = 'create'\""]
    READ -->|"\"File exists\nNo Description in args\""| RESUME["\"Resume Mode\nContinue from currentStage\""]
    READ -->|"\"File exists\nDescription provided\""| ALLCOMPLETE{"\"All stages\nstatus = completed?\""}

    ALLCOMPLETE -->|"\"No\""| RESUME_WARN["\"Resume Mode\nIgnore new Description\nWarn: finish current workflow first\""]
    ALLCOMPLETE -->|"\"Yes\""| CHANGE["\"Change Mode\nReplace with 4-stage change pipeline\nmode = 'change'\""]

    RESUME -->|"\"--from=XX flag present\""| REWIND["\"Reset target stage + all\nsubsequent stages to pending\nUpdate currentStage\""]
```

Sources: [.claude/commands/vibe.md:13-22](), [.claude/commands/vibe.md:60-64]()

---

## Workflow State File

The orchestrator stores all persistent state in `.claude/thinking/{AppName}/workflow.json`. There are two distinct schemas depending on the active pipeline.

### Creation Mode Schema

[.claude/commands/vibe.md:67-85]()

```
.claude/thinking/{AppName}/workflow.json
```

| Field | Type | Description |
|---|---|---|
| `appName` | string | The `{AppName}` argument |
| `mode` | `"create"` | Fixed value for creation mode |
| `description` | string | User's original requirement description |
| `currentStage` | string | ID of the stage currently being executed |
| `stages` | object | Map of stage ID → `{ status, outputFile }` |
| `createdAt` | string | ISO timestamp of initial creation |
| `updatedAt` | string | ISO timestamp of last update |

Stage status values: `"pending"` → `"in_progress"` → `"completed"`

| Stage ID | `outputFile` |
|---|---|
| `01-analysis` | `outputs/requirement-breakdown.json` |
| `02-architecture` | `outputs/solution-design.json` |
| `03-planning` | `outputs/workflow-todolist.json` |
| `04-codegen` | `null` |
| `05-assets` | `outputs/asset-manifest.json` |
| `06-integration` | `null` |

### Change Mode Schema

[.claude/commands/vibe.md:87-104]()

| Field | Type | Description |
|---|---|---|
| `appName` | string | The `{AppName}` argument |
| `mode` | `"change"` | Fixed value for change mode |
| `description` | string | Original creation description (preserved, not overwritten) |
| `changeDescription` | string | Current change requirement description |
| `currentStage` | string | ID of the stage currently being executed |
| `stages` | object | Map of stage ID → `{ status, outputFile }` |
| `createdAt` | string | ISO timestamp (inherited from creation) |
| `updatedAt` | string | ISO timestamp of last update |

| Stage ID | `outputFile` |
|---|---|
| `01-change-analysis` | `outputs/change-analysis.json` |
| `02-change-planning` | `outputs/change-todolist.json` |
| `03-change-codegen` | `null` |
| `04-change-verification` | `null` |

Sources: [.claude/commands/vibe.md:65-104]()

---

## State Initialization

[.claude/commands/vibe.md:46-64]()

Before entering the execution loop, the orchestrator initializes state based on the determined mode:

**Creation mode:**
1. Create directory `.claude/thinking/{AppName}/outputs/`
2. Write `workflow.json` with `mode = "create"`, all stages `"pending"`, `currentStage = "01-analysis"`
3. Store the user's `Description` in the `description` field

**Change mode:**
1. Update existing `workflow.json`, set `mode = "change"`
2. Replace `stages` map with the 4 change-mode stages, all set to `"pending"`
3. Set `currentStage = "01-change-analysis"`
4. Store the new `Description` in `changeDescription`; leave `description` unchanged

**Resume mode:**
1. Read `currentStage` directly from the existing `workflow.json`
2. If `--from=XX` is present: reset stage `XX` and all subsequent stages to `"pending"`, update `currentStage` to `XX`

---

## Stage Execution Loop

[.claude/commands/vibe.md:106-135]()

After initialization, the orchestrator enters a loop over the active stage list. Each iteration follows four sub-steps:

**Stage Execution Loop — File System Interactions**

```mermaid
flowchart TD
    LOOP["\"For currentStage until all completed\""]

    STEP_A["\"2a. Load Stage Definition\n.claude/workflow/stages/{currentStage}.md\nParse: requires_rules, requires_outputs, produces\""]
    STEP_B["\"2b. Load Dependencies\n.claude/workflow/rules/{rule} (each requires_rules)\n.claude/thinking/{AppName}/outputs/{output} (each requires_outputs)\""]
    STEP_C["\"2c. Execute Stage Instructions\nRun workflow defined in stage definition file\""]
    STEP_D["\"2d. Save Artifacts and Advance State\nWrite artifact to .claude/thinking/{AppName}/outputs/\nUpdate workflow.json\""]

    LOOP --> STEP_A
    STEP_A --> STEP_B
    STEP_B --> STEP_C
    STEP_C --> STEP_D
    STEP_D -->|"\"More stages remaining\""| LOOP
    STEP_D -->|"\"Last stage completed\""| REPORT["\"Output Completion Report\""]
```

Sources: [.claude/commands/vibe.md:106-135]()

### 2a. Load Stage Definition

The orchestrator reads the stage's definition file at:

```
.claude/workflow/stages/{currentStage}.md
```

Three frontmatter fields are parsed:

| Frontmatter Key | Purpose |
|---|---|
| `requires_rules` | List of rule file names to load as context |
| `requires_outputs` | List of prior artifact filenames to load as context |
| `produces` | Filename of the artifact this stage will write |

### 2b. Load Dependencies

- Each `requires_rules` entry is read from `.claude/workflow/rules/{rule}`
- Each `requires_outputs` entry is read from `.claude/thinking/{AppName}/outputs/{output}`

Both sets of content become input context for stage execution.

### 2c. Execute Stage Instructions

The orchestrator follows the workflow instructions defined in the loaded stage definition file. The actual logic is stage-specific and documented per stage in sections [3.2.1](#3.2.1) through [3.2.6](#3.2.6) (creation) and [3.3.1](#3.3.1) through [3.3.4](#3.3.4) (change).

### 2d. Save Artifacts & Advance State

[.claude/commands/vibe.md:128-135]()

After a stage completes:

1. If `produces` is non-empty: confirm the artifact was written to `.claude/thinking/{AppName}/outputs/`
2. Update `workflow.json`:
   - Current stage `status` → `"completed"`
   - Next stage `status` → `"in_progress"`
   - `currentStage` → next stage ID
   - `updatedAt` → current timestamp
3. If this was the last stage: mark as `"completed"` and output the completion report

---

## Completion Reports

[.claude/commands/vibe.md:137-159]()

Upon finishing all stages, the orchestrator prints a summary report. The format differs by mode.

**Creation mode report fields:**

| Field | Content |
|---|---|
| App name | `{AppName}` |
| Access URL | `http://localhost:3000/{app-name}` |
| Artifacts directory | `.claude/thinking/{AppName}/outputs/` |
| Stage duration | Status of each stage |

**Change mode report fields:**

| Field | Content |
|---|---|
| App name | `{AppName}` |
| Change type | `{changeType}` from change-analysis |
| Change summary | Human-readable summary |
| Access URL | `http://localhost:3000/{app-name}` |
| Build status | Result of `pnpm build` |
| Changed files | Count of added / modified / deleted files |

### Post-Change State Restoration

[.claude/commands/vibe.md:159]()

After a change pipeline completes, the orchestrator restores `workflow.json` to creation-complete state: `mode` is reset to `"create"`, the `stages` map is replaced with the six creation-mode stages all marked `"completed"`. This ensures the next `/vibe {AppName} {Description}` invocation correctly enters change mode rather than resume mode.

---

## Error Handling

[.claude/commands/vibe.md:161-165]()

| Failure scenario | Behavior |
|---|---|
| Stage execution fails | Error is recorded in the thinking file; `workflow.json` keeps the current stage as `"in_progress"` |
| User wants to retry | `/vibe {AppName}` resumes from the `in_progress` stage |
| User wants to re-run from a specific stage | `/vibe {AppName} --from=XX` resets that stage and all subsequent stages to `"pending"` |

No stages are automatically retried. All recovery is user-initiated via the same `/vibe` entry point.

---

## File and Directory Layout

The following diagram maps the orchestrator's runtime file interactions to their locations on disk:

**Orchestrator File System Layout — `.claude/` tree**

```mermaid
graph TD
    VIBE["\"Entry Point\n.claude/commands/vibe.md\""]

    subgraph THINKING["\" .claude/thinking/{AppName}/\""]
        WF["\"workflow.json\n(mode, currentStage, stages)\""]
        subgraph OUTPUTS["\"outputs/\""]
            RB["\"requirement-breakdown.json\""]
            SD["\"solution-design.json\""]
            WT["\"workflow-todolist.json\""]
            AM["\"asset-manifest.json\""]
            CA["\"change-analysis.json\""]
            CT["\"change-todolist.json\""]
        end
    end

    subgraph STAGES["\" .claude/workflow/stages/\""]
        S01["\"01-analysis.md\""]
        S02["\"02-architecture.md\""]
        S03["\"03-planning.md\""]
        S04["\"04-codegen.md\""]
        S05["\"05-assets.md\""]
        S06["\"06-integration.md\""]
        SC1["\"01-change-analysis.md\""]
        SC2["\"02-change-planning.md\""]
        SC3["\"03-change-codegen.md\""]
        SC4["\"04-change-verification.md\""]
    end

    subgraph RULES["\" .claude/workflow/rules/\""]
        R1["\"app-definition.md\""]
        R2["\"data-interaction.md\""]
        R3["\"concurrent-execution.md\""]
        R4["\"design-tokens.md\""]
        R5["\"... other rule files\""]
    end

    VIBE -->|"\"reads/writes\""| WF
    VIBE -->|"\"reads stage definition\""| STAGES
    STAGES -->|"\"requires_rules resolves to\""| RULES
    STAGES -->|"\"requires_outputs resolves to\""| OUTPUTS
    STAGES -->|"\"produces written to\""| OUTPUTS
```

Sources: [.claude/commands/vibe.md:106-135]()

---

# Page: Creation Pipeline

# Creation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)

</details>



This page describes the six-stage creation pipeline that the `vibe` command runs when generating a new VibeApp from scratch. It covers the sequence of stages, the artifact each stage produces, and how those artifacts are consumed by downstream stages via `requires_outputs`.

For the orchestrator logic that selects and drives this pipeline (mode determination, `workflow.json` schema, error recovery), see the [Workflow Orchestrator](#3.1). For the four-stage change pipeline that runs after a creation workflow is complete, see the [Change Pipeline](#3.3).

---

## Pipeline Overview

When the `vibe` command initializes creation mode, it writes a `workflow.json` that lists six stages, each with an `outputFile` field pointing to an artifact under `.claude/thinking/{AppName}/outputs/`. Stages execute in strict sequence; the orchestrator advances `currentStage` and marks status `completed` only after a stage successfully writes its artifact.

**Stage sequence and artifact chain:**

```mermaid
flowchart LR
    S1["01-analysis"]
    S2["02-architecture"]
    S3["03-planning"]
    S4["04-codegen"]
    S5["05-assets"]
    S6["06-integration"]

    S1 -->|"requirement-breakdown.json"| S2
    S2 -->|"solution-design.json"| S3
    S3 -->|"workflow-todolist.json"| S4
    S4 -->|"code files in src/pages/{AppName}/"| S5
    S5 -->|"asset-manifest.json"| S6
    S6 -->|"route + registry + meta docs"| DONE["App live"]

    style S5 stroke-dasharray: 5 5
```

Sources: [`.claude/commands/vibe.md:24-33`](), [`.claude/commands/vibe.md:66-85`]()

---

## Stage Summary Table

| Stage | Name | Rule Inputs | Artifact Output | `outputFile` in `workflow.json` |
|---|---|---|---|---|
| `01-analysis` | Requirement Analysis | `app-definition.md` | `requirement-breakdown.json` | `outputs/requirement-breakdown.json` |
| `02-architecture` | Architecture Design | `app-definition.md`, `data-interaction.md` | `solution-design.json` | `outputs/solution-design.json` |
| `03-planning` | Task Planning | _(none)_ | `workflow-todolist.json` | `outputs/workflow-todolist.json` |
| `04-codegen` | Code Generation | `app-definition.md`, `responsive-layout.md`, `data-interaction.md` | _(code files, no JSON artifact)_ | `null` |
| `05-assets` | Asset Generation | _(none)_ | `asset-manifest.json` | `outputs/asset-manifest.json` |
| `06-integration` | Project Integration | `guide-md.md`, `meta-yaml.md` | _(route, registry, meta files)_ | `null` |

Sources: [`.claude/commands/vibe.md:74-84`](), [`.claude/workflow/stages/01-analysis.md:1-7`](), [`.claude/workflow/stages/02-architecture.md:1-8`](), [`.claude/workflow/stages/03-planning.md:1-7`](), [`.claude/workflow/stages/04-codegen.md:1-9`](), [`.claude/workflow/stages/05-assets.md:1-7`](), [`.claude/workflow/stages/06-integration.md:1-8`]()

---

## Artifact Dependency Graph

Each stage declares its input dependencies in its frontmatter under `requires_outputs`. The orchestrator resolves these by reading from `.claude/thinking/{AppName}/outputs/`. This diagram maps stage names to their exact artifact file names.

**Artifact file dependency graph:**

```mermaid
flowchart TD
    DESC["User Description\n(workflow.json: description field)"]

    RB["requirement-breakdown.json"]
    SD["solution-design.json"]
    WT["workflow-todolist.json"]
    AM["asset-manifest.json"]

    subgraph SRC["src/pages/{AppName}/"]
        CODE["components/, pages/, actions/,\nrepositories/, styles/, index.tsx"]
        ASSETS["assets/icon.jpg + named assets"]
        DATA["data/ seed JSON\nmeta/meta_cn/ + meta/meta_en/"]
    end

    ROUTER["src/routers/index.tsx"]
    REGISTRY["src/lib/appRegistry.ts\n(APP_STATIC_REGISTRY)"]

    DESC -->|"01-analysis reads"| RB
    RB -->|"02-architecture reads"| SD
    SD -->|"03-planning reads"| WT
    WT -->|"04-codegen reads"| CODE
    SD -->|"04-codegen reads"| CODE
    SD -->|"05-assets reads assets field"| ASSETS
    ASSETS -->|"05-assets writes"| AM
    AM -->|"06-integration reads"| DATA
    SD -->|"06-integration reads"| DATA
    CODE -->|"06-integration registers"| ROUTER
    CODE -->|"06-integration registers"| REGISTRY
```

Sources: [`.claude/workflow/stages/01-analysis.md:1-7`](), [`.claude/workflow/stages/02-architecture.md:1-8`](), [`.claude/workflow/stages/03-planning.md:1-7`](), [`.claude/workflow/stages/04-codegen.md:1-9`](), [`.claude/workflow/stages/05-assets.md:1-32`](), [`.claude/workflow/stages/06-integration.md:18-55`]()

---

## Stage Descriptions

### Stage 01 — Requirement Analysis

**Stage file**: [`.claude/workflow/stages/01-analysis.md`]()  
**Rule input**: `app-definition.md`  
**Produces**: `requirement-breakdown.json`

The agent acts as a product designer and translates the user's raw description into a structured JSON. It uses a four-step workflow: establishing a thinking anchor (written to `.claude/thinking/{AppName}/01-requirement-analysis.md`), studying 1–2 competitor desktop applications, defining the feature boundary under the Dual-Role Closed System constraint, and finally generating the `RequirementBreakdown` JSON.

The output captures the app's category, layout patterns, interaction model, view list, object definitions, and window mode breakpoints.

> **Key constraint**: Features involving social interactions, cloud sync, online recommendations, third-party APIs, or any external data sources are prohibited. Only local user and remote Agent LLM roles exist.

For full schema and workflow steps, see [Stage 01: Requirements Analysis](#3.2.1).

Sources: [`.claude/workflow/stages/01-analysis.md:1-91`]()

---

### Stage 02 — Architecture Design

**Stage file**: [`.claude/workflow/stages/02-architecture.md`]()  
**Rule inputs**: `app-definition.md`, `data-interaction.md`  
**Artifact inputs**: `requirement-breakdown.json`  
**Produces**: `solution-design.json`

The agent acts as a frontend architect and transforms the `RequirementBreakdown` into a complete `SolutionDesign`. The technology stack is fixed: React 18+, TypeScript, Vite, CSS Modules, Lucide React — no backend, no external APIs.

The design covers:
- **`designSystem`** — colors, typography, spacing (8px grid), interaction tokens
- **`views`** — per-view layout, navigation graph
- **`components`** — layered as `page | container | component | common`
- **`storage`** — TypeScript schemas, NAS paths, Repository list, optional `state.json`
- **`actions`** — business actions and `REFRESH_{COLLECTION}` actions
- **`windowModes`** — breakpoints, mini-mode, fixed element behavior
- **`assets`** — list of images to generate in stage 05
- **`checkpoints`** — CP-01 through CP-06 skeleton used by stage 03
- **`fileStructure`** — directory tree under `src/pages/{AppName}/`

For full schema and workflow steps, see [Stage 02: Architecture Design](#3.2.2).

Sources: [`.claude/workflow/stages/02-architecture.md:1-102`]()

---

### Stage 03 — Task Planning

**Stage file**: [`.claude/workflow/stages/03-planning.md`]()  
**Rule inputs**: _(none)_  
**Artifact inputs**: `solution-design.json`  
**Produces**: `workflow-todolist.json`

The agent acts as a project manager and expands the `SolutionDesign.checkpoints` skeleton into a linearly ordered, atomic task list. Each task is typed as one of:

| Task Type | Action Type | Purpose |
|---|---|---|
| `setup` | `run_command` | Create directories |
| `scaffold` | `create_file` | Types, constants, CSS variables |
| `codegen` | `generate_code` | Components, hooks, repositories, stores |
| `ui_gen` | `generate_h5_page` | Page-level UI |
| `config` | `update_file` | Route and export modifications |
| `verify` | `run_command` | Build verification |

The six canonical checkpoints (CP-01 through CP-06) partition the task list: scaffolding → data layer → UI skeleton → core features → action integration → final polish.

For full schema and checkpoint definitions, see [Stage 03: Task Planning](#3.2.3).

Sources: [`.claude/workflow/stages/03-planning.md:1-105`]()

---

### Stage 04 — Code Generation

**Stage file**: [`.claude/workflow/stages/04-codegen.md`]()  
**Rule inputs**: `app-definition.md`, `responsive-layout.md`, `data-interaction.md`  
**Artifact inputs**: `solution-design.json`, `workflow-todolist.json`  
**Produces**: _(no JSON artifact; writes code files directly to `src/pages/{AppName}/`)_

The agent executes tasks from `WorkflowTodoList` in order. This is the only stage that writes directly to `src/`. Key behavioral rules:

- **`APP_ID` assignment**: Before generating `actions/constants.ts`, the agent reads `src/lib/appRegistry.ts` to find the maximum existing `appId` in `APP_STATIC_REGISTRY`, then assigns `APP_ID = max + 1`.
- **No mocks or placeholders**: All features must be genuinely functional. `TODO` comments, empty function bodies, and hardcoded data are prohibited.
- **All data operations** go through `@/lib` — direct calls to `@gui/vibe-container` are prohibited.
- **Lifecycle reporting** is restricted to `index.tsx` only.
- After each task, the agent verifies the file exists and imports are correct. After each checkpoint, it runs the checkpoint's acceptance `checks`.

For full code standards and action type handling, see [Stage 04: Code Generation](#3.2.4).

Sources: [`.claude/workflow/stages/04-codegen.md:1-72`]()

---

### Stage 05 — Asset Generation _(conditional)_

**Stage file**: [`.claude/workflow/stages/05-assets.md`]()  
**Rule inputs**: _(none)_  
**Artifact inputs**: `solution-design.json` (`assets` field)  
**Produces**: `asset-manifest.json`

**Skip condition**: If `solution-design.json` has no `assets` field or it is an empty array, this stage writes `{ "assets": [], "skipped": true }` to `asset-manifest.json` and immediately marks itself complete.

When assets are required, the stage generates images one by one using available image generation tooling (falling back to CSS gradient/SVG placeholders), then generates a mandatory `icon.jpg`.

All assets are saved to `src/pages/{AppName}/assets/`. The `asset-manifest.json` records each asset's `path` and `importPath` (using the `@/pages/{AppName}/assets/` alias) for stage 06 to reference.

For the full generation process and manifest schema, see [Stage 05: Asset Generation](#3.2.5).

Sources: [`.claude/workflow/stages/05-assets.md:1-126`]()

---

### Stage 06 — Project Integration

**Stage file**: [`.claude/workflow/stages/06-integration.md`]()  
**Rule inputs**: `guide-md.md`, `meta-yaml.md`  
**Artifact inputs**: `solution-design.json`  
**Produces**: _(no JSON artifact; writes to `src/routers/`, `src/lib/appRegistry.ts`, and app meta directories)_

This stage has two phases.

**Phase 1 — System Integration:**

1. Dependency check: `lucide-react`, `clsx`, `tailwind-merge` installed via `pnpm add -w`.
2. Route registration in `src/routers/index.tsx`: adds a `lazy()` import and a route entry at `/{app-name}` (kebab-case).
3. Registry entry in `src/lib/appRegistry.ts` (`APP_STATIC_REGISTRY`): adds an object with `appId`, `appName`, `route`, `displayName`, `sourceDir`, `icon`, `color`, and `defaultSize`. Without this entry the app will not appear on the desktop and Agent actions will not be routed to it.
4. Lint check (`pnpm run lint`) — must produce 0 errors.
5. Build verification (`pnpm build`) and runtime check (`pnpm dev`).

**Phase 2 — Deliverable Generation:**

| Deliverable | Location | Content |
|---|---|---|
| Seed data | `src/pages/{AppName}/data/` | 3–5 pure JSON items per collection |
| Chinese guide | `src/pages/{AppName}/meta/meta_cn/guide.md` | Folder structure, field types, state.json, sync scenarios |
| English guide | `src/pages/{AppName}/meta/meta_en/guide.md` | Same, English |
| Chinese metadata | `src/pages/{AppName}/meta/meta_cn/meta.yaml` | `app_id`, `app_name`, actions array |
| English metadata | `src/pages/{AppName}/meta/meta_en/meta.yaml` | Same, English |

For `guide.md` and `meta.yaml` specifications, see [guide.md Specification](#5.1) and [meta.yaml Specification](#5.2). For the full integration steps, see [Stage 06: Project Integration](#3.2.6).

Sources: [`.claude/workflow/stages/06-integration.md:1-104`]()

---

## File System Footprint After Completion

**All files written by a complete creation pipeline run:**

```mermaid
flowchart TD
    subgraph CLAUDE[".claude/thinking/{AppName}/"]
        WF["workflow.json\n(all stages: completed)"]
        O1["outputs/requirement-breakdown.json"]
        O2["outputs/solution-design.json"]
        O3["outputs/workflow-todolist.json"]
        O5["outputs/asset-manifest.json"]
        T1["01-requirement-analysis.md"]
        T2["02-architecture-design.md"]
        T3["03-task-planning.md"]
        T4["04-code-generation.md"]
    end

    subgraph SRC["src/"]
        ROUTER["routers/index.tsx\n(route added)"]
        REGISTRY["lib/appRegistry.ts\n(APP_STATIC_REGISTRY entry added)"]
        subgraph APP["pages/{AppName}/"]
            IDX["index.tsx"]
            ACTIONS["actions/constants.ts\n(APP_ID, APP_NAME)"]
            COMPONENTS["components/"]
            PAGES["pages/"]
            REPOS["repositories/"]
            STYLES["styles/"]
            STORE["store/"]
            ASSETS_DIR["assets/icon.jpg\n+ named assets"]
            DATA_DIR["data/ (seed JSON)"]
            META["meta/meta_cn/\nmeta/meta_en/\n(guide.md, meta.yaml)"]
        end
    end
```

Sources: [`.claude/commands/vibe.md:66-85`](), [`.claude/workflow/stages/04-codegen.md:55-64`](), [`.claude/workflow/stages/05-assets.md:79-101`](), [`.claude/workflow/stages/06-integration.md:18-99`]()

---

# Page: Change Pipeline

# Change Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)

</details>



The Change Pipeline is the automated workflow system for modifying existing VibeApps in the OpenRoom development environment. It consists of 4 sequential stages that analyze the impact of requested changes, plan necessary modifications, implement them, and verify correctness. This pipeline is triggered by the `/vibe {AppName} {ChangeDescription}` command or automatically detected from natural language requirements.

For information about creating new VibeApps from scratch, see [Creation Pipeline](#8.3). For details on the overall workflow orchestration system, see [Workflow Orchestrator](#8.2).

**Sources:** [CLAUDE.md:1-171]()

---

## Pipeline Overview

The Change Pipeline executes 4 distinct stages when a modification to an existing VibeApp is requested. Unlike the Creation Pipeline's 6 stages that build an app from requirements, the Change Pipeline focuses on analyzing existing code, planning minimal changes, implementing them, and verifying correctness.

### Change Detection and Mode Selection

The system automatically detects change requests through two mechanisms:

1. **Explicit Command**: Direct invocation via `/vibe {AppName} {ChangeDescription}`
2. **Natural Language Detection**: Automatic inference from user messages that target existing apps

**Detection Rules:**
- User's message explicitly targets an existing App with a change request (e.g., "add lyrics feature to MusicApp")
- App name can be inferred from context (e.g., only one App exists and user requests "add a lyrics display feature")
- Change description is extracted from the user's full requirement text

**Non-triggering Cases:**
- General questions or chatting
- Explicit `/vibe` command usage (already handled)
- Fine-grained code modifications (e.g., "change this button color to red")
- Resume or re-run requests (require explicit `/vibe {AppName}` syntax)

**Sources:** [CLAUDE.md:98-123]()

### Stage Files and Workflow State

```mermaid
graph TB
    subgraph "Workflow Configuration"
        VibeEntry["vibe.md<br/>.claude/commands/"]
        StageFiles["Stage Definitions<br/>.claude/workflow/stages/"]
        GlobalRules["Global Rules<br/>.claude/rules/"]
    end
    
    subgraph "Change Pipeline Stages"
        Stage01["01-change-analysis.md<br/>Change Impact Analysis"]
        Stage02["02-change-planning.md<br/>Change Task Planning"]
        Stage03["03-change-codegen.md<br/>Change Code Implementation"]
        Stage04["04-change-verification.md<br/>Change Verification"]
    end
    
    subgraph "Per-App State Storage"
        WorkflowState["workflow.json<br/>.claude/thinking/{AppName}/"]
        OutputsDir["outputs/<br/>Analysis & Planning Artifacts"]
    end
    
    subgraph "Global Constraints"
        DataRule["data-interaction.md<br/>NAS Storage Patterns"]
        DesignRule["design-tokens.md<br/>UI Consistency"]
        ConcurrentRule["concurrent-execution.md<br/>Task Scheduling"]
        CheckRule["post-task-check.md<br/>Quality Bar"]
    end
    
    VibeEntry -->|"Loads on-demand"| Stage01
    Stage01 --> Stage02
    Stage02 --> Stage03
    Stage03 --> Stage04
    
    Stage01 -->|"Writes state"| WorkflowState
    Stage02 -->|"Writes state"| WorkflowState
    Stage03 -->|"Writes state"| WorkflowState
    Stage04 -->|"Writes state"| WorkflowState
    
    Stage02 -->|"Writes artifacts"| OutputsDir
    Stage03 -->|"Writes artifacts"| OutputsDir
    
    GlobalRules --> DataRule
    GlobalRules --> DesignRule
    GlobalRules --> ConcurrentRule
    GlobalRules --> CheckRule
    
    DataRule -.->|"Enforced by"| Stage03
    DesignRule -.->|"Enforced by"| Stage03
    ConcurrentRule -.->|"Enforced by all stages"| Stage02
    CheckRule -.->|"Enforced by"| Stage04
```

**Diagram: Change Pipeline Stage Files and State Management**

**Sources:** [CLAUDE.md:45-82](), [CLAUDE.md:84-96]()

---

## Stage 1: Change Impact Analysis

The first stage analyzes the existing VibeApp codebase to understand the scope and impact of the requested change.

### Responsibilities

| Analysis Area | Purpose |
|---------------|---------|
| **Code Review** | Examine existing app structure in `src/pages/{AppName}/` |
| **Dependency Mapping** | Identify affected components, pages, and data flows |
| **Impact Assessment** | Determine which files and modules require modification |
| **Risk Analysis** | Identify potential side effects or breaking changes |
| **Compatibility Check** | Verify change aligns with global rules and design patterns |

### Analysis Output

The stage produces structured analysis artifacts stored in `.claude/thinking/{AppName}/outputs/`:

- **Change scope definition**: List of files to modify vs. create
- **Dependency graph**: Components and modules affected by the change
- **Risk assessment**: Potential issues and mitigation strategies
- **Compatibility report**: Alignment with data interaction patterns, design tokens, and repository patterns

### File Structure Inspection

```mermaid
graph LR
    subgraph "Existing App Structure"
        AppDir["src/pages/{AppName}/"]
        Components["components/<br/>UI Components"]
        Pages["pages/<br/>H5 Sub-pages"]
        Store["store/<br/>Context/Reducer"]
        Actions["actions/<br/>Action Definitions"]
        Data["data/<br/>Seed Data JSON"]
        Meta["meta/<br/>meta_cn/ meta_en/"]
    end
    
    subgraph "Impact Analysis Process"
        Analyzer["01-change-analysis.md"]
        ScopeMap["Scope Mapping"]
        DepGraph["Dependency Graph"]
        RiskEval["Risk Evaluation"]
    end
    
    AppDir --> Components
    AppDir --> Pages
    AppDir --> Store
    AppDir --> Actions
    AppDir --> Data
    AppDir --> Meta
    
    Analyzer -->|"Examines"| AppDir
    Analyzer --> ScopeMap
    Analyzer --> DepGraph
    Analyzer --> RiskEval
    
    Components -.->|"May affect"| ScopeMap
    Store -.->|"May affect"| ScopeMap
    Actions -.->|"May affect"| ScopeMap
```

**Diagram: Impact Analysis Process**

**Sources:** [CLAUDE.md:24-43](), [CLAUDE.md:58-61]()

---

## Stage 2: Change Task Planning

Based on the impact analysis, this stage creates a detailed execution plan for implementing the change.

### Planning Outputs

The stage generates structured task plans stored in `.claude/thinking/{AppName}/outputs/`:

**Task Breakdown Structure:**
```
workflow-todolist.json
├── Tasks grouped by file/module
├── Sequential dependencies
├── Parallel execution opportunities
└── Estimated complexity per task
```

### Task Categories

| Category | Description | Examples |
|----------|-------------|----------|
| **Component Modification** | Update existing UI components | Add new props, modify render logic |
| **State Management** | Adjust store/reducer patterns | Add actions, update context providers |
| **Data Schema** | Modify repository interfaces | Change data models, update schemas |
| **Asset Generation** | Create or update visual assets | Icons, images for new features |
| **Metadata Update** | Modify meta.yaml and guide.md | Document new features, update capabilities |
| **Test Coverage** | Add/update unit and E2E tests | Test new behavior, update assertions |

### Concurrent Execution Planning

The planning stage follows `concurrent-execution.md` rules to identify tasks that can run in parallel:

- Independent component modifications can execute concurrently
- Data schema changes must complete before dependent component updates
- Asset generation can run parallel to code modifications if no dependencies exist
- Test writing can begin after task definitions are finalized

**Sources:** [CLAUDE.md:59](), [CLAUDE.md:70-71](), [CLAUDE.md:84-96]()

---

## Stage 3: Change Code Implementation

The implementation stage executes the planned modifications to the existing VibeApp codebase.

### Implementation Process

```mermaid
graph TB
    subgraph "Task Execution"
        TaskList["workflow-todolist.json"]
        Executor["03-change-codegen.md"]
        
        TaskList --> Executor
    end
    
    subgraph "Code Modifications"
        ModifyComponents["Modify components/<br/>Update UI components"]
        ModifyPages["Modify pages/<br/>Update H5 pages"]
        ModifyStore["Modify store/<br/>Update state management"]
        ModifyActions["Modify actions/<br/>Add/update actions"]
        UpdateMeta["Update meta/<br/>meta.yaml + guide.md"]
    end
    
    subgraph "Repository Pattern Enforcement"
        DataRule2["data-interaction.md"]
        RepoPattern["Repository Pattern<br/>@/lib storage access"]
        CloudNAS["Cloud NAS Integration"]
    end
    
    subgraph "Design Consistency"
        DesignRule2["design-tokens.md"]
        TailwindCSS["Tailwind CSS for pages"]
        CSSModules["CSS Modules for components"]
        LucideIcons["Lucide React icons"]
    end
    
    Executor --> ModifyComponents
    Executor --> ModifyPages
    Executor --> ModifyStore
    Executor --> ModifyActions
    Executor --> UpdateMeta
    
    DataRule2 -.->|"Enforces"| ModifyStore
    DataRule2 -.->|"Enforces"| ModifyActions
    RepoPattern -.->|"Implements"| ModifyActions
    RepoPattern --> CloudNAS
    
    DesignRule2 -.->|"Enforces"| ModifyComponents
    DesignRule2 -.->|"Enforces"| ModifyPages
    ModifyPages --> TailwindCSS
    ModifyComponents --> CSSModules
    ModifyComponents --> LucideIcons
```

**Diagram: Code Implementation and Rule Enforcement**

### Implementation Constraints

**Technology Stack Compliance:**
- **Framework**: React 18 + TypeScript + Vite (no changes allowed)
- **Styling**: Tailwind CSS for H5 pages, CSS Modules for components
- **Icons**: Lucide React only (no emoji)
- **Storage**: Repository pattern via `@/lib` for all data access
- **Communication**: `postMessage` via `@/lib` for agent interaction

**File Modification Rules:**
- Maintain existing file structure in `src/pages/{AppName}/`
- Preserve component boundaries and separation of concerns
- Update `index.tsx` only for lifecycle reporting changes
- Keep seed data in `data/` as JSON files
- Update both `meta_cn/` and `meta_en/` for any feature changes

### Data Interaction Enforcement

All data access must follow the repository pattern defined in `data-interaction.md`:
- No direct localStorage or API calls from components
- All persistence through repository interfaces
- Cloud NAS integration via `@/lib` utilities
- Proper error handling and offline support

**Sources:** [CLAUDE.md:16-43](), [CLAUDE.md:60](), [CLAUDE.md:84-96]()

---

## Stage 4: Change Verification

The final stage validates that all modifications are correct, complete, and meet quality standards.

### Verification Checklist

```mermaid
graph TB
    subgraph "Verification Process"
        Verifier["04-change-verification.md"]
    end
    
    subgraph "Unit Testing Requirements"
        VitestCmd["cd apps/webuiapps && pnpm test"]
        CoverageCmd["cd apps/webuiapps && pnpm test:coverage"]
        CoverageCheck{">90% coverage<br/>on changed code?"}
    end
    
    subgraph "E2E Testing Requirements"
        PlaywrightCmd["pnpm test:e2e"]
        FlowCheck{{"Complete coverage<br/>of impacted flows?"}}
        StableSelectors["Use data-testid<br/>for UI elements"]
    end
    
    subgraph "Quality Bar Enforcement"
        PostCheck["post-task-check.md"]
        UnitPass{{"All unit tests<br/>pass?"}}
        E2EPass{{"All E2E tests<br/>pass?"}}
        ReportGen["Generate validation report"]
    end
    
    subgraph "Task Completion"
        ValidationReport["Validation Report<br/>Commands + Results"]
        Done["Task Complete"]
        Failed["Task Incomplete"]
    end
    
    Verifier --> VitestCmd
    VitestCmd --> UnitPass
    UnitPass -->|Yes| CoverageCmd
    UnitPass -->|No| Failed
    
    CoverageCmd --> CoverageCheck
    CoverageCheck -->|Yes| PlaywrightCmd
    CoverageCheck -->|No| Failed
    
    PlaywrightCmd --> FlowCheck
    FlowCheck -->|Yes| E2EPass
    FlowCheck -->|No| Failed
    StableSelectors -.->|"Required"| PlaywrightCmd
    
    E2EPass -->|Yes| PostCheck
    E2EPass -->|No| Failed
    
    PostCheck --> ReportGen
    ReportGen --> ValidationReport
    ValidationReport --> Done
```

**Diagram: Verification Process and Quality Gates**

### Quality Bar Requirements

From [CLAUDE.md:150-171](), all changes must satisfy:

| Requirement | Threshold | Validation Method |
|-------------|-----------|-------------------|
| **Unit Tests** | 100% pass rate | `cd apps/webuiapps && pnpm test` |
| **Code Coverage** | >90% on changed code | `cd apps/webuiapps && pnpm test:coverage` |
| **E2E Coverage** | Complete for impacted flows | `pnpm test:e2e` or `pnpm test:e2e:ui` |
| **Validation Report** | Exact commands + results | Included in final handoff |

### Testing Commands

**Unit Tests (Vitest):**
```bash
cd apps/webuiapps && pnpm test        # single run
cd apps/webuiapps && pnpm test:watch  # watch mode
cd apps/webuiapps && pnpm test:coverage
```

**E2E Tests (Playwright):**
```bash
pnpm test:e2e          # headless, Chromium only
pnpm test:e2e:ui       # interactive UI mode
```

**Test Configuration:**
- Unit test config: `apps/webuiapps/vitest.config.ts`
- E2E test config: `playwright.config.ts` (root)
- E2E test files: `e2e/` directory
- Dev server auto-launches on port 3000

### E2E Test Requirements

For UI behavior changes:
- **Primary user path coverage**: Test the main feature workflow
- **Key state transitions**: Verify state changes correctly
- **Meaningful assertions**: Assert successful behavior, not just presence
- **Stable selectors**: Prefer `data-testid` over class names or text

**Sources:** [CLAUDE.md:125-171](), [CLAUDE.md:61](), [CLAUDE.md:93]()

---

## Workflow State Management

The Change Pipeline maintains state in `.claude/thinking/{AppName}/workflow.json` to support resume and re-run capabilities.

### Workflow State Schema

```typescript
{
  "mode": "change",
  "appName": "ExampleApp",
  "description": "Add lyrics display feature",
  "currentStage": "03-change-codegen",
  "completedStages": [
    "01-change-analysis",
    "02-change-planning"
  ],
  "stageOutputs": {
    "01-change-analysis": {
      "timestamp": "2024-01-15T10:30:00Z",
      "artifacts": ["impact-analysis.json"]
    },
    "02-change-planning": {
      "timestamp": "2024-01-15T10:45:00Z",
      "artifacts": ["workflow-todolist.json"]
    }
  }
}
```

### Resume and Re-run Operations

**Resume from last checkpoint:**
```bash
/vibe {AppName}
```
Continues from the last incomplete stage.

**Re-run from specific stage:**
```bash
/vibe {AppName} --from=03-change-codegen
```
Restarts the workflow from the specified stage, preserving earlier outputs.

**Sources:** [CLAUDE.md:9-14](), [CLAUDE.md:72-82]()

---

## Comparison: Change Pipeline vs. Creation Pipeline

| Aspect | Change Pipeline (4 Stages) | Creation Pipeline (6 Stages) |
|--------|---------------------------|------------------------------|
| **Trigger** | Modify existing app | Create new app |
| **Stage Count** | 4 | 6 |
| **First Stage** | Change Impact Analysis | Requirement Analysis |
| **Focus** | Minimal modification scope | Complete app design |
| **Code Generation** | Modify existing files | Generate new codebase |
| **Asset Generation** | Update only affected assets | Generate all assets |
| **Integration** | Verify compatibility | Full project integration |
| **State File Prefix** | `01-change-*`, `02-change-*`, etc. | `01-*`, `02-*`, etc. |

### Stage Mapping

**Change Pipeline (4 stages):**
1. Change Impact Analysis → Examines existing code
2. Change Task Planning → Plans modifications
3. Change Code Implementation → Modifies files
4. Change Verification → Validates changes

**Creation Pipeline (6 stages):**
1. Requirement Analysis → Analyzes requirements
2. Architecture Design → Designs architecture
3. Task Planning → Plans implementation
4. Code Generation → Generates codebase
5. Asset Generation → Creates visual assets
6. Project Integration → Integrates into project

**Sources:** [CLAUDE.md:12-14](), [CLAUDE.md:52-61]()

---

## Global Rules Enforcement

All Change Pipeline stages enforce the global rules defined in `.claude/rules/`:

### data-interaction.md

- **Repository Pattern**: All data access through repository interfaces
- **Cloud NAS Integration**: Use `@/lib` utilities for persistence
- **No Direct Storage**: Components never directly access localStorage or APIs
- **Offline Support**: Proper error handling and fallback mechanisms

### design-tokens.md

- **UI Consistency**: Follow established design system
- **Styling Approach**: Tailwind CSS for H5 pages, CSS Modules for components
- **Icon Library**: Lucide React only, no emoji
- **Responsive Layout**: Follow responsive design patterns

### concurrent-execution.md

- **Task Dependencies**: Identify sequential dependencies
- **Parallel Execution**: Execute independent tasks concurrently
- **Resource Management**: Avoid conflicts in shared resources
- **Task Scheduling**: Optimize workflow execution time

### post-task-check.md

- **Unit Tests**: Must pass with >90% coverage on changed code
- **E2E Tests**: Complete coverage for impacted user flows
- **Validation Report**: Include exact commands and results
- **Known Gaps**: Explicitly report any incomplete coverage

These rules are loaded by all stages and enforced during implementation and verification.

**Sources:** [CLAUDE.md:84-96](), [CLAUDE.md:150-171]()

---

# Page: Development Rules

# Development Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)

</details>



Development Rules are markdown constraint files that govern all VibeApp code generation and modification. The `/vibe` command [Workflow Orchestrator](8.2) loads rules as prompt context before executing pipeline stages, ensuring that generated code complies with structural, API, concurrency, design, and quality standards.

Rules exist in two categories:

- **Global rules** (`.claude/rules/`): Apply to all stages and all generated code
- **Stage-specific rules** (`.claude/workflow/rules/`): Apply to particular stages based on their `requires_rules` declarations

Rules are not mechanically enforced at runtime. Instead, they are injected as constraints into the AI agent's context during code generation. The closest thing to mechanical enforcement is the quality bar defined in this document: unit tests must pass, coverage must exceed 90% on changed code, E2E tests must cover impacted flows, and verification commands must be reported.

For the runtime model these rules describe, see [VibeApp Runtime Model](7.1). For how the orchestrator loads and applies rules, see [Workflow Orchestrator](8.2), [Creation Pipeline](8.3), and [Change Pipeline](8.4).

Sources: [CLAUDE.md:84-96](), [CLAUDE.md:150-171]()

---

## Rule File Locations

Rules are split across two directories, reflecting whether they apply to the app model specifically or to all generated code quality concerns.

| Directory | Scope |
|---|---|
| `.claude/workflow/rules/` | App model rules: runtime structure, lifecycle, and layout |
| `.claude/rules/` | Global rules: APIs, concurrency, design tokens, and verification |

---

## Rule File Inventory

### Global Rules

Global rules in `.claude/rules/` are mandatory constraints across all stages. They govern API usage, concurrency patterns, visual design, and quality verification.

| File | Domain | Key Code Symbols Governed |
|---|---|---|
| `data-interaction.md` | All `@/lib` API usage, action system, file I/O, i18n wiring | `reportAction`, `useAgentActionListener`, `createAppFileApi`, `fetchVibeInfo`, `APP_ID`, `SYNC_STATE` |
| `design-tokens.md` | CSS variable palette and 8-point spacing scale | `--bg-1`, `--bg-2`, `--bg-3`, `--text-primary`, `--color-yellow`, `--spacing-sm` |
| `concurrent-execution.md` | Async concurrency model; ≤6 concurrent operations, progressive loading | `batchConcurrent`, `Promise.all`, `putTextFiles`, `onBatch`, `isLoading`, `firstBatchRendered` |
| `post-task-check.md` | Post-modification verification pipeline and documentation sync | `pnpm run lint`, `pnpm build`, `meta/guide.md`, `meta/meta.yaml`, `types.ts`, `constants.ts` |

### Stage-Specific Rules

Stage-specific rules in `.claude/workflow/rules/` are loaded on-demand by stages that declare them in their `requires_rules` field. They define the VibeApp runtime model and metadata structure.

| File | Domain | Key Code Symbols Governed |
|---|---|---|
| `app-definition.md` | iframe runtime model, lifecycle, storage, directory layout, i18n | `AppLifecycle`, `reportLifecycle`, `repositories/`, `actions/`, `i18n/`, `state.json`, `generateId()` |
| `responsive-layout.md` | iframe-safe CSS, breakpoints, scroll model | `width:100%`, `height:100%`, `flex:1`, `overflow:hidden`, `min-width:0` |
| `guide-md.md` | User guide markdown format and content requirements | `meta/guide.md`, app overview, data schemas, state definitions |
| `meta-yaml.md` | Metadata YAML schema and field requirements | `meta/meta.yaml`, `actions` array, `storage` paths, app configuration |

Sources: [CLAUDE.md:84-96](), [CLAUDE.md:62-66]()

---

## Rule Files to Code Entities

This diagram maps each rule file to the specific code symbols and patterns it constrains.

```mermaid
graph TB
    subgraph WFDIR[".claude/workflow/rules/"]
        AD["app-definition.md"]
        RL["responsive-layout.md"]
        GM["guide-md.md"]
        MY["meta-yaml.md"]
    end
    subgraph GDIR[".claude/rules/"]
        DI["data-interaction.md"]
        CE["concurrent-execution.md"]
        DT["design-tokens.md"]
        PT["post-task-check.md"]
    end

    AD -->|"lifecycle"| AD1["AppLifecycle<br/>reportLifecycle<br/>index.tsx"]
    AD -->|"structure"| AD2["repositories/<br/>actions/<br/>i18n/<br/>state.json"]
    RL -->|"container"| RL1["width:100%<br/>height:100%<br/>min-width:0"]
    RL -->|"scroll"| RL2["flex:1<br/>overflow:hidden"]
    GM -->|"content"| GM1["meta/guide.md<br/>app overview<br/>data schemas"]
    MY -->|"schema"| MY1["meta/meta.yaml<br/>actions array<br/>storage paths"]
    DI -->|"actions"| DI1["reportAction<br/>useAgentActionListener<br/>APP_ID"]
    DI -->|"file I/O"| DI2["createAppFileApi<br/>fetchVibeInfo<br/>SYNC_STATE"]
    CE -->|"batching"| CE1["batchConcurrent<br/>onBatch<br/>putTextFiles"]
    CE -->|"limiting"| CE2["Promise.all max 6<br/>firstBatchRendered<br/>isLoading"]
    DT -->|"color"| DT1["--bg-1<br/>--text-primary<br/>--color-yellow<br/>--color-red"]
    DT -->|"spacing"| DT2["--spacing-xs<br/>--spacing-sm<br/>--spacing-md<br/>--spacing-lg"]
    PT -->|"gates"| PT1["pnpm run lint<br/>pnpm build"]
    PT -->|"docs"| PT2["meta/guide.md<br/>meta/meta.yaml<br/>types.ts<br/>constants.ts"]
```

Sources: [CLAUDE.md:84-96](), [CLAUDE.md:62-66]()

---

## Rule Injection into Pipeline Stages

The [Workflow Orchestrator](8.2) reads each stage's `requires_rules` field and loads the specified rule files as prompt context before executing the stage. Code-generation stages load the most rules because they must satisfy structural, API, concurrency, and visual constraints simultaneously. Verification stages focus on quality gates and documentation sync.

### Rules by Stage

| Stage | Rules Loaded |
|---|---|
| `02-architecture` | `app-definition.md`, `data-interaction.md` |
| `04-codegen` | `app-definition.md`, `data-interaction.md`, `concurrent-execution.md`, `design-tokens.md`, `responsive-layout.md` |
| `05-assets` | `design-tokens.md` |
| `06-integration` | `app-definition.md`, `guide-md.md`, `meta-yaml.md`, `post-task-check.md` |
| `03-change-codegen` | `app-definition.md`, `data-interaction.md`, `concurrent-execution.md`, `post-task-check.md` |
| `04-change-verification` | `post-task-check.md` |

### Stage-to-Rule Injection Map

This diagram shows which rules are loaded into each pipeline stage's context.

```mermaid
graph TB
    subgraph CREATION["Creation Pipeline"]
        S2["02-architecture"]
        S4["04-codegen"]
        S5["05-assets"]
        S6["06-integration"]
    end
    subgraph CHANGE["Change Pipeline"]
        C3["03-change-codegen"]
        C4["04-change-verification"]
    end
    subgraph RULES["Rule Files"]
        AD["app-definition.md"]
        DI["data-interaction.md"]
        CE["concurrent-execution.md"]
        DT["design-tokens.md"]
        RL["responsive-layout.md"]
        GM["guide-md.md"]
        MY["meta-yaml.md"]
        PT["post-task-check.md"]
    end

    AD --> S2
    DI --> S2
    
    AD --> S4
    DI --> S4
    CE --> S4
    DT --> S4
    RL --> S4
    
    DT --> S5
    
    AD --> S6
    GM --> S6
    MY --> S6
    PT --> S6
    
    AD --> C3
    DI --> C3
    CE --> C3
    PT --> C3
    
    PT --> C4
```

Sources: [CLAUDE.md:84-96](), [CLAUDE.md:62-66]()

---

## Cross-Cutting Prohibitions

Each rule file contains an explicit prohibited-practices section. The most important cross-cutting prohibitions are:

| Rule File | Prohibited | Required Instead |
|---|---|---|
| `data-interaction.md` | Importing `@gui/vibe-container` directly for file or message ops | Use `@/lib` wrappers: `reportAction`, `createAppFileApi` |
| `data-interaction.md` | Calling `reportAction` inside an Agent-dispatched action handler | Use `fromAgent` parameter guard to skip `reportAction` |
| `data-interaction.md` | `JSON.parse(result.content)` without type check | `typeof content === 'string' ? JSON.parse(content) : content` |
| `concurrent-execution.md` | Serial `await` in a loop over multiple files | `batchConcurrent` with `onBatch` |
| `concurrent-execution.md` | `Promise.all` when more than 6 files are involved | `batchConcurrent` (default batch size = 6) |
| `responsive-layout.md` | `100vw` / `100vh` on any element | `width: 100%` / `height: 100%` |
| `responsive-layout.md` | Fixed `px` width/height on the page root or main content area | `flex: 1` to fill remaining space |
| `app-definition.md` | Displaying the app's own name in its UI | The host system handles app name display |
| `app-definition.md` | Calling `reportLifecycle` from any component other than `index.tsx` | Lifecycle reporting is restricted to `index.tsx` only |
| `design-tokens.md` | Hardcoded hex color values or arbitrary pixel spacing | CSS variables: `--bg-1`, `--text-primary`, `--spacing-sm`, etc. |

Sources: [.claude/rules/data-interaction.md:54-77](), [.claude/rules/data-interaction.md:201-211](), [.claude/rules/concurrent-execution.md:103-116](), [.claude/workflow/rules/responsive-layout.md:64-73](), [.claude/workflow/rules/app-definition.md:73-78](), [.claude/rules/design-tokens.md:76-82]()

---

## Documentation Sync Contract

The `post-task-check.md` rule defines a documentation sync matrix that links code modification types to the metadata files that must be updated in lockstep. This prevents generated metadata from drifting out of sync with the source code.

| Code Change | Documentation Target |
|---|---|
| Data structure / type definition changes | Data schemas in `meta/guide.md` |
| New or modified Actions | `actions` array in `meta/meta.yaml`; handler compliance with `data-interaction.md` §2 |
| State structure changes (`PlayerState`, `AppState`) | State definitions in `meta/guide.md` |
| Storage path changes | Directory structure in `meta/guide.md`; `storage` in `meta/meta.yaml` |
| New fields | `types.ts` and field table in `meta/guide.md` |

Sources: [.claude/rules/post-task-check.md:18-27]()

---

# Page: Build System and Testing

# Build System and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/vite.config.ts](apps/webuiapps/vite.config.ts)
- [e2e/app.spec.ts](e2e/app.spec.ts)

</details>



## Purpose and Scope

This document describes the build system, testing frameworks, and development toolchain for OpenRoom. The build system is based on Vite with custom server-side plugins that provide API endpoints for persistence and proxying. Testing uses Vitest for unit tests and Playwright for end-to-end tests.

For information about the development automation workflows (Claude code review and `/vibe` command), see [Development Automation](#8). For details about the backend API layer architecture, see [Backend API Layer](#2.2).

---

## Build System Overview

OpenRoom uses **Vite** as its build tool and development server. The Vite configuration includes five custom plugins that implement server-side API endpoints, enabling the frontend to persist data to the filesystem and proxy LLM requests without CORS restrictions.

**Key Technologies:**
- **Vite 5.x** - Build tool and dev server
- **React 18** with **SWC** - Fast React compilation
- **TypeScript** - Type-safe development
- **Rollup** - Production bundling
- **PostCSS** with Autoprefixer - CSS processing

### Build Pipeline

```mermaid
graph TB
    subgraph "Source Code"
        TSX["TypeScript/React Files<br/>src/**/*.tsx"]
        CSS["CSS Files<br/>src/**/*.css"]
        Assets["Static Assets<br/>public/**/*"]
        EnvVars["Environment Variables<br/>.env files"]
    end
    
    subgraph "Vite Dev Server (Port 3000)"
        ViteCore["Vite Core"]
        ReactPlugin["@vitejs/plugin-react-swc<br/>Fast React transforms"]
        CustomPlugins["Custom Server Plugins"]
        HMR["Hot Module Replacement"]
    end
    
    subgraph "Custom Plugins - API Endpoints"
        LLMConfig["llmConfigPlugin<br/>/api/llm-config"]
        SessionData["sessionDataPlugin<br/>/api/session-data<br/>/api/session-reset"]
        LogServer["logServerPlugin<br/>/api/log"]
        LLMProxy["llmProxyPlugin<br/>/api/llm-proxy"]
        Characters["jsonFilePlugin('characters')<br/>/api/characters"]
        Mods["jsonFilePlugin('mods')<br/>/api/mods"]
    end
    
    subgraph "Production Build"
        Rollup["Rollup Bundler"]
        Minify["Minification<br/>Terser"]
        SourceMaps["Source Maps<br/>Sentry Upload"]
        AssetOrg["Asset Organization<br/>styles/ images/ fonts/"]
        DistDir["dist/ Directory"]
    end
    
    TSX --> ViteCore
    CSS --> ViteCore
    Assets --> ViteCore
    EnvVars --> ViteCore
    
    ViteCore --> ReactPlugin
    ViteCore --> CustomPlugins
    ViteCore --> HMR
    
    CustomPlugins --> LLMConfig
    CustomPlugins --> SessionData
    CustomPlugins --> LogServer
    CustomPlugins --> LLMProxy
    CustomPlugins --> Characters
    CustomPlugins --> Mods
    
    ViteCore --> Rollup
    Rollup --> Minify
    Rollup --> SourceMaps
    Rollup --> AssetOrg
    AssetOrg --> DistDir
```

**Sources:** [apps/webuiapps/vite.config.ts:1-490]()

---

## Vite Configuration Structure

The Vite configuration is defined in [apps/webuiapps/vite.config.ts]() and exports a function that receives a `ConfigEnv` parameter with the current build mode.

### Core Configuration

| Property | Value | Purpose |
|----------|-------|---------|
| `base` | `/` (dev), `/{bizProjectName}/` (test/prod) | Base public path for assets |
| `server.port` | `3000` | Development server port |
| `server.host` | `true` | Listen on all network interfaces |
| `build.outDir` | `dist` | Output directory for production build |
| `build.sourcemap` | `true` (production only) | Generate source maps for Sentry |

### Path Aliases

```typescript
resolve: {
  alias: {
    '@': resolve(__dirname, './src'),
    '@gui/vibe-container': resolve(__dirname, './src/lib/vibeContainerMock.ts'),
  }
}
```

The `@` alias maps to the `src/` directory for clean imports. The `@gui/vibe-container` alias provides a mock implementation for development.

**Sources:** [apps/webuiapps/vite.config.ts:438-461]()

---

## Custom Vite Plugins

OpenRoom implements five custom Vite plugins that act as lightweight API servers. Each plugin uses Vite's `configureServer` hook to register middleware handlers that intercept HTTP requests to specific routes.

### Plugin Architecture

```mermaid
graph TB
    subgraph "Frontend Requests"
        FetchCall["fetch('/api/llm-config')"]
        SessionFetch["fetch('/api/session-data?path=...')"]
        LogPost["fetch('/api/log', POST)"]
        ProxyPost["fetch('/api/llm-proxy', headers)"]
    end
    
    subgraph "Vite Server Middleware"
        ConfigMiddleware["server.middlewares.use<br/>('/api/llm-config', handler)"]
        SessionMiddleware["server.middlewares.use<br/>('/api/session-data', handler)"]
        LogMiddleware["server.middlewares.use<br/>('/api/log', handler)"]
        ProxyMiddleware["server.middlewares.use<br/>('/api/llm-proxy', handler)"]
    end
    
    subgraph "File System Operations"
        ConfigFile["~/.openroom/config.json<br/>fs.readFileSync/writeFileSync"]
        SessionsDir["~/.openroom/sessions/{charId}/{modId}/<br/>fs.readFileSync/writeFileSync/unlinkSync"]
        LogFile["logs/debug-*.log<br/>fs.appendFileSync"]
    end
    
    subgraph "External Proxy"
        UpstreamAPI["External LLM APIs<br/>fetch(targetUrl, headers)"]
    end
    
    FetchCall --> ConfigMiddleware
    SessionFetch --> SessionMiddleware
    LogPost --> LogMiddleware
    ProxyPost --> ProxyMiddleware
    
    ConfigMiddleware --> ConfigFile
    SessionMiddleware --> SessionsDir
    LogMiddleware --> LogFile
    ProxyMiddleware --> UpstreamAPI
```

**Sources:** [apps/webuiapps/vite.config.ts:19-369]()

### llmConfigPlugin

Handles GET and POST requests to `/api/llm-config` for reading and writing LLM configuration to `~/.openroom/config.json`.

**Operations:**
- **GET**: Returns config JSON or `{}` if file doesn't exist
- **POST**: Validates JSON and writes to file

**Implementation:** [apps/webuiapps/vite.config.ts:20-69]()

### sessionDataPlugin

Manages session-scoped file operations under `~/.openroom/sessions/`. Supports GET, POST, and DELETE methods with path-based file access.

**Operations:**
- **GET**: Read file contents (text or binary based on extension)
- **GET with `?action=list`**: List directory contents
- **POST**: Write file (binary or text based on Content-Type)
- **DELETE**: Remove file

The plugin also provides `/api/session-reset` endpoint for recursive deletion of entire session directories.

**Path Sanitization:** [apps/webuiapps/vite.config.ts:94]()
```typescript
const safePath = relPath.replace(/[^a-zA-Z0-9_\-./]/g, '_').replace(/\.\./g, '');
```

**Implementation:** [apps/webuiapps/vite.config.ts:76-234]()

### logServerPlugin

Writes browser-side logs to a dated log file in `logs/debug-*.log`. The log file name is generated using `generateLogFileName()` from [src/lib/logPlugin]().

**Implementation:** [apps/webuiapps/vite.config.ts:237-252]()

### llmProxyPlugin

Proxies LLM API requests from the frontend to external LLM providers, solving CORS restrictions and keeping API keys secure on the server side.

**Header Processing:**
- Reads target URL from `X-LLM-Target-URL` header
- Forwards all headers except `host`, `connection`, `content-length`, `x-llm-target-url`
- Transforms headers prefixed with `x-custom-` by removing the prefix

**Streaming Support:** The plugin supports streaming responses by piping the upstream `ReadableStream` directly to the response.

**Implementation:** [apps/webuiapps/vite.config.ts:255-319]()

### jsonFilePlugin Factory

A generic plugin factory for JSON file persistence. Used to create the `characters` and `mods` plugins.

**Usage:**
```typescript
jsonFilePlugin('characters', '/api/characters', CHARACTERS_FILE),
jsonFilePlugin('mods', '/api/mods', MODS_FILE),
```

**Implementation:** [apps/webuiapps/vite.config.ts:322-369]()

---

## Build Configuration

### Asset Organization

The production build organizes assets into separate directories:

| Asset Type | Output Path | Pattern |
|------------|-------------|---------|
| CSS | `assets/styles/` | `[name]-[hash].css` |
| Images | `assets/images/` | `[name]-[hash].(png\|jpg\|gif\|svg)` |
| Fonts | `assets/fonts/` | `[name]-[hash].ttf` |
| Other | Root | `[name]-[hash][extname]` |

**Implementation:** [apps/webuiapps/vite.config.ts:464-478]()

### Browser Support

The build includes **@vitejs/plugin-legacy** for older browser support (can be skipped with `VITE_SKIP_LEGACY=true`):

**Target Browsers:**
- `defaults` (browserslist defaults)
- `not ie <= 11`
- `chrome 80+`

**Polyfills:** `regenerator-runtime/runtime` for async/await support

**Implementation:** [apps/webuiapps/vite.config.ts:401-410]()

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `NODE_ENV` | Build mode (development/test/production) | - |
| `BIZ_PROJECT_NAME` | Sub-path for deployment | `''` |
| `CDN_PREFIX` | CDN base URL for production | - |
| `VITE_SKIP_LEGACY` | Skip legacy browser polyfills | `false` |
| `ANALYZE` | Enable bundle size visualization | - |
| `SENTRY_AUTH_TOKEN` | Sentry authentication for source map upload | - |

**Implementation:** [apps/webuiapps/vite.config.ts:371-436]()

### Production Build Features

**Conditional Plugins:**
- **Bundle Analyzer** (`ANALYZE=analyze`): Generates interactive HTML visualization of bundle size
- **Sentry Plugin** (production with `SENTRY_AUTH_TOKEN`): Uploads source maps to Sentry for error tracking

**Build Options:**
```typescript
{
  minify: true,
  chunkSizeWarningLimit: 1500,
  cssTarget: 'chrome61',
  sourcemap: isProd,
  manifest: true,
}
```

**Sources:** [apps/webuiapps/vite.config.ts:414-436](), [apps/webuiapps/vite.config.ts:461-486]()

---

## Testing Strategy

OpenRoom uses a two-tier testing approach:
1. **Unit Tests** with Vitest (not shown in provided files but referenced in development rules)
2. **End-to-End Tests** with Playwright

### Testing Requirements

According to the development automation rules ([Development Automation](#8)), all code changes must meet:

| Requirement | Standard |
|-------------|----------|
| Unit Test Coverage | >90% on changed code |
| E2E Test Coverage | Complete coverage for affected user flows |
| Validation Report | Required for all changes |

### End-to-End Testing with Playwright

E2E tests are defined in [e2e/app.spec.ts]() and cover the main user workflows.

### Test Architecture

```mermaid
graph TB
    subgraph "Test Suites"
        ShellTests["Shell – main UI<br/>test.describe"]
        ChatTests["Chat panel – visibility toggle<br/>test.describe"]
        SettingsTests["Chat panel – settings modal<br/>test.describe"]
        InputTests["Chat panel – input interaction<br/>test.describe"]
        WindowTests["App window – open and close<br/>test.describe"]
        LangTests["Language toggle<br/>test.describe"]
    end
    
    subgraph "Test Targets"
        ShellComponent["Shell Component<br/>[data-testid=shell]"]
        DesktopArea["Desktop Area<br/>[data-testid=desktop]"]
        AppIcons["App Icons<br/>[data-testid^=app-icon-]"]
        ChatPanel["Chat Panel<br/>[data-testid=chat-panel]"]
        ChatInput["Chat Input<br/>[data-testid=chat-input]"]
        SettingsModal["Settings Modal<br/>[data-testid=settings-modal]"]
        AppWindow["App Window<br/>[data-testid=app-window-2]"]
        ControlBtns["Control Buttons<br/>chat-toggle, lang-toggle, etc."]
    end
    
    subgraph "Test Actions"
        Navigation["page.goto('/')"]
        Click["element.click()"]
        DblClick["element.dblclick()"]
        Fill["input.fill('text')"]
        Assertions["expect(element).toBeVisible()<br/>expect(element).toContainText()"]
    end
    
    ShellTests --> ShellComponent
    ShellTests --> DesktopArea
    ShellTests --> AppIcons
    ShellTests --> ControlBtns
    
    ChatTests --> ChatPanel
    ChatTests --> ControlBtns
    
    SettingsTests --> SettingsModal
    
    InputTests --> ChatInput
    InputTests --> ChatPanel
    
    WindowTests --> AppWindow
    WindowTests --> AppIcons
    
    LangTests --> ControlBtns
    
    ShellComponent --> Navigation
    ChatPanel --> Click
    ChatInput --> Fill
    AppIcons --> DblClick
    DesktopArea --> Assertions
```

**Sources:** [e2e/app.spec.ts:1-152]()

### Test Coverage

#### Shell UI Tests

Tests basic rendering and visibility of core UI elements.

**Test Cases:**
- Desktop renders with app icons (minimum 5 icons expected)
- Control buttons are visible: chat toggle, language toggle, wallpaper toggle, report toggle

**Implementation:** [e2e/app.spec.ts:3-29]()

#### Chat Panel Tests

Tests chat panel visibility, settings, and input interactions.

**Visibility Toggle:** [e2e/app.spec.ts:31-48]()
- Panel visible by default
- Can be hidden with toggle button
- Can be re-shown with toggle button

**Settings Modal:** [e2e/app.spec.ts:59-75]()
- Opens when settings button clicked
- Displays "LLM Settings" text
- Closes when Cancel clicked

**Input Interaction:** [e2e/app.spec.ts:77-111]()
- Send button disabled when input empty
- Send button enabled when text entered
- Message appears in chat area after sending
- Input cleared after send

#### App Window Tests

Tests the window management system.

**Window Lifecycle:** [e2e/app.spec.ts:113-133]()
- Double-clicking app icon opens window
- Window becomes visible with 10-second timeout
- Close button removes window from display

#### Language Toggle Tests

Tests UI internationalization controls.

**Language Switching:** [e2e/app.spec.ts:135-151]()
- Default language is EN
- Toggle switches to ZH
- Toggle switches back to EN

**Sources:** [e2e/app.spec.ts:1-152]()

---

## Test Data Selectors

All interactive elements use `data-testid` attributes for stable test selectors:

| Element | Test ID | Usage |
|---------|---------|-------|
| Shell | `shell` | Root shell component |
| Desktop | `desktop` | Desktop area with app icons |
| App Icon | `app-icon-{appId}` | Individual app icons |
| App Window | `app-window-{appId}` | App window containers |
| Window Close | `window-close-{appId}` | Window close buttons |
| Chat Panel | `chat-panel` | Chat interface panel |
| Chat Input | `chat-input` | Message input field |
| Chat Messages | `chat-messages` | Message display area |
| Send Button | `send-btn` | Message send button |
| Settings Button | `settings-btn` | Open settings modal |
| Settings Modal | `settings-modal` | Settings dialog |
| Chat Toggle | `chat-toggle` | Show/hide chat panel |
| Lang Toggle | `lang-toggle` | Switch language |
| Wallpaper Toggle | `wallpaper-toggle` | Change wallpaper |
| Report Toggle | `report-toggle` | Open report dialog |

---

## Development Server

The Vite development server runs on **port 3000** with hot module replacement (HMR) enabled for rapid development.

**Server Configuration:**
```typescript
server: {
  host: true,      // Listen on all network interfaces
  port: 3000,      // Development port
}
```

**Custom Middleware:** All five custom plugins register their middleware during server startup via the `configureServer` hook.

**Logging:** On server start, the log plugin prints the current log file path to the console.

**Sources:** [apps/webuiapps/vite.config.ts:452-455]()

---

## Dependencies and Package Management

OpenRoom uses **pnpm** as its package manager (referenced in development automation workflows, though not visible in provided files).

### Core Dependencies

| Package | Purpose | Version |
|---------|---------|---------|
| `vite` | Build tool and dev server | 5.x |
| `react` | UI framework | 18.x |
| `@vitejs/plugin-react-swc` | Fast React transforms | Latest |
| `@vitejs/plugin-legacy` | Browser compatibility | Latest |
| `@playwright/test` | E2E testing | Latest |
| `vitest` | Unit testing | Latest |
| `autoprefixer` | CSS vendor prefixes | Latest |
| `rollup-plugin-visualizer` | Bundle analysis | Latest |
| `@sentry/vite-plugin` | Error tracking integration | Latest |

### Plugin Imports

```typescript
import { UserConfigExport, ConfigEnv, loadEnv } from 'vite';
import type { PluginOption, Plugin } from 'vite';
import legacy from '@vitejs/plugin-legacy';
import react from '@vitejs/plugin-react-swc';
import { visualizer } from 'rollup-plugin-visualizer';
import autoprefixer from 'autoprefixer';
import { sentryVitePlugin } from '@sentry/vite-plugin';
```

**Sources:** [apps/webuiapps/vite.config.ts:1-12]()

---

## Summary

The OpenRoom build system is built on Vite with custom server plugins that provide critical backend functionality:

1. **Custom API Plugins**: Five plugins implement REST endpoints for configuration, session data, logging, LLM proxying, and JSON file persistence
2. **Modern Build Pipeline**: React with SWC for fast compilation, PostCSS for CSS processing, Rollup for optimized bundling
3. **Production Features**: Source maps for Sentry, bundle analysis, legacy browser support, organized asset output
4. **Testing Strategy**: E2E tests with Playwright covering shell UI, chat panel, window management, and internationalization
5. **Development Server**: HMR-enabled dev server on port 3000 with middleware-based API endpoints

The architecture enables rapid development while maintaining production-grade features like error tracking, bundle optimization, and comprehensive test coverage.

---

# Page: Vite Configuration

# Vite Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/index.html](apps/webuiapps/index.html)
- [apps/webuiapps/public/favicon.png](apps/webuiapps/public/favicon.png)
- [apps/webuiapps/vite.config.ts](apps/webuiapps/vite.config.ts)

</details>



## Purpose and Scope

This document explains the Vite configuration for OpenRoom, which serves dual purposes: (1) standard frontend build tooling for React application bundling and development, and (2) a custom backend API layer implemented as Vite plugins that provide persistence, LLM proxying, and file operations. The configuration transforms Vite from a simple build tool into a full-stack development server.

For information about the testing framework integrated with Vite, see [Testing Strategy](#9.2). For dependency management, see [Dependencies and Package Management](#9.3).

**Sources:** [apps/webuiapps/vite.config.ts:1-490]()

---

## Configuration Overview

The Vite configuration is exported as a function that accepts a `ConfigEnv` parameter, enabling environment-based configuration. The setup distinguishes between production, test, and development modes, adjusting plugin activation, base paths, and build options accordingly.

### Configuration Structure

| Configuration Area | Purpose | Key Options |
|-------------------|---------|-------------|
| **Plugins** | Custom backend APIs + standard build plugins | 6 custom plugins + React/Legacy/Sentry |
| **Server** | Development server settings | Port 3000, host exposure |
| **Build** | Production bundling | Asset organization, minification, sourcemaps |
| **Resolve** | Module resolution and aliases | `@` alias for src, mock substitutions |
| **CSS** | PostCSS processing | Autoprefixer for browser compatibility |
| **Define** | Global constants injection | Environment variables for runtime |

**Sources:** [apps/webuiapps/vite.config.ts:371-488]()

---

## Custom Backend Plugin Architecture

OpenRoom's most distinctive feature is its use of Vite plugins to implement a backend API layer. Each plugin intercepts specific HTTP routes during development, providing filesystem-based persistence without requiring a separate backend server.

### Plugin Registration and Routing

```mermaid
graph TB
    ViteCore["Vite Dev Server<br/>(Port 3000)"]
    
    subgraph "Custom Backend Plugins"
        LLMConfig["llmConfigPlugin()<br/>'/api/llm-config'"]
        Session["sessionDataPlugin()<br/>'/api/session-data'<br/>'/api/session-reset'"]
        Log["logServerPlugin()<br/>'/api/log'"]
        Proxy["llmProxyPlugin()<br/>'/api/llm-proxy'"]
        Chars["jsonFilePlugin('characters')<br/>'/api/characters'"]
        Mods["jsonFilePlugin('mods')<br/>'/api/mods'"]
    end
    
    subgraph "Filesystem Storage"
        ConfigJSON["~/.openroom/config.json"]
        SessionsDir["~/.openroom/sessions/"]
        CharsJSON["~/.openroom/characters.json"]
        ModsJSON["~/.openroom/mods.json"]
        LogDir["./logs/debug-*.log"]
    end
    
    subgraph "External Services"
        ExtLLM["External LLM APIs<br/>(OpenAI, Anthropic, etc.)"]
    end
    
    ViteCore --> LLMConfig
    ViteCore --> Session
    ViteCore --> Log
    ViteCore --> Proxy
    ViteCore --> Chars
    ViteCore --> Mods
    
    LLMConfig -.-> ConfigJSON
    Session -.-> SessionsDir
    Log -.-> LogDir
    Chars -.-> CharsJSON
    Mods -.-> ModsJSON
    Proxy --> ExtLLM
```

**Plugin Registration Order:**
1. `llmConfigPlugin()` - LLM configuration persistence
2. `sessionDataPlugin()` - Session data and file operations
3. `logServerPlugin()` - Debug logging
4. `llmProxyPlugin()` - LLM API proxying
5. `jsonFilePlugin('characters', ...)` - Character collection
6. `jsonFilePlugin('mods', ...)` - Mod collection

**Sources:** [apps/webuiapps/vite.config.ts:393-399]()

---

## LLM Configuration Plugin

The `llmConfigPlugin` provides GET/POST endpoints for reading and writing LLM configuration to `~/.openroom/config.json`. This centralizes API keys, model selections, and provider configurations.

### Request Flow

```mermaid
sequenceDiagram
    participant Client as "Browser Client"
    participant Middleware as "llmConfigPlugin<br/>Middleware"
    participant FS as "Filesystem<br/>~/.openroom/config.json"
    
    Client->>Middleware: GET /api/llm-config
    Middleware->>FS: fs.existsSync()
    alt File exists
        FS-->>Middleware: true
        Middleware->>FS: fs.readFileSync()
        FS-->>Middleware: config content
        Middleware-->>Client: 200 + config JSON
    else File missing
        FS-->>Middleware: false
        Middleware-->>Client: 200 + "{}"
    end
    
    Client->>Middleware: POST /api/llm-config<br/>(new config)
    Middleware->>Middleware: JSON.parse(body)
    Middleware->>FS: fs.mkdirSync(recursive)
    Middleware->>FS: fs.writeFileSync()
    Middleware-->>Client: 200 + {"ok": true}
```

### Implementation Details

- **File Location:** `~/.openroom/config.json` (defined by `LLM_CONFIG_FILE` constant)
- **HTTP Methods:** GET (read), POST (write)
- **Validation:** JSON parsing before write to ensure valid configuration
- **Directory Creation:** Recursive creation of `~/.openroom` if missing
- **Error Handling:** 500 status with error message on filesystem failures

**Sources:** [apps/webuiapps/vite.config.ts:14-69]()

---

## Session Data Plugin

The `sessionDataPlugin` is the most complex plugin, providing a complete file system API for session-scoped data. It supports reading, writing, listing, and deleting files under `~/.openroom/sessions/`, with path sanitization for security.

### API Endpoints

| Endpoint | Method | Query Params | Purpose |
|----------|--------|--------------|---------|
| `/api/session-data` | GET | `path` | Read file content (text or binary) |
| `/api/session-data` | GET | `path`, `action=list` | List directory contents |
| `/api/session-data` | POST | `path` | Write file (creates directories) |
| `/api/session-data` | DELETE | `path` | Delete file |
| `/api/session-reset` | DELETE | `path` | Recursively delete session directory |

### Path Sanitization and Security

```mermaid
graph LR
    ClientPath["Client Request<br/>path=charId/modId/chat.json"]
    Sanitize["Sanitization<br/>replace(/[^a-zA-Z0-9_\\-.]/g, '_')<br/>replace(/\\.\\./g, '')"]
    JoinPath["Path Join<br/>join(SESSIONS_DIR, safePath)"]
    FileOp["Filesystem Operation<br/>fs.readFileSync()<br/>fs.writeFileSync()<br/>fs.unlinkSync()"]
    
    ClientPath --> Sanitize
    Sanitize --> JoinPath
    JoinPath --> FileOp
```

**Sanitization Rules:**
- Only allows: `a-zA-Z0-9_-./ `
- Replaces invalid characters with `_`
- Removes `..` to prevent directory traversal attacks
- Joins with `SESSIONS_DIR` constant (`~/.openroom/sessions/`)

**Sources:** [apps/webuiapps/vite.config.ts:76-234]()

### Binary vs Text Content Handling

The plugin detects content type based on file extension and HTTP Content-Type header:

**Binary MIME Types (served as Buffer):**
- `png`, `jpg`, `jpeg`, `gif`, `webp`, `svg` → image types
- `mp4`, `webm` → video types

**Text Content:** All other files served as UTF-8 strings

**Write Detection:** POST requests with `image/*`, `video/*`, or `application/octet-stream` Content-Type are written as binary buffers.

**Sources:** [apps/webuiapps/vite.config.ts:123-171]()

### Directory Listing Response Format

```json
{
  "files": [
    {
      "path": "charId/modId/app.json",
      "type": 0,
      "size": 1024
    },
    {
      "path": "charId/modId/diary",
      "type": 1,
      "size": 0
    }
  ],
  "not_exists": false
}
```

- `type: 0` = file
- `type: 1` = directory
- `size` = file size in bytes (0 for directories)

**Sources:** [apps/webuiapps/vite.config.ts:98-117]()

---

## LLM Proxy Plugin

The `llmProxyPlugin` acts as a CORS proxy, allowing the frontend to communicate with external LLM APIs without exposing API keys in the browser. It forwards requests with custom headers and streams responses back to the client.

### Proxy Request Flow

```mermaid
sequenceDiagram
    participant Browser as "Browser Client"
    participant Proxy as "llmProxyPlugin<br/>/api/llm-proxy"
    participant ExtAPI as "External LLM API<br/>(target URL)"
    
    Browser->>Proxy: POST /api/llm-proxy<br/>X-LLM-Target-URL: https://api.openai.com/...<br/>X-Custom-Authorization: Bearer sk-...<br/>Body: {"model": "gpt-4", ...}
    
    Proxy->>Proxy: Extract target URL from header
    Proxy->>Proxy: Forward all headers<br/>(strip X-Custom- prefix)
    
    Proxy->>ExtAPI: POST to target URL<br/>Authorization: Bearer sk-...<br/>Body: {...}
    
    ExtAPI-->>Proxy: Stream response chunks
    
    loop For each chunk
        Proxy-->>Browser: Stream chunk<br/>(Transfer-Encoding: chunked)
    end
    
    Proxy-->>Browser: Complete response
```

### Header Forwarding Strategy

The proxy implements selective header forwarding to maintain security while enabling full API functionality:

**Skipped Headers:**
- `host` - Generated by fetch
- `connection` - Transport-level
- `content-length` - Auto-calculated
- `x-llm-target-url` - Internal routing

**Custom Header Prefix:** Headers starting with `x-custom-` are forwarded with the prefix stripped (e.g., `x-custom-authorization` becomes `authorization`). This allows passing sensitive headers without violating CORS policies in development.

**All Other Headers:** Forwarded as-is

**Sources:** [apps/webuiapps/vite.config.ts:254-318](), [apps/webuiapps/vite.config.ts:272-282]()

### Streaming Response Handling

The plugin uses chunked transfer encoding to stream LLM responses in real-time:

1. Sets `Transfer-Encoding: chunked` response header
2. Obtains `ReadableStream` reader from fetch response
3. Pumps chunks through a loop: `reader.read() → res.write(chunk) → repeat`
4. Closes response stream when done

This enables the ChatPanel to display streaming responses token-by-token as they arrive from the LLM provider.

**Sources:** [apps/webuiapps/vite.config.ts:290-310]()

---

## Generic JSON File Plugin Factory

The `jsonFilePlugin` function is a factory that creates persistence plugins for JSON files. It's used to implement character and mod collection APIs with identical patterns.

### Plugin Factory Usage

```typescript
jsonFilePlugin('characters', '/api/characters', CHARACTERS_FILE)
jsonFilePlugin('mods', '/api/mods', MODS_FILE)
```

**Generated Endpoints:**
- GET `/api/characters` → reads `~/.openroom/characters.json`
- POST `/api/characters` → writes `~/.openroom/characters.json`
- GET `/api/mods` → reads `~/.openroom/mods.json`
- POST `/api/mods` → writes `~/.openroom/mods.json`

### Common Pattern

All JSON file plugins follow this pattern:

1. **GET:** Read file if exists, return `{}` if missing
2. **POST:** Parse JSON to validate, create directory if needed, write file
3. **Error Handling:** 500 status with error message on failures
4. **Method Restriction:** 405 status for unsupported HTTP methods

**Sources:** [apps/webuiapps/vite.config.ts:321-369]()

---

## Debug Log Server Plugin

The `logServerPlugin` provides a backend endpoint for collecting browser console logs, enabling persistent debugging across sessions. Logs are written to timestamped files in the `./logs/` directory.

### Log File Management

- **Directory:** `./logs/` (relative to project root)
- **Naming:** Generated by `generateLogFileName()` from [src/lib/logPlugin]()
- **Middleware:** Created by `createLogMiddleware()` from [src/lib/logPlugin]()
- **Endpoint:** POST `/api/log`

**Sources:** [apps/webuiapps/vite.config.ts:236-252]()

---

## Standard Build Plugins

Beyond custom backend plugins, the configuration includes standard Vite plugins for frontend development.

### Plugin Configuration Matrix

| Plugin | Condition | Purpose | Configuration |
|--------|-----------|---------|---------------|
| `@vitejs/plugin-react-swc` | Always | React transformation with SWC compiler | Default |
| `@vitejs/plugin-legacy` | `!VITE_SKIP_LEGACY` | Polyfills for older browsers | Targets: Chrome 80+, not IE11 |
| `rollup-plugin-visualizer` | `ANALYZE=analyze` | Bundle size analysis visualization | gzipSize, auto-open HTML report |
| `@sentry/vite-plugin` | Production + auth token | Source map upload to Sentry | Organization, project, URL config |

### React Plugin

Enabled via `react()` import from `@vitejs/plugin-react-swc`, which uses the SWC compiler for faster builds compared to Babel.

**Sources:** [apps/webuiapps/vite.config.ts:4](), [apps/webuiapps/vite.config.ts:400]()

### Legacy Browser Support

The legacy plugin is conditionally enabled unless `VITE_SKIP_LEGACY=true`:

```typescript
legacy({
  targets: ['defaults', 'not ie <= 11', 'chrome 80'],
  additionalLegacyPolyfills: ['regenerator-runtime/runtime'],
  renderLegacyChunks: true,
  modernPolyfills: true,
})
```

**Purpose:** Generates dual bundles (modern + legacy) with polyfills for older browsers while maintaining Chrome 80+ baseline.

**Sources:** [apps/webuiapps/vite.config.ts:401-410]()

### Bundle Visualizer

Activated with `ANALYZE=analyze` environment variable:

```typescript
visualizer({
  gzipSize: true,
  open: true,
  filename: `${env.APP_NAME}-chunk.html`,
})
```

Generates an interactive HTML treemap showing bundle composition and gzip sizes.

**Sources:** [apps/webuiapps/vite.config.ts:414-422]()

### Sentry Integration

Production builds with `SENTRY_AUTH_TOKEN` automatically upload source maps:

```typescript
sentryVitePlugin({
  authToken: sentryAuthToken,
  org: env.SENTRY_ORG || '',
  project: env.SENTRY_PROJECT || '',
  url: env.SENTRY_URL || undefined,
  sourcemaps: {
    filesToDeleteAfterUpload: ['dist/**/*.js.map'],
  },
})
```

**Cleanup:** Source maps are deleted after upload to prevent public exposure.

**Sources:** [apps/webuiapps/vite.config.ts:424-436]()

---

## Build Configuration

The build configuration optimizes production bundles with organized asset output, minification, and source map generation.

### Asset Organization Strategy

```mermaid
graph TB
    BuildInput["Source Files"]
    
    subgraph "Rollup Output Configuration"
        AssetRouter["assetFileNames Function"]
        
        CSS["CSS Files<br/>/dist/assets/styles/[name]-[hash].css"]
        Images["Images<br/>/dist/assets/images/[name]-[hash].(png|jpg|gif|svg)"]
        Fonts["Fonts<br/>/dist/assets/fonts/[name]-[hash].ttf"]
        Other["Other Assets<br/>/dist/[name]-[hash][extname]"]
    end
    
    BuildInput --> AssetRouter
    AssetRouter --> CSS
    AssetRouter --> Images
    AssetRouter --> Fonts
    AssetRouter --> Other
```

**Asset Routing Logic:**
1. Check if filename ends with `.css` → `assets/styles/` directory
2. Check if extension matches `/\.(png|jpe?g|gif|svg)$/` → `assets/images/` directory
3. Check if extension is `.ttf` → `assets/fonts/` directory
4. Default: root with hash

**Sources:** [apps/webuiapps/vite.config.ts:461-480]()

### Build Options

| Option | Value | Purpose |
|--------|-------|---------|
| `outDir` | `'dist'` | Output directory |
| `minify` | `true` | Enable code minification |
| `chunkSizeWarningLimit` | `1500` | Chunk size warning threshold (KB) |
| `cssTarget` | `'chrome61'` | CSS compilation target |
| `sourcemap` | `isProd` | Generate sourcemaps in production |
| `manifest` | `true` | Generate manifest.json for asset mapping |

**Sources:** [apps/webuiapps/vite.config.ts:461-486]()

---

## Development Server Configuration

The development server is configured for local network access and consistent port binding.

### Server Options

```typescript
server: {
  host: true,
  port: 3000,
}
```

- **`host: true`:** Binds to `0.0.0.0`, allowing network access from other devices
- **`port: 3000`:** Fixed port for consistent development URLs

**Sources:** [apps/webuiapps/vite.config.ts:452-455]()

---

## Path Resolution and Aliases

Module resolution is configured with path aliases for cleaner imports and mock substitutions during testing.

### Alias Configuration

```typescript
resolve: {
  alias: {
    '@': resolve(__dirname, './src'),
    '@gui/vibe-container': resolve(__dirname, './src/lib/vibeContainerMock.ts'),
  },
}
```

**Alias Mapping:**
- `@` → `./src` (enables `import X from '@/components/X'`)
- `@gui/vibe-container` → `./src/lib/vibeContainerMock.ts` (provides mock for VibeApp container)

**Purpose:** The VibeApp container mock allows the main application to run without the full VibeApp platform dependencies.

**Sources:** [apps/webuiapps/vite.config.ts:445-450]()

---

## Environment Variables and Global Constants

The configuration injects environment variables as global constants at build time using Vite's `define` option.

### Defined Constants

```typescript
define: {
  __APP__: JSON.stringify(env.APP_ENVIRONMENT),
  __ROUTER_BASE__: JSON.stringify(bizProjectName ? '/' + bizProjectName : ''),
  __ENV__: JSON.stringify(env.NODE_ENV),
}
```

**Global Constants:**
- `__APP__` → Application environment (dev/staging/prod)
- `__ROUTER_BASE__` → Router base path for sub-path deployments
- `__ENV__` → Node environment (development/test/production)

**Usage:** These constants are available as global variables in the application code, replacing them at build time with their string values.

**Sources:** [apps/webuiapps/vite.config.ts:456-460]()

### Base Path Calculation

The `base` option determines asset URL prefixes based on environment:

```typescript
const getBase = () => {
  if (isProd && env.CDN_PREFIX) {
    return env.CDN_PREFIX + '/' + bizProjectName;
  }
  if ((isTest || isProd) && bizProjectName) {
    return '/' + bizProjectName + '/';
  }
  return '/';
};
```

**Base Path Logic:**
1. Production + CDN → `CDN_PREFIX/bizProjectName`
2. Test/Production + sub-path → `/bizProjectName/`
3. Development → `/`

This enables flexible deployment: standalone at root, under sub-path, or on CDN.

**Sources:** [apps/webuiapps/vite.config.ts:383-391](), [apps/webuiapps/vite.config.ts:451]()

---

## CSS Processing

The configuration includes PostCSS with Autoprefixer for cross-browser CSS compatibility.

```typescript
css: {
  postcss: {
    plugins: [autoprefixer({})],
  },
}
```

**Purpose:** Automatically adds vendor prefixes to CSS rules based on browser support targets, ensuring consistent styling across browsers.

**Sources:** [apps/webuiapps/vite.config.ts:440-444]()

---

## Configuration Entry Point

The application HTML entry point is minimal, loading the React application via a module script:

```html
<div id="root"></div>
<script src="/src/index.tsx" type="module"></script>
```

**Bootstrap Flow:**
1. Browser loads `index.html`
2. Vite processes `/src/index.tsx` as ES module
3. React application mounts to `#root` div
4. React Router and Shell component initialize

**Sources:** [apps/webuiapps/index.html:20-21]()

---

## Plugin Execution Order

Vite executes plugins in registration order, which is critical for the custom backend plugins to intercept requests before standard routing:

```typescript
const plugins: PluginOption[] = [
  llmConfigPlugin(),        // 1. LLM config API
  sessionDataPlugin(),      // 2. Session file operations
  logServerPlugin(),        // 3. Debug logging
  llmProxyPlugin(),         // 4. LLM proxy
  jsonFilePlugin(...),      // 5. Characters API
  jsonFilePlugin(...),      // 6. Mods API
  react(),                  // 7. React transformation
  legacy(...),              // 8. Browser compatibility (conditional)
  visualizer(...),          // 9. Bundle analysis (conditional)
  sentryVitePlugin(...),    // 10. Source map upload (conditional)
];
```

**Critical Order:** Custom backend plugins must be registered before `react()` to ensure API routes are intercepted before being passed to the React dev server fallback.

**Sources:** [apps/webuiapps/vite.config.ts:393-436]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [e2e/app.spec.ts](e2e/app.spec.ts)

</details>



This document describes the testing strategy for OpenRoom, including unit testing with Vitest, end-to-end testing with Playwright, coverage requirements, and quality gates that must be met before code changes are considered complete. For information about the build system and Vite configuration, see [Vite Configuration](#9.1). For development automation workflows that enforce these testing requirements, see [Development Automation](#8).

---

## Testing Philosophy and Quality Bar

OpenRoom enforces a strict quality bar for all code changes, particularly those generated through the `/vibe` workflow automation system. The testing philosophy is built on three pillars: comprehensive unit test coverage, meaningful end-to-end validation, and quantifiable quality metrics.

### Mandatory Completion Criteria

Before any task is declared complete, the following requirements must be satisfied:

| Requirement | Threshold | Validation Command |
|-------------|-----------|-------------------|
| Unit Tests | All tests must pass | `cd apps/webuiapps && pnpm test` |
| Code Coverage | >90% on changed code | `cd apps/webuiapps && pnpm test:coverage` |
| E2E Coverage | Complete for impacted flows | `pnpm test:e2e` |
| Validation Report | Exact commands and results documented | Manual report in task handoff |

The coverage threshold is explicitly set higher than default configuration values. If existing thresholds are lower, developers must add or improve tests until the changed area exceeds 90% coverage, or explicitly report why that is not yet achievable.

**Sources:** [CLAUDE.md:150-171]()

### Testing Principles

1. **No Red Tests**: A task is never "done" if unit tests are failing
2. **Meaningful Coverage**: Coverage metrics must reflect actual test quality, not just line execution
3. **Stable Selectors**: E2E tests prefer `data-testid` attributes over fragile class-name or text-only selectors
4. **Complete Flows**: E2E tests cover primary user paths, key state transitions, and meaningful success assertions
5. **Explicit Validation**: All test runs must be reported with exact commands and results

**Sources:** [CLAUDE.md:150-171]()

---

## Testing Architecture Overview

The testing infrastructure uses two complementary frameworks operating at different layers of the application stack.

### Testing Architecture Diagram

```mermaid
graph TB
    subgraph "Test Execution Layer"
        PnpmTest["pnpm test"]
        PnpmE2E["pnpm test:e2e"]
        PnpmE2EUI["pnpm test:e2e:ui"]
        PnpmCoverage["pnpm test:coverage"]
    end
    
    subgraph "Unit Testing - Vitest"
        VitestRunner["Vitest Runner"]
        VitestConfig["vitest.config.ts"]
        TestFiles["**/*.test.ts(x)<br/>**/*.spec.ts(x)"]
        CoverageReport["Coverage Reports<br/>Istanbul/v8"]
    end
    
    subgraph "E2E Testing - Playwright"
        PlaywrightRunner["Playwright Test Runner"]
        PlaywrightConfig["playwright.config.ts"]
        E2ESpecs["e2e/*.spec.ts"]
        DevServer["Dev Server<br/>localhost:3000"]
    end
    
    subgraph "Code Under Test"
        WebUIApps["apps/webuiapps<br/>React Components"]
        ChatPanel["ChatPanel<br/>AI Interaction"]
        Shell["Shell<br/>Desktop Environment"]
        VibeApps["VibeApps<br/>Micro-frontends"]
    end
    
    subgraph "Test Targets"
        ComponentLogic["Component Logic<br/>Hooks & State"]
        UserFlows["User Flows<br/>UI Interactions"]
        Integration["Integration Points<br/>API & Storage"]
    end
    
    PnpmTest --> VitestRunner
    PnpmE2E --> PlaywrightRunner
    PnpmE2EUI --> PlaywrightRunner
    PnpmCoverage --> VitestRunner
    
    VitestRunner --> VitestConfig
    VitestRunner --> TestFiles
    VitestRunner --> CoverageReport
    
    PlaywrightRunner --> PlaywrightConfig
    PlaywrightRunner --> E2ESpecs
    PlaywrightRunner --> DevServer
    
    TestFiles --> ComponentLogic
    TestFiles --> Integration
    
    E2ESpecs --> UserFlows
    
    ComponentLogic --> WebUIApps
    ComponentLogic --> ChatPanel
    ComponentLogic --> Shell
    
    UserFlows --> ChatPanel
    UserFlows --> Shell
    UserFlows --> VibeApps
    
    Integration --> WebUIApps
```

**Sources:** [CLAUDE.md:124-148](), [e2e/app.spec.ts:1-152]()

---

## Unit Testing with Vitest

Unit tests are executed using Vitest, a Vite-native testing framework that provides fast test execution and HMR-enabled watch mode. All unit tests are located within the `apps/webuiapps` package.

### Test Execution Commands

| Command | Purpose | Mode |
|---------|---------|------|
| `pnpm test` | Run all unit tests once | Single run |
| `pnpm test:watch` | Run tests in watch mode | Watch mode with HMR |
| `pnpm test:coverage` | Generate coverage report | Single run with coverage |

All commands must be executed from the `apps/webuiapps` directory:

```bash
cd apps/webuiapps && pnpm test
cd apps/webuiapps && pnpm test:watch
cd apps/webuiapps && pnpm test:coverage
```

**Sources:** [CLAUDE.md:126-133]()

### Test File Organization

Unit test files follow naming conventions and are co-located with the code they test:

- Test files: `**/*.test.ts`, `**/*.test.tsx`, `**/*.spec.ts`, `**/*.spec.tsx`
- Location: Within the same directory as the component or module under test
- Example structure for VibeApps:
  ```
  src/pages/{AppName}/
  ├── components/
  │   ├── Button.tsx
  │   └── Button.test.tsx
  ├── store/
  │   ├── reducer.ts
  │   └── reducer.test.ts
  └── index.tsx
  ```

### Coverage Configuration

Coverage is measured using Istanbul or V8 instrumentation. The configuration specifies:

- **Threshold**: Minimum 90% coverage on changed code (enforced manually)
- **Include patterns**: All source files in `src/`
- **Exclude patterns**: Test files, config files, type definitions, mock data
- **Reporters**: Text summary, HTML reports, LCOV for CI integration

**Sources:** [CLAUDE.md:150-171]()

### What to Unit Test

Unit tests should cover:

1. **Component Logic**: State management, props handling, conditional rendering
2. **Hooks**: Custom hooks with various input states
3. **Utility Functions**: Pure functions, data transformations, validation logic
4. **Store/Reducers**: State transitions, action handlers
5. **Repository Pattern**: Data access layer for VibeApps
6. **Integration Points**: API clients, storage adapters (with mocking)

**Sources:** [CLAUDE.md:24-43]()

---

## E2E Testing with Playwright

End-to-end tests validate complete user workflows by automating browser interactions. Playwright tests run from the repository root and automatically launch the development server.

### Test Execution Commands

| Command | Purpose | Browser Mode |
|---------|---------|--------------|
| `pnpm test:e2e` | Run E2E tests headless | Chromium only, headless |
| `pnpm test:e2e:ui` | Run E2E tests with UI | Interactive UI mode |

Commands are executed from the repository root:

```bash
pnpm test:e2e          # Headless execution
pnpm test:e2e:ui       # Interactive mode with Playwright UI
```

**Sources:** [CLAUDE.md:135-148]()

### Playwright Configuration

The Playwright configuration is located at [playwright.config.ts]() in the repository root and specifies:

- **Web Server**: Automatically starts `pnpm dev` on port 3000
- **Server Reuse**: If dev server is already running, it is reused
- **Browser Projects**: Chromium by default (Firefox/WebKit can be added)
- **Base URL**: `http://localhost:3000`
- **Test Location**: `e2e/` directory
- **Timeout**: Configurable per test, default timeouts for interactions

**Sources:** [CLAUDE.md:143-148]()

### E2E Test Structure

The E2E test suite in [e2e/app.spec.ts:1-152]() demonstrates the testing approach:

```mermaid
graph TB
    subgraph "Test Suites in e2e/app.spec.ts"
        ShellTests["Shell – main UI<br/>describe block"]
        ChatToggle["Chat panel – visibility toggle<br/>describe block"]
        SettingsModal["Chat panel – settings modal<br/>describe block"]
        ChatInput["Chat panel – input interaction<br/>describe block"]
        AppWindow["App window – open and close<br/>describe block"]
        LangToggle["Language toggle<br/>describe block"]
    end
    
    subgraph "Test Cases"
        RenderShell["renders the shell with desktop app icons<br/>test case"]
        DisplayButtons["displays control buttons<br/>test case"]
        TogglePanel["chat panel can be hidden and re-shown<br/>test case"]
        EmptyState["shows empty state prompt<br/>test case"]
        OpenSettings["opens and closes settings modal<br/>test case"]
        SendDisabled["send button disabled when empty<br/>test case"]
        SendMessage["typing and sending adds message<br/>test case"]
        WindowOps["double-click opens, close removes window<br/>test case"]
        LangSwitch["clicking toggle changes language<br/>test case"]
    end
    
    subgraph "Target Selectors"
        ShellTestId["[data-testid='shell']"]
        DesktopTestId["[data-testid='desktop']"]
        ChatToggleTestId["[data-testid='chat-toggle']"]
        ChatPanelTestId["[data-testid='chat-panel']"]
        ChatInputTestId["[data-testid='chat-input']"]
        SettingsBtnTestId["[data-testid='settings-btn']"]
        AppIconTestId["[data-testid='app-icon-{id}']"]
        WindowTestId["[data-testid='app-window-{id}']"]
    end
    
    ShellTests --> RenderShell
    ShellTests --> DisplayButtons
    ChatToggle --> TogglePanel
    ChatToggle --> EmptyState
    SettingsModal --> OpenSettings
    ChatInput --> SendDisabled
    ChatInput --> SendMessage
    AppWindow --> WindowOps
    LangToggle --> LangSwitch
    
    RenderShell --> ShellTestId
    RenderShell --> DesktopTestId
    DisplayButtons --> ChatToggleTestId
    TogglePanel --> ChatPanelTestId
    TogglePanel --> ChatToggleTestId
    SendDisabled --> ChatInputTestId
    SendMessage --> ChatInputTestId
    OpenSettings --> SettingsBtnTestId
    WindowOps --> AppIconTestId
    WindowOps --> WindowTestId
```

**Sources:** [e2e/app.spec.ts:1-152]()

### Test Selectors and Stability

E2E tests use `data-testid` attributes for stable element selection:

| Element | Selector | Purpose |
|---------|----------|---------|
| Shell | `[data-testid="shell"]` | Main desktop container |
| Desktop | `[data-testid="desktop"]` | Desktop area with app icons |
| App Icons | `[data-testid="app-icon-{id}"]` | Individual app icons on desktop |
| App Windows | `[data-testid="app-window-{id}"]` | Open application windows |
| Chat Panel | `[data-testid="chat-panel"]` | Chat interface container |
| Chat Input | `[data-testid="chat-input"]` | Message input field |
| Chat Toggle | `[data-testid="chat-toggle"]` | Button to show/hide chat |
| Settings Button | `[data-testid="settings-btn"]` | Opens settings modal |
| Settings Modal | `[data-testid="settings-modal"]` | Configuration modal |

This approach ensures tests remain stable across UI changes that don't affect functionality.

**Sources:** [e2e/app.spec.ts:8-151](), [CLAUDE.md:166]()

### E2E Test Coverage Scope

E2E tests must cover:

1. **Shell Rendering**: Desktop environment initialization, app icons visibility
2. **Chat Panel**: Visibility toggle, empty state, message input/sending
3. **Settings Modal**: Open/close behavior, configuration display
4. **Window Management**: App window open/close via double-click
5. **Language Toggle**: UI language switching
6. **User Flows**: Complete workflows from input to result
7. **State Transitions**: UI updates in response to user actions
8. **Success Assertions**: Meaningful validation of expected behavior

**Sources:** [e2e/app.spec.ts:3-151](), [CLAUDE.md:163-166]()

---

## Test Execution Flow

The following diagram shows how tests are executed in response to code changes:

### Test Execution Workflow

```mermaid
graph TB
    CodeChange["Code Change<br/>Component/Logic/Style"]
    
    subgraph "Unit Test Phase"
        RunUnit["Execute Unit Tests<br/>cd apps/webuiapps && pnpm test"]
        UnitPass{All Tests<br/>Pass?}
        UnitFix["Fix Failing Tests<br/>or Code"]
        RunCoverage["Check Coverage<br/>pnpm test:coverage"]
        CoverageCheck{">90% on<br/>Changed Code?"}
        AddTests["Add/Improve Tests<br/>Until >90%"]
    end
    
    subgraph "E2E Test Phase"
        ImpactAnalysis{UI or<br/>Flow Impact?}
        RunE2E["Execute E2E Tests<br/>pnpm test:e2e"]
        E2EPass{Tests Pass?}
        E2EFix["Fix Failing Tests<br/>or Code"]
        E2ECoverageCheck{Complete<br/>Flow Coverage?}
        AddE2E["Add E2E Tests<br/>for Affected Flows"]
    end
    
    subgraph "Validation Phase"
        ReportResults["Document Test Results<br/>Commands & Outcomes"]
        QualityGate{Quality<br/>Bar Met?}
        TaskComplete["Task Complete"]
        IterateMore["Continue Development"]
    end
    
    CodeChange --> RunUnit
    RunUnit --> UnitPass
    UnitPass -->|No| UnitFix
    UnitFix --> RunUnit
    UnitPass -->|Yes| RunCoverage
    RunCoverage --> CoverageCheck
    CoverageCheck -->|No| AddTests
    AddTests --> RunCoverage
    CoverageCheck -->|Yes| ImpactAnalysis
    
    ImpactAnalysis -->|Yes| RunE2E
    ImpactAnalysis -->|No| ReportResults
    RunE2E --> E2EPass
    E2EPass -->|No| E2EFix
    E2EFix --> RunE2E
    E2EPass -->|Yes| E2ECoverageCheck
    E2ECoverageCheck -->|No| AddE2E
    AddE2E --> RunE2E
    E2ECoverageCheck -->|Yes| ReportResults
    
    ReportResults --> QualityGate
    QualityGate -->|No| IterateMore
    QualityGate -->|Yes| TaskComplete
    IterateMore --> CodeChange
```

**Sources:** [CLAUDE.md:150-171]()

---

## Coverage Requirements and Enforcement

Coverage requirements are enforced through a combination of automated tooling and manual validation during code review and workflow completion.

### Coverage Metrics

| Metric | Threshold | Scope | Tool |
|--------|-----------|-------|------|
| Line Coverage | >90% | Changed files | Istanbul/V8 |
| Branch Coverage | >90% | Changed files | Istanbul/V8 |
| Function Coverage | >90% | Changed functions | Istanbul/V8 |
| Statement Coverage | >90% | Changed statements | Istanbul/V8 |

### Coverage Validation Process

1. **Run Coverage Tool**: Execute `pnpm test:coverage` from `apps/webuiapps`
2. **Identify Changed Files**: Determine which files were modified in the current task
3. **Extract Metrics**: Review coverage report for changed files
4. **Validate Threshold**: Ensure all coverage dimensions exceed 90%
5. **Gap Analysis**: If below threshold, identify untested code paths
6. **Add Tests**: Write additional tests to cover gaps
7. **Re-run and Verify**: Repeat until threshold is met
8. **Document**: Report exact coverage percentages in task handoff

**Sources:** [CLAUDE.md:160-162]()

### When Coverage Cannot Reach 90%

If 90% coverage is not achievable, the developer must:

1. **Document the Gap**: Explicitly identify which code paths are untested
2. **Explain Why**: Provide technical reasoning (e.g., integration dependencies, external APIs)
3. **Plan Mitigation**: Describe how coverage will be improved in future work
4. **Get Approval**: Obtain explicit approval to proceed with lower coverage

This exception should be rare and justified only by technical constraints, not time pressure.

**Sources:** [CLAUDE.md:162]()

---

## Integration with Development Workflows

Testing is integrated into automated development workflows, particularly the `/vibe` command system for VibeApp development.

### Quality Gates in /vibe Workflow

The `/vibe` workflow enforces testing requirements at completion:

```mermaid
graph LR
    subgraph "Workflow Stages"
        Analysis["01: Analysis"]
        Architecture["02: Architecture"]
        Planning["03: Planning"]
        CodeGen["04: Code Generation"]
        Assets["05: Assets"]
        Integration["06: Integration"]
    end
    
    subgraph "Post-Task Check"
        RunTests["Run Unit Tests<br/>pnpm test"]
        CheckCoverage["Check Coverage<br/>pnpm test:coverage"]
        RunE2E["Run E2E Tests<br/>pnpm test:e2e"]
        ValidationReport["Generate Report<br/>Commands & Results"]
    end
    
    subgraph "Quality Bar"
        AllPass{All Checks<br/>Pass?}
        Complete["Task Complete"]
        Iterate["Fix Issues"]
    end
    
    Analysis --> Architecture
    Architecture --> Planning
    Planning --> CodeGen
    CodeGen --> Assets
    Assets --> Integration
    
    Integration --> RunTests
    RunTests --> CheckCoverage
    CheckCoverage --> RunE2E
    RunE2E --> ValidationReport
    ValidationReport --> AllPass
    
    AllPass -->|Yes| Complete
    AllPass -->|No| Iterate
    Iterate --> CodeGen
```

**Sources:** [CLAUDE.md:150-171]()

### Test Reporting Requirements

Every task completion must include:

1. **Exact Commands**: The specific test commands that were executed
2. **Pass/Fail Status**: Whether tests passed or failed
3. **Coverage Numbers**: Actual coverage percentages for changed code
4. **E2E Results**: Which flows were tested and their outcomes
5. **Known Gaps**: Any areas where coverage or tests are incomplete
6. **Next Steps**: If gaps exist, what needs to be done

Example report format:

```
Test Validation Report
======================
Unit Tests:
  Command: cd apps/webuiapps && pnpm test
  Result: ✓ 47 tests passed
  
Coverage:
  Command: cd apps/webuiapps && pnpm test:coverage
  Result: 94.2% statements, 91.8% branches, 96.1% functions
  Changed Files: Button.tsx (95%), reducer.ts (92%)
  
E2E Tests:
  Command: pnpm test:e2e
  Result: ✓ 12 tests passed
  Flows Covered: App open/close, Settings modal, Message sending
  
Known Gaps: None
```

**Sources:** [CLAUDE.md:167-169]()

---

## Testing Tools and Configuration

### Vitest Configuration

The Vitest configuration is managed through a configuration file (typically `vitest.config.ts`) that extends the Vite configuration. Key settings include:

- **Test Environment**: jsdom for component testing
- **Globals**: Optional global test API injection
- **Coverage Provider**: Istanbul or V8
- **Setup Files**: Test environment initialization
- **Transform**: TypeScript and JSX transformation
- **Resolve**: Module resolution matching Vite config

**Sources:** [CLAUDE.md:126-133]()

### Playwright Configuration

The Playwright configuration at [playwright.config.ts]() includes:

- **Projects**: Browser configurations (Chromium default)
- **Web Server**: Auto-start dev server
  - Command: `pnpm dev`
  - Port: 3000
  - Reuse if running: true
- **Base URL**: `http://localhost:3000`
- **Test Directory**: `e2e/`
- **Timeout**: Per-test and global timeout settings
- **Retry**: Retry failed tests (typically 0 in dev, configurable for CI)
- **Workers**: Parallel test execution
- **Reporter**: HTML, list, or JSON reporters

**Sources:** [CLAUDE.md:143-148]()

---

## Best Practices

### Unit Test Best Practices

1. **Isolate Tests**: Each test should be independent and not rely on other tests
2. **Mock External Dependencies**: Use mocks for API calls, storage, and external services
3. **Test Edge Cases**: Cover error conditions, boundary values, and unexpected inputs
4. **Descriptive Names**: Test names should clearly describe what is being tested
5. **Arrange-Act-Assert**: Structure tests with clear setup, execution, and verification phases
6. **Fast Execution**: Unit tests should run quickly; avoid unnecessary delays
7. **Avoid Implementation Details**: Test behavior, not internal implementation

### E2E Test Best Practices

1. **Use Stable Selectors**: Prefer `data-testid` over class names or text content
2. **Test User Flows**: Focus on complete workflows, not isolated actions
3. **Wait for Elements**: Use proper waiting strategies (`expect().toBeVisible()`)
4. **Minimize Fragility**: Avoid tight coupling to UI structure
5. **Test Success Paths**: Ensure meaningful assertions verify expected outcomes
6. **Handle Async**: Properly await all asynchronous operations
7. **Isolate Tests**: Each test should clean up after itself
8. **Realistic Interactions**: Simulate actual user behavior (clicks, typing)

**Sources:** [CLAUDE.md:163-171](), [e2e/app.spec.ts:1-152]()

---

## Summary

OpenRoom's testing strategy ensures code quality through:

- **Unit Testing**: Fast, comprehensive tests with Vitest covering component logic, hooks, and utilities
- **E2E Testing**: Playwright-based validation of complete user workflows
- **Coverage Requirements**: Strict >90% threshold on changed code
- **Quality Gates**: Mandatory validation before task completion
- **Stable Selectors**: `data-testid` attributes for resilient E2E tests
- **Workflow Integration**: Testing requirements enforced in `/vibe` automation
- **Validation Reporting**: Explicit documentation of test results and coverage

This approach balances rapid development (particularly through AI-assisted workflows) with quality assurance, ensuring that automated code generation meets the same standards as human-written code.

**Sources:** [CLAUDE.md:124-171](), [e2e/app.spec.ts:1-152]()

---

# Page: Dependencies and Package Management

# Dependencies and Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/vite.config.ts](apps/webuiapps/vite.config.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page documents OpenRoom's dependency management strategy, key packages, and the rationale behind package choices. It covers the package manager configuration, core dependencies organized by function, and how the build system integrates third-party libraries through Vite plugins.

For information about the Vite build configuration itself, see [Vite Configuration](#9.1). For testing dependencies and frameworks, see [Testing Strategy](#9.2).

---

## Package Manager

OpenRoom uses **pnpm** (performant npm) as its package manager. This choice provides several benefits for the monorepo structure:

| Feature | Benefit |
|---------|---------|
| Disk efficiency | Stores packages once in a global store, links to node_modules |
| Strict dependency resolution | Prevents phantom dependencies that aren't declared |
| Fast installation | Parallel operations and efficient linking |
| Workspace support | Native monorepo support for managing multiple packages |

The project structure includes workspace packages for both the main application (`apps/webuiapps/`) and VibeApps, allowing shared dependencies while maintaining package isolation.

---

## Dependency Categories

### Build System Dependencies

```mermaid
graph TB
    subgraph "Build Toolchain"
        Vite["vite<br/>Build tool & dev server"]
        React["@vitejs/plugin-react-swc<br/>React + SWC compiler"]
        Legacy["@vitejs/plugin-legacy<br/>Legacy browser support"]
        Rollup["rollup-plugin-visualizer<br/>Bundle analysis"]
    end
    
    subgraph "Configuration"
        Config["vite.config.ts"]
    end
    
    subgraph "CSS Processing"
        Autoprefixer["autoprefixer<br/>Vendor prefix automation"]
        PostCSS["postcss<br/>CSS transformation"]
    end
    
    Config --> Vite
    Config --> React
    Config --> Legacy
    Config --> Rollup
    Config --> Autoprefixer
    
    Vite --> PostCSS
    PostCSS --> Autoprefixer
    
    React -.->|"Fast refresh<br/>JSX transform"| Vite
    Legacy -.->|"Polyfills<br/>Transpilation"| Vite
```

**Vite** serves as the core build tool, providing:
- Development server with hot module replacement
- Production bundling via Rollup
- Plugin system for extending functionality
- Native ES module support

**@vitejs/plugin-react-swc** replaces the standard React plugin with SWC (Speedy Web Compiler), a Rust-based compiler that significantly speeds up development builds and hot module replacement.

**@vitejs/plugin-legacy** generates legacy bundles for older browsers, controlled by the `VITE_SKIP_LEGACY` environment variable [apps/webuiapps/vite.config.ts:392-410]().

Sources: [apps/webuiapps/vite.config.ts:1-11](), [apps/webuiapps/vite.config.ts:393-411]()

---

### Production Monitoring Dependencies

```mermaid
graph LR
    subgraph "Error Tracking"
        Sentry["@sentry/vite-plugin"]
        Config["vite.config.ts"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "Build Artifacts"
        SourceMaps["Source maps<br/>*.js.map"]
        Bundle["Production bundle"]
    end
    
    EnvVars -->|"SENTRY_AUTH_TOKEN<br/>SENTRY_ORG<br/>SENTRY_PROJECT"| Config
    Config -->|"Conditionally loads"| Sentry
    Sentry -->|"Uploads"| SourceMaps
    Bundle -.->|"References"| SourceMaps
```

The **@sentry/vite-plugin** integrates error tracking for production deployments. It automatically uploads source maps after build completion, then deletes them to prevent exposure [apps/webuiapps/vite.config.ts:424-436]().

Configuration is conditional—Sentry is only activated when:
1. `NODE_ENV === 'production'`
2. `SENTRY_AUTH_TOKEN` environment variable is set

Sources: [apps/webuiapps/vite.config.ts:8](), [apps/webuiapps/vite.config.ts:424-436]()

---

### Development Tooling Dependencies

#### Bundle Analysis

The **rollup-plugin-visualizer** generates interactive HTML reports showing bundle composition, chunk sizes, and gzip compression ratios. This tool is only loaded when the `ANALYZE=analyze` environment variable is set [apps/webuiapps/vite.config.ts:414-422]().

```
# Generate bundle analysis
ANALYZE=analyze pnpm build
```

The report opens automatically in the browser and displays:
- Module sizes before/after minification
- Gzip and Brotli compressed sizes
- Dependency tree visualization
- Chunk relationships

#### CSS Processing

**autoprefixer** automatically adds vendor prefixes to CSS rules based on browser target configurations [apps/webuiapps/vite.config.ts:440-444](). It integrates with PostCSS to transform stylesheets during the build process.

Sources: [apps/webuiapps/vite.config.ts:7](), [apps/webuiapps/vite.config.ts:414-422](), [apps/webuiapps/vite.config.ts:440-444]()

---

## Custom Plugin Dependencies

### Plugin Architecture

OpenRoom implements several custom Vite plugins that act as API endpoints. These are not external dependencies but are crucial to understanding the build system's dependency on Node.js built-in modules.

```mermaid
graph TB
    subgraph "Node.js Built-ins"
        fs["fs<br/>File system operations"]
        os["os<br/>OS utilities"]
        path["path<br/>Path resolution"]
    end
    
    subgraph "Custom Plugins"
        LLMConfig["llmConfigPlugin()<br/>/api/llm-config"]
        Session["sessionDataPlugin()<br/>/api/session-data"]
        Log["logServerPlugin()<br/>/api/log"]
        Proxy["llmProxyPlugin()<br/>/api/llm-proxy"]
        JSON["jsonFilePlugin()<br/>/api/characters<br/>/api/mods"]
    end
    
    subgraph "External APIs"
        LLMProviders["LLM Provider APIs<br/>OpenAI/Anthropic/etc."]
    end
    
    LLMConfig --> fs
    LLMConfig --> os
    LLMConfig --> path
    
    Session --> fs
    Session --> os
    Session --> path
    
    Log --> fs
    
    JSON --> fs
    JSON --> os
    JSON --> path
    
    Proxy -.->|"fetch API"| LLMProviders
```

Each plugin depends on Node.js built-in modules for file system access:

| Plugin | Dependencies | Purpose |
|--------|--------------|---------|
| `llmConfigPlugin` | fs, os, path | Persist LLM configuration to `~/.openroom/config.json` |
| `sessionDataPlugin` | fs, os, path | Read/write session data under `~/.openroom/sessions/` |
| `logServerPlugin` | fs | Write debug logs to `logs/debug-*.log` |
| `llmProxyPlugin` | fetch (global) | Proxy LLM API requests to avoid CORS |
| `jsonFilePlugin` | fs, os, path | Generic JSON file persistence |

The plugin system demonstrates OpenRoom's minimal external dependency approach—rather than using heavy server frameworks, custom plugins use Node.js built-ins directly.

Sources: [apps/webuiapps/vite.config.ts:9-11](), [apps/webuiapps/vite.config.ts:20-69](), [apps/webuiapps/vite.config.ts:76-234](), [apps/webuiapps/vite.config.ts:237-252](), [apps/webuiapps/vite.config.ts:255-319](), [apps/webuiapps/vite.config.ts:322-369]()

---

## Plugin Loading and Configuration

### Plugin Registration Flow

```mermaid
graph TB
    ConfigFile["vite.config.ts"]
    
    subgraph "Plugin Array Construction"
        CustomPlugins["Custom Plugins<br/>llmConfigPlugin()<br/>sessionDataPlugin()<br/>logServerPlugin()<br/>llmProxyPlugin()<br/>jsonFilePlugin()"]
        ReactPlugin["react()"]
        ConditionalPlugins{"Conditional Plugins"}
    end
    
    subgraph "Conditional Loading"
        LegacyCheck{"skipLegacy?"}
        AnalyzeCheck{"isAnalyze?"}
        ProdCheck{"isProd &&<br/>sentryAuthToken?"}
        
        LegacyPlugin["legacy()"]
        VisualizerPlugin["visualizer()"]
        SentryPlugin["sentryVitePlugin()"]
    end
    
    subgraph "Vite Server"
        ViteCore["Vite Core"]
        DevServer["Dev Server<br/>Port 3000"]
    end
    
    ConfigFile --> CustomPlugins
    CustomPlugins --> ConditionalPlugins
    ReactPlugin --> ConditionalPlugins
    
    ConditionalPlugins --> LegacyCheck
    ConditionalPlugins --> AnalyzeCheck
    ConditionalPlugins --> ProdCheck
    
    LegacyCheck -->|"No"| LegacyPlugin
    LegacyCheck -->|"Yes"| Skip1[Skip]
    
    AnalyzeCheck -->|"Yes"| VisualizerPlugin
    AnalyzeCheck -->|"No"| Skip2[Skip]
    
    ProdCheck -->|"Yes"| SentryPlugin
    ProdCheck -->|"No"| Skip3[Skip]
    
    ConditionalPlugins --> ViteCore
    ViteCore --> DevServer
```

The plugin array is constructed in a specific order [apps/webuiapps/vite.config.ts:393-436]():

1. **Custom API plugins** (always loaded)
   - `llmConfigPlugin()`
   - `sessionDataPlugin()`
   - `logServerPlugin()`
   - `llmProxyPlugin()`
   - `jsonFilePlugin('characters', ...)`
   - `jsonFilePlugin('mods', ...)`

2. **React plugin** (always loaded)
   - `react()`

3. **Legacy plugin** (conditional: `!skipLegacy`)
   - Targets: `['defaults', 'not ie <= 11', 'chrome 80']`
   - Includes `regenerator-runtime/runtime` polyfill

4. **Visualizer plugin** (conditional: `isAnalyze`)
   - Generates `${APP_NAME}-chunk.html`

5. **Sentry plugin** (conditional: `isProd && sentryAuthToken`)
   - Uploads source maps
   - Deletes maps after upload

Sources: [apps/webuiapps/vite.config.ts:393-436]()

---

## Environment-Based Dependency Loading

### Configuration Matrix

The Vite configuration adapts plugin loading based on environment variables:

| Environment Variable | Effect | Plugin Impact |
|---------------------|--------|---------------|
| `NODE_ENV=production` | Production build mode | Enables minification, source maps, Sentry |
| `NODE_ENV=test` | Test build mode | Changes base path, skips production plugins |
| `VITE_SKIP_LEGACY=true` | Skip legacy browser support | Excludes `@vitejs/plugin-legacy` |
| `ANALYZE=analyze` | Enable bundle analysis | Loads `rollup-plugin-visualizer` |
| `SENTRY_AUTH_TOKEN` | Sentry authentication | Enables `@sentry/vite-plugin` |
| `CDN_PREFIX` | CDN base URL | Affects asset path resolution |

### Environment Detection Logic

```mermaid
graph TD
    LoadEnv["loadEnv(mode, cwd)"]
    
    subgraph "Environment Flags"
        IsProd{"isProd<br/>NODE_ENV === 'production'"}
        IsTest{"isTest<br/>NODE_ENV === 'test'"}
        IsAnalyze{"isAnalyze<br/>ANALYZE === 'analyze'"}
        HasSentry{"sentryAuthToken<br/>exists?"}
        SkipLegacy{"skipLegacy<br/>VITE_SKIP_LEGACY === 'true'"}
    end
    
    subgraph "Build Configuration"
        BasePath["Calculate base path"]
        Plugins["Assemble plugins array"]
        BuildOptions["Configure build options"]
    end
    
    LoadEnv --> IsProd
    LoadEnv --> IsTest
    LoadEnv --> IsAnalyze
    LoadEnv --> HasSentry
    LoadEnv --> SkipLegacy
    
    IsProd --> BasePath
    IsTest --> BasePath
    
    IsProd --> BuildOptions
    HasSentry --> BuildOptions
    
    SkipLegacy --> Plugins
    IsAnalyze --> Plugins
    IsProd --> Plugins
    HasSentry --> Plugins
    
    BasePath --> BuildOptions
    Plugins --> BuildOptions
```

Sources: [apps/webuiapps/vite.config.ts:371-392]()

---

## Asset and Output Configuration

### Asset File Organization

The build configuration specifies custom output paths for different asset types:

```mermaid
graph LR
    subgraph "Source Assets"
        CSS["CSS files"]
        Images["Images<br/>png/jpg/gif/svg"]
        Fonts["Fonts<br/>ttf"]
        Other["Other assets"]
    end
    
    subgraph "Build Output"
        CSSOut["dist/assets/styles/<br/>[name]-[hash].css"]
        ImgOut["dist/assets/images/<br/>[name]-[hash].ext"]
        FontOut["dist/assets/fonts/<br/>[name]-[hash].ttf"]
        OtherOut["dist/<br/>[name]-[hash].ext"]
    end
    
    CSS --> CSSOut
    Images --> ImgOut
    Fonts --> FontOut
    Other --> OtherOut
```

The `assetFileNames` function in Rollup options [apps/webuiapps/vite.config.ts:465-478]() categorizes assets by extension:
- **CSS**: `assets/styles/` directory
- **Images** (png, jpg, jpeg, gif, svg): `assets/images/` directory  
- **Fonts** (ttf): `assets/fonts/` directory
- **Default**: Root with hash only

This organization improves cache control and CDN distribution by grouping similar asset types.

Sources: [apps/webuiapps/vite.config.ts:461-486]()

---

## Path Resolution and Aliases

### Module Resolution Configuration

```mermaid
graph TB
    subgraph "Import Statements"
        AtImport["import X from '@/...'"]
        GuiImport["import Y from '@gui/vibe-container'"]
        RelativeImport["import Z from './relative'"]
    end
    
    subgraph "Alias Resolution"
        AtAlias["@<br/>→ src/"]
        GuiAlias["@gui/vibe-container<br/>→ src/lib/vibeContainerMock.ts"]
    end
    
    subgraph "Resolved Paths"
        SrcPath["apps/webuiapps/src/..."]
        MockPath["apps/webuiapps/src/lib/<br/>vibeContainerMock.ts"]
        RelPath["Relative path resolution"]
    end
    
    AtImport --> AtAlias
    GuiImport --> GuiAlias
    RelativeImport --> RelPath
    
    AtAlias --> SrcPath
    GuiAlias --> MockPath
```

The Vite configuration defines two important path aliases [apps/webuiapps/vite.config.ts:445-450]():

| Alias | Resolves To | Purpose |
|-------|-------------|---------|
| `@` | `./src` | Absolute imports from source root |
| `@gui/vibe-container` | `./src/lib/vibeContainerMock.ts` | Mock container for VibeApp development |

The `@gui/vibe-container` alias is particularly important—it allows VibeApps to import container utilities during development while providing a mock implementation. In production, VibeApps run in iframes and use a different container interface.

Sources: [apps/webuiapps/vite.config.ts:445-450]()

---

## Build Output Configuration

### Production Build Settings

The build configuration optimizes for production deployments:

```typescript
{
  outDir: 'dist',
  minify: true,
  chunkSizeWarningLimit: 1500,
  cssTarget: 'chrome61',
  sourcemap: isProd,
  manifest: true
}
```

| Setting | Value | Purpose |
|---------|-------|---------|
| `outDir` | `'dist'` | Output directory for build artifacts |
| `minify` | `true` | Enable JavaScript minification |
| `chunkSizeWarningLimit` | `1500` KB | Warn on large chunks (1.5 MB) |
| `cssTarget` | `'chrome61'` | CSS compatibility target |
| `sourcemap` | Production only | Generate source maps for debugging |
| `manifest` | `true` | Generate manifest.json for asset mapping |

The source map generation is tied to production mode to balance debugging capability with build speed. The manifest file enables advanced deployment scenarios like server-side rendering or static asset preloading.

Sources: [apps/webuiapps/vite.config.ts:461-486]()

---

## Server Configuration

### Development Server Settings

```mermaid
graph LR
    subgraph "Server Options"
        Host["host: true<br/>Listen on all interfaces"]
        Port["port: 3000<br/>Default dev server port"]
    end
    
    subgraph "Network Access"
        Localhost["localhost:3000"]
        NetworkIP["192.168.x.x:3000"]
        DockerIP["0.0.0.0:3000"]
    end
    
    Host --> Localhost
    Host --> NetworkIP
    Host --> DockerIP
    Port --> Localhost
    Port --> NetworkIP
    Port --> DockerIP
```

The development server configuration [apps/webuiapps/vite.config.ts:452-455]() enables:
- **host: true**: Binds to `0.0.0.0` instead of `localhost`, allowing network access from other devices on the same network or within Docker containers
- **port: 3000**: Standard port for the development server

This configuration is essential for:
- Testing on mobile devices connected to the same network
- Docker containerization scenarios
- Team development with shared local instances

Sources: [apps/webuiapps/vite.config.ts:452-455]()

---

## Dependency Update Strategy

### Version Pinning Approach

While the package.json file is not shown in the provided sources, the codebase demonstrates a disciplined approach to dependency management:

1. **Core dependencies** (Vite, React, SWC) should use caret ranges (`^`) to receive compatible updates
2. **Plugin dependencies** should be carefully tested before updating, as they integrate deeply with the build system
3. **Production monitoring** (Sentry) should pin exact versions to ensure consistent error reporting
4. **Development tooling** (visualizer, autoprefixer) can use relaxed version constraints

### Compatibility Considerations

When updating dependencies, verify:
- Vite plugin compatibility (plugins must support the current Vite version)
- React and SWC version alignment (SWC plugin requires compatible React versions)
- Node.js version compatibility for custom plugins using built-in modules
- Browser target alignment between legacy plugin, autoprefixer, and CSS target settings

Sources: [apps/webuiapps/vite.config.ts:1-11](), [apps/webuiapps/vite.config.ts:393-436]()