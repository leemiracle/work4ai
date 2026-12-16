<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · page 2 Desktop Application · fetched 2026-11-19 -->

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/electron.vite.config.ts](apps/desktop/electron.vite.config.ts)
- [apps/desktop/src/lib/electron-app/factories/app/setup.test.ts](apps/desktop/src/lib/electron-app/factories/app/setup.test.ts)
- [apps/desktop/src/lib/electron-app/factories/app/setup.ts](apps/desktop/src/lib/electron-app/factories/app/setup.ts)
- [apps/desktop/src/lib/electron-app/factories/windows/create.ts](apps/desktop/src/lib/electron-app/factories/windows/create.ts)
- [apps/desktop/src/lib/trpc/routers/index.ts](apps/desktop/src/lib/trpc/routers/index.ts)
- [apps/desktop/src/lib/trpc/routers/menu.ts](apps/desktop/src/lib/trpc/routers/menu.ts)
- [apps/desktop/src/lib/window-loader.ts](apps/desktop/src/lib/window-loader.ts)
- [apps/desktop/src/main/env.main.ts](apps/desktop/src/main/env.main.ts)
- [apps/desktop/src/main/index.ts](apps/desktop/src/main/index.ts)
- [apps/desktop/src/main/lib/auto-updater.ts](apps/desktop/src/main/lib/auto-updater.ts)
- [apps/desktop/src/main/lib/menu-events.ts](apps/desktop/src/main/lib/menu-events.ts)
- [apps/desktop/src/main/lib/menu.ts](apps/desktop/src/main/lib/menu.ts)
- [apps/desktop/src/main/lib/quit-completely.ts](apps/desktop/src/main/lib/quit-completely.ts)
- [apps/desktop/src/main/lib/terminal/index.ts](apps/desktop/src/main/lib/terminal/index.ts)
- [apps/desktop/src/main/lib/tray/index.ts](apps/desktop/src/main/lib/tray/index.ts)
- [apps/desktop/src/main/lib/update-error-classification.test.ts](apps/desktop/src/main/lib/update-error-classification.test.ts)
- [apps/desktop/src/main/lib/update-error-classification.ts](apps/desktop/src/main/lib/update-error-classification.ts)
- [apps/desktop/src/main/windows/main.ts](apps/desktop/src/main/windows/main.ts)
- [apps/desktop/src/renderer/env.renderer.ts](apps/desktop/src/renderer/env.renderer.ts)
- [apps/desktop/src/renderer/index.html](apps/desktop/src/renderer/index.html)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/BrowserPane/BrowserPane.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/BrowserPane/BrowserPane.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/BrowserPane/components/BrowserErrorOverlay/BrowserErrorOverlay.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/BrowserPane/components/BrowserErrorOverlay/BrowserErrorOverlay.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/BrowserPane/hooks/usePersistentWebview/usePersistentWebview.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/BrowserPane/hooks/usePersistentWebview/usePersistentWebview.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabView/BrowserPane/hooks/usePersistentWebview/usePersistentWebview.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabView/BrowserPane/hooks/usePersistentWebview/usePersistentWebview.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalConnection.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalConnection.ts)
- [apps/desktop/src/shared/env.shared.ts](apps/desktop/src/shared/env.shared.ts)
- [apps/desktop/vite/helpers.ts](apps/desktop/vite/helpers.ts)
- [turbo.jsonc](turbo.jsonc)

</details>



## Purpose and Scope
This page provides an architectural overview of the Paradev Electron desktop application. The desktop client coordinates native window management, background daemons, local file watchers, and a rich web-based renderer interface. Communication between the Node.js backend processes and the Chromium renderer is handled securely via tRPC over Electron IPC.

