<!-- source: DeepWiki mcp.deepwiki.com · repo omnigent-ai/omnigent · page 7 Web Frontend (ap-web) · fetched 2026-11-19 -->

# Web Frontend (ap-web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/browser_ui/chat/test_session_grid.py](tests/browser_ui/chat/test_session_grid.py)
- [tests/e2e_ui/mobile/test_side_chat_keyboard.py](tests/e2e_ui/mobile/test_side_chat_keyboard.py)
- [web/src/App.test.tsx](web/src/App.test.tsx)
- [web/src/App.tsx](web/src/App.tsx)
- [web/src/components/theme/ThemeProvider.tsx](web/src/components/theme/ThemeProvider.tsx)
- [web/src/components/theme/useResolvedThemeMode.ts](web/src/components/theme/useResolvedThemeMode.ts)
- [web/src/components/ui/sonner.tsx](web/src/components/ui/sonner.tsx)
- [web/src/embed.test.tsx](web/src/embed.test.tsx)
- [web/src/embed.tsx](web/src/embed.tsx)
- [web/src/extensions/services/useExtensionHostServices.ts](web/src/extensions/services/useExtensionHostServices.ts)
- [web/src/grid/GridSessionPane.test.tsx](web/src/grid/GridSessionPane.test.tsx)
- [web/src/grid/GridSessionPane.tsx](web/src/grid/GridSessionPane.tsx)
- [web/src/grid/GridSessionsContext.test.tsx](web/src/grid/GridSessionsContext.test.tsx)
- [web/src/grid/GridSessionsContext.tsx](web/src/grid/GridSessionsContext.tsx)
- [web/src/grid/GridWorkspace.tsx](web/src/grid/GridWorkspace.tsx)
- [web/src/lib/embedded.tsx](web/src/lib/embedded.tsx)
- [web/src/lib/host.ts](web/src/lib/host.ts)
- [web/src/main.tsx](web/src/main.tsx)
- [web/src/shell/AppShell.pullRequestTabVisibility.test.tsx](web/src/shell/AppShell.pullRequestTabVisibility.test.tsx)
- [web/src/shell/MobilePanelDrawer.test.tsx](web/src/shell/MobilePanelDrawer.test.tsx)
- [web/src/shell/MobilePanelDrawer.tsx](web/src/shell/MobilePanelDrawer.tsx)
- [web/src/shell/sidebarStyles.ts](web/src/shell/sidebarStyles.ts)
- [web/vite.embed.config.ts](web/vite.embed.config.ts)

</details>



## Purpose and scope

The `web/` directory contains Omnigent’s React/TypeScript interface: a standalone application and an embeddable app entry point. At a high level, the frontend connects page routing and shared providers to the application shell, chat and workspace UI, client-side state, and platform-specific integrations. This parent page maps those areas; implementation details are covered in the child pages. [web/src/main.tsx:1-19](), [web/src/embed.tsx:1-26]()

Sources: [web/src/main.tsx:1-19](), [web/src/embed.tsx:1-26]()

## Frontend structure

`main.tsx` is the standalone entry point. It creates the React root and installs shared providers for routing, queries, capabilities, theming, session updates, and extensions. [web/src/main.tsx:1-195]() `embed.tsx` provides an alternative entry point for rendering the app inside a host React tree, with host-configurable routing and transport. [web/src/embed.tsx:3-19](), [web/src/embed.tsx:90-124]()

`AppShell` is the central UI layout component. It brings together navigation, the chat header, and workspace panels; `WorkspacePanel` groups workspace-oriented views such as files, search, terminals, pull requests, and subagents. The shell adjusts how sidebars and panels are presented for mobile layouts. [web/src/App.tsx:13](), [web/src/App.tsx:117-120](), [web/src/grid/GridSessionPane.tsx:57-71]()

**Diagram: Frontend entry points and shell**

```mermaid
graph LR
    subgraph "Entry points"
        Main["web/src/main.tsx"]
        Embed["web/src/embed.tsx"]
    end
    subgraph "Application UI"
        App["web/src/App.tsx"]
        AppShell["web/src/shell/AppShell.tsx"]
        ChatHeader["web/src/shell/ChatHeader.tsx"]
        WorkspacePanel["web/src/shell/WorkspacePanel.tsx"]
    end
    Main --> App
    Embed --> App
    App --> AppShell
    AppShell --> ChatHeader
    AppShell --> WorkspacePanel
```

Sources: [web/src/main.tsx:1-195](), [web/src/embed.tsx:3-19](), [web/src/embed.tsx:90-124](), [web/src/App.tsx:13](), [web/src/App.tsx:117-120](), [web/src/grid/GridSessionPane.tsx:57-71]()

## Pages & Application Shell

`AppShell` provides the shared layout around routed content and coordinates the sidebar, `ChatHeader`, and workspace UI. The header presents session context and actions; the workspace panel collects tools for working with files, terminals, and related session views. The child page covers the main pages, routing, navigation, and shell behavior in detail. [web/src/App.tsx:13](), [web/src/App.tsx:117-120](), [web/src/grid/GridSessionPane.tsx:57-71]()

