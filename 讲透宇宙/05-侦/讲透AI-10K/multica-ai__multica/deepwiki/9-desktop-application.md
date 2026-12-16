<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 9 Desktop Application · fetched 2026-11-19 -->

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/main/index.ts](apps/desktop/src/main/index.ts)
- [apps/desktop/src/main/keyboard-shortcuts.test.ts](apps/desktop/src/main/keyboard-shortcuts.test.ts)
- [apps/desktop/src/main/keyboard-shortcuts.ts](apps/desktop/src/main/keyboard-shortcuts.ts)
- [apps/desktop/src/preload/index.d.ts](apps/desktop/src/preload/index.d.ts)
- [apps/desktop/src/preload/index.ts](apps/desktop/src/preload/index.ts)
- [apps/desktop/src/renderer/src/App.tsx](apps/desktop/src/renderer/src/App.tsx)
- [apps/desktop/src/shared/main-renderer-messages.ts](apps/desktop/src/shared/main-renderer-messages.ts)
- [packages/core/shortcuts/definitions.test.ts](packages/core/shortcuts/definitions.test.ts)
- [packages/core/shortcuts/definitions.ts](packages/core/shortcuts/definitions.ts)
- [packages/views/locales/en/settings.json](packages/views/locales/en/settings.json)
- [packages/views/locales/fr/settings.json](packages/views/locales/fr/settings.json)
- [packages/views/locales/ja/settings.json](packages/views/locales/ja/settings.json)
- [packages/views/locales/ko/settings.json](packages/views/locales/ko/settings.json)
- [packages/views/locales/zh-Hans/settings.json](packages/views/locales/zh-Hans/settings.json)
- [packages/views/settings/components/keyboard-shortcuts-tab.tsx](packages/views/settings/components/keyboard-shortcuts-tab.tsx)
- [server/internal/handler/quick_action.go](server/internal/handler/quick_action.go)

</details>



The Multica Desktop application is an Electron-based client that wraps the core Next.js frontend and integrates with a local Go-based agent daemon. It provides a native desktop experience featuring multi-tab navigation, deep-link support for authentication and invites, and an automated lifecycle manager for the `multica` CLI daemon process.

## High-Level Architecture

The desktop app embraces the canonical Electron three-process model, augmented with a daemon manager for the local CLI runtime:

1. **Main Process**  
   Runs the application lifecycle management, native window creation, auto-update checks, and daemon manager responsible for spawning and monitoring the `multica` CLI. This is primarily implemented in `apps/desktop/src/main/index.ts` [apps/desktop/src/main/index.ts:1-122]().

2. **Preload Script**  
   Acts as a secure, strongly-typed IPC bridge exposing APIs (`desktopAPI`, `daemonAPI`, `updaterAPI`) from the main process to the renderer. The preload script handles synchronous fetching of metadata such as app version and runtime config, listens for deep links, native events, and requests from the renderer. Implemented in `apps/desktop/src/preload/index.ts` [apps/desktop/src/preload/index.ts:1-154]() and typed in `apps/desktop/src/preload/index.d.ts` [apps/desktop/src/preload/index.d.ts:1-123]().

3. **Renderer Process**  
   Runs the Next.js React frontend adapted for desktop via custom navigation, tab systems, and OS integrations like notifications and accelerators. The UI is rendered with enhanced desktop layouts, tab lifecycle management, and native overlays. The entry is the `App.tsx` React component in `apps/desktop/src/renderer/src/App.tsx` [apps/desktop/src/renderer/src/App.tsx:1-155]().

4. **Daemon Manager**  
   A subsystem inside the main process to manage the `multica` CLI: bootstrap installation, runtime config sync, child process spawning, and authentication. It ensures that the local agent daemon is running and coordinates its lifecycle with the Electron app. See `daemon-manager.ts` (referenced in main/index.ts) [apps/desktop/src/main/index.ts:8]().