For deep technical dives into individual subsystems, refer to the child pages:
- [Main Process & App Lifecycle](#2.1)
- [Desktop tRPC IPC Routers](#2.2)
- [Renderer Architecture (V1 Screens vs V2 Routes)](#2.3)
- [Settings Surface](#2.4)
- [Desktop Packaging & Native Runtime](#2.5)

Sources: `[apps/desktop/src/main/index.ts:1-110]`, `[apps/desktop/electron.vite.config.ts:1-60]()`

---

## Architecture Overview

The desktop app is split into distinct security boundaries: the **Main Process** (Node.js runtime handling OS integrations, tray, windows, and child process orchestration), the **Preload Bridge** (exposing safe IPC handles via context bridge), and the **Renderer Process** (React application built with TanStack Router, Tailwind CSS, and Zustand stores).

```mermaid
graph TD
    subgraph "Main Process (Node.js)"
        MainIndex["apps/desktop/src/main/index.ts"] --> WindowManager["apps/desktop/src/main/windows/main.ts"]
        WindowManager --> TRPCHandler["tRPC IPC Handler"]
        MainIndex --> HostCoord["Host Service Coordinator"]
    end

    subgraph "Preload Bridge"
        Preload["src/preload/index.ts"]
    end

    subgraph "Renderer Process (Chromium)"
        Renderer["apps/desktop/src/renderer/index.tsx"] --> TanStack["TanStack Router"]
        Renderer --> Zustand["Zustand Stores / Panes"]
    end

    TRPCHandler -->|electron-trpc| Preload
    Preload --> Renderer
```
Sources: `[apps/desktop/src/main/index.ts:1-100]`, `[apps/desktop/src/main/windows/main.ts:69-160]()`

---

## 2.1 Main Process & App Lifecycle

The main process initializes global app services, handles the single-instance lock, registers protocol handlers (`superset://`), manages application menus and system tray icons, and boots crash-reporting via Sentry. Window creation follows persisted window state models, and quit sequences cleanly terminate worker threads and embedded services.

For detailed documentation on window lifecycles, deep linking, tray management, and auto-updaters, see [Main Process & App Lifecycle](#2.1).

Sources: `[apps/desktop/src/main/index.ts:1-199]`, `[apps/desktop/src/main/windows/main.ts:1-183]`, `[apps/desktop/src/main/lib/auto-updater.ts:1-70]`, `[apps/desktop/src/main/lib/tray/index.ts:1-90]()`

---

## 2.2 Desktop tRPC IPC Routers

The desktop app defines a comprehensive suite of tRPC routers under `apps/desktop/src/lib/trpc/routers/` that expose core capabilities to the renderer via `electron-trpc`. These routers cover workspaces, project folding, terminal management, changes/git status, filesystem access, external links, plugins, notifications, and settings.

For full router definitions and schema validation models, see [Desktop tRPC IPC Routers](#2.2).

Sources: `[apps/desktop/src/lib/trpc/routers/index.ts:1-78]()`

---

## 2.3 Renderer Architecture (V1 Screens vs V2 Routes)

The renderer is structured around a dual routing layout supporting legacy V1 screens and modern V2 workspace routes via TanStack Router. It implements a sophisticated pane and tab model managed by `packages/panes`, an embedded browser manager with persistent webviews, CodeMirror/TipTap editors, and theme stores.

For comprehensive breakdowns of the layout tree, pane registry, and migration states, see [Renderer Architecture (V1 Screens vs V2 Routes)](#2.3).

Sources: `[apps/desktop/src/renderer/index.html:1-28]`, `[apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabView/BrowserPane/hooks/usePersistentWebview/usePersistentWebview.ts:1-70]()`

---

## 2.4 Settings Surface

The settings surface provides centralized configuration panels for terminal settings, AI agent presets, project overrides, and host environments. It integrates variant gating (v1 vs v2) and persists local overrides via SQLite/local-db layers, backed by a global settings search registry.

For layout hierarchies and state persistence mechanisms, see [Settings Surface](#2.4).

Sources: `[apps/desktop/src/main/index.ts:10-20]()`

---

## 2.5 Desktop Packaging & Native Runtime

The build system relies on `electron-vite` to compile multi-target artifacts including the main application bundle, terminal host daemons, PTY subprocesses, and host-service workers. `electron-builder` packages the application for distribution, handling native module validation, code signing, and bundled CLI/pdev shims.

For configuration files, build targets, and release pipelines, see [Desktop Packaging & Native Runtime](#2.5).

Sources: `[apps/desktop/electron.vite.config.ts:1-160]()`

---

