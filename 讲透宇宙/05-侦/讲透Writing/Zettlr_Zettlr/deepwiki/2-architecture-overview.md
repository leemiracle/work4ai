<!-- source: DeepWiki mcp.deepwiki.com · repo Zettlr/Zettlr · page 2 Architecture Overview · fetched 2026-11-12 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .yarnrc.yml
- CHANGELOG.md
- LICENSE
- README.md
- forge.config.js
- package.json
- resources/.gitignore
- resources/screenshots/zettlr_view.png
- resources/screenshots/zettlr_view_dark.png
- scripts/get-pandoc.sh
- scripts/test-gui/test-files/README.md
- [scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md](scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md)
- source/app/lifecycle.ts
- source/app/service-providers/cli-provider.ts
- source/app/service-providers/documents/index.ts
- source/app/service-providers/windows/index.ts
- source/common/modules/preload/index.ts
- source/global.d.ts
- source/main.ts
- tsconfig.json
- webpack.main.config.js
- webpack.renderer.config.js
- webpack.rules.js
- yarn.lock

</details>



This document provides a high-level overview of Zettlr's architecture, explaining the organization of the codebase, main processes, and the interactions between core systems. Zettlr is built on the **Electron** framework, utilizing a decoupled architecture that separates system-level logic from the user interface.

## Electron Architecture

Zettlr follows the standard Electron process model, consisting of one **Main Process** and multiple **Renderer Processes**.

```mermaid
graph TD
    subgraph "Main Process (Node.js)"
        main["main.ts"]
        lifecycle["lifecycle.ts"]
        asc["AppServiceContainer"]
        
        main --> lifecycle
        lifecycle --> asc
        
        subgraph "Service Providers"
            config["ConfigProvider"]
            fsal["FSAL"]
            doc["DocumentManager"]
            win["WindowProvider"]
            cite["CiteprocProvider"]
            cmd["CommandProvider"]
            more["..."]
        end
        
        asc --> config
        asc --> fsal
        asc --> doc
        asc --> win
        asc --> cite
        asc --> cmd
    end
    
    subgraph "Renderer Processes (Chromium)"
        mainWin["Main Window (App.vue)"]
        prefWin["Preferences Window"]
        otherWin["Utility Windows"]
        
        subgraph "UI Layers"
            vue["Vue.js / Pinia"]
            cm6["CodeMirror 6"]
        end
        
        mainWin --> vue
        mainWin --> cm6
    end
    
    ipc["IPC Bridge / Preload"]
    
    mainWin <--> ipc
    prefWin <--> ipc
    ipc <--> asc
```

Sources:
- [source/main.ts:16-28]()
- [source/app/lifecycle.ts:38-100]()
- [forge.config.js:74-83]()

### Main Process
The Main Process acts as the application's "brain." It is responsible for the [Application Lifecycle](#2.2), file system access via the [File System Abstraction Layer (FSAL)](#3), and managing all [Main Process & Service Providers](#2.1). It runs in a full Node.js environment.
- **Entry Point**: `source/main.ts` [source/main.ts:16-19]()
- **Orchestration**: `AppServiceContainer` manages the instantiation and booting of all services. [source/app/app-service-container.ts:26-28]() (referenced via [source/main.ts:28]())

### Renderer Processes
Each window (Main, Preferences, Stats, etc.) runs in its own Renderer Process. These processes are isolated Chromium instances that render the Vue-based UI.
- **UI Framework**: Vue 3 with Pinia for state management. [package.json:111-149]()
- **Editor**: CodeMirror 6 is used for the Markdown editing experience. [package.json:50-80]()

## Service Provider Pattern

Zettlr uses a **Service Provider** pattern to modularize functionality. Every major subsystem is encapsulated in a class extending `ProviderContract`. These providers are managed by the `AppServiceContainer`.

| Provider | Responsibility |
|----------|---------------|
| `ConfigProvider` | Handles application settings and persistence. |
| `FSAL` | The File System Abstraction Layer; manages disk I/O. |
| `DocumentManager` | Tracks open files, versions, and synchronization. [source/app/service-providers/documents/index.ts:170-195]() |
| `WindowProvider` | Manages `BrowserWindow` creation and state. [source/app/service-providers/windows/index.ts:86-105]() |
| `CiteprocProvider` | Handles citation rendering and bibliography databases. |

For details, see [Main Process & Service Providers](#2.1).

## IPC Communication & Preload Bridge

Because Renderer processes are sandboxed for security, they cannot access the file system or Node.js APIs directly. Communication occurs via **Inter-Process Communication (IPC)**.

1.  **Preload Scripts**: `source/common/modules/preload/index.ts` exposes a limited, safe API to the `window` object using `contextBridge`. [forge.config.js:79-81]()
2.  **IPC API**: The renderer sends commands (e.g., `save-file`) and the Main process handles them via `ipcMain.on` or `ipcMain.handle`. [source/app/service-providers/windows/index.ts:156-164]()
3.  **Global Types**: IPC channels and their payloads are defined as TypeScript interfaces to ensure type safety across the bridge. [source/global.d.ts:130-168]()

For details, see [IPC Communication & Preload Bridge](#2.3).

## Application Lifecycle

The application follows a strict boot sequence to ensure dependencies (like configuration) are loaded before UI windows appear.

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant Main as main.ts
    participant Life as lifecycle.ts
    participant ASC as AppServiceContainer
    participant Win as WindowProvider

    OS->>Main: Execute
    Main->>Life: bootApplication()
    Life->>Life: environmentCheck()
    Life->>ASC: boot()
    ASC->>ASC: Boot Service Providers (Config, FSAL, etc.)
    Main->>ASC: run('roots-add', files)
    ASC->>Win: showAnyWindow()
    Win->>Win: createMainWindow()
```

Sources:
- [source/main.ts:104-128]()
- [source/app/lifecycle.ts:38-76]()
- [source/app/service-providers/windows/index.ts:165-174]()

For details, see [Application Lifecycle](#2.2).

## Window Management

Zettlr manages a variety of window types. The `WindowProvider` tracks these instances and persists their positions/sizes in `window_state.yml`.

- **Main Window**: The primary workspace. [source/app/service-providers/windows/index.ts:87-87]()
- **Secondary Windows**: Preferences, Assets Manager, Tag Manager, Stats, etc. [source/app/service-providers/windows/index.ts:88-98]()
- **Dialogs**: Native-like prompts for saving changes or overwriting files. [source/app/service-providers/windows/index.ts:41-46]()

For details, see [Window Management](#2.4).

## Build System

The project uses **Electron Forge** with **Webpack** to compile TypeScript and bundle assets.

- **Pandoc Bundling**: A custom script `scripts/get-pandoc.sh` downloads the correct Pandoc binary for the target platform during the build process. [forge.config.js:16-57](), [scripts/get-pandoc.sh:8-17]()
- **Asset Management**: `CopyWebpackPlugin` ensures static assets like dictionaries, CSL styles, and the tutorial are included in the final package. [webpack.main.config.js:23-38]()

Sources:
- [package.json:18-32]()
- [webpack.main.config.js:17-55]()

---

