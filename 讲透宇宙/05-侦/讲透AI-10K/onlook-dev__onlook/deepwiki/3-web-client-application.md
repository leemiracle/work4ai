<!-- source: DeepWiki mcp.deepwiki.com · repo onlook-dev/onlook · page 3 Web Client Application · fetched 2026-11-19 -->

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

