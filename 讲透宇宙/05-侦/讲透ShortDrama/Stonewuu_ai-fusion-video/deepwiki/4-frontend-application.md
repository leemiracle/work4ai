<!-- source: DeepWiki mcp.deepwiki.com · repo Stonewuu/ai-fusion-video · page 4 Frontend Application · fetched 2026-11-12 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(dashboard)/error.tsx/error.tsx)
- ai-fusion-video-web/app/(dashboard)/layout.tsx/layout.tsx)
- ai-fusion-video-web/app/error.tsx
- ai-fusion-video-web/app/global-error.tsx
- ai-fusion-video-web/app/globals.css
- ai-fusion-video-web/app/layout.tsx
- ai-fusion-video-web/components/application-error-boundary.tsx
- ai-fusion-video-web/components/client-error-boundary.tsx
- ai-fusion-video-web/components/dashboard/app-header.tsx
- ai-fusion-video-web/components/dashboard/assistant/assistant-brand-icon.tsx
- ai-fusion-video-web/components/dashboard/assistant/assistant-window.tsx
- ai-fusion-video-web/components/dashboard/assistant/composer.tsx
- ai-fusion-video-web/components/dashboard/assistant/conversation-navigation.tsx
- ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx
- ai-fusion-video-web/components/dashboard/assistant/launcher.tsx
- ai-fusion-video-web/components/dashboard/assistant/title-bar.tsx
- ai-fusion-video-web/components/dashboard/notification-panel/history.test.ts
- ai-fusion-video-web/components/dashboard/shared/ai-task-display.ts
- ai-fusion-video-web/components/ui/animated-theme-toggler.tsx

</details>



The frontend of **融光 (AI Fusion Video)** is a modern, high-performance web application built with **Next.js 16** (App Router) and **React 19** [ai-fusion-video-web/package.json:36-39](). It serves as the primary interface for managing the AI video creation lifecycle, script editing, storyboard generation, real-time multi-agent interactions via Server-Sent Events (SSE), and dockable assistant widgets.

The application leverages a decoupled architecture, communicating with the Spring Boot backend via a centralized Axios client layer and managing complex UI states (like streaming reasoning and assistant modes) through **Zustand**.

### Core Technology Stack

| Category | Technology | Purpose |
| :--- | :--- | :--- |
| **Framework** | Next.js 16 (App Router) | Routing, SSR/SSG, and layout management [ai-fusion-video-web/package.json:36]() |
| **UI Library** | React 19 / Tailwind CSS v4 | Component-driven UI and utility-first styling [ai-fusion-video-web/package.json:38,56]() |
| **State Management** | Zustand | Lightweight, hook-based global state stores [ai-fusion-video-web/package.json:45]() |
| **Components** | Radix UI / Lucide / Ant Design X | Accessible primitives and markdown/AI UI themes [ai-fusion-video-web/package.json:22,34]() |
| **Communication** | Axios / SSE | RESTful API requests and real-time event streaming [ai-fusion-video-web/package.json:30]() |

Sources: [ai-fusion-video-web/package.json:1-60](), [ai-fusion-video-web/app/globals.css:1-120]()

---

### Application Architecture & Component Mapping

The frontend follows the Next.js App Router convention under `ai-fusion-video-web/app/`, wrapping global providers in `RootLayout` [ai-fusion-video-web/app/layout.tsx:33-67]() and handling authenticated routing in `DashboardLayout` [ai-fusion-video-web/app/(dashboard)/layout.tsx:23-143]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Dash["Dashboard & Navigation"]
        NL_Assist["融光 Assistant Widget"]
        NL_Pipe["AI Pipeline UI"]
    end

    subgraph "Code Entity Space"
        CE_Layout["DashboardLayout<br/>ai-fusion-video-web/app/(dashboard)/layout.tsx"] --> CE_Header["AppHeader<br/>ai-fusion-video-web/components/dashboard/app-header.tsx"]
        CE_Layout --> CE_Sidebar["SidebarNav<br/>ai-fusion-video-web/components/dashboard/sidebar-nav.tsx"]
        
        CE_Assist["AssistantDockSlot<br/>ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx"] --> CE_Launcher["AssistantLauncher<br/>ai-fusion-video-web/components/dashboard/assistant/launcher.tsx"]
        CE_Assist --> CE_Window["AssistantWindow<br/>ai-fusion-video-web/components/dashboard/assistant/assistant-window.tsx"]
        CE_Window --> CE_Composer["AssistantComposer<br/>ai-fusion-video-web/components/dashboard/assistant/composer.tsx"]
        
        CE_Pipe["Pipeline Store & SSE<br/>ai-fusion-video-web/lib/store/pipeline-store.ts"]
    end

    NL_Dash --> CE_Layout
    NL_Assist --> CE_Assist
    NL_Pipe --> CE_Pipe
