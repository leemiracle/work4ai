<!-- source: DeepWiki mcp.deepwiki.com · repo OpenWhispr/openwhispr · page 2 Architecture · fetched 2026-11-25 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.js](main.js)
- [preload.js](preload.js)
- [src/App.jsx](src/App.jsx)
- [src/components/SettingsPage.tsx](src/components/SettingsPage.tsx)
- [src/helpers/environment.js](src/helpers/environment.js)
- [src/helpers/ipcHandlers.js](src/helpers/ipcHandlers.js)
- [src/helpers/whisper.js](src/helpers/whisper.js)
- [src/helpers/whisperServer.js](src/helpers/whisperServer.js)
- [src/helpers/windowManager.js](src/helpers/windowManager.js)
- [src/types/electron.ts](src/types/electron.ts)
- [test/helpers/whisperGpuResolve.test.js](test/helpers/whisperGpuResolve.test.js)
- [test/helpers/whisperServerVadArgs.test.js](test/helpers/whisperServerVadArgs.test.js)

</details>



OpenWhispr is architected as an Electron application, leveraging Electron's distinct main and renderer process model to separate system-level responsibilities from the user interface. This architecture enables robust control over OS integrations, native resource management, and secure IPC communication while providing a rich React-based frontend experience.

This page offers a high-level overview of the core architectural layers and their relationships. For in-depth technical details, each major subsystem is covered in dedicated child pages:

