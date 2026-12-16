<!-- source: DeepWiki mcp.deepwiki.com · repo inliver233/Ai-Novel · page 6 Frontend Architecture · fetched 2026-11-12 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/App.tsx
- frontend/src/components/atelier/GhostwriterIndicator.tsx
- frontend/src/components/atelier/MarkdownEditor.tsx
- frontend/src/components/layout/AppShell.tsx
- frontend/src/components/layout/appShellNavConfig.test.tsx
- frontend/src/components/layout/appShellNavConfig.tsx
- frontend/src/components/ui/ProgressBar.test.tsx
- frontend/src/components/ui/ProgressBar.tsx
- frontend/src/index.css
- frontend/src/lib/lazyImportRetry.ts
- frontend/src/lib/uiCopy.ts
- frontend/src/pages/LoginPage.tsx
- frontend/src/pages/RegisterPage.tsx
- frontend/src/pages/RouteErrorPage.tsx

</details>



The **ainovel** frontend is a modern React Single Page Application (SPA) designed for complex creative writing workflows. It emphasizes a "Paper-Ink" aesthetic, robust state management for long-form content, and a resilient routing system capable of handling background AI generation tasks.

## System Overview

The frontend communicates with the FastAPI backend via a RESTful API and Server-Sent Events (SSE) for real-time updates. The architecture is organized into several layers:

*   **Routing & Layout**: Managed by `react-router-dom`, featuring nested layouts and navigation guards.
*   **Provider Hierarchy**: A deep tree of React Contexts managing authentication, project state, and UI notifications.
*   **Design System**: A custom Tailwind-based system utilizing CSS variables for theme switching and motion tokens for animations.
*   **Service Layer**: Abstractions for API communication, local storage, and real-time event streaming.

### Code-to-System Mapping
The following diagram illustrates how core frontend concepts map to specific code entities.

**Frontend Entity Map**
```mermaid
graph TD
    subgraph "Navigation & Layout"
        A["AppShell Layout"] --> B["appShellNavConfig.tsx"]
        A --> C["App.tsx (Router)"]
        C --> D["AuthGuard.tsx"]
        C --> E["ProjectProviderGuard.tsx"]
    end

    subgraph "UI & Design"
        F["Paper-Ink Theme"] --> G["index.css"]
        H["Localization"] --> I["uiCopy.ts"]
        J["Components"] --> K["ProgressBar.tsx"]
        J --> L["MarkdownEditor.tsx"]
    end

    subgraph "Logic & State"
        M["Auth Context"] --> N["AuthContext.tsx"]
        O["Project State"] --> P["ProjectsContext.tsx"]
        Q["API Client"] --> R["apiClient.ts"]
    end
```
**Sources:** [frontend/src/App.tsx:1-13](), [frontend/src/components/layout/AppShell.tsx:1-27](), [frontend/src/lib/uiCopy.ts:1-20]().

---

## Routing, App Shell & Navigation

The application uses a centralized route table defined in `App.tsx` [frontend/src/App.tsx:154-213](). It employs **Lazy Loading** for all major pages to optimize initial bundle size, wrapped in a `importWithChunkRetry` utility to handle network failures during version deployments [frontend/src/lib/lazyImportRetry.ts:72-91]().

### Key Components:
*   **AuthGuard**: Protects private routes and redirects unauthenticated users to `/login` [frontend/src/App.tsx:166-168]().
*   **ProjectProviderGuard**: Ensures a valid `projectId` is present in the URL and loads the corresponding project context before rendering child pages [frontend/src/App.tsx:187-189]().
*   **AppShell**: The primary layout providing the sidebar navigation, project switcher, and theme toggles [frontend/src/components/layout/AppShell.tsx:170-203]().
*   **Navigation Groups**: Sidebar items are organized into functional groups: `workbench`, `view`, `aiConfig`, and `advancedDebug` [frontend/src/components/layout/appShellNavConfig.tsx:25-44]().

For details, see [Routing, App Shell & Navigation](#6.1).

**Sources:** [frontend/src/App.tsx:154-213](), [frontend/src/components/layout/AppShell.tsx:29-66](), [frontend/src/components/layout/appShellNavConfig.tsx:46-207]().

---

## Design System & UI Components

The visual identity is defined by the **Paper-Ink** theme, which uses a specific color palette (Canvas, Ink, Accent) to mimic the feel of traditional writing tools [frontend/src/index.css:40-77]().

### Design Architecture:
*   **CSS Variables**: All colors and fonts are controlled via `--theme-*` variables, supporting both light and dark modes [frontend/src/index.css:6-38]().
*   **Tailwind Components**: Common UI patterns are abstracted into classes like `.btn`, `.input`, and `.surface` [frontend/src/index.css:185-226]().
*   **Motion Tokens**: Standardized animation durations and easings are defined to ensure a consistent feel across the app [frontend/src/index.css:29-35]().
*   **Localization**: All user-facing strings are centralized in `UI_COPY`, facilitating easy translation and maintenance [frontend/src/lib/uiCopy.ts:1-53]().

For details, see [Design System & UI Components](#6.2).

**Sources:** [frontend/src/index.css:5-161](), [frontend/src/lib/uiCopy.ts:1-108](), [frontend/src/components/ui/ProgressBar.tsx:17-50]().

---

## State Management & Service Layer

State is managed through a combination of React Context for global concerns (Auth, Projects) and specialized stores for page-specific data (e.g., `chapterStore`).

### Service Patterns:
*   **apiClient**: A unified wrapper for `fetch` that handles authentication headers, error normalization, and request IDs [frontend/src/pages/LoginPage.tsx:7-9]().
*   **Real-time Updates**: The system uses `useProjectTaskEvents` to listen for backend task progress (like AI generation) via SSE [frontend/src/lib/uiCopy.ts:24-27]().
*   **Persistence**: User preferences, such as sidebar collapse state, are persisted to `localStorage` using specific keys [frontend/src/components/layout/AppShell.tsx:16-20]().

For details, see [State Management & Service Layer](#6.3).

**Sources:** [frontend/src/components/layout/AppShell.tsx:29-66](), [frontend/src/pages/LoginPage.tsx:44-58](), [frontend/src/lib/uiCopy.ts:68-70]().

---

## Component Interaction Diagram

This diagram shows the relationship between the top-level providers and the layout components.

**Provider & Layout Hierarchy**
```mermaid
graph TD
    subgraph "Root Contexts"
        A["AuthProvider"] --> B["ToastProvider"]
        B --> C["ConfirmProvider"]
    end

    subgraph "App Layout"
        C --> D["RouterProvider"]
        D --> E["AuthGuard"]
        E --> F["ProjectsProvider"]
        F --> G["AppShell"]
    end

    subgraph "Project Scoped"
        G --> H["ProjectProviderGuard"]
        H --> I["WritingPage"]
        H --> J["OutlinePage"]
    end
```
**Sources:** [frontend/src/App.tsx:4-10](), [frontend/src/App.tsx:154-213]().

---

## Child Pages

*   **[Routing, App Shell & Navigation](#6.1)**: Deep dive into `App.tsx` routes, navigation configurations, and layout components.
*   **[Design System & UI Components](#6.2)**: Detailed documentation of the Paper-Ink theme, Tailwind classes, and reusable UI components.
*   **[State Management & Service Layer](#6.3)**: Overview of hooks, contexts, and the API communication layer.

---