### Architecture Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Electron Main Process [apps/desktop/src/main]"
        Main["index.ts"]
        DaemonMgr["daemon-manager.ts"]
        Updater["updater.ts"]
        KeyboardShortcuts["keyboard-shortcuts.ts: handleAppShortcut"]
    end

    subgraph "Preload IPC Bridge [apps/desktop/src/preload]"
        Preload["index.ts (desktopAPI, daemonAPI interface)"]
    end

    subgraph "Electron Renderer [apps/desktop/src/renderer]"
        RendererApp["AppContent (App.tsx)"]
        DesktopShell["DesktopShell (desktop-layout.tsx)"]
        TabStore["useTabStore (tab state management)"]
    end

    subgraph "Local System"
        CLI["multica CLI (Go daemon running locally)"]
        FileSystem["~/.multica directory (runtime config, cache)"]
    end

    Main -- "ipcMain/ipcRenderer IPC" --> Preload
    Preload -- "contextBridge safe API" --> RendererApp
    RendererApp -- "renders UI with tab and window management" --> DesktopShell
    Main -- "manages lifecycle of daemon" --> DaemonMgr
    DaemonMgr -- "child_process.spawn" --> CLI
    DaemonMgr -- "writes config files" --> FileSystem
    Main -- "registers" --> KeyboardShortcuts
    KeyboardShortcuts -- "keyboard accelerators (Cmd/Ctrl+W, etc)" --> Main
```
Sources:
- `apps/desktop/src/main/index.ts:1-122`
- `apps/desktop/src/preload/index.ts:1-154`
- `apps/desktop/src/renderer/src/App.tsx:1-155`
- `apps/desktop/src/main/keyboard-shortcuts.ts:1-123`

---

## Main Subsystems Overview

### 9.1 Electron Shell and IPC

The Electron shell (main process) manages native OS integration concerns, providing a secure environment for the renderer to interact with system APIs. Its responsibilities include:

- App lifecycle and window creation, including persistent window state and immersive fullscreen mode.  
- PATH normalization on macOS/Linux for CLI execution via the user shell environment (`fixPath()`), circumventing minimal inherited environments [apps/desktop/src/main/index.ts:110-129]().  
- Handling deep links for application-specific protocols (e.g., `multica://auth/callback`, `multica://invite/`) [apps/desktop/src/renderer/src/App.tsx:138-155]().  
- Single-instance lock to avoid multiple app instances, normalizing window creation and focus behavior.  
- Keyboard shortcut registration and global window commands (`Cmd/Ctrl+W`, open settings) managed in `apps/desktop/src/main/keyboard-shortcuts.ts` [apps/desktop/src/main/keyboard-shortcuts.ts:40-123]().  
- Context isolation and exposure of minimal, typed APIs via a preload script bridge [apps/desktop/src/preload/index.ts:103-163]().  
- Management of freeze/crash breadcrumbs for telemetry integration [apps/desktop/src/main/index.ts:36-41]().  

