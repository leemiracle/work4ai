<!-- source: DeepWiki mcp.deepwiki.com · repo waooAI/waoowaoo · page 6 Frontend Application · fetched 2026-11-12 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/canvas-node.md
- docs/architecture/modules/product-shell.md

</details>



The **waoowaoo** frontend is a high-performance, locale-aware Next.js application designed to provide a cinematic user experience. Built with **React 19** and **Next.js 15**, it utilizes a custom "Glass UI" design system to create a professional, immersive workspace for AI-driven creative production.

This page provides a high-level overview of the frontend application, covering its core architecture, key feature modules, shared components, and the HTTP API surface it consumes. Detailed explanations for each area are provided in linked child pages.

### Core Frontend Architecture

The frontend is structured around **locale-aware routing** using `next-intl`, ensuring all UI elements and AI prompts are consistent with the user's language preferences [docs/architecture/modules/product-shell.md:16-17](). The application uses Next.js's App Router for navigation and data fetching.

```mermaid
graph TD
    subgraph "Next.js App Router [src/app]"
        R["[locale] Root Layout"] --> H["/home (Creation Center)"]
        R --> W["/workspace/[projectId] (Project Workspace)"]
        R --> AH["/workspace/asset-hub (Global Assets)"]
        R --> P["/profile (User Settings)"]
        R --> A["/api/* (API Routes)"]
    end

    subgraph "Data & State Management"
        Session["NextAuth Session"]
        ReactQuery["React Query (src/lib/query)"]
        SSE["Server-Sent Events (src/lib/sse)"]
    end

    H --> "Project Creation"
    W --> "Canvas & Assistant"
    AH --> "Asset Management"
    P --> "User Settings & Auth"
    A --> "Backend Services"

    style H stroke-width:2px
    style W stroke-width:2px
    style AH stroke-width:2px
    style P stroke-width:2px
    style A stroke-width:2px
```
**Sources:** [src/app/[locale]/layout.tsx:1-20](), [src/i18n/navigation.ts:1-4](), [src/lib/query/index.ts:1-10](), [src/lib/sse/index.ts:1-10]()

---

### Feature Areas

#### Project Workspace & Canvas
The core production environment where users interact with their creative projects. This module manages the visual canvas, which is a spatial projection of the `WorkspaceResource` file tree [docs/architecture/modules/canvas-node.md:6-7](). It handles node identity, layout persistence, and direct actions on resources.
*   **Key Components:** `ProjectWorkspace`, `WorkspaceProvider`.
*   **For details, see [Project Workspace & Canvas](#6.1).**
*   **Sources:** [src/features/project-workspace/ProjectWorkspace.tsx:1-50](), [src/features/project-workspace/WorkspaceProvider.tsx:1-30]()

#### Assistant UI & SSE Streaming
This section covers the user interface for interacting with the AI assistant within the workspace. It details how Server-Sent Events (SSE) are used for real-time progress rendering, and the UI flows for user approvals and interruptions during agent execution.
*   **Key Components:** Components within `src/features/project-workspace/workspace-assistant`.
*   **For details, see [Assistant UI & SSE Streaming](#6.2).**
*   **Sources:** [src/lib/sse/index.ts:1-10](), [src/app/api/sse/route.ts:1-20]()

#### Shared Components, Hooks & Data Layer
This module encompasses the reusable UI components, custom React hooks, and the data fetching/caching mechanisms used throughout the application. It includes the design system's UI primitives, shared media components, navigation elements, and React Query hooks for data management.
*   **Key Directories:** `src/components`, `src/hooks`, `src/contexts`, `src/lib/query`.
*   **For details, see [Shared Components, Hooks & Data Layer](#6.3).**
*   **Sources:** [src/components/ui/button.tsx:1-20](), [src/hooks/use-debounce.ts:1-15](), [src/lib/query/project-queries.ts:1-30]()

#### Home, Auth & Profile Pages
This section describes the application's entry points and user management interfaces. It covers the home page (creation center), user authentication via NextAuth.js, the user profile page for settings and configurations, legal/landing pages, and the mechanism for locale switching.
*   **Key Logic:** `src/lib/home` for project creation, NextAuth for authentication.
*   **For details, see [Home, Auth & Profile Pages](#6.4).**
*   **Sources:** [src/app/[locale]/home/page.tsx:1-50](), [src/lib/auth/index.ts:1-10](), [src/app/[locale]/profile/page.tsx:1-50]()

#### HTTP API Surface
This covers the entire catalog of API routes exposed by the Next.js application, located under `src/app/api`. These routes serve as the primary interface for the frontend to interact with backend services, covering operations related to projects, assistants, tasks, resources, assets, and more. It also details the API authentication and error handling contracts.
*   **Key Directory:** `src/app/api`.
*   **For details, see [HTTP API Surface](#6.5).**
*   **Sources:** [src/app/api/projects/route.ts:1-20](), [src/lib/api-auth.ts:1-20](), [src/lib/http/api-errors.ts:1-15]()

---

### Frontend-to-Backend Interaction Overview

The frontend interacts with the backend primarily through its own Next.js API routes, which then delegate to various backend services. Server-Sent Events (SSE) are used for real-time updates from the assistant.

```mermaid
graph TD
    User["User Interaction"] --> FrontendApp["Next.js Frontend Application"]

    subgraph "Frontend Application (src/app)"
        FrontendApp --> API_Routes["HTTP API Routes (src/app/api/*)"]
        FrontendApp --> SSE_Client["SSE Client (src/lib/sse)"]
    end

    API_Routes --> BackendServices["Backend Services (e.g., Operations, AI Runtime)"]
    BackendServices --> SSE_Server["SSE Server (via /api/sse)"]
    SSE_Server --> SSE_Client

    subgraph "Key API Route Categories"
        API_Routes --> Projects["/api/projects"]
        API_Routes --> Assistant["/api/assistant"]
        API_Routes --> Tasks["/api/tasks"]
        API_Routes --> Resources["/api/resources"]
        API_Routes --> Assets["/api/assets"]
        API_Routes --> Operations["/api/operations"]
        API_Routes --> SSE_API["/api/sse"]
    end
```
**Sources:** [src/app/api/projects/route.ts:1-20](), [src/app/api/assistant/route.ts:1-20](), [src/app/api/tasks/route.ts:1-20](), [src/app/api/resources/route.ts:1-20](), [src/app/api/assets/route.ts:1-20](), [src/app/api/operations/route.ts:1-20](), [src/app/api/sse/route.ts:1-20]()

---

