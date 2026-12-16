<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 3 Frontend Clients and Shared Views · fetched 2026-11-19 -->

# Frontend Clients and Shared Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/desktop/.env.staging](apps/desktop/.env.staging)
- [apps/desktop/.gitignore](apps/desktop/.gitignore)
- [apps/desktop/electron.vite.config.ts](apps/desktop/electron.vite.config.ts)
- [apps/desktop/src/renderer/index.html](apps/desktop/src/renderer/index.html)
- [apps/desktop/src/renderer/src/globals.css](apps/desktop/src/renderer/src/globals.css)
- [apps/desktop/src/renderer/src/main.tsx](apps/desktop/src/renderer/src/main.tsx)
- [apps/desktop/tsconfig.json](apps/desktop/tsconfig.json)
- [apps/desktop/tsconfig.node.json](apps/desktop/tsconfig.node.json)
- [apps/mobile/.env.staging](apps/mobile/.env.staging)
- [apps/web/app/layout.tsx](apps/web/app/layout.tsx)
- [apps/web/components/google-analytics.test.tsx](apps/web/components/google-analytics.test.tsx)
- [apps/web/components/google-analytics.tsx](apps/web/components/google-analytics.tsx)
- [apps/web/config/google-analytics.test.ts](apps/web/config/google-analytics.test.ts)
- [apps/web/config/google-analytics.ts](apps/web/config/google-analytics.ts)
- [apps/web/lib/google-analytics.ts](apps/web/lib/google-analytics.ts)
- [deploy/helm/multica/templates/frontend.yaml](deploy/helm/multica/templates/frontend.yaml)
- [package.json](package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/ui/markdown/Markdown.tsx](packages/ui/markdown/Markdown.tsx)
- [packages/ui/markdown/index.ts](packages/ui/markdown/index.ts)
- [packages/ui/markdown/linkify.ts](packages/ui/markdown/linkify.ts)
- [packages/ui/markdown/markdown.css](packages/ui/markdown/markdown.css)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/views/editor/bubble-menu.tsx](packages/views/editor/bubble-menu.tsx)
- [packages/views/editor/extensions/index.ts](packages/views/editor/extensions/index.ts)
- [packages/views/editor/readonly-content.test.tsx](packages/views/editor/readonly-content.test.tsx)
- [packages/views/editor/readonly-content.tsx](packages/views/editor/readonly-content.tsx)
- [packages/views/editor/styles/prose.css](packages/views/editor/styles/prose.css)
- [packages/views/editor/utils/preprocess-links.test.ts](packages/views/editor/utils/preprocess-links.test.ts)
- [packages/views/editor/utils/preprocess.ts](packages/views/editor/utils/preprocess.ts)
- [packages/views/package.json](packages/views/package.json)
- [packages/views/rich-content/rich-table.tsx](packages/views/rich-content/rich-table.tsx)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



The Multica client tier is designed as a modular, high-performance frontend architecture spanning multiple surfaces, primarily the Next.js web application (`apps/web`) and the Electron desktop client (`apps/desktop`). It employs a layered monorepo structure managed by `pnpm` to maximize code reuse and consistency across platforms, while isolating concerns for maintainability and extensibility [pnpm-lock.yaml:1-14](), [apps/web/app/layout.tsx:1-171](), [packages/views/package.json:1-151](), [packages/core/package.json:1-146](), [packages/ui/package.json:1-77](). 

The overall frontend is composed of four key tiers:

| Tier                      | Description                                                    | Code Location                      |
|---------------------------|----------------------------------------------------------------|----------------------------------|
| **`apps/web`**            | Next.js App Router application handling SSR, routing, and global layout (`RootLayout`) | `apps/web/app/layout.tsx`         |
| **`packages/views`**      | Platform-agnostic React page components, shared UI patterns, rich text editor modules, i18n dictionaries | `packages/views`                  |
| **`packages/core`**       | Headless application logic: API clients (`ApiClient`), data stores (`Zustand`), TanStack Query hooks, business logic and validation | `packages/core`                   |
| **`packages/ui`**         | Design system primitives (`@multica/ui`), Tailwind CSS tokens (`tokens.css`), utility components | `packages/ui`                    |

Sources: [pnpm-lock.yaml:1-14](), [apps/web/app/layout.tsx:1-171](), [packages/views/package.json:1-151](), [packages/core/package.json:1-146](), [packages/ui/package.json:1-77]()

---

## 3.1. Authentication and Layout

Frontend authentication starts in the Next.js `RootLayout` [apps/web/app/layout.tsx:130-147](), which sets up key providers including theme, localization, and the core context wrappers responsible for API base URLs and WebSocket URLs configuration.

