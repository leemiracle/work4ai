<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · page 3 Frontend Application · fetched 2026-11-19 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/AppRoot.tsx](apps/web/src/AppRoot.tsx)
- [apps/web/src/appInit.tsx](apps/web/src/appInit.tsx)
- [apps/web/src/appearanceFonts.browser.test.ts](apps/web/src/appearanceFonts.browser.test.ts)
- [apps/web/src/appearanceFonts.ts](apps/web/src/appearanceFonts.ts)
- [apps/web/src/branding.logic.ts](apps/web/src/branding.logic.ts)
- [apps/web/src/browser/BrowserProfileReporter.test.ts](apps/web/src/browser/BrowserProfileReporter.test.ts)
- [apps/web/src/browser/BrowserProfileReporter.ts](apps/web/src/browser/BrowserProfileReporter.ts)
- [apps/web/src/browser/ServerBrowserSurface.browser.test.tsx](apps/web/src/browser/ServerBrowserSurface.browser.test.tsx)
- [apps/web/src/browser/ServerBrowserSurface.tsx](apps/web/src/browser/ServerBrowserSurface.tsx)
- [apps/web/src/browser/browserViewportActions.test.ts](apps/web/src/browser/browserViewportActions.test.ts)
- [apps/web/src/browser/browserViewportActions.ts](apps/web/src/browser/browserViewportActions.ts)
- [apps/web/src/browser/useBrowserViewportResize.ts](apps/web/src/browser/useBrowserViewportResize.ts)
- [apps/web/src/browserFaviconStore.test.ts](apps/web/src/browserFaviconStore.test.ts)
- [apps/web/src/browserFaviconStore.ts](apps/web/src/browserFaviconStore.ts)
- [apps/web/src/browserHistoryStore.test.ts](apps/web/src/browserHistoryStore.test.ts)
- [apps/web/src/browserHistoryStore.ts](apps/web/src/browserHistoryStore.ts)
- [apps/web/src/components/AppSidebarLayout.tsx](apps/web/src/components/AppSidebarLayout.tsx)
- [apps/web/src/components/Sidebar.drag.test.ts](apps/web/src/components/Sidebar.drag.test.ts)
- [apps/web/src/components/Sidebar.drag.ts](apps/web/src/components/Sidebar.drag.ts)
- [apps/web/src/components/Sidebar.motion.ts](apps/web/src/components/Sidebar.motion.ts)
- [apps/web/src/components/SidebarStageBackdrop.tsx](apps/web/src/components/SidebarStageBackdrop.tsx)
- [apps/web/src/components/settings/FontFamilyPicker.tsx](apps/web/src/components/settings/FontFamilyPicker.tsx)
- [apps/web/src/components/settings/SettingsSidebarNav.composition.browser.test.tsx](apps/web/src/components/settings/SettingsSidebarNav.composition.browser.test.tsx)
- [apps/web/src/components/settings/SettingsSidebarNav.tsx](apps/web/src/components/settings/SettingsSidebarNav.tsx)
- [apps/web/src/components/settings/settingsSectionNavigation.ts](apps/web/src/components/settings/settingsSectionNavigation.ts)
- [apps/web/src/components/sidebar/SidebarChrome.tsx](apps/web/src/components/sidebar/SidebarChrome.tsx)
- [apps/web/src/components/sidebar/routeReveal.browser.test.tsx](apps/web/src/components/sidebar/routeReveal.browser.test.tsx)
- [apps/web/src/components/sidebar/routeReveal.ts](apps/web/src/components/sidebar/routeReveal.ts)
- [apps/web/src/components/ui/sidebar.browser.test.tsx](apps/web/src/components/ui/sidebar.browser.test.tsx)
- [apps/web/src/components/ui/sidebar.tsx](apps/web/src/components/ui/sidebar.tsx)
- [apps/web/src/hooks/useLocalStorage.ts](apps/web/src/hooks/useLocalStorage.ts)
- [apps/web/src/hooks/useSettings.ts](apps/web/src/hooks/useSettings.ts)
- [apps/web/src/routeTree.gen.ts](apps/web/src/routeTree.gen.ts)
- [apps/web/src/routes/__root.tsx](apps/web/src/routes/__root.tsx)
- [apps/web/src/state/environments.ts](apps/web/src/state/environments.ts)
- [docs/internals/overview.md](docs/internals/overview.md)
- [packages/client-runtime/src/preview/serverBrowserStream.test.ts](packages/client-runtime/src/preview/serverBrowserStream.test.ts)
- [packages/client-runtime/src/preview/serverBrowserStream.ts](packages/client-runtime/src/preview/serverBrowserStream.ts)
- [packages/client-runtime/src/state/sharedSettings.test.ts](packages/client-runtime/src/state/sharedSettings.test.ts)
- [packages/client-runtime/src/state/sharedSettings.ts](packages/client-runtime/src/state/sharedSettings.ts)
- [scripts/scenarios/first-send-keeps-sidebar-scroll.e2e.ts](scripts/scenarios/first-send-keeps-sidebar-scroll.e2e.ts)

