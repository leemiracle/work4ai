<!-- source: DeepWiki mcp.deepwiki.com · repo onlook-dev/onlook · page 1 Overview · fetched 2026-11-19 -->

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