For details, see [Pages & Application Shell](#7.1).

Sources: [web/src/App.tsx:13](), [web/src/App.tsx:117-120](), [web/src/grid/GridSessionPane.tsx:57-71]()

## Chat Shell & Editor Components

The chat experience sits within the application shell, with `ChatHeader` providing session-level controls and `WorkspacePanel` hosting the adjoining workspace views. The `WorkspacePanel` includes file viewing, file lists, content search, terminal, browser, pull-request, and subagent components. The child page covers transcript rendering, the composer, approval and editor components, and the detailed panel behavior. [web/src/grid/GridSessionPane.tsx:57-71]()

For details, see [Chat Shell & Editor Components](#7.2).

Sources: [web/src/grid/GridSessionPane.tsx:57-71]()

## Hooks & State Management

The frontend combines shared providers with hooks and stores. The standalone entry point creates a TanStack Query client and initializes `chatStore` with that client; the embed entry point creates its own query client. [web/src/main.tsx:43-58](), [web/src/embed.tsx:81-84]() The app also installs `SessionUpdatesProvider` and `QueueFlushProvider` in its provider stack. [web/src/main.tsx:13-15]() `AppShell` consumes hooks for session, workspace, and panel-related state. The child page covers the individual stores, hooks, and update flows. [web/src/shell/AppShell.pullRequestTabVisibility.test.tsx:29-59]()

For details, see [Hooks & State Management](#7.3).

Sources: [web/src/main.tsx:13-15](), [web/src/main.tsx:43-58](), [web/src/embed.tsx:81-84](), [web/src/shell/AppShell.pullRequestTabVisibility.test.tsx:29-59]()

## Theming & Component Library

`index.css` imports Tailwind, shadcn’s Tailwind stylesheet, generated theme palettes, and shared font assets; it defines UI tokens such as foreground, background, borders, status colors, and radii. [web/src/main.tsx:36]() The standalone entry point applies saved custom themes and palettes before rendering. [web/src/main.tsx:111-112]() The UI also uses shared components such as buttons, menus, tabs, and tooltips. [web/src/components/ui/tooltip.tsx](), [web/src/components/ui/sonner.tsx]()

For details, see [VS Code Extension & Theming](#7.5).

Sources: [web/src/main.tsx:36](), [web/src/main.tsx:111-112](), [web/src/components/ui/tooltip.tsx](), [web/src/components/ui/sonner.tsx]()

## Desktop and Mobile Shells

The web UI includes platform detection and native-bridge integration points. `main.tsx` applies native insets and platform-specific setup before mounting the router. [web/src/main.tsx:22-24](), [web/src/main.tsx:83-92]() The embed entry point separately describes rendering within a host application. [web/src/embed.tsx:3-19]() Mobile-specific components like `MobilePanelDrawer` handle responsive layouts and native keyboard insets. [web/src/shell/MobilePanelDrawer.tsx:1-130]() The child page covers the Electron, iOS, and Android wrappers and their native integration.

For details, see [Electron Desktop App, iOS Shell & Android Shell](#7.4).

Sources: [web/src/main.tsx:22-24](), [web/src/main.tsx:83-92](), [web/src/embed.tsx:3-19](), [web/src/shell/MobilePanelDrawer.tsx:1-130]()

## VS Code Extension & Theming

The web frontend’s theme foundation is defined in `index.css` and initialized by `main.tsx`; the VS Code extension and theme integration are covered in the child page. [web/src/main.tsx:36](), [web/src/main.tsx:111-112]()

For details, see [VS Code Extension & Theming](#7.5).

Sources: [web/src/main.tsx:36](), [web/src/main.tsx:111-112]()

## From user concepts to code entities

This diagram links common frontend concepts to the code entities that organize them. [web/src/App.tsx:13](), [web/src/grid/GridSessionPane.tsx:57-71]()

**Diagram: Frontend concepts mapped to UI components**

```mermaid
graph LR
    subgraph "Natural language concepts"
        Conversation["Chat session"]
        SessionActions["Session actions"]
        Workspace["Workspace tools"]
        Files["Files and search"]
        Shells["Terminals and shells"]
        AgentViews["Subagent views"]
    end
    subgraph "Code entities"
        AppShell["web/src/shell/AppShell.tsx"]
        ChatHeader["web/src/shell/ChatHeader.tsx"]
        WorkspacePanel["web/src/shell/WorkspacePanel.tsx"]
        FilesPanel["web/src/shell/FilesPanel.tsx"]
        FileViewer["web/src/shell/FileViewer.tsx"]
        ContentSearchPanel["web/src/shell/ContentSearchPanel.tsx"]
        TerminalView["web/src/components/blocks/TerminalView.tsx"]
        SubagentsPanel["web/src/shell/SubagentsPanel.tsx"]
    end
    Conversation --> AppShell
    SessionActions --> ChatHeader
    Workspace --> WorkspacePanel
    Files --> FilesPanel
    Files --> FileViewer
    Files --> ContentSearchPanel
    Shells --> TerminalView
    AgentViews --> SubagentsPanel
```

Sources: [web/src/App.tsx:13](), [web/src/grid/GridSessionPane.tsx:57-71]()

## Navigation

These child pages provide detailed coverage of the frontend’s main areas:

- [Pages & Application Shell](#7.1) — Main pages, routing, navigation, and shell layout.
- [Chat Shell & Editor Components](#7.2) — Chat rendering, composer, editor components, and workspace panels.
- [Hooks & State Management](#7.3) — Client state, data hooks, and live session updates.
- [Electron Desktop App, iOS Shell & Android Shell](#7.4) — Native wrappers and bridge integration.
- [VS Code Extension & Theming](#7.5) — Editor extension and theming details.

Sources: [web/src/main.tsx:1-195](), [web/src/embed.tsx:3-19](), [web/src/App.tsx:13](), [web/src/grid/GridSessionPane.tsx:57-71]()

---

