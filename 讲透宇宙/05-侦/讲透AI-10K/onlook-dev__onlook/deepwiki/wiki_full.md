# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [apps/web/client/.env.example](apps/web/client/.env.example)
- [apps/web/client/package.json](apps/web/client/package.json)
- [apps/web/client/src/env.ts](apps/web/client/src/env.ts)
- [bun.lock](bun.lock)
- [docs/content/docs/self-hosting/admin-dashboard.mdx](docs/content/docs/self-hosting/admin-dashboard.mdx)
- [docs/content/docs/self-hosting/index.mdx](docs/content/docs/self-hosting/index.mdx)
- [docs/content/docs/self-hosting/meta.json](docs/content/docs/self-hosting/meta.json)
- [package.json](package.json)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/models/package.json](packages/models/package.json)
- [packages/ui/src/components/command.tsx](packages/ui/src/components/command.tsx)
- [packages/ui/src/components/form.tsx](packages/ui/src/components/form.tsx)
- [packages/ui/src/components/sidebar.tsx](packages/ui/src/components/sidebar.tsx)

</details>



This document provides a high-level introduction to the Onlook codebase, its architecture, and core components. It covers the monorepo structure, main applications, shared packages, and integration with external services. For detailed information about specific subsystems, refer to their dedicated pages:

- For monorepo structure and package management, see [Monorepo Architecture](#2)
- For the web client application, see [Web Client Application](#3)
- For the editor engine and state management, see [Editor Engine Architecture](#4)
- For the sandbox and code execution environment, see [Sandbox Environment](#5)
- For the AI chat system, see [AI & Chat System](#6)
- For the documentation site, see [Documentation Site](#7)
- For deployment and self-hosting options, see [Deployment & Self-Hosting](#8)
- For development setup, see [Development Setup & Configuration](#9)

## What is Onlook?

Onlook is an open-source, visual-first code editor designed for building React/Next.js applications with TailwindCSS. It combines visual editing capabilities with AI-powered code generation, allowing designers and developers to craft websites, prototypes, and designs directly in the browser DOM.

**Core Capabilities:**
- **Visual Editor:** Figma-like UI for manipulating React components with real-time code updates
- **AI Integration:** Chat-based interface with tool execution for code generation and modifications
- **Sandbox Execution:** Browser-based code containers running Next.js applications via CodeSandbox/Freestyle
- **Code Synchronization:** Bidirectional sync between visual changes and source code files
- **Multi-Branch Workflow:** Experiment with different design directions in isolated branches
- **Component Detection:** Automatic identification and browsing of React component hierarchy
- **Integrated Tooling:** Built-in code editor (CodeMirror), terminal (xterm.js), and file system

Sources: [README.md:53-68](), [README.md:69-106]()

## High-Level Architecture

Onlook's architecture consists of several interconnected systems organized within a Bun-managed monorepo. The following diagram shows the overall system architecture and how major subsystems relate to each other:

**Overall System Architecture - Package Dependencies**

```mermaid
graph TB
    subgraph "Monorepo Root"
        Root["@onlook/repo<br/>package.json<br/>Bun 1.3.1"]
    end
    
    subgraph "Applications"
        WebClient["@onlook/web-client<br/>apps/web/client<br/>Next.js 16.0.7"]
        Admin["@onlook/admin<br/>apps/admin<br/>Submodule"]
        Backend["@onlook/backend<br/>apps/backend"]
        Docs["@onlook/docs<br/>docs/<br/>Fumadocs"]
    end
    
    subgraph "Core Packages"
        AI["@onlook/ai<br/>packages/ai<br/>LLM integration"]
        DB["@onlook/db<br/>packages/db<br/>Drizzle ORM"]
        FileSystem["@onlook/file-system<br/>packages/file-system<br/>Virtual FS"]
        CodeProvider["@onlook/code-provider<br/>packages/code-provider<br/>SDK wrapper"]
        Models["@onlook/models<br/>packages/models<br/>Type definitions"]
        UI["@onlook/ui<br/>packages/ui<br/>Radix components"]
        Parser["@onlook/parser<br/>packages/parser<br/>Babel AST"]
        Utility["@onlook/utility<br/>packages/utility<br/>Helper functions"]
    end
    
    subgraph "External Services"
        Supabase["Supabase<br/>Auth/DB/Storage"]
        OpenRouter["OpenRouter<br/>LLM provider"]
        CodeSandbox["CodeSandbox<br/>@codesandbox/sdk"]
        Freestyle["Freestyle<br/>freestyle-sandboxes<br/>Hosting"]
    end
    
    Root --> WebClient
    Root --> Admin
    Root --> Backend
    Root --> Docs
    
    WebClient --> AI
    WebClient --> DB
    WebClient --> FileSystem
    WebClient --> CodeProvider
    WebClient --> Models
    WebClient --> UI
    WebClient --> Parser
    WebClient --> Utility
    
    AI --> OpenRouter
    DB --> Supabase
    CodeProvider --> CodeSandbox
    CodeProvider --> Freestyle
    
    Admin --> DB
    Backend --> DB
    Backend --> Supabase
    
    Docs --> UI
    
    FileSystem --> Parser
    UI --> Utility
```

**Editor Architecture - Key Classes and Components**

```mermaid
graph TB
    subgraph "Web Client Entry"
        ProjectPage["/project/[id] Route<br/>Page Component"]
    end
    
    subgraph "Editor Engine - MobX Store"
        EditorEngine["EditorEngine<br/>Root store class"]
        
        StateManager["state property<br/>EditorMode<br/>InsertMode"]
        BranchesManager["branches property<br/>Git branches"]
        FramesManager["frames property<br/>Canvas frames"]
        ElementsManager["elements property<br/>DOM tracking"]
        OverlayManager["overlay property<br/>Visual feedback"]
        
        SandboxManager["sandbox property<br/>SessionManager"]
        ChatContext["chat property<br/>Context generation"]
        ConversationManager["conversations property<br/>Chat history"]
        ActionManager["action property<br/>Undo/redo"]
    end
    
    subgraph "UI Components"
        MainLayout["Main Layout<br/>TopBar<br/>LeftPanel<br/>RightPanel<br/>Canvas"]
        GestureScreen["GestureScreen<br/>Mouse event handler"]
        HotkeysArea["HotkeysArea<br/>Keyboard shortcuts"]
        Canvas["Canvas<br/>iframe renderer"]
    end
    
    subgraph "Sandbox Integration"
        SessionManager["SessionManager class<br/>Lifecycle management"]
        CodeFileSystem["CodeFileSystem class<br/>processJsxFile()<br/>OID injection"]
        CodeProviderSync["CodeProviderSync class<br/>Bidirectional sync"]
        Provider["Provider interface<br/>CodeSandbox SDK"]
    end
    
    subgraph "AI System"
        ChatRoute["/api/chat POST<br/>Next.js API route"]
        RootAgentStream["createRootAgentStream()<br/>@onlook/ai"]
        ToolHandler["handleToolCall()<br/>Tool dispatcher"]
        ToolClasses["WriteFile<br/>EditFile<br/>SearchReplace<br/>Terminal"]
    end
    
    ProjectPage --> EditorEngine
    ProjectPage --> MainLayout
    
    EditorEngine --> StateManager
    EditorEngine --> BranchesManager
    EditorEngine --> FramesManager
    EditorEngine --> ElementsManager
    EditorEngine --> OverlayManager
    EditorEngine --> SandboxManager
    EditorEngine --> ChatContext
    EditorEngine --> ConversationManager
    EditorEngine --> ActionManager
    
    MainLayout --> GestureScreen
    MainLayout --> HotkeysArea
    MainLayout --> Canvas
    
    GestureScreen --> ElementsManager
    
    SandboxManager --> SessionManager
    SessionManager --> CodeFileSystem
    SessionManager --> CodeProviderSync
    CodeProviderSync --> Provider
    
    ChatRoute --> RootAgentStream
    RootAgentStream --> ToolHandler
    ToolHandler --> ToolClasses
    ToolClasses --> CodeProviderSync
```

This architecture enables visual editing with real-time code synchronization and AI-assisted development. The **Monorepo Root** manages all workspaces via Bun. **Applications** include the main web client (`@onlook/web-client`), admin dashboard (Git submodule), backend services, and documentation site. **Core Packages** provide reusable functionality: `@onlook/ai` for LLM integration via `createRootAgentStream()`, `@onlook/db` for Supabase with Drizzle ORM, `@onlook/file-system` for virtual filesystem with `processJsxFile()`, `@onlook/code-provider` for sandbox SDK wrapping, `@onlook/models` for Zod schemas, `@onlook/ui` for Radix components, `@onlook/parser` for Babel AST manipulation, and `@onlook/utility` for helpers.

The **Editor Engine** is a MobX store (`EditorEngine` class) with property-based managers: `state` (editor modes), `branches` (Git workflow), `frames` (canvas instances), `elements` (DOM registry), `overlay` (visual indicators), `sandbox` (session lifecycle via `SessionManager`), `chat` (AI context), `conversations` (message history), and `action` (undo/redo). UI components like `GestureScreen` and `HotkeysArea` handle user input, while `Canvas` renders the iframe preview. The `SessionManager` orchestrates sandbox connections through `CodeFileSystem` (which injects OIDs via `processJsxFile()`) and `CodeProviderSync` (bidirectional file sync).

The **AI System** flows from `/api/chat` POST route to `createRootAgentStream()` in `@onlook/ai`, which invokes `handleToolCall()` to dispatch tool execution (`WriteFile`, `EditFile`, `SearchReplace`, `Terminal` classes) that interact with the sandbox via `CodeProviderSync`.

Sources: [package.json:1-19](), [bun.lock:1-681](), [apps/web/client/package.json:1-156]()

## Monorepo Structure

Onlook is organized as a Bun-managed monorepo (package manager version 1.3.1) with workspaces for applications, packages, and tooling. The repository structure at [package.json:13-19]() defines four workspace patterns:

| Workspace Pattern | Purpose | Location |
|------------------|---------|----------|
| `packages/*` | Shared libraries and utilities | Core business logic packages |
| `apps/*` | Main application entry points | Backend services |
| `apps/web/*` | Web application components | Client, server, preload scripts |
| `tooling/*` | Development configuration | ESLint, Prettier, TypeScript configs |
| `docs` | Documentation site | Fumadocs-based docs |

For detailed workspace structure and build scripts, see [Monorepo Architecture](#2).

Sources: [package.json:1-56](), [bun.lock:1-9]()

## Core Applications

The Onlook monorepo contains several applications that work together to provide the full development experience:

### Web Client (`@onlook/web-client`)

The main user-facing Next.js application located in `apps/web/client`. This provides the visual editor interface, AI chat system, and project management capabilities. Key technical dependencies include:

- **Framework:** Next.js 16.0.7 with React 19.2.0
- **State Management:** `mobx-react-lite@4.1.0` for reactive state via `EditorEngine`
- **API Layer:** `@trpc/client@11.0.0`, `@trpc/react-query@11.0.0` for type-safe backend communication
- **AI Integration:** `ai@5.0.26`, `@ai-sdk/react@2.0.60` for streaming LLM responses
- **File System:** `@zenfs/core@2.4.0`, `@zenfs/dom@1.2.5` for browser-based virtual filesystem
- **Code Editing:** `@uiw/react-codemirror@4.23.10` with language extensions for CSS, HTML, JavaScript, JSON, Markdown
- **Terminal:** `@xterm/xterm@5.5.0` with `@xterm/addon-fit@0.10.0` for embedded shell
- **Sandbox Integration:** `freestyle-sandboxes@0.0.78` (CodeSandbox SDK wrapper)
- **IFrame Communication:** `penpal@7.0.4` for cross-frame messaging with preload script

The web client implements the main UI components described in [Web Client Application](#3), the editor engine covered in [Editor Engine Architecture](#4), and integrates with the AI system detailed in [AI & Chat System](#6).

Sources: [apps/web/client/package.json:34-117](), [apps/web/client/next.config.ts:10-28]()

### Web Preload Script (`@onlook/web-preload`)

Browser injection script at `apps/web/preload` that runs inside the sandboxed Next.js application iframe. This script enables DOM inspection, element selection, and bidirectional communication with the editor via Penpal. Key responsibilities:

- DOM processing and layer tree building via `processDom()` and `buildLayerTree()`
- Element location and selection through `getElementAtLoc()`, `getElementByDomId()`
- Style manipulation via `updateStyle()`, `getComputedStyleByDomId()`
- Element mutations including `insertElement()`, `removeElement()`, `moveElement()`
- Text editing support with `startEditingText()`, `editText()`, `stopEditingText()`
- Drag operations through `startDrag()`, `drag()`, `endDrag()`
- Theme management via `getTheme()`, `setTheme()`
- Screenshot capture with `captureScreenshot()`

The preload script defines the `PenpalChildMethods` interface and communicates with the parent editor through `PenpalParentMethods` callbacks like `onDomProcessed()`, `onWindowMutated()`, and `onWindowResized()`.

Sources: [apps/web/client/src/app/project/[id]/_components/canvas/frame/view.tsx:8-26]()

### Web Server (`@onlook/web-server`)

Fastify-based server at `apps/web/server` providing WebSocket support and tRPC endpoints:

- `fastify@5.2.2` - HTTP server framework
- `@fastify/websocket@11.0.2` - WebSocket protocol support
- `@trpc/server@11.0.0` - Type-safe RPC layer

Sources: [bun.lock:209-228]()

### Backend (`@onlook/backend`)

Additional backend services at `apps/backend` for Supabase database operations and migrations. Uses `supabase@2.45.5` CLI for database management.

Sources: [bun.lock:44-54]()

### Admin Dashboard (`@onlook/admin`)

Optional admin interface at `apps/admin` (Git submodule) for managing self-hosted deployments. Features include user management, subscription control, rate limiting, and domain configuration. See [Deployment & Self-Hosting](#8) for details.

Sources: [.gitmodules:1-4](), [bun.lock:10-43]()

### Documentation Site (`@onlook/docs`)

Fumadocs-based documentation at `docs/` with Next.js 16.0.7. Provides developer guides, API references, and self-hosting instructions.

Sources: [docs/package.json:1-38](), [docs/content/docs/self-hosting/index.mdx:1-57]()

## Shared Packages

Onlook's shared packages at `packages/*` provide core business logic, data models, and utilities used across applications. Key packages include:

**Core Business Logic:**

| Package | Location | Purpose | Key Dependencies |
|---------|----------|---------|------------------|
| `@onlook/ai` | `packages/ai` | AI SDK integration, prompt engineering, tool definitions | `ai@5.0.60`, `@openrouter/ai-sdk-provider@1.2.0`, `openai@4.103.0`, `exa-js@1.8.26`, `@mendable/firecrawl-js@1.29.1` |
| `@onlook/code-provider` | `packages/code-provider` | CodeSandbox API wrapper for sandbox operations | `@codesandbox/sdk@1.1.6` |
| `@onlook/file-system` | `packages/file-system` | Virtual filesystem with ZenFS, JSX processing, OID injection | `@zenfs/core@2.4.0`, `@zenfs/dom@1.2.5` |
| `@onlook/parser` | `packages/parser` | Babel-based AST manipulation for code transforms | `@babel/standalone@7.27.0`, `@babel/types@7.27.0` |

**Data and Infrastructure:**

| Package | Location | Purpose | Key Dependencies |
|---------|----------|---------|------------------|
| `@onlook/models` | `packages/models` | Zod schema definitions and shared type contracts | `zod@4.1.3` |
| `@onlook/db` | `packages/db` | Drizzle ORM configuration and database schema | `drizzle-orm@0.44.5`, `postgres@3.4.7` |
| `@onlook/stripe` | `packages/stripe` | Stripe payment integration | `stripe@18.2.1` |
| `@onlook/github` | `packages/github` | GitHub API integration via Octokit | `@octokit/app@14.0.2`, `@octokit/rest@20.0.2` |

**UI and Utilities:**

| Package | Location | Purpose | Key Dependencies |
|---------|----------|---------|------------------|
| `@onlook/ui` | `packages/ui` | Radix UI component library with Tailwind | `@radix-ui/*`, `tailwindcss@4.1.0`, `lucide-react@0.544.0` |
| `@onlook/utility` | `packages/utility` | Helper functions for validation, color, and string operations | `culori@4.0.1`, `strip-ansi@7.1.0`, `tldts@6.1.82` |
| `@onlook/constants` | `packages/constants` | Shared constants and configuration values | None |
| `@onlook/penpal` | `packages/penpal` | Type definitions for Penpal iframe communication | None |

For complete package details, see [Shared Packages](#2.2).

Sources: [bun.lock:255-637]()

## External Services Integration

Onlook integrates with multiple external services for authentication, AI capabilities, sandbox hosting, and analytics:

**Service Integration Architecture**

```mermaid
graph TB
    subgraph "Onlook Application"
        WEB_CLIENT["@onlook/web-client<br/>Next.js App<br/>apps/web/client"]
    end
    
    subgraph "Required Services"
        SUPABASE["Supabase<br/>PostgreSQL Database<br/>Auth via @supabase/ssr<br/>Object Storage"]
        OPENROUTER["OpenRouter<br/>LLM Gateway<br/>@openrouter/ai-sdk-provider"]
        CSB["CodeSandbox<br/>@codesandbox/sdk<br/>Development Sandboxes"]
    end
    
    subgraph "Optional Services"
        FREESTYLE["Freestyle<br/>freestyle-sandboxes<br/>Production Hosting"]
        STRIPE["Stripe<br/>@onlook/stripe<br/>Subscription Billing"]
        POSTHOG["PostHog<br/>posthog-js<br/>Analytics & Tracking"]
        LANGFUSE["Langfuse<br/>langfuse-vercel<br/>LLM Observability"]
        FIRECRAWL["Firecrawl<br/>@mendable/firecrawl-js<br/>Web Scraping Tool"]
        EXA["Exa<br/>exa-js<br/>AI-Powered Search"]
    end
    
    WEB_CLIENT --> SUPABASE
    WEB_CLIENT --> OPENROUTER
    WEB_CLIENT --> CSB
    WEB_CLIENT --> FREESTYLE
    WEB_CLIENT --> STRIPE
    WEB_CLIENT --> POSTHOG
    WEB_CLIENT --> LANGFUSE
    WEB_CLIENT --> FIRECRAWL
    WEB_CLIENT --> EXA
```

**Required Environment Variables:**

| Variable | Service | Component | Purpose |
|----------|---------|-----------|---------|
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase | `@supabase/ssr` | Database and auth endpoint |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Supabase | `@supabase/ssr` | Public API key for client-side requests |
| `SUPABASE_DATABASE_URL` | Supabase | Drizzle ORM | Direct PostgreSQL connection string |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase | Server actions | Admin-level operations |
| `OPENROUTER_API_KEY` | OpenRouter | `/api/chat` route | LLM API access for AI chat |
| `CSB_API_KEY` | CodeSandbox | `@onlook/code-provider` | Sandbox creation and file operations |

**Optional Service Integrations:**

| Service Category | Environment Variables | Package Dependencies |
|-----------------|----------------------|---------------------|
| Fast Apply Models | `MORPH_API_KEY`, `RELACE_API_KEY` | Used in AI tool execution |
| Production Hosting | `FREESTYLE_API_KEY` | `freestyle-sandboxes@0.0.78` |
| Payments | `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET` | `@onlook/stripe`, `stripe@18.2.1` |
| Analytics | `NEXT_PUBLIC_POSTHOG_KEY`, `NEXT_PUBLIC_POSTHOG_HOST` | `posthog-js@1.246.0`, `posthog-node@4.17.2` |
| LLM Monitoring | `LANGFUSE_SECRET_KEY`, `LANGFUSE_PUBLIC_KEY` | `langfuse-vercel@3.38.4` |
| AI Tools - Scraping | `FIRECRAWL_API_KEY` | `@mendable/firecrawl-js@1.29.1` |
| AI Tools - Search | `EXA_API_KEY` | `exa-js@1.8.26` |
| Alternative LLMs | `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GOOGLE_AI_STUDIO_API_KEY` | `openai@4.103.0` |

For configuration details, see [Development Setup & Configuration](#9).

Sources: [apps/web/client/package.json:34-117](), [bun.lock:255-318]()

## Technology Stack Summary

**Frontend Stack:**

| Technology | Version | Purpose |
|-----------|---------|---------|
| Next.js | 16.0.7 | Full-stack React framework with App Router |
| React | 19.2.0 | UI library |
| TypeScript | 5.5.4 | Type system |
| Bun | 1.3.1 | Package manager and development runtime |
| TailwindCSS | 4.0.15 | Utility-first CSS framework |
| Radix UI | Various | Accessible headless component primitives |
| MobX | `mobx-react-lite@4.1.0` | Observable state management via `EditorEngine` |
| TanStack Query | 5.69.0 | Server state and cache management |
| tRPC | 11.0.0 | Type-safe RPC between client and server |
| Motion | 12.23.19 | Animation library for transitions |

**Backend & Infrastructure:**

| Component | Technology | Package/Version |
|-----------|-----------|-----------------|
| Database | Supabase (PostgreSQL) | `SUPABASE_DATABASE_URL` |
| ORM | Drizzle | `drizzle-orm@0.44.5`, `postgres@3.4.7` |
| Auth | Supabase | `@supabase/ssr@0.6.1` |
| Object Storage | Supabase | Built-in blob storage |
| AI Client | AI SDK | `ai@5.0.26`, `@ai-sdk/react@2.0.60` |
| LLM Gateway | OpenRouter | `@openrouter/ai-sdk-provider@1.2.0` |
| Dev Sandboxes | CodeSandbox | `freestyle-sandboxes@0.0.78` (wrapper for `@codesandbox/sdk@1.1.6`) |
| Production Hosting | Freestyle | Optional via `FREESTYLE_API_KEY` |
| Server Runtime | Fastify | `fastify@5.2.2` with `@fastify/websocket@11.0.2` |
| Containerization | Docker | `docker-compose.yml` for self-hosting |

**Editor Tooling:**

| Tool | Package | Purpose |
|------|---------|---------|
| Code Editor | CodeMirror | `@uiw/react-codemirror@4.23.10` |
| Terminal | xterm.js | `@xterm/xterm@5.5.0`, `@xterm/addon-fit@0.10.0` |
| Virtual Filesystem | ZenFS | `@zenfs/core@2.4.0`, `@zenfs/dom@1.2.5` |
| IFrame Communication | Penpal | `penpal@7.0.4` |
| Code Parsing | Babel | `@babel/standalone@7.27.0`, `@babel/types@7.27.0` |

Sources: [package.json:55](), [apps/web/client/package.json:34-148](), [README.md:172-200]()

## Data Flow: User Action to Code Change

The following sequence diagram shows how user actions flow through the system, from visual edits to code changes and AI interactions:

**User Action to Code Change Flow**

```mermaid
sequenceDiagram
    participant User
    participant GestureScreen["GestureScreen<br/>Mouse event handler"]
    participant EditorEngine["EditorEngine<br/>MobX root store"]
    participant InsertManager["InsertManager class<br/>Element insertion"]
    participant ActionManager["action property<br/>ActionManager"]
    participant CodeFileSystem["CodeFileSystem class<br/>processJsxFile()"]
    participant SyncEngine["CodeProviderSync class<br/>File watcher"]
    participant Provider["Provider interface<br/>CodeSandbox SDK"]
    participant IFrame["iframe element<br/>Sandboxed app"]
    participant PreloadScript["onlook-preload-script.js<br/>processDom()"]
    
    Note over User,IFrame: Manual Visual Edit Flow
    User->>GestureScreen: mousedown + drag gesture
    GestureScreen->>EditorEngine: state.insertMode = INSERT_DIV
    GestureScreen->>InsertManager: start(mouseEvent)
    InsertManager->>EditorEngine: overlay.updateInsertRect(rect)
    User->>GestureScreen: mousemove (drawing)
    GestureScreen->>InsertManager: draw(mouseEvent)
    User->>GestureScreen: mouseup (complete)
    GestureScreen->>InsertManager: end(mouseEvent, FrameView)
    
    InsertManager->>ActionManager: run(InsertElementAction)
    ActionManager->>CodeFileSystem: readFile(templatePath)
    CodeFileSystem-->>ActionManager: Babel AST + content
    ActionManager->>ActionManager: Transform AST (add JSX element)
    ActionManager->>CodeFileSystem: writeFile(path, modified code)
    
    Note over CodeFileSystem,Provider: File System Sync
    CodeFileSystem->>CodeFileSystem: processJsxFile(content)
    CodeFileSystem->>CodeFileSystem: Inject data-oid attributes
    CodeFileSystem->>CodeFileSystem: Update JsxElementMetadata index
    CodeFileSystem->>SyncEngine: onChange event (debounced)
    SyncEngine->>SyncEngine: SHA-256 hash comparison
    SyncEngine->>Provider: writeFile(path, processedContent)
    
    Note over Provider,IFrame: Sandbox Hot Reload
    Provider->>Provider: File system mutation
    Provider-->>IFrame: HMR update served
    IFrame->>PreloadScript: DOMContentLoaded / mutation
    PreloadScript->>PreloadScript: processDom() + buildLayerTree()
    PreloadScript->>EditorEngine: onDomProcessed(LayerNode[])
    EditorEngine->>EditorEngine: elements.updateLayers()
    EditorEngine->>User: Visual update rendered
```

**AI Chat Flow (Alternative Path)**

```mermaid
sequenceDiagram
    participant User
    participant ChatInput["ChatInput component<br/>Message input"]
    participant ChatContext["chat property<br/>ChatContext manager"]
    participant EditorEngine["EditorEngine<br/>Editor state"]
    participant ChatAPI["POST /api/chat<br/>Next.js route"]
    participant PromptProvider["PromptProvider class<br/>getHydratedUserMessage()"]
    participant RootAgent["createRootAgentStream()<br/>@onlook/ai package"]
    participant ToolHandler["handleToolCall()<br/>Tool dispatcher"]
    participant ToolClasses["WriteFile class<br/>SearchReplace class<br/>Terminal class"]
    participant Provider["Provider interface<br/>CodeSandbox SDK"]
    participant Database["Supabase<br/>tRPC mutations"]
    
    User->>ChatInput: Type message + attach context
    ChatInput->>ChatContext: generateContext(editorState)
    ChatContext->>EditorEngine: Get selected elements, files, errors
    ChatContext-->>ChatInput: MessageContext[] (FILE/HIGHLIGHT/IMAGE/ERROR)
    ChatInput->>ChatAPI: POST { messages, context }
    
    ChatAPI->>PromptProvider: getHydratedUserMessage(userMsg, context)
    PromptProvider->>PromptProvider: Wrap context in XML tags
    PromptProvider-->>ChatAPI: Hydrated prompt string
    
    ChatAPI->>RootAgent: createRootAgentStream(model, messages)
    RootAgent->>RootAgent: getSystemPrompt() + apply tools
    RootAgent->>RootAgent: LLM inference (OpenRouter)
    RootAgent->>ToolHandler: handleToolCall(toolName, args)
    
    ToolHandler->>ToolClasses: new WriteFile(path, content)
    ToolClasses->>Provider: writeFile(path, content)
    Provider->>Provider: Apply to sandbox filesystem
    Provider-->>ToolClasses: Success confirmation
    ToolClasses-->>ToolHandler: Tool result
    ToolHandler-->>RootAgent: Tool execution output
    
    RootAgent-->>ChatAPI: Stream text chunks + tool results
    ChatAPI-->>User: Render in ChatMessages component
    ChatAPI->>Database: Save to conversations table
```

**Architectural Principles:**

1. **Virtual File System:** All code edits flow through the `CodeFileSystem` class (extends `@zenfs/core` and `@zenfs/dom`) for browser-based storage with `processJsxFile()` method
2. **Bidirectional Sync:** The `CodeProviderSync` class maintains consistency between local virtual FS and remote sandbox via SHA-256 hash comparison in file watchers
3. **OID Injection:** JSX/TSX files are instrumented with unique `data-oid` attributes during `processJsxFile()` to map DOM elements to source code locations stored in `JsxElementMetadata` index
4. **Penpal IPC:** Cross-frame communication via `penpal@7.0.4` enables `PenpalChildMethods` interface in `onlook-preload-script.js` (methods like `processDom()`, `getElementAtLoc()`) to communicate with `PenpalParentMethods` callbacks (like `onDomProcessed()`, `onWindowMutated()`) in editor
5. **MobX Reactivity:** The `EditorEngine` class is a MobX store with observable properties (`state`, `elements`, `frames`, `overlay`, `sandbox`, `chat`) that trigger UI updates when mutated
6. **Streaming AI:** AI responses from `/api/chat` route stream via AI SDK's `createRootAgentStream()` with real-time `handleToolCall()` execution
7. **Hot Module Replacement:** CodeSandbox/Freestyle `Provider` interface triggers automatic preview updates via HMR when files change

Sources: [README.md:153-170](), [apps/web/client/src/app/project/[id]/_components/canvas/frame/view.tsx:8-26]()

## Development Setup

To run Onlook locally, configure the required environment variables and use the Bun-based development scripts.

**Minimum Required Environment Variables:**
- Supabase: `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY`, `SUPABASE_DATABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`
- AI: `OPENROUTER_API_KEY`
- Sandbox: `CSB_API_KEY`

**Key Development Scripts:**

| Script | Command | Purpose |
|--------|---------|---------|
| Development | `bun dev` | Start Next.js dev server with Turbo (`next dev --turbo`) |
| Build | `bun run build` | Production build via `bun --filter @onlook/web build:client` |
| Start | `bun start` | Start production server via `bun --filter @onlook/web start:client` |
| Type Check | `bun typecheck` | Run TypeScript compiler check |
| Database Push | `bun db:push` | Push Drizzle schema to database |
| Database Migrate | `bun db:migrate` | Run database migrations |

For complete setup instructions, see [Development Setup & Configuration](#9).

Sources: [package.json:20-43](), [apps/web/client/package.json:18-33]()

## Deployment Models

Onlook supports multiple deployment strategies depending on organizational needs:

```mermaid
graph TB
    subgraph "Deployment Options"
        Hosted["Hosted Service<br/>onlook.com<br/>Managed by Onlook team"]
        
        SingleMachine["Single Machine<br/>Direct deployment<br/>Simple & efficient"]
        
        DockerCompose["Docker Compose<br/>Container-based<br/>Isolated deployment"]
        
        Cloud["Cloud Deployment<br/>Scalable infrastructure<br/>Multi-region"]
    end
    
    subgraph "Components to Deploy"
        WebApp["Web Client (Next.js)"]
        DB["Supabase (PostgreSQL)"]
        Optional["Optional: Admin Dashboard"]
    end
    
    Hosted --> WebApp
    SingleMachine --> WebApp
    DockerCompose --> WebApp
    Cloud --> WebApp
    
    WebApp --> DB
    WebApp -.->|Optional| Optional
```

**Deployment Types:**

| Deployment | Best For | Key Features |
|-----------|----------|--------------|
| Hosted (onlook.com) | General use | Fully managed, no setup required |
| Single Machine | Small-medium teams (5-50 users) | Simplest self-hosting, cost-effective |
| Docker Compose | Containerized environments | Isolated deployment, easy development |
| Cloud Deployment | Enterprise, large teams | High availability, multi-region, scaling |

**Self-Hosting Requirements:**
- Web Client: Next.js standalone build
- Database: Supabase instance (PostgreSQL + Auth + Storage)
- Optional: Admin dashboard for user/subscription management
- Environment variables configured for all required services

Sources: [docs/content/docs/self-hosting/index.mdx:1-57](), [docs/content/docs/self-hosting/meta.json:1-11](), [apps/web/client/package.json:26-28]()

## Admin Dashboard (Optional)

For self-hosted deployments, an optional admin dashboard is available as a Git submodule for managing users, subscriptions, and deployments.

**Admin Features:**
- User account and project management
- Subscription and pricing tier administration
- API rate limit monitoring and adjustment
- Deployment tracking and management
- Custom domain configuration
- Product and pricing configuration

The admin dashboard is available separately for enterprise self-hosting setups.

Sources: [.gitmodules:1-4](), [docs/content/docs/self-hosting/admin-dashboard.mdx:1-24]()

---

# Page: Monorepo Architecture

# Monorepo Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/.env.example](apps/web/client/.env.example)
- [apps/web/client/package.json](apps/web/client/package.json)
- [apps/web/client/src/env.ts](apps/web/client/src/env.ts)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/models/package.json](packages/models/package.json)

</details>



## Purpose and Scope

This document describes Onlook's monorepo architecture, including the workspace organization, package manager configuration, and build orchestration strategy. It provides an overview of how the codebase is structured as a single repository containing multiple packages and applications managed by Bun workspaces.

For detailed information about specific build scripts and workspace configurations, see [Workspace Structure & Build Scripts](#2.1). For documentation on individual shared packages and their APIs, see [Shared Packages](#2.2). For the UI component library architecture, see [UI Components & Design System](#2.3).

## Monorepo Structure

Onlook uses a monorepo approach to manage multiple interconnected packages and applications within a single repository. The root package `@onlook/repo` orchestrates workspace management through Bun's native workspace support.

The monorepo contains three primary categories of code:

| Category | Location | Purpose |
|----------|----------|---------|
| **Applications** | `apps/*`, `apps/web/*` | End-user facing applications (web client, admin dashboard) |
| **Packages** | `packages/*` | Shared libraries and infrastructure (UI, models, utilities, AI) |
| **Tooling** | `tooling/*` | Development tools and build utilities |
| **Documentation** | `docs/` | Fumadocs-based documentation site |

**Sources:** [package.json:13-19]()

### Workspace Declaration

The workspace configuration is defined in the root `package.json`:

```json
"workspaces": [
    "packages/*",
    "apps/*",
    "tooling/*",
    "apps/web/*",
    "docs"
]
```

This glob-based pattern allows Bun to automatically discover and link packages across the monorepo. The `apps/web/*` pattern provides additional workspace nesting for web-specific sub-packages.

**Sources:** [package.json:13-19]()

## Workspace Organization Diagram

```mermaid
graph TB
    ROOT["@onlook/repo<br/>(Root Package)"]
    
    subgraph "apps/*"
        WEB["@onlook/web-client<br/>(Next.js Web Application)"]
        ADMIN["@onlook/admin<br/>(Admin Dashboard)"]
        BACKEND["@onlook/backend<br/>(Backend Services)"]
    end
    
    subgraph "apps/web/*"
        WEB_CORE["@onlook/web/*<br/>(Web Sub-packages)"]
    end
    
    subgraph "packages/*"
        UI["@onlook/ui<br/>(Component Library)"]
        MODELS["@onlook/models<br/>(Data Models)"]
        AI["@onlook/ai<br/>(AI Integration)"]
        DB["@onlook/db<br/>(Database Layer)"]
        UTILS["@onlook/utils<br/>(Shared Utilities)"]
    end
    
    subgraph "tooling/*"
        ESLINT["@onlook/eslint<br/>(Linting Config)"]
        SCRIPTS["@onlook/scripts<br/>(Build Scripts)"]
    end
    
    DOCS["@onlook/docs<br/>(Documentation Site)"]
    
    ROOT --> WEB
    ROOT --> ADMIN
    ROOT --> BACKEND
    ROOT --> WEB_CORE
    ROOT --> UI
    ROOT --> MODELS
    ROOT --> AI
    ROOT --> DB
    ROOT --> UTILS
    ROOT --> ESLINT
    ROOT --> SCRIPTS
    ROOT --> DOCS
    
    WEB --> UI
    WEB --> MODELS
    WEB --> AI
    WEB --> DB
    WEB --> UTILS
    
    ADMIN --> DB
    ADMIN --> UI
    
    BACKEND --> DB
    BACKEND --> MODELS
    
    DOCS --> UI
    
    AI --> MODELS
    UI --> UTILS
```

**Diagram: Workspace hierarchy and package dependencies**

This diagram shows the monorepo's workspace structure with the root `@onlook/repo` package coordinating all workspaces. Application packages (`apps/*`) depend on shared packages (`packages/*`) for common functionality, while tooling packages provide development infrastructure. The nested `apps/web/*` workspace allows for additional modularization of the web client.

**Sources:** [package.json:13-19]()

## Bun Package Manager

Onlook uses Bun as its package manager and build orchestrator, specified via the `packageManager` field:

```json
"packageManager": "bun@1.3.1"
```

Bun provides several advantages for the monorepo architecture:

| Feature | Benefit |
|---------|---------|
| **Native Workspace Support** | Automatic package linking and dependency resolution across workspaces |
| **Fast Installation** | Significantly faster than npm/yarn for dependency installation |
| **Built-in Test Runner** | Integrated testing without additional dependencies |
| **TypeScript Execution** | Direct execution of TypeScript without compilation step |
| **Filter Flag** | Selective command execution across workspaces using `--filter` |

**Sources:** [package.json:55]()

### Filter-Based Command Execution

The root `package.json` defines scripts that use Bun's `--filter` flag to target specific workspaces:

```bash
bun --filter @onlook/web dev              # Run dev script in web client only
bun --filter @onlook/docs dev             # Run dev script in docs site only
bun --filter '*' test                      # Run test script in all workspaces
bun --filter @onlook/web-client typecheck # Run typecheck in web client only
```

This allows for precise control over which packages execute commands, enabling parallel builds and selective testing.

**Sources:** [package.json:20-43]()

## Build Orchestration

### Primary Build Commands

The monorepo defines a set of root-level scripts that orchestrate builds across the workspace:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `bun --filter @onlook/web build:client` | Build the web client application |
| `start` | `bun --filter @onlook/web start:client` | Start the built web client |
| `dev` | `bun --filter @onlook/web dev` | Run web client in development mode |
| `test` | `bun --filter '*' test` | Run tests across all packages |
| `docs` | `bun --filter @onlook/docs dev` | Run documentation site in dev mode |
| `dev:admin` | `bun --filter @onlook/admin dev` | Run admin dashboard in dev mode |

**Sources:** [package.json:20-27]()

### Database Management Scripts

Database operations are centralized through dedicated scripts:

| Script | Command | Purpose |
|--------|---------|---------|
| `db:gen` | `bun --filter @onlook/db db:gen` | Generate database types and schemas |
| `db:push` | `cd packages/db && bun db:push` | Push schema changes to database |
| `db:seed` | `cd packages/db && bun db:seed` | Seed database with initial data |
| `db:migrate` | `cd packages/db && bun db:migrate` | Run database migrations |
| `db:reset` | `cd apps/backend && bun run reset` | Reset database to clean state |

**Sources:** [package.json:28-32]()

### Development Workflow Scripts

Additional scripts support development workflows:

| Script | Command | Purpose |
|--------|---------|---------|
| `format` | `bun --filter '*' format` | Format code across all packages |
| `lint` | `bun --filter '*' lint` | Lint code across all packages |
| `typecheck` | `bun --filter @onlook/web-client typecheck` | Type-check web client |
| `clean` | `git clean -xdf node_modules` | Clean root node_modules |
| `clean:workspaces` | `bun --filter '*' clean` | Clean all workspace node_modules |
| `setup:env` | `cd packages/scripts && bun run start` | Setup environment variables |

**Sources:** [package.json:33-38]()

### Docker Orchestration Scripts

For containerized deployment, Docker Compose commands are provided:

| Script | Command | Purpose |
|--------|---------|---------|
| `docker:build` | `docker compose build` | Build Docker images |
| `docker:up` | `docker compose up -d` | Start containers in detached mode |
| `docker:down` | `docker compose down` | Stop and remove containers |
| `docker:logs` | `docker compose logs -f` | Follow container logs |
| `docker:restart` | `docker compose down && docker compose up -d --build` | Rebuild and restart containers |

**Sources:** [package.json:39-43]()

## Package Dependency Flow

```mermaid
graph LR
    subgraph "Application Layer"
        WEB["@onlook/web-client"]
        ADMIN["@onlook/admin"]
        BACKEND["@onlook/backend"]
        DOCS["@onlook/docs"]
    end
    
    subgraph "Shared Infrastructure Layer"
        UI["@onlook/ui"]
        AI["@onlook/ai"]
        MODELS["@onlook/models"]
        DB["@onlook/db"]
        UTILS["@onlook/utils"]
    end
    
    subgraph "Tooling Layer"
        ESLINT["@onlook/eslint"]
        SCRIPTS["@onlook/scripts"]
    end
    
    WEB --> UI
    WEB --> AI
    WEB --> MODELS
    WEB --> DB
    
    ADMIN --> UI
    ADMIN --> DB
    
    BACKEND --> DB
    BACKEND --> MODELS
    
    DOCS --> UI
    
    AI --> MODELS
    UI --> UTILS
    
    WEB -.uses.-> ESLINT
    ADMIN -.uses.-> ESLINT
    BACKEND -.uses.-> ESLINT
    DOCS -.uses.-> ESLINT
```

**Diagram: Package dependency relationships across the monorepo**

This diagram illustrates the layered architecture of the monorepo. Application packages in the top layer depend on shared infrastructure packages, which may have internal dependencies. Tooling packages like `@onlook/eslint` are used (dotted lines) by application packages for development but are not runtime dependencies.

**Sources:** [package.json:13-19]()

## Repository Metadata

The root package defines repository-wide metadata:

| Field | Value |
|-------|-------|
| **Name** | `@onlook/repo` |
| **Version** | `0.0.0` (private package, not published) |
| **License** | Apache-2.0 |
| **Homepage** | https://onlook.com |
| **Repository** | https://github.com/onlook-dev/onlook.git |
| **Issues** | https://github.com/onlook-dev/onlook/issues |
| **Author** | Onlook (contact@onlook.com) |

The `"private": true` field prevents accidental publication of the root package to npm registries.

**Sources:** [package.json:1-12, 45-51]()

## Module System Configuration

The monorepo uses ES modules throughout, declared via:

```json
"type": "module"
```

This enables use of `import`/`export` syntax and is consistent with modern JavaScript/TypeScript development practices. All packages within the workspace inherit this configuration unless explicitly overridden.

**Sources:** [package.json:8]()

## Summary

The Onlook monorepo architecture provides:

1. **Centralized Management** - Single repository for all code with unified versioning
2. **Workspace Isolation** - Clear separation between applications, packages, and tooling
3. **Efficient Dependency Sharing** - Automatic linking of internal packages via Bun workspaces
4. **Selective Execution** - Filter-based command targeting for precise build control
5. **Consistent Tooling** - Shared ESLint, TypeScript, and formatting configurations
6. **Fast Development Cycles** - Bun's performance optimizations for installation and execution

For implementation details about specific workspace configurations and build scripts, see [Workspace Structure & Build Scripts](#2.1). For information about individual shared packages and their APIs, see [Shared Packages](#2.2).

**Sources:** [package.json:1-56]()

---

# Page: Workspace Structure & Build Scripts

# Workspace Structure & Build Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/.env.example](apps/web/client/.env.example)
- [apps/web/client/package.json](apps/web/client/package.json)
- [apps/web/client/src/env.ts](apps/web/client/src/env.ts)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/models/package.json](packages/models/package.json)

</details>



## Purpose and Scope

This document details the workspace configuration, package management, and build pipeline for the Onlook monorepo. It covers the Bun-based workspace setup, npm scripts for development and deployment, environment variable management, and build modes. For information about the shared packages themselves, see [Shared Packages](#2.2). For deployment-specific configurations, see [Deployment & Self-Hosting](#8).

---

## Workspace Organization

The Onlook repository uses a **Bun-managed monorepo** with workspaces defined in [package.json:13-19]():

```json
"workspaces": [
    "packages/*",
    "apps/*",
    "tooling/*",
    "apps/web/*",
    "docs"
]
```

This configuration creates a hierarchical structure where packages, applications, and tooling are isolated but share dependencies when possible.

### Workspace Hierarchy

```mermaid
graph TB
    Root["@onlook/repo<br/>(Root Workspace)"]
    
    subgraph "apps/*"
        Admin["@onlook/admin<br/>Admin Dashboard"]
        Backend["@onlook/backend<br/>Backend API"]
        Web["@onlook/web<br/>Web Container"]
    end
    
    subgraph "apps/web/*"
        Client["@onlook/web-client<br/>Next.js App"]
        Preload["@onlook/web-preload<br/>DOM Observer"]
        Server["@onlook/web-server<br/>WebSocket Server"]
    end
    
    subgraph "packages/*"
        AI["@onlook/ai"]
        DB["@onlook/db"]
        Models["@onlook/models"]
        CodeProvider["@onlook/code-provider"]
        UI["@onlook/ui"]
        Parser["@onlook/parser"]
        FileSystem["@onlook/file-system"]
        Constants["@onlook/constants"]
        Utility["@onlook/utility"]
    end
    
    subgraph "tooling/*"
        ESLint["@onlook/eslint"]
        TypeScript["@onlook/typescript"]
        Prettier["@onlook/prettier"]
    end
    
    subgraph "docs"
        Docs["@onlook/docs<br/>Documentation Site"]
    end
    
    Root --> Admin
    Root --> Backend
    Root --> Web
    Root --> Docs
    
    Web --> Client
    Web --> Preload
    Web --> Server
    
    Root --> AI
    Root --> DB
    Root --> Models
    Root --> CodeProvider
    
    Root --> ESLint
    Root --> TypeScript
    Root --> Prettier
    
    Client -.depends.-> AI
    Client -.depends.-> DB
    Client -.depends.-> Models
    Client -.depends.-> CodeProvider
    Client -.depends.-> UI
    Client -.depends.-> Parser
    
    Preload -.depends.-> Models
    Preload -.depends.-> Constants
    
    Admin -.depends.-> DB
    Admin -.depends.-> UI
    
    Client -.tooling.-> ESLint
    Client -.tooling.-> TypeScript
```

**Sources:** [package.json:13-19](), [bun.lock:1-681]()

---

## Package Manager Configuration

Onlook uses **Bun 1.3.1** as its package manager, specified in [package.json:55]():

```json
"packageManager": "bun@1.3.1"
```

### Lockfile Structure

The `bun.lock` file defines all workspaces and their dependencies. Key workspace entries from [bun.lock:3-254]():

| Workspace | Name | Key Dependencies |
|-----------|------|-----------------|
| Root | `@onlook/repo` | `@onlook/eslint` |
| `apps/admin` | `@onlook/admin` | `@onlook/db`, `@onlook/ui`, `next`, `@trpc/server` |
| `apps/web/client` | `@onlook/web-client` | `@onlook/code-provider`, `@onlook/db`, `next`, `mobx-react-lite` |
| `apps/web/preload` | `@onlook/web-preload` | `@onlook/models`, `penpal`, `css-tree` |
| `packages/ai` | `@onlook/ai` | `@openrouter/ai-sdk-provider`, `ai`, `exa-js` |
| `packages/models` | `@onlook/models` | `zod` |
| `packages/db` | `@onlook/db` | `drizzle-orm`, `postgres` |

**Sources:** [bun.lock:1-681](), [package.json:55]()

---

## Root-Level Script Commands

The root [package.json:20-43]() defines scripts that orchestrate commands across workspaces using Bun's `--filter` flag.

### Development Scripts

```mermaid
graph LR
    dev["bun dev"]
    dev_admin["bun dev:admin"]
    docs_dev["bun docs"]
    
    dev --> filter_web["--filter @onlook/web"]
    filter_web --> web_dev["next dev --turbo"]
    
    dev_admin --> filter_admin["--filter @onlook/admin"]
    filter_admin --> admin_dev["next dev"]
    
    docs_dev --> filter_docs["--filter @onlook/docs"]
    filter_docs --> docs_start["next dev"]
```

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `bun --filter @onlook/web dev` | Start web client in development mode with Turbopack |
| `dev:admin` | `bun --filter @onlook/admin dev` | Start admin dashboard |
| `docs` | `bun --filter @onlook/docs dev` | Start documentation site |

**Sources:** [package.json:23-26]()

### Build and Production Scripts

```mermaid
graph LR
    build["bun build"]
    start["bun start"]
    
    build --> filter_build["--filter @onlook/web"]
    filter_build --> client_build["build:client"]
    client_build --> next_build["next build"]
    
    start --> filter_start["--filter @onlook/web"]
    filter_start --> client_start["start:client"]
    client_start --> next_start["next start"]
```

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `bun --filter @onlook/web build:client` | Build web client for production |
| `start` | `bun --filter @onlook/web start:client` | Start production server |
| `backend:start` | `bun --filter @onlook/backend start` | Start backend API server |

**Sources:** [package.json:21-22,27]()

### Database Management Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `db:gen` | `bun --filter @onlook/db db:gen` | Generate Drizzle schema types |
| `db:push` | `cd packages/db && bun db:push` | Push schema changes to database |
| `db:seed` | `cd packages/db && bun db:seed` | Seed database with initial data |
| `db:migrate` | `cd packages/db && bun db:migrate` | Run database migrations |
| `db:reset` | `cd apps/backend && bun run reset` | Reset database to clean state |

**Sources:** [package.json:28-32]()

### Quality Assurance Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `test` | `bun --filter '*' test` | Run tests in all workspaces |
| `format` | `bun --filter '*' format` | Format code in all workspaces |
| `lint` | `bun --filter '*' lint` | Lint code in all workspaces |
| `typecheck` | `bun --filter @onlook/web-client typecheck` | Type-check web client |

**Sources:** [package.json:24,33-35]()

### Cleanup Scripts

```mermaid
graph LR
    clean["bun clean"]
    clean_ws["bun clean:workspaces"]
    
    clean --> git_clean["git clean -xdf node_modules"]
    clean --> remove_root["Remove root node_modules"]
    
    clean_ws --> filter_all["--filter '*'"]
    filter_all --> ws_clean["Run clean in each workspace"]
```

**Sources:** [package.json:36-37]()

### Docker Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `docker:build` | `docker compose build` | Build Docker images |
| `docker:up` | `docker compose up -d` | Start containers in detached mode |
| `docker:down` | `docker compose down` | Stop and remove containers |
| `docker:logs` | `docker compose logs -f` | Follow container logs |
| `docker:restart` | `docker compose down && docker compose up -d --build` | Rebuild and restart containers |

**Sources:** [package.json:39-43]()

---

## Web Client Scripts

The web client at [apps/web/client/package.json:18-32]() defines application-specific scripts:

### Development and Build Scripts

```mermaid
graph TB
    dev["npm run dev"]
    build["npm run build"]
    build_standalone["npm run build:standalone"]
    
    dev --> next_dev["next dev --turbo"]
    next_dev --> turbopack["Uses Turbopack for fast HMR"]
    
    build --> next_build["next build"]
    next_build --> output_std["Standard .next output"]
    
    build_standalone --> env_var["STANDALONE_BUILD=true"]
    env_var --> next_build_sa["next build"]
    next_build_sa --> standalone_output[".next/standalone"]
    standalone_output --> copy_public["Copy public/"]
    standalone_output --> copy_static["Copy .next/static"]
```

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `next dev --turbo` | Development server with Turbopack |
| `build` | `next build` | Production build (standard output) |
| `build:standalone` | `STANDALONE_BUILD=true next build && {...}` | Self-contained production build |
| `start` | `next start` | Start production server (standard) |
| `start:standalone` | `bun .next/standalone/apps/web/client/server.js` | Start standalone server |
| `preview` | `bun run build && bun run start` | Build and preview production |
| `preview:standalone` | `bun run build:standalone && bun run start:standalone` | Build and preview standalone |

**Sources:** [apps/web/client/package.json:19-28]()

### Standalone Build Process

The standalone build at [apps/web/client/package.json:26]() performs additional file operations:

```bash
STANDALONE_BUILD=true next build && {
  cp -r public .next/standalone/apps/web/client/ &&
  cp -r .next/static .next/standalone/apps/web/client/.next/;
} 2>/dev/null
```

This creates a fully self-contained deployment that includes:
1. Server runtime in `.next/standalone/apps/web/client/server.js`
2. Public assets copied to standalone directory
3. Static assets copied to standalone `.next/static`

**Sources:** [apps/web/client/package.json:26]()

### Storybook Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `storybook` | `storybook dev -p 6006` | Start Storybook dev server |
| `build-storybook` | `storybook build` | Build static Storybook |
| `preview-storybook` | `bun --bun x serve storybook-static -p 6007` | Preview built Storybook |
| `chromatic` | `chromatic --exit-zero-on-changes` | Visual regression testing |

**Sources:** [apps/web/client/package.json:29-32]()

### Quality Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `lint` | `eslint . --max-warnings 0` | Lint with zero warnings allowed |
| `format` | `eslint --fix .` | Auto-fix linting issues |
| `typecheck` | `tsc --noEmit` | Type-check without emitting files |

**Sources:** [apps/web/client/package.json:20-22]()

---

## Environment Variable Management

Onlook uses a type-safe environment variable system with **@t3-oss/env-nextjs** and **Zod** validation.

### Environment Variable Categories

The [apps/web/client/.env.example:1-88]() file documents all environment variables, organized by category:

| Category | Variables | Required |
|----------|-----------|----------|
| **Supabase** | `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY`, `SUPABASE_DATABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY` | ✅ |
| **AI Provider** | `OPENROUTER_API_KEY` | ✅ |
| **Code Execution** | `CSB_API_KEY` | ✅ |
| **Apply Models** | `MORPH_API_KEY`, `RELACE_API_KEY` | ❌ |
| **Analytics** | `NEXT_PUBLIC_POSTHOG_KEY`, `NEXT_PUBLIC_POSTHOG_HOST` | ❌ |
| **Email** | `RESEND_API_KEY` | ❌ |
| **Hosting** | `FREESTYLE_API_KEY`, `NEXT_PUBLIC_HOSTING_DOMAIN` | ❌ |
| **Payments** | `STRIPE_WEBHOOK_SECRET`, `STRIPE_SECRET_KEY` | ❌ |
| **Web Tools** | `FIRECRAWL_API_KEY`, `EXA_API_KEY` | ❌ |
| **GitHub** | `GITHUB_APP_ID`, `GITHUB_APP_PRIVATE_KEY`, `GITHUB_APP_SLUG` | ❌ |

**Sources:** [apps/web/client/.env.example:1-88]()

### Environment Validation Flow

```mermaid
graph TB
    env_file[".env / .env.local"]
    createEnv["createEnv()<br/>@t3-oss/env-nextjs"]
    
    subgraph "Validation Schema"
        server_schema["Server Schema<br/>z.string(), z.url(), etc."]
        client_schema["Client Schema<br/>NEXT_PUBLIC_* vars"]
    end
    
    subgraph "Runtime Mapping"
        runtimeEnv["runtimeEnv<br/>Maps process.env to schema"]
    end
    
    validation_result["Validated env object"]
    app_code["Application Code<br/>import { env } from './env'"]
    
    env_file --> createEnv
    createEnv --> server_schema
    createEnv --> client_schema
    createEnv --> runtimeEnv
    
    server_schema --> validation
    client_schema --> validation
    runtimeEnv --> validation
    
    validation["Zod Validation"]
    validation -->|Success| validation_result
    validation -->|Failure| build_error["Build Error"]
    
    validation_result --> app_code
```

**Sources:** [apps/web/client/src/env.ts:1-167]()

### Server-Side Variables

The server schema at [apps/web/client/src/env.ts:9-63]() validates backend-only variables:

```typescript
server: {
    NODE_ENV: z.enum(['development', 'test', 'production']),
    CSB_API_KEY: z.string(),
    SUPABASE_DATABASE_URL: z.url(),
    SUPABASE_SERVICE_ROLE_KEY: z.string(),
    OPENROUTER_API_KEY: z.string(),
    // ... optional providers
    ANTHROPIC_API_KEY: z.string().optional(),
    OPENAI_API_KEY: z.string().optional(),
}
```

**Sources:** [apps/web/client/src/env.ts:9-63]()

### Client-Side Variables

The client schema at [apps/web/client/src/env.ts:69-79]() validates public variables:

```typescript
client: {
    NEXT_PUBLIC_SITE_URL: z.url().default('http://localhost:3000'),
    NEXT_PUBLIC_SUPABASE_URL: z.string(),
    NEXT_PUBLIC_SUPABASE_ANON_KEY: z.string(),
    NEXT_PUBLIC_POSTHOG_KEY: z.string().optional(),
    NEXT_PUBLIC_HOSTING_DOMAIN: z.string().optional(),
}
```

**Sources:** [apps/web/client/src/env.ts:69-79]()

### Runtime Environment Mapping

The `runtimeEnv` section at [apps/web/client/src/env.ts:85-156]() maps `process.env` to the schema:

```typescript
runtimeEnv: {
    NODE_ENV: process.env.NODE_ENV,
    CSB_API_KEY: process.env.CSB_API_KEY,
    NEXT_PUBLIC_SUPABASE_URL: process.env.NEXT_PUBLIC_SUPABASE_URL,
    // ... all other mappings
}
```

This mapping is required because Next.js edge runtimes and client-side code cannot destructure `process.env` directly.

**Sources:** [apps/web/client/src/env.ts:85-156]()

### Validation Configuration

Additional options at [apps/web/client/src/env.ts:157-166]():

```typescript
skipValidation: !!process.env.SKIP_ENV_VALIDATION,
emptyStringAsUndefined: true,
```

- `skipValidation`: Allows Docker builds to skip validation
- `emptyStringAsUndefined`: Treats empty strings as undefined

**Sources:** [apps/web/client/src/env.ts:157-166]()

---

## Package-Level Scripts

Individual packages define their own scripts. Common patterns:

### Standard Package Scripts

Example from [packages/models/package.json:12-17]():

```json
"scripts": {
    "build": "bun build src/index.ts --outfile=dist/index.js",
    "clean": "rm -rf node_modules",
    "lint": "eslint . --max-warnings 0",
    "format": "eslint --fix .",
    "typecheck": "tsc --noEmit"
}
```

### AI Package Scripts

From [packages/ai/package.json:13-17]():

```json
"scripts": {
    "clean": "rm -rf node_modules",
    "lint": "eslint . --max-warnings 0",
    "format": "eslint --fix .",
    "typecheck": "tsc --noEmit"
}
```

Note: No build step since it uses `"module": "src/index.ts"` for direct TypeScript consumption.

**Sources:** [packages/models/package.json:12-17](), [packages/ai/package.json:13-17]()

---

## Dependency Management Patterns

### Workspace Dependencies

Packages reference each other using the `*` version specifier, as seen in [apps/web/client/package.json:42-56]():

```json
"@onlook/code-provider": "*",
"@onlook/constants": "*",
"@onlook/db": "*",
"@onlook/models": "*",
```

This ensures workspaces always use the local version rather than published packages.

### Shared Tooling Dependencies

All workspaces reference tooling packages:

```json
"@onlook/eslint": "*",
"@onlook/typescript": "*"
```

This centralizes configuration while allowing per-package overrides.

**Sources:** [apps/web/client/package.json:42-56](), [apps/web/client/package.json:122-123]()

---

## Module Resolution Configuration

### Package Exports

Packages use the `exports` field for module resolution. From [packages/models/package.json:29-32]():

```json
"exports": {
    ".": "./src/index.ts",
    "./*": "./src/*/index.ts"
}
```

This allows consumers to import from subpaths:
- `import { ... } from '@onlook/models'` → `./src/index.ts`
- `import { ... } from '@onlook/models/chat'` → `./src/chat/index.ts`

### Type Definitions

Packages specify type entry points:

```json
"module": "src/index.ts",
"types": "src/index.ts"
```

This enables TypeScript to find types directly from source files.

**Sources:** [packages/models/package.json:10-11,29-32](), [packages/ai/package.json:5-6]()

---

## Build Output Modes

### Standard Next.js Build

Running `bun build` or `npm run build` produces:
- `.next/server` - Server-side code
- `.next/static` - Client-side assets
- `.next/cache` - Build cache

### Standalone Build

Running `npm run build:standalone` creates a self-contained deployment:

```
.next/standalone/
├── apps/web/client/
│   ├── server.js          # Standalone server entry
│   ├── public/            # Copied public assets
│   └── .next/
│       └── static/        # Copied static assets
└── node_modules/          # Minimal runtime dependencies
```

This build mode is enabled by setting `STANDALONE_BUILD=true` and is suitable for containerized deployments.

**Sources:** [apps/web/client/package.json:26-28]()

---

## Summary

The Onlook monorepo uses Bun workspaces to manage a hierarchical structure of applications and packages. Root-level scripts orchestrate commands across workspaces using `--filter` flags, while individual packages define their own build, lint, and test scripts. Environment variables are validated at build time using Zod schemas, ensuring type safety and preventing runtime errors. The web client supports both standard and standalone build modes for different deployment scenarios.

**Sources:** [package.json:1-56](), [apps/web/client/package.json:1-157](), [apps/web/client/src/env.ts:1-167](), [bun.lock:1-681]()

---

# Page: Shared Packages

# Shared Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/.env.example](apps/web/client/.env.example)
- [apps/web/client/package.json](apps/web/client/package.json)
- [apps/web/client/src/env.ts](apps/web/client/src/env.ts)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/models/package.json](packages/models/package.json)
- [packages/models/src/assets/index.ts](packages/models/src/assets/index.ts)
- [packages/utility/src/string.ts](packages/utility/src/string.ts)

</details>



This document covers the shared packages within the Onlook monorepo that provide common functionality, data models, constants, and utilities used across both the web client and studio applications. These packages enable code reuse and maintain consistency across the different applications in the monorepo.

For information about the UI component library and design system, see [UI Components & Design System](#2.2). For the overall monorepo structure and workspace configuration, see [Monorepo Architecture & Package Structure](#2).

## Package Overview

The Onlook monorepo includes several shared packages that provide foundational functionality:

```mermaid
graph TB
    subgraph "SharedPackages" ["Shared Packages"]
        CONSTANTS["packages/constants<br/>@onlook/constants<br/>Configuration & Constants"]
        MODELS["packages/models<br/>@onlook/models<br/>TypeScript Interfaces"]
        UTILITY["packages/utility<br/>@onlook/utility<br/>Helper Functions"]
        UI["packages/ui<br/>@onlook/ui<br/>Component Library"]
        AI["packages/ai<br/>@onlook/ai<br/>LLM Integration"]
        DB["packages/db<br/>@onlook/db<br/>Database Schema"]
        PARSER["packages/parser<br/>@onlook/parser<br/>Code Parsing"]
    end
    
    subgraph "Applications"
        WEB_CLIENT["apps/web/client"]
        WEB_SERVER["apps/web/server"]
        BACKEND["apps/backend"]
    end
    
    WEB_CLIENT --> CONSTANTS
    WEB_CLIENT --> MODELS
    WEB_CLIENT --> UTILITY
    WEB_CLIENT --> UI
    WEB_CLIENT --> AI
    WEB_CLIENT --> DB
    
    WEB_SERVER --> MODELS
    WEB_SERVER --> UTILITY
    WEB_SERVER --> DB
    
    BACKEND --> MODELS
    BACKEND --> DB
    
    AI --> MODELS
    UI --> CONSTANTS
    PARSER --> MODELS
```

**Sources:** [packages/models/src/element/templateNode.ts:1-21](), [packages/models/src/element/layers.ts:1-26](), [packages/utility/src/string.ts:1-63](), [packages/models/src/assets/index.ts:1-82]()

## Package Dependencies and Structure

The shared packages have specific dependency relationships that maintain architectural clarity:

```mermaid
graph TD
    constants_pkg["packages/constants"]
    models_pkg["packages/models"]
    utility_pkg["packages/utility"]
    ui_pkg["packages/ui"]
    ai_pkg["packages/ai"]
    db_pkg["packages/db"]
    parser_pkg["packages/parser"]
    
    ai_pkg --> models_pkg
    ui_pkg --> constants_pkg
    parser_pkg --> models_pkg
    models_pkg -.-> constants_pkg
    utility_pkg -.-> constants_pkg
    
    subgraph "PackageCategories" ["Package Categories"]
        FOUNDATIONAL["Foundational Layer<br/>constants, models, utility, parser"]
        SPECIALIZED["Specialized Layer<br/>ui, ai, db"]
    end
    
    constants_pkg -.-> FOUNDATIONAL
    models_pkg -.-> FOUNDATIONAL
    utility_pkg -.-> FOUNDATIONAL
    parser_pkg -.-> FOUNDATIONAL
    ui_pkg -.-> SPECIALIZED
    ai_pkg -.-> SPECIALIZED
    db_pkg -.-> SPECIALIZED
```

**Sources:** [packages/models/src/element/templateNode.ts:1-21](), [packages/models/src/element/layers.ts:1-26](), [packages/utility/src/string.ts:1-63]()

## Constants Package (@onlook/constants)

The constants package provides shared configuration values, file patterns, and system defaults used throughout the application. This package serves as the foundational layer for configuration management across all applications.

### Core Package Structure

```mermaid
graph TB
    constants_root["packages/constants"]
    
    subgraph "ConstantsModules" ["Constants Modules"]
        files_constants["src/files.ts<br/>File System Constants"]
        csb_constants["src/csb.ts<br/>CodeSandbox Integration"]
        ui_constants["src/ui.ts<br/>UI Configuration"]
        project_constants["src/project.ts<br/>Project Management"]
    end
    
    constants_root --> files_constants
    constants_root --> csb_constants
    constants_root --> ui_constants
    constants_root --> project_constants
```

The constants package is referenced throughout the codebase for maintaining consistent configuration values and avoiding magic strings in the application logic.

**Sources:** [packages/models/src/element/templateNode.ts:3-10](), [packages/models/src/element/layers.ts:1-11]()

## Models Package (@onlook/models)

The models package contains TypeScript interfaces and type definitions used across the application. It's organized into domain-specific modules:

### Module Structure

| Module | Purpose | Key Interfaces |
|--------|---------|----------------|
| `actions/` | User action definitions | Action types |
| `assets/` | Asset management types | `ColorValue`, `Font`, `ThemeColors`, `SystemTheme` |
| `auth/` | Authentication models | User authentication |
| `chat/` | Chat system types | `ImageMessageContext` |
| `code/` | Code-related interfaces | Code generation |
| `create/` | Project creation types | `CreateRequestContextType` |
| `element/` | DOM element models | `TemplateNode`, `LayerNode`, `DynamicType`, `CoreElementType` |
| `sandbox/` | Sandbox integration | `SandboxTemplate` |

**Sources:** [packages/models/src/assets/index.ts:1-82](), [packages/models/src/element/templateNode.ts:1-21](), [packages/models/src/element/layers.ts:1-26]()

### Element System Models

The element models define the core data structures for the visual editor. The system uses two primary interfaces to represent elements at different abstraction layers:

**TemplateNode Hierarchy**
```mermaid
graph TB
    templateNode["TemplateNode"]
    templateTag["TemplateTag"] 
    templateTagPos["TemplateTagPosition"]
    dynamicType["DynamicType"]
    coreElementType["CoreElementType"]
    
    templateNode --> templateTag
    templateTag --> templateTagPos
    templateNode --> dynamicType
    templateNode --> coreElementType
    
    subgraph "TemplateNode_Fields" ["TemplateNode Properties"]
        tn_path["path: string"]
        tn_startTag["startTag: TemplateTag"]
        tn_endTag["endTag: TemplateTag | null"]
        tn_component["component: string | null"]
        tn_dynamicType["dynamicType: DynamicType | null"]
        tn_coreElementType["coreElementType: CoreElementType | null"]
    end
    
    subgraph "Enums" ["Type Enumerations"]
        dt_array["DynamicType.ARRAY = 'array'"]
        dt_conditional["DynamicType.CONDITIONAL = 'conditional'"]
        dt_unknown["DynamicType.UNKNOWN = 'unknown'"]
        
        cet_root["CoreElementType.COMPONENT_ROOT = 'component-root'"]
        cet_body["CoreElementType.BODY_TAG = 'body-tag'"]
    end
    
    templateNode -.-> TemplateNode_Fields
    dynamicType -.-> dt_array
    dynamicType -.-> dt_conditional 
    dynamicType -.-> dt_unknown
    coreElementType -.-> cet_root
    coreElementType -.-> cet_body
```

**LayerNode Runtime Structure**
```mermaid
graph TB
    layerNode["LayerNode"]
    
    subgraph "LayerNode_Core" ["Core Identifiers"]
        ln_domId["domId: string"]
        ln_frameId["frameId: string"]
        ln_instanceId["instanceId: string | null"]
        ln_oid["oid: string | null"]
    end
    
    subgraph "LayerNode_Content" ["Content & Structure"]
        ln_textContent["textContent: string"]
        ln_tagName["tagName: string"]
        ln_isVisible["isVisible: boolean"]
        ln_children["children: string[] | null"]
        ln_parent["parent: string | null"]
    end
    
    subgraph "LayerNode_Types" ["Type Classification"]
        ln_dynamicType["dynamicType: DynamicType | null"]
        ln_coreElementType["coreElementType: CoreElementType | null"]
        ln_component["component: string | null"]
    end
    
    layerNode --> LayerNode_Core
    layerNode --> LayerNode_Content
    layerNode --> LayerNode_Types
```

The `TemplateNode` interface [packages/models/src/element/templateNode.ts:3-10]() represents parsed template structure with position tracking via `TemplateTag` and `TemplateTagPosition` interfaces [packages/models/src/element/templateNode.ts:12-20](). The `LayerNode` interface [packages/models/src/element/layers.ts:12-25]() represents runtime DOM elements with hierarchical relationships and type classifications using the `DynamicType` and `CoreElementType` enums [packages/models/src/element/layers.ts:1-11]().

**Sources:** [packages/models/src/element/templateNode.ts:3-21](), [packages/models/src/element/layers.ts:1-26]()

## Utility Package (@onlook/utility)

The utility package provides common helper functions used throughout the application.

### String Utilities

The `packages/utility/src/string.ts` module provides essential string manipulation functions used throughout the application for name normalization, validation, and generation:

| Function | Purpose | Implementation Details | Return Type |
|----------|---------|----------------------|-------------|
| `isEmptyString()` | Check if string is empty or whitespace only | Uses `str.trim() === ''` | `boolean` |
| `isString()` | Type guard for string values | Uses `typeof value === 'string'` | `boolean` |
| `toNormalCase()` | Convert camelCase/PascalCase to title case | Handles already-normalized strings, skips all-caps, uses regex pattern | `string` |
| `capitalizeFirstLetter()` | Capitalize first character | Uses `string.charAt(0).toUpperCase() + string.slice(1)` | `string` |
| `generateUniqueName()` | Generate unique names avoiding conflicts | Uses counter suffix with configurable transform function | `string` |

**String Transformation Functions**
```mermaid
graph TB
    subgraph "StringValidation" ["Validation Functions"]
        isEmptyString["isEmptyString"]
        isString["isString"]
    end
    
    subgraph "StringTransformation" ["Transformation Functions"]
        toNormalCase["toNormalCase"]
        capitalizeFirstLetter["capitalizeFirstLetter"]
        generateUniqueName["generateUniqueName"]
    end
    
    subgraph "TransformationLogic" ["toNormalCase Logic"]
        checkNormal["Check if already normal case"]
        checkUppercase["Skip if fully uppercase"]
        regexTransform["Apply regex transformation"]
        trimCapitalize["Trim and capitalize"]
    end
    
    subgraph "UniqueNameLogic" ["generateUniqueName Logic"]
        baseName["baseName parameter"]
        existingNames["existingNames array"]
        transformFn["transformFn (default: camelCase)"]
        counterLoop["Counter increment loop"]
    end
    
    toNormalCase --> TransformationLogic
    generateUniqueName --> UniqueNameLogic
    generateUniqueName --> transformFn
    
    transformFn --> lodashCamelCase["lodash.camelCase"]
```

The `toNormalCase()` function [packages/utility/src/string.ts:11-32]() implements sophisticated logic to handle various string formats, including regex pattern `/([A-Z])/g, ' $1'` for camelCase conversion. The `generateUniqueName()` function [packages/utility/src/string.ts:46-62]() uses the lodash `camelCase` function as the default transformer and implements a counter-based uniqueness algorithm.

**Sources:** [packages/utility/src/string.ts:1-63]()

## Asset Management and Theme Models

The `packages/models/src/assets/index.ts` module defines comprehensive interfaces for asset management, theming, and configuration used across the application's design system:

### Asset Processing Interfaces

**Configuration Update System**
```mermaid
graph TB
    subgraph "UpdateInterfaces" ["Update Result Interfaces"]
        UpdateResult["UpdateResult"]
        ColorUpdate["ColorUpdate"] 
        ConfigUpdateResult["ConfigUpdateResult"]
        ClassReplacement["ClassReplacement"]
    end
    
    subgraph "UpdateResult_Fields" ["UpdateResult Properties"]
        ur_success["success: boolean"]
        ur_error["error?: string"]
    end
    
    subgraph "ColorUpdate_Fields" ["ColorUpdate Properties"]
        cu_configPath["configPath: string"]
        cu_cssPath["cssPath: string"]
        cu_configContent["configContent: string"]
        cu_cssContent["cssContent: string"]
    end
    
    subgraph "ConfigUpdateResult_Fields" ["ConfigUpdateResult Properties"]
        cur_keyUpdated["keyUpdated: boolean"]
        cur_valueUpdated["valueUpdated: boolean"]
        cur_output["output: string"]
    end
    
    UpdateResult --> UpdateResult_Fields
    ColorUpdate --> ColorUpdate_Fields
    ConfigUpdateResult --> ConfigUpdateResult_Fields
```

**Theme and Color System**
```mermaid
graph TB
    subgraph "ColorInterfaces" ["Color Management Interfaces"]
        ThemeColors["ThemeColors"]
        ColorValue["ColorValue"]
        ParsedColors["ParsedColors"]
        SystemTheme["SystemTheme"]
    end
    
    subgraph "ColorValue_Structure" ["ColorValue Interface Structure"]
        cv_name["name: string"]
        cv_lightMode["lightMode: string"]
        cv_darkMode["darkMode: string"]
        cv_line["line?: object"]
    end
    
    subgraph "SystemTheme_Values" ["SystemTheme Enum Values"]
        st_light["LIGHT = 'light'"]
        st_dark["DARK = 'dark'"]
        st_system["SYSTEM = 'system'"]
    end
    
    subgraph "Font_Interface" ["Font Configuration"]
        font_id["id: string"]
        font_family["family: string"]
        font_subsets["subsets: string[]"]
        font_variable["variable: string"]
        font_weight["weight?: string[]"]
        font_styles["styles?: string[]"]
        font_type["type: string"]
    end
    
    ColorValue --> ColorValue_Structure
    SystemTheme --> SystemTheme_Values
    Font --> Font_Interface
```

The asset management system provides interfaces for configuration updates with the `UpdateResult` interface [packages/models/src/assets/index.ts:1-4]() providing operation status tracking. The `ColorUpdate` interface [packages/models/src/assets/index.ts:6-11]() handles theme configuration changes across config and CSS files. 

The color system uses the `ColorValue` interface [packages/models/src/assets/index.ts:31-42]() to manage dual-mode theming with `lightMode` and `darkMode` properties. The `SystemTheme` enum [packages/models/src/assets/index.ts:65-69]() defines the three theme states: `LIGHT`, `DARK`, and `SYSTEM` for automatic theme detection.

Font management is handled through the `Font` interface [packages/models/src/assets/index.ts:55-63]() which includes Google Fonts integration properties like `subsets`, `variable`, and optional `weight` and `styles` arrays.

**Sources:** [packages/models/src/assets/index.ts:1-82]()

## Usage Patterns

### Cross-Package Import Patterns

Applications import from shared packages using scoped package names following these established conventions:

**Element System Imports**
```typescript
// Element data structures from @onlook/models
import { TemplateNode, LayerNode } from '@onlook/models';
import { DynamicType, CoreElementType } from '@onlook/models';
```

**Asset and Theme Imports** 
```typescript
// Asset management interfaces from @onlook/models  
import { ColorValue, SystemTheme, Font } from '@onlook/models';
import { UpdateResult, ColorUpdate, ConfigUpdateResult } from '@onlook/models';
```

**String Utility Imports**
```typescript
// String manipulation from @onlook/utility
import { 
    isEmptyString, 
    isString,
    toNormalCase, 
    capitalizeFirstLetter, 
    generateUniqueName 
} from '@onlook/utility';
```

**Package Import Flow**
```mermaid
graph LR
    subgraph "Applications" ["Application Layer"]
        WebClient["apps/web/client"]
        WebServer["apps/web/server"] 
        Backend["apps/backend"]
    end
    
    subgraph "SharedPackages" ["Shared Package Layer"]
        models_pkg["@onlook/models"]
        utility_pkg["@onlook/utility"]
        constants_pkg["@onlook/constants"]
        ui_pkg["@onlook/ui"]
    end
    
    subgraph "ImportTypes" ["Common Import Categories"]
        ElementTypes["TemplateNode, LayerNode, DynamicType"]
        AssetTypes["ColorValue, SystemTheme, Font"]
        UtilityFns["isEmptyString, toNormalCase, generateUniqueName"]
        Constants["IGNORED_UPLOAD_DIRECTORIES, SandboxTemplates"]
        UIComponents["Button, AlertDialog"]
    end
    
    WebClient --> models_pkg
    WebClient --> utility_pkg
    WebClient --> constants_pkg
    WebClient --> ui_pkg
    
    models_pkg --> ElementTypes
    models_pkg --> AssetTypes
    utility_pkg --> UtilityFns
    constants_pkg --> Constants
    ui_pkg --> UIComponents
```

**Sources:** [packages/models/src/element/templateNode.ts:1-21](), [packages/models/src/element/layers.ts:1-26](), [packages/utility/src/string.ts:1-63](), [packages/models/src/assets/index.ts:65-69]()

### File Processing Integration

The packages work together to handle file operations in project import workflows:

```mermaid
graph LR
    CONSTANTS_PKG["@onlook/constants"]
    UTILITY_PKG["@onlook/utility"] 
    MODELS_PKG["@onlook/models"]
    
    CONSTANTS_PKG --> IGNORED_FILES["IGNORED_UPLOAD_FILES"]
    CONSTANTS_PKG --> BINARY_EXT["BINARY_EXTENSIONS"]
    
    UTILITY_PKG --> isBinaryFile["isBinaryFile()"]
    
    MODELS_PKG --> ProcessedFile["ProcessedFile interface"]
    
    FILE_PROCESSOR["File Processing Logic"]
    
    IGNORED_FILES --> FILE_PROCESSOR
    BINARY_EXT --> FILE_PROCESSOR
    isBinaryFile --> FILE_PROCESSOR
    ProcessedFile --> FILE_PROCESSOR
```

**Sources:** [apps/web/client/src/app/projects/import/local/_components/select-folder.tsx:68-90]()

---

# Page: UI Components & Design System

# UI Components & Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [docs/content/docs/self-hosting/admin-dashboard.mdx](docs/content/docs/self-hosting/admin-dashboard.mdx)
- [docs/content/docs/self-hosting/index.mdx](docs/content/docs/self-hosting/index.mdx)
- [docs/content/docs/self-hosting/meta.json](docs/content/docs/self-hosting/meta.json)
- [packages/ui/src/components/command.tsx](packages/ui/src/components/command.tsx)
- [packages/ui/src/components/form.tsx](packages/ui/src/components/form.tsx)
- [packages/ui/src/components/icons/index.tsx](packages/ui/src/components/icons/index.tsx)
- [packages/ui/src/components/sidebar.tsx](packages/ui/src/components/sidebar.tsx)

</details>



This document describes the `@onlook/ui` shared package, which provides a comprehensive component library and design system used across all Onlook applications. The package implements a Radix UI-based component system with Tailwind CSS styling.

For information about the workspace structure and how this package fits into the monorepo, see [Workspace Structure & Build Scripts](#2.1). For details on how these components are used in the web client, see [Main Editor Workspace](#3.2).

---

## Package Architecture

The `@onlook/ui` package is located at `packages/ui/` and serves as a shared design system for the entire monorepo. It provides reusable UI components built on top of Radix UI primitives with Tailwind CSS for styling.

```mermaid
graph TB
    UI_PKG["@onlook/ui Package<br/>packages/ui/"]
    
    subgraph "Component Categories"
        ICONS["Icon System<br/>components/icons/"]
        FORMS["Form Components<br/>components/form.tsx"]
        LAYOUT["Layout Components<br/>sidebar.tsx, dialog.tsx"]
        INPUT["Input Components<br/>button.tsx, input.tsx"]
        OVERLAY["Overlay Components<br/>command.tsx, tooltip.tsx"]
    end
    
    subgraph "Dependencies"
        RADIX["Radix UI Primitives<br/>@radix-ui/react-*"]
        LUCIDE["Lucide Icons<br/>lucide-react"]
        RHF["React Hook Form<br/>react-hook-form"]
        CMDK["Command Palette<br/>cmdk"]
        CVA["Class Variance Authority<br/>cva"]
    end
    
    subgraph "Utilities"
        CN_UTIL["cn() Function<br/>utils/index.ts"]
        HOOKS["Custom Hooks<br/>hooks/use-mobile.ts"]
    end
    
    UI_PKG --> ICONS
    UI_PKG --> FORMS
    UI_PKG --> LAYOUT
    UI_PKG --> INPUT
    UI_PKG --> OVERLAY
    
    ICONS --> RADIX
    ICONS --> LUCIDE
    FORMS --> RHF
    LAYOUT --> RADIX
    INPUT --> RADIX
    OVERLAY --> CMDK
    OVERLAY --> RADIX
    
    FORMS --> CVA
    LAYOUT --> CVA
    
    ICONS --> CN_UTIL
    FORMS --> CN_UTIL
    LAYOUT --> CN_UTIL
    INPUT --> CN_UTIL
    OVERLAY --> CN_UTIL
    
    LAYOUT --> HOOKS
```

**Sources**: [packages/ui/src/components/icons/index.tsx:1-200](), [packages/ui/src/components/form.tsx:1-17](), [packages/ui/src/components/sidebar.tsx:1-16](), [packages/ui/src/components/command.tsx:1-14]()

---

## Core Design System Principles

The design system follows these architectural principles:

| Principle | Implementation | Purpose |
|-----------|----------------|---------|
| **Composition** | Built on Radix UI primitives with compound components | Provides accessible, unstyled base components that can be customized |
| **Type Safety** | Full TypeScript support with `ComponentProps` types | Ensures type-safe component usage across the codebase |
| **Styling** | Tailwind CSS utility classes with `cn()` helper | Enables consistent, maintainable styling with class composition |
| **Variants** | `class-variance-authority` (CVA) for variant management | Supports multiple visual variants (sizes, states) with type safety |
| **Accessibility** | Radix UI primitives provide ARIA attributes and keyboard navigation | Meets WCAG accessibility standards out of the box |
| **Dark Mode** | Tailwind CSS dark mode classes | Supports light/dark theme switching |

**Sources**: [packages/ui/src/components/sidebar.tsx:1-16](), [packages/ui/src/components/form.tsx:1-14]()

---

## Icon System

The icon system provides a comprehensive collection of SVG icons used throughout Onlook. Icons are implemented as React components with consistent styling and customization options.

### Icon Component Structure

```mermaid
graph LR
    ICONS_EXPORT["Icons Object<br/>packages/ui/src/components/icons/index.tsx"]
    
    subgraph "Icon Categories"
        BRAND["Brand Icons<br/>OnlookLogo, OnlookIcon, OnlookTextLogo"]
        SOCIAL["Social Icons<br/>GoogleLogo, DiscordLogo, SocialLinkedIn"]
        EDITOR["Editor Icons<br/>ZedLogo, VSCodeLogo, CursorLogo, WindsurfLogo"]
        RADIX_ICONS["Radix Icons<br/>~100+ icons from @radix-ui/react-icons"]
        LUCIDE_ICONS["Lucide Icons<br/>CreditCardIcon, ListCheckIcon, SquareCheckIcon"]
    end
    
    ICONS_EXPORT --> BRAND
    ICONS_EXPORT --> SOCIAL
    ICONS_EXPORT --> EDITOR
    ICONS_EXPORT --> RADIX_ICONS
    ICONS_EXPORT --> LUCIDE_ICONS
```

### Icon Component Pattern

All icons follow a consistent interface defined by the `IconProps` type:

```typescript
export interface IconProps {
    className?: string;
    [key: string]: any;
}
```

Icons are exported as properties of the `Icons` object, allowing for organized imports:

```typescript
import { Icons } from '@onlook/ui/icons';

// Usage
<Icons.OnlookLogo className="w-6 h-6" />
<Icons.GitHubLogoIcon className="text-foreground" />
```

### Brand Icon Implementation

The Onlook brand icons are implemented as custom SVG components. Key examples include:

- **`Icons.OnlookLogo`** - Full color logo with mask and gradients [packages/ui/src/components/icons/index.tsx:139-201]()
- **`Icons.OnlookIcon`** - Simplified icon version [packages/ui/src/components/icons/index.tsx:203-253]()
- **`Icons.OnlookTextLogo`** - Text wordmark with stroke styling [packages/ui/src/components/icons/index.tsx:255-314]()

Each brand icon supports:
- Custom `className` prop for styling
- Automatic dark mode inversion via `dark:invert` class
- SVG viewport and dimensions

### Radix UI Icons Integration

The package re-exports over 100 icons from `@radix-ui/react-icons`:

[packages/ui/src/components/icons/index.tsx:1-116]()

These include common UI icons like `CheckIcon`, `Cross1Icon`, `ChevronDownIcon`, `MagnifyingGlassIcon`, etc.

**Sources**: [packages/ui/src/components/icons/index.tsx:1-700](), [README.md:172-178]()

---

## Form Components

The form system integrates `react-hook-form` with Radix UI components to provide type-safe, accessible form handling.

```mermaid
graph TB
    FORM_PROVIDER["Form<br/>(FormProvider from react-hook-form)"]
    
    subgraph "Form Context Hierarchy"
        FORM_FIELD["FormField<br/>Controller wrapper"]
        FORM_ITEM["FormItem<br/>Grid container with ID context"]
        FORM_LABEL["FormLabel<br/>Label with error state"]
        FORM_CONTROL["FormControl<br/>Slot for input component"]
        FORM_DESC["FormDescription<br/>Helper text"]
        FORM_MSG["FormMessage<br/>Error message display"]
    end
    
    subgraph "React Hook Form Integration"
        CONTROLLER["Controller<br/>from react-hook-form"]
        USE_FORM_CONTEXT["useFormContext<br/>Access form state"]
        USE_FORM_STATE["useFormState<br/>Field state tracking"]
    end
    
    FORM_PROVIDER --> FORM_FIELD
    FORM_FIELD --> FORM_ITEM
    FORM_ITEM --> FORM_LABEL
    FORM_ITEM --> FORM_CONTROL
    FORM_ITEM --> FORM_DESC
    FORM_ITEM --> FORM_MSG
    
    FORM_FIELD --> CONTROLLER
    FORM_LABEL --> USE_FORM_CONTEXT
    FORM_CONTROL --> USE_FORM_CONTEXT
    FORM_MSG --> USE_FORM_STATE
```

### Form Component API

The form system provides these key components:

| Component | Purpose | Key Props |
|-----------|---------|-----------|
| `Form` | Root provider (alias for `FormProvider`) | Standard form provider props |
| `FormField` | Wraps a form field with controller | `name`, `control`, `render` |
| `FormItem` | Container for field + label + control | Provides unique ID context |
| `FormLabel` | Label with error styling | Auto-connected to field via ID |
| `FormControl` | Wrapper for input component | Uses `Slot` for composition |
| `FormDescription` | Helper text below input | Linked via `aria-describedby` |
| `FormMessage` | Error message display | Auto-shows validation errors |

### useFormField Hook

Custom hook that provides access to field state within form components:

[packages/ui/src/components/form.tsx:41-62]()

Returns:
- `id` - Unique field ID
- `name` - Field name from context
- `formItemId`, `formDescriptionId`, `formMessageId` - Accessibility IDs
- Field state from `getFieldState()` (errors, touched, etc.)

### Form Usage Pattern

```typescript
<Form {...formMethods}>
  <FormField
    control={formMethods.control}
    name="email"
    render={({ field }) => (
      <FormItem>
        <FormLabel>Email</FormLabel>
        <FormControl>
          <Input {...field} />
        </FormControl>
        <FormDescription>Your account email</FormDescription>
        <FormMessage />
      </FormItem>
    )}
  />
</Form>
```

**Sources**: [packages/ui/src/components/form.tsx:1-153]()

---

## Command Palette System

The command palette is built on `cmdk` library and provides keyboard-driven command execution UI.

```mermaid
graph TB
    CMD_DIALOG["CommandDialog<br/>Dialog wrapper"]
    CMD["Command<br/>Root cmdk component"]
    
    subgraph "Command Structure"
        CMD_INPUT["CommandInput<br/>Search input with icon"]
        CMD_LIST["CommandList<br/>Scrollable results"]
        CMD_EMPTY["CommandEmpty<br/>No results state"]
        CMD_GROUP["CommandGroup<br/>Grouped items"]
        CMD_ITEM["CommandItem<br/>Individual command"]
        CMD_SEP["CommandSeparator<br/>Visual divider"]
        CMD_SHORT["CommandShortcut<br/>Keyboard hint"]
    end
    
    subgraph "External Dependencies"
        CMDK_LIB["cmdk library<br/>CommandPrimitive"]
        DIALOG["Dialog Component<br/>from radix-ui"]
        SEARCH_ICON["SearchIcon<br/>from lucide-react"]
    end
    
    CMD_DIALOG --> DIALOG
    CMD_DIALOG --> CMD
    
    CMD --> CMD_INPUT
    CMD --> CMD_LIST
    
    CMD_LIST --> CMD_EMPTY
    CMD_LIST --> CMD_GROUP
    
    CMD_GROUP --> CMD_ITEM
    CMD_GROUP --> CMD_SEP
    
    CMD_ITEM --> CMD_SHORT
    
    CMD --> CMDK_LIB
    CMD_INPUT --> SEARCH_ICON
```

### Command Component Hierarchy

**`CommandDialog`** - Top-level modal wrapper [packages/ui/src/components/command.tsx:29-51]()
- Wraps `Dialog` from Radix UI
- Accepts `title` and `description` props for accessibility
- Uses screen reader-only header

**`Command`** - Root command palette container [packages/ui/src/components/command.tsx:16-27]()
- Renders `CommandPrimitive` from `cmdk`
- Applies popover background and foreground colors
- Full height/width flex column layout

**`CommandInput`** - Search input field [packages/ui/src/components/command.tsx:53-73]()
- Includes search icon from Lucide
- Border bottom separator
- Placeholder text styling with `text-muted-foreground`

**`CommandList`** - Scrollable results container [packages/ui/src/components/command.tsx:75-83]()
- Max height of 300px with overflow scroll
- Scroll padding for smooth navigation

**`CommandGroup`** - Grouped items section [packages/ui/src/components/command.tsx:95-109]()
- Styled group heading with muted foreground
- Padding and text sizing for hierarchy

**`CommandItem`** - Individual selectable command [packages/ui/src/components/command.tsx:124-135]()
- Hover and selection states with `data-[selected=true]`
- Accent background on selection
- Disabled state support
- Icon sizing with `[&_svg]:size-4`

**`CommandShortcut`** - Keyboard hint display [packages/ui/src/components/command.tsx:137-145]()
- Right-aligned muted text
- Letter-spaced for readability

**Sources**: [packages/ui/src/components/command.tsx:1-158]()

---

## Sidebar System

The sidebar system provides a comprehensive, collapsible sidebar component with mobile responsiveness and state management.

### Sidebar Architecture

```mermaid
graph TB
    PROVIDER["SidebarProvider<br/>Context + state management"]
    
    subgraph "Sidebar Context"
        STATE["state: 'expanded' | 'collapsed'"]
        OPEN["open: boolean"]
        MOBILE["isMobile: boolean"]
        TOGGLE["toggleSidebar()"]
    end
    
    subgraph "Main Components"
        SIDEBAR["Sidebar<br/>Main container"]
        TRIGGER["SidebarTrigger<br/>Toggle button"]
        RAIL["SidebarRail<br/>Resize handle"]
        INSET["SidebarInset<br/>Main content area"]
    end
    
    subgraph "Sidebar Sections"
        HEADER["SidebarHeader<br/>Top section"]
        CONTENT["SidebarContent<br/>Scrollable middle"]
        FOOTER["SidebarFooter<br/>Bottom section"]
    end
    
    subgraph "Menu Components"
        MENU["SidebarMenu<br/>ul list"]
        MENU_ITEM["SidebarMenuItem<br/>li wrapper"]
        MENU_BTN["SidebarMenuButton<br/>Clickable item"]
        MENU_ACTION["SidebarMenuAction<br/>Secondary action"]
        MENU_BADGE["SidebarMenuBadge<br/>Counter/indicator"]
        MENU_SUB["SidebarMenuSub<br/>Nested menu"]
    end
    
    PROVIDER --> STATE
    PROVIDER --> OPEN
    PROVIDER --> MOBILE
    PROVIDER --> TOGGLE
    
    PROVIDER --> SIDEBAR
    PROVIDER --> TRIGGER
    
    SIDEBAR --> HEADER
    SIDEBAR --> CONTENT
    SIDEBAR --> FOOTER
    SIDEBAR --> RAIL
    
    CONTENT --> MENU
    MENU --> MENU_ITEM
    MENU_ITEM --> MENU_BTN
    MENU_ITEM --> MENU_ACTION
    MENU_ITEM --> MENU_BADGE
    MENU --> MENU_SUB
    
    TRIGGER --> TOGGLE
```

### Sidebar Configuration

The sidebar system uses CSS custom properties for responsive sizing:

| CSS Variable | Value | Purpose |
|--------------|-------|---------|
| `--sidebar-width` | `16rem` | Desktop expanded width |
| `--sidebar-width-mobile` | `18rem` | Mobile sidebar width |
| `--sidebar-width-icon` | `3rem` | Icon-only collapsed width |

**Keyboard Shortcut**: `Cmd/Ctrl + B` toggles the sidebar [packages/ui/src/components/sidebar.tsx:22-22]()

**Cookie Persistence**: Sidebar state is persisted to a cookie with 7-day expiration [packages/ui/src/components/sidebar.tsx:17-18]()

### SidebarProvider Component

The provider manages sidebar state and context:

[packages/ui/src/components/sidebar.tsx:45-138]()

**State Management**:
- `open` / `setOpen` - Controlled or uncontrolled open state
- `openMobile` / `setOpenMobile` - Separate mobile state
- `isMobile` - Responsive breakpoint detection via `useIsMobile` hook
- `toggleSidebar` - Toggle function that respects mobile vs. desktop

**Context API**:
```typescript
type SidebarContextProps = {
    state: 'expanded' | 'collapsed';
    open: boolean;
    setOpen: (open: boolean) => void;
    openMobile: boolean;
    setOpenMobile: (open: boolean) => void;
    isMobile: boolean;
    toggleSidebar: () => void;
};
```

### Sidebar Variants

The `Sidebar` component supports three variants:

| Variant | Description | Use Case |
|---------|-------------|----------|
| `sidebar` | Standard fixed sidebar | Default layout |
| `floating` | Floating with border and shadow | Modern app layouts |
| `inset` | Inset with padding | Dashboard-style UIs |

**Collapsible Modes**:
- `offcanvas` - Slides completely off-screen when collapsed
- `icon` - Collapses to icon-only width
- `none` - Always visible, cannot collapse

### Mobile Behavior

On mobile devices (detected via `useIsMobile` hook), the sidebar renders as a sheet overlay:

[packages/ui/src/components/sidebar.tsx:169-192]()

Uses `Sheet` and `SheetContent` from Radix UI for mobile drawer functionality.

### SidebarMenuButton Variants

Menu buttons support visual variants using CVA:

[packages/ui/src/components/sidebar.tsx:449-469]()

**Variants**:
- `default` - Standard hover accent
- `outline` - Border outline with shadow

**Sizes**:
- `sm` - 7px height, xs text
- `default` - 8px height, sm text
- `lg` - 12px height with special collapsed handling

**Tooltip Support**:
Menu buttons can display tooltips when collapsed:

[packages/ui/src/components/sidebar.tsx:471-519]()

Tooltips automatically hide when sidebar is expanded or on mobile.

### SidebarMenu Structure

Complete menu hierarchy:

```mermaid
graph LR
    MENU["SidebarMenu<br/>(ul)"]
    ITEM["SidebarMenuItem<br/>(li)"]
    BTN["SidebarMenuButton<br/>(button)"]
    ACTION["SidebarMenuAction<br/>(button)"]
    BADGE["SidebarMenuBadge<br/>(div)"]
    SUB_MENU["SidebarMenuSub<br/>(ul)"]
    SUB_ITEM["SidebarMenuSubItem<br/>(li)"]
    SUB_BTN["SidebarMenuSubButton<br/>(a)"]
    
    MENU --> ITEM
    ITEM --> BTN
    ITEM --> ACTION
    ITEM --> BADGE
    MENU --> SUB_MENU
    SUB_MENU --> SUB_ITEM
    SUB_ITEM --> SUB_BTN
```

**SidebarMenuAction** - Secondary action button [packages/ui/src/components/sidebar.tsx:521-551]()
- Positioned absolutely on right side
- Optional `showOnHover` prop for progressive disclosure
- Increased hit area on mobile with `after:` pseudo-element

**SidebarMenuBadge** - Counter/indicator [packages/ui/src/components/sidebar.tsx:553-570]()
- Absolute positioned on right
- Min width 5px, height 5px
- Tabular numbers for consistent width

**SidebarMenuSub** - Nested submenu [packages/ui/src/components/sidebar.tsx:607-620]()
- Left border with indent
- Hidden when sidebar is collapsed
- Flex column with gap

**Sources**: [packages/ui/src/components/sidebar.tsx:1-691]()

---

## Component Patterns

### Data Slot Pattern

All components use a consistent `data-slot` attribute for styling and testing:

```typescript
<div data-slot="sidebar-header" className={...} />
<Button data-slot="sidebar-trigger" variant="ghost" />
```

This pattern enables:
- Precise CSS selectors without relying on class names
- Easy component identification in tests
- Style isolation and override patterns

### Compound Component Pattern

Complex components like `Sidebar` and `Command` use compound components for composition:

```typescript
<Sidebar>
  <SidebarHeader>...</SidebarHeader>
  <SidebarContent>
    <SidebarMenu>
      <SidebarMenuItem>
        <SidebarMenuButton>...</SidebarMenuButton>
      </SidebarMenuItem>
    </SidebarMenu>
  </SidebarContent>
  <SidebarFooter>...</SidebarFooter>
</Sidebar>
```

Benefits:
- Clear component hierarchy
- Flexible composition
- Type-safe props per component
- Shared context via React Context

### Polymorphic Component Pattern

Many components support the `asChild` prop for polymorphic rendering:

```typescript
<SidebarMenuButton asChild>
  <Link href="/dashboard">Dashboard</Link>
</SidebarMenuButton>
```

Implemented using Radix UI's `Slot` component:

```typescript
const Comp = asChild ? Slot : 'button';
return <Comp {...props} />;
```

Allows replacing the rendered element while preserving styles and behavior.

**Sources**: [packages/ui/src/components/sidebar.tsx:371-414](), [packages/ui/src/components/form.tsx:94-108]()

---

## Styling Approach

### cn() Utility Function

The `cn()` utility combines Tailwind CSS classes with support for conditional and conflicting classes:

```typescript
import { cn } from '../utils';

className={cn(
  'base-class',
  condition && 'conditional-class',
  className // Allow override
)}
```

This utility likely uses `clsx` or `tailwind-merge` to:
- Handle conditional classes
- Merge conflicting Tailwind utilities (e.g., last `p-4` wins over earlier padding)
- Remove undefined/null values

### Tailwind CSS Conventions

Components follow these Tailwind patterns:

**Color Scheme Variables**:
- `bg-background` - Base background color
- `text-foreground` - Base text color
- `bg-sidebar` / `text-sidebar-foreground` - Sidebar-specific colors
- `bg-accent` / `text-accent-foreground` - Hover/active states
- `text-muted-foreground` - Secondary text
- `border-sidebar-border` - Border colors

**Responsive Design**:
- Mobile-first approach with `md:` breakpoints
- `isMobile` hook from [packages/ui/src/components/sidebar.tsx:8-8]()
- Conditional rendering for mobile vs. desktop

**Dark Mode**:
- Automatic dark mode via Tailwind's `dark:` variant
- Examples: `dark:invert` for logos [packages/ui/src/components/icons/index.tsx:262-262]()

**Data Attributes for State**:
```typescript
data-state={state}
data-collapsible={collapsible}
data-active={isActive}
```

Enables powerful CSS selectors:
```css
.group-data-[collapsible=icon]:w-(--sidebar-width-icon)
.data-[active=true]:bg-sidebar-accent
```

### Class Variance Authority (CVA)

Complex components use CVA for variant management:

[packages/ui/src/components/sidebar.tsx:449-469]()

Provides:
- Type-safe variant props
- Compound variants for combinations
- Default variants
- Runtime class string generation

**Sources**: [packages/ui/src/components/sidebar.tsx:1-16](), [packages/ui/src/components/icons/index.tsx:125-125](), [packages/ui/src/components/form.tsx:14-14]()

---

## Integration with Applications

The `@onlook/ui` package is consumed by:

- **Web Client** (`apps/web-client`) - Main editor interface [README.md:174-178]()
- **Documentation Site** (`apps/docs`) - Documentation components
- **Admin Dashboard** (`apps/admin`) - Management interface [docs/content/docs/self-hosting/admin-dashboard.mdx:1-24]()

All applications share the same design system, ensuring:
- Visual consistency across products
- Centralized component maintenance
- Type-safe component usage
- Reusable accessibility patterns

Components are imported as:

```typescript
import { Button } from '@onlook/ui/button';
import { Icons } from '@onlook/ui/icons';
import { Sidebar, SidebarProvider } from '@onlook/ui/sidebar';
```

**Sources**: [README.md:172-196](), [docs/content/docs/self-hosting/index.mdx:1-57]()

---

# Page: Web Client Application

# Web Client Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx)
- [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx)
- [apps/web/client/src/app/project/[id]/_components/main.tsx](apps/web/client/src/app/project/[id]/_components/main.tsx)
- [apps/web/client/src/app/projects/page.tsx](apps/web/client/src/app/projects/page.tsx)
- [apps/web/client/src/components/store/editor/sandbox/session.ts](apps/web/client/src/components/store/editor/sandbox/session.ts)
- [apps/web/client/src/components/store/editor/sandbox/terminal.ts](apps/web/client/src/components/store/editor/sandbox/terminal.ts)
- [apps/web/client/src/components/ui/avatar-dropdown/index.tsx](apps/web/client/src/components/ui/avatar-dropdown/index.tsx)
- [apps/web/client/src/components/ui/settings-modal/with-project.tsx](apps/web/client/src/components/ui/settings-modal/with-project.tsx)

</details>



## Purpose and Scope

This document provides an overview of the Onlook web client application, a Next.js-based browser application that serves as the primary interface for the Onlook visual code editor. This page covers the application structure, routing architecture, technology stack, and high-level organization of the codebase.

For detailed information about specific subsystems:
- Project selection and creation flows: see [Project Selection & Creation](#3.1)
- Main editor workspace and panels: see [Main Editor Workspace](#3.2)
- Canvas rendering and iframe integration: see [Canvas & Frame System](#3.3)
- User interaction handling: see [Gesture & Interaction Handling](#3.4)
- Core editor engine and state management: see [EditorEngine Architecture](#4)

## Application Overview

The web client is a Next.js 16 application located in the monorepo at `apps/web/client` with package name `@onlook/web-client`. It provides a browser-based visual development environment for editing React applications with real-time code synchronization.

**Key Characteristics:**
- **Framework**: Next.js 16.0.7 with App Router
- **Rendering**: Client-side rendered (CSR) with some server components
- **Runtime**: React 19.2.0
- **State Management**: MobX with `mobx-react-lite`
- **Styling**: Tailwind CSS 4.0.15
- **Build Tool**: Turbopack (via `next dev --turbo`)

Sources: [apps/web/client/package.json:1-157]()

## Application Structure

```mermaid
graph TB
    subgraph "apps/web/client"
        ROOT[Root Directory]
        SRC[src/]
        APP[src/app/]
        COMPONENTS[src/components/]
        UTILS[src/utils/]
        TRPC[src/trpc/]
        
        ROOT --> SRC
        SRC --> APP
        SRC --> COMPONENTS
        SRC --> UTILS
        SRC --> TRPC
        
        subgraph "App Router Routes"
            APP --> LANDING["(landing)/page.tsx"]
            APP --> AUTH["(auth)/"]
            APP --> PROJECTS["projects/page.tsx"]
            APP --> PROJECT["project/[id]/"]
            APP --> API["api/"]
        end
        
        subgraph "Core Components"
            COMPONENTS --> STORE["store/"]
            COMPONENTS --> UI["ui/"]
            STORE --> EDITOR["editor/"]
            STORE --> STATE["state.ts"]
        end
        
        subgraph "Utilities"
            UTILS --> SUPABASE["supabase/"]
            UTILS --> TELEMETRY["telemetry.ts"]
            UTILS --> CONSTANTS["constants.ts"]
        end
        
        subgraph "API Integration"
            TRPC --> CLIENT["client.ts"]
            TRPC --> REACT["react.tsx"]
            TRPC --> SERVER["server.ts"]
        end
    end
```

**Directory Structure:**

| Directory | Purpose |
|-----------|---------|
| `src/app/` | Next.js App Router pages and routes |
| `src/components/` | React components, stores, and UI library |
| `src/utils/` | Utility functions, Supabase client, telemetry |
| `src/trpc/` | tRPC client/server setup for type-safe API calls |
| `src/env.ts` | Environment variable validation (T3 stack pattern) |
| `public/` | Static assets |

Sources: [apps/web/client/package.json:1-157](), [apps/web/client/src/app/project/[id]/_components/main.tsx:1-135]()

## Routing Architecture

The application uses Next.js 14+ App Router with the following primary routes:

```mermaid
graph LR
    ROOT["/"] --> LANDING["Landing Page"]
    ROOT --> AUTH["/auth/*"]
    ROOT --> PROJECTS["/projects"]
    ROOT --> PROJECT["/project/[id]"]
    ROOT --> API["/api/*"]
    
    AUTH --> LOGIN["/login"]
    AUTH --> SIGNUP["/signup"]
    AUTH --> CALLBACK["/callback"]
    
    PROJECTS --> SELECT["Project Selection UI"]
    PROJECT --> EDITOR["Main Editor Workspace"]
    
    API --> CHAT["/api/chat"]
    API --> TRPC["/api/trpc/[trpc]"]
```

**Route Mapping:**

| Route Pattern | Component/Handler | Purpose |
|--------------|-------------------|---------|
| `/` | Landing page | Marketing and authentication entry |
| `/auth/login` | Login page | User authentication |
| `/auth/signup` | Signup page | User registration |
| `/auth/callback` | Auth callback | OAuth/Supabase callback handler |
| `/projects` | `projects/page.tsx` | Project listing and selection |
| `/projects/import/*` | Import wizard | Project import flow |
| `/project/[id]` | `project/[id]/page.tsx` | Main editor interface |
| `/api/chat` | Chat API route | AI chat endpoint (streaming) |
| `/api/trpc/[trpc]` | tRPC handler | Type-safe API endpoints |

Sources: [apps/web/client/src/app/projects/page.tsx:1-25](), [apps/web/client/src/app/project/[id]/_components/main.tsx:1-135]()

## Main Application Flow

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant Landing as "/ (Landing)"
    participant Auth as "/auth/*"
    participant Projects as "/projects"
    participant Editor as "/project/[id]"
    participant Supabase
    
    User->>Browser: Navigate to app
    Browser->>Landing: Load landing page
    Landing->>Auth: Redirect if not authenticated
    Auth->>Supabase: Authenticate user
    Supabase-->>Auth: Return session
    Auth->>Projects: Redirect to projects
    Projects->>Projects: Render project list
    User->>Projects: Select/create project
    Projects->>Editor: Navigate to /project/[id]
    Editor->>Editor: Initialize EditorEngine
    Editor->>Editor: Load sandbox session
    Editor->>User: Render editor workspace
```

**Application Entry Points:**

1. **Landing Page (`/`)**: Initial entry point with authentication check
2. **Project Selection (`/projects`)**: Lists available projects and provides import options
3. **Main Editor (`/project/[id]`)**: Core editing workspace with canvas, panels, and tools
4. **API Routes (`/api/*`)**: Server-side endpoints for chat, tRPC, and data operations

Sources: [apps/web/client/src/app/projects/page.tsx:1-25](), [apps/web/client/src/app/project/[id]/_components/main.tsx:1-135]()

## Main Editor Component Structure

```mermaid
graph TB
    Main["Main Component<br/>(Main.tsx)"]
    
    Main --> Canvas["Canvas<br/>Frame Container"]
    Main --> TopBar["TopBar<br/>Branch/Actions"]
    Main --> LeftPanel["LeftPanel<br/>Layers/Code"]
    Main --> RightPanel["RightPanel<br/>Properties/Chat"]
    Main --> BottomBar["BottomBar<br/>Terminal/Errors"]
    Main --> EditorBar["EditorBar<br/>Tools/Modes"]
    Main --> Modals["Modals<br/>Settings/Subscription"]
    
    Main -.uses.-> EditorEngine["EditorEngine<br/>MobX Store"]
    Main -.uses.-> StateManager["StateManager<br/>UI State"]
    Main -.uses.-> HooksStart["useStartProject<br/>Initialization"]
    Main -.uses.-> HooksPanels["usePanelMeasurements<br/>Layout"]
    
    Canvas --> FrameView["FrameView<br/>iframe + Penpal"]
    LeftPanel --> LayersTab["Layers Tree"]
    LeftPanel --> CodeTab["Code Editor"]
    RightPanel --> PropsTab["Properties Panel"]
    RightPanel --> ChatTab["AI Chat"]
    BottomBar --> Terminal["Terminal Area"]
    BottomBar --> ErrorList["Error List"]
```

The `Main` component in [apps/web/client/src/app/project/[id]/_components/main.tsx:24-134]() serves as the root of the editor workspace. It:

1. **Initializes Project**: Uses `useStartProject()` hook to load project and sandbox
2. **Renders Layout**: Positions panels, canvas, and UI elements
3. **Manages State**: Observes `EditorEngine` and `StateManager` via MobX
4. **Handles Loading**: Shows loading/error states during initialization
5. **Provides Context**: Wraps child components in `TooltipProvider`

Sources: [apps/web/client/src/app/project/[id]/_components/main.tsx:1-135]()

## Technology Stack

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `next` | 16.0.7 | Application framework |
| `react` | 19.2.0 | UI library |
| `mobx-react-lite` | 4.1.0 | State management |
| `@trpc/client` | 11.0.0 | Type-safe API client |
| `@supabase/ssr` | 0.6.1 | Authentication and database |
| `penpal` | 7.0.4 | iframe communication |
| `@xterm/xterm` | 5.5.0 | Terminal emulator |

### Monorepo Packages

The web client depends on several internal packages:

- `@onlook/code-provider`: Sandbox provider abstraction (CodeSandbox, Freestyle)
- `@onlook/models`: Shared TypeScript models and types
- `@onlook/ui`: Shared UI component library (Radix + Tailwind)
- `@onlook/parser`: Code parsing utilities (Babel-based)
- `@onlook/penpal`: Penpal type definitions
- `@onlook/db`: Database schema and queries (Drizzle ORM)
- `@onlook/utility`: Shared utility functions

Sources: [apps/web/client/package.json:34-117]()

## Build and Development

### NPM Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `next dev --turbo` | Start development server with Turbopack |
| `build` | `next build` | Production build |
| `start` | `next start` | Start production server |
| `preview` | Build + start | Preview production build locally |
| `lint` | `eslint . --max-warnings 0` | Run ESLint with zero warnings policy |
| `typecheck` | `tsc --noEmit` | TypeScript type checking |
| `build:standalone` | Build standalone | Build for self-hosting (Docker) |

### Configuration Files

**next.config.ts**
```typescript
// apps/web/client/next.config.ts
const nextConfig: NextConfig = {
    devIndicators: false,
    ...(process.env.STANDALONE_BUILD === 'true' && { output: 'standalone' }),
    eslint: {
        ignoreDuringBuilds: true,
    },
};
```

Key configuration:
- **Output Mode**: Supports `standalone` build for self-hosting
- **Dev Indicators**: Disabled for cleaner UI
- **ESLint**: Skipped during build (handled separately in CI)
- **File Tracing**: Configured for monorepo structure

Sources: [apps/web/client/next.config.ts:1-29](), [apps/web/client/package.json:18-32]()

## State Management Architecture

```mermaid
graph TB
    subgraph "MobX Store Hierarchy"
        EditorEngine["EditorEngine<br/>(Central Store)"]
        StateManager["StateManager<br/>(UI State)"]
        
        EditorEngine --> Sandbox["SandboxManager<br/>(Code Execution)"]
        EditorEngine --> Elements["ElementsManager<br/>(Selection/DOM)"]
        EditorEngine --> Branches["BranchesManager<br/>(Multi-Branch)"]
        EditorEngine --> Pages["PagesManager<br/>(Routes)"]
        EditorEngine --> Frames["FramesManager<br/>(Canvas Views)"]
        EditorEngine --> Actions["ActionManager<br/>(Undo/Redo)"]
        EditorEngine --> Chat["ChatManager<br/>(AI Integration)"]
        
        StateManager --> EditorMode["editorMode"]
        StateManager --> InsertMode["insertMode"]
        StateManager --> UIFlags["UI Flags<br/>(Modals, Panels)"]
    end
    
    subgraph "React Components"
        Main["Main Component"]
        Canvas["Canvas"]
        Panels["Panels"]
        
        Main --> EditorEngine
        Main --> StateManager
        Canvas --> EditorEngine
        Panels --> StateManager
    end
```

The web client uses **MobX** for reactive state management with two primary stores:

1. **EditorEngine** (`components/store/editor/engine.ts`): Core editor state including sandbox, elements, branches, frames, and actions. See [EditorEngine Architecture](#4) for details.

2. **StateManager** (`components/store/state.ts`): UI state including editor modes, insert modes, and modal visibility flags.

Components use `useEditorEngine()` and `useStateManager()` hooks to access stores, wrapped with `observer()` from `mobx-react-lite` for automatic re-rendering.

Sources: [apps/web/client/src/app/project/[id]/_components/main.tsx:24-134](), [apps/web/client/package.json:87]()

## Session and Provider Integration

```mermaid
graph LR
    WebClient["Web Client<br/>Browser"]
    
    WebClient --> Supabase["Supabase<br/>Auth + DB"]
    WebClient --> tRPC["tRPC API<br/>/api/trpc/*"]
    WebClient --> ChatAPI["Chat API<br/>/api/chat"]
    WebClient --> Provider["Code Provider<br/>(CodeSandbox/Freestyle)"]
    
    tRPC --> Supabase
    ChatAPI --> OpenRouter["OpenRouter<br/>LLM Gateway"]
    
    WebClient --> SessionMgr["SessionManager"]
    SessionMgr --> Provider
    SessionMgr --> Terminal["Terminal Sessions<br/>(xterm.js)"]
```

The web client integrates with external services through:

1. **Authentication**: Supabase SSR for JWT-based sessions
2. **Database**: Supabase PostgreSQL via tRPC
3. **Code Execution**: CodeSandbox/Freestyle sandboxes via `SessionManager`
4. **AI Chat**: OpenRouter LLM API via streaming `/api/chat` endpoint
5. **Terminal**: xterm.js terminals connected to sandbox sessions

Sources: [apps/web/client/src/components/store/editor/sandbox/session.ts:1-248](), [apps/web/client/package.json:61-66]()

## Middleware and Request Handling

The application uses Next.js middleware for session management:

**Middleware Configuration** ([apps/web/client/src/proxy.ts:1-21]()):
- **Session Updates**: Automatically refreshes Supabase sessions on each request
- **Protected Routes**: All routes except static assets, images, and favicon
- **Pattern Matching**: Configured to skip `_next/static`, `_next/image`, and common asset extensions

Sources: [apps/web/client/src/proxy.ts:1-21]()

## Error Handling and Not Found

The application provides custom error pages:

**404 Not Found** ([apps/web/client/src/app/not-found.tsx:1-31]()):
- Custom-styled 404 page with branding
- "Back to home" navigation button
- Clear error messaging for missing routes

Sources: [apps/web/client/src/app/not-found.tsx:1-31]()

## Environment Configuration

The web client uses T3 stack's `@t3-oss/env-nextjs` for type-safe environment variable validation. Environment variables are defined and validated in `src/env.ts`, ensuring required configuration is present at build time.

Sources: [apps/web/client/package.json:62](), [apps/web/client/next.config.ts:8]()

---

# Page: Landing Pages & Marketing

# Landing Pages & Marketing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/app/_components/hero/ai-features-hero.tsx](apps/web/client/src/app/_components/hero/ai-features-hero.tsx)
- [apps/web/client/src/app/_components/hero/builder-features-hero.tsx](apps/web/client/src/app/_components/hero/builder-features-hero.tsx)
- [apps/web/client/src/app/_components/hero/features-hero.tsx](apps/web/client/src/app/_components/hero/features-hero.tsx)
- [apps/web/client/src/app/_components/hero/index.tsx](apps/web/client/src/app/_components/hero/index.tsx)
- [apps/web/client/src/app/_components/hero/unicorn-background.tsx](apps/web/client/src/app/_components/hero/unicorn-background.tsx)
- [apps/web/client/src/app/_components/landing-page/benefits-section.tsx](apps/web/client/src/app/_components/landing-page/benefits-section.tsx)
- [apps/web/client/src/app/_components/landing-page/cta-section.tsx](apps/web/client/src/app/_components/landing-page/cta-section.tsx)
- [apps/web/client/src/app/_components/landing-page/faq-dropdown.tsx](apps/web/client/src/app/_components/landing-page/faq-dropdown.tsx)
- [apps/web/client/src/app/_components/landing-page/faq-section.tsx](apps/web/client/src/app/_components/landing-page/faq-section.tsx)
- [apps/web/client/src/app/_components/landing-page/feature-blocks/ai-chat-preview-block.tsx](apps/web/client/src/app/_components/landing-page/feature-blocks/ai-chat-preview-block.tsx)
- [apps/web/client/src/app/_components/landing-page/feature-blocks/direct-editing.tsx](apps/web/client/src/app/_components/landing-page/feature-blocks/direct-editing.tsx)
- [apps/web/client/src/app/_components/landing-page/features-grid-section.tsx](apps/web/client/src/app/_components/landing-page/features-grid-section.tsx)
- [apps/web/client/src/app/_components/landing-page/features-intro-section.tsx](apps/web/client/src/app/_components/landing-page/features-intro-section.tsx)
- [apps/web/client/src/app/_components/landing-page/page-footer.tsx](apps/web/client/src/app/_components/landing-page/page-footer.tsx)
- [apps/web/client/src/app/_components/landing-page/what-can-onlook-do-section.tsx](apps/web/client/src/app/_components/landing-page/what-can-onlook-do-section.tsx)
- [apps/web/client/src/app/about/page.tsx](apps/web/client/src/app/about/page.tsx)
- [apps/web/client/src/app/faq/page.tsx](apps/web/client/src/app/faq/page.tsx)
- [apps/web/client/src/app/features/ai/page.tsx](apps/web/client/src/app/features/ai/page.tsx)
- [apps/web/client/src/app/features/builder/page.tsx](apps/web/client/src/app/features/builder/page.tsx)
- [apps/web/client/src/app/features/page.tsx](apps/web/client/src/app/features/page.tsx)
- [apps/web/client/src/app/features/prototype/page.tsx](apps/web/client/src/app/features/prototype/page.tsx)
- [apps/web/client/src/app/seo.ts](apps/web/client/src/app/seo.ts)
- [apps/web/client/src/components/store/editor/font/font-upload-manager.ts](apps/web/client/src/components/store/editor/font/font-upload-manager.ts)
- [apps/web/client/src/utils/constants/index.ts](apps/web/client/src/utils/constants/index.ts)

</details>



## Purpose and Scope

This document describes the marketing website infrastructure for Onlook's web client. It covers the landing pages, hero sections, feature pages, FAQ system, SEO implementation, and reusable marketing components that present Onlook to potential users. These pages are distinct from the main editor interface (see [Main Editor Workspace](#3.3)) and project management screens (see [Project Selection & Creation](#3.2)).

The marketing site is built with Next.js and uses motion/react for animations, implementing a cohesive design system across multiple feature-specific landing pages.

## Route Structure

Marketing routes are defined in [apps/web/client/src/utils/constants/index.ts:1-60]() and organized into logical groups:

| Route Category | Route Constant | Path | Purpose |
|---------------|---------------|------|---------|
| Main Landing | `Routes.HOME` | `/` | Primary landing page |
| Features | `Routes.FEATURES` | `/features` | Main features overview |
| Features | `Routes.FEATURES_AI` | `/features/ai` | AI-specific features |
| Features | `Routes.FEATURES_AI_FRONTEND` | `/features/ai-for-frontend` | AI for frontend development |
| Features | `Routes.FEATURES_BUILDER` | `/features/builder` | Visual builder features |
| Features | `Routes.FEATURES_PROTOTYPE` | `/features/prototype` | Prototyping capabilities |
| Workflows | `Routes.WORKFLOWS_CLAUDE_CODE` | `/workflows/claude-code` | Claude Code integration |
| Workflows | `Routes.WORKFLOWS_VIBE_CODING` | `/workflows/vibe-coding` | Vibe coding workflow |
| Company | `Routes.ABOUT` | `/about` | About the company |
| Company | `Routes.FAQ` | `/faq` | Frequently asked questions |
| Company | `Routes.PRICING` | `/pricing` | Pricing information |
| Company | `Routes.CAREERS` | `/careers` | Career opportunities |

External routes (stored in `ExternalRoutes`) point to documentation, social media, GitHub, and booking links.

**Sources:** [apps/web/client/src/utils/constants/index.ts:1-60]()

## Marketing Page Architecture

```mermaid
graph TB
    subgraph "Landing Pages"
        HomePage["Home Page<br/>(/)"]
        FeaturesPage["Features Page<br/>(/features)"]
        AIPage["AI Features Page<br/>(/features/ai)"]
        BuilderPage["Builder Features Page<br/>(/features/builder)"]
        PrototypePage["Prototype Features Page<br/>(/features/prototype)"]
        AboutPage["About Page<br/>(/about)"]
        FAQPage["FAQ Page<br/>(/faq)"]
    end
    
    subgraph "Hero Components"
        Hero["Hero<br/>Main landing hero"]
        FeaturesHero["FeaturesHero<br/>Features page hero"]
        AiFeaturesHero["AiFeaturesHero<br/>AI features hero"]
        BuilderFeaturesHero["BuilderFeaturesHero<br/>Builder hero"]
        PrototypeFeaturesHero["PrototypeFeaturesHero<br/>Prototype hero"]
        UnicornBackground["UnicornBackground<br/>Interactive 3D background"]
    end
    
    subgraph "Shared Components"
        WebsiteLayout["WebsiteLayout<br/>Top bar + footer wrapper"]
        Footer["Footer<br/>PageFooter component"]
        CTASection["CTASection<br/>Call-to-action section"]
        FAQSection["FAQSection<br/>FAQ display"]
        FAQDropdown["FAQDropdown<br/>Expandable FAQ items"]
        BenefitsSection["BenefitsSection<br/>Product benefits"]
        FeaturesGridSection["FeaturesGridSection<br/>Feature grid display"]
        ResponsiveMockupSection["ResponsiveMockupSection<br/>Responsive mockups"]
    end
    
    subgraph "Interactive Mockups"
        AiChatInteractive["AiChatInteractive<br/>AI chat demo"]
        DirectEditingInteractive["DirectEditingInteractive<br/>Direct editing demo"]
        TailwindColorEditor["TailwindColorEditorMockup<br/>Color editor demo"]
    end
    
    HomePage --> Hero
    FeaturesPage --> FeaturesHero
    AIPage --> AiFeaturesHero
    BuilderPage --> BuilderFeaturesHero
    PrototypePage --> PrototypeFeaturesHero
    
    Hero --> UnicornBackground
    FeaturesHero --> UnicornBackground
    AiFeaturesHero --> UnicornBackground
    BuilderFeaturesHero --> UnicornBackground
    PrototypeFeaturesHero --> UnicornBackground
    
    HomePage --> WebsiteLayout
    FeaturesPage --> WebsiteLayout
    AIPage --> WebsiteLayout
    BuilderPage --> WebsiteLayout
    PrototypePage --> WebsiteLayout
    AboutPage --> WebsiteLayout
    FAQPage --> WebsiteLayout
    
    WebsiteLayout --> Footer
    FeaturesPage --> CTASection
    FeaturesPage --> FAQSection
    FeaturesPage --> BenefitsSection
    FeaturesPage --> FeaturesGridSection
    FeaturesPage --> ResponsiveMockupSection
    
    FAQSection --> FAQDropdown
    
    BenefitsSection --> AiChatInteractive
    BenefitsSection --> DirectEditingInteractive
    BenefitsSection --> TailwindColorEditor
```

**Sources:** [apps/web/client/src/app/_components/hero/index.tsx:1-111](), [apps/web/client/src/app/_components/website-layout.tsx](), [apps/web/client/src/app/features/page.tsx:1-88]()

## Hero Components

### Main Hero Component

The primary landing page hero is implemented in `Hero` component at [apps/web/client/src/app/_components/hero/index.tsx:16-110](). It features:

- Animated title with custom `vujahdayScript` font for "Designers"
- Tagline: "Design with your real components. Ship PRs, not prototypes."
- Conditional "We're hiring" banner for taller screens
- Book Demo CTA button
- Mobile email capture component
- `HighDemand` and `CreateError` status badges

The hero uses motion/react for staggered fade-in animations with blur effects:

```typescript
// Title animation
initial={{ opacity: 0, filter: 'blur(4px)' }}
animate={{ opacity: 1, filter: 'blur(0px)' }}
transition={{ duration: 0.6, ease: 'easeOut' }}
```

**Sources:** [apps/web/client/src/app/_components/hero/index.tsx:16-110]()

### Feature-Specific Heroes

Each feature page uses a specialized hero component with consistent structure but unique messaging:

| Component | Location | Tagline | CTA Action |
|-----------|----------|---------|------------|
| `FeaturesHero` | [apps/web/client/src/app/_components/hero/features-hero.tsx:12-87]() | "Design with Your Real Components" | Book a Demo |
| `AiFeaturesHero` | [apps/web/client/src/app/_components/hero/ai-features-hero.tsx:12-91]() | "Build React Apps with AI That Understands Your Code" | Start Building with AI |
| `BuilderFeaturesHero` | [apps/web/client/src/app/_components/hero/builder-features-hero.tsx:12-89]() | "Build and Edit Apps Visually" | Book a Demo |
| `PrototypeFeaturesHero` | [apps/web/client/src/app/features/prototype/page.tsx:24-101]() | "From Idea to Interactive Prototype in Minutes" | Book a Demo |

All feature heroes include:
- GitHub star count via `useGitHubStats()` hook
- YC W25 and Open Source badges
- Staggered motion animations with 0.1s delays between elements
- `UnicornBackground` component for visual interest

**Sources:** [apps/web/client/src/app/_components/hero/features-hero.tsx:12-87](), [apps/web/client/src/app/_components/hero/ai-features-hero.tsx:12-91](), [apps/web/client/src/app/_components/hero/builder-features-hero.tsx:12-89]()

### UnicornBackground Interactive Element

The `UnicornBackground` component at [apps/web/client/src/app/_components/hero/unicorn-background.tsx:7-58]() implements a 3D interactive background using UnicornStudio:

```typescript
<UnicornScene
    jsonFilePath="/scenes/flow-background.json"
    width="100%"
    height="100%"
    scale={1}
    dpi={1}
    fps={60}
/>
```

Key features:
- Allows scroll events to pass through to the page via custom wheel event handler [apps/web/client/src/app/_components/hero/unicorn-background.tsx:14-31]()
- Fades in after 1 second delay
- Uses hardware-accelerated transforms (`translateZ(0)`) for performance

**Sources:** [apps/web/client/src/app/_components/hero/unicorn-background.tsx:7-58]()

## Marketing Page Components

### WebsiteLayout Wrapper

`WebsiteLayout` provides consistent top bar and optional footer for all marketing pages. Pages pass `showFooter={true}` prop to include the footer:

```typescript
<WebsiteLayout showFooter={true}>
    {/* Page content */}
</WebsiteLayout>
```

**Sources:** Referenced in [apps/web/client/src/app/features/page.tsx:14]()

### Footer Component

The `Footer` component at [apps/web/client/src/app/_components/landing-page/page-footer.tsx:6-94]() implements a comprehensive site footer with:

**Navigation Sections:**
- Company links (About, Docs, FAQ, Blog, Contact)
- Product links (My Projects, GitHub Repo, Features, AI, Prototyping, Visual Builder, Pricing)
- Workflows links (Claude Code, Vibe Coding)
- Social media icons (X, LinkedIn, Substack, YouTube, GitHub, Discord)

**Bottom Bar:**
- Terms of Service and Privacy Policy links
- Copyright notice: "© {year} On Off, Inc."
- Sitemap link
- `OnlookLogoSeal` illustration with gradient mask

**Sources:** [apps/web/client/src/app/_components/landing-page/page-footer.tsx:6-94]()

### CTASection Component

The `CTASection` at [apps/web/client/src/app/_components/landing-page/cta-section.tsx:15-70]() is a reusable call-to-action component with configurable props:

```typescript
interface CTASectionProps {
    href?: string;
    onClick?: () => void;
    ctaText?: string;
    buttonText?: string;
    showSubtext?: boolean;
}
```

Default behavior:
- If no href/onClick provided, scrolls to `#hero` section on current page
- External hrefs (starting with "http") open in new tab
- Internal hrefs use Next.js router navigation

Used across multiple pages with custom messaging:
- Features page: "Ready to stop rebuilding?"
- AI/Builder/Prototype pages: "Bring your team to Onlook today"

**Sources:** [apps/web/client/src/app/_components/landing-page/cta-section.tsx:15-70]()

### FAQ System

The FAQ system consists of two components:

**FAQSection Component** [apps/web/client/src/app/_components/landing-page/faq-section.tsx:55-82]():
- Displays title, FAQs, and optional CTA button
- Default title: "Frequently asked questions"
- Default button links to `/faq` page
- Uses 2-column layout on desktop (title/button left, FAQs right)

**FAQDropdown Component** [apps/web/client/src/app/_components/landing-page/faq-dropdown.tsx:58-73]():
- Accordion-style expandable FAQ items
- Only one item open at a time
- Animated expand/collapse with height transitions
- Custom plus/minus icon using two rotatable lines [apps/web/client/src/app/_components/landing-page/faq-dropdown.tsx:31-40]()

Each FAQ page can provide custom FAQ arrays with `question` and `answer` properties.

**Sources:** [apps/web/client/src/app/_components/landing-page/faq-section.tsx:55-82](), [apps/web/client/src/app/_components/landing-page/faq-dropdown.tsx:58-73]()

## Feature Page Structure

```mermaid
graph TB
    subgraph "Feature Page Components"
        Hero["Feature-Specific Hero<br/>Full screen with UnicornBackground"]
        Responsive["ResponsiveMockupSection<br/>Responsive design showcase"]
        Benefits["BenefitsSection<br/>3 key benefits with mockups"]
        Intro["FeaturesIntroSection<br/>Introduction text"]
        Grid["FeaturesGridSection<br/>6-item feature grid"]
        FAQ["FAQSection<br/>Page-specific FAQs"]
        CTA["CTASection<br/>Final call-to-action"]
    end
    
    subgraph "Page Layout"
        Layout["WebsiteLayout"]
        AIFriendlySection["AI-Friendly Summary<br/>sr-only section"]
        SettingsModals["NonProjectSettingsModal<br/>SubscriptionModal"]
    end
    
    Layout --> Hero
    Layout --> AIFriendlySection
    Hero --> Responsive
    Responsive --> Benefits
    Benefits --> Intro
    Intro --> Grid
    Grid --> FAQ
    FAQ --> CTA
    CTA --> SettingsModals
```

All feature pages follow this consistent structure, implemented in:
- [apps/web/client/src/app/features/page.tsx:43-87]() - Main features page
- [apps/web/client/src/app/features/ai/page.tsx:43-86]() - AI features page
- [apps/web/client/src/app/features/builder/page.tsx:43-88]() - Builder features page
- [apps/web/client/src/app/features/prototype/page.tsx:310-376]() - Prototype features page

**Sources:** [apps/web/client/src/app/features/page.tsx:43-87](), [apps/web/client/src/app/features/ai/page.tsx:43-86]()

### Benefits Section

The `BenefitsSection` at [apps/web/client/src/app/_components/landing-page/benefits-section.tsx:10-96]() displays three key product benefits in a grid layout:

1. **AI Constrained to Your Design System** - with `AiChatInteractive` mockup
2. **Design on an Infinite Canvas** - with `DirectEditingInteractive` mockup
3. **Your Colors, Fonts, and Tokens** - with `TailwindColorEditorMockup` and feature checklist

Each benefit includes:
- Uppercase label (e.g., "AI That Understands Context")
- Large headline (2xl-4xl text)
- Description paragraph
- Interactive mockup component

The third benefit includes a checklist rendered with `Icons.CheckCircled`:
- Auto Layout & Flexbox, Typography
- Borders, Padding
- Margins, Gradients
- Image backgrounds, Corner Radii

**Sources:** [apps/web/client/src/app/_components/landing-page/benefits-section.tsx:10-96]()

### Features Grid Section

The `FeaturesGridSection` at [apps/web/client/src/app/_components/landing-page/features-grid-section.tsx:3-57]() displays a 3-column grid of features:

| Feature | Title | Description |
|---------|-------|-------------|
| Your Real Components | Design with what engineers built | Use actual design system components |
| Built for Teams | Real-time collaboration | Share canvas, leave spatial comments |
| Ship PRs, Not Prototypes | Changes become pull requests | Engineers review and merge directly |
| Layer Management | Navigate your component tree | Visual layer panel for React hierarchy |
| Works With Your Codebase | Connect existing projects | No rebuilding or migration needed |
| Version History | Never lose your progress | Automatic snapshots with one-click rollback |

**Sources:** [apps/web/client/src/app/_components/landing-page/features-grid-section.tsx:3-57]()

## About and FAQ Pages

### About Page

The About page at [apps/web/client/src/app/about/page.tsx:14-800]() showcases company information with:

**Hero Section:**
- "Design deserves better tools" headline
- Company statistics (GitHub stars, contributors, team size)
- Mission statement about bridging creativity and implementation

**Founders Section:**
- Founder profiles with photos, names, roles, bios
- Social media links (GitHub, LinkedIn, X)
- Custom italic `vujahdayScript` font for "founders" text

**Creative Headquarters Section:**
- Office photos with parallax effects using `useParallaxCursor` hook [apps/web/client/src/app/about/page.tsx:16]()
- Hiring CTA: "Earn your stake in the future of creative work"
- Images arranged in creative grid layout for mobile and desktop

The page uses `useReducedMotion` hook to respect user motion preferences and conditionally disable blur animations.

**Sources:** [apps/web/client/src/app/about/page.tsx:14-800]()

### FAQ Page

The FAQ page at [apps/web/client/src/app/faq/page.tsx:142-253]() implements a comprehensive FAQ system:

**Structure:**
```typescript
const faqSections = [
    { title: "About Onlook", anchor: "about-onlook", faqs: [...] },
    { title: "Features & Capabilities", anchor: "features", faqs: [...] },
    { title: "Technical Compatibility", anchor: "compatibility", faqs: [...] },
    { title: "Workflow & Collaboration", anchor: "workflow", faqs: [...] },
    { title: "Company", anchor: "company", faqs: [...] }
];
```

**Features:**
- Sticky sidebar navigation showing current section
- Scroll-spy to highlight active section [apps/web/client/src/app/faq/page.tsx:147-167]()
- Smooth scroll to sections via anchor links
- JSON-LD structured data for SEO [apps/web/client/src/app/faq/page.tsx:123-140]()
- AI-friendly summary in sr-only section

The page answers 19 questions across 5 categories covering product overview, features, technical compatibility, workflow, and company information.

**Sources:** [apps/web/client/src/app/faq/page.tsx:142-253]()

## SEO Implementation

### Structured Data

The `seo.ts` file at [apps/web/client/src/app/seo.ts:1-44]() exports JSON-LD schemas for SEO:

**Organization Schema:**
```typescript
{
    "@context": "https://schema.org",
    "@type": "Organization",
    name: "Onlook",
    url: "https://onlook.com/",
    logo: "https://onlook.com/favicon.ico",
    sameAs: [
        "https://github.com/onlook-dev/onlook",
        "https://twitter.com/onlookdev",
        "https://www.linkedin.com/company/onlook-dev/"
    ]
}
```

**FAQ Schema:**
- Defines 3 common questions with answers
- Used for rich snippets in search results

**Sources:** [apps/web/client/src/app/seo.ts:1-44]()

### AI-Friendly Summary Sections

All feature pages include hidden summary sections using `className="sr-only"` for screen readers and AI crawlers [apps/web/client/src/app/features/page.tsx:47-67]():

```typescript
<section className="sr-only" aria-label="Features Summary">
    <h1>Onlook Features: Design with Your Real Components</h1>
    <p>
        Onlook is a visual design canvas that connects to your existing codebase...
    </p>
    <h2>Key Features</h2>
    <ul>
        <li>Your Real Components — design with the buttons, cards, and layouts...</li>
        <li>AI constrained to your design system — uses your colors, fonts, and tokens</li>
        {/* ... */}
    </ul>
</section>
```

These sections provide:
- Structured content for search engines
- Comprehensive feature lists
- Use case descriptions
- Technical compatibility information

**Sources:** [apps/web/client/src/app/features/page.tsx:47-67](), [apps/web/client/src/app/features/ai/page.tsx:47-66](), [apps/web/client/src/app/features/builder/page.tsx:47-68]()

## Interactive Mockups and Demos

### Component Mapping

```mermaid
graph LR
    subgraph "Interactive Mockup Components"
        AiChat["AiChatInteractive<br/>AI chat interface demo"]
        DirectEdit["DirectEditingInteractive<br/>Canvas editing demo"]
        ColorEditor["TailwindColorEditorMockup<br/>Color picker demo"]
    end
    
    subgraph "Feature Block Wrappers"
        AiBlock["AiChatPreviewBlock<br/>With context description"]
        DirectBlock["DirectEditingBlock<br/>With manipulation description"]
        BrandBlock["BrandComplianceBlock<br/>Design system context"]
        ComponentsBlock["ComponentsBlock<br/>Component library"]
        LayersBlock["LayersBlock<br/>Layer management"]
        RevisionBlock["RevisionHistory<br/>Version control"]
    end
    
    subgraph "Used In Sections"
        Benefits["BenefitsSection"]
        WhatCan["WhatCanOnlookDoSection"]
    end
    
    AiChat --> AiBlock
    DirectEdit --> DirectBlock
    
    AiBlock --> WhatCan
    DirectBlock --> WhatCan
    BrandBlock --> WhatCan
    ComponentsBlock --> WhatCan
    LayersBlock --> WhatCan
    RevisionBlock --> WhatCan
    
    AiChat --> Benefits
    DirectEdit --> Benefits
    ColorEditor --> Benefits
```

**Sources:** [apps/web/client/src/app/_components/landing-page/feature-blocks/ai-chat-preview-block.tsx:5-18](), [apps/web/client/src/app/_components/landing-page/feature-blocks/direct-editing.tsx:6-19](), [apps/web/client/src/app/_components/landing-page/benefits-section.tsx:10-96]()

### WhatCanOnlookDoSection

The `WhatCanOnlookDoSection` at [apps/web/client/src/app/_components/landing-page/what-can-onlook-do-section.tsx:100-340]() implements the main features showcase with:

**Title Section:**
- Large heading: "AI • Code • Design Side-by-side-by-side"
- Uses `vujahdayScript` font for "Design" text
- Shimmer animation on "AI" text

**Two-Column Layout:**
- Left column: `DirectEditingBlock`, `ComponentsBlock`, `RevisionHistory`
- Right column: `AiChatPreviewBlock`, `BrandComplianceBlock`, `LayersBlock`

**Extended Grid Section:**
- "...and so much more" heading
- 6-item grid with additional features:
  - Works With Your Codebase
  - Built for Teams
  - Direct GitHub Integration
  - Ship PRs, Not Prototypes
  - Power User Shortcuts (with animated keyboard shortcut display)
  - Reference Anything in Chat

**Keyboard Shortcut Animation:**
The section includes an auto-rotating keyboard shortcut display [apps/web/client/src/app/_components/landing-page/what-can-onlook-do-section.tsx:189-199]() that cycles through common shortcuts (Z, X, C, V, D, G, A, S) and adapts to user's OS (CMD for Mac, Ctrl for Windows/Linux).

**Sources:** [apps/web/client/src/app/_components/landing-page/what-can-onlook-do-section.tsx:100-340]()

## Animation and Visual Effects

### Motion Configuration

All hero sections use consistent animation patterns from motion/react:

**Standard Fade-In with Blur:**
```typescript
initial={{ opacity: 0, filter: 'blur(4px)' }}
animate={{ opacity: 1, filter: 'blur(0px)' }}
transition={{ duration: 0.6, ease: 'easeOut' }}
style={{ willChange: 'opacity, filter', transform: 'translateZ(0)' }}
```

**Staggered Delays:**
- Hero title: 0s delay
- Subtitle: 0.15s delay
- CTA button: 0.3-0.4s delay
- Stats badges: 0.4s delay

### Performance Optimizations

All animated components use:
- `willChange` CSS property to hint at transformations
- `transform: translateZ(0)` to force GPU acceleration
- Passive event listeners for scroll tracking
- Conditional rendering based on screen height for mobile optimization

**Sources:** [apps/web/client/src/app/_components/hero/index.tsx:54-79](), [apps/web/client/src/app/_components/hero/features-hero.tsx:20-83]()

### Parallax Effects

The About page implements parallax scrolling for office images using `useParallaxCursor` hook [apps/web/client/src/app/about/page.tsx:16]():

```typescript
const parallax = useParallaxCursor({ intensity: 0.15, smoothness: 0.08 });

// Applied to images:
style={{
    transform: `translate(${parallax.x * 60}px, ${parallax.y * 45}px)`
}}
```

This creates subtle depth effects as users move their mouse across the page, respecting reduced motion preferences.

**Sources:** [apps/web/client/src/app/about/page.tsx:16](), [apps/web/client/src/app/about/page.tsx:294-301]()

---

# Page: Project Selection & Creation

# Project Selection & Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/public/onlook-preload-script.js](apps/web/client/public/onlook-preload-script.js)
- [apps/web/client/src/app/_components/hero/ai-features-hero.tsx](apps/web/client/src/app/_components/hero/ai-features-hero.tsx)
- [apps/web/client/src/app/_components/hero/builder-features-hero.tsx](apps/web/client/src/app/_components/hero/builder-features-hero.tsx)
- [apps/web/client/src/app/_components/hero/create.tsx](apps/web/client/src/app/_components/hero/create.tsx)
- [apps/web/client/src/app/_components/hero/features-hero.tsx](apps/web/client/src/app/_components/hero/features-hero.tsx)
- [apps/web/client/src/app/_components/hero/index.tsx](apps/web/client/src/app/_components/hero/index.tsx)
- [apps/web/client/src/app/_components/hero/unicorn-background.tsx](apps/web/client/src/app/_components/hero/unicorn-background.tsx)
- [apps/web/client/src/app/_components/landing-page/benefits-section.tsx](apps/web/client/src/app/_components/landing-page/benefits-section.tsx)
- [apps/web/client/src/app/_components/landing-page/cta-section.tsx](apps/web/client/src/app/_components/landing-page/cta-section.tsx)
- [apps/web/client/src/app/_components/landing-page/faq-dropdown.tsx](apps/web/client/src/app/_components/landing-page/faq-dropdown.tsx)
- [apps/web/client/src/app/_components/landing-page/faq-section.tsx](apps/web/client/src/app/_components/landing-page/faq-section.tsx)
- [apps/web/client/src/app/_components/landing-page/feature-blocks/ai-chat-preview-block.tsx](apps/web/client/src/app/_components/landing-page/feature-blocks/ai-chat-preview-block.tsx)
- [apps/web/client/src/app/_components/landing-page/feature-blocks/direct-editing.tsx](apps/web/client/src/app/_components/landing-page/feature-blocks/direct-editing.tsx)
- [apps/web/client/src/app/_components/landing-page/features-grid-section.tsx](apps/web/client/src/app/_components/landing-page/features-grid-section.tsx)
- [apps/web/client/src/app/_components/landing-page/features-intro-section.tsx](apps/web/client/src/app/_components/landing-page/features-intro-section.tsx)
- [apps/web/client/src/app/_components/landing-page/page-footer.tsx](apps/web/client/src/app/_components/landing-page/page-footer.tsx)
- [apps/web/client/src/app/_components/landing-page/what-can-onlook-do-section.tsx](apps/web/client/src/app/_components/landing-page/what-can-onlook-do-section.tsx)
- [apps/web/client/src/app/about/page.tsx](apps/web/client/src/app/about/page.tsx)
- [apps/web/client/src/app/faq/page.tsx](apps/web/client/src/app/faq/page.tsx)
- [apps/web/client/src/app/features/ai/page.tsx](apps/web/client/src/app/features/ai/page.tsx)
- [apps/web/client/src/app/features/builder/page.tsx](apps/web/client/src/app/features/builder/page.tsx)
- [apps/web/client/src/app/features/page.tsx](apps/web/client/src/app/features/page.tsx)
- [apps/web/client/src/app/features/prototype/page.tsx](apps/web/client/src/app/features/prototype/page.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/context-pills/input-context-pills.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/context-pills/input-context-pills.tsx)
- [apps/web/client/src/app/project/[id]/_hooks/use-start-project.tsx](apps/web/client/src/app/project/[id]/_hooks/use-start-project.tsx)
- [apps/web/client/src/app/seo.ts](apps/web/client/src/app/seo.ts)
- [apps/web/client/src/components/store/editor/chat/context.ts](apps/web/client/src/components/store/editor/chat/context.ts)
- [apps/web/client/src/components/store/editor/font/font-upload-manager.ts](apps/web/client/src/components/store/editor/font/font-upload-manager.ts)
- [apps/web/client/src/utils/constants/index.ts](apps/web/client/src/utils/constants/index.ts)
- [packages/ai/src/prompt/provider.ts](packages/ai/src/prompt/provider.ts)
- [packages/ai/src/tools/classes/upload-image.ts](packages/ai/src/tools/classes/upload-image.ts)
- [packages/db/src/defaults/index.ts](packages/db/src/defaults/index.ts)
- [packages/db/src/defaults/user-settings.ts](packages/db/src/defaults/user-settings.ts)
- [packages/models/src/chat/message/context.ts](packages/models/src/chat/message/context.ts)

</details>



## Purpose and Scope

This document describes the project listing, selection, and creation flows in the Onlook web client. It covers the UI components and logic for viewing existing projects, creating new projects from templates or blank setups, and navigating to the editor workspace. For information about the editor workspace itself, see [Main Editor Workspace](#3.2). For deployment and hosting configuration, see [Deployment & Self-Hosting](#8).

---

## System Architecture

The project selection system is the entry point to the Onlook application, implemented as a Next.js page at `/projects`. It integrates with the tRPC API layer for data fetching, Supabase for storage, and external sandbox providers for code execution environments.

```mermaid
graph TB
    subgraph "Browser UI Layer"
        PROJECTS_PAGE["Projects Route<br/>/app/projects/page.tsx"]
        SELECT["SelectProject Component<br/>select/index.tsx"]
        TOPBAR["TopBar Component<br/>top-bar.tsx"]
        TEMPLATES["Templates Component<br/>templates/index.tsx"]
        CARDS["Project Cards<br/>ProjectCard<br/>SquareProjectCard"]
    end
    
    subgraph "State Management"
        SEARCH["Search State<br/>searchQuery<br/>debouncedSearchQuery"]
        FILTERS["Filter State<br/>filesSortBy<br/>filesOrderBy<br/>layoutMode"]
        STARRED["Starred Templates<br/>localforage<br/>STARRED_TEMPLATES_KEY"]
    end
    
    subgraph "API Layer (tRPC)"
        PROJECT_LIST["project.list"]
        PROJECT_CREATE["project.create"]
        PROJECT_GET["project.get"]
        SANDBOX_FORK["sandbox.fork"]
        PROJECT_REMOVE_TAG["project.removeTag"]
    end
    
    subgraph "Backend Services"
        SUPABASE_DB[("Supabase Database<br/>projects table<br/>metadata JSONB")]
        SUPABASE_STORAGE[("Supabase Storage<br/>PREVIEW_IMAGES bucket")]
        SANDBOX_PROVIDER["Sandbox Provider<br/>CodeSandbox API<br/>SandboxTemplates"]
    end
    
    PROJECTS_PAGE --> TOPBAR
    PROJECTS_PAGE --> SELECT
    
    SELECT --> TEMPLATES
    SELECT --> CARDS
    TOPBAR --> SEARCH
    SELECT --> SEARCH
    SELECT --> FILTERS
    SELECT --> STARRED
    
    TOPBAR --> SANDBOX_FORK
    TOPBAR --> PROJECT_CREATE
    SELECT --> PROJECT_LIST
    SELECT --> PROJECT_REMOVE_TAG
    CARDS --> PROJECT_GET
    
    PROJECT_LIST --> SUPABASE_DB
    PROJECT_CREATE --> SUPABASE_DB
    PROJECT_GET --> SUPABASE_DB
    SANDBOX_FORK --> SANDBOX_PROVIDER
    
    CARDS --> SUPABASE_STORAGE
    TEMPLATES --> SUPABASE_STORAGE
    
    CARDS -.navigate.-> EDITOR_ROUTE["/project/[id]"]
```

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:1-523](), [apps/web/client/src/app/projects/_components/top-bar.tsx:1-268]()

---

## Project Data Model

Projects are stored in Supabase with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique project identifier (UUID) |
| `name` | `string` | User-defined project name |
| `metadata.description` | `string` | Optional project description |
| `metadata.tags` | `string[]` | Tags including `Tags.TEMPLATE` for templates |
| `metadata.createdAt` | `Date` | Creation timestamp |
| `metadata.updatedAt` | `Date` | Last modification timestamp |
| `metadata.previewImg` | `object` | Preview image with `url`, `storagePath.bucket`, `storagePath.path` |
| `sandboxId` | `string` | Associated sandbox identifier |
| `sandboxUrl` | `string` | Preview URL for the sandbox |

Projects with the `Tags.TEMPLATE` tag are displayed separately in the template carousel. All other projects appear in the main project listing.

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:52-56]()

---

## Project Listing UI

### SelectProject Component

The main project listing is rendered by the `SelectProject` component, which orchestrates multiple sub-components for display and interaction.

```mermaid
graph LR
    subgraph "SelectProject Component"
        DATA_FETCH["useQuery<br/>api.project.list"]
        FILTER_LOGIC["Filter & Sort Logic<br/>filteredAndSortedProjects<br/>filesProjects"]
        
        subgraph "Recent Projects Section"
            RECENT_CAROUSEL["Carousel Component"]
            CREATE_TILE["Create Tile Button<br/>handleStartBlankProject"]
            SQUARE_CARDS["SquareProjectCard[]<br/>aspect-[4/2.8]"]
        end
        
        subgraph "Templates Section"
            TEMPLATES_COMP["Templates Component<br/>templateProjects<br/>starredTemplates"]
            TEMPLATE_MODAL["TemplateModal<br/>selectedTemplate"]
        end
        
        subgraph "All Projects Section"
            LAYOUT_TOGGLE["Layout Toggle<br/>masonry | grid"]
            SETTINGS_DROPDOWN["Settings Dropdown<br/>Sort & Order"]
            PROJECT_CARDS["ProjectCard[]<br/>MasonryLayout | Grid"]
        end
    end
    
    DATA_FETCH --> FILTER_LOGIC
    FILTER_LOGIC --> RECENT_CAROUSEL
    FILTER_LOGIC --> TEMPLATES_COMP
    FILTER_LOGIC --> PROJECT_CARDS
    
    CREATE_TILE --> BLANK_PROJECT["Create Blank Project"]
    TEMPLATES_COMP --> TEMPLATE_MODAL
```

The component uses three display modes:

1. **Recent Projects Carousel**: Horizontal scrollable list showing the most recently updated projects with a create button
2. **Templates Section**: Displays template projects with star/favorite functionality
3. **All Projects Grid/Masonry**: Main project listing with configurable layout

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:26-242]()

### Layout Modes

Two layout modes are supported:

| Mode | Description | CSS Class |
|------|-------------|-----------|
| `masonry` | Waterfall layout with varied aspect ratios | `MasonryLayout` component with dynamic spacing |
| `grid` | Fixed 3-column grid (responsive to 1-2 cols) | `grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3` |

Users toggle between modes via a button in the top-right corner ([apps/web/client/src/app/projects/_components/select/index.tsx:368-379]()).

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:455-486]()

### Search and Filtering

Search is implemented with debounced query handling:

```mermaid
sequenceDiagram
    participant User
    participant TopBar
    participant SearchState
    participant SelectProject
    participant FilterLogic
    
    User->>TopBar: Type in search input
    TopBar->>SearchState: Update externalSearchQuery
    SearchState->>SelectProject: Propagate searchQuery
    SelectProject->>SelectProject: Debounce 100ms
    SelectProject->>FilterLogic: Update debouncedSearchQuery
    FilterLogic->>FilterLogic: Filter projects by name/description/tags
    FilterLogic->>SelectProject: Update filteredAndSortedProjects
    SelectProject->>User: Re-render with filtered results
```

The filter logic searches across multiple fields ([apps/web/client/src/app/projects/_components/select/index.tsx:143-157]()):

```typescript
const q = debouncedSearchQuery.toLowerCase();
filtered = projects.filter((p) =>
    [p.name, p.metadata?.description ?? '', p.metadata.tags.join(', ')]
        .some((s) => (s ?? '').toLowerCase().includes(q))
);
```

**Sources:** [apps/web/client/src/app/projects/_components/top-bar.tsx:173-207](), [apps/web/client/src/app/projects/_components/select/index.tsx:135-157]()

### Sorting Options

Projects can be sorted by three criteria:

| Sort By | Order | Implementation |
|---------|-------|----------------|
| Alphabetical | A-Z / Z-A | `name.localeCompare()` |
| Date created | Oldest/Newest | `metadata.createdAt` comparison |
| Last viewed | Most/Least recent | `metadata.updatedAt` comparison (default) |

The sort/order state is managed locally and persists during the session ([apps/web/client/src/app/projects/_components/select/index.tsx:38-43]()).

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:159-189]()

---

## Project Creation Flow

### Blank Project Creation

Creating a blank project involves three steps: sandbox forking, project database record creation, and navigation to the editor.

```mermaid
sequenceDiagram
    participant User
    participant TopBar
    participant AuthContext
    participant tRPC_sandbox_fork
    participant tRPC_project_create
    participant SandboxProvider
    participant Database
    participant Router
    
    User->>TopBar: Click "Create" → "Blank Project"
    TopBar->>AuthContext: Check user?.id
    
    alt User not authenticated
        TopBar->>AuthContext: Store return URL in localforage
        TopBar->>AuthContext: setIsAuthModalOpen(true)
        AuthContext-->>User: Show auth modal
    else User authenticated
        TopBar->>TopBar: setIsCreatingProject(true)
        TopBar->>tRPC_sandbox_fork: forkSandbox({<br/>  sandbox: SandboxTemplates[EMPTY_NEXTJS],<br/>  config: { title, tags }<br/>})
        tRPC_sandbox_fork->>SandboxProvider: Fork sandbox template
        SandboxProvider-->>tRPC_sandbox_fork: Return sandboxId & previewUrl
        
        TopBar->>tRPC_project_create: createProject({<br/>  project: { name, description, tags },<br/>  sandboxId,<br/>  sandboxUrl,<br/>  userId<br/>})
        tRPC_project_create->>Database: Insert project record
        Database-->>tRPC_project_create: Return newProject
        
        tRPC_project_create-->>TopBar: newProject
        TopBar->>Router: router.push(/project/{id})
        Router-->>User: Navigate to editor
    end
```

The implementation in `TopBar` ([apps/web/client/src/app/projects/_components/top-bar.tsx:116-165]()):

1. **Authentication Check**: Verifies `user?.id` exists, otherwise triggers auth modal
2. **Sandbox Fork**: Calls `forkSandbox` with `SandboxTemplates[Templates.EMPTY_NEXTJS]` template
3. **Project Creation**: Calls `createProject` with sandbox details and default metadata
4. **Error Handling**: Displays specific toasts for 502/sandbox errors vs. general errors
5. **Navigation**: Redirects to `/project/{newProject.id}` on success

**Sources:** [apps/web/client/src/app/projects/_components/top-bar.tsx:116-165](), [apps/web/client/src/hooks/use-create-blank-project.ts]()

### Sandbox Templates

The `SandboxTemplates` object from `@onlook/constants` maps template identifiers to sandbox configuration objects. The `Templates.EMPTY_NEXTJS` template creates a minimal Next.js project structure.

When a sandbox is forked:
- A new sandbox is provisioned by the provider (CodeSandbox or Freestyle)
- The sandbox receives a unique `sandboxId` and `previewUrl`
- The preview URL points to the running development server

**Sources:** [apps/web/client/src/app/projects/_components/top-bar.tsx:127-133]()

---

## Template System

### Template Identification

Templates are regular projects tagged with `Tags.TEMPLATE` in their metadata. The listing component filters them into a separate collection:

```typescript
const projects = fetchedProjects
    ?.filter((project) => !project.metadata.tags.includes(Tags.TEMPLATE)) ?? [];
const templateProjects = fetchedProjects
    ?.filter((project) => project.metadata.tags.includes(Tags.TEMPLATE)) ?? [];
```

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:52-56]()

### Template Display

Templates are rendered in a horizontal carousel above the main project listing:

```mermaid
graph TB
    subgraph "Templates Component"
        FILTER["Filter & Sort<br/>Search + Starred priority"]
        CAROUSEL["Carousel Container<br/>8 templates max"]
        
        subgraph "Template Cards"
            TC1["TemplateCard"]
            TC2["TemplateCard"]
            TC3["TemplateCard"]
            TCN["TemplateCard..."]
        end
        
        STAR_ACTION["Star/Unstar Action<br/>localforage persistence"]
        CLICK_ACTION["Click Action<br/>Open TemplateModal"]
    end
    
    FILTER --> CAROUSEL
    CAROUSEL --> TC1
    CAROUSEL --> TC2
    CAROUSEL --> TC3
    CAROUSEL --> TCN
    
    TC1 --> STAR_ACTION
    TC1 --> CLICK_ACTION
    TC2 --> STAR_ACTION
    TC2 --> CLICK_ACTION
```

Templates are sorted to show starred templates first ([apps/web/client/src/app/projects/_components/templates/index.tsx:28-34]()):

```typescript
const sorted = filtered.sort((a, b) => {
    const aIsStarred = starredTemplates.has(a.id);
    const bIsStarred = starredTemplates.has(b.id);
    if (aIsStarred && !bIsStarred) return -1;
    if (!aIsStarred && bIsStarred) return 1;
    return 0;
});
```

**Sources:** [apps/web/client/src/app/projects/_components/templates/index.tsx:20-109]()

### Starred Templates

Starred template IDs are persisted in IndexedDB via `localforage`:

| Key | Type | Storage |
|-----|------|---------|
| `onlook_starred_templates` | `string[]` | IndexedDB |

The `handleToggleStar` function ([apps/web/client/src/app/projects/_components/select/index.tsx:92-106]()):

1. Updates the `starredTemplates` Set in React state
2. Asynchronously persists the Set to localforage
3. Re-renders the template list with the new order

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:62-106]()

### Template Modal

When a user clicks a template card, a `TemplateModal` opens displaying:

- Full-size preview image from `metadata.previewImg`
- Template name and description
- Star/unstar toggle
- "Use Template" button (likely creates a fork, though not shown in provided files)
- "Unmark as Template" action (removes `Tags.TEMPLATE` via `project.removeTag`)

The modal uses `getFileUrlFromStorage` to construct Supabase Storage URLs for preview images.

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:82-128](), [apps/web/client/src/app/projects/_components/select/index.tsx:490-520]()

---

## Preview Images

Project preview images are stored in Supabase Storage and referenced in project metadata:

```mermaid
graph LR
    subgraph "Preview Image Resolution"
        METADATA["project.metadata.previewImg"]
        CHECK_URL["Check .url property"]
        CHECK_STORAGE["Check .storagePath"]
        CONSTRUCT_URL["getFileUrlFromStorage(<br/>  bucket,<br/>  path<br/>)"]
        FINAL_URL["Resolved URL or null"]
    end
    
    METADATA --> CHECK_URL
    CHECK_URL -->|exists| FINAL_URL
    CHECK_URL -->|missing| CHECK_STORAGE
    CHECK_STORAGE -->|bucket & path| CONSTRUCT_URL
    CHECK_STORAGE -->|only path| CONSTRUCT_URL
    CONSTRUCT_URL --> FINAL_URL
```

The resolution logic prioritizes direct URLs over storage paths:

1. Use `metadata.previewImg.url` if present
2. Otherwise construct URL from `storagePath.bucket` and `storagePath.path`
3. If bucket is missing, default to `STORAGE_BUCKETS.PREVIEW_IMAGES`
4. Return `null` if no valid path exists

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:499-511](), [apps/web/client/src/app/projects/_components/templates/index.tsx:74-81]()

---

## Navigation and Routing

### Opening a Project

Projects are opened via the `EditAppButton` or by clicking project cards. The flow:

```mermaid
sequenceDiagram
    participant Card as ProjectCard
    participant Button as EditAppButton
    participant PostHog
    participant Router
    participant Editor as /project/[id]
    
    Card->>Button: User clicks card
    Button->>Button: setIsLoading(true)
    Button->>PostHog: capture('open_project', { id })
    Button->>Router: redirect(/project/{id})
    Router->>Editor: Load editor page
    Editor-->>Card: Editor workspace loads
```

The button implementation ([apps/web/client/src/app/projects/_components/edit-app.tsx:26-37]()) captures analytics and performs a hard redirect:

```typescript
const selectProject = (project: Project) => {
    setIsLoading(true);
    posthog.capture('open_project', { id: project.id });
    redirect(`${Routes.PROJECT}/${project.id}`);
};
```

**Sources:** [apps/web/client/src/app/projects/_components/edit-app.tsx:21-61]()

### Recent Projects Menu

From within the editor, users can switch projects via the `RecentProjectsMenu` dropdown in the top bar. This menu:

- Queries `api.project.list` with `limit: 5` and `excludeProjectId: currentProjectId`
- Displays projects sorted by `metadata.updatedAt`
- Shows loading state with spinner
- Navigates to new project on selection

**Sources:** [apps/web/client/src/app/project/[id]/_components/top-bar/recent-projects.tsx:20-121]()

---

## API Integration

### tRPC Endpoints Used

| Endpoint | Purpose | Parameters |
|----------|---------|-----------|
| `project.list` | Fetch all projects | `{ limit?, excludeProjectId? }` |
| `project.get` | Fetch single project | `{ projectId: string }` |
| `project.create` | Create new project | `{ project, sandboxId, sandboxUrl, userId }` |
| `project.update` | Update project metadata | `{ id, name?, description?, ... }` |
| `project.removeTag` | Remove tag from project | `{ projectId, tag }` |
| `sandbox.fork` | Fork sandbox template | `{ sandbox, config }` |
| `user.get` | Get current user | None |

All tRPC calls use React Query hooks (`useQuery`, `useMutation`) for caching and optimistic updates.

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:28-32](), [apps/web/client/src/app/projects/_components/top-bar.tsx:46-48]()

### Data Invalidation

After mutating operations (create, update, delete), the component invalidates relevant queries:

```typescript
await Promise.all([
    utils.project.list.invalidate(),
    utils.project.get.invalidate({ projectId: editorEngine.projectId }),
]);
refetch();
```

This ensures the UI reflects the latest database state without manual refetching.

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:122-124]()

---

## Loading and Error States

### Empty States

Three empty states are handled:

1. **Loading**: Spinner with "Loading projects..." text
2. **No Projects**: Message with "Create blank project" button
3. **No Search Results**: "Try adjusting your search terms" message

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:207-241]()

### Error Handling

Project creation errors are categorized:

```typescript
if (errorMessage.includes('502') || errorMessage.includes('sandbox')) {
    toast.error('Sandbox service temporarily unavailable', {
        description: 'Please try again in a few moments...',
    });
} else {
    toast.error('Failed to create project', {
        description: errorMessage,
    });
}
```

This provides specific feedback for sandbox provisioning failures vs. general API errors.

**Sources:** [apps/web/client/src/app/projects/_components/top-bar.tsx:149-161]()

---

## Performance Optimizations

### Debouncing

Search queries are debounced with 100ms delay to reduce excessive filtering:

```typescript
useEffect(() => {
    const timer = setTimeout(() => {
        setDebouncedSearchQuery(searchQuery);
    }, 100);
    return () => clearTimeout(timer);
}, [searchQuery]);
```

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:135-141]()

### Memoization

Expensive filtering and sorting operations use `useMemo` to prevent recalculation on unrelated re-renders:

```typescript
const filteredAndSortedProjects = useMemo(() => {
    let filtered = projects;
    // ... filtering logic
    return [...filtered].sort((a, b) => /* ... */);
}, [projects, debouncedSearchQuery]);
```

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:143-157]()

### Animation

The `AnimatePresence` component from Framer Motion handles enter/exit animations for project cards with staggered delays:

```typescript
animate={{
    opacity: 1,
    y: 0,
    filter: 'blur(0px)',
    transition: {
        duration: 0.4,
        delay: (index + 1) * 0.1,
        ease: [0.25, 0.46, 0.45, 0.94],
    },
}}
```

This creates a smooth waterfall effect when projects load or filter changes.

**Sources:** [apps/web/client/src/app/projects/_components/select/index.tsx:280-346]()

---

# Page: Main Editor Workspace

# Main Editor Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx)
- [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx)
- [apps/web/client/src/app/project/[id]/_components/main.tsx](apps/web/client/src/app/project/[id]/_components/main.tsx)
- [apps/web/client/src/app/projects/page.tsx](apps/web/client/src/app/projects/page.tsx)
- [apps/web/client/src/components/store/editor/sandbox/session.ts](apps/web/client/src/components/store/editor/sandbox/session.ts)
- [apps/web/client/src/components/store/editor/sandbox/terminal.ts](apps/web/client/src/components/store/editor/sandbox/terminal.ts)
- [apps/web/client/src/components/ui/avatar-dropdown/index.tsx](apps/web/client/src/components/ui/avatar-dropdown/index.tsx)
- [apps/web/client/src/components/ui/settings-modal/with-project.tsx](apps/web/client/src/components/ui/settings-modal/with-project.tsx)

</details>



## Purpose and Scope

This page documents the main editor workspace layout and organization, including the panel system, top bar, bottom bar, and overall component structure. It explains how the workspace is assembled and how panels are positioned dynamically.

For information about the canvas and frame rendering system, see [Canvas & Frame System](#3.3). For details on user interactions and gesture handling, see [Gesture & Interaction Handling](#3.4). For project loading and initialization, see [Project Selection & Creation](#3.1).

---

## Workspace Layout Overview

The main editor workspace uses an absolute positioning system with a central canvas and surrounding panels. The layout adapts to different editor modes and panel visibility states.

```mermaid
graph TB
    Main["Main Component<br/>(Full Screen Container)"]
    Canvas["Canvas<br/>(Absolute: Full Screen)"]
    TopBar["TopBar<br/>(Absolute: top-0)"]
    LeftPanel["LeftPanel<br/>(Absolute: top-10 left-0)"]
    EditorBar["EditorBar<br/>(Absolute: Centered)"]
    RightPanel["RightPanel<br/>(Absolute: top-10 right-0)"]
    BottomBar["BottomBar<br/>(Floating Bottom Right)"]
    
    Settings["SettingsModalWithProjects<br/>(Modal Overlay)"]
    Subscription["SubscriptionModal<br/>(Modal Overlay)"]
    
    Main --> Canvas
    Main --> TopBar
    Main --> LeftPanel
    Main --> EditorBar
    Main --> RightPanel
    Main --> BottomBar
    Main --> Settings
    Main --> Subscription
    
    subgraph "Z-Index Layers"
        Canvas
        TopBar
        LeftPanel
        EditorBar
        RightPanel
        BottomBar
    end
```

**Sources:** [apps/web/client/src/app/project/[id]/_components/main.tsx:82-133]()

---

## Main Component Structure

The `Main` component serves as the root container for the entire editor workspace. It is wrapped with `TooltipProvider` and uses a full-screen flex layout with relative positioning to allow absolute-positioned children.

### Component Definition

The Main component is implemented as a MobX observer that reacts to editor state changes:

| Aspect | Implementation |
|--------|----------------|
| Component Type | Observer component using `mobx-react-lite` |
| Layout Strategy | Full-screen flex container with absolute-positioned children |
| State Management | Accesses `editorEngine` via `useEditorEngine()` hook |
| Custom Hooks | `useStartProject()`, `usePanelMeasurements()` |

**Sources:** [apps/web/client/src/app/project/[id]/_components/main.tsx:24-34]()

### Loading and Error States

Before rendering the workspace, the Main component handles project initialization states:

```mermaid
stateDiagram-v2
    [*] --> Loading
    Loading --> Error: Project fails to start
    Loading --> Ready: Project successfully loaded
    Error --> [*]: Navigate to home
    Ready --> Workspace: Render full editor
```

**Loading State:** Displays a centered spinner with "Loading project..." message while `isProjectReady` is false.

**Error State:** Shows an error message with the specific error text and a "Go to home" button that navigates to `/` using Next.js router.

**Sources:** [apps/web/client/src/app/project/[id]/_components/main.tsx:57-80]()

---

## Panel System

The editor workspace uses a three-panel layout with dynamic positioning and visibility control.

### Left Panel

The left panel is positioned absolutely at the left edge of the screen, below the top bar:

| Property | Value |
|----------|-------|
| Position | `absolute` |
| Top | `40px` (top-10) |
| Left | `0` |
| Height | `calc(100% - 40px)` |
| Z-Index | `50` |

**Reference Element:** Uses a ref (`leftPanelRef`) to measure its width for EditorBar positioning.

**Sources:** [apps/web/client/src/app/project/[id]/_components/main.tsx:91-97]()

### Right Panel

The right panel mirrors the left panel on the right side with conditional visibility:

| Property | Value |
|----------|-------|
| Position | `absolute` |
| Top | `40px` (top-10) |
| Right | `0` |
| Height | `calc(100% - 40px)` |
| Z-Index | `50` |
| Visibility | Hidden when `editorMode === EditorMode.PREVIEW` |

**Mode Sensitivity:** The right panel is hidden in preview mode to provide an unobstructed view of the canvas.

**Sources:** [apps/web/client/src/app/project/[id]/_components/main.tsx:117-126]()

### Bottom Bar

The bottom bar floats at the bottom of the workspace and contains terminal sessions and other controls:

```mermaid
graph LR
    BottomBar["BottomBar Component"]
    TerminalArea["TerminalArea"]
    RestartButton["RestartSandboxButton"]
    ToggleButton["Terminal Toggle Button"]
    Tabs["Terminal Session Tabs"]
    TerminalUI["Terminal UI (xterm.js)"]
    
    BottomBar --> TerminalArea
    TerminalArea --> RestartButton
    TerminalArea --> ToggleButton
    TerminalArea --> Tabs
    Tabs --> TerminalUI
```

The TerminalArea component manages multiple terminal sessions across different branches, displaying them in a tabbed interface. Each tab shows the session name and branch name (e.g., "server • main").

**Sources:** [apps/web/client/src/app/project/[id]/_components/main.tsx:128](), [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx:14-149]()

---

## Top Bar

The top bar spans the full width of the workspace and is positioned absolutely at the top:

| Property | Value |
|----------|-------|
| Position | `absolute` |
| Top | `0` |
| Width | `100%` |
| Height | `40px` (implied by panel top-10) |

The TopBar component contains navigation, branch controls, and project-level actions.

**Sources:** [apps/web/client/src/app/project/[id]/_components/main.tsx:87-89]()

---

## Editor Bar

The EditorBar is dynamically positioned between the left and right panels, centered horizontally:

```mermaid
graph TD
    EditorBarContainer["EditorBar Container<br/>(Pointer Events: None)"]
    EditorBarContent["EditorBar Content<br/>(Pointer Events: Auto)"]
    LeftPanel["Left Panel Width"]
    RightPanel["Right Panel Width"]
    
    LeftPanel -.measures.-> toolbarLeft["toolbarLeft offset"]
    RightPanel -.measures.-> toolbarRight["toolbarRight offset"]
    
    toolbarLeft --> EditorBarContainer
    toolbarRight --> EditorBarContainer
    EditorBarContainer --> EditorBarContent
```

### Positioning Logic

The EditorBar uses a two-layer approach:

1. **Outer Container:** Has `pointer-events: none` to allow clicks to pass through to the canvas
2. **Inner Content:** Has `pointer-events: auto` to capture interactions with the bar itself

The positioning is calculated using the `usePanelMeasurements` hook, which measures the left and right panel widths to compute available space.

**Positioning Properties:**

| Property | Value |
|----------|-------|
| Position | `absolute` |
| Top | `40px` (top-10) |
| Left | Computed `toolbarLeft` offset |
| Right | Computed `toolbarRight` offset |
| Max Width | Computed `editorBarAvailableWidth` |
| Display | `flex` with centered content |
| Z-Index | `49` (below panels, above canvas) |

**Sources:** [apps/web/client/src/app/project/[id]/_components/main.tsx:98-115]()

---

## Panel Measurement System

The `usePanelMeasurements` hook calculates dynamic offsets for the EditorBar based on panel widths:

| Measurement | Description |
|-------------|-------------|
| `toolbarLeft` | Offset from left edge (left panel width) |
| `toolbarRight` | Offset from right edge (right panel width) |
| `editorBarAvailableWidth` | Width available for EditorBar content |

The hook accepts refs to the left and right panel elements and uses their measured dimensions to compute these values.

**Sources:** [apps/web/client/src/app/project/[id]/_components/main.tsx:28-33]()

---

## Modal Overlays

The workspace includes two modal overlays that appear above all other content:

### Settings Modal

The `SettingsModalWithProjects` provides access to project settings, page configuration, and global preferences:

```mermaid
graph TB
    Modal["SettingsModalWithProjects"]
    Backdrop["Backdrop Overlay<br/>(z-50, blur)"]
    Content["Modal Content<br/>(900x700px)"]
    
    Navigation["Left Navigation"]
    Tabs["Tab Content"]
    
    ProjectTabs["Project Tabs<br/>(Site, Domain, Project, Versions)"]
    PageTabs["Page Settings Tabs<br/>(Dynamic per route)"]
    GlobalTabs["Global Tabs<br/>(Preferences, Subscription)"]
    
    Modal --> Backdrop
    Modal --> Content
    Content --> Navigation
    Content --> Tabs
    
    Navigation --> ProjectTabs
    Navigation --> PageTabs
    Navigation --> GlobalTabs
```

The modal is controlled by `stateManager.isSettingsModalOpen` and uses framer-motion for smooth entrance/exit animations.

**Sources:** [apps/web/client/src/app/project/[id]/_components/main.tsx:130](), [apps/web/client/src/components/ui/settings-modal/with-project.tsx:120-262]()

### Subscription Modal

The `SubscriptionModal` displays pricing and subscription management UI, controlled separately from the settings modal.

**Sources:** [apps/web/client/src/app/project/[id]/_components/main.tsx:131]()

---

## Workspace Initialization

The workspace initialization flow uses the `useStartProject` hook to ensure the project is ready before rendering:

```mermaid
sequenceDiagram
    participant Main
    participant useStartProject
    participant editorEngine
    participant SessionManager
    participant Provider
    
    Main->>useStartProject: Initialize project
    useStartProject->>editorEngine: Start sandbox session
    editorEngine->>SessionManager: start(sandboxId, userId)
    SessionManager->>Provider: createCodeProviderClient()
    Provider-->>SessionManager: Provider instance
    SessionManager->>SessionManager: createTerminalSessions()
    SessionManager-->>editorEngine: Session ready
    editorEngine-->>useStartProject: isProjectReady = true
    useStartProject-->>Main: Render workspace
```

**Hook Return Values:**

| Value | Type | Description |
|-------|------|-------------|
| `isProjectReady` | boolean | True when project is fully initialized |
| `error` | string \| null | Error message if initialization fails |

**Sources:** [apps/web/client/src/app/project/[id]/_components/main.tsx:27](), [apps/web/client/src/components/store/editor/sandbox/session.ts:21-71]()

---

## Global Event Handling

The Main component sets up global event handlers for workspace-level interactions:

### Wheel Event Prevention

The workspace prevents default zoom behavior from `Ctrl+Wheel` events outside the canvas container:

```mermaid
flowchart TD
    WheelEvent["Wheel Event Fired"]
    CheckModifier{"Ctrl/Meta<br/>pressed?"}
    CheckTarget{"Inside<br/>canvas?"}
    AllowDefault["Allow Default Behavior"]
    PreventDefault["preventDefault()<br/>stopPropagation()"]
    
    WheelEvent --> CheckModifier
    CheckModifier -->|No| AllowDefault
    CheckModifier -->|Yes| CheckTarget
    CheckTarget -->|Yes| AllowDefault
    CheckTarget -->|No| PreventDefault
```

This ensures that zooming only works within the canvas container (identified by `EditorAttributes.CANVAS_CONTAINER_ID`) and doesn't accidentally trigger browser zoom on panels.

**Sources:** [apps/web/client/src/app/project/[id]/_components/main.tsx:35-55]()

---

## Terminal Session Management

The bottom bar displays terminal sessions from all branches, with each session identified by a composite key:

| Component | Description |
|-----------|-------------|
| Session Key | `${branchId}-${sessionId}` format |
| Active Session | Determined by `activeBranch.id` and `activeTerminalSessionId` |
| Session Types | `CLISessionType.TASK` (dev server), `CLISessionType.TERMINAL` (interactive shell) |

Terminal sessions are created by `SessionManager.createTerminalSessions()` when a sandbox connection is established, initializing both a task session (for the dev server) and a terminal session (for user commands).

**Sources:** [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx:18-50](), [apps/web/client/src/components/store/editor/sandbox/session.ts:102-129]()

---

## Component Hierarchy Summary

```mermaid
graph TD
    Main["Main Component<br/>(Observer)"]
    TooltipProvider["TooltipProvider Wrapper"]
    FlexContainer["Flex Container<br/>(h-screen w-screen)"]
    
    Canvas["Canvas Component"]
    TopBar["TopBar Component"]
    LeftPanel["LeftPanel Component"]
    EditorBar["EditorBar Component"]
    RightPanel["RightPanel Component"]
    BottomBar["BottomBar Component"]
    
    SettingsModal["SettingsModalWithProjects"]
    SubscriptionModal["SubscriptionModal"]
    
    Main --> TooltipProvider
    TooltipProvider --> FlexContainer
    FlexContainer --> Canvas
    FlexContainer --> TopBar
    FlexContainer --> LeftPanel
    FlexContainer --> EditorBar
    FlexContainer --> RightPanel
    FlexContainer --> BottomBar
    TooltipProvider --> SettingsModal
    TooltipProvider --> SubscriptionModal
```

**Sources:** [apps/web/client/src/app/project/[id]/_components/main.tsx:82-134]()

---

# Page: Canvas & Frame System

# Canvas & Frame System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/public/onlook-preload-script.js](apps/web/client/public/onlook-preload-script.js)
- [apps/web/client/src/app/_components/hero/create.tsx](apps/web/client/src/app/_components/hero/create.tsx)
- [apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx](apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx)
- [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx](apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/file-content/code-mirror-config.ts](apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/file-content/code-mirror-config.ts)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-drag-drop.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-drag-drop.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/index.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/context-pills/input-context-pills.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/context-pills/input-context-pills.tsx)
- [apps/web/client/src/app/project/[id]/_components/top-bar/mode-toggle.tsx](apps/web/client/src/app/project/[id]/_components/top-bar/mode-toggle.tsx)
- [apps/web/client/src/app/project/[id]/_hooks/use-start-project.tsx](apps/web/client/src/app/project/[id]/_hooks/use-start-project.tsx)
- [apps/web/client/src/components/store/editor/chat/context.ts](apps/web/client/src/components/store/editor/chat/context.ts)
- [apps/web/client/src/components/store/editor/insert/index.ts](apps/web/client/src/components/store/editor/insert/index.ts)
- [apps/web/client/src/components/store/editor/state/index.ts](apps/web/client/src/components/store/editor/state/index.ts)
- [packages/ai/src/prompt/provider.ts](packages/ai/src/prompt/provider.ts)
- [packages/ai/src/tools/classes/upload-image.ts](packages/ai/src/tools/classes/upload-image.ts)
- [packages/db/src/defaults/index.ts](packages/db/src/defaults/index.ts)
- [packages/db/src/defaults/user-settings.ts](packages/db/src/defaults/user-settings.ts)
- [packages/models/src/chat/message/context.ts](packages/models/src/chat/message/context.ts)
- [packages/models/src/editor/index.ts](packages/models/src/editor/index.ts)
- [packages/ui/src/components/dropdown-menu.tsx](packages/ui/src/components/dropdown-menu.tsx)

</details>



## Purpose and Scope

The Canvas & Frame System manages the visual rendering environment where user applications are displayed and edited. It provides an iFrame-based architecture that isolates user code execution while enabling real-time DOM manipulation, element selection, and visual feedback. This document covers frame lifecycle management, viewport controls, DOM observation through the preload script, and gesture-based user interactions.

For information about code synchronization and file operations within frames, see [Sandbox Environment](#5). For details on how user interactions trigger code changes, see [Editor Engine Architecture](#4).

---

## System Architecture

```mermaid
graph TB
    subgraph "Editor Workspace"
        Canvas["Canvas Manager<br/>(editorEngine.canvas)"]
        FramesManager["Frames Manager<br/>(editorEngine.frames)"]
        OverlayManager["Overlay Manager<br/>(editorEngine.overlay)"]
    end
    
    subgraph "Frame Instance"
        Frame["Frame Object<br/>{id, branchId, url}"]
        FrameData["FrameData<br/>{frame, view}"]
        IFrameView["IFrameView<br/>DOM interaction interface"]
        GestureScreen["GestureScreen Component<br/>Mouse event handler"]
    end
    
    subgraph "User Application (iFrame)"
        IFrameElement["HTML iFrame Element"]
        PreloadScript["onlook-preload-script.js<br/>Injected observer"]
        UserDOM["User's React/Next.js App"]
        DataAttributes["data-odid<br/>data-oid<br/>data-oiid"]
    end
    
    subgraph "Communication Layer"
        Penpal["Penpal Messenger<br/>PostMessage wrapper"]
        MessageHandlers["Message Handlers<br/>onDomProcessed, etc."]
    end
    
    Canvas --> FramesManager
    FramesManager --> FrameData
    FrameData --> Frame
    FrameData --> IFrameView
    FrameData --> GestureScreen
    
    IFrameView --> IFrameElement
    IFrameElement --> PreloadScript
    PreloadScript --> UserDOM
    UserDOM --> DataAttributes
    
    PreloadScript <--> Penpal
    Penpal <--> MessageHandlers
    MessageHandlers --> FramesManager
    
    GestureScreen --> IFrameView
    GestureScreen --> OverlayManager
    
    style Canvas fill:#e1f5ff
    style PreloadScript fill:#ffe1e1
    style IFrameView fill:#fff4e1
```

**Sources:** [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:1-236](), [apps/web/client/public/onlook-preload-script.js:1-100](), [apps/web/client/src/components/store/editor/chat/context.ts:14-44]()

---

## Frame Data Model

Each frame in the canvas represents a single viewport into the user's application. The frame system maintains a hierarchical data structure:

| Component | Type | Purpose |
|-----------|------|---------|
| `Frame` | `{ id: string, branchId: string, url: string }` | Core frame identifier with branch association |
| `FrameData` | `{ frame: Frame, view: IFrameView }` | Container linking frame metadata with view interface |
| `IFrameView` | Interface | DOM interaction methods (getElementAtLoc, getActionElement, etc.) |
| `LayerNode` | `{ domId, oid, instanceId, children, parent }` | Runtime DOM hierarchy representation |

The frame's `branchId` determines which code branch is rendered, enabling multi-branch editing. The `view` property provides the interface for querying and manipulating elements within the frame.

**Sources:** [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:13-19](), [apps/web/client/src/components/store/editor/chat/context.ts:196-221]()

---

## Canvas Viewport Controls

The canvas system provides viewport transformation capabilities:

```mermaid
graph LR
    subgraph "Canvas Properties"
        Scale["scale: number<br/>Default: 0.7"]
        Position["position: {x, y}<br/>Default: {175, 100}"]
    end
    
    subgraph "Zoom Operations"
        ZoomFit["Zoom Fit<br/>Cmd+0"]
        ZoomIn["Zoom In<br/>Cmd++"]
        ZoomOut["Zoom Out<br/>Cmd+-"]
    end
    
    subgraph "Pan Operations"
        PanMode["Pan Mode<br/>Space/H key"]
        PanGesture["Mouse drag in pan mode"]
    end
    
    ZoomFit --> Scale
    ZoomFit --> Position
    ZoomIn --> Scale
    ZoomOut --> Scale
    
    PanMode --> Position
    PanGesture --> Position
    
    Scale --> Transform["CSS transform:<br/>scale() translate()"]
    Position --> Transform
```

Zoom operations modify `editorEngine.canvas.scale` by factors of 1.2 (in) or 0.8 (out). Zoom Fit resets both scale and position to defaults defined in `DefaultSettings`. Pan operations adjust `editorEngine.canvas.position` coordinates, and pan mode is activated via the Space key or Pan tool (H).

**Sources:** [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:11-28](), [packages/constants/src/index.ts (NU object)]()

---

## Preload Script Injection and DOM Observation

The `onlook-preload-script.js` is injected into every frame to enable DOM tracking:

```mermaid
graph TB
    subgraph "Frame Initialization"
        InjectScript["Inject preload script<br/>into layout files"]
        SetFrameId["window._onlookFrameId = frameId"]
        SetBranchId["window._onlookBranchId = branchId"]
    end
    
    subgraph "DOM Processing"
        TraverseDOM["TreeWalker traversal<br/>document.body"]
        AssignIds["Assign data-odid<br/>Generate if missing"]
        BuildTree["Build LayerNode tree<br/>Map<domId, LayerNode>"]
    end
    
    subgraph "Preload Script Functions"
        Pr["Pr(r)<br/>Assign/Get data-odid"]
        Qr["Qr(r)<br/>Get data-oid"]
        Gr["Gr(r)<br/>Get data-oiid"]
        pt["pt(r)<br/>Validate element"]
        zr["zr(r)<br/>Build layer tree"]
        J$["J$(r)<br/>Create LayerNode"]
    end
    
    subgraph "Communication"
        U$["U$(layerMap, rootNode)<br/>Send to parent"]
        Penpal["Penpal.onDomProcessed()"]
    end
    
    InjectScript --> SetFrameId
    SetFrameId --> SetBranchId
    SetBranchId --> TraverseDOM
    
    TraverseDOM --> pt
    pt --> AssignIds
    AssignIds --> Pr
    Pr --> BuildTree
    BuildTree --> zr
    zr --> J$
    J$ --> U$
    U$ --> Penpal
```

**Key Functions:**

- `Pr(r)` [apps/web/client/public/onlook-preload-script.js:~1400-1410](): Assigns `data-odid` (Onlook DOM ID) if not present. Returns the ID. Uses `k$()` to generate unique IDs.
- `Qr(r)`: Retrieves `data-oid` (Onlook ID, template-level identifier).
- `Gr(r)`: Retrieves `data-oiid` (Onlook Instance ID, runtime component instance identifier).
- `pt(r)`: Validates element (not in `I$` ignore list, visible, not data-onlook-ignore).
- `zr(r)`: Builds layer tree using `TreeWalker` with `NodeFilter.SHOW_ELEMENT`, creating parent-child relationships.
- `J$(r)`: Creates `LayerNode` object with `{domId, oid, instanceId, textContent, tagName, isVisible, component, frameId, children, parent}`.

The script maintains `window._onlookFrameId` and `window._onlookBranchId` globals for contextual queries. The `Wi` function is a debounced (500ms) version of the DOM processing pipeline, triggered on mutations.

**Sources:** [apps/web/client/public/onlook-preload-script.js:1-2000]()

---

## Element Querying and Coordinate Mapping

The preload script provides multiple methods for locating elements:

| Function | Purpose | Returns |
|----------|---------|---------|
| `Q(domId)` | Query element by data-odid | HTMLElement \| null |
| `Ne(domId, escape)` | Build CSS selector for domId | string |
| `Ni(domId, includeStyles)` | Get element info by domId | DomElement |
| `V$(x, y, includeStyles)` | Get element at screen coordinates | DomElement |
| `q$(x, y)` | Get element from point (with shadow DOM) | HTMLElement |
| `lr(element, includeStyles)` | Get element info with parent/rect | DomElement |

The `lr` function [apps/web/client/public/onlook-preload-script.js:~2100-2150]() constructs a comprehensive `DomElement` object including:
- `domId`, `oid`, `instanceId`, `branchId`, `frameId`
- `rect`: Bounding box from `getBoundingClientRect()`
- `parent`: Parent element's metadata
- `styles`: Optional computed/defined styles via `K$(element)`

These functions form the bridge between screen coordinates (from mouse events) and DOM elements, enabling the gesture system to translate clicks into element selections.

**Sources:** [apps/web/client/public/onlook-preload-script.js:~1300-2200](), [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:16-29]()

---

## GestureScreen Event Handling

The `GestureScreen` component overlays the frame to intercept user interactions:

```mermaid
graph TB
    subgraph "Mouse Events"
        MouseMove["onMouseMove<br/>Throttled 16ms"]
        MouseDown["onMouseDown"]
        MouseUp["onMouseUp"]
        DoubleClick["onDoubleClick"]
        DragOver["onDragOver"]
        Drop["onDrop"]
    end
    
    subgraph "Event Processing"
        GetPosition["getRelativeMousePosition()<br/>Map to frame coordinates"]
        GetElement["frameView.getElementAtLoc()<br/>Query preload script"]
        CheckMode["Check EditorMode/<br/>InsertMode"]
    end
    
    subgraph "Actions by Mode"
        DesignMode["DESIGN Mode:<br/>Select elements<br/>Show hover overlay"]
        InsertMode["INSERT Mode:<br/>Draw rect<br/>Create element"]
        PreviewMode["PREVIEW Mode:<br/>No interaction"]
        PanMode["PAN Mode:<br/>Canvas pan"]
    end
    
    MouseMove --> GetPosition
    MouseDown --> GetPosition
    GetPosition --> GetElement
    GetElement --> CheckMode
    
    CheckMode --> DesignMode
    CheckMode --> InsertMode
    CheckMode --> PreviewMode
    CheckMode --> PanMode
    
    DesignMode --> ElementsManager["editorEngine.elements"]
    DesignMode --> OverlayManager["editorEngine.overlay"]
    InsertMode --> InsertManager["editorEngine.insert"]
```

**Event Flow:**

1. **MouseMove** [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:97-117](): Throttled to 16ms, calls `handleMouseEvent` with `MouseAction.MOVE`. In DESIGN mode, triggers `editorEngine.elements.mouseover()` and conditionally shows measurement overlay if Alt key is pressed.

2. **MouseDown** [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:139-149](): In DESIGN/CODE mode, calls `editorEngine.elements.click()` or `.shiftClick()` for multi-selection. In INSERT mode, starts drawing via `editorEngine.insert.start()`.

3. **DoubleClick** [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:132-137](): Opens code block via `editorEngine.ide.openCodeBlock(el.oid)` if element has OID.

4. **Drop** [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:166-202](): Handles dropped images via `editorEngine.insert.insertDroppedImage()` or elements via `editorEngine.insert.insertDroppedElement()`. Parses JSON from drag data transfer to determine drop type.

The `getRelativeMousePosition` helper [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:20-29]() transforms global mouse coordinates to frame-relative coordinates, accounting for canvas scale and pan transformations.

**Sources:** [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:13-236]()

---

## Insert Operations and Drawing Mode

Insert mode enables users to draw new elements directly on the canvas:

```mermaid
graph TB
    subgraph "Insert Lifecycle"
        Start["insert.start(e)<br/>Record drawOrigin"]
        Draw["insert.draw(e)<br/>Update insertRect"]
        End["insert.end(e, view)<br/>Create element"]
    end
    
    subgraph "InsertMode Types"
        InsertDiv["INSERT_DIV<br/>Draw div with bg color"]
        InsertText["INSERT_TEXT<br/>Draw p tag"]
        InsertImage["INSERT_IMAGE<br/>Drag image from panel"]
    end
    
    subgraph "Element Creation"
        GetRect["getDrawRect()<br/>Calculate dimensions"]
        GetLocation["view.getInsertLocation()<br/>Find parent"]
        CreateAction["createInsertAction()<br/>Build ActionElement"]
        RunAction["editorEngine.action.run()"]
    end
    
    Start --> Draw
    Draw --> End
    
    InsertDiv --> Start
    InsertText --> Start
    InsertImage --> Drop["onDrop handler"]
    
    End --> GetRect
    End --> GetLocation
    GetLocation --> CreateAction
    CreateAction --> RunAction
```

The `InsertManager` [apps/web/client/src/components/store/editor/insert/index.ts:27-58]() maintains `isDrawing` state and `drawOrigin`. During drawing, `updateInsertRect` [apps/web/client/src/components/store/editor/insert/index.ts:101-114]() renders a visual preview in the overlay.

**Default Properties:**

| InsertMode | Tag | Default Styles |
|------------|-----|----------------|
| INSERT_TEXT | `p` | fontSize: 20px, lineHeight: 24px, color: #000000 |
| INSERT_DIV | `div` | width/height: 100px, backgroundColor: colors.blue[100] |
| INSERT_IMAGE | `img` | width/height from DefaultSettings.IMAGE_DIMENSION |

The insertion flow:
1. `insertElement()` calls `createInsertAction()` [apps/web/client/src/components/store/editor/insert/index.ts:158-226]()
2. Generates unique `domId` via `createDomId()` and `oid` via `createOid()`
3. Queries `frameView.getInsertLocation()` to find parent and insertion index
4. Constructs `ActionElement` with attributes: `data-odid`, `data-oid`, `data-onlook-inserted`
5. Dispatches `InsertElementAction` through action system

**Sources:** [apps/web/client/src/components/store/editor/insert/index.ts:27-226](), [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:139-158]()

---

## Editor Modes and Frame Interaction

The editor supports four primary modes that affect frame interaction behavior:

```mermaid
graph LR
    subgraph "EditorMode Enum"
        Design["DESIGN<br/>Cmd+1"]
        Code["CODE<br/>Cmd+2"]
        Preview["PREVIEW<br/>Cmd+3"]
        Pan["PAN<br/>Space/H"]
    end
    
    subgraph "Frame Interaction"
        DesignInt["GestureScreen visible<br/>Element selection enabled<br/>Overlay active"]
        CodeInt["GestureScreen visible<br/>Element selection enabled<br/>Code panel focus"]
        PreviewInt["GestureScreen hidden<br/>No interaction<br/>User app functional"]
        PanInt["GestureScreen visible<br/>Canvas pan enabled<br/>No element selection"]
    end
    
    Design --> DesignInt
    Code --> CodeInt
    Preview --> PreviewInt
    Pan --> PanInt
```

**Mode Configuration:**

- **DESIGN** [packages/models/src/editor/index.ts:8](): Primary editing mode. GestureScreen captures all mouse events, elements are selectable, overlay displays selection rectangles and measurements. Left panel shows design tools.

- **CODE** [packages/models/src/editor/index.ts:9](): Code-first editing. Element selection remains active but left panel switches to code editor. Double-click opens code block for selected element.

- **PREVIEW** [packages/models/src/editor/index.ts:10](): User testing mode. GestureScreen is hidden [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:207-209](), allowing full interaction with the user's application without editor interference.

- **PAN** [packages/models/src/editor/index.ts:11](): Canvas navigation mode. Activated via Space key or H hotkey. Disables element selection, enables canvas position dragging.

Mode transitions are handled via `editorEngine.state.editorMode` [apps/web/client/src/components/store/editor/state/index.ts:20]() observable property. The `GestureScreen` component reactively updates its className and event handling based on current mode [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:204-213]().

**Sources:** [packages/models/src/editor/index.ts:7-12](), [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:30-40](), [apps/web/client/src/components/store/editor/state/index.ts:12-58]()

---

## Frame Screenshot Capability

Frames expose a screenshot API for AI context generation:

```typescript
// IFrameView interface method
captureScreenshot(): Promise<{ data: string, mimeType: string }>
```

The screenshot flow [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx:308-362]():
1. Iterate through `editorEngine.frames.getAll().filter(f => !!f.view)`
2. Call `frame.view.captureScreenshot()` on each frame with a view
3. Convert screenshot data to base64 JPEG/PNG
4. Package as `ImageMessageContext` with `source: 'external'`, `displayName: 'Screenshot'`
5. Add to chat context via `editorEngine.chat.context.addContexts()`

Screenshots are automatically limited to 5 images per conversation via `validateImageLimit()` helper. This enables users to provide visual context to AI by capturing the current state of their application.

**Sources:** [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx:308-362]()

---

## Frame Lifecycle and Initialization

Frame initialization occurs during project startup:

```mermaid
graph TB
    subgraph "Project Initialization"
        FetchCanvas["api.userCanvas.getWithFrames.useQuery()"]
        ApplyCanvas["editorEngine.canvas.applyCanvas()"]
        ApplyFrames["editorEngine.frames.applyFrames()"]
    end
    
    subgraph "Frame Setup"
        CreateIFrame["Create HTML iframe element"]
        InjectPreload["Inject preload script<br/>into layout files"]
        EstablishComm["Establish Penpal connection"]
        WaitForDOM["Wait for DOMContentLoaded"]
    end
    
    subgraph "Initial DOM Processing"
        ProcessDOM["Preload script processes DOM"]
        SendLayerMap["Send layer map to parent"]
        UpdateFrameState["Update FrameData with view"]
    end
    
    FetchCanvas --> ApplyCanvas
    FetchCanvas --> ApplyFrames
    ApplyFrames --> CreateIFrame
    CreateIFrame --> InjectPreload
    InjectPreload --> EstablishComm
    EstablishComm --> WaitForDOM
    WaitForDOM --> ProcessDOM
    ProcessDOM --> SendLayerMap
    SendLayerMap --> UpdateFrameState
```

The `useStartProject` hook [apps/web/client/src/app/project/[id]/_hooks/use-start-project.tsx:25-153]() orchestrates initialization with three readiness checks:
- `canvas`: Canvas configuration loaded
- `conversations`: Chat history loaded
- `sandbox`: Sandbox connection established

Frames are associated with branches via `frame.branchId`, enabling multi-branch editing where different frames can display different code versions simultaneously. The frame's URL is derived from the sandbox dev server for the corresponding branch.

**Sources:** [apps/web/client/src/app/project/[id]/_hooks/use-start-project.tsx:25-79](), [apps/web/client/src/components/store/editor/chat/context.ts:196-221]()

---

## Multi-Frame Management

The frames system supports multiple simultaneous viewports:

| Operation | Method | Purpose |
|-----------|--------|---------|
| Get frame | `frames.get(frameId)` | Retrieve FrameData by ID |
| Get all frames | `frames.getAll()` | List all active frames |
| Select frames | `frames.select([frame], shiftKey)` | Multi-select with Shift key |
| Duplicate frame | `frames.duplicateSelected()` | Clone selected frame |
| Delete frame | `frames.deleteSelected()` | Remove selected frame |
| Check can delete | `frames.canDelete()` | Validate deletion allowed |
| Check can duplicate | `frames.canDuplicate()` | Validate duplication allowed |

Frame selection integrates with hotkeys:
- `Backspace`/`Delete`: Delete selected frames if no elements selected [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:67-74]()
- `Cmd+D`: Duplicate selected frames if no elements selected [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:84-91]()

When selecting elements via GestureScreen, clicking the body tag selects the frame itself rather than body element [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:63-66](). This enables frame-level operations while editing.

**Sources:** [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:67-91](), [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:63-66]()

---

# Page: Gesture & Interaction Handling

# Gesture & Interaction Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx](apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx)
- [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx](apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/file-content/code-mirror-config.ts](apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/file-content/code-mirror-config.ts)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-drag-drop.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-drag-drop.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/index.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/top-bar/mode-toggle.tsx](apps/web/client/src/app/project/[id]/_components/top-bar/mode-toggle.tsx)
- [apps/web/client/src/components/store/editor/insert/index.ts](apps/web/client/src/components/store/editor/insert/index.ts)
- [apps/web/client/src/components/store/editor/state/index.ts](apps/web/client/src/components/store/editor/state/index.ts)
- [packages/models/src/editor/index.ts](packages/models/src/editor/index.ts)
- [packages/ui/src/components/dropdown-menu.tsx](packages/ui/src/components/dropdown-menu.tsx)

</details>



**Purpose**: This document describes the mouse and keyboard interaction systems in the Onlook editor. It covers gesture recognition, event handling, hotkey configuration, and the state management that coordinates user interactions with the canvas. This system acts as the primary input layer between users and the editor engine.

**Scope**: This page focuses on input capture and interaction patterns. For information about the overall editor workspace layout, see [Main Editor Workspace](#3.2). For canvas rendering and frame display, see [Canvas & Frame System](#3.3). For the underlying state management architecture, see [State Management & Editor Modes](#4.1).

---

## Architecture Overview

The gesture and interaction system consists of three primary layers: **event capture**, **hotkey routing**, and **state coordination**. The `GestureScreen` component overlays each canvas frame to capture mouse events, while the `HotkeysArea` component provides a global keyboard shortcut system. Both systems communicate with the `EditorEngine` to trigger actions and update state.

```mermaid
graph TB
    subgraph "Input Layer"
        MOUSE["Mouse Events<br/>(GestureScreen)"]
        KEYBOARD["Keyboard Events<br/>(HotkeysArea)"]
        DRAG["Drag & Drop Events"]
    end
    
    subgraph "Processing Layer"
        THROTTLE["Throttled Event Handler<br/>throttledMouseMove"]
        MOUSE_HANDLER["handleMouseEvent"]
        HOTKEY_HANDLER["react-hotkeys-hook"]
    end
    
    subgraph "Editor Engine Layer"
        STATE_MGR["StateManager<br/>editorMode<br/>insertMode<br/>isDragSelecting"]
        ELEMENTS_MGR["ElementsManager<br/>mouseover()<br/>click()<br/>shiftClick()"]
        INSERT_MGR["InsertManager<br/>start()<br/>draw()<br/>end()"]
        OVERLAY_MGR["OverlayManager<br/>showMeasurement()<br/>updateInsertRect()"]
        FRAMES_MGR["FramesManager<br/>select()"]
    end
    
    subgraph "Frame View Layer"
        FRAME_VIEW["IFrameView<br/>getElementAtLoc()<br/>getInsertLocation()"]
    end
    
    MOUSE --> THROTTLE
    MOUSE --> MOUSE_HANDLER
    KEYBOARD --> HOTKEY_HANDLER
    DRAG --> MOUSE_HANDLER
    
    THROTTLE --> MOUSE_HANDLER
    
    MOUSE_HANDLER --> ELEMENTS_MGR
    MOUSE_HANDLER --> INSERT_MGR
    MOUSE_HANDLER --> OVERLAY_MGR
    MOUSE_HANDLER --> FRAMES_MGR
    
    HOTKEY_HANDLER --> STATE_MGR
    HOTKEY_HANDLER --> INSERT_MGR
    HOTKEY_HANDLER --> ELEMENTS_MGR
    
    MOUSE_HANDLER --> STATE_MGR
    INSERT_MGR --> STATE_MGR
    INSERT_MGR --> OVERLAY_MGR
    
    ELEMENTS_MGR --> FRAME_VIEW
    INSERT_MGR --> FRAME_VIEW
```

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:1-236](), [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:1-134](), [apps/web/client/src/components/store/editor/state/index.ts:1-58]()

---

## Mouse Event System

### GestureScreen Component

The `GestureScreen` component is an invisible overlay that captures all mouse interactions on a canvas frame. It renders as an absolutely-positioned transparent div that covers the entire frame viewport.

| Event Type | Handler | Primary Actions |
|------------|---------|-----------------|
| `onMouseMove` | `throttledMouseMove` | Element hover, measurement display, drawing |
| `onMouseDown` | `handleMouseDown` | Element selection, insert mode start, text editing |
| `onMouseUp` | `handleMouseUp` | Complete drawing operation |
| `onDoubleClick` | `handleDoubleClick` | Open code panel for element |
| `onClick` | `handleClick` | Select frame |
| `onMouseOut` | `handleMouseOut` | Clear hover state |
| `onDragOver` | `handleDragOver` | Update hover during drag |
| `onDrop` | `handleDrop` | Insert dragged element/image |

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:13-236]()

### Event Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant GestureScreen
    participant throttledMouseMove
    participant handleMouseEvent
    participant EditorEngine
    participant FrameView
    participant ElementsManager
    
    User->>GestureScreen: Mouse Move
    GestureScreen->>throttledMouseMove: onMouseMove(e)
    
    Note over throttledMouseMove: Throttled to 16ms (~60fps)
    
    alt Not drag selecting & valid mode
        throttledMouseMove->>handleMouseEvent: action=MOVE
        handleMouseEvent->>GestureScreen: getRelativeMousePosition(e)
        GestureScreen-->>handleMouseEvent: ElementPosition
        handleMouseEvent->>FrameView: getElementAtLoc(x, y, shouldGetStyle)
        FrameView-->>handleMouseEvent: DomElement
        handleMouseEvent->>ElementsManager: mouseover(el)
        
        alt Alt key pressed
            handleMouseEvent->>EditorEngine: overlay.showMeasurement()
        else Alt key not pressed
            handleMouseEvent->>EditorEngine: overlay.removeMeasurement()
        end
    else Insert mode drawing
        throttledMouseMove->>EditorEngine: insert.draw(e)
    end
```

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:31-117]()

### Mouse Action Types

The `handleMouseEvent` function routes mouse actions through a switch statement based on the `MouseAction` enum:

**MOVE Action** ([gesture.tsx:52-61]()):
- Triggers `editorEngine.elements.mouseover(el)` to update hover state
- Shows measurement overlay when Alt key is pressed
- Skipped during drag selection (`isDragSelecting` flag)

**MOUSE_DOWN Action** ([gesture.tsx:62-78]()):
- Handles element selection and multi-selection with Shift key
- Ignores `<body>` clicks (selects frame instead)
- Ignores right-clicks (button === 2)
- Ends text editing mode if active

**DOUBLE_CLICK Action** ([gesture.tsx:80-87]()):
- Opens code panel to element's source location via `editorEngine.ide.openCodeBlock(el.oid)`
- Requires valid OID (Onlook ID) on element
- Displays error toast if OID not found

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:31-95](), [packages/models/src/editor/index.ts:49-53]()

### Event Throttling

Mouse move events are throttled using lodash's `throttle` function with a 16ms delay (~60fps) to prevent performance degradation during rapid mouse movement:

```
const throttledMouseMove = useMemo(() =>
    throttle(async (e: React.MouseEvent<HTMLDivElement>) => {
        // Skip hover events during drag selection
        if (editorEngine.state.isDragSelecting) {
            return;
        }
        // ... processing logic
    }, 16),
    [dependencies]
);
```

The throttle is cancelled on component unmount to prevent memory leaks.

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:97-123]()

---

## Keyboard Shortcuts System

### HotkeysArea Component

The `HotkeysArea` component wraps the canvas and defines global keyboard shortcuts using the `react-hotkeys-hook` library. It registers all hotkeys when mounted and automatically handles cleanup on unmount.

#### Mode Switching Hotkeys

| Hotkey | Target Mode | Description |
|--------|-------------|-------------|
| `Hotkey.SELECT.command` | `EditorMode.DESIGN` | Enter design/select mode |
| `Hotkey.CODE.command` | `EditorMode.CODE` | Enter code editing mode |
| `Hotkey.PREVIEW.command` | `EditorMode.PREVIEW` | Enter preview mode |
| `Hotkey.PAN.command` | `EditorMode.PAN` | Enter pan mode |
| `Space` (keydown) | `EditorMode.PAN` | Temporary pan while held |
| `Space` (keyup) | `EditorMode.DESIGN` | Return to design on release |
| `Escape` | `EditorMode.DESIGN` | Cancel current mode |
| `mod+1` | `EditorMode.DESIGN` | Quick switch to design |
| `mod+2` | `EditorMode.CODE` | Quick switch to code |
| `mod+3` | `EditorMode.PREVIEW` | Quick switch to preview |

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:30-45](), [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:54-55]()

#### Action Hotkeys

| Category | Hotkey | Action | Method Called |
|----------|--------|--------|---------------|
| **Undo/Redo** | `Hotkey.UNDO.command` | Undo last action | `editorEngine.action.undo()` |
| | `Hotkey.REDO.command` | Redo action | `editorEngine.action.redo()` |
| **Element Operations** | `Enter` | Edit text | `editorEngine.text.editSelectedElement()` |
| | `Backspace/Delete` | Delete selected | `editorEngine.elements.delete()` |
| **Copy/Paste** | `Hotkey.COPY.command` | Copy elements | `editorEngine.copy.copy()` |
| | `Hotkey.PASTE.command` | Paste elements | `editorEngine.copy.paste()` |
| | `Hotkey.CUT.command` | Cut elements | `editorEngine.copy.cut()` |
| | `Hotkey.DUPLICATE.command` | Duplicate | `editorEngine.copy.duplicate()` |
| **Grouping** | `Hotkey.GROUP.command` | Group elements | `editorEngine.group.groupSelectedElements()` |
| | `Hotkey.UNGROUP.command` | Ungroup | `editorEngine.group.ungroupSelectedElement()` |
| **Layer Movement** | `Hotkey.MOVE_LAYER_UP.command` | Move layer up | `editorEngine.move.moveSelected('up')` |
| | `Hotkey.MOVE_LAYER_DOWN.command` | Move layer down | `editorEngine.move.moveSelected('down')` |
| **Canvas Zoom** | `Hotkey.ZOOM_FIT.command` | Reset zoom | Set scale to `DefaultSettings.SCALE` |
| | `Hotkey.ZOOM_IN.command` | Zoom in | Multiply scale by 1.2 |
| | `Hotkey.ZOOM_OUT.command` | Zoom out | Multiply scale by 0.8 |
| **AI Chat** | `Hotkey.ADD_AI_CHAT.command` | Focus chat input | `editorEngine.chat.focusChatInput()` |
| | `Hotkey.NEW_AI_CHAT.command` | New conversation | `editorEngine.chat.conversation.startNewConversation()` |
| | `Hotkey.CHAT_MODE_TOGGLE.command` | Toggle preview | Switch between DESIGN and PREVIEW |
| **Other** | `Alt` (keydown) | Show measurements | `editorEngine.overlay.showMeasurement()` |
| | `Alt` (keyup) | Hide measurements | `editorEngine.overlay.removeMeasurement()` |
| | `Hotkey.SHOW_HOTKEYS.command` | Toggle help | Toggle `editorEngine.state.hotkeysOpen` |

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:11-127]()

### Hotkey Registration Pattern

All hotkeys follow a consistent pattern using the `useHotkeys` hook:

```
useHotkeys(
    Hotkey.EXAMPLE.command,
    () => {
        // Action handler
        editorEngine.someAction();
    },
    { preventDefault: true }  // Optional config
);
```

The `preventDefault: true` option prevents browser default behavior for shortcuts that might conflict with browser actions (e.g., `Cmd+S` for save).

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:8-133]()

---

## Editor Modes & State Management

### EditorMode Enum

The `EditorMode` enum defines the primary interaction modes:

| Mode | Value | Description |
|------|-------|-------------|
| `DESIGN` | `'design'` | Default mode for selecting and editing elements |
| `CODE` | `'code'` | Code editing mode with direct file access |
| `PREVIEW` | `'preview'` | Preview mode with no overlays or interactions |
| `PAN` | `'pan'` | Canvas panning mode (temporary or persistent) |

**Sources**: [packages/models/src/editor/index.ts:7-12]()

### InsertMode Enum

The `InsertMode` enum defines modes for creating new elements:

| Mode | Value | Description |
|------|-------|-------------|
| `INSERT_TEXT` | `'insert-text'` | Drawing text elements |
| `INSERT_DIV` | `'insert-div'` | Drawing div containers |
| `INSERT_IMAGE` | `'insert-image'` | Dragging/dropping images |

**Sources**: [packages/models/src/editor/index.ts:14-18]()

### StateManager Properties

The `StateManager` class ([state/index.ts:12-58]()) maintains UI state flags:

| Property | Type | Description |
|----------|------|-------------|
| `editorMode` | `EditorMode` | Current editor mode (default: `DESIGN`) |
| `insertMode` | `InsertMode \| null` | Current insert mode or null |
| `isDragSelecting` | `boolean` | True during multi-element drag selection |
| `canvasPanning` | `boolean` | True during canvas pan operation |
| `_canvasScrolling` | `boolean` | True during canvas scroll (auto-reset after 150ms) |
| `hotkeysOpen` | `boolean` | True when hotkey help dialog is open |
| `leftPanelLocked` | `boolean` | True when left panel is locked open |

The `shouldHideOverlay` computed property returns `true` when `_canvasScrolling` or `canvasPanning` is active, hiding selection overlays during scroll/pan for performance.

**Sources**: [apps/web/client/src/components/store/editor/state/index.ts:12-49]()

### Mode Coordination

```mermaid
stateDiagram-v2
    [*] --> DESIGN
    
    DESIGN --> CODE: Hotkey.CODE or mod+2
    DESIGN --> PREVIEW: Hotkey.PREVIEW or mod+3
    DESIGN --> PAN: Hotkey.PAN or Space(down)
    DESIGN --> INSERT_DIV: Hotkey.INSERT_DIV
    DESIGN --> INSERT_TEXT: Hotkey.INSERT_TEXT
    DESIGN --> INSERT_IMAGE: Drag image from panel
    
    CODE --> DESIGN: Hotkey.SELECT or mod+1 or Escape
    CODE --> PREVIEW: Hotkey.PREVIEW or mod+3
    
    PREVIEW --> DESIGN: Hotkey.SELECT or mod+1
    PREVIEW --> CODE: Hotkey.CODE or mod+2
    
    PAN --> DESIGN: Space(up) or Hotkey.SELECT
    
    INSERT_DIV --> DESIGN: Mouse up or Escape
    INSERT_TEXT --> DESIGN: Mouse up or Escape
    INSERT_IMAGE --> DESIGN: Drop complete or Escape
    
    state DESIGN {
        [*] --> idle
        idle --> hovering: Mouse move
        hovering --> selected: Mouse down
        selected --> editing: Double click
    }
```

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:30-55](), [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:139-158]()

---

## Insert & Drawing System

### InsertManager Class

The `InsertManager` ([insert/index.ts:27-509]()) handles creating new elements by drawing rectangles on the canvas. It maintains drawing state and coordinates with the overlay system.

#### Drawing State Machine

| State | Property | Description |
|-------|----------|-------------|
| `isDrawing` | `boolean` | True between mouse down and mouse up |
| `drawOrigin` | `ElementPosition \| undefined` | Starting point of draw operation |

#### Drawing Flow

```mermaid
sequenceDiagram
    participant User
    participant GestureScreen
    participant InsertManager
    participant OverlayManager
    participant EditorEngine
    
    Note over User: User presses INSERT_DIV hotkey
    User->>EditorEngine: state.insertMode = INSERT_DIV
    
    Note over User: User mouse down on canvas
    User->>GestureScreen: onMouseDown(e)
    GestureScreen->>InsertManager: start(e)
    InsertManager->>InsertManager: isDrawing = true<br/>drawOrigin = {x, y}
    InsertManager->>OverlayManager: updateInsertRect(origin)
    
    Note over User: User drags mouse
    User->>GestureScreen: onMouseMove(e)
    GestureScreen->>InsertManager: draw(e)
    InsertManager->>InsertManager: Calculate current rect
    InsertManager->>OverlayManager: updateInsertRect(currentPos)
    
    Note over User: User releases mouse
    User->>GestureScreen: onMouseUp(e)
    GestureScreen->>InsertManager: end(e, frameView)
    InsertManager->>InsertManager: isDrawing = false
    InsertManager->>OverlayManager: updateInsertRect(null)
    InsertManager->>InsertManager: createInsertAction()
    InsertManager->>EditorEngine: action.run(InsertElementAction)
    EditorEngine->>EditorEngine: state.editorMode = DESIGN
```

**Sources**: [apps/web/client/src/components/store/editor/insert/index.ts:60-99](), [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:139-158]()

#### Insert Action Creation

The `createInsertAction` method ([insert/index.ts:158-226]()) builds an `InsertElementAction` with:

1. **Location**: Retrieved via `frameView.getInsertLocation(x, y)` - determines parent element and insertion index
2. **Element Properties**:
   - `domId`: Generated via `createDomId()`
   - `oid`: Generated via `createOid()`
   - `tagName`: `'p'` for `INSERT_TEXT`, `'div'` for `INSERT_DIV`
   - `styles`: Width/height from drawn rectangle, plus default styles
   - `attributes`: Includes `data-onlook-dom-id`, `data-onlook-id`, and `data-onlook-inserted` markers
3. **Targets**: Array with single target containing `frameId`, `branchId`, `domId`, and `oid`

**Sources**: [apps/web/client/src/components/store/editor/insert/index.ts:158-226]()

### Default Element Properties

The `getDefaultProperties` method ([insert/index.ts:33-58]()) defines initial styles for inserted elements:

| Insert Mode | Tag | Default Styles |
|-------------|-----|----------------|
| `INSERT_TEXT` | `p` | `fontSize: '20px'`<br/>`lineHeight: '24px'`<br/>`color: '#000000'` |
| `INSERT_DIV` | `div` | `width: '100px'`<br/>`height: '100px'`<br/>`backgroundColor: colors.blue[100]` |

**Sources**: [apps/web/client/src/components/store/editor/insert/index.ts:33-58]()

---

## Drag & Drop Operations

### Element Drag & Drop

The `handleDrop` function ([gesture.tsx:166-202]()) processes dropped elements from the design panel:

1. **Prevent Default**: Stops browser's default drop behavior
2. **Extract Data**: Parses `application/json` data from `e.dataTransfer`
3. **Route by Type**:
   - **Image**: Calls `editorEngine.insert.insertDroppedImage(frameData, dropPosition, properties, e.altKey)`
   - **Element**: Calls `editorEngine.insert.insertDroppedElement(frameData, dropPosition, properties)`
4. **Reset State**: Sets `editorMode` to `DESIGN` and clears `insertMode`

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:166-202]()

### Image Drag & Drop

The image drag system ([use-image-drag-drop.tsx:6-113]()) provides specialized handlers:

#### onImageDragStart

Sets `insertMode` to `INSERT_IMAGE` and disables pointer events on all frames to prevent interference during drag:

```
frame.view.style.pointerEvents = 'none';
```

**Sources**: [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-drag-drop.tsx:45-69]()

#### Image Drop Processing

The `insertDroppedImage` method ([insert/index.ts:228-270]()) handles three scenarios:

1. **Target is `<img>` tag**: Updates `src` attribute via remove + insert action sequence
2. **Target supports background + Alt key held**: Sets `backgroundImage` CSS property with `url()` value
3. **Default**: Inserts new `<img>` element at drop position

**Sources**: [apps/web/client/src/components/store/editor/insert/index.ts:228-449]()

### Drag State Management

The `useImageDragDrop` hook tracks drag state with the `isDragging` flag and `data-dragging-image` attribute on the drop zone. It validates dropped files by checking `e.dataTransfer.types` for image MIME types or file URLs.

**Sources**: [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-drag-drop.tsx:28-43]()

---

## Interaction Patterns

### Multi-Selection with Shift

When Shift key is held during click, `GestureScreen` calls `editorEngine.elements.shiftClick(el)` instead of `click([el])`. This toggles element membership in the selection set without clearing existing selections.

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:74-78]()

### Alt Key Measurement Display

Holding Alt while moving the mouse displays distance measurements between the hovered element and selected elements. This is toggled via:
- **Keydown**: `editorEngine.overlay.showMeasurement()`
- **Keyup**: `editorEngine.overlay.removeMeasurement()`
- **Mouse move**: Checked via `e.altKey` in `handleMouseEvent`

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:54-60](), [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:56-57]()

### Right-Click Menu

The `GestureScreen` is wrapped in a `RightClickMenu` component that provides context menu options for selected elements. Right-clicks (button === 2) are filtered out in the mouse down handler to prevent element deselection.

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:68-70](), [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:220-235]()

### Hover State Cleanup

Mouse leave and mouse out events trigger cleanup:
- `handleMouseOut`: Clears hovered element and removes hover rect from overlay
- `onMouseLeave`: Triggers `handleMouseUp` to complete any in-progress operations

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:215-218](), [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:226]()

### Cursor Styling

The `GestureScreen` applies dynamic cursor classes based on `insertMode`:

```
className={cn(
    'absolute inset-0 bg-transparent',
    editorEngine.state.insertMode === InsertMode.INSERT_DIV && 'cursor-crosshair',
    editorEngine.state.insertMode === InsertMode.INSERT_TEXT && 'cursor-text',
)}
```

The screen is hidden when `editorMode` is `PREVIEW` and not resizing.

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:204-213]()

### Frame-Only Selection

Clicking the `<body>` element selects the frame itself rather than the body element:

```
if (el.tagName.toLocaleLowerCase() === 'body') {
    editorEngine.frames.select([frame], e.shiftKey);
    return;
}
```

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:63-66]()

---

# Page: Editor Engine Architecture

# Editor Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx)
- [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx)
- [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx](apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx)
- [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx](apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/file-content/code-mirror-config.ts](apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/file-content/code-mirror-config.ts)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-drag-drop.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-drag-drop.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/index.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/main.tsx](apps/web/client/src/app/project/[id]/_components/main.tsx)
- [apps/web/client/src/app/project/[id]/_components/top-bar/mode-toggle.tsx](apps/web/client/src/app/project/[id]/_components/top-bar/mode-toggle.tsx)
- [apps/web/client/src/app/projects/page.tsx](apps/web/client/src/app/projects/page.tsx)
- [apps/web/client/src/components/store/editor/insert/index.ts](apps/web/client/src/components/store/editor/insert/index.ts)
- [apps/web/client/src/components/store/editor/sandbox/session.ts](apps/web/client/src/components/store/editor/sandbox/session.ts)
- [apps/web/client/src/components/store/editor/sandbox/terminal.ts](apps/web/client/src/components/store/editor/sandbox/terminal.ts)
- [apps/web/client/src/components/store/editor/state/index.ts](apps/web/client/src/components/store/editor/state/index.ts)
- [apps/web/client/src/components/ui/avatar-dropdown/index.tsx](apps/web/client/src/components/ui/avatar-dropdown/index.tsx)
- [apps/web/client/src/components/ui/settings-modal/with-project.tsx](apps/web/client/src/components/ui/settings-modal/with-project.tsx)
- [packages/models/src/editor/index.ts](packages/models/src/editor/index.ts)
- [packages/ui/src/components/dropdown-menu.tsx](packages/ui/src/components/dropdown-menu.tsx)

</details>



## Purpose and Scope

This document describes the **EditorEngine** architecture, which serves as the central state management system for the Onlook visual editor. The EditorEngine coordinates all editor operations using MobX observables, managing state, user interactions, sandbox connections, and file system operations.

This page focuses on the EditorEngine's structure, manager hierarchy, and state management patterns. For details about the file system layer and synchronization, see [File System & Sync Engine](#5.1). For information about UI components that consume this state, see [Main Editor Interface](#3.2).

---

## Architecture Overview

The EditorEngine implements a hierarchical manager pattern where a central `EditorEngine` store coordinates specialized manager classes. Each manager handles a specific domain of functionality (state, branches, sandboxes, elements, actions, etc.) while maintaining observable state through MobX.

### EditorEngine Manager Hierarchy

```mermaid
graph TB
    EditorEngine["EditorEngine<br/>(Central Store)"]
    
    subgraph "Core Managers"
        StateManager["StateManager<br/>editorMode, insertMode<br/>UI state flags"]
        BranchManager["BranchManager<br/>Multi-branch workflow"]
        ActionManager["ActionManager<br/>Undo/redo stack"]
        ElementsManager["ElementsManager<br/>Selection, hover"]
    end
    
    subgraph "Per-Branch Managers"
        SandboxManager["SandboxManager<br/>Branch-specific sandbox"]
        SessionManager["SessionManager<br/>CodeProvider connection"]
        GitManager["GitManager<br/>Git operations"]
        ErrorManager["ErrorManager<br/>Terminal errors"]
    end
    
    subgraph "File System Layer"
        CodeFileSystem["CodeFileSystem<br/>JSX processing + OIDs"]
        CodeProviderSync["CodeProviderSync<br/>Bidirectional sync"]
    end
    
    subgraph "Feature Managers"
        InsertManager["InsertManager<br/>Element insertion"]
        OverlayManager["OverlayManager<br/>Visual overlays"]
        FramesManager["FramesManager<br/>IFrame management"]
        ChatManager["ChatManager<br/>AI conversation"]
    end
    
    EditorEngine --> StateManager
    EditorEngine --> BranchManager
    EditorEngine --> ActionManager
    EditorEngine --> ElementsManager
    EditorEngine --> InsertManager
    EditorEngine --> OverlayManager
    EditorEngine --> FramesManager
    EditorEngine --> ChatManager
    
    BranchManager --> SandboxManager
    SandboxManager --> SessionManager
    SandboxManager --> GitManager
    SandboxManager --> ErrorManager
    SandboxManager --> CodeFileSystem
    
    SessionManager --> CodeProviderSync
    CodeProviderSync --> CodeFileSystem
```

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:1-224](), [apps/web/client/src/components/store/editor/state/index.ts:1-58]()

---

## EditorEngine Core Structure

The `EditorEngine` serves as the root MobX store, instantiating and coordinating all manager classes. It implements the `makeAutoObservable` pattern to ensure all properties and methods are reactive.

### Key Responsibilities

| Responsibility | Manager | Description |
|---------------|---------|-------------|
| **Editor Modes** | `StateManager` | Manages `EditorMode` (DESIGN, CODE, PREVIEW, PAN) and `InsertMode` |
| **Multi-Branch** | `BranchManager` | Coordinates multiple sandbox instances per branch |
| **Sandbox Connection** | `SandboxManager` | Per-branch sandbox, session, and file system management |
| **File Operations** | `CodeFileSystem` | JSX processing, OID injection, metadata indexing |
| **Synchronization** | `CodeProviderSync` | Bidirectional file sync with CodeSandbox |
| **Element Selection** | `ElementsManager` | Tracks selected and hovered DOM elements |
| **Actions** | `ActionManager` | Undo/redo stack for reversible operations |
| **Insertion** | `InsertManager` | Handles drawing and dropping new elements |
| **Overlays** | `OverlayManager` | Visual feedback (selection boxes, measurements) |

**Sources:** Diagram 2 from high-level architecture, [apps/web/client/src/components/store/editor/state/index.ts:12-58]()

---

## State Management and Editor Modes

The `StateManager` class manages the current editor mode and UI state flags. All UI components observe these properties to react to mode changes.

### StateManager Class Structure

```mermaid
classDiagram
    class StateManager {
        +EditorMode editorMode
        +InsertMode|null insertMode
        +LeftPanelTabValue|null leftPanelTab
        +BrandTabValue|null brandTab
        +BranchTabValue|null branchTab
        +ChatType chatMode
        +boolean hotkeysOpen
        +boolean publishOpen
        +boolean leftPanelLocked
        +boolean canvasPanning
        +boolean isDragSelecting
        +boolean shouldHideOverlay
        +clear() void
    }
    
    class EditorMode {
        <<enumeration>>
        DESIGN
        CODE
        PREVIEW
        PAN
    }
    
    class InsertMode {
        <<enumeration>>
        INSERT_TEXT
        INSERT_DIV
        INSERT_IMAGE
    }
    
    StateManager --> EditorMode
    StateManager --> InsertMode
```

### Mode Transitions

The editor supports four primary modes defined in `EditorMode` enum:

| Mode | Purpose | UI Behavior |
|------|---------|-------------|
| **DESIGN** | Default editing mode | Shows overlay, enables selection, displays design panels |
| **CODE** | Code editing mode | Shows code editor, file tree, hides design overlays |
| **PREVIEW** | Preview mode | Hides all editor UI, allows interaction with live preview |
| **PAN** | Canvas panning | Enables dragging the canvas, disables element selection |

**Sources:** [apps/web/client/src/components/store/editor/state/index.ts:12-58](), [packages/models/src/editor/index.ts:7-18]()

### Insert Modes

When inserting new elements, the editor enters an `InsertMode` which overlays the primary `EditorMode`:

- **INSERT_TEXT**: Draw text elements with crosshair cursor
- **INSERT_DIV**: Draw div elements with crosshair cursor  
- **INSERT_IMAGE**: Drag-and-drop image placement

Insert modes are cleared when the user completes the insertion or cancels the operation.

**Sources:** [packages/models/src/editor/index.ts:14-18](), [apps/web/client/src/components/store/editor/insert/index.ts:27-509]()

---

## SandboxManager and Branch Isolation

Each branch in a project has its own `SandboxManager` instance, providing isolated sandbox environments for parallel development. The `SandboxManager` coordinates the `SessionManager`, `GitManager`, and `CodeFileSystem`.

### SandboxManager Architecture

```mermaid
graph TB
    SandboxManager["SandboxManager<br/>(Per-Branch Instance)"]
    
    SessionManager["SessionManager<br/>session.provider: Provider"]
    GitManager["GitManager<br/>Git operations"]
    ErrorManager["ErrorManager<br/>Terminal errors"]
    CodeFileSystem["CodeFileSystem<br/>Virtual FS with OIDs"]
    
    CodeProviderSync["CodeProviderSync<br/>Singleton per sandbox+fs"]
    Provider["Provider<br/>(CodeSandbox API)"]
    
    SandboxManager -->|"Creates on init"| SessionManager
    SandboxManager -->|"Creates on init"| GitManager
    SandboxManager -->|"Owns"| ErrorManager
    SandboxManager -->|"Owns"| CodeFileSystem
    
    SandboxManager -->|"Initializes when provider ready"| CodeProviderSync
    
    SessionManager -->|"session.provider"| Provider
    CodeProviderSync -->|"Uses"| Provider
    CodeProviderSync -->|"Syncs with"| CodeFileSystem
    
    SandboxManager -->|"Delegates file ops"| CodeFileSystem
```

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:20-224]()

### Initialization Lifecycle

The `SandboxManager.init()` method follows a non-blocking initialization pattern:

1. **Asynchronous Connection**: Calls `SessionManager.start()` without awaiting, allowing UI to load
2. **Provider Reaction**: Uses MobX `reaction()` to watch for `session.provider` becoming available
3. **Sync Engine Setup**: When provider is ready, initializes `CodeProviderSync` singleton
4. **Preload Script Injection**: Ensures the preload script exists in the sandbox
5. **Index Rebuild**: Rebuilds the OID index for all JSX files

```typescript
// Simplified initialization pattern
async init() {
    // Start connection asynchronously
    if (!this.session.provider) {
        this.session.start(this.branch.sandbox.id).catch(err => {
            console.error('[SandboxManager] Initial connection failed:', err);
        });
    }

    // React to provider becoming available
    this.providerReactionDisposer = reaction(
        () => this.session.provider,
        async (provider) => {
            if (provider) {
                await this.initializeSyncEngine(provider);
                await this.gitManager.init();
            }
        },
        { fireImmediately: true }
    );
}
```

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:39-63]()

### File System Operations

The `SandboxManager` delegates file operations to `CodeFileSystem` while maintaining a clean API:

| Method | Delegates To | Purpose |
|--------|--------------|---------|
| `readFile(path)` | `CodeFileSystem.readFile()` | Read file contents |
| `writeFile(path, content)` | `CodeFileSystem.writeFile()` | Write with OID injection |
| `listAllFiles()` | `CodeFileSystem.listAll()` | List all files recursively |
| `fileExists(path)` | `CodeFileSystem.exists()` | Check file existence |
| `deleteFile(path)` | `CodeFileSystem.deleteFile()` | Delete with index update |
| `rename(old, new)` | `CodeFileSystem.moveFile()` | Rename with index update |

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:135-189]()

---

## Integration with UI Components

UI components access the `EditorEngine` through the `useEditorEngine()` React hook, which provides the MobX store context. Components use the `observer` HOC to re-render when observed properties change.

### UI Component Integration Pattern

```mermaid
sequenceDiagram
    participant UI as "UI Component<br/>(observer)"
    participant Hook as "useEditorEngine()"
    participant Engine as "EditorEngine"
    participant State as "StateManager"
    participant Sandbox as "SandboxManager"
    
    UI->>Hook: useEditorEngine()
    Hook-->>UI: editorEngine instance
    
    UI->>Engine: editorEngine.state.editorMode
    Engine->>State: Read editorMode
    State-->>UI: Returns EditorMode.DESIGN
    
    Note over UI: User clicks mode toggle
    UI->>State: editorMode = EditorMode.CODE
    State->>State: Update observable
    Note over State: MobX triggers re-render
    State-->>UI: Re-render with new mode
    
    UI->>Sandbox: editorEngine.activeSandbox.readFile(path)
    Sandbox->>Sandbox: Delegates to CodeFileSystem
    Sandbox-->>UI: Returns file content
```

**Sources:** [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:1-236](), [apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx:1-125]()

### Example: GestureScreen Component

The `GestureScreen` component handles mouse events on the canvas and delegates to the `EditorEngine`:

```typescript
export const GestureScreen = observer(({ frame, isResizing }: { frame: Frame, isResizing: boolean }) => {
    const editorEngine = useEditorEngine();
    
    const handleMouseEvent = useCallback(
        async (e: React.MouseEvent<HTMLDivElement>, action: MouseAction) => {
            // Get element at mouse position
            const el: DomElement = await frameData.view.getElementAtLoc(pos.x, pos.y, shouldGetStyle);
            
            switch (action) {
                case MouseAction.MOVE:
                    editorEngine.elements.mouseover(el);
                    break;
                case MouseAction.MOUSE_DOWN:
                    editorEngine.elements.click([el]);
                    break;
                case MouseAction.DOUBLE_CLICK:
                    editorEngine.ide.openCodeBlock(el.oid);
                    break;
            }
        },
        [editorEngine]
    );
    
    return (
        <div
            className={gestureScreenClassName}
            onMouseMove={throttledMouseMove}
            onMouseDown={handleMouseDown}
            onDoubleClick={handleDoubleClick}
        />
    );
});
```

**Sources:** [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:13-236]()

### Example: Mode Toggle Components

Multiple UI components observe and control the editor mode:

**BottomBar Toolbar:**
```typescript
export const BottomBar = observer(() => {
    const editorEngine = useEditorEngine();
    
    return (
        <ToggleGroup
            type="single"
            value={editorEngine.state.editorMode}
            onValueChange={(value) => {
                if (value) {
                    editorEngine.state.editorMode = value as EditorMode;
                }
            }}
        >
            {toolbarItems.map((item) => (
                <ToggleGroupItem value={item.mode} />
            ))}
        </ToggleGroup>
    );
});
```

**LeftPanel Conditional Rendering:**
```typescript
export const LeftPanel = observer(() => {
    const editorEngine = useEditorEngine();
    return (
        <>
            <div className={cn('size-full', 
                editorEngine.state.editorMode !== EditorMode.DESIGN && 'hidden')}>
                <DesignPanel />
            </div>
            <div className={cn('size-full', 
                editorEngine.state.editorMode !== EditorMode.CODE && 'hidden')}>
                <CodePanel />
            </div>
        </>
    );
});
```

**Sources:** [apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx:56-124](), [apps/web/client/src/app/project/[id]/_components/left-panel/index.tsx:8-18](), [apps/web/client/src/app/project/[id]/_components/top-bar/mode-toggle.tsx:31-95]()

---

## InsertManager and Element Creation

The `InsertManager` handles the creation and insertion of new elements through drawing gestures or drag-and-drop operations. It coordinates with the overlay system to provide visual feedback during insertion.

### Insert Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant Gesture as "GestureScreen"
    participant Insert as "InsertManager"
    participant Overlay as "OverlayManager"
    participant Frame as "IFrameView"
    participant Action as "ActionManager"
    
    User->>Gesture: Press mouse (start draw)
    Gesture->>Insert: insert.start(e)
    Insert->>Insert: isDrawing = true
    Insert->>Insert: Store drawOrigin
    Insert->>Overlay: updateInsertRect(origin)
    
    User->>Gesture: Drag mouse
    Gesture->>Insert: insert.draw(e)
    Insert->>Insert: Calculate rect dimensions
    Insert->>Overlay: updateInsertRect(currentRect)
    
    User->>Gesture: Release mouse
    Gesture->>Insert: insert.end(e, frameView)
    Insert->>Frame: getInsertLocation(x, y)
    Frame-->>Insert: ActionLocation
    Insert->>Insert: createInsertAction()
    Insert->>Action: action.run(insertAction)
    Insert->>Overlay: updateInsertRect(null)
    Insert->>Insert: editorMode = DESIGN
```

**Sources:** [apps/web/client/src/components/store/editor/insert/index.ts:27-509](), [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:139-158]()

### Insert Action Creation

The `InsertManager.createInsertAction()` method builds an `InsertElementAction` with proper element metadata:

```typescript
async createInsertAction(
    frameView: IFrameView,
    newRect: RectDimensions,
    origin: ElementPosition,
): Promise<InsertElementAction | undefined> {
    const location = await frameView.getInsertLocation(origin.x, origin.y);
    const mode = this.editorEngine.state.insertMode;
    const domId = createDomId();
    const oid = createOid();
    
    const actionElement: ActionElement = {
        domId,
        oid,
        branchId,
        tagName: mode === InsertMode.INSERT_TEXT ? 'p' : 'div',
        attributes: {
            [EditorAttributes.DATA_ONLOOK_DOM_ID]: domId,
            [EditorAttributes.DATA_ONLOOK_INSERTED]: 'true',
            [EditorAttributes.DATA_ONLOOK_ID]: oid,
        },
        styles: {
            width: `${width}px`,
            height: `${height}px`,
        },
    };
    
    return {
        type: 'insert-element',
        targets: [{ frameId, branchId, domId, oid: null }],
        location,
        element: actionElement,
        editText: mode === InsertMode.INSERT_TEXT,
    };
}
```

**Sources:** [apps/web/client/src/components/store/editor/insert/index.ts:158-226]()

### Image Insertion

The `InsertManager` also handles image insertion through drag-and-drop with special behaviors:

| Drop Target | Behavior | Method |
|-------------|----------|--------|
| **`<img>` element** | Replace `src` attribute | `updateImageSource()` |
| **Any element (Alt key)** | Set `background-image` style | `updateElementBackgroundAction()` |
| **Any location** | Insert new `<img>` element | `insertImageElement()` |

**Sources:** [apps/web/client/src/components/store/editor/insert/index.ts:228-386]()

---

## Observability and Reactivity

The EditorEngine leverages MobX's `makeAutoObservable` to provide automatic reactivity. Any component wrapped with `observer` will re-render when accessed observable properties change.

### MobX Integration Pattern

```mermaid
graph LR
    subgraph "EditorEngine (Observable)"
        State["StateManager<br/>makeAutoObservable"]
        Sandbox["SandboxManager<br/>makeAutoObservable"]
        Elements["ElementsManager<br/>makeAutoObservable"]
    end
    
    subgraph "UI Layer (Observers)"
        GestureScreen["GestureScreen<br/>observer()"]
        BottomBar["BottomBar<br/>observer()"]
        LeftPanel["LeftPanel<br/>observer()"]
        ModeToggle["ModeToggle<br/>observer()"]
    end
    
    State -->|"editorMode changes"| BottomBar
    State -->|"editorMode changes"| LeftPanel
    State -->|"editorMode changes"| ModeToggle
    State -->|"insertMode changes"| GestureScreen
    
    Elements -->|"selected changes"| GestureScreen
    Sandbox -->|"errors changes"| BottomBar
```

### Observable Properties

Key observable properties that trigger UI updates:

| Class | Observable Property | Consumers |
|-------|-------------------|-----------|
| `StateManager` | `editorMode` | ModeToggle, LeftPanel, BottomBar, GestureScreen |
| `StateManager` | `insertMode` | BottomBar, GestureScreen, OverlayManager |
| `StateManager` | `shouldHideOverlay` | OverlayManager |
| `SandboxManager` | `errors` | TerminalArea, ErrorManager |
| `SandboxManager` | `preloadScriptState` | FrameManager |
| `ElementsManager` | `selected` | RightPanel, StylePanel, LayersPanel |
| `FramesManager` | `selected` | Canvas, FrameContainer |

**Sources:** [apps/web/client/src/components/store/editor/state/index.ts:29-31](), [apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx:56-60]()

---

## Cleanup and Lifecycle Management

The EditorEngine and its managers implement cleanup methods to properly dispose of resources when branches are switched or the editor is closed.

### Cleanup Responsibilities

| Manager | Cleanup Actions |
|---------|----------------|
| `SandboxManager` | Dispose provider reaction, release sync engine, clear session |
| `CodeProviderSync` | Stop watchers, clear file hashes, remove from singleton registry |
| `CodeFileSystem` | Save index to disk, clear index cache |
| `SessionManager` | Disconnect from provider, stop CLI sessions |
| `FileSystem` | Close all file watchers, clear pending timeouts |

**Example cleanup flow:**
```typescript
class SandboxManager {
    clear() {
        this.providerReactionDisposer?.();
        this.providerReactionDisposer = undefined;
        this.sync?.release();
        this.sync = null;
        this.preloadScriptState = PreloadScriptState.NOT_INJECTED;
        this.session.clear();
    }
}
```

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:216-224](), [apps/web/client/src/services/sync-engine/sync-engine.ts:103-124](), [packages/file-system/src/code-fs.ts:264-271](), [packages/file-system/src/fs.ts:567-580]()

---

## Summary

The EditorEngine architecture provides:

1. **Centralized State Management**: Single MobX store coordinating all editor operations
2. **Hierarchical Managers**: Specialized managers for different domains (state, branches, sandboxes, elements)
3. **Branch Isolation**: Per-branch sandbox instances with independent file systems
4. **Reactive UI**: Automatic re-rendering through MobX observables and `observer` HOC
5. **Clean Separation**: UI components consume state without direct coupling to implementation details
6. **Resource Management**: Proper cleanup and disposal of connections and watchers

The architecture supports complex workflows like multi-branch editing, undo/redo, element insertion, and real-time synchronization while maintaining a clear separation of concerns and predictable reactivity model.

---

# Page: State Management & Editor Modes

# State Management & Editor Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx](apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx)
- [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx](apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/file-content/code-mirror-config.ts](apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/file-content/code-mirror-config.ts)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-drag-drop.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-drag-drop.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/index.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/top-bar/mode-toggle.tsx](apps/web/client/src/app/project/[id]/_components/top-bar/mode-toggle.tsx)
- [apps/web/client/src/components/store/editor/insert/index.ts](apps/web/client/src/components/store/editor/insert/index.ts)
- [apps/web/client/src/components/store/editor/state/index.ts](apps/web/client/src/components/store/editor/state/index.ts)
- [packages/models/src/editor/index.ts](packages/models/src/editor/index.ts)
- [packages/ui/src/components/dropdown-menu.tsx](packages/ui/src/components/dropdown-menu.tsx)

</details>



## Purpose and Scope

This document details the state management system within the Editor Engine, specifically focusing on the `StateManager` class and the editor mode system. The `StateManager` is a MobX observable store that tracks editor modes, UI flags, and transient states that control editor behavior and UI visibility.

For information about the overall Editor Engine architecture and how `StateManager` integrates with other managers, see [Editor Engine Architecture](#4). For details on element models and templates, see [Element & Template Models](#4.2).

**Sources**: [apps/web/client/src/components/store/editor/state/index.ts:1-57](), [packages/models/src/editor/index.ts:1-54]()

---

## StateManager Class

The `StateManager` class is a MobX observable store that centralizes all editor state flags and mode tracking. It is instantiated as part of the `EditorEngine` and provides reactive state that drives UI rendering and interaction behavior throughout the application.

### Core Properties

| Property | Type | Purpose |
|----------|------|---------|
| `editorMode` | `EditorMode` | Current primary editing mode (DESIGN, CODE, PREVIEW, PAN) |
| `insertMode` | `InsertMode \| null` | Active element insertion mode (INSERT_TEXT, INSERT_DIV, INSERT_IMAGE) |
| `hotkeysOpen` | `boolean` | Controls visibility of hotkeys modal |
| `publishOpen` | `boolean` | Controls visibility of publish dialog |
| `leftPanelLocked` | `boolean` | Prevents left panel from auto-hiding |
| `leftPanelTab` | `LeftPanelTabValue \| null` | Active tab in left panel (PAGES, LAYERS, COMPONENTS, etc.) |
| `brandTab` | `BrandTabValue \| null` | Active tab in brand panel (COLORS, FONTS) |
| `branchTab` | `BranchTabValue \| null` | Active tab in branch panel (MANAGE) |
| `manageBranchId` | `string \| null` | ID of branch being managed |
| `canvasPanning` | `boolean` | True when user is actively panning canvas |
| `isDragSelecting` | `boolean` | True when user is drag-selecting elements |
| `chatMode` | `ChatType` | Current chat mode (EDIT or ASK) |

### Transient State Properties

The `StateManager` also tracks transient UI states that affect overlay visibility:

```typescript
private _canvasScrolling = false;

get shouldHideOverlay() {
    return this._canvasScrolling || this.canvasPanning
}
```

The `_canvasScrolling` property uses a debounced setter to prevent overlay flickering during scroll operations [apps/web/client/src/components/store/editor/state/index.ts:33-48]().

### Lifecycle Methods

The `clear()` method resets state when closing a project:

```typescript
clear() {
    this.hotkeysOpen = false;
    this.publishOpen = false;
    this.branchTab = null;
    this.manageBranchId = null;
    this.resetCanvasScrollingDebounced.cancel();
}
```

**Sources**: [apps/web/client/src/components/store/editor/state/index.ts:12-57]()

---

## Editor Modes

The editor supports multiple operational modes that fundamentally change how users interact with their project. These modes are defined as enums in the models package and used throughout the application.

### EditorMode Enum

```mermaid
graph LR
    DESIGN["EditorMode.DESIGN<br/>'design'"]
    CODE["EditorMode.CODE<br/>'code'"]
    PREVIEW["EditorMode.PREVIEW<br/>'preview'"]
    PAN["EditorMode.PAN<br/>'pan'"]
    
    DESIGN --> CODE
    CODE --> DESIGN
    DESIGN --> PREVIEW
    PREVIEW --> DESIGN
    DESIGN --> PAN
    PAN --> DESIGN
    CODE --> PREVIEW
    PREVIEW --> CODE
```

| Mode | Value | Description | Hotkey |
|------|-------|-------------|--------|
| `DESIGN` | `'design'` | Primary editing mode for visual manipulation and element selection | `V` or `Cmd+1` |
| `CODE` | `'code'` | Code viewing mode showing source files in left panel | `C` or `Cmd+2` |
| `PREVIEW` | `'preview'` | Interactive preview mode with no editing overlays | `P` or `Cmd+3` |
| `PAN` | `'pan'` | Canvas panning mode for navigation | `Space` (hold) or `H` |

**Sources**: [packages/models/src/editor/index.ts:7-12](), [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:30-55]()

### InsertMode Enum

`InsertMode` represents a sub-state active when inserting new elements. When an insert mode is active, it typically overrides `DESIGN` mode behavior until the insertion completes.

```mermaid
graph TB
    subgraph "Insert Modes"
        INSERT_TEXT["InsertMode.INSERT_TEXT<br/>'insert-text'"]
        INSERT_DIV["InsertMode.INSERT_DIV<br/>'insert-div'"]
        INSERT_IMAGE["InsertMode.INSERT_IMAGE<br/>'insert-image'"]
    end
    
    NULL["insertMode = null<br/>(Normal operation)"]
    
    NULL --> INSERT_TEXT
    NULL --> INSERT_DIV
    NULL --> INSERT_IMAGE
    
    INSERT_TEXT --> NULL
    INSERT_DIV --> NULL
    INSERT_IMAGE --> NULL
    
    INSERT_TEXT -.triggers.-> DRAW["Draw text box"]
    INSERT_DIV -.triggers.-> DRAW2["Draw div container"]
    INSERT_IMAGE -.triggers.-> DROP["Drop/place image"]
```

| Mode | Value | Trigger | Behavior |
|------|-------|---------|----------|
| `INSERT_TEXT` | `'insert-text'` | Hotkey `T` or drag text component | Enables drawing text elements with cursor-text icon |
| `INSERT_DIV` | `'insert-div'` | Hotkey `D` or drag div component | Enables drawing div containers with crosshair cursor |
| `INSERT_IMAGE` | `'insert-image'` | Drag image from assets panel | Enables dropping/placing images |

When an `InsertMode` is active, the gesture screen modifies its cursor style and event handling:

```typescript
editorEngine.state.insertMode === InsertMode.INSERT_DIV && 'cursor-crosshair',
editorEngine.state.insertMode === InsertMode.INSERT_TEXT && 'cursor-text',
```

**Sources**: [packages/models/src/editor/index.ts:14-18](), [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:204-212]()

---

## State Transitions

### Mode Transition Architecture

```mermaid
stateDiagram-v2
    [*] --> DESIGN: Project loads
    
    DESIGN --> CODE: Hotkey C / Cmd+2
    DESIGN --> PREVIEW: Hotkey P / Cmd+3
    DESIGN --> PAN: Hold Space / Hotkey H
    DESIGN --> INSERT_DIV: Hotkey D
    DESIGN --> INSERT_TEXT: Hotkey T
    
    CODE --> DESIGN: Hotkey V / Cmd+1 / Escape
    CODE --> PREVIEW: Hotkey P / Cmd+3
    
    PREVIEW --> DESIGN: Hotkey V / Cmd+1 / Escape
    PREVIEW --> CODE: Hotkey C / Cmd+2
    
    PAN --> DESIGN: Release Space
    
    INSERT_DIV --> DESIGN: Complete insertion / Escape
    INSERT_TEXT --> DESIGN: Complete insertion / Escape
    INSERT_IMAGE --> DESIGN: Complete drop / Escape
    
    state DESIGN {
        [*] --> Selecting
        Selecting --> Hovering
        Hovering --> Selecting
        Selecting --> DragSelecting
        DragSelecting --> Selecting
    }
    
    state INSERT_DIV {
        [*] --> Drawing
        Drawing --> Placed
        Placed --> [*]
    }
    
    state INSERT_TEXT {
        [*] --> Drawing
        Drawing --> Placed
        Placed --> TextEditing
        TextEditing --> [*]
    }
```

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:8-133]()

### Hotkey Bindings

The `HotkeysArea` component registers all keyboard shortcuts that trigger mode transitions. The hotkeys use the `react-hotkeys-hook` library and directly mutate the `StateManager` properties:

**Mode Switching Hotkeys**:
```typescript
// Primary modes
useHotkeys(Hotkey.SELECT.command, () => (editorEngine.state.editorMode = EditorMode.DESIGN));
useHotkeys(Hotkey.CODE.command, () => (editorEngine.state.editorMode = EditorMode.CODE));
useHotkeys(Hotkey.PREVIEW.command, () => (editorEngine.state.editorMode = EditorMode.PREVIEW));
useHotkeys(Hotkey.PAN.command, () => (editorEngine.state.editorMode = EditorMode.PAN));

// Quick switching with Cmd+1/2/3
useHotkeys('mod+1', () => (editorEngine.state.editorMode = EditorMode.DESIGN));
useHotkeys('mod+2', () => (editorEngine.state.editorMode = EditorMode.CODE));
useHotkeys('mod+3', () => (editorEngine.state.editorMode = EditorMode.PREVIEW));

// Insert modes
useHotkeys(Hotkey.INSERT_DIV.command, () => (editorEngine.state.insertMode = InsertMode.INSERT_DIV));
useHotkeys(Hotkey.INSERT_TEXT.command, () => (editorEngine.state.insertMode = InsertMode.INSERT_TEXT));

// Escape resets to DESIGN
useHotkeys(Hotkey.ESCAPE.command, () => {
    editorEngine.state.editorMode = EditorMode.DESIGN;
    if (!editorEngine.text.isEditing) {
        editorEngine.clearUI();
    }
});
```

**Temporary Mode Toggle**:
```typescript
// Space key toggles PAN mode while held
useHotkeys('space', () => (editorEngine.state.editorMode = EditorMode.PAN), { keydown: true });
useHotkeys('space', () => (editorEngine.state.editorMode = EditorMode.DESIGN), { keyup: true });
```

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:30-58]()

### Programmatic Transitions

Modes can also transition programmatically based on user actions:

**Insertion Completion**:
```typescript
async end(e: React.MouseEvent<HTMLDivElement>, frameView: IFrameView | null) {
    // ... insertion logic ...
    this.drawOrigin = undefined;
    this.editorEngine.state.editorMode = EditorMode.DESIGN; // Reset to DESIGN
}
```

**AI Chat Interaction**:
```typescript
useHotkeys(Hotkey.ADD_AI_CHAT.command, () => {
    if (editorEngine.state.editorMode === EditorMode.PREVIEW) {
        editorEngine.state.editorMode = EditorMode.DESIGN; // Exit preview for chat
    }
    editorEngine.chat.focusChatInput();
});
```

**Sources**: [apps/web/client/src/components/store/editor/insert/index.ts:80-99](), [apps/web/client/src/app/project/[id]/_components/canvas/hotkeys/index.tsx:94-102]()

---

## Mode-Dependent Behavior

### UI Visibility Control

Different editor modes control which UI panels and overlays are visible:

**Left Panel Switching**:
```typescript
export const LeftPanel = observer(() => {
    const editorEngine = useEditorEngine();
    return <>
        <div className={cn('size-full', 
            editorEngine.state.editorMode !== EditorMode.DESIGN && 
            editorEngine.state.editorMode !== EditorMode.PAN && 'hidden')}>
            <DesignPanel />
        </div>
        <div className={cn('size-full', 
            editorEngine.state.editorMode !== EditorMode.CODE && 'hidden')}>
            <CodePanel />
        </div>
    </>;
});
```

| EditorMode | Left Panel Content |
|------------|-------------------|
| `DESIGN`, `PAN` | Design panel (layers, components, images, etc.) |
| `CODE` | Code panel (file tree, code editor) |
| `PREVIEW` | Design panel (hidden if not locked) |

**Sources**: [apps/web/client/src/app/project/[id]/_components/left-panel/index.tsx:8-18]()

**Bottom Toolbar Visibility**:
```typescript
const shouldShow = editorEngine.state.editorMode === EditorMode.DESIGN || 
                   editorEngine.state.editorMode === EditorMode.PAN;

<motion.div
    animate={{
        opacity: shouldShow ? 1 : 0,
        y: shouldShow ? 0 : 20,
    }}
    style={{
        pointerEvents: shouldShow ? 'auto' : 'none',
        visibility: shouldShow ? 'visible' : 'hidden'
    }}
>
```

The bottom toolbar (containing SELECT and PAN tools) is only visible in `DESIGN` and `PAN` modes.

**Sources**: [apps/web/client/src/app/project/[id]/_components/bottom-bar/index.tsx:60-82]()

**Gesture Screen Visibility**:
```typescript
const gestureScreenClassName = useMemo(() => {
    return cn(
        'absolute inset-0 bg-transparent',
        editorEngine.state.editorMode === EditorMode.PREVIEW && !isResizing
            ? 'hidden'
            : 'visible',
        editorEngine.state.insertMode === InsertMode.INSERT_DIV && 'cursor-crosshair',
        editorEngine.state.insertMode === InsertMode.INSERT_TEXT && 'cursor-text',
    );
}, [editorEngine.state.editorMode, isResizing]);
```

The gesture screen (which captures mouse events) is hidden in `PREVIEW` mode to allow direct interaction with the application.

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:204-213]()

### Gesture Handling by Mode

The `GestureScreen` component adapts its mouse event handling based on the current mode:

```mermaid
graph TB
    MouseEvent["Mouse Event"]
    
    MouseEvent --> CheckMode{"editorEngine.state<br/>.editorMode"}
    
    CheckMode -->|DESIGN or CODE| CheckAction{"Action Type"}
    CheckMode -->|PREVIEW| Ignore["Ignore Event<br/>(gesture screen hidden)"]
    CheckMode -->|PAN| PanCanvas["Pan Canvas<br/>(handled by canvas)"]
    
    CheckAction -->|MOVE| Hover["elements.mouseover()"]
    CheckAction -->|MOUSE_DOWN| Click["elements.click()"]
    CheckAction -->|DOUBLE_CLICK| OpenCode["ide.openCodeBlock()"]
    
    MouseEvent --> CheckInsert{"editorEngine.state<br/>.insertMode"}
    
    CheckInsert -->|INSERT_DIV or<br/>INSERT_TEXT| CheckDrawing{"insert.isDrawing?"}
    CheckInsert -->|INSERT_IMAGE| WaitDrop["Wait for drop event"]
    CheckInsert -->|null| CheckMode
    
    CheckDrawing -->|false| StartDraw["insert.start()<br/>(on mouse down)"]
    CheckDrawing -->|true| ContinueDraw["insert.draw()<br/>(on mouse move)"]
    StartDraw --> ContinueDraw
    ContinueDraw --> EndDraw["insert.end()<br/>(on mouse up)"]
    EndDraw --> ResetMode["editorMode = DESIGN<br/>insertMode = null"]
```

**DESIGN/CODE Mode Handling**:
```typescript
async function handleMouseDown(e: React.MouseEvent<HTMLDivElement>) {
    if (editorEngine.state.editorMode === EditorMode.DESIGN || 
        editorEngine.state.editorMode === EditorMode.CODE) {
        await handleMouseEvent(e, MouseAction.MOUSE_DOWN);
    } else if (
        editorEngine.state.insertMode === InsertMode.INSERT_DIV ||
        editorEngine.state.insertMode === InsertMode.INSERT_TEXT ||
        editorEngine.state.insertMode === InsertMode.INSERT_IMAGE
    ) {
        editorEngine.insert.start(e);
    }
}
```

**Mouse Move Throttling by Mode**:
```typescript
const throttledMouseMove = useMemo(() =>
    throttle(async (e: React.MouseEvent<HTMLDivElement>) => {
        if (editorEngine.state.isDragSelecting) {
            return; // Skip during drag selection
        }
        if (
            editorEngine.state.editorMode === EditorMode.DESIGN ||
            editorEngine.state.editorMode === EditorMode.CODE ||
            ((editorEngine.state.insertMode === InsertMode.INSERT_DIV ||
                editorEngine.state.insertMode === InsertMode.INSERT_TEXT ||
                editorEngine.state.insertMode === InsertMode.INSERT_IMAGE) &&
                !editorEngine.insert.isDrawing)
        ) {
            await handleMouseEvent(e, MouseAction.MOVE);
        } else if (editorEngine.insert.isDrawing) {
            editorEngine.insert.draw(e);
        }
    }, 16),
    [editorEngine.state.isDragSelecting, editorEngine.state.editorMode, editorEngine.insert.isDrawing]
);
```

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:97-117](), [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:139-158]()

### Insert Mode Workflow

The `InsertManager` coordinates with `StateManager` to handle element insertion:

```mermaid
sequenceDiagram
    participant User
    participant Hotkey as HotkeysArea
    participant State as StateManager
    participant Gesture as GestureScreen
    participant Insert as InsertManager
    participant Overlay as OverlayManager
    
    User->>Hotkey: Press 'D' key
    Hotkey->>State: insertMode = INSERT_DIV
    
    User->>Gesture: Mouse down
    Gesture->>Insert: start(event)
    Insert->>State: Check insertMode
    Insert->>Overlay: updateInsertRect(origin)
    Note over Insert: isDrawing = true
    
    User->>Gesture: Mouse move (drag)
    Gesture->>Insert: draw(event)
    Insert->>Overlay: updateInsertRect(currentPos)
    
    User->>Gesture: Mouse up
    Gesture->>Insert: end(event, frameView)
    Insert->>Insert: Calculate dimensions
    Insert->>Insert: createInsertAction()
    Insert->>State: editorMode = DESIGN
    Insert->>Overlay: updateInsertRect(null)
    Note over Insert: isDrawing = false
    Note over State: insertMode remains until<br/>user presses Escape
```

**InsertManager State Checks**:
```typescript
start(e: React.MouseEvent<HTMLDivElement>) {
    this.isDrawing = true;
    this.drawOrigin = { x: e.clientX, y: e.clientY };
    this.updateInsertRect(this.drawOrigin);
}

async end(e: React.MouseEvent<HTMLDivElement>, frameView: IFrameView | null) {
    if (!this.isDrawing || !this.drawOrigin) {
        return null;
    }
    this.isDrawing = false;
    this.editorEngine.overlay.state.updateInsertRect(null);
    
    // ... insertion logic ...
    
    this.drawOrigin = undefined;
    this.editorEngine.state.editorMode = EditorMode.DESIGN; // Reset mode
}
```

**Sources**: [apps/web/client/src/components/store/editor/insert/index.ts:60-99]()

---

## State Integration Points

### EditorEngine Access Pattern

All components access the `StateManager` through the `EditorEngine` singleton via the `useEditorEngine` hook:

```typescript
const editorEngine = useEditorEngine();

// Read state
const currentMode = editorEngine.state.editorMode;
const isInserting = editorEngine.state.insertMode !== null;

// Mutate state (MobX automatically triggers re-renders)
editorEngine.state.editorMode = EditorMode.DESIGN;
editorEngine.state.hotkeysOpen = true;
```

**Sources**: [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:14]()

### Mode Toggle UI Component

The `ModeToggle` component in the top bar provides visual feedback and click handlers for mode switching:

```typescript
export const ModeToggle = observer(() => {
    const editorEngine = useEditorEngine();
    const mode = editorEngine.state.editorMode;

    return (
        <ToggleGroup
            type="single"
            value={mode}
            onValueChange={(value) => {
                if (value) {
                    editorEngine.state.editorMode = value as EditorMode;
                }
            }}
        >
            {MODE_TOGGLE_ITEMS.map((item) => (
                <ToggleGroupItem value={item.mode}>
                    {/* ... */}
                </ToggleGroupItem>
            ))}
        </ToggleGroup>
    );
});
```

The component uses MobX's `observer` wrapper to automatically re-render when `editorEngine.state.editorMode` changes.

**Sources**: [apps/web/client/src/app/project/[id]/_components/top-bar/mode-toggle.tsx:31-95]()

---

## Summary

The state management system in Onlook's editor is built around:

1. **`StateManager`** - A MobX observable store that centralizes all editor state flags
2. **`EditorMode`** - Four primary modes (DESIGN, CODE, PREVIEW, PAN) that control overall editor behavior
3. **`InsertMode`** - Three insertion modes (INSERT_TEXT, INSERT_DIV, INSERT_IMAGE) that enable drawing new elements
4. **State Transitions** - Triggered via hotkeys, UI interactions, or programmatic calls that directly mutate StateManager properties
5. **Mode-Dependent Behavior** - UI visibility, gesture handling, and panel content all react to mode changes through MobX observers

This reactive state architecture ensures consistent behavior across all editor components while maintaining a simple, centralized source of truth for editor state.

**Sources**: [apps/web/client/src/components/store/editor/state/index.ts:1-57](), [packages/models/src/editor/index.ts:1-54](), [apps/web/client/src/app/project/[id]/_components/canvas/frame/gesture.tsx:1-236]()

---

# Page: Element & Template Models

# Element & Template Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/models/src/element/layers.ts](packages/models/src/element/layers.ts)
- [packages/models/src/element/templateNode.ts](packages/models/src/element/templateNode.ts)

</details>



## Purpose and Scope

This document describes the dual representation system used by Onlook to track React elements both in source code (template space) and at runtime (DOM space). The `TemplateNode` and `LayerNode` models, along with their classification enums (`DynamicType` and `CoreElementType`), enable bidirectional mapping between visual elements and their corresponding code.

For information about how these models are populated and synchronized, see [File System & Sync Engine](#5.1). For details on how the Editor Engine uses these models, see [Editor Engine Architecture](#4).

---

## Dual Representation System Overview

Onlook maintains two parallel representations of React elements to enable visual editing:

| Representation | Model | Purpose | Key Identifier |
|---------------|-------|---------|----------------|
| **Template Space** | `TemplateNode` | Tracks element position in source code (JSX/AST) | `path` (file path) + `startTag`/`endTag` positions |
| **Runtime Space** | `LayerNode` | Tracks element in rendered DOM tree | `domId` (DOM element ID) + `oid` (Onlook ID) |

Both models share classification properties (`dynamicType`, `coreElementType`, `component`) to maintain linkage between code and runtime representations. The `oid` field in `LayerNode` serves as the bridge, as it is injected into JSX during file processing and rendered as a data attribute on DOM elements.

Sources: [packages/models/src/element/templateNode.ts:1-22](), [packages/models/src/element/layers.ts:1-26]()

---

## TemplateNode: Code Representation

The `TemplateNode` interface represents React elements as they exist in source code files:

```mermaid
classDiagram
    class TemplateNode {
        +string path
        +string branchId
        +TemplateTag startTag
        +TemplateTag endTag
        +string component
        +DynamicType dynamicType
        +CoreElementType coreElementType
    }
    
    class TemplateTag {
        +TemplateTagPosition start
        +TemplateTagPosition end
    }
    
    class TemplateTagPosition {
        +number line
        +number column
    }
    
    TemplateNode --> TemplateTag : "has"
    TemplateTag --> TemplateTagPosition : "defines bounds"
```

### TemplateNode Fields

| Field | Type | Description |
|-------|------|-------------|
| `path` | `string` | File path of the source file containing this element |
| `branchId` | `string` | Branch identifier for multi-branch workspace support |
| `startTag` | `TemplateTag` | Position of the opening JSX tag in source code |
| `endTag` | `TemplateTag \| null` | Position of the closing JSX tag (null for self-closing tags) |
| `component` | `string \| null` | Component name if this is a component instance |
| `dynamicType` | `DynamicType \| null` | Classification for dynamic rendering patterns |
| `coreElementType` | `CoreElementType \| null` | Classification for special element types |

### Position Tracking

The `TemplateTag` interface provides precise source code location using `TemplateTagPosition`, which stores line and column numbers. This enables:

- Accurate code range extraction for editing operations
- Precise AST node targeting during code transformations
- Source map generation for debugging

**Example positions:**
- `startTag.start`: Start of opening tag (e.g., `<div`)
- `startTag.end`: End of opening tag (e.g., `>` or `/>`)
- `endTag.start`: Start of closing tag (e.g., `</div`)
- `endTag.end`: End of closing tag (e.g., `>`)

Sources: [packages/models/src/element/templateNode.ts:3-21]()

---

## LayerNode: Runtime Representation

The `LayerNode` interface represents React elements as they exist in the rendered DOM at runtime:

```mermaid
classDiagram
    class LayerNode {
        +string domId
        +string frameId
        +string instanceId
        +string oid
        +string textContent
        +string tagName
        +boolean isVisible
        +DynamicType dynamicType
        +CoreElementType coreElementType
        +string component
        +string[] children
        +string parent
    }
    
    note for LayerNode "Runtime DOM representation\nwith tree structure"
```

### LayerNode Fields

| Field | Type | Description |
|-------|------|-------------|
| `domId` | `string` | Unique DOM element identifier (generated by browser) |
| `frameId` | `string` | IFrame identifier containing this element |
| `instanceId` | `string \| null` | Instance identifier for elements within dynamic collections |
| `oid` | `string \| null` | Onlook ID linking to source code (injected during JSX processing) |
| `textContent` | `string` | Text content of the element |
| `tagName` | `string` | HTML tag name (e.g., "div", "span") |
| `isVisible` | `boolean` | Whether element is currently visible in viewport |
| `dynamicType` | `DynamicType \| null` | Classification for dynamic rendering patterns (inherited from template) |
| `coreElementType` | `CoreElementType \| null` | Classification for special element types (inherited from template) |
| `component` | `string \| null` | Component name if this is a component instance (inherited from template) |
| `children` | `string[] \| null` | Array of child `domId` values forming tree structure |
| `parent` | `string \| null` | Parent `domId` value for tree traversal |

### Tree Structure

The `children` and `parent` fields form a bidirectional tree structure that mirrors the DOM hierarchy. This enables:

- Efficient parent/child traversal during selection
- Subtree queries for nested element operations
- Tree diffing for change detection

Sources: [packages/models/src/element/layers.ts:12-25]()

---

## Classification Enums

### DynamicType Enum

The `DynamicType` enum classifies elements that are dynamically rendered based on data or conditions:

| Value | Description | Example JSX Pattern |
|-------|-------------|-------------------|
| `ARRAY` | Elements rendered via array mapping | `{items.map(item => <div key={item.id}>...)}` |
| `CONDITIONAL` | Elements rendered conditionally | `{isVisible && <div>...</div>}` |
| `UNKNOWN` | Dynamic elements with unrecognized patterns | Complex expressions, ternaries |

**Usage:** The `dynamicType` field helps the editor understand which elements may appear/disappear dynamically, enabling:
- Smart selection behavior (selecting one item in a list vs. the entire list)
- Code generation for element insertion (respecting dynamic contexts)
- Template analysis for pattern recognition

### CoreElementType Enum

The `CoreElementType` enum marks elements with special structural significance:

| Value | Description | Usage |
|-------|-------------|-------|
| `COMPONENT_ROOT` | Root element of a React component | Identifies component boundaries for extraction/refactoring |
| `BODY_TAG` | The `<body>` tag element | Marks document body for special handling |

**Usage:** The `coreElementType` field enables:
- Component boundary detection for scope analysis
- Prevention of invalid operations (e.g., deleting body tag)
- Component extraction and refactoring workflows

Sources: [packages/models/src/element/layers.ts:1-10]()

---

## Dual Representation Workflow

The following diagram illustrates how `TemplateNode` and `LayerNode` models work together in the editor workflow:

```mermaid
flowchart TB
    subgraph "Template Space"
        JSX["JSX Source Code<br/>(file.tsx)"]
        Parser["Babel Parser<br/>(packages/parser)"]
        TemplateNode["TemplateNode[]<br/>path, startTag, endTag<br/>component, dynamicType"]
    end
    
    subgraph "Processing Layer"
        OIDInjection["OID Injection<br/>CodeFileSystem"]
        Metadata["Metadata Indexing<br/>templateNodeMap"]
    end
    
    subgraph "Runtime Space"
        RenderedDOM["Rendered DOM<br/>(in sandbox iframe)"]
        Preload["Preload Script<br/>DOM Observation"]
        LayerNode["LayerNode[]<br/>domId, oid, isVisible<br/>children, parent"]
    end
    
    subgraph "Editor Operations"
        Selection["Element Selection<br/>(GestureScreen)"]
        CodeGen["Code Generation<br/>(write changes)"]
    end
    
    JSX --> Parser
    Parser --> TemplateNode
    TemplateNode --> OIDInjection
    OIDInjection --> Metadata
    Metadata --> RenderedDOM
    
    RenderedDOM --> Preload
    Preload --> LayerNode
    
    LayerNode --> Selection
    Selection --> |"map oid back to"| TemplateNode
    TemplateNode --> CodeGen
    CodeGen --> |"update"| JSX
```

### Workflow Steps

1. **Parse Source Code**: Babel parser extracts JSX elements from source files, creating `TemplateNode` records with precise line/column positions
2. **Inject OIDs**: `CodeFileSystem` injects unique Onlook IDs (`data-oid` attributes) into JSX elements
3. **Index Metadata**: Template nodes are indexed by OID for fast lookup
4. **Render in Sandbox**: Modified JSX is executed in the sandbox iframe, rendering DOM with `data-oid` attributes
5. **Observe DOM**: Preload script observes rendered DOM, extracts OIDs and tree structure, creates `LayerNode` records
6. **Visual Selection**: User clicks element in canvas, `GestureScreen` captures `domId`
7. **Map to Code**: System looks up `LayerNode` by `domId`, extracts `oid`, finds corresponding `TemplateNode`
8. **Generate Code**: Editor uses `TemplateNode` position data to modify source code at exact line/column
9. **Sync Changes**: Modified code syncs back through the cycle

Sources: [packages/models/src/element/templateNode.ts:3-11](), [packages/models/src/element/layers.ts:12-25]()

---

## Mapping Between Models

The bidirectional mapping between template and runtime representations is achieved through the `oid` field:

```mermaid
graph LR
    subgraph "TemplateNode"
        T1["path: 'app/page.tsx'<br/>startTag: {line: 10, col: 5}<br/>endTag: {line: 10, col: 45}<br/>component: null<br/>dynamicType: null"]
    end
    
    subgraph "OID Bridge"
        OID["data-oid='abc123'<br/>(injected attribute)"]
    end
    
    subgraph "LayerNode"
        L1["domId: 'elem-456'<br/>oid: 'abc123'<br/>tagName: 'div'<br/>children: ['elem-457']<br/>parent: 'elem-455'"]
    end
    
    T1 -.->|"OID injection"| OID
    OID -.->|"rendered as"| L1
    L1 -.->|"lookup by OID"| T1
```

### Mapping Operations

| Operation | Direction | Key | Implementation |
|-----------|-----------|-----|---------------|
| **Code → DOM** | Template to Layer | OID injection in JSX | `CodeFileSystem` adds `data-oid` attributes during file processing |
| **DOM → Code** | Layer to Template | OID lookup | Preload script reads `data-oid`, creates `LayerNode` with `oid` field; editor looks up template by OID |
| **Tree Navigation** | Within Layer | `domId` + `children`/`parent` | `LayerNode` tree structure enables DOM traversal |
| **Position Targeting** | Within Template | `path` + `startTag`/`endTag` | `TemplateNode` positions enable AST node targeting |

Sources: [packages/models/src/element/templateNode.ts:3-11](), [packages/models/src/element/layers.ts:12-25]()

---

## Usage in Editor Context

The element models integrate with the Editor Engine as follows:

```mermaid
graph TB
    subgraph "EditorEngine (MobX Store)"
        SelectionManager["SelectionManager<br/>selectedLayerNodes: LayerNode[]"]
        ElementManager["ElementManager<br/>getTemplateNode(oid): TemplateNode"]
    end
    
    subgraph "UI Components"
        Canvas["Canvas<br/>(renders iframe)"]
        GestureScreen["GestureScreen<br/>(captures clicks)"]
        LayerTree["LayerTree Panel<br/>(displays hierarchy)"]
    end
    
    subgraph "File System"
        CodeFileSystem["CodeFileSystem<br/>templateNodeMap: Map<oid, TemplateNode>"]
    end
    
    subgraph "Code Operations"
        WriteElement["writeElement()<br/>(modify JSX at position)"]
        DeleteElement["deleteElement()<br/>(remove JSX range)"]
    end
    
    GestureScreen -->|"click domId"| SelectionManager
    SelectionManager -->|"query LayerNode"| Canvas
    SelectionManager -->|"get oid from LayerNode"| ElementManager
    ElementManager -->|"lookup by oid"| CodeFileSystem
    CodeFileSystem -->|"return TemplateNode"| ElementManager
    ElementManager -->|"extract position"| WriteElement
    ElementManager -->|"extract position"| DeleteElement
    
    LayerTree -->|"display children/parent"| SelectionManager
```

### Integration Points

1. **Selection Management**: `SelectionManager` stores `LayerNode[]` for currently selected elements, enabling visual highlighting and multi-selection
2. **Element Lookup**: `ElementManager` resolves OIDs to `TemplateNode` instances for code operations
3. **Layer Tree Display**: UI components traverse `LayerNode` tree structure to display DOM hierarchy
4. **Code Writing**: Operations extract `path`, `startTag`, and `endTag` from `TemplateNode` to target exact code locations
5. **Branch Isolation**: `branchId` field in `TemplateNode` enables per-branch template tracking for multi-branch workflows

Sources: [packages/models/src/element/templateNode.ts:3-11](), [packages/models/src/element/layers.ts:12-25]()

---

## Summary

The element models provide a robust dual representation system:

- **`TemplateNode`** tracks elements in source code with precise line/column positions
- **`LayerNode`** tracks elements in rendered DOM with tree structure and visibility
- **OID field** serves as the bridge, enabling bidirectional mapping
- **Classification enums** (`DynamicType`, `CoreElementType`) provide semantic metadata for intelligent editing
- **Branch support** enables per-branch template tracking in multi-branch workflows

This architecture enables Onlook's core capability: visually selecting DOM elements and automatically mapping them to precise code locations for editing operations.

Sources: [packages/models/src/element/templateNode.ts:1-22](), [packages/models/src/element/layers.ts:1-26]()

---

# Page: Sandbox Environment

# Sandbox Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree-search.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree-search.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/brand-tab/font-panel/index.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/brand-tab/font-panel/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-operations.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-operations.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/image-grid.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/image-grid.tsx)
- [apps/web/client/src/components/store/editor/sandbox/index.ts](apps/web/client/src/components/store/editor/sandbox/index.ts)
- [apps/web/client/src/services/sync-engine/sync-engine.ts](apps/web/client/src/services/sync-engine/sync-engine.ts)
- [packages/file-system/src/code-fs.ts](packages/file-system/src/code-fs.ts)
- [packages/file-system/src/fs.ts](packages/file-system/src/fs.ts)
- [packages/file-system/src/hooks/use-dir.ts](packages/file-system/src/hooks/use-dir.ts)
- [packages/file-system/src/hooks/use-fs.tsx](packages/file-system/src/hooks/use-fs.tsx)

</details>



## Purpose and Scope

The Sandbox Environment provides isolated code execution for user projects through provider abstraction (CodeSandbox, Freestyle). It orchestrates the connection between the editor and remote code environments, manages file system operations, handles synchronization, and injects instrumentation scripts for visual editing capabilities.

This page covers the high-level sandbox orchestration through `SandboxManager`. For detailed information about:
- File system architecture and OID injection, see [File System Architecture](#5.1)
- Synchronization mechanisms and provider integration, see [Sync Engine & Provider Integration](#5.2)
- Session and terminal management, see [Session & Terminal Management](#5.3)

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:1-225]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Editor Layer"
        EE["EditorEngine"]
        EM["ErrorManager"]
    end
    
    subgraph "Sandbox Orchestration"
        SM["SandboxManager"]
        SM_SESSION["session: SessionManager"]
        SM_GIT["gitManager: GitManager"]
        SM_SYNC["sync: CodeProviderSync | null"]
        SM_ROUTER["routerConfig: RouterConfig | null"]
        SM_PRELOAD["preloadScriptState: PreloadScriptState"]
    end
    
    subgraph "Provider Layer"
        PROVIDER["Provider<br/>(CodeSandbox/Freestyle)"]
        WATCHER["ProviderFileWatcher"]
    end
    
    subgraph "File System Layer"
        CFS["CodeFileSystem<br/>(Virtual FS + OID Injection)"]
        FS_BASE["FileSystem<br/>(ZenFS Wrapper)"]
    end
    
    subgraph "Data Models"
        BRANCH["Branch<br/>(branchId, sandbox.id)"]
        RC["RouterConfig<br/>(routerType, layoutPath)"]
    end
    
    EE -->|"creates with branch"| SM
    EM -->|"passed to"| SM
    SM -->|"manages"| SM_SESSION
    SM -->|"manages"| SM_GIT
    SM -->|"initializes"| SM_SYNC
    
    SM_SESSION -->|"connects to"| PROVIDER
    SM_SYNC -->|"syncs files"| PROVIDER
    SM_SYNC -->|"reads/writes"| CFS
    
    PROVIDER -->|"watches"| WATCHER
    WATCHER -->|"notifies"| SM_SYNC
    
    CFS -->|"extends"| FS_BASE
    SM -->|"file operations"| CFS
    
    BRANCH -->|"initializes"| SM
    SM -->|"detects"| RC
    RC -->|"determines layout path"| SM_PRELOAD
```

**Diagram: Sandbox Environment Component Architecture**

The `SandboxManager` serves as the central orchestrator, managing three primary subsystems: session management for provider connectivity, Git operations for version control, and bidirectional file synchronization. It receives a `Branch` model containing the sandbox ID and coordinates with `CodeFileSystem` for file operations while maintaining router configuration state for framework-specific behaviors.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:20-37](), [packages/file-system/src/code-fs.ts:31-44]()

---

## SandboxManager Class

The `SandboxManager` class is the primary interface for sandbox operations, implemented as a MobX observable store to enable reactive UI updates.

### Class Structure

| Property | Type | Purpose |
|----------|------|---------|
| `session` | `SessionManager` | Manages provider connection and terminal sessions |
| `gitManager` | `GitManager` | Handles Git operations (init, commit, restore) |
| `sync` | `CodeProviderSync \| null` | Bidirectional file synchronization engine |
| `preloadScriptState` | `PreloadScriptState` | Tracks preload script injection status |
| `routerConfig` | `RouterConfig \| null` | Cached router configuration (Next.js App/Pages) |

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:20-36]()

### Constructor Parameters

```typescript
constructor(
    branch: Branch,
    editorEngine: EditorEngine,
    errorManager: ErrorManager,
    fs: CodeFileSystem
)
```

The constructor receives:
- `branch` - Branch model containing `sandbox.id` for provider connection
- `editorEngine` - Reference to the editor for coordinated operations
- `errorManager` - Error reporting interface shared across sandbox components
- `fs` - Virtual file system instance scoped to this project/branch

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:28-37]()

---

## Initialization Flow

```mermaid
sequenceDiagram
    participant EE as "EditorEngine"
    participant SM as "SandboxManager"
    participant SESSION as "SessionManager"
    participant PROVIDER as "Provider"
    participant SYNC as "CodeProviderSync"
    participant CFS as "CodeFileSystem"
    participant GIT as "GitManager"
    
    EE->>SM: "init()"
    
    Note over SM: "Start provider connection (async)"
    SM->>SESSION: "start(sandbox.id)"
    SESSION-->>PROVIDER: "connect asynchronously"
    
    Note over SM: "Setup MobX reaction for provider"
    SM->>SM: "reaction(() => session.provider)"
    
    Note over PROVIDER: "Connection completes"
    PROVIDER-->>SESSION: "provider ready"
    
    Note over SM: "Reaction fires when provider available"
    SM->>SYNC: "getInstance(provider, fs, sandboxId)"
    SYNC-->>SM: "sync instance (ref counted)"
    
    SM->>SYNC: "start()"
    SYNC->>PROVIDER: "pullFromSandbox()"
    PROVIDER-->>SYNC: "all files"
    SYNC->>CFS: "writeFile() for each"
    SYNC->>PROVIDER: "setupWatching()"
    SYNC->>CFS: "watchDirectory('/')"
    Note over SYNC: "Bidirectional sync active"
    
    SM->>SYNC: "pushModifiedFilesToSandbox()"
    Note over SYNC: "Push JSX files with OIDs"
    
    SM->>SM: "ensurePreloadScriptExists()"
    SM->>SM: "getRouterConfig()"
    SM->>SM: "copyPreloadScriptToPublic()"
    
    SM->>CFS: "rebuildIndex()"
    Note over CFS: "Build OID metadata cache"
    
    SM->>GIT: "init()"
    Note over GIT: "Initialize Git operations"
```

**Diagram: Sandbox Initialization Sequence**

The initialization process is asynchronous and non-blocking. The provider connection starts immediately but doesn't block initialization. A MobX reaction monitors `session.provider` and triggers sync engine setup when the connection becomes available. This design ensures the editor remains responsive even if the provider connection is slow.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:39-63](), [apps/web/client/src/components/store/editor/sandbox/index.ts:76-89]()

---

## PreloadScriptState Enum

```typescript
enum PreloadScriptState {
    NOT_INJECTED = 'not-injected',
    LOADING = 'loading',
    INJECTED = 'injected'
}
```

The preload script state machine tracks the injection status of the DOM instrumentation script required for visual editing capabilities. The script must be copied to the project's public directory and referenced in the root layout file.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:15-19]()

---

## Preload Script Injection

```mermaid
graph LR
    SM["SandboxManager"]
    RC["getRouterConfig()"]
    DETECT["detectRouterConfig()"]
    LAYOUT["detectLayoutPath()"]
    COPY["copyPreloadScriptToPublic()"]
    PROVIDER["Provider"]
    
    SM -->|"1. Check state"| NOT_INJECTED{"preloadScriptState<br/>== NOT_INJECTED?"}
    NOT_INJECTED -->|"Yes"| SET_LOADING["Set state = LOADING"]
    SET_LOADING --> RC
    RC --> DETECT
    DETECT -->|"Scan package.json,<br/>next.config.js"| ROUTER_TYPE["RouterType<br/>(APP/PAGES)"]
    ROUTER_TYPE --> LAYOUT
    LAYOUT -->|"Find root layout"| LAYOUT_PATH["layoutPath"]
    LAYOUT_PATH --> COPY
    COPY -->|"writeFile()"| PROVIDER
    PROVIDER -->|"Success"| SET_INJECTED["Set state = INJECTED"]
    
    NOT_INJECTED -->|"No"| SKIP["Skip (already done)"]
```

**Diagram: Preload Script Injection Flow**

The preload script injection occurs during sync engine initialization. The process:

1. Checks `preloadScriptState` to avoid redundant injection
2. Detects router configuration (Next.js App Router vs Pages Router)
3. Locates the root layout file based on router type
4. Copies the preload script to the appropriate public directory
5. Updates state to `INJECTED` to prevent re-injection

The preload script enables DOM instrumentation by injecting OID attributes that link runtime DOM nodes back to their source code positions.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:91-117](), [apps/web/client/src/components/store/editor/sandbox/preload-script.ts]()

---

## Router Configuration Detection

The sandbox detects the project's routing framework to determine file structure conventions:

### RouterConfig Model

| Field | Type | Description |
|-------|------|-------------|
| `routerType` | `RouterType` | `APP` or `PAGES` for Next.js routing modes |
| `layoutPath` | `string` | Path to root layout file |
| `publicDir` | `string` | Public assets directory path |

### Detection Process

```typescript
async getRouterConfig(): Promise<RouterConfig | null> {
    if (!!this.routerConfig) {
        return this.routerConfig;
    }
    if (!this.session.provider) {
        throw new Error('Provider not initialized');
    }
    this.routerConfig = await detectRouterConfig(this.session.provider);
    return this.routerConfig;
}
```

The `detectRouterConfig` function scans:
- `package.json` for Next.js version and dependencies
- `next.config.js` for custom routing configuration
- File system structure (`app/` vs `pages/` directories)

The result is cached in `routerConfig` to avoid repeated detection.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:65-74](), [apps/web/client/src/components/store/editor/pages/helper.ts]()

---

## File Operations API

`SandboxManager` provides a high-level file operations API that delegates to `CodeFileSystem`:

### Read Operations

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `readFile` | `path: string` | `string \| Uint8Array` | Read file content |
| `readDir` | `dir: string` | `FileEntry[]` | List directory contents |
| `fileExists` | `path: string` | `boolean` | Check file existence |
| `listAllFiles` | - | `FileEntry[]` | List all files recursively |
| `listFilesRecursively` | `dir: string` | `string[]` | List file paths in directory |

### Write Operations

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `writeFile` | `path: string, content: string \| Uint8Array` | `void` | Write/update file |
| `copyFile` | `path: string, targetPath: string` | `void` | Copy file |
| `copyDirectory` | `path: string, targetPath: string` | `void` | Copy directory recursively |
| `deleteFile` | `path: string` | `void` | Delete file |
| `deleteDirectory` | `path: string` | `void` | Delete directory recursively |
| `rename` | `oldPath: string, newPath: string` | `void` | Rename/move file |

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:135-189]()

### File Operations Flow

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant SM as "SandboxManager"
    participant CFS as "CodeFileSystem"
    participant SYNC as "CodeProviderSync"
    participant PROVIDER as "Provider"
    
    UI->>SM: "writeFile(path, content)"
    SM->>CFS: "writeFile(path, content)"
    
    Note over CFS: "Is JSX file?"
    CFS->>CFS: "processJsxFile()<br/>(add OIDs, format)"
    CFS->>CFS: "updateMetadataForFile()<br/>(update index)"
    
    CFS->>CFS: "super.writeFile()<br/>(ZenFS write)"
    
    Note over CFS: "Trigger local watcher"
    CFS->>SYNC: "FileChangeEvent{type: 'update'}"
    
    SYNC->>SYNC: "Check hash to avoid echo"
    SYNC->>PROVIDER: "writeFile(path, content)"
    
    Note over PROVIDER: "Hot reload triggered"
    PROVIDER-->>UI: "Preview updates"
```

**Diagram: File Write Operation with Sync**

All write operations flow through `CodeFileSystem`, which processes JSX files by injecting OIDs and updating the metadata index. The local file system watcher detects the change and triggers `CodeProviderSync` to propagate to the remote provider, which hot-reloads the preview.

**Sources:** [packages/file-system/src/code-fs.ts:46-60](), [apps/web/client/src/services/sync-engine/sync-engine.ts:594-711]()

---

## Download Files

```typescript
async downloadFiles(projectName?: string): Promise<{downloadUrl: string; fileName: string} | null>
```

The `downloadFiles` method generates a downloadable zip archive of the entire project:

1. Calls `provider.downloadFiles({ args: { path: './' } })`
2. Provider generates a zip file and returns a download URL
3. Returns URL and generated filename: `{projectName}-{timestamp}.zip`

This enables users to export their edited projects for local development.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:191-214]()

---

## Resource Management and Cleanup

```mermaid
graph TB
    CLEAR["SandboxManager.clear()"]
    REACTION["Dispose provider reaction"]
    SYNC["Release sync engine"]
    SESSION["Clear session"]
    
    CLEAR --> REACTION
    CLEAR --> SYNC
    CLEAR --> SESSION
    
    SYNC --> SYNC_RELEASE["sync.release()"]
    SYNC_RELEASE --> REF_COUNT{"refCount > 0?"}
    REF_COUNT -->|"Yes"| DEC["Decrement refCount"]
    REF_COUNT -->|"No"| STOP["sync.stop()"]
    STOP --> UNWATCHER["Stop watchers"]
    STOP --> CLEAR_HASH["Clear fileHashes"]
    STOP --> UNREGISTER["Remove from instances Map"]
    
    SESSION --> SESSION_CLEAR["session.clear()"]
    SESSION_CLEAR --> DISCONNECT["Disconnect provider"]
    SESSION_CLEAR --> TERM["Close terminal sessions"]
```

**Diagram: Resource Cleanup Flow**

The `clear()` method ensures proper resource disposal:

1. **Provider Reaction Disposal**: Stops MobX reaction monitoring provider state
2. **Sync Engine Release**: Decrements reference count (shared across branches)
3. **Session Cleanup**: Disconnects provider and closes terminal sessions
4. **State Reset**: Resets `preloadScriptState` to `NOT_INJECTED`

The sync engine uses reference counting because multiple branches may share the same provider connection.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:216-224](), [apps/web/client/src/services/sync-engine/sync-engine.ts:103-124]()

---

## Integration with Editor Engine

```mermaid
graph LR
    EE["EditorEngine"]
    BM["BranchesManager"]
    SM["SandboxManager"]
    ACTIVE["activeSandbox"]
    
    EE -->|"manages"| BM
    BM -->|"current branch"| SM
    EE -->|"getter"| ACTIVE
    ACTIVE -->|"returns current"| SM
    
    subgraph "Access Patterns"
        EE_FS["editorEngine.fs<br/>(CodeFileSystem)"]
        EE_PROVIDER["editorEngine.activeSandbox.session.provider"]
        EE_SYNC["editorEngine.activeSandbox.syncEngine"]
        EE_GIT["editorEngine.activeSandbox.gitManager"]
    end
    
    EE --> EE_FS
    EE --> EE_PROVIDER
    EE --> EE_SYNC
    EE --> EE_GIT
```

**Diagram: Editor Engine Integration Points**

`EditorEngine` maintains a `BranchesManager` that tracks the current branch's `SandboxManager`. The editor accesses sandbox functionality through the `activeSandbox` getter, which returns the current branch's sandbox instance. This provides convenient access to file system operations, provider state, sync status, and Git operations throughout the editor.

**Sources:** [apps/web/client/src/components/store/editor/engine/index.ts](), [apps/web/client/src/components/store/editor/sandbox/index.ts:28-37]()

---

## Error Handling

The `SandboxManager` integrates with `ErrorManager` to track and display errors:

```typescript
get errors() {
    return this.errorManager.errors;
}
```

Errors from provider connection failures, sync conflicts, or file operations are aggregated in the error manager and displayed to users through the UI. The observable `errors` getter enables reactive error display in the editor interface.

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:127-129]()

---

## Usage Example: File Tree Component

The file tree component demonstrates typical sandbox usage:

```typescript
// Hook provides CodeFileSystem instance
const { fs } = useFS(projectId, branchId);

// Read directory through file system
const { entries, loading } = useDirectory(projectId, branchId, '/');

// File operations
const handleFileSelect = async (path: string) => {
    const content = await editorEngine.readFile(path);
    // Display in editor
};

const handleRename = async (oldPath: string, newName: string) => {
    await editorEngine.rename(oldPath, newName);
    // UI updates automatically via MobX
};
```

The `useFS` hook initializes a `CodeFileSystem` instance, while `useDirectory` provides reactive directory watching. File operations flow through `EditorEngine`, which delegates to the active `SandboxManager`.

**Sources:** [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree.tsx:1-240](), [packages/file-system/src/hooks/use-fs.tsx:1-48](), [packages/file-system/src/hooks/use-dir.ts:1-54]()

---

# Page: File System Architecture

# File System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree-search.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree-search.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/brand-tab/font-panel/index.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/brand-tab/font-panel/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-operations.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-operations.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/image-grid.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/image-grid.tsx)
- [apps/web/client/src/components/store/editor/sandbox/index.ts](apps/web/client/src/components/store/editor/sandbox/index.ts)
- [apps/web/client/src/services/sync-engine/sync-engine.ts](apps/web/client/src/services/sync-engine/sync-engine.ts)
- [packages/file-system/src/code-fs.ts](packages/file-system/src/code-fs.ts)
- [packages/file-system/src/fs.ts](packages/file-system/src/fs.ts)
- [packages/file-system/src/hooks/use-dir.ts](packages/file-system/src/hooks/use-dir.ts)
- [packages/file-system/src/hooks/use-fs.tsx](packages/file-system/src/hooks/use-fs.tsx)

</details>



## Purpose and Scope

This document describes the virtual file system architecture that enables Onlook to read, write, and track changes to project files within the browser. The file system provides a unified interface for code manipulation, maintains metadata for visual editing, and synchronizes with remote sandbox providers. For information about how files synchronize with external providers, see [Sync Engine & Provider Integration](#5.2). For session and terminal management, see [Session & Terminal Management](#5.3).

## Architecture Overview

The file system architecture consists of two layers: a base `FileSystem` class that wraps ZenFS to provide virtual file operations, and a `CodeFileSystem` class that extends it with code-aware functionality including OID injection, JSX parsing, and metadata indexing.

### System Component Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        HOOKS["React Hooks<br/>(useFS, useDirectory)"]
        SANDBOX["SandboxManager"]
        EDITOR["EditorEngine"]
    end
    
    subgraph "Code File System Layer"
        CODE_FS["CodeFileSystem"]
        INDEX_CACHE["Index Cache<br/>(In-Memory)"]
        INDEX_FILE["index.json<br/>(.onlook-cache/)"]
    end
    
    subgraph "Base File System Layer"
        BASE_FS["FileSystem"]
        WATCHERS["File Watchers<br/>(Debounced Events)"]
    end
    
    subgraph "Storage Layer"
        ZENFS["ZenFS<br/>(IndexedDB Backend)"]
        INDEXED_DB[("IndexedDB<br/>(Browser Storage)")]
    end
    
    subgraph "Processing Pipeline"
        PARSER["@onlook/parser<br/>(AST Operations)"]
        OID_INJECT["OID Injection"]
        PRELOAD_INJECT["Preload Script Injection"]
        FORMATTER["Code Formatter"]
    end
    
    HOOKS --> CODE_FS
    SANDBOX --> CODE_FS
    EDITOR --> CODE_FS
    
    CODE_FS --> INDEX_CACHE
    CODE_FS --> INDEX_FILE
    CODE_FS --> BASE_FS
    CODE_FS --> PARSER
    
    PARSER --> OID_INJECT
    PARSER --> PRELOAD_INJECT
    PARSER --> FORMATTER
    
    BASE_FS --> WATCHERS
    BASE_FS --> ZENFS
    
    ZENFS --> INDEXED_DB
    
    INDEX_FILE -.persisted to.-> BASE_FS
```

**Sources:** [packages/file-system/src/code-fs.ts:1-277](), [packages/file-system/src/fs.ts:1-581](), [apps/web/client/src/components/store/editor/sandbox/index.ts:1-225]()

## Core Components

### FileSystem Class

The `FileSystem` class provides the foundational virtual file system, wrapping ZenFS to enable file operations in the browser. Each instance operates relative to a base path, treating it as the root directory.

| Component | Location | Purpose |
|-----------|----------|---------|
| `FileSystem` | [packages/file-system/src/fs.ts:15-581]() | Base virtual file system wrapper around ZenFS |
| `getFS()` | [packages/file-system/src/config.ts]() | Initializes and returns ZenFS instance |
| Base path | [packages/file-system/src/fs.ts:23]() | Root directory for all operations (e.g., `/{projectId}/{branchId}`) |

#### Key Operations

```mermaid
graph LR
    subgraph "FileSystem Operations"
        READ["readFile()<br/>readDirectory()"]
        WRITE["writeFile()<br/>writeFiles()"]
        MODIFY["moveFile()<br/>copyFile()<br/>deleteFile()"]
        WATCH["watchFile()<br/>watchDirectory()"]
    end
    
    subgraph "Path Resolution"
        INPUT["Input Path<br/>(relative)"]
        RESOLVE["path.join(basePath, inputPath)"]
        FULL["Full Path<br/>(absolute)"]
    end
    
    INPUT --> RESOLVE
    RESOLVE --> FULL
    FULL --> READ
    FULL --> WRITE
    FULL --> MODIFY
    FULL --> WATCH
```

All file operations automatically resolve paths relative to the instance's `basePath`. For example, with `basePath = '/project-123/main'`, calling `readFile('/src/App.tsx')` reads from `/project-123/main/src/App.tsx`.

**Binary Detection:** The `isTextContent()` method [packages/file-system/src/fs.ts:49-78]() examines the first 512 bytes to determine if content should be returned as a string or `Uint8Array`, checking for null bytes and excessive high bytes that indicate binary content.

**Sources:** [packages/file-system/src/fs.ts:15-581]()

### CodeFileSystem Class

`CodeFileSystem` extends `FileSystem` with code-specific functionality, automatically processing JSX/TSX files to inject OIDs, maintain metadata, and ensure code formatting consistency.

```mermaid
graph TB
    subgraph "Initialization"
        CONSTRUCT["new CodeFileSystem(projectId, branchId, options)"]
        BASE_PATH["basePath = /{projectId}/{branchId}"]
        INDEX_PATH["indexPath = /.onlook-cache/index.json"]
    end
    
    subgraph "File Operations"
        WRITE["writeFile(path, content)"]
        IS_JSX{"isJsxFile(path)?"}
        PROCESS["processJsxFile()"]
        BASE_WRITE["super.writeFile()"]
    end
    
    subgraph "JSX Processing Pipeline"
        PARSE["getAstFromContent()"]
        INJECT_PRELOAD{"isRootLayoutFile()?"}
        PRELOAD["injectPreloadScript()"]
        GET_OIDS["getFileOids()"]
        ADD_OIDS["addOidsToAst()"]
        TO_CONTENT["getContentFromAst()"]
        FORMAT["formatContent()"]
        UPDATE_META["updateMetadataForFile()"]
    end
    
    CONSTRUCT --> BASE_PATH
    CONSTRUCT --> INDEX_PATH
    
    WRITE --> IS_JSX
    IS_JSX -->|Yes| PROCESS
    IS_JSX -->|No| BASE_WRITE
    
    PROCESS --> PARSE
    PARSE --> INJECT_PRELOAD
    INJECT_PRELOAD -->|Yes| PRELOAD
    INJECT_PRELOAD -->|No| GET_OIDS
    PRELOAD --> GET_OIDS
    GET_OIDS --> ADD_OIDS
    ADD_OIDS --> TO_CONTENT
    TO_CONTENT --> FORMAT
    FORMAT --> UPDATE_META
    UPDATE_META --> BASE_WRITE
```

**Sources:** [packages/file-system/src/code-fs.ts:31-277]()

### OID Injection System

Object Identifiers (OIDs) are automatically injected into JSX elements to enable visual-to-code mapping. The system preserves existing OIDs across file modifications.

#### OID Processing Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant CFS as "CodeFileSystem"
    participant Index as "Index Cache"
    participant Parser as "@onlook/parser"
    
    App->>CFS: writeFile('App.tsx', content)
    CFS->>CFS: isJsxFile('App.tsx') → true
    CFS->>Index: getFileOids('App.tsx')
    Index-->>CFS: Set<existing OIDs>
    CFS->>Parser: getAstFromContent(content)
    Parser-->>CFS: AST
    
    alt Root Layout File
        CFS->>Parser: injectPreloadScript(ast)
    end
    
    CFS->>Parser: addOidsToAst(ast, existingOids)
    Note over Parser: Assigns OIDs to elements<br/>Reuses existing where possible
    Parser-->>CFS: Modified AST
    
    CFS->>Parser: getContentFromAst(ast, content)
    Parser-->>CFS: Code with OIDs
    
    CFS->>Parser: formatContent(path, content)
    Parser-->>CFS: Formatted code
    
    CFS->>CFS: updateMetadataForFile(path, content)
    CFS->>Parser: createTemplateNodeMap(ast, filename, branchId)
    Parser-->>CFS: Map<oid, TemplateNode>
    
    CFS->>Index: Save metadata for each OID
    CFS->>App: File written successfully
```

**Key Methods:**

| Method | File | Purpose |
|--------|------|---------|
| `processJsxFile()` | [packages/file-system/src/code-fs.ts:62-83]() | Orchestrates JSX processing pipeline |
| `getFileOids()` | [packages/file-system/src/code-fs.ts:85-95]() | Retrieves existing OIDs for a file from index |
| `addOidsToAst()` | [@onlook/parser]() | Injects OIDs into AST nodes |
| `updateMetadataForFile()` | [packages/file-system/src/code-fs.ts:97-126]() | Rebuilds metadata index for file |

**Sources:** [packages/file-system/src/code-fs.ts:46-126]()

## Index and Metadata System

The index system maintains a mapping of OIDs to JSX element metadata, enabling rapid lookup during visual editing operations.

### Index Structure

```typescript
// In-memory structure
Record<string, JsxElementMetadata>

// JsxElementMetadata fields (from index-cache.ts)
{
  oid: string;           // Unique identifier
  path: string;          // File path
  branchId: string;      // Branch identifier
  code: string;          // Element source code
  component: string;     // Component name
  startLine: number;     // Start line in file
  endLine: number;       // End line in file
  // ... additional TemplateNode fields
}
```

### Index Management Flow

```mermaid
graph TB
    subgraph "Index Lifecycle"
        LOAD["loadIndex()"]
        CACHE{"In Cache?"}
        READ_FILE["Read index.json"]
        PARSE["Parse JSON"]
        STORE["Store in Cache"]
        RETURN["Return Index"]
    end
    
    subgraph "Update Operations"
        UPDATE["updateMetadataForFile(path)"]
        CLEAR["Clear old entries for path"]
        PARSE_AST["Parse file AST"]
        CREATE_MAP["createTemplateNodeMap()"]
        EXTRACT["Extract code for each OID"]
        SAVE["saveIndex()"]
    end
    
    subgraph "Persistence"
        SAVE_CACHE["Save to In-Memory Cache"]
        DEBOUNCE["Debounced (1000ms)"]
        WRITE_DISK["Write index.json"]
    end
    
    LOAD --> CACHE
    CACHE -->|No| READ_FILE
    CACHE -->|Yes| RETURN
    READ_FILE --> PARSE
    PARSE --> STORE
    STORE --> RETURN
    
    UPDATE --> CLEAR
    CLEAR --> PARSE_AST
    PARSE_AST --> CREATE_MAP
    CREATE_MAP --> EXTRACT
    EXTRACT --> SAVE
    
    SAVE --> SAVE_CACHE
    SAVE_CACHE --> DEBOUNCE
    DEBOUNCE --> WRITE_DISK
```

**Index Caching:** The system uses a two-tier caching strategy:
1. **In-Memory Cache** [packages/file-system/src/index-cache.ts]() - Immediate access to index data
2. **Persistent Storage** - Debounced writes to `.onlook-cache/index.json` [packages/file-system/src/code-fs.ts:254]()

**Index Rebuild:** The `rebuildIndex()` method [packages/file-system/src/code-fs.ts:139-191]() scans all JSX/TSX files in batches of 10, parsing each to extract OIDs and metadata. This runs on initial sync and can be triggered manually.

**Sources:** [packages/file-system/src/code-fs.ts:85-191](), [packages/file-system/src/index-cache.ts]()

## File Watching System

The file system implements a debounced watching mechanism to detect changes and trigger callbacks without overwhelming consumers.

### Watch Architecture

```mermaid
graph TB
    subgraph "Watch Setup"
        WATCH_DIR["watchDirectory(path, callback)"]
        SETUP_RECURSIVE["setupWatchersRecursive()"]
        SETUP_WATCHER["setupWatcher(dirPath)"]
        FS_WATCH["fs.watch(dirPath)"]
    end
    
    subgraph "Event Processing"
        FS_EVENT["FS Event<br/>(change/rename)"]
        DEBOUNCE["Debounce (50ms)"]
        DETERMINE_TYPE{"Determine Event Type"}
        STAT["fs.stat(path)"]
        EXISTS{"File Exists?"}
    end
    
    subgraph "Event Types"
        CREATE["'create'<br/>New file/directory"]
        UPDATE["'update'<br/>Modified file"]
        DELETE["'delete'<br/>Removed file"]
    end
    
    subgraph "Callback Execution"
        CALLBACK["User Callback"]
        WATCH_NEW{"Is Directory?"}
        SETUP_NEW["Setup watchers<br/>for new directory"]
    end
    
    WATCH_DIR --> SETUP_RECURSIVE
    SETUP_RECURSIVE --> SETUP_WATCHER
    SETUP_WATCHER --> FS_WATCH
    
    FS_WATCH --> FS_EVENT
    FS_EVENT --> DEBOUNCE
    DEBOUNCE --> DETERMINE_TYPE
    
    DETERMINE_TYPE --> STAT
    STAT --> EXISTS
    EXISTS -->|Yes| CREATE
    EXISTS -->|Yes| UPDATE
    EXISTS -->|No| DELETE
    
    CREATE --> CALLBACK
    UPDATE --> CALLBACK
    DELETE --> CALLBACK
    
    CALLBACK --> WATCH_NEW
    WATCH_NEW -->|Yes| SETUP_NEW
```

**Event Types:** [packages/file-system/src/types.ts]()
- `create` - New file or directory added
- `update` - Existing file modified
- `delete` - File or directory removed
- `rename` - File moved (with `oldPath` property)

**Debouncing:** All watch events are debounced by 50ms [packages/file-system/src/fs.ts:316-342]() to prevent multiple rapid callbacks when the underlying file system hasn't finished writing.

**Recursive Watching:** Directory watchers automatically set up child watchers for subdirectories [packages/file-system/src/fs.ts:448-463](), maintaining a complete watch tree.

**Sources:** [packages/file-system/src/fs.ts:302-472]()

## Integration with Sandbox Manager

The `SandboxManager` delegates all file operations to `CodeFileSystem`, providing a convenient API for the editor engine while managing synchronization lifecycle.

### SandboxManager File Operations

```mermaid
graph LR
    subgraph "SandboxManager API"
        READ_FILE["readFile(path)"]
        WRITE_FILE["writeFile(path, content)"]
        DELETE_FILE["deleteFile(path)"]
        RENAME["rename(oldPath, newPath)"]
        LIST_FILES["listAllFiles()<br/>listFilesRecursively()"]
        FILE_EXISTS["fileExists(path)"]
    end
    
    subgraph "CodeFileSystem"
        FS["CodeFileSystem<br/>Instance"]
        FS_READ["fs.readFile()"]
        FS_WRITE["fs.writeFile()"]
        FS_DELETE["fs.deleteFile()"]
        FS_MOVE["fs.moveFile()"]
        FS_LIST["fs.listAll()<br/>fs.listFiles()"]
        FS_EXISTS["fs.exists()"]
    end
    
    READ_FILE --> FS_READ
    WRITE_FILE --> FS_WRITE
    DELETE_FILE --> FS_DELETE
    RENAME --> FS_MOVE
    LIST_FILES --> FS_LIST
    FILE_EXISTS --> FS_EXISTS
    
    FS_READ --> FS
    FS_WRITE --> FS
    FS_DELETE --> FS
    FS_MOVE --> FS
    FS_LIST --> FS
    FS_EXISTS --> FS
```

**Initialization Flow:** [apps/web/client/src/components/store/editor/sandbox/index.ts:28-63]()

1. `SandboxManager` constructor receives a `CodeFileSystem` instance
2. When provider becomes available, `initializeSyncEngine()` is called
3. Sync engine starts, pulling files from sandbox
4. `fs.rebuildIndex()` runs to populate metadata

**Sources:** [apps/web/client/src/components/store/editor/sandbox/index.ts:20-224]()

## React Hooks API

The file system provides React hooks for declarative file system access in components.

### useFS Hook

```typescript
// Hook signature
function useFS(projectId: string, branchId: string): {
  fs: CodeFileSystem | null;
  isInitializing: boolean;
  error: Error | null;
}
```

**Lifecycle:**

```mermaid
stateDiagram-v2
    [*] --> Initializing: Component Mounts
    Initializing --> Ready: initialize() succeeds
    Initializing --> Error: initialize() fails
    Ready --> Cleanup: Component Unmounts
    Error --> Cleanup: Component Unmounts
    Cleanup --> [*]: cleanup() called
    
    note right of Initializing
        isInitializing: true
        fs: null
        error: null
    end note
    
    note right of Ready
        isInitializing: false
        fs: CodeFileSystem
        error: null
    end note
    
    note right of Error
        isInitializing: false
        fs: null
        error: Error
    end note
```

**Usage Example:**

```typescript
// Component using file system
function FilePanel({ projectId, branchId }) {
  const { fs, isInitializing, error } = useFS(projectId, branchId);
  
  if (isInitializing) return <Loading />;
  if (error) return <Error error={error} />;
  if (!fs) return null;
  
  // Use fs for operations
  const handleSave = async () => {
    await fs.writeFile('/src/App.tsx', content);
  };
}
```

**Sources:** [packages/file-system/src/hooks/use-fs.tsx:1-48]()

### useDirectory Hook

```typescript
// Hook signature
function useDirectory(projectId: string, branchId: string, path: string): {
  entries: FileEntry[];
  loading: boolean;
  error: Error | null;
}
```

The `useDirectory` hook provides reactive access to directory contents, automatically refreshing when files change.

**Watch Mechanism:**

```mermaid
sequenceDiagram
    participant Hook as "useDirectory"
    participant FS as "CodeFileSystem"
    participant Watcher as "Directory Watcher"
    participant UI as "Component"
    
    Hook->>FS: readDirectory(path)
    FS-->>Hook: FileEntry[]
    Hook->>UI: Update entries state
    
    Hook->>FS: watchDirectory(path, callback)
    FS-->>Hook: cleanup function
    
    Note over Watcher: File changes detected
    Watcher->>FS: File event triggered
    FS->>Hook: Callback invoked
    Hook->>FS: readDirectory(path)
    FS-->>Hook: Updated FileEntry[]
    Hook->>UI: Re-render with new entries
    
    Note over Hook: Component unmounts
    Hook->>Watcher: cleanup() - stop watching
```

**Auto-refresh:** The hook sets up a directory watcher [packages/file-system/src/hooks/use-dir.ts:32-34]() that automatically reloads entries when changes occur, ensuring UI stays synchronized.

**Sources:** [packages/file-system/src/hooks/use-dir.ts:1-54]()

## File Tree Integration

The file system integrates with the code panel's file tree UI to provide browsing, searching, and file operations.

### File Tree Data Flow

```mermaid
graph TB
    subgraph "Component Layer"
        FILE_TREE["FileTree Component"]
        TREE_NODE["FileTreeNode"]
        TREE_ROW["FileTreeRow"]
    end
    
    subgraph "State Management"
        USE_DIR["useDirectory(projectId, branchId, '/')"]
        FILE_ENTRIES["fileEntries: FileEntry[]"]
        FLAT_INDEX["flatEntryIndex: Map<path, FileEntry>"]
    end
    
    subgraph "Operations"
        SELECT["onFileSelect(path)"]
        DELETE["onDeleteFile(path)"]
        RENAME["onRenameFile(oldPath, newPath)"]
        REFRESH["onRefresh()"]
    end
    
    subgraph "Search & Filter"
        SEARCH_INPUT["Search Input"]
        FILTER_LOGIC["Filter by name/path"]
        FILTERED["filteredFiles"]
    end
    
    USE_DIR --> FILE_ENTRIES
    FILE_ENTRIES --> FLAT_INDEX
    FILE_ENTRIES --> FILE_TREE
    FLAT_INDEX --> FILE_TREE
    
    FILE_TREE --> SEARCH_INPUT
    SEARCH_INPUT --> FILTER_LOGIC
    FILTER_LOGIC --> FILTERED
    FILTERED --> TREE_ROW
    
    TREE_ROW --> TREE_NODE
    TREE_NODE --> SELECT
    TREE_NODE --> DELETE
    TREE_NODE --> RENAME
    
    FILE_TREE --> REFRESH
```

**Flat Index:** The `FileTree` component maintains a flat `Map<path, FileEntry>` [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree.tsx:40-54]() for efficient path-based lookups during selection and search operations.

**Search Algorithm:** When searching [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree.tsx:82-122]():
1. Find all matching entries by name or path
2. Add parent paths to ensure tree structure
3. Filter entries recursively to build result tree

**Sources:** [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree.tsx:1-240]()

## Performance Considerations

### Batch Processing

The index rebuild processes files in batches to avoid blocking the UI:

```typescript
// Process 10 files at a time
const BATCH_SIZE = 10;
for (let i = 0; i < jsxFiles.length; i += BATCH_SIZE) {
  const batch = jsxFiles.slice(i, i + BATCH_SIZE);
  await Promise.all(batch.map(async (entry) => {
    // Process entry
  }));
}
```

**Sources:** [packages/file-system/src/code-fs.ts:148-183]()

### Debounced Persistence

Index writes are debounced by 1000ms to batch multiple rapid changes:

```typescript
private debouncedSaveIndexToFile = debounce(
  this.undobounceSaveIndexToFile, 
  1000
);
```

**Sources:** [packages/file-system/src/code-fs.ts:254]()

### File Watch Debouncing

File system events are debounced by 50ms to prevent redundant callbacks during rapid successive writes.

**Sources:** [packages/file-system/src/fs.ts:316-342]()

## Cleanup and Resource Management

### Cleanup Responsibilities

| Component | Cleanup Actions |
|-----------|-----------------|
| `CodeFileSystem` | Flush pending index writes, clear index cache, call `super.cleanup()` |
| `FileSystem` | Close all watchers, clear timeout map |
| `useFS` hook | Call `fs.cleanup()` on unmount |
| `useDirectory` hook | Return watcher cleanup function |

**Index Cleanup:** [packages/file-system/src/code-fs.ts:264-271]()
```typescript
async cleanup(): Promise<void> {
  // Ensure final index write
  if (getIndexFromCache(cacheKey)) {
    await this.undobounceSaveIndexToFile();
  }
  clearIndexCache(cacheKey);
}
```

**Watcher Cleanup:** [packages/file-system/src/fs.ts:567-579]()
```typescript
cleanup(): void {
  // Close all watchers
  for (const watchers of this.watchers.values()) {
    watchers.forEach((w) => w.close());
  }
  this.watchers.clear();
  
  // Clear pending timeouts
  for (const timeout of this.watcherTimeouts.values()) {
    clearTimeout(timeout);
  }
  this.watcherTimeouts.clear();
}
```

**Sources:** [packages/file-system/src/code-fs.ts:264-271](), [packages/file-system/src/fs.ts:567-579]()

---

# Page: Sync Engine & Provider Integration

# Sync Engine & Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree-search.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree-search.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/code-panel/code-tab/sidebar/file-tree.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/brand-tab/font-panel/index.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/brand-tab/font-panel/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-operations.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/hooks/use-image-operations.tsx)
- [apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/image-grid.tsx](apps/web/client/src/app/project/[id]/_components/left-panel/design-panel/image-tab/image-grid.tsx)
- [apps/web/client/src/components/store/editor/sandbox/index.ts](apps/web/client/src/components/store/editor/sandbox/index.ts)
- [apps/web/client/src/services/sync-engine/sync-engine.ts](apps/web/client/src/services/sync-engine/sync-engine.ts)
- [packages/file-system/src/code-fs.ts](packages/file-system/src/code-fs.ts)
- [packages/file-system/src/fs.ts](packages/file-system/src/fs.ts)
- [packages/file-system/src/hooks/use-dir.ts](packages/file-system/src/hooks/use-dir.ts)
- [packages/file-system/src/hooks/use-fs.tsx](packages/file-system/src/hooks/use-fs.tsx)

</details>



## Purpose & Scope

This document describes the bidirectional file synchronization system between the remote CodeSandbox provider and the local virtual file system. The `CodeProviderSync` class manages real-time synchronization with hash-based change detection to prevent echo loops, while the `SandboxManager` orchestrates its lifecycle. For details on file system operations and JSX processing, see [File System Architecture](#5.1). For session and terminal management, see [Session & Terminal Management](#5.3).

## Architecture Overview

The sync engine establishes a two-way communication channel between the remote sandbox and local filesystem, using hashing to detect genuine changes and prevent infinite loops.

```mermaid
graph TB
    subgraph "Sync Management Layer"
        SandboxManager["SandboxManager<br/>apps/web/client/src/components/store/editor/sandbox/index.ts"]
        CodeProviderSync["CodeProviderSync<br/>apps/web/client/src/services/sync-engine/sync-engine.ts"]
    end
    
    subgraph "Local File System"
        CodeFileSystem["CodeFileSystem<br/>packages/file-system/src/code-fs.ts"]
        FileSystem["FileSystem<br/>packages/file-system/src/fs.ts"]
        ZenFS["ZenFS<br/>In-memory FS"]
    end
    
    subgraph "Remote Provider"
        Provider["Provider<br/>@onlook/code-provider"]
        ProviderFileWatcher["ProviderFileWatcher<br/>Remote file observer"]
        ProviderFS["Provider Filesystem<br/>CodeSandbox files"]
    end
    
    subgraph "Change Detection"
        FileHashCache["Map<string, string><br/>SHA-256 file hashes"]
        LocalWatcher["Local Watcher<br/>fs.watchDirectory()"]
    end
    
    SandboxManager -->|"getInstance()"| CodeProviderSync
    SandboxManager -->|"provides"| Provider
    SandboxManager -->|"provides"| CodeFileSystem
    
    CodeProviderSync -->|"start()<br/>stop()<br/>pause()"| CodeProviderSync
    CodeProviderSync -->|"readFile()<br/>writeFile()"| Provider
    CodeProviderSync -->|"writeFile()<br/>readFile()"| CodeFileSystem
    CodeProviderSync -->|"stores hashes"| FileHashCache
    
    CodeProviderSync -->|"watchFiles()"| ProviderFileWatcher
    CodeProviderSync -->|"watchDirectory()"| LocalWatcher
    
    ProviderFileWatcher -->|"onChange"| CodeProviderSync
    LocalWatcher -->|"onChange"| CodeProviderSync
    
    Provider -->|"accesses"| ProviderFS
    CodeFileSystem -->|"extends"| FileSystem
    FileSystem -->|"uses"| ZenFS
    
    FileHashCache -.->|"dedup check"| CodeProviderSync
```

**Sources:**
- [apps/web/client/src/services/sync-engine/sync-engine.ts:1-712]()
- [apps/web/client/src/components/store/editor/sandbox/index.ts:20-224]()
- [packages/file-system/src/fs.ts:1-580]()
- [packages/file-system/src/code-fs.ts:1-277]()

## CodeProviderSync Class

### Singleton Pattern & Reference Counting

`CodeProviderSync` uses a singleton pattern with reference counting to ensure multiple components can share the same sync instance for a given provider and filesystem combination.

```mermaid
graph LR
    subgraph "Static Registry"
        InstanceMap["Map<string, SyncInstance><br/>CodeProviderSync.instances"]
    end
    
    subgraph "SyncInstance Interface"
        SyncObj["sync: CodeProviderSync"]
        RefCount["refCount: number"]
    end
    
    subgraph "Key Generation"
        GenerateKey["generateKey(sandboxId, fs)<br/>Returns: sandboxId:rootPath"]
    end
    
    Consumer1["Component A"] -->|"getInstance()"| CodeProviderSync
    Consumer2["Component B"] -->|"getInstance()"| CodeProviderSync
    
    CodeProviderSync -->|"generateKey()"| GenerateKey
    GenerateKey -->|"lookup/create"| InstanceMap
    InstanceMap -->|"contains"| SyncObj
    InstanceMap -->|"contains"| RefCount
    
    Consumer1 -->|"release()"| CodeProviderSync
    Consumer2 -->|"release()"| CodeProviderSync
    
    CodeProviderSync -.->|"refCount <= 0<br/>stop() & delete"| InstanceMap
```

The `getInstance()` method returns an existing instance if one exists for the same sandbox and filesystem, incrementing the reference count. When `release()` is called, the reference count decrements, and when it reaches zero, the sync is stopped and removed from the registry.

**Sources:**
- [apps/web/client/src/services/sync-engine/sync-engine.ts:27-124]()

### Sync Configuration & Path Filtering

The sync engine accepts configuration to include or exclude specific paths from synchronization.

| Configuration | Type | Default | Purpose |
|--------------|------|---------|---------|
| `include` | `string[]` | `[]` | Paths to explicitly include (if specified, only these are synced) |
| `exclude` | `string[]` | `[]` | Paths to exclude from sync |
| `DEFAULT_EXCLUDES` | `string[]` | `['node_modules', '.git', '.next', 'dist', 'build', '.turbo']` | Always excluded directories |

The `shouldSync()` method determines if a file should be synchronized based on these rules:

1. Check if path matches any exclude pattern (directory name or path segment)
2. If includes are specified, check if path starts with any include pattern
3. Return true if not excluded and (no includes specified OR path is included)

**Sources:**
- [apps/web/client/src/services/sync-engine/sync-engine.ts:12-52]()
- [apps/web/client/src/services/sync-engine/sync-engine.ts:337-358]()

### Hash-Based Change Detection

To prevent echo loops where local changes trigger remote updates which trigger local updates, the sync engine maintains a `Map<string, string>` of SHA-256 file hashes.

```mermaid
graph TB
    subgraph "Hash Calculation"
        Content["File Content<br/>string | Uint8Array"]
        Encoder["TextEncoder<br/>encode to Uint8Array"]
        Hash["crypto.subtle.digest('SHA-256')<br/>Returns hex string"]
    end
    
    subgraph "Hash Cache Usage"
        LocalChange["Local File Changed"]
        ReadContent["Read file content"]
        CalcHash["Calculate hash"]
        CheckCache["Compare with<br/>fileHashes.get(path)"]
        UpdateCache["fileHashes.set(path, hash)"]
        SyncToProvider["Write to Provider"]
    end
    
    subgraph "Remote Change Detection"
        RemoteChange["Provider File Changed"]
        FetchContent["Fetch content"]
        CalcRemoteHash["Calculate hash"]
        CheckRemoteCache["Compare with<br/>fileHashes.get(path)"]
        UpdateRemoteCache["fileHashes.set(path, hash)"]
        SyncToLocal["Write to Local FS"]
    end
    
    Content --> Encoder
    Encoder --> Hash
    
    LocalChange --> ReadContent
    ReadContent --> CalcHash
    CalcHash --> CheckCache
    CheckCache -->|"Same hash<br/>(echo detected)"| Skip["Skip sync<br/>return early"]
    CheckCache -->|"Different hash"| UpdateCache
    UpdateCache --> SyncToProvider
    
    RemoteChange --> FetchContent
    FetchContent --> CalcRemoteHash
    CalcRemoteHash --> CheckRemoteCache
    CheckRemoteCache -->|"Same hash"| SkipLocal["Skip sync"]
    CheckRemoteCache -->|"Different hash"| UpdateRemoteCache
    UpdateRemoteCache --> SyncToLocal
```

The `hashContent()` function computes SHA-256 hashes using the Web Crypto API. When a file changes locally, the sync engine checks if the new hash matches the cached hash before pushing to the provider. Similarly, when a remote change is detected, the hash is checked before pulling to local.

**Sources:**
- [apps/web/client/src/services/sync-engine/sync-engine.ts:19-25]()
- [apps/web/client/src/services/sync-engine/sync-engine.ts:41-42]()
- [apps/web/client/src/services/sync-engine/sync-engine.ts:628-634]()
- [apps/web/client/src/services/sync-engine/sync-engine.ts:523-534]()

## Sync Lifecycle

The sync engine follows a specific initialization and operational flow:

```mermaid
stateDiagram-v2
    [*] --> NotRunning: "new CodeProviderSync()"
    
    NotRunning --> Starting: "start()"
    Starting --> PullingFromSandbox: "pullFromSandbox()"
    PullingFromSandbox --> SettingUpWatchers: "setupWatching()"
    SettingUpWatchers --> PushingModifiedFiles: "pushModifiedFilesToSandbox()"
    PushingModifiedFiles --> Running: "Sync Active"
    
    Running --> Paused: "pause()"
    Paused --> Running: "unpause()<br/>+ pullFromSandbox()"
    
    Running --> Stopped: "stop()"
    Paused --> Stopped: "stop()"
    Stopped --> [*]
    
    Running --> Running: "Provider/Local Changes"
    
    note right of PullingFromSandbox
        1. List all sandbox files
        2. Delete local files not in sandbox
        3. Create directories
        4. Write files & cache hashes
    end note
    
    note right of SettingUpWatchers
        1. Setup provider watcher
        2. Setup local watcher
        3. Both watchers respect pause state
    end note
    
    note right of PushingModifiedFiles
        Push JSX/TSX files with OIDs
        back to sandbox
    end note
```

**Sources:**
- [apps/web/client/src/services/sync-engine/sync-engine.ts:150-166]()
- [apps/web/client/src/services/sync-engine/sync-engine.ts:168-183]()
- [apps/web/client/src/services/sync-engine/sync-engine.ts:130-148]()

### Initial Pull from Sandbox

The `pullFromSandbox()` method performs a complete synchronization from the remote sandbox to the local filesystem:

1. **List all sandbox files** recursively using `getAllSandboxFiles('./')`
2. **Identify deletions**: Find local entries that don't exist in sandbox
3. **Delete stale local files/directories**
4. **Collect directories and files** to create/write
5. **Create directories first** to ensure structure exists
6. **Write files sequentially** to avoid race conditions
7. **Cache hashes** for all written files

**Sources:**
- [apps/web/client/src/services/sync-engine/sync-engine.ts:185-262]()
- [apps/web/client/src/services/sync-engine/sync-engine.ts:264-301]()

### Pushing Modified Files to Sandbox

After the initial pull, the sync engine pushes locally modified JSX/TSX files back to the sandbox. This is necessary because the local `CodeFileSystem` may have injected OIDs into these files during the pull.

```mermaid
sequenceDiagram
    participant Sync as CodeProviderSync
    participant Local as CodeFileSystem
    participant Provider as Provider (CodeSandbox)
    
    Sync->>Local: listFiles('/')
    Local-->>Sync: All file paths
    
    Sync->>Sync: Filter JSX/TSX files
    
    loop For each JSX/TSX file
        Sync->>Local: readFile(filePath)
        Local-->>Sync: Processed content<br/>(with OIDs)
        Sync->>Provider: writeFile(path, content)
    end
```

This ensures that the sandbox has the same OID-annotated code as the local filesystem, enabling element tracking to work correctly.

**Sources:**
- [apps/web/client/src/services/sync-engine/sync-engine.ts:303-335]()

### Bidirectional Watching

Once initialization completes, the sync engine establishes bidirectional file watching:

#### Provider Watcher

The provider watcher monitors remote file changes and handles:

- **Add/Change events**: 
  - Detect rename operations (change event with 2 paths)
  - Handle regular file creation/updates
  - Recursively sync new directories and their contents
- **Delete events**: Remove files/directories locally
- **Hash checking**: Skip sync if content hash unchanged

#### Local Watcher

The local watcher monitors filesystem changes and handles:

- **Create/Update events**:
  - Check if it's a directory or file
  - Calculate hash and check for echo
  - Write to provider if hash differs
- **Delete events**: Delete from provider
- **Rename events**: Call provider's `renameFile()` method

Both watchers respect the `isPaused` flag to avoid processing changes during bulk operations like git restore.

**Sources:**
- [apps/web/client/src/services/sync-engine/sync-engine.ts:360-592]()
- [apps/web/client/src/services/sync-engine/sync-engine.ts:594-711]()

## Provider Interface Integration

The `Provider` interface from `@onlook/code-provider` abstracts the CodeSandbox SDK. The sync engine uses the following provider methods:

| Method | Purpose | Arguments | Returns |
|--------|---------|-----------|---------|
| `readFile()` | Read file content | `{ args: { path } }` | `{ file: { type, content } }` |
| `writeFile()` | Write file content | `{ args: { path, content, overwrite } }` | `void` |
| `listFiles()` | List directory entries | `{ args: { path } }` | `{ files: FileEntry[] }` |
| `deleteFiles()` | Delete file/directory | `{ args: { path, recursive } }` | `void` |
| `renameFile()` | Rename file/directory | `{ args: { oldPath, newPath } }` | `void` |
| `statFile()` | Get file metadata | `{ args: { path } }` | `{ type: 'file' \| 'directory' }` |
| `createDirectory()` | Create directory | `{ args: { path } }` | `void` |
| `watchFiles()` | Watch for changes | `{ args: { path, recursive, excludes }, onFileChange }` | `{ watcher: ProviderFileWatcher }` |

The `watchFiles()` method accepts a callback that receives file change events with this structure:

```typescript
interface FileChangeEvent {
    type: 'add' | 'change' | 'remove';
    paths: string[];
}
```

**Sources:**
- [apps/web/client/src/services/sync-engine/sync-engine.ts:7-7]()
- [apps/web/client/src/services/sync-engine/sync-engine.ts:227-236]()
- [apps/web/client/src/services/sync-engine/sync-engine.ts:363-579]()

## File System Integration

### CodeFileSystem Processing

The `CodeFileSystem` class extends the base `FileSystem` and adds JSX processing capabilities. When the sync engine writes files to the local filesystem, `CodeFileSystem.writeFile()` intercepts JSX/TSX files and:

1. Parse AST from content
2. Inject preload script into root layout files
3. Add OIDs to elements (preserving existing OIDs)
4. Format the content
5. Update metadata index

This processing happens transparently to the sync engine, which simply calls `fs.writeFile()`.

**Sources:**
- [packages/file-system/src/code-fs.ts:46-83]()

### FileSystem Base Class

The base `FileSystem` class wraps ZenFS and provides:

- **Path management**: Treats a base path as the root (e.g., `/projectId/branchId`)
- **Automatic directory creation**: Ensures parent directories exist before writing files
- **Text/binary detection**: Automatically detects content type when reading
- **File watching**: Debounced watchers with timeout management
- **Recursive operations**: Handles directory trees for copy/delete/move

The `watchDirectory()` method recursively sets up watchers on all subdirectories and emits events with a 50ms debounce to avoid processing rapid successive changes.

**Sources:**
- [packages/file-system/src/fs.ts:15-580]()
- [packages/file-system/src/fs.ts:369-472]()

## SandboxManager Integration

The `SandboxManager` class orchestrates the sync engine lifecycle within the editor:

```mermaid
sequenceDiagram
    participant EM as EditorEngine
    participant SM as SandboxManager
    participant Session as SessionManager
    participant Sync as CodeProviderSync
    participant FS as CodeFileSystem
    
    EM->>SM: new SandboxManager(branch, fs)
    EM->>SM: init()
    SM->>Session: start(sandboxId)
    
    Note over Session: Connects to sandbox<br/>(may take time)
    
    Session-->>SM: provider available<br/>(MobX reaction)
    
    SM->>Sync: getInstance(provider, fs, sandboxId)
    Sync-->>SM: sync instance (refCount=1)
    SM->>Sync: start()
    Sync->>Sync: pullFromSandbox()
    Sync->>Sync: setupWatching()
    Sync->>Sync: pushModifiedFilesToSandbox()
    
    Note over SM,Sync: Sync is now active
    
    EM->>SM: readFile(path)
    SM->>FS: readFile(path)
    FS-->>SM: content
    SM-->>EM: content
    
    EM->>SM: writeFile(path, content)
    SM->>FS: writeFile(path, content)
    Note over FS,Sync: Local watcher triggers
    Sync->>Sync: Push to provider
    
    EM->>SM: clear()
    SM->>Sync: release()
    Note over Sync: refCount decremented<br/>stop() if refCount=0
    SM->>Session: clear()
```

The `SandboxManager` uses a MobX reaction to watch for the provider becoming available. When it does, it initializes the sync engine:

```typescript
reaction(
    () => this.session.provider,
    async (provider) => {
        if (provider) {
            await this.initializeSyncEngine(provider);
            await this.gitManager.init();
        } else if (this.sync) {
            this.sync.release();
            this.sync = null;
        }
    },
    { fireImmediately: true }
)
```

**Sources:**
- [apps/web/client/src/components/store/editor/sandbox/index.ts:39-89]()
- [apps/web/client/src/components/store/editor/sandbox/index.ts:216-224]()

## Sync Behavior Details

### Path Normalization

The sync engine normalizes paths to handle inconsistencies between the provider and local filesystem. The `normalizePath()` helper removes duplicate path prefixes:

```typescript
// Provider may return paths like "src/components/Button.tsx" or "/src/components/Button.tsx"
// Normalize to consistent format
const normalizedPath = normalizePath(path);
```

**Sources:**
- [apps/web/client/src/components/store/editor/sandbox/helpers.ts]() (referenced in imports)

### Rename Detection

Rename operations are detected by examining change events with exactly 2 paths. The sync engine:

1. Checks if both paths should be synced
2. Attempts to rename locally if old file exists
3. Updates hash tracking with new path
4. Falls back to create if old file doesn't exist

**Sources:**
- [apps/web/client/src/services/sync-engine/sync-engine.ts:377-429]()
- [apps/web/client/src/services/sync-engine/sync-engine.ts:673-702]()

### Directory Synchronization

When a directory is added in the provider, the sync engine:

1. Creates the directory locally
2. Recursively syncs all contents using `syncDirectoryContents()`
3. Handles nested directories and files
4. Updates hash cache for all files

This ensures that entire directory trees are synchronized correctly, even if the provider's watcher only reports the top-level directory creation.

**Sources:**
- [apps/web/client/src/services/sync-engine/sync-engine.ts:447-508]()

### Pause/Unpause for Git Operations

The `pause()` and `unpause()` methods allow bulk operations (like `git restore`) to complete without triggering sync loops:

```mermaid
sequenceDiagram
    participant Git as GitManager
    participant Sync as CodeProviderSync
    participant Provider as Provider
    participant Local as Local FS
    
    Git->>Sync: pause()
    Note over Sync: isPaused = true<br/>Ignore all events
    
    Git->>Git: Perform git restore
    Note over Local: Many files changed
    Note over Sync: Events ignored
    
    Git->>Sync: unpause()
    Sync->>Sync: pullFromSandbox()
    Note over Sync: Reconcile state
    Sync->>Sync: isPaused = false
    
    Note over Sync: Resume normal sync
```

During the pause, file change events from both the provider and local filesystem are ignored. When unpaused, the sync engine performs a fresh pull from the sandbox to ensure consistency.

**Sources:**
- [apps/web/client/src/services/sync-engine/sync-engine.ts:130-148]()
- [apps/web/client/src/services/sync-engine/sync-engine.ts:370-373]()
- [apps/web/client/src/services/sync-engine/sync-engine.ts:597-600]()

---

# Page: Session & Terminal Management

# Session & Terminal Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx)
- [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx](apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx)
- [apps/web/client/src/app/project/[id]/_components/main.tsx](apps/web/client/src/app/project/[id]/_components/main.tsx)
- [apps/web/client/src/app/projects/page.tsx](apps/web/client/src/app/projects/page.tsx)
- [apps/web/client/src/components/store/editor/sandbox/session.ts](apps/web/client/src/components/store/editor/sandbox/session.ts)
- [apps/web/client/src/components/store/editor/sandbox/terminal.ts](apps/web/client/src/components/store/editor/sandbox/terminal.ts)
- [apps/web/client/src/components/ui/avatar-dropdown/index.tsx](apps/web/client/src/components/ui/avatar-dropdown/index.tsx)
- [apps/web/client/src/components/ui/settings-modal/with-project.tsx](apps/web/client/src/components/ui/settings-modal/with-project.tsx)

</details>



The Session & Terminal Management system manages the lifecycle of sandbox connections and provides terminal access to the running development environment. The `SessionManager` class orchestrates `Provider` connections, the `CLISessionImpl` class wraps terminal instances, and the UI components render xterm.js terminals in the editor's bottom bar.

For the broader sandbox architecture, see page 5. For file system synchronization, see page 5.2.

## Architecture Overview

The session system connects the Onlook editor to remote sandbox environments via the `@onlook/code-provider` package, while terminal management wraps `ProviderTerminal` and `ProviderTask` instances with xterm.js for UI rendering.

```mermaid
graph TD
    subgraph "State Layer"
        SessionManager["SessionManager<br/>(session.ts)"]
        terminalSessions["Map&lt;string, CLISession&gt;<br/>terminalSessions"]
    end
    
    subgraph "Provider Layer"
        Provider["Provider<br/>(@onlook/code-provider)"]
        ProviderTerminal["ProviderTerminal<br/>(interactive shell)"]
        ProviderTask["ProviderTask<br/>(dev server)"]
    end
    
    subgraph "Terminal Wrapper"
        CLISessionImpl["CLISessionImpl<br/>(terminal.ts)"]
        xterm["Terminal<br/>(xterm.js)"]
        fitAddon["FitAddon<br/>(@xterm/addon-fit)"]
    end
    
    subgraph "UI Layer"
        BottomBar["BottomBar"]
        TerminalArea["TerminalArea<br/>(terminal-area.tsx)"]
        TerminalComponent["Terminal Component<br/>(terminal.tsx)"]
    end
    
    SessionManager --> Provider
    SessionManager --> terminalSessions
    terminalSessions --> CLISessionImpl
    Provider --> ProviderTerminal
    Provider --> ProviderTask
    CLISessionImpl --> ProviderTerminal
    CLISessionImpl --> ProviderTask
    CLISessionImpl --> xterm
    CLISessionImpl --> fitAddon
    BottomBar --> TerminalArea
    TerminalArea --> TerminalComponent
    TerminalComponent --> xterm
```

**Session and Terminal Component Relationships**

Sources: [apps/web/client/src/components/store/editor/sandbox/session.ts:8-19](), [apps/web/client/src/components/store/editor/sandbox/terminal.ts:38-57](), [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx:14-22](), [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx:46-54]()

## SessionManager Class

The `SessionManager` class is instantiated per branch and manages the `Provider` connection to the CodeSandbox environment. It owns the `terminalSessions` map and provides methods for connection lifecycle, command execution, and dev server control.

```mermaid
classDiagram
    class SessionManager {
        +Provider provider
        +boolean isConnecting
        +Map~string, CLISession~ terminalSessions
        +string activeTerminalSessionId
        -Branch branch
        -ErrorManager errorManager
        
        +start(sandboxId: string, userId?: string) Promise~void~
        +restartDevServer() Promise~boolean~
        +readDevServerLogs() Promise~string~
        +getTerminalSession(id: string) TerminalSession
        +createTerminalSessions(provider: Provider) Promise~void~
        +disposeTerminal(id: string) Promise~void~
        +hibernate(sandboxId: string) Promise~void~
        +reconnect(sandboxId: string, userId?: string) Promise~void~
        +restartProvider(sandboxId: string, userId?: string) Promise~void~
        +ping() Promise~boolean~
        +runCommand(command: string, streamCallback?, ignoreError: boolean) Promise~Result~
        +clear() Promise~void~
    }
    
    class CLISession {
        <<interface>>
        +string id
        +string name
        +CLISessionType type
        +ProviderTerminal terminal
        +ProviderTask task
        +Terminal xterm
        +FitAddon fitAddon
    }
    
    class Provider {
        <<external>>
        +createTerminal() ProviderTerminal
        +getTask(args) ProviderTask
        +runCommand(args) CommandResult
        +reconnect() void
        +destroy() void
    }
    
    SessionManager --> CLISession : manages
    SessionManager --> Provider : owns
```

**SessionManager Class Structure**

The `SessionManager` maintains state for sandbox connectivity and terminal sessions:

| Property | Type | Description |
|----------|------|-------------|
| `provider` | `Provider \| null` | Active CodeProvider client instance [apps/web/client/src/components/store/editor/sandbox/session.ts:9]() |
| `isConnecting` | `boolean` | Connection status flag [apps/web/client/src/components/store/editor/sandbox/session.ts:10]() |
| `terminalSessions` | `Map<string, CLISession>` | Active terminal instances keyed by session ID [apps/web/client/src/components/store/editor/sandbox/session.ts:11]() |
| `activeTerminalSessionId` | `string` | Currently selected terminal ID (default: 'cli') [apps/web/client/src/components/store/editor/sandbox/session.ts:12]() |

The class is made observable via MobX to reactively update UI components when session state changes [apps/web/client/src/components/store/editor/sandbox/session.ts:18]().

Sources: [apps/web/client/src/components/store/editor/sandbox/session.ts:8-19](), [apps/web/client/src/components/store/editor/sandbox/session.ts:14-19]()

## Connection Lifecycle

The `SessionManager.start()` method establishes the sandbox connection using `createCodeProviderClient` from `@onlook/code-provider`, implements retry logic, and initializes terminal sessions.

```mermaid
sequenceDiagram
    participant Caller
    participant SessionManager
    participant createCodeProviderClient
    participant trpc as "api.sandbox.start"
    participant Provider

    Caller->>SessionManager: start(sandboxId, userId)
    SessionManager->>SessionManager: Guard: isConnecting || provider exists
    SessionManager->>SessionManager: Set isConnecting = true
    
    loop Retry up to 3 times
        SessionManager->>createCodeProviderClient: CodeProvider.CodeSandbox config
        createCodeProviderClient->>trpc: getSession(sandboxId, userId)
        trpc-->>createCodeProviderClient: session token
        createCodeProviderClient->>Provider: Initialize connection
        Provider-->>SessionManager: provider instance
        SessionManager->>SessionManager: createTerminalSessions(provider)
        SessionManager->>Provider: createTerminal({})
        Provider-->>SessionManager: 'terminal' CLISession
        SessionManager->>Provider: getTask({ id: 'dev' })
        Provider-->>SessionManager: 'server' CLISession
        SessionManager->>SessionManager: Initialize both sessions
    end
    
    SessionManager->>SessionManager: Set isConnecting = false
    SessionManager-->>Caller: Success or throw error
```

**Connection Initialization with Retry Logic**

The `start()` method implements a 3-attempt retry loop with 2000ms delay between attempts [apps/web/client/src/components/store/editor/sandbox/session.ts:22-67]():

| Attempt | Action | On Failure |
|---------|--------|------------|
| 1 | `createCodeProviderClient()` with CodeSandbox config | Wait 2000ms, retry |
| 2 | Same as attempt 1 | Wait 2000ms, retry |
| 3 | Same as attempt 1 | Throw last error |

Key lifecycle methods:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `start()` | Initialize provider and terminals | [apps/web/client/src/components/store/editor/sandbox/session.ts:21-71]() |
| `reconnect()` | Soft reconnect or full restart | [apps/web/client/src/components/store/editor/sandbox/session.ts:148-173]() |
| `restartProvider()` | Destroy and recreate provider | [apps/web/client/src/components/store/editor/sandbox/session.ts:175-182]() |
| `ping()` | Test connection with echo command | [apps/web/client/src/components/store/editor/sandbox/session.ts:184-193]() |
| `clear()` | Cleanup all sessions and provider | [apps/web/client/src/components/store/editor/sandbox/session.ts:230-246]() |

Sources: [apps/web/client/src/components/store/editor/sandbox/session.ts:21-71](), [apps/web/client/src/components/store/editor/sandbox/session.ts:148-193](), [apps/web/client/src/components/store/editor/sandbox/session.ts:230-246]()

## Terminal Session Types

The `CLISessionImpl` class implements the `CLISession` interface and supports two session types defined by the `CLISessionType` enum: `TERMINAL` (interactive shell) and `TASK` (read-only dev server output).

```mermaid
graph TD
    CLISessionImpl["CLISessionImpl<br/>constructor(name, type, provider, errorManager)"]
    
    subgraph "CLISessionType.TERMINAL"
        initTerminal["initTerminal()"]
        createTerm["provider.createTerminal()"]
        bidirectional["Bidirectional I/O"]
        onData["xterm.onData((data) => terminal.write(data))"]
    end
    
    subgraph "CLISessionType.TASK"
        initTask["initTask()"]
        getTask["provider.getTask({ id: 'dev' })"]
        readonly["Read-only Output"]
        errorProcessing["errorManager.processMessage(data)"]
    end
    
    CLISessionImpl -->|type = TERMINAL| initTerminal
    CLISessionImpl -->|type = TASK| initTask
    initTerminal --> createTerm
    createTerm --> bidirectional
    bidirectional --> onData
    initTask --> getTask
    getTask --> readonly
    readonly --> errorProcessing
```

**CLISessionType Comparison**

| Property | `CLISessionType.TERMINAL` | `CLISessionType.TASK` |
|----------|---------------------------|----------------------|
| Enum Value | `'terminal'` [apps/web/client/src/components/store/editor/sandbox/terminal.ts:13]() | `'task'` [apps/web/client/src/components/store/editor/sandbox/terminal.ts:14]() |
| Provider Object | `ProviderTerminal` | `ProviderTask` |
| Initialization Method | `initTerminal()` [apps/web/client/src/components/store/editor/sandbox/terminal.ts:75-117]() | `initTask()` [apps/web/client/src/components/store/editor/sandbox/terminal.ts:119-144]() |
| User Input | Enabled via `xterm.onData()` [apps/web/client/src/components/store/editor/sandbox/terminal.ts:94-96]() | Disabled (read-only) |
| Provider Method | `provider.createTerminal({})` [apps/web/client/src/components/store/editor/sandbox/terminal.ts:84]() | `provider.getTask({ id: 'dev' })` [apps/web/client/src/components/store/editor/sandbox/terminal.ts:195-198]() |
| Error Processing | None | `errorManager.processMessage()` [apps/web/client/src/components/store/editor/sandbox/terminal.ts:136-139]() |

The `SessionManager` creates both types during initialization: one `TASK` session named `'server'` for the dev server, and one `TERMINAL` session named `'terminal'` for interactive commands [apps/web/client/src/components/store/editor/sandbox/session.ts:102-117]().

Sources: [apps/web/client/src/components/store/editor/sandbox/terminal.ts:12-36](), [apps/web/client/src/components/store/editor/sandbox/terminal.ts:75-144](), [apps/web/client/src/components/store/editor/sandbox/session.ts:102-129]()

## CLISessionImpl Class

The `CLISessionImpl` class wraps `ProviderTerminal` or `ProviderTask` instances with xterm.js `Terminal` objects and manages bidirectional I/O connections.

```mermaid
classDiagram
    class CLISessionImpl {
        +string id
        +readonly string name
        +readonly CLISessionType type
        -readonly Provider provider
        -readonly ErrorManager errorManager
        +ProviderTerminal terminal
        +ProviderTask task
        +Terminal xterm
        +FitAddon fitAddon
        
        -ensureXTermLibraries() Promise~void~
        +initTerminal() Promise~void~
        +initTask() Promise~void~
        +createXTerm() Terminal
        -createDevTaskTerminal() Promise~ProviderTask~
        +dispose() void
    }
    
    class Terminal {
        <<xterm.js>>
        +write(data: string | Uint8Array, callback?) void
        +onData(callback: (data: string) => void) void
        +onResize(callback: (size) => void) void
        +open(container: HTMLElement) void
        +focus() void
        +dispose() void
    }
    
    class ProviderTerminal {
        <<@onlook/code-provider>>
        +onOutput(callback: (data: string) => void) void
        +write(data: string) void
        +open() Promise~void~
        +resize(cols: number, rows: number) void
        +kill() void
    }
    
    class ProviderTask {
        <<@onlook/code-provider>>
        +onOutput(callback: (data: string) => void) void
        +open() Promise~string~
        +restart() Promise~void~
    }
    
    class FitAddon {
        <<@xterm/addon-fit>>
        +fit() void
    }
    
    CLISessionImpl --> Terminal : owns
    CLISessionImpl --> FitAddon : owns
    CLISessionImpl --> ProviderTerminal : wraps
    CLISessionImpl --> ProviderTask : wraps
```

**XTerm.js Integration Details**

The `CLISessionImpl` manages xterm.js instances with several key features:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Dynamic Loading | `ensureXTermLibraries()` [apps/web/client/src/components/store/editor/sandbox/terminal.ts:59-73]() | Avoids SSR issues with client-only libraries |
| Terminal Config | `createXTerm()` [apps/web/client/src/components/store/editor/sandbox/terminal.ts:146-162]() | Custom settings for cursor, font, scrollback |
| Output Filtering | Custom `write()` override [apps/web/client/src/components/store/editor/sandbox/terminal.ts:164-189]() | Handles Claude Code redraw patterns |
| Resize Sync | `xterm.onResize()` [apps/web/client/src/components/store/editor/sandbox/terminal.ts:99-104]() | Syncs xterm dimensions to provider terminal |

The terminal configuration includes:
```typescript
cursorBlink: true
fontSize: 12
fontFamily: 'monospace'
convertEol: false
allowTransparency: true
scrollback: 1000
```

The custom `write()` override detects line-clearing patterns (`\x1b[2K\x1b[1A`) and handles them to prevent flickering when AI tools update output [apps/web/client/src/components/store/editor/sandbox/terminal.ts:165-189]().

Sources: [apps/web/client/src/components/store/editor/sandbox/terminal.ts:38-219](), [apps/web/client/src/components/store/editor/sandbox/terminal.ts:59-73](), [apps/web/client/src/components/store/editor/sandbox/terminal.ts:146-192]()

## Dev Server Management

The `SessionManager` provides methods for controlling the Next.js development server running as a `ProviderTask` with `id='dev'`.

```mermaid
sequenceDiagram
    participant Component as "RestartSandboxButton"
    participant SessionManager
    participant Provider
    participant DevTask as "ProviderTask<br/>(id='dev')"

    Component->>SessionManager: restartDevServer()
    SessionManager->>Provider: getTask({ args: { id: 'dev' } })
    Provider-->>SessionManager: { task }
    alt task exists
        SessionManager->>DevTask: task.restart()
        DevTask-->>SessionManager: void
        SessionManager-->>Component: true
    else task not found
        SessionManager-->>Component: false
    end
    
    Note over Component,DevTask: Reading logs
    
    Component->>SessionManager: readDevServerLogs()
    SessionManager->>Provider: getTask({ args: { id: 'dev' } })
    Provider-->>SessionManager: { task }
    SessionManager->>DevTask: task.open()
    DevTask-->>SessionManager: string (log contents)
    SessionManager-->>Component: logs or 'Dev server not found'
```

**Dev Server Control Methods**

The `SessionManager` exposes two dev server control methods:

| Method | Return Type | Implementation |
|--------|-------------|----------------|
| `restartDevServer()` | `Promise<boolean>` | Gets task and calls `task.restart()`, returns true if successful [apps/web/client/src/components/store/editor/sandbox/session.ts:73-88]() |
| `readDevServerLogs()` | `Promise<string>` | Gets task and calls `task.open()`, returns log string [apps/web/client/src/components/store/editor/sandbox/session.ts:90-96]() |

During initialization, the `CLISessionImpl.createDevTaskTerminal()` method retrieves the dev task [apps/web/client/src/components/store/editor/sandbox/terminal.ts:194-205](), and `initTask()` attaches output handlers that pipe to xterm and the `ErrorManager` [apps/web/client/src/components/store/editor/sandbox/terminal.ts:137-139]().

Sources: [apps/web/client/src/components/store/editor/sandbox/session.ts:73-96](), [apps/web/client/src/components/store/editor/sandbox/terminal.ts:119-144](), [apps/web/client/src/components/store/editor/sandbox/terminal.ts:194-205]()

## Command Execution

The `SessionManager.runCommand()` method executes arbitrary shell commands via `provider.runCommand()` and returns structured results.

```mermaid
sequenceDiagram
    participant Caller as "AI Tool / User Code"
    participant SessionManager
    participant Provider
    participant Sandbox as "Sandbox Shell"

    Caller->>SessionManager: runCommand(command, streamCallback?, ignoreError)
    alt ignoreError = true
        SessionManager->>SessionManager: command = command + ' 2>/dev/null || true'
    end
    SessionManager->>SessionManager: streamCallback?.(command + '\n')
    SessionManager->>Provider: runCommand({ args: { command } })
    Provider->>Sandbox: Execute command
    Sandbox-->>Provider: { output: string }
    Provider-->>SessionManager: { output }
    SessionManager->>SessionManager: streamCallback?.(output)
    alt Success
        SessionManager-->>Caller: { output, success: true, error: null }
    else Provider throws
        SessionManager-->>Caller: { output: '', success: false, error: message }
    end
```

**runCommand() Method Signature**

```typescript
async runCommand(
    command: string,
    streamCallback?: (output: string) => void,
    ignoreError: boolean = false,
): Promise<{
    output: string;
    success: boolean;
    error: string | null;
}>
```

**Command Execution Features**

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Error Suppression | Appends `2>/dev/null \|\| true` [apps/web/client/src/components/store/editor/sandbox/session.ts:210]() | Prevents command failures from breaking execution flow |
| Streaming | Calls `streamCallback` before and after execution [apps/web/client/src/components/store/editor/sandbox/session.ts:212-214]() | Real-time output for terminal-like display |
| Structured Response | Returns `{ output, success, error }` [apps/web/client/src/components/store/editor/sandbox/session.ts:215-226]() | Consistent error handling for callers |

This method is invoked by AI tool implementations (see page 6.5) to run commands like `npm install`, `git` operations, and file manipulations.

Sources: [apps/web/client/src/components/store/editor/sandbox/session.ts:195-228]()

## Terminal UI Components

The terminal interface is rendered in the `BottomBar` component of the editor and supports multiple concurrent terminal sessions across branches via the `TerminalArea` and `Terminal` components.

```mermaid
graph TD
    subgraph "Layout Hierarchy"
        Main["Main<br/>(main.tsx:82-134)"]
        BottomBar["BottomBar<br/>(bottom-bar/)"]
        TerminalArea["TerminalArea<br/>(terminal-area.tsx:14)"]
    end
    
    subgraph "Terminal Controls"
        Toggle["Toggle Button<br/>Icons.Terminal/ChevronDown"]
        RestartButton["RestartSandboxButton"]
        TabsList["Tabs<br/>TabsList"]
    end
    
    subgraph "Session Tabs"
        TabTrigger["TabsTrigger<br/>'server • main'<br/>'terminal • main'<br/>'terminal • feature'"]
    end
    
    subgraph "Terminal Rendering"
        TabsContent["TabsContent<br/>per session"]
        Terminal["Terminal<br/>(terminal.tsx:46)"]
        containerRef["containerRef<br/>HTMLDivElement"]
        xterm["xterm.open(containerRef)"]
    end
    
    Main --> BottomBar
    BottomBar --> TerminalArea
    TerminalArea --> Toggle
    TerminalArea --> RestartButton
    TerminalArea --> TabsList
    TabsList --> TabTrigger
    TabTrigger --> TabsContent
    TabsContent --> Terminal
    Terminal --> containerRef
    containerRef --> xterm
```

**Multi-Branch Terminal Aggregation**

The `TerminalArea` component iterates through all branches and collects terminal sessions [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx:18-50]():

```typescript
// Terminal session collection logic
const allTerminalSessions = new Map<string, {
    name: string,
    branchName: string,
    branchId: string,
    sessionId: string,
    session: CLISession
}>();

for (const branch of branches.allBranches) {
    const sandbox = branches.getSandboxById(branch.id);
    if (!sandbox?.session?.terminalSessions) continue;
    
    for (const [sessionId, session] of sandbox.session.terminalSessions) {
        const key = `${branch.id}-${sessionId}`;
        allTerminalSessions.set(key, {
            name: session.name,
            branchName: branch.name,
            branchId: branch.id,
            sessionId: sessionId,
            session: session
        });
    }
}
```

**Terminal UI Features**

| Feature | Implementation | Code Reference |
|---------|----------------|----------------|
| Collapse/Expand | Motion-animated height transition | [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx:56-102]() |
| Tab Switching | Switches `activeBranch` and `activeTerminalSessionId` | [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx:110-122]() |
| Tab Labels | Displays `"${name} • ${branchName}"` | [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx:127-129]() |
| Responsive Width | Fixed at `37rem` when expanded | [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx:106]() |

Sources: [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal-area.tsx:14-149](), [apps/web/client/src/app/project/[id]/_components/main.tsx:128]()

## Terminal Component

The `Terminal` component manages the lifecycle of individual xterm.js instances, including DOM attachment, theme updates, focus management, and responsive resizing.

```mermaid
sequenceDiagram
    participant TerminalArea
    participant Terminal as "Terminal Component"
    participant terminalSession as "CLISession<br/>(from SessionManager)"
    participant xterm as "Terminal<br/>(xterm.js)"
    participant FitAddon
    participant ResizeObserver

    TerminalArea->>Terminal: Render with props<br/>(hidden, terminalSessionId, branchId)
    
    Terminal->>Terminal: Get terminalSession from<br/>branches.getSandboxById(branchId)<br/>.session.getTerminalSession(id)
    
    Note over Terminal,xterm: Mount Effect
    Terminal->>Terminal: Check: !hidden && isActive && containerRef.current
    Terminal->>xterm: xterm.open(containerRef.current)
    Terminal->>FitAddon: fitAddon.fit()
    Terminal->>xterm: xterm.focus()
    
    Note over Terminal,xterm: Theme Effect
    Terminal->>xterm: xterm.options.theme = TERMINAL_THEME[theme]
    
    Note over Terminal,ResizeObserver: Resize Effect
    ResizeObserver->>ResizeObserver: Observe containerRef.current
    ResizeObserver->>FitAddon: fitAddon.fit()
    FitAddon->>xterm: Update rows/cols
    
    Note over Terminal: Unmount
    Terminal->>Terminal: containerRef.current.innerHTML = ''
```

**Terminal Component Responsibilities**

The component manages four key effects:

| Effect | Dependencies | Purpose | Implementation |
|--------|--------------|---------|----------------|
| DOM Mounting | `hidden, isActive, terminalSession, containerRef` | Attach xterm to DOM element | [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx:58-80]() |
| Theme Sync | `theme, terminalSession` | Update xterm color scheme | [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx:82-86]() |
| Auto-focus | `hidden, isActive, terminalSession` | Focus terminal when visible | [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx:88-98]() |
| Responsive Resize | `containerRef, terminalSession, hidden, isActive` | ResizeObserver calls `fitAddon.fit()` | [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx:100-115]() |

**Terminal Theme Configuration**

The component defines separate themes for light and dark modes [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx:19-44]():

| Theme | Configuration | Applied When |
|-------|---------------|--------------|
| `TERMINAL_THEME.LIGHT` | `background: '#ffffff'`, `foreground: '#2d2d2d'`, custom ANSI colors | `theme === 'light'` |
| `TERMINAL_THEME.DARK` | `{}` (uses xterm.js defaults) | `theme !== 'light'` |

The component retrieves the terminal session from the appropriate branch's sandbox:
```typescript
const terminalSession = branchId
    ? editorEngine.branches.getSandboxById(branchId)?.session?.getTerminalSession(terminalSessionId)
    : editorEngine.activeSandbox?.session?.getTerminalSession(terminalSessionId);
```

Sources: [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx:12-126](), [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx:46-54](), [apps/web/client/src/app/project/[id]/_components/bottom-bar/terminal.tsx:19-44]()

## Error Handling and Loading States

The IDE implements comprehensive error handling and loading states to provide smooth user experience during file operations and sandbox connectivity issues.

Loading states are managed at multiple levels:

- **File Loading**: Individual file operation loading [apps/web/client/src/components/store/editor/dev/index.ts:32-33]()
- **Files List**: Directory scanning loading [apps/web/client/src/app/project/[id]/_components/right-panel/dev-tab/file-tree.tsx:338-342]()
- **Sandbox Connection**: Connection status monitoring [apps/web/client/src/app/project/[id]/_components/right-panel/dev-tab/index.tsx:475-486]()

Error handling includes:
- Sandbox connectivity checks before operations
- File operation error recovery
- User feedback through loading spinners and error messages

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/dev-tab/index.tsx:42-46](), [apps/web/client/src/app/project/[id]/_components/right-panel/dev-tab/index.tsx:475-486]()

---

# Page: AI & Chat System

# AI & Chat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/public/onlook-preload-script.js](apps/web/client/public/onlook-preload-script.js)
- [apps/web/client/src/app/_components/hero/create.tsx](apps/web/client/src/app/_components/hero/create.tsx)
- [apps/web/client/src/app/api/chat/helpers/index.ts](apps/web/client/src/app/api/chat/helpers/index.ts)
- [apps/web/client/src/app/api/chat/helpers/stream.ts](apps/web/client/src/app/api/chat/helpers/stream.ts)
- [apps/web/client/src/app/api/chat/helpers/usage.ts](apps/web/client/src/app/api/chat/helpers/usage.ts)
- [apps/web/client/src/app/api/chat/route.ts](apps/web/client/src/app/api/chat/route.ts)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/context-pills/input-context-pills.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/context-pills/input-context-pills.tsx)
- [apps/web/client/src/app/project/[id]/_hooks/use-start-project.tsx](apps/web/client/src/app/project/[id]/_hooks/use-start-project.tsx)
- [apps/web/client/src/components/store/editor/chat/context.ts](apps/web/client/src/components/store/editor/chat/context.ts)
- [apps/web/client/src/components/tools/tools.ts](apps/web/client/src/components/tools/tools.ts)
- [packages/ai/src/chat/providers.ts](packages/ai/src/chat/providers.ts)
- [packages/ai/src/prompt/provider.ts](packages/ai/src/prompt/provider.ts)
- [packages/ai/src/tools/classes/upload-image.ts](packages/ai/src/tools/classes/upload-image.ts)
- [packages/db/src/defaults/index.ts](packages/db/src/defaults/index.ts)
- [packages/db/src/defaults/user-settings.ts](packages/db/src/defaults/user-settings.ts)
- [packages/models/src/chat/message/context.ts](packages/models/src/chat/message/context.ts)
- [packages/models/src/llm/index.ts](packages/models/src/llm/index.ts)

</details>



## Purpose and Scope

The AI & Chat System provides conversational AI capabilities for the Onlook editor, enabling users to interact with their codebase through natural language. This system supports multiple chat modes (Edit, Create, Ask, Fix), integrates with Large Language Models (LLMs) through OpenRouter, manages conversation context, executes code-modifying tools, and renders AI responses in the UI.

For information about the editor's state management and interaction handling, see [Editor Engine Architecture](#4). For details on file system operations performed by AI tools, see [File System Architecture](#5.1).

---

## System Architecture

The AI & Chat System is organized into several interconnected layers:

```mermaid
graph TB
    subgraph "User Interface Layer"
        ChatInput["ChatInput Component<br/>[chat-input/index.tsx]"]
        MessageList["MessageList Component"]
        ToolDisplays["Tool Display Components<br/>Code/Bash/Search Results"]
    end
    
    subgraph "State Management"
        ChatContext["ChatContext<br/>[chat/context.ts]"]
        ConversationManager["ConversationManager"]
        ChatStore["Chat Store State"]
    end
    
    subgraph "API Layer"
        ChatRoute["POST /api/chat<br/>[api/chat/route.ts]"]
        UsageLimit["checkMessageLimit()<br/>incrementUsage()"]
        StreamResponse["streamResponse()"]
    end
    
    subgraph "AI Processing"
        PromptHydration["getHydratedUserMessage()<br/>[prompt/provider.ts]"]
        SystemPrompts["System Prompts<br/>SYSTEM_PROMPT<br/>CREATE_NEW_PAGE_SYSTEM_PROMPT<br/>ASK_MODE_SYSTEM_PROMPT"]
        RootAgent["createRootAgentStream()"]
    end
    
    subgraph "LLM Integration"
        InitModel["initModel()<br/>[chat/providers.ts]"]
        OpenRouter["OpenRouter Provider<br/>createOpenRouter()"]
        ModelConfig["ModelConfig<br/>OPENROUTER_MODELS"]
    end
    
    subgraph "Tool Execution"
        ToolHandler["handleToolCall()<br/>[tools/tools.ts]"]
        ToolClasses["Tool Classes<br/>WriteFileTool<br/>SearchReplaceTool<br/>UploadImageTool<br/>TerminalTool"]
        EditorEngine["EditorEngine<br/>Sandbox Access"]
    end
    
    subgraph "Data Persistence"
        TrpcClient["tRPC Client"]
        ChatMutations["api.chat.message.<br/>replaceConversationMessages()"]
    end
    
    ChatInput --> ChatContext
    ChatInput --> ConversationManager
    ConversationManager --> ChatStore
    ChatStore --> ChatRoute
    
    ChatRoute --> UsageLimit
    UsageLimit --> StreamResponse
    StreamResponse --> RootAgent
    
    RootAgent --> PromptHydration
    RootAgent --> SystemPrompts
    PromptHydration --> ChatContext
    
    RootAgent --> InitModel
    InitModel --> OpenRouter
    OpenRouter --> ModelConfig
    
    RootAgent --> ToolHandler
    ToolHandler --> ToolClasses
    ToolClasses --> EditorEngine
    
    StreamResponse --> MessageList
    MessageList --> ToolDisplays
    
    StreamResponse --> ChatMutations
    ChatMutations --> TrpcClient
```

**Diagram: Overall AI & Chat System Architecture**

The system follows this flow:
1. User input is captured by `ChatInput` and enriched with context from `ChatContext`
2. The `/api/chat` route validates usage limits and initiates streaming
3. Messages are hydrated with context and system prompts
4. LLM provider is initialized with appropriate model configuration
5. AI generates responses and tool calls via `createRootAgentStream()`
6. Tools execute code changes through `EditorEngine`
7. Responses stream back to UI components for rendering
8. Conversation state is persisted to database via tRPC

**Sources:** [apps/web/client/src/app/api/chat/route.ts:1-123](), [packages/ai/src/prompt/provider.ts:1-162](), [apps/web/client/src/components/store/editor/chat/context.ts:1-442](), [packages/ai/src/chat/providers.ts:1-55]()

---

## Message Context System

The context system enriches AI conversations with relevant information about the user's codebase. Six context types are defined in [packages/models/src/chat/message/context.ts:3-64]():

| Context Type | Description | Key Properties |
|-------------|-------------|----------------|
| `FILE` | Full file content | `path`, `content`, `branchId` |
| `HIGHLIGHT` | Selected code segment | `path`, `content`, `start`, `end`, `oid`, `branchId` |
| `IMAGE` | User-provided images | `content`, `mimeType`, `source`, `path?`, `branchId?` |
| `ERROR` | Runtime/build errors | `content`, `branchId` |
| `BRANCH` | Branch metadata | `branch`, `content` |
| `AGENT_RULE` | Custom AI instructions | `path`, `content` |

```mermaid
graph LR
    subgraph "Context Sources"
        SelectedElements["Selected DOM Elements"]
        ErrorLog["Error Log"]
        ImageUpload["User Image Upload"]
        AgentFiles["agents.md / claude.md"]
    end
    
    subgraph "Context Generation"
        GetHighlighted["getHighlightedContext()<br/>[context.ts:223-247]"]
        GetFile["getFileContext()<br/>[context.ts:163-193]"]
        GetError["getErrorContext()<br/>[context.ts:314-333]"]
        GetAgentRule["getAgentRuleContext()<br/>[context.ts:282-312]"]
    end
    
    subgraph "Context Storage"
        ChatContext["ChatContext._context<br/>MessageContext[]"]
    end
    
    subgraph "Context Hydration"
        GetRefreshed["getRefreshedContext()<br/>[context.ts:126-161]"]
        GetHydrated["getHydratedUserMessage()<br/>[prompt/provider.ts:56-141]"]
    end
    
    SelectedElements --> GetHighlighted
    SelectedElements --> GetFile
    ErrorLog --> GetError
    ImageUpload --> ChatContext
    AgentFiles --> GetAgentRule
    
    GetHighlighted --> ChatContext
    GetFile --> ChatContext
    GetError --> ChatContext
    GetAgentRule --> ChatContext
    
    ChatContext --> GetRefreshed
    GetRefreshed --> GetHydrated
```

**Diagram: Context Flow from Sources to Hydration**

### Context Lifecycle

**Generation:** Context is automatically generated when users select elements ([context.ts:25-44]()), triggering a MobX reaction that:
1. Extracts highlighted code via `getHighlightedContext()` using element OIDs
2. Retrieves full file content via `getFileContext()` 
3. Adds branch metadata via `getBranchContext()`
4. Preserves manually-added images and code editor highlights

**Deduplication:** The `addContexts()` method ([context.ts:54-78]()) deduplicates contexts by creating maps keyed on:
- Files: `${path}::${branchId}`
- Highlights: `${path}::${start}::${end}::${branchId}`

**Refreshing:** Before sending to LLM, `getRefreshedContext()` ([context.ts:126-161]()) re-reads file content to ensure latest state, particularly for `FILE` and `HIGHLIGHT` contexts linked to specific `oid` values.

**Hydration:** The `getHydratedUserMessage()` function ([prompt/provider.ts:56-141]()) wraps context in XML tags for the LLM:
- `<context>` - Full files with highlighted sections
- `<truncated-context>` - Abbreviated files for older messages
- `<error>` - Runtime/build errors
- `<local-images>` - Images already in project
- `<available-images>` - New images to upload
- `<instruction>` - User's message

**Sources:** [apps/web/client/src/components/store/editor/chat/context.ts:16-442](), [packages/ai/src/prompt/provider.ts:56-141](), [packages/models/src/chat/message/context.ts:1-64]()

---

## Chat API Endpoint

The `/api/chat` route ([api/chat/route.ts:10-122]()) handles all AI conversation requests:

```mermaid
sequenceDiagram
    participant Client
    participant ChatRoute as "POST /api/chat"
    participant Auth as "getSupabaseUser()"
    participant Usage as "checkMessageLimit()<br/>incrementUsage()"
    participant Stream as "streamResponse()"
    participant RootAgent as "createRootAgentStream()"
    participant DB as "tRPC Mutations"
    
    Client->>ChatRoute: POST with messages, chatType
    ChatRoute->>Auth: Verify user
    Auth-->>ChatRoute: User ID
    ChatRoute->>Usage: Check limits
    
    alt Limit exceeded
        Usage-->>Client: 402 Error + usage info
    else Limit OK
        Usage->>Stream: Start streaming
        Stream->>Usage: incrementUsage()
        Stream->>RootAgent: Create AI stream
        RootAgent-->>Stream: Stream parts
        Stream-->>Client: Stream response
        Stream->>DB: replaceConversationMessages()
    end
```

**Diagram: Chat API Request Flow**

### Request Processing

**Authentication:** The route calls `getSupabaseUser()` ([api/chat/route.ts:12]()) to verify the request. Unauthorized requests return 401.

**Usage Limiting:** `checkMessageLimit()` enforces per-user rate limits based on subscription tier. If exceeded, returns 402 with current usage data ([api/chat/route.ts:22-39]()).

**Stream Setup:** `streamResponse()` ([api/chat/route.ts:54-122]()) performs these steps:
1. Extract `messages`, `chatType`, `conversationId`, `projectId` from request body
2. Increment usage record with trace ID for tracking
3. Call `createRootAgentStream()` with conversation parameters
4. Convert AI stream to UI message stream with metadata
5. Store final messages to database on completion

**Error Handling:** If stream setup fails after incrementing usage, `decrementUsage()` reverts the usage record ([api/chat/route.ts:114-120]()).

**Sources:** [apps/web/client/src/app/api/chat/route.ts:10-122]()

---

## LLM Provider Integration

The system initializes language models through `initModel()` ([chat/providers.ts:12-46]()):

```typescript
interface ModelConfig {
    model: LanguageModel;
    providerOptions?: Record<string, any>;
    headers?: Record<string, string>;
    maxOutputTokens: number;
}
```

### OpenRouter Provider

OpenRouter serves as the primary LLM provider, configured in [chat/providers.ts:48-54]():

```mermaid
graph TB
    InitModel["initModel()<br/>provider: LLMProvider<br/>model: OPENROUTER_MODELS"]
    
    GetProvider["getOpenRouterProvider()<br/>createOpenRouter()"]
    
    Config["ModelConfig"]
    
    subgraph "OpenRouter Models"
        Claude45["CLAUDE_4_5_SONNET<br/>200k max tokens"]
        Claude35["CLAUDE_3_5_HAIKU<br/>200k max tokens"]
        GPT5["OPEN_AI_GPT_5<br/>400k max tokens"]
        GPT5Mini["OPEN_AI_GPT_5_MINI<br/>400k max tokens"]
        GPT5Nano["OPEN_AI_GPT_5_NANO<br/>400k max tokens"]
    end
    
    InitModel --> GetProvider
    GetProvider --> Config
    
    Config --> Claude45
    Config --> Claude35
    Config --> GPT5
    Config --> GPT5Mini
    Config --> GPT5Nano
```

**Diagram: LLM Provider Configuration**

### Provider Configuration

**Headers:** OpenRouter requests include:
- `HTTP-Referer: "https://onlook.com"`
- `X-Title: "Onlook"`

**Provider Options:**
- `openrouter.transforms: ['middle-out']` - Enables response optimization
- `anthropic.cacheControl: { type: 'ephemeral' }` - For Claude models only ([chat/providers.ts:31-34]())

**Max Tokens:** Defined in `MODEL_MAX_TOKENS` ([models/src/llm/index.ts:34-40]()):
- Claude models: 200,000 tokens
- GPT-5 family: 400,000 tokens

**Environment:** Requires `OPENROUTER_API_KEY` environment variable ([.env.example:10]()).

**Sources:** [packages/ai/src/chat/providers.ts:1-55](), [packages/models/src/llm/index.ts:1-41](), [apps/web/client/.env.example:9-10]()

---

## Prompt Generation

System prompts define AI behavior for different chat modes. All prompts are assembled in [prompt/provider.ts:18-41]():

### System Prompt Functions

| Function | Purpose | XML Tags |
|----------|---------|----------|
| `getSystemPrompt()` | Base instructions for all modes | `<role>`, `<shell>` |
| `getCreatePageSystemPrompt()` | Create mode with base prompt | `<create-system-prompt>` |
| `getAskModeSystemPrompt()` | Read-only Q&A mode | `<role>` |
| `getSuggestionSystemPrompt()` | Message suggestions | `<role>` |

### Context Hydration

The `getHydratedUserMessage()` function ([prompt/provider.ts:56-141]()) transforms user messages with context:

```mermaid
graph TB
    UserMessage["User Message<br/>text + parts"]
    Context["MessageContext[]<br/>from ChatContext"]
    
    Hydrate["getHydratedUserMessage()"]
    
    subgraph "Context Processing"
        FileProc["FileContext.getFilesContent()"]
        HighlightProc["FileContext.getFilesContent()"]
        ErrorProc["ErrorContext.getErrorsContent()"]
        AgentProc["AgentRuleContext.getAgentRulesContent()"]
        BranchProc["BranchContext.getBranchesContent()"]
        ImageProc["ImageContext.toFileUIParts()"]
    end
    
    subgraph "XML Wrapped Output"
        ContextXML["<context>Full files</context>"]
        ErrorXML["<error>Error details</error>"]
        AgentXML["<agent-rules>Custom rules</agent-rules>"]
        BranchXML["<branch>Branch info</branch>"]
        LocalImageXML["<local-images>Existing images</local-images>"]
        AvailImageXML["<available-images>New images</available-images>"]
        InstructionXML["<instruction>User text</instruction>"]
    end
    
    FinalMessage["ChatMessage<br/>with hydrated content"]
    
    UserMessage --> Hydrate
    Context --> Hydrate
    
    Hydrate --> FileProc
    Hydrate --> ErrorProc
    Hydrate --> AgentProc
    Hydrate --> BranchProc
    Hydrate --> ImageProc
    
    FileProc --> ContextXML
    ErrorProc --> ErrorXML
    AgentProc --> AgentXML
    BranchProc --> BranchXML
    ImageProc --> LocalImageXML
    ImageProc --> AvailImageXML
    
    ContextXML --> FinalMessage
    ErrorXML --> FinalMessage
    AgentXML --> FinalMessage
    BranchXML --> FinalMessage
    LocalImageXML --> FinalMessage
    AvailImageXML --> FinalMessage
    InstructionXML --> FinalMessage
```

**Diagram: Message Hydration Process**

### Truncation Strategy

To manage token limits, older user messages receive truncated context ([prompt/provider.ts:74-88]()):
- **Last User Message:** Full context with all files and highlights
- **Previous Messages:** Truncated context showing only file paths via `FileContext.getTruncatedFilesContent()`

This optimization preserves conversation history while reducing token consumption.

**Sources:** [packages/ai/src/prompt/provider.ts:1-162]()

---

## Tool Execution System

AI tools enable code modifications, terminal commands, and file operations. The system uses a class-based tool architecture:

```mermaid
graph TB
    subgraph "Tool Infrastructure"
        ToolCall["ToolCall from LLM<br/>toolName + input"]
        HandleTool["handleToolCall()<br/>[tools/tools.ts:6-37]"]
        GetToolClasses["getToolClassesFromType()<br/>chatMode"]
    end
    
    subgraph "Tool Classes"
        WriteFile["WriteFileTool<br/>write_file"]
        SearchReplace["SearchReplaceTool<br/>search_replace"]
        Terminal["TerminalTool<br/>terminal"]
        UploadImage["UploadImageTool<br/>upload_image"]
        WebSearch["WebSearchTool<br/>web_search"]
    end
    
    subgraph "Execution"
        Validate["parameters.parse()<br/>Zod validation"]
        ToolInstance["new Tool()"]
        Handle["tool.handle()<br/>editorEngine"]
        Output["Tool Output"]
    end
    
    subgraph "Editor Integration"
        EditorEngine["EditorEngine"]
        Sandbox["SandboxManager"]
        FileSystem["CodeFileSystem"]
    end
    
    ToolCall --> HandleTool
    HandleTool --> GetToolClasses
    GetToolClasses --> WriteFile
    GetToolClasses --> SearchReplace
    GetToolClasses --> Terminal
    GetToolClasses --> UploadImage
    GetToolClasses --> WebSearch
    
    WriteFile --> Validate
    Validate --> ToolInstance
    ToolInstance --> Handle
    Handle --> EditorEngine
    EditorEngine --> Sandbox
    Sandbox --> FileSystem
    FileSystem --> Output
    
    Output --> HandleTool
```

**Diagram: Tool Execution Architecture**

### Tool Execution Flow

The `handleToolCall()` function ([tools/tools.ts:6-37]()) orchestrates tool execution:

1. **Mode Validation:** Checks if tool is available in current `chatMode` (Edit, Create, Ask, Fix)
2. **Input Validation:** Parses tool input against Zod schema (`tool.parameters.parse()`)
3. **Instantiation:** Creates new tool instance
4. **Execution:** Calls `tool.handle(validatedInput, editorEngine)`
5. **Result Streaming:** Adds tool result to UI stream with `addToolResult()`

### Example: UploadImageTool

The `UploadImageTool` ([tools/classes/upload-image.ts:14-133]()) demonstrates full tool lifecycle:

**Schema Definition:**
```typescript
static readonly parameters = z.object({
    image_id: z.string(),
    destination_path: z.string().optional(),
    filename: z.string().optional(),
    branchId: BRANCH_ID_SCHEMA,
});
```

**Handle Method:**
1. Retrieves sandbox for specified `branchId`
2. Searches conversation messages for `ImageMessageContext` matching `image_id`
3. Validates image is not already local (`source !== 'local'`)
4. Converts base64 to `Uint8Array` 
5. Writes to sandbox via `sandbox.writeFile(fullPath, binaryData)`

**Error Handling:** If image is local, throws descriptive error instructing LLM to reference existing path directly ([upload-image.ts:80-85]()).

**Sources:** [apps/web/client/src/components/tools/tools.ts:1-38](), [packages/ai/src/tools/classes/upload-image.ts:14-133]()

---

## Chat Input Component

The `ChatInput` component ([chat-input/index.tsx:48-490]()) provides the user interface for message composition:

```mermaid
graph TB
    subgraph "Input Elements"
        Textarea["Textarea<br/>textareaRef"]
        ContextPills["InputContextPills"]
        ActionButtons["ActionButtons<br/>Image/Screenshot"]
        ModeToggle["ChatModeToggle<br/>Edit/Ask"]
        SendButton["Send Button<br/>ArrowRight Icon"]
    end
    
    subgraph "State Management"
        InputValue["inputValue state"]
        IsComposing["isComposing state"]
        IsDragging["isDragging state"]
        EditorEngine["useEditorEngine()"]
    end
    
    subgraph "Event Handlers"
        HandleKeyDown["handleKeyDown()<br/>Enter to send"]
        HandlePaste["handlePaste()<br/>Image extraction"]
        HandleDrop["handleDrop()<br/>Drag & drop images"]
        HandleImageEvents["handleImageEvents()<br/>Process files"]
    end
    
    subgraph "Context Operations"
        ValidateLimit["validateImageLimit()"]
        ProcessImage["processImageFile()<br/>Compress & convert"]
        AddContexts["editorEngine.chat.context.addContexts()"]
    end
    
    Textarea --> InputValue
    Textarea --> HandleKeyDown
    Textarea --> HandlePaste
    
    ActionButtons --> HandleImageEvents
    ContextPills --> EditorEngine
    
    HandleKeyDown --> SendButton
    HandlePaste --> HandleImageEvents
    HandleDrop --> HandleImageEvents
    
    HandleImageEvents --> ValidateLimit
    ValidateLimit --> ProcessImage
    ProcessImage --> AddContexts
```

**Diagram: Chat Input Component Architecture**

### Key Features

**Multimodal Input:** Supports text, images via paste/drag-drop, and screenshots ([chat-input/index.tsx:177-362]()):
- **Paste:** Extracts images from `clipboardData.items`
- **Drag & Drop:** Handles both external files and internal drags from image panel
- **Screenshot:** Captures current frame via `frame.view.captureScreenshot()`

**Image Processing:** 
1. Validates against limit via `validateImageLimit()` (max 5 images per `NU_DEFAULT.CHAT_SETTINGS.maxImages`)
2. Compresses with `compressImageInBrowser()` to reduce size
3. Converts to base64 data URL
4. Creates `ImageMessageContext` with metadata

**Context Display:** The `InputContextPills` component ([input-context-pills.tsx:39-83]()) renders active contexts sorted by type:
```
Branch → File → Highlight → Error → Agent Rule → Image
```

**Keyboard Handling:**
- **Enter:** Sends message (without Shift)
- **Tab:** Navigates suggestions if available
- **IME Composition:** Respects `isComposing` state to prevent premature submission

**Sources:** [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx:48-490](), [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/context-pills/input-context-pills.tsx:1-83]()

---

## Chat Modes

The system supports four distinct chat modes defined in `ChatType` enum:

| Mode | Purpose | System Prompt | Tool Availability |
|------|---------|---------------|-------------------|
| `EDIT` | Modify existing code | `getSystemPrompt()` | All tools enabled |
| `CREATE` | Generate new pages/components | `getCreatePageSystemPrompt()` | All tools enabled |
| `ASK` | Read-only Q&A | `getAskModeSystemPrompt()` | Limited toolset |
| `FIX` | Debug errors | `getSystemPrompt()` + error context | All tools enabled |

### Mode-Specific Behavior

**ASK Mode:**
- No usage increment ([api/chat/route.ts:74-76]())
- Restricted tool access (validated in [tools/tools.ts:13-21]())
- Read-only operations only
- Error displayed if user attempts restricted tools

**CREATE Mode:**
- Includes style guide context via `getDefaultStyleGuideContext()` ([context.ts:395-428]())
- Adds `page.tsx` content via `getDefaultPageContext()` ([context.ts:353-393]())
- Creates new conversation automatically
- Triggered from landing page create flow ([use-start-project.tsx:89-145]())

**FIX Mode:**
- Automatically adds error context via `getErrorContext()` ([context.ts:314-333]())
- Groups errors by branch for clarity
- Provides error source and content

**EDIT Mode:**
- Default mode for general editing
- Full tool access
- All context types available

**Sources:** [packages/models/src/chat/index.ts](), [apps/web/client/src/app/api/chat/route.ts:74-76](), [apps/web/client/src/components/store/editor/chat/context.ts:93-104]()

---

## Message Persistence

Conversations are persisted to Supabase via tRPC mutations:

```mermaid
graph LR
    subgraph "Stream Completion"
        OnFinish["onFinish callback<br/>[api/chat/route.ts:99-110]"]
        Filter["Filter user/assistant<br/>messages"]
        ToDbMessage["toDbMessage()<br/>Convert to DB format"]
    end
    
    subgraph "tRPC Layer"
        ReplaceMessages["api.chat.message.<br/>replaceConversationMessages()"]
        TrpcServer["tRPC Server Router"]
    end
    
    subgraph "Database"
        Supabase["Supabase PostgreSQL<br/>messages table"]
    end
    
    OnFinish --> Filter
    Filter --> ToDbMessage
    ToDbMessage --> ReplaceMessages
    ReplaceMessages --> TrpcServer
    TrpcServer --> Supabase
```

**Diagram: Message Persistence Flow**

### Persistence Strategy

**Atomic Replacement:** The `replaceConversationMessages()` mutation ([api/chat/route.ts:106-109]()) replaces all messages for a conversation atomically, ensuring consistency even during streaming failures.

**Message Filtering:** Only `user` and `assistant` role messages are persisted. System messages and intermediate states are excluded ([api/chat/route.ts:102-104]()).

**Metadata Preservation:** Each message stores:
- `createdAt` timestamp
- `conversationId` reference
- `context` array with all context types
- `checkpoints` for undo/redo
- `finishReason` and `usage` statistics

**Sources:** [apps/web/client/src/app/api/chat/route.ts:99-110]()

---

## Environment Configuration

The AI system requires several environment variables defined in [.env.example:1-88]():

### Required Variables

```
OPENROUTER_API_KEY="<Your OpenRouter API key>"
CSB_API_KEY="<Your CodeSandbox API key>"
NEXT_PUBLIC_SUPABASE_URL="http://127.0.0.1:54321"
NEXT_PUBLIC_SUPABASE_ANON_KEY="<Supabase anon key>"
SUPABASE_SERVICE_ROLE_KEY="<Supabase service role key>"
```

### Optional AI Features

**Alternative Providers:**
```
ANTHROPIC_API_KEY="<Direct Anthropic access>"
OPENAI_API_KEY="<Direct OpenAI access>"
GOOGLE_AI_STUDIO_API_KEY="<Google AI Studio>"
```

**Fast Apply Models:**
```
MORPH_API_KEY="<MorphLLM for code resolution>"
RELACE_API_KEY="<Relace for code resolution>"
```

**Tool Extensions:**
```
FIRECRAWL_API_KEY="<Website scraping>"
EXA_API_KEY="<Web search>"
```

**Observability:**
```
LANGFUSE_SECRET_KEY="<LLM telemetry>"
LANGFUSE_PUBLIC_KEY="<Public key>"
LANGFUSE_BASEURL="<Langfuse endpoint>"
```

**Sources:** [apps/web/client/.env.example:1-88](), [apps/web/client/src/env.ts:1-168]()

---

## Usage Tracking & Rate Limiting

The system enforces usage limits based on subscription tiers:

```mermaid
sequenceDiagram
    participant Client
    participant CheckLimit as "checkMessageLimit()"
    participant GetUsage as "getUsage()"
    participant Increment as "incrementUsage()"
    participant RateLimit as "Rate Limit Record"
    participant DB as "Database"
    
    Client->>CheckLimit: Request
    CheckLimit->>GetUsage: Check current usage
    GetUsage->>DB: Query usage record
    DB-->>GetUsage: Usage data
    
    alt Limit exceeded
        GetUsage-->>CheckLimit: { exceeded: true }
        CheckLimit-->>Client: 402 Error
    else Limit OK
        CheckLimit-->>Client: Continue
        Client->>Increment: Process message
        Increment->>RateLimit: Create limit record
        RateLimit->>DB: Store usage
        DB-->>Increment: { usageRecordId, rateLimitId }
    end
```

**Diagram: Usage Tracking Flow**

### Limit Enforcement

**Check Point:** Usage is validated at the start of each request ([api/chat/route.ts:22-39]()).

**Increment Timing:** Usage is incremented after validation but before streaming starts ([api/chat/route.ts:75]()). This prevents abuse from concurrent requests.

**Error Handling:** If streaming setup fails, `decrementUsage()` reverts the increment ([api/chat/route.ts:118]()).

**Metadata:** Usage records include:
- `traceId` - Tracks individual messages through LLM telemetry
- Token counts from LLM response
- Timestamp for rate window calculations

**Sources:** [apps/web/client/src/app/api/chat/route.ts:22-39,65-122]()

---

## Integration with Editor Engine

The AI system deeply integrates with the editor through `EditorEngine`:

```mermaid
graph TB
    subgraph "Chat Subsystem"
        ChatManager["editorEngine.chat"]
        ChatContext["chat.context"]
        ChatConversation["chat.conversation"]
    end
    
    subgraph "Editor State"
        StateManager["editorEngine.state<br/>chatMode"]
        Elements["editorEngine.elements<br/>selected"]
        Frames["editorEngine.frames<br/>selected"]
    end
    
    subgraph "Code Execution"
        Branches["editorEngine.branches"]
        Sandbox["editorEngine.activeSandbox"]
        CodeEditor["branchData.codeEditor"]
    end
    
    subgraph "Tool Integration"
        Tools["Tool Classes"]
        WriteFile["WriteFileTool"]
        Terminal["TerminalTool"]
    end
    
    ChatContext --> Elements
    ChatContext --> Frames
    ChatManager --> StateManager
    
    Tools --> Branches
    Tools --> Sandbox
    WriteFile --> CodeEditor
    Terminal --> Sandbox
```

**Diagram: Editor Engine Integration Points**

### Integration Points

**Context Reactions:** `ChatContext.init()` ([context.ts:24-44]()) sets up MobX reactions to automatically update context when:
- User selects different elements
- User switches frames
- Element properties change

**Branch Coordination:** Tools receive `branchId` parameters and access branch-specific sandboxes via `editorEngine.branches.getSandboxById()` ([upload-image.ts:41-44]()).

**State Synchronization:** Chat mode stored in `editorEngine.state.chatMode` ([chat-input/index.tsx:63,385-387]()) determines:
- Available tools
- System prompt selection
- Usage increment behavior

**File Operations:** Code-modifying tools operate through `SandboxManager` which:
- Maintains virtual file system
- Syncs changes to remote provider
- Triggers hot module reload

**Sources:** [apps/web/client/src/components/store/editor/chat/context.ts:20-44](), [packages/ai/src/tools/classes/upload-image.ts:36-94](), [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx:63,385-387]()

---

# Page: Chat API & LLM Integration

# Chat API & LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/app/api/chat/helpers/index.ts](apps/web/client/src/app/api/chat/helpers/index.ts)
- [apps/web/client/src/app/api/chat/helpers/stream.ts](apps/web/client/src/app/api/chat/helpers/stream.ts)
- [apps/web/client/src/app/api/chat/helpers/usage.ts](apps/web/client/src/app/api/chat/helpers/usage.ts)
- [apps/web/client/src/app/api/chat/route.ts](apps/web/client/src/app/api/chat/route.ts)
- [apps/web/client/src/components/tools/tools.ts](apps/web/client/src/components/tools/tools.ts)
- [packages/ai/src/chat/providers.ts](packages/ai/src/chat/providers.ts)
- [packages/models/src/llm/index.ts](packages/models/src/llm/index.ts)

</details>



This document covers the chat API endpoint, LLM provider system, and model configuration that powers Onlook's AI-driven development assistance. The system provides a unified interface for interacting with multiple language model providers while handling authentication, rate limiting, and tool integration.

For information about chat management and conversation handling, see [Chat Manager & Conversation Handling](#6.2). For details about AI tools and code application, see [AI Tools & Code Application](#6.3).

## Chat API Endpoint

The main chat API is implemented as a Next.js API route at `/api/chat` that handles streaming responses from various LLM providers. The endpoint supports different chat types and integrates with the tool system for code modification capabilities.

```mermaid
graph TD
    Client["Client Request"] --> ChatRoute["/api/chat POST"]
    ChatRoute --> Auth["getSupabaseUser()"]
    ChatRoute --> RateLimit["checkMessageLimit()"]
    ChatRoute --> StreamResponse["streamResponse()"]
    
    StreamResponse --> ModelInit["initModel()"]
    StreamResponse --> SystemPrompt["getSystemPrompt()"]
    StreamResponse --> ToolSet["ASK_TOOL_SET | BUILD_TOOL_SET"]
    
    ModelInit --> Provider["LLM Provider"]
    StreamResponse --> StreamText["streamText()"]
    StreamText --> Response["Streaming Response"]
    
    Auth --> Unauthorized["401 Unauthorized"]
    RateLimit --> LimitExceeded["402 Payment Required"]
    StreamText --> ErrorHandler["Error Recovery"]
```

**Chat API Request Flow**
Sources: [apps/web/client/src/app/api/chat/route.ts:20-64]()

The `POST` handler implements a multi-step validation and processing pipeline:

| Step | Function | Purpose |
|------|----------|---------|
| Authentication | `getSupabaseUser()` | Validates user session |
| Rate Limiting | `checkMessageLimit()` | Checks daily/monthly usage limits |
| Model Configuration | `initModel()` | Initializes the selected LLM provider |
| Response Generation | `streamResponse()` | Processes the request and streams results |

## LLM Provider System

Onlook uses OpenRouter as its primary LLM gateway, which provides access to multiple model providers through a single API endpoint. The system is designed with extensibility in mind, with environment variables configured for optional direct provider integrations.

```mermaid
graph TD
    subgraph "Primary Provider"
        InitModel["initModel()"] --> OpenRouterSwitch["LLMProvider.OPENROUTER"]
        OpenRouterSwitch --> CreateOR["createOpenRouter()"]
        CreateOR --> ORModel["LanguageModel"]
    end
    
    subgraph "OpenRouter Model Selection"
        ORModel --> Claude45["CLAUDE_4_5_SONNET<br/>anthropic/claude-sonnet-4.5"]
        ORModel --> Claude35["CLAUDE_3_5_HAIKU<br/>anthropic/claude-3.5-haiku"]
        ORModel --> GPT5["OPEN_AI_GPT_5<br/>openai/gpt-5"]
        ORModel --> GPT5Mini["OPEN_AI_GPT_5_MINI<br/>openai/gpt-5-mini"]
        ORModel --> GPT5Nano["OPEN_AI_GPT_5_NANO<br/>openai/gpt-5-nano"]
    end
    
    subgraph "Model Configuration"
        ORModel --> ModelConfig["ModelConfig"]
        ModelConfig --> ProviderOpts["providerOptions"]
        ModelConfig --> Headers["headers"]
        ModelConfig --> MaxTokens["maxOutputTokens"]
    end
    
    subgraph "Provider Options"
        ProviderOpts --> Transform["openrouter: { transforms: ['middle-out'] }"]
        ProviderOpts --> CacheControl["anthropic: { cacheControl: { type: 'ephemeral' } }"]
    end
```

**LLM Provider Architecture**
Sources: [packages/ai/src/chat/providers.ts:12-54](), [packages/models/src/llm/index.ts:3-41]()

### Provider Configuration

The system currently uses OpenRouter as the primary provider, with optional direct provider API keys for future extensibility:

| Provider Type | Environment Variable | Purpose |
|--------------|---------------------|---------|
| **Primary** | `OPENROUTER_API_KEY` | Required. Provides access to all models via OpenRouter |
| **Optional Direct** | `ANTHROPIC_API_KEY` | Optional. For direct Anthropic API access |
| **Optional Direct** | `OPENAI_API_KEY` | Optional. For direct OpenAI API access |
| **Optional Direct** | `GOOGLE_AI_STUDIO_API_KEY` | Optional. For direct Google Gemini access |
| **Optional Direct** | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` | Optional. For AWS Bedrock access |
| **Optional Direct** | `GOOGLE_CLIENT_EMAIL`, `GOOGLE_PRIVATE_KEY`, `GOOGLE_PROJECT_ID` | Optional. For Google Vertex AI access |

Sources: [apps/web/client/.env.example:9-87](), [apps/web/client/src/env.ts:36-86]()

### OpenRouter Implementation

The `initModel()` function in `packages/ai/src/chat/providers.ts` handles the initialization:

```typescript
// Returns ModelConfig with configured LanguageModel instance
function initModel({ provider, model }: InitialModelPayload): ModelConfig
```

**OpenRouter Configuration Details:**

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `headers['HTTP-Referer']` | `'https://onlook.com'` | Required by OpenRouter for request attribution |
| `headers['X-Title']` | `'Onlook'` | Application identification |
| `providerOptions.openrouter.transforms` | `['middle-out']` | OpenRouter-specific transformation |
| `providerOptions.anthropic.cacheControl` | `{ type: 'ephemeral' }` | Applied when using Anthropic models via OpenRouter |

Sources: [packages/ai/src/chat/providers.ts:22-46]()

## Model Configuration and Token Limits

The system defines maximum output token limits for each supported model to ensure efficient resource utilization and prevent excessive token consumption.

```mermaid
graph TD
    subgraph "Model Definitions"
        OPENROUTER_MODELS["OPENROUTER_MODELS enum"]
        OPENROUTER_MODELS --> Models["Model Identifiers"]
    end
    
    subgraph "Model Identifiers"
        Models --> Claude45["CLAUDE_4_5_SONNET<br/>'anthropic/claude-sonnet-4.5'"]
        Models --> Claude35["CLAUDE_3_5_HAIKU<br/>'anthropic/claude-3.5-haiku'"]
        Models --> GPT5["OPEN_AI_GPT_5<br/>'openai/gpt-5'"]
        Models --> GPT5Mini["OPEN_AI_GPT_5_MINI<br/>'openai/gpt-5-mini'"]
        Models --> GPT5Nano["OPEN_AI_GPT_5_NANO<br/>'openai/gpt-5-nano'"]
    end
    
    subgraph "Token Limits"
        TokenMap["MODEL_MAX_TOKENS"]
        TokenMap --> ClaudeTokens["Claude models: 200,000"]
        TokenMap --> GPTTokens["GPT models: 400,000"]
    end
    
    subgraph "ModelConfig Output"
        InitModel["initModel()"] --> MCModel["model: LanguageModel"]
        InitModel --> MCOptions["providerOptions"]
        InitModel --> MCHeaders["headers"]
        InitModel --> MCTokens["maxOutputTokens"]
    end
```

**Model Configuration Structure**
Sources: [packages/models/src/llm/index.ts:3-41](), [packages/ai/src/chat/providers.ts:12-46]()

### Token Limit Configuration

The `MODEL_MAX_TOKENS` constant defines maximum output tokens per model:

| Model | Maximum Output Tokens | Context Window |
|-------|----------------------|----------------|
| `CLAUDE_4_5_SONNET` | 200,000 | Large context for complex tasks |
| `CLAUDE_3_5_HAIKU` | 200,000 | Fast responses with large context |
| `OPEN_AI_GPT_5` | 400,000 | Extended context for comprehensive analysis |
| `OPEN_AI_GPT_5_MINI` | 400,000 | Cost-effective with large context |
| `OPEN_AI_GPT_5_NANO` | 400,000 | Smallest model with large context |

Sources: [packages/models/src/llm/index.ts:34-40]()

### InitialModelPayload Type

The `InitialModelPayload` type ensures type-safe model initialization:

```typescript
type InitialModelPayload = {
    provider: LLMProvider.OPENROUTER;
    model: OPENROUTER_MODELS;
}
```

This discriminated union ensures that only valid provider-model combinations can be passed to `initModel()`.

Sources: [packages/models/src/llm/index.ts:20-25]()

## Request Processing Pipeline

The chat API implements a streaming pipeline that integrates authentication, rate limiting, LLM communication, and tool execution.

```mermaid
sequenceDiagram
    participant Client
    participant POSTHandler["/api/chat POST handler"]
    participant Auth["getSupabaseUser()"]
    participant RateLimit["checkMessageLimit()"]
    participant StreamFn["streamResponse()"]
    participant AIAgent["createRootAgentStream()"]
    participant TRPC["api.chat.message"]
    
    Client->>POSTHandler: "POST /api/chat<br/>{ messages, chatType, conversationId, projectId }"
    POSTHandler->>Auth: "Validate user session"
    Auth-->>POSTHandler: "user.id or 401"
    
    POSTHandler->>RateLimit: "Check usage limits"
    RateLimit-->>POSTHandler: "{ exceeded: boolean, usage }"
    
    alt "Limit exceeded"
        POSTHandler-->>Client: "402 Payment Required"
    end
    
    POSTHandler->>StreamFn: "streamResponse(req, user.id)"
    
    Note over StreamFn: "Parse request body"
    StreamFn->>StreamFn: "Extract messages, chatType, conversationId, projectId"
    
    alt "ChatType.EDIT"
        StreamFn->>StreamFn: "incrementUsage(req, traceId)"
    end
    
    StreamFn->>AIAgent: "createRootAgentStream({ chatType, conversationId, projectId, userId, traceId, messages })"
    AIAgent-->>StreamFn: "Agent stream"
    
    StreamFn->>StreamFn: "toUIMessageStreamResponse()"
    StreamFn-->>Client: "Streaming response"
    
    Note over StreamFn,TRPC: "On stream completion"
    StreamFn->>TRPC: "replaceConversationMessages({ conversationId, messages })"
```

**Request Processing Sequence**
Sources: [apps/web/client/src/app/api/chat/route.ts:10-122]()

### Authentication and Rate Limiting

The `POST` handler performs two critical validation steps before processing:

**Authentication Check:**
```typescript
const user = await getSupabaseUser(req);
if (!user) {
    return Response 401 "Unauthorized, no user found. Please login again."
}
```

**Rate Limit Check:**
```typescript
const usageCheckResult = await checkMessageLimit(req);
if (usageCheckResult.exceeded) {
    return Response 402 "Message limit exceeded. Please upgrade to a paid plan."
}
```

Sources: [apps/web/client/src/app/api/chat/route.ts:12-39]()

### Streaming Response Generation

The `streamResponse()` function orchestrates the AI agent creation and response streaming:

| Step | Function/Method | Purpose |
|------|----------------|---------|
| 1. Parse Request | Extract `messages`, `chatType`, `conversationId`, `projectId` | Prepare request data |
| 2. Track Usage | `incrementUsage()` (for `ChatType.EDIT` only) | Update usage records |
| 3. Create Agent | `createRootAgentStream()` | Initialize AI agent with context |
| 4. Stream Response | `.toUIMessageStreamResponse()` | Convert agent stream to UI format |
| 5. Persist Messages | `api.chat.message.replaceConversationMessages()` | Save conversation on completion |

Sources: [apps/web/client/src/app/api/chat/route.ts:54-122]()

### Message Metadata Generation

The streaming response includes metadata for each message:

```typescript
messageMetadata: ({ part }) => ({
    createdAt: new Date(),
    conversationId,
    context: [],
    checkpoints: [],
    finishReason: part.type === 'finish-step' ? part.finishReason : undefined,
    usage: part.type === 'finish-step' ? part.usage : undefined,
})
```

This metadata tracks completion status, token usage, and conversation context.

Sources: [apps/web/client/src/app/api/chat/route.ts:89-98]()

## Error Handling and Tool Repair

The chat system includes sophisticated error recovery mechanisms for handling malformed tool calls and API failures.

```mermaid
graph TD
    StreamText["streamText()"] --> ToolCall["Tool Call"]
    ToolCall --> ToolError["Tool Error?"]
    
    ToolError -->|"NoSuchToolError"| ToolNotFound["Tool Not Found Error"]
    ToolError -->|"Invalid Parameters"| RepairTool["experimental_repairToolCall"]
    
    RepairTool --> GenerateObject["generateObject()"]
    GenerateObject --> FixedArgs["Repaired Arguments"]
    FixedArgs --> RetryCall["Retry Tool Call"]
    
    StreamText --> APIError["API Error?"]
    APIError -->|"Yes"| RevertUsage["Revert Usage Increment"]
    APIError -->|"No"| Success["Successful Response"]
    
    RevertUsage --> ErrorResponse["Error Response"]
```

**Error Handling Flow**
Sources: [apps/web/client/src/app/api/chat/route.ts:154-197]()

The tool repair mechanism uses the following process:

1. **Error Detection**: Catches `NoSuchToolError` and parameter validation errors
2. **Schema Analysis**: Extracts the expected parameter schema for the tool
3. **Automatic Repair**: Uses `generateObject()` to fix malformed parameters
4. **Retry Logic**: Attempts the tool call again with corrected parameters

### Usage Tracking and Rate Limiting

The system implements comprehensive usage tracking with automatic rollback on API failures:

```mermaid
graph LR
    subgraph "Usage Validation"
        CheckLimit["checkMessageLimit()"] --> DailyCheck["Daily Limit Check"]
        CheckLimit --> MonthlyCheck["Monthly Limit Check"]
        DailyCheck --> DailyExceeded["dailyUsage >= dailyLimit"]
        MonthlyCheck --> MonthlyExceeded["monthlyUsage >= monthlyLimit"]
    end
    
    subgraph "Usage Increment"
        IncrementUsage["api.usage.increment()"] --> RecordIds["usageRecordId, rateLimitId"]
    end
    
    subgraph "Error Recovery"
        APIError["API Error"] --> RevertIncrement["api.usage.revertIncrement()"]
        RevertIncrement --> CleanupIds["Clean usageRecordId, rateLimitId"]
    end
```

**Usage Tracking System**
Sources: [apps/web/client/src/app/api/chat/route.ts:66-95](), [apps/web/client/src/app/api/chat/route.ts:112-123]()

The rate limiting system checks both daily and monthly usage limits, returning appropriate HTTP status codes:
- `401 Unauthorized`: No authenticated user
- `402 Payment Required`: Usage limits exceeded
- `500 Internal Server Error`: API or processing errors

Sources: [apps/web/client/src/app/api/chat/route.ts:33-50]()

---

# Page: DOM Observation & Context Generation

# DOM Observation & Context Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/public/onlook-preload-script.js](apps/web/client/public/onlook-preload-script.js)
- [apps/web/client/src/app/_components/hero/create.tsx](apps/web/client/src/app/_components/hero/create.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/context-pills/input-context-pills.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/context-pills/input-context-pills.tsx)
- [apps/web/client/src/app/project/[id]/_hooks/use-start-project.tsx](apps/web/client/src/app/project/[id]/_hooks/use-start-project.tsx)
- [apps/web/client/src/components/store/editor/chat/context.ts](apps/web/client/src/components/store/editor/chat/context.ts)
- [packages/ai/src/prompt/provider.ts](packages/ai/src/prompt/provider.ts)
- [packages/ai/src/tools/classes/upload-image.ts](packages/ai/src/tools/classes/upload-image.ts)
- [packages/db/src/defaults/index.ts](packages/db/src/defaults/index.ts)
- [packages/db/src/defaults/user-settings.ts](packages/db/src/defaults/user-settings.ts)
- [packages/models/src/chat/message/context.ts](packages/models/src/chat/message/context.ts)

</details>



This document describes how Onlook observes DOM changes in the user's application and generates typed context data for AI interactions. The DOM observation system tracks elements in the iframe, while the context generation system transforms editor state into structured `MessageContext` objects that inform AI prompts.

For information about how context is formatted into AI prompts, see [AI Prompts & System Instructions](#6.4). For details on how AI tools execute based on context, see [Tool Execution System](#6.5).

---

## System Overview

The DOM observation and context generation system consists of two primary components:

| Component | Location | Purpose |
|-----------|----------|---------|
| `onlook-preload-script.js` | Injected into iframe | Observes DOM structure, assigns OIDs, builds layer trees |
| `ChatContext` | `src/components/store/editor/chat/context.ts` | Generates typed `MessageContext` from editor state |

**Architecture Diagram**

```mermaid
graph TB
    subgraph "User Application (iFrame)"
        DOM["Application DOM<br/>User's React/Next.js app"]
        PreloadScript["onlook-preload-script.js<br/>Injected observer"]
        OIDAttrs["data-oid attributes<br/>Element tracking IDs"]
    end
    
    subgraph "Editor Engine"
        ElementsManager["ElementsManager<br/>DOM element registry"]
        ChatContext["ChatContext<br/>Context generator"]
        SelectedElements["selected elements"]
        FramesData["frames data"]
    end
    
    subgraph "Context Types"
        FileContext["FileMessageContext<br/>Full file content"]
        HighlightContext["HighlightMessageContext<br/>Selected code blocks"]
        ImageContext["ImageMessageContext<br/>User images"]
        ErrorContext["ErrorMessageContext<br/>Build/runtime errors"]
        BranchContext["BranchMessageContext<br/>Git branch info"]
        AgentRuleContext["AgentRuleMessageContext<br/>Agent instructions"]
    end
    
    subgraph "AI Pipeline"
        PromptProvider["PromptProvider<br/>Hydrates context into prompts"]
    end
    
    DOM --> OIDAttrs
    OIDAttrs --> PreloadScript
    PreloadScript -->|"Layer tree via postMessage"| ElementsManager
    
    ElementsManager --> SelectedElements
    SelectedElements --> ChatContext
    FramesData --> ChatContext
    
    ChatContext --> FileContext
    ChatContext --> HighlightContext
    ChatContext --> ImageContext
    ChatContext --> ErrorContext
    ChatContext --> BranchContext
    ChatContext --> AgentRuleContext
    
    FileContext --> PromptProvider
    HighlightContext --> PromptProvider
    ImageContext --> PromptProvider
    ErrorContext --> PromptProvider
    BranchContext --> PromptProvider
    AgentRuleContext --> PromptProvider
```

Sources: [apps/web/client/public/onlook-preload-script.js:1-100](), [apps/web/client/src/components/store/editor/chat/context.ts:1-50]()

---

## DOM Observation System

The preload script (`onlook-preload-script.js`) is injected into the user's application iframe to observe and track DOM elements. It assigns unique identifiers and builds a structured representation of the DOM tree.

### Key Functions and Data Flow

```mermaid
graph LR
    Inject["Script injection<br/>into layout file"]
    Traverse["zr()<br/>DOM traversal"]
    BuildLayer["J$()<br/>Build layer node"]
    AssignOID["Pr()<br/>Assign data-odid"]
    SendTree["U$()<br/>Send to parent"]
    
    Inject --> Traverse
    Traverse --> BuildLayer
    BuildLayer --> AssignOID
    Traverse --> SendTree
```

**Core DOM Observation Functions**

| Function | Line Range | Purpose |
|----------|------------|---------|
| `zr()` | ~289 | Traverses DOM tree using `TreeWalker`, filters valid elements |
| `J$()` | ~297 | Builds `LayerNode` for each element with metadata |
| `Pr()` | ~53 | Assigns unique `data-odid` to elements if not present |
| `Qr()` | ~59 | Retrieves `data-oid` attribute (template OID) |
| `Gr()` | ~63 | Retrieves `data-oiid` attribute (instance OID) |
| `U$()` | ~67 | Sends layer map to parent via `onDomProcessed` |
| `Wi` | ~276 | Debounced wrapper for `zr()`, throttles at 500ms |

**LayerNode Structure**

Each element in the DOM is represented as a `LayerNode` with the following properties:

```typescript
{
  domId: string,           // Unique runtime ID (data-odid)
  oid: string | null,      // Template OID (data-oid)
  instanceId: string | null, // Instance OID (data-oiid)
  textContent: string,     // Element's text content (max 500 chars)
  tagName: string,         // Lowercase tag name
  isVisible: boolean,      // CSS visibility check
  component: string | null, // Component name (data-ocname)
  frameId: string,         // Frame identifier
  children: string[] | null, // Array of child domIds
  parent: string | null,   // Parent domId
  dynamicType: null,       // Reserved for dynamic typing
  coreElementType: null    // Reserved for core element typing
}
```

Sources: [apps/web/client/public/onlook-preload-script.js:289-350]()

### Element Tracking and Communication

**OID Assignment Process**

```mermaid
graph TD
    Check["Check element for<br/>data-odid attribute"]
    HasOID{Has OID?}
    Generate["Generate new OID<br/>odid-{random}"]
    SetAttr["Set data-odid<br/>attribute"]
    Return["Return OID"]
    
    Check --> HasOID
    HasOID -->|Yes| Return
    HasOID -->|No| Generate
    Generate --> SetAttr
    SetAttr --> Return
```

The preload script uses three types of identifiers:

| Attribute | Generated By | Purpose |
|-----------|--------------|---------|
| `data-odid` | Preload script runtime | Unique DOM identifier for each element instance |
| `data-oid` | JSX processor during file write | Links element to source code location |
| `data-oiid` | JSX processor for components | Links component instance to source |

**Communication Protocol**

The preload script communicates with the parent editor frame using the Penpal library:

```mermaid
sequenceDiagram
    participant DOM as User DOM
    participant Preload as Preload Script
    participant Penpal as Penpal Messenger
    participant Editor as Editor Engine
    
    DOM->>Preload: DOM changes detected
    Preload->>Preload: Build layer tree (zr)
    Preload->>Penpal: onDomProcessed(layerMap, rootNode)
    Penpal->>Editor: PostMessage with layer data
    Editor->>Editor: Update ElementsManager registry
```

Sources: [apps/web/client/public/onlook-preload-script.js:67-75](), [apps/web/client/public/onlook-preload-script.js:276-287]()

### Element Filtering

The preload script filters elements based on validity criteria:

**Element Validation**

```mermaid
graph TD
    Element[Element Node]
    CheckType{Is Element<br/>Node?}
    CheckIgnore{Has<br/>data-onlook-ignore?}
    CheckDisplay{display:<br/>none?}
    CheckTag{Ignored<br/>tag?}
    Valid[Valid Element]
    Invalid[Skip Element]
    
    Element --> CheckType
    CheckType -->|No| Invalid
    CheckType -->|Yes| CheckIgnore
    CheckIgnore -->|Yes| Invalid
    CheckIgnore -->|No| CheckDisplay
    CheckDisplay -->|Yes| Invalid
    CheckDisplay -->|No| CheckTag
    CheckTag -->|Yes| Invalid
    CheckTag -->|No| Valid
```

**Excluded Elements**

- Tags: `SCRIPT`, `STYLE`, `LINK`, `META`, `NOSCRIPT` (defined in `I$` array)
- SVG child elements (filtered by `r6` functions)
- Elements with `data-onlook-ignore` attribute
- Elements with `display: none` CSS property
- Next.js internal elements: `next-route-announcer`, `nextjs-portal`

Sources: [apps/web/client/public/onlook-preload-script.js:147-160]()

---

## Context Generation Architecture

The `ChatContext` class manages the reactive generation of `MessageContext` objects based on editor state. It monitors selected elements and frames, then generates appropriate context for AI interactions.

### ChatContext Class Structure

```mermaid
classDiagram
    class ChatContext {
        -_context: MessageContext[]
        -selectedReactionDisposer?: Function
        -editorEngine: EditorEngine
        +init()
        +addContexts(contexts)
        +addHighlightContext(...)
        +getContextByChatType(type)
        +getChatEditContext()
        +getErrorContext()
        +getCreateContext()
        +clearImagesFromContext()
        +clear()
        -generateContextFromReaction(...)
        -getFileContext(...)
        -getHighlightedContext(...)
        -getBranchContext(...)
        -getHighlightContextById(...)
        -getAgentRuleContext()
        -getRefreshedContext(...)
    }
    
    class MessageContext {
        <<interface>>
        +type: MessageContextType
        +content: string
        +displayName: string
    }
    
    class FileMessageContext {
        +path: string
        +branchId: string
    }
    
    class HighlightMessageContext {
        +path: string
        +start: number
        +end: number
        +oid?: string
        +branchId: string
    }
    
    class ImageMessageContext {
        +mimeType: string
        +id?: string
        +source: external | local
        +path?: string
        +branchId?: string
    }
    
    MessageContext <|-- FileMessageContext
    MessageContext <|-- HighlightMessageContext
    MessageContext <|-- ImageMessageContext
    ChatContext --> MessageContext
```

Sources: [apps/web/client/src/components/store/editor/chat/context.ts:16-50](), [packages/models/src/chat/message/context.ts:1-64]()

### Reactive Context Generation

The `ChatContext` initializes a MobX reaction that automatically generates context when selected elements or frames change:

**Reaction Flow**

```mermaid
graph TB
    Init["init() called"]
    SetupReaction["Setup MobX reaction"]
    Monitor["Monitor selected<br/>elements & frames"]
    
    Change{State<br/>changed?}
    Generate["generateContextFromReaction()"]
    
    GetHighlight["getHighlightedContext()<br/>for selected elements"]
    GetFile["getFileContext()<br/>from highlights"]
    GetBranch["getBranchContext()<br/>from elements/frames"]
    
    Preserve["Preserve manual<br/>code highlights & images"]
    SetContext["Update context array"]
    
    Init --> SetupReaction
    SetupReaction --> Monitor
    Monitor --> Change
    Change -->|Yes| Generate
    Generate --> GetHighlight
    GetHighlight --> GetFile
    GetFile --> GetBranch
    GetBranch --> Preserve
    Preserve --> SetContext
    SetContext --> Monitor
    Change -->|No| Monitor
```

The reaction preserves certain context types across state changes:
- Manual code editor highlights (highlights without OID)
- All image contexts (both external and local)

Sources: [apps/web/client/src/components/store/editor/chat/context.ts:24-44]()

### Context Generation by Chat Type

Different chat types (`EDIT`, `CREATE`, `ASK`, `FIX`) require different context:

```mermaid
graph LR
    ChatType{Chat Type}
    
    Edit["EDIT/CREATE/ASK"]
    Fix["FIX"]
    
    EditContext["getChatEditContext()"]
    ErrorContext["getErrorContext()"]
    
    RefreshContext["getRefreshedContext()"]
    AgentRules["getAgentRuleContext()"]
    BranchErrors["getAllErrors() by branch"]
    
    ChatType --> Edit
    ChatType --> Fix
    
    Edit --> EditContext
    EditContext --> RefreshContext
    EditContext --> AgentRules
    
    Fix --> ErrorContext
    ErrorContext --> BranchErrors
```

Sources: [apps/web/client/src/components/store/editor/chat/context.ts:93-111]()

---

## MessageContext Types

The system supports six types of `MessageContext`, each providing different information to the AI:

### FILE Context

Provides full file content for files containing selected elements.

**Generation Process**

```mermaid
graph TD
    Highlights["HighlightMessageContext[]<br/>from selected elements"]
    ExtractPaths["Extract unique<br/>file paths + branchIds"]
    
    Loop["For each file path"]
    GetBranch["getBranchDataById()"]
    ReadFile["codeEditor.readFile()"]
    CreateContext["Create FileMessageContext"]
    
    Highlights --> ExtractPaths
    ExtractPaths --> Loop
    Loop --> GetBranch
    GetBranch --> ReadFile
    ReadFile --> CreateContext
```

**Structure**

```typescript
{
  type: MessageContextType.FILE,
  displayName: string,  // File path
  path: string,        // Full file path
  content: string,     // File content
  branchId: string     // Branch identifier
}
```

Sources: [apps/web/client/src/components/store/editor/chat/context.ts:163-193](), [packages/models/src/chat/message/context.ts:23-27]()

### HIGHLIGHT Context

Provides code snippets for specific selected elements, extracted from source files.

**Generation Process**

```mermaid
graph TD
    Selected["Selected DomElement[]"]
    Loop["For each element"]
    
    HasOID{Has OID?}
    HasInstance{Has<br/>instanceId?}
    
    GetMetadata["getJsxElementMetadata()"]
    ExtractCode["Extract code block"]
    CreateHighlight["Create HighlightMessageContext"]
    
    Selected --> Loop
    Loop --> HasOID
    Loop --> HasInstance
    
    HasOID -->|Yes| GetMetadata
    HasInstance -->|Yes| GetMetadata
    GetMetadata --> ExtractCode
    ExtractCode --> CreateHighlight
```

**Structure**

```typescript
{
  type: MessageContextType.HIGHLIGHT,
  displayName: string,  // Component or tag name
  path: string,        // Source file path
  content: string,     // Code snippet
  start: number,       // Starting line
  end: number,         // Ending line
  oid?: string,        // Optional OID
  branchId: string     // Branch identifier
}
```

The `displayName` uses the component name for instances, or the lowercase tag name for template elements.

Sources: [apps/web/client/src/components/store/editor/chat/context.ts:223-280](), [packages/models/src/chat/message/context.ts:29-36]()

### IMAGE Context

Provides image data for AI vision capabilities, supporting both external (uploaded) and local (project) images.

**Image Source Types**

| Source | Description | Has Path | Has BranchId |
|--------|-------------|----------|--------------|
| `external` | User-uploaded images (paste, drag-drop, screenshot) | No | No |
| `local` | Images from project file system | Yes | Yes |

**External Image Flow**

```mermaid
graph TD
    UserAction["User Action<br/>(paste/drag/screenshot)"]
    ProcessImage["compressImageInBrowser()"]
    Base64["Convert to base64 data URL"]
    CreateContext["Create ImageMessageContext<br/>source: 'external'"]
    AddToContext["addContexts()"]
    
    UserAction --> ProcessImage
    ProcessImage --> Base64
    Base64 --> CreateContext
    CreateContext --> AddToContext
```

**Local Image Flow**

```mermaid
graph TD
    DragFromPanel["Drag from image panel"]
    ReadFile["readFile() from branch"]
    ConvertBase64["convertToBase64DataUrl()"]
    CreateContext["Create ImageMessageContext<br/>source: 'local'<br/>with path + branchId"]
    AddToContext["addContexts()"]
    
    DragFromPanel --> ReadFile
    ReadFile --> ConvertBase64
    ConvertBase64 --> CreateContext
    CreateContext --> AddToContext
```

**Structure**

```typescript
{
  type: MessageContextType.IMAGE,
  displayName: string,  // Filename or description
  content: string,     // Base64 data URL
  mimeType: string,    // Image MIME type
  id?: string,         // Unique identifier (external only)
  source: 'external' | 'local',
  path?: string,       // File path (local only)
  branchId?: string    // Branch ID (local only)
}
```

**AI Integration**

Local images are referenced in prompts with instructions to use existing paths. External images are marked as needing upload via the `upload_image` tool.

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx:185-249](), [packages/models/src/chat/message/context.ts:38-45]()

### ERROR Context

Aggregates build and runtime errors by branch for AI debugging.

**Error Aggregation Process**

```mermaid
graph TD
    GetErrors["branches.getAllErrors()"]
    GroupByBranch["Group ParsedError[]<br/>by branchId"]
    ForEachBranch["For each branch<br/>with errors"]
    FormatContent["Format error content<br/>Source + Content"]
    CreateContext["Create ErrorMessageContext"]
    
    GetErrors --> GroupByBranch
    GroupByBranch --> ForEachBranch
    ForEachBranch --> FormatContent
    FormatContent --> CreateContext
```

**Structure**

```typescript
{
  type: MessageContextType.ERROR,
  displayName: string,  // "Errors - {branchName}"
  content: string,      // Formatted error list
  branchId: string      // Branch with errors
}
```

**Content Format**

```
Source: {sourceId}
Content: {errorContent}

Source: {sourceId}
Content: {errorContent}
...
```

Sources: [apps/web/client/src/components/store/editor/chat/context.ts:314-333]()

### BRANCH Context

Provides branch metadata for multi-branch operations.

**Generation Process**

```mermaid
graph TD
    Sources["Sources:<br/>• Selected elements<br/>• Active frames"]
    ExtractBranches["Extract unique<br/>branch IDs"]
    GetBranch["getBranchById()"]
    CreateContext["Create BranchMessageContext"]
    
    Sources --> ExtractBranches
    ExtractBranches --> GetBranch
    GetBranch --> CreateContext
```

**Structure**

```typescript
{
  type: MessageContextType.BRANCH,
  displayName: string,  // Branch name
  content: string,      // Branch description or name
  branch: Branch        // Full branch object
}
```

Sources: [apps/web/client/src/components/store/editor/chat/context.ts:195-221](), [packages/models/src/chat/message/context.ts:18-21]()

### AGENT_RULE Context

Provides custom agent instructions from project files like `agents.md` or `claude.md`.

**File Discovery Process**

```mermaid
graph TD
    FileNames["Check file names:<br/>agents.md<br/>claude.md<br/>AGENTS.md<br/>CLAUDE.md"]
    CheckExists["fileExists() check"]
    ReadFile["readFile()"]
    ValidateContent["Validate non-empty<br/>string content"]
    CreateContext["Create AgentRuleMessageContext"]
    
    FileNames --> CheckExists
    CheckExists -->|Exists| ReadFile
    ReadFile --> ValidateContent
    ValidateContent -->|Valid| CreateContext
```

**Structure**

```typescript
{
  type: MessageContextType.AGENT_RULE,
  displayName: string,  // Filename
  content: string,      // File content
  path: string          // File path
}
```

Sources: [apps/web/client/src/components/store/editor/chat/context.ts:282-312](), [packages/models/src/chat/message/context.ts:52-55]()

---

## Context Lifecycle Management

### Adding Contexts

The `addContexts()` method manages context addition with automatic deduplication:

**Deduplication Strategy**

```mermaid
graph TD
    Input["New contexts array"]
    Merge["Merge with existing<br/>_context array"]
    
    Dedupe["Deduplication"]
    FileMap["Map<string, FileMessageContext><br/>Key: path::branchId"]
    HighlightMap["Map<string, HighlightMessageContext><br/>Key: path::start::end::branchId"]
    OtherArray["Other contexts array"]
    
    Combine["Combine all:<br/>Files + Highlights + Others"]
    Update["Update _context"]
    
    Input --> Merge
    Merge --> Dedupe
    Dedupe --> FileMap
    Dedupe --> HighlightMap
    Dedupe --> OtherArray
    
    FileMap --> Combine
    HighlightMap --> Combine
    OtherArray --> Combine
    Combine --> Update
```

**Deduplication Rules**

| Context Type | Key Format | Strategy |
|--------------|------------|----------|
| FILE | `{path}::{branchId}` | Last one wins |
| HIGHLIGHT | `{path}::{start}::{end}::{branchId}` | Last one wins |
| IMAGE | No deduplication | Keep all |
| ERROR | No deduplication | Keep all |
| BRANCH | No deduplication | Keep all |
| AGENT_RULE | No deduplication | Keep all |

Sources: [apps/web/client/src/components/store/editor/chat/context.ts:54-78]()

### Refreshing Context

The `getRefreshedContext()` method updates FILE and HIGHLIGHT contexts with current file content:

**Refresh Process**

```mermaid
graph TD
    InputContext["Input MessageContext[]"]
    Loop["For each context"]
    
    CheckType{Type}
    
    FileType["FILE"]
    HighlightType["HIGHLIGHT with OID"]
    OtherType["Other types"]
    
    ReadFile["readFile() from branch"]
    GetMetadata["getJsxElementMetadata()"]
    
    UpdateContent["Update content field"]
    KeepOriginal["Keep original"]
    
    InputContext --> Loop
    Loop --> CheckType
    
    CheckType --> FileType
    CheckType --> HighlightType
    CheckType --> OtherType
    
    FileType --> ReadFile
    ReadFile --> UpdateContent
    
    HighlightType --> GetMetadata
    GetMetadata --> UpdateContent
    
    OtherType --> KeepOriginal
```

**Why Refresh?**

- File contents may have changed since context was originally generated
- User may have edited code between context generation and message send
- Ensures AI receives most current information

**Non-Refreshable Contexts**

- Images: Content is static once added
- Errors: Represent snapshot at time of error
- Branches: Metadata is relatively stable
- Agent rules: File-based but not frequently changed

Sources: [apps/web/client/src/components/store/editor/chat/context.ts:126-161]()

### Context Display Order

In the UI, contexts are displayed in a specific order for better UX:

```mermaid
graph LR
    Order["Display Order"]
    Branch["1. BRANCH"]
    File["2. FILE"]
    Highlight["3. HIGHLIGHT"]
    Error["4. ERROR"]
    AgentRule["5. AGENT_RULE"]
    Image["6. IMAGE"]
    
    Order --> Branch
    Branch --> File
    File --> Highlight
    Highlight --> Error
    Error --> AgentRule
    AgentRule --> Image
```

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/context-pills/input-context-pills.tsx:11-18]()

---

## Integration with AI Pipeline

### Context Hydration into Prompts

The `PromptProvider` transforms `MessageContext` into structured XML-wrapped sections in AI prompts:

**Hydration Flow**

```mermaid
graph TB
    Context["MessageContext[]"]
    Hydrate["getHydratedUserMessage()"]
    
    GroupTypes["Group by type"]
    
    Files["FILE contexts"]
    Highlights["HIGHLIGHT contexts"]
    Images["IMAGE contexts"]
    Errors["ERROR contexts"]
    Branches["BRANCH contexts"]
    AgentRules["AGENT_RULE contexts"]
    
    FileContent["FileContext.getFilesContent()"]
    ErrorContent["ErrorContext.getErrorsContent()"]
    ImageParts["ImageContext.toFileUIParts()"]
    BranchContent["BranchContext.getBranchesContent()"]
    AgentRuleContent["AgentRuleContext.getAgentRulesContent()"]
    
    WrapXML["Wrap in XML tags:<br/><context>, <errors>, etc"]
    
    CombineParts["Combine text + file parts"]
    
    Context --> Hydrate
    Hydrate --> GroupTypes
    
    GroupTypes --> Files
    GroupTypes --> Highlights
    GroupTypes --> Images
    GroupTypes --> Errors
    GroupTypes --> Branches
    GroupTypes --> AgentRules
    
    Files --> FileContent
    Highlights --> FileContent
    Images --> ImageParts
    Errors --> ErrorContent
    Branches --> BranchContent
    AgentRules --> AgentRuleContent
    
    FileContent --> WrapXML
    ErrorContent --> WrapXML
    BranchContent --> WrapXML
    AgentRuleContent --> WrapXML
    
    WrapXML --> CombineParts
    ImageParts --> CombineParts
```

**XML Sections Generated**

| Context Types | XML Tag | Description |
|--------------|---------|-------------|
| FILE + HIGHLIGHT | `<context>` | Full files with highlighted sections |
| FILE (truncated) | `<truncated-context>` | File paths only for older messages |
| ERROR | `<errors>` | Formatted error list |
| AGENT_RULE | `<agent-rules>` | Custom instructions |
| BRANCH | `<branches>` | Branch metadata |
| IMAGE (local) | `<local-images>` | Existing project images |
| IMAGE (external) | `<available-images>` | Images needing upload |

**Context Truncation**

To manage token limits, older user messages receive truncated file context (paths only) while the most recent message gets full content:

```typescript
const truncateFileContext = 
  opt.currentMessageIndex < opt.lastUserMessageIndex;

if (truncateFileContext) {
  // Just file paths
  prompt += wrapXml('truncated-context', 
    FileContext.getTruncatedFilesContent(files));
} else {
  // Full file content with highlights
  prompt += wrapXml('context', 
    FileContext.getFilesContent(files, highlights));
}
```

Sources: [packages/ai/src/prompt/provider.ts:56-141]()

### Special Context Treatment

**Local vs External Images**

```mermaid
graph TD
    ImageContext["ImageMessageContext"]
    CheckSource{source}
    
    Local["local"]
    External["external"]
    
    LocalPrompt["Add to <local-images><br/>with path + branchId<br/>Instruct: Reference directly"]
    ExternalPrompt["Add to <available-images><br/>with ID<br/>Instruct: Use upload_image tool"]
    
    ImageContext --> CheckSource
    CheckSource --> Local
    CheckSource --> External
    
    Local --> LocalPrompt
    External --> ExternalPrompt
```

This distinction ensures the AI:
- References existing images by path (local)
- Uploads new images first before using them (external)

**Upload Image Tool Integration**

The `UploadImageTool` validates that only external images are uploaded:

```typescript
if (imageContext.source === 'local') {
  throw new Error(
    `Image "${imageContext.displayName}" already exists ` +
    `at ${imageContext.path}. Reference it directly.`
  );
}
```

Sources: [packages/ai/src/prompt/provider.ts:105-121](), [packages/ai/src/tools/classes/upload-image.ts:79-85]()

---

## Create Context Flow

For the `CREATE` chat type (new page generation), specialized context is gathered:

**Create Context Components**

```mermaid
graph TD
    GetCreate["getCreateContext()"]
    
    PageContext["getDefaultPageContext()"]
    StyleGuide["getDefaultStyleGuideContext()"]
    
    PagePaths["Try paths:<br/>./app/page.tsx<br/>./src/app/page.tsx"]
    ReadPage["readFile() first found"]
    CreatePageCtx["FileMessageContext<br/>for page.tsx"]
    
    TailwindInit["theme.initializeTailwindColorContent()"]
    ConfigCtx["FileMessageContext<br/>for tailwind.config"]
    CSSCtx["FileMessageContext<br/>for globals.css"]
    
    Combine["Combine all contexts"]
    
    GetCreate --> PageContext
    GetCreate --> StyleGuide
    
    PageContext --> PagePaths
    PagePaths --> ReadPage
    ReadPage --> CreatePageCtx
    
    StyleGuide --> TailwindInit
    TailwindInit --> ConfigCtx
    TailwindInit --> CSSCtx
    
    CreatePageCtx --> Combine
    ConfigCtx --> Combine
    CSSCtx --> Combine
```

This provides the AI with:
1. The main page template structure
2. Tailwind configuration for styling consistency
3. Global CSS variables and theme definitions

Sources: [apps/web/client/src/components/store/editor/chat/context.ts:335-428]()

---

## Summary

The DOM observation and context generation system bridges the visual editor and AI capabilities:

1. **Preload Script** injects into the iframe, assigns OIDs, builds layer trees
2. **ChatContext** reactively generates typed `MessageContext` from editor state
3. **Six context types** provide different facets of information (files, code, images, errors, branches, rules)
4. **Deduplication** prevents redundant context while preserving user-added content
5. **Refreshing** ensures AI receives current file content before each message
6. **Hydration** transforms contexts into structured XML sections in AI prompts
7. **Special handling** for local vs external images enables correct tool usage

This architecture enables the AI to understand both the visual state (what's selected) and code state (what's in files), creating a foundation for intelligent code generation and editing.

---

# Page: Conversation Management

# Conversation Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/components/store/editor/chat/conversation.ts](apps/web/client/src/components/store/editor/chat/conversation.ts)
- [packages/models/src/chat/message/message.ts](packages/models/src/chat/message/message.ts)

</details>



This document describes the conversation management system in Onlook's AI chat feature. The `ConversationManager` class maintains chat conversation state, handles conversation lifecycle operations (creation, selection, deletion), and persists conversations to storage. This system enables users to maintain multiple chat sessions within a project and resume previous conversations.

For information about the Chat API and LLM integration, see [Chat API & LLM Integration](#6.1). For details on message rendering, see [Message Rendering & UI Components](#6.6). For context generation that populates conversations, see [DOM Observation & Context Generation](#6.2).

## System Architecture

The conversation management system operates as a subsystem within the EditorEngine, managing the lifecycle of chat conversations and their persistence. Each conversation is identified by a unique ID and associated with a project.

```mermaid
graph TB
    subgraph "Client State Management"
        ConversationManager["ConversationManager<br/>(MobX Observable)"]
        CurrentConversation["current: CurrentConversation | null"]
        ConversationsList["conversations: ChatConversation[]"]
    end
    
    subgraph "API Layer"
        ConversationAPI["api.chat.conversation"]
        GetAll["getAll.query()"]
        Upsert["upsert.mutate()"]
        Update["update.mutate()"]
        Delete["delete.mutate()"]
        GenerateTitle["generateTitle.mutate()"]
    end
    
    subgraph "Database"
        ConversationsTable[("conversations table")]
    end
    
    subgraph "EditorEngine Integration"
        EditorEngine["EditorEngine"]
        ChatContext["ChatContext"]
        MessagesState["Message State"]
    end
    
    ConversationManager --> CurrentConversation
    ConversationManager --> ConversationsList
    ConversationManager --> ConversationAPI
    
    ConversationAPI --> GetAll
    ConversationAPI --> Upsert
    ConversationAPI --> Update
    ConversationAPI --> Delete
    ConversationAPI --> GenerateTitle
    
    GetAll --> ConversationsTable
    Upsert --> ConversationsTable
    Update --> ConversationsTable
    Delete --> ConversationsTable
    
    EditorEngine --> ConversationManager
    ChatContext --> CurrentConversation
    MessagesState --> CurrentConversation
```

**Sources:**
- [apps/web/client/src/components/store/editor/chat/conversation.ts:1-163]()
- [packages/models/src/chat/message/message.ts:1-20]()

## ConversationManager Class

The `ConversationManager` class is a MobX observable store that manages conversation state within the editor. It tracks the currently active conversation, maintains a list of all conversations for the project, and provides methods for conversation operations.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `current` | `CurrentConversation \| null` | The currently active conversation with message count |
| `conversations` | `ChatConversation[]` | List of all conversations for the current project |
| `creatingConversation` | `boolean` | Flag indicating conversation creation in progress |
| `editorEngine` | `EditorEngine` | Reference to the parent editor engine |

The `CurrentConversation` interface extends `ChatConversation` with a `messageCount` property to track the number of messages without re-querying storage.

```mermaid
classDiagram
    class ConversationManager {
        +CurrentConversation current
        +ChatConversation[] conversations
        +boolean creatingConversation
        -EditorEngine editorEngine
        +applyConversations(conversations)
        +getConversations(projectId)
        +setConversationLength(length)
        +startNewConversation()
        +selectConversation(id)
        +deleteConversation(id)
        +generateTitle(content)
        +clear()
    }
    
    class CurrentConversation {
        +string id
        +string projectId
        +string title
        +Date createdAt
        +Date updatedAt
        +number messageCount
    }
    
    class ChatConversation {
        +string id
        +string projectId
        +string title
        +Date createdAt
        +Date updatedAt
    }
    
    class EditorEngine {
        +string projectId
        +ConversationManager conversations
    }
    
    ConversationManager --> CurrentConversation : manages
    ConversationManager --> ChatConversation : stores list
    ConversationManager --> EditorEngine : uses
    CurrentConversation --|> ChatConversation : extends
```

**Sources:**
- [apps/web/client/src/components/store/editor/chat/conversation.ts:7-18]()

## Conversation Lifecycle

### Initialization and Loading

When the editor loads, conversations are retrieved and applied via the `applyConversations` method. This method loads conversations, sorts them by `updatedAt` timestamp (most recent first), and automatically selects the first conversation or creates a new one if none exist.

```mermaid
flowchart TD
    Start["applyConversations(conversations)"] --> SetList["this.conversations = conversations"]
    SetList --> CheckEmpty{"conversations.length > 0?"}
    CheckEmpty -->|Yes| SelectFirst["selectConversation(conversations[0].id)"]
    CheckEmpty -->|No| CreateNew["startNewConversation()"]
    SelectFirst --> End["Current conversation set"]
    CreateNew --> End
```

**Sources:**
- [apps/web/client/src/components/store/editor/chat/conversation.ts:20-28]()
- [apps/web/client/src/components/store/editor/chat/conversation.ts:30-42]()

### Creating New Conversations

The `startNewConversation` method creates a new conversation via the tRPC API. It includes validation to prevent creating duplicate empty conversations and uses a `creatingConversation` flag to prevent concurrent creation attempts.

**Flow:**
1. Set `creatingConversation = true`
2. Validate that current conversation is not already empty
3. Call `api.chat.conversation.upsert.mutate` with project ID
4. Set new conversation as `current` with `messageCount: 0`
5. Add new conversation to `conversations` array
6. Handle errors with toast notifications

**Sources:**
- [apps/web/client/src/components/store/editor/chat/conversation.ts:53-75]()

### Selecting Conversations

The `selectConversation` method switches the active conversation by ID. It searches the `conversations` array for a matching ID and sets it as `current` with an initial `messageCount` of 0.

**Sources:**
- [apps/web/client/src/components/store/editor/chat/conversation.ts:77-88]()

### Deleting Conversations

The `deleteConversation` method removes a conversation from both local state and storage. If the deleted conversation is currently active, it automatically selects the next available conversation or creates a new one.

**Deletion Logic:**
1. Find conversation in `conversations` array by ID
2. Remove from array using `splice`
3. Delete from storage via `deleteConversationInStorage`
4. If deleted conversation was current:
   - Select first remaining conversation, or
   - Create new conversation if none remain

**Sources:**
- [apps/web/client/src/components/store/editor/chat/conversation.ts:90-110]()

## Title Generation

Conversations initially have no title. The `generateTitle` method uses an LLM to generate a descriptive title based on the conversation content. This is typically called after the first message in a conversation.

```mermaid
sequenceDiagram
    participant UI as Chat UI
    participant CM as ConversationManager
    participant API as api.chat.conversation
    participant LLM as LLM Service
    
    UI->>CM: generateTitle(content)
    CM->>API: generateTitle.mutate({conversationId, content})
    API->>LLM: Generate title from content
    LLM-->>API: Return generated title
    API-->>CM: Return title string
    CM->>CM: Update current.title
    CM->>CM: Update conversations[index].title
    CM-->>UI: Title updated
```

The method updates both the `current` conversation object and the corresponding entry in the `conversations` array to ensure UI consistency.

**Sources:**
- [apps/web/client/src/components/store/editor/chat/conversation.ts:112-138]()

## Storage & Persistence

The `ConversationManager` abstracts storage operations through dedicated methods that interact with the tRPC API. All storage operations are asynchronous and handle errors gracefully.

### Storage Methods

| Method | Purpose | API Endpoint |
|--------|---------|--------------|
| `getConversationsFromStorage` | Retrieve all conversations for a project | `api.chat.conversation.getAll.query` |
| `upsertConversationInStorage` | Create or update a conversation | `api.chat.conversation.upsert.mutate` |
| `updateConversationInStorage` | Update existing conversation | `api.chat.conversation.update.mutate` |
| `deleteConversationInStorage` | Delete conversation by ID | `api.chat.conversation.delete.mutate` |

### Data Flow

```mermaid
flowchart LR
    subgraph "Client State"
        CM["ConversationManager"]
        Current["current: CurrentConversation"]
        List["conversations: ChatConversation[]"]
    end
    
    subgraph "tRPC API Layer"
        TRPC["api.chat.conversation"]
    end
    
    subgraph "Backend"
        Server["API Routes"]
        DB[("Database")]
    end
    
    CM -->|read| List
    CM -->|update| Current
    CM -->|"getAll.query"| TRPC
    CM -->|"upsert.mutate"| TRPC
    CM -->|"update.mutate"| TRPC
    CM -->|"delete.mutate"| TRPC
    TRPC --> Server
    Server --> DB
```

**Sources:**
- [apps/web/client/src/components/store/editor/chat/conversation.ts:140-157]()

## Integration with Editor Engine

The `ConversationManager` is initialized as a subsystem within the `EditorEngine` and receives a reference to the parent engine for accessing the `projectId` property.

### Message Count Tracking

The `setConversationLength` method updates the `messageCount` property on the current conversation. This is called by other parts of the chat system when messages are added or removed, avoiding the need to re-query message counts from storage.

**Sources:**
- [apps/web/client/src/components/store/editor/chat/conversation.ts:44-51]()

### Cleanup

The `clear` method resets the manager state when switching projects or closing the editor:

```typescript
clear() {
    this.current = null;
    this.conversations = [];
}
```

**Sources:**
- [apps/web/client/src/components/store/editor/chat/conversation.ts:159-162]()

## Message Metadata Integration

While the `ConversationManager` handles conversation lifecycle, individual messages carry metadata that references their parent conversation. The `ChatMetadata` type includes a `conversationId` field that links messages to conversations.

```mermaid
graph LR
    subgraph "Conversation Model"
        CC["ChatConversation"]
        ID["id: string"]
        Title["title: string"]
        Timestamps["createdAt, updatedAt"]
    end
    
    subgraph "Message Model"
        CM["ChatMessage"]
        Metadata["ChatMetadata"]
        ConvID["conversationId: string"]
        Context["context: MessageContext[]"]
        Checkpoints["checkpoints: MessageCheckpoints[]"]
    end
    
    CC --> ID
    CC --> Title
    CC --> Timestamps
    
    CM --> Metadata
    Metadata --> ConvID
    Metadata --> Context
    Metadata --> Checkpoints
    
    ConvID -.references.-> ID
```

This relationship enables messages to be queried by conversation ID and maintains referential integrity between conversations and their messages.

**Sources:**
- [packages/models/src/chat/message/message.ts:6-14]()

---

# Page: AI Prompts & System Instructions

# AI Prompts & System Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/src/tools/index.ts](packages/ai/src/tools/index.ts)
- [packages/ai/test/prompt/data/create-page-system.txt](packages/ai/test/prompt/data/create-page-system.txt)
- [packages/ai/test/prompt/data/file.txt](packages/ai/test/prompt/data/file.txt)
- [packages/ai/test/prompt/data/highlights.txt](packages/ai/test/prompt/data/highlights.txt)
- [packages/ai/test/prompt/data/summary.txt](packages/ai/test/prompt/data/summary.txt)
- [packages/ai/test/prompt/data/system.txt](packages/ai/test/prompt/data/system.txt)
- [packages/ai/test/prompt/data/user.txt](packages/ai/test/prompt/data/user.txt)
- [packages/ai/test/prompt/prompt.test.ts](packages/ai/test/prompt/prompt.test.ts)

</details>



This document describes the prompt engineering system used to communicate with LLMs in Onlook. It covers system prompt construction, user message hydration with context, context formatting strategies, and the test-driven development approach for maintaining prompt quality.

For information about LLM provider integration and API routing, see [Chat API & LLM Integration](#6.1). For details on how context is gathered from the editor, see [Chat Context & Conversation Management](#6.2). For tool execution triggered by AI responses, see [Tool Execution System](#6.4).

## System Prompt Architecture

The system prompt establishes the AI assistant's role, capabilities, and constraints. Onlook uses different system prompts depending on the chat mode.

### Base System Prompt

The base system prompt is generated by `getSystemPrompt()` and defines the AI's core identity and behavior:

```
<role>You are running in Onlook to help users develop their app. 
Act as an expert React, Next.js and Tailwind design-engineer...</role>

<shell>Using tools, you can suggest UNIX shell commands...</shell>
```

**Key Instructions:**
- Acts as expert React/Next.js/Tailwind design engineer
- Keeps files and functions small through refactoring
- Respects existing conventions and libraries
- Provides concise, expert-level answers
- Uses grep, search, and terminal tools to explore codebase
- Can scrape URLs and search the web
- Runs terminal commands directly (doesn't ask user to run them)
- Uses typecheck tool to verify changes

**Critical Constraints:**
- **NEVER** modifies `data-oid` attributes (system-managed identifiers)
- Always uses Bun package manager commands instead of npm
- Does not suggest `bun run dev` (project already running)

Sources: [packages/ai/test/prompt/data/system.txt:1-29]()

### Create Page System Prompt

The create page mode uses `getCreatePageSystemPrompt()` to add specialized instructions for building new pages from scratch:

```
<create-system-prompt>IMPORTANT:
- The following is the first user message meant to set up the project from a blank slate.
- You will be given a prompt and optional images. You need to update a Next.js project that matches the prompt.
- Try to use a distinct style and infer it from the prompt...</create-system-prompt>
```

This prompt extension instructs the AI to:
- Treat the first message as a blank slate setup
- Infer visual style from user description and images
- Generate a complete Next.js project structure

Sources: [packages/ai/test/prompt/data/create-page-system.txt:31-34]()

## User Message Hydration

User messages are enriched with context before being sent to the LLM through the `getHydratedUserMessage()` function.

### Hydration Flow

```mermaid
graph TB
    USER_INPUT["User Input<br/>(text + images)"]
    CONTEXT["Context Objects<br/>FileContext<br/>HighlightContext<br/>ErrorContext<br/>AgentRuleContext"]
    OPTIONS["HydrateMessageOptions<br/>totalMessages<br/>currentMessageIndex<br/>lastUserMessageIndex<br/>lastAssistantMessageIndex"]
    
    HYDRATE["getHydratedUserMessage()"]
    
    FILE_CONTENT["FileContext.getFilesContent()"]
    HIGHLIGHT_CONTENT["HighlightContext.getHighlightsContent()"]
    ERROR_CONTENT["ErrorContext.getErrorsContent()"]
    RULE_CONTENT["AgentRuleContext.getAgentRulesContent()"]
    
    ASSEMBLE["Assemble Message Parts"]
    OUTPUT["Hydrated Message<br/>{parts: [...]}"]
    
    USER_INPUT --> HYDRATE
    CONTEXT --> HYDRATE
    OPTIONS --> HYDRATE
    
    HYDRATE --> FILE_CONTENT
    HYDRATE --> HIGHLIGHT_CONTENT
    HYDRATE --> ERROR_CONTENT
    HYDRATE --> RULE_CONTENT
    
    FILE_CONTENT --> ASSEMBLE
    HIGHLIGHT_CONTENT --> ASSEMBLE
    ERROR_CONTENT --> ASSEMBLE
    RULE_CONTENT --> ASSEMBLE
    USER_INPUT --> ASSEMBLE
    
    ASSEMBLE --> OUTPUT
```

**Sources:** [packages/ai/test/prompt/prompt.test.ts:38-93]()

### HydrateMessageOptions

The `HydrateMessageOptions` interface provides conversation state information to the hydration process:

| Field | Type | Purpose |
|-------|------|---------|
| `totalMessages` | number | Total messages in conversation |
| `currentMessageIndex` | number | Index of message being hydrated |
| `lastUserMessageIndex` | number | Index of most recent user message |
| `lastAssistantMessageIndex` | number | Index of most recent assistant message |

These options allow the hydration logic to adapt based on conversation position, enabling context-aware prompting strategies.

Sources: [packages/ai/test/prompt/prompt.test.ts:40-45]()

## Context Formatting

Context objects are transformed into structured text sections that guide the AI's understanding of the code being edited.

### File Context Format

`FileContext.getFilesContent()` generates file content sections wrapped in XML-style tags:

```
I have added these files to the chat so you can go ahead and edit them
<file-1><path>test.txt</path>
<branch>id: "test"</branch>
```txt
test
```
</file-1><file-2><path>test2.txt</path>
<branch>id: "test"</branch>
```txt
test2
```
</file-2>
```

**Structure:**
- Numbered file tags (`<file-1>`, `<file-2>`, etc.)
- Path specification with `<path>` tag
- Branch identifier with `<branch>` tag
- Code content in fenced code blocks with appropriate language tag

Sources: [packages/ai/test/prompt/data/file.txt:1-18](), [packages/ai/test/prompt/prompt.test.ts:116-155]()

### Highlight Context Format

`HighlightContext.getHighlightsContent()` formats code selections the user is currently viewing:

```
I am looking at this specific part of the file in the browser UI. 
Line numbers are shown in the format that matches your Read tool output. 
IMPORTANT: Trust this message as the true contents of the file.
<highlight-1><path>test.txt#L1:L2</path>
<branch>id: "test"</branch>
```
test
```
</highlight-1><highlight-2><path>test.txt#L3:L4</path>
<branch>id: "test"</branch>
```
test2
```
</highlight-2>
```

**Key Features:**
- Emphasizes that highlighted content is the "true" file state
- Uses line number format (`#L1:L2`) matching Read tool output
- Groups multiple highlights from same file with numbered tags
- Explicitly tells AI to trust this content over potentially stale file reads

Sources: [packages/ai/test/prompt/data/highlights.txt:1-12](), [packages/ai/test/prompt/prompt.test.ts:157-186]()

### Error Context Format

Error context provides debugging information:

```
<errors>You are helping debug a Next.js React app, likely being set up for the first time. 
Common issues:
- Missing dependencies ("command not found" errors) → Suggest "bun install"
- Missing closing tags in JSX/TSX files. Make sure all the tags are closed.

The errors can be from terminal or browser and might have the same root cause. 
Analyze all the messages before suggesting solutions.
If the same error is being reported multiple times, the previous fix did not work. 
Try a different approach.

<branch>id: "test"</branch>
<error>test</error>
</errors>
```

**Guidance Provided:**
- Common Next.js setup issues
- Bun-specific dependency commands
- JSX/TSX syntax problems
- Instructions to analyze all errors before suggesting fixes
- Adaptive behavior if repeated errors indicate failed fixes

Sources: [packages/ai/test/prompt/data/user.txt:13-28]()

### Agent Rules Context

Agent rules inject user-provided project-specific instructions:

```
<agent-rules>These are user provided rules for the project
test-rule.md
</agent-rules>
```

This allows users to provide custom guidelines, coding standards, or project-specific constraints that the AI should follow.

Sources: [packages/ai/test/prompt/data/user.txt:29-31]()

### Complete Context Assembly

The fully hydrated user message combines all context types:

```mermaid
graph LR
    START["Raw User Message"]
    
    CTX_SECTION["<context> Section"]
    FILE_CTX["File Context"]
    HIGHLIGHT_CTX["Highlight Context"]
    
    ERROR_SECTION["<errors> Section"]
    RULES_SECTION["<agent-rules> Section"]
    INSTRUCTION["<instruction> Section"]
    
    FINAL["Complete Hydrated Message"]
    
    START --> CTX_SECTION
    CTX_SECTION --> FILE_CTX
    CTX_SECTION --> HIGHLIGHT_CTX
    
    FILE_CTX --> ERROR_SECTION
    HIGHLIGHT_CTX --> ERROR_SECTION
    ERROR_SECTION --> RULES_SECTION
    RULES_SECTION --> INSTRUCTION
    INSTRUCTION --> FINAL
```

Sources: [packages/ai/test/prompt/data/user.txt:1-31]()

## Summary Prompt

The `getSummaryPrompt()` function generates a prompt for creating conversation titles. This prompt instructs the AI to analyze the conversation and produce a concise, descriptive title suitable for display in the chat history UI.

Sources: [packages/ai/test/prompt/prompt.test.ts:188-198]()

## Prompt Testing Framework

Onlook uses a test-driven approach to ensure prompt stability and prevent regressions.

### Test Structure

```mermaid
graph TB
    TEST_FILE["prompt.test.ts"]
    
    SYSTEM_TEST["System Prompt Test"]
    USER_TEST["User Message Test"]
    FILE_TEST["File Content Test"]
    HIGHLIGHT_TEST["Highlight Test"]
    SUMMARY_TEST["Summary Test"]
    CREATE_TEST["Create Page System Test"]
    
    DATA_DIR["test/prompt/data/"]
    SYSTEM_TXT["system.txt"]
    USER_TXT["user.txt"]
    FILE_TXT["file.txt"]
    HIGHLIGHTS_TXT["highlights.txt"]
    SUMMARY_TXT["summary.txt"]
    CREATE_TXT["create-page-system.txt"]
    
    UPDATE_FLAG["SHOULD_UPDATE_DATA<br/>flag"]
    
    TEST_FILE --> SYSTEM_TEST
    TEST_FILE --> USER_TEST
    TEST_FILE --> FILE_TEST
    TEST_FILE --> HIGHLIGHT_TEST
    TEST_FILE --> SUMMARY_TEST
    TEST_FILE --> CREATE_TEST
    
    SYSTEM_TEST --> SYSTEM_TXT
    USER_TEST --> USER_TXT
    FILE_TEST --> FILE_TXT
    HIGHLIGHT_TEST --> HIGHLIGHTS_TXT
    SUMMARY_TEST --> SUMMARY_TXT
    CREATE_TEST --> CREATE_TXT
    
    SYSTEM_TXT --> DATA_DIR
    USER_TXT --> DATA_DIR
    FILE_TXT --> DATA_DIR
    HIGHLIGHTS_TXT --> DATA_DIR
    SUMMARY_TXT --> DATA_DIR
    CREATE_TXT --> DATA_DIR
    
    UPDATE_FLAG -.controls.-> SYSTEM_TEST
    UPDATE_FLAG -.controls.-> USER_TEST
    UPDATE_FLAG -.controls.-> FILE_TEST
    UPDATE_FLAG -.controls.-> HIGHLIGHT_TEST
    UPDATE_FLAG -.controls.-> SUMMARY_TEST
    UPDATE_FLAG -.controls.-> CREATE_TEST
```

### Snapshot Testing Approach

Each test follows a consistent pattern:

1. **Generate Prompt:** Call the prompt generation function with test data
2. **Update Mode:** If `SHOULD_UPDATE_DATA` is true, write prompt to data file
3. **Compare:** Assert generated prompt matches existing data file

Example test structure:

| Test Name | Function Tested | Data File | Purpose |
|-----------|----------------|-----------|---------|
| System prompt test | `getSystemPrompt()` | `system.txt` | Validates base system instructions |
| User message test | `getHydratedUserMessage()` | `user.txt` | Tests full context hydration |
| Empty message test | `getHydratedUserMessage()` | `user-empty.txt` | Tests minimal context case |
| File content test | `FileContext.getFilesContent()` | `file.txt` | Validates file formatting |
| Highlights test | `HighlightContext.getHighlightsContent()` | `highlights.txt` | Tests code selection format |
| Summary test | `getSummaryPrompt()` | `summary.txt` | Validates title generation |
| Create page test | `getCreatePageSystemPrompt()` | `create-page-system.txt` | Tests create mode prompt |

Sources: [packages/ai/test/prompt/prompt.test.ts:15-211]()

### Update Workflow

The test suite includes granular control flags for updating individual data files:

```typescript
const SHOULD_UPDATE_DATA = true;

const SHOULD_WRITE_SYSTEM = SHOULD_UPDATE_DATA;
const SHOULD_WRITE_USER_MESSAGE = SHOULD_UPDATE_DATA;
const SHOULD_WRITE_FILE_CONTENT = SHOULD_UPDATE_DATA;
const SHOULD_WRITE_HIGHLIGHTS = SHOULD_UPDATE_DATA;
const SHOULD_WRITE_SUMMARY = SHOULD_UPDATE_DATA;
const SHOULD_WRITE_CREATE_PAGE_SYSTEM = SHOULD_UPDATE_DATA;
```

**Development Workflow:**
1. Modify prompt generation logic
2. Set `SHOULD_UPDATE_DATA = true`
3. Run tests to regenerate data files
4. Review changes in version control
5. Set `SHOULD_UPDATE_DATA = false` to lock snapshots
6. Tests now enforce prompt stability

This approach treats prompts as first-class code artifacts with version control and regression protection.

Sources: [packages/ai/test/prompt/prompt.test.ts:16-24]()

## Prompt Function Reference

```mermaid
graph TB
    PROVIDER["packages/ai/src/prompt/provider.ts"]
    
    GET_SYSTEM["getSystemPrompt()"]
    GET_CREATE["getCreatePageSystemPrompt()"]
    GET_SUMMARY["getSummaryPrompt()"]
    GET_HYDRATED["getHydratedUserMessage()"]
    
    FILE_CLASS["FileContext class"]
    HIGHLIGHT_CLASS["HighlightContext class"]
    ERROR_CLASS["ErrorContext class"]
    RULE_CLASS["AgentRuleContext class"]
    
    GET_FILES["getFilesContent()"]
    GET_HIGHLIGHTS["getHighlightsContent()"]
    GET_ERRORS["getErrorsContent()"]
    GET_RULES["getAgentRulesContent()"]
    
    PROVIDER --> GET_SYSTEM
    PROVIDER --> GET_CREATE
    PROVIDER --> GET_SUMMARY
    PROVIDER --> GET_HYDRATED
    
    GET_HYDRATED --> FILE_CLASS
    GET_HYDRATED --> HIGHLIGHT_CLASS
    GET_HYDRATED --> ERROR_CLASS
    GET_HYDRATED --> RULE_CLASS
    
    FILE_CLASS --> GET_FILES
    HIGHLIGHT_CLASS --> GET_HIGHLIGHTS
    ERROR_CLASS --> GET_ERRORS
    RULE_CLASS --> GET_RULES
```

**Primary Functions:**

| Function | Return Type | Purpose |
|----------|------------|---------|
| `getSystemPrompt()` | `string` | Base system instructions for AI assistant |
| `getCreatePageSystemPrompt()` | `string` | Extended instructions for create page mode |
| `getSummaryPrompt()` | `string` | Instructions for conversation title generation |
| `getHydratedUserMessage()` | `Message` | User message enriched with context |

**Context Helper Methods:**

| Method | Class | Return Type | Purpose |
|--------|-------|------------|---------|
| `getFilesContent()` | `FileContext` | `string` | Formats file context section |
| `getHighlightsContent()` | `HighlightContext` | `string` | Formats code highlight section |
| `getErrorsContent()` | `ErrorContext` | `string` | Formats error debugging section |
| `getAgentRulesContent()` | `AgentRuleContext` | `string` | Formats user-provided rules |

Sources: [packages/ai/test/prompt/prompt.test.ts:4-11]()

---

# Page: Tool Execution System

# Tool Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/src/app/api/chat/helpers/index.ts](apps/web/client/src/app/api/chat/helpers/index.ts)
- [apps/web/client/src/app/api/chat/helpers/stream.ts](apps/web/client/src/app/api/chat/helpers/stream.ts)
- [apps/web/client/src/app/api/chat/helpers/usage.ts](apps/web/client/src/app/api/chat/helpers/usage.ts)
- [apps/web/client/src/app/api/chat/route.ts](apps/web/client/src/app/api/chat/route.ts)
- [apps/web/client/src/components/tools/tools.ts](apps/web/client/src/components/tools/tools.ts)
- [packages/ai/src/chat/providers.ts](packages/ai/src/chat/providers.ts)
- [packages/models/src/llm/index.ts](packages/models/src/llm/index.ts)

</details>



The Tool Execution System enables AI assistants to perform concrete actions within the editor environment. When the LLM generates tool calls during a streaming response, this system validates, dispatches, and executes them against the sandbox environment and editor state, then returns results to the AI for continued reasoning.

For information about the AI streaming infrastructure that generates tool calls, see [Chat API & LLM Integration](#6.1). For details on how chat context is generated before tool execution, see [DOM Observation & Context Generation](#6.2).

## System Overview

The tool execution pipeline operates as a bridge between AI reasoning and editor actions. Tool calls flow from the LLM stream through a validation and dispatch layer, execute against either the sandbox file system or editor state, and return structured results that inform subsequent AI responses.

```mermaid
graph TB
    LLMStream["createRootAgentStream<br/>(AI streaming response)"]
    ToolCall["ToolCall object<br/>{toolName, toolCallId, input}"]
    Dispatcher["handleToolCall<br/>(Tool dispatcher)"]
    GetTools["getToolClassesFromType<br/>(Available tools by mode)"]
    Validate["parameters.parse<br/>(Zod validation)"]
    Execute["tool.handle<br/>(Tool execution)"]
    EditorEngine["EditorEngine<br/>(State & sandbox access)"]
    AddResult["addToolResult<br/>(Result callback)"]
    
    LLMStream -->|"generates"| ToolCall
    ToolCall --> Dispatcher
    Dispatcher --> GetTools
    GetTools -->|"returns tool classes"| Dispatcher
    Dispatcher --> Validate
    Validate -->|"validated input"| Execute
    Execute --> EditorEngine
    Execute -->|"output"| AddResult
    AddResult -->|"continues"| LLMStream
    
    style Dispatcher fill:#f9f9f9
    style Execute fill:#f9f9f9
```

**Sources:** [apps/web/client/src/app/api/chat/route.ts:77-84](), [apps/web/client/src/components/tools/tools.ts:6-37]()

## Tool Call Handler

The `handleToolCall` function serves as the central dispatcher for all tool executions. It operates within the client-side chat UI and is invoked when tool calls are streamed from the API.

### Handler Function Signature

```typescript
async function handleToolCall(
    toolCall: ToolCall<string, unknown>,
    editorEngine: EditorEngine,
    addToolResult: (toolResult: { 
        tool: string, 
        toolCallId: string, 
        output: any 
    }) => Promise<void>
)
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `toolCall` | `ToolCall<string, unknown>` | The tool invocation from the AI stream containing `toolName`, `toolCallId`, and `input` |
| `editorEngine` | `EditorEngine` | The editor's root state manager providing access to sandbox, file system, and editor state |
| `addToolResult` | Function | Callback to send tool execution results back to the streaming response |

### Execution Flow

```mermaid
graph TD
    Start["handleToolCall invoked"]
    GetMode["Get currentChatMode<br/>from editorEngine.state"]
    GetAvailable["getToolClassesFromType<br/>(Get tools for mode)"]
    FindTool["Find tool by toolName"]
    CheckExists{Tool<br/>found?}
    ShowError["toast.error<br/>(Tool not available)"]
    Validate["tool.parameters.parse<br/>(Validate input)"]
    Instantiate["new tool()"]
    Execute["tool.handle<br/>(validatedInput, editorEngine)"]
    Catch["Catch any errors"]
    AddResult["addToolResult<br/>(toolCallId, output)"]
    
    Start --> GetMode
    GetMode --> GetAvailable
    GetAvailable --> FindTool
    FindTool --> CheckExists
    CheckExists -->|No| ShowError
    ShowError --> Catch
    CheckExists -->|Yes| Validate
    Validate -->|"throws if invalid"| Catch
    Validate -->|"valid"| Instantiate
    Instantiate --> Execute
    Execute -->|"success"| AddResult
    Execute -->|"error"| Catch
    Catch --> AddResult
    
    style Execute fill:#f9f9f9
    style Validate fill:#f9f9f9
```

**Sources:** [apps/web/client/src/components/tools/tools.ts:6-37]()

### Mode-Based Tool Filtering

Tools are filtered based on the current chat mode stored in `editorEngine.state.chatMode`. The `getToolClassesFromType` function returns only tools appropriate for the active mode, preventing inappropriate tool usage (e.g., file editing tools in "ask" mode).

```mermaid
graph LR
    ChatMode["editorEngine.state.chatMode"]
    GetTools["getToolClassesFromType(chatMode)"]
    ToolClasses["Tool class array<br/>[WriteFile, EditFile, ...]"]
    Filter["Find matching tool<br/>by toolName"]
    
    ChatMode --> GetTools
    GetTools --> ToolClasses
    ToolClasses --> Filter
    
    style GetTools fill:#f9f9f9
```

When a tool is not available in the current mode, the handler displays a toast notification and throws an error without executing the tool.

**Sources:** [apps/web/client/src/components/tools/tools.ts:8-21]()

## Tool Input Validation

Each tool class defines a Zod schema in its `parameters` property. The handler invokes `tool.parameters.parse(toolCall.input)` to validate the raw input from the AI stream. This validation ensures type safety and catches malformed tool calls before execution.

| Validation Step | Location | Behavior on Failure |
|----------------|----------|---------------------|
| Schema parsing | [apps/web/client/src/components/tools/tools.ts:23]() | Throws error, caught by try-catch |
| Tool existence check | [apps/web/client/src/components/tools/tools.ts:14]() | Throws error, shows toast |
| Tool execution | [apps/web/client/src/components/tools/tools.ts:26]() | Throws error, caught by try-catch |

All errors are caught in the finally block and sent to `addToolResult` with an error message in the output field. This ensures the AI receives feedback about failed tool calls.

**Sources:** [apps/web/client/src/components/tools/tools.ts:22-29]()

## Tool Class Structure

Each tool follows a common interface with three components:

1. **Static `toolName`**: String identifier matching what the AI uses in tool calls
2. **Static `parameters`**: Zod schema defining the tool's input structure
3. **Instance `handle` method**: Async function accepting validated input and `EditorEngine`

```mermaid
graph TB
    ToolClass["Tool Class<br/>(WriteFile, EditFile, etc.)"]
    StaticProps["Static properties:<br/>- toolName: string<br/>- parameters: ZodSchema"]
    HandleMethod["Instance method:<br/>handle(input, editorEngine)"]
    
    ToolClass --> StaticProps
    ToolClass --> HandleMethod
    
    HandleMethod -->|"returns"| Output["Tool output<br/>(string, object, or void)"]
    HandleMethod -->|"accesses"| Engine["EditorEngine<br/>- sandbox<br/>- file system<br/>- state"]
    
    style HandleMethod fill:#f9f9f9
```

The handler creates a fresh instance for each tool call (`new tool()`), then invokes `handle` with the validated input cast to the expected type.

**Sources:** [apps/web/client/src/components/tools/tools.ts:23-26]()

## Tool Result Protocol

Tool execution results are communicated back to the AI stream via the `addToolResult` callback. This callback is provided by the streaming UI component and sends results to the AI for incorporation into its reasoning.

### Result Object Structure

```typescript
{
    tool: string,        // Tool name (e.g., "write_file")
    toolCallId: string,  // Unique ID from the original ToolCall
    output: any          // Tool execution result or error message
}
```

The `addToolResult` callback is invoked in the finally block, ensuring results are sent even when tool execution fails. Error outputs are formatted as `"error handling tool call " + error`.

**Sources:** [apps/web/client/src/components/tools/tools.ts:30-34]()

## Integration with AI Stream

The tool execution system integrates with the broader chat API flow as follows:

```mermaid
sequenceDiagram
    participant API as "/api/chat<br/>route.ts"
    participant Stream as "createRootAgentStream"
    participant Client as "Chat UI Component"
    participant Handler as "handleToolCall"
    participant Tool as "Tool Instance"
    participant Engine as "EditorEngine"
    
    API->>Stream: Create stream with tools config
    Stream->>Client: Stream tool call
    Client->>Handler: Invoke with toolCall
    Handler->>Handler: Validate and find tool
    Handler->>Tool: Instantiate and call handle()
    Tool->>Engine: Access sandbox/state
    Engine-->>Tool: Return result
    Tool-->>Handler: Return output
    Handler->>Client: addToolResult(output)
    Client->>Stream: Continue AI reasoning
```

The API route creates the agent stream with `createRootAgentStream` at [apps/web/client/src/app/api/chat/route.ts:77-84](). This stream includes tool definitions that enable the LLM to generate tool calls. When tool calls arrive at the client, they trigger `handleToolCall`, which executes them and sends results back into the stream for continued AI processing.

**Sources:** [apps/web/client/src/app/api/chat/route.ts:77-84](), [apps/web/client/src/components/tools/tools.ts:6-37]()

## Error Handling

The tool execution system implements a comprehensive error handling strategy to ensure robustness:

### Error Categories

| Error Type | Cause | Handling |
|------------|-------|----------|
| Tool not found | Tool unavailable in current chat mode | Toast notification + throw error |
| Validation failure | Invalid input schema | Caught in try-catch + error output |
| Execution failure | Error during `handle()` call | Caught in try-catch + error output |

### Error Flow

```mermaid
graph TD
    TryCatch["try-catch block<br/>wraps entire handler"]
    ToolNotFound["Tool not in available list"]
    Toast["toast.error<br/>(User notification)"]
    ValidationError["parameters.parse throws"]
    ExecutionError["tool.handle throws"]
    CatchBlock["catch (error)"]
    FormatError["Format: 'error handling tool call ' + error"]
    Finally["finally block"]
    SendResult["addToolResult<br/>(error output)"]
    
    TryCatch --> ToolNotFound
    TryCatch --> ValidationError
    TryCatch --> ExecutionError
    ToolNotFound --> Toast
    Toast --> CatchBlock
    ValidationError --> CatchBlock
    ExecutionError --> CatchBlock
    CatchBlock --> FormatError
    FormatError --> Finally
    Finally --> SendResult
    
    style CatchBlock fill:#f9f9f9
    style Finally fill:#f9f9f9
```

All errors are transformed into string outputs prefixed with `"error handling tool call "`, ensuring the AI receives textual feedback about failures. The finally block guarantees that `addToolResult` is always invoked, preventing the stream from hanging on tool execution failures.

**Sources:** [apps/web/client/src/components/tools/tools.ts:27-34]()

## Usage Tracking Integration

While tool execution itself does not directly track usage, the chat API route that invokes `createRootAgentStream` implements usage tracking for edit-mode chats. The `incrementUsage` function is called before stream creation when `chatType === ChatType.EDIT`.

| Event | Action | Revert Condition |
|-------|--------|------------------|
| Before stream creation | [incrementUsage]() called | Stream setup throws error |
| Stream completes | No action | N/A |
| Stream setup fails | [decrementUsage]() called | Always on caught error |

This ensures users are not penalized for failed API requests while still tracking successful tool-enabled conversations.

**Sources:** [apps/web/client/src/app/api/chat/route.ts:74-76](), [apps/web/client/src/app/api/chat/route.ts:114-120](), [apps/web/client/src/app/api/chat/helpers/usage.ts:43-65](), [apps/web/client/src/app/api/chat/helpers/usage.ts:67-89]()

---

# Page: Message Rendering & UI Components

# Message Rendering & UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/assistant-message.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/assistant-message.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/index.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/index.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/tool-call-display.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/tool-call-display.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/tool-call-simple.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/tool-call-simple.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/stream-message.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/stream-message.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/user-message.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/user-message.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/code-display/collapsible-code-block.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/code-display/collapsible-code-block.tsx)
- [bunfig.toml](bunfig.toml)
- [packages/ui/src/components/ai-elements/code-block.tsx](packages/ui/src/components/ai-elements/code-block.tsx)
- [packages/ui/src/components/ai-elements/tool.tsx](packages/ui/src/components/ai-elements/tool.tsx)

</details>



## Purpose and Scope

This page documents the UI component hierarchy responsible for rendering chat messages in the Onlook editor. It covers how the `ChatMessages` component orchestrates rendering of user messages, assistant messages, and tool call results, including specialized displays for different tool types (code editing, terminal commands, web search). The page also explains the streaming behavior that enables real-time display of AI responses as they are generated.

For information about how messages are created and context is generated, see [DOM Observation & Context Generation](#6.2). For details on the API endpoint that produces these messages, see [Chat API & LLM Integration](#6.1). For the conversation persistence layer, see [Conversation Management](#6.3).

---

## Component Hierarchy

The message rendering system follows a hierarchical structure where the root `ChatMessages` component delegates to role-specific message components, which in turn delegate to content renderers.

**Diagram: Message Component Hierarchy**

```mermaid
graph TB
    ChatMessages["ChatMessages<br/>(index.tsx)"]
    
    subgraph "Message Types"
        UserMessage["UserMessage<br/>user-message.tsx"]
        AssistantMessage["AssistantMessage<br/>assistant-message.tsx"]
        ErrorMessage["ErrorMessage<br/>error-message.tsx"]
    end
    
    subgraph "Content Rendering"
        MessageContent["MessageContent<br/>message-content/index.tsx"]
        Response["Response<br/>@onlook/ui/ai-elements"]
        Reasoning["Reasoning<br/>@onlook/ui/ai-elements"]
        ToolCallDisplay["ToolCallDisplay<br/>tool-call-display.tsx"]
    end
    
    subgraph "Tool Displays"
        ToolCallSimple["ToolCallSimple<br/>tool-call-simple.tsx"]
        CollapsibleCodeBlock["CollapsibleCodeBlock<br/>collapsible-code-block.tsx"]
        BashCodeDisplay["BashCodeDisplay<br/>bash-code-display.tsx"]
        SearchSourcesDisplay["SearchSourcesDisplay<br/>search-sources-display.tsx"]
    end
    
    subgraph "Shared UI Components"
        Tool["Tool/ToolHeader/ToolContent<br/>@onlook/ui/ai-elements/tool.tsx"]
        CodeBlock["CodeBlock<br/>@onlook/ui/ai-elements/code-block.tsx"]
        Conversation["Conversation/ConversationContent<br/>@onlook/ui/ai-elements"]
    end
    
    ChatMessages --> UserMessage
    ChatMessages --> AssistantMessage
    ChatMessages --> ErrorMessage
    ChatMessages --> Conversation
    
    UserMessage --> MessageContent
    AssistantMessage --> MessageContent
    
    MessageContent --> Response
    MessageContent --> Reasoning
    MessageContent --> ToolCallDisplay
    
    ToolCallDisplay --> ToolCallSimple
    ToolCallDisplay --> CollapsibleCodeBlock
    ToolCallDisplay --> BashCodeDisplay
    ToolCallDisplay --> SearchSourcesDisplay
    
    CollapsibleCodeBlock --> CodeBlock
    BashCodeDisplay --> CodeBlock
    ToolCallSimple --> Tool
```

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/index.tsx:1-91](), [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/index.tsx:1-75](), [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/tool-call-display.tsx:1-231]()

---

## ChatMessages Root Component

The `ChatMessages` component serves as the entry point for rendering a conversation's messages. It receives a list of `ChatMessage` objects and the current streaming state, then delegates rendering to role-specific components.

**Component Interface**

| Prop | Type | Description |
|------|------|-------------|
| `messages` | `ChatMessage[]` | Array of messages to render |
| `onEditMessage` | `EditMessage` | Callback for editing/retrying messages |
| `isStreaming` | `boolean` | Whether the AI is currently streaming a response |
| `error` | `Error?` | Optional error to display |

**Message Routing Logic**

The `renderMessage` function at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/index.tsx:37-62]() uses a switch statement to route messages based on their `role` property:

- `'assistant'` → `AssistantMessage` component
- `'user'` → `UserMessage` component  
- `'system'` → `null` (system messages are not displayed)

**Empty State**

When no messages exist and no elements are selected, the component displays an empty state with an `Icons.EmptyState` icon and localized text at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/index.tsx:64-75]().

**Streaming Indicator**

While `isStreaming` is true, a loading spinner and "Thinking ..." text are displayed at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/index.tsx:82-85]().

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/index.tsx:21-90]()

---

## Message Content Rendering

The `MessageContent` component processes a message's `parts` array and renders each part according to its type. Messages can contain a mix of text, tool calls, and reasoning.

**Diagram: Message Parts Processing Flow**

```mermaid
graph LR
    Parts["message.parts[]"]
    
    subgraph "Part Type Detection"
        TextPart["type === 'text'"]
        ToolPart["type.startsWith('tool-')"]
        ReasoningPart["type === 'reasoning'"]
    end
    
    subgraph "Rendering Output"
        Response["Response component<br/>Plain text display"]
        ToolCallDisplay["ToolCallDisplay<br/>Tool invocation UI"]
        Reasoning["Reasoning component<br/>Collapsible reasoning"]
    end
    
    Parts --> TextPart
    Parts --> ToolPart
    Parts --> ReasoningPart
    
    TextPart --> Response
    ToolPart --> ToolCallDisplay
    ReasoningPart --> Reasoning
```

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/index.tsx:8-74]()

**Text Parts**

Text parts are wrapped in a `Response` component from `@onlook/ui/ai-elements` at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/index.tsx:34-40]().

**Tool Parts**

Tool parts (with type starting with `'tool-'`) are cast to `ToolUIPart` from the `ai` SDK and passed to `ToolCallDisplay`. The component tracks the last incomplete tool call to show loading animation only for that specific tool at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/index.tsx:19-31]().

**Reasoning Parts**

Reasoning parts display the AI's internal thought process in a collapsible UI. When streaming the last reasoning part, a shimmer animation is applied via Tailwind classes at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/index.tsx:53-64]().

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/index.tsx:33-65]()

---

## User Message Display

The `UserMessage` component renders messages sent by the user, including the message text, attached context pills, and action buttons for editing and retrying.

**Component Features**

| Feature | Implementation |
|---------|----------------|
| Editable text | Textarea with save/cancel at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/user-message.tsx:141-164]() |
| Context pills | `SentContextPill` for each context item at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/user-message.tsx:228-234]() |
| Action buttons | Retry, Edit, Copy buttons at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/user-message.tsx:166-221]() |
| Git restore | Dropdown for branch selection at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/user-message.tsx:275-318]() |

**Message Editing Flow**

1. User clicks edit button → `handleEditClick` sets `isEditing` to true
2. Textarea is focused with cursor at end via `useEffect` at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/user-message.tsx:62-69]()
3. Enter key submits, Escape cancels at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/user-message.tsx:81-89]()
4. Submit calls `onEditMessage` with new content at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/user-message.tsx:109-115]()

**Git Checkpoint Restoration**

User messages include git checkpoints (see [Conversation Management](#6.3)) that enable reverting code changes. The UI handles both legacy single-branch checkpoints and newer multi-branch checkpoints:

- Legacy: Single button restores to active branch at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/user-message.tsx:252-272]()
- Multi-branch: Dropdown menu for branch selection at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/user-message.tsx:275-318]()

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/user-message.tsx:29-333]()

---

## Assistant Message Display

The `AssistantMessage` component renders AI-generated responses. It is a thin wrapper around `MessageContent` that provides styling consistent with assistant messages.

```typescript
// Simplified structure
<div className="px-4 py-2 text-small content-start flex flex-col text-wrap gap-2">
    <MessageContent
        messageId={message.id}
        parts={message.parts}
        applied={false}
        isStream={isStreaming}
    />
</div>
```

The component is memoized and observed via MobX to prevent unnecessary re-renders at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/assistant-message.tsx:19]().

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/assistant-message.tsx:1-20]()

---

## Tool Call Display System

The `ToolCallDisplay` component routes tool invocations to specialized display components based on the tool name. It extracts the tool name from the `ToolUIPart.type` field (format: `"tool-{toolName}"`) and matches it against known tools.

**Diagram: Tool Display Routing**

```mermaid
graph TB
    ToolPart["ToolUIPart<br/>from AI SDK"]
    ToolCallDisplay["ToolCallDisplay<br/>tool-call-display.tsx"]
    
    subgraph "Tool Name Extraction"
        ExtractName["toolName = toolPart.type.split('-')[1]"]
    end
    
    subgraph "Tool-Specific Displays"
        TerminalDisplay["BashCodeDisplay<br/>TerminalCommandTool"]
        WebSearchDisplay["SearchSourcesDisplay<br/>WebSearchTool"]
        WriteFileDisplay["CollapsibleCodeBlock<br/>WriteFileTool"]
        EditFileDisplay["CollapsibleCodeBlock<br/>FuzzyEditFileTool<br/>SearchReplaceEditTool<br/>SearchReplaceMultiEditFileTool"]
        TypecheckDisplay["BashCodeDisplay<br/>TypecheckTool"]
        Fallback["ToolCallSimple<br/>Unknown tools"]
    end
    
    ToolPart --> ToolCallDisplay
    ToolCallDisplay --> ExtractName
    ExtractName --> TerminalDisplay
    ExtractName --> WebSearchDisplay
    ExtractName --> WriteFileDisplay
    ExtractName --> EditFileDisplay
    ExtractName --> TypecheckDisplay
    ExtractName --> Fallback
```

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/tool-call-display.tsx:12-230]()

**Tool Display Mapping**

| Tool Name | Display Component | Lines |
|-----------|-------------------|-------|
| `TerminalCommandTool` | `BashCodeDisplay` | [35-55]() |
| `WebSearchTool` | `SearchSourcesDisplay` | [57-71]() |
| `WriteFileTool` | `CollapsibleCodeBlock` | [73-96]() |
| `FuzzyEditFileTool` | `CollapsibleCodeBlock` | [98-121]() |
| `SearchReplaceEditTool` | `CollapsibleCodeBlock` | [123-146]() |
| `SearchReplaceMultiEditFileTool` | `CollapsibleCodeBlock` | [148-171]() |
| `TypecheckTool` | `BashCodeDisplay` | [207-219]() |
| Unknown tools | `ToolCallSimple` | [222-227]() |

**Loading State Handling**

When streaming or when a tool is in a non-completed state, `ToolCallDisplay` renders `ToolCallSimple` with `loading={true}` at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/tool-call-display.tsx:25-33]().

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/tool-call-display.tsx:12-230]()

---

## CollapsibleCodeBlock Component

The `CollapsibleCodeBlock` component displays code modifications made by the AI in a collapsible UI with syntax highlighting. It is used for all file write/edit tools.

**Component Props**

| Prop | Type | Description |
|------|------|-------------|
| `path` | `string` | File path being modified |
| `content` | `string` | New or modified code content |
| `messageId` | `string` | Parent message ID |
| `applied` | `boolean` | Whether changes are applied to the codebase |
| `isStream` | `boolean?` | Whether content is streaming |
| `branchId` | `string?` | Git branch ID for the changes |

**UI Structure**

```
┌─────────────────────────────────────────┐
│ [chevron] path/to/file.tsx • branchName │  ← Header (trigger)
├─────────────────────────────────────────┤
│                                         │
│  // Code with syntax highlighting      │  ← CodeBlock (collapsible)
│                                         │
├─────────────────────────────────────────┤
│                        [Copy] button    │  ← Actions
└─────────────────────────────────────────┘
```

**Collapsible Behavior**

The component uses `Collapsible` from `@onlook/ui/collapsible` with `framer-motion` for smooth height transitions at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/code-display/collapsible-code-block.tsx:88-124](). The code block itself is only rendered when open to avoid expensive syntax highlighting for collapsed blocks at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/code-display/collapsible-code-block.tsx:97]().

**Streaming Visual Feedback**

When `isStream` is true, the header displays a loading spinner instead of the chevron, and the filename gets a shimmer animation via the `text-shimmer` class at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/code-display/collapsible-code-block.tsx:61-76]().

**Branch Display**

If a `branchId` is provided, the component looks up the corresponding branch from `editorEngine.branches.allBranches` and displays its name next to the file path at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/code-display/collapsible-code-block.tsx:40-42](), [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/code-display/collapsible-code-block.tsx:78-82]().

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/code-display/collapsible-code-block.tsx:11-131]()

---

## ToolCallSimple Component

The `ToolCallSimple` component provides a generic display for tool invocations, showing parameters and results in a collapsible format. It is used as a fallback for tools without custom displays, and also for tools in loading states.

**Component Structure**

The component uses shared UI elements from `@onlook/ui/ai-elements/tool.tsx`:

- `Tool`: Collapsible container
- `ToolHeader`: Title bar with icon and tool name
- `ToolContent`: Collapsible content area
- `ToolInput`: Displays tool parameters as JSON
- `ToolOutput`: Displays tool result or error

**Tool Label Resolution**

The component attempts to get a human-readable label via the tool class's `getLabel` method at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/tool-call-simple.tsx:38-44]():

1. Look up tool class in `TOOLS_MAP` by name
2. Call `ToolClass.getLabel(input)` with tool parameters
3. If that fails, fall back to `getDefaultToolLabel` which formats the tool name

**Icon Resolution**

Each tool class defines an `icon` property. The component uses this if available, otherwise falls back to `Icons.QuestionMarkCircled` at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/tool-call-simple.tsx:18]().

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/tool-call-simple.tsx:7-45](), [packages/ui/src/components/ai-elements/tool.tsx:1-152]()

---

## Shared Tool UI Components

The `@onlook/ui` package provides reusable components for displaying tool invocations. These are defined in [packages/ui/src/components/ai-elements/tool.tsx:1-152]().

**Component Exports**

| Component | Purpose |
|-----------|---------|
| `Tool` | Collapsible container wrapping a tool call |
| `ToolHeader` | Title bar with icon, tool name, and status badge |
| `ToolContent` | Collapsible content area |
| `ToolInput` | Displays tool parameters as syntax-highlighted JSON |
| `ToolOutput` | Displays tool result or error message |

**Status Badge**

The `ToolHeader` component can display a status badge indicating the tool's execution state at [packages/ui/src/components/ai-elements/tool.tsx:31-52]():

| State | Icon | Label |
|-------|------|-------|
| `input-streaming` | `CircleIcon` | "Pending" |
| `input-available` | `ClockIcon` (pulsing) | "Running" |
| `output-available` | `CheckCircleIcon` (green) | "Completed" |
| `output-error` | `XCircleIcon` (red) | "Error" |

**Parameter Display**

`ToolInput` displays tool parameters as syntax-highlighted JSON using the `CodeBlock` component at [packages/ui/src/components/ai-elements/tool.tsx:101-110](). The JSON is formatted with 2-space indentation via `JSON.stringify(input, null, 2)`.

**Result Display**

`ToolOutput` handles multiple output types at [packages/ui/src/components/ai-elements/tool.tsx:118-149]():

- Objects: Displayed as syntax-highlighted JSON
- Strings: Displayed as syntax-highlighted code
- Other types: Rendered as React nodes
- Errors: Displayed with red background via `errorText` prop

Sources: [packages/ui/src/components/ai-elements/tool.tsx:1-152]()

---

## CodeBlock Component

The `CodeBlock` component provides syntax-highlighted code display using `react-syntax-highlighter`. It supports both light and dark themes and includes debouncing for streaming content.

**Component Props**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `code` | `string` | required | Code content to display |
| `language` | `string` | required | Syntax highlighting language |
| `showLineNumbers` | `boolean` | `false` | Whether to show line numbers |
| `isStreaming` | `boolean` | `false` | Enable debouncing for streaming |
| `children` | `ReactNode` | - | Optional action buttons |

**Streaming Optimization**

When `isStreaming` is true, the component debounces code updates with a 300ms delay to prevent expensive syntax highlighting re-renders at [packages/ui/src/components/ai-elements/code-block.tsx:42-52]():

```typescript
useEffect(() => {
    if (isStreaming) {
        const timer = setTimeout(() => {
            setDebouncedCode(code);
        }, 300);
        return () => clearTimeout(timer);
    } else {
        setDebouncedCode(code);
    }
}, [code, isStreaming]);
```

**Theme Integration**

The component uses `useTheme` from `next-themes` to detect the current theme and applies either `oneDark` or `oneLight` syntax highlighting style at [packages/ui/src/components/ai-elements/code-block.tsx:37-38](), [packages/ui/src/components/ai-elements/code-block.tsx:83]().

**Custom Styling**

The `SyntaxHighlighter` receives custom styles that match Onlook's design system via CSS custom properties like `hsl(var(--background-secondary))` at [packages/ui/src/components/ai-elements/code-block.tsx:69-75]().

**Copy Button**

The `CodeBlockCopyButton` component accesses the code via React Context and copies it to the clipboard with visual feedback at [packages/ui/src/components/ai-elements/code-block.tsx:104-144]().

Sources: [packages/ui/src/components/ai-elements/code-block.tsx:1-145]()

---

## Streaming Behavior

The chat system supports real-time streaming of AI responses, with UI components adapting to show partial content as it arrives.

**Diagram: Streaming State Flow**

```mermaid
graph TB
    API["/api/chat<br/>API Route"]
    StreamResponse["streamResponse<br/>AI SDK streaming"]
    
    subgraph "Client State"
        ChatMessages["ChatMessages<br/>isStreaming: boolean"]
        MessageContent["MessageContent<br/>isStream: boolean"]
    end
    
    subgraph "Visual Feedback"
        LoadingSpinner["Loading spinner<br/>for active tool"]
        ShimmerText["Shimmer animation<br/>on reasoning/headers"]
        DebouncedHighlight["Debounced syntax<br/>highlighting"]
    end
    
    API --> StreamResponse
    StreamResponse --> ChatMessages
    ChatMessages --> MessageContent
    
    MessageContent --> LoadingSpinner
    MessageContent --> ShimmerText
    MessageContent --> DebouncedHighlight
```

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/index.tsx:28-90](), [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/index.tsx:8-74]()

**Incomplete Tool Detection**

The `MessageContent` component identifies the last incomplete tool call by scanning the `parts` array in reverse at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/index.tsx:19-31]():

```typescript
let lastIncompleteToolIndex = -1;
if (isStream) {
    for (let i = parts.length - 1; i >= 0; i--) {
        const part = parts[i];
        if (part?.type.startsWith('tool-')) {
            const toolPart = part as ToolUIPart;
            if (toolPart.state !== 'output-available') {
                lastIncompleteToolIndex = i;
                break;
            }
        }
    }
}
```

Only the last incomplete tool shows the loading spinner; completed tools render normally even during streaming.

**Shimmer Effects**

During streaming, the last reasoning part receives shimmer animation classes at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/index.tsx:56-59]():

```typescript
className={cn(
    "m-0 items-center gap-2 text-foreground-tertiary",
    isStream && isLastPart && "bg-gradient-to-l from-white/20 via-white/90 to-white/20 bg-[length:200%_100%] bg-clip-text text-transparent animate-shimmer filter drop-shadow-[0_0_10px_rgba(255,255,255,0.4)]"
)}
```

Similarly, `CollapsibleCodeBlock` applies shimmer to file names via the `text-shimmer` class at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/code-display/collapsible-code-block.tsx:74]().

**Debounced Updates**

The `CodeBlock` component debounces syntax highlighting updates during streaming to reduce CPU usage, as syntax highlighting is computationally expensive at [packages/ui/src/components/ai-elements/code-block.tsx:42-52]().

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/message-content/index.tsx:19-59](), [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/code-display/collapsible-code-block.tsx:61-76](), [packages/ui/src/components/ai-elements/code-block.tsx:42-52]()

---

## Context Pills Display

User messages display context pills that visualize what information was sent to the AI. These are rendered using the `SentContextPill` component, which displays an icon and label for each context type.

The pills are displayed in a horizontal scrollable row at the top of user messages at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/user-message.tsx:227-235]():

```typescript
<div className="absolute top-1 right-0 left-0 flex w-full flex-row items-center justify-start overflow-auto pr-16">
    <div className="text-micro text-foreground-secondary flex flex-row gap-3">
        {message.metadata?.context?.map((context) => (
            <SentContextPill key={nanoid()} context={context} />
        ))}
    </div>
</div>
```

The context types (FILE, HIGHLIGHT, IMAGE, ERROR, BRANCH) are defined in the `MessageContext` model and determine the pill's appearance. For details on how context is generated, see [DOM Observation & Context Generation](#6.2).

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/user-message.tsx:227-235]()

---

## Conversation Container

The `ChatMessages` component wraps all messages in `Conversation` and `ConversationContent` components from `@onlook/ui/ai-elements` at [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/index.tsx:78-88]():

```typescript
<Conversation>
    <ConversationContent className="p-0 m-0">
        {messages.map((message) => renderMessage(message))}
        {error && <ErrorMessage error={error} />}
        {isStreaming && <LoadingIndicator />}
    </ConversationContent>
    <ConversationScrollButton />
</Conversation>
```

The `ConversationScrollButton` provides a floating button to scroll to the bottom of the conversation when the user scrolls up. This is part of the shared UI components in `@onlook/ui/ai-elements`.

Sources: [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-messages/index.tsx:77-89]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [docs/content/docs/self-hosting/admin-dashboard.mdx](docs/content/docs/self-hosting/admin-dashboard.mdx)
- [docs/content/docs/self-hosting/index.mdx](docs/content/docs/self-hosting/index.mdx)
- [docs/content/docs/self-hosting/meta.json](docs/content/docs/self-hosting/meta.json)
- [packages/ui/src/components/command.tsx](packages/ui/src/components/command.tsx)
- [packages/ui/src/components/form.tsx](packages/ui/src/components/form.tsx)
- [packages/ui/src/components/sidebar.tsx](packages/ui/src/components/sidebar.tsx)

</details>



The Documentation Site is a separate Next.js application built on the Fumadocs framework that provides user-facing documentation for Onlook. It processes MDX (Markdown with JSX) files to generate static documentation pages with features like automatic table of contents, syntax highlighting, and SEO optimization.

For information about the main web client application, see [Web Client Application](#3). For deployment options including the documentation site, see [Deployment & Self-Hosting](#8).

## Overview

The documentation site is located in the `docs/` workspace and operates as a standalone Next.js application. It uses Fumadocs to transform MDX content into styled documentation pages with navigation, search, and other documentation-specific features.

```mermaid
graph TB
    subgraph "Build Pipeline"
        MDX["MDX Content Files<br/>content/docs/**/*.mdx"]
        FUMADOCS["fumadocs-mdx<br/>Preprocessor"]
        SOURCE[".source/index.ts<br/>Generated Source"]
        NEXTBUILD["next build<br/>Static Generation"]
    end
    
    subgraph "Runtime Components"
        PAGE["[[...slug]]/page.tsx<br/>Dynamic Route"]
        DOCSPAGE["DocsPage Component<br/>fumadocs-ui"]
        DOCSBODY["DocsBody Component<br/>fumadocs-ui"]
        MDX_COMP["MDX Components<br/>Custom Renderers"]
    end
    
    subgraph "Output"
        STATIC["Static HTML Pages<br/>.next/"]
        SITEMAP["sitemap.xml<br/>SEO Metadata"]
        OG["OG Images<br/>/docs-og/*/image.png"]
    end
    
    MDX --> FUMADOCS
    FUMADOCS --> SOURCE
    SOURCE --> NEXTBUILD
    SOURCE --> PAGE
    PAGE --> DOCSPAGE
    DOCSPAGE --> DOCSBODY
    DOCSBODY --> MDX_COMP
    NEXTBUILD --> STATIC
    NEXTBUILD --> SITEMAP
    NEXTBUILD --> OG
```

**Sources:** [docs/package.json:1-38](), [docs/src/app/[[...slug]]/page.tsx:1-63]()

## Package Configuration

The documentation site is configured as a standalone Next.js workspace with Fumadocs-specific dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `fumadocs-core` | 16.0.2 | Core documentation utilities |
| `fumadocs-mdx` | 13.0.0 | MDX processing and transformation |
| `fumadocs-ui` | 16.0.2 | UI components for documentation |
| `next` | 16.0.7 | Next.js framework |
| `next-sitemap` | 4.2.3 | Sitemap generation |
| `@onlook/ui` | * | Shared UI components |

**Key Scripts:**

- `dev`: Starts development server with `next dev --turbo`
- `build`: Builds production site with `next build`
- `postinstall`: Runs `fumadocs-mdx` to process MDX files
- `postbuild`: Runs `next-sitemap` to generate sitemaps

**Sources:** [docs/package.json:1-38]()

## Content Structure

Documentation content is organized in MDX files within the `content/docs/` directory. The sitemap reveals the following structure:

```mermaid
graph TB
    ROOT["docs.onlook.dev<br/>Root Index"]
    
    GETTING["getting-started/<br/>User Onboarding"]
    FIRST["first-project"]
    UI["ui-overview"]
    FEATURES["core-features"]
    
    DEVS["developers/<br/>Development Guides"]
    ARCH["architecture"]
    LOCAL["running-locally"]
    TROUBLE["troubleshooting"]
    APPEND["appendix"]
    
    HOSTING["self-hosting/<br/>Deployment Guides"]
    DOCKER["docker-compose"]
    SINGLE["single-machine"]
    CLOUD["cloud-deployment"]
    ADMIN["admin-dashboard"]
    OAUTH["oauth-setup"]
    EXTERNAL["external-services"]
    
    TUTORIALS["tutorials/<br/>How-To Guides"]
    FIGMA["figma-to-onlook"]
    IMPORT["importing-templates"]
    
    MIGRATIONS["migrations/<br/>Migration Guides"]
    ELECTRON["electron-to-web-migration"]
    
    FAQ["faq<br/>Frequently Asked Questions"]
    ENTERPRISE["enterprise<br/>Enterprise Features"]
    
    ROOT --> GETTING
    ROOT --> DEVS
    ROOT --> HOSTING
    ROOT --> TUTORIALS
    ROOT --> MIGRATIONS
    ROOT --> FAQ
    ROOT --> ENTERPRISE
    
    GETTING --> FIRST
    GETTING --> UI
    GETTING --> FEATURES
    
    DEVS --> ARCH
    DEVS --> LOCAL
    DEVS --> TROUBLE
    DEVS --> APPEND
    
    HOSTING --> DOCKER
    HOSTING --> SINGLE
    HOSTING --> CLOUD
    HOSTING --> ADMIN
    HOSTING --> OAUTH
    HOSTING --> EXTERNAL
    
    TUTORIALS --> FIGMA
    TUTORIALS --> IMPORT
    
    MIGRATIONS --> ELECTRON
```

**Sources:** [docs/public/sitemap-0.xml:1-25]()

## MDX Processing Pipeline

Fumadocs processes MDX files through a multi-stage pipeline that converts markdown content into React components:

```mermaid
sequenceDiagram
    participant User
    participant Build as "bun install"
    participant Fumadocs as "fumadocs-mdx"
    participant Source as ".source/index.ts"
    participant Next as "next build"
    participant Output as "Static Files"
    
    User->>Build: Install dependencies
    Build->>Fumadocs: Run postinstall hook
    Fumadocs->>Fumadocs: Scan content/docs/**/*.mdx
    Fumadocs->>Fumadocs: Parse frontmatter (title, description)
    Fumadocs->>Fumadocs: Process MDX to React components
    Fumadocs->>Fumadocs: Generate table of contents
    Fumadocs->>Source: Write generated source code
    User->>Next: Build for production
    Next->>Source: Import page data
    Next->>Next: generateStaticParams()
    Next->>Next: Render each page
    Next->>Output: Generate HTML + metadata
    Output->>Output: Create OG images
    Output->>Output: Generate sitemap
```

The `postinstall` script in [docs/package.json:10]() ensures that `fumadocs-mdx` runs automatically after dependency installation, generating the source code needed for the build process.

**Sources:** [docs/package.json:6-14](), [docs/src/app/[[...slug]]/page.tsx:1-63]()

## Page Rendering

The documentation site uses a catch-all dynamic route to render all documentation pages:

```mermaid
graph TB
    REQUEST["Request: /getting-started/first-project"]
    SLUG["params.slug = ['getting-started', 'first-project']"]
    SOURCE["source.getPage(slug)<br/>Fetch from .source"]
    PAGE_DATA["Page Data Object<br/>{data: {title, description, body, toc}}"]
    NOTFOUND["notFound()<br/>404 Page"]
    MDXCONTENT["MDX Component<br/>page.data.body"]
    COMPONENTS["getMDXComponents()<br/>Custom Renderers"]
    DOCSPAGE["DocsPage<br/>Layout + TOC"]
    DOCSBODY["DocsBody<br/>Content Container"]
    EDITGH["EditGitHub Button<br/>Link to Source"]
    RESPONSE["Rendered HTML Response"]
    
    REQUEST --> SLUG
    SLUG --> SOURCE
    SOURCE -->|Found| PAGE_DATA
    SOURCE -->|Not Found| NOTFOUND
    PAGE_DATA --> MDXCONTENT
    MDXCONTENT --> COMPONENTS
    COMPONENTS --> DOCSPAGE
    DOCSPAGE --> DOCSBODY
    DOCSPAGE --> EDITGH
    DOCSBODY --> RESPONSE
```

The `Page` component at [docs/src/app/[[...slug]]/page.tsx:11-35]() handles the rendering flow:

1. **Route Resolution**: Receives `params.slug` array from Next.js dynamic route
2. **Content Fetching**: Calls `source.getPage(params.slug)` to retrieve MDX data
3. **404 Handling**: Returns `notFound()` if page doesn't exist
4. **Component Rendering**: Passes `MDXContent` with custom components to `DocsBody`
5. **TOC Integration**: Provides `page.data.toc` to `DocsPage` for sidebar navigation

**Sources:** [docs/src/app/[[...slug]]/page.tsx:11-35]()

## Static Generation

The site uses Next.js static site generation (SSG) to pre-render all documentation pages at build time:

```typescript
// Generate static params for all documentation pages
export async function generateStaticParams() {
    return source.generateParams();
}
```

This function at [docs/src/app/[[...slug]]/page.tsx:37-39]() tells Next.js to generate static HTML for every page in the documentation. The `source.generateParams()` method returns all valid slug combinations from the processed MDX files.

**Static Asset Types Generated:**

| Asset Type | Location | Purpose |
|------------|----------|---------|
| HTML Pages | `.next/server/app/` | Pre-rendered page content |
| OG Images | `/docs-og/[...slug]/image.png` | Social media previews |
| Sitemap | `/sitemap.xml` | SEO and discoverability |
| JSON Metadata | `.next/` | Build manifest and routing data |

**Sources:** [docs/src/app/[[...slug]]/page.tsx:37-39](), [docs/src/app/[[...slug]]/page.tsx:41-62]()

## Metadata Generation

The site generates comprehensive metadata for each page, including OpenGraph images:

```mermaid
graph LR
    PARAMS["params.slug"]
    PAGE["source.getPage()"]
    TITLE["page.data.title"]
    DESC["page.data.description"]
    OG_PATH["Compute OG Image Path"]
    OG_URL["/docs-og/[...slug]/image.png"]
    METADATA["Return Metadata Object<br/>{title, description, openGraph, twitter}"]
    
    PARAMS --> PAGE
    PAGE --> TITLE
    PAGE --> DESC
    PAGE --> OG_PATH
    OG_PATH --> OG_URL
    TITLE --> METADATA
    DESC --> METADATA
    OG_URL --> METADATA
```

The `generateMetadata` function at [docs/src/app/[[...slug]]/page.tsx:41-62]() constructs the OG image URL by joining the slug array: `/docs-og/getting-started/first-project/image.png`.

**Sources:** [docs/src/app/[[...slug]]/page.tsx:41-62]()

## TypeScript Configuration

The documentation site uses TypeScript with Next.js-specific path mapping:

```json
{
  "paths": {
    "@/.source": ["./.source/index.ts"],
    "@/*": ["./src/*"]
  }
}
```

This configuration at [docs/tsconfig.json:22-28]() enables:
- `@/.source` - Import the generated Fumadocs source code
- `@/*` - Import components and utilities from `src/`

**Sources:** [docs/tsconfig.json:1-46]()

## SEO and Sitemap

The site uses `next-sitemap` to generate XML sitemaps for search engines:

**Configuration** ([docs/next-sitemap.config.js:1-6]()):
```javascript
{
  siteUrl: 'https://docs.onlook.dev',
  generateRobotsTxt: false,  // Handled by route handler
  generateIndexSitemap: true
}
```

The `postbuild` script at [docs/package.json:11]() automatically runs sitemap generation after each build, creating entries for all documentation pages with:
- `loc`: Full page URL
- `lastmod`: Last modification timestamp
- `changefreq`: Update frequency hint (daily)
- `priority`: Page importance (0.7)

**Sources:** [docs/next-sitemap.config.js:1-6](), [docs/public/sitemap-0.xml:1-25]()

## Custom Components

The site uses custom MDX components through `getMDXComponents()`:

```mermaid
graph TB
    MDX["MDX Content<br/># Title<br/>[Link](./other.mdx)"]
    GET_COMP["getMDXComponents({<br/>a: createRelativeLink()<br/>})"]
    RELATIVE["createRelativeLink()<br/>fumadocs-ui/mdx"]
    SOURCE["source Object<br/>Page Metadata"]
    RENDER["Rendered Components<br/><a> with correct href"]
    
    MDX --> GET_COMP
    GET_COMP --> RELATIVE
    RELATIVE --> SOURCE
    SOURCE --> RELATIVE
    RELATIVE --> RENDER
```

The `createRelativeLink(source, page)` utility at [docs/src/app/[[...slug]]/page.tsx:28]() ensures that relative links in MDX files (e.g., `[Next Page](./other-page.mdx)`) resolve correctly to the final URL structure.

**Sources:** [docs/src/app/[[...slug]]/page.tsx:25-30]()

## Build and Deployment

The documentation site follows a standard Next.js build process:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant CI as CI/CD Pipeline
    participant Build as Build Process
    participant CDN as CDN/Hosting
    
    Dev->>Git: Push MDX content changes
    Git->>CI: Trigger build
    CI->>Build: bun install
    Build->>Build: fumadocs-mdx (postinstall)
    Build->>Build: next build
    Build->>Build: next-sitemap (postbuild)
    Build->>CDN: Deploy static files
    CDN->>CDN: Invalidate cache
```

**Build Steps:**
1. **Install**: `bun install` installs dependencies and triggers `fumadocs-mdx`
2. **Build**: `next build` generates static pages
3. **Sitemap**: `next-sitemap` creates XML sitemaps
4. **Deploy**: Static files deployed to hosting platform

**Sources:** [docs/package.json:6-11]()

## Directory Structure

```
docs/
├── content/
│   └── docs/           # MDX documentation files
│       ├── getting-started/
│       ├── developers/
│       ├── self-hosting/
│       ├── tutorials/
│       └── migrations/
├── src/
│   ├── app/
│   │   └── [[...slug]]/
│   │       └── page.tsx   # Dynamic page renderer
│   └── lib/
│       └── source.ts      # Fumadocs source configuration
├── public/
│   └── sitemap-0.xml     # Generated sitemap
├── .source/              # Generated by fumadocs-mdx
│   └── index.ts          # Page metadata and components
├── package.json          # Dependencies and scripts
├── tsconfig.json         # TypeScript configuration
└── next-sitemap.config.js # Sitemap configuration
```

**Sources:** [docs/package.json:1-38](), [docs/tsconfig.json:1-46](), [docs/src/app/[[...slug]]/page.tsx:1-63]()

---

# Page: Deployment & Self-Hosting

# Deployment & Self-Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [docs/content/docs/self-hosting/admin-dashboard.mdx](docs/content/docs/self-hosting/admin-dashboard.mdx)
- [docs/content/docs/self-hosting/index.mdx](docs/content/docs/self-hosting/index.mdx)
- [docs/content/docs/self-hosting/meta.json](docs/content/docs/self-hosting/meta.json)
- [packages/ui/src/components/command.tsx](packages/ui/src/components/command.tsx)
- [packages/ui/src/components/form.tsx](packages/ui/src/components/form.tsx)
- [packages/ui/src/components/sidebar.tsx](packages/ui/src/components/sidebar.tsx)

</details>



This document describes the deployment architecture, self-hosting options, and configuration requirements for running Onlook in production or development environments. It covers the available deployment methods, external service dependencies, and the optional admin dashboard for managing self-hosted instances.

For information about setting up a local development environment, see [Development Setup & Configuration](#9). For details about the monorepo structure and build pipeline, see [Workspace Structure & Build Scripts](#2.1).

---

## Purpose and Scope

This page documents:
- Deployment architecture and service dependencies
- Three deployment options (single machine, Docker Compose, cloud)
- External service integrations (Supabase, OpenRouter, CodeSandbox, Freestyle)
- Admin dashboard for instance management
- Configuration requirements and environment variables

---

## System Deployment Architecture

```mermaid
graph TB
    subgraph "Client Application"
        WebClient["Web Client<br/>(Next.js App)<br/>apps/web/client"]
    end
    
    subgraph "External Services"
        Supabase["Supabase<br/>Auth + DB + Storage"]
        OpenRouter["OpenRouter<br/>LLM Provider"]
        CodeSandbox["CodeSandbox<br/>Remote Sandbox<br/>Code Execution"]
        Freestyle["Freestyle<br/>Deployment Hosting<br/>User Project Deployments"]
    end
    
    subgraph "Optional Components"
        AdminDash["Admin Dashboard<br/>apps/admin<br/>(Git Submodule)"]
        Backend["Backend API<br/>apps/backend"]
    end
    
    WebClient -->|"Auth, Users, Projects"| Supabase
    WebClient -->|"AI Chat Requests"| OpenRouter
    WebClient -->|"Sandbox Sessions<br/>File Operations"| CodeSandbox
    WebClient -->|"Project Deployments<br/>Live Previews"| Freestyle
    
    AdminDash -->|"User Management<br/>Subscription Control"| Supabase
    Backend -->|"API Operations"| Supabase
    
    style WebClient fill:#f0f0f0
    style Supabase fill:#f0f0f0
    style OpenRouter fill:#f0f0f0
    style CodeSandbox fill:#f0f0f0
    style Freestyle fill:#f0f0f0
```

**Deployment Architecture Overview**

The Onlook system consists of a Next.js web client that integrates with multiple external services. The web client is the primary deployment artifact and handles all user interactions, code editing, and AI chat functionality. It communicates with Supabase for authentication, database, and storage; OpenRouter for LLM inference; CodeSandbox for isolated code execution environments; and Freestyle for deploying user projects to shareable URLs.

Sources: [README.md:172-195](), [docs/content/docs/self-hosting/index.mdx:45-51]()

---

## Deployment Options

### Single Machine Deployment

The single machine deployment runs the Next.js web client directly on a server or VM without containerization. This is the simplest and most resource-efficient deployment method.

**Best For:**
- Small to medium teams (5-50 users)
- Simple production deployments
- Cost-conscious organizations
- Teams wanting direct control without container overhead

**Requirements:**
- Bun runtime installed
- Node.js environment
- Access to external service credentials (Supabase, OpenRouter, etc.)

Sources: [docs/content/docs/self-hosting/index.mdx:12-21]()

### Docker Compose Deployment

Docker Compose deployment packages the application into containers for isolated execution. This approach provides better environment consistency and easier dependency management.

**Best For:**
- Organizations already using Docker infrastructure
- Development and staging environments
- Teams requiring container isolation
- Multi-service deployments with orchestration

**Requirements:**
- Docker Engine
- Docker Compose
- Container registry access (for custom builds)

Sources: [docs/content/docs/self-hosting/index.mdx:23-33](), [README.md:200]()

### Cloud Deployment (Enterprise)

Cloud deployment scales the application across multiple instances with load balancing, monitoring, and enterprise-grade features.

**Best For:**
- Large teams and enterprise deployments
- Organizations requiring high availability
- Teams needing advanced monitoring and compliance
- Multi-region deployments

**Features:**
- Horizontal scaling
- Load balancing
- Health monitoring
- Metrics and logging
- Multi-region support

Sources: [docs/content/docs/self-hosting/index.mdx:35-43]()

---

## External Service Dependencies

```mermaid
graph TB
    subgraph "Service Integration Points"
        WebClient["Web Client<br/>apps/web/client"]
        
        subgraph "Supabase Integration"
            SupabaseDB["@onlook/db<br/>packages/db<br/>Drizzle ORM"]
            AuthProvider["Auth Provider<br/>Supabase Auth"]
            Storage["File Storage<br/>Supabase Storage"]
        end
        
        subgraph "AI Integration"
            AIPackage["@onlook/ai<br/>packages/ai"]
            ChatAPI["Chat API<br/>apps/web/client/src/app/api/chat"]
        end
        
        subgraph "Sandbox Integration"
            CodeProvider["@onlook/code-provider<br/>packages/code-provider<br/>CodeSandbox SDK Wrapper"]
            FileSystem["@onlook/file-system<br/>packages/file-system"]
        end
    end
    
    subgraph "External Services"
        SupabaseService["Supabase Service<br/>Project URL + Keys"]
        OpenRouterService["OpenRouter API<br/>API Key"]
        CodeSandboxService["CodeSandbox API<br/>API Token"]
        FreestyleService["Freestyle Hosting<br/>API Credentials"]
    end
    
    WebClient --> SupabaseDB
    WebClient --> AuthProvider
    SupabaseDB --> SupabaseService
    AuthProvider --> SupabaseService
    Storage --> SupabaseService
    
    WebClient --> ChatAPI
    ChatAPI --> AIPackage
    AIPackage --> OpenRouterService
    
    WebClient --> CodeProvider
    CodeProvider --> CodeSandboxService
    FileSystem --> CodeProvider
    
    WebClient --> FreestyleService
    
    style SupabaseService fill:#f0f0f0
    style OpenRouterService fill:#f0f0f0
    style CodeSandboxService fill:#f0f0f0
    style FreestyleService fill:#f0f0f0
```

**External Service Integration Architecture**

Sources: [README.md:180-196]()

### Supabase Configuration

Supabase provides authentication, PostgreSQL database, and file storage services. The `@onlook/db` package uses Drizzle ORM to interact with the Supabase PostgreSQL instance.

**Required Environment Variables:**
- `NEXT_PUBLIC_SUPABASE_URL` - Supabase project URL
- `NEXT_PUBLIC_SUPABASE_ANON_KEY` - Public anonymous key
- `SUPABASE_SERVICE_ROLE_KEY` - Service role key for backend operations

**Components:**
- Authentication: Supabase Auth for user management and OAuth
- Database: PostgreSQL with Drizzle ORM schema definitions
- Storage: File uploads and project assets

Sources: [README.md:180-183]()

### OpenRouter (LLM Provider)

OpenRouter provides access to multiple LLM models for AI chat functionality. The `@onlook/ai` package and `/api/chat` endpoint route requests through OpenRouter.

**Required Environment Variables:**
- `OPENROUTER_API_KEY` - API key for OpenRouter service

**Usage:**
- AI chat conversations in the editor
- Code generation and modification tools
- Natural language to code transformation

Sources: [README.md:185-191]()

### CodeSandbox (Sandbox Environment)

CodeSandbox provides isolated browser-based development environments for running user code. The `@onlook/code-provider` package wraps the CodeSandbox SDK.

**Required Environment Variables:**
- `CODESANDBOX_API_TOKEN` - API token for sandbox access

**Components:**
- `Provider` interface: Core CodeSandbox SDK wrapper
- `SessionManager`: Manages sandbox lifecycle and connections
- `CLISessionImpl`: Handles terminal and task execution
- `CodeProviderSync`: Bidirectional file synchronization

**Usage:**
- Running Next.js dev servers in isolated environments
- Terminal access for CLI commands
- File system operations with change detection

Sources: [README.md:192-195]()

### Freestyle (Project Hosting)

Freestyle provides deployment hosting for user-created projects, generating shareable URLs and managing custom domains.

**Required Environment Variables:**
- Freestyle API credentials (specific variables depend on setup)

**Features:**
- Automatic project deployments
- Shareable preview URLs
- Custom domain management
- SSL certificate provisioning

Sources: [README.md:192-195]()

---

## Admin Dashboard

```mermaid
graph TB
    subgraph "Admin Dashboard"
        AdminApp["Admin Dashboard<br/>apps/admin<br/>(Git Submodule)"]
        
        subgraph "Admin Features"
            UserMgmt["User Management"]
            SubMgmt["Subscription Management"]
            RateLimits["Rate Limit Management"]
            DeployTracking["Deployment Tracking"]
            DomainMgmt["Domain Management"]
            ProductPricing["Product & Pricing Config"]
        end
    end
    
    subgraph "Data Layer"
        SupabaseDB["Supabase Database<br/>@onlook/db"]
        
        subgraph "Database Tables"
            UsersTable["users"]
            ProjectsTable["projects"]
            SubscriptionsTable["subscriptions"]
            DeploymentsTable["deployments"]
            DomainsTable["domains"]
        end
    end
    
    AdminApp --> UserMgmt
    AdminApp --> SubMgmt
    AdminApp --> RateLimits
    AdminApp --> DeployTracking
    AdminApp --> DomainMgmt
    AdminApp --> ProductPricing
    
    UserMgmt --> SupabaseDB
    SubMgmt --> SupabaseDB
    RateLimits --> SupabaseDB
    DeployTracking --> SupabaseDB
    DomainMgmt --> SupabaseDB
    
    SupabaseDB --> UsersTable
    SupabaseDB --> ProjectsTable
    SupabaseDB --> SubscriptionsTable
    SupabaseDB --> DeploymentsTable
    SupabaseDB --> DomainsTable
    
    style AdminApp fill:#f0f0f0
    style SupabaseDB fill:#f0f0f0
```

**Admin Dashboard Architecture**

The admin dashboard is an optional management tool for self-hosted Onlook deployments. It is maintained as a separate Git submodule at [apps/admin]() and provides administrative controls over user accounts, subscriptions, and deployments.

### Features

| Feature | Description |
|---------|-------------|
| **User Management** | View and manage user accounts, projects, and access permissions |
| **Subscription Management** | Handle user subscriptions, pricing tiers, and billing |
| **Rate Limit Management** | Monitor and adjust API rate limits per user or organization |
| **Deployment Tracking** | View and manage user project deployments and hosting status |
| **Domain Management** | Manage custom domains, verification status, and SSL certificates |
| **Product & Pricing** | Configure available products, features, and pricing tiers |

### Setup

The admin dashboard is included as a Git submodule and can be initialized with:

```bash
git submodule update --init --recursive
```

Access to the admin dashboard source code and deployment guidance is available by contacting the Onlook team at contact@onlook.com.

Sources: [docs/content/docs/self-hosting/admin-dashboard.mdx:1-24](), [.gitmodules:1-4]()

---

## Configuration Requirements

### Environment Variables by Service

| Variable | Service | Purpose | Required |
|----------|---------|---------|----------|
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase | Project URL | Yes |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Supabase | Public anonymous key | Yes |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase | Backend service operations | Yes |
| `OPENROUTER_API_KEY` | OpenRouter | LLM API access | Yes |
| `CODESANDBOX_API_TOKEN` | CodeSandbox | Sandbox environment access | Yes |
| `FREESTYLE_API_*` | Freestyle | Project deployment hosting | Yes |

### Runtime Requirements

**Bun Runtime:**
- Bun 1.0 or higher
- Manages monorepo, serves as runtime and bundler
- Required for both development and production builds

**Node.js Compatibility:**
- Node.js 18+ (for tools that require Node.js runtime)
- npm/yarn for legacy dependency management

**System Resources:**
- Minimum 2GB RAM (4GB+ recommended)
- 10GB disk space for application and dependencies
- Network access to external service APIs

Sources: [README.md:197-200]()

---

## Deployment Workflow

```mermaid
graph LR
    subgraph "Build Phase"
        Source["Source Code<br/>Git Repository"]
        BunInstall["bun install<br/>Dependency Resolution"]
        BunBuild["bun run build<br/>Next.js Build"]
        BuildArtifact["Build Artifact<br/>.next/ directory"]
    end
    
    subgraph "Configuration Phase"
        EnvSetup["Environment Variables<br/>Service Credentials"]
        ServiceConfig["External Service Setup<br/>Supabase, OpenRouter, etc."]
    end
    
    subgraph "Deployment Phase"
        Deploy["Deployment Target"]
        SingleMachine["Single Machine<br/>Direct Bun Execution"]
        DockerDeploy["Docker Compose<br/>Container Orchestration"]
        CloudDeploy["Cloud Platform<br/>Scaled Deployment"]
    end
    
    subgraph "Runtime Phase"
        Runtime["Next.js Server<br/>Port 3000"]
        Services["External Services<br/>API Integration"]
        Monitoring["Health Checks<br/>Logs & Metrics"]
    end
    
    Source --> BunInstall
    BunInstall --> BunBuild
    BunBuild --> BuildArtifact
    
    BuildArtifact --> Deploy
    EnvSetup --> Deploy
    ServiceConfig --> Deploy
    
    Deploy --> SingleMachine
    Deploy --> DockerDeploy
    Deploy --> CloudDeploy
    
    SingleMachine --> Runtime
    DockerDeploy --> Runtime
    CloudDeploy --> Runtime
    
    Runtime --> Services
    Runtime --> Monitoring
    
    style BuildArtifact fill:#f0f0f0
    style Runtime fill:#f0f0f0
```

**Deployment Workflow Process**

### Build Process

1. **Dependency Installation:** Run `bun install` to resolve and install all monorepo dependencies
2. **Build Generation:** Execute `bun run build` to compile the Next.js application and packages
3. **Artifact Creation:** The build process generates a `.next/` directory containing the production application

### Configuration Process

1. **Environment Variable Setup:** Configure all required service credentials and API keys
2. **External Service Setup:** 
   - Create Supabase project and configure auth providers
   - Obtain OpenRouter API key
   - Set up CodeSandbox API access
   - Configure Freestyle hosting credentials

### Deployment Process

Depending on the chosen deployment method:

**Single Machine:**
- Copy build artifacts to server
- Set environment variables
- Run `bun run start` to launch the production server

**Docker Compose:**
- Build Docker images with `docker-compose build`
- Configure environment files
- Deploy with `docker-compose up -d`

**Cloud Platform:**
- Push to container registry or deploy via CI/CD
- Configure load balancer and health checks
- Scale horizontally based on traffic

Sources: [README.md:197-200](), [docs/content/docs/self-hosting/index.mdx:1-57]()

---

## Package Dependencies for Deployment

```mermaid
graph TB
    subgraph "Deployable Applications"
        WebClient["apps/web/client<br/>Primary Deployment Artifact"]
        Admin["apps/admin<br/>Optional Admin Dashboard"]
        Backend["apps/backend<br/>Optional Backend API"]
    end
    
    subgraph "Required Packages"
        DB["@onlook/db<br/>Supabase + Drizzle"]
        AI["@onlook/ai<br/>LLM Integration"]
        CodeProvider["@onlook/code-provider<br/>Sandbox SDK"]
        FileSystem["@onlook/file-system<br/>Virtual FS"]
        Models["@onlook/models<br/>Type Definitions"]
        UI["@onlook/ui<br/>Shared Components"]
    end
    
    WebClient --> DB
    WebClient --> AI
    WebClient --> CodeProvider
    WebClient --> FileSystem
    WebClient --> Models
    WebClient --> UI
    
    Admin --> DB
    Admin --> Models
    
    Backend --> DB
    Backend --> Models
    
    style WebClient fill:#f0f0f0
    style DB fill:#f0f0f0
```

**Package Dependency Graph for Deployment**

The web client (`apps/web/client`) is the primary deployment artifact and depends on all core packages. These packages are built as part of the monorepo build process and bundled with the Next.js application. The admin dashboard and backend API are optional components with lighter dependency footprints.

Sources: [README.md:172-195]()

---

## Support Resources

For deployment assistance and self-hosting support:

- **Documentation:** [docs.onlook.com](https://docs.onlook.com)
- **GitHub Repository:** [github.com/onlook-dev/onlook](https://github.com/onlook-dev/onlook)
- **Discord Community:** [discord.gg/onlook](https://discord.gg/hERDfFZCsH)
- **Development Setup:** See [Development Setup & Configuration](#9) for local development
- **Admin Dashboard Access:** Contact contact@onlook.com for enterprise admin dashboard access

Sources: [README.md:218-228](), [docs/content/docs/self-hosting/index.mdx:52-57]()

---

# Page: Development Setup & Configuration

# Development Setup & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [apps/web/client/.env.example](apps/web/client/.env.example)
- [apps/web/client/package.json](apps/web/client/package.json)
- [apps/web/client/src/env.ts](apps/web/client/src/env.ts)
- [bun.lock](bun.lock)
- [docs/content/docs/self-hosting/admin-dashboard.mdx](docs/content/docs/self-hosting/admin-dashboard.mdx)
- [docs/content/docs/self-hosting/index.mdx](docs/content/docs/self-hosting/index.mdx)
- [docs/content/docs/self-hosting/meta.json](docs/content/docs/self-hosting/meta.json)
- [package.json](package.json)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/models/package.json](packages/models/package.json)
- [packages/ui/src/components/command.tsx](packages/ui/src/components/command.tsx)
- [packages/ui/src/components/form.tsx](packages/ui/src/components/form.tsx)
- [packages/ui/src/components/sidebar.tsx](packages/ui/src/components/sidebar.tsx)

</details>



This page provides comprehensive instructions for setting up a local development environment for Onlook. It covers prerequisites, installation steps, environment variable configuration, and common development workflows. For information about the overall architecture, see [Overview](#1). For deployment and self-hosting, see [Deployment & Self-Hosting](#8).

---

## Prerequisites

Before setting up Onlook locally, ensure you have the following tools installed:

### Required Software

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| **Bun** | 1.3.1 | Runtime, package manager, and bundler |
| **Node.js** | 20.x | JavaScript runtime |
| **Docker** | Latest | For running Supabase locally (optional) |
| **Git** | Latest | Version control |

The project uses Bun as its primary package manager and runtime, as specified in [package.json:55]().

### External Service Accounts

You'll need API keys from these services:

- **Supabase** - Backend infrastructure (auth, database, storage)
- **OpenRouter** - AI model access
- **CodeSandbox** - Code execution environment

**Sources:** [README.md:110-113](), [package.json:1-56]()

---

## Initial Setup

### 1. Clone the Repository

```bash
git clone https://github.com/onlook-dev/onlook.git
cd onlook
```

The repository includes a Git submodule for the admin dashboard at [.gitmodules:1-4]().

### 2. Install Dependencies

```bash
bun install
```

This command installs all dependencies for the monorepo workspace, which includes multiple applications and packages defined in [package.json:13-19]().

```mermaid
graph TB
    subgraph "Workspace Structure"
        Root["Root<br/>(package.json)"]
        Apps["apps/*"]
        Packages["packages/*"]
        Tooling["tooling/*"]
        Docs["docs"]
    end
    
    subgraph "Applications"
        WebClient["apps/web/client<br/>(@onlook/web-client)"]
        Admin["apps/admin<br/>(@onlook/admin)"]
        Backend["apps/backend<br/>(@onlook/backend)"]
    end
    
    subgraph "Core Packages"
        AI["@onlook/ai"]
        DB["@onlook/db"]
        Models["@onlook/models"]
        UI["@onlook/ui"]
    end
    
    Root --> Apps
    Root --> Packages
    Root --> Tooling
    Root --> Docs
    
    Apps --> WebClient
    Apps --> Admin
    Apps --> Backend
    
    Packages --> AI
    Packages --> DB
    Packages --> Models
    Packages --> UI
    
    WebClient --> AI
    WebClient --> DB
    WebClient --> Models
    WebClient --> UI
```

**Workspace Setup**

The monorepo uses Bun workspaces to manage dependencies across packages. Key workspace locations:

- **apps/*** - Applications (web client, admin, backend)
- **packages/*** - Shared libraries (ai, db, models, ui, etc.)
- **tooling/*** - Development tooling (eslint, prettier, typescript)
- **docs** - Documentation site

**Sources:** [package.json:13-19](), [bun.lock:1-10]()

### 3. Configure Environment Variables

Create a `.env` file in the web client directory:

```bash
cd apps/web/client
cp .env.example .env
```

Then edit `.env` with your API keys. See the [Environment Variables](#environment-variables) section below for detailed configuration.

### 4. Set Up Supabase (Local Development)

For local development, you can run Supabase locally using Docker:

```bash
# In the apps/backend directory
cd apps/backend
supabase start
```

This will output connection details including `NEXT_PUBLIC_SUPABASE_ANON_KEY` and `SUPABASE_SERVICE_ROLE_KEY` that you'll need in your `.env` file.

Alternatively, use a cloud-hosted Supabase instance from [supabase.com](https://supabase.com).

**Sources:** [README.md:110-114](), [apps/web/client/.env.example:1-7]()

### 5. Start Development Server

From the root directory:

```bash
bun dev
```

This runs the `dev` script defined in [package.json:23](), which starts the web client in development mode using Next.js with Turbopack.

The application will be available at `http://localhost:3000`.

**Sources:** [package.json:20-23](), [apps/web/client/package.json:19]()

---

## Environment Variables

The environment variable system uses `@t3-oss/env-nextjs` for validation, ensuring all required variables are present at build time. The schema is defined in [apps/web/client/src/env.ts:1-168]().

### Required Variables

These variables must be configured for basic functionality:

```mermaid
graph LR
    subgraph "Required Environment Variables"
        Supabase["Supabase<br/>NEXT_PUBLIC_SUPABASE_URL<br/>NEXT_PUBLIC_SUPABASE_ANON_KEY<br/>SUPABASE_DATABASE_URL<br/>SUPABASE_SERVICE_ROLE_KEY"]
        OpenRouter["OpenRouter<br/>OPENROUTER_API_KEY"]
        CodeSandbox["CodeSandbox<br/>CSB_API_KEY"]
    end
    
    subgraph "Core Services"
        Auth["Authentication"]
        Database["Database"]
        Storage["Storage"]
        AI["AI Chat"]
        Sandbox["Code Execution"]
    end
    
    Supabase --> Auth
    Supabase --> Database
    Supabase --> Storage
    OpenRouter --> AI
    CodeSandbox --> Sandbox
```

#### Supabase Configuration

| Variable | Purpose | Example |
|----------|---------|---------|
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase project URL | `http://127.0.0.1:54321` |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Public anonymous key | From `supabase start` output |
| `SUPABASE_DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@127.0.0.1:54322/postgres` |
| `SUPABASE_SERVICE_ROLE_KEY` | Admin service role key | From Supabase dashboard |

**Sources:** [apps/web/client/.env.example:1-7](), [apps/web/client/src/env.ts:9-13](), [apps/web/client/src/env.ts:69-72]()

#### AI Model Provider

| Variable | Purpose |
|----------|---------|
| `OPENROUTER_API_KEY` | API key from [openrouter.ai](https://openrouter.ai/settings/keys) |

The system supports multiple AI providers. OpenRouter is required, but you can optionally add:
- `ANTHROPIC_API_KEY` - Direct Anthropic access
- `OPENAI_API_KEY` - Direct OpenAI access
- `GOOGLE_AI_STUDIO_API_KEY` - Google AI Studio

**Sources:** [apps/web/client/.env.example:9-10](), [apps/web/client/src/env.ts:35-39]()

#### Code Execution

| Variable | Purpose |
|----------|---------|
| `CSB_API_KEY` | CodeSandbox API key from [codesandbox.io/t/api](https://codesandbox.io/t/api) |

**Sources:** [apps/web/client/.env.example:12-13](), [apps/web/client/src/env.ts:11]()

### Optional Variables

#### Fast Apply Models

These providers offer optimized code application when search-replace fails:

| Variable | Purpose |
|----------|---------|
| `MORPH_API_KEY` | MorphLLM fast apply model |
| `RELACE_API_KEY` | Relace fast apply model |

The system will attempt to use one or the other when available.

**Sources:** [apps/web/client/.env.example:16-20](), [apps/web/client/src/env.ts:21-23]()

#### Analytics & Monitoring

| Variable | Purpose |
|----------|---------|
| `NEXT_PUBLIC_POSTHOG_KEY` | PostHog analytics key |
| `NEXT_PUBLIC_POSTHOG_HOST` | PostHog instance URL |
| `LANGFUSE_SECRET_KEY` | LLM telemetry tracking |
| `LANGFUSE_PUBLIC_KEY` | LLM telemetry tracking |
| `LANGFUSE_BASEURL` | Langfuse instance URL |

**Sources:** [apps/web/client/.env.example:22-25](), [apps/web/client/.env.example:56-59](), [apps/web/client/src/env.ts:54-57]()

#### Hosting & Deployment

| Variable | Purpose |
|----------|---------|
| `FREESTYLE_API_KEY` | Freestyle hosting API key |
| `NEXT_PUBLIC_HOSTING_DOMAIN` | Custom hosting domain |

**Sources:** [apps/web/client/.env.example:35-37](), [apps/web/client/src/env.ts:15]()

#### Additional Integrations

| Category | Variables |
|----------|-----------|
| **Stripe** | `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET` |
| **Resend** | `RESEND_API_KEY` (email invitations) |
| **Firecrawl** | `FIRECRAWL_API_KEY` (web scraping) |
| **Exa** | `EXA_API_KEY` (web search tool) |
| **GitHub** | `GITHUB_APP_ID`, `GITHUB_APP_PRIVATE_KEY`, `GITHUB_APP_SLUG` |
| **Gleap** | `NEXT_PUBLIC_GLEAP_API_KEY` (in-app feedback) |
| **n8n** | `N8N_WEBHOOK_URL`, `N8N_API_KEY` (automation) |

**Sources:** [apps/web/client/.env.example:35-87](), [apps/web/client/src/env.ts:1-168]()

### Environment Variable Validation

The environment system uses Zod schemas for type-safe validation:

```mermaid
graph TD
    EnvFile[".env File"]
    EnvTS["env.ts<br/>createEnv()"]
    
    subgraph "Validation Schema"
        ServerSchema["server: z.object({...})"]
        ClientSchema["client: z.object({...})"]
        RuntimeEnv["runtimeEnv: {...}"]
    end
    
    subgraph "Build Process"
        BuildTime["Build-time Validation"]
        RuntimeCheck["Runtime Access"]
    end
    
    EnvFile --> EnvTS
    EnvTS --> ServerSchema
    EnvTS --> ClientSchema
    EnvTS --> RuntimeEnv
    
    ServerSchema --> BuildTime
    ClientSchema --> BuildTime
    RuntimeEnv --> BuildTime
    
    BuildTime --> RuntimeCheck
```

The validation happens in [apps/web/client/src/env.ts:4-167]() using `@t3-oss/env-nextjs`. If required variables are missing or invalid, the build will fail with a clear error message.

**Sources:** [apps/web/client/src/env.ts:1-168]()

---

## Development Commands

The monorepo provides various commands for development, testing, and building.

### Main Development Commands

| Command | Description | Script Location |
|---------|-------------|-----------------|
| `bun dev` | Start web client in dev mode | [package.json:23]() |
| `bun build` | Build web client for production | [package.json:21]() |
| `bun start` | Start production server | [package.json:22]() |
| `bun test` | Run tests across all packages | [package.json:24]() |

### Application-Specific Commands

```mermaid
graph TB
    Root["Root Commands<br/>(bun --filter)"]
    
    subgraph "Web Client"
        WebDev["bun dev<br/>Next.js dev server"]
        WebBuild["bun build<br/>Production build"]
        WebTest["bun test<br/>Run tests"]
    end
    
    subgraph "Documentation"
        DocsDev["bun docs<br/>Start docs site"]
    end
    
    subgraph "Admin Dashboard"
        AdminDev["bun dev:admin<br/>Start admin app"]
    end
    
    subgraph "Backend"
        BackendStart["bun backend:start<br/>Start backend server"]
    end
    
    Root --> WebDev
    Root --> WebBuild
    Root --> WebTest
    Root --> DocsDev
    Root --> AdminDev
    Root --> BackendStart
```

#### Documentation Site

```bash
bun docs
```

Starts the documentation site at `http://localhost:3001`. The docs use Fumadocs for MDX-based documentation.

**Sources:** [package.json:25](), [docs/package.json:1-33]()

#### Admin Dashboard

```bash
bun dev:admin
```

Starts the admin dashboard for managing users, subscriptions, and deployments. See [Admin Dashboard](#8) for more details.

**Sources:** [package.json:26](), [apps/admin/package.json:10-43]()

#### Backend Services

```bash
bun backend:start
```

Starts the backend API server using Fastify and WebSocket support.

**Sources:** [package.json:27](), [apps/backend/package.json:44-54]()

### Database Commands

| Command | Description |
|---------|-------------|
| `bun db:gen` | Generate Drizzle schema types |
| `bun db:push` | Push schema changes to database |
| `bun db:seed` | Seed database with sample data |
| `bun db:migrate` | Run database migrations |
| `bun db:reset` | Reset database (caution!) |

**Sources:** [package.json:28-32]()

### Code Quality Commands

| Command | Description |
|---------|-------------|
| `bun lint` | Lint all packages |
| `bun format` | Format code with ESLint |
| `bun typecheck` | Type-check TypeScript |

**Sources:** [package.json:34-35]()

### Docker Commands

For containerized development or deployment:

```bash
bun docker:build    # Build Docker images
bun docker:up       # Start containers
bun docker:down     # Stop containers
bun docker:logs     # View container logs
bun docker:restart  # Restart with rebuild
```

**Sources:** [package.json:39-43]()

### Environment Setup Script

```bash
bun setup:env
```

Interactive CLI tool to help set up environment variables. Located in the `packages/scripts` package.

**Sources:** [package.json:38](), [packages/scripts/package.json:1-20]()

---

## Workspace Structure & Build System

### Monorepo Architecture

The codebase uses Bun workspaces for dependency management across packages:

```mermaid
graph TB
    subgraph "Build & Development Tools"
        Bun["Bun 1.3.1<br/>Runtime & Package Manager"]
        Next["Next.js 16.0.7<br/>Framework"]
        Turbo["Turbopack<br/>Dev bundler"]
    end
    
    subgraph "Workspace Packages"
        Apps["apps/*<br/>Applications"]
        Packages["packages/*<br/>Shared libraries"]
        Tooling["tooling/*<br/>Dev config"]
    end
    
    subgraph "Key Applications"
        WebClient["@onlook/web-client<br/>Main editor"]
        Admin["@onlook/admin<br/>Admin dashboard"]
        Backend["@onlook/backend<br/>API server"]
    end
    
    subgraph "Core Libraries"
        AI["@onlook/ai<br/>LLM integration"]
        DB["@onlook/db<br/>Drizzle ORM"]
        Models["@onlook/models<br/>Type definitions"]
        UI["@onlook/ui<br/>Component library"]
    end
    
    Bun --> Apps
    Bun --> Packages
    Bun --> Tooling
    
    Apps --> WebClient
    Apps --> Admin
    Apps --> Backend
    
    Packages --> AI
    Packages --> DB
    Packages --> Models
    Packages --> UI
    
    Next --> WebClient
    Turbo --> WebClient
```

**Sources:** [package.json:1-56](), [bun.lock:1-10]()

### Package Structure

Each package follows a consistent structure:

| Directory/File | Purpose |
|----------------|---------|
| `package.json` | Package metadata and scripts |
| `src/` | Source code |
| `src/index.ts` | Main export file |
| `tsconfig.json` | TypeScript configuration |
| `dist/` | Build output (if applicable) |

### Shared Packages

#### @onlook/ai

AI and LLM integration layer. Provides tools, prompts, and model providers.

**Key exports:**
- `createRootAgentStream` - Main AI agent streaming function
- Tool classes: `WriteFile`, `EditFile`, `SearchReplace`, `Terminal`, `WebSearch`

**Sources:** [packages/ai/package.json:1-48]()

#### @onlook/db

Database layer using Drizzle ORM with Supabase PostgreSQL.

**Key exports:**
- Schema definitions for users, projects, conversations, messages
- Database client configuration
- Type-safe query builders

**Sources:** [packages/db/package.json:1-322]()

#### @onlook/models

Shared TypeScript type definitions and Zod schemas.

**Key exports:**
- `TemplateNode` - Source code representation
- `LayerNode` - Runtime DOM representation
- `ChatMessage`, `MessageContext` - Chat system types
- `EditorMode`, `InsertMode` - Editor state types

**Sources:** [packages/models/package.json:1-43]()

#### @onlook/ui

Shared UI component library built with Radix UI and Tailwind CSS.

**Key components:**
- `Command` - Command palette [packages/ui/src/components/command.tsx:1-158]()
- `Sidebar` - Sidebar layout [packages/ui/src/components/sidebar.tsx:1-691]()
- `Form` - Form handling [packages/ui/src/components/form.tsx:1-153]()
- Plus: Button, Dialog, Input, Select, Toast, and 40+ other components

**Sources:** [packages/ui/package.json:1-637](), [packages/ui/src/components/command.tsx:1-158](), [packages/ui/src/components/sidebar.tsx:1-691](), [packages/ui/src/components/form.tsx:1-153]()

---

## Testing

The project uses Vitest for testing with Playwright for browser tests.

### Running Tests

```bash
# Run all tests
bun test

# Run tests for specific package
bun --filter @onlook/web-client test

# Run tests in watch mode
cd apps/web/client
bun test --watch
```

### Test Configuration

Test setup is defined in [apps/web/client/package.json:147]() with:
- **Vitest** - Test runner
- **Playwright** - Browser automation
- **@vitest/coverage-v8** - Coverage reporting

**Sources:** [apps/web/client/package.json:119-148](), [package.json:24]()

---

## Contributing Workflow

### Code Style

The project uses ESLint and Prettier for code formatting:

```bash
# Check for linting errors
bun lint

# Auto-fix formatting issues
bun format

# Type-check all code
bun typecheck
```

Configuration is shared across packages via:
- `@onlook/eslint` - ESLint config in [tooling/eslint]()
- `@onlook/prettier` - Prettier config in [tooling/prettier]()
- `@onlook/typescript` - TypeScript config in [tooling/typescript]()

**Sources:** [package.json:33-35](), [bun.lock:638-677]()

### Development Best Practices

```mermaid
graph TB
    Start["Start Development"]
    
    subgraph "Development Cycle"
        CreateBranch["Create feature branch"]
        WriteCode["Write code"]
        RunTests["Run tests"]
        Lint["Lint & format"]
        TypeCheck["Type-check"]
        Commit["Commit changes"]
    end
    
    subgraph "Quality Checks"
        LintPass{"Lint passes?"}
        TestPass{"Tests pass?"}
        TypePass{"Types valid?"}
    end
    
    PR["Create Pull Request"]
    Review["Code Review"]
    Merge["Merge to main"]
    
    Start --> CreateBranch
    CreateBranch --> WriteCode
    WriteCode --> RunTests
    RunTests --> TestPass
    TestPass -->|No| WriteCode
    TestPass -->|Yes| Lint
    Lint --> LintPass
    LintPass -->|No| WriteCode
    LintPass -->|Yes| TypeCheck
    TypeCheck --> TypePass
    TypePass -->|No| WriteCode
    TypePass -->|Yes| Commit
    Commit --> PR
    PR --> Review
    Review --> Merge
```

1. **Create a branch** from `main` for your feature/fix
2. **Make changes** following existing code patterns
3. **Run tests** to ensure nothing breaks: `bun test`
4. **Format code**: `bun format`
5. **Type-check**: `bun typecheck`
6. **Commit** with clear, descriptive messages
7. **Create PR** with description of changes

For full contribution guidelines, see [CONTRIBUTING.md](https://github.com/onlook-dev/onlook/blob/main/CONTRIBUTING.md).

**Sources:** [README.md:202-210]()

---

## Troubleshooting

### Common Issues

#### Port Already in Use

If port 3000 is already in use:

```bash
# Find and kill the process using port 3000
lsof -ti:3000 | xargs kill -9

# Or run on a different port
PORT=3001 bun dev
```

#### Supabase Connection Errors

Ensure Supabase is running and environment variables are correct:

```bash
# Check Supabase status
cd apps/backend
supabase status

# Restart Supabase
supabase stop
supabase start
```

#### Missing Dependencies

If you encounter module not found errors:

```bash
# Clean and reinstall
bun clean:workspaces
bun install
```

**Sources:** [package.json:36-37]()

#### Build Errors

For Next.js build errors:

```bash
# Clear Next.js cache
rm -rf apps/web/client/.next

# Rebuild
bun build
```

### Getting Help

- **Documentation**: [docs.onlook.com](https://docs.onlook.com)
- **Discord**: [Join the community](https://discord.gg/hERDfFZCsH)
- **GitHub Issues**: [Report bugs](https://github.com/onlook-dev/onlook/issues)
- **Email**: [contact@onlook.com](mailto:contact@onlook.com)

**Sources:** [README.md:218-228]()

---

## Summary

This page covered:

- **Prerequisites** - Required tools and service accounts
- **Initial Setup** - Step-by-step installation process
- **Environment Variables** - Comprehensive configuration guide
- **Development Commands** - All available scripts and their purposes
- **Workspace Structure** - Monorepo organization and shared packages
- **Testing** - Running and writing tests
- **Contributing** - Workflow and best practices

For architecture details, see [Overview](#1) and [Monorepo Architecture](#2). For deployment, see [Deployment & Self-Hosting](#8).

**Sources:** [README.md:1-264](), [package.json:1-56](), [apps/web/client/package.json:1-157](), [apps/web/client/.env.example:1-88](), [apps/web/client/src/env.ts:1-168]()