<!-- source: DeepWiki mcp.deepwiki.com · repo slopus/happy · page 9 Codium Desktop App · fetched 2026-11-19 -->

# Codium Desktop App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/codium/.gitignore](packages/codium/.gitignore)
- [packages/codium/electron.vite.config.ts](packages/codium/electron.vite.config.ts)
- [packages/codium/package.json](packages/codium/package.json)
- [packages/codium/sources/app/components/MainSidebar.tsx](packages/codium/sources/app/components/MainSidebar.tsx)
- [packages/codium/sources/app/components/terminal/TerminalHost.tsx](packages/codium/sources/app/components/terminal/TerminalHost.tsx)
- [packages/codium/sources/app/components/terminal/TerminalPane.tsx](packages/codium/sources/app/components/terminal/TerminalPane.tsx)
- [packages/codium/sources/app/layouts/MainLayout.tsx](packages/codium/sources/app/layouts/MainLayout.tsx)
- [packages/codium/sources/app/layouts/RootLayout.tsx](packages/codium/sources/app/layouts/RootLayout.tsx)
- [packages/codium/sources/app/routes.tsx](packages/codium/sources/app/routes.tsx)
- [packages/codium/sources/app/state.ts](packages/codium/sources/app/state.ts)
- [packages/codium/sources/boot/main/index.ts](packages/codium/sources/boot/main/index.ts)
- [packages/codium/sources/boot/preload/index.d.ts](packages/codium/sources/boot/preload/index.d.ts)
- [packages/codium/sources/boot/preload/index.ts](packages/codium/sources/boot/preload/index.ts)
- [packages/codium/sources/env.d.ts](packages/codium/sources/env.d.ts)
- [packages/codium/sources/index.css](packages/codium/sources/index.css)
- [packages/codium/tsconfig.node.json](packages/codium/tsconfig.node.json)
- [packages/codium/tsconfig.web.json](packages/codium/tsconfig.web.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



The **Codium** package (`packages/codium`) is an Electron-based desktop application providing a native interface for AI coding sessions within the Happy ecosystem [package.json:35](). It leverages a multi-process architecture to provide a high-performance UI alongside native capabilities like Pseudo-Terminal (PTY) management and system theme integration.

### High-Level Component Interaction

The following diagram illustrates how the Codium desktop application bridges the user's natural language intent with local code execution via the PTY and IPC layers.

**Diagram: Codium Process & Entity Mapping**
```mermaid
graph TD
    subgraph "Renderer Process (Web Context)"
        UI["React UI (sources/app)"]
        Router["react-router-dom (router)"]
        Jotai["Jotai State (sidebarOpenAtom)"]
        WTerm["@wterm/react (TerminalHost)"]
    end

    subgraph "Preload Script (Bridge)"
        WindowPTY["window.pty API"]
        WindowWin["window.win API"]
        WindowTheme["window.theme API"]
    end

    subgraph "Main Process (Node.js Context)"
        IPCMain["ipcMain Handlers"]
        PTYMgr["node-pty (ptys Map)"]
        NativeTheme["electron.nativeTheme"]
        BrowserWin["BrowserWindow Instance"]
    end

    UI --> WindowPTY
    WindowPTY -- "ipcRenderer.invoke('pty:create')" --> IPCMain
    IPCMain --> PTYMgr
    PTYMgr -- "p.onData" --> WindowPTY
    WindowPTY -- "pty:data:id" --> WTerm
    
    NativeTheme -- "nativeTheme.on('updated')" --> WindowTheme
    WindowTheme -- "theme:updated" --> UI
```
Sources: [packages/codium/sources/boot/main/index.ts:26-56](), [packages/codium/sources/boot/preload/index.ts:30-49](), [packages/codium/sources/app/state.ts:1-12](), [packages/codium/sources/app/layouts/MainLayout.tsx:1-10]()

---

## Architecture & Build Pipeline

Codium uses `electron-vite` to manage the distinct build requirements of the Main, Preload, and Renderer processes [electron.vite.config.ts:6-38]().

*   **Main Process**: Runs in a Node.js environment, handling window lifecycle, native menus, and PTY spawning via `node-pty` [packages/codium/sources/boot/main/index.ts:6-7]().
*   **Preload Script**: Acts as a secure bridge, exposing specific IPC-based APIs to the renderer via `contextBridge` while keeping the renderer isolated [packages/codium/sources/boot/preload/index.ts:51-60]().
*   **Renderer Process**: A standard React application styled with Tailwind CSS [electron.vite.config.ts:31]().

For details on the build configuration and process isolation, see [Architecture & Build Pipeline](#9.1).

**Sources:** [packages/codium/electron.vite.config.ts:1-38](), [packages/codium/package.json:8-9]()

---

## IPC & PTY Integration

The core desktop functionality is powered by a custom IPC protocol that enables the React frontend to interact with the host operating system.

### PTY Management
Codium manages a collection of pseudo-terminals using a `Map<string, pty.IPty>` in the main process [packages/codium/sources/boot/main/index.ts:26](). The `pty:create` handler initializes shells (e.g., `zsh`, `powershell.exe`) and pipes data back to the renderer via specific ID-based channels like `pty:data:${id}` [packages/codium/sources/boot/main/index.ts:31-51]().

### Window & Theme APIs
*   **Theme API**: Synchronizes the application's CSS variables with the system's light/dark mode [packages/codium/sources/boot/preload/index.ts:7-16]().
*   **Win API**: Provides synchronous and asynchronous checks for fullscreen states to adjust UI layouts [packages/codium/sources/boot/preload/index.ts:20-28]().

For details on the IPC bridge and terminal lifecycle, see [IPC & PTY Integration](#9.2).

**Sources:** [packages/codium/sources/boot/main/index.ts:26-83](), [packages/codium/sources/boot/preload/index.ts:30-49](), [packages/codium/sources/boot/preload/index.d.ts:12-19]()

---

## UI & Application Pages

The renderer is a React application utilizing `react-router-dom` for navigation and `jotai` for atomic state management [packages/codium/sources/app/routes.tsx:13-40]().

### Routing Structure
The application uses a `HashRouter` to support Electron's filesystem-based loading [packages/codium/sources/app/routes.tsx:13](). Major routes include:
*   `/chat/new` and `/chat/:id`: Primary AI interaction interfaces [packages/codium/sources/app/routes.tsx:21-22]().
*   `/terminal/:id`: Native terminal sessions integrated into the UI [packages/codium/sources/app/routes.tsx:25]().
*   `/settings/*`: Configuration for appearance and general app behavior [packages/codium/sources/app/routes.tsx:31-36]().

### State Management
Jotai atoms like `sidebarOpenAtom` and `terminalsAtom` manage the UI's reactive state across layouts [packages/codium/sources/app/state.ts:3-12]().

For details on the component library and page implementations, see [UI & Application Pages](#9.3).

**Sources:** [packages/codium/sources/app/routes.tsx:1-40](), [packages/codium/sources/app/state.ts:1-18](), [packages/codium/sources/app/layouts/MainLayout.tsx:11-34]()

---

## Technical Summary Table

| Feature | Implementation Detail | File Reference |
| :--- | :--- | :--- |
| **Main Entry** | `sources/boot/main/index.ts` | [package.json:6]() |
| **PTY Library** | `node-pty` | [package.json:89]() |
| **UI Framework** | React 19 | [package.json:28]() |
| **Styling** | Tailwind CSS 4 | [packages/codium/sources/index.css:1]() |
| **IPC Bridge** | `contextBridge.exposeInMainWorld` | [packages/codium/sources/boot/preload/index.ts:53-57]() |
| **State** | Jotai Atoms | [packages/codium/sources/app/state.ts:1-12]() |

**Diagram: Entity Association (Code to UI)**
This diagram maps the code-level identifiers to their functional roles in the user interface.

```mermaid
graph LR
    subgraph "Code Entities"
        Router["router (routes.tsx)"]
        MainLayout["MainLayout.tsx"]
        PTYMap["ptys (Map<string, IPty>)"]
        ThemeHandler["nativeTheme.on('updated')"]
    end

    subgraph "UI Concepts"
        Sidebar["Sidebar Navigation"]
        ChatPage["Chat Session View"]
        TermHost["Terminal Pane"]
        DarkMode["System Dark Mode Sync"]
    end

    Router -- "defines" --> ChatPage
    MainLayout -- "contains" --> Sidebar
    PTYMap -- "powers" --> TermHost
    ThemeHandler -- "triggers" --> DarkMode
```
Sources: [packages/codium/sources/app/routes.tsx:13-40](), [packages/codium/sources/app/layouts/MainLayout.tsx:11-34](), [packages/codium/sources/boot/main/index.ts:19-26]()

---

