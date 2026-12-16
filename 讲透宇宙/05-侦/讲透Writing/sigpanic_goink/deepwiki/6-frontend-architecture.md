<!-- source: DeepWiki mcp.deepwiki.com · repo sigpanic/goink · page 6 Frontend Architecture · fetched 2026-11-12 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/feat/v1.4.0/refactor-plan/02-workspaceview.md
- frontend/README.md
- frontend/eslint.config.js
- frontend/index.html
- frontend/package-lock.json
- frontend/package.json
- frontend/public/favicon.svg
- frontend/public/icons.svg
- frontend/src/App.tsx
- frontend/src/components/Markdown.css
- frontend/src/components/Markdown.tsx
- frontend/src/components/chat/MessageBubble.tsx
- frontend/src/components/shell/WindowControls.tsx
- frontend/src/i18n/locales/en.json
- frontend/src/i18n/locales/zh-CN.json
- frontend/src/index.css
- frontend/src/lib/queryErrorToast.ts
- frontend/src/lib/queryKeys.ts
- frontend/src/main.tsx
- frontend/src/views/InitView.tsx
- frontend/src/views/WorkspaceView.test.tsx
- frontend/src/views/WorkspaceView.tsx
- frontend/tsconfig.app.json

</details>



Goink's frontend is a high-performance desktop application built with **React 19**, **TypeScript**, and **Vite**, integrated with a Go backend via **Wails v2**. The architecture emphasizes predictable state management, atomic UI components using **shadcn/ui**, and a robust communication bridge with the Go runtime.

## High-Level Component Stack

The frontend follows a "Shell + Panel" pattern, where a central workspace manages routing and focus while specialized panels handle domain logic.

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **View Layer** | React 19 | Component-based UI with Concurrent Rendering. |
| **State** | Zustand | Global UI state (panels, focus, themes). |
| **Data Fetching** | TanStack Query v5 | Server state caching, auto-refetching, and CRUD mutations. |
| **Bridge** | Wails Bindings | Calling Go methods and receiving backend events. |
| **Styling** | Tailwind CSS 4 | Utility-first styling with OKLCH color space support. |
| **i18n** | i18next | Multi-language support (zh-CN, en). |

### Component Hierarchy Diagram
This diagram shows how the main application entry point delegates responsibilities to the workspace shell.

```mermaid
graph TD
    subgraph "App Layer [frontend/src/App.tsx]"
        A["App Component"] --> B{"IsInitialized?"}
        B -- "No" --> C["InitView"]
        B -- "Yes" --> D["WorkspaceView"]
    end

    subgraph "Shell Layer [frontend/src/views/WorkspaceView.tsx]"
        D --> E["ActivityBar"]
        D --> F["SidePanel"]
        D --> G["ContentPanel"]
        D --> H["StatusBar"]
        D --> I["WindowControls"]
    end

    subgraph "State Providers"
        J["QueryClientProvider"]
        K["TooltipProvider"]
        L["useThemeStore"]
    end

    A -.-> J
    A -.-> K
    D -.-> L
```
**Sources:** [frontend/src/App.tsx:15-87](), [frontend/src/views/WorkspaceView.tsx:74-143]()

## The Wails Bridge
The frontend interacts with the Go backend through generated bindings in `@/lib/wailsjs/go/app/App`.

*   **Commands:** Frontend calls backend methods (e.g., `GetNovels`, `CreateNovel`) which return Promises [frontend/src/views/WorkspaceView.test.tsx:60-73]().
*   **Initialization:** On startup, `App.tsx` calls `IsInitialized()` to determine if the user should see the setup screen (`InitView`) or the main workspace [frontend/src/App.tsx:21-35]().
*   **Platform Adaptation:** The `GetPlatform` call retrieves OS-specific paths and information to adjust the UI (e.g., hiding window controls on macOS) [frontend/src/views/InitView.tsx:97-100](), [frontend/src/components/shell/WindowControls.tsx]().

## State Management Strategy

Goink uses a dual-track state management system to separate UI-only state from persistent server data.

