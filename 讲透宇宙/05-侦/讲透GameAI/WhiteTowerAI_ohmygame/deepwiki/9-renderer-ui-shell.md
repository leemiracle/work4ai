<!-- source: DeepWiki mcp.deepwiki.com · repo WhiteTowerAI/ohmygame · page 9 Renderer UI Shell · fetched 2026-11-12 -->

# Renderer UI Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/renderer/app-sidebar.tsx
- src/renderer/app.tsx
- src/renderer/home.tsx
- src/renderer/icons.ts
- src/renderer/popover-placement.ts
- src/renderer/project-card.tsx
- src/renderer/projects.tsx
- src/renderer/routes.ts
- src/renderer/settings-page.tsx
- test/project-card.test.ts
- test/renderer-routes.test.ts

</details>



This page provides an overview of the React application shell for OhMyGame. The UI shell is responsible for hash-based routing [src/renderer/routes.ts:42-133](), application layout orchestration [src/renderer/app.tsx:38-46](), sidebar navigation and preferences [src/renderer/app-sidebar.tsx:41-114](), project management views [src/renderer/projects.tsx:40-80](), settings configuration [src/renderer/settings-page.tsx:42-103](), and design system primitives.

As a parent page, this document outlines the high-level architecture of the shell components and directs readers to specialized child pages for exhaustive technical details.

---

## 9.1 Routing, Home & Sidebar

For details, see [Routing, Home & Sidebar](#9.1).

The routing system parses URL hash fragments using `parseAppRoute` [src/renderer/routes.ts:42-133]() to determine the active application view, supporting sidebar pages, project workspaces, plugin builders, and settings sections. The default landing view is implemented by the `Home` component [src/renderer/home.tsx:36-59](), which provides prompt-based project creation, recent projects shelf management, and template entry points. 

Sidebar layout and collapsed preferences are synchronized via `useSidebarLayout` and stored in local persistence [src/renderer/app-sidebar.tsx:49-114](). Recent projects are published globally via `publishRecentProjects` to ensure immediate updates across navigation changes [src/renderer/app-sidebar.tsx:123-128]().

```mermaid
graph TD
  A["Hash Route Fragment"] --> B["parseAppRoute()"]
  B --> C["Home Component (home.tsx)"]
  B --> D["ProjectsPage (projects.tsx)"]
  B --> E["SettingsPage (settings-page.tsx)"]
  B --> F["ProjectShell (project-shell.js)"]
  
  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Route resolution mapping hash targets to code entities.*

Sources: [src/renderer/routes.ts:42-133](), [src/renderer/home.tsx:36-59](), [src/renderer/app-sidebar.tsx:41-114](), [src/renderer/app.tsx:38-46]()

---

## 9.2 ProjectShell & Workspace Panels

For details, see [ProjectShell & Workspace Panels](#9.2).

The `ProjectsPage` component renders project collections in grid or list layouts [src/renderer/projects.tsx:40-80](), backed by actions like renaming, duplication, archiving, and folder navigation managed in `useProjectMenu` [src/renderer/project-card.tsx:64-107](). When a project is opened, `ProjectShell` orchestrates workspace panels, SSE event subscriptions, file diff viewers, and project-level settings dialogs.

Sources: [src/renderer/projects.tsx:40-80](), [src/renderer/project-card.tsx:64-107](), [src/renderer/app.tsx:28-37]()

---

## 9.3 Design System, Theming & i18n

For details, see [Design System, Theming & i18n](#9.3).

The UI shell relies on a custom design system located under `src/renderer/ui/`, offering primitives such as `Button`, `DropdownMenu`, `Select`, `Switch`, and `Popover`. The application supports light and dark appearance modes [src/renderer/settings-page.tsx:14-18](), dynamic plugin themes [src/renderer/app.tsx:63-66](), and internationalization via translation helpers like `t()` [src/renderer/i18n.ts](). Icons are integrated from Solar Icons wrappers in `src/renderer/icons.ts` [src/renderer/icons.ts:1-125]().

```mermaid
graph TD
  A["Settings UI (settings-page.tsx)"] --> B["Appearance Settings"]
  B --> C["persistAppearance()"]
  B --> D["setChatFont()"]
  B --> E["setPluginTheme()"]
  C --> F["appearance.js"]
  D --> F
  E --> F
  
  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Theming and appearance state management flow.*

Sources: [src/renderer/settings-page.tsx:14-33](), [src/renderer/icons.ts:1-125](), [src/renderer/app.tsx:63-66]()

---

## 9.4 Settings, Network & Diagnostics

For details, see [Settings, Network & Diagnostics](#9.4).

The `SettingsPage` component renders structured configuration views across multiple sections defined in `SETTINGS_NAV` [src/renderer/settings-page.tsx:42-103](). These include general preferences [src/renderer/settings-page.tsx:107-122](), appearance, billing, notifications, provider settings (`ModelsSettings`), agent configurations (`AgentsSettings`), network/proxy controls, and diagnostics export hooks (`exportDiagnostics`) [src/renderer/settings-page.tsx:26]().

Sources: [src/renderer/settings-page.tsx:42-103](), [src/renderer/routes.ts:12]()

---

