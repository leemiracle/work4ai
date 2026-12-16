<!-- source: DeepWiki mcp.deepwiki.com · repo openchamber/openchamber · page 3 Shared UI Library · fetched 2026-11-19 -->

# Shared UI Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/openchamber-ui-guidance/SKILL.md](.agents/skills/openchamber-ui-guidance/SKILL.md)
- [.agents/skills/openchamber-ui-guidance/references/surfaces.md](.agents/skills/openchamber-ui-guidance/references/surfaces.md)
- [packages/ui/src/components/chat/TimelineDialog.tsx](packages/ui/src/components/chat/TimelineDialog.tsx)
- [packages/ui/src/components/chat/lib/promptPreviews.test.ts](packages/ui/src/components/chat/lib/promptPreviews.test.ts)
- [packages/ui/src/components/chat/lib/promptPreviews.ts](packages/ui/src/components/chat/lib/promptPreviews.ts)
- [packages/ui/src/components/icon/sprite.ts](packages/ui/src/components/icon/sprite.ts)
- [packages/ui/src/components/layout/Header.tsx](packages/ui/src/components/layout/Header.tsx)
- [packages/ui/src/components/layout/MainLayout.tsx](packages/ui/src/components/layout/MainLayout.tsx)
- [packages/ui/src/components/layout/SessionTabsStrip.tsx](packages/ui/src/components/layout/SessionTabsStrip.tsx)
- [packages/ui/src/components/layout/Sidebar.tsx](packages/ui/src/components/layout/Sidebar.tsx)
- [packages/ui/src/components/layout/SidebarTopBar.tsx](packages/ui/src/components/layout/SidebarTopBar.tsx)
- [packages/ui/src/components/layout/TitlebarLeftControls.test.tsx](packages/ui/src/components/layout/TitlebarLeftControls.test.tsx)
- [packages/ui/src/components/layout/TitlebarLeftControls.tsx](packages/ui/src/components/layout/TitlebarLeftControls.tsx)
- [packages/ui/src/components/ui/dialog.tsx](packages/ui/src/components/ui/dialog.tsx)
- [packages/ui/src/components/views/SettingsWindow.tsx](packages/ui/src/components/views/SettingsWindow.tsx)
- [packages/ui/src/hooks/usePageColors.ts](packages/ui/src/hooks/usePageColors.ts)
- [packages/ui/src/index.css](packages/ui/src/index.css)
- [packages/ui/src/lib/theme/themes/openchamber-dark.json](packages/ui/src/lib/theme/themes/openchamber-dark.json)
- [packages/ui/src/stores/useSessionTabsStore.test.ts](packages/ui/src/stores/useSessionTabsStore.test.ts)
- [packages/ui/src/stores/useSessionTabsStore.ts](packages/ui/src/stores/useSessionTabsStore.ts)
- [packages/ui/src/styles/design-system.css](packages/ui/src/styles/design-system.css)

</details>



This page documents `packages/ui` (`@openchamber/ui`), the shared React component library core to OpenChamber. It includes the CSS design system, the icon sprite pipeline, and the organization of components, Zustand stores, hooks, and utility libraries. This package powers the UI logic and visuals across all platform packages: web, desktop, VSCode extension, and mobile.

As a PARENT page, it provides a high-level overview and points to child pages for detailed subsystem documentation.

---

## Role in the Monorepo

The `@openchamber/ui` package is a foundational workspace dependency imported by all platform packages, enabling consistent UI components and shared logic.

Its primary concerns include:
- React components providing UI building blocks and domain-specific views.
- Zustand stores managing UI state with synchronization to backend models.
- Custom hooks simplifying access to device info, theme systems, keyboard shortcuts, and runtime APIs.
- A CSS design system built on Tailwind CSS with theming and layout utilities.
- Utility libraries aiding UI functionality and interaction patterns.

The relationships between packages are:

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        UI["\"packages/ui\n(@openchamber/ui)\""]
        Web["\"packages/web\n(server.ts / Vite)\""]
        VSCode["\"packages/vscode\n(OpenCodeManager)\""]
        Electron["\"packages/electron\n(main.mjs)\""]
        Mobile["\"packages/mobile\n(MobileApp.tsx)\""]
    end

    UI -->|"workspace dependency"| Web
    UI -->|"workspace dependency"| VSCode
    UI -->|"workspace dependency"| Electron
    UI -->|"workspace dependency"| Mobile
