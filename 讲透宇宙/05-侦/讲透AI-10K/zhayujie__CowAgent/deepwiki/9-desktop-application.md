<!-- source: DeepWiki mcp.deepwiki.com · repo zhayujie/CowAgent · page 9 Desktop Application · fetched 2026-11-19 -->

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [desktop/package.json](desktop/package.json)
- [desktop/resources/icon.icns](desktop/resources/icon.icns)
- [desktop/resources/icon.ico](desktop/resources/icon.ico)
- [desktop/resources/icon.png](desktop/resources/icon.png)
- [desktop/src/main/index.ts](desktop/src/main/index.ts)
- [desktop/src/main/menu.ts](desktop/src/main/menu.ts)
- [desktop/src/main/preload.ts](desktop/src/main/preload.ts)
- [desktop/src/main/tray.ts](desktop/src/main/tray.ts)
- [desktop/src/renderer/src/App.tsx](desktop/src/renderer/src/App.tsx)
- [desktop/src/renderer/src/components/KnowledgeGraph.tsx](desktop/src/renderer/src/components/KnowledgeGraph.tsx)
- [desktop/src/renderer/src/components/OnboardingWizard.tsx](desktop/src/renderer/src/components/OnboardingWizard.tsx)
- [desktop/src/renderer/src/i18n.ts](desktop/src/renderer/src/i18n.ts)
- [desktop/src/renderer/src/pages/KnowledgePage.tsx](desktop/src/renderer/src/pages/KnowledgePage.tsx)
- [desktop/src/renderer/src/types.ts](desktop/src/renderer/src/types.ts)

</details>



The CowAgent desktop application provides a cross-platform, native GUI experience for macOS, Windows, and Linux. It is built using **Electron**, leveraging a multi-process architecture that integrates a **React/Vite** frontend with a bundled **Python backend**.

## Architecture Overview

The application follows the standard Electron process model, where a Node.js-based Main Process manages the application lifecycle and native OS integration, while a Renderer Process handles the user interface.

### System Components Diagram

The following diagram illustrates the relationship between the Electron processes, the Python backend, and the local filesystem.

**Desktop System Orchestration**
```mermaid
graph TD
    subgraph "Electron Main Process (Node.js)"
        Main["index.ts (Entry)"]
        PM["python-manager.ts (PythonBackend)"]
        Tray["tray.ts (System Tray)"]
        Update["updater.ts (Auto-update)"]
        Menu["menu.ts (App Menu)"]
    end

    subgraph "Electron Renderer Process (React)"
        App["App.tsx (Routing)"]
        API["apiClient (HTTP Layer)"]
        Store["zustand Stores (sessionStore)"]
    end

    subgraph "Python Backend (Sidecar)"
        PyApp["app.py (Flask/WebChannel)"]
        Workspace["Workspace (Files/Logs)"]
    end

    Main -->|spawn/manage| PM
    PM -->|executes| PyApp
    App -->|IPC via preload.ts| Main
    API -->|REST/SSE| PyApp
    PyApp -->|writes| Workspace
    Main -->|persists| WindowState["window-state.json"]
```
Sources: `desktop/src/main/index.ts:1-15`(), `desktop/src/main/python-manager.ts`(), `desktop/src/renderer/src/App.tsx:26-38`(), `desktop/package.json:54-66`()

---

## Core Subsystems

### 1. Main Process & Backend Management
The main process, defined in `desktop/src/main/index.ts`, acts as the application's orchestrator. Its primary responsibility is managing the lifecycle of the Python backend via the `PythonBackend` class.

*   **Backend Orchestration**: The main process locates the Python executable and starts the agent service, communicating the assigned port to the renderer via IPC `[desktop/src/main/index.ts:158-175]()`.
*   **Native Integration**: Handles system tray icons `[desktop/src/main/tray.ts]()`, application menus `[desktop/src/main/menu.ts]()`, and native file/directory pickers `[desktop/src/main/index.ts:191-204]()`.
*   **Window State**: Persists window dimensions and position to `window-state.json` to maintain user preferences across restarts `[desktop/src/main/index.ts:54-76]()`.

For details on window management and the sidecar lifecycle, see **[Electron Main Process](#9.1)**.

### 2. Renderer (React UI)
The renderer process is a modern React application built with Vite. It provides the interface for chat, agent configuration, and specialized views for system capabilities.

*   **Dynamic Routing**: Uses `react-router-dom` to switch between `ChatPage`, `KnowledgePage`, `SkillsPage`, and others `[desktop/src/renderer/src/App.tsx:125-136]()`.
*   **State Management**: Utilizes `zustand` stores (e.g., `sessionStore`, `uiStore`) to manage local application state and message history `[desktop/src/renderer/src/App.tsx:10-13]()`.
*   **I18n**: Features a built-in translation system supporting English and Chinese `[desktop/src/renderer/src/i18n.ts]()`.

For details on UI components and frontend state, see **[Desktop Renderer (React UI)](#9.2)**.

### 3. IPC Bridge
The communication between the secure Renderer and the privileged Main process is facilitated by a preload script.

| API Method | Description | IPC Channel |
| :--- | :--- | :--- |
| `getBackendPort` | Retrieves the port the Python service is running on. | `get-backend-port` |
| `onBackendStatus` | Subscribes to backend lifecycle events (starting, ready, error). | `backend-status` |
| `selectFile` | Opens a native OS file selection dialog. | `select-file` |
| `checkForUpdate` | Triggers the `electron-updater` logic. | `update-check` |

Sources: `desktop/src/main/preload.ts:3-51`(), `desktop/src/renderer/src/types.ts:5-28`()

---

## Code Entity Space Mapping

This diagram maps the high-level application features to the specific code entities that implement them within the `desktop/` directory.

**Feature to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Main Process Entities"
        Idx["index.ts (Window/App)"]
        PM["python-manager.ts (Backend)"]
        Upd["updater.ts (Auto-update)"]
    end

    subgraph "Renderer Entities"
        App["App.tsx (Root)"]
        CP["ChatPage.tsx (Messaging)"]
        KP["KnowledgePage.tsx (Personal Wiki)"]
        OC["apiClient (Network)"]
    end

    subgraph "Shared Definitions"
        Types["types.ts (Interfaces)"]
        I18n["i18n.ts (Locales)"]
    end

    Idx -.->|loads| App
    PM -.->|status| Types
    OC -.->|fetches| CP
    KP -.->|uses| I18n
```
Sources: `desktop/src/renderer/src/App.tsx`(), `desktop/src/renderer/src/types.ts`(), `desktop/src/renderer/src/api/client.ts`()

---

## Build and Distribution

The application uses `electron-builder` for packaging. The build configuration is defined in `desktop/package.json`.

*   **Bundling**: The Python backend is compiled (e.g., via PyInstaller) and included as an `extraResource` in the final package `[desktop/package.json:54-58]()`.
*   **Platform Targets**: Supports `.dmg` (macOS), `.exe` (NSIS for Windows), and Linux binaries `[desktop/package.json:67-90]()`.
*   **Auto-Updates**: Integrated with GitHub Releases via `electron-updater` `[desktop/package.json:97-101]()`.

Sources: `desktop/package.json:16-18, 44-101`()

---

