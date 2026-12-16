<!-- source: DeepWiki mcp.deepwiki.com · repo syrizelink/OpenFic · page 7 Desktop Application (Electron) · fetched 2026-11-12 -->

# Desktop Application (Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- desktop/src/main/ipc.ts
- desktop/src/main/main.ts
- desktop/src/main/runtime/archive.ts
- desktop/src/main/runtime/openfic-commands.ts
- desktop/src/main/runtime/openfic.ts
- desktop/src/main/runtime/python-assets.ts
- desktop/src/main/runtime/python.ts
- desktop/src/main/runtime/setup-runner.ts
- desktop/src/preload/preload.mts
- desktop/src/shared/ipc.ts
- desktop/src/ui/app.tsx
- desktop/src/ui/components/header.tsx
- desktop/src/ui/global.d.ts
- desktop/src/ui/locales/en.json
- desktop/src/ui/locales/zh-CN.json
- desktop/src/ui/pages/setup/page.tsx
- desktop/src/ui/pages/setup/setup.css
- desktop/src/ui/styles.css

</details>



The OpenFic desktop application provides a self-contained shell for the OpenFic ecosystem. It is responsible for managing the lifecycle of the local Python backend, provisioning the necessary runtime environment (Portable Python and the OpenFic CLI), and providing a unified UI for both local and remote instances.

### System Architecture Overview

The desktop application is built on Electron and consists of three primary layers:
1.  **Main Process**: Manages system-level concerns including the Python backend lifecycle, configuration persistence, and the auto-update state machine [desktop/src/main/main.ts:26-30]().
2.  **Preload Script**: Exposes a secure `openficDesktop` API to the frontend via a `contextBridge`, enabling IPC communication without exposing full Node.js capabilities [desktop/src/preload/preload.mts:76-130]().
3.  **Shell UI**: A React-based interface that handles the setup wizard, instance switching, and the custom title bar [desktop/src/ui/app.tsx:183-205]().

#### Code Entity Mapping

```mermaid
graph TD
    subgraph "Desktop Shell (Renderer)"
        UI["App Component"] -- "calls" --> API["openficDesktop API"]
        Header["DesktopHeader"] -- "pings" --> Ping["pingInstance"]
    end

    subgraph "Electron Main Process"
        IPC["ipcMain Handlers"] -- "manages" --> Config["DesktopConfig"]
        IPC -- "controls" --> Runtime["OpenFic Runtime Manager"]
        Runtime -- "spawns" --> PyProc["Python Backend Process"]
        Updater["AppUpdater"] -- "notifies" --> IPC
    end

    API -- "IpcChannels" --> IPC
    PyProc -- "HTTP/Socket.IO" --> UI
```
**Sources:** [desktop/src/main/main.ts:7-13](), [desktop/src/preload/preload.mts:76-130](), [desktop/src/shared/ipc.ts:3-52]()

---

### Instance & Session Management

OpenFic supports multiple "instances," which can be either **local** (running a managed Python backend on the user's machine) or **remote** (connecting to a FastAPI server via URL) [desktop/src/shared/ipc.ts:142-148]().

*   **Session Isolation**: Each instance is assigned a unique `partition`. The Electron shell ensures that webview sessions and local storage are isolated between instances [desktop/src/preload/preload.mts:82-83]().
*   **Lifecycle Control**: The `switchInstance` flow involves stopping the current backend (if local), updating the `DesktopConfig`, and re-initializing the startup sequence for the new instance [desktop/src/main/main.ts:172-190]().
*   **Health Checks**: The shell uses a ping system to monitor the latency and availability of both local and remote instances, displaying status indicators in the instance switcher [desktop/src/ui/components/header.tsx:156-177]().

**Sources:** [desktop/src/main/main.ts:196-204](), [desktop/src/ui/components/header.tsx:124-132](), [desktop/src/shared/ipc.ts:91-93]()

---

### IPC Architecture

The application utilizes a structured IPC (Inter-Process Communication) pattern using the `IpcChannels` constant to prevent string-based errors [desktop/src/shared/ipc.ts:3-52]().

| Channel Group | Purpose | Key Functions |
| :--- | :--- | :--- |
| `config:*` | Persistent desktop settings | `getConfig`, `saveConfig` |
| `app:*` | Startup and initialization | `initializeApp`, `cancelStartup` |
| `setup:*` | Runtime provisioning | `installRuntime`, `inspectLocalRuntime` |
| `instance:*` | Instance lifecycle | `switchInstance`, `deleteInstance`, `pingInstance` |
| `data:*` | Database & file management | `migrateData`, `backupData`, `restoreData` |
| `window:*` | Shell window control | `minimizeWindow`, `toggleFullScreen` |

**Sources:** [desktop/src/shared/ipc.ts:3-52](), [desktop/src/main/ipc.ts:163-177]()

---

### Subsystems

#### [Local Runtime Provisioning](#7.1)
OpenFic automates the setup of a local AI environment. This includes downloading a **Portable Python** distribution, bootstrapping the `uv` package manager, and installing the `openfic` Python package into a dedicated virtual environment [desktop/src/main/runtime/openfic.ts:23-24](). It also handles database maintenance phases (pruning, vacuuming) during the backend startup [desktop/src/shared/ipc.ts:150-164]().
*   *For details, see [Local Runtime Provisioning](#7.1).*

#### [Desktop Shell UI & IPC](#7.2)
The shell provides a custom frame with a specialized title bar (`DesktopHeader`) that includes navigation (back/forward), instance switching, and system status pings [desktop/src/ui/components/header.tsx:102-121](). It manages the **Setup Wizard** for first-time users and provides the `openficDesktop` bridge for the frontend [desktop/src/preload/preload.mts:76-130]().
*   *For details, see [Desktop Shell UI & IPC](#7.2).*

#### [Auto-Update System](#7.3)
The application integrates `electron-updater` to provide seamless background updates. The system tracks update states (checking, downloading, downloaded) and surfaces them through `DesktopNotices` and progress indicators in the header [desktop/src/shared/ipc.ts:196-207]().
*   *For details, see [Auto-Update System](#7.3).*

---

### Startup Flow

The startup sequence is a multi-step state machine that ensures the environment is ready before showing the editor.

```mermaid
sequenceDiagram
    participant UI as BootPage
    participant Main as Main Process
    participant Runtime as Runtime Manager
    participant Backend as Python Backend

    UI->>Main: initializeApp()
    Main->>Main: loadConfig()
    alt Mode: Local
        Main->>Runtime: ensurePortablePython()
        Runtime-->>Main: Python Ready
        Main->>Runtime: ensureOpenFicRuntime()
        Runtime-->>Main: CLI Ready
        Main->>Backend: startLocalOpenFicBackend()
        Backend->>Backend: maintainDatabase (Pruning/Vacuum)
        Backend-->>Main: Port Bound
    else Mode: Remote
        Main->>Backend: verifyRemoteUrl()
    end
    Main->>Main: checkCompatibility()
    Main-->>UI: status: "ready"
```
**Sources:** [desktop/src/main/main.ts:114-190](), [desktop/src/main/runtime/openfic.ts:180-186](), [desktop/src/shared/ipc.ts:150-164]()

---

