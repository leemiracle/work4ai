<!-- source: DeepWiki mcp.deepwiki.com · repo ArcReel/ArcReel · page 9 Frontend Architecture · fetched 2026-11-12 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/.env.example
- frontend/index.html
- frontend/src/branding.ts
- frontend/src/components/layout/PhaseStepper.tsx
- frontend/src/components/layout/StudioLayout.tsx
- frontend/src/components/layout/ToastOverlay.tsx
- frontend/src/components/pages/LoginPage.test.tsx
- frontend/src/components/pages/LoginPage.tsx
- frontend/src/components/pages/NotFoundPage.tsx
- frontend/src/components/ui/ProgressBar.tsx
- frontend/src/components/ui/Typewriter.tsx
- frontend/src/css/app.css
- frontend/src/i18n/index.ts
- frontend/src/index.css
- frontend/src/main.tsx
- frontend/src/router.test.tsx
- frontend/src/router.tsx
- frontend/src/test/setup.ts

</details>



The ArcReel frontend is a modern Single Page Application (SPA) built with **React 19** and **TypeScript**. It serves as a comprehensive creative workspace for AI-driven video production, emphasizing real-time feedback, internationalization, and a multi-column "Studio" environment. The architecture is designed to handle complex state transitions—from initial storyboarding to final video composition—while maintaining a persistent connection to the backend via Server-Sent Events (SSE).

### High-Level Tech Stack
| Category | Technology | Purpose |
| :--- | :--- | :--- |
| **Framework** | React 19 | Component-based UI and hook-driven logic [frontend/src/router.tsx:3-4]() |
| **Routing** | wouter | Lightweight routing with support for nested studio paths [frontend/src/router.tsx:4]() |
| **State** | Zustand | Global stores for auth, project data, and assistant sessions [frontend/src/router.tsx:24-28]() |
| **Styling** | Tailwind CSS 4 | Utility-first styling with custom OKLCH theme variables [frontend/src/index.css:5-81]() |
| **Build Tool** | Vite | Fast HMR and optimized production bundling [frontend/index.html:23]() |

---

### System Overview Diagram

```mermaid
graph TD
    subgraph "Browser SPA"
        Router["AppRoutes (router.tsx)"]
        Layout["StudioLayout (StudioLayout.tsx)"]
        Canvas["StudioCanvasRouter (StudioCanvasRouter.tsx)"]
        Copilot["AgentCopilot (AgentCopilot.tsx)"]
        
        subgraph "Zustand Stores"
            ProjectsStore["useProjectsStore (projects-store.ts)"]
            AuthStore["useAuthStore (auth-store.ts)"]
            AssistantStore["useAssistantStore (assistant-store.ts)"]
            AppStore["useAppStore (app-store.ts)"]
        end
    end

    subgraph "Backend Services"
        ProjectsApi["Projects API (/api/v1/projects)"]
        AgentRuntime["Agent Sessions (/api/v1/agent)"]
    end

    Router --> AuthStore
    Router --> Layout
    Layout --> Canvas
    Layout --> Copilot
    Canvas --> ProjectsStore
    Copilot --> AssistantStore
    ProjectsStore --> ProjectsApi
    AssistantStore --> AgentRuntime
```
**Sources:** [frontend/src/router.tsx:3-36](), [frontend/src/components/layout/StudioLayout.tsx:33-180]()

---

### Core Architectural Pillars

#### 9.1 [Routing, Layout, and UI Shell](#9.1)
The frontend utilizes `wouter` for routing, featuring an `AuthGuard` that protects all `/app` prefixed routes by checking the `isAuthenticated` flag from `useAuthStore` [frontend/src/router.tsx:82-110](). The `StudioLayout` component orchestrates the primary three-column workspace comprising the `AssetSidebar`, the main canvas view, and the resizable AI assistant panel [frontend/src/components/layout/StudioLayout.tsx:33-180](). Global notifications are managed via `ToastOverlay` [frontend/src/router.tsx:15](), [frontend/src/components/layout/ToastOverlay.tsx:29-76]().

