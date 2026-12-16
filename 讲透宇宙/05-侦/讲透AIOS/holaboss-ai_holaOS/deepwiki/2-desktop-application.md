<!-- source: DeepWiki mcp.deepwiki.com · repo holaboss-ai/holaOS · page 2 Desktop Application · fetched 2026-11-16 -->

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/electron/main.ts](apps/desktop/electron/main.ts)
- [apps/desktop/electron/preload.ts](apps/desktop/electron/preload.ts)
- [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx](apps/desktop/src/components/layout/new-shell/NewAppShell.tsx)
- [apps/desktop/src/components/layout/new-shell/Sidebar.tsx](apps/desktop/src/components/layout/new-shell/Sidebar.tsx)
- [apps/desktop/src/components/layout/new-shell/state/ui.ts](apps/desktop/src/components/layout/new-shell/state/ui.ts)
- [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx](apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx)
- [apps/desktop/src/components/panes/ChatPane/index.tsx](apps/desktop/src/components/panes/ChatPane/index.tsx)
- [apps/desktop/src/lib/StoplightContext.tsx](apps/desktop/src/lib/StoplightContext.tsx)
- [apps/desktop/src/lib/workspaceDesktop.tsx](apps/desktop/src/lib/workspaceDesktop.tsx)
- [apps/desktop/src/types/electron.d.ts](apps/desktop/src/types/electron.d.ts)

</details>