```

Sources: [packages/ui/package.json]()

---

## CSS Design System and Theming

`packages/ui` uses Tailwind CSS as its design foundation, extended with custom layers for branding and precise style control.

Key characteristics of the design system:
- Imports Tailwind base utilities, animation helpers, and custom stylesheets including `design-system.css`, `typography.css`, and `mobile.css` [packages/ui/src/index.css:1-5]().
- Eager inclusion of KaTeX styles to prevent layout flicker on math rendering [packages/ui/src/index.css:6-12]().
- Defines a custom `dark` variant (`@custom-variant dark`) for dark mode theming [packages/ui/src/index.css:51]().
- Global rules prevent text selection on buttons and ensure appropriate cursor styles on interactive elements [packages/ui/src/index.css:105-136]().
- Styles for text selection and CodeMirror syntax highlighting integrate tightly with the theme color scheme [packages/ui/src/index.css:178-190]().

The stylesheet import flow is:

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        IndexCSS["\"packages/ui/src/index.css\""]
        DesignSys["\"packages/ui/src/styles/design-system.css\""]
        TypoCSS["\"packages/ui/src/styles/typography.css\""]
        MobileCSS["\"packages/ui/src/styles/mobile.css\""]
        KatexCSS["\"katex/dist/katex.min.css\""]
    end

    IndexCSS --> DesignSys
    IndexCSS --> TypoCSS
    IndexCSS --> MobileCSS
    IndexCSS --> KatexCSS
```

Sources: [packages/ui/src/index.css:1-13]()

---

## Icon Sprite Pipeline

OpenChamber manages icons with an automated SVG sprite pipeline:
- Raw SVG icons live outside `packages/ui` and are compiled by the build script `scripts/generate-icon-sprite.mjs`.
- This script generates `packages/ui/src/components/icon/sprite.ts`, exporting a dictionary `iconSpriteData` containing SVG path fragments keyed by icon name [packages/ui/src/components/icon/sprite.ts:1-15]().
- The React `<Icon />` component consumes this sprite data at runtime for efficient, network-light icon rendering throughout the app.

This approach provides optimized, declarative icon usage without embedding full SVGs inline or loading separate files at runtime.

Sources: [packages/ui/src/components/icon/sprite.ts:1-15]()

---

## Core UI Subsystems and Component Architecture

The shared UI package is organized into modular subsystems with clear boundaries and reusable components:
- **App Root and Layout**: Managed via `App.tsx`, `MainLayout.tsx`, `Sidebar.tsx`, `Header.tsx`, `SessionTabsStrip.tsx`, and `TitlebarLeftControls.tsx`.
- **State & Stores**: Zustand stores (`useUIStore`, `useSessionUIStore`, `useSessionTabsStore`) handle local and remote UI state synchronization [packages/ui/src/components/layout/Header.tsx:17-19](), [packages/ui/src/components/layout/SessionTabsStrip.tsx:36]().
- **Modals & Dialogs**: Reusable dialog primitives using `@base-ui/react/dialog` and wrapper components like `DialogContent`, `SettingsWindow`, and `TimelineDialog` [packages/ui/src/components/chat/TimelineDialog.tsx:3-8](), [packages/ui/src/components/ui/dialog.tsx:2](), [packages/ui/src/components/views/SettingsWindow.tsx:2]().

The major layout components and their code entity relationships are depicted below:

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        App["\"App.tsx\""]
        MainLayout["\"MainLayout.tsx\""]
        Sidebar["\"Sidebar.tsx\""]
        Header["\"Header.tsx\""]
        SessionSidebar["\"SessionSidebar.tsx\""]
        ContextPanel["\"ContextPanel.tsx\""]
        TitlebarLeftControls["\"TitlebarLeftControls.tsx\""]
        SessionTabsStrip["\"SessionTabsStrip.tsx\""]
        SettingsWindow["\"SettingsWindow.tsx\""]
        TimelineDialog["\"TimelineDialog.tsx\""]
    end

    App --> MainLayout
    MainLayout --> Sidebar
    MainLayout --> Header
    MainLayout --> TitlebarLeftControls
    Sidebar --> SessionSidebar
    Header --> SessionTabsStrip
    MainLayout --> ContextPanel
    MainLayout --> SettingsWindow
    MainLayout --> TimelineDialog
