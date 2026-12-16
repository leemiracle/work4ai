<!-- source: DeepWiki mcp.deepwiki.com · repo actualbudget/actual · page 11 Electron Desktop App · fetched 2026-11-12 -->

# Electron Desktop App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/e2e/page-models/bootstrap-page.ts](packages/desktop-client/e2e/page-models/bootstrap-page.ts)
- [packages/desktop-client/src/components/HelpMenu.tsx](packages/desktop-client/src/components/HelpMenu.tsx)
- [packages/desktop-electron/e2e/__screenshots__/onboarding.test.ts/Onboarding-checks-the-page-visuals-1-linux.png](packages/desktop-electron/e2e/__screenshots__/onboarding.test.ts/Onboarding-checks-the-page-visuals-1-linux.png)
- [packages/desktop-electron/e2e/__screenshots__/onboarding.test.ts/Onboarding-starts-the-sync-server-and-navigates-to-bootstrap-page-1-linux.png](packages/desktop-electron/e2e/__screenshots__/onboarding.test.ts/Onboarding-starts-the-sync-server-and-navigates-to-bootstrap-page-1-linux.png)
- [packages/desktop-electron/index.ts](packages/desktop-electron/index.ts)
- [packages/desktop-electron/menu.ts](packages/desktop-electron/menu.ts)
- [packages/desktop-electron/preload.ts](packages/desktop-electron/preload.ts)
- [packages/desktop-electron/security.ts](packages/desktop-electron/security.ts)
- [packages/desktop-electron/server.ts](packages/desktop-electron/server.ts)
- [packages/desktop-electron/window-state.ts](packages/desktop-electron/window-state.ts)
- [packages/loot-core/src/types/models/import-transaction.ts](packages/loot-core/src/types/models/import-transaction.ts)
- [packages/loot-core/typings/window.ts](packages/loot-core/typings/window.ts)

</details>



The Electron desktop application serves as a cross-platform wrapper for Actual, providing a native experience with local filesystem access, window management, and specialized background processes. It encapsulates the React frontend and the `loot-core` backend into a single executable, managing the lifecycle of both through Electron's multi-process architecture.

### High-Level Architecture

The desktop application consists of three primary process types:
1.  **Main Process**: Manages the application lifecycle, native menus, and window state [packages/desktop-electron/index.ts:69-71]().
2.  **Renderer Process**: The "Client" window which runs the React UI [packages/desktop-electron/index.ts:69]().
3.  **Utility Processes**: Background processes created via `utilityProcess.fork` to run the `loot-core` backend and an optional local sync server [packages/desktop-electron/index.ts:185-189]().

#### System Process Relationship
This diagram illustrates how the Electron Main process orchestrates the different components of the desktop suite.

```mermaid
graph TD
    subgraph "Electron_Main_Process"
        Main["index.ts (Main)"]
        Menu["menu.ts (Native Menu)"]
        WinState["window-state.ts"]
    end

    subgraph "Renderer_Process"
        UI["Desktop Client (React)"]
        Preload["preload.ts (Context Bridge)"]
    end

    subgraph "Utility_Processes"
        Backend["server.ts (loot-core)"]
        SyncServer["Sync Server (Local)"]
    end

    Main -->|Manages| UI
    Main -->|Forks| Backend
    Main -->|Forks| SyncServer
    Main -->|Loads/Saves| WinState
    Main -->|Sets| Menu
    UI -->|Invoke/Send| Preload
    Preload -->|IPC| Main
    Main -->|Message Passing| Backend
```
**Sources:** [packages/desktop-electron/index.ts:69-71](), [packages/desktop-electron/index.ts:185-189](), [packages/desktop-electron/menu.ts:4-10](), [packages/desktop-electron/preload.ts:14-111]()

---

### Electron Main Process

The entry point for the desktop application is `packages/desktop-electron/index.ts`. It is responsible for initializing the environment, setting up security protocols, and managing the `BrowserWindow` instance.

