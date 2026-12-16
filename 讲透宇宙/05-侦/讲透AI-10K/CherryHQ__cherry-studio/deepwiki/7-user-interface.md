<!-- source: DeepWiki mcp.deepwiki.com · repo CherryHQ/cherry-studio · page 7 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/chat/shell/ChatAppShell.tsx](src/renderer/components/chat/shell/ChatAppShell.tsx)
- [src/renderer/components/chat/shell/RightPaneHost.tsx](src/renderer/components/chat/shell/RightPaneHost.tsx)
- [src/renderer/components/chat/shell/__tests__/ChatAppShell.test.tsx](src/renderer/components/chat/shell/__tests__/ChatAppShell.test.tsx)
- [src/renderer/components/chat/shell/__tests__/RightPaneHost.motion.test.tsx](src/renderer/components/chat/shell/__tests__/RightPaneHost.motion.test.tsx)
- [src/renderer/components/chat/shell/__tests__/RightPaneHost.test.tsx](src/renderer/components/chat/shell/__tests__/RightPaneHost.test.tsx)
- [src/renderer/components/chat/shell/paneLayout.ts](src/renderer/components/chat/shell/paneLayout.ts)
- [src/renderer/components/chat/shell/useResourceListPaneResize.ts](src/renderer/components/chat/shell/useResourceListPaneResize.ts)
- [src/renderer/components/layout/AppShell.tsx](src/renderer/components/layout/AppShell.tsx)
- [src/renderer/components/layout/AppShellTabBar.tsx](src/renderer/components/layout/AppShellTabBar.tsx)
- [src/renderer/components/layout/TabsProvider.tsx](src/renderer/components/layout/TabsProvider.tsx)
- [src/renderer/components/layout/__tests__/AppShell.test.tsx](src/renderer/components/layout/__tests__/AppShell.test.tsx)
- [src/renderer/components/layout/__tests__/AppShellTabBar.test.tsx](src/renderer/components/layout/__tests__/AppShellTabBar.test.tsx)
- [src/renderer/components/layout/__tests__/TabsProvider.test.tsx](src/renderer/components/layout/__tests__/TabsProvider.test.tsx)
- [src/renderer/data/hooks/__tests__/useCache.nullable.test.ts](src/renderer/data/hooks/__tests__/useCache.nullable.test.ts)
- [src/renderer/hooks/__tests__/useClassicLayoutRightPaneOpen.test.ts](src/renderer/hooks/__tests__/useClassicLayoutRightPaneOpen.test.ts)
- [src/renderer/hooks/useClassicLayoutRightPaneOpen.ts](src/renderer/hooks/useClassicLayoutRightPaneOpen.ts)
- [src/renderer/pages/agents/AgentPage.tsx](src/renderer/pages/agents/AgentPage.tsx)
- [src/renderer/pages/agents/__tests__/AgentPage.test.tsx](src/renderer/pages/agents/__tests__/AgentPage.test.tsx)
- [src/renderer/pages/home/HomePage.tsx](src/renderer/pages/home/HomePage.tsx)
- [src/renderer/pages/home/__tests__/HomePage.test.tsx](src/renderer/pages/home/__tests__/HomePage.test.tsx)
- [src/shared/data/cache/cacheSchemas.ts](src/shared/data/cache/cacheSchemas.ts)
- [src/shared/data/cache/cacheValueTypes.ts](src/shared/data/cache/cacheValueTypes.ts)

</details>



This page documents Cherry Studio's user interface architecture, component hierarchy, layout systems, and rendering pipelines. It covers the application's navigation modes, chat interface, message display system, settings interface, and core design system.