```

Sources: 
[packages/ui/src/components/layout/MainLayout.tsx:1-50](), 
[packages/ui/src/components/layout/Sidebar.tsx:1-25](), 
[packages/ui/src/components/layout/Header.tsx:1-55](), 
[packages/ui/src/components/layout/SessionTabsStrip.tsx:1-45](), 
[packages/ui/src/components/layout/TitlebarLeftControls.tsx:1-15](), 
[packages/ui/src/components/chat/TimelineDialog.tsx:1-25](), 
[packages/ui/src/components/views/SettingsWindow.tsx:1-15]()

---

## Subsystem Child Pages

For detailed documentation and code references on specific UI areas, see these child pages:

- **[Application Root and Layout](#3.1)** — Document App.tsx, RuntimeAPIs prop, context providers, MainLayout vs VSCodeLayout, Header, NavRail, SessionTabsStrip, global error boundary, design system CSS, theme system, and device detection.
- **[Chat Interface](#3.2)** — Document ChatContainer, MessageList virtualization and turn grouping, ChatInput with draft persistence and slash commands, StatusRow, ModelControls, chat scroll/timeline controllers, autocomplete components, queued message chips, auto-review banner, DraftPresetChips, TimelineDialog, and the Work Status Panel.
- **[Session Management](#3.3)** — Document the session sidebar and its subcomponents, session folders with drag-and-drop, session pinning, SessionDialogs, DirectoryExplorerDialog, sessionEvents bus, Project Knowledge panel, scheduled task dialogs, and session retention settings.
- **[Git and Diff Views](#3.4)** — Document GitView commit/branch/history tabs, CommitSection and AI highlights, PullRequestSection and PullRequestView, gitApi abstraction, server-side git service, useGitStore polling and diff caching, DiffView, PierreDiffViewer, DiffWorkerProvider, IntegrateCommitsSection, stash/conflict dialogs, nested repo resolution, and the Walkthrough View.
- **[File Browser](#3.5)** — Document FilesView, SidebarFilesTree, content caching and file polling, CodeMirrorEditor, PlanView, DiagramView, useFilesViewTabsStore, server fs routes, inline comments, file open size guards, and drag-to-upload.
- **[Terminal](#3.6)** — Document TerminalViewport with Ghostty integration, TerminalController, touch scroll, TerminalView session lifecycle and tabs, terminalApi, useTerminalStore, the server-side terminal runtime, project actions, and the BottomTerminalDock.
- **[Context Panel, Surface Rail, and Settings](#3.7)** — Document ContextPanel.tsx, ContextPanelRail, ContextSurfaceDescriptor registry and hosted surfaces, drag-to-reorder rail, surface availability modes, embedded chat; plus SettingsView, settings metadata and search, OpenChamberPage, visual/defaults/notification/tunnel settings, Agents, Commands, Skills, MCP, Providers, Behavior, Plugins, Snippets, Remote Instances, Integrations, OpenChamber Tools, custom themes, magic prompts, and usage/quota pages.
- **[Internationalization and Localization](#3.8)** — Document the i18n subsystem: the en.ts baseline dictionary and I18nKey type contract, modular sub-dictionaries (en.settings.ts, linear-issue-picker.i18n, linear-panel.i18n), the ten-plus supported locales including tr, nl, he and ar, the i18n runtime and store, VSCode l10n files, and the localized MDX docs. Cover conventions for adding keys and new locales.

Sources: 
[packages/ui/src/components/layout/MainLayout.tsx:1-120](), 
[packages/ui/src/components/layout/Header.tsx:1-100](), 
[packages/ui/src/components/layout/SessionTabsStrip.tsx:1-50]()

---