The Desktop Application serves as the primary **Operator Surface** for holaOS. Built on Electron, it provides a high-performance, multi-process environment that orchestrates the local [Runtime](#3), manages agent interactions through a specialized tri-pane layout, and provides a secure bridge between the web-based UI and the underlying operating system.

## System Architecture & Process Model

The application operates using a multi-process architecture to ensure isolation, security, and responsiveness. The **Main Process** [apps/desktop/electron/main.ts:1-80]() acts as the privileged orchestrator, while the **Renderer Process** handles the React-based UI shell.

### Process Roles
*   **Main Process (Node.js):** Manages window lifecycles, native menu integration, SQLite database bootstrapping via `better-sqlite3` [apps/desktop/electron/main.ts:52-52](), and the execution of the embedded runtime via `spawn` [apps/desktop/electron/main.ts:83-83](). It also manages `BrowserView` instances for isolated workspace browsing [apps/desktop/electron/main.ts:60-60]().
*   **Renderer Process (Chromium):** Runs the React application defined in `apps/desktop/src`. It is responsible for the `NewAppShell` [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx:40-52]() and all interactive workspace panes.
*   **Preload Script:** Establishes a secure, type-safe IPC bridge using Electron's `contextBridge` and `ipcRenderer` [apps/desktop/electron/preload.ts:1-1]().
*   **Runtime Process:** An independent process spawned by the Main process that hosts the Agent Harness and API server.

### Process Interaction Diagram

```mermaid
graph TD
    subgraph "Desktop Application (Electron)"
        Main["Main Process (main.ts)"]
        Renderer["Renderer Process (React UI)"]
        Preload["Preload Bridge (preload.ts)"]
    end

    subgraph "Embedded Services"
        Runtime["holaOS Runtime (api-server)"]
        DB[("runtime.db (SQLite)")]
    end

    Renderer -- "window.electronAPI" --> Preload
    Preload -- "ipcRenderer.invoke()" --> Main
    Main -- "spawn / http" --> Runtime
    Runtime -- "better-sqlite3" --> DB
    Main -- "better-sqlite3" --> DB
```
Sources: [apps/desktop/electron/main.ts:52-83](), [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx:40-52](), [apps/desktop/electron/preload.ts:1-1]()

## Core Components

### [Electron Main Process](#2.1)
The entry point of the application. It handles environment configuration via `loadDesktopEnv` [apps/desktop/electron/main.ts:6-6](), initializes Sentry for error tracking [apps/desktop/electron/main.ts:10-33](), and manages the `BrowserView` instances used for isolated workspace browsing. It orchestrates local state via `bootstrapLocalControlPlaneDatabase` [apps/desktop/electron/main.ts:132-132]() and handles app updates via `electron-updater` [apps/desktop/electron/main.ts:54-57]().

### [IPC Bridge & window.electronAPI](#2.2)
A critical security boundary defined in `preload.ts` [apps/desktop/electron/preload.ts:316-410]() that exposes restricted native capabilities to the UI. It provides type-safe namespaces (documented in `electron.d.ts`) for:
*   **`fs`**: Scoped file system access for the File Explorer.
*   **`workspace`**: Management of local workspace configurations and agent sessions.
*   **`runtime`**: Channel for runtime status and configuration [apps/desktop/electron/preload.ts:273-286]().
*   **`auth`**: Integration with `better-auth/electron` for secure session management [apps/desktop/electron/main.ts:49-51]().

### [App Shell & Layout System](#2.3)
The `NewAppShell.tsx` [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx:40-52]() implements a flexible layout using [Jotai](https://jotai.org/) for state management. It manages global state for:
*   **Sidebar**: A resizable navigation component [apps/desktop/src/components/layout/new-shell/Sidebar.tsx:120-132]() that switches between `home`, `issues`, `inbox`, `artifacts`, and `automations` [apps/desktop/src/components/layout/new-shell/state/ui.ts:32-37]().
*   **Focus Mode**: A manual "focus on chat" override that collapses the shell to a chat-only canvas [apps/desktop/src/components/layout/new-shell/state/ui.ts:79-82]().
*   **Stoplight Compensation**: Opt-in macOS traffic-light padding for frameless windows [apps/desktop/src/lib/StoplightContext.tsx:1-27]().

### [Workspace Panes](#2.4)
The functional areas of the workspace:
*   **ChatPane**: Primary interface for agent interaction, featuring streaming, execution timelines, and slash commands [apps/desktop/src/components/panes/ChatPane/index.tsx:1-252]().
*   **Center**: The middle section of the tri-pane layout [apps/desktop/src/components/layout/new-shell/NewAppShell.tsx:157-157]() which hosts the `BrowserPane` or `FileExplorerPane`.
*   **Sidebar Sections**: Surfacing `Recent Items` (URLs and Files) [apps/desktop/src/components/layout/new-shell/Sidebar.tsx:108-111]() and `Workspace Artifacts` [apps/desktop/src/components/layout/new-shell/Sidebar.tsx:101-101]().

### [Onboarding, Auth & Marketplace](#2.5)
Handles the "First Run" experience through `FirstWorkspacePane` [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx:40-64]() which guides users through naming and folder selection [apps/desktop/src/components/onboarding/FirstWorkspacePane.tsx:178-218]().

## Technical Stack

| Category | Technology | Usage |
| :--- | :--- | :--- |
| **Framework** | Electron | Desktop shell and process management |
| **UI Library** | React | Component-based interface |
| **State** | Jotai | Atomic state management [apps/desktop/src/components/layout/new-shell/state/ui.ts:1-1]() |
| **Database** | SQLite (`better-sqlite3`) | Local state and runtime storage [apps/desktop/electron/main.ts:52-52]() |
| **Icons** | Lucide React | Consistent iconography across the shell [apps/desktop/src/components/panes/ChatPane/index.tsx:21-61]() |
| **Styling** | Tailwind CSS | Utility-first styling with `cn` helper [apps/desktop/src/lib/utils.ts]() |

Sources: [apps/desktop/electron/main.ts:49-80](), [apps/desktop/src/components/layout/new-shell/state/ui.ts:1-169]()

## Entity Mapping

The following diagram bridges the high-level UI concepts to their underlying code entities and state atoms.

```mermaid
graph LR
    subgraph "UI Space"
        S["Sidebar"]
        CP["Chat Panel"]
        WS["Workspace Switcher"]
        ST["Settings"]
    end

    subgraph "Code Space (Atoms & Components)"
        S_Atom["sidebarCollapsedAtom"]
        W_Atom["sidebarWidthAtom"]
        F_Atom["focusModeAtom"]
        C_Atom["chatPanelViewAtom"]
        
        Sidebar_Comp["Sidebar.tsx"]
        Chat_Comp["ChatPane/index.tsx"]
    end

    S --> Sidebar_Comp
    Sidebar_Comp -.-> S_Atom
    Sidebar_Comp -.-> W_Atom
    CP --> Chat_Comp
    Chat_Comp -.-> F_Atom
    Chat_Comp -.-> C_Atom
```
Sources: [apps/desktop/src/components/layout/new-shell/Sidebar.tsx:120-132](), [apps/desktop/src/components/layout/new-shell/state/ui.ts:7-113](), [apps/desktop/src/components/panes/ChatPane/index.tsx:1-252]()

---