### 1. Global UI State (Zustand)
Zustand stores handle high-frequency UI updates and cross-component coordination without prop drilling.
*   `usePanelStore`: Tracks `activePanel`, `sidebarPanel`, and `sidebarClosed` [docs/feat/v1.4.0/refactor-plan/02-workspaceview.md:151-175]().
*   `useFocusStore`: Manages the `focusMap` for navigating to specific entities (characters, locations) from search results [docs/feat/v1.4.0/refactor-plan/02-workspaceview.md:177-185]().
*   `useThemeStore`: Manages light/dark mode and persistence [frontend/src/views/InitView.tsx:75]().

### 2. Server State (TanStack Query)
TanStack Query manages all data fetched from the Go backend. It uses a standardized `queryKeys` system to handle cache invalidation [frontend/src/lib/queryKeys.ts:1-3]().
*   **Automatic Error Handling:** A global middleware `queryErrorToast` subscribes to the query cache to show localized toast notifications whenever a background fetch fails [frontend/src/lib/queryErrorToast.ts:69-92]().

For details, see [State Management: Zustand Stores & TanStack Query](#6.2).

## Workspace Shell & Navigation

The `WorkspaceView` serves as the primary layout hub. It coordinates the `ActivityBar` (far left), `SidePanel` (collapsible list), and `ContentPanel` (main editor/viewer).

### Navigation Flow Diagram
This diagram bridges the "Natural Language" action of searching to the "Code Entity" updates in the stores.

```mermaid
sequenceDiagram
    participant U as User
    participant SP as SidePanel
    participant FS as useFocusStore
    participant PS as usePanelStore
    participant CV as CharacterListView

    U->>SP: Clicks Search Result (Character ID: 5)
    Note over SP: handleSearchNavigateEntity("characters", 5)
    SP->>FS: setFocusEntity("characters", 5)
    SP->>PS: setActivePanel("characters")
    PS-->>CV: Re-render (activePanel matches)
    FS-->>CV: focusId = 5 (via selector)
    Note over CV: useEffect: scroll to element with data-id="5"
```
**Sources:** [frontend/src/views/WorkspaceView.tsx:106-117](), [docs/feat/v1.4.0/refactor-plan/02-workspaceview.md:130-148]()

For details, see [Workspace Shell & Navigation](#6.1).

## Internationalization (i18n)
Goink uses `react-i18next` for localization. Language files are stored in `frontend/src/i18n/locales/`.
*   **Namespace structure:** Common terms (`common`), app-wide strings (`app`), and domain-specific sections (`chat`, `sidebar`, `workspace`) [frontend/src/i18n/locales/zh-CN.json:1-124]().
*   **Dynamic Fallbacks:** The system supports dynamic keys, such as mapping `queryKey` prefixes to error messages [frontend/src/lib/queryErrorToast.ts:10-55]().

## Theming
The application uses **Tailwind CSS 4** with CSS variables defined in `index.css`. It supports a sophisticated `oklch` color palette for both light and dark modes [frontend/src/index.css:27-182]().
*   **Theme Selection:** Handled during the initialization phase in `InitView` [frontend/src/views/InitView.tsx:133-173]().
*   **Markdown Styling:** Custom prose styles are applied to AI-generated content and editor previews [frontend/src/components/Markdown.css]().

## Testing Strategy
Frontend logic is tested using **Vitest** and **React Testing Library**.
*   **Mocking Wails:** The Wails bridge is mocked at the Vitest level to simulate backend responses [frontend/src/views/WorkspaceView.test.tsx:60-73]().
*   **State Reset:** Global stores (Zustand) are reset between tests to ensure isolation [frontend/src/views/WorkspaceView.test.tsx:27-35]().

---

## Child Pages
- [Workspace Shell & Navigation](#6.1) — Layout coordination and focus pipeline.
- [State Management: Zustand Stores & TanStack Query](#6.2) — Global state and data caching patterns.
- [Content Editor & Chapter Management](#6.3) — The tabbed editor and chapter workflows.
- [Chat Interface](#6.4) — Agent interaction, tool cards, and event streaming.

---