```
Sources: [ai-fusion-video-web/app/(dashboard)/layout.tsx:23-143](), [ai-fusion-video-web/components/dashboard/app-header.tsx:84-116](), [ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx:83-120](), [ai-fusion-video-web/components/dashboard/assistant/launcher.tsx:27-33](), [ai-fusion-video-web/components/dashboard/assistant/assistant-window.tsx:60-74]()

---

### High-Level Sub-Topics

#### 4.1 Dashboard & Navigation
The primary shell for authenticated users, combining `DashboardLayout`, `SidebarNav`, and `AppHeader`. It manages responsive layout states, global sidebar collapse persistence, and project context loading [ai-fusion-video-web/app/(dashboard)/layout.tsx:23-143]().
*   For details, see [Dashboard & Navigation](#4.1).

Sources: [ai-fusion-video-web/app/(dashboard)/layout.tsx:23-143](), [ai-fusion-video-web/components/dashboard/app-header.tsx:84-216]()

#### 4.2 AI Pipeline UI
Handles interaction with background multi-agent pipelines via SSE connection reduction, event timeline streaming, notification panels, and tool-call cards managed through `pipeline-store` [ai-fusion-video-web/components/dashboard/app-header.tsx:102-111]().
*   For details, see [AI Pipeline UI](#4.2).

Sources: [ai-fusion-video-web/components/dashboard/app-header.tsx:102-111]()

#### 4.3 融光 Assistant Widget
A dockable, multi-mode AI assistant interface supporting collapsed, docked right-side, floating movable window, and maximized states. It includes `AssistantLauncher`, `AssistantDockSlot`, `AssistantWindow`, conversation navigation, and an advanced composer with `@/` references and attachments [ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx:83-120](), [ai-fusion-video-web/components/dashboard/assistant/launcher.tsx:27-33](), [ai-fusion-video-web/components/dashboard/assistant/assistant-window.tsx:60-74]().
*   For details, see [融光 Assistant Widget](#4.3).

Sources: [ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx:83-120](), [ai-fusion-video-web/components/dashboard/assistant/launcher.tsx:27-33](), [ai-fusion-video-web/components/dashboard/assistant/assistant-window.tsx:60-74](), [ai-fusion-video-web/components/dashboard/assistant/composer.tsx:59-123]()

#### 4.4 Settings Pages
Provides user-facing configuration panels for AI model providers, API keys, system settings, storage strategies, user profiles, and agent skills/MCP settings [ai-fusion-video-web/components/dashboard/app-header.tsx:28-69]().
*   For details, see [Settings Pages](#4.4).

Sources: [ai-fusion-video-web/components/dashboard/app-header.tsx:28-69]()

#### 4.5 API Client Layer
Encapsulates Axios-based communication modules, automatic auth token refresh interception, API definitions for projects, scripts, storyboards, assets, and proxy routing [ai-fusion-video-web/app/layout.tsx:46]().
*   For details, see [API Client Layer](#4.5).

Sources: [ai-fusion-video-web/app/layout.tsx:46]()

#### 4.6 Error Handling & Resilience (Frontend)
Provides robust React error boundaries (`ApplicationErrorBoundary`, `ClientErrorBoundary`), region fallbacks (`ErrorRegionFallback`), and toast-based API error classifiers (`toast-api-error`) [ai-fusion-video-web/app/(dashboard)/layout.tsx:16-19](), [ai-fusion-video-web/app/layout.tsx:9-10]().
*   For details, see [Error Handling & Resilience (Frontend)](#4.6).

Sources: [ai-fusion-video-web/app/(dashboard)/layout.tsx:16-19](), [ai-fusion-video-web/app/layout.tsx:9-10]()

#### 4.7 Shared UI Component Library
Contains reusable UI primitive components under `components/ui/` (such as button, select, checkbox, confirm-dialog, overlay scroll area) and theme provider setup using Tailwind CSS and OKLCH color variables [ai-fusion-video-web/app/globals.css:52-120](), [ai-fusion-video-web/app/layout.tsx:33-64]().
*   For details, see [Shared UI Component Library](#4.7).

Sources: [ai-fusion-video-web/app/globals.css:52-120](), [ai-fusion-video-web/app/layout.tsx:33-64]()

---

### Data Flow & State Management

The frontend bridges user interactions to backend services through Zustand state stores and Axios/SSE data channels.

```mermaid
graph LR
    subgraph "User Interface Layer"
        UI_Comp["React Components<br/>(ai-fusion-video-web/components/)"]
        ZustandStore["Zustand Stores<br/>(ai-fusion-video-web/lib/store/)"]
    end

    subgraph "Network Layer"
        AxiosClient["Axios API Client<br/>(ai-fusion-video-web/lib/api/)"]
        SSEStream["SSE Event Stream"]
    end

    subgraph "Backend Services"
        SpringBoot["Spring Boot Controllers"]
        AgentScope["AgentScope Runtime"]
    end

    UI_Comp -- "User Action" --> ZustandStore
    ZustandStore -- "Dispatch REST" --> AxiosClient
    AxiosClient -- "HTTP Request" --> SpringBoot
    AgentScope -- "Streaming Events" --> SSEStream
    SSEStream -- "Update State" --> ZustandStore
    ZustandStore -- "Re-render" --> UI_Comp
```
Sources: [ai-fusion-video-web/app/(dashboard)/layout.tsx:30-42](), [ai-fusion-video-web/components/dashboard/app-header.tsx:87-94]()

---