JWT-based authentication tokens are managed securely at this level and hydrated into global auth and workspace contexts, initializing user session state. Route protection guards prevent unauthorized access to workspace-scoped pages, redirecting users seamlessly to login or no-access views when necessary.

The application layout is composed of a dashboard shell featuring navigational elements like the collapsible and fully interactive `AppSidebar` [packages/views/layout/app-sidebar.tsx](), which dynamically computes workspace paths, renders active navigation states, and manages workspace and issue status data. Sidebar items also integrate with global state slices for chat, pins, and notifications.

For detailed implementation, see [Authentication and Layout](#3.1).

Sources: [apps/web/app/layout.tsx:130-147](), [packages/views/package.json:46-48]()

---

## 3.2. State Management and Stores

Multica's frontend state management combines the power of **TanStack Query** for server state with **Zustand** for local, client-only reactive state stores, ensuring smooth separation of concerns and consistency.

- **TanStack Query** manages caching, invalidation, and re-fetching for backend data entities: workspaces, issues, chat sessions, and more, via typed query keys and shared options [pnpm-lock.yaml:18-20]().
- **Zustand stores** encapsulate client state like authentication, active workspace, view preferences, quick-create UI state, recent issues cache, and chat control [pnpm-lock.yaml:108-110]().

Stores follow a naming and domain isolation pattern, with cross-store coordination for workflows such as workspace switching or cache patching to avoid infinite re-renders and stale data bugs.

For in-depth coverage, see [State Management and Stores](#3.2).

Sources: [pnpm-lock.yaml:18-110](), [packages/core/package.json:1-146]()

---

## 3.3. API Client and Real-time Sync

Communication with the backend employs a hybrid model combining a classic REST `ApiClient` and a bidirectional WebSocket `WSClient` residing in `packages/core/api` [packages/core/package.json:19-23](). 

The REST client enriches outgoing requests with the required authentication headers and validates responses at runtime with Zod schemas to enforce API contract integrity and guard against backend schema drift [pnpm-lock.yaml:105-107]().

For real-time updates, the WebSocket client listens for event streams and dispatches updates to cache patchers or invalidators which immediately update the TanStack Query cache, yielding real-time synchronization for issues, chats, notifications, and workspace events. The `useRealtimeSync` hook centralizes this logic.

See [API Client and Real-time Sync](#3.3) for technical details.

Sources: [pnpm-lock.yaml:105-107](), [packages/core/package.json:19-23]()

---

## 3.4. Rich Text Editor and Attachments UI

Editing of issues, comments, and autopilot instructions is powered by the **Tiptap** rich-text editor wrapped inside `packages/views/editor` [packages/views/package.json:16,79-99](). The primary editor component `ContentEditor` supports a wide range of rich Markdown features including:

- Mention suggestions and slash command extensions [packages/views/editor/extensions/index.ts:40-47]().
- Markdown paste processing and math rendering (LaTeX with KaTeX) [packages/views/editor/extensions/index.ts:54](), [packages/views/editor/readonly-content.test.tsx:101-121]().
- Mermaid diagram generation and syntax-highlighted code blocks [packages/views/editor/extensions/index.ts:24,63](), [packages/views/editor/readonly-content.test.tsx:72-79]().
- Specialized nodes for attachments with preview modals and download hooks [packages/views/editor/extensions/index.ts:58-59]().
- Consistent prose styling aligned with the overall design system [packages/views/editor/extensions/index.ts:19]().

Legacy callers for readonly rendering use the compatibility wrapper `ReadonlyContent` which forwards to a canonical shared `RichContent` module [packages/views/editor/readonly-content.tsx:32-46]().

For detailed editing features, see [Rich Text Editor and Attachments UI](#3.4).

Sources: [packages/views/package.json:16,79-99](), [packages/views/editor/readonly-content.tsx:32-46](), [packages/views/editor/extensions/index.ts:19-63](), [packages/views/editor/readonly-content.test.tsx:72-121]()

---

## 3.5. Design System, i18n and UI Lab

The visual and interaction design is encapsulated in `packages/ui`, which offers:

- **UI primitives**: accessible React components for common UI patterns including buttons, dialogs, tooltips, sidebar controls, etc. [packages/ui/package.json:12-14]().
- **Design tokens**: Tailwind CSS tokens defined under `tokens.css` to ensure consistent theming and spacing [packages/ui/package.json:29]().
- **Internationalization**: multiple language JSON dictionaries (`en`, `zh-Hans`, `ko`, `ja`, `fr`) are maintained in `packages/views/locales` with automatic parity tests to ensure UI text consistency [packages/views/package.json:65]().

Developers also have access to `apps/ui-lab`, a playground app for experimenting and visual testing UI components in isolation.

For further details, see [Design System, i18n and UI Lab](#3.5).

Sources: [packages/ui/package.json:12-29](), [packages/views/package.json:65]()

---

### Client Tier Architecture Diagram

```mermaid
graph TD
    subgraph "Next.js App [apps/web]"
        RootLayout["RootLayout (apps/web/app/layout.tsx)"]
        WebProviders["WebProviders (apps/web/components)"]
    end

    subgraph "Shared Views [packages/views]"
        AppSidebar["AppSidebar (packages/views/layout/app-sidebar.tsx)"]
        Editor["ContentEditor (packages/views/editor)"]
        ReadonlyContent["ReadonlyContent (packages/views/editor/readonly-content.tsx)"]
        ActorAvatar["ActorAvatar (packages/views/common/actor-avatar.tsx)"]
    end

    subgraph "Core Data Layer [packages/core]"
        ApiClient["ApiClient (packages/core/api/client.ts)"]
        WSClient["WSClient (packages/core/api/ws-client.ts)"]
        AuthStore["useAuthStore (packages/core/auth)"]
        WorkspaceStore["useWorkspaceStore (packages/core/workspace)"]
    end

    subgraph "Design System [packages/ui]"
        UIPrimitives["UI Primitives (packages/ui/components/ui)"]
        Tokens["Tailwind Tokens CSS (packages/ui/styles/tokens.css)"]
    end

    RootLayout --> WebProviders
    WebProviders --> AuthStore
    WebProviders --> WorkspaceStore
    AppSidebar --> AuthStore
    AppSidebar --> WorkspaceStore
    AppSidebar --> ApiClient
    Editor --> ApiClient
    ReadonlyContent --> ApiClient
    ActorAvatar --> UIPrimitives
    AppSidebar --> UIPrimitives
    UIPrimitives --> Tokens
```

Sources: [apps/web/app/layout.tsx:1-171](), [packages/views/package.json:1-151](), [packages/core/package.json:1-142](), [packages/ui/package.json:1-35](), [packages/views/editor/readonly-content.tsx:1-46]()

---

### Entity and State Mapping Diagram

```mermaid
classDiagram
    class NextWebEntry {
        +RootLayout()
        +WebProviders()
    }
    class SharedViewComponents {
        +AppSidebar()
        +ContentEditor()
        +ReadonlyContent()
        +ActorAvatar()
    }
    class CoreDataLayer {
        +ApiClient
        +WSClient
        +useAuthStore
        +useWorkspaceStore
    }
    class DesignSystemUI {
        +TailwindTokens
        +UIPrimitives
    }

    NextWebEntry --> SharedViewComponents : "Renders and orchestrates"
    SharedViewComponents --> CoreDataLayer : "Data queries and mutations"
    SharedViewComponents --> DesignSystemUI : "UI styling and primitives"
    CoreDataLayer --> DesignSystemUI : "Styling independent"
```

Sources: [apps/web/app/layout.tsx:1-171](), [packages/views/package.json:1-151](), [packages/core/package.json:1-142](), [packages/ui/package.json:1-35]()

---

This page serves as a parent overview for the frontend client codebase. For detailed technical descriptions and examples, please refer to the following child pages:
- [Authentication and Layout](#3.1) — Frontend auth flow: login page, JWT storage, AuthInitializer/CoreProvider, dashboard layout and guard, app sidebar, workspace hydration, no-access page.
- [State Management and Stores](#3.2) — TanStack Query keys/options plus Zustand stores (auth, workspace, view-store, quick-create, recent-issues, chat). Store conventions, cache coordinator, workspace-switch synchronization.
- [API Client and Real-time Sync](#3.3) — ApiClient (REST) and WSClient in packages/core/api, Zod schemas with defensive parsing, WS updaters, useRealtimeSync cache patching and invalidation.
- [Rich Text Editor and Attachments UI](#3.4) — Document packages/views/editor: Tiptap ContentEditor, readonly-content, extensions (mention suggestion, slash commands, markdown paste, math, mermaid, code blocks), attachment nodes, preview modals, download hooks, and prose styling.
- [Design System, i18n and UI Lab](#3.5) — packages/ui primitives and tokens.css, Tailwind v4 setup, packages/views/locales JSON dictionaries (en/zh-Hans/ko/ja/fr) and i18n parity tests, common components (actor avatar, pickers), and the apps/ui-lab component playground.

---