For AI model integration and provider-specific UI, see [AI Model Integration](#5). For state management patterns, see [Service Lifecycle and IoC Container](#3.3). For MCP-related UI components, see [MCP (Model Context Protocol)](#6).

---

## 7.1 Application Layout

Cherry Studio supports a multi-window Electron desktop environment, with each window following a layered bootstrap hierarchy: an entry point, providers root, and semantic UI content rendered mainly inside the `AppShell` component [src/renderer/components/layout/AppShell.tsx:28-149]().

The `AppShell` component orchestrates tab management through hooks and context provided by `TabsProvider`. Tabs correspond to workspace entities routed via `TabRouter`, supporting tab activation, pinning, closing, detaching to sub-windows, and reordering [src/renderer/components/layout/TabsProvider.tsx:1-150](), [src/renderer/components/layout/TabRouter.tsx:35-102]().

`AppShellTabBar` provides the interactive tab strip UI, supporting pinned vs normal tabs, drag-and-drop reorder via the `useTabDrag` hook, and context menus for tab actions [src/renderer/components/layout/AppShellTabBar.tsx:1-250]().

Detached windows replicate similar tab management via `SubWindowAppShell`, ensuring UI consistency across main and sub windows [src/renderer/windows/subWindow/SubWindowAppShell.tsx:33-129]().

The layout adapts to window constraints, applying compact sizing modes for chat and agent windows to optimize usability [src/renderer/components/layout/AppShell.tsx:142-149]().

### Diagram: Application Layout and Tab Architecture

```mermaid
graph TB
    subgraph "Code_Entity_Space"
        AppShell["AppShell.tsx"]
        TabsProvider["TabsProvider.tsx"]
        TabRouter["TabRouter.tsx"]
        AppShellTabBar["AppShellTabBar.tsx"]
        UseTabDrag["useTabDrag.ts"]
        SubWindowAppShell["SubWindowAppShell.tsx"]
    end

    AppShell -->|"wraps"| TabsProvider
    TabsProvider -->|"feeds tabs to"| AppShellTabBar
    AppShellTabBar -->|"drives reorder via"| UseTabDrag
    TabsProvider -->|"renders active/dormant tabs via"| TabRouter
    SubWindowAppShell -->|"mirrors shell" -> TabRouter
```

Sources: [src/renderer/components/layout/AppShell.tsx:28-149](), [src/renderer/components/layout/TabsProvider.tsx:1-150](), [src/renderer/components/layout/TabRouter.tsx:35-102](), [src/renderer/components/layout/useTabDrag.ts:74-82](), [src/renderer/windows/subWindow/SubWindowAppShell.tsx:33-129]()

For details, see [Application Layout](#7.1).

---

## 7.2 Chat Components

The chat UI handles both traditional assistant conversations and autonomous agent sessions. Core components include the conversation shell which manages the chat workspace, right and artifact panes for side content, and message list adapters that handle message grouping and framing.

The system uses event-driven communication to synchronize state, employing scoped React context providers that isolate conversation state per topic or session. This supports multiple open chat threads with independent panes and UI state [src/renderer/components/layout/AppShell.tsx:28-165]().

The message grouping hierarchy (`MessageGroup` and `MessageFrame`) supports semantic segmentation of chat messages, enabling rich UI interactions inside the chat interface.

Sources: [src/renderer/components/layout/AppShell.tsx:28-165]()

For details, see [Chat Components](#7.2) and [Agent System](#4.2).

---

## 7.3 Message Display and Rendering

Message rendering is performed through a dedicated pipeline that supports virtualized message lists for performance, markdown rendering with syntax highlighting, citation integration, error blocks, agent tool renderers, and file or artifact previews.

The core rendering components include `MessagePartsRenderer` and `MainTextBlock`, which parse message content into UI components. The system supports streaming updates and incremental message rendering to enable real-time chat experiences.

Sources: [src/renderer/components/layout/TabRouter.tsx:29-102]()

For details, see [Message Display and Rendering](#7.3) and [Markdown and Code Blocks](#7.4).

---

## 7.4 Markdown and Code Blocks

Rich text and code rendering within chat messages and notes use the `ChatMarkdown` runtime enhanced with remark plugins.

Code blocks are rendered with `CodeBlock` components using Shiki syntax highlighter for accurate coloring. The runtime also supports embedded HTML artifacts rendered safely with `HtmlArtifactView`, and Mermaid diagrams can be embedded inline and rendered through the design system renderer.

Sources: [src/renderer/components/layout/TabRouter.tsx:35-102]()

For details, see [Markdown and Code Blocks](#7.4) and [Notes and Rich Text Editor](#4.8).

---

## 7.5 Settings Interface

The settings UI is centralized around the `SettingsPage` component architecture, which organizes configuration categories and individual preference forms.

It handles navigation between settings pages, validation, and ensures consistent state synchronization of preferences between main and renderer processes.

The UI supports provider-specific settings, API key management, and feature toggles critical to user customization.

Sources: [src/renderer/components/layout/AppShell.tsx:45-58]()

For details, see [Settings Interface](#7.5) and [Settings and Configuration](#9).

---

## 7.6 Theme and Localization

Cherry Studio implements a comprehensive internationalization (i18n) system powered by `i18next` with locale catalogs loaded separately for main and renderer processes.

Theme management supports dynamic switching with user preferences persisted and synchronized. Locale changes and user custom CSS injection are handled by specialized hooks and runtime components that operate on the window lifecycle [src/renderer/windows/selection/action/SelectionActionApp.tsx:17-21]().

### Diagram: Theme and Localization Architecture

```mermaid
graph TB
    subgraph "Code_Entity_Space"
        ThemeProvider["ThemeProvider.tsx"]
        CodeStyleProvider["CodeStyleProvider.tsx"]
        UseWindowRuntime["useWindowRuntime.ts"]
        UseLanguageSync["useLanguageSync.ts"]
        UseCustomCss["useCustomCss.ts"]
    end

    ThemeProvider -->|"supplies design tokens"| CodeStyleProvider
    UseWindowRuntime -->|"syncs locale & date settings"| UseLanguageSync
    UseCustomCss -->|"applies user CSS overrides"| ThemeProvider
```

Sources: [src/renderer/windows/selection/action/SelectionActionApp.tsx:17-21]()

For details, see [Theme and Localization](#7.6).

---

## 7.7 Mini Apps and Webview System

Embedded mini-applications and WebView components provide extension points within Cherry Studio. The system centers around a `WebviewService` managing mini-app lifecycle, `MiniAppTabsPool` for tab pooling, and containers to render isolated mini-app UIs.

Mini apps support pinning, keep-alive state preservation across tab switches, and defined capability sets controlling interactions.

Integration with the Launchpad page allows users to discover and launch mini apps.

Sources: [src/renderer/components/layout/AppShell.tsx:18-20]()

For details, see [Mini Apps and Webview System](#7.7).

---

## 7.8 Design System and UI Package

Cherry Studio's `@cherrystudio/ui` package provides foundational UI building blocks, design tokens (CSS custom properties in `tokens.css` and `theme.css`), and composite components.

Among many components, `PageSidePanel` implements side panel layouts with portal container scoping to maintain proper DOM hierarchy and layering, facilitating predictable rendering contexts [packages/ui/src/components/composites/page-side-panel/index.tsx:1-185]().

The design system integrates Radix UI primitives, a Storybook catalog for visual testing, an icon pipeline for scalable icons, and migration contract validation tooling to ensure stable API contracts.

### Diagram: Design System Portal and Component Scoping

```mermaid
graph TB
    subgraph "Code_Entity_Space"
        PageSidePanel["PageSidePanel.tsx"]
        PortalContainerProvider["PortalContainerProvider.tsx"]
        DialogPortalContainerProvider["DialogPortalContainerProvider.tsx"]
        UsePortalContainer["usePortalContainer.ts"]
    end

    PortalContainerProvider -->|"provides DOM container context"| UsePortalContainer
    DialogPortalContainerProvider -->|"provides dialog root container"| UsePortalContainer
    PageSidePanel -->|"renders into portal using"| UsePortalContainer
```

Sources: [packages/ui/src/components/composites/page-side-panel/index.tsx:1-185](), [src/renderer/components/layout/TabRouter.tsx:85-90]()

For details, see [Design System and UI Package](#7.8).

---

Sources:  
[src/renderer/components/layout/AppShell.tsx:1-274](),  
[src/renderer/components/layout/TabsProvider.tsx:1-150](),  
[src/renderer/components/layout/TabRouter.tsx:1-102](),  
[src/renderer/components/layout/AppShellTabBar.tsx:1-250](),  
[packages/ui/src/components/composites/page-side-panel/index.tsx:1-185](),  
[src/renderer/windows/subWindow/SubWindowAppShell.tsx:1-129](),  
[src/renderer/windows/selection/action/SelectionActionApp.tsx:17-21]()

---