Key responsibilities include:
*   **Window Management**: Persisting and restoring window dimensions and positions using `window-state.ts` [packages/desktop-electron/window-state.ts:49-56]().
*   **Native Menus**: Constructing the system menu bar, including platform-specific logic for macOS [packages/desktop-electron/menu.ts:126-175]().
*   **IPC Communication**: Routing messages between the UI renderer and the background backend process. The main process listens for 'message' events and forwards them to the client window [packages/desktop-electron/index.ts:201-216]().
*   **Protocol Registration**: Registering the `app://` scheme to handle local asset loading [packages/desktop-electron/index.ts:47-49]().

For details, see [Electron Main Process](#11.1).

**Sources:** [packages/desktop-electron/index.ts:1-49](), [packages/desktop-electron/window-state.ts:1-12](), [packages/desktop-electron/menu.ts:126-175]()

---

### Desktop Platform Shims

Actual uses a platform abstraction layer to allow the same core logic to run in both web browsers and the Electron desktop app. The `loot-core` package is initialized within a utility process by `server.ts` [packages/desktop-electron/server.ts:34-46]().

In the Electron environment:
*   **Communication**: The `preload.ts` script exposes an `Actual` object to the renderer's global `window` scope using `contextBridge` [packages/desktop-electron/preload.ts:14-111](). This bridge maps high-level UI requests to `ipcRenderer.invoke` calls.
*   **Filesystem**: Directly accesses the local disk using Node.js `fs` APIs, unlike the browser version. Data is stored in directories defined by `ACTUAL_DATA_DIR` and `ACTUAL_DOCUMENT_DIR` [packages/desktop-electron/index.ts:58-64]().
*   **Security**: `security.ts` enforces strict policies, including disabling `nodeIntegration` and preventing navigation to untrusted origins [packages/desktop-electron/security.ts:3-19]().

#### Bridge Mapping: Code Entity to API
The following diagram maps how the `Actual` global object in the renderer communicates with the Main process.

```mermaid
graph LR
    subgraph "Renderer_Space"
        HelpMenu["HelpMenu.tsx"]
        WindowActual["window.Actual"]
    end

    subgraph "Preload_Bridge"
        Preload["preload.ts"]
    end

    subgraph "Main_Process_Space"
        IPCMain["ipcMain.handle"]
        Shell["shell.openExternal"]
    end

    HelpMenu -->|Calls| WindowActual
    WindowActual -->|"openURLInBrowser()"| Preload
    Preload -->|"ipcRenderer.invoke('open-external-url')"| IPCMain
    IPCMain -->|Executes| Shell
```

For details, see [Desktop Platform Shims](#11.2).

**Sources:** [packages/desktop-electron/preload.ts:14-111](), [packages/desktop-electron/index.ts:58-65](), [packages/desktop-electron/security.ts:1-33](), [packages/desktop-client/src/components/HelpMenu.tsx:37-39]()

---

### Desktop Specific Features

The desktop application includes features not available in the standard web deployment:
*   **Local Sync Server**: The ability to spin up a local instance of the sync server within the app [packages/desktop-electron/index.ts:219-250]().
*   **OAuth Callback Server**: A temporary local HTTP server (port 3010) to handle OpenID Connect authentication redirects [packages/desktop-electron/index.ts:93-140]().
*   **Native Dialogs**: Integration with system file pickers for importing and exporting data via `openFileDialog` and `saveFile` [packages/desktop-electron/preload.ts:50-64]().
*   **Keyboard Shortcuts**: Native menu accelerators for Undo/Redo that trigger JavaScript actions (`__actionsForMenu.undo()`) in the renderer [packages/desktop-electron/menu.ts:67-92]().

| Feature | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Window State** | Persisted to `window.json` in user data dir | [packages/desktop-electron/window-state.ts:51-56]() |
| **Security** | Sandbox and context isolation configured in `security.ts` | [packages/desktop-electron/security.ts:3-19]() |
| **Logging** | Backend logs piped to Main and then to Renderer console | [packages/desktop-electron/index.ts:77-91]() |
| **Global Prefs** | Stored in `global-store.json` for app-wide settings | [packages/desktop-electron/index.ts:146-161]() |

**Sources:** [packages/desktop-electron/index.ts:93-140](), [packages/desktop-electron/index.ts:219-250](), [packages/desktop-electron/menu.ts:67-92](), [packages/desktop-client/src/components/HelpMenu.tsx:83-90]()

---

