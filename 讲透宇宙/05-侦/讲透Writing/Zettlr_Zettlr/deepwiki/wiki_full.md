# Page: Zettlr Overview

# Zettlr Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .yarnrc.yml
- CHANGELOG.md
- CITATION.cff
- LICENSE
- README.md
- forge.config.js
- package.json
- resources/.gitignore
- resources/screenshots/zettlr_view.png
- resources/screenshots/zettlr_view_dark.png
- scripts/get-pandoc.sh
- tsconfig.json
- webpack.main.config.js
- webpack.renderer.config.js
- webpack.rules.js
- yarn.lock

</details>



This page provides a comprehensive technical overview of Zettlr's architecture, core systems, and operational flow. It is intended for developers and technical contributors who want to understand the internal workings of the application. For installation and basic usage information, see [Installation & Getting Started](#1.1).

## What is Zettlr?

Zettlr is an open-source Markdown editor designed as a comprehensive publication workbench for writers, academics, and researchers. Built on Electron, it provides a cross-platform desktop application that combines a powerful Markdown editor with academic writing features, knowledge management, and robust document export capabilities via Pandoc.

Key features include:
- **Privacy-first design**: Your notes remain local and private [README.md:71-71]().
- **Citation management**: Deep integration with reference managers like Zotero and JabRef [README.md:72-73]().
- **Publication focus**: Support for LaTeX, Word templates, and professional export pipelines [README.md:75-78]().
- **Knowledge Management**: Built-in support for Zettelkasten techniques [README.md:82-82]().

Sources: [README.md:1-15](), [README.md:69-85](), [CITATION.cff:1-4]()

## High-Level Architecture

Zettlr follows an Electron-based architecture consisting of a **Main Process** and multiple **Renderer Processes**. The application logic is heavily modularized using a **Service Provider** pattern.

**Diagram: High-Level Architecture Overview**

```mermaid
graph TD
    subgraph "MainProcess [source/main.ts]"
        AppServiceContainer["AppServiceContainer"]
        WindowManager["WindowProvider"]
        FSAL["FSAL (File System Abstraction Layer)"]
    end

    subgraph "RendererProcess [source/win-main/index.ts]"
        VueApp["Vue Application"]
        Pinia["Pinia Stores"]
        CM6["CodeMirror 6 Editor"]
    end

    AppServiceContainer --> WindowManager
    AppServiceContainer --> FSAL
    WindowManager -- "Creates" --> VueApp
    FSAL -- "File Events" --> Pinia
    Pinia -- "State" --> VueApp
    VueApp -- "User Input" --> CM6
    CM6 -- "IPC" --> AppServiceContainer
```

The application is structured around these core components:
- **Main Process**: Entry point is `source/main.ts` [webpack.main.config.js:19-19](). It coordinates the lifecycle, manages windows, and hosts the `AppServiceContainer`.
- **Renderer Processes**: Each window (Main, Preferences, etc.) is a Vue-based application [webpack.renderer.config.js:9-15]().
- **IPC Bridge**: Communication occurs via a preload script located at `source/common/modules/preload/index.ts` [forge.config.js:79-81]().

Sources: [webpack.main.config.js:17-21](), [forge.config.js:59-83](), [package.json:16-16]()

## Service Provider Architecture

Zettlr implements a service provider pattern where core functionalities are encapsulated into providers registered within the `AppServiceContainer`. This facilitates dependency injection and clear separation of concerns.

**Diagram: System Service Mapping**

```mermaid
graph LR
    subgraph "ServiceProviders [source/app/service-providers]"
        Config["ConfigProvider"]
        FSALService["FSAL (File System)"]
        DocManager["DocumentManager"]
        WinProv["WindowProvider"]
        Citeproc["CiteprocProvider"]
    end

    subgraph "CodeEntities"
        ConfigContract["ProviderContract"]
        AppContainer["AppServiceContainer"]
    end

    AppContainer -- "manages" --> Config
    AppContainer -- "manages" --> FSALService
    AppContainer -- "manages" --> DocManager
    
    Config -- "implements" --> ConfigContract
```

Key service providers include:
- **ConfigProvider**: Manages application configuration and preferences [package.json:104-105]().
- **FSAL**: Abstracts file system operations into descriptors like `MDFileDescriptor` [package.json:94-94]().
- **DocumentManager**: Controls the lifecycle of open documents and the `DocumentTree`.
- **WindowProvider**: Factory for creating `BrowserWindow` instances using `generateRendererEntrypoint` [forge.config.js:74-83]().