For details, see [Routing, Layout, and UI Shell](#9.1).

#### 9.2 [Studio Canvas and Timeline](#9.2)
The heart of the authoring environment is `StudioCanvasRouter`, which dynamically loads overview canvases, timeline editors, shot lists, dialogue editors, and lorebook management views [frontend/src/router.tsx:8](). It synchronizes user actions with project stores and asset sidebars.

For details, see [Studio Canvas and Timeline](#9.2).

#### 9.3 [State Management and Real-time Updates](#9.3)
Global state is organized into modular **Zustand** stores (`app`, `projects`, `tasks`, `usage`, `assistant`, `endpoint-catalog`, `reference-video`, `config-status`). Real-time updates from background generation tasks and assistant streams are bridged into the UI via SSE hooks (`useTaskRefresh`, `useProjectEventsSSE`) [frontend/src/components/layout/StudioLayout.tsx:72-73]().

For details, see [State Management and Real-time Updates](#9.3).

#### 9.4 [Agent Copilot UI](#9.4)
The `AgentCopilot` component provides a conversational interface backed by `useAssistantSession`, supporting streaming content block renderers, tool call inspections, todo lists, and slash command skill pills.

For details, see [Agent Copilot UI](#9.4).

#### 9.5 [Reference-to-Video Editor](#9.5)
The specialized reference-video canvas allows users to manage video units, script plans, batch admission workflows, and entity mentions through the dedicated reference-video store and UI components.

For details, see [Reference-to-Video Editor](#9.5).

#### 9.6 [Internationalization and Onboarding](#9.6)
ArcReel includes a trilingual i18n system (`zh`, `en`, `vi`) powered by `i18next` with on-demand namespace loading via `import.meta.glob` [frontend/src/i18n/index.ts:10-37](). It is coupled with an interactive onboarding tour engine to guide new users.

For details, see [Internationalization and Onboarding](#9.6).

---

### Component Hierarchy and Code Mapping

```mermaid
graph LR
    Main["main.tsx"] --> Router["router.tsx (AppRoutes)"]
    
    subgraph "Pages & Views"
        Router --> ProjPage["ProjectsPage.tsx"]
        Router --> SysConfig["SystemConfigPage.tsx"]
        Router --> StudioSpace["StudioWorkspace (router.tsx)"]
        Router --> Login["LoginPage.tsx"]
    end

    subgraph "Workspace Shell"
        StudioSpace --> Layout["StudioLayout.tsx"]
        Layout --> Sidebar["AssetSidebar.tsx"]
        Layout --> CanvasRouter["StudioCanvasRouter.tsx"]
        Layout --> Copilot["AgentCopilot.tsx"]
    end
```
**Sources:** [frontend/src/router.tsx:3-190](), [frontend/src/components/layout/StudioLayout.tsx:33-180]()

---

### Layering and Styling
The UI adheres to a strict z-index stacking order defined in `UI_LAYERS` to prevent modal, popover, and toast collisions [frontend/src/components/layout/StudioLayout.tsx:24](), [frontend/src/components/layout/ToastOverlay.tsx:55](). Styles are authored using Tailwind CSS 4 with custom OKLCH design tokens [frontend/src/index.css:5-81]().

| Layer Key | Z-Index | Usage |
| :--- | :--- | :--- |
| `assistantLocalPopover` | `z-20` | Copilot-specific tooltips |
| `workspaceFloating` | `z-30` | Floating canvas actions |
| `workspacePopover` | `z-40` | Lorebook detail popovers |
| `modal` | `z-50` | Dialogs and settings modals |
| `toast` | `z-60` | Global status notifications [frontend/src/components/layout/ToastOverlay.tsx:55]() |

**Sources:** [frontend/src/components/layout/StudioLayout.tsx:24](), [frontend/src/components/layout/ToastOverlay.tsx:54-56](), [frontend/src/index.css:5-81]()

---