</details>



The frontend application is a React-based single-page application (SPA) serving as the user interface for T3Code. It renders the chat interface, manages client-side state, handles user interactions, and communicates with the backend server via WebSocket and HTTP protocols. The frontend supports dual deployment models as both a web SPA and an Electron desktop wrapper [apps/web/src/main.tsx:1-28]().

This page provides a high-level overview of the React frontend's architecture, component organization, routing strategies, and state management approach. Detailed technical specifications for each UI subsystem are maintained in their respective child pages.

Sources: [apps/web/src/main.tsx:1-28]()

---

## Frontend Subsystems and Child Pages

The frontend architecture is modularized into discrete UI subsystems, each detailed in a dedicated child page:

- **Chat Interface & State Management (#3.1)** — Covers core chat UI elements like `ChatView`, message timeline rendering, chat input composer, draft persistence, session state derivation, optimistic updates versus server acknowledgements, work log generation, pending approvals, and the sidebar thread lifecycle.
- **Diff & Code Review Interface (#3.2)** — Focuses on `DiffPanel` and diff rendering, including turn-based diffs, working tree and branch scopes, worker pool parsing and syntax highlighting, virtualized rendering, markdown file-link resolution, and file browser/preview panels.
- **Git Integration UI (#3.3)** — Summarizes client-side Git UI components and coordination with backend VCS services. Links to child sections for the [Branch Toolbar](#3.3.1), [Git Actions Control](#3.3.2), and [Pull Request Review UI](#3.3.3).
- **Terminal Integration (#3.4)** — Details terminal rendering and interaction via `ThreadTerminalDrawer`, supporting xterm/ghostty-based rendering, multi-terminal management, grouping, split/new actions, terminal context capturing for chat, and WASM rendering bindings via `libghostty-vt`.
- **Settings & Configuration (#3.5)** — Explains the app settings system spanning themes, timestamp formatting, custom model/provider instances, local persistence, settings routes, layout, and desktop update management [apps/web/src/hooks/useSettings.ts:1-65]().
- **Usage, Models & Provider Pickers (#3.6)** — Covers client-side usage dashboards, API provider and model selectors, traits pickers, context window meters, and load-balancing UI views.
- **Command Palette, Navigation & Shell Chrome (#3.7)** — Covers command palette search, sidebar chrome/layout (`SidebarChromeHeader`), routes, root providers, toasts (`ToastProvider`), project scripts, and chat headers [apps/web/src/components/sidebar/SidebarChrome.tsx:43-94](), [apps/web/src/components/ui/toast.tsx:131-141]().

Sources: [apps/web/src/hooks/useSettings.ts:1-65](), [apps/web/src/components/sidebar/SidebarChrome.tsx:43-94](), [apps/web/src/components/ui/toast.tsx:131-141]()

---

## Technology Stack

| Technology            | Purpose                          | Key Files / References                                   |
|-----------------------|---------------------------------|---------------------------------------------------------|
| **React**             | UI Framework                    | Core components and hooks [apps/web/src/main.tsx:1-57]() |
| **TanStack Router**   | File-based routing              | Route declarations [apps/web/src/routes/__root.tsx:63-114]() |
| **Effect Atom**        | Reactive client state management | Reactive state atoms and client runtime state [apps/web/src/components/AppSidebarLayout.tsx:1-66]() |
| **Tailwind CSS**       | Styling and layout utilities    | Global styles and utilities [apps/web/index.html:1-25]() |
| **Effect Schema**      | Validation and type safety      | Data schemas and validation contracts [apps/web/src/components/ui/sidebar.tsx:20-25]() |

Sources: [apps/web/src/main.tsx:1-57](), [apps/web/src/routes/__root.tsx:63-114](), [apps/web/src/components/AppSidebarLayout.tsx:1-66](), [apps/web/index.html:1-25](), [apps/web/src/components/ui/sidebar.tsx:20-25]()

---

## Application Architecture

The React frontend is architected as a layered, modular SPA that integrates routing shells, layout primitives, interactive UI components, and reactive state stores.

### UI to Code Entity Map

Diagram: Frontend UI Architecture Mapping
```mermaid
graph TD
    subgraph Routing ["TanStack Router & Shell"]
      RootRoute["RootRoute<br/>apps/web/src/routes/__root.tsx"]
      AppSidebarLayout["AppSidebarLayout<br/>apps/web/src/components/AppSidebarLayout.tsx"]
    end
    
    subgraph State ["Atoms & Stores"]
      ServerKeybindingsAtom["primaryServerKeybindingsAtom<br/>apps/web/src/components/AppSidebarLayout.tsx"]
      RightPanelStore["useRightPanelStore<br/>apps/web/src/components/AppSidebarLayout.tsx"]
      TerminalUiStore["useTerminalUiStateStore<br/>apps/web/src/components/AppSidebarLayout.tsx"]
    end
    
    subgraph Components ["React Components"]
      SidebarProvider["SidebarProvider<br/>apps/web/src/components/ui/sidebar.tsx"]
      SidebarChromeHeader["SidebarChromeHeader<br/>apps/web/src/components/sidebar/SidebarChrome.tsx"]
      ToastProvider["ToastProvider<br/>apps/web/src/components/ui/toast.tsx"]
    end
    
    RootRoute -->|renders| AppSidebarLayout
    AppSidebarLayout -->|contains| SidebarProvider
    AppSidebarLayout -->|contains| SidebarChromeHeader
    RootRoute -->|contains| ToastProvider
    AppSidebarLayout -->|reads| ServerKeybindingsAtom
    AppSidebarLayout -->|reads| RightPanelStore
    AppSidebarLayout -->|reads| TerminalUiStore
```

This diagram maps user-facing route entry points to core layout components, navigation containers, and state atoms. For details, see [Chat Interface & State Management](#3.1) and [Settings & Configuration](#3.5).

Sources: [apps/web/src/routes/__root.tsx:63-142](), [apps/web/src/components/AppSidebarLayout.tsx:1-66](), [apps/web/src/components/ui/sidebar.tsx:177-205](), [apps/web/src/components/sidebar/SidebarChrome.tsx:43-94](), [apps/web/src/components/ui/toast.tsx:131-141]()

---

### Subsystem Mapping: Natural Language to Code Entities

Diagram: Subsystem to Code Entity Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
      ChatViewSession["AI Chat Timeline & Composer"]
      DiffReview["Code Diff & Review Links"]
      SidebarNavigation["Sidebar Navigation & Chrome"]
      AppSettingsSystem["Settings Persistence & Hooks"]
    end
    
    subgraph "Code Entity Space"
      ChatRouteLayout["ChatRouteLayout<br/>apps/web/src/routes/_chat.tsx"]
      PullRequestLinkPreview["PullRequestLinkPreview<br/>apps/web/src/components/pullRequest/PullRequestLinkPreview.tsx"]
      SidebarChromeHeader["SidebarChromeHeader<br/>apps/web/src/components/sidebar/SidebarChrome.tsx"]
      UseSettings["persistClientSettingsPatch<br/>apps/web/src/hooks/useSettings.ts"]
    end
    
    ChatViewSession --> ChatRouteLayout
    DiffReview --> PullRequestLinkPreview
    SidebarNavigation --> SidebarChromeHeader
    AppSettingsSystem --> UseSettings
```

This diagram bridges high-level user subsystems to their underlying implementation files. Chat route handling is managed by `_chat.tsx`, pull request previews use `PullRequestLinkPreview.tsx`, sidebar top headers use `SidebarChrome.tsx`, and configuration/settings persistence relies on `useSettings.ts`.

Sources: [apps/web/src/routes/_chat.tsx:18-46](), [apps/web/src/components/pullRequest/PullRequestLinkPreview.tsx:32-152](), [apps/web/src/components/sidebar/SidebarChrome.tsx:43-94](), [apps/web/src/hooks/useSettings.ts:190-195]()

---

## Core Layout and Shell

The frontend UI employs a flexible, responsive split-layout architecture designed for desktop and mobile runtimes:

- **Root Route (`apps/web/src/routes/__root.tsx`)** — Establishes the application shell context, global toast providers, authentication gates, and bootstrap coordinators [apps/web/src/routes/__root.tsx:63-140]().
- **Application Layout (`apps/web/src/components/AppSidebarLayout.tsx`)** — Manages responsive sidebar sizing, workspace control bar positioning, and navigation command registrations [apps/web/src/components/AppSidebarLayout.tsx:34-66]().
- **Sidebar Chrome & Primitives (`apps/web/src/components/ui/sidebar.tsx`)** — Implements the collapsible sidebar component hierarchy (`SidebarProvider`, `Sidebar`, `SidebarContent`), supporting cookie-persisted state, custom resize handles, and environment stage identification badges [apps/web/src/components/ui/sidebar.tsx:135-175]().
- **Sidebar Chrome Header (`apps/web/src/components/sidebar/SidebarChrome.tsx`)** — Renders environment identification badges, drag regions for desktop window management, and history navigation buttons [apps/web/src/components/sidebar/SidebarChrome.tsx:43-94]().

Sources: [apps/web/src/routes/__root.tsx:63-140](), [apps/web/src/components/AppSidebarLayout.tsx:34-66](), [apps/web/src/components/ui/sidebar.tsx:135-175](), [apps/web/src/components/sidebar/SidebarChrome.tsx:43-94]()

---

## State Management Overview

Client-side state management combines reactive atoms, lightweight stores, and controlled local persistence:

- **Effect Atoms** — Power persistent, type-safe reactive state linked directly to RPC subscriptions and backend entity streams.
- **Zustand UI Stores** — Manage ephemeral UI transient states, such as right panel visibility (`useRightPanelStore`), terminal UI states (`useTerminalUiStateStore`), and sidebar open/collapse state via external stores [apps/web/src/components/ui/sidebar.tsx:135-175]().
- **Draft & Composer Persistence** — Preserves chat inputs, attachments, and session editing states across route changes and navigation actions.
- **Client Settings Hydration (`apps/web/src/hooks/useSettings.ts`)** — Manages asynchronous retrieval and reactive persistence of user configuration, syncing patches back to local storage and backend endpoints [apps/web/src/hooks/useSettings.ts:132-195]().

For detailed store architecture and action handling, see [Chat Interface & State Management](#3.1).

Sources: [apps/web/src/components/ui/sidebar.tsx:135-175](), [apps/web/src/hooks/useSettings.ts:132-195]()

---

## See Also — Child Pages

- [Chat Interface & State Management](#3.1)
- [Diff & Code Review Interface](#3.2)
- [Git Integration UI](#3.3)
  - [Branch Toolbar](#3.3.1)
  - [Git Actions Control](#3.3.2)
  - [Pull Request Review UI](#3.3.3)
- [Terminal Integration](#3.4)
- [Settings & Configuration](#3.5)
- [Usage, Models & Provider Pickers](#3.6)
- [Command Palette, Navigation & Shell Chrome](#3.7)

---

**Sources:**  
[apps/web/src/main.tsx:1-28](),  
[apps/web/src/routes/__root.tsx:63-140](),  
[apps/web/src/components/AppSidebarLayout.tsx:34-66](),  
[apps/web/src/components/ui/sidebar.tsx:135-175](),  
[apps/web/src/components/sidebar/SidebarChrome.tsx:43-94](),  
[apps/web/src/hooks/useSettings.ts:132-195]()

---