For details on the service pattern, see [Main Process & Service Providers](#2.1).

Sources: [forge.config.js:74-83](), [package.json:48-153]()

## Core Systems

### File System Abstraction Layer (FSAL)
The FSAL ensures that Zettlr interacts with the disk in a platform-agnostic way. It utilizes `chokidar` for file watching [package.json:94-94]() and maintains a cache to improve performance.
For detailed information, see [File System Abstraction Layer (FSAL)](#3).

### Markdown Editor
Zettlr uses **CodeMirror 6** for its editor [package.json:50-80](). It features a custom parser based on **Lezer** [package.json:81-84]() and provides live-rendering for images, math (via KaTeX [package.json:104-104]()), and diagrams (via Mermaid [package.json:109-109]()).
For details, see [Markdown Editor](#4).

### Export and Import System
The export system is powered by **Pandoc** [scripts/get-pandoc.sh:8-8](). Zettlr bundles specific Pandoc binaries for each platform (macOS, Windows, Linux) and architecture (x64, ARM) [forge.config.js:108-142]().
For more details, see [Export & Import System](#5.2).

## Application Lifecycle

Zettlr's lifecycle involves environment validation, service booting, and window restoration.

1. **Initialization**: The main process checks for environment variables like `ZETTLR_DISABLE_UPDATE_CHECK` [forge.config.js:88-90]().
2. **Booting**: Services are initialized.
3. **Shutdown**: Graceful handling of unsaved files and state persistence in `window_state.yml`.

For more details, see [Application Lifecycle](#2.2).

Sources: [forge.config.js:86-91](), [CHANGELOG.md:120-125]()

## Development and Build System

The build pipeline uses **Webpack** for bundling [webpack.main.config.js:1-4]() and **Electron Forge** for packaging [package.json:20-26](). 

- **Transpilation**: TypeScript is handled via `ts-loader` [webpack.rules.js:75-84]().
- **Packaging**: Forge hooks handle asset generation, such as downloading the correct Pandoc version [forge.config.js:9-57]().
- **Distribution**: Electron Builder is used for final production releases [package.json:27-32]().

For more details, see [Build System & CI/CD Pipeline](#6.1).

Sources: [package.json:18-44](), [forge.config.js:85-146](), [webpack.rules.js:1-85]()

## Configuration and Internationalization

- **Internationalization**: Zettlr uses `gettext-parser` [package.json:102-102]() and `.po` files for translations. Supported languages include German, French, Japanese, Turkish, and many others [CHANGELOG.md:18-21]().
- **Configuration**: Preferences are schema-driven, allowing for granular control over editor behavior, appearance, and Zettelkasten settings [CHANGELOG.md:104-105]().

For more information, see [Preferences & Configuration](#7.1) and [Internationalization System](#5.3).

Sources: [CHANGELOG.md:18-29](), [package.json:102-102]()

---

# Page: Installation & Getting Started

# Installation & Getting Started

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
- source/app/service-providers/config/onboarding-window.ts
- source/win-onboarding/App.vue
- source/win-splash-screen/App.vue
- tsconfig.json
- webpack.main.config.js
- webpack.renderer.config.js
- webpack.rules.js
- yarn.lock

</details>



This page provides guidance on how to install Zettlr on different operating systems and helps you understand the initial setup, basic usage patterns, and the onboarding experience. It focuses on the installation process, command-line options, and the application's boot sequence.

## System Requirements

Zettlr is an Electron-based application, which requires a 64-bit environment. 32-bit systems are not supported.

| Operating System | Minimum Requirements |
|------------------|----------------------|
| Windows          | 64-bit Windows 10 or newer (x64) |
| macOS            | macOS 10.15 or newer. Intel (x64) or Apple Silicon (ARM64) |
| Linux            | Modern 64-bit distributions (x64 or ARM64) |

Sources: [README.md:87-103](), [package.json:21-26]()

## Installation Methods

### Official Installers

Zettlr provides pre-packaged binaries for major platforms. These include bundled versions of [Pandoc](https://pandoc.org/) (currently v3.10) to enable immediate export functionality.

*   **Windows**: `.exe` (x64) installer.
*   **macOS**: `.dmg` for both Intel and Apple Silicon.
*   **Linux**: `.deb` (Debian/Ubuntu), `.rpm` (Fedora/Red Hat), and `.AppImage` (generic).

Sources: [README.md:97-102](), [scripts/get-pandoc.sh:8-16](), [forge.config.js:108-112]()

### Community-Maintained Packages

| Platform | Method | Command |
|----------|--------|---------|
| Windows | Chocolatey | `choco install zettlr` |
| macOS | Homebrew | `brew install --cask zettlr` |
| Linux | Flatpak | `flatpak install flathub com.zettlr.Zettlr` |
| Arch Linux | AUR/Wiki | Refer to [Arch Wiki](https://wiki.archlinux.org/title/Zettlr) |

Sources: [README.md:107-112]()

### Building from Source

To build Zettlr manually, you require [Node.js](https://nodejs.org/) (v22 `lts/jod` or newer) and [Yarn](https://yarnpkg.com/).

1.  **Clone**: `git clone https://github.com/Zettlr/Zettlr.git`
2.  **Install Dependencies**: `yarn install`
3.  **Start Dev Mode**: `yarn start` (runs `scripts/test-gui/index.mjs`)
4.  **Package**: `yarn package` (runs `electron-forge package`)

Sources: [README.md:146-156](), [package.json:18-20](), [package.json:37]()

## Command-Line Options

Zettlr accepts various CLI flags to modify runtime behavior. These are typically handled during the main process initialization.

| Switch | Description |
|--------|-------------|
| `--launch-minimized` | Starts the application in the system tray/minimized. |
| `--clear-cache` | Invalidates the FSAL (File System Abstraction Layer) cache on boot. |
| `--data-dir=path` | Overrides the default configuration and data storage directory. |
| `--disable-hardware-acceleration` | Forces software rendering (useful for certain Linux/GPU setups). |

Sources: [README.md:65]() (Note: Detailed CLI flag logic is implemented in the Main process, see Section 2.1).

## Onboarding & Initialization

When Zettlr starts, it initializes the `AppServiceContainer` and boots various Service Providers.

### Startup Data Flow

```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Main as "source/main.ts"
    participant ASC as "AppServiceContainer"
    participant Config as "ConfigProvider"
    participant FSAL as "FSALProvider"
    participant Window as "WindowProvider"

    OS->>Main: Execute
    Main->>ASC: initialize()
    ASC->>Config: boot()
    Config-->>ASC: Load config.json
    ASC->>FSAL: boot()
    FSAL-->>ASC: Initialize Watchdog & Cache
    ASC->>Window: boot()
    Window->>Window: createWindow('main')
```

Sources: [package.json:16](), [webpack.main.config.js:19](), [forge.config.js:74-83]()

### The Onboarding Experience

For new users, Zettlr triggers an onboarding flow. This includes:
1.  **Tutorial**: A pre-loaded workspace located in `static/tutorial` is copied to the user's data directory.
2.  **Onboarding Window**: A dedicated Vue-based window (`source/win-onboarding/App.vue`) guides the user through initial settings like language and theme.

Sources: [webpack.main.config.js:27](), [source/win-onboarding/App.vue:1-10](), [source/app/service-providers/config/onboarding-window.ts:1-10]()

## Code Entity Mapping

The following diagram bridges the user-facing installation concepts to the internal codebase entities used for building and packaging.

### Build & Package Entity Map

```mermaid
flowchart TD
    subgraph "Build System (Node Space)"
        ForgeConfig["forge.config.js"]
        WebpackMain["webpack.main.config.js"]
        WebpackRenderer["webpack.renderer.config.js"]
        GetPandoc["scripts/get-pandoc.sh"]
    end

    subgraph "Application Logic (Main Process)"
        MainEntry["source/main.ts"]
        Preload["source/common/modules/preload/index.ts"]
    end

    subgraph "Artifacts (Disk Space)"
        ConfigJson["config.json"]
        ResourcesDir["resources/"]
    end

    ForgeConfig -- "downloads via" --> GetPandoc
    ForgeConfig -- "orchestrates" --> WebpackMain
    ForgeConfig -- "orchestrates" --> WebpackRenderer
    WebpackMain -- "defines entry" --> MainEntry
    WebpackRenderer -- "bundles" --> Preload
    MainEntry -- "reads/writes" --> ConfigJson
    GetPandoc -- "places binary in" --> ResourcesDir
```

Sources: [forge.config.js:16-57](), [webpack.main.config.js:19](), [forge.config.js:79-81](), [scripts/get-pandoc.sh:87-89]()

## Basic Usage Patterns

### Interface Organization

The UI is divided into three primary functional areas, managed via Vue and Pinia:

1.  **File Manager**: Left-side pane managing the Document Tree (Workspaces and Files).
2.  **Editor**: Central pane using CodeMirror 6 for Markdown editing.
3.  **Sidebar**: Right-side pane for metadata (TOC, Citations, Tags).

### Core Actions

*   **Opening Files**: Handled by the `DocumentManager` service which tracks open "Leaves" in the "DocumentTree".
*   **Saving**: Zettlr defaults to auto-save, but manual save triggers a write operation through the FSAL.
*   **Exporting**: Uses the `Pandoc` binary (bundled in `resources/`) to transform Markdown into PDF, DOCX, or HTML.

Sources: [CHANGELOG.md:10-13](), [CHANGELOG.md:73-82](), [forge.config.js:117-141]()

---

# Page: Key Concepts & Terminology

# Key Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- resources/.gitignore
- resources/screenshots/zettlr_view.png
- resources/screenshots/zettlr_view_dark.png
- scripts/test-gui/test-files/README.md
- [scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md](scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md)
- source/app/lifecycle.ts
- source/app/service-providers/cli-provider.ts
- source/app/service-providers/documents/index.ts
- source/app/service-providers/fsal/fsal-attachment.ts
- source/app/service-providers/fsal/fsal-cache.ts
- source/app/service-providers/fsal/fsal-code-file.ts
- source/app/service-providers/fsal/fsal-directory.ts
- source/app/service-providers/fsal/fsal-file.ts
- source/app/service-providers/fsal/fsal-watchdog.ts
- source/app/service-providers/fsal/index.ts
- source/app/service-providers/windows/index.ts
- source/common/modules/preload/index.ts
- source/global.d.ts
- source/main.ts
- source/types/common/fsal.ts

</details>



This page defines the core domain concepts and technical entities used throughout the Zettlr codebase. It serves as a reference for understanding how Zettlr abstracts the filesystem, manages open documents, and coordinates between the Electron Main and Renderer processes.

## Application Architecture Overview

Zettlr follows a Service Provider pattern within the Electron Main process. All major functionality is encapsulated in "Providers" that extend the `ProviderContract`.

### Service Providers
A **Service Provider** is a singleton class in the Main process responsible for a specific domain (e.g., `ConfigProvider`, `FSAL`, `DocumentManager`). Providers are managed by the `AppServiceContainer`.
- **Implementation**: `ProviderContract` in [source/app/service-providers/provider-contract.ts]().
- **Container**: `AppServiceContainer` in [source/app/app-service-container.ts]().

### IPC Communication
Communication between the Main process and Vue-based Renderer processes is strictly typed via IPC APIs defined in `global.d.ts`.
- **Preload Bridge**: Exposes `window.ipc` and `window.config` to the renderer [source/global.d.ts:98-179]().

## File System Abstraction Layer (FSAL)

The **FSAL** is the primary subsystem for interacting with the disk. It abstracts raw Node.js `fs` calls into high-level **Descriptors**.

### Descriptors
Descriptors are plain objects representing filesystem entities. They are designed to be serializable for IPC transfer.
- **MDFileDescriptor**: Represents a Markdown file, containing metadata like `tags`, `citekeys`, `wordCount`, and `frontmatter` [source/app/service-providers/fsal/fsal-file.ts:58-78]().
- **DirDescriptor**: Represents a directory. It includes `settings` (persisted in `.ztr-directory`) and flags like `isGitRepository` [source/app/service-providers/fsal/fsal-directory.ts:136-146]().
- **CodeFileDescriptor**: Represents non-Markdown text files (JSON, YAML, etc.).
- **OtherFileDescriptor**: Represents binary attachments (images, PDFs).

### FSAL Components
| Entity | Role | Source |
| :--- | :--- | :--- |
| `FSALCache` | A sharded persistence layer for descriptors to speed up application boot. | [source/app/service-providers/fsal/fsal-cache.ts]() |
| `FSALWatchdog` | A wrapper around `chokidar` that monitors workspaces for external changes. | [source/app/service-providers/fsal/fsal-watchdog.ts]() |
| `FileParser` | Extracts metadata (BOM, linefeeds, frontmatter) during file parsing. | [source/app/service-providers/fsal/util/file-parser.ts]() |

### Mapping: Filesystem to Code Entities

The following diagram shows how a physical file on disk is transformed into a system-wide `MDFileDescriptor`.

```mermaid
graph TD
    subgraph "Disk Space"
        File["my-note.md"]
        ZtrDir[".ztr-directory"]
    end

    subgraph "Main Process (FSAL)"
        FSAL["FSAL Service"]
        Parser["getMarkdownFileParser()"]
        Cache["FSALCache"]
        
        FSAL -- "fs.readFile" --> File
        FSAL -- "calls" --> Parser
        Parser -- "extracts" --> MDFileDescriptor["MDFileDescriptor (Object)"]
        MDFileDescriptor -- "persists to" --> Cache
    end

    subgraph "Renderer Process"
        Store["Workspace Store (Pinia)"]
        UI["FileTree.vue"]
        
        MDFileDescriptor -- "IPC: 'fsal:get-descriptor'" --> Store
        Store --> UI
    end
```
**Sources**: [source/app/service-providers/fsal/index.ts:91-119](), [source/app/service-providers/fsal/fsal-file.ts:52-78](), [source/app/service-providers/fsal/fsal-directory.ts:87-124]()

## Workspaces and Zettelkasten

### Workspaces (Roots)
A **Workspace** (often called a "Root" in code) is a top-level directory opened by the user. Zettlr tracks these in the configuration under `openPaths`.
- **Syncing**: The `FSAL.syncRoots()` method ensures that every open path has a corresponding `FSALWatchdog` [source/app/service-providers/fsal/index.ts:141-154]().

### Zettelkasten Integration
Zettlr implements Zettelkasten principles through:
- **IDs**: Unique identifiers (e.g., date-time strings) extracted from filenames or content via `getIDRE()` [source/app/service-providers/fsal/index.ts:46]().
- **Links**: Internal "Zettel" links (e.g., `[[ID]]`) parsed into the `links` array of an `MDFileDescriptor` [source/app/service-providers/fsal/fsal-file.ts:66]().

## Document Management

The **DocumentManager** acts as the central controller for all files currently open in editor tabs.

### Document Tree, Branches, and Leaves
Zettlr uses a tree structure to manage the layout of the main window.
- **DocumentTree**: The root structure for a window's layout [source/app/service-providers/documents/document-tree/index.ts]().
- **Branch**: A container that can be split (horizontally/vertically) to hold other branches or leaves.
- **Leaf**: A single UI pane that contains a `TabManager`.
- **Tab**: A specific open file within a Leaf.

### Document Authority and Versioning
Zettlr uses a versioning system inspired by collaborative editing to sync changes between the Main process and the CodeMirror 6 editors in the Renderer.
- **Version Tracking**: Each `Document` object in the Main process tracks `currentVersion` and `updates` (CodeMirror `Update` objects) [source/app/service-providers/documents/index.ts:66-106]().
- **IPC Protocol**: The `DocumentAuthorityIPCAPI` provides `pull-updates` and `push-updates` to keep the renderer in sync without full file reloads [source/app/service-providers/documents/index.ts:128-132]().

### Mapping: Document Lifecycle

```mermaid
graph TD
    subgraph "Main Process (DocumentManager)"
        DM["DocumentManager"]
        DocObj["Document Object"]
        DTree["DocumentTree"]
        
        DM -- "manages" --> DocObj
        DM -- "persists layout" --> DTree
    end

    subgraph "Renderer Process (Editor)"
        CM6["CodeMirror 6 Instance"]
        DocStore["Document Store"]
        
        CM6 -- "push-updates" --> DM
        DM -- "broadcasts DP_EVENTS.UPDATE" --> DocStore
        DocStore -- "applies changes" --> CM6
    end

    DocObj -- "autosave (5000ms)" --> FS["Filesystem"]
```
**Sources**: [source/app/service-providers/documents/index.ts:44-50](), [source/app/service-providers/documents/index.ts:66-126](), [source/app/service-providers/documents/index.ts:128-132]()

## Window Management

The **WindowProvider** manages the lifecycle of Electron `BrowserWindow` instances.
- **Window State**: Window dimensions and positions are persisted in `window_state.yml` [source/app/service-providers/windows/index.ts:129-130]().
- **Main Window**: Created via `createMainWindow`, it hosts the primary editing interface [source/app/service-providers/windows/create-main-window.ts]().
- **Secondary Windows**: Includes `Preferences`, `Assets Manager`, `Log Viewer`, and `Stats` [source/app/service-providers/windows/index.ts:88-98]().

## Terminology Quick Reference

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BOM** | Byte Order Mark; detected and preserved by the parser. | `MDFileDescriptor.bom` |
| **Frontmatter** | YAML metadata block at the top of Markdown files. | `MDFileDescriptor.frontmatter` |
| **LRT** | Long Running Task; managed by `LongRunningTaskProvider` (e.g., exports). | `LongRunningTaskProvider` |
| **Pandoc** | The external engine used for document conversion. | `source/app/lifecycle.ts:81-97` |
| **Safe Protocol** | A custom Electron protocol (`zettlr://`) used to load local assets securely. | `registerCustomProtocols` |
| **Traffic Lights** | macOS window controls; Zettlr adjusts these for RTL locales. | `WindowProvider._hasRTLLocale` |

**Sources**: [source/app/service-providers/windows/index.ts:138-153](), [source/app/lifecycle.ts:66](), [source/app/service-providers/fsal/fsal-file.ts:68-78]()

---

# Page: Architecture Overview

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

# Page: Main Process & Service Providers

# Main Process & Service Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/test-gui/test-files/README.md
- [scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md](scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md)
- source/app/app-service-container.ts
- source/app/lifecycle.ts
- source/app/service-providers/appearance/index.ts
- source/app/service-providers/citeproc/index.ts
- source/app/service-providers/cli-provider.ts
- source/app/service-providers/commands/open-attachment.ts
- source/app/service-providers/commands/root-open.ts
- source/app/service-providers/commands/save-image-from-clipboard.ts
- source/app/service-providers/commands/ws-sort.ts
- source/app/service-providers/config/index.ts
- source/app/service-providers/dictionary/index.ts
- source/app/service-providers/documents/index.ts
- source/app/service-providers/fsal/fsal-attachment.ts
- source/app/service-providers/fsal/fsal-cache.ts
- source/app/service-providers/fsal/fsal-code-file.ts
- source/app/service-providers/fsal/fsal-directory.ts
- source/app/service-providers/fsal/fsal-file.ts
- source/app/service-providers/fsal/fsal-watchdog.ts
- source/app/service-providers/fsal/index.ts
- source/app/service-providers/links/index.ts
- source/app/service-providers/menu/index.ts
- source/app/service-providers/menu/menu.darwin.ts
- source/app/service-providers/menu/menu.win32.ts
- source/app/service-providers/recent-docs/index.ts
- source/app/service-providers/tags/index.ts
- source/app/service-providers/targets/index.ts
- source/app/service-providers/tray/index.ts
- source/app/service-providers/updates/index.ts
- source/app/service-providers/windows/index.ts
- source/common/modules/markdown-editor/tooltips/file-preview.ts
- source/common/modules/markdown-editor/tooltips/footnotes.ts
- source/common/modules/preload/index.ts
- source/global.d.ts
- source/main.ts
- source/pinia/workspace-store.ts
- source/types/common/fsal.ts
- source/win-print/App.vue
- source/win-update/App.vue

</details>



The main process of Zettlr is orchestrated by a central service container that manages the lifecycle and inter-dependencies of various functional units called **Service Providers**. This architecture ensures a decoupled system where core logic (file system access, document management, window control) is centralized and accessible via a unified interface.

## AppServiceContainer & ProviderContract

The `AppServiceContainer` is the central registry for all service providers in the main process [source/app/app-service-container.ts:75-97](). It instantiates providers in a specific order to satisfy dependency requirements and manages their `boot()` and `shutdown()` sequences [source/app/app-service-container.ts:100-136]().

### ProviderContract Pattern
All service providers extend the `ProviderContract` base class (defined in `@providers/provider-contract`). This pattern enforces a consistent interface for lifecycle management:
- `boot()`: Asynchronous initialization logic called during app startup [source/app/app-service-container.ts:142-200]().
- `shutdown()`: Cleanup logic (e.g., persisting configuration, closing file watchers) called during app exit [source/app/app-service-container.ts:254-282]().

### Service Dependency Graph
The following diagram illustrates how core providers are instantiated and linked within the `AppServiceContainer`.

**Diagram: Main Process Service Orchestration**
```mermaid
graph TD
    ASC["AppServiceContainer"] --> Log["LogProvider"]
    ASC --> Config["ConfigProvider"]
    ASC --> FSAL["FSAL"]
    ASC --> DocMan["DocumentManager"]
    ASC --> Win["WindowProvider"]
    
    Config --> Log
    FSAL --> Log
    FSAL --> Config
    FSAL --> LRT["LongRunningTaskProvider"]
    
    DocMan --> FSAL
    DocMan --> ASC
    
    Win --> Log
    Win --> Config
    Win --> DocMan
    
    Cite["CiteprocProvider"] --> Win
    Cite --> Config
    
    Menu["MenuProvider"] --> DocMan
    Menu --> Win
    Menu --> Recent["RecentDocsProvider"]
```
Sources: [source/app/app-service-container.ts:105-136](), [source/app/service-providers/documents/index.ts:170-195](), [source/app/service-providers/windows/index.ts:108-112]()

---

## Core Service Providers

### ConfigProvider
Manages application settings stored in `config.json` [source/app/service-providers/config/index.ts:115](). It handles version migrations, schema validation, and notifies other services of configuration changes via an internal `EventEmitter` [source/app/service-providers/config/index.ts:107-117]().
- **Key Function:** `get(key?: string)` and `set(key: string, value: unknown)` [source/app/service-providers/config/index.ts:284-332]().
- **Validation:** Uses `VALIDATE_RULES` and `VALIDATE_PROPERTIES` to ensure data integrity [source/app/service-providers/config/index.ts:18-19]().

### FSAL (File System Abstraction Layer)
Provides a high-level API for file operations, abstracting raw Node.js `fs` calls into descriptors (Files, Directories, Attachments) [source/app/service-providers/fsal/index.ts:24-32]().
- **Caching:** Uses `FSALCache` to persist file metadata and content hashes for performance [source/app/service-providers/fsal/index.ts:85-86]().
- **Watchdog:** Employs `FSALWatchdog` (based on `chokidar`) to monitor workspaces for external changes [source/app/service-providers/fsal/index.ts:177-220]().
- **Sources:** [source/app/service-providers/fsal/index.ts:72-120](), [source/app/service-providers/fsal/fsal-directory.ts:134-165]()

### DocumentManager
Acts as the controller for all open files (tabs) across all windows [source/app/service-providers/documents/index.ts:10-13](). It maintains a `DocumentTree` for each window to track split views and tab order [source/app/service-providers/documents/index.ts:25-27]().
- **Version Control:** Implements a mini-versioning system for collaborative-like synchronization with the CodeMirror 6 editor in the renderer [source/app/service-providers/documents/index.ts:80-110]().
- **Auto-save:** Manages `saveTimeout` logic to persist changes based on user configuration [source/app/service-providers/documents/index.ts:125-126]().
- **Sources:** [source/app/service-providers/documents/index.ts:170-204]()

### WindowProvider
Handles the creation and management of Electron `BrowserWindow` instances [source/app/service-providers/windows/index.ts:10-15]().
- **State Persistence:** Saves window positions and sizes to `window_state.yml` [source/app/service-providers/windows/index.ts:129-130]().
- **Factory Methods:** Includes `createMainWindow`, `createPreferencesWindow`, `createStatsWindow`, etc [source/app/service-providers/windows/index.ts:29-40]().
- **Sources:** [source/app/service-providers/windows/index.ts:86-132]()

---

## Specialized Service Providers

| Provider | Purpose | Key File |
| :--- | :--- | :--- |
| **Citeproc** | Manages CSL-JSON/BibTeX databases and renders citations via `citeproc-js`. | [source/app/service-providers/citeproc/index.ts]() |
| **Updates** | Checks for new versions on GitHub, downloads assets, and verifies SHA256 checksums. | [source/app/service-providers/updates/index.ts]() |
| **Search** | Executes global search across workspaces using the FSAL index. | [source/app/service-providers/search/index.ts]() |
| **Tags** | Aggregates and manages tags extracted from Markdown files. | [source/app/service-providers/tags/index.ts]() |
| **Targets** | Tracks "Writing Targets" (word/char counts) for specific files/folders. | [source/app/service-providers/targets/index.ts]() |
| **LongRunningTasks** | Manages background processes like exports to prevent UI blocking. | [source/app/service-providers/long-running-tasks/index.ts]() |
| **Menu & Tray** | Generates platform-specific application menus and system tray icons. | [source/app/service-providers/menu/index.ts](), [source/app/service-providers/tray/index.ts]() |

---

## Data Flow: Opening a File

The following diagram maps the natural language action of "Opening a File" to the specific code entities and IPC channels involved.

**Diagram: File Opening Sequence**
```mermaid
sequenceDiagram
    participant R as Renderer (Vue/Pinia)
    participant IPC as IPC Main (Channel: "fsal")
    participant DM as DocumentManager
    participant FS as FSAL
    participant W as WindowProvider

    R->>IPC: invoke('open-file', { path, windowId })
    IPC->>DM: openFile(windowId, leafId, path)
    DM->>FS: getDescriptorFor(path)
    FS-->>DM: MDFileDescriptor
    DM->>DM: _documents.set(path, docState)
    DM->>W: broadcast('view:open-file', payload)
    W-->>R: IPC Message (DP_EVENTS.OPEN_FILE)
```
Sources: [source/app/service-providers/documents/index.ts:137-142](), [source/app/service-providers/fsal/index.ts:102-119](), [source/app/service-providers/windows/index.ts:156-163]()

### IPC Communication Patterns
Services expose functionality to the renderer via two primary Electron IPC patterns:
1.  **`ipcMain.handle`**: Used for asynchronous requests (e.g., `fsal`, `citeproc-provider`, `update-provider`) [source/app/service-providers/fsal/index.ts:91](), [source/app/service-providers/updates/index.ts:232]().
2.  **`ipcMain.on`**: Used for synchronous `event.returnValue` responses (e.g., `config-provider` for `get-config`) [source/app/service-providers/config/index.ts:127-135]().

Sources: [source/app/service-providers/config/index.ts:127-150](), [source/app/service-providers/citeproc/index.ts:183-200]()

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/test-gui/test-files/README.md
- [scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md](scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md)
- source/app/app-service-container.ts
- source/app/lifecycle.ts
- source/app/service-providers/cli-provider.ts
- source/app/service-providers/commands/open-attachment.ts
- source/app/service-providers/commands/root-open.ts
- source/app/service-providers/commands/save-image-from-clipboard.ts
- source/app/service-providers/commands/ws-sort.ts
- source/app/service-providers/config/index.ts
- source/app/service-providers/documents/index.ts
- source/app/service-providers/recent-docs/index.ts
- source/app/service-providers/targets/index.ts
- source/app/service-providers/windows/index.ts
- source/app/util/environment-check.ts
- source/app/util/get-program-version.ts
- source/common/modules/preload/index.ts
- source/global.d.ts
- source/main.ts
- source/pinia/workspace-store.ts
- source/win-about/App.vue
- source/win-about/Debug-Tab.vue
- source/win-about/Font-License-Tab.vue
- source/win-about/General-Tab.vue
- source/win-about/License-Tab.vue
- source/win-about/Projects-Tab.vue
- source/win-about/Sponsors-Tab.vue
- source/win-about/assets/pandoc.svg

</details>



## Purpose and Scope

This document describes the lifecycle of the Zettlr application, focusing on the startup (boot) and shutdown processes. It details how the application initializes its environment, processes command-line arguments, bootstraps service providers, and performs graceful shutdown procedures. For information about the overall architecture and service provider pattern, see [Architecture Overview]() and [Main Process & Service Providers]().

## Overview of Application Lifecycle

The Zettlr application lifecycle is divided into three main phases: startup, running, and shutdown. During startup, the application initializes its environment, processes command-line arguments, and bootstraps the required services. The running phase encompasses the normal operation of the application. Finally, the shutdown phase involves the graceful termination of services and resources.

```mermaid
flowchart TD
    Start["Application Start (main.ts)"]
    CLI["handleExitArguments()"]
    Check["app.requestSingleInstanceLock()"]
    Boot["bootApplication() (lifecycle.ts)"]
    Init["AppServiceContainer.boot()"]
    Run["Application Running"]
    Shutdown["shutdownApplication()"]
    Exit["Application Exit"]

    Start --> CLI
    CLI --> Check
    Check --> |"Single Instance"| Boot
    Check --> |"Another Instance Running"| Exit
    Boot --> Init
    Init --> Run
    Run --> |"Quit Triggered"| Shutdown
    Shutdown --> Exit
```

Sources: [source/main.ts:1-42](), [source/app/lifecycle.ts:38-101](), [source/app/lifecycle.ts:107-136]()

## Command-Line Arguments Processing

Before the main startup sequence begins, Zettlr processes command-line arguments which can influence the application's behavior during initialization. This happens in the main entry point of the application using the `cli-provider`.

```mermaid
flowchart TD
    Args["process.argv"]
    Handler["handleExitArguments()"]
    Help["--help / -h"]
    Version["--version / -v"]
    DataDir["getCLIArgument(DATA_DIR)"]
    Hardware["getCLIArgument(DISABLE_HARDWARE_ACCELERATION)"]
    Cache["getCLIArgument(CLEAR_CACHE)"]
    Minimized["getCLIArgument(LAUNCH_MINIMIZED)"]
    
    Args --> Handler
    Handler --> Help
    Handler --> Version
    
    Args --> DataDir
    Args --> Hardware
    Args --> Cache
    Args --> Minimized
    
    Help --> |"showHelp()"| Exit["process.exit()"]
    Version --> |"console.log(version)"| Exit
    
    DataDir --> |"app.setPath('userData', ...)"| Continue["Continue Boot"]
    Hardware --> |"app.disableHardwareAcceleration()"| Continue
    Cache --> Continue
    Minimized --> Continue
```

The CLI arguments processor recognizes several key arguments defined in `source/app/service-providers/cli-provider.ts`:

| Argument | Constant | Description |
|----------|----------|-------------|
| `--help`, `-h` | N/A | Displays help and exits via `showHelp()` |
| `--version`, `-v` | N/A | Displays version and exits |
| `--data-dir=PATH` | `DATA_DIR` | Sets custom data directory via `app.setPath('userData')` |
| `--disable-hardware-acceleration` | `DISABLE_HARDWARE_ACCELERATION` | Disables GPU acceleration |
| `--clear-cache` | `CLEAR_CACHE` | Clears the FSAL cache on startup |
| `--launch-minimized`, `-m` | `LAUNCH_MINIMIZED` | Starts Zettlr minimized to tray |

Sources: [source/main.ts:30-80](), [source/app/service-providers/cli-provider.ts:19-111]()

## Application Boot Process

The application's boot process is initiated when the Electron app's `ready` event fires. This process is primarily managed by the `bootApplication()` function in `source/app/lifecycle.ts`.

```mermaid
sequenceDiagram
    participant Main as "main.ts"
    participant LC as "lifecycle.ts"
    participant ENV as "environment-check.ts"
    participant ASC as "AppServiceContainer"
    participant Protocol as "custom-protocols.ts"
    
    Main->>LC: bootApplication()
    LC->>ENV: environmentCheck()
    Note over ENV: Verifies Pandoc, Quarto, Git,<br/>and required directories.
    LC->>ASC: new AppServiceContainer()
    Note over ASC: Instantiates all providers<br/>in dependency order.
    LC->>Protocol: registerCustomProtocols(log)
    LC->>ASC: appServiceContainer.boot()
    Note over ASC: Calls boot() on every provider.
    LC->>Main: Returns AppServiceContainer
    Main->>ASC: commands.run('roots-add', files)
```

The key steps in the boot process include:

1.  **Environment Checking**: `environmentCheck()` verifies the presence of Pandoc, Quarto, and Git, ensures required directories (like `dict`, `logs`, `snippets`) exist, and handles CA certificate configuration [source/app/util/environment-check.ts:25-170]().
2.  **Service Container Initialization**: The `AppServiceContainer` is instantiated. Crucial providers (Log, Config, FSAL) are created first, followed by those that depend on them [source/app/app-service-container.ts:99-136]().
3.  **Protocol and Navigation Setup**: Custom protocols (e.g., for safe file access) are registered via `registerCustomProtocols` [source/app/lifecycle.ts:66]().
4.  **Service Provider Boot**: The `appServiceContainer.boot()` method is called, which sequentially boots providers and displays a splash screen if initialization takes longer than 1 second [source/app/app-service-container.ts:142-180]().

Sources: [source/main.ts:104-128](), [source/app/lifecycle.ts:38-101](), [source/app/app-service-container.ts:142-180]()

## Single Instance Lock Implementation

Zettlr ensures that only one instance of the application runs at a time using `app.requestSingleInstanceLock()`. If a second instance is launched, the `second-instance` event is triggered in the primary instance.

```mermaid
flowchart TD
    Start["Application Start"]
    CheckLock["app.requestSingleInstanceLock()"]
    FirstInstance["First Instance (Primary)"]
    SecondInstance["Second Instance (Exiting)"]
    
    Start --> CheckLock
    CheckLock --> |"Returns true"| FirstInstance
    CheckLock --> |"Returns false"| SecondInstance
    SecondInstance --> |"app.exit(0)"| Exit["Exit"]
    
    FirstInstance --> HandleEvent["app.on('second-instance')"]
    HandleEvent --> ShowWindow["WindowProvider.showAnyWindow()"]
    HandleEvent --> AddRoots["CommandProvider.run('roots-add', argv)"]
```

Sources: [source/main.ts:35-42](), [source/main.ts:139-157]()

## Application Shutdown Process

The shutdown process is initiated when the application receives a `will-quit` event or when all windows are closed (depending on platform settings). The process is managed by `shutdownApplication()` in `source/app/lifecycle.ts`.

```mermaid
sequenceDiagram
    participant App as "Electron App"
    participant Main as "main.ts"
    participant LC as "lifecycle.ts"
    participant ASC as "AppServiceContainer"
    participant Config as "ConfigProvider"
    
    App->>Main: 'will-quit' event
    Main->>Main: preventDefault()
    Main->>LC: shutdownApplication()
    LC->>ASC: appServiceContainer.shutdown()
    ASC->>Config: ConfigProvider.shutdown()
    Note over Config: Persists config.json to disk.
    ASC->>LC: Shutdown complete
    LC->>Main: Promise resolved
    Main->>App: app.quit()
```

### Graceful Shutdown Steps:
1.  **Intercepting Quit**: The `will-quit` event calls `event.preventDefault()` to allow asynchronous cleanup [source/main.ts:195-201]().
2.  **Uptime Logging**: The application calculates total uptime using `resolveTimespanMs` and logs it [source/app/lifecycle.ts:112-129]().
3.  **Service Shutdown**: `appServiceContainer.shutdown()` is called, which triggers the `shutdown()` method on all registered service providers. This ensures that the configuration is saved to disk, the FSAL cache is persisted, and logs are flushed [source/app/app-service-container.ts:187-200]().
4.  **Final Exit**: Once the shutdown promise resolves, the `canQuit` flag is set to true, and `app.quit()` is called again to terminate the process [source/main.ts:208-210]().

Sources: [source/main.ts:195-211](), [source/app/lifecycle.ts:107-136](), [source/app/app-service-container.ts:187-200]()

## Environment Check and Diagnostics

During boot, `environmentCheck` populates several environment variables that are used throughout the application and displayed in the **About** window's **Debug** tab.

| Variable | Source | Description |
|----------|--------|-------------|
| `PANDOC_PATH` | `environmentCheck` | Path to bundled or system Pandoc executable [source/app/util/environment-check.ts:75-90]() |
| `QUARTO_SUPPORT` | `getProgramVersion('quarto')` | '1' if Quarto is installed, '0' otherwise [source/app/util/environment-check.ts:93-102]() |
| `GIT_SUPPORT` | `getProgramVersion('git')` | '1' if Git is available (checks XCode CLI tools on macOS) [source/app/util/environment-check.ts:105-126]() |
| `ZETTLR_IS_TRAY_SUPPORTED` | `isTraySupported()` | Indicates if the OS supports system tray icons [source/app/util/environment-check.ts:147-155]() |

Sources: [source/app/util/environment-check.ts:25-170](), [source/win-about/Debug-Tab.vue:79-84]()

## Integration with Service Provider Architecture

The application lifecycle is the primary driver of the `AppServiceContainer`. The container ensures that services like `ConfigProvider` and `LogProvider` are available almost immediately, while more complex services like `CiteprocProvider` or `TrayProvider` are booted only after their dependencies are ready.

```mermaid
flowchart TD
    subgraph "Instantiation Phase (Constructor)"
        L["LogProvider"] --> C["ConfigProvider"]
        C --> F["FSAL"]
        F --> D["DocumentManager"]
        D --> W["WindowProvider"]
    end
    
    subgraph "Boot Phase (appServiceContainer.boot)"
        B1["LogProvider.boot()"] --> B2["ConfigProvider.boot()"]
        B2 --> B3["FSAL.boot()"]
        B3 --> B4["...Rest of Providers"]
    end
```

Sources: [source/app/app-service-container.ts:99-136](), [source/app/app-service-container.ts:142-180]()

---

# Page: IPC Communication & Preload Bridge

# IPC Communication & Preload Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/test-gui/test-files/README.md
- [scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md](scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md)
- source/app/lifecycle.ts
- source/app/service-providers/cli-provider.ts
- source/app/service-providers/documents/index.ts
- source/app/service-providers/windows/create-about-window.ts
- source/app/service-providers/windows/create-assets-window.ts
- source/app/service-providers/windows/create-error-modal.ts
- source/app/service-providers/windows/create-log-window.ts
- source/app/service-providers/windows/create-main-window.ts
- source/app/service-providers/windows/create-paste-image-modal.ts
- source/app/service-providers/windows/create-preferences-window.ts
- source/app/service-providers/windows/create-print-window.ts
- source/app/service-providers/windows/create-project-properties-window.ts
- source/app/service-providers/windows/create-stats-window.ts
- source/app/service-providers/windows/create-tag-manager-window.ts
- source/app/service-providers/windows/index.ts
- source/common/modules/markdown-editor/parser/pandoc-div-span-parser.ts
- source/common/modules/markdown-editor/plugins/project-info-field.ts
- source/common/modules/markdown-editor/plugins/remote-doc.ts
- source/common/modules/markdown-editor/plugins/toc-field.ts
- source/common/modules/markdown-editor/statusbar/language-tool.ts
- source/common/modules/markdown-editor/statusbar/magic-quotes.ts
- source/common/modules/markdown-editor/table-editor/util/anchor-callbacks.ts
- source/common/modules/markdown-editor/util/ipc-api.ts
- source/common/modules/markdown-editor/util/open-markdown-link.ts
- source/common/modules/preload/index.ts
- source/common/modules/window-register/application-menu-helper.ts
- source/common/modules/window-register/register-default-context.ts
- source/common/modules/window-register/register-themes.ts
- source/global.d.ts
- source/main.ts

</details>



Zettlr utilizes Electron's IPC (Inter-Process Communication) and a secure `contextBridge` to facilitate data flow between the privileged Main process and the sandboxed Renderer processes. This architecture ensures that sensitive Node.js APIs are never directly exposed to the frontend, maintaining a strict security boundary while allowing complex features like real-time document synchronization and native window controls.

## The Preload Bridge

The preload script acts as the secure gateway. It is executed in every `BrowserWindow` instance before the renderer loads, providing a limited set of APIs to the `window` object via Electron's `contextBridge` [source/common/modules/preload/index.ts:10-17]().

### Global API Exposure

The following table details the core APIs exposed to the Renderer's global `window` scope:

| API Name | Description | Key Functions |
| :--- | :--- | :--- |
| `window.ipc` | General purpose IPC communication. | `send`, `sendSync`, `invoke`, `on` [source/common/modules/preload/index.ts:28-53]() |
| `window.config` | Access to application configuration. | `get`, `set` [source/common/modules/preload/index.ts:55-68]() |
| `window.process` | Filtered process environment info. | `platform`, `arch`, `env`, `versions` [source/common/modules/preload/index.ts:83-92]() |
| `window.getPathForFile` | Retrieves native paths from web `File` objects. | Uses `webUtils.getPathForFile` [source/common/modules/preload/index.ts:96-103]() |
| `getCitationCallback` | Synchronous Citeproc rendering. | Calls `citeproc-provider` [source/common/modules/preload/index.ts:70-80]() |

**Sources:** [source/common/modules/preload/index.ts:1-104](), [source/global.d.ts:98-179]()

## IPC Data Flow Architecture

Zettlr uses a command-payload pattern for most IPC channels. This is often typed via the `IPCAPI` interface [source/app/service-providers/provider-contract.ts:21]().

### Document Synchronization (Document Authority)

A specialized IPC protocol facilitates "collaborative-style" synchronization between the CodeMirror 6 editor in the renderer and the `DocumentManager` in the main process.

Title: Document Synchronization Sequence
```mermaid
sequenceDiagram
    participant R as Renderer (MainEditor)
    participant P as Preload (contextBridge)
    participant M as Main (DocumentManager)

    Note over R: hookDocumentAuthority
    R->>P: window.ipc.invoke('document-authority', {command: 'get-document'})
    P->>M: ipcMain.handle('document-authority')
    M-->>R: Document Content + startVersion

    loop Pull Loop
        R->>P: window.ipc.invoke('document-authority', {command: 'pull-updates'})
        M-->>R: Update[] (Changes from disk/other windows)
    end

    loop Push Loop (on change)
        R->>P: window.ipc.invoke('document-authority', {command: 'push-updates'})
        M->>M: Apply ChangeSet to Text object
        M-->>R: Success Status
    end
```
**Sources:** [source/common/modules/markdown-editor/plugins/remote-doc.ts:54-164](), [source/app/service-providers/documents/index.ts:128-132]()

### Window Controls & Native Integration

The `WindowProvider` handles native window operations that are not available in the sandboxed renderer.

Title: Window Controls Entity Mapping
```mermaid
graph LR
    subgraph "Renderer (Code Entity Space)"
        WC_UI["WindowChrome.vue"]
        JS_API["window.ipc.send('window-controls')"]
    end

    subgraph "Main (Code Entity Space)"
        WP["WindowProvider Class"]
        IPC_H["ipcMain.on('window-controls')"]
        BW["BrowserWindow Instance"]
    end

    WC_UI --> JS_API
    JS_API -- "command: 'win-maximise'" --> IPC_H
    IPC_H --> WP
    WP --> BW
    BW -- "callingWindow.maximize()" --> BW
```
**Sources:** [source/app/service-providers/windows/index.ts:156-171](), [source/app/service-providers/windows/index.ts:71-84]()

## Custom Protocols: safe-file://

Zettlr registers a custom `safe-file` protocol to bypass security restrictions that prevent loading local assets (like images or custom CSS) via the `file://` protocol in a sandboxed environment.

- **Registration:** Handled during the application boot cycle [source/app/lifecycle.ts:66]().
- **Usage:** Custom CSS and local images are loaded using `safe-file://<absolute-path>` [source/common/modules/window-register/register-themes.ts:93]().
- **Implementation:** The main process resolves the requested path and serves the file data, ensuring only permitted directories are accessible.

**Sources:** [source/app/lifecycle.ts:66-67](), [source/common/modules/window-register/register-themes.ts:76-97]()

## Command & Menu IPC

Zettlr uses a complex system for context menus and application menus, especially on non-macOS platforms where menus are rendered in the Vue UI.

| Channel | Purpose | Key Payload |
| :--- | :--- | :--- |
| `menu-provider` | Displays native or custom context menus. | `display-native-context-menu` [source/common/modules/window-register/application-menu-helper.ts:188-195]() |
| `config-provider` | Notifies renderers of config updates. | `command: 'update'`, `payload: 'darkMode'` [source/common/modules/window-register/register-themes.ts:36-41]() |
| `css-provider` | Updates custom CSS paths. | `command: 'get-custom-css-path'` [source/common/modules/window-register/register-themes.ts:44-49]() |

Title: Menu Interaction Logic
```mermaid
graph TD
    A["Renderer: showPopupMenu()"] --> B{Platform?}
    B -- "macOS" --> C["ipc.invoke('menu-provider', 'display-native-context-menu')"]
    B -- "Linux/Win" --> D["DOM: Create .application-menu div"]
    C --> E["Main: Menu.buildFromTemplate()"]
    E --> F["Main: menu.popup()"]
    F -- "On Click" --> G["Resolve Promise with ID"]
    G --> H["Renderer: Execute Callback/Action"]
```
**Sources:** [source/common/modules/window-register/application-menu-helper.ts:148-217]()

---

# Page: Window Management

# Window Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/service-providers/commands/file-delete.ts
- source/app/service-providers/windows/create-about-window.ts
- source/app/service-providers/windows/create-assets-window.ts
- source/app/service-providers/windows/create-error-modal.ts
- source/app/service-providers/windows/create-log-window.ts
- source/app/service-providers/windows/create-main-window.ts
- source/app/service-providers/windows/create-paste-image-modal.ts
- source/app/service-providers/windows/create-preferences-window.ts
- source/app/service-providers/windows/create-print-window.ts
- source/app/service-providers/windows/create-project-properties-window.ts
- source/app/service-providers/windows/create-stats-window.ts
- source/app/service-providers/windows/create-tag-manager-window.ts
- source/app/service-providers/windows/dialog/ask-directory.ts
- source/app/service-providers/windows/dialog/ask-file.ts
- source/app/service-providers/windows/dialog/ask-save-changes.ts
- source/app/service-providers/windows/dialog/prompt.ts
- source/app/service-providers/windows/dialog/save-dialog.ts
- source/app/service-providers/windows/dialog/should-close-all.ts
- source/app/service-providers/windows/dialog/should-overwrite-file.ts
- source/app/service-providers/windows/dialog/should-replace-file.ts
- source/app/service-providers/windows/set-window-chrome.ts
- source/win-about/index.ts
- source/win-assets/index.ts
- source/win-error/index.ts
- source/win-log-viewer/index.ts
- source/win-paste-image/index.ts
- source/win-preferences/index.ts
- source/win-print/index.ts
- source/win-project-properties/index.ts
- source/win-stats/index.ts
- source/win-tag-manager/index.ts
- source/win-update/index.ts

</details>



The window management system in Zettlr is responsible for the lifecycle, positioning, and visual styling of all `BrowserWindow` instances. Zettlr utilizes a multi-window architecture where secondary interfaces (Preferences, Assets, Stats, etc.) are offloaded to independent renderer processes to maintain performance and follow native UX guidelines [source/win-preferences/index.ts:15-36]().

## WindowProvider Service

The `WindowProvider` (part of the `AppServiceContainer`) manages the creation and tracking of all application windows. It coordinates with the `ConfigProvider` to determine appearance settings and uses factory functions to instantiate specific window types.

### Window Creation Flow

The creation of any window follows a standardized pipeline:
1.  **Configuration Retrieval**: Fetching previous coordinates and dimensions from `window_state.yml` via the `WindowPosition` type [source/app/service-providers/windows/types.ts]().
2.  **Chrome Customization**: Applying platform-specific styles (vibrancy on macOS, frameless on Windows/Linux) using `setWindowChrome` [source/app/service-providers/windows/set-window-chrome.ts:34-74]().
3.  **Instantiation**: Creating the Electron `BrowserWindow`.
4.  **Logging Attachment**: Linking the window's console output to the main process logger [source/app/service-providers/windows/attach-logger.ts]().
5.  **Loading**: Resolving the Webpack entry point and passing parameters via URL search params [source/app/service-providers/windows/create-main-window.ts:59-67]().

### Visual Chrome and Appearance

The `setWindowChrome` function modifies `BrowserWindowConstructorOptions` in-place based on user preferences and the host Operating System.

| Feature | macOS | Windows | Linux |
| :--- | :--- | :--- | :--- |
| **Title Bar** | `hiddenInset` [source/app/service-providers/windows/set-window-chrome.ts:50]() | `hidden` [source/app/service-providers/windows/set-window-chrome.ts:61]() | Native or `hidden` [source/app/service-providers/windows/set-window-chrome.ts:56]() |
| **Vibrancy** | `under-window` [source/app/service-providers/windows/set-window-chrome.ts:53]() | N/A | N/A |
| **Controls** | Native Traffic Lights | Custom (35px height) [source/app/service-providers/windows/set-window-chrome.ts:24]() | Custom or Native |
| **Frame** | Frameless | Frameless [source/app/service-providers/windows/set-window-chrome.ts:59]() | Optional [source/app/service-providers/windows/set-window-chrome.ts:67]() |

**Sources:** [source/app/service-providers/windows/set-window-chrome.ts:34-74](), [source/app/service-providers/windows/create-main-window.ts:42-57]()

## Window Factory Functions

Zettlr uses dedicated factory functions for each window type to encapsulate specific logic, such as IPC listeners or specialized `webPreferences`.

### Main Window
The `createMainWindow` function initializes the primary workspace. It includes specific listeners for hardware navigation (e.g., mouse back/forward buttons and macOS swipes) which it translates into renderer-side navigation commands [source/app/service-providers/windows/create-main-window.ts:81-100]().

### Secondary Windows
Secondary windows are often utility-focused and share a common cleanup pattern: they clear session storage (cookies, localstorage, websql) upon closing to ensure a clean state for subsequent sessions [source/app/service-providers/windows/create-about-window.ts:72-85]().

| Window Type | Factory Function | Entry Point Constant | Key Characteristics |
| :--- | :--- | :--- | :--- |
| **Preferences** | `createPreferencesWindow` | `PREFERENCES_WEBPACK_ENTRY` | Schema-driven settings UI. |
| **Assets** | `createAssetsWindow` | `ASSETS_WEBPACK_ENTRY` | Manages Snippets, CSS, and Filters. Supports tab preselection via URL hash [source/app/service-providers/windows/create-assets-window.ts:55-57](). |
| **Print** | `createPrintWindow` | `PRINT_WEBPACK_ENTRY` | Loads a specific file path for preview [source/app/service-providers/windows/create-print-window.ts:53-55](). |
| **Project Props**| `createProjectPropertiesWindow`| `PROJECT_PROPERTIES_WEBPACK_ENTRY`| Directory-specific settings [source/app/service-providers/windows/create-project-properties-window.ts:57-59](). |
| **Paste Image** | `createPasteImageModal` | `PASTE_IMAGE_WEBPACK_ENTRY` | Modal child window of the Main Window [source/app/service-providers/windows/create-paste-image-modal.ts:36-37](). |

**Sources:** [source/app/service-providers/windows/create-main-window.ts:35-134](), [source/app/service-providers/windows/create-print-window.ts:32-91](), [source/app/service-providers/windows/create-assets-window.ts:32-90](), [source/app/service-providers/windows/create-paste-image-modal.ts:31-88]()

## Window Lifecycle & State Persistence

Window positions (x, y, width, height) and maximization states are persisted in `window_state.yml`. This allows Zettlr to restore the exact layout the user had in their previous session.

### Technical Implementation Flow

Title: Window Initialization and State Restoration
```mermaid
graph TD
    subgraph "Main Process Space"
        A["AppServiceContainer"] --> B["WindowProvider"]
        B --> C["createMainWindow()"]
        C --> D["setWindowChrome()"]
        D --> E["BrowserWindow Instance"]
        E -- "Event: close" --> F["Clear Session Data"]
    end

    subgraph "Natural Language Space"
        G["User opens Zettlr"] --> A
        H["Window Appearance Config"] --> D
        I["User closes Window"] --> F
    end

    subgraph "Renderer Process Space"
        E -- "Loads URL" --> J["windowRegister()"]
        J --> K["Vue App Creation"]
        K --> L["Pinia Store Init"]
    end
```
**Sources:** [source/app/service-providers/windows/create-main-window.ts:42-131](), [source/win-preferences/index.ts:44-54](), [source/app/service-providers/windows/set-window-chrome.ts:34-45]()

## Dialog Management

The `WindowProvider` also exposes utility functions for native system dialogs. These are often wrapped in promises to handle asynchronous user input.

*   **`askDirectory`**: Prompts the user to select a folder. It remembers the last used path by updating the `dialogPaths.askDirDialog` configuration [source/app/service-providers/windows/dialog/ask-directory.ts:56-58]().
*   **`shouldCloseAllDialog`**: A confirmation prompt used when closing multiple workspaces or files [source/app/service-providers/windows/dialog/should-close-all.ts:27-55]().

### Dialog Interaction Mapping

Title: Dialog Service Mapping
```mermaid
sequenceDiagram
    participant U as User
    participant R as Renderer (Vue)
    participant M as Main Process (WindowProvider)
    participant D as Electron Dialog API

    U->>R: Clicks "Open Workspace"
    R->>M: IPC: "open-directory"
    M->>M: call askDirectory()
    M->>D: dialog.showOpenDialog(win, options)
    D-->>M: return { filePaths, canceled }
    M->>M: config.set('dialogPaths.askDirDialog', path)
    M-->>R: return paths[]
```
**Sources:** [source/app/service-providers/windows/dialog/ask-directory.ts:27-65](), [source/app/service-providers/windows/dialog/should-close-all.ts:27-55]()

## Renderer Registration

Every window entry point (e.g., `source/win-print/index.ts`) must call `windowRegister()` before mounting the Vue application. This helper function sets up essential renderer-side IPC listeners and prepares the environment [source/win-print/index.ts:24-37]().

Common renderer behavior includes:
*   **Shortcut Handling**: Listening for `close-window` shortcuts to trigger a `win-close` command back to the main process [source/win-assets/index.ts:31-36]().
*   **State Management**: Initializing a Pinia instance for window-specific state [source/win-preferences/index.ts:51-53]().

**Sources:** [source/win-print/index.ts:19-37](), [source/win-preferences/index.ts:44-61](), [source/win-assets/index.ts:18-37]()

---

# Page: File System Abstraction Layer (FSAL)

# File System Abstraction Layer (FSAL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/service-providers/fsal/fsal-attachment.ts
- source/app/service-providers/fsal/fsal-cache.ts
- source/app/service-providers/fsal/fsal-code-file.ts
- source/app/service-providers/fsal/fsal-directory.ts
- source/app/service-providers/fsal/fsal-file.ts
- source/app/service-providers/fsal/fsal-watchdog.ts
- source/app/service-providers/fsal/index.ts
- source/types/common/fsal.ts

</details>



The File System Abstraction Layer (FSAL) is a core subsystem in Zettlr responsible for all interactions with the local filesystem. It provides a unified, abstracted interface for reading, writing, and monitoring files and directories, ensuring consistency and performance across the application. FSAL manages workspaces, abstracts disk I/O into typed descriptors, and propagates filesystem events to other parts of the application.

## Core Responsibilities

The FSAL handles several critical functions:
- **File and Directory Abstraction**: It represents all filesystem entities (files, directories) as typed descriptors, enriching them with metadata and parsed content.
- **Workspace Management**: It tracks and manages "root" directories, which users define as their workspaces.
- **Caching**: To improve performance, FSAL caches parsed file metadata and content, reducing redundant disk reads.
- **Filesystem Monitoring**: It actively watches for changes in monitored directories and files, propagating these events to the application.
- **IPC Communication**: It exposes its functionality to renderer processes via Electron's IPC mechanism.

The FSAL is implemented as a service provider, `FSAL` [source/app/service-providers/fsal/index.ts:72-72](), extending `ProviderContract` [source/app/service-providers/fsal/index.ts:72-72](). It initializes its cache (`FSALCache`) and manages multiple filesystem watchers (`FSALWatchdog`) for each root directory.

## FSAL Architecture

The FSAL is structured to provide a robust and performant interface to the filesystem. It leverages caching and a watchdog mechanism to efficiently manage file operations and react to changes.

### FSAL Component Diagram
```mermaid
graph TD
    subgraph "Main Process"
        FSALService["FSAL (source/app/service-providers/fsal/index.ts)"]
        FSALCache["FSALCache (source/app/service-providers/fsal/fsal-cache.ts)"]
        FSALWatchdog["FSALWatchdog (source/app/service-providers/fsal/fsal-watchdog.ts)"]
        FileParser["File Parser (source/app/service-providers/fsal/util/file-parser.ts)"]
        DescriptorTypes["Descriptor Types (source/types/common/fsal.ts)"]

        FSALService -- "Manages" --> FSALCache
        FSALService -- "Manages" --> FSALWatchdog
        FSALService -- "Uses" --> FileParser
        FSALService -- "Returns" --> DescriptorTypes
        FSALWatchdog -- "Emits events" --> FSALService
        FileParser -- "Generates" --> DescriptorTypes
        FSALCache -- "Stores" --> DescriptorTypes
    end

    subgraph "Renderer Process"
        IPCBridge["IPC Bridge"]
        DocumentManager["DocumentManager (Child Page 3.3)"]
    end

    FSALService -- "IPC: 'fsal' channel" --> IPCBridge
    IPCBridge -- "Requests/Receives Descriptors" --> DocumentManager
```
Sources:
- [source/app/service-providers/fsal/index.ts:72-72]()
- [source/app/service-providers/fsal/fsal-cache.ts:29-29]()
- [source/app/service-providers/fsal/fsal-watchdog.ts:34-34]()
- [source/app/service-providers/fsal/index.ts:38-38]()
- [source/types/common/fsal.ts:118-120]()
- [source/app/service-providers/fsal/index.ts:91-92]()
- [source/app/service-providers/fsal/index.ts:100-117]()

## Descriptors & File Parsing

Zettlr represents all filesystem entries as "descriptors." These are TypeScript interfaces that extend `FSMetaInfo` [source/types/common/fsal.ts:38-46]() and contain metadata about the file or directory, such as its path, name, size, modification time, and creation time. Specific types of files have specialized descriptors:

- `MDFileDescriptor` [source/types/common/fsal.ts:84-98](): For Markdown files, including parsed frontmatter, tags, links, word/character counts, and linefeed information.
- `DirDescriptor` [source/types/common/fsal.ts:72-79](): For directories, including project settings and sorting preferences.
- `CodeFileDescriptor` [source/types/common/fsal.ts:103-108](): For code-like files (e.g., `.tex`, `.yml`), capturing BOM and linefeed.
- `OtherFileDescriptor` [source/types/common/fsal.ts:113-116](): A generic descriptor for all other file types.

The `FSAL` service uses a `file-parser` utility [source/app/service-providers/fsal/index.ts:38-38]() to read file contents, extract metadata, normalize linefeeds and Byte Order Marks (BOMs), and populate these descriptors. This parsing process is optimized by the FSAL cache.

For a detailed explanation of each descriptor type, their parsing logic, and frontmatter extraction, see [Descriptors & File Parsing](#3.1).

Sources:
- [source/types/common/fsal.ts:38-46]()
- [source/types/common/fsal.ts:84-98]()
- [source/types/common/fsal.ts:72-79]()
- [source/types/common/fsal.ts:103-108]()
- [source/types/common/fsal.ts:113-116]()
- [source/app/service-providers/fsal/index.ts:38-38]()
- [source/app/service-providers/fsal/fsal-file.ts:114-115]()
- [source/app/service-providers/fsal/fsal-code-file.ts:47-48]()
- [source/app/service-providers/fsal/fsal-directory.ts:136-146]()
- [source/app/service-providers/fsal/fsal-attachment.ts:21-29]()

## FSAL Cache & Watchdog

To enhance performance, FSAL employs a caching mechanism (`FSALCache`) [source/app/service-providers/fsal/fsal-cache.ts:29-29]() that stores parsed file descriptors. When a file is requested, FSAL first checks the cache. If the file's modification time matches the cached entry, the cached descriptor is returned, avoiding a full re-parse. The cache is sharded and persisted to disk to speed up application boot times.

The `FSALWatchdog` [source/app/service-providers/fsal/fsal-watchdog.ts:34-34]() component, which wraps the `chokidar` library [source/app/service-providers/fsal/fsal-watchdog.ts:17-17](), monitors specified directories for changes (additions, modifications, deletions). When an event occurs, the watchdog notifies the `FSAL` service, which then invalidates relevant cache entries and propagates the event to other parts of the application via an `EventEmitter` [source/app/service-providers/fsal/index.ts:74-74](). Directory-specific settings are stored in `.ztr-directory` files [source/app/service-providers/fsal/fsal-directory.ts:68-68](), which are also monitored by the watchdog.

For an in-depth look at the caching strategy, watchdog implementation, and event propagation, see [FSAL Cache & Watchdog](#3.2).

Sources:
- [source/app/service-providers/fsal/fsal-cache.ts:29-29]()
- [source/app/service-providers/fsal/fsal-watchdog.ts:34-34]()
- [source/app/service-providers/fsal/fsal-watchdog.ts:17-17]()
- [source/app/service-providers/fsal/index.ts:74-74]()
- [source/app/service-providers/fsal/fsal-directory.ts:68-68]()
- [source/app/service-providers/fsal/index.ts:177-188]()

## Document Manager & Document Tree

While the FSAL handles the raw filesystem interactions and provides descriptors, the `DocumentManager` (a CVM controller) and the `DocumentTree` are responsible for managing open files and their hierarchical representation within the application. The `DocumentTree` organizes descriptors into a `Branch`/`Leaf` structure, reflecting the user's workspace. It also handles version tracking for open documents, enabling collaborative-like synchronization and remote change detection. Communication between the main process (where FSAL resides) and renderer processes (where the editor and UI live) regarding document changes is facilitated by the `documents-authority` IPC protocol.

For a comprehensive understanding of how documents are managed, the structure of the `DocumentTree`, and the IPC mechanisms involved, see [Document Manager & Document Tree](#3.3).

Sources:
- [source/app/service-providers/fsal/index.ts:50-58]() (Re-exports for Document Manager)

---

# Page: Descriptors & File Parsing

# Descriptors & File Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/service-providers/commands/dir-rename.ts
- source/app/service-providers/commands/fetch-link-preview.ts
- source/app/service-providers/commands/file-duplicate.ts
- source/app/service-providers/commands/file-find-and-return-meta-data.ts
- source/app/service-providers/commands/file-new.ts
- source/app/service-providers/commands/file-rename.ts
- source/app/service-providers/commands/force-open.ts
- source/app/service-providers/commands/index.ts
- source/app/service-providers/commands/language-tool.ts
- source/app/service-providers/commands/request-move.ts
- source/app/service-providers/commands/tutorial-open.ts
- source/app/service-providers/fsal/fsal-attachment.ts
- source/app/service-providers/fsal/fsal-cache.ts
- source/app/service-providers/fsal/fsal-code-file.ts
- source/app/service-providers/fsal/fsal-directory.ts
- source/app/service-providers/fsal/fsal-file.ts
- source/app/service-providers/fsal/fsal-watchdog.ts
- source/app/service-providers/fsal/index.ts
- source/app/service-providers/fsal/util/file-parser.ts
- source/common/modules/markdown-editor/linters/language-tool.ts
- source/common/modules/markdown-editor/linters/spellcheck.ts
- source/common/modules/markdown-editor/plugins/readability.ts
- source/common/modules/markdown-editor/plugins/statistics-fields.ts
- source/common/modules/markdown-utils/index.ts
- source/types/common/fsal.ts

</details>



The File System Abstraction Layer (FSAL) in Zettlr represents the physical file system as a hierarchy of typed **Descriptors**. These descriptors are lightweight TypeScript objects that store metadata, structural information, and parsed content (such as tags and links) without keeping the entire file content in memory.

## AnyDescriptor Type Hierarchy

Zettlr categorizes every filesystem entity into one of four descriptor types. This hierarchy is unified under the `AnyDescriptor` type alias.

| Type | Interface | Description |
| :--- | :--- | :--- |
| **Directory** | `DirDescriptor` | Represents a folder. Includes `DirectorySettings` (sorting, project info, custom icons) parsed from `.ztr-directory` files. |
| **Markdown** | `MDFileDescriptor` | Represents supported Markdown files. Contains rich metadata: tags, links, citation keys, word counts, and frontmatter. |
| **Code** | `CodeFileDescriptor` | Represents structured text files like `.tex`, `.yml`, or `.json`. Tracks linefeeds and BOM but skips heavy AST parsing. |
| **Other** | `OtherFileDescriptor` | Represents attachments (images, PDFs, etc.). Only basic filesystem metadata (size, modtime) is tracked. |

**Diagram: Descriptor Type Hierarchy**
```mermaid
classDiagram
    class FSMetaInfo {
        <<interface>>
        +string path
        +string dir
        +string name
        +number size
        +number modtime
    }
    class AnyDescriptor {
        <<type>>
    }
    class DirDescriptor {
        +type: "directory"
        +DirectorySettings settings
        +boolean isGitRepository
    }
    class MDFileDescriptor {
        +type: "file"
        +string[] tags
        +string[] links
        +string[] citekeys
        +number wordCount
        +any frontmatter
    }
    class CodeFileDescriptor {
        +type: "code"
        +string ext
        +string linefeed
    }
    class OtherFileDescriptor {
        +type: "other"
        +string ext
    }

    FSMetaInfo <|-- DirDescriptor
    FSMetaInfo <|-- MDFileDescriptor
    FSMetaInfo <|-- CodeFileDescriptor
    FSMetaInfo <|-- OtherFileDescriptor
    AnyDescriptor .. MDFileDescriptor
    AnyDescriptor .. DirDescriptor
    AnyDescriptor .. CodeFileDescriptor
    AnyDescriptor .. OtherFileDescriptor
```
Sources: `[source/types/common/fsal.ts:3-120]()`

---

## File Parsing Logic

The FSAL uses specific parser utilities to transform raw disk data into descriptors. The `FSAL` class coordinates this via `getDescriptorFor` and specific sub-parsers.

### Markdown Parsing (`getMarkdownFileParser`)
The Markdown parser is the most complex. It utilizes a `Lezer`-based AST to extract information without manual Regex-heavy scanning.

1.  **Structural Extraction**: Uses `markdownToAST` to build a tree.
2.  **Node Scanning**: Uses `extractASTNodes` to find `ZettelkastenTag`, `ZettelkastenLink`, and `Citation` nodes `[source/app/service-providers/fsal/util/file-parser.ts:73-80]()`.
3.  **Metadata Normalization**:
    *   **ID**: Extracted via `extractFileId` using the user-defined Regex pattern `[source/app/service-providers/fsal/util/file-parser.ts:68-68]()`.
    *   **Headings**: Finds the first Level 1 heading (`#`) to populate `firstHeading` `[source/app/service-providers/fsal/util/file-parser.ts:83-88]()`.
    *   **Counters**: Calculates words and characters using `countAll` `[source/app/service-providers/fsal/util/file-parser.ts:92-95]()`.

### Normalization: BOM and Linefeeds
During parsing, Zettlr detects the file's original encoding artifacts to ensure that saving the file does not create unnecessary diffs in version control.
*   **BOM Detection**: `extractBOM` identifies UTF-8 Byte Order Marks `[source/app/service-providers/fsal/util/extract-bom.ts]()`.
*   **Linefeed Detection**: `extractLinefeed` determines if the file uses `\n` (LF) or `\r\n` (CRLF) `[source/app/service-providers/fsal/util/extract-linefeed.ts]()`.
*   **Content Loading**: When a file is loaded for the editor via `load()`, the content is split by any linefeed variant and joined by `\n` for internal consistency `[source/app/service-providers/fsal/fsal-file.ts:147-158]()`.

Sources: `[source/app/service-providers/fsal/util/file-parser.ts:57-159]()`, `[source/app/service-providers/fsal/fsal-file.ts:52-122]()`

---

## Frontmatter Extraction

Zettlr parses YAML frontmatter to populate the `frontmatter` and `yamlTitle` properties of the `MDFileDescriptor`.

1.  **Selection**: Only specific variables defined in `FRONTMATTER_VARS` (e.g., `title`, `author`, `keywords`, `lang`) are kept in the descriptor to minimize memory usage `[source/app/service-providers/fsal/util/file-parser.ts:39-48]()`.
2.  **Title Override**: If a `title` exists in the YAML, it populates `yamlTitle`, which the UI often prefers over the filename `[source/app/service-providers/fsal/util/file-parser.ts:123-128]()`.
3.  **Tag Merging**: Values in `keywords` or `tags` YAML fields are normalized (split by commas if necessary) and merged into the descriptor's global `tags` array `[source/app/service-providers/fsal/util/file-parser.ts:130-154]()`.

Sources: `[source/app/service-providers/fsal/util/file-parser.ts:98-158]()`

---

## Directory Parsing & Settings

Directories are parsed by `FSALDir.parse`. Unlike files, directory descriptors include a `settings` object that persists in a hidden `.ztr-directory` file within that folder.

*   **Git Detection**: The parser checks for a `.git` folder to set the `isGitRepository` flag `[source/app/service-providers/fsal/fsal-directory.ts:148-150]()`.
*   **Settings Persistence**: If settings (sorting, icon, or project metadata) are modified from the default `SETTINGS_TEMPLATE`, they are written as JSON to `.ztr-directory` `[source/app/service-providers/fsal/fsal-directory.ts:67-80]()`.
*   **Project Metadata**: If a directory is marked as a "Project", the `ProjectSettings` (CSL styles, export profiles, and file ordering) are also stored here `[source/app/service-providers/fsal/fsal-directory.ts:37-47]()`.

Sources: `[source/app/service-providers/fsal/fsal-directory.ts:134-165]()`

---

## Data Flow: Disk to Descriptor

The following diagram illustrates the flow from a raw file on disk through the `FSAL` parsing utilities into the `FSALCache`.

**Diagram: File Parsing Data Flow**
```mermaid
sequenceDiagram
    participant Disk as "File System"
    participant FSAL as "FSAL Provider"
    participant Parser as "file-parser.ts"
    participant Cache as "FSALCache"

    FSAL->>Disk: fs.lstat(path)
    Disk-->>FSAL: Stats (modtime, size)
    FSAL->>Cache: has(path)
    alt Cache Hit & modtime matches
        Cache-->>FSAL: Return MDFileDescriptor
    else Cache Miss or Stale
        FSAL->>Disk: fs.readFile(path)
        Disk-->>FSAL: rawContent (string)
        FSAL->>Parser: parseMarkdownFile(descriptor, rawContent)
        Parser->>Parser: markdownToAST(rawContent)
        Parser->>Parser: extractBOM & extractLinefeed
        Parser->>Parser: extractASTNodes (Tags/Links)
        Parser-->>FSAL: Updated MDFileDescriptor
        FSAL->>Cache: set(path, descriptor)
    end
```
Sources: `[source/app/service-providers/fsal/fsal-file.ts:52-122]()`, `[source/app/service-providers/fsal/util/file-parser.ts:60-158]()`

---

## Implementation Reference

### Key Classes & Functions

| Entity | Location | Role |
| :--- | :--- | :--- |
| `getMarkdownFileParser` | `source/app/service-providers/fsal/util/file-parser.ts` | Factory function that returns the Markdown parsing logic. |
| `FSALFile.parse` | `source/app/service-providers/fsal/fsal-file.ts` | Entry point for parsing Markdown files; manages cache lookup. |
| `FSALCodeFile.parse`| `source/app/service-providers/fsal/fsal-code-file.ts`| Entry point for code files; focuses on BOM/Linefeed detection. |
| `FSALDir.parse` | `source/app/service-providers/fsal/fsal-directory.ts` | Parses folders and handles `.ztr-directory` logic. |
| `extractYamlFrontmatter`| `source/common/util/extract-yaml-frontmatter.ts` | Utility to split YAML from Markdown body. |

**Diagram: Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language: File Request"
        A["User opens folder"]
    end

    subgraph "Code Entity Space: FSAL"
        B["FSAL.readDirectory(path)"]
        C["FSAL.getDescriptorFor(path)"]
        D["FSALFile.parse()"]
        E["FSALCodeFile.parse()"]
        F["FSALDir.parse()"]
    end

    subgraph "Utilities"
        G["getMarkdownFileParser"]
        H["extractBOM"]
        I["extractLinefeed"]
    end

    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    D --> G
    G --> H
    G --> I
```
Sources: `[source/app/service-providers/fsal/index.ts:100-119]()`, `[source/app/service-providers/fsal/fsal-file.ts:52-56]()`, `[source/app/service-providers/fsal/fsal-directory.ts:134-134]()`

---

# Page: FSAL Cache & Watchdog

# FSAL Cache & Watchdog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/service-providers/fsal/fsal-attachment.ts
- source/app/service-providers/fsal/fsal-cache.ts
- source/app/service-providers/fsal/fsal-code-file.ts
- source/app/service-providers/fsal/fsal-directory.ts
- source/app/service-providers/fsal/fsal-file.ts
- source/app/service-providers/fsal/fsal-watchdog.ts
- source/app/service-providers/fsal/index.ts
- source/common/modules/persistent-data-container/index.ts
- source/types/common/fsal.ts
- test/persistent-data-container.spec.ts

</details>



The File System Abstraction Layer (FSAL) includes a robust persistence and monitoring subsystem. It utilizes a sharded cache to accelerate application boot times and a watchdog service to ensure the internal state remains synchronized with the physical disk.

## FSAL Cache

The `FSALCache` class provides a high-performance persistence layer for file descriptors. By caching parsed metadata (tags, IDs, citekeys, and frontmatter), Zettlr avoids expensive re-parsing of thousands of files during startup [source/app/service-providers/fsal/fsal-cache.ts:10-18]().

### Sharding Mechanism
To prevent large, monolithic cache files that are slow to read and write, `FSALCache` implements a sharding strategy.
- **Data Structure**: The cache is a `Map` of `Map`s. The outer map represents shards, and the inner maps contain key-value pairs where the key is the absolute file path and the value is the descriptor [source/app/service-providers/fsal/fsal-cache.ts:31-35]().
- **Shard Determination**: Shards are determined by hashing the file path to distribute descriptors across multiple smaller files [source/app/service-providers/fsal/fsal-cache.ts:203-205]().
- **Lazy Loading**: Shards are only loaded from disk into memory when a key within that shard is requested via `_loadShard` [source/app/service-providers/fsal/fsal-cache.ts:203-216]().

### Cache Invalidation and Persistence
- **Modtime Validation**: When a file is parsed, the FSAL compares the cached `modtime` with the actual file's modification time on disk. If they differ, the cache is ignored, and the file is re-parsed [source/app/service-providers/fsal/fsal-file.ts:103-110]().
- **Garbage Collection**: The cache tracks accessed keys in an `_accessed` Set. During the `persist()` call, any keys in a shard that were not accessed during the session are purged to minimize disk footprint [source/app/service-providers/fsal/fsal-cache.ts:145-155]().
- **Clear Cache**: The cache can be forcefully cleared using the `--clear-cache` CLI flag or when a new application version is detected [source/app/service-providers/fsal/index.ts:126-137]().

### Cache Data Flow
The following diagram illustrates how a file request interacts with the cache.

```mermaid
graph TD
    subgraph "FSAL Entity Space"
        A["FSAL.getDescriptorFor(path)"] --> B["FSALFile.parse()"]
        B --> C["FSALCache.get(path)"]
        C --> D["FSALCache._loadShard(path)"]
        D --> E{Shard on disk?}
        E -- "Yes" --> F["Load JSON Shard into Map"]
        E -- "No" --> G["Create Empty Map"]
        F --> H{modtime matches?}
        G --> I["Re-parse File Contents"]
        H -- "No" --> I
        H -- "Yes" --> J["Return Cached Descriptor"]
        I --> K["FSALCache.set(path, desc)"]
        K --> L["Return New Descriptor"]
    end
```
Sources: [source/app/service-providers/fsal/index.ts:102-119](), [source/app/service-providers/fsal/fsal-file.ts:52-122](), [source/app/service-providers/fsal/fsal-cache.ts:63-76](), [source/app/service-providers/fsal/fsal-cache.ts:203-216]()

## FSAL Watchdog

The `FSALWatchdog` is a wrapper around the `chokidar` library, responsible for monitoring workspace directories for external changes [source/app/service-providers/fsal/fsal-watchdog.ts:34-35]().

### Configuration and Stability
The watchdog is configured to handle various filesystem environments:
- **Polling**: If `watchdog.activatePolling` is enabled in settings, the watchdog uses a stability threshold to ensure files are fully written before emitting events [source/app/service-providers/fsal/fsal-watchdog.ts:60-74]().
- **Ignored Paths**: It automatically ignores patterns defined in `WATCHDOG_IGNORE_RE`, such as `.git`, `node_modules`, and temporary files [source/app/service-providers/fsal/fsal-watchdog.ts:47-50]().
- **Symlinks**: Zettlr does not follow symbolic links to prevent circular references and permission issues [source/app/service-providers/fsal/fsal-watchdog.ts:50-50]().

### Event Propagation
When a change occurs, the watchdog emits events that the main `FSAL` class consumes:
1. **Detection**: `FSWatcher` detects a change (add, change, unlink) [source/app/service-providers/fsal/fsal-watchdog.ts:86-86]().
2. **Special Handling**: If a `.ztr-directory` file is modified, the watchdog treats it as a change to the parent directory itself to trigger a settings refresh [source/app/service-providers/fsal/fsal-watchdog.ts:91-95]().
3. **FSAL Processing**: `FSAL.emitChokidarEvent` receives the raw event, invalidates the `FSALCache` for that path, and emits a standardized `fsal-event` [source/app/service-providers/fsal/index.ts:177-210]().

### Watchdog Event Flow
This diagram maps the code entities involved in responding to a disk change.

```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant WD as "FSALWatchdog (chokidar)"
    participant FS as "FSAL Service"
    participant CA as "FSALCache"
    participant DM as "DocumentManager / UI"

    OS->>WD: "File Changed on Disk"
    WD->>FS: "report('change', absPath)"
    FS->>CA: "del(absPath)"
    Note over FS: "Re-parse file to get new Descriptor"
    FS->>FS: "getDescriptorFor(absPath)"
    FS-->>DM: "emit('fsal-event', { event: 'change', descriptor })"
```
Sources: [source/app/service-providers/fsal/fsal-watchdog.ts:85-100](), [source/app/service-providers/fsal/index.ts:194-207](), [source/app/service-providers/fsal/index.ts:158-160]()

## Directory Settings (.ztr-directory)

Zettlr persists directory-specific metadata (sorting preferences, icons, and project settings) in a hidden file named `.ztr-directory` located within the directory itself [source/app/service-providers/fsal/fsal-directory.ts:68-68]().

### Persistence Logic
- **Templates**: New directories use `SETTINGS_TEMPLATE` [source/app/service-providers/fsal/fsal-directory.ts:27-32]().
- **Parsing**: When a directory is parsed by `FSALDir.parse`, it attempts to read and `JSON.parse` the `.ztr-directory` file [source/app/service-providers/fsal/fsal-directory.ts:87-92]().
- **Optimization**: If a directory's settings match the default template, Zettlr deletes the `.ztr-directory` file to keep the filesystem clean [source/app/service-providers/fsal/fsal-directory.ts:69-78]().
- **Project Settings**: This file also stores `ProjectSettings`, including the list of files to be exported, the CSL style, and export profiles [source/app/service-providers/fsal/fsal-directory.ts:37-47]().

### Implementation Summary

| Component | Class/File | Responsibility |
| :--- | :--- | :--- |
| **Persistence** | `FSALCache` | Sharded JSON storage for file descriptors. |
| **Monitoring** | `FSALWatchdog` | Chokidar-based monitoring of root paths. |
| **Dir Meta** | `fsal-directory.ts` | Parsing and persisting `.ztr-directory` files. |
| **Coordination**| `FSAL` | Orchestrates cache invalidation and event broadcasting. |

Sources: [source/app/service-providers/fsal/fsal-cache.ts:29-35](), [source/app/service-providers/fsal/fsal-watchdog.ts:34-42](), [source/app/service-providers/fsal/fsal-directory.ts:134-165](), [source/app/service-providers/fsal/index.ts:72-81]()

---

# Page: Document Manager & Document Tree

# Document Manager & Document Tree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- eslint.config.mjs
- scripts/test-gui/test-files/README.md
- [scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md](scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md)
- source/app/lifecycle.ts
- source/app/service-providers/cli-provider.ts
- source/app/service-providers/documents/document-tree/document-tree-branch.ts
- source/app/service-providers/documents/document-tree/document-tree-leaf.ts
- source/app/service-providers/documents/document-tree/document-tree.ts
- source/app/service-providers/documents/document-tree/index.ts
- source/app/service-providers/documents/document-tree/tab-manager.ts
- source/app/service-providers/documents/index.ts
- source/app/service-providers/windows/index.ts
- source/common/modules/preload/index.ts
- source/global.d.ts
- source/main.ts
- source/types/common/documents.ts
- test/document-tree.spec.ts

</details>



The **Document Manager** is the central controller in the main process responsible for managing all open files, their synchronization with the UI, and their persistence on disk. It works in tandem with the **Document Tree**, a hierarchical data structure that represents the layout of editor panes (Leaves) and their organization (Branches) within the application windows.

## Document Manager Service

The `DocumentManager` class acts as the "Authority" for all document-related operations. It maintains the in-memory state of open files, handles version tracking for collaborative-like synchronization between multiple windows, and manages the lifecycle of document content.

### Key Responsibilities
- **File Synchronization**: Maintains a list of `Document` objects containing the current text, version history, and modification status [source/app/service-providers/documents/index.ts:66-126]().
- **Persistence**: Periodically saves the layout of open tabs and windows to disk via a `PersistentDataContainer` [source/app/service-providers/documents/index.ts:184-189]().
- **Remote Change Handling**: Uses an `FSALWatchdog` to monitor open files for external changes and propagates updates to the renderer processes [source/app/service-providers/documents/index.ts:191-195]().
- **Auto-save**: Implements delayed (`DELAYED_SAVE_TIMEOUT`) and immediate (`IMMEDIATE_SAVE_TIMEOUT`) save logic [source/app/service-providers/documents/index.ts:46-49]().

### Data Flow: Document Authority IPC
The Document Manager provides a specific IPC protocol, the `DocumentAuthorityIPCAPI`, to synchronize editor state with the CodeMirror 6 instances in the renderer.

| Command | Description |
| :--- | :--- |
| `get-document` | Retrieves the initial state and full content of a file. |
| `pull-updates` | Requests new updates from the authority since a specific version. |
| `push-updates` | Submits local changes (as `Update[]`) to the authority. |

**Sources:** [source/app/service-providers/documents/index.ts:128-132]()

## Document Tree Hierarchy

The Document Tree represents the visual layout of the application. It is a recursive structure composed of **Branches** and **Leaves**.

### Hierarchy Components
1.  **DocumentTree**: The root container for a single window's editor layout [source/app/service-providers/documents/document-tree/document-tree.ts]().
2.  **DTBranch**: A node that splits its area into multiple children, either horizontally or vertically [source/app/service-providers/documents/document-tree/document-tree-branch.ts:26-31]().
3.  **DTLeaf**: A terminal node representing a single editor pane. It wraps a `TabManager` [source/app/service-providers/documents/document-tree/document-tree-leaf.ts:26-31]().
4.  **TabManager**: Manages the list of open files (`OpenDocument[]`) and the currently active tab within a specific leaf [source/app/service-providers/documents/document-tree/tab-manager.ts:24-28]().

### Structural Diagram: Code Entity Space
This diagram illustrates the relationship between the classes that form the Document Tree.

```mermaid
graph TD
    subgraph "Main Process Space"
        DM["DocumentManager"] --> DT["DocumentTree (root)"]
        DT --> B["DTBranch"]
        B --> L1["DTLeaf (id: UUID)"]
        B --> L2["DTLeaf (id: UUID)"]
        L1 --> TM["TabManager"]
        TM --> OD["OpenDocument (filePath, pinned)"]
    end

    subgraph "Renderer Process Space"
        P["Pinia Store"] -- "ipc:retrieve-tab-config" --> DM
        E["CodeMirror Editor"] -- "ipc:push-updates" --> DM
    end
```
**Sources:** [source/app/service-providers/documents/index.ts:170-176](), [source/app/service-providers/documents/document-tree/document-tree-leaf.ts:26-31](), [source/app/service-providers/documents/document-tree/tab-manager.ts:24-28]()

## Version Tracking & Sync

Zettlr uses a versioning system inspired by collaborative editing to handle changes across multiple views of the same file.

- **Updates**: Changes are stored as `Update` objects containing `ChangeSet` data [source/app/service-providers/documents/index.ts:106]().
- **History**: The authority keeps up to `MAX_VERSION_HISTORY` (100) updates to allow editors to catch up without a full reload [source/app/service-providers/documents/index.ts:44-45]().
- **Modification Tracking**: A document is considered modified if `lastSavedVersion !== currentVersion` [source/app/service-providers/documents/index.ts:89-95]().

### Versioning Logic Flow
```mermaid
sequenceDiagram
    participant R as Renderer (Editor)
    participant M as Main (DocumentManager)
    participant D as Disk (FSAL)

    R->>M: push-updates (version: 5, updates: [...])
    M->>M: Apply ChangeSet to Text object
    M->>M: Increment currentVersion to 6
    M->>M: Store updates in history
    Note over M: Start saveTimeout
    M->>D: write file content
    M->>M: lastSavedVersion = currentVersion
    M-->>R: Acknowledge version 6
```
**Sources:** [source/app/service-providers/documents/index.ts:66-126](), [source/app/service-providers/documents/index.ts:128-132]()

## Remote Change Handling

The `DocumentManager` monitors files via the `FSALWatchdog`. When a file is changed by an external application, the manager:
1.  Detects the change via the `_watcher` [source/app/service-providers/documents/index.ts:191-195]().
2.  Ignores changes if the file path is in `_ignoreChanges` (indicating the change originated from Zettlr's own save operation) [source/app/service-providers/documents/index.ts:198-204]().
3.  If legitimate, it broadcasts the `FILE_REMOTELY_CHANGED` event to all relevant windows [source/types/common/documents.ts:81]().

## IPC Protocol: DocumentManagerIPCAPI

The `DocumentManager` handles complex layout commands via the `document-manager` IPC channel.

| Command | Action |
| :--- | :--- |
| `open-file` | Adds a file to a specific `LeafLoc` (windowId/leafId) [source/app/service-providers/documents/index.ts:141](). |
| `split-leaf` | Triggers the `DTLeaf.split()` logic to create new editor panes [source/app/service-providers/documents/index.ts:154-162](). |
| `move-file` | Transfers an `OpenDocument` from one leaf/window to another [source/app/service-providers/documents/index.ts:147-153](). |
| `set-branch-sizes` | Updates the `sizes` array in a `DTBranch` to persist user-resized panes [source/app/service-providers/documents/index.ts:165](). |

**Sources:** [source/app/service-providers/documents/index.ts:137-168](), [source/app/service-providers/documents/document-tree/document-tree-leaf.ts:109-150]()

---

# Page: Markdown Editor

# Markdown Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/service-providers/config/get-config-template.ts
- source/common/modules/markdown-editor/autocomplete/snippets.ts
- source/common/modules/markdown-editor/commands/lists.ts
- source/common/modules/markdown-editor/commands/markdown.ts
- source/common/modules/markdown-editor/commands/transforms/curl-quotes.ts
- source/common/modules/markdown-editor/context-menu/transform-items.ts
- source/common/modules/markdown-editor/editor-extension-sets.ts
- source/common/modules/markdown-editor/index.ts
- source/common/modules/markdown-editor/keymaps/default.ts
- source/common/modules/markdown-editor/renderers/render-pandoc-div-span.ts
- source/common/modules/markdown-editor/util/configuration.ts
- source/common/modules/markdown-utils/plain-link-highlighter.ts
- source/common/modules/markdown-utils/snippets-syntax-extension.ts
- source/common/vue/CodeEditor.vue
- source/win-main/App.vue
- source/win-main/GlobalSearch.vue
- source/win-main/MainEditor.vue
- test/transform-selected-text/curl-quotes.spec.ts

</details>



The Zettlr Markdown Editor is built on **CodeMirror 6**, replacing the previous CodeMirror 5 implementation with a modern, modular, and high-performance editing engine. It is designed to handle complex Markdown structures, including Zettelkasten links, citations, and advanced Pandoc elements, while maintaining a clean, distraction-free writing environment.

The editor is encapsulated in the `MarkdownEditor` class [source/common/modules/markdown-editor/index.ts:184-184](), which manages the CodeMirror instance, its state, and its integration with Zettlr's service providers.

## Architecture & Integration

The editor architecture follows a "View-Module" pattern where the Vue components act as containers for the heavy-lifting TypeScript modules.

*   **`MainEditor.vue`**: The primary Vue wrapper used in the main window. It handles lifecycle events (mounting/unmounting), IPC listeners for file saves/reloads, and font size scaling [source/win-main/MainEditor.vue:1-17]().
*   **`MarkdownEditor` Class**: The core logic engine. It initializes the `EditorView`, manages configuration updates via `StateFields`, and provides an API for commands like "Copy as HTML" or "Toggle Search" [source/common/modules/markdown-editor/index.ts:184-230]().
*   **`CodeEditor.vue`**: A lightweight version of the editor used in secondary UIs (like the Assets Manager or Snippets editor) for editing CSS, YAML, or Lua [source/common/vue/CodeEditor.vue:7-22]().

### Editor Data Flow

The following diagram illustrates how the editor interacts with the rest of the application:

**Editor Integration Flow**
```mermaid
graph TD
    subgraph "Renderer Process"
        MEV["MainEditor.vue"] --> ME["MarkdownEditor Class"]
        ME --> CM["CodeMirror 6 Instance"]
        ME --> CF["configField (StateField)"]
        PS["Pinia Stores"] -.-> MEV
    end

    subgraph "Main Process"
        DP["DocumentProvider"]
        CP["CiteprocProvider"]
        FSAL["FSAL"]
    end

    MEV -- "IPC: documents-provider" --> DP
    MEV -- "IPC: fsal" --> FSAL
    ME -- "IPC: citeproc-api" --> CP
```
Sources: [source/win-main/MainEditor.vue:113-116](), [source/common/modules/markdown-editor/index.ts:184-208](), [source/common/modules/markdown-editor/util/configuration.ts:158-158]()

## Extension Sets

Zettlr organizes CodeMirror extensions into "logical units" to simplify the management of the editor's feature-rich environment. These are defined in `editor-extension-sets.ts`.

| Extension Set | Purpose | Key Components |
| :--- | :--- | :--- |
| **Core** | Essential functionality for all editors | Keymaps, History, Search, Configuration, Dark Mode [source/common/modules/markdown-editor/editor-extension-sets.ts:152-177]() |
| **Markdown** | Markdown-specific features | `markdownParser`, Syntax Highlighting, Renderers, Linters [source/common/modules/markdown-editor/editor-extension-sets.ts:205-250]() |
| **JSON/YAML/TeX** | Language-specific sets | `json()`, `yaml()`, `stex()` modes [source/common/modules/markdown-editor/editor-extension-sets.ts:261-300]() |

Sources: [source/common/modules/markdown-editor/editor-extension-sets.ts:62-62](), [source/common/modules/markdown-editor/editor-extension-sets.ts:152-177]()

## Subsystems

The editor is divided into several specialized subsystems, each documented in detail on its own child page.

### [Parser & AST](#4.1)
The editor uses a custom **Lezer-based** parser. It extends the standard Markdown parser to support Zettlr-specific syntax like `[[ZknLinks]]`, `@citations`, and Pandoc-style attributes.
*   **Key Entity**: `markdownParser` [source/common/modules/markdown-editor/parser/markdown-parser.ts]()
*   For details, see [Parser & AST](#4.1).

### [Renderers & Visual Plugins](#4.2)
Zettlr implements a "hybrid" editing experience where Markdown syntax is rendered into visual widgets (images, math, tasks) when the cursor is not adjacent.
*   **Key Entity**: `renderers` [source/common/modules/markdown-editor/renderers/index.ts]()
*   For details, see [Renderers & Visual Plugins](#4.2).

### [Autocomplete & Snippets](#4.3)
A robust autocompletion system provides suggestions for tags, citations, file links, and emojis. It also includes a custom snippet engine that supports Textmate-style tabstops.
*   **Key Entity**: `snippetsUpdateField` [source/common/modules/markdown-editor/autocomplete/snippets.ts:139-139]()
*   For details, see [Autocomplete & Snippets](#4.3).

### [Linters & Spellcheck](#4.4)
The editor integrates multiple diagnostic layers, including a native spellchecker, Markdown linting, and LanguageTool for advanced grammar checking.
*   **Key Entity**: `spellcheck`, `mdLint`, `languageTool` [source/common/modules/markdown-editor/editor-extension-sets.ts:42-56]()
*   For details, see [Linters & Spellcheck](#4.4).

### [Table Editor](#4.5)
A specialized subsystem for managing Markdown tables (Pipe and Grid). It provides a spreadsheet-like experience with keyboard navigation and alignment controls.
*   **Key Entity**: `TableEditor` [source/common/modules/markdown-editor/table-editor/]()
*   For details, see [Table Editor](#4.5).

### [Editor Commands, Keymaps & Statusbar](#4.6)
Custom commands handle everything from basic bold/italic formatting to complex list manipulation and "Magic Quotes" autocorrection.
*   **Key Entity**: `defaultKeymap` [source/common/modules/markdown-editor/keymaps/default.ts:79-79]()
*   For details, see [Editor Commands, Keymaps & Statusbar](#4.6).

## Configuration Management

The editor state is highly reactive to user settings. Configuration is managed via the `configField` StateField, which is updated through `configUpdateEffect` transactions [source/common/modules/markdown-editor/util/configuration.ts:157-158]().

**Configuration Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        CS["ConfigStore (Pinia)"]
        CF["configField (CM6 StateField)"]
        CE["EditorConfiguration (Interface)"]
    end

    subgraph "Natural Language Space"
        US["User Settings"]
        EP["Editor Preferences"]
    end

    US --> CS
    CS -- "dispatch(configUpdateEffect)" --> CF
    CF -- "defines" --> CE
    EP -- "maps to" --> CE
```
Sources: [source/common/modules/markdown-editor/util/configuration.ts:31-86](), [source/win-main/MainEditor.vue:86-86](), [source/common/vue/CodeEditor.vue:165-172]()

---

# Page: Parser & AST

# Parser & AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/test-gui/test-files/Rendering/Citations.md
- [scripts/test-gui/test-files/Syntax Highlighting/Functional.md](scripts/test-gui/test-files/Syntax Highlighting/Functional.md)
- source/common/modules/markdown-editor/autocomplete/code-blocks.ts
- source/common/modules/markdown-editor/parser/citation-parser.ts
- source/common/modules/markdown-editor/parser/footnote-parser.ts
- source/common/modules/markdown-editor/parser/markdown-parser.ts
- source/common/modules/markdown-editor/parser/math-parser.ts
- source/common/modules/markdown-editor/parser/zkn-tag-parser.ts
- source/common/modules/markdown-editor/plugins/tag-classes.ts
- source/common/modules/markdown-editor/renderers/base-renderer.ts
- source/common/modules/markdown-editor/renderers/index.ts
- source/common/modules/markdown-editor/renderers/render-blockquotes.ts
- source/common/modules/markdown-editor/renderers/render-citations.ts
- source/common/modules/markdown-editor/renderers/render-emphasis.ts
- source/common/modules/markdown-editor/renderers/render-headings.ts
- source/common/modules/markdown-editor/renderers/render-hr.ts
- source/common/modules/markdown-editor/renderers/render-math.ts
- source/common/modules/markdown-editor/renderers/render-mermaid.ts
- source/common/modules/markdown-editor/renderers/render-tasks.ts
- source/common/modules/markdown-editor/table-editor/commands/tables.ts
- source/common/modules/markdown-editor/theme/syntax.ts
- source/common/modules/markdown-editor/util/custom-tags.ts
- source/common/modules/markdown-editor/util/range-in-selection.ts
- source/common/modules/markdown-utils/markdown-ast/generic-text-node.ts
- source/common/modules/markdown-utils/markdown-ast/get-whitespace-before-node.ts
- source/common/modules/markdown-utils/markdown-ast/index.ts
- source/common/modules/markdown-utils/markdown-ast/parse-children.ts
- source/common/modules/markdown-utils/markdown-ast/parse-table-node.ts
- source/common/modules/markdown-utils/markdown-to-html.ts
- source/common/util/build-pipe-markdown-table.ts
- test/build-pipe-table.spec.ts
- test/markdown-to-ast.spec.ts

</details>



Zettlr utilizes a sophisticated parsing pipeline based on the [Lezer](https://lezer.codemirror.net/) incremental parser. While Lezer provides the foundational Markdown grammar, Zettlr extends it with custom block and inline parsers to support academic and Zettelkasten-specific syntax (e.g., Citations, Wiki-links, Pandoc attributes). This system transforms raw Markdown into a Lezer `SyntaxTree`, which is subsequently mapped to a more manageable **MDNode AST** for tasks like HTML conversion, spellchecking, and statistics.

## 1. The Lezer-based Markdown Parser

The core of Zettlr's editor is the `markdownParser`. It is a customized instance of the CodeMirror Markdown parser, enriched with specialized language supports and custom syntax extensions.

### Language Support & Syntax Highlighting
Zettlr bundles a vast array of language parsers to provide syntax highlighting within fenced code blocks. These range from common languages like JavaScript and Python to specialized ones like Mermaid, HCL, and Nix [source/common/modules/markdown-editor/parser/markdown-parser.ts:99-150]().

### Custom Parsers
To support features beyond standard CommonMark/GFM, Zettlr injects custom `InlineParser` and `BlockParser` implementations:

| Feature | Parser Type | Implementation | Description |
| :--- | :--- | :--- | :--- |
| **Frontmatter** | Block | `frontmatterParser` | Handles YAML metadata at the start of files [source/common/modules/markdown-editor/parser/markdown-parser.ts:89](). |
| **Math** | Mixed | `inlineMathParser`, `blockMathParser` | Parses TeX math using `stex` for internal tokens [source/common/modules/markdown-editor/parser/math-parser.ts:27-130](). |
| **Footnotes** | Mixed | `footnoteParser`, `footnoteRefParser` | Supports both `[^1]` markers and `[^1]:` definitions [source/common/modules/markdown-editor/parser/footnote-parser.ts:23-98](). |
| **Citations** | Inline | `citationParser` | Handles Pandoc-style `@citekey` and `[@citekey]` [source/common/modules/markdown-editor/parser/markdown-parser.ts:87](). |
| **ZknLinks** | Inline | `zknLinkParser` | Parses `[[Wiki-style]]` internal links [source/common/modules/markdown-editor/parser/markdown-parser.ts:93](). |
| **Pandoc Div/Span** | Mixed | `pandocDivParser`, `pandocSpanParser` | Supports `::: div` and `[span]{.attr}` syntax [source/common/modules/markdown-editor/parser/markdown-parser.ts:97](). |
| **Tables** | Block | `pipeTableParser`, `gridTableParser` | Custom parsers for complex Pandoc table structures [source/common/modules/markdown-editor/parser/markdown-parser.ts:92](). |

**Sources:** [source/common/modules/markdown-editor/parser/markdown-parser.ts:83-98](), [source/common/modules/markdown-editor/parser/math-parser.ts:1-131](), [source/common/modules/markdown-editor/parser/footnote-parser.ts:1-109]()

---

## 2. The MDNode Abstract Syntax Tree (AST)

While Lezer trees are optimized for editor performance and incremental updates, they are not strictly "abstract" as they contain every formatting character. Zettlr converts these into an `MDNode` hierarchy for high-level manipulation [source/common/modules/markdown-utils/markdown-ast/index.ts:10-32]().

### AST Node Structure
Every node in the AST implements the `MDNode` interface:
- `name`: The Lezer node type (e.g., `Paragraph`, `Heading`).
- `from` / `to`: Character offsets in the source text.
- `whitespaceBefore`: Captures leading whitespace for accurate reconstruction.
- `attributes`: A map for Pandoc-style attributes (ID, classes, key-value pairs).

**Source:** [source/common/modules/markdown-utils/markdown-ast/index.ts:46-71]()

### Data Flow: CodeMirror to AST
The following diagram illustrates how raw text becomes a structured AST.

**AST Generation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Markdown String"]
    end

    subgraph "Code Entity Space"
        B["markdownParser (Lezer)"]
        C["SyntaxTree (Lezer)"]
        D["parseNode (markdown-ast)"]
        E["parseChildren (Utility)"]
        F["MDNode AST"]
    end

    A --> B
    B -- "Iterative Parsing" --> C
    C -- "Conversion" --> D
    D --> E
    E -- "Recursive Descent" --> D
    D --> F
```
**Sources:** [source/common/modules/markdown-utils/markdown-ast/index.ts:35-41](), [source/common/modules/markdown-utils/markdown-ast/parse-children.ts:101-161]()

---

## 3. Markdown-to-HTML Pipeline

Zettlr converts Markdown to HTML primarily for the "Copy as HTML" feature and internal previews. This pipeline uses the `markdownToAST` utility to ensure that the HTML output perfectly matches what the user sees in the editor [source/common/modules/markdown-utils/markdown-to-html.ts:10-22]().

### Key Transformation Logic
1. **Node Mapping**: The `getTagInfo` function maps `GenericNode` names to HTML tags (e.g., `Paragraph` -> `<p>`, `Blockquote` -> `<blockquote>`) [source/common/modules/markdown-utils/markdown-to-html.ts:107-137]().
2. **Attribute Rendering**: Pandoc attributes parsed into the AST are serialized into HTML attributes using `renderNodeAttributes` [source/common/modules/markdown-utils/markdown-to-html.ts:146-171]().
3. **Special Handling**: 
    - **Math**: Converted to HTML via `katexToHTML` [source/common/modules/markdown-utils/markdown-to-html.ts:28]().
    - **Citations**: Resolved via an `onCitation` callback that interacts with the Citeproc provider [source/common/modules/markdown-utils/markdown-to-html.ts:74]().

**Sources:** [source/common/modules/markdown-utils/markdown-to-html.ts:1-202]()

---

## 4. Visual Rendering (Visual AST)

In the editor, Zettlr doesn't just highlight text; it replaces or augments syntax with widgets. This is handled by a suite of CodeMirror `ViewPlugins` and `Decorations`.

### The Rendering Pipeline
The `renderers` extension manages a set of "compartments" that can be toggled based on configuration (e.g., "Preview Mode" vs "Raw Mode") [source/common/modules/markdown-editor/renderers/index.ts:37-78]().

**Visual Rendering Flow**
```mermaid
graph LR
    subgraph "CodeMirror View"
        V["EditorView"]
        S["EditorState"]
    end

    subgraph "Renderers (Visual Plugins)"
        R1["renderEmphasis (Hides marks)"]
        R2["renderCitations (Citeproc Widget)"]
        R3["renderMermaid (SVG Widget)"]
        R4["renderMath (KaTeX Widget)"]
    end

    subgraph "External Services"
        CP["Citeproc Provider"]
        M["Mermaid.js"]
    end

    S -- "syntaxTree()" --> R1
    S -- "nodeToCiteItem()" --> R2
    R2 -- "getCitationCallback()" --> CP
    R3 -- "mermaid.render()" --> M
    
    R1 & R2 & R3 & R4 -- "Decoration.set()" --> V
```

### Specific Renderer Implementations
- **Emphasis & Headings**: Instead of adding widgets, these plugins use `Decoration.replace({})` to hide formatting characters (like `**` or `#`) when the cursor is not adjacent [source/common/modules/markdown-editor/renderers/render-emphasis.ts:61-178](), [source/common/modules/markdown-editor/renderers/render-headings.ts:24-61]().
- **Citations**: The `CitationWidget` calls `window.getCitationCallback` to fetch rendered bibliography strings from the Citeproc service [source/common/modules/markdown-editor/renderers/render-citations.ts:26-89]().
- **Mermaid**: The `MermaidWidget` captures the content of fenced code blocks with the `mermaid` info string and uses `mermaid.render` to inject an SVG into the editor [source/common/modules/markdown-editor/renderers/render-mermaid.ts:56-101]().

**Sources:** [source/common/modules/markdown-editor/renderers/index.ts:16-36](), [source/common/modules/markdown-editor/renderers/render-citations.ts:1-106](), [source/common/modules/markdown-editor/renderers/render-mermaid.ts:1-152](), [source/common/modules/markdown-editor/renderers/render-emphasis.ts:1-194]()

---

# Page: Renderers & Visual Plugins

# Renderers & Visual Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/test-gui/test-files/Rendering/Citations.md
- source/common/modules/markdown-editor/commands/autocorrect.ts
- source/common/modules/markdown-editor/parser/citation-parser.ts
- source/common/modules/markdown-editor/parser/math-parser.ts
- source/common/modules/markdown-editor/plugins/code-background.ts
- source/common/modules/markdown-editor/plugins/default-context-menu.ts
- source/common/modules/markdown-editor/plugins/highlight-whitespace.ts
- source/common/modules/markdown-editor/plugins/typewriter.ts
- source/common/modules/markdown-editor/plugins/visual-indent.ts
- source/common/modules/markdown-editor/renderers/base-renderer.ts
- source/common/modules/markdown-editor/renderers/index.ts
- source/common/modules/markdown-editor/renderers/render-blockquotes.ts
- source/common/modules/markdown-editor/renderers/render-citations.ts
- source/common/modules/markdown-editor/renderers/render-emphasis.ts
- source/common/modules/markdown-editor/renderers/render-headings.ts
- source/common/modules/markdown-editor/renderers/render-hr.ts
- source/common/modules/markdown-editor/renderers/render-images.ts
- source/common/modules/markdown-editor/renderers/render-links.ts
- source/common/modules/markdown-editor/renderers/render-math.ts
- source/common/modules/markdown-editor/renderers/render-mermaid.ts
- source/common/modules/markdown-editor/renderers/render-tasks.ts
- source/common/modules/markdown-editor/tooltips/hyperlinks.ts
- source/common/modules/markdown-editor/util/node-in-selection.ts
- source/common/modules/markdown-editor/util/range-in-selection.ts
- source/common/util/fetch-link-preview.ts
- source/common/util/shorten-url-visually.ts
- test/shorten-url-visually.spec.ts

</details>



Zettlr utilizes a CodeMirror 6-based architecture to provide a hybrid "WYSIWYM" (What You See Is What You Mean) editing experience. This is achieved through a combination of **Renderers** (which replace or augment Markdown syntax with visual widgets) and **Visual Plugins** (which alter the editor's layout or behavior for better readability).

## Renderer Infrastructure

The rendering system is managed via a `Compartment` that dynamically enables or disables extensions based on the `EditorConfiguration` [source/common/modules/markdown-editor/renderers/index.ts:37-38](). The `modeSwitcher` transaction extender listens for `configUpdateEffect` to reconfigure these renderers at runtime [source/common/modules/markdown-editor/renderers/index.ts:84-109]().

### Base Renderer Types
Renderers are generally divided into two categories:
1.  **Inline Widgets**: Handled by `renderInlineWidgets`, these replace specific syntax nodes (e.g., citations, math) with inline HTML elements [source/common/modules/markdown-editor/renderers/base-renderer.ts]().
2.  **Block Widgets**: Handled by `renderBlockWidgets`, these replace entire blocks (e.g., Mermaid diagrams, code blocks) [source/common/modules/markdown-editor/renderers/base-renderer.ts]().

### Natural Language to Code Entity Mapping: Rendering Pipeline
The following diagram illustrates how Markdown text transitions from the parser into visual widgets.

Title: Markdown Rendering Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        TEXT"'# Heading' / '![Image'"]
    end

    subgraph "Code Entity Space"
        PARSER["markdownParser (Lezer)"]
        TREE["SyntaxTree"]
        COMPARTMENT["renderCompartment"]
        WIDGET_REG["renderers/index.ts"]
        
        IMAGE_W["ImageWidget"]
        CITE_W["CitationWidget"]
        MATH_W["MathWidget"]
    end

    TEXT --> PARSER
    PARSER --> TREE
    TREE --> WIDGET_REG
    COMPARTMENT --> WIDGET_REG
    WIDGET_REG -->|"node.name === 'Image'"| IMAGE_W
    WIDGET_REG -->|"node.name === 'Citation'"| CITE_W
    WIDGET_REG -->|"node.name === 'MathInline'"| MATH_W
```
**Sources:** [source/common/modules/markdown-editor/renderers/index.ts:52-78](), [source/common/modules/markdown-editor/renderers/render-images.ts:78-88](), [source/common/modules/markdown-editor/renderers/render-citations.ts:26-29]()

---

## Core Renderers

### Image Renderer
The `ImageWidget` resolves image paths relative to the current document using `resolveImageUrl` [source/common/modules/markdown-editor/renderers/render-images.ts:56-59](). It supports Pandoc-style attributes for width and height [source/common/modules/markdown-editor/renderers/render-images.ts:111-112]().
-   **Caching**: It maintains an `IMAGE_HEIGHT_CACHE` to prevent scrollbar jumping by storing the last known rendered height of images [source/common/modules/markdown-editor/renderers/render-images.ts:46]().
-   **Context Menu**: Right-clicking an image triggers `linkImageMenu` [source/common/modules/markdown-editor/renderers/render-images.ts:125]().

### Citation Renderer
The `CitationWidget` interfaces with the `Citeproc` system. It converts AST nodes into citation items using `nodeToCiteItem` [source/common/modules/markdown-editor/renderers/render-citations.ts:97]().
-   **Cross-references**: If a citation contains IDs starting with `fig:`, `tbl:`, or `sec:`, it renders as a cross-reference instead of a bibliographic citation [source/common/modules/markdown-editor/renderers/render-citations.ts:37-55]().
-   **Live Preview**: It uses `window.getCitationCallback` to fetch rendered HTML from the main process citation database [source/common/modules/markdown-editor/renderers/render-citations.ts:65-66]().

### Mermaid Diagrams
The `MermaidWidget` detects `FencedCode` blocks with the `mermaid` info string [source/common/modules/markdown-editor/renderers/render-mermaid.ts:103-122]().
-   **Rendering**: It calls `mermaid.render` asynchronously and injects the resulting SVG into the editor [source/common/modules/markdown-editor/renderers/render-mermaid.ts:76-77]().
-   **Theme Sync**: It listens for `darkMode` updates via IPC to re-initialize the Mermaid engine with the correct theme [source/common/modules/markdown-editor/renderers/render-mermaid.ts:35-41]().

### Emphasis & Links
The `renderEmphasis` and `renderLinks` plugins use `Decoration.replace({})` to hide Markdown markers (like `**`, `_`, or `[ ]`) when the cursor is not adjacent to the node [source/common/modules/markdown-editor/renderers/render-emphasis.ts:63](), [source/common/modules/markdown-editor/renderers/render-links.ts:23]().
-   **Selection Logic**: `rangeInSelection` ensures that syntax is revealed as soon as the user intends to edit the formatted text [source/common/modules/markdown-editor/util/range-in-selection.ts]().

---

## Visual Plugins

Visual plugins modify the `EditorView` without necessarily replacing Markdown nodes.

### Visual Indent
The `softwrapVisualIndent` plugin ensures that wrapped lines align with their parent's indentation (e.g., in lists or blockquotes) [source/common/modules/markdown-editor/plugins/visual-indent.ts:10-14]().
-   **Measurement**: It uses `view.requestMeasure` to calculate the exact pixel width of leading characters (like `1. ` or `> `) to apply a matching `padding-left` and negative `text-indent` to the line [source/common/modules/markdown-editor/plugins/visual-indent.ts:88-113]().

### Typewriter Mode
The `typewriter` extension centers the active line in the viewport and highlights it [source/common/modules/markdown-editor/plugins/typewriter.ts:10-13]().
-   **Centering**: It utilizes `EditorView.scrollIntoView` with `{ y: 'center' }` triggered on document changes [source/common/modules/markdown-editor/plugins/typewriter.ts:67]().
-   **Vertical Padding**: It applies a `50vh` margin to the top and bottom of the editor content to allow the first and last lines to reach the center of the screen [source/common/modules/markdown-editor/plugins/typewriter.ts:28-37]().

### Autocorrect & Magic Quotes
While technically a command set, `autocorrect.ts` functions as a visual plugin by intercepting Space and Enter keys [source/common/modules/markdown-editor/commands/autocorrect.ts:122-150]().
-   **Replacement**: It scans the text preceding the cursor and replaces defined keys with their values from the configuration [source/common/modules/markdown-editor/commands/autocorrect.ts:86-106]().
-   **Magic Quotes**: Converts standard quotes (`"` or `'`) into localized typographic quotes based on the user's language settings [source/common/modules/markdown-editor/commands/autocorrect.ts:201-205]().

### Visual Logic: Plugin Data Flow
The following diagram shows how editor state changes propagate through visual plugins.

Title: Visual Plugin Data Flow
```mermaid
graph LR
    subgraph "CodeMirror State"
        TRANS["Transaction"]
        SEL["Selection.main"]
        DOC["Text Document"]
    end

    subgraph "Visual Extensions"
        TYPEWRITER["typewriter.ts"]
        INDENT["visual-indent.ts"]
        AUTO["autocorrect.ts"]
    end

    subgraph "DOM Updates"
        SCROLL["scrollIntoView"]
        PADDING["CSS Padding/Indent"]
        REPLACE["Document Change"]
    end

    TRANS --> TYPEWRITER
    TRANS --> INDENT
    TRANS --> AUTO

    TYPEWRITER --> SCROLL
    INDENT --> PADDING
    AUTO --> REPLACE
```
**Sources:** [source/common/modules/markdown-editor/plugins/typewriter.ts:49-82](), [source/common/modules/markdown-editor/plugins/visual-indent.ts:134-137](), [source/common/modules/markdown-editor/commands/autocorrect.ts:38-50]()

---

## Tooltips & Context Menus

### Hyperlink Tooltips
The `urlHover` plugin provides rich previews for links [source/common/modules/markdown-editor/tooltips/hyperlinks.ts:144]().
-   **Data Fetching**: It invokes the IPC command `fetch-link-preview` to retrieve OpenGraph data (title, image, summary) [source/common/modules/markdown-editor/tooltips/hyperlinks.ts:90]().
-   **Path Resolution**: Local file links are converted to `safe-file://` URIs for previewing [source/common/modules/markdown-editor/tooltips/hyperlinks.ts:74]().

### Context Menu Dispatcher
The `defaultContextMenu` determines which menu to show based on the node at the click coordinates [source/common/modules/markdown-editor/plugins/default-context-menu.ts:26-29]().
-   **Node Detection**: Uses `nodeAtPos` to identify if the user clicked on a `Link`, `Image`, or `Citation` [source/common/modules/markdown-editor/plugins/default-context-menu.ts:37-44]().

**Sources:**
- [source/common/modules/markdown-editor/renderers/index.ts:1-148]()
- [source/common/modules/markdown-editor/renderers/render-images.ts:1-132]()
- [source/common/modules/markdown-editor/renderers/render-citations.ts:1-105]()
- [source/common/modules/markdown-editor/renderers/render-mermaid.ts:1-152]()
- [source/common/modules/markdown-editor/plugins/visual-indent.ts:1-144]()
- [source/common/modules/markdown-editor/plugins/typewriter.ts:1-124]()
- [source/common/modules/markdown-editor/commands/autocorrect.ts:1-205]()
- [source/common/modules/markdown-editor/tooltips/hyperlinks.ts:1-145]()
- [source/common/modules/markdown-editor/plugins/default-context-menu.ts:1-63]()

---

# Page: Autocomplete & Snippets

# Autocomplete & Snippets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/common/modules/markdown-editor/autocomplete/citations.ts
- source/common/modules/markdown-editor/autocomplete/files.ts
- source/common/modules/markdown-editor/autocomplete/headings.ts
- source/common/modules/markdown-editor/autocomplete/index.ts
- source/common/modules/markdown-editor/autocomplete/snippets.ts
- source/common/modules/markdown-editor/autocomplete/tags.ts
- source/common/modules/markdown-editor/commands/lists.ts
- source/common/modules/markdown-editor/commands/markdown.ts
- source/common/modules/markdown-editor/commands/transforms/curl-quotes.ts
- source/common/modules/markdown-editor/context-menu/transform-items.ts
- source/common/modules/markdown-editor/keymaps/default.ts
- source/common/modules/markdown-editor/parser/frontmatter-parser.ts
- source/common/modules/markdown-editor/statusbar/index.ts
- source/common/modules/markdown-editor/tooltips/citations.ts
- source/common/modules/markdown-utils/plain-link-highlighter.ts
- source/common/modules/markdown-utils/snippets-syntax-extension.ts
- source/common/vue/CodeEditor.vue
- test/transform-selected-text/curl-quotes.spec.ts

</details>



The autocomplete and snippets system in Zettlr provides a contextual, extensible interface for inserting complex data structures, Markdown syntax, and reusable text fragments. Built on the CodeMirror 6 `autocompletion` extension, the system uses a modular plugin architecture where each type of completion (citations, tags, files, etc.) is managed by a dedicated provider.

## Autocomplete Architecture

The system is orchestrated by a central `autocompleteSource` function that evaluates the current editor context on every keystroke. It determines which completion plugin should be active and manages the data flow from application state (via `StateField`) to the user interface.

### Data Flow & Orchestration

The orchestration logic is defined in `source/common/modules/markdown-editor/autocomplete/index.ts`.

1.  **Trigger Detection**: The `autocompleteSource` checks if the cursor is within "forbidden" tokens like YAML frontmatter or Math equations [source/common/modules/markdown-editor/autocomplete/index.ts:72-74]().
2.  **Plugin Selection**: It iterates through registered plugins (`codeBlocks`, `citations`, `files`, `headings`, `tags`, `snippets`) and calls their `applies()` method [source/common/modules/markdown-editor/autocomplete/index.ts:80-87]().
3.  **Query Handling**: Once a plugin is selected, it extracts the current query and filters the entries [source/common/modules/markdown-editor/autocomplete/index.ts:90-101]().
4.  **State Updates**: Data for completions (like the list of available tags or citekeys) is pushed into the editor state using `StateEffect` and persisted in `StateField` instances [source/common/modules/markdown-editor/autocomplete/index.ts:121-137]().

### Autocomplete Provider Logic

| Plugin | Trigger | Data Source | File Reference |
| :--- | :--- | :--- | :--- |
| **Citations** | `@` symbol | `citekeyUpdateField` | [source/common/modules/markdown-editor/autocomplete/citations.ts]() |
| **Tags** | `#` symbol | `tagsUpdateField` | [source/common/modules/markdown-editor/autocomplete/tags.ts]() |
| **Files/Links** | `[[` sequence | `filesUpdateField` | [source/common/modules/markdown-editor/autocomplete/files.ts]() |
| **Code Blocks** | ` ``` ` sequence | `codeBlockUpdateField` | [source/common/modules/markdown-editor/autocomplete/code-blocks.ts]() |
| **Snippets** | User-defined prefix | `snippetsUpdateField` | [source/common/modules/markdown-editor/autocomplete/snippets.ts]() |

### System Integration Diagram

This diagram shows how the CodeMirror `EditorView` interacts with specific Autocomplete Plugins and the `StateField` storage.

"Autocomplete System Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTyping["User types '@' or '#'"]
        UIList["Completion Popup List"]
    end

    subgraph "Code Entity Space"
        EditorView["EditorView (CodeMirror)"]
        ACSource["autocompleteSource (CompletionSource)"]
        
        subgraph "Plugins"
            CitationsPlugin["citations (AutocompletePlugin)"]
            TagsPlugin["tags (AutocompletePlugin)"]
            FilesPlugin["files (AutocompletePlugin)"]
        end

        subgraph "State Management"
            CiteField["citekeyUpdateField (StateField)"]
            TagField["tagsUpdateField (StateField)"]
            ConfigField["configField (StateField)"]
        end
    end

    UserTyping --> EditorView
    EditorView --> ACSource
    ACSource --> CitationsPlugin
    ACSource --> TagsPlugin
    
    CitationsPlugin -- "applies()" --> ACSource
    CitationsPlugin -- "reads" --> CiteField
    CitationsPlugin -- "reads" --> ConfigField
    
    TagsPlugin -- "reads" --> TagField
    
    ACSource -- "returns CompletionResult" --> UIList
```
Sources: [source/common/modules/markdown-editor/autocomplete/index.ts:66-105](), [source/common/modules/markdown-editor/autocomplete/citations.ts:127-154](), [source/common/modules/markdown-editor/autocomplete/tags.ts:60-83]()

## Specific Autocomplete Implementations

### Citations
The citation autocomplete provides a list of citekeys from the loaded bibliography databases. It includes a usage-based sorting mechanism where frequently cited keys appear at the top of the list [source/common/modules/markdown-editor/autocomplete/citations.ts:56-85](). 
The `apply` function dynamically adjusts the insertion based on the configured `citeStyle` (e.g., adding `[@key]` for regular or `key []` for in-text suffixes) [source/common/modules/markdown-editor/autocomplete/citations.ts:93-125]().

### Zettelkasten Links (Files)
Triggers on `[[` and supports complex insertion logic. It can insert the filename, a unique ID, or a combination of both (e.g., `[[ID|Title]]`) based on the `zknLinkFormat` configuration [source/common/modules/markdown-editor/autocomplete/files.ts:52-92]().

## Snippets Engine

Zettlr implements a custom snippet engine that supports tabstops and variables, maintaining compatibility with legacy snippet formats while leveraging CodeMirror 6's `Decoration` system.

### Snippet Syntax & Parsing
Snippets are parsed into text and a set of `EditorSelection` ranges representing tabstops. The `template2snippet` function handles the conversion of template strings into executable snippets [source/common/modules/markdown-editor/autocomplete/snippets.ts:91-101]().

### Tabstop Management
The engine tracks active tabstops using a `SnippetStateField`.
- **Visual Feedback**: Tabstops are highlighted using `Decoration.mark` with the `.tabstop` class [source/common/modules/markdown-editor/autocomplete/snippets.ts:62]().
- **Navigation**: The `nextSnippet` command (bound to `Tab`) moves the cursor to the next available tabstop [source/common/modules/markdown-editor/keymaps/default.ts:109]().
- **Dynamic Updates**: As the user types within a tabstop, the `StateField` update logic maps the positions of remaining tabstops to keep them in sync with document changes [source/common/modules/markdown-editor/autocomplete/snippets.ts:187-208]().

### Snippet Execution Flow

"Snippet Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        SnippetSelection["User selects snippet 'date'"]
        TabPress["User presses Tab"]
    end

    subgraph "Code Entity Space"
        ApplySnippet["applySnippet (Function)"]
        T2S["template2snippet (Utility)"]
        SnippetTabsEffect["snippetTabsEffect (StateEffect)"]
        SnippetField["snippetsUpdateField (StateField)"]
        NextSnippetCmd["nextSnippet (Command)"]
        
        subgraph "Visuals"
            SnippetWidget["SnippetWidget (WidgetType)"]
            TabstopDeco["tabstopDeco (Decoration)"]
        end
    end

    SnippetSelection --> ApplySnippet
    ApplySnippet --> T2S
    T2S -- "returns [text, ranges]" --> ApplySnippet
    ApplySnippet -- "dispatch effect" --> SnippetTabsEffect
    SnippetTabsEffect --> SnippetField
    SnippetField -- "provides" --> TabstopDeco
    TabPress --> NextSnippetCmd
    NextSnippetCmd -- "shifts range" --> SnippetField
```
Sources: [source/common/modules/markdown-editor/autocomplete/snippets.ts:88-103](), [source/common/modules/markdown-editor/autocomplete/snippets.ts:139-180](), [source/common/modules/markdown-editor/keymaps/default.ts:109]()

## Configuration & Keymaps

Autocomplete behavior is tightly integrated with the editor's keymap and configuration state.

### Key Bindings
The `defaultKeymap` overloads keys based on the current editor state:
- **Tab**: Priority is given to `acceptCompletion`, then `nextSnippet` (for active snippets), then table navigation, then list indentation [source/common/modules/markdown-editor/keymaps/default.ts:108-112]().
- **Enter**: Handles completion acceptance or `handleAutocorrectEnter` [source/common/modules/markdown-editor/keymaps/default.ts:115]().
- **Escape**: Closes completion or aborts an active snippet session [source/common/modules/markdown-editor/keymaps/default.ts:128-129]().

### Configuration Field
Many autocomplete plugins read from the `configField`, a `StateField` that mirrors the global application configuration into the CodeMirror state. This allows plugins to access settings like `zknLinkFormat` or `citeStyle` without direct IPC calls during the high-frequency completion cycle [source/common/modules/markdown-editor/autocomplete/files.ts:54](), [source/common/modules/markdown-editor/autocomplete/citations.ts:94]().

## CodeEditor Component
For smaller UI elements (e.g., snippet editors in the Assets Manager), Zettlr uses a lightweight `CodeEditor.vue` component. It initializes a stripped-down CodeMirror instance with specific extensions like `snippetSyntaxExtension` for highlighting snippet-specific syntax [source/common/vue/CodeEditor.vue:121-134]().

Sources:
- [source/common/modules/markdown-editor/autocomplete/index.ts]()
- [source/common/modules/markdown-editor/autocomplete/citations.ts]()
- [source/common/modules/markdown-editor/autocomplete/tags.ts]()
- [source/common/modules/markdown-editor/autocomplete/files.ts]()
- [source/common/modules/markdown-editor/autocomplete/snippets.ts]()
- [source/common/modules/markdown-editor/keymaps/default.ts]()
- [source/common/vue/CodeEditor.vue]()

---

# Page: Linters & Spellcheck

# Linters & Spellcheck

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/service-providers/appearance/index.ts
- source/app/service-providers/citeproc/index.ts
- source/app/service-providers/commands/language-tool.ts
- source/app/service-providers/dictionary/index.ts
- source/app/service-providers/fsal/util/file-parser.ts
- source/app/service-providers/links/index.ts
- source/app/service-providers/menu/index.ts
- source/app/service-providers/tags/index.ts
- source/common/modules/markdown-editor/linters/language-tool.ts
- source/common/modules/markdown-editor/linters/md-lint.ts
- source/common/modules/markdown-editor/linters/spellcheck.ts
- source/common/modules/markdown-editor/plugins/md-paste-drop-handlers.ts
- source/common/modules/markdown-editor/plugins/readability.ts
- source/common/modules/markdown-editor/plugins/statistics-fields.ts
- source/common/modules/markdown-editor/plugins/vim-mode.ts
- source/common/modules/markdown-editor/util/copy-paste-cut.ts
- source/common/modules/markdown-utils/index.ts
- source/common/util/html-to-md.ts
- source/win-main/EditorBranch.vue
- source/win-main/EditorPane.vue

</details>



Zettlr provides a comprehensive linting and language-processing infrastructure designed to assist with Markdown style, YAML frontmatter validity, spelling, and advanced grammar/style checking. This system is primarily integrated into the CodeMirror 6-based editor but relies on several main-process service providers for heavy lifting, such as dictionary management and API orchestration.

## Markdown & YAML Linting

Markdown linting is implemented as a CodeMirror extension that utilizes the `remark` ecosystem to analyze document structure and style.

### Markdown Lint (remark-lint)
The Markdown linter (`mdLint`) runs asynchronously within the editor view. It uses a collection of `remark-lint` plugins to enforce consistency in formatting, such as blockquote indentation, list markers, and heading styles [source/common/modules/markdown-editor/linters/md-lint.ts:79-144](). It retrieves user preferences for emphasis and strong markers from the `configField` to ensure the linter respects application-wide formatting settings [source/common/modules/markdown-editor/linters/md-lint.ts:84-92]().

### YAML Frontmatter Linting
While `remark-lint` handles the Markdown body, frontmatter is handled by `remark-frontmatter`. It supports both Pandoc-style (closing with `...`) and Jekyll-style (closing with `---`) fences [source/common/modules/markdown-editor/linters/md-lint.ts:95-100]().

**Markdown Lint Data Flow**
"Markdown Lint Data Flow"
```mermaid
graph TD
    subgraph "Renderer Process (CodeMirror)"
        Editor["EditorView"] -- "state.doc.toString()" --> Linter["mdLint (linter extension)"]
        Config["configField"] -- "markers/settings" --> Linter
        Linter -- "remark().use(plugins)" --> Remark["Remark Engine"]
        Remark -- "vfile.messages" --> Linter
        Linter -- "Diagnostic[]" --> UI["CodeMirror Lint Tooltip"]
    end
```
Sources: [source/common/modules/markdown-editor/linters/md-lint.ts:79-144]()

## Spellcheck Integration

Spellchecking in Zettlr is handled by the `DictionaryProvider` in the main process, which wraps the `Nodehun` library (a native Hunspell binding).

### DictionaryProvider
The `DictionaryProvider` manages multiple Hunspell dictionaries and a custom user dictionary [source/app/service-providers/dictionary/index.ts:40-61]().
- **Hunspell Synchronization**: It loads `.aff` and `.dic` files based on the BCP 47 language codes configured in the settings [source/app/service-providers/dictionary/index.ts:188-200]().
- **User Dictionary**: Persisted in `userData/user.dic`. It allows users to add custom words that should not be flagged as misspellings [source/app/service-providers/dictionary/index.ts:59-61]().
- **Autocorrect Cache**: To prevent "Magic Quotes" or other autocorrect replacements from being flagged, the provider caches these values and treats them as correct [source/app/service-providers/dictionary/index.ts:152-156]().

### Spellcheck Linter
The editor-side linter (`spellchecker`) communicates with the main process via the `dictionary-provider` IPC channel [source/app/service-providers/dictionary/index.ts:75-95](). It checks terms in batches and returns suggestions for misspelled words.

**Spellcheck Architecture**
"Spellcheck Code-to-System Mapping"
```mermaid
graph LR
    subgraph "Renderer: markdown-editor/linters"
        SC["spellchecker (Linter)"]
    end

    subgraph "Main: DictionaryProvider"
        DP["DictionaryProvider"]
        NH["Nodehun (Native Module)"]
        UD["user.dic (File)"]
    end

    SC -- "ipc.handle('dictionary-provider', 'check')" --> DP
    DP -- "check(word)" --> NH
    DP -- "load/save" --> UD
    NH -- "lookup" --> Dicts["Hunspell .dic/.aff files"]
```
Sources: [source/app/service-providers/dictionary/index.ts:22-33](), [source/app/service-providers/dictionary/index.ts:75-95](), [source/common/modules/markdown-editor/linters/spellcheck.ts:1-50]()

## LanguageTool Integration

Zettlr integrates with LanguageTool (LT) to provide advanced grammar and style checking. This integration involves a local state field in CodeMirror and a command-based orchestration in the main process.

### LanguageTool Linter (Renderer)
The `ltLinter` performs the following steps:
1. **AST Extraction**: It converts the document to an AST and extracts `TextNodes` to ensure diagnostics are only applied to actual text, avoiding math or code blocks [source/common/modules/markdown-editor/linters/language-tool.ts:182-184]().
2. **IPC Request**: It invokes the `run-language-tool` command via the `application` IPC channel [source/common/modules/markdown-editor/linters/language-tool.ts:186-193]().
3. **State Management**: It maintains a `languageToolState` field to track if the linter is running, the detected language, and any disabled rules [source/common/modules/markdown-editor/linters/language-tool.ts:101-139]().

### LanguageTool Command (Main)
The `LanguageTool` command (`zettlr-command`) handles the network communication:
- **API Communication**: It uses the `ky` library to POST text to the configured LanguageTool server (local or remote) [source/app/service-providers/commands/language-tool.ts:16-17]().
- **Annotation**: It sends data in an `AnnotationData` format, allowing LT to understand the document structure without being confused by Markdown syntax [source/app/service-providers/commands/language-tool.ts:23-31]().
- **Rule Management**: It provides functionality to ignore specific rules, which are then persisted in the configuration [source/app/service-providers/commands/language-tool.ts:218-235]().

**LanguageTool Implementation**
"LanguageTool System Bridge"
```mermaid
sequenceDiagram
    participant E as EditorView
    participant L as ltLinter
    participant I as IPC Bridge
    participant C as LanguageTool Command (Main)
    participant S as LT Server (Remote/Local)

    E->>L: Document Change
    L->>L: markdownToAST()
    L->>I: invoke('run-language-tool', payload)
    I->>C: run('run-language-tool', arg)
    C->>S: POST /v2/check (AnnotationData)
    S-->>C: LanguageToolAPIResponse
    C-->>I: [APIResponse, supportedLanguages]
    I-->>L: LanguageToolLinterResponse
    L->>E: dispatch(updateLTState)
    L-->>E: Diagnostic[]
```
Sources: [source/common/modules/markdown-editor/linters/language-tool.ts:173-212](), [source/app/service-providers/commands/language-tool.ts:216-235]()

## Key Functions & Classes

| Entity | Location | Role |
| :--- | :--- | :--- |
| `DictionaryProvider` | `source/app/service-providers/dictionary/index.ts` | Main process service managing Hunspell and user dictionaries. |
| `LanguageTool` | `source/app/service-providers/commands/language-tool.ts` | Orchestrates API requests to LanguageTool servers. |
| `mdLint` | `source/common/modules/markdown-editor/linters/md-lint.ts` | CodeMirror linter extension for Markdown style. |
| `ltLinter` | `source/common/modules/markdown-editor/linters/language-tool.ts` | CodeMirror linter extension for grammar/style. |
| `placeToOffset` | `source/common/modules/markdown-editor/linters/md-lint.ts` | Converts Remark `Point/Position` to CodeMirror document offsets. |
| `synchronizeHunspellDictionaries` | `source/app/service-providers/dictionary/index.ts` | Efficiently reloads Hunspell files when settings change. |

Sources: [source/app/service-providers/dictionary/index.ts:40](), [source/app/service-providers/commands/language-tool.ts:216](), [source/common/modules/markdown-editor/linters/md-lint.ts:79](), [source/common/modules/markdown-editor/linters/language-tool.ts:173](), [source/common/modules/markdown-editor/linters/md-lint.ts:58](), [source/app/service-providers/dictionary/index.ts:188]()

---

# Page: Table Editor

# Table Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/test-gui/test-files/Table Editor/Real World Examples.md](scripts/test-gui/test-files/Table Editor/Real World Examples.md)
- [scripts/test-gui/test-files/Table Editor/Table Stresstest.md](scripts/test-gui/test-files/Table Editor/Table Stresstest.md)
- [scripts/test-gui/test-files/Table Editor/Tables.md](scripts/test-gui/test-files/Table Editor/Tables.md)
- source/common/modules/markdown-editor/keymaps/table-editor.ts
- source/common/modules/markdown-editor/table-editor/commands/columns.ts
- source/common/modules/markdown-editor/table-editor/commands/rows.ts
- source/common/modules/markdown-editor/table-editor/commands/tables.ts
- source/common/modules/markdown-editor/table-editor/index.ts
- source/common/modules/markdown-editor/table-editor/util/data-exchange.ts
- source/common/modules/markdown-editor/table-editor/widget-dom.ts
- source/common/modules/markdown-editor/table-editor/widget.ts
- source/common/modules/markdown-utils/markdown-ast/generic-text-node.ts
- source/common/modules/markdown-utils/markdown-ast/get-whitespace-before-node.ts
- source/common/modules/markdown-utils/markdown-ast/parse-table-node.ts
- source/common/util/build-pipe-markdown-table.ts
- test/build-pipe-table.spec.ts
- test/markdown-to-ast.spec.ts

</details>



The Table Editor in Zettlr is a sophisticated subsystem designed to provide a rich, interactive editing experience for Markdown tables within a CodeMirror 6 environment. It abstracts the complexity of raw pipe and grid table syntax into a visual widget-based interface while maintaining full synchronization with the underlying Markdown document.

## Architecture & Subview System

The Table Editor operates by replacing Markdown table syntax with a visual `TableWidget`. Instead of editing the raw text directly, the editor spawns nested CodeMirror instances (subviews) for each individual table cell.

### Data Flow and Synchronization
Transactions are synchronized between the main editor and the cell subviews using a specialized annotation system to prevent infinite loops.

*   **Main View to Subview**: Transactions occurring in the main document (e.g., global search and replace) are propagated to the relevant cell subviews.
*   **Subview to Main View**: Edits made within a cell are dispatched back to the main view, updating the specific range in the source document.

| Entity | Responsibility |
| :--- | :--- |
| `TableWidget` | Manages the visual lifecycle of the table and measures height for CodeMirror's layout engine. |
| `subviewUpdatePlugin` | A ViewPlugin that tracks document changes and updates active subviews. |
| `dispatchFromSubview` | Utility to route subview transactions back to the primary `EditorView`. |
| `maybeDispatchToSubview` | Utility to route main view transactions into a cell's nested editor. |

**Code Entity Bridge: Synchronization Logic**
```mermaid
graph TD
    subgraph "Main Editor Space"
        MV["EditorView (Main)"]
        SF["StateField (Table Decorations)"]
    end

    subgraph "Subview Space"
        SV["EditorView (Cell Subview)"]
        CM["Cell Content"]
    end

    MV -- "maybeDispatchToSubview" --> SV
    SV -- "dispatchFromSubview" --> MV
    SF -- "TableWidget.toDOM" --> SV
    
    style MV stroke-width:2px
    style SV stroke-width:2px
```

**Sources:** 
- `source/common/modules/markdown-editor/table-editor/widget.ts` [71-117]()
- `source/common/modules/markdown-editor/table-editor/util/data-exchange.ts` [27-67]()
- `source/common/modules/markdown-editor/table-editor/index.ts` [65-75]()

---

## Table Parsing & AST Generation

Zettlr utilizes a custom parser to transform Lezer syntax nodes into a structured `Table` AST. This supports both GitHub Flavored Markdown (Pipe) tables and Pandoc-style Grid tables.

### Parsing Logic
The `parseTableNode` function performs the following steps:
1.  **Identification**: Determines if the table is `pipe` or `grid` based on the delimiter structure [source/common/modules/markdown-utils/markdown-ast/parse-table-node.ts:86-86]().
2.  **Alignment Detection**: Scans the `TableDelimiter` row for colons (`:---`, `:---:`, `---:`) to determine column alignment [source/common/modules/markdown-utils/markdown-ast/parse-table-node.ts:111-122]().
3.  **Row/Cell Extraction**: Iterates through `TableHeader` and `TableRow` nodes, handling edge cases like missing leading/trailing pipes and empty cells [source/common/modules/markdown-utils/markdown-ast/parse-table-node.ts:129-158]().

### Parser Entities
```mermaid
classDiagram
    class Table {
        +tableType: "pipe" | "grid"
        +alignment: Array
        +rows: TableRow[]
    }
    class TableRow {
        +cells: TableCell[]
        +isHeaderOrFooter: boolean
    }
    class TableCell {
        +textContent: string
        +padding: Range
    }
    Table *-- TableRow
    TableRow *-- TableCell
```

**Sources:**
- `source/common/modules/markdown-utils/markdown-ast/parse-table-node.ts` [44-125]()
- `test/markdown-to-ast.spec.ts` [19-66]()

---

## Keyboard-Oriented Manipulation

The Table Editor implements a comprehensive keymap to allow structural changes without leaving the keyboard. These commands are mapped in `tableEditorKeymap`.

### Column Commands
- **Navigation**: `Tab` and `Shift-Tab` move focus between cells via `moveNextCell` and `movePrevCell` [source/common/modules/markdown-editor/table-editor/commands/columns.ts:29-124]().
- **Structure**: `Alt-ArrowRight` and `Alt-ArrowLeft` swap columns. Adding `Shift` inserts new columns [source/common/modules/markdown-editor/keymaps/table-editor.ts:101-102]().

### Row Commands
- **Navigation**: `Enter` and `Shift-Enter` move focus between rows via `moveNextRow` and `movePrevRow` [source/common/modules/markdown-editor/keymaps/table-editor.ts:57-62]().
- **Structure**: `Alt-ArrowUp` and `Alt-ArrowDown` swap rows. Adding `Shift` inserts new rows [source/common/modules/markdown-editor/keymaps/table-editor.ts:99-100]().

### Alignment and Formatting
Alignment is managed via `setAlignment`, which modifies the delimiter line in the source Markdown to reflect `left`, `right`, or `center` positioning [source/common/modules/markdown-editor/table-editor/commands/tables.ts:31-77]().

**Sources:**
- `source/common/modules/markdown-editor/keymaps/table-editor.ts` [46-108]()
- `source/common/modules/markdown-editor/table-editor/commands/columns.ts` [1-177]()
- `source/common/modules/markdown-editor/table-editor/commands/rows.ts` [1-158]()

---

## Visual Interface & Context Menu

The `TableWidget` generates a DOM structure that includes interactive handles for mouse users.

### UI Components
- **Grab Handles**: Positioned on the top and left of cells for moving columns/rows [source/common/modules/markdown-editor/table-editor/widget-dom.ts:52-54]().
- **Add Buttons**: `plusIcon` buttons appear on the edges to trigger `addColBefore/After` and `addRowBefore/After` [source/common/modules/markdown-editor/table-editor/widget-dom.ts:56-111]().
- **Context Menu**: Triggered via `displayTableContextMenu`, providing quick access to `clearTable`, `deleteTable`, and alignment options [source/common/modules/markdown-editor/table-editor/widget.ts:27-27]().

### Performance Optimization
Because tables can be large, the editor uses a `TABLE_HEIGHT_CACHE` (LRU cache) to store estimated heights. This prevents "scroll jumping" by providing CodeMirror with accurate layout dimensions before the widget is fully rendered [source/common/modules/markdown-editor/table-editor/widget.ts:41-68]().

**Sources:**
- `source/common/modules/markdown-editor/table-editor/widget-dom.ts` [21-111]()
- `source/common/modules/markdown-editor/table-editor/widget.ts` [101-115]()
- `source/common/modules/markdown-editor/table-editor/index.ts` [77-173]()

---

# Page: Editor Commands, Keymaps & Statusbar

# Editor Commands, Keymaps & Statusbar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/common/modules/markdown-editor/autocomplete/snippets.ts
- source/common/modules/markdown-editor/commands/footnotes.ts
- source/common/modules/markdown-editor/commands/lists.ts
- source/common/modules/markdown-editor/commands/markdown.ts
- source/common/modules/markdown-editor/commands/transforms/curl-quotes.ts
- source/common/modules/markdown-editor/context-menu/transform-items.ts
- source/common/modules/markdown-editor/keymaps/default.ts
- source/common/modules/markdown-editor/renderers/readability.ts
- source/common/modules/markdown-editor/statusbar/diagnostics.ts
- source/common/modules/markdown-editor/statusbar/index.ts
- source/common/modules/markdown-editor/statusbar/info-fields.ts
- source/common/modules/markdown-editor/tooltips/citations.ts
- source/common/modules/markdown-editor/tooltips/formatting-toolbar.ts
- source/common/modules/markdown-utils/plain-link-highlighter.ts
- source/common/modules/markdown-utils/snippets-syntax-extension.ts
- source/common/vue/CodeEditor.vue
- test/transform-selected-text/curl-quotes.spec.ts

</details>



This page documents the interactive layer of the Zettlr editor, built on CodeMirror 6. It covers the implementation of formatting commands, the management of keybindings (including specialized modes like the Table Editor), the logic behind autocorrect and text transformations, and the extensible statusbar system.

## Editor Commands

Editor commands are functions that take an `EditorView` and perform document transactions. They are primarily located in `source/common/modules/markdown-editor/commands/`.

### Markdown Formatting
Standard Markdown formatting (bold, italic, links) is handled via helper functions that wrap selections in syntax markers or insert snippets based on clipboard content.
*   **Links & Images**: `insertLinkOrImage` checks the clipboard for URLs using `urlRE`. If a URL is found, it automatically populates the link destination [source/common/modules/markdown-editor/commands/markdown.ts:46-76]().
*   **Pandoc Divs**: `insertPandocDiv` manages the insertion of fenced containers (`:::`) while ensuring proper newline separation from surrounding blocks [source/common/modules/markdown-editor/commands/markdown.ts:84-132]().

### List Manipulation
List commands provide "smart" behavior for bulleted and ordered lists.
*   **Sanitization**: `correctListMarkers` iterates through the AST of affected lists to ensure ordered lists maintain sequential numbering and bullet lists use consistent symbols within the same level [source/common/modules/markdown-editor/commands/lists.ts:172-191]().
*   **Indentation**: `maybeIndentList` and `maybeUnindentList` handle the `Tab` and `Shift-Tab` logic, triggering a re-scan of list markers after the indentation change [source/common/modules/markdown-editor/commands/lists.ts:203-240]().

### Footnotes
Footnote management involves coordinated updates to two different parts of the document: the inline reference and the definition block at the bottom.
*   **Renumbering**: When a new footnote is added via `addNewFootnote`, the system identifies existing footnotes, calculates the next available integer, and renumbers all subsequent footnotes to maintain order [source/common/modules/markdown-editor/commands/footnotes.ts:33-156]().
*   **Deletion Safety**: `selectFootnoteBeforeDelete` intercepts the backspace key. If the cursor is adjacent to a footnote, it selects the entire node first, requiring a second press to delete, which prevents accidental removals [source/common/modules/markdown-editor/commands/footnotes.ts:169-182]().

### Text Transforms
Text transformations are accessible via the editor's context menu and allow for bulk modification of selected text.
*   **Quotes**: Includes straightening quotes, converting to "Magic Quotes" (curled), and swapping between single and double quotes [source/common/modules/markdown-editor/context-menu/transform-items.ts:70-98]().
*   **Clean-up**: Commands like `zapGremlins` (removing invisible control characters) and `stripDuplicateSpaces` [source/common/modules/markdown-editor/context-menu/transform-items.ts:40-49]().
*   **Case Conversion**: `toSentenceCase` and `toTitleCase` use the application's language setting to apply locale-aware casing [source/common/modules/markdown-editor/context-menu/transform-items.ts:116-124]().

### Sources:
* [source/common/modules/markdown-editor/commands/markdown.ts]()
* [source/common/modules/markdown-editor/commands/lists.ts]()
* [source/common/modules/markdown-editor/commands/footnotes.ts]()
* [source/common/modules/markdown-editor/context-menu/transform-items.ts]()

---

## Keymaps

Zettlr uses a layered keymap approach where specialized commands (Table Editor, Autocomplete) take precedence over standard Markdown and history commands.

### Default Keymap Implementation
The `defaultKeymap` function returns an array of CodeMirror `keymap` extensions. Key bindings are ordered by priority [source/common/modules/markdown-editor/keymaps/default.ts:79-170]():

| Category | Key(s) | Function |
| :--- | :--- | :--- |
| **Completion** | `Enter`, `Tab` | `acceptCompletion` |
| **Snippets** | `Tab`, `Esc` | `nextSnippet`, `abortSnippet` |
| **Table Editor** | `Tab`, `Enter` | `moveNextCell`, `moveNextRow` |
| **Lists** | `Tab`, `Shift-Tab` | `maybeIndentList`, `maybeUnindentList` |
| **Formatting** | `Mod-b`, `Mod-i` | `applyBold`, `applyItalic` |
| **Autocorrect** | `Space`, `Enter` | `handleAutocorrectSpace`, `handleAutocorrectEnter` |

### Table Editor Keymap
When the cursor is inside a table, the Table Editor commands (defined in `source/common/modules/markdown-editor/table-editor/commands/`) take over the `Tab` and `Enter` keys to allow rapid navigation between cells and rows [source/common/modules/markdown-editor/keymaps/default.ts:110-116]().

### Sources:
* [source/common/modules/markdown-editor/keymaps/default.ts]()

---

## Autocorrect & Snippets

### Magic Quotes & Autocorrect
The autocorrect system hooks into `Space`, `Enter`, and quote keys (`"` and `'`).
*   **Quote Handling**: `handleQuote` intercepts quote characters and replaces them with the configured "Magic Quotes" (primary or secondary) based on the `autocorrect` configuration [source/common/modules/markdown-editor/keymaps/default.ts:137-138]().
*   **Space/Enter Trigger**: These keys trigger `handleAutocorrectSpace` and `handleAutocorrectEnter`, which check the preceding text for replacement patterns (e.g., `(c)` to `©`) [source/common/modules/markdown-editor/keymaps/default.ts:115-130]().

### Snippets Engine
Zettlr implements a Textmate-compatible snippet engine.
*   **Syntax**: Snippets support placeholders like `${1:default}` and variables like `$CURRENT_YEAR`.
*   **Highlighting**: The `snippetSyntaxExtension` uses a `MatchDecorator` to highlight variables and tabstops in the snippet editor [source/common/modules/markdown-utils/snippets-syntax-extension.ts:69-116]().
*   **Execution**: When a snippet is applied via `applySnippet`, the `template2snippet` utility parses the template, handles variable replacement, and sets up `activeSelections` in the `snippetsUpdateField` for tabbing through placeholders [source/common/modules/markdown-editor/autocomplete/snippets.ts:90-103]().

### Data Flow: Snippet Insertion
```mermaid
graph TD
    A["User triggers applySnippet"] --> B["template2snippet(template)"]
    B --> C["Resolve Variables (e.g. $UUID)"]
    C --> D["Calculate Tabstop Ranges"]
    D --> E["Dispatch Transaction"]
    E --> F["Set selection to first Tabstop"]
    E --> G["Store remaining Tabstops in snippetTabsEffect"]
    H["User presses Tab"] --> I["nextSnippet() command"]
    I --> J["Shift activeSelections in StateField"]
    J --> K["Update Selection to next range"]
```

### Sources:
* [source/common/modules/markdown-editor/autocomplete/snippets.ts]()
* [source/common/modules/markdown-utils/snippets-syntax-extension.ts]()
* [source/common/modules/markdown-editor/commands/autocorrect.ts]()

---

## Statusbar

The statusbar is a CodeMirror `Panel` that aggregates multiple "status items". It is rendered at the bottom of the editor [source/common/modules/markdown-editor/statusbar/index.ts:66-115]().

### Statusbar Architecture
The statusbar is defined as a `StateField<boolean>` that reacts to `showStatusbarEffect` or configuration changes [source/common/modules/markdown-editor/statusbar/index.ts:117-134]().

### Info Fields & Diagnostics
The statusbar items are generated by a sequence of functions that inspect the `EditorState`:
1.  **Project Info**: `statusbarProjectInfo` shows current workspace/project context.
2.  **Magic Quotes**: `magicQuotesStatus` indicates if autocorrect is active.
3.  **Statistics**: `wordcountStatus` and `charcountStatus` retrieve data from the `countField` plugin [source/common/modules/markdown-editor/statusbar/info-fields.ts:47-75]().
4.  **Editor Info**: `cursorStatus` (Line:Col) and `inputModeStatus` (Vim/Emacs/Default) [source/common/modules/markdown-editor/statusbar/info-fields.ts:31-96]().
5.  **Linguistic Tools**: `languageToolStatus` and `diagnosticsStatus` (showing the number of linting errors/warnings) [source/common/modules/markdown-editor/statusbar/index.ts:84-85]().

### System Entity Mapping
```mermaid
graph LR
    subgraph "Renderer State"
        A["EditorState"] -- "state.field(countField)" --> B["Statistics Plugin"]
        A -- "state.field(configField)" --> C["Configuration"]
    end

    subgraph "Statusbar Items (Code Entity Space)"
        D["cursorStatus"]
        E["wordcountStatus"]
        F["languageToolStatus"]
        G["diagnosticsStatus"]
    end

    B --> E
    C --> D
    A --> G
    
    subgraph "UI (Natural Language Space)"
        H["'10:5 (1,234)'"]
        I["'450 words'"]
        J["'3 Issues'"]
    end

    D --> H
    E --> I
    G --> J
```

### Sources:
* [source/common/modules/markdown-editor/statusbar/index.ts]()
* [source/common/modules/markdown-editor/statusbar/info-fields.ts]()
* [source/common/modules/markdown-editor/statusbar/diagnostics.ts]()

---

## Tooltips & Formatting Toolbar

### Formatting Toolbar
The `formattingToolbar` is a `StateField` that displays a floating tooltip when text is selected [source/common/modules/markdown-editor/tooltips/formatting-toolbar.ts:135-145](). It contains buttons for bold, italic, links, etc., which trigger the corresponding commands on `onmousedown` to prevent losing editor focus [source/common/modules/markdown-editor/tooltips/formatting-toolbar.ts:93-128]().

### Citation Tooltips
The `citationTooltips` extension provides a preview of bibliography entries when hovering over a citation [source/common/modules/markdown-editor/tooltips/citations.ts:109]().
1.  It resolves the node at the hover position using `syntaxTree`.
2.  It extracts citekeys using `nodeToCiteItem`.
3.  It invokes the `citeproc-provider` via IPC to fetch the pre-rendered HTML bibliography [source/common/modules/markdown-editor/tooltips/citations.ts:71-76]().
4.  The result is sanitized and rendered into the tooltip DOM [source/common/modules/markdown-editor/tooltips/citations.ts:80-97]().

### Sources:
* [source/common/modules/markdown-editor/tooltips/formatting-toolbar.ts]()
* [source/common/modules/markdown-editor/tooltips/citations.ts]()
* [source/common/vue/CodeEditor.vue]()

---

# Page: Main Window UI

# Main Window UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/service-providers/config/get-config-template.ts
- source/common/modules/markdown-editor/context-menu/citation-menu.ts
- source/common/modules/markdown-editor/context-menu/default-menu.ts
- source/common/modules/markdown-editor/context-menu/equation-menu.ts
- source/common/modules/markdown-editor/context-menu/link-image-menu.ts
- source/common/modules/markdown-editor/editor-extension-sets.ts
- source/common/modules/markdown-editor/index.ts
- source/common/modules/markdown-editor/renderers/render-pandoc-div-span.ts
- source/common/modules/markdown-editor/table-editor/context-menu.ts
- source/common/modules/markdown-editor/util/configuration.ts
- source/win-main/App.vue
- source/win-main/DocumentTabs.vue
- source/win-main/GlobalSearch.vue
- source/win-main/MainEditor.vue
- source/win-main/file-manager/util/dir-item-context.ts
- source/win-main/file-manager/util/file-item-context.ts
- source/win-main/index.ts
- source/win-main/tabs-context.ts

</details>



The Zettlr Main Window is the primary interface for user interaction, orchestrated by a Vue-based renderer process. It manages a complex layout comprising the file manager, a multi-pane editor system, a functional sidebar, and various utility popovers.

## Orchestration and Layout

The entry point for the main window is `source/win-main/index.ts` [source/win-main/index.ts:1-70](), which initializes Pinia state management and mounts the `App.vue` root component [source/win-main/index.ts:30-41](). 

`App.vue` defines the high-level visual structure using the `WindowChrome` component and a nested `SplitView` architecture [source/win-main/App.vue:1-76]().

### UI Component Hierarchy

The following diagram maps the logical UI areas to their corresponding Vue components and Pinia stores:

Title: Main Window Component Architecture
```mermaid
graph TD
    subgraph "Renderer: Main Window"
        App["App.vue (Orchestrator)"]
        Chrome["WindowChrome.vue"]
        SV1["SplitView (Horizontal)"]
        SV2["SplitView (Horizontal)"]
        
        FM["FileManager.vue"]
        GS["GlobalSearch.vue"]
        EP["EditorPane.vue"]
        EB["EditorBranch.vue"]
        MS["MainSidebar.vue"]
        
        App --> Chrome
        Chrome --> SV1
        SV1 --> FM
        SV1 --> GS
        SV1 --> SV2
        SV2 --> EP
        SV2 --> EB
        SV2 --> MS
    end

    subgraph "State Management (Pinia)"
        WS["useWorkspaceStore"]
        DTS["useDocumentTreeStore"]
        WSS["useWindowStateStore"]
        CS["useConfigStore"]
    end

    App -.-> WS
    App -.-> DTS
    EP -.-> DTS
    FM -.-> DTS
```
Sources: [source/win-main/App.vue:1-76](), [source/win-main/index.ts:30-41](), [source/win-main/EditorPane.vue:1-100]() (inferred), [source/win-main/file-manager/FileManager.vue:1-100]() (inferred).

## Core UI Areas

### File Manager & Global Search
The left-most pane toggleably hosts either the `FileManager` or `GlobalSearch`. 
- **FileManager**: Handles workspace navigation and file tree interactions. For details, see [File Manager](#5.1).
- **GlobalSearch**: Provides full-text search across all loaded workspaces [source/win-main/GlobalSearch.vue:1-142](). It uses `useWindowStateStore` to persist search results [source/win-main/GlobalSearch.vue:47]().

### Editor System
The center of the application is the Editor System, which supports splitting the view into multiple panes (leaves) and branches.
- **EditorPane**: Represents a single editor instance [source/win-main/App.vue:49-56]().
- **DocumentTabs**: Manages the open files within a specific editor pane, supporting drag-and-drop tab reordering and pinning [source/win-main/DocumentTabs.vue:1-74]().
- **MainEditor**: A wrapper around the `MarkdownEditor` class, which initializes the CodeMirror 6 instance [source/win-main/MainEditor.vue:1-36]().

### Sidebar & Popovers
The right-most pane contains the `MainSidebar`, which hosts tabs for the Table of Contents, References, and Related Files [source/win-main/App.vue:68-72](). 

Utility functions are handled via **Popovers**, which are rendered in `App.vue` and typically teleported to the body. These include:
- `PopoverExport`: Document export configuration.
- `PopoverStats`: File and workspace statistics.
- `PopoverTags`: Tag management and filtering.
- `PopoverPomodoro`: Time management.
- `PopoverLRT`: Monitoring Long Running Tasks (LRT) [source/win-main/App.vue:119-123]().

For details, see [Sidebar & Popovers](#5.4).

## State and Communication

The UI relies heavily on **Pinia** for local state and **Electron IPC** for communication with the Main Process.

### System Integration Map

Title: UI to Logic Integration
```mermaid
graph LR
    subgraph "Renderer Space"
        ME["MainEditor.vue"]
        CM6["MarkdownEditor (CM6)"]
        DT["DocumentTabs.vue"]
    end

    subgraph "IPC Bridge"
        DP_IPC["'documents-provider'"]
        FSAL_IPC["'fsal'"]
    end

    subgraph "Main Process Space"
        DM["DocumentManager"]
        FSAL["FSAL Service"]
    end

    ME --> CM6
    CM6 -- "fetchDoc" --> DP_IPC
    DT -- "close-file" --> DP_IPC
    DP_IPC --> DM
    FSAL_IPC --> FSAL
```
Sources: [source/win-main/MainEditor.vue:113-116](), [source/win-main/DocumentTabs.vue:174-182](), [source/common/modules/markdown-editor/index.ts:134-154]().

### State Management
- `useDocumentTreeStore`: Manages the hierarchy of open panes and tabs [source/win-main/DocumentTabs.vue:127-133]().
- `useConfigStore`: Provides reactive access to application settings defined in `ConfigOptions` [source/app/service-providers/config/get-config-template.ts:56-232]().
- `useWindowStateStore`: Tracks UI-specific states like active popovers and search results [source/win-main/GlobalSearch.vue:166]().

For details, see [Pinia State Management](#5.5).

## Child Pages

- **[File Manager](#5.1)**: Deep dive into the `FileManager` component, navigation modes, and file tree logic.
- **[Export & Import System](#5.2)**: Pandoc integration, export profiles, and the `PopoverExport` component.
- **[Internationalization System](#5.3)**: How `trans()` and the i18n renderer manage multi-language support.
- **[Sidebar & Popovers](#5.4)**: Detailed breakdown of sidebar tabs and all main window popover components.
- **[Pinia State Management](#5.5)**: Documentation of all stores used in the renderer process.

Sources: [source/win-main/App.vue:1-189](), [source/win-main/MainEditor.vue:1-104](), [source/win-main/index.ts:1-70](), [source/app/service-providers/config/get-config-template.ts:56-232]().

---

# Page: File Manager

# File Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/common/modules/markdown-editor/context-menu/citation-menu.ts
- source/common/modules/markdown-editor/context-menu/default-menu.ts
- source/common/modules/markdown-editor/context-menu/equation-menu.ts
- source/common/modules/markdown-editor/context-menu/link-image-menu.ts
- source/common/modules/markdown-editor/table-editor/context-menu.ts
- source/pinia/document-tree-store.ts
- source/pinia/index.ts
- source/win-main/DocumentTabs.vue
- source/win-main/file-manager/FileItem.vue
- source/win-main/file-manager/FileList.vue
- source/win-main/file-manager/FileManager.vue
- source/win-main/file-manager/FileTree.vue
- source/win-main/file-manager/TreeItem.vue
- source/win-main/file-manager/util/PopoverDirProps.vue
- source/win-main/file-manager/util/PopoverFileProps.vue
- source/win-main/file-manager/util/dir-item-context.ts
- source/win-main/file-manager/util/file-item-context.ts
- source/win-main/file-manager/util/item-composable.ts
- source/win-main/index.ts
- source/win-main/tabs-context.ts

</details>



The File Manager is a core component of the Zettlr renderer process, responsible for visualizing the file system structure provided by the **FSAL (File System Abstraction Layer)**. It supports multiple navigation modes, virtualized list rendering for performance, and deep integration with writing targets and workspace management.

## Architecture Overview

The File Manager is orchestrated by the `FileManager.vue` component, which manages the layout and visibility of its two primary sub-components: the `FileTree` and the `FileList`.

### Component Hierarchy

| Component | Role | Implementation Detail |
| :--- | :--- | :--- |
| `FileManager.vue` | Root Controller | Manages navigation modes (thin, combined, expanded) and filter queries. [source/win-main/file-manager/FileManager.vue:81-89]() |
| `FileTree.vue` | Workspace Explorer | Displays the recursive directory structure and root workspaces. [source/win-main/file-manager/FileTree.vue:150-158]() |
| `FileList.vue` | Directory Content | A virtualized list displaying files within the currently selected directory. [source/win-main/file-manager/FileList.vue:83-92]() |
| `TreeItem.vue` | Recursive Node | Represents a single file or directory within the `FileTree`. [source/win-main/file-manager/TreeItem.vue:157-164]() |
| `FileItem.vue` | List Entry | Represents a single file or directory within the `FileList`. [source/win-main/file-manager/FileItem.vue:145-153]() |

### Navigation Modes
The system supports three distinct visual modes controlled by the `fileManagerMode` configuration:
1.  **Thin**: Only one view is visible at a time (Tree or List). Users toggle between them via the `toggleFileList` function. [source/win-main/file-manager/FileManager.vue:183-210]()
2.  **Combined**: The Tree and List are merged into a single view (rarely used, primarily for specific layouts). [source/win-main/file-manager/FileManager.vue:122-122]()
3.  **Expanded**: Both the File Tree and File List are visible side-by-side. [source/win-main/file-manager/FileManager.vue:123-125]()

### Data Flow: FSAL to UI
The File Manager consumes data from the `workspaceStore` (Pinia), which contains a `descriptorMap` of all known filesystem entities.

```mermaid
graph TD
    subgraph "Main Process"
        FSAL["FSAL Service"] -- "IPC: fsal-events" --> Renderer["Renderer Process"]
    end

    subgraph "Renderer State (Pinia)"
        WS["workspaceStore"]
        DTS["documentTreeStore"]
    end

    subgraph "File Manager Components"
        FM["FileManager.vue"]
        FT["FileTree.vue"]
        FL["FileList.vue"]
        TI["TreeItem.vue"]
        FI["FileItem.vue"]
    end

    Renderer -- "Updates" --> WS
    WS -- "rootDescriptors" --> FT
    WS -- "descriptorMap" --> FL
    FT -- "Recursive" --> TI
    FL -- "Virtualized" --> FI
    
    FI -- "requestSelection" --> DTS
    TI -- "requestSelection" --> DTS
```
**Sources:** [source/win-main/file-manager/FileManager.vue:114-115](), [source/win-main/file-manager/FileList.vue:131-137](), [source/win-main/file-manager/FileTree.vue:197-202]()

## File List & Virtualization

For directories containing thousands of files, Zettlr uses `vue-virtual-scroller`'s `RecycleScroller` to maintain 60fps performance.

*   **Height Calculation**: Item height is dynamic based on whether metadata (tags, IDs, word counts) is enabled via `config.fileMeta`. [source/win-main/file-manager/FileList.vue:145-145]()
*   **Sorting**: Files are sorted using the `getSorter` utility, which accounts for user preferences (name, time, folders-first). [source/win-main/file-manager/FileList.vue:168-168]()
*   **Project Pinning**: If a directory is marked as a "Project", specific files can be manually ordered or pinned to the top of the list. [source/win-main/file-manager/FileList.vue:188-202]()

**Sources:** [source/win-main/file-manager/FileList.vue:25-33](), [source/win-main/file-manager/FileList.vue:148-182]()

## Item Interactions & Logic

Both `TreeItem` and `FileItem` share logic through the `useItemComposable` function.

### Selection and Opening
When a user clicks an item, `requestSelection` is triggered:
*   **Files**: Invokes `documents-provider` with the `open-file` command. [source/win-main/file-manager/util/item-composable.ts:159-167]()
*   **Directories**: Updates the `openDirectory` configuration in the `configStore`. [source/win-main/file-manager/util/item-composable.ts:205-205]()
*   **Middle Click**: Forces the file to open in a new tab. [source/win-main/file-manager/util/item-composable.ts:165-165]()

### Drag and Drop
The File Manager supports complex drag-and-drop operations:
1.  **Internal Drags**: Moving files between directories within the tree. [source/win-main/file-manager/TreeItem.vue:25-26]()
2.  **External Drags**: Dragging files from the OS into Zettlr, handled in the main entry point to add new root workspaces. [source/win-main/index.ts:50-68]()
3.  **Tab Drags**: Reordering or moving open documents between editor panes. [source/win-main/DocumentTabs.vue:22-24]()

### Writing Targets
Files can have specific writing targets (word or character counts). These are visualized as progress rings in both the tree and list views.
*   **Visuals**: Rendered via `RingProgress.vue` in the tree or a custom SVG path in the list. [source/win-main/file-manager/TreeItem.vue:49-52](), [source/win-main/file-manager/FileItem.vue:96-116]()
*   **Management**: Targets are set via the `PopoverFileProps` component, which communicates with the `targets-provider`. [source/win-main/file-manager/util/PopoverFileProps.vue:139-148]()

**Sources:** [source/win-main/file-manager/util/item-composable.ts:93-110](), [source/win-main/file-manager/TreeItem.vue:74-76]()

## Popovers and Context Menus

Contextual actions are split between native-like context menus and Vue-based popovers for property management.

### Directory & File Properties
Popovers provide detailed metadata and configuration for filesystem items:
*   **`PopoverDirProps.vue`**: Allows changing directory icons, accent colors, sorting settings, and toggling "Project" status. [source/win-main/file-manager/util/PopoverDirProps.vue:125-185]()
*   **`PopoverFileProps.vue`**: Displays creation/modification times, file size, word counts, and manages writing targets. [source/win-main/file-manager/util/PopoverFileProps.vue:33-55]()

### Context Menus
Context menus are triggered via `handleContextMenu` and generated dynamically using `application-menu-helper`.
*   **File Context**: Options for renaming, deleting, duplicating, and revealing in the OS file explorer. [source/win-main/file-manager/util/file-item-context.ts]()
*   **Directory Context**: Options for creating new files/folders, archiving, or removing workspaces. [source/win-main/file-manager/util/dir-item-context.ts]()

**Sources:** [source/win-main/file-manager/TreeItem.vue:137-149](), [source/win-main/file-manager/FileItem.vue:125-137]()

## Keyboard Navigation

The File Manager implements a global navigation handler in `FileManager.vue` via `maybeNavigate`. It allows users to:
*   Use arrow keys to move focus between items.
*   Use `Enter` to open a file or directory.
*   Use `Backspace` or `Left Arrow` (in thin mode) to navigate up to the parent directory.
*   Focus the filter input via `Cmd/Ctrl+F`. [source/win-main/file-manager/FileManager.vue:168-177]()

**Sources:** [source/win-main/file-manager/FileManager.vue:8-8](), [source/win-main/file-manager/FileManager.vue:168-177]()

---

# Page: Export & Import System

# Export & Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/assets/reveal-template.htm
- source/app/service-providers/assets/index.ts
- source/app/service-providers/commands/dir-project-export.ts
- source/app/service-providers/commands/export.ts
- source/app/service-providers/commands/exporter/default-exporter.ts
- source/app/service-providers/commands/exporter/index.ts
- source/app/service-providers/commands/exporter/pdf-exporter.ts
- source/app/service-providers/commands/exporter/textbundle-exporter.ts
- source/app/service-providers/commands/exporter/types.d.ts
- source/app/service-providers/commands/import-lang-file.ts
- source/app/service-providers/commands/import.ts
- source/app/service-providers/commands/importer/check-import-integrity.ts
- source/app/service-providers/commands/importer/index.ts
- source/app/service-providers/commands/increase-pomodoro.ts
- source/app/service-providers/commands/print.ts
- source/app/service-providers/long-running-tasks/index.ts
- source/app/service-providers/long-running-tasks/task.ts
- source/common/pandoc-util/README.md
- source/common/pandoc-util/pandoc-maps.ts
- source/common/pandoc-util/parse-reader-writer.ts
- source/pinia/lrt-store.ts
- source/pinia/pomodoro-store.ts
- source/win-error/App.vue
- source/win-main/PopoverDocInfo.vue
- source/win-main/PopoverExport.vue
- source/win-main/PopoverLRT.vue
- source/win-main/PopoverPomodoro.vue
- source/win-main/PopoverStats.vue
- source/win-main/PopoverTable.vue
- source/win-main/PopoverTags.vue
- static/defaults/HTML.yaml
- static/defaults/LaTeX.yaml
- [static/defaults/Microsoft Word.yaml](static/defaults/Microsoft Word.yaml)
- [static/defaults/Open Document Text.yaml](static/defaults/Open Document Text.yaml)
- [static/defaults/Plain Text.yaml](static/defaults/Plain Text.yaml)
- static/defaults/Reveal.js.yaml
- [static/defaults/Rich Text Format.yaml](static/defaults/Rich Text Format.yaml)
- [static/defaults/XeLaTeX PDF.yaml](static/defaults/XeLaTeX PDF.yaml)
- test/pandoc-reader-writer.spec.ts

</details>



The Export & Import system in Zettlr facilitates the conversion of Markdown documents into various professional formats (PDF, DOCX, HTML, Reveal.js, etc.) and the ingestion of external files into the Zettlr ecosystem. This system is primarily built around **Pandoc**, utilizing a plugin-based architecture for specialized formats and a robust **Long-Running Task (LRT)** system to handle asynchronous operations without blocking the UI.

## Architecture Overview

The system bridges the gap between the high-level UI (Vue components) and the low-level CLI execution (Pandoc/Shell).

### System Component Map

```mermaid
flowchart TD
    subgraph "Renderer Process (UI)"
        PopoverExport["PopoverExport.vue"]
        ImportCmdUI["ImportFiles Command"]
    end

    subgraph "Main Process (Logic)"
        ExportCmd["Export (ZettlrCommand)"]
        DirProjectExport["DirProjectExport (ZettlrCommand)"]
        ImportCmd["ImportFiles (ZettlrCommand)"]
        
        subgraph "Engines"
            makeExport["makeExport()"]
            makeImport["makeImport()"]
            runPandoc["runPandoc()"]
            runShell["runShellCommand()"]
        end
        
        subgraph "Providers"
            AssetsProvider["AssetsProvider"]
            LRT["LongRunningTasksProvider"]
        end
    end

    subgraph "External"
        PandocBin["Pandoc Binary"]
        Shell["System Shell"]
    end

    PopoverExport -- "IPC: 'export'" --> ExportCmd
    ImportCmdUI -- "IPC: 'import-files'" --> ImportCmd
    
    ExportCmd --> makeExport
    DirProjectExport --> makeExport
    ImportCmd --> makeImport
    
    makeExport --> runPandoc
    runPandoc --> PandocBin
    
    ExportCmd -- "registerTask" --> LRT
    ImportCmd -- "registerTask" --> LRT
    
    ExportCmd -- "listDefaults" --> AssetsProvider
```
Sources: [source/win-main/PopoverExport.vue:174-201](), [source/app/service-providers/commands/export.ts:39-51](), [source/app/service-providers/commands/exporter/index.ts:82-113](), [source/app/service-providers/commands/importer/index.ts:30-36]()

## Export System

Zettlr supports two types of exports: **Regular Exports** (using Pandoc Profiles/Defaults) and **Custom Exports** (user-defined shell commands).

### Export Logic Flow
1.  **Trigger**: User selects a profile in `PopoverExport.vue`.
2.  **Preparation**: The `Export` command checks if the file is modified. If so, it writes a temporary version of the file to disk to ensure unsaved changes are exported [source/app/service-providers/commands/export.ts:117-123]().
3.  **Profile Resolution**: It retrieves the Pandoc Defaults YAML from the `AssetsProvider` [source/app/service-providers/commands/exporter/index.ts:172-173]().
4.  **Task Registration**: A task is registered with the `LongRunningTasksProvider` to track progress [source/app/service-providers/commands/export.ts:173]().
5.  **Execution**: `makeExport` determines if it should use the standard `DefaultExporter`, or specialized plugins like `PDFExporter` or `TextbundleExporter` [source/app/service-providers/commands/exporter/index.ts:104-112]().

### Specialized Exporters
| Plugin | Writer Target | Description |
| :--- | :--- | :--- |
| `DefaultExporter` | Most Pandoc formats | Standard Pandoc execution using `--defaults` [source/app/service-providers/commands/exporter/default-exporter.ts:1](). |
| `PDFExporter` | `simple-pdf` | Generates PDF via HTML/Headless Chrome or specialized Pandoc routes [source/app/service-providers/commands/exporter/pdf-exporter.ts:1](). |
| `TextbundleExporter` | `textbundle`, `textpack` | Creates a directory structure containing `text.md`, an `assets` folder for images, and an `info.json` [source/app/service-providers/commands/exporter/textbundle-exporter.ts:73-138](). |

### Export Profiles (Defaults YAML)
Zettlr leverages Pandoc's "Defaults Files" system. These are YAML files stored in the user's data directory under `/defaults` [source/app/service-providers/assets/index.ts:120]().
*   **Modification**: Before execution, Zettlr reads the YAML and injects user preferences, such as bibliography paths, CSL styles, and Pandoc extensions like `wikilinks_title_after_pipe` [source/app/service-providers/commands/exporter/index.ts:187-190]().
*   **Protected Profiles**: Certain profiles (e.g., HTML, PDF) are "protected" and restored by the `AssetsProvider` if deleted [source/app/service-providers/assets/index.ts:99-106]().

Sources: [source/app/service-providers/commands/export.ts:100-173](), [source/app/service-providers/commands/exporter/index.ts:45-72](), [source/app/service-providers/commands/exporter/textbundle-exporter.ts:28-61](), [source/app/service-providers/assets/index.ts:120-124]()

## Import System

The import system transforms external files into Markdown files within a target Zettlr directory.

### Import Process
1.  **Integrity Check**: `checkImportIntegrity` scans the file list to ensure they exist and identify potential Pandoc readers [source/app/service-providers/commands/importer/index.ts:37]().
2.  **Format Handling**:
    *   **Markdown**: Files are directly copied to the target directory [source/app/service-providers/commands/importer/index.ts:57-61]().
    *   **Textbundle**: Processed by `importTextbundle` to extract assets and text [source/app/service-providers/commands/importer/index.ts:44-47]().
    *   **Other Formats**: If a suitable Pandoc profile exists, the user is prompted to select one, and Pandoc converts the file to Markdown [source/app/service-providers/commands/importer/index.ts:71-107]().

Sources: [source/app/service-providers/commands/importer/index.ts:30-160](), [source/app/service-providers/commands/import.ts:34-60]()

## Project Export

Projects (directories with a `.ztr-directory` file containing project settings) follow a different path via `DirProjectExport`.
*   **File Selection**: It reads the `files` array from the project settings and filters for existing files on disk [source/app/service-providers/commands/dir-project-export.ts:59-83]().
*   **Multi-Profile Export**: A project can define multiple export profiles. The system iterates through them, running an export for each [source/app/service-providers/commands/dir-project-export.ts:104-132]().

Sources: [source/app/service-providers/commands/dir-project-export.ts:40-148]()

## Long-Running Tasks (LRT)

Because exports and imports can take significant time, they are managed by the `LongRunningTasksProvider`.

```mermaid
sequenceDiagram
    participant Command as "Export/Import Command"
    participant LRT as "LongRunningTasksProvider"
    participant Store as "LRT Pinia Store"
    participant UI as "PopoverLRT.vue"

    Command->>LRT: registerTask(title, info)
    LRT->>Store: (via IPC) Add Task
    Store->>UI: Update Task List
    Command->>Command: Execute (Pandoc/FS)
    Command->>LRT: task.update({ info })
    Command->>LRT: task.endTask(status)
    LRT->>Store: (via IPC) Remove/Complete Task
```

*   **Task Object**: When a task is registered, it returns a `Task` object that provides `update()` and `endTask()` methods [source/app/service-providers/long-running-tasks/task.ts:1]().
*   **UI Feedback**: The `PopoverLRT.vue` component in the renderer process listens to the Pinia store to show progress bars or spinners to the user.

Sources: [source/app/service-providers/commands/export.ts:67](), [source/app/service-providers/commands/export.ts:173](), [source/app/service-providers/commands/dir-project-export.ts:159-162]()

## Lua Filters

Zettlr bundles several Lua filters to extend Pandoc's capabilities during export. These are managed by the `AssetsProvider` in the `lua-filter` directory [source/app/service-providers/assets/index.ts:122]().
*   **ZknLinks**: Handles the conversion of internal Zettelkasten links.
*   **Citeproc**: While often handled by Pandoc natively now, Zettlr can inject specific filters to manage citation rendering.
*   **Custom Filters**: Users can add their own filters via the Assets Manager, which are then available to be referenced in Defaults YAML files.

Sources: [source/app/service-providers/assets/index.ts:122-146](), [source/app/service-providers/commands/exporter/index.ts:193-195]()

---

# Page: Internationalization System

# Internationalization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/i18n.sh
- scripts/split-vue-sfc.js
- source/common/i18n-main.ts
- source/common/i18n-renderer.ts
- source/common/modules/window-register/index.ts
- source/common/regular-expressions.ts
- source/common/vue/form/elements/FileControl.vue
- source/common/vue/form/elements/RadioControl.vue
- source/common/vue/form/elements/TextControl.vue
- source/common/vue/form/elements/ThemeSelector.vue
- static/i18n.pot
- static/lang/ar-AR.po
- static/lang/cs-CZ.po
- static/lang/da-DA.po
- static/lang/de-DE.po
- static/lang/en-GB.po
- static/lang/en-US.po
- static/lang/eo-EO.po
- static/lang/es-ES.po
- static/lang/et-ET.po
- static/lang/eu-EU.po
- static/lang/fi-FI.po
- static/lang/fr-FR.po
- static/lang/hu-HU.po
- static/lang/id-ID.po
- static/lang/it-IT.po
- static/lang/ja-JP.po
- static/lang/vi-VI.po
- static/lang/zh-CN.po
- test/localise-number.spec.ts

</details>



The Internationalization System (i18n) in Zettlr provides multilingual support, allowing the application to be used in different languages. This system uses the GNU gettext PO/POT workflow to manage translations across the main and renderer processes.

## System Architecture

Zettlr implements i18n through two primary modules: `i18n-main` for the Electron main process and `i18n-renderer` for the Vue-based windows.

### Natural Language to Code Entity Mapping

The following diagram bridges the gap between the translation files (Natural Language Space) and the internal logic that consumes them (Code Entity Space).

```mermaid
flowchart TD
    subgraph "Natural Language Space (static/)"
        POT["i18n.pot (Template)"]
        PO["lang/*.po (Translations)"]
    end

    subgraph "Code Entity Space"
        subgraph "Main Process"
            I18NM["i18n-main.ts"]
            MLC["map-lang-code.ts"]
        end
        subgraph "Renderer Process"
            I18NR["i18n-renderer.ts"]
            TC["TextControl.vue"]
        end
    end

    POT -.->|msgid reference| I18NM
    PO -->|loaded by| I18NM
    PO -->|loaded by| I18NR
    MLC -->|resolves codes for| I18NM
    I18NR -->|provides $t to| TC
```

Sources: `source/common/i18n-main.ts`(), `source/common/i18n-renderer.ts`(), `static/i18n.pot`()

## Gettext Workflow

Zettlr follows a standard Gettext workflow where strings are extracted from source code into a template, which is then translated into various languages.

1.  **POT Generation**: All translatable strings are identified in the source code and collected into `static/i18n.pot`. [static/i18n.pot:1-18]()
2.  **PO Translation**: Translators create language-specific `.po` files (e.g., `de-DE.po`, `fr-FR.po`) based on the POT file. [static/lang/de-DE.po:1-18](), [static/lang/fr-FR.po:1-15]()
3.  **Application Loading**: The application loads these files at runtime to replace `msgid` keys with localized `msgstr` values.

### Translation File Structure
Each entry in a PO file maps a source string to a translation and includes metadata about where the string is used in the codebase.

| Field | Description | Example |
| :--- | :--- | :--- |
| `msgid` | The unique identifier (usually English) | `msgid "Bold"` |
| `msgstr` | The localized translation | `msgstr "Fett"` |
| `#: reference` | Source code file and line number | `source/win-preferences/schema/editor.ts:158` |

Sources: `static/lang/de-DE.po:27-30`(), `static/lang/en-US.po:27-30`()

## Implementation Modules

### Main Process (i18n-main)
The `i18n-main` module handles translations for system-level components like native menus, tray icons, and dialog boxes. It is responsible for loading the correct `.po` file from the `static/lang` directory based on the user's configuration.

Sources: `source/common/i18n-main.ts`()

### Renderer Process (i18n-renderer)
The `i18n-renderer` module provides translation capabilities to the Vue-based UI. It typically exposes a `$t()` or `t()` function to components.

- **Component Integration**: UI components like `TextControl.vue` use these translations for labels and placeholders. [source/common/vue/form/elements/TextControl.vue]()
- **Variable Substitution**: Supports `printf`-style formatting (e.g., `%s`). [static/lang/en-US.po:90-92]()

### Mapping and Utilities
- **map-lang-code**: A utility that translates internal language identifiers to human-readable names or standard ISO codes.
- **Regular Expressions**: Used to parse and validate PO file structures or identify translatable patterns. [source/common/regular-expressions.ts]()

## Data Flow: String Resolution

The following diagram illustrates how a string is resolved from a Vue component through the translation layer.

```mermaid
sequenceDiagram
    participant Vue as "Vue Component (e.g. TextControl)"
    participant I18NR as "i18n-renderer.ts"
    participant Store as "Language Store / Cache"
    participant FS as "static/lang/*.po"

    Vue->>I18NR: t("Bold")
    I18NR->>Store: getTranslation("Bold")
    alt Not in Cache
        Store->>FS: Load de-DE.po
        FS-->>Store: msgid "Bold" -> msgstr "Fett"
    end
    Store-->>I18NR: "Fett"
    I18NR-->>Vue: "Fett"
```

Sources: `source/common/i18n-renderer.ts`(), `static/lang/de-DE.po:29-30`()

## Automated CI Workflow

Zettlr uses a dedicated CI workflow to manage translations and ensure the `i18n.pot` template stays in sync with the source code.

1.  **i18n.sh**: A shell script that automates the extraction of strings using tools like `xgettext`. [scripts/i18n.sh]()
2.  **split-vue-sfc.js**: A utility script used during the extraction process to separate script and template sections of Vue Single File Components (SFCs) so they can be parsed for translatable strings. [scripts/split-vue-sfc.js]()
3.  **POT Update**: The CI updates `static/i18n.pot` whenever changes are pushed to the main branch.

Sources: `scripts/i18n.sh`(), `scripts/split-vue-sfc.js`()

## Supported Languages

Zettlr supports a wide range of locales. The translation files are located in `static/lang/`. Key supported languages include:

| Code | Language | File |
| :--- | :--- | :--- |
| `en-US` | English (US) | `static/lang/en-US.po` |
| `de-DE` | German | `static/lang/de-DE.po` |
| `fr-FR` | French | `static/lang/fr-FR.po` |
| `ja-JP` | Japanese | `static/lang/ja-JP.po` |
| `zh-CN` | Chinese (Simplified) | `static/lang/zh-CN.po` |
| `es-ES` | Spanish | `static/lang/es-ES.po` |

Sources: `static/lang/en-US.po`(), `static/lang/de-DE.po`(), `static/lang/fr-FR.po`(), `static/lang/ja-JP.po`(), `static/lang/zh-CN.po`(), `static/lang/es-ES.po`()

---

# Page: Sidebar & Popovers

# Sidebar & Popovers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/common/modules/markdown-editor/linters/md-lint.ts
- source/common/modules/markdown-editor/plugins/md-paste-drop-handlers.ts
- source/common/modules/markdown-editor/plugins/vim-mode.ts
- source/common/modules/markdown-editor/util/copy-paste-cut.ts
- source/common/util/html-to-md.ts
- source/pinia/pomodoro-store.ts
- source/win-main/EditorBranch.vue
- source/win-main/EditorPane.vue
- source/win-main/PopoverDocInfo.vue
- source/win-main/PopoverExport.vue
- source/win-main/PopoverPomodoro.vue
- source/win-main/PopoverStats.vue
- source/win-main/PopoverTable.vue
- source/win-main/PopoverTags.vue
- source/win-main/sidebar/MainSidebar.vue
- source/win-main/sidebar/OtherFilesTab.vue
- source/win-main/sidebar/ReferencesTab.vue
- source/win-main/sidebar/RelatedFilesTab.vue
- source/win-main/sidebar/ToCTab.vue

</details>



This page documents the auxiliary UI components of the Zettlr main window, specifically the multi-tabbed **MainSidebar** and the various **Popovers** triggered from the toolbar or editor context. These components provide metadata visualization, document navigation, and utility controls without leaving the primary editing environment.

## Main Sidebar

The `MainSidebar` is a vertical container located on the right side of the main window. it utilizes a `TabBar` to switch between four distinct functional areas. The active tab state is persisted in the configuration via the `window.currentSidebarTab` key [source/win-main/sidebar/MainSidebar.vue:54-54]().

### Table of Contents (ToCTab)
The `ToCTab` provides a hierarchical view of the active document's headings.
- **Data Source**: It computes the display based on `windowStateStore.tableOfContents` [source/win-main/sidebar/ToCTab.vue:53-53]().
- **Interactivity**: Clicking an entry emits a `jump-to-line` event to the editor [source/win-main/sidebar/ToCTab.vue:12-12]().
- **Section Dragging**: Users can rearrange document sections by dragging headings. The component calculates the "end of entry" (the line before the next heading of equal or higher level) to move the entire block of text [source/win-main/sidebar/ToCTab.vue:197-222]().
- **Rendering**: Heading text is converted to HTML using `md2html` to support citations and Zettelkasten links within the sidebar itself [source/win-main/sidebar/ToCTab.vue:147-152]().

### References (ReferencesTab)
Displays a live bibliography of all citations found in the current document.
- **Logic**: It extracts citekeys from the file descriptor and frontmatter (including `nocite` fields) [source/win-main/sidebar/ReferencesTab.vue:129-144]().
- **Citeproc Integration**: It invokes the `citeproc-provider` via IPC to fetch formatted HTML based on the document's bibliography database [source/win-main/sidebar/ReferencesTab.vue:146-152]().
- **Updates**: The bibliography re-renders whenever the file is saved or the active tab changes [source/win-main/sidebar/ReferencesTab.vue:89-103]().

### Related Files (RelatedFilesTab)
Identifies files connected to the active document through two primary mechanisms:
1.  **Links**: Inbound (backlinks), outbound, or bidirectional links managed by the `link-provider` [source/win-main/sidebar/RelatedFilesTab.vue:151-178]().
2.  **Shared Tags**: Files sharing the same tags as the current document [source/win-main/sidebar/RelatedFilesTab.vue:184-205]().

### Other Files (OtherFilesTab)
Lists non-Markdown attachments (images, PDFs, etc.) located in the same directory as the active file [source/win-main/sidebar/OtherFilesTab.vue:80-97]().
- **Previews**: Generates thumbnail previews for image extensions [source/win-main/sidebar/OtherFilesTab.vue:147-153]().
- **Actions**: Files can be opened externally or dragged directly into the editor to create Markdown links [source/win-main/sidebar/OtherFilesTab.vue:107-111]().

**Sources:** [source/win-main/sidebar/MainSidebar.vue](), [source/win-main/sidebar/ToCTab.vue](), [source/win-main/sidebar/ReferencesTab.vue](), [source/win-main/sidebar/RelatedFilesTab.vue](), [source/win-main/sidebar/OtherFilesTab.vue]()

---

## Popover Components

Popovers are transient UI elements that appear relative to a target element (usually a toolbar button). They are wrapped in a `PopoverWrapper` which handles positioning and click-outside-to-close logic.

### Export Popover (`PopoverExport.vue`)
Facilitates the conversion of the active document into other formats.
- **Profiles**: Fetches Pandoc profiles from the `assets-provider` [source/win-main/PopoverExport.vue:80-81]().
- **Data Flow**: Users select a format and a target directory (Temporary, Current, or Custom). The component then invokes either `custom-export` or the standard `export` command via the `application` IPC channel [source/win-main/PopoverExport.vue:181-205]().
- **Persistence**: Remembers the `lastUsedProfile` and maps specific profiles to specific files [source/win-main/PopoverExport.vue:154-172]().

### Tag Cloud Popover (`PopoverTags.vue`)
Provides a visual overview of all tags in the loaded workspaces.
- **Sorting**: Supports sorting by Name, Count (frequency), or IDF (Inverse Document Frequency) [source/win-main/PopoverTags.vue:73-80]().
- **Search**: Clicking a tag emits a `search-tag` event, triggering a global search for that tag [source/win-main/PopoverTags.vue:114-117]().

### Statistics Popover (`PopoverStats.vue`)
Displays writing progress metrics.
- **Visuals**: Includes a small SVG sparkline representing word counts over the last 30 days [source/win-main/PopoverStats.vue:95-120]().
- **Data**: Consumes data from the `statisticsStore`, showing daily averages and total words written today [source/win-main/PopoverStats.vue:91-93]().

### Pomodoro Popover (`PopoverPomodoro.vue`)
Manages the integrated productivity timer.
- **Phases**: Handles "Work", "Short break", and "Long break" durations [source/win-main/PopoverPomodoro.vue:112-114]().
- **Configuration**: Allows users to select sound effects and volume, emitting a `config` event to update the parent state [source/win-main/PopoverPomodoro.vue:152-167]().

**Sources:** [source/win-main/PopoverExport.vue](), [source/win-main/PopoverTags.vue](), [source/win-main/PopoverStats.vue](), [source/win-main/PopoverPomodoro.vue]()

---

## Data Flow & Integration

### Sidebar State Management
The sidebar relies heavily on Pinia stores to maintain reactivity with the rest of the application.

Title: Sidebar Data Synchronization
```mermaid
graph TD
    subgraph "Pinia Store Space"
        DS["useDocumentTreeStore"]
        WS["useWindowStateStore"]
        TS["useTagsStore"]
    end

    subgraph "Sidebar Components"
        MS["MainSidebar.vue"]
        TOC["ToCTab.vue"]
        RF["RelatedFilesTab.vue"]
    end

    DS -- "lastLeafActiveFile" --> TOC
    DS -- "lastLeafActiveFile" --> RF
    WS -- "tableOfContents" --> TOC
    TS -- "tags" --> RF

    TOC -- "IPC: fsal (get-descriptor)" --> MainProcess["Main Process"]
    RF -- "IPC: link-provider" --> MainProcess
```
**Sources:** [source/win-main/sidebar/ToCTab.vue:37-43](), [source/win-main/sidebar/RelatedFilesTab.vue:67-70]()

### Popover Interaction Model
Popovers act as thin wrappers around IPC calls, delegating heavy processing (like Pandoc execution or filesystem scanning) to the Main process.

Title: Popover to Main Process Communication
```mermaid
sequenceDiagram
    participant V as PopoverExport.vue
    participant S as useConfigStore
    participant I as IPC Bridge
    participant M as Main Process (ExportProvider)

    V->>S: setConfigValue('export.lastUsedProfile', profile)
    V->>I: invoke('application', 'export', payload)
    I->>M: handleExport(payload)
    M-->>I: return success/error
    I-->>V: resolve promise
    V->>V: emit('close')
```
**Sources:** [source/win-main/PopoverExport.vue:174-205](), [source/win-main/PopoverStats.vue:122-126]()

### Editor Integration (Drag & Drop)
The sidebar components interact with the `MainEditor` via standard DOM Drag and Drop APIs. For example, dropping a heading within the `ToCTab` triggers a text relocation in the editor, while dropping a file from `OtherFilesTab` into the editor triggers the `mdPasteDropHandlers`.

| Component | Drag Data Type | Action |
| :--- | :--- | :--- |
| `ToCTab` | `x-zettlr/toc-drag` | Moves text blocks between line numbers [source/win-main/sidebar/ToCTab.vue:168-168]() |
| `OtherFilesTab` | `text/x-zettlr-file` | Inserts a Markdown link/image tag [source/win-main/sidebar/OtherFilesTab.vue:110-110]() |
| `RelatedFilesTab` | Native File Path | Opens the file or creates a link [source/win-main/sidebar/RelatedFilesTab.vue:26-26]() |

**Sources:** [source/win-main/sidebar/ToCTab.vue:162-170](), [source/win-main/sidebar/OtherFilesTab.vue:107-111](), [source/common/modules/markdown-editor/plugins/md-paste-drop-handlers.ts:88-143]()

---

# Page: Pinia State Management

# Pinia State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/service-providers/commands/dir-project-export.ts
- source/app/service-providers/commands/export.ts
- source/app/service-providers/commands/print.ts
- source/app/service-providers/long-running-tasks/index.ts
- source/app/service-providers/long-running-tasks/task.ts
- source/citeproc.d.ts
- source/common/modules/window-register/global.d.ts
- source/common/util/is-function.ts
- source/pinia/config.ts
- source/pinia/document-tree-store.ts
- source/pinia/index.ts
- source/pinia/lrt-store.ts
- source/pinia/window-state-store.ts
- source/win-main/PopoverLRT.vue
- source/win-main/file-manager/FileItem.vue
- source/win-main/file-manager/FileList.vue
- source/win-main/file-manager/FileManager.vue
- source/win-main/file-manager/FileTree.vue
- source/win-main/file-manager/TreeItem.vue
- source/win-main/file-manager/util/PopoverDirProps.vue
- source/win-main/file-manager/util/PopoverFileProps.vue
- source/win-main/file-manager/util/item-composable.ts

</details>



Zettlr utilizes **Pinia** as its primary state management solution across renderer processes. These stores synchronize data between the Vue-based UI and the main process's service providers, ensuring that the interface remains reactive to filesystem changes, configuration updates, and background tasks.

## 1. Overview of Stores

The stores are defined in `source/pinia` and are typically initialized within the renderer's entry point. They act as a local cache for data managed by the Main process services (like `ConfigProvider`, `DocumentManager`, and `FSAL`).

| Store | Purpose | Primary Data Entity |
| :--- | :--- | :--- |
| `ConfigStore` | Synchronizes application-wide settings. | `ZettlrConfig` |
| `DocumentTreeStore` | Manages open tabs, panes, and file modification states. | `BranchNodeJSON`, `LeafNodeJSON` |
| `WorkspaceStore` | Holds the FSAL descriptor tree and root paths. | `AnyDescriptor`, `DirDescriptor` |
| `WindowStateStore` | Manages window-specific UI state (sidebar, search, targets). | `WritingTarget`, `ToCEntry` |
| `LRTStore` | Tracks background operations (Exports, Pandoc runs). | `LongRunningTask` |
| `TagsStore` | Manages tag names and their associated UI colors. | `Tag` |

Sources: [source/pinia/index.ts:1-20](), [source/pinia/window-state-store.ts:48-111](), [source/pinia/document-tree-store.ts:160-200]()

## 2. Document Tree Store

The `DocumentTreeStore` is responsible for the hierarchical representation of open files (tabs) and layout panes (branches/leaves). It bridges the renderer UI to the `DocumentManager` service in the main process.

### Data Flow: Tab Management
When a file is opened or a tab is switched, the store receives updates via IPC from the `documents-provider`.

```mermaid
graph TD
    Main["Main Process (DocumentManager)"] -- "DP_EVENTS.UPDATE" --> Store["DocumentTreeStore"]
    Store -- "recoverState()" --> PaneStructure["paneStructure (Reactive Tree)"]
    Store -- "extractLeafs()" --> PaneData["paneData (Flat Leaf List)"]
    PaneData --> UI["Vue Components (Tabbar, Editor)"]
    
    UI -- "requestSelection()" --> IPC["IPC: documents-provider (open-file)"]
    IPC --> Main
```

### Key Functions
- `recoverState`: Clones the incoming tree data from Main to avoid pointer sharing and updates `paneData` [source/pinia/document-tree-store.ts:81-98]().
- `copyDelta`: Optimizes updates by applying changes only to a specific leaf node instead of rebuilding the whole tree [source/pinia/document-tree-store.ts:107-129]().
- `maybeUncollapseDirectories`: Automatically expands the directory tree in the `WorkspaceStore` when a file deep in a folder is opened [source/pinia/document-tree-store.ts:138-158]().

Sources: [source/pinia/document-tree-store.ts:15-185](), [source/win-main/file-manager/util/item-composable.ts:159-175]()

## 3. Workspace Store

The `WorkspaceStore` (often referred to as the `useWorkspaceStore`) maintains the `descriptorMap`, which is a key-value store of absolute paths to `AnyDescriptor` objects. This store is the backbone of the File Manager.

### Implementation Details
- **Descriptor Map**: A `Map<string, AnyDescriptor>` that provides $O(1)$ access to file metadata (size, tags, ID) given a path [source/win-main/file-list.vue:155-157]().
- **Root Descriptors**: A computed list of top-level directories or files currently loaded as "Workspaces" [source/win-main/file-manager/FileTree.vue:202-202]().

Sources: [source/pinia/workspace-store.ts:1-50](), [source/win-main/file-manager/FileTree.vue:197-202]()

## 4. Window State Store

The `WindowStateStore` manages volatile UI state specific to a single window instance. It handles everything from full-screen status to snippets and writing targets.

### Writing Targets & Snippets
The store maintains a reactive array of `writingTargets`. It listens for `writing-targets-updated` events from the `targets-provider` and refreshes the list via IPC [source/pinia/window-state-store.ts:81-91]().

```mermaid
sequenceDiagram
    participant UI as Vue Component (TreeItem)
    participant Store as WindowStateStore
    participant Main as Main Process (TargetsProvider)

    UI->>Main: IPC: targets-provider (set-writing-target)
    Main->>Main: Update writing_targets.yml
    Main-->>Store: Event: writing-targets-updated
    Store->>Main: IPC: targets-provider (get-targets)
    Main-->>Store: Array<WritingTarget>
    Store->>UI: Update Reactive Ratio
```

Sources: [source/pinia/window-state-store.ts:48-111](), [source/win-main/file-manager/util/PopoverFileProps.vue:139-148]()

## 5. Long Running Task (LRT) Store

The `LRTStore` tracks the progress of asynchronous operations that might take several seconds, such as Pandoc exports or directory indexing.

### Task Lifecycle
1. **Registration**: A service in Main (e.g., `Export` command) registers a task via `this._app.lrt.registerTask(...)` [source/app/service-providers/commands/export.ts:67-67]().
2. **Synchronization**: The task state is mirrored to the `LRTStore` in the renderer.
3. **UI Feedback**: Components like `PopoverLRT.vue` or `TreeItem.vue` use the store to show progress bars or "busy" indicators [source/win-main/file-manager/TreeItem.vue:49-52]().

Sources: [source/app/service-providers/commands/export.ts:173-173](), [source/app/service-providers/commands/dir-project-export.ts:159-162](), [source/pinia/lrt-store.ts:1-30]()

## 6. Config Store

The `ConfigStore` provides a reactive wrapper around the `ZettlrConfig` object. It allows renderer components to read settings (e.g., `fileManagerMode`) and update them via the `setConfigValue` action, which triggers an IPC call to the `ConfigProvider` in Main.

| Property | Description | Source |
| :--- | :--- | :--- |
| `fileManagerMode` | Determines if the file manager is `thin`, `combined`, or `expanded`. | [source/win-main/file-manager/FileManager.vue:120-123]() |
| `openDirectory` | The currently focused directory in the File List. | [source/win-main/file-manager/FileManager.vue:117-117]() |
| `fileMeta` | Boolean toggling visibility of word counts/dates in the file list. | [source/win-main/file-manager/FileList.vue:145-145]() |

Sources: [source/pinia/config.ts:1-50](), [source/win-main/file-manager/FileManager.vue:94-115]()

## 7. Interaction with UI Components

The following table maps Pinia store entities to the Vue components that consume them:

| Component | Stores Used | Logic |
| :--- | :--- | :--- |
| `TreeItem.vue` | `ConfigStore`, `WindowStateStore`, `WorkspaceStore` | Calculates nesting depth and determines if a directory is collapsed [source/win-main/file-manager/TreeItem.vue:175-178](). |
| `FileItem.vue` | `ConfigStore`, `TagsStore`, `WindowStateStore` | Displays tag colors and writing target progress rings [source/win-main/file-manager/FileItem.vue:184-186](). |
| `FileList.vue` | `ConfigStore`, `DocumentTreeStore`, `WorkspaceStore` | Filters the `descriptorMap` based on `openDirectory` to render file rows [source/win-main/file-manager/FileList.vue:126-130](). |
| `PopoverFileProps.vue`| `WritingTargetsStore`, `TagsStore` | Updates writing targets via `targets-provider` IPC [source/win-main/file-manager/util/PopoverFileProps.vue:102-104](). |

Sources: [source/win-main/file-manager/TreeItem.vue:175-178](), [source/win-main/file-manager/FileItem.vue:184-186](), [source/win-main/file-manager/FileList.vue:126-130](), [source/win-main/file-manager/util/PopoverFileProps.vue:102-104]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/config.yml
- .vscode/settings.json
- .yarnrc.yml
- CHANGELOG.md
- CONTRIBUTING.md
- forge.config.js
- package.json
- scripts/assets/nightly-index.php
- scripts/assets/nightly-sm_preview.png
- scripts/get-pandoc.sh
- static/defaults/pandoc-defaults-schema.json
- tsconfig.json
- webpack.main.config.js
- webpack.renderer.config.js
- webpack.rules.js
- yarn.lock

</details>



This guide provides a high-level overview for developers working on the Zettlr codebase. It covers the development environment, the service-oriented architecture, the build system, and testing workflows. Zettlr is an Electron-based application built with TypeScript and Vue.js, utilizing a Service Provider pattern to manage complexity.

For deep dives into specific subsystems, refer to the child pages linked throughout this guide.

## Development Environment Setup

Zettlr requires a modern Node.js environment and several system-level utilities to handle document processing and internationalization.

### Prerequisites
- **Node.js**: v20 or later [package.json:1-153]()
- **Yarn**: Package manager (v4+ recommended) [.yarnrc.yml:1-10]()
- **System Utilities**: `cURL`, `unzip`, and `jq` (required for scripts like Pandoc retrieval and i18n workflows).

### Initial Setup
To prepare the repository for development:
```bash
git clone https://github.com/Zettlr/Zettlr.git
cd Zettlr
yarn install
```
The project uses `node-modules` linking via Yarn [.yarnrc.yml:7]().

### Development Commands
Commonly used scripts defined in `package.json`:
| Command | Description |
|---------|-------------|
| `yarn start` | Launches Zettlr in development mode via `scripts/test-gui` [package.json:19]() |
| `yarn lint` | Runs ESLint and `vue-tsc` for type checking [package.json:41]() |
| `yarn test` | Executes the Mocha unit test suite [package.json:36]() |
| `yarn package` | Bundles the app for the current platform using Electron Forge [package.json:20]() |

Sources: [package.json:18-44](), [.yarnrc.yml:1-10]()

## Architecture Overview

Zettlr follows a strict separation between the **Main Process** (Node.js) and **Renderer Processes** (Chromium).

### Service Provider Pattern
The Main Process logic is encapsulated within "Service Providers." These modules are managed by an `AppServiceContainer` and follow a `ProviderContract`. Key providers include:
- `ConfigProvider`: Handles application settings.
- `FSAL`: The File System Abstraction Layer.
- `DocumentManager`: Manages the state of open files and tabs.
- `WindowProvider`: Orchestrates the creation of `BrowserWindow` instances.

### System Mapping: Natural Language to Code Entities

The following diagram maps high-level system concepts to their specific implementations in the codebase.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["App Configuration"]
        B["File System Access"]
        C["Markdown Editing"]
        D["State Management"]
    end

    subgraph "Code Entity Space"
        A --> ConfigProvider["ConfigProvider<br>(source/app/service-providers/config)"]
        B --> FSAL["FSAL<br>(source/app/service-providers/fsal)"]
        C --> CodeMirror["CodeMirror 6<br>(source/common/modules/markdown-editor)"]
        D --> Pinia["Pinia Stores<br>(source/pinia)"]
    end
    
    FSAL --> AnyDescriptor["AnyDescriptor Type Hierarchy<br>(source/types/fsal.ts)"]
    ConfigProvider --> DataJSON["data.json Constants<br>(source/common/data.json)"]
```
Sources: [package.json:48-153](), [tsconfig.json:20-25](), [webpack.main.config.js:45-52]()

## Build System & CI/CD

Zettlr's build pipeline uses **Webpack** for bundling, **Electron Forge** for packaging, and **Electron Builder** for distribution.

### Build Pipeline Logic
1. **Asset Generation**: The `generateAssets` hook in `forge.config.js` retrieves the Git hash and ensures Pandoc is bundled [forge.config.js:92-101]().
2. **Pandoc Bundling**: The `scripts/get-pandoc.sh` script downloads platform-specific binaries (v3.10) [scripts/get-pandoc.sh:8-16]().
3. **Main Process**: Bundled via `webpack.main.config.js` [webpack.main.config.js:1-55]().
4. **Renderer Process**: Bundled via `webpack.renderer.config.js`, using `vue-loader` for SFCs [webpack.renderer.config.js:1-64]().

For details on the CI/CD workflows and signing, see **[Build System & CI/CD Pipeline](#6.1)**.

Sources: [forge.config.js:85-146](), [webpack.main.config.js:17-55](), [webpack.renderer.config.js:37-64](), [scripts/get-pandoc.sh:1-142]()

## File Types & Data Structures

Zettlr abstracts the file system into a hierarchy of **Descriptors**. This allows the UI to interact with files without direct `fs` calls.

- **MDFileDescriptor**: Represents Markdown files with parsed metadata.
- **DirDescriptor**: Represents directories/workspaces.
- **FSAL Cache**: A persistence layer for file metadata to ensure fast startups.

For documentation on core TypeScript types and the `data.json` constants, see **[File Types & Data Structures](#6.2)**.

Sources: [tsconfig.json:1-34](), [package.json:152]()

## Testing Infrastructure

Zettlr employs a multi-tiered testing strategy:
- **Unit Tests**: Powered by Mocha and JSDOM, focusing on AST parsing, URI utilities, and the FSAL cache [package.json:35-37]().
- **GUI Tests**: A custom harness in `scripts/test-gui` allows for testing the application in a controlled development environment [package.json:37]().

**Test Execution Flow**
```mermaid
flowchart LR
    subgraph "Test Suite"
        Mocha["Mocha Runner"]
        JSDOM["JSDOM Environment"]
        TestUtils["codemirror-test-utils"]
    end

    subgraph "Target Areas"
        AST["Markdown AST Parsing"]
        FSAL["FSAL Cache Logic"]
        Search["Full-Text Search Engine"]
    end

    Mocha --> JSDOM
    Mocha --> TestUtils
    JSDOM --> AST
    TestUtils --> AST
    Mocha --> FSAL
    Mocha --> Search
```

For details on test coverage and writing new tests, see **[Testing Infrastructure](#6.3)**.

Sources: [package.json:35-37](), [CHANGELOG.md:54-55]()

## Shared UI Component Library

To maintain visual consistency across multiple windows (Main, Preferences, Stats, etc.), Zettlr uses a shared Vue component library located in `source/common/vue`.

- **Form Controls**: Standardized inputs like `TextControl`, `SelectControl`, and `TokenList`.
- **Window Chrome**: Components for the `WindowToolbar`, `WindowStatusbar`, and `SplitView` layout.
- **CodeEditor**: A wrapper around the CodeMirror 6 instance used for snippets and CSS editing.

For a catalog of available components and their props, see **[Shared Vue Component Library](#6.4)**.

Sources: [webpack.renderer.config.js:52-57](), [webpack.rules.js:33-41](), [CHANGELOG.md:47-49]()

## Contributing Guidelines

1. **AI Usage**: Contributors must be transparent about the use of LLMs in their code or documentation [CONTRIBUTING.md:151-162]().
2. **Translations**: Improvements to `*.po` files in `static/lang` are welcomed via Pull Request [CONTRIBUTING.md:113-132]().
3. **Code Style**: All code must pass the `yarn lint` check, which enforces ESLint rules and TypeScript strictness [package.json:41](), [tsconfig.json:8-15]().

Sources: [CONTRIBUTING.md:1-162](), [package.json:38-41]()

---

# Page: Build System & CI/CD Pipeline

# Build System & CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/audit.yml
- .github/workflows/build.yml
- .github/workflows/bump-transitive.yml
- .github/workflows/check.yml
- .github/workflows/i18n.yaml
- .github/workflows/lint-po.yml
- .github/workflows/update.yml
- .gitignore
- .mocharc.js
- .vscode/extensions.json
- .vscode/launch.json
- .vscode/zettlr.code-snippets
- .yarnrc.yml
- CHANGELOG.md
- electron-builder.yml
- forge.config.js
- package.json
- resources/NSIS/NSISinstallerHeader.bmp
- resources/NSIS/NSISinstallerHeader.xcf
- resources/NSIS/NSISinstallerSidebar.bmp
- resources/NSIS/NSISinstallerSidebar.xcf
- scripts/audit-report.sh
- scripts/get-pandoc.sh
- scripts/lint-po.mjs
- scripts/test-gui/.gitignore
- test/setup.js
- test/snippets.spec.ts
- tsconfig.json
- webpack.main.config.js
- webpack.renderer.config.js
- webpack.rules.js
- yarn.lock

</details>



This page documents Zettlr's build system and continuous integration/continuous delivery (CI/CD) pipeline. It explains how the application is built, packaged for different platforms, and automatically released through GitHub workflows.

## Build System Architecture

Zettlr's build system relies on a combination of modern JavaScript/TypeScript tools to transform the source code into distributable applications across multiple platforms.

**System Architecture Diagram**

```mermaid
flowchart TD
    subgraph "Build Tools"
        Webpack["Webpack\nBundler"]
        ElectronForge["Electron Forge\nPackager"]
        ElectronBuilder["Electron Builder\nInstaller Generator"]
        TypeScript["TypeScript\nCompiler"]
    end

    subgraph "Source Code"
        TSFiles["TypeScript Files"]
        VueFiles["Vue Components"]
        LessFiles["LESS Stylesheets"]
        StaticAssets["Static Assets"]
    end

    subgraph "Build Process"
        direction LR
        CompileTS["Compile\nTypeScript"]
        BundleFiles["Bundle\nFiles"]
        Package["Package\nApplication"]
        CreateInstallers["Create\nInstallers"]
    end

    subgraph "Output"
        direction TB
        MacOS["macOS (.dmg)"]
        Windows["Windows (.exe)"]
        Linux["Linux\n(.deb, .rpm, .AppImage)"]
    end

    TSFiles --> TypeScript
    VueFiles --> Webpack
    LessFiles --> Webpack
    StaticAssets --> ElectronForge
    
    TypeScript --> CompileTS
    CompileTS --> BundleFiles
    Webpack --> BundleFiles
    BundleFiles --> Package
    ElectronForge --> Package
    Package --> CreateInstallers
    ElectronBuilder --> CreateInstallers
    
    CreateInstallers --> MacOS
    CreateInstallers --> Windows
    CreateInstallers --> Linux
```

Sources: [package.json:18-32](), [forge.config.js:85-230](), [webpack.main.config.js:17-55](), [webpack.renderer.config.js:37-64]()

## Build Configuration

### Electron Forge Configuration

Electron Forge is the primary tool for packaging the Electron application. It is configured in `forge.config.js`, which defines package options, makers (for different platforms), and plugins.

| Section | Purpose |
|---------|---------|
| `packagerConfig` | Controls app identity, icons, and code signing. |
| `makers` | Defines platform-specific makers (deb, rpm, zip). |
| `plugins` | Configures Webpack and Fuses. |
| `hooks` | Defines lifecycle hooks such as `generateAssets` and `postMake`. |

The `generateAssets` hook in `forge.config.js` is critical for environment setup, such as setting `process.env.BUNDLE_FSEVENTS` based on the target platform and triggering the Pandoc download script.

Sources: [forge.config.js:86-146](), [forge.config.js:147-230]()

### Webpack Configuration

Webpack bundles the application code for both the main and renderer processes:

1.  **Main Process** (`webpack.main.config.js`):
    *   Entry point: `./source/main.ts` [webpack.main.config.js:19-19]()
    *   Uses `CopyWebpackPlugin` to move static assets like `tutorial`, `dict`, `csl-locales`, and `lua-filter` into the build directory [webpack.main.config.js:23-38]().
    *   Excludes `fsevents` on non-macOS platforms via the `externals` configuration to prevent runtime errors [webpack.main.config.js:8-15]().

2.  **Renderer Process** (`webpack.renderer.config.js`):
    *   Utilizes `VueLoaderPlugin` to process `.vue` files [webpack.renderer.config.js:7-9]().
    *   Configures `less-loader` for styling [webpack.renderer.config.js:26-35]().
    *   Disables source maps in production to reduce bundle size [webpack.renderer.config.js:45-45]().

Sources: [webpack.main.config.js:1-55](), [webpack.renderer.config.js:1-64]()

### TypeScript Configuration

TypeScript is configured in `tsconfig.json` with a target of `ES2024` [tsconfig.json:3-3](). It uses path aliases (e.g., `@common/*`, `@providers/*`) to simplify imports [tsconfig.json:20-25]().

Sources: [tsconfig.json:1-34]()

## Build Commands

Zettlr provides several npm scripts in `package.json` for building and packaging:

| Command | Action |
|---------|--------|
| `yarn start` | Runs development mode using `scripts/test-gui/index.mjs`. |
| `yarn package` | Packages the app for the current platform using `electron-forge package`. |
| `yarn package:[platform]-[arch]` | Packages for specific targets (e.g., `package:mac-arm`). |
| `yarn release:[platform]-[arch]` | Creates installers using `electron-builder` with prepackaged artifacts. |

Sources: [package.json:18-32]()

## CI/CD Pipeline

Zettlr uses GitHub Actions to automate the build, test, and release process.

**CI/CD Workflow Data Flow**

```mermaid
flowchart TD
    Trigger["GitHub Event\n(Push/Schedule/Manual)"] --> Preflight["Preflight Job\n(check.yml)"]
    Preflight --> Verify["Verify Version\n(build.yml:verify_version)"]
    
    subgraph "Platform Builders"
        Verify --> WinBuild["build_win_x64\n(Windows Runner)"]
        Verify --> MacBuild["build_mac\n(macOS Runner)"]
        Verify --> LinuxBuild["build_linux\n(Ubuntu Runner)"]
    end

    WinBuild --> SignWin["Azure Trusted Signing"]
    MacBuild --> SignMac["Apple Notarization\n(add-osx-cert.sh)"]

    SignWin --> ReleaseJob["release_draft\n(Ubuntu Runner)"]
    SignMac --> ReleaseJob
    LinuxBuild --> ReleaseJob

    ReleaseJob --> Checksums["Generate SHA-256"]
    Checksums --> |"master/release-candidate"| GHR["GitHub Release Draft"]
    Checksums --> |"develop"| Nightly["Nightly Server"]
```

Sources: [.github/workflows/build.yml:1-120](), [.github/workflows/build.yml:127-161](), [.github/workflows/build.yml:169-260](), [.github/workflows/build.yml:365-485]()

### Main Build Workflow (`build.yml`)

The main build workflow is responsible for creating nightly builds and regular releases. It triggers on `workflow_dispatch` or a weekly `cron` schedule [build.yml:55-59]().

*   **Preflight**: Runs `check.yml` to ensure linting and tests pass [build.yml:87-89]().
*   **Verify Version**: Ensures the `package.json` version does not already exist as a git tag before proceeding with a release [build.yml:111-117]().
*   **Platform Builds**:
    *   **Windows**: Uses Azure Trusted Signing for binaries [electron-builder.yml:52-57]().
    *   **macOS**: Performs code signing and notarization [build.yml:26-27]().
    *   **Linux**: Generates AppImage, deb, and rpm packages [electron-builder.yml:61-63]().

Sources: [.github/workflows/build.yml:1-486](), [electron-builder.yml:1-100]()

### Specialized Workflows

1.  **Audit** (`audit.yml`): Runs `yarn npm audit` on every `yarn.lock` change and reports results to Discord [audit.yml:1-55]().
2.  **i18n** (`i18n.yaml`): Automatically refreshes Gettext PO files every Tuesday and opens a Pull Request to `develop` [i18n.yaml:1-63]().
3.  **Check** (`check.yml`): Executes `yarn lint` and `yarn test` to ensure code quality [package.json:36-41]().

Sources: [.github/workflows/audit.yml:1-55](), [.github/workflows/i18n.yaml:1-63]()

## Pandoc Bundling Script

Zettlr bundles a specific version of Pandoc (currently `3.10`) to ensure export reliability [scripts/get-pandoc.sh:8-8]().

**Pandoc Retrieval Logic**

```mermaid
flowchart TD
    Forge["forge.config.js\ngenerateAssets"] --> DownloadFn["downloadPandoc()"]
    DownloadFn --> Script["scripts/get-pandoc.sh"]
    Script --> PlatformCheck{"Check Platform\n& Arch"}
    PlatformCheck --> |"win32/x64"| WinURL["PANDOC_WIN32_X64"]
    PlatformCheck --> |"darwin/arm"| MacURL["PANDOC_MACOS_ARM"]
    Script --> Curl["curl -sL"]
    Curl --> Extract["unzip / tar"]
    Extract --> Rename["Move to\npandoc-platform-arch"]
```

Sources: [forge.config.js:16-57](), [scripts/get-pandoc.sh:1-142]()

The `downloadPandoc` function in `forge.config.js` spawns the shell script, which handles downloading the correct archive from GitHub and extracting the binary to the `resources` directory [forge.config.js:28-32](). The binary is then renamed to a platform-specific name (e.g., `pandoc-win32-x64.exe`) before being copied to the final resource location [forge.config.js:125-141]().

Sources: [forge.config.js:117-145](), [scripts/get-pandoc.sh:99-136]()

---

# Page: File Types & Data Structures

# File Types & Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- eslint.config.mjs
- source/app/service-providers/documents/document-tree/document-tree-branch.ts
- source/app/service-providers/documents/document-tree/document-tree-leaf.ts
- source/app/service-providers/documents/document-tree/document-tree.ts
- source/app/service-providers/documents/document-tree/index.ts
- source/app/service-providers/documents/document-tree/tab-manager.ts
- source/app/service-providers/fsal/fsal-attachment.ts
- source/app/service-providers/fsal/fsal-cache.ts
- source/app/service-providers/fsal/fsal-code-file.ts
- source/app/service-providers/fsal/fsal-directory.ts
- source/app/service-providers/fsal/fsal-file.ts
- source/app/service-providers/fsal/fsal-watchdog.ts
- source/app/service-providers/fsal/index.ts
- source/common/data.json
- source/types/common/documents.ts
- source/types/common/fsal.ts
- test/document-tree.spec.ts

</details>



## Purpose and Scope

This page documents the file types supported by Zettlr and the core TypeScript data structures used to represent them. It details the File System Abstraction Layer (FSAL) descriptors, the hierarchical Document Tree structures, and the centralized constants used for file type identification.

## File System Descriptors

Zettlr abstracts all filesystem entities into typed descriptors. These interfaces ensure that both the Main and Renderer processes have a consistent view of file metadata without necessarily loading full file contents into memory.

### The Descriptor Hierarchy

All descriptors extend the base `FSMetaInfo` interface [source/types/common/fsal.ts:38-46]().

| Type | Interface | Description |
| :--- | :--- | :--- |
| **Directory** | `DirDescriptor` | Represents a folder, including `.ztr-directory` settings [source/types/common/fsal.ts:72-79](). |
| **Markdown** | `MDFileDescriptor` | Represents `.md`, `.markdown`, etc. Includes Zettelkasten metadata like IDs and tags [source/types/common/fsal.ts:84-98](). |
| **Code** | `CodeFileDescriptor` | Represents source files like `.tex` or `.yml`. Focuses on linefeed and BOM preservation [source/types/common/fsal.ts:103-108](). |
| **Other** | `OtherFileDescriptor` | Catch-all for attachments (images, PDFs) where only metadata is tracked [source/types/common/fsal.ts:113-116](). |

### Descriptor Data Flow (Code Entity Space)

The following diagram shows how the `FSAL` service transforms raw disk data into these TypeScript entities.

```mermaid
graph TD
    subgraph "Node.js FS Space"
        Disk["Disk (fs.Stats)"]
    end

    subgraph "FSAL Service Provider"
        FSAL["FSAL.getDescriptorFor()"]
        Parser["file-parser.ts"]
        DirParser["fsal-directory.ts:parse()"]
    end

    subgraph "Code Entity Space"
        MD["MDFileDescriptor"]
        Code["CodeFileDescriptor"]
        Dir["DirDescriptor"]
    end

    Disk --> FSAL
    FSAL -- "Markdown extensions" --> Parser
    FSAL -- "Code extensions" --> CodeParser["fsal-code-file.ts:parse()"]
    FSAL -- "Is Directory" --> DirParser

    Parser --> MD
    CodeParser --> Code
    DirParser --> Dir
```

Sources:
- [source/app/service-providers/fsal/index.ts:102-119]()
- [source/app/service-providers/fsal/fsal-directory.ts:134-165]()
- [source/app/service-providers/fsal/fsal-file.ts:52-122]()
- [source/app/service-providers/fsal/fsal-code-file.ts:51-102]()

## Document Tree & Tab Management

While FSAL descriptors represent files on disk, the `DocumentTree` represents the state of the UI (open tabs and split panes).

### Tree Components
- **DocumentTree**: The root container for a specific window's editor state [source/app/service-providers/documents/document-tree/document-tree.ts]().
- **DTBranch**: A node that splits the view either `horizontal` or `vertical` [source/types/common/documents.ts:50-71]().
- **DTLeaf**: A terminal node containing a `TabManager` [source/app/service-providers/documents/document-tree/document-tree-leaf.ts:26-31]().
- **TabManager**: Manages the list of `OpenDocument` objects, tracking which is active and which are pinned [source/app/service-providers/documents/document-tree/tab-manager.ts:24-35]().

### UI Structure Mapping

```mermaid
graph TD
    subgraph "Renderer UI (Vue)"
        App["App.vue"]
        Split["SplitView.vue"]
        Editor["CodeMirror Editor"]
    end

    subgraph "Document Logic (Main Process)"
        Tree["DocumentTree"]
        Branch["DTBranch (direction: 'vertical')"]
        LeafA["DTLeaf (id: UUID-1)"]
        LeafB["DTLeaf (id: UUID-2)"]
        TabMan["TabManager"]
    end

    App --> Tree
    Split --> Branch
    Branch --> LeafA
    Branch --> LeafB
    LeafA --> TabMan
    TabMan -- "activeFile" --> Editor
```

Sources:
- [source/app/service-providers/documents/document-tree/document-tree-leaf.ts:109-150]()
- [source/app/service-providers/documents/document-tree/tab-manager.ts:54-73]()
- [source/types/common/documents.ts:36-71]()

## FSAL Cache Persistence

To optimize boot times, Zettlr uses `FSALCache` to shard descriptor metadata. This prevents the application from having to re-parse thousands of Markdown files for tags and IDs on every launch.

- **Sharding**: Keys (file paths) are hashed to determine which shard file they belong to [source/app/service-providers/fsal/fsal-cache.ts:203-213]().
- **Invalidation**: The cache is cleared if a new version is detected or the `--clear-cache` flag is passed [source/app/service-providers/fsal/index.ts:126-137]().
- **Cleanup**: During `persist()`, keys that were not accessed during the session are pruned to keep the cache lean [source/app/service-providers/fsal/fsal-cache.ts:145-155]().

Sources:
- [source/app/service-providers/fsal/fsal-cache.ts:29-54]()
- [source/app/service-providers/fsal/index.ts:85-86]()

## Supported Formats & Constants

The `data.json` file serves as the single source of truth for Pandoc-compatible import formats.

| Category | Data Location | Usage |
| :--- | :--- | :--- |
| **Import Files** | `import_files` | Populates the "Import" dialog and defines extensions Pandoc can handle [source/common/data.json:2-26](). |
| **Markdown Ext** | `hasMarkdownExt` | Utility function used by FSAL to route files to the Markdown parser [source/app/service-providers/fsal/index.ts:37](). |
| **Code Ext** | `hasCodeExt` | Utility function used to identify files for the Code parser [source/app/service-providers/fsal/index.ts:37](). |

Sources:
- [source/common/data.json:1-27]()
- [source/app/service-providers/fsal/index.ts:37-38]()

## Directory Settings (.ztr-directory)

Directories can store persistent metadata in a hidden `.ztr-directory` JSON file.

- **Settings Template**: Includes sorting methods (`name-up`, `time-down`, etc.), custom icons, and colors [source/app/service-providers/fsal/fsal-directory.ts:27-32]().
- **Project Settings**: If a directory is marked as a project, it stores export profiles, CSL styles, and a sorted list of included files [source/app/service-providers/fsal/fsal-directory.ts:37-47]().
- **Persistence**: Settings are only written to disk if they deviate from the default template [source/app/service-providers/fsal/fsal-directory.ts:67-80]().

Sources:
- [source/app/service-providers/fsal/fsal-directory.ts:27-47]()
- [source/types/common/fsal.ts:50-67]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .mocharc.js
- .vscode/extensions.json
- .vscode/launch.json
- .vscode/zettlr.code-snippets
- scripts/console-colour.mjs
- scripts/test-gui/.gitignore
- scripts/test-gui/copy-folder.mjs
- scripts/test-gui/index.mjs
- scripts/test-gui/make-config.mjs
- scripts/test-gui/test-config.example.yml
- scripts/update-citation.mjs
- scripts/update-csl.mjs
- source/app/service-providers/commands/rename-tag.ts
- source/app/util/custom-protocols.ts
- source/app/util/resolve-timespan-ms.ts
- source/common/modules/markdown-editor/table-editor/commands/tables.ts
- source/common/modules/markdown-utils/markdown-ast/generic-text-node.ts
- source/common/modules/markdown-utils/markdown-ast/get-whitespace-before-node.ts
- source/common/modules/markdown-utils/markdown-ast/parse-table-node.ts
- source/common/util/build-pipe-markdown-table.ts
- source/common/util/make-valid-uri.ts
- source/common/util/replace-links.ts
- source/common/util/replace-tags.ts
- test/build-pipe-table.spec.ts
- test/make-valid-uri.spec.ts
- test/markdown-to-ast.spec.ts
- test/replace-links.spec.ts
- test/replace-tags.spec.ts
- test/setup.js
- test/snippets.spec.ts

</details>



Zettlr's testing infrastructure is designed to ensure the reliability of its core logic, from low-level URI utilities to complex Markdown AST parsing and GUI interactions. The suite is divided into headless unit tests powered by **Mocha** and **JSDOM**, and a dedicated **GUI test harness** for manual and automated interface verification.

## Test Environment Setup

The test environment is configured to emulate a browser-like environment within Node.js, which is necessary for testing Vue components and browser-specific APIs (like `navigator`).

### Mocha & JSDOM Integration
Zettlr uses Mocha as the test runner, configured via `.mocharc.js` [ .mocharc.js:1-8](). The setup includes:
*   **ts-node/tsx**: For direct execution of TypeScript test files.
*   **JSDOM**: Initialized in `test/setup.js` to provide `global.window`, `global.document`, and `global.navigator` [test/setup.js:21-63]().
*   **Mocks**: Core application objects like `window.config` and `navigator.clipboard` are mocked to allow state persistence during tests [test/setup.js:37-53]().

### Visual Studio Code Integration
The repository includes a launch configuration for debugging tests directly within VS Code. The "Run Tests For Current File" configuration uses `_mocha` with `ts-node/register` to execute the currently active spec file [.vscode/launch.json:25-35]().

Sources: [ .mocharc.js:1-8](), [test/setup.js:1-67](), [.vscode/launch.json:25-35]()

## Unit Test Coverage Areas

The unit tests focus on critical data processing modules where correctness is paramount.

### Markdown AST & Table Parsing
The system tests the conversion of Markdown strings into Zettlr's custom Abstract Syntax Tree (AST).
*   **Table Parsing**: Tests verify that `parseTableNode` correctly identifies GFM pipe tables and grid tables, handles alignment (`:---`, `:--:`, `---:`), and manages "hidden" cells or ambiguous markup [source/common/modules/markdown-utils/markdown-ast/parse-table-node.ts:44-125]().
*   **Document Structure**: `markdown-to-ast.spec.ts` validates that headers, paragraphs, and emphasis (italics/bold) are correctly nested within the `Document` node [test/markdown-to-ast.spec.ts:111-166]().

### URI & Path Utilities
The `makeValidUri` utility is heavily tested to ensure that various input formats (absolute paths, relative paths, URLs, network shares) are normalized correctly for the application's `safe-file` protocol [source/common/util/make-valid-uri.ts:34-182]().

| Input Example | Expected Result (Normalized) | Logic |
| :--- | :--- | :--- |
| `github.com` | `https://github.com/` | Assumes HTTPS for domain-like strings |
| `/home/user/doc.md` | `safe-file:///home/user/doc.md` | Prepends custom protocol |
| `//shared-host/file` | `safe-file:////shared-host/file` | Handles network shares |
| `./relative.md` | `safe-file://[BASE]/relative.md` | Resolves against workspace base |

### Tag and Link Replacement
Tests in `replace-tags.spec.ts` and `replace-links.spec.ts` ensure that renaming tags or updating file links across the entire library does not corrupt the document content or metadata [test/replace-tags.spec.ts:1-10](), [test/replace-links.spec.ts:1-10]().

Sources: [source/common/modules/markdown-utils/markdown-ast/parse-table-node.ts:1-166](), [test/markdown-to-ast.spec.ts:1-166](), [source/common/util/make-valid-uri.ts:1-182](), [test/make-valid-uri.spec.ts:1-57]()

## GUI Test Harness

Zettlr includes a specialized script for testing the full Graphical User Interface in a controlled environment.

### Scripts and Preparation
The GUI test harness is located in `scripts/test-gui/index.mjs`. It automates the creation of a "sandbox" for the application [scripts/test-gui/index.mjs:1-10]().

1.  **Environment Cleaning**: If the `--clean` flag is passed, the script deletes existing test configurations in `resources/test-cfg` and the test directory in `resources/test` [scripts/test-gui/index.mjs:37-48]().
2.  **Configuration Injection**: It generates a `config.json` based on `test-config.yml` (or `test-config.example.yml`), pre-filling it with paths to the test workspaces and open files [scripts/test-gui/index.mjs:96-112]().
3.  **App Spawning**: It launches the application using `electron-forge start`, passing a custom `--data-dir` to ensure the main Zettlr installation's settings are not affected [scripts/test-gui/index.mjs:120-144]().

### GUI Test Flow
The following diagram illustrates how the test script prepares the environment before launching the Electron process.

**GUI Test Environment Initialization**
```mermaid
graph TD
    subgraph "Host Process"
        START["test-gui/index.mjs"] --> CLEAN{"--clean flag?"}
        CLEAN -- "Yes" --> NUKE["rimraf resources/test & resources/test-cfg"]
        NUKE --> COPY["copyFolder() resources/test"]
        CLEAN -- "No" --> SPAWN["startApp()"]
        COPY --> MKCFG["makeConfig() from test-config.yml"]
        MKCFG --> WRITE["fs.writeFile config.json"]
        WRITE --> SPAWN
    end

    subgraph "Electron Process"
        SPAWN --> FORGE["electron-forge start"]
        FORGE --> DATA_DIR["--data-dir=resources/test-cfg"]
        DATA_DIR --> APP["Zettlr Main Process"]
    end
```

Sources: [scripts/test-gui/index.mjs:1-145](), [scripts/test-gui/make-config.mjs:1-10](), [scripts/test-gui/copy-folder.mjs:1-10]()

## Testing Infrastructure Components

The infrastructure relies on several specialized utilities to bridge the gap between raw file data and application state.

### Code Entity Association

This table maps testing concepts to specific code entities within the Zettlr repository.

| System Name | Code Entity / File Path | Role |
| :--- | :--- | :--- |
| **Protocol Handler** | `registerCustomProtocols` [source/app/util/custom-protocols.ts:51]() | Handles `safe-file://` requests during GUI tests. |
| **AST Generator** | `markdownToAST` [test/markdown-to-ast.spec.ts:16]() | Primary entry point for unit testing Markdown parsing. |
| **Table Builder** | `buildPipeMarkdownTable` [source/common/util/build-pipe-markdown-table.ts:1]() | Utility tested for regenerating Markdown from AST. |
| **Mock Browser** | `mockBrowser` [test/setup.js:21]() | Injects JSDOM into the Node global scope. |
| **Test Launcher** | `startApp` [scripts/test-gui/index.mjs:120]() | Spawns the Electron process with test arguments. |

**Data Flow: From Markdown Source to AST Verification**
```mermaid
flowchart LR
    SRC["Markdown String"] --> PARSE["markdownToAST()"]
    PARSE --> LEZER["Lezer Parser"]
    LEZER --> TABLE["parseTableNode()"]
    TABLE --> AST["ASTNode Object"]
    AST --> ASSERT["deepStrictEqual()"]
    EXPECT["Expected ASTNode"] --> ASSERT
```

Sources: [source/app/util/custom-protocols.ts:51-111](), [test/markdown-to-ast.spec.ts:15-166](), [test/setup.js:21-64](), [scripts/test-gui/index.mjs:120-145]()

---

# Page: Shared Vue Component Library

# Shared Vue Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/common/i18n-main.ts
- source/common/i18n-renderer.ts
- source/common/modules/markdown-editor/autocomplete/snippets.ts
- source/common/modules/markdown-editor/commands/lists.ts
- source/common/modules/markdown-editor/commands/markdown.ts
- source/common/modules/markdown-editor/commands/transforms/curl-quotes.ts
- source/common/modules/markdown-editor/context-menu/transform-items.ts
- source/common/modules/markdown-editor/keymaps/default.ts
- source/common/modules/markdown-utils/plain-link-highlighter.ts
- source/common/modules/markdown-utils/snippets-syntax-extension.ts
- source/common/modules/window-register/assets/application-menu.css
- source/common/modules/window-register/index.ts
- source/common/regular-expressions.ts
- source/common/vue/CodeEditor.vue
- source/common/vue/LoadingSpinner.vue
- source/common/vue/PopoverWrapper.vue
- source/common/vue/TabBar.vue
- source/common/vue/form/elements/ButtonControl.vue
- source/common/vue/form/elements/CheckboxControl.vue
- source/common/vue/form/elements/ColorControl.vue
- source/common/vue/form/elements/FileControl.vue
- source/common/vue/form/elements/NumberControl.vue
- source/common/vue/form/elements/RadioControl.vue
- source/common/vue/form/elements/SelectControl.vue
- source/common/vue/form/elements/SelectableList.vue
- source/common/vue/form/elements/ShortcutChooser.vue
- source/common/vue/form/elements/SwitchControl.vue
- source/common/vue/form/elements/TextControl.vue
- source/common/vue/form/elements/ThemeSelector.vue
- source/common/vue/form/elements/TimeControl.vue
- source/common/vue/form/elements/TokenList.vue
- source/common/vue/window/SplitView.vue
- source/common/vue/window/WindowChrome.vue
- source/common/vue/window/WindowMenubar.vue
- source/common/vue/window/WindowStatusbar.vue
- source/common/vue/window/WindowTabbar.vue
- source/common/vue/window/WindowTitlebar.vue
- source/common/vue/window/WindowToolbar.vue
- source/common/vue/window/toolbar-controls/ButtonControl.vue
- source/common/vue/window/toolbar-controls/RingProgress.vue
- source/common/vue/window/toolbar-controls/RingProgressButton.vue
- source/common/vue/window/toolbar-controls/SearchControl.vue
- source/common/vue/window/toolbar-controls/SpacerControl.vue
- source/common/vue/window/toolbar-controls/TextControl.vue
- source/common/vue/window/toolbar-controls/ThreeWayToggle.vue
- source/common/vue/window/toolbar-controls/ToggleControl.vue
- source/win-assets/FilterTab.vue
- source/win-log-viewer/App.vue
- source/win-log-viewer/LogMessage.vue
- test/localise-number.spec.ts
- test/transform-selected-text/curl-quotes.spec.ts

</details>



The Shared Vue Component Library, located primarily in `source/common/vue`, provides a unified set of UI elements used across all of Zettlr's renderer processes. This includes high-level window framing (Chrome), complex layout managers (SplitView), and specialized form controls. By centralizing these components, Zettlr ensures visual and functional consistency between the main editor, preferences, and utility windows like the Log Viewer or Assets Manager.

## Window Chrome & Layout

The window architecture is managed by a hierarchy of "Chrome" components that handle titlebars, menubars, toolbars, and statusbars.

### WindowChrome
`WindowChrome.vue` acts as the master layout wrapper for every window in the application [source/common/vue/window/WindowChrome.vue:2-52](). It conditionally renders sub-components based on the platform and configuration:
*   **WindowTitlebar**: Displayed on macOS and Windows (or Linux without native appearance) [source/common/vue/window/WindowChrome.vue:136-144]().
*   **WindowMenubar**: Displayed on Windows and Linux (non-native) to provide a custom-styled application menu [source/common/vue/window/WindowChrome.vue:146-158]().
*   **WindowToolbar**: A flexible area for command buttons, search fields, and progress indicators [source/common/vue/window/WindowChrome.vue:21-29]().
*   **WindowStatusbar**: Positioned at the bottom for informational controls [source/common/vue/window/WindowChrome.vue:47-51]().

### WindowToolbar & Controls
The toolbar is a scrollable container for `ToolbarControl` items [source/common/vue/window/WindowToolbar.vue:2-94](). It supports several specialized control types defined in `source/common/vue/window/toolbar-controls/`:
*   **ButtonControl**: Standard clickable icons [source/common/vue/window/WindowToolbar.vue:25-32]().
*   **ToggleControl / ThreeWayToggle**: For binary or ternary state switching [source/common/vue/window/WindowToolbar.vue:33-47]().
*   **SearchControl**: An integrated search input that emits `search` events [source/common/vue/window/WindowToolbar.vue:56-62]().
*   **IrisIndicator**: A specialized control for displaying the status of long-running tasks (LRT) [source/common/vue/window/WindowToolbar.vue:74-84]().

### SplitView
The `SplitView.vue` component implements a resizable dual-pane layout [source/common/vue/window/SplitView.vue:2-29](). It uses a `ResizeObserver` to maintain proportional widths when the window is resized [source/common/vue/window/SplitView.vue:72-76](). It supports programmatically hiding panes via `hideView(1|2)` and `unhide()` [source/common/vue/window/SplitView.vue:172-204]().

### Window Component Hierarchy
This diagram illustrates how the WindowChrome orchestrates the various functional areas of a Zettlr window.

```mermaid
graph TD
    subgraph "Window Space"
        WC["WindowChrome.vue"]
    end

    subgraph "Chrome Components"
        WTB["WindowTitlebar.vue"]
        WMB["WindowMenubar.vue"]
        WT["WindowToolbar.vue"]
        WSB["WindowStatusbar.vue"]
    end

    subgraph "Content Space"
        SV["SplitView.vue"]
        SL["slot: default"]
    end

    WC --> WTB
    WC --> WMB
    WC --> WT
    WC --> WSB
    WC --> SL
    SL --> SV
    
    WT --> BC["ButtonControl.vue"]
    WT --> SC["SearchControl.vue"]
    WT --> TC["ToggleControl.vue"]
    WT --> IR["IrisIndicator.vue"]
```
Sources: [source/common/vue/window/WindowChrome.vue:12-51](), [source/common/vue/window/WindowToolbar.vue:24-85]()

## Form Controls

Zettlr uses a custom set of form elements designed to match the application's theme across different operating systems.

| Component | Description | Key Features |
| :--- | :--- | :--- |
| `TextControl` | Standard text input | Supports search icons, reset buttons, and autofocus [source/common/vue/form/elements/TextControl.vue:2-39](). |
| `SelectableList` | A list of items where one can be selected | Supports icons, info strings (with error states), and an editable mode with add/remove buttons [source/common/vue/form/elements/SelectableList.vue:84-91](). |
| `PopoverWrapper` | Floating UI container | Uses Vue `Teleport` to attach to the body and dynamically calculates placement (above/below/left/right) based on available screen space [source/common/vue/PopoverWrapper.vue:2-12](), [source/common/vue/PopoverWrapper.vue:203-206](). |
| `CheckboxControl` | Binary toggle | Standard checkbox implementation. |
| `SelectControl` | Dropdown menu | Standard select implementation. |

### Data Flow in Form Controls
Form controls generally follow the standard Vue `v-model` pattern (`modelValue` prop and `update:modelValue` event).

```mermaid
sequenceDiagram
    participant P as Parent Component
    participant TC as TextControl.vue
    participant I as HTMLInputElement

    P->>TC: props: modelValue="Initial"
    TC->>I: v-model="inputValue"
    Note over I: User types "New Text"
    I->>TC: input event
    TC->>P: emit("update:modelValue", "New Text")
    P->>TC: props: modelValue="New Text" (via watch)
    Note over TC: watch updates local inputValue
```
Sources: [source/common/vue/form/elements/TextControl.vue:59-86]()

## CodeEditor Wrapper

While the main window uses a highly complex CodeMirror 6 implementation, the `CodeEditor.vue` component provides a lightweight wrapper for smaller editing tasks, such as editing snippets, CSS, or YAML frontmatter [source/common/vue/CodeEditor.vue:17-19]().

### Implementation Details
*   **Instance Management**: The CodeMirror `EditorView` is instantiated outside the Vue reactive proxy to prevent performance issues and conflicts [source/common/vue/CodeEditor.vue:59]().
*   **Language Support**: Supports `yaml`, `css`, `lua`, and `markdown-snippets` [source/common/vue/CodeEditor.vue:50]().
*   **Extensions**: Includes a subset of the main editor's features, such as `lineNumbers`, `history`, `highlightWhitespace`, and `darkMode` [source/common/vue/CodeEditor.vue:76-107]().
*   **State Sync**: Updates the parent component via `update:modelValue` whenever the document changes [source/common/vue/CodeEditor.vue:100-106]().

### Snippets Integration
The `CodeEditor` can be configured with the `snippetSyntaxExtension` and a specialized `markdownParser` when in `markdown-snippets` mode [source/common/vue/CodeEditor.vue:121-134](). This allows users to see syntax highlighting for tabstops (e.g., `${1:placeholder}`) while defining snippets.

Sources: [source/common/vue/CodeEditor.vue:66-141](), [source/common/modules/markdown-editor/autocomplete/snippets.ts:61-85]()

## Internationalization (i18n)

The component library integrates with the `i18n-renderer` to provide localized strings. Components use the `trans()` function to retrieve translations from the loaded GetText PO files [source/common/i18n-main.ts:77-85]().

*   **Main Process**: `loadData` parses the `.po` file and handles IPC requests from renderers [source/common/i18n-main.ts:30-44]().
*   **Renderer Process**: Components call `trans(msgid)` which looks up the translation in the data provided by the main process [source/common/i18n-main.ts:54-66]().

Sources: [source/common/i18n-main.ts:1-86]()

---

# Page: Secondary Windows & Utility UIs

# Secondary Windows & Utility UIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/util/environment-check.ts
- source/app/util/get-program-version.ts
- source/win-about/App.vue
- source/win-about/Debug-Tab.vue
- source/win-about/Font-License-Tab.vue
- source/win-about/General-Tab.vue
- source/win-about/License-Tab.vue
- source/win-about/Projects-Tab.vue
- source/win-about/Sponsors-Tab.vue
- source/win-about/assets/pandoc.svg
- source/win-about/index.ts
- source/win-assets/App.vue
- source/win-assets/CustomCSS.vue
- source/win-assets/DefaultsTab.vue
- source/win-assets/SnippetsTab.vue
- source/win-assets/index.ts
- source/win-error/index.ts
- source/win-log-viewer/index.ts
- source/win-paste-image/index.ts
- source/win-preferences/App.vue
- source/win-preferences/index.ts
- source/win-print/index.ts
- source/win-project-properties/App.vue
- source/win-project-properties/index.ts
- source/win-stats/index.ts
- source/win-tag-manager/App.vue
- source/win-tag-manager/index.ts
- source/win-update/index.ts

</details>



Zettlr utilizes a multi-window architecture to offload complex configuration, management, and visualization tasks from the main editor interface. These secondary windows are independent Electron renderer processes coordinated by the main process's `WindowProvider`.

## Overview of Secondary Windows

Secondary windows are typically instantiated via factory functions in the `WindowProvider` and communicate with the main process using specialized IPC channels (e.g., `assets-provider`, `css-provider`).

### Configuration & Asset Management
These windows manage the application's behavior and external resources.
*   **Preferences**: A schema-driven interface for global application settings. For details, see [Preferences & Configuration](#7.1).
*   **Assets Manager**: Central hub for managing Pandoc profiles, Snippets, Lua filters, and Custom CSS. For details, see [Assets Manager, Tag Manager & Stats Window](#7.2).
*   **Project Properties**: Manages directory-specific settings like CSL styles, LaTeX templates, and export file ordering [source/win-project-properties/App.vue:1-145]().

### Metadata & Analytics
*   **Tag Manager**: Interface for assigning colors and descriptions to tags, and viewing tag frequency (IDF) [source/win-tag-manager/App.vue:25-116]().
*   **Statistics**: Provides visualizations of writing progress, including calendar views and file system analytics. For details, see [Assets Manager, Tag Manager & Stats Window](#7.2).

### Utility & System UIs
*   **About Window**: Displays version information, build dependencies (Node.js, Electron, Chrome), and helper program versions (Pandoc, Quarto, Git) [source/win-about/Debug-Tab.vue:7-34]().
*   **Print Window**: Handles the print preview and orchestration of document printing [source/win-print/index.ts:10-13]().
*   **Log Viewer**: A diagnostic tool for inspecting application logs.
*   **Update Window**: Manages the download and installation of new application versions.
*   **Paste Image**: A utility UI for handling image data from the clipboard.

## Window-to-Code Mapping

The following diagram maps the logical "Utility UIs" to their respective entry points and primary Vue components in the codebase.

### Logic to Entity Map
```mermaid
graph TD
    subgraph "Main Process (Service Providers)"
        WP["WindowProvider"]
        AP["AssetsProvider"]
        CP["ConfigProvider"]
    end

    subgraph "Renderer Processes (Utility Windows)"
        PREF["Preferences Window"] --> |"source/win-preferences/App.vue"| FB["FormBuilder"]
        ASST["Assets Manager"] --> |"source/win-assets/App.vue"| TABS["Tabs: Defaults, Snippets, CSS"]
        TAGS["Tag Manager"] --> |"source/win-tag-manager/App.vue"| TSTORE["useTagsStore"]
        PROJ["Project Properties"] --> |"source/win-project-properties/App.vue"| PSET["ProjectSettings"]
    end

    WP --> |"createWindow()"| PREF
    WP --> |"createWindow()"| ASST
    WP --> |"createWindow()"| TAGS
    WP --> |"createWindow()"| PROJ

    ASST <--> |"IPC: assets-provider"| AP
    PREF <--> |"IPC: config-provider"| CP
```
Sources: [source/win-preferences/App.vue:69-89](), [source/win-assets/App.vue:49-57](), [source/win-tag-manager/App.vue:142-144](), [source/win-project-properties/App.vue:164-174]().

## Environment & Dependency Detection

Before these windows are launched, the application performs an environment check to ensure required helper programs and directories are available.

| Category | Item | Detection Logic / Path |
| :--- | :--- | :--- |
| **Helper Programs** | Pandoc | `process.resourcesPath/pandoc` or system PATH [source/app/util/environment-check.ts:74-90]() |
| **Helper Programs** | Quarto | `getProgramVersion('quarto')` [source/app/util/environment-check.ts:94-102]() |
| **Helper Programs** | Git | `xcode-select -p` (macOS) or `getProgramVersion('git')` [source/app/util/environment-check.ts:105-129]() |
| **Directories** | User Data | `app.getPath('userData')` [source/app/util/environment-check.ts:48]() |
| **Directories** | Assets | `snippets`, `defaults`, `lua-filter` in userData [source/app/util/environment-check.ts:52-54]() |

Sources: [source/app/util/environment-check.ts:25-170]().

## System Information & Debugging

The `About` window serves as the primary interface for system diagnostics, aggregating data from the `process` object and environment variables set during the `environmentCheck`.

### Dependency Visualization
```mermaid
graph LR
    subgraph "process.versions"
        NODE["Node.js"]
        ELEC["Electron"]
        CHROME["Chrome"]
    end

    subgraph "process.env"
        PV["PANDOC_VERSION"]
        QV["QUARTO_VERSION"]
        GV["GIT_VERSION"]
    end

    subgraph "UI: Debug-Tab.vue"
        INFO["General Information"]
        DEPS["Build Dependencies"]
        HELP["Helper Programs"]
    end

    NODE --> DEPS
    ELEC --> DEPS
    CHROME --> DEPS
    PV --> HELP
    QV --> HELP
    GV --> HELP
```
Sources: [source/win-about/Debug-Tab.vue:7-46](), [source/app/util/environment-check.ts:96-125]().

## Child Pages

- **[Preferences & Configuration](#7.1)**: Details the schema-driven form generation and the `ConfigProvider`.
- **[Assets Manager, Tag Manager & Stats Window](#7.2)**: Details the management of external assets and the statistics engine.

---

# Page: Preferences & Configuration

# Preferences & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/app-service-container.ts
- source/app/service-providers/commands/open-attachment.ts
- source/app/service-providers/commands/root-open.ts
- source/app/service-providers/commands/save-image-from-clipboard.ts
- source/app/service-providers/commands/ws-sort.ts
- source/app/service-providers/config/index.ts
- source/app/service-providers/recent-docs/index.ts
- source/app/service-providers/targets/index.ts
- source/pinia/workspace-store.ts
- source/win-assets/App.vue
- source/win-assets/CustomCSS.vue
- source/win-assets/DefaultsTab.vue
- source/win-assets/SnippetsTab.vue
- source/win-preferences/App.vue
- source/win-preferences/schema/advanced.ts
- source/win-preferences/schema/appearance.ts
- source/win-preferences/schema/autocorrect.ts
- source/win-preferences/schema/citations.ts
- source/win-preferences/schema/editor.ts
- source/win-preferences/schema/file-manager.ts
- source/win-preferences/schema/general.ts
- source/win-preferences/schema/import-export.ts
- source/win-preferences/schema/spellchecking.ts
- source/win-preferences/schema/zettelkasten.ts
- source/win-project-properties/App.vue
- source/win-tag-manager/App.vue

</details>



The Preferences and Configuration system in Zettlr manages application-wide settings, persistent user data, and the visual interface for modifying these values. It is built around a centralized `ConfigProvider` service in the main process and a schema-driven, searchable Preferences window in the renderer process.

## ConfigProvider Service

The `ConfigProvider` is the central authority for all application settings [source/app/service-providers/config/index.ts:68-68](). It extends `ProviderContract` and is managed by the `AppServiceContainer` [source/app/app-service-container.ts:106-106]().

### Core Responsibilities
- **Persistence**: Manages the `config.json` file located in the user's data directory using the `PersistentDataContainer` module [source/app/service-providers/config/index.ts:115-124]().
- **Initialization**: Provides sane defaults via `getConfigTemplate()` [source/app/service-providers/config/index.ts:119-119]().
- **Validation**: Ensures configuration values adhere to defined rules before saving [source/app/service-providers/config/index.ts:18-18]().
- **Reactivity**: Broadcasts IPC messages to all windows when configuration values change so they can update their local state [source/app/service-providers/config/index.ts:23-23]().

### Configuration Life Cycle

The following diagram illustrates the initialization and update flow of the configuration system.

**ConfigProvider Data Flow**
```mermaid
graph TD
    subgraph "Main Process"
        CP["ConfigProvider"]
        PDC["PersistentDataContainer"]
        CV["config-validation.ts"]
        GCT["get-config-template.ts"]
    end

    subgraph "Renderer Process"
        CS["useConfigStore (Pinia)"]
        PW["Preferences Window"]
    end

    GCT -->|Defaults| CP
    PDC -->|Load config.json| CP
    CP -->|Validate| CV
    CP -.->|IPC: config-provider| CS
    PW -->|IPC: set-config| CP
    CP -->|Save| PDC
```
Sources: [source/app/service-providers/config/index.ts:115-150](), [source/win-preferences/App.vue:109-110]()

## Preferences Window

The Preferences window is a secondary window that provides a GUI for the `ConfigProvider`. It uses a dynamic form builder approach to handle the vast number of available settings.

### Schema-Driven UI
Instead of hard-coding forms, Zettlr uses a schema-based system where each tab (General, Editor, Zettelkasten, etc.) is defined as a `PreferencesFieldset` [source/win-preferences/App.vue:92-92]().

Key schema modules include:
- **General**: Language, autosave, and update settings [source/win-preferences/schema/general.ts:19-19]().
- **Editor**: Input modes (Normal/Vim/Emacs), rendering options, and linter toggles [source/win-preferences/schema/editor.ts:20-20]().
- **Zettelkasten**: ID generation patterns and internal link formats [source/win-preferences/schema/zettelkasten.ts:20-20]().
- **Advanced**: File treatment rules, zoom behavior, and platform-specific appearance (vibrancy/native titlebars) [source/win-preferences/schema/advanced.ts:27-27]().

### Search and Filtering
The window features a real-time search implementation in `App.vue`. It filters the `fieldsets` by checking the query against titles, help text, labels, and even option values within select/radio controls [source/win-preferences/App.vue:151-190]().

### Implementation Details
- **FormBuilder**: A recursive Vue component that renders UI controls (checkboxes, sliders, selects) based on the schema [source/win-preferences/App.vue:39-45]().
- **IPC Sync**: When a value is changed in the UI, it calls `set-config` via IPC [source/win-preferences/App.vue:243-251](), which triggers the `ConfigProvider` to update the master object and persist it to disk.

Sources: [source/win-preferences/App.vue:69-90](), [source/win-preferences/schema/editor.ts:21-37]()

## Config Validation and Templates

The system ensures stability through template-based defaults and strict validation.

### get-config-template
This utility defines the "Shape" of the Zettlr configuration. It returns a `ConfigOptions` object containing all keys required for the app to function. This acts as the fallback when a `config.json` is missing or corrupted [source/app/service-providers/config/index.ts:24-24]().

### Validation Rules
The `ConfigProvider` uses `VALIDATE_RULES` to ensure data integrity [source/app/service-providers/config/index.ts:18-18]().
- **Relaunch Guards**: Certain settings (like `appLang`, `window.vibrancy`, or `zkn.idRE`) require an application restart or cache clearing. The `ConfigProvider` tracks these in `guardOptions` and prompts the user accordingly [source/app/service-providers/config/index.ts:42-60]().

## Configuration State Machine

This diagram maps the code entities involved in changing a configuration setting from the UI to the disk.

**Configuration Update Entity Mapping**
```mermaid
sequenceDiagram
    participant UI as Preferences (App.vue)
    participant PS as useConfigStore (Pinia)
    participant IPC as ipcRenderer/ipcMain
    participant CP as ConfigProvider (Main)
    participant PDC as PersistentDataContainer

    UI->>PS: User interacts with FormBuilder
    PS->>IPC: invoke('config-provider', { command: 'set-config' })
    IPC->>CP: handle('config-provider')
    CP->>CP: validate(payload)
    CP->>CP: check guardOptions (relaunch required?)
    CP->>PDC: this._container.set(newConfig)
    PDC-->>CP: Write to config.json
    CP->>IPC: broadcastIpcMessage('config-provider')
    IPC-->>PS: Update local state in all windows
```
Sources: [source/app/service-providers/config/index.ts:138-149](), [source/win-preferences/App.vue:243-255](), [source/app/service-providers/config/index.ts:42-50]()

## Key Functions and Classes

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `ConfigProvider` | `source/app/service-providers/config/index.ts` | Main process service managing the configuration lifecycle. |
| `getConfigTemplate` | `source/app/service-providers/config/get-config-template.ts` | Provides the default configuration object structure. |
| `FormBuilder` | `source/common/vue/form/FormBuilder.vue` | Component that renders the Preferences UI from schema. |
| `useConfigStore` | `source/pinia/config.ts` | Pinia store for renderer-side configuration state. |
| `PreferencesGroups` | `source/win-preferences/schema/_preferences-groups.ts` | Enum defining the sidebar categories in Preferences. |

Sources: [source/app/service-providers/config/index.ts:68-68](), [source/win-preferences/App.vue:69-69](), [source/win-preferences/App.vue:90-90]()

---

# Page: Assets Manager, Tag Manager & Stats Window

# Assets Manager, Tag Manager & Stats Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/service-providers/stats/index.ts
- source/app/util/disambiguate-filename.ts
- source/common/util/stats.ts
- source/common/vue/form/FormBuilder.vue
- source/common/vue/form/FormField.vue
- source/common/vue/form/elements/ListControl.vue
- source/common/vue/form/elements/ProgressControl.vue
- source/common/vue/form/elements/SliderControl.vue
- source/pinia/statistics-store.ts
- source/win-assets/App.vue
- source/win-assets/CustomCSS.vue
- source/win-assets/DefaultsTab.vue
- source/win-assets/SnippetsTab.vue
- source/win-paste-image/App.vue
- source/win-preferences/App.vue
- source/win-project-properties/App.vue
- source/win-stats/App.vue
- source/win-stats/CalendarView.vue
- source/win-stats/ChartView.vue
- source/win-stats/FSALView.vue
- source/win-stats/GraphView.vue
- source/win-tag-manager/App.vue
- test/disambiguate-file.spec.ts

</details>



This page documents the secondary windows in Zettlr that provide management interfaces for application assets, metadata organization, and writing productivity analytics. These windows are built using Vue.js in the renderer process and communicate with specialized service providers in the main process via IPC.

## Assets Manager

The Assets Manager provides a unified interface for managing Snippets, Pandoc Default Files, Custom CSS, and Lua Filters. It is orchestrated by `source/win-assets/App.vue` []() and interacts with the `AssetsProvider` service.

### Tabs and Functionality

| Tab | Component | Description |
| :--- | :--- | :--- |
| **Snippets** | `SnippetsTab.vue` []() | Manages reusable text fragments with variables. Uses `CodeEditor` with `markdown-snippets` mode. |
| **Defaults** | `DefaultsTab.vue` []() | Edits Pandoc YAML default files used for exporting documents. |
| **Custom CSS** | `CustomCSS.vue` []() | Allows users to override application styling. Content is saved to `custom.css` in the user data directory. |

### Data Flow: Snippet Management
The `SnippetsTab` uses the `assets-provider` IPC channel to perform CRUD operations on snippet files stored on disk.

```mermaid
sequenceDiagram
    participant V as SnippetsTab.vue
    participant I as IPC Bridge
    participant A as AssetsProvider (Main)
    participant FS as File System

    V->>I: invoke('assets-provider', { command: 'list-snippets' })
    I->>A: handle('assets-provider')
    A->>FS: Read snippets directory
    FS-->>A: File list
    A-->>V: string[] (Snippet names)
    
    V->>V: selectItem(index)
    V->>I: invoke('assets-provider', { command: 'get-snippet', payload: { name } })
    A->>FS: Read file content
    FS-->>A: Content
    A-->>V: string (Markdown)
```
**Sources:** [source/win-assets/SnippetsTab.vue:140-181](), [source/win-assets/App.vue:1-30]()

---

## Tag Manager

The Tag Manager allows users to organize the global tag ecosystem, assign colors to specific tags, and view frequency metrics like Document Frequency (DF) and Inverse Document Frequency (IDF).

### Key Components
- **View:** `source/win-tag-manager/App.vue` []()
- **Store:** `useTagsStore` (Pinia) provides the reactive list of tags.
- **Sorting:** Supports sorting by name, color, count (frequency), and IDF [source/win-tag-manager/App.vue:170-201]().

### Tag Metrics Implementation
The window displays calculated statistics for each tag:
- **Count:** Number of files containing the tag [source/win-tag-manager/App.vue:86-88]().
- **IDF:** Inverse Document Frequency, representing how unique a tag is across the entire corpus [source/win-tag-manager/App.vue:91-93]().

**Sources:** [source/win-tag-manager/App.vue:142-170]()

---

## Statistics Window

The Statistics window provides visual analytics of the user's writing habits and the File System Abstraction Layer (FSAL) state. It is powered by the `StatsProvider` in the main process and the `useStatisticsStore` in the renderer.

### StatsProvider (Main Process)
The `StatsProvider` persists data in `stats.json` within the user data directory [source/app/service-providers/stats/index.ts:51-52](). It tracks:
- `wordCount`: Daily word count increments.
- `charCount`: Daily character count increments.
- `pomodoros`: Completed Pomodoro sessions [source/app/service-providers/stats/index.ts:27-31]().

### Visualizations (Renderer Process)

#### 1. ChartView (Word Count Trends)
Displays a bar chart comparing the current week's word counts against the averages of the current and previous years [source/win-stats/ChartView.vue:118-154]().

#### 2. CalendarView (Activity Heatmap)
Renders a GitHub-style heatmap. It uses a logarithmic scale to determine color percentiles, smoothing out outliers [source/win-stats/CalendarView.vue:186-203]().

#### 3. GraphView (Zettelkasten Links)
A D3.js-powered force-directed graph representing the connections between Markdown files [source/win-stats/GraphView.vue:85-112]().

#### 4. FSALView (Corpus Analytics)
Provides a "Box-Plot" visualization of file sizes (words/characters) across the entire workspace, showing the 68% and 95% intervals [source/win-stats/FSALView.vue:58-111]().

### System Entity Mapping

```mermaid
graph TD
    subgraph "Main Process"
        SP["StatsProvider (source/app/service-providers/stats/index.ts)"]
        PD["PersistentDataContainer (stats.json)"]
    end

    subgraph "Renderer Process (Stats Window)"
        Store["useStatisticsStore (source/pinia/statistics-store.ts)"]
        CV["CalendarView.vue"]
        GV["GraphView.vue"]
        FV["FSALView.vue"]
    end

    SP -->|Persists| PD
    SP -->|IPC: stats-updated| Store
    Store --> CV
    Store --> GV
    Store --> FV
    
    GV -->|IPC: invoke| DM["DocumentManager (source/app/service-providers/documents/index.ts)"]
```
**Sources:** [source/app/service-providers/stats/index.ts:27-65](), [source/win-stats/GraphView.vue:62-85](), [source/win-stats/CalendarView.vue:109-130]()

---

## Utility UIs: Paste Image

The Paste Image window (`source/win-paste-image/App.vue`) is a specialized utility triggered when an image is pasted into the editor. It allows for pre-processing before the file is written to disk.

### Implementation Details
- **Data Retrieval:** Uses `ipcRenderer.invoke('paste-image-retrieve-data')` to get the image buffer and dimensions from the clipboard [source/win-paste-image/App.vue:91-93]().
- **Aspect Ratio:** Maintains image proportions during resizing using a watcher on the `retainAspect` ref [source/win-paste-image/App.vue:133-147]().
- **Completion:** Sends `paste-image-ready` with the target directory, filename, and new dimensions back to the main process [source/win-paste-image/App.vue:149-162]().

**Sources:** [source/win-paste-image/App.vue:110-131]()

---

# Page: Citation & Bibliography System

# Citation & Bibliography System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/service-providers/appearance/index.ts
- source/app/service-providers/citeproc/index.ts
- source/app/service-providers/citeproc/util/database-loader.ts
- source/app/service-providers/citeproc/util/extract-bibtex-attachments.ts
- source/app/service-providers/dictionary/index.ts
- source/app/service-providers/links/index.ts
- source/app/service-providers/menu/index.ts
- source/app/service-providers/tags/index.ts
- static/csl-locales/locales-af-ZA.xml
- static/csl-locales/locales-ca-AD.xml
- static/csl-locales/locales-en-GB.xml
- static/csl-locales/locales-en-US.xml
- static/csl-locales/locales-et-EE.xml
- static/csl-locales/locales-eu.xml
- static/csl-locales/locales-it-IT.xml
- static/csl-locales/locales-lv-LV.xml
- static/csl-locales/locales-nb-NO.xml
- static/csl-locales/locales-nl-NL.xml
- static/csl-locales/locales-nn-NO.xml
- static/csl-locales/locales-pl-PL.xml
- static/csl-locales/locales-pt-PT.xml
- static/csl-styles/chicago-author-date.csl

</details>



The Citation and Bibliography system in Zettlr provides a robust interface between academic reference managers (like Zotero or JabRef) and the Markdown editing environment. It is primarily built around the `citeproc-js` library, allowing users to render citations and bibliographies in real-time within the editor and during document export.

The system supports multiple database formats, including **CSL-JSON**, **CSL-YAML**, **BibTeX**, and **BibLaTeX**. It also features deep integration with Zotero's **BetterBibTeX** plugin via JSON-RPC for live library updates.

### System Overview Diagram

This diagram illustrates the flow of citation data from external databases through the Main process services into the Renderer (Editor) and the final Export pipeline.

**Citation Data Flow**

```mermaid
graph TD
    subgraph "External Storage"
        DB_FILE["Reference Database (.bib, .json, .yaml)"]
        BBT["BetterBibTeX (Zotero)"]
     graph end

    subgraph "Main Process (Code Entity Space)"
        CP_PROVIDER["CiteprocProvider"]
        DB_LOADER["loadDatabase (database-loader.ts)"]
        WATCHER["FSWatcher (chokidar)"]
        
        CP_PROVIDER --> DB_LOADER
        WATCHER -->|triggers reload| CP_PROVIDER
        BBT -->|JSON-RPC| CP_PROVIDER
    end

    subgraph "Renderer Process (Natural Language Space)"
        EDITOR["Markdown Editor (CodeMirror 6)"]
        CITE_WIDGET["Citation Widget"]
        AUTOCOMPLETE["Citation Autocomplete"]
        
        EDITOR -->|IPC: get-citation| CP_PROVIDER
        CP_PROVIDER -->|Formatted HTML| CITE_WIDGET
        CP_PROVIDER -->|Item List| AUTOCOMPLETE
    end

    subgraph "Export Pipeline"
        PANDOC["Pandoc Exporter"]
        CSL_STYLES["CSL Styles (.csl)"]
        CSL_LOCALES["CSL Locales (.xml)"]
        
        PANDOC --> CSL_STYLES
        PANDOC --> CSL_LOCALES
    end
```

**Sources:** [source/app/service-providers/citeproc/index.ts:10-140](), [source/app/service-providers/citeproc/util/database-loader.ts:31-55]()

---

## Citeproc Service & Database Loading

The `CiteprocProvider` is the central service responsible for managing citation databases. It maintains a `Map` of `DatabaseRecord` objects, which contain the parsed CSL data and any associated file attachments.

### Key Responsibilities
- **Database Parsing**: The `loadDatabase` utility identifies file extensions and routes them to specific parsers (e.g., `loadJSON`, `loadBibLaTeX`). [source/app/service-providers/citeproc/util/database-loader.ts:31-55]()
- **File Watching**: Uses `chokidar` to monitor database files for changes. When a file is updated (e.g., a user adds a reference in Zotero), the provider reloads the database and broadcasts a `citeproc-database-updated` message via IPC. [source/app/service-providers/citeproc/index.ts:121-161]()
- **IPC API**: Provides a synchronous and asynchronous API for the renderer to fetch formatted citations, bibliographies, and raw items for autocomplete. [source/app/service-providers/citeproc/index.ts:41-46]()

For details on the loading logic and BetterBibTeX integration, see [Citeproc Service & Database Loading](#8.1).

**Sources:** [source/app/service-providers/citeproc/index.ts:54-107](), [source/app/service-providers/citeproc/util/database-loader.ts:1-23]()

---

## CSL Styles & Locales

Zettlr bundles a wide variety of Citation Style Language (CSL) styles and locale files to ensure accurate formatting across different academic disciplines and languages.

### Components
- **CSL Styles**: XML files (like `chicago-author-date.csl`) that define how citations and bibliographies should be structured. [static/csl-styles/chicago-author-date.csl:1-35]()
- **CSL Locales**: XML files (e.g., `locales-en-US.xml`, `locales-de-DE.xml`) that provide language-specific terms like "editor", "volume", or date formats. [static/csl-locales/locales-en-US.xml:1-41]()

These assets are used both for the internal `citeproc-js` engine (to show previews in the editor) and passed to Pandoc during the export process to generate the final bibliography.

For details on managing styles and locales, see [CSL Styles & Locales](#8.2).

**Sources:** [static/csl-styles/chicago-author-date.csl:1-10](), [static/csl-locales/locales-en-GB.xml:1-24]()

---

## Citation Lifecycle: Editor to Export

The following table describes the transition of a citation through different states in the application.

| Stage | Process | Entity/Action |
| :--- | :--- | :--- |
| **Input** | Editor | User types `@citekey` or uses the autocomplete trigger. |
| **Preview** | Renderer | `CitationWidget` requests formatted HTML from `CiteprocProvider` via IPC. |
| **Storage** | FSAL | The citation remains as plain text `@citekey` in the `.md` file. |
| **Export** | Main | Pandoc is invoked with `--citeproc`, the selected `.csl` style, and the bibliography file path. |

**Sources:** [source/app/service-providers/citeproc/index.ts:183-189](), [source/app/service-providers/citeproc/index.ts:450-470]()

### Code Entity Association

This diagram maps high-level citation concepts to the specific classes and functions in the codebase.

```mermaid
classDiagram
    class CiteprocProvider {
        -Map databases
        -CSL.Engine engine
        +getCitation()
        +getBibliography()
        +loadDatabase()
    }
    class DatabaseLoader {
        <<utility>>
        +loadJSON()
        +loadBibLaTeX()
        +loadBibTeX()
    }
    class DatabaseRecord {
        <<interface>>
        +string path
        +string type
        +Record cslData
    }
    class IPC_API {
        <<communication>>
        citeproc-provider:get-items
        citeproc-provider:get-citation
    }

    CiteprocProvider ..> DatabaseLoader : uses
    DatabaseLoader ..> DatabaseRecord : produces
    CiteprocProvider -- IPC_API : listens to
```

**Sources:** [source/app/service-providers/citeproc/index.ts:32-46](), [source/app/service-providers/citeproc/util/database-loader.ts:25-30]()

---

# Page: Citeproc Service & Database Loading

# Citeproc Service & Database Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/service-providers/appearance/index.ts
- source/app/service-providers/citeproc/index.ts
- source/app/service-providers/citeproc/util/database-loader.ts
- source/app/service-providers/citeproc/util/extract-bibtex-attachments.ts
- source/app/service-providers/dictionary/index.ts
- source/app/service-providers/links/index.ts
- source/app/service-providers/menu/index.ts
- source/app/service-providers/tags/index.ts

</details>



The Citeproc Service is a core subsystem responsible for managing bibliographic data within Zettlr. It acts as a bridge between citation databases (BibTeX, CSL-JSON, CSL-YAML), the `citeproc-js` engine, and the Markdown editor. It handles database loading, file watching for external updates (e.g., from Zotero), and provides an IPC API for the renderer process to retrieve formatted citations and bibliographies.

## Citeproc Provider Architecture

The `CiteprocProvider` class manages multiple citation databases and a central CSL engine. It implements the `ProviderContract` and is initialized during the application startup sequence [source/app/service-providers/citeproc/index.ts:54-114]().

### Data Flow and Initialization

1.  **Startup**: The provider initializes an empty `Map` of databases and a `chokidar` `FSWatcher` to monitor library files [source/app/service-providers/citeproc/index.ts:121-132]().
2.  **Configuration**: It listens for changes in the `mainLibrary` setting. When updated, it triggers the loading of the primary database [source/app/service-providers/citeproc/index.ts:176-179]().
3.  **Loading**: Databases are processed via the `loadDatabase` utility, which determines the file type and parses content into `DatabaseRecord` objects [source/app/service-providers/citeproc/util/database-loader.ts:31-55]().

### Code Entity Mapping: Main Process to Citeproc Logic

The following diagram illustrates the relationship between the service provider, the utility loaders, and the external libraries.

**Diagram: Citeproc Service Component Map**
```mermaid
graph TD
    subgraph "Citeproc Service Provider"
        CP["CiteprocProvider (index.ts)"]
        SYS["CSLKernel (sys)"]
        ENG["CSL.Engine"]
    end

    subgraph "Database Loading Utility"
        LD["loadDatabase (database-loader.ts)"]
        LJSON["loadJSON"]
        LBIB["loadBibLaTeX / loadBibTeX"]
        EXT["extractBibtexAttachments (extract-bibtex-attachments.ts)"]
    end

    subgraph "External Parsers"
        ABC["astrocite-bibtex"]
        BBC["biblatex-csl-converter"]
    end

    CP -->|"calls"| LD
    LD --> LJSON
    LD --> LBIB
    LBIB -->|"extracts files"| EXT
    LBIB -->|"uses"| ABC
    LBIB -->|"uses"| BBC
    CP -->|"provides items to"| ENG
    ENG -->|"calls"| SYS
    SYS -->|"retrieves from"| CP
```
Sources: [source/app/service-providers/citeproc/index.ts:54-107](), [source/app/service-providers/citeproc/util/database-loader.ts:31-55](), [source/app/service-providers/citeproc/util/extract-bibtex-attachments.ts:31-36]()

## Database Loading & Parsing

Zettlr supports several bibliographic formats. The `loadDatabase` function uses the file extension to delegate to specific loaders [source/app/service-providers/citeproc/util/database-loader.ts:33-54]().

| Format | Extension | Logic |
| :--- | :--- | :--- |
| **CSL-JSON** | `.json` | Parsed via `JSON.parse`. Validates presence of `id` and `type` [source/app/service-providers/citeproc/util/database-loader.ts:74-105](). |
| **CSL-YAML** | `.yml`, `.yaml` | Parsed via `yaml` library. Extracts from `references` key if present [source/app/service-providers/citeproc/util/database-loader.ts:130-143](). |
| **BibLaTeX** | `.bib` | Uses `BibLatexParser` and `CSLExporter` to convert to CSL format [source/app/service-providers/citeproc/util/database-loader.ts:194-201](). |
| **BibTeX** | `.bib` | Fallback if BibLaTeX parsing fails. Uses `astrocite-bibtex` [source/app/service-providers/citeproc/util/database-loader.ts:164-166](). |

### Attachment Extraction
For `.bib` files, Zettlr attempts to extract file attachments (e.g., PDFs) linked in the `file` field. The `extractBibtexAttachments` utility parses the BibTeX AST to find JabRef-style file entries and normalizes paths relative to the database or the `jabref-meta: fileDirectory` comment [source/app/service-providers/citeproc/util/extract-bibtex-attachments.ts:31-51]().

Sources: [source/app/service-providers/citeproc/util/database-loader.ts:31-205](), [source/app/service-providers/citeproc/util/extract-bibtex-attachments.ts:55-88]()

## IPC API and Editor Integration

The `CiteprocProvider` exposes an IPC API via the `citeproc-provider` channel. It handles both synchronous and asynchronous requests from the renderer process [source/app/service-providers/citeproc/index.ts:183-194]().

### Key IPC Commands

*   **`get-items`**: Returns all available citekeys and metadata for a specific database.
*   **`get-citation-sync`**: Synchronously generates a formatted citation string (e.g., "(Doe 2020)") for the editor's visual preview [source/app/service-providers/citeproc/index.ts:185-188]().
*   **`get-bibliography`**: Generates the bibliography HTML for the references sidebar.

### Communication Flow: Editor to Citeproc

**Diagram: Citation Rendering Pipeline**
```mermaid
sequenceDiagram
    participant Editor as "MarkdownEditor (Renderer)"
    participant IPC as "IPC Channel: citeproc-provider"
    participant CP as "CiteprocProvider (Main)"
    participant ENG as "citeproc-js Engine"

    Editor->>IPC: send "get-citation-sync" (payload: citations)
    IPC->>CP: trigger getCitation(database, citations)
    CP->>CP: updateItems(database)
    CP->>ENG: setCitations(citations)
    ENG-->>CP: return cluster hex/text
    CP-->>IPC: returnValue
    IPC-->>Editor: Rendered Citation String
```
Sources: [source/app/service-providers/citeproc/index.ts:183-190](), [source/app/service-providers/citeproc/index.ts:41-46]()

## External Integration (BetterBibTeX)

The Citeproc service is designed to work seamlessly with Zotero's BetterBibTeX plugin.
1.  **File Watching**: The `_watcher` detects when BetterBibTeX exports a new version of the library to disk [source/app/service-providers/citeproc/index.ts:134-161]().
2.  **Atomic Reloading**: To prevent errors during partial writes, the watcher uses a `stabilityThreshold` of 1000ms [source/app/service-providers/citeproc/index.ts:128-131]().
3.  **Broadcasting**: Once a database is reloaded, the provider broadcasts a `citeproc-database-updated` message to all renderer windows to refresh the UI [source/app/service-providers/citeproc/index.ts:155]().

Sources: [source/app/service-providers/citeproc/index.ts:121-161]()

---

# Page: CSL Styles & Locales

# CSL Styles & Locales

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/audit.yml
- .github/workflows/build.yml
- .github/workflows/bump-transitive.yml
- .github/workflows/check.yml
- .github/workflows/i18n.yaml
- .github/workflows/lint-po.yml
- .github/workflows/update.yml
- scripts/audit-report.sh
- scripts/lint-po.mjs
- static/csl-locales/locales-af-ZA.xml
- static/csl-locales/locales-ca-AD.xml
- static/csl-locales/locales-cs-CZ.xml
- static/csl-locales/locales-de-AT.xml
- static/csl-locales/locales-de-CH.xml
- static/csl-locales/locales-de-DE.xml
- static/csl-locales/locales-en-GB.xml
- static/csl-locales/locales-en-US.xml
- static/csl-locales/locales-et-EE.xml
- static/csl-locales/locales-eu.xml
- static/csl-locales/locales-hy-AM.xml
- static/csl-locales/locales-it-IT.xml
- static/csl-locales/locales-lv-LV.xml
- static/csl-locales/locales-nb-NO.xml
- static/csl-locales/locales-nl-NL.xml
- static/csl-locales/locales-nn-NO.xml
- static/csl-locales/locales-pa-PK.xml
- static/csl-locales/locales-pl-PL.xml
- static/csl-locales/locales-pt-PT.xml
- static/csl-locales/locales-tl-PH.xml
- static/csl-locales/locales-zh-TW.xml
- static/csl-locales/locales.json
- static/csl-styles/chicago-author-date.csl

</details>



This page documents the Citation Style Language (CSL) assets bundled with Zettlr, including style definitions (`.csl`) and locale-specific translation files (`.xml`). It details how these assets are managed, updated, and utilized during the document export process to ensure accurate bibliographic rendering across different academic disciplines and languages.

## Overview of CSL Assets

Zettlr bundles a collection of standard CSL styles and a comprehensive set of locales to support internationalized citations. These assets are stored within the `static/` directory and are consumed by the Citeproc engine and Pandoc during export.

### CSL Styles
The primary bundled style is the **Chicago Manual of Style (author-date)**, which serves as the default for many users. The style file defines how in-text citations and bibliographies are formatted, including rules for various item types like books, journal articles, and legal cases [static/csl-styles/chicago-author-date.csl:1-35]().

### CSL Locales
Locales provide the necessary translations for bibliographic terms (e.g., "editor", "volume", "accessed") and date formats for specific languages.
- **locales.json**: A registry mapping language codes to their primary dialects and providing human-readable names for the supported languages [static/csl-locales/locales.json:1-57]().
- **Locale XML Files**: Individual files (e.g., `locales-en-US.xml`, `locales-de-DE.xml`) containing the specific terms and date formatting strings for that language [static/csl-locales/locales-en-US.xml:1-41](), [static/csl-locales/locales-de-DE.xml:1-10]().

## Data Flow: Style and Locale Selection

The following diagram illustrates how Zettlr associates system-level configuration with the physical CSL assets during the preparation for an export task.

### Export Configuration to Asset Mapping
Title: Citation Asset Resolution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserLang["User Interface Language"]
        SelectedStyle["Selected Citation Style (e.g. Chicago)"]
    end

    subgraph "Code Entity Space"
        ConfigProvider["ConfigProvider"]
        ExportProfile["Export Profile (YAML)"]
        LocalesJSON["static/csl-locales/locales.json"]
        CSLFile["static/csl-styles/*.csl"]
        LocaleXML["static/csl-locales/locales-*.xml"]
    end

    UserLang --> ConfigProvider
    ConfigProvider --> LocalesJSON
    LocalesJSON --> LocaleXML
    
    SelectedStyle --> ExportProfile
    ExportProfile --> CSLFile
    
    CSLFile --> Pandoc["Pandoc / Citeproc Engine"]
    LocaleXML --> Pandoc
```
**Sources:** [static/csl-locales/locales.json:1-15](), [static/csl-styles/chicago-author-date.csl:1-10]()

## Automated Update Workflow

To ensure that citation styles and locales remain compliant with the latest academic standards, Zettlr employs an automated maintenance pipeline via GitHub Actions.

### The `update:csl` Routine
Zettlr tracks upstream changes in the official CSL repositories. A dedicated workflow runs on a schedule (1st and 15th of every month) to pull the latest versions of the bundled files [.github/workflows/update.yml:8-10]().

1.  **Trigger**: Scheduled cron job or manual dispatch [.github/workflows/update.yml:7-10]().
2.  **Execution**: Runs `yarn update:csl`, which executes scripts to download fresh `.csl` and `.xml` files [.github/workflows/update.yml:42-44]().
3.  **Verification**: The system runs unit tests to ensure the new assets do not break the citation engine [.github/workflows/update.yml:54-55]().
4.  **Commit**: If changes are detected and tests pass, the GitHub Action bot commits the updates directly to the `develop` branch [.github/workflows/update.yml:45-46](), [.github/workflows/update.yml:60]().

### Continuous Integration Checks
Every Pull Request triggers a "Preflight" check that includes a test of the CSL update logic to prevent regressions in the asset management scripts [.github/workflows/check.yml:41-42]().

Title: Automated CSL Maintenance Pipeline
```mermaid
sequenceDiagram
    participant GHA as GitHub Actions (update.yml)
    participant Script as yarn update:csl
    participant Remote as CSL Upstream Repos
    participant Local as static/csl-locales/
    participant Git as Git Repository

    GHA->>Script: Execute Update
    Script->>Remote: Fetch latest .csl & .xml
    Remote-->>Script: Asset Data
    Script->>Local: Overwrite local files
    GHA->>Script: yarn test
    Note over Script: Validate Citeproc integrity
    Script-->>GHA: Success
    GHA->>Git: git commit -m "chore(citeproc): Update CSL files"
    GHA->>Git: git push origin develop
```
**Sources:** [.github/workflows/update.yml:1-61](), [.github/workflows/check.yml:1-45]()

## Locale Structure and Implementation

CSL locale files are standardized XML documents. They are divided into several key sections that the citation engine parses to localize the bibliography.

| Section | Description | Example from Code |
| :--- | :--- | :--- |
| **Info** | Metadata about the locale and its contributors. | [static/csl-locales/locales-en-GB.xml:9-24]() |
| **Style Options** | Global formatting rules (e.g., punctuation inside quotes). | [static/csl-locales/locales-en-US.xml:31-31]() |
| **Date Formats** | Definitions for `text` and `numeric` date representations. | [static/csl-locales/locales-pl-PL.xml:23-32]() |
| **Terms** | Translations for roles, item types, and locators. | [static/csl-locales/locales-en-GB.xml:36-90]() |

### Dialect Handling
The `locales.json` file is critical for resolving sub-languages. For example, if a user selects "German", the system uses this file to determine that `de-DE` is the primary dialect [static/csl-locales/locales.json:12-12](). It also maps variants like `de-AT` (Austria) and `de-CH` (Switzerland) to their respective human-readable labels [static/csl-locales/locales.json:95-102]().

**Sources:** [static/csl-locales/locales.json:1-310](), [static/csl-locales/locales-en-US.xml:1-137](), [static/csl-locales/locales-pl-PL.xml:1-148]()

---

# Page: Glossary

# Glossary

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
- [scripts/test-gui/test-files/Syntax Highlighting/Functional.md](scripts/test-gui/test-files/Syntax Highlighting/Functional.md)
- [scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md](scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md)
- source/app/lifecycle.ts
- source/app/service-providers/cli-provider.ts
- source/app/service-providers/documents/index.ts
- source/app/service-providers/fsal/fsal-attachment.ts
- source/app/service-providers/fsal/fsal-cache.ts
- source/app/service-providers/fsal/fsal-code-file.ts
- source/app/service-providers/fsal/fsal-directory.ts
- source/app/service-providers/fsal/fsal-file.ts
- source/app/service-providers/fsal/fsal-watchdog.ts
- source/app/service-providers/fsal/index.ts
- source/app/service-providers/windows/index.ts
- source/common/modules/markdown-editor/autocomplete/code-blocks.ts
- source/common/modules/markdown-editor/parser/footnote-parser.ts
- source/common/modules/markdown-editor/parser/markdown-parser.ts
- source/common/modules/markdown-editor/theme/syntax.ts
- source/common/modules/markdown-editor/util/custom-tags.ts
- source/common/modules/markdown-utils/markdown-ast/index.ts
- source/common/modules/markdown-utils/markdown-ast/parse-children.ts
- source/common/modules/markdown-utils/markdown-to-html.ts
- source/common/modules/preload/index.ts
- source/global.d.ts
- source/main.ts
- source/types/common/fsal.ts
- static/i18n.pot
- static/lang/da-DA.po
- static/lang/de-DE.po
- static/lang/en-GB.po
- static/lang/en-US.po
- static/lang/es-ES.po
- static/lang/id-ID.po
- static/lang/it-IT.po
- static/lang/vi-VI.po
- static/lang/zh-CN.po
- tsconfig.json
- webpack.main.config.js
- webpack.renderer.config.js
- webpack.rules.js
- yarn.lock

</details>



This page provides definitions for codebase-specific terminology, jargon, and domain concepts used within the Zettlr project. It serves as a reference for onboarding engineers to understand the mapping between natural language concepts and their technical implementations.

## Core Application Concepts

### AppServiceContainer
The central dependency injection and management hub for the main process. It instantiates and holds references to all **Service Providers**.
*   **Implementation:** [source/app/app-service-container.ts:28-28]()
*   **Role:** Orchestrates the lifecycle of services (booting, shutting down) and provides a unified access point via `getAppServiceContainer()`.

### Service Provider
A modular subsystem in the main process that follows the `ProviderContract`. Each provider handles a specific domain (e.g., Configuration, File System, Window Management).
*   **Base Class:** `ProviderContract` in [source/app/service-providers/provider-contract.ts:21-21]() (referenced in [source/app/service-providers/documents/index.ts:21-21]())
*   **Examples:** `DocumentManager`, `FSAL`, `WindowProvider`, `ConfigProvider`.

### Lifecycle
The sequence of stages the application moves through from execution to termination.
*   **Key Functions:** `bootApplication()` and `shutdownApplication()` in [source/app/lifecycle.ts:18-18]().
*   **Entry Point:** [source/main.ts:104-128]() handles the Electron `ready` event and initiates the boot sequence.

### IPC API (Inter-Process Communication)
The strictly typed interface defining messages sent between the Main process and Renderer processes.
*   **Type Definition:** `IPCAPI<T>` utility used to define contracts like `DocumentManagerIPCAPI`.
*   **Implementation:** [source/app/service-providers/documents/index.ts:137-168]().

---

## File System Abstraction Layer (FSAL)

### FSAL (File System Abstraction Layer)
The subsystem responsible for all disk I/O. It abstracts raw file system operations into high-level descriptor objects and manages cross-platform pathing.
*   **Controller:** `FSAL` class in [source/app/service-providers/fsal/index.ts:72-72]().
*   **Implementation:** [source/app/service-providers/fsal/index.ts:1-120]().

### Descriptor
A TypeScript object representing a file or directory on disk, containing metadata (size, mtime) and Zettlr-specific properties (IDs, tags).
*   **Types:**
    *   `MDFileDescriptor`: For Markdown files [source/app/service-providers/fsal/index.ts:26-26]().
    *   `DirDescriptor`: For directories [source/app/service-providers/fsal/index.ts:25-25]().
    *   `CodeFileDescriptor`: For source code files [source/app/service-providers/fsal/index.ts:27-27]().
    *   `AnyDescriptor`: A union type of all descriptor variants [source/app/service-providers/fsal/index.ts:31-31]().

### FSAL Cache
A persistence layer that stores descriptors to avoid re-parsing the entire file system on every boot.
*   **Implementation:** `FSALCache` in [source/app/service-providers/fsal/fsal-cache.ts:32-32]() (referenced in [source/app/service-providers/fsal/index.ts:86-86]().
*   **Clearing:** Can be triggered via `--clear-cache` CLI flag [source/app/service-providers/fsal/index.ts:126-127]().

### Watchdog
A wrapper around `chokidar` that monitors the file system for external changes and updates the FSAL state.
*   **Implementation:** `FSALWatchdog` in [source/app/service-providers/fsal/fsal-watchdog.ts:22-22]() (referenced in [source/app/service-providers/fsal/index.ts:75-75]().

---

## Document & Editor Domain

### Document Tree
A hierarchical data structure representing the layout of the editor (splits, tabs, and open files).
*   **Implementation:** `DocumentTree` in [source/app/service-providers/documents/document-tree.ts:25-25]().
*   **Persistence:** Saved to disk to restore the user's workspace [source/app/service-providers/documents/index.ts:184-189]().

### Leaf
A terminal node in the Document Tree, representing a single editor pane that can contain multiple tabs.
*   **Type:** `DTLeaf` [source/app/service-providers/documents/index.ts:25-25]().
*   **Logic:** Managed by `DocumentManager` via `LeafLoc` (windowId + leafId) [source/app/service-providers/documents/index.ts:136-136]().

### Document Authority
The logic within `DocumentManager` that acts as the "Source of Truth" for file content. It manages collaborative-style updates using CodeMirror's `collab` module.
*   **Logic:** Handles `pull-updates` and `push-updates` via IPC [source/app/service-providers/documents/index.ts:128-132]().
*   **Version History:** Maintains `MAX_VERSION_HISTORY` to sync multiple editor instances [source/app/service-providers/documents/index.ts:45-45]().

### AST (Abstract Syntax Tree)
The structured representation of a Markdown document used for rendering and analysis.
*   **Function:** `markdownToAST` converts raw text to an AST [source/common/modules/markdown-utils/index.ts:34-34]().
*   **Implementation:** [source/common/modules/markdown-utils/markdown-ast/index.ts]()

---

## Technical Mapping Diagrams

### From User Action to Code Execution
This diagram bridges the natural language concept of "Opening a File" to the specific code entities involved in the data flow.

Title: File Opening Sequence
```mermaid
graph TD
    User["User: Double-clicks file in File Manager"] --> IPC["Renderer: ipc.send('open-file')"]
    IPC --> DM["DocumentManager: openFile()"]
    DM --> FSAL["FSAL: getDescriptorFor(path)"]
    FSAL --> Cache["FSALCache: get(path)"]
    Cache -- "Descriptor Found" --> DM
    DM --> DT["DocumentTree: addTab(path)"]
    DT --> Store["PersistentDataContainer: save()"]
    DM --> Broadcast["broadcastIpcMessage('pages:update')"]
    Broadcast --> Vue["Renderer: Pinia Store Update -> UI Render"]
```
Sources: [source/app/service-providers/documents/index.ts:141-141](), [source/app/service-providers/fsal/index.ts:102-109](), [source/app/service-providers/documents/index.ts:22-22]()

### System Component Architecture
This diagram maps system-level jargon to the primary classes and files that implement them.

Title: System Entity Mapping
```mermaid
graph LR
    subgraph "Main Process Space"
        ASC["AppServiceContainer"] --- DM["DocumentManager (documents/index.ts)"]
        ASC --- FS["FSAL (fsal/index.ts)"]
        ASC --- WP["WindowProvider (windows/index.ts)"]
        ASC --- CP["ConfigProvider (config/index.ts)"]
    end

    subgraph "Domain Concepts"
        DM --- DTree["DocumentTree (document-tree.ts)"]
        DM --- DAuth["DocumentAuthority (Update/ChangeSet)"]
        FS --- FCache["FSALCache (fsal-cache.ts)"]
        FS --- FWatch["FSALWatchdog (fsal-watchdog.ts)"]
    end

    subgraph "Data Entities"
        DTree --- Leaf["DTLeaf"]
        FS --- Desc["AnyDescriptor (MDFileDescriptor)"]
    end
```
Sources: [source/app/service-providers/documents/index.ts:25-31](), [source/app/service-providers/fsal/index.ts:22-32](), [source/app/app-service-container.ts:28-28]()

---

## Build & Environment Terms

### Electron Forge
The build tool used to package the application. Entry points and preload scripts are defined in its configuration.
*   **Config:** [forge.config.js:85-85]().
*   **Renderer Entrypoints:** Generated via `generateRendererEntrypoint` [forge.config.js:74-83]().

### Pandoc
The external document converter used by Zettlr for importing and exporting files.
*   **Bundling:** The `get-pandoc.sh` script downloads specific versions (e.g., 3.10) for the target platform [scripts/get-pandoc.sh:8-16]().
*   **Integration:** Handled during the `generateAssets` hook in the build process [forge.config.js:92-106]().

### CLI Arguments
Flags passed to the Zettlr executable to modify behavior (e.g., `--data-dir`, `--disable-hardware-acceleration`).
*   **Implementation:** `CLIProvider` in [source/app/service-providers/cli-provider.ts]() (referenced in [source/main.ts:23-27]().

---

## Internationalization (i18n)

### POT / PO Files
Files used for managing translations. `.pot` is the template, and `.po` contains language-specific strings.
*   **Template:** [static/i18n.pot]()
*   **Translations:** Found in `static/lang/`, e.g., [static/lang/en-US.po]().
*   **Utility:** `trans()` function in the main process [source/common/i18n-main.ts]() (referenced in [source/app/service-providers/documents/index.ts:36-36]().

Sources: [source/main.ts:1-188](), [source/app/service-providers/documents/index.ts:1-170](), [source/app/service-providers/fsal/index.ts:1-120](), [forge.config.js:1-150](), [scripts/get-pandoc.sh:1-141]().