For full details, see [Electron Shell and IPC](#9.1).

Sources:
- `apps/desktop/src/main/index.ts:1-129`
- `apps/desktop/src/preload/index.ts:103-163`
- `apps/desktop/src/main/keyboard-shortcuts.ts:40-123`

### 9.2 Desktop Navigation and Tab System

The renderer process adapts and extends the core web UI stack (`@multica/views` and `@multica/core`) to fit desktop app patterns:

- Implements a multi-tab model via a Zustand-based `useTabStore`, persisting tab state separately by workspace scope [apps/desktop/src/renderer/src/App.tsx:69-84]().  
- Provides a `TabBar` component that integrates with keyboard-driven tab switching and shortcuts [apps/desktop/src/renderer/src/App.tsx:22]().  
- Routes and navigation are adapted via `NavigationAdapter` to mediate desktop views and window overlays.  
- Supports dedicated native windows for issues apart from the main tabbed interface, with session-awareness and auth recovery handling [apps/desktop/src/renderer/src/App.tsx:88-105]().  
- Responsive and state-driven sidebar/sidebar-toggle with animated transitions.  
- OS notifications bridge that syncs unread inbox counts to dock/taskbar badges and routes notification clicks to the corresponding inbox item focused in the correct workspace.  

For full details, see [Desktop Navigation and Tab System](#9.2).

Sources:
- `apps/desktop/src/renderer/src/App.tsx:18-105`

### 9.3 Desktop Daemon Manager and Auto-Update

A vital integration point of the desktop app is automatic management of the local `multica` CLI:

- The daemon manager component (in the main process) bootstraps the CLI binary if missing or outdated, downloads updates as needed, and spawns the process as a child [apps/desktop/src/main/index.ts:7-12]().  
- Synchronizes configuration, API URLs, and authentication tokens with the renderer to ensure smooth agent runs [apps/desktop/src/renderer/src/App.tsx:128-132]().  
- Uses the `electron-updater` package for auto-update checking, notification, and installation prompts [apps/desktop/src/main/index.ts:7]().  
- Supports CLI logging, diagnostic streams, and retries on failure.  
- Packaging and release workflows are handled with `electron-builder`, with explicit pipeline scripts for bundling the CLI (`bundle-cli.mjs`) and installer assets.  

For full details, see [Desktop Daemon Manager and Auto-Update](#9.3).

Sources:
- `apps/desktop/src/main/index.ts:7-12`
- `apps/desktop/src/renderer/src/App.tsx:128-132`

---

## Desktop Build and Packaging

The desktop app is built using an Electron + Vite configuration optimized for multi-platform targets. Packaging is performed with `electron-builder`:

| Feature                | Entity / File                                  |
|------------------------|-----------------------------------------------|
| Vite Build Config      | `apps/desktop/electron.vite.config.ts`         |
| Preload IPC Bridge     | `apps/desktop/src/preload/index.ts`            |
| Auto-Updater Logic     | `apps/desktop/src/main/updater.ts`             |
| Main Process Entrypoint| `apps/desktop/src/main/index.ts`                |
| CLI Bundling Pipeline  | `apps/desktop/scripts/bundle-cli.mjs`           |

### Packaging & Update Flow Diagram

```mermaid
graph LR
    BuildElectron["electron-vite build"]
    PackElectron["electron-builder packaging"]
    Artifact["Setup Artifacts (.exe, .dmg, AppImage)"]
    UpdateChecker["setupAutoUpdater (updater.ts)"]
    GitHubReleases["GitHub Releases API"]
    UpdateNotification["UpdateNotification UI (App.tsx)"]

    BuildElectron --> PackElectron
    PackElectron --> Artifact
    UpdateChecker -- "check updates" --> GitHubReleases
    GitHubReleases -- "send update metadata" --> UpdateChecker
    UpdateChecker -- "on update available" --> UpdateNotification
```
Sources:
- `apps/desktop/src/main/index.ts:7`
- `apps/desktop/src/renderer/src/App.tsx:17`

---

## Summary

The Multica Desktop application tightly integrates the Electron main process (managing the native environment, local CLI daemon, and native features), preload IPC bridges (ensuring secure and efficient communication), and an adapted React renderer (providing a full-featured multi-tab UI closely aligned with the web app). The local daemon manager and auto-update services allow seamless local agent management and smooth update experiences.

For full details about each core area, see the respective child pages:

- [Electron Shell and IPC](#9.1)  
- [Desktop Navigation and Tab System](#9.2)  
- [Desktop Daemon Manager and Auto-Update](#9.3)  

---

**Sources:**  
- [apps/desktop/src/main/index.ts:1-129]()  
- [apps/desktop/src/preload/index.ts:1-163]()  
- [apps/desktop/src/preload/index.d.ts:1-123]()  
- [apps/desktop/src/renderer/src/App.tsx:1-155]()  
- [apps/desktop/src/main/keyboard-shortcuts.ts:40-123]()

---