- **[Electron Process Architecture](#2.1)** — Explains the separation between the main process (Node.js backend) and renderer process (React UI), the React app’s entry point (`App.jsx`), and the IPC communication bridge.
- **[Window Management System](#2.2)** — Details the `WindowManager` class managing multiple windows such as the main dictation overlay, control panel, agent overlay, transcription preview, and tray integration, including OS-specific window behaviors.
- **[Manager System and Core Services](#2.3)** — Describes the specialized manager classes handling environment configuration, database access, clipboard management, sidecar processes, and other core services.
- **[IPC Communication Layer](#2.4)** — Covers the IPC handlers in the main process, the secure `electronAPI` exposed in the renderer preload script, and supporting type definitions enforcing safe cross-process messaging.

---

## Electron Process Architecture Overview

OpenWhispr’s architecture aligns with Electron’s multi-process model, primarily comprising:

- **Main Process** (Node.js): Controls native OS integration, window lifecycle, system permissions, background services, and native binary management.
- **Renderer Processes** (Chromium): Run sandboxed React frontend applications with context isolation.

The main process initializes core subsystems including the `WindowManager`, `TrayManager`, and IPC handlers from `ipcHandlers.js`. It also configures platform-specific behaviors and environment variables early during startup ([main.js:1-134](), [main.js:89-98]()).

The React UI bootstrap begins inside the renderer process, with the entry component `App.jsx` responsible for rendering the main dictation interface and coordinating frontend state ([src/App.jsx:1-169]()).

Communication between main and renderer happens exclusively through securely exposed IPC channels defined in the `preload.js` script. This context bridge exposes a curated `electronAPI` allowing the renderer to invoke backend operations and subscribe to events without exposing privileged Node.js APIs directly ([preload.js:1-136]()).

```mermaid
graph TB
    subgraph "Main Process (Node.js)"
        MainInit["Startup & Initialization<br/>main.js:1-134"]
        InitializeManagers["Initialize Core Managers<br/>main.js:212-221"]
        WindowMgr[/"WindowManager<br/>src/helpers/windowManager.js"/]
        TrayMgr[/"TrayManager<br/>src/helpers/tray.js"/]
        IPCHandlers[/"IPC Handlers<br/>src/helpers/ipcHandlers.js"/]
    end

    subgraph "Renderer Process (React / Chromium)"
        ReactApp["React UI Entry<br/>App.jsx"]
    end

    subgraph "Preload Script (IPC Bridge)"
        ElectronAPI["electronAPI<br/>preload.js"]
    end

    MainInit --> InitializeManagers
    InitializeManagers --> WindowMgr
    InitializeManagers --> TrayMgr
    InitializeManagers --> IPCHandlers
    WindowMgr -->|Controls| ReactApp
    ReactApp -->|IPC Renderer.invoke()| ElectronAPI
    ElectronAPI -->|ipcMain.handle()| IPCHandlers
    IPCHandlers --> WindowMgr
    IPCHandlers --> TrayMgr
```

**Sources:** [main.js:1-134](), [main.js:89-98](), [src/helpers/windowManager.js:47-169](), [src/helpers/ipcHandlers.js:1-151](), [preload.js:1-136](), [src/App.jsx:1-169]()

---

## Window Management System

OpenWhispr manages several distinct windows coordinated through a central `WindowManager` class. This manager handles:

- **Main Window:** A floating translucent dictation overlay with click-through interactivity mechanisms.
- **Control Panel:** The main UI window for accessing history, notes, and settings.
- **Agent Overlay:** A dedicated overlay for AI agent interactions and chat.
- **Transcription Preview Window:** Displays live transcription text during sessions.
- **System Tray Integration:** Manages tray icon, context menu, and platform-specific interaction.

The `WindowManager` also orchestrates window positioning, resizing logic, and platform-specific always-on-top behavior especially on Windows and macOS. It listens for global hotkeys and routes user events appropriately ([src/helpers/windowManager.js:47-169]()).

```mermaid
classDiagram
    class WindowManager {
        -mainWindow: BrowserWindow
        -controlPanelWindow: BrowserWindow
        -agentDictationPillWindow: BrowserWindow
        -tray: Tray
        +createMainWindow()
        +showControlPanel()
        +toggleAgentOverlay()
        +manageAlwaysOnTop()
    }

    class HotkeyManager {
        +registerGlobalHotkeys()
    }

    WindowManager --> HotkeyManager : owns
    WindowManager --> BrowserWindow : manages multiple
    WindowManager --> Tray : manages system tray
```

**Sources:** [src/helpers/windowManager.js:47-169](), [src/helpers/tray.js:7-14]()

---

## Manager System and Core Services

The application uses a modular manager pattern where each manager encapsulates a domain:

| Manager             | Responsibility                                                                           | Location                          |
|---------------------|------------------------------------------------------------------------------------------|---------------------------------|
| `EnvironmentManager` | Loads and persists environment config and encrypted secrets (.env, secure storage).      | [src/helpers/environment.js]()   |
| `DatabaseManager`    | SQLite database access, schema management, and transcription history persistence.         | [CLAUDE.md:14-14]() (referenced)|
| `ClipboardManager`   | Cross-platform clipboard access and paste automation strategies.                         | [CLAUDE.md:55-58]() (referenced)|
| `HotkeyManager`      | Global hotkey registration and handling, integrated with WindowManager.                  | [src/helpers/windowManager.js]() |
| `Sidecar Registry`   | Tracks background transcription and AI reasoning sidecars and manages their lifecycles. | [src/helpers/ipcHandlers.js:70-75]() |
| `WhisperManager`     | Manages whisper.cpp local transcription server lifecycle, model management, GPU usage.   | [src/helpers/whisper.js:58-184]()|

These manager classes interact under the orchestration of IPC handlers to coordinate multi-component operations like transcription, AI reasoning, and UI updates.

**Sources:** [src/helpers/environment.js:68-213](), [src/helpers/ipcHandlers.js:1-151](), [src/helpers/whisper.js:58-184]()

---

## IPC Communication Layer

Communication between the tightly sandboxed renderer and the privileged main process relies on a clear IPC protocol enforced via the `preload.js` script and IPC handlers:

- The **preload bridge** exposes a secure `electronAPI` object with asynchronous methods and event subscriptions to the renderer process ([preload.js:60-136]()).
- The **main process IPC handlers** are implemented in `ipcHandlers.js`, which processes incoming requests, relays commands to managers, and returns promises with serialized results or errors ([src/helpers/ipcHandlers.js:35-45]()).
- This communication ensures security by forbidding direct Node.js API access from the renderer and serializing error information for consistent handling.
  
Interaction is typically initiated by React UI components or custom hooks invoking methods on `electronAPI`. The IPC handlers then delegate to appropriate managers (e.g., `WindowManager`, `DatabaseManager`, `WhisperManager`) and return results.

```mermaid
graph LR
    subgraph "Renderer Process (React)"
        ReactUI["ControlPanel.tsx, App.jsx"]
        Hooks["useSettings.ts, useAudioRecording.ts"]
    end

    subgraph "Preload Script (IPC Bridge)"
        ElectronAPI["window.electronAPI<br/>preload.js"]
    end

    subgraph "Main Process"
        IPCHandlers["ipcMain Handlers<br/>src/helpers/ipcHandlers.js"]
        WindowMgr["WindowManager"]
        DBMgr["DatabaseManager"]
        WhisperMgr["WhisperManager"]
    end

    ReactUI --> Hooks
    Hooks --> ElectronAPI
    ElectronAPI -- IPC invoke --> IPCHandlers
    IPCHandlers --> WindowMgr
    IPCHandlers --> DBMgr
    IPCHandlers --> WhisperMgr
    WindowMgr -- sends events --> ElectronAPI
    ElectronAPI -- event listener callbacks --> Hooks
```

**Sources:** [preload.js:63-136](), [src/helpers/ipcHandlers.js:35-45](), [src/helpers/ipcHandlers.js:70-75](), [src/helpers/windowManager.js:47-169]()

---

## Summary

OpenWhispr's architecture is comprised of:

- A **main Electron process** managing OS/native integrations, multiplexing multiple windows, and running core managers for environment, database, clipboard, and transcription services.
- A **renderer process** running a React frontend inside a sandboxed Chromium context, interacting with the main process solely via a well-defined IPC bridge.
- Multiple **manager subsystems** encapsulated into classes responsible for different domains like window control, transcription backend lifecycles (`WhisperManager`), and global input (hotkeys, clipboard).
- A **secure IPC communication layer** implemented with Electron's `contextBridge` and `ipcMain` handlers facilitating command/query exchanges and event streams, providing a strict security boundary.

For a deeper dive into each of these key subsystems and their inner workings, please refer to their respective child pages:

- [Electron Process Architecture](#2.1)
- [Window Management System](#2.2)
- [Manager System and Core Services](#2.3)
- [IPC Communication Layer](#2.4)

---

**Sources:**  
[main.js:1-134]()  
[src/helpers/windowManager.js:47-169]()  
[src/helpers/ipcHandlers.js:1-151]()  
[preload.js:1-136]()  
[src/App.jsx:1-169]()  
[src/helpers/environment.js:68-213]()  
[src/helpers/whisper.js:58-184]()

---

