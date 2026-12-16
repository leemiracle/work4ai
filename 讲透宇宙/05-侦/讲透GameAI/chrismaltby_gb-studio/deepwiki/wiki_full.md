# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/chores.yml
- .github/workflows/main.yml
- .github/workflows/web.yml
- .gitignore
- .nvmrc
- .storybook/preview-body.html
- CHANGELOG.md
- LICENSE
- README.md
- gbstudio.gif
- knip.config.ts
- package.json
- src/apps/gb-studio/forge.config.js
- src/apps/gb-studio/game/preload.ts
- src/apps/gb-studio/music/music.html
- src/apps/gb-studio/music/preload.ts
- src/apps/gb-studio/webpack.renderer.config.js
- src/assets/app/icon/128x128.png
- src/assets/app/icon/16x16.png
- src/assets/app/icon/256x256.png
- src/assets/app/icon/32x32.png
- src/assets/app/icon/48x48.png
- src/assets/app/icon/512x512.png
- src/components/forms/AddReferenceMenu.tsx
- src/consts.ts
- src/lang/en.json
- src/lib/compiler/compileData.ts
- src/lib/compiler/generateGBVMData.ts
- src/lib/compiler/precompile/determineUsedAssets.ts
- src/shared/lib/entities/entitiesHelpers.ts
- src/shared/lib/entities/entitiesTypes.ts
- src/shared/lib/helpers/8bit.ts
- src/shared/lib/resources/types.ts
- src/store/features/entities/entitiesState.ts
- src/store/features/settings/settingsState.ts
- test/compiler/compileData.test.ts
- test/compiler/generateGBVMData.test.ts
- test/dummydata.ts
- test/helpers/8bit.test.js
- test/helpers/entitiesHelpers.test.ts
- test/helpers/types.test.ts
- test/resources/types.test.ts
- yarn.lock

</details>



GB Studio is a visual development environment for creating retro Game Boy games without requiring low-level programming knowledge [src/lang/en.json:4] [package.json:12]. The codebase is structured as a robust cross-platform Electron application [package.json:15-24] paired with a sophisticated compilation backend that transforms visual project data and scripts into executable Game Boy ROMs [src/lib/compiler/compileData.ts:1-7] or web-playable builds [package.json:33].

For detailed information about specific architectural domains, see the major sections on [Architecture](#2), [Game Editor](#3), [Scripting System](#4), [Asset Systems](#5), [Compilation Pipeline](#6), and [Project Management](#7).

## Getting Started & Build Tooling

Building, running, and packaging GB Studio relies on a comprehensive suite of Yarn scripts, Electron Forge configurations, and custom Webpack setups [package.json:15-46]. The project targets Node.js (`>=24.16.0 <25`) [package.json:9-11] and manages external toolchain binaries—such as `rgbds` and `gbdk` across Windows, macOS, and Linux platforms—via automated dependency-fetching submodules and scripts [package.json:38].

For complete setup instructions, environment requirements, build scripts, and buildTools binary management, see [Getting Started & Build Tooling](#1.1).

Sources: [package.json:9-46](), [src/consts.ts:20-35]()

## Repository Layout & Apps

The repository is organized into distinct applications and core library modules under `src/` and `appData/` [package.json:13-54, src/consts.ts:20-35]. It houses multiple entry points including the main Electron IDE (`src/apps/gb-studio`), the headless compiler CLI (`src/apps/gb-studio-cli`), and the standalone browser music editor (`src/apps/gbs-music-web`), supported by shared stores, entities, and component libraries.

```mermaid
graph TB
    subgraph "Repository Root"
        Src["src/"]
AppData["appData/"]
    end
    
    subgraph "Applications (src/apps/)"
        GBStudio["gb-studio (Electron IDE)"]
        CLI["gb-studio-cli"]
        MusicWeb["gbs-music-web"]
    end
    
    subgraph "Core Libraries & State"
        Lib["src/lib/ (Compilers & Handlers)"]
        Shared["src/shared/ (Entities & Types)"]
        Store["src/store/ (Redux Slices)"]
        Components["src/components/ (UI Primitives)"]
    end
    
    Src --> GBStudio
    Src --> CLI
    Src --> MusicWeb
    Src --> Lib
    Src --> Shared
    Src --> Store
    Src --> Components
```

Sources: [package.json:13-55](), [src/consts.ts:20-35]()

For a detailed map of `src/apps`, `src/lib`, `src/shared`, `src/store`, `src/components`, and `appData`, see [Repository Layout & Apps](#1.2).

## System Architecture & Workflow

GB Studio separates user interface editing concerns from the compilation backend. User actions dispatch updates through Redux state adapters [src/store/features/entities/entitiesState.ts:1-37], persisting project data (`.gbsproj` and `.gbsres` resources) [test/dummydata.ts:43-73]. When building a project, the compilation pipeline determines used assets [src/lib/compiler/compileData.ts:103-108], precompiles tilemaps and sprites [src/lib/compiler/compileData.ts:5-20], translates script events into Game Boy Virtual Machine (GBVM) bytecode [src/lib/compiler/compileData.ts:7], and orchestrates the GBDK toolchain to output the final ROM or web artifact.

```mermaid
graph TB
    subgraph "User Interface Layer"
        GUI["Electron GUI & Editors"]
    end
    
    subgraph "Data Management Layer"
        Redux["Redux Store (entitiesState.ts)"]
        ProjectResources["Project Resources (.gbsproj/.gbsres)"]
    end
    
    subgraph "Compilation Layer"
        Compiler["compileData.ts Pipeline"]
        ScriptBuilder["ScriptBuilder & GBVM"]
        AssetCompiler["Asset Compilers"]
    end
    
    subgraph "Output Layer"
        ROM["Game Boy ROM"]
        Web["Web / Pocket Export"]
    end
    
    GUI --> |"Dispatch Actions"| Redux
    Redux --> ProjectResources
    ProjectResources --> Compiler
    Compiler --> AssetCompiler
    Compiler --> ScriptBuilder
    ScriptBuilder --> ROM
    Compiler --> ROM
    ROM --> Web
```

Sources: [src/store/features/entities/entitiesState.ts:1-174](), [src/lib/compiler/compileData.ts:1-110]()

For further details on how these architectural layers interact, explore the child pages and subsequent sections of this documentation.

Sources: [src/lib/compiler/compileData.ts:1-110](), [src/store/features/entities/entitiesState.ts:1-174]()

---

# Page: Getting Started & Build Tooling

# Getting Started & Build Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/chores.yml
- .github/workflows/main.yml
- .github/workflows/web.yml
- .gitignore
- .nvmrc
- .storybook/preview-body.html
- LICENSE
- README.md
- buildTools/darwin-arm64/tools_version
- buildTools/darwin-x64/tools_version
- buildTools/dependencies.lock
- [buildTools/linux-arm64/.vscode/Readme Emulicious debugging.txt](buildTools/linux-arm64/.vscode/Readme Emulicious debugging.txt)
- buildTools/linux-arm64/.vscode/launch.json
- buildTools/linux-arm64/tools_version
- buildTools/linux-x64/tools_version
- buildTools/win32-ia32/tools_version
- buildTools/win32-x64/tools_version
- gbstudio.gif
- knip.config.ts
- package.json
- src/apps/gb-studio/forge.config.js
- src/apps/gb-studio/game/preload.ts
- src/apps/gb-studio/music/music.html
- src/apps/gb-studio/music/preload.ts
- src/apps/gb-studio/webpack.renderer.config.js
- src/assets/app/icon/128x128.png
- src/assets/app/icon/16x16.png
- src/assets/app/icon/256x256.png
- src/assets/app/icon/32x32.png
- src/assets/app/icon/48x48.png
- src/assets/app/icon/512x512.png
- src/scripts/fetchDependencies.ts
- src/shared/lib/helpers/8bit.ts
- test/helpers/8bit.test.js
- test/helpers/types.test.ts
- yarn.lock

</details>



## Purpose & Scope
This page documents the setup, build tooling, package management, Electron Forge configuration, Webpack bundling setup, and platform-specific binary dependency fetching pipelines (`rgbds`/`gbdk`) for GB Studio. It details how the repository transitions from source code to a fully packaged cross-platform Electron application and CLI tool suite.

---

## 1. Setup, Environment & Core Dependencies

GB Studio requires Node.js LTS (specifically Node 24) and manages package management via Corepack and Yarn [README.md:25-33] [package.json:9-11]. 

The minimum required environment configuration is specified in `package.json` [package.json:9-11]:

```json
"engines": {
  "node": ">=24.16.0 <25"
}
```

To initialize the development environment from a clean clone:
1. Enable Corepack and install workspace dependencies via Yarn [README.md:29-30].
2. Fetch required platform tool binaries using the dependency sync script [README.md:31].
3. Start the application in development mode [README.md:32].

```bash
corepack enable
yarn
npm run fetch-deps
npm start
```

```
Sources: [package.json:9-11](), [README.md:25-33]()
```

---

## 2. Yarn Scripts & Build Automation

The `package.json` file defines automation scripts for starting, compiling, testing, and distributing the application [package.json:15-46].

### Script Reference Matrix

| Script Name | Command / Target | Description |
| :--- | :--- | :--- |
| `start` | `electron-forge start` | Launches the Electron application in development mode [package.json:16] |
| `package` | `cross-env NODE_ENV=production electron-forge package` | Packages the application without creating installers [package.json:17] |
| `make:*` | `electron-forge make --platform=...` | Cross-compiles platform targets (`win`, `mac`, `linux`, `linux-arm64`) [package.json:18-24] |
| `fetch-deps` | `ts-node src/scripts/fetchDependencies.ts` | Downloads and verifies compiler toolchains (`gbdk`) [package.json:38] |
| `make:cli` | `webpack --config ./src/apps/gb-studio-cli/webpack.cli.config.js` | Bundles the standalone CLI application [package.json:31] |
| `test` | `jest --maxWorkers=2` | Runs the test suite [package.json:27] |
| `storybook` | `storybook dev -p 6006` | Launches the component explorer [package.json:42] |

```
Sources: [package.json:15-46]()
```

---

## 3. Electron Forge & Webpack Bundling

GB Studio utilizes Electron Forge with Webpack integration to manage the compilation of main, renderer, and preload processes. The Forge configuration is located at `src/apps/gb-studio/forge.config.js` and referenced in `package.json` [package.json:50-52].

Entry points and project boundaries are enforced via `knip.config.ts`, which identifies primary compilation targets including main processes, renderer roots, and preload scripts [knip.config.ts:7-18].

```mermaid
title "Build Tooling & Bundling Architecture"

graph TD
    A["package.json"] -->|Invokes| B["Electron Forge (forge.config.js)"]
    B -->|Configures| C["src/apps/gb-studio/main.ts"]
    B -->|Configures| D["Webpack Bundler"]
    D -->|Builds| E["Renderer Process"]
    D -->|Builds| F["Main Process"]
    D -->|Builds| G["Preload Bridges"]
    H["src/scripts/fetchDependencies.ts"] -->|Pulls| I["buildTools/ Binaries"]
    I -->|Supplied to| J["Compilation Pipeline"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: High-level overview of the Electron Forge and Webpack build initialization.*

```
Sources: [package.json:50-52](), [knip.config.ts:1-38]()
```

---

## 4. Platform-Specific `buildTools` & Binary Management

GB Studio relies on external compiler toolchains (`gbdk`) to translate generated C code and assembly into Game Boy ROM images. These binaries are maintained per platform and architecture within the `buildTools/` directory.

### Supported Target Architectures

* `darwin-arm64`: macOS Apple Silicon [src/scripts/fetchDependencies.ts:23-28]
* `darwin-x64`: macOS Intel [src/scripts/fetchDependencies.ts:29-34]
* `linux-x64`: Linux 64-bit x86 [src/scripts/fetchDependencies.ts:35-40]
* `linux-arm64`: Linux ARM64 [src/scripts/fetchDependencies.ts:41-46]
* `win32-ia32`: Windows 32-bit [src/scripts/fetchDependencies.ts:47-52]
* `win32-x64`: Windows 64-bit [src/scripts/fetchDependencies.ts:53-58]

Each platform folder contains a `tools_version` file tracking the active toolchain version [buildTools/win32-ia32/tools_version:1-1].

```
Sources: [src/scripts/fetchDependencies.ts:22-59](), [buildTools/win32-ia32/tools_version:1-1]()
```

---

## 5. Dependency Fetching Pipeline

The script `src/scripts/fetchDependencies.ts` automates the retrieval, verification, and extraction of compiler toolchain packages from official releases [src/scripts/fetchDependencies.ts:1-234].

### Pipeline Implementation Details

1. **Architecture Resolution**: Determines target architecture from CLI arguments (`--arch=...`) or falls back to the host system via `process.platform` and `process.arch` [src/scripts/fetchDependencies.ts:64-73].
2. **Download & Buffer**: Fetches the remote `.tar.gz` or `.zip` archive via `fetch()`, writing the output to a temporary staging file `tmp.data` [src/scripts/fetchDependencies.ts:172-176].
3. **SHA-256 Checksum Verification**: Computes cryptographic hashes using `sha256File` to validate archive integrity against expected lock values [src/scripts/fetchDependencies.ts:95-107, 179-181].
4. **Extraction**: Unpacks archives using native `tar` execution or `adm-zip` into the target `buildTools/{arch}` directory [src/scripts/fetchDependencies.ts:75-93, 222-226].
5. **Differential Inspection**: If a checksum mismatch occurs with `--why`, the script unpacks the archive into a temporary folder and runs `diffFolders` to report added, removed, or modified files [src/scripts/fetchDependencies.ts:136-212].

```mermaid
title "Dependency Fetching & Validation Workflow"

graph TD
    A["fetch-deps Command"] --> B["src/scripts/fetchDependencies.ts"]
    B -->|Resolves Arch| C{Target Architecture}
    C -->|Download| D["Remote Archive (.tar.gz / .zip)"]
    D --> E["Write to tmp.data"]
    E --> F["sha256File() Calculation"]
    F --> G{Checksum Valid?}
    G -->|No / Debug| H["diffFolders() Analysis"]
    G -->|Yes| I["Extract to buildTools/arch"]
    I --> J["Cleanup tmp.data"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Data flow and verification steps inside `fetchDependencies.ts`.*

```
Sources: [src/scripts/fetchDependencies.ts:1-234]()
```

---

# Page: Repository Layout & Apps

# Repository Layout & Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .storybook/preview-body.html
- knip.config.ts
- package.json
- src/apps/gb-studio-cli/gb-studio-cli.ts
- src/apps/gb-studio/game/preload.ts
- src/apps/gb-studio/main.ts
- src/apps/gb-studio/music/music.html
- src/apps/gb-studio/music/preload.ts
- src/apps/gb-studio/project/initProject.ts
- src/apps/gb-studio/webpack.renderer.config.js
- src/apps/gbs-music-web/components/MusicWebApp.tsx
- src/apps/gbs-music-web/components/MusicWebCredits.tsx
- src/apps/gbs-music-web/components/MusicWebSplash.tsx
- src/apps/gbs-music-web/components/MusicWebToolbar.tsx
- src/apps/gbs-music-web/components/hooks/useMusicWorkspace.ts
- src/apps/gbs-music-web/data/musicExamples.ts
- src/apps/gbs-music-web/lib/adapters.ts
- src/apps/gbs-music-web/lib/api.ts
- src/apps/gbs-music-web/lib/songBackup.ts
- src/apps/gbs-music-web/store/backupMusicMiddleware.ts
- src/apps/gbs-music-web/store/configureStore.ts
- src/apps/gbs-music-web/store/projectListeners.ts
- src/apps/gbs-music-web/webpack.music.web.config.js
- src/components/debugger/DebuggerRomUsage.tsx
- src/components/music/midi/musicMidiController.ts
- src/components/ui/hooks/use-local-storage-state.ts
- src/lib/compiler/buildProject.ts
- src/lib/compiler/buildResult.ts
- src/lib/compiler/buildRunner.ts
- src/lib/compiler/buildUsage.ts
- src/lib/compiler/buildWorker.ts
- src/renderer/lib/api/setup.ts
- src/shared/lib/helpers/8bit.ts
- src/store/features/buildGame/buildGameActions.ts
- src/store/features/debugger/debuggerState.ts
- src/store/features/project/projectActions.ts
- src/store/features/project/projectListeners.ts
- test/apps/gbs-music-web/adapters.test.ts
- test/apps/gbs-music-web/projectListeners.test.ts
- test/compiler/buildProject.test.ts
- test/compiler/buildRunner.test.ts
- test/compiler/buildUsage.test.ts
- test/compiler/buildWorker.test.ts
- test/helpers/8bit.test.js
- test/helpers/types.test.ts
- test/main/main.test.ts
- test/store/features/buildGame/buildGameActions.test.ts
- test/uge/ugwHelper.test.ts
- yarn.lock

</details>



## Purpose & Scope
This page details the structural layout of the GB Studio repository (`https://github.com/chrismaltby/gb-studio`), mapping out the application entry points (`src/apps`), core logic libraries (`src/lib` and `src/shared`), state management (`src/store`), user interface components (`src/components`), and project data structures (`appData`). It provides a technical reference for navigating and understanding code boundaries across the monorepo architecture.

---

## 1. The `src/apps` Directory (Application Entry Points)

The `src/apps` directory isolates distinct runtime targets of the GB Studio suite. Each subdirectory represents a standalone application or package with its own entry configuration, build process, and dependencies.

```mermaid
graph TD
  Root["GB Studio Repository"] --> Apps["src/apps"]
  Apps --> GBStudio["gb-studio (Electron App)"]
  Apps --> CLI["gb-studio-cli"]
  Apps --> MusicWeb["gbs-music-web"]
  Apps --> SharedApps["shared"]

  GBStudio --> MainTS["src/apps/gb-studio/main.ts"]
  CLI --> CLIEntry["src/apps/gb-studio-cli/gb-studio-cli.ts"]
  MusicWeb --> MusicApp["src/apps/gbs-music-web/components/MusicWebApp.tsx"]
```

### `gb-studio`
The primary desktop IDE built on Electron [package.json:1-52](). It manages the main OS process lifecycle, window creation, menu bindings, and IPC bridges.
* **Main Process Entry**: `src/apps/gb-studio/main.ts` handles window instantiation (`createSplash`, `createProjectWindow`), setting up IPC handlers, and triggering the compilation runner [src/apps/gb-studio/main.ts:1-166]().
* **Renderer Process**: Configured via webpack (`src/apps/gb-studio/webpack.renderer.config.js`), rendering the React UI.

### `gb-studio-cli`
A command-line interface utility allowing headless ROM compilation, web export, and project generation. It maps to binary output configuration [package.json:31-55]().
* **Entry Point**: `src/apps/gb-studio-cli/gb-studio-cli.ts` coordinates command-line arguments via `commander` and invokes headless compiler pipelines.

### `gbs-music-web`
A standalone, browser-based version of the hUGETracker music editor. It shares core music-editing slices with the main IDE while running entirely in standard web browsers using the File System Access API.
* **Entry Point**: `src/apps/gbs-music-web/components/MusicWebApp.tsx` initializes the web application shell, workspace hooks, and storage adapters [src/apps/gbs-music-web/components/MusicWebApp.tsx:1-52](), [src/apps/gbs-music-web/lib/adapters.ts:1-85]().

Sources:
- `package.json` [package.json:1-55]()
- `src/apps/gb-studio/main.ts` [src/apps/gb-studio/main.ts:1-166]()
- `src/apps/gbs-music-web/components/MusicWebApp.tsx` [src/apps/gbs-music-web/components/MusicWebApp.tsx:1-52]()
- `src/apps/gbs-music-web/lib/adapters.ts` [src/apps/gbs-music-web/lib/adapters.ts:1-85]()

---

## 2. Core Libraries (`src/lib` and `src/shared`)

GB Studio separates platform-agnostic business logic from Electron-specific implementations.

```mermaid
graph TD
  SubLib["src/lib"] --> Compiler["compiler/ (compileData, buildProject)"]
  SubLib --> Project["project/ (loadProjectData, createProject)"]
  SubLib --> ElectronHelpers["electron/ (dialogs, menus)"]

  SubShared["src/shared"] --> Entities["lib/entities/ (denormalizeEntities)"]
  SubShared --> Resources["lib/resources/ (ProjectResources)"]
  SubShared --> UGE["lib/uge/ (ugeHelper)"]
```

### `src/lib`
Contains desktop and editor-specific business logic, including:
* **`src/lib/compiler/`**: Core compilation pipeline modules (`buildProject.ts`, `buildWorker.ts`, `compileData.ts`) responsible for transforming project JSON resources into Game Boy assembly and ROM artifacts [src/lib/compiler/buildProject.ts:1-40]().
* **`src/lib/project/`**: Project persistence routines (`loadProjectData.ts`, `saveProjectData.ts`, `watchProject.ts`).
* **`src/lib/pluginManager/`**: Repository and local plugin loading utilities [src/apps/gb-studio/main.ts:150-166]().

### `src/shared`
Houses platform-agnostic TypeScript types, music drivers, serialization routines, and script data structures shared between `gb-studio` and `gbs-music-web`.
* **`src/shared/lib/entities/`**: Entity normalisation and schema definitions (`entitiesHelpers.ts`).
* **`src/shared/lib/resources/`**: Resource type specifications (`types.ts`, `compression.ts`).

Sources:
- `src/lib/compiler/buildProject.ts` [src/lib/compiler/buildProject.ts:1-40]()
- `src/apps/gb-studio/main.ts` [src/apps/gb-studio/main.ts:150-166]()

---

## 3. State Management & UI (`src/store` and `src/components`)

State management and UI primitives follow a strict unidirectional flow where components dispatch Redux actions that mutate normalized state structures or invoke asynchronous IPC tasks.

```mermaid
graph TD
  UIComp["src/components/ui"] --> Store["src/store/store.ts"]
  Store --> RootReducer["Root Reducer"]
  RootReducer --> EntitiesSlice["entitiesSlice"]
  RootReducer --> TrackerSlice["trackerSlice"]
  Store --> Thunks["Async Thunks (projectActions, buildGameActions)"]
  Thunks --> API["renderer/lib/api/setup.ts"]
```

### `src/store`
Configured using Redux Toolkit. State is organized into feature-based slices:
* **`src/store/features/project/`**: Project lifecycle actions (`openProject`, `loadProject`, `denormalizeProject`) [src/store/features/project/projectActions.ts:1-85]().
* **`src/store/features/entities/`**: Normalized storage for scenes, actors, triggers, sprites, and background metadata.
* **`src/store/features/tracker/`**: State slices for the music tracker and piano roll views.

### `src/components`
Contains the modular UI architecture:
* **`src/components/ui/`**: Reusable design system primitives (buttons, inputs, virtualized lists, tab layouts, and styled component wrappers).
* **`src/components/world/`**, **`src/components/scriptEditor/`**, **`src/components/music/`**: Complex feature-specific UI views.

Sources:
- `src/store/features/project/projectActions.ts` [src/store/features/project/projectActions.ts:1-85]()
- `src/renderer/lib/api/setup.ts` [src/renderer/lib/api/setup.ts:1-75]()

---

## 4. Application Data (`appData`)

The `appData` folder (and corresponding resource definitions in `src/shared/lib/resources/`) stores static runtime assets, template projects, default engine configurations, and scripts included with new installations.
* **Templates**: Base project files used when creating a new Game Boy game (`appData/templates/`).
* **Engine Templates**: Source files for the underlying Game Boy C/ASM engine injected into projects during compilation.

Sources:
- `package.json` [package.json:50-52]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/apps/gb-studio-cli/gb-studio-cli.ts
- src/apps/gb-studio/main.ts
- src/apps/gb-studio/project/initProject.ts
- src/apps/gbs-music-web/store/rootReducer.ts
- src/components/debugger/DebuggerRomUsage.tsx
- src/lib/compiler/buildProject.ts
- src/lib/compiler/buildResult.ts
- src/lib/compiler/buildRunner.ts
- src/lib/compiler/buildUsage.ts
- src/lib/compiler/buildWorker.ts
- src/lib/electron/dialog/confirmDeleteVariable.ts
- src/renderer/lib/api/setup.ts
- src/renderer/lib/workers/VariableUses.worker.ts
- src/renderer/lib/workers/variableUses.ts
- src/store/configureStore.ts
- src/store/features/buildGame/buildGameActions.ts
- src/store/features/debugger/debuggerState.ts
- src/store/features/entities/entitiesActions.ts
- src/store/features/music/musicListeners.ts
- src/store/features/project/projectActions.ts
- src/store/listenerMiddleware.ts
- src/store/rootReducer.ts
- test/__mocks__/apiMock.ts
- test/compiler/buildProject.test.ts
- test/compiler/buildRunner.test.ts
- test/compiler/buildUsage.test.ts
- test/compiler/buildWorker.test.ts
- test/main/main.test.ts
- test/store/features/buildGame/buildGameActions.test.ts
- test/store/features/entities/entitiesActions.test.ts
- test/store/features/music/musicListeners.test.ts
- test/store/features/soundfx/soundfxMiddleware.test.ts
- test/store/middleware.test.ts

</details>



This document provides a high-level overview of the core architecture of GB Studio, outlining how the desktop application framework, state management, and UI subsystems are structured. GB Studio is architected as an Electron desktop application running a React and Redux-based frontend that communicates with native main process services and a C-based compilation toolchain.

As this is a parent architecture page, detailed technical breakdowns of specific layers are delegated to dedicated child pages:
- For the underlying desktop shell, IPC surface, and window management, see [Electron Application Architecture](#2.1).
- For details regarding store configuration, entity adapters, and middleware pipelines, see [Redux State Management](#2.2).
- For information on primitive elements, virtualized lists, and design system components, see [UI Component Library](#2.3).

## High-Level System Architecture

GB Studio separates concerns across multiple distinct layers, moving from the user interface and reactive state down to project asset management and the ROM compilation pipeline.

```mermaid
graph TB
    subgraph "Presentation Layer"
        UI["React UI Components"]
        UIComp["UI Component Library"]
    end

    subgraph "State & Data Layer"
        Store["Redux Store"]
        Middleware["Custom Middleware & Listeners"]
    end

    subgraph "Desktop Shell Layer"
        Renderer["Renderer Process"]
        Main["Electron Main Process"]
        IPC["IPC & Preload Bridge"]
    end

    subgraph "Compilation & Engine Layer"
        Compiler["Build Pipeline & Workers"]
        GBDK["GBDK Toolchain & GBVM"]
    end

    UI --> Store
    UIComp --> UI
    Store --> Middleware
    Renderer --> IPC
    IPC --> Main
    Main --> Compiler
    Compiler --> GBDK
```

Sources:
- [src/store/configureStore.ts:1-34]()
- [src/apps/gb-studio/main.ts:1-166]()
- [src/renderer/lib/api/setup.ts:1-211]()

---

## 2.1. Electron Application Architecture

GB Studio is structured around an Electron multi-process architecture consisting of a privileged **Main Process** and isolated **Renderer Processes**. The main process (`src/apps/gb-studio/main.ts`) manages application lifecycles, native window creation (such as project editors, splash screens, and preferences), file system interactions, and background task orchestration [src/apps/gb-studio/main.ts:1-166]().

Communication between the renderer and main processes is handled securely via an IPC API bridge (`src/renderer/lib/api/setup.ts`), which exposes typed invocation methods for opening files, triggering builds, and listening to workspace events [src/renderer/lib/api/setup.ts:186-211]().

For deep technical details on window management, menu registration, preload scripts, and the complete IPC API surface, see [Electron Application Architecture](#2.1).

Sources:
- [src/apps/gb-studio/main.ts:1-166]()
- [src/renderer/lib/api/setup.ts:1-211]()

---

## 2.2. Redux State Management

State across the application is managed via a centralized Redux Toolkit store configured in `src/store/configureStore.ts`. The store coordinates normalized entity states (scenes, actors, triggers, assets), editor interaction states, and asynchronous workflows [src/store/configureStore.ts:1-34]().

A suite of custom middleware intercepts actions to synchronize state changes with the Electron main process, manage sound effects, handle throttling, and execute asset pipelines [src/store/configureStore.ts:3-33](). Project actions handle serialization, asynchronous project loading, and entity denormalization [src/store/features/project/projectActions.ts:49-84]().

For comprehensive information on store configuration, root reducers, entity adapters, and listener middleware, see [Redux State Management](#2.2).

Sources:
- [src/store/configureStore.ts:1-41]()
- [src/store/features/project/projectActions.ts:1-248]()

---

## 2.3. UI Component Library

The user interface relies on a robust library of primitive components, hooks, and styled primitives located under `src/components/ui`. These include virtualized lists (`FlatList`), input controls, buttons, menus, split panes, and themed wrappers designed to maintain consistent styling across all editor windows.

Components integrate directly with Redux selectors and action dispatchers to provide responsive visual feedback during world editing, script authoring, and asset inspection.

For complete documentation on UI primitives, icons, forms, and Storybook stories, see [UI Component Library](#2.3).

Sources:
- [src/store/configureStore.ts:1-41]()

---

# Page: Electron Application Architecture

# Electron Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/apps/gb-studio-cli/gb-studio-cli.ts
- src/apps/gb-studio/main.ts
- src/apps/gb-studio/menu.ts
- src/apps/gb-studio/project/initProject.ts
- src/components/app/App.tsx
- src/components/debugger/DebuggerRomUsage.tsx
- src/components/settings/SettingsPage.tsx
- src/components/settings/section/SettingsSectionCart.tsx
- src/components/settings/section/SettingsSectionColor.tsx
- src/components/settings/section/SettingsSectionControls.tsx
- src/components/settings/section/SettingsSectionEngineFields.tsx
- src/components/settings/section/SettingsSectionSGB.tsx
- src/components/settings/section/SettingsSectionSceneTypes.tsx
- src/components/settings/section/SettingsSectionSprites.tsx
- src/components/settings/section/SettingsSectionUI.tsx
- src/components/settings/style.tsx
- src/components/ui/hooks/use-select-all.ts
- src/components/ui/loading/LoadingPane.tsx
- src/components/world/WorldHelp.tsx
- src/lib/compiler/buildProject.ts
- src/lib/compiler/buildResult.ts
- src/lib/compiler/buildRunner.ts
- src/lib/compiler/buildUsage.ts
- src/lib/compiler/buildWorker.ts
- src/lib/helpers/appSettings.ts
- src/lib/helpers/getTmp.ts
- src/lib/helpers/updateChecker.ts
- src/lib/lang/initElectronL10N.ts
- src/lib/project/migrateWarning.ts
- src/renderer/lib/api/setup.ts
- src/renderer/lib/helpers/dom.ts
- src/shared/lib/helpers/promise.ts
- src/shared/lib/menu/types.ts
- src/store/features/buildGame/buildGameActions.ts
- src/store/features/debugger/debuggerState.ts
- src/store/features/engine/hooks/useEnabledSceneTypeIds.ts
- src/store/features/engine/hooks/useEngineFieldsDefaultValues.ts
- src/store/features/engine/hooks/useGroupedEngineFields.ts
- src/store/features/project/projectActions.ts
- test/__mocks__/electron-settings.js
- test/compiler/buildProject.test.ts
- test/compiler/buildRunner.test.ts
- test/compiler/buildUsage.test.ts
- test/compiler/buildWorker.test.ts
- test/main/main.test.ts
- test/store/features/buildGame/buildGameActions.test.ts

</details>



This page provides a technical breakdown of the Electron application architecture used in GB Studio. It details the process model separating the main and renderer processes, preload bridges, window configurations, native menus, and the inter-process communication (IPC) API surface. For information regarding state management within the application, see [Redux State Management](#2.2).

## Overview

GB Studio is structured around Electron, fusing Chromium for UI rendering and Node.js for OS-level integrations, filesystem operations, and compiler toolchain execution. The application adheres to strict process boundaries:

1. **Main Process**: Handles window orchestration, lifecycle hooks, native OS menus, filesystem access, and worker threads (`src/apps/gb-studio/main.ts`) [src/apps/gb-studio/main.ts:1-166]().
2. **Renderer Processes**: Encapsulate the UI layers running via React, interacting exclusively with backend systems via secure preload bridge APIs (`src/renderer/lib/api/setup.ts`) [src/renderer/lib/api/setup.ts:1-211]().

```mermaid
graph TD
    subgraph "Main Process Space"
        Main["Main Entrypoint\nsrc/apps/gb-studio/main.ts"]
        MenuSystem["Native Menus\nsrc/apps/gb-studio/menu.ts"]
        IPCHandlers["IPC Main Handlers\nipcMain.handle()"]
    end
    
    subgraph "Renderer Process Space"
        ProjectWin["Project Window\nApp.tsx"]
        SplashWin["Splash Window\nSplash.tsx"]
        PreferencesWin["Preferences Window"]
        APIBridge["Preload API Bridge\nrenderer/lib/api/setup.ts"]
    end
    
    Main --> MenuSystem
    Main --> IPCHandlers
    IPCHandlers <--> APIBridge
    APIBridge <--> ProjectWin
    APIBridge <--> SplashWin
    APIBridge <--> PreferencesWin
```

Sources: [src/apps/gb-studio/main.ts:1-166](), [src/renderer/lib/api/setup.ts:1-211]()

## Process Model & Entrypoints

### Main Process

The entry point for the Electron application resides in `src/apps/gb-studio/main.ts`. It controls application initialization via `app.whenReady()`, instantiates windows using `electron-window-state`, and configures IPC routing.

```mermaid
flowchart TD
    AppReady["app.whenReady()"] --> InitL10N["initElectronL10N()"]
    InitL10N --> BuildMenu["Build Application Menu\nsrc/apps/gb-studio/menu.ts"]
    BuildMenu --> CreateWindows["CreateWindow / CreateSplash"]
    CreateWindows --> RegisterIPC["Register ipcMain Handlers"]
    RegisterIPC --> WatchFiles["Initialize File Watchers\nsrc/lib/project/watchProject.ts"]
```

Sources: [src/apps/gb-studio/main.ts:1-166](), [test/main/main.test.ts:1-100]()

### Renderer Processes

Renderer processes are built as discrete bundles through Electron Forge and Webpack. Each major view represents a distinct entry window configuration:

| Window Name | Purpose | Entry Point / Component | Preload Mapping |
|-------------|---------|-------------------------|-----------------|
| Project Window | Main level editor workspace | `src/components/app/App.tsx` [src/components/app/App.tsx:32-120]() | Secure API Bridge (`setup.ts`) [src/renderer/lib/api/setup.ts:186-211]() |
| Splash Window | Initial boot / project picker | `createSplash()` [test/main/main.test.ts:121-143]() | Secure API Bridge |
| Preferences Window | Application-wide options | `createPreferences()` [test/main/main.test.ts:201-212]() | Secure API Bridge |

Sources: [src/renderer/lib/api/setup.ts:186-211](), [src/components/app/App.tsx:32-120](), [test/main/main.test.ts:121-212]()

## Windows & Menu System

### Window Lifecycle & Configuration

Windows are managed through helper routines in the main process (`src/apps/gb-studio/main.ts`), utilizing `electron-window-state` to persist positions and dimensions across user sessions.

```mermaid
classDiagram
    class BrowserWindow {
        +loadURL(url)
        +webContents
        +setMenu(menu)
        +show()
    }
    class MainApp {
        +createProjectWindow()
        +createSplash()
        +createPreferences()
        +switchLanguageDialog()
    }
    MainApp --> BrowserWindow : instantiates
```

Sources: [src/apps/gb-studio/main.ts:1-166](), [test/main/main.test.ts:121-212]()

### Application Menus

Menus are centralized in `src/apps/gb-studio/menu.ts`, managing native application menus, keyboard shortcuts, and dynamic state updates (such as grid visibility, connection toggles, and zoom levels via `ProjectWindowMenuState`).

```typescript
export interface ProjectWindowMenuState {
  showCollisions: SettingsState["showCollisions"];
  showConnections: SettingsState["showConnections"];
  showNavigator: SettingsState["showNavigator"];
  showSceneScreenGrid: SettingsState["showSceneScreenGrid"];
  navigationSection: NavigationSection;
}
```

Sources: [src/renderer/lib/api/setup.ts:121-128](), [src/apps/gb-studio/menu.ts:1-35]()

## Inter-Process Communication (IPC) & API Surface

### IPC Architecture

Renderer processes cannot execute Node.js or direct filesystem calls due to `nodeIntegration: false` and `contextIsolation: true`. Instead, data exchanges flow through `ipcRenderer.invoke()` on the renderer side and `ipcMain.handle()` on the main process side.

```mermaid
sequenceDiagram
    participant Renderer as "Renderer (App.tsx)"
    participant API as "API Wrapper (setup.ts)"
    participant Main as "Main Process (main.ts)"
    participant Worker as "Build Worker (buildWorker.ts)"

    Renderer->>API: API.project.build(project, options)
    API->>Main: ipcRenderer.invoke("project:build", payload)
    Main->>Worker: Spawn / Execute buildProject()
    Worker-->>Main: BuildResult (Success/Failed)
    Main-->>API: Return BuildResult JSON
    API-->>Renderer: Resolve Promise with BuildResult
```

Sources: [src/renderer/lib/api/setup.ts:1-211](), [src/apps/gb-studio/main.ts:1-166](), [src/lib/compiler/buildWorker.ts:49-135]()

### IPC API Surface

The complete exposed API contract available to the renderer processes is defined in `src/renderer/lib/api/setup.ts`. It organizes commands into functional categories:

* **`API.app`**: External link openings (`openExternal`), help guides (`openHelp`), cache cleanup (`deleteBuildCache`), zoom adjustment (`setZoomLevel`), and fetching patrons (`getPatrons`).
* **`API.l10n`**: Localization dictionary fetches (`getL10NStrings`).
* **`API.theme`**: Theme configuration retrievals (`getTheme`) and style mutation subscriptions (`onChange`).

```typescript
const APISetup = {
  platform: process.platform,
  env: "electron",
  test: () => console.log("Hello World"),
  app: {
    openExternal: (path: string) => ipcRenderer.invoke("open-external", path),
    openHelp: (helpPage: string) => ipcRenderer.invoke("open-help", helpPage),
    openFolder: (path: string) => ipcRenderer.invoke("open-folder", path),
    deleteBuildCache: () => ipcRenderer.invoke("build:delete-cache"),
    setZoomLevel: (level: number) => webFrame.setZoomLevel(level),
    getPatrons: (): Promise<Patrons> => ipcRenderer.invoke("app:get-patrons"),
    showProjectWindow: () => ipcRenderer.invoke("app:show-project-window"),
  },
  l10n: {
    getL10NStrings: (): Promise<L10NLookup> =>
      ipcRenderer.invoke("get-l10n-strings"),
  },
  theme: {
    getTheme: (): Promise<ThemeInterface> => ipcRenderer.invoke("get-theme"),
    onChange: (callback: (theme: ThemeInterface) => void) =>
      ipcRenderer.on("update-theme", (_, theme: ThemeInterface) =>
        callback(theme),
      ),
  },
  // ...
};
```

Sources: [src/renderer/lib/api/setup.ts:1-211]()

## Build Pipeline Integration within Electron

Long-running tasks like compiling Game Boy ROMs or exporting web builds are handled asynchronously via worker threads (`src/lib/compiler/buildWorker.ts`) triggered from main process handlers (`src/apps/gb-studio/main.ts`) and invoked via Redux thunks (`src/store/features/buildGame/buildGameActions.ts`).

```mermaid
graph TD
    Thunk["buildGame() Thunk\n(buildGameActions.ts)"] -->|API.project.build()| IPC["ipcMain.handle('project:build')"]
    IPC --> Worker["buildProject Worker\n(buildWorker.ts)"]
    Worker --> CompileData["compileData()\nsrc/lib/compiler/compileData.ts"]
    Worker --> EjectBuild["ejectBuild()\nsrc/lib/compiler/ejectBuild.ts"]
    Worker --> MakeBuild["makeBuild() [rgbds/gbdk]\nsrc/lib/compiler/makeBuild.ts"]
    MakeBuild --> Result["BuildWorkerResult\n(Success / Failed / UsageData)"]
```

Sources: [src/lib/compiler/buildWorker.ts:49-135](), [src/lib/compiler/buildProject.ts:25-93](), [src/store/features/buildGame/buildGameActions.ts:37-124]()

Sources: [src/renderer/lib/api/setup.ts:1-211](), [src/apps/gb-studio/main.ts:1-166](), [src/lib/compiler/buildWorker.ts:49-135](), [src/lib/compiler/buildProject.ts:25-93](), [src/store/features/buildGame/buildGameActions.ts:37-124](), [test/main/main.test.ts:1-212]()

---

# Page: Redux State Management

# Redux State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- src/apps/gbs-music-web/store/rootReducer.ts
- src/components/forms/AddReferenceMenu.tsx
- src/consts.ts
- src/lang/en.json
- src/lib/compiler/compileData.ts
- src/lib/compiler/generateGBVMData.ts
- src/lib/compiler/precompile/determineUsedAssets.ts
- src/lib/electron/dialog/confirmDeleteVariable.ts
- src/renderer/lib/workers/VariableUses.worker.ts
- src/renderer/lib/workers/variableUses.ts
- src/shared/lib/entities/entitiesHelpers.ts
- src/shared/lib/entities/entitiesTypes.ts
- src/shared/lib/resources/types.ts
- src/store/configureStore.ts
- src/store/features/console/consoleMiddleware.ts
- src/store/features/electron/electronMiddleware.ts
- src/store/features/entities/entitiesActions.ts
- src/store/features/entities/entitiesMiddleware.ts
- src/store/features/entities/entitiesState.ts
- src/store/features/music/musicListeners.ts
- src/store/features/settings/settingsMiddleware.ts
- src/store/features/settings/settingsState.ts
- src/store/features/soundfx/soundfxMiddleware.ts
- src/store/features/throttle/throttleMiddleware.ts
- src/store/listenerMiddleware.ts
- src/store/rootReducer.ts
- test/__mocks__/apiMock.ts
- test/compiler/compileData.test.ts
- test/compiler/generateGBVMData.test.ts
- test/dummydata.ts
- test/helpers/entitiesHelpers.test.ts
- test/resources/types.test.ts
- test/store/features/entities/entitiesActions.test.ts
- test/store/features/music/musicListeners.test.ts
- test/store/features/soundfx/soundfxMiddleware.test.ts
- test/store/middleware.test.ts

</details>



This page details the configuration and architecture of Redux state management within GB Studio. Redux acts as the central data store for both application UI states and complex game project data (scenes, actors, triggers, scripts, assets).

## Overview of Redux in GB Studio

GB Studio utilizes Redux Toolkit to organize state, reducers, actions, and selectors into feature-based modules. 

```mermaid
graph TD
    subgraph "Application UI"
        UI["UI Components & Editors"]
    end
    
    subgraph "Redux Core"
        Dispatch["useAppDispatch()"]
        Selectors["useAppSelector()"]
        Store["Redux Store (configureStore.ts)"]
    end
    
    subgraph "Middleware Chain"
        ElectronMW["electronMiddleware"]
        ConsoleMW["consoleMiddleware"]
        SoundFXMW["soundfxMiddleware"]
        ThrottleMW["throttleMiddleware"]
        EntitiesMW["entitiesMiddleware"]
    end
    
    subgraph "Root Reducer & Slices"
        RootReducer["rootReducer.ts"]
        EntitiesSlice["entities (Normalized Game Data)"]
        EditorSlice["editor (UI & Tool State)"]
        SettingsSlice["settings (Project & App Settings)"]
        MusicSlice["music & Tracker State"]
    end
    
    UI -->|"Dispatches Actions"| Dispatch
    Dispatch -->|"Intercepts/Handles"| MiddlewareChain
    MiddlewareChain -->|"Passes Action"| RootReducer
    RootReducer -->|"Updates"| Store
    Store -->|"Reads via"| Selectors
    Selectors -->|"Renders"| UI
    
    RootReducer --> EntitiesSlice
    RootReducer --> EditorSlice
    RootReducer --> SettingsSlice
    RootReducer --> MusicSlice

    style Store fill:none,stroke:#000,stroke-width:2px
    style RootReducer fill:none,stroke:#000,stroke-width:2px
```

Sources: [src/store/configureStore.ts:1-41](), [src/store/rootReducer.ts:1-30](), [src/store/features/entities/entitiesState.ts:1-174]()

---

## Store Configuration & Root Reducer

The Redux store is initialized in `src/store/configureStore.ts` using Redux Toolkit's `configureStore`. It combines all slice reducers via `src/store/rootReducer.ts` and chains several custom middleware layers.

```mermaid
graph LR
    subgraph "configureStore.ts"
        CS[configureStore]
    end
    
    subgraph "rootReducer.ts"
        RR[combineReducers / rootReducer]
    end
    
    subgraph "Middleware"
        TM[throttleMiddleware]
        EM[electronMiddleware]
        CM[consoleMiddleware]
        SM[soundfxMiddleware]
        EN[entitiesMiddleware]
    end

    CS --> RR
    CS --> TM
    CS --> EM
    CS --> CM
    CS --> SM
    CS --> EN

    style CS fill:none,stroke:#000,stroke-width:2px
    style RR fill:none,stroke:#000,stroke-width:2px
```

Sources: [src/store/configureStore.ts:1-41](), [src/store/rootReducer.ts:1-30]()

---

## Entity Adapters

Game assets and entities (actors, triggers, scenes, sprites, custom events, variables) are normalized using Redux Toolkit's `createEntityAdapter` to provide optimized CRUD operations.

```mermaid
graph TD
    subgraph "EntitiesState [src/store/features/entities/entitiesState.ts]"
        ES[EntitiesState]
        ES --> Actors[actorsAdapter]
        ES --> Scenes[scenesAdapter]
        ES --> Triggers[triggersAdapter]
        ES --> Sprites[spriteSheetsAdapter]
        ES --> Scripts[scriptEventsAdapter]
    end

    subgraph "EntityState Structure"
        AdapterState[EntityState Record]
        AdapterState --> IDs["ids: string[]"]
        AdapterState --> Map["entities: Record<string, T>"]
    end

    Actors --> AdapterState
    Scenes --> AdapterState
    Triggers --> AdapterState
    Sprites --> AdapterState
    Scripts --> AdapterState

    style ES fill:none,stroke:#000,stroke-width:2px
    style AdapterState fill:none,stroke:#000,stroke-width:2px
```

Sources: [src/store/features/entities/entitiesState.ts:70-96](), [src/shared/lib/entities/entitiesTypes.ts:212-237]()

---

## Listener and Custom Middleware Architecture

GB Studio implements several specialized custom middleware handlers to bridge Redux actions with Electron IPC, audio playback, console logging, entity management, and state throttling.

```mermaid
graph TD
    Action["Redux Action Dispatched"] --> MiddlewareRunner{Middleware Chain}
    
    MiddlewareRunner -->|electronMiddleware| Electron["Syncs state changes to main process via IPC"]
    MiddlewareRunner -->|consoleMiddleware| Console["Appends warnings/errors to internal console state"]
    MiddlewareRunner -->|soundfxMiddleware| SoundFX["Triggers sound effects & audio previews"]
    MiddlewareRunner -->|throttleMiddleware| Throttle["Throttles high-frequency UI updates"]
    MiddlewareRunner -->|entitiesMiddleware| Entities["Manages entity relationships & cascade deletions"]

    style Action fill:none,stroke:#000,stroke-width:2px
    style MiddlewareRunner fill:none,stroke:#000,stroke-width:2px
```

### Custom Middleware Breakdown

1. **`electronMiddleware` (`src/store/features/electron/electronMiddleware.ts`)**: Listens for specific state changes or actions and communicates with the Electron main process via IPC channels (e.g., saving projects, updating window state, triggering native dialogs).
2. **`consoleMiddleware` (`src/store/features/console/consoleMiddleware.ts`)**: Captures build output, compiler warnings, and runtime errors, routing them into the editor's debug and console views.
3. **`soundfxMiddleware` (`src/store/features/soundfx/soundfxMiddleware.ts`)**: Intercepts sound effect test/play actions and routes them to the audio subsystem for previewing sound assets.
4. **`throttleMiddleware` (`src/store/features/throttle/throttleMiddleware.ts`)**: Throttles rapid-fire actions (such as dragging actors or resizing windows) to prevent performance degradation in state updates.
5. **`entitiesMiddleware` (`src/store/features/entities/entitiesMiddleware.ts`)**: Handles cross-entity business logic, cascading updates, and reference integrity checks when project resources are mutated or deleted.

Sources: [src/store/configureStore.ts:20-41](), [src/store/features/electron/electronMiddleware.ts:1-50](), [src/store/features/console/consoleMiddleware.ts:1-30](), [src/store/features/soundfx/soundfxMiddleware.ts:1-30](), [src/store/features/throttle/throttleMiddleware.ts:1-30](), [src/store/features/entities/entitiesMiddleware.ts:1-30]()

---

# Page: UI Component Library

# UI Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/forms/AnimationStateSelect.tsx
- src/components/forms/AutoTileFlipSelect.tsx
- src/components/forms/AvatarSelect.tsx
- src/components/forms/BackgroundSelect.tsx
- src/components/forms/BackgroundSelectButton.tsx
- src/components/forms/ColorCorrectionSelect.tsx
- src/components/forms/ColorModeOverrideSelect.tsx
- src/components/forms/ColorModeSelect.tsx
- src/components/forms/ConstantSelect.tsx
- src/components/forms/DMGPaletteSelectButton.tsx
- src/components/forms/DMGPaletteSelectModal.tsx
- src/components/forms/EmoteSelect.tsx
- src/components/forms/EngineFieldSelect.tsx
- src/components/forms/FontSelect.tsx
- src/components/forms/InputPicker.tsx
- src/components/forms/MusicSelect.tsx
- src/components/forms/ObjPaletteSelect.tsx
- src/components/forms/PaletteIndexSelect.tsx
- src/components/forms/PaletteSelect.tsx
- src/components/forms/PaletteSelectButton.tsx
- src/components/forms/SceneSelect.tsx
- src/components/forms/SceneTypeSelect.tsx
- src/components/forms/SpriteSheetSelect.tsx
- src/components/forms/SpriteSheetSelectButton.tsx
- src/components/forms/TilesetSelect.tsx
- src/components/ui/buttons/Button.tsx
- src/components/ui/buttons/DropdownButton.tsx
- src/components/ui/buttons/ZoomButton.tsx
- src/components/ui/buttons/style.ts
- src/components/ui/form/Checkbox.tsx
- src/components/ui/form/CheckboxField.tsx
- src/components/ui/form/InputGroup.tsx
- src/components/ui/form/Select.tsx
- src/components/ui/form/SelectWindowed.tsx
- src/components/ui/form/Slider.tsx
- src/components/ui/form/ToggleButtonGroup.tsx
- src/components/ui/form/layout/FormLayout.tsx
- src/components/ui/form/layout/style.ts
- src/components/ui/form/style.ts
- src/components/ui/hooks/use-flatlist-reparent-dnd.ts
- src/components/ui/hooks/use-nested-menu.tsx
- src/components/ui/hooks/use-resizable.ts
- src/components/ui/hooks/use-restore-scroll.ts
- src/components/ui/hooks/use-save-scroll.ts
- src/components/ui/hooks/use-split-pane.ts
- src/components/ui/icons/Icons.tsx
- src/components/ui/lists/EntityListItem.tsx
- src/components/ui/lists/EntityListItemDnD.tsx
- src/components/ui/lists/FlatList.tsx
- src/components/ui/lists/FlatListOuterDropTarget.tsx
- src/components/ui/lists/SortableList.tsx
- src/components/ui/lists/style.ts
- src/components/ui/menu/Menu.tsx
- src/components/ui/menu/style.ts
- src/components/ui/tabs/Tabs.tsx
- src/components/ui/tabs/style.ts
- src/lib/compiler/applyPrefabs.ts
- src/lib/compiler/objCache.ts
- src/lib/events/eventActorSetState.js
- src/lib/helpers/cache.ts
- src/stories/app/AppToolbar.stories.tsx
- src/stories/ui/buttons/DropdownButton.stories.tsx
- src/stories/ui/form/Select.stories.tsx
- src/stories/ui/form/layout/FormLayout.stories.tsx
- src/stories/ui/scripting/ScriptEventHeader.stories.tsx
- test/components/forms/PaletteSelect.test.tsx
- test/components/forms/PaletteSelectButton.test.tsx
- test/components/ui/cards/SearchableCard.test.tsx
- test/components/ui/form/SelectWindowed.test.tsx
- test/components/ui/hooks/use-split-pane.test.ts

</details>



The UI Component Library (`src/components/ui`) provides the foundational design system and building blocks for GB Studio’s Electron and web rendering environments. Built heavily on top of `styled-components`, it enforces consistent typography, color themes, spacing tokens, and accessibility patterns across editors, inspectors, lists, and forms.

---

## 1. Icons & Visual Primitives

GB Studio uses lightweight inline SVG components for icons, status indicators, and toolbars. Many icon elements support custom sizing, CSS styling, and animation wrappers (e.g., loading spinners).

*   `LoadingIcon`, `UpdateIcon`, `FolderIcon`, `Grid2x2Icon`, `FullscreenIcon`: Rendered via raw SVG paths inside styled wrapper components [src/components/ui/icons/Icons.tsx:9-49]().
*   `RotatingSVG`: A styled-components animation wrapper utilizing `rotateReverse` keyframes for ongoing operations like loading states [src/components/ui/icons/Icons.tsx:5-7]().

```mermaid
graph TD
    A["Icons.tsx"] --> B["LoadingIcon"]
    A --> C["FolderIcon"]
    A --> D["Grid2x2Icon"]
    A --> E["FullscreenIcon"]
    B --> F["RotatingSVG"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```

> **Sources:** `src/components/ui/icons/Icons.tsx` [src/components/ui/icons/Icons.tsx:1-133]()

---

## 2. Lists & Virtualized FlatList

To handle thousands of project entities (scenes, actors, triggers, variables) without performance bottlenecks, GB Studio utilizes a virtualized list architecture built on `react-window` and custom wrapper hooks.

*   `FlatList`: A virtualized list component accepting items, selection callbacks, cache keys, and custom row renderers [src/components/ui/lists/FlatList.tsx:33-48](). It throttles keyboard navigation (`ArrowDown`, `ArrowUp`, `Home`, `End`) and performs prefix-based type-to-search [src/components/ui/lists/FlatList.tsx:138-218]().
*   `EntityListItem`: Renders individual list items with dedicated icons mapped by entity type (`scene`, `actor`, `trigger`, `variable`, `sprite`, `song`, etc.), integrated context menus via `useContextMenu`, and inline renaming features via `RenameInput` [src/components/ui/lists/EntityListItem.tsx:40-259]().

```mermaid
graph TD
    sub5["FlatList.tsx"]
    sub6["EntityListItem.tsx"]
    sub5 -->|Renders Row| sub6
    sub5 -->|Uses Hook| sub7["useCachedScroll"]
    sub6 -->|Invokes| sub8["useContextMenu"]

    style sub5 fill:none,stroke:#000,stroke-width:2px
    style sub6 fill:none,stroke:#000,stroke-width:2px
    style sub7 fill:none,stroke:#000,stroke-width:2px
    style sub8 fill:none,stroke:#000,stroke-width:2px
```

> **Sources:** `src/components/ui/lists/FlatList.tsx` [src/components/ui/lists/FlatList.tsx:1-317](), `src/components/ui/lists/EntityListItem.tsx` [src/components/ui/lists/EntityListItem.tsx:1-275]()

---

## 3. Forms, Selects & Sliders

Form controls provide input binding, dropdown menus with custom option rendering, and range management.

*   `Select`: An enhanced wrapper around windowed select libraries configured with custom height calculation, portal targets (`#MenuPortal`), and theme-aware input controls [src/components/ui/form/Select.tsx:63-101]().
*   `Slider`: Built with `react-range`, it supports standard and bipolar ranges (with automatic zero-markers for negative/positive values), step snapping, and dynamic track gradient calculations (`buildTrackBackground`) [src/components/ui/form/Slider.tsx:202-254]().

```mermaid
graph TD
    sub9["Select.tsx"] -->|Extends| sub10["SelectWindowed"]
    sub11["Slider.tsx"] -->|Uses| sub12["react-range"]
    sub11 -->|Calculates| sub13["buildTrackBackground"]

    style sub9 fill:none,stroke:#000,stroke-width:2px
    style sub10 fill:none,stroke:#000,stroke-width:2px
    style sub11 fill:none,stroke:#000,stroke-width:2px
    style sub12 fill:none,stroke:#000,stroke-width:2px
    style sub13 fill:none,stroke:#000,stroke-width:2px
```

> **Sources:** `src/components/ui/form/Select.tsx` [src/components/ui/form/Select.tsx:1-499](), `src/components/ui/form/Slider.tsx` [src/components/ui/form/Slider.tsx:1-254]()

---

## 4. Buttons & Dropdown Buttons

Buttons support multiple sizing (`small`, `medium`, `large`) and functional variants (`normal`, `primary`, `transparent`, `underlined`, `anchor`) [src/components/ui/buttons/style.ts:6-62]().

*   `DropdownButton`: Combines standard button interactions with popover menus, keyboard navigation blocking, blur listeners, and multi-level submenu hover delays (`onMenuItemHover`) [src/components/ui/buttons/DropdownButton.tsx:54-231]().

```mermaid
graph TD
    sub14["Button.tsx"] --> sub15["StyledButton"]
    sub16["DropdownButton.tsx"] --> sub14
    sub16 --> sub17["RelativePortal"]
    sub15 --> sub18["style.ts"]

    style sub14 fill:none,stroke:#000,stroke-width:2px
    style sub15 fill:none,stroke:#000,stroke-width:2px
    style sub16 fill:none,stroke:#000,stroke-width:2px
    style sub17 fill:none,stroke:#000,stroke-width:2px
    style sub18 fill:none,stroke:#000,stroke-width:2px
```

> **Sources:** `src/components/ui/buttons/DropdownButton.tsx` [src/components/ui/buttons/DropdownButton.tsx:1-651](), `src/components/ui/buttons/style.ts` [src/components/ui/buttons/style.ts:1-516]()

---

## 5. Tabs & Layout Primitives

Layout elements structure editors into distinct functional zones, supporting sticky scrolling headers and multi-variant tab bars.

*   `TabBar`: Manages active states across tabs (`normal`, `secondary`, `eventSection`, `scriptEvent`) with automated overflow handling [src/components/ui/tabs/Tabs.tsx:23-55]().
*   `StickyTabs` & `TabSettings`: Provide sticky positioning and secondary background containers for nested property views [src/components/ui/tabs/Tabs.tsx:62-72]().

```mermaid
graph TD
    sub19["Tabs.tsx"] --> sub20["TabBar"]
    sub19 --> sub21["StickyTabs"]
    sub19 --> sub22["TabSettings"]
    sub20 --> sub23["style.ts"]

    style sub19 fill:none,stroke:#000,stroke-width:2px
    style sub20 fill:none,stroke:#000,stroke-width:2px
    style sub21 fill:none,stroke:#000,stroke-width:2px
    style sub22 fill:none,stroke:#000,stroke-width:2px
    style sub23 fill:none,stroke:#000,stroke-width:2px
```

> **Sources:** `src/components/ui/tabs/Tabs.tsx` [src/components/ui/tabs/Tabs.tsx:1-72](), `src/components/ui/tabs/style.ts` [src/components/ui/tabs/style.ts:1-253]()

---

# Page: Game Editor

# Game Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/world/WorldPage.tsx
- src/components/world/WorldView.tsx
- src/components/world/entities/scenes/cursor/modes/useSceneGridSelectionCursorMode.tsx
- src/components/world/inspector/WorldInspectorRouter.tsx
- src/components/world/navigator/WorldNavigator.tsx
- src/components/world/toolbar/ToolPicker.tsx
- src/shared/lib/tiles/grid.ts
- src/store/features/editor/editorState.ts
- test/components/world/entities/scenes/cursor/modes/useSceneGridSelectionCursorMode.test.tsx
- test/store/features/editor/editorState.test.ts
- test/tiles/grid.test.ts

</details>



The Game Editor is the core visual workspace in GB Studio where developers design and structure their Game Boy games. It coordinates multiple specialized panels, canvas views, and tools—managed centrally by the Redux store in `src/store/features/editor/editorState.ts:1-220]()`—to enable seamless creation of worlds, scenes, actors, triggers, and graphical assets.

```mermaid
flowchart TD
    subgraph "Game_Editor_Workspace"
        WE["World Editor\n(WorldView.tsx)"]
        SM["Scene Management\n(SceneView.tsx)"]
        AS["Actor & Trigger System"]
        SE["Sprite Editor"]
        NI["Navigators & Inspectors\n(WorldNavigator.tsx)"]
    end
    
    NI --> |"selects"| WE
    WE --> |"contains"| SM
    SM --> |"contains"| AS
    NI --> |"inspects"| NI
    
    subgraph "State & Storage"
        ED["EditorState\n(editorState.ts)"]
    end
    
    WE -.-> ED
    SM -.-> ED
    AS -.-> ED
```

Sources:
- [src/store/features/editor/editorState.ts:1-220]()
- [src/components/world/WorldView.tsx:1-60]()
- [src/components/world/navigator/WorldNavigator.tsx:1-48]()

## 3.1. World Editor

The World Editor provides a bird's-eye canvas (`WorldView.tsx`) where all scenes and notes within a project are laid out [src/components/world/WorldView.tsx:111-166]()]. Users can select editing tools via `ToolPicker.tsx` [src/components/world/toolbar/ToolPicker.tsx:38-70](), navigate using zoom and scroll coordinates, create scene connections, and execute clipboard operations.

For details, see [World Editor](#3.1).

Sources:
- [src/components/world/WorldView.tsx:111-166]()
- [src/components/world/toolbar/ToolPicker.tsx:38-70]()

## 3.2. Scene Management

Scene Management covers individual scene architecture, tilemap layouts, collision data, and multi-layered editing. Redux reducers and grid helpers handle operations like grid selections, copying, and pasting tile data (`src/shared/lib/tiles/grid.ts:1-125]`). Inspector panes allow configuring background assignments and color modes.

For details, see [Scene Management](#3.2).

Sources:
- [src/shared/lib/tiles/grid.ts:1-125]()
- [src/components/world/inspector/WorldInspectorRouter.tsx:14-50]()

## 3.3. Actor & Trigger System

The Actor & Trigger System handles interactive entities placed inside scenes, including non-player characters, enemies, the player start position, and spatial trigger zones [src/components/world/inspector/WorldInspectorRouter.tsx:28-33]()]. Prefabs enable reusable entity templates across multiple scenes, configured through dedicated inspector routers and reducers [src/store/features/editor/editorState.ts:36-60]().

For details, see [Actor & Trigger System](#3.3).

Sources:
- [src/components/world/inspector/WorldInspectorRouter.tsx:28-33]()
- [src/store/features/editor/editorState.ts:36-60]()

## 3.4. Sprite Editor

The Sprite Editor manages metasprites, tile palettes, animation timelines, and sprite tile detection [src/store/features/editor/editorState.ts:199-211]()]. It enables the assembly of multi-tile character and object animations used throughout game scenes.

For details, see [Sprite Editor](#3.4).

Sources:
- [src/store/features/editor/editorState.ts:199-211]()

## 3.5. Navigators & Inspectors

Navigators and inspectors provide hierarchical browsing and property editing for all project resources. The `WorldNavigator.tsx` sidebar organizes panes for scenes, prefabs, custom events, constants, and variables [src/components/world/navigator/WorldNavigator.tsx:34-40](), while `WorldInspectorRouter.tsx` dynamically routes inspection panels based on active entity selections [src/components/world/inspector/WorldInspectorRouter.tsx:14-52]().

For details, see [Navigators & Inspectors](#3.5).

Sources:
- [src/components/world/navigator/WorldNavigator.tsx:34-40]()
- [src/components/world/inspector/WorldInspectorRouter.tsx:14-52]()

---

# Page: World Editor

# World Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/app/AppToolbar.tsx
- src/components/debugger/DebuggerControls.tsx
- src/components/debugger/DebuggerPanes.tsx
- src/components/world/WorldCursor.tsx
- src/components/world/WorldPage.tsx
- src/components/world/WorldView.tsx
- src/components/world/connections/Connections.tsx
- src/components/world/connections/Connections.worker.ts
- src/components/world/connections/PlayerStartMarker.tsx
- src/components/world/entities/scenes/SceneTileSelectionOverlay.tsx
- src/components/world/entities/scenes/actors/ActorView.tsx
- src/components/world/entities/scenes/cursor/SceneCursorView.tsx
- src/components/world/entities/scenes/cursor/getDragOffset.ts
- src/components/world/entities/scenes/cursor/modes/SceneCursorMode.ts
- src/components/world/entities/scenes/cursor/modes/paintCursorHelpers.ts
- src/components/world/entities/scenes/cursor/modes/useActorPlacementCursorMode.tsx
- src/components/world/entities/scenes/cursor/modes/useCollisionPaintCursorMode.tsx
- src/components/world/entities/scenes/cursor/modes/useColorPaintCursorMode.tsx
- src/components/world/entities/scenes/cursor/modes/useDefaultCursorMode.ts
- src/components/world/entities/scenes/cursor/modes/useEntityDragCursorMode.ts
- src/components/world/entities/scenes/cursor/modes/useEraserCursorMode.tsx
- src/components/world/entities/scenes/cursor/modes/useSceneGridSelectionCursorMode.tsx
- src/components/world/entities/scenes/cursor/modes/useSceneSelectCursorMode.ts
- src/components/world/entities/scenes/cursor/modes/useTilePaintCursorMode.tsx
- src/components/world/entities/scenes/cursor/modes/useTriggerPlacementCursorMode.tsx
- src/components/world/entities/scenes/triggers/TriggerView.tsx
- src/components/world/inspector/WorldInspectorRouter.tsx
- src/components/world/inspector/constants/ConstantInspector.tsx
- src/components/world/inspector/variables/VariableInspector.tsx
- src/components/world/navigator/VariableNavigatorPane.tsx
- src/components/world/navigator/WorldNavigator.tsx
- src/components/world/toolbar/ToolPicker.tsx
- src/shared/lib/tiles/grid.ts
- src/store/features/clipboard/clipboardActions.ts
- src/store/features/clipboard/clipboardHelpers.ts
- src/store/features/clipboard/clipboardTypes.ts
- src/store/features/console/consoleState.ts
- src/store/features/editor/editorState.ts
- src/store/features/entities/reducers/actorsReducers.ts
- src/store/features/entities/reducers/constantsReducers.ts
- src/store/features/entities/reducers/variablesReducers.ts
- src/store/features/error/errorState.ts
- src/store/features/metadata/metadataState.ts
- src/store/features/music/musicState.ts
- src/store/features/navigation/navigationState.ts
- test/components/world/connections/Connections.worker.test.ts
- test/components/world/entities/scenes/cursor/getDragOffset.test.ts
- test/components/world/entities/scenes/cursor/modes/paintCursorHelpers.test.ts
- test/components/world/entities/scenes/cursor/modes/useCollisionPaintCursorMode.test.tsx
- test/components/world/entities/scenes/cursor/modes/useSceneGridSelectionCursorMode.test.tsx
- test/components/world/entities/scenes/cursor/modes/useTilePaintCursorMode.test.tsx
- test/store/features/clipboard/clipboardActions.test.ts
- test/store/features/console/consoleState.test.ts
- test/store/features/editor/editorState.test.ts
- test/store/features/entities/reducers/constantsReducers.test.ts
- test/store/features/entities/reducers/variablesReducers.test.ts
- test/store/features/music/musicState.test.ts
- test/tiles/grid.test.ts

</details>



The World Editor is the central visual canvas and management interface in GB Studio where game worlds, scenes, actors, triggers, notes, and connections are created, arranged, and inspected. It coordinates user actions through Redux state slices, interactive cursor modes, custom tool pickers, and clipboard operations.

For information regarding scene tilemaps and layers, see [Scene Management](#3.2). For details on actors and triggers, see [Actor & Trigger System](#3.3).

---

## 1. Overview & Component Architecture

The World Editor interface is divided into two primary layout areas: the `WorldView` canvas where scenes and entities are positioned in a 2D coordinate space, and the `WorldNavigator` sidebar (supporting scenes, actors, triggers, prefabs, variables, and constants).

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        Editor["World Editor Workspace"]
        Canvas["WorldView Canvas"]
        Navigator["WorldNavigator Pane"]
        ToolPicker["Tool Picker Toolbar"]
        CursorModes["Cursor & Brush Modes"]
    end

    subgraph CodeSpace["Code Entity Space"]
        WorldView["src/components/world/WorldView.tsx"]
        WorldNavigator["src/components/world/navigator/WorldNavigator.tsx"]
        ToolPickerComp["src/components/world/toolbar/ToolPicker.tsx"]
        EditorState["src/store/features/editor/editorState.ts"]
        SceneCursorMode["src/components/world/entities/scenes/cursor/modes/SceneCursorMode.ts"]
    end

    Editor --> WorldView
    Editor --> WorldNavigator
    ToolPicker --> ToolPickerComp
    CursorModes --> SceneCursorMode
    Editor --> EditorState

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources:
- [src/components/world/WorldView.tsx:1-164]()
- [src/store/features/editor/editorState.ts:1-220]()

---

## 2. WorldView Canvas & Rendering

The `WorldView` component (`[src/components/world/WorldView.tsx:1]()`) manages the main scrollable document canvas where all scenes (`SceneView`), notes (`NoteView`), entity connections (`Connections`), and the player start position (`PlayerStartMarker`) are rendered.

```mermaid
flowchart TD
    Title["Figure: WorldView Rendering Pipeline"]
    WorldView["src/components/world/WorldView.tsx"] --> WorldEntities["WorldEntities Component"]
    WorldEntities --> SceneView["src/components/world/entities/scenes/SceneView.tsx"]
    WorldEntities --> NoteView["src/components/world/entities/notes/NoteView.tsx"]
    WorldEntities --> Connections["src/components/world/connections/Connections.tsx"]
    WorldEntities --> PlayerMarker["src/components/world/connections/PlayerStartMarker.tsx"]
    WorldView --> Overlay["WorldInteractionOverlay"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources:
- [src/components/world/WorldView.tsx:53-164]()

---

## 3. Tool Picker & Cursor Modes

The active tool and cursor interaction mode are maintained within `EditorState` (`[src/store/features/editor/editorState.ts:36-45]()`). Tools include `"select"`, `"scene"`, `"actors"`, `"triggers"`, `"collisions"`, `"colors"`, `"eraser"`, and `"tiles"`.

Cursor modes evaluate event priorities and view properties via `SceneCursorMode` definitions (`[src/components/world/entities/scenes/cursor/modes/SceneCursorMode.ts:35-46]()`).

```mermaid
flowchart TD
    Title["Figure: Cursor Mode Resolution Architecture"]
    State["editorState.tool / selectedBrush"] --> SelectModes["getSceneCursorEventModes()"]
    SelectModes --> ModeCheck["getCapturedSceneCursorEventMode()"]
    ModeCheck --> Handler["SceneCursorMouseDownHandler / onMouseMove"]
    Handler --> ReduxDispatch["Redux Action Dispatch"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources:
- [src/store/features/editor/editorState.ts:36-48]()
- [src/components/world/entities/scenes/cursor/modes/SceneCursorMode.ts:35-86]()

---

## 4. Connections & Player Start Marker

Scene connections (linking scene exits, doors, or triggers to destination scenes) are calculated and rendered via `Connections` (`[src/components/world/connections/Connections.tsx:1-20]`). Background web workers or memoized selectors compute line paths across scenes. The `PlayerStartMarker` (`[src/components/world/connections/PlayerStartMarker.tsx:1-25]`) highlights the initial spawn scene and tile coordinate for the player entity.

Sources:
- [src/components/world/WorldView.tsx:11-49]()

---

## 5. Clipboard & Copy/Paste Operations

Clipboard operations for scenes, actors, triggers, script events, and scene grids are governed by `clipboardActions` (`[src/store/features/clipboard/clipboardActions.ts:1-50]()`) and validated via `clipboardHelpers` (`[src/store/features/clipboard/clipboardHelpers.ts:1-30]()`). 

Data is serialized into custom buffer formats defined in `clipboardTypes` (`[src/store/features/clipboard/clipboardTypes.ts:22-31]()`), allowing rich copy-paste of spatial structures across project windows.

Sources:
- [src/store/features/clipboard/clipboardActions.ts:1-85]()
- [src/store/features/clipboard/clipboardTypes.ts:22-165]()
- [src/store/features/clipboard/clipboardHelpers.ts:1-200]()

---

# Page: Scene Management

# Scene Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/debugger/DebuggerDataUsage.tsx
- src/components/dialogue/DialogueReviewLine.tsx
- src/components/dialogue/DialogueReviewScene.tsx
- src/components/forms/SceneBackgroundTypeDropdown.tsx
- src/components/rendering/SpriteSheetCanvas.tsx
- src/components/rendering/TilemapLayersCanvas.tsx
- src/components/rendering/TilemapLayersCanvas.worker.ts
- src/components/rendering/tilemapLayersScheduler.ts
- src/components/rendering/tilemapLayersWorkerPool.ts
- src/components/script/context/SceneContext.tsx
- src/components/ui/debugger/LinkButton.tsx
- src/components/world/contextMenus/useSceneContextMenu.ts
- src/components/world/entities/notes/NoteView.tsx
- src/components/world/entities/scenes/SceneEventHelper.tsx
- src/components/world/entities/scenes/SceneFilteredOverlay.tsx
- src/components/world/entities/scenes/SceneResizeHandles.tsx
- src/components/world/entities/scenes/SceneTileLayers.tsx
- src/components/world/entities/scenes/SceneView.tsx
- src/components/world/entities/scenes/helpers/sceneSelectionPreview.ts
- src/components/world/entities/scenes/hooks/useSceneLabelOffsets.ts
- src/components/world/hooks/useRectVisibleInWorldViewport.ts
- src/components/world/hooks/useWorldEntityDrag.ts
- src/components/world/inspector/actors/ActorScripts.tsx
- src/components/world/inspector/scenes/SceneInspector.tsx
- src/components/world/inspector/scenes/tilemap/SceneAutotileSelection.tsx
- src/components/world/inspector/scenes/tilemap/SceneTilemapInfoPane.tsx
- src/components/world/inspector/scenes/tilemap/SceneTilemapPalettePane.tsx
- src/components/world/inspector/scenes/tilemap/TilesetUnsetDefaultsOverlay.tsx
- src/components/world/inspector/triggers/TriggerScripts.tsx
- src/components/world/toolbar/BrushToolbar.tsx
- src/lib/compiler/compileSceneTilemaps.ts
- src/shared/lib/compiler/buildAssetUsage.ts
- src/shared/lib/compiler/buildUsageItems.ts
- src/shared/lib/resources/compression.ts
- src/shared/lib/tiles/sceneTilemapData.ts
- src/shared/lib/tiles/sceneTilemapReferences.ts
- src/store/features/editor/editorActions.ts
- src/store/features/entities/reducers/projectLifecycleReducers.ts
- src/store/features/entities/reducers/scenesReducers.ts
- src/store/features/entities/reducers/tilesetsReducers.ts
- test/compiler/compileSceneTilemaps.test.ts
- test/components/debugger/DebuggerDataUsage.test.tsx
- test/components/rendering/TilemapLayersCanvas.test.tsx
- test/components/rendering/TilemapLayersCanvas.worker.test.ts
- test/components/rendering/tilemapLayersScheduler.test.ts
- test/components/world/BrushToolbar.test.tsx
- test/components/world/SceneAutotileSelection.test.tsx
- test/components/world/SceneInspectorTilemapControls.test.tsx
- test/components/world/SceneTileLayers.test.tsx
- test/components/world/SceneTilePalette.test.tsx
- test/components/world/ToolPicker.test.tsx
- test/components/world/entities/scenes/SceneResizeHandles.test.tsx
- test/components/world/entities/scenes/SceneViewResizeHandles.test.ts
- test/components/world/helpers/sceneSelectionPreview.test.ts
- test/resources/compression.test.ts
- test/shared/lib/compiler/buildAssetUsage.test.ts
- test/shared/lib/compiler/buildUsageItems.test.ts
- test/shared/lib/tiles/sceneTilemapData.test.ts
- test/store/features/entities/reducers/projectLifecycleReducers.test.ts
- test/store/features/entities/reducers/scenesReducers.test.ts
- test/store/features/entities/reducers/tilesetsReducers.test.ts

</details>



Scene Management in GB Studio handles the creation, configuration, and manipulation of game scenes (levels, rooms, or screens) that make up a game world. This documentation covers the underlying data structures, Redux reducers, tilemap data encoding, tile layers rendering, autotiles, and inspector panes.

For information about the World Editor interface which is used to manipulate scenes, see [World Editor](#3.1). For details on Actors and Triggers that populate scenes, see [Actor & Trigger System](#3.3).

Sources: [src/components/world/entities/scenes/SceneView.tsx:1-54](), [src/store/features/entities/reducers/scenesReducers.ts:1-157]()

## Scene Data Structure

Scenes in GB Studio are the fundamental building blocks that define playable areas in a game. Each scene has a specific structure with properties that determine its background image, dimensions, types, tilemaps, and child entities.

```mermaid
classDiagram
    class "SceneNormalized" {
        id: string
        name: string
        symbol: string
        type: string
        x: number
        y: number
        width: number
        height: number
        backgroundId: string
        tilesetId: string
        colorModeOverride: string
        paletteIds: string[]
        spritePaletteIds: string[]
        collisions: number[]
        actors: string[]
        triggers: string[]
        script: string[]
        playerHit1Script: string[]
        playerHit2Script: string[]
        playerHit3Script: string[]
        autoFadeSpeed: number
        tilemap?: SceneTilemapData
    }
    
    class "SceneTilemapData" {
        tilesets: TilesetSnapshot[]
        tileColors: number[]
        layers: SceneTilemapLayer[]
        autotiles?: AutotileDefinition[]
    }

    class "SceneTilemapLayer" {
        id: string
        name: string
        visible: boolean
        tiles: number[]
        autotiles?: number[]
    }
    
    "SceneNormalized" --> "SceneTilemapData" : optional
    "SceneTilemapData" --> "SceneTilemapLayer" : contains layers
```

Sources: [src/shared/lib/entities/entitiesTypes.ts:327](), [src/shared/lib/resources/types.ts:182-209]()

### Core Properties

A scene includes the following essential properties:

| Property | Type | Description |
|----------|------|-------------|
| `id` | string | Unique identifier for the scene |
| `name` | string | Human-readable name for the scene |
| `symbol` | string | Compiler symbol (e.g., `scene_1`) |
| `type` | string | Scene type determining behavior (e.g., `TOPDOWN`, `PLATFORM`) |
| `x`, `y` | number | World viewport coordinate position |
| `width`, `height` | number | Dimensions in tiles (minimum 20×18) |
| `backgroundId` | string | Reference to the background asset |
| `tilemap` | SceneTilemapData | Optional advanced multi-layer tilemap container |
| `collisions` | number[] | Flat array of collision flags per tile |

Sources: [src/store/features/entities/reducers/scenesReducers.ts:100-157](), [src/shared/lib/resources/types.ts:182-209]()

## Scene Reducers & State Management

Scene modifications are handled through Redux case reducers defined in `src/store/features/entities/reducers/scenesReducers.ts`. Actions such as `addScene`, `editScene`, `setTilemapLayersEnabled`, `addTilemapLayer`, `editTilemapLayer`, and `resizeTilemapLayers` update the normalized entities state.

```mermaid
flowchart TD
    A["Dispatch Action\n(e.g., addScene, resizeTilemapLayers)"] --> B["scenesReducers.ts"]
    B --> C{"Action Type"}
    C -->|"addScene"| D["Create SceneNormalized\nGenerate Symbol & Default Layers"]
    C -->|"editScene"| E["Update Background, Collisions, Dimensions"]
    C -->|"setTilemapLayersEnabled"| F["Toggle tilemap property & initialize layer 1"]
    C -->|"resizeTilemapLayers"| G["Resize grid arrays for layers and tileColors"]
    D --> H["Update EntitiesState.scenes"]
    E --> H
    F --> H
    G --> H
```

When a tilemap scene is initialized via `setTilemapLayersEnabled`, a default layer (`Layer 1`) is created with an array filled with zero-initialized tile references matching `width * height` [test/store/features/entities/reducers/scenesReducers.test.ts:74-94](), [src/store/features/entities/reducers/scenesReducers.ts:141-154]().

Sources: [src/store/features/entities/reducers/scenesReducers.ts:100-225](), [test/store/features/entities/reducers/scenesReducers.test.ts:57-132]()

## Tilemap Data & Reference Encoding

Advanced tilemap scenes use composite tilesets and multi-layer tile references. Instead of storing direct raw tile indexes, GB Studio encodes references to support multiple source tilesets within a single scene.

### Reference Encoding and Decoding

Functions in `src/shared/lib/tiles/sceneTilemapData.ts` encode and decode tile references:
- **`encodeSceneTileRef(tilesetOffset, tileIndex)`**: Combines the tileset offset index with the relative tile index into a packed integer (reserving `0` as the empty tile) [src/shared/lib/tiles/sceneTilemapData.ts:163-166](), [test/shared/lib/tiles/sceneTilemapData.test.ts:54-61]().
- **`decodeSceneTileRef(value, tilesetLookup)`**: Resolves a packed integer back to its source `tilesetId`, `tilesetIndex`, and relative `tileIndex` [src/shared/lib/tiles/sceneTilemapData.ts:80-92](), [test/shared/lib/tiles/sceneTilemapData.test.ts:25-52]().

```mermaid
flowchart LR
    A["Packed Tile Ref (number)"] --> B["decodeSceneTileRef()"]
    B --> C["Lookup SceneTilesetLookup"]
    C --> D["DecodedSceneTileRef\n- tilesetId\n- tileIndex\n- tilesetOffset\n- absoluteIndex"]
    
    E["Tileset Offset & Relative Index"] --> F["encodeSceneTileRef()"]
    F --> A
```

Sources: [src/shared/lib/tiles/sceneTilemapData.ts:71-92](), [test/shared/lib/tiles/sceneTilemapData.test.ts:25-61]()

## Tile Layers Rendering & Web Workers

Scene tile layers are rendered using `SceneTileLayers` and `TilemapLayersCanvas`, which offload heavy image generation to a web worker pool (`TilemapLayersCanvas.worker.ts`) to maintain 60 FPS editor UI responsiveness.

```mermaid
flowchart TD
    subgraph "Renderer UI"
        A["SceneTileLayers"] --> B["TilemapLayersCanvas"]
    end
    
    subgraph "Web Worker Pipeline"
        B -->|Post Message: tiles, pal, tilesets| C["TilemapLayersCanvas.worker.ts"]
        C --> D["Generate ImageBitmap"]
        D -->|Transfer ImageBitmap| B
        B --> E["CanvasRenderingContext2D.drawImage()"]
    end
```

`TilemapLayersCanvas` serializes the active layer data, tile colors, palette definitions, and color correction settings, posting them to the worker and rendering the returned `ImageBitmap` via an offscreen or standard canvas context [test/components/rendering/TilemapLayersCanvas.test.tsx:109-178]().

Sources: [src/components/world/entities/scenes/SceneTileLayers.tsx:46-221](), [src/components/rendering/TilemapLayersCanvas.tsx:1-120](), [test/components/rendering/TilemapLayersCanvas.test.tsx:109-178]()

## Autotiles System

GB Studio supports autotiling for 2x2 grid blocks and 9-slice borders. Autotile definitions reference a start tile in a tileset and automatically resolve neighboring connectivity masks to render the correct tile variant.

- **`AUTOTILE_VARIANT_MASKS`**: Defines the 16 possible 2x2 corner configuration masks (North-West, North-East, South-East, South-West) [src/shared/lib/tiles/sceneTilemapData.ts:94-99]().
- **`resolveSceneAutotiles`**: Scans layer autotile references, checks adjacent grid cells for matching autotile definition IDs, and computes the correct variant tile index [src/shared/lib/tiles/sceneTilemapData.ts:185-249]().

```mermaid
flowchart TD
    A["Layer Autotile References"] --> B["resolveSceneAutotiles()"]
    B --> C["Build Tileset Lookup"]
    C --> D["Check Neighbor Cells (N, E, S, W)"]
    D --> E["Match AUTOTILE_MASK_TO_VARIANT"]
    E --> F["Compute Resolved Tile Index"]
    F --> G["Render Layer Grid"]
```

Sources: [src/shared/lib/tiles/sceneTilemapData.ts:94-183](), [src/components/world/inspector/scenes/tilemap/SceneAutotileSelection.tsx:66-191]()

## Scene Inspector Panes & Controls

When a scene is selected in the World Editor, the inspector sidebar (`SceneInspector.tsx`) renders dedicated configuration tabs and sub-panes:

- **`SceneTilemapSizeControls`**: Manages width and height tilemap dimension bounds (validating against `MAX_SCENE_TILE_COUNT`) and dispatches `resizeTilemapLayers` [src/components/world/inspector/scenes/SceneInspector.tsx:122-178]().
- **`SceneTilemapPalettePane`**: Provides tile selection, palette switching, drawing brush modes, collision setup, and autotile selection tools [src/components/world/inspector/scenes/tilemap/SceneTilemapPalettePane.tsx:127-216]().
- **`SceneTilemapLayersPane`**: Allows adding, reordering via drag-and-drop, renaming, and toggling visibility of individual tilemap layers [test/components/world/SceneTilePalette.test.tsx:113-166]().

```mermaid
flowchart TD
    subgraph "SceneInspector"
        A["Scene Selection"] --> B["SceneInspector.tsx"]
        B --> C1["SceneTilemapSizeControls\n(Width/Height & Resize)"]
        B --> C2["SceneTilemapPalettePane\n(Tileset & Brushes)"]
        B --> C3["SceneTilemapLayersPane\n(Layer Visibility & Order)"]
        B --> C4["SceneTilemapInfoPane\n(Metadata & Symbols)"]
    end
```

Sources: [src/components/world/inspector/scenes/SceneInspector.tsx:1-178](), [src/components/world/inspector/scenes/tilemap/SceneTilemapPalettePane.tsx:1-127](), [test/components/world/SceneTilePalette.test.tsx:113-166]()

---

# Page: Actor & Trigger System

# Actor & Trigger System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- src/components/forms/AddReferenceMenu.tsx
- src/components/forms/AnimationSpeedSelect.tsx
- src/components/forms/MovementSpeedSelect.tsx
- src/components/forms/ParallaxSpeedSelect.tsx
- src/components/ui/hooks/use-flatlist-reparent-dnd.ts
- src/components/ui/hooks/use-restore-scroll.ts
- src/components/ui/hooks/use-save-scroll.ts
- src/components/ui/icons/Icons.tsx
- src/components/ui/lists/EntityListItem.tsx
- src/components/ui/lists/EntityListItemDnD.tsx
- src/components/ui/lists/FlatList.tsx
- src/components/ui/lists/FlatListOuterDropTarget.tsx
- src/components/ui/lists/SortableList.tsx
- src/components/ui/lists/style.ts
- src/consts.ts
- src/lang/en.json
- src/lib/compiler/applyPrefabs.ts
- src/lib/compiler/compileData.ts
- src/lib/compiler/generateGBVMData.ts
- src/lib/compiler/precompile/determineUsedAssets.ts
- src/shared/lib/entities/entitiesHelpers.ts
- src/shared/lib/entities/entitiesTypes.ts
- src/shared/lib/resources/types.ts
- src/store/features/entities/entitiesState.ts
- src/store/features/entities/reducers/prefabsReducers.ts
- src/store/features/entities/reducers/spritesReducers.ts
- src/store/features/settings/settingsState.ts
- test/compiler/compileData.test.ts
- test/compiler/generateGBVMData.test.ts
- test/dummydata.ts
- test/helpers/entitiesHelpers.test.ts
- test/resources/types.test.ts
- test/store/features/entities/reducers/backgroundsReducers.test.ts
- test/store/features/entities/reducers/prefabsReducers.test.ts
- test/store/features/entities/reducers/spritesReducers.test.ts

</details>



The Actor & Trigger System provides the core interactive elements for Game Boy games created with GB Studio. Actors are visual game objects with sprites and behaviors, while triggers are invisible collision areas that execute scripts when entered or exited. This page documents the data structures, state management, compilation pipelines, and scene integration for actors, triggers, and their corresponding prefab templates. For scripting logic, see [Scripting System](#4) and [Event System](#4.2).

## Overview

Actors and triggers are defined within scenes and managed via Redux entity adapters and normalizer schemas. They operate under strict Game Boy hardware constraints, capping the active count per scene.

```mermaid
graph TD
    subgraph "Code Entity Space"
        SceneNormalized["SceneNormalized<br>src/shared/lib/entities/entitiesTypes.ts"] --> ActorsList["actors: string[]"]
        SceneNormalized --> TriggersList["triggers: string[]"]
        
        ActorsList --> ActorNorm["ActorNormalized<br>src/shared/lib/entities/entitiesTypes.ts"]
        TriggersList --> TriggerNorm["TriggerNormalized<br>src/shared/lib/entities/entitiesTypes.ts"]
        
        ActorNorm --> ActorSchema["actorSchema<br>src/shared/lib/entities/entitiesHelpers.ts"]
        TriggerNorm --> TriggerSchema["triggerSchema<br>src/shared/lib/entities/entitiesHelpers.ts"]
        
        ActorSchema --> ActorsAdapter["actorsAdapter<br>src/store/features/entities/adapters.ts"]
        TriggerSchema --> TriggersAdapter["triggersAdapter<br>src/store/features/entities/adapters.ts"]
    end
```

Sources:
- [src/shared/lib/entities/entitiesTypes.ts:92-107]()
- [src/shared/lib/entities/entitiesTypes.ts:129-132]()
- [src/shared/lib/entities/entitiesHelpers.ts:195-206]()
- [src/store/features/entities/entitiesState.ts:71-72]()

## Actor System

### Actor Data Structure

Actors are stored in normalized form within the Redux store (`EntitiesState`), where script lists are represented as arrays of script event IDs pointing to the global `scriptEvents` dictionary.

```mermaid
classDiagram
    class ActorNormalized {
        +string id
        +string name
        +string symbol
        +string prefabId
        +string spriteSheetId
        +string paletteId
        +string coordinateType
        +number x
        +number y
        +number frame
        +string direction
        +number moveSpeed
        +number animSpeed
        +boolean animate
        +boolean isPinned
        +boolean persistent
        +string collisionGroup
        +string[] collisionExtraFlags
        +object prefabScriptOverrides
        +string[] script
        +string[] startScript
        +string[] updateScript
        +string[] hit1Script
        +string[] hit2Script
        +string[] hit3Script
    }
```

Sources:
- [src/shared/lib/entities/entitiesTypes.ts:92-107]()
- [src/shared/lib/entities/entitiesTypes.ts:5-13]()

### Key Actor Properties & Script Hooks

| Property | Type | Description |
|----------|------|-------------|
| `id` | string | Unique entity identifier |
| `symbol` | string | C symbol name generated for compilation (e.g. `actor_0`) |
| `x`, `y` | number | Scene position in tiles or pixels |
| `spriteSheetId` | string | Reference to the assigned `Sprite` asset |
| `direction` | `ActorDirection` | Facing direction (`up`, `down`, `left`, `right`) |
| `moveSpeed`, `animSpeed` | number | Movement velocity and animation rate |
| `isPinned` | boolean | Fixes actor to screen coordinates across camera movement |
| `persistent` | boolean | Keeps actor loaded when outside the current view bounds |
| `script` | string[] | Executed when the player interacts with the actor (`SIDEBAR_ACTOR_SCRIPT`) |
| `startScript` | string[] | Executed when the actor initializes (`SIDEBAR_ON_INIT`) |
| `updateScript` | string[] | Executed every frame (`SIDEBAR_ON_UPDATE`) |
| `hit1Script` - `hit3Script` | string[] | Executed upon collision group hits (`SIDEBAR_ON_HIT`) |

Sources:
- [src/shared/lib/entities/entitiesTypes.ts:82-107]()
- [src/lang/en.json:74-88]()

## Trigger System

### Trigger Data Structure

Triggers represent bounding boxes within a scene that evaluate player overlap intersections.

```mermaid
classDiagram
    class TriggerNormalized {
        +string id
        +string name
        +string symbol
        +string prefabId
        +number x
        +number y
        +number width
        +number height
        +object prefabScriptOverrides
        +string[] script
        +string[] leaveScript
    }
```

Sources:
- [src/shared/lib/entities/entitiesTypes.ts:129-132]()

### Key Trigger Properties & Script Hooks

| Property | Type | Description |
|----------|------|-------------|
| `id` | string | Unique entity identifier |
| `symbol` | string | C symbol name (e.g. `trigger_0`) |
| `x`, `y`, `width`, `height` | number | Bounds of the trigger region in tiles |
| `script` | string[] | Executed upon player entering the trigger (`SIDEBAR_ON_ENTER`) |
| `leaveScript` | string[] | Executed upon player leaving the trigger (`SIDEBAR_ON_LEAVE`) |

Sources:
- [src/shared/lib/entities/entitiesTypes.ts:129-132]()
- [src/lang/en.json:82-84]()

## Prefab System & Overrides

Prefabs (`ActorPrefabNormalized` and `TriggerPrefabNormalized`) supply reusable entity schemas. When instantiated, instance-specific overrides allow selective script customization without altering the source prefab definition.

```mermaid
graph TD
    subgraph "Code Entity Space"
        ActorPrefab["ActorPrefabNormalized<br>src/shared/lib/entities/entitiesTypes.ts"] --> PrefabScript["script / startScript / etc."]
        ActorInst["ActorNormalized<br>src/shared/lib/entities/entitiesTypes.ts"] --> PrefabId["prefabId"]
        ActorInst --> Overrides["prefabScriptOverrides<br>Record<string, ScriptEventArgsOverride>"]
        PrefabId -.-> ActorPrefab
    end
```

Sources:
- [src/shared/lib/entities/entitiesTypes.ts:121-124]()
- [src/shared/lib/entities/entitiesTypes.ts:145-148]()
- [src/shared/lib/entities/entitiesTypes.ts:141-146]()

## Scene Integration & Redux State Management

Actors and triggers are stored inside the `entities` Redux feature slice using Entity Adapters defined in `src/store/features/entities/adapters.ts`. Scenes maintain ordered collections of entity IDs.

```mermaid
graph TD
    subgraph "Redux Store Architecture"
        EntitiesState["EntitiesState<br>src/shared/lib/entities/entitiesTypes.ts"] --> ActorsState["actors: EntityState<ActorNormalized>"]
        EntitiesState --> TriggersState["triggers: EntityState<TriggerNormalized>"]
        EntitiesState --> ActorPrefabsState["actorPrefabs: EntityState<ActorPrefabNormalized>"]
        EntitiesState --> TriggerPrefabsState["triggerPrefabs: EntityState<TriggerPrefabNormalized>"]
        
        ActorsState --> ActorsReducers["actorsReducers<br>src/store/features/entities/reducers/actorsReducers.ts"]
        TriggersState --> TriggersReducers["triggersReducers<br>src/store/features/entities/reducers/triggersReducers.ts"]
        ActorPrefabsState --> PrefabsReducers["prefabsReducers<br>src/store/features/entities/reducers/prefabsReducers.ts"]
    end
```

Sources:
- [src/store/features/entities/entitiesState.ts:70-95]()
- [src/shared/lib/entities/entitiesTypes.ts:212-237]()

### System Limitations

Hardware limits enforced during compilation and scene validation include:

| Constant Name | Value | Description |
|---------------|-------|-------------|
| `MAX_ACTORS` | 20 | Maximum actors per scene |
| `MAX_ACTORS_SMALL` | 10 | Maximum actors for resource-constrained configurations |
| `MAX_TRIGGERS` | 30 | Maximum triggers per scene |
| `MAX_ONSCREEN` | 10 | Maximum simultaneous rendered actors on screen |
| `MAX_PROJECTILES` | 5 | Maximum active projectiles |

Sources:
- [src/consts.ts:52-56]()

## Compilation Pipeline Integration

During compilation (`compileData.ts`), actors and triggers are transformed into C structures (`struct actor_t`, `struct trigger_t`) using code generators in `generateGBVMData.ts`. Prefabs are applied via `applyPrefabs.ts` prior to symbol generation.

```mermaid
graph TD
    subgraph "Compilation Pipeline"
        CompileData["compileData.ts"] --> ApplyPrefabs["applyPrefabs.ts"]
        ApplyPrefabs --> GenData["generateGBVMData.ts"]
        GenData --> CompileActors["compileSceneActors()<br>src/lib/compiler/generateGBVMData.ts"]
        GenData --> CompileTriggers["compileSceneTriggers()<br>src/lib/compiler/generateGBVMData.ts"]
    end
```

Sources:
- [src/lib/compiler/compileData.ts:7-135]()
- [src/lib/compiler/applyPrefabs.ts:1-20]()
- [src/lib/compiler/generateGBVMData.ts:32-116]()

Sources:
- [src/shared/lib/entities/entitiesTypes.ts]()
- [src/store/features/entities/entitiesState.ts]()
- [src/shared/lib/entities/entitiesHelpers.ts]()
- [src/consts.ts]()
- [src/lib/compiler/generateGBVMData.ts]()

---

# Page: Sprite Editor

# Sprite Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/images/ImageNavigator.tsx
- src/components/music/navigator/SongNavigatorPane.tsx
- src/components/palettes/PaletteNavigator.tsx
- src/components/sounds/SoundNavigator.tsx
- src/components/sprites/MetaspriteEditor.tsx
- src/components/sprites/MetaspriteEditorToolsPanel.tsx
- src/components/sprites/MetaspriteGrid.tsx
- src/components/sprites/SpriteAnimationTimeline.tsx
- src/components/sprites/SpriteAnimationTimelineFrame.tsx
- src/components/sprites/SpriteTilePalette.tsx
- src/components/sprites/contextMenus/renderMetaspriteTileContextMenu.tsx
- src/components/sprites/navigator/SpriteAnimationNavigatorPane.tsx
- src/components/sprites/navigator/SpriteNavigatorPane.tsx
- src/components/ui/hooks/use-context-menu.tsx
- src/lib/sprites/readSpriteData.ts
- src/lib/tiles/readFileToTiles.ts
- src/renderer/lib/sprites/detect.ts
- src/shared/lib/sprites/spriteData.ts
- src/shared/lib/tiles/indexedImage.ts
- src/shared/lib/tiles/tileData.ts
- src/shared/types.ts
- src/store/features/editor/hooks/useNavigatorSearch.ts
- test/compiler/_files/assets/sprites/box_16px.png
- test/compiler/_files/assets/sprites/box_16px_mirror.png
- test/compiler/_files/assets/sprites/box_8px.png
- test/compiler/_files/assets/sprites/box_8x16px.png
- test/compiler/_files/assets/sprites/sprite_occlude.png
- test/compiler/sprites/compileSprites.test.ts
- test/components/music/navigator/SongNavigatorPane.test.tsx

</details>



The Sprite Editor is a core component of GB Studio that enables users to create, edit, and animate sprites for Game Boy games. This document covers the sprite editor's interface, functionality, tile palette handling, animation timelines, and how sprite data is structured and processed within the application.

## Overview

The Sprite Editor provides a visual interface for creating and editing sprites, which are graphical assets used for characters, objects, and visual effects in GB Studio games. It supports both monochrome and color modes, allowing developers to create sprites compatible with the original Game Boy (DMG) or Game Boy Color (GBC) hardware.

```mermaid
graph TB
    subgraph "SpriteEditorSystem"
        SpriteEditor["SpriteEditor"]
        MetaspriteEditor["MetaspriteEditor.tsx"]
        SpriteTilePalette["SpriteTilePalette.tsx"]
        SpriteAnimationTimeline["SpriteAnimationTimeline.tsx"]
        MetaspriteGrid["MetaspriteGrid.tsx"]
    end
    
    subgraph "DataModel"
        SpriteSheet["SpriteSheetNormalized"]
        SpriteState["SpriteState"]
        SpriteAnimation["SpriteAnimation"]
        Metasprite["Metasprite"]
        MetaspriteTile["MetaspriteTile"]
    end
    
    subgraph "StateManagement"
        ReduxStore["Redux Store"]
        EntitiesActions["entitiesActions"]
        EditorActions["editorActions"]
    end
    
    subgraph "Compilation"
        compileSprites["compileSprites.ts"]
        tileData["tileData.ts"]
    end
    
    SpriteEditor --> ReduxStore
    MetaspriteEditor --> ReduxStore
    SpriteTilePalette --> ReduxStore
    SpriteAnimationTimeline --> ReduxStore
    
    ReduxStore --> SpriteSheet
    ReduxStore --> SpriteState
    ReduxStore --> SpriteAnimation
    ReduxStore --> Metasprite
    ReduxStore --> MetaspriteTile
    
    SpriteSheet --> compileSprites
    Metasprite --> compileSprites
    MetaspriteTile --> compileSprites
    compileSprites --> tileData
    
    EntitiesActions --> ReduxStore
    EditorActions --> ReduxStore
```

Sources: [src/components/sprites/MetaspriteEditor.tsx](), [src/components/sprites/SpriteTilePalette.tsx](), [src/components/sprites/SpriteAnimationTimeline.tsx](), [src/components/sprites/MetaspriteGrid.tsx](), [src/store/features/entities/entitiesActions.ts]()

## Sprite Data Model

Sprites in GB Studio are organized in a hierarchical structure that enables efficient animation and management across sprite sheets, states, animations, metasprites, and individual tiles:

```mermaid
classDiagram
    class SpriteSheetNormalized {
        id: string
        name: string
        filename: string
        canvasWidth: number
        canvasHeight: number
        boundsX: number
        boundsY: number
        boundsWidth: number
        boundsHeight: number
        states: string[]
        animSpeed: number
        numTiles: number
    }
    
    class SpriteState {
        id: string
        name: string
        animationType: string
        flipLeft: boolean
    }
    
    class SpriteAnimation {
        id: string
        frames: string[]
    }
    
    class Metasprite {
        id: string
        tiles: string[]
    }
    
    class MetaspriteTile {
        id: string
        x: number
        y: number
        tileId: number
        objPalette: string
        paletteIndex: number
        flipX: boolean
        flipY: boolean
        priority: boolean
    }
    
    SpriteSheetNormalized "1" --> "*" SpriteState : contains
    SpriteState "1" --> "1" SpriteAnimation : references
    SpriteAnimation "1" --> "*" Metasprite : contains frames
    Metasprite "1" --> "*" MetaspriteTile : contains tiles
```

Sources: [src/store/features/entities/entitiesState.ts:38-164](), [src/lib/compiler/compileSprites.ts:23-49]()

### Key Entity Components:

1. **Sprite Sheet (`SpriteSheetNormalized`)**: A collection of related sprites, typically parsed from a single PNG file.
2. **Sprite State (`SpriteState`)**: Represents a logical animation state (e.g., "Idle", "Walking") with specific animation properties.
3. **Sprite Animation (`SpriteAnimation`)**: Defines the sequence of frame IDs (`frames`) to play for a state.
4. **Metasprite (`Metasprite`)**: A complete frame of animation composed of multiple tile references (`tiles`).
5. **Metasprite Tile (`MetaspriteTile`)**: Individual 8x8 or 8x16 pixel slices that make up a metasprite, with properties for canvas offsets (`x`, `y`), palette indexing (`paletteIndex`), flipping (`flipX`, `flipY`), and draw priority (`priority`).

Sources: [src/store/features/entities/entitiesState.ts:136-169]()

## User Interface & Workspace Components

The Metasprite Editor interface is built using modular React components and styled components that handle canvas rendering, zooming, grids, and selection states via Redux hooks (`useAppDispatch`, `useAppSelector`).

```mermaid
graph TB
    subgraph "UIComponentTree"
        MetaspriteEditor["MetaspriteEditor.tsx"]
        MetaspriteGrid["MetaspriteGrid.tsx"]
        SpriteTilePalette["SpriteTilePalette.tsx"]
        SpriteAnimationTimeline["SpriteAnimationTimeline.tsx"]
        SpriteAnimationTimelineFrame["SpriteAnimationTimelineFrame.tsx"]
    end
    
    subgraph "RenderingHelpers"
        MetaspriteCanvas["MetaspriteCanvas"]
        SpriteSliceCanvas["SpriteSliceCanvas"]
        generateGridBackground["generateGridBackground"]
    end
    
    MetaspriteEditor --> MetaspriteGrid
    MetaspriteEditor --> MetaspriteCanvas
    MetaspriteEditor --> SpriteTilePalette
    MetaspriteEditor --> SpriteAnimationTimeline
    
    SpriteTilePalette --> SpriteSliceCanvas
    SpriteTilePalette --> generateGridBackground
    
    SpriteAnimationTimeline --> SpriteAnimationTimelineFrame
    SpriteAnimationTimelineFrame --> MetaspriteCanvas
```

Sources: [src/components/sprites/MetaspriteEditor.tsx:1-40](), [src/components/sprites/SpriteTilePalette.tsx:1-13](), [src/components/sprites/SpriteAnimationTimeline.tsx:1-18](), [src/components/sprites/MetaspriteGrid.tsx:1-33]()

### Metasprite Grid & Canvas (`MetaspriteGrid.tsx`)

The `MetaspriteGrid` component manages zoom scaling, origin alignment, and dynamic grid background generation based on zoom levels [src/components/sprites/MetaspriteGrid.tsx:35-130](). 

- **Grid Background Generation**: `generateGridBackground` creates CSS gradients for pixel-level grid lines when zoom is high enough, separating individual 8x8 pixel blocks from sub-pixel boundaries [src/components/sprites/MetaspriteGrid.tsx:16-33]().
- **Origin & Center Alignment**: Calculates offset positions dynamically based on canvas width and height ratios (`width % 16 !== 0`) to keep the sprite centered on the Game Boy coordinate space [src/components/sprites/MetaspriteGrid.tsx:47-54]().

Sources: [src/components/sprites/MetaspriteGrid.tsx:1-132]()

## Tile Palette & Sprite Tile Detection

The `SpriteTilePalette` component allows developers to select graphic slices from the underlying source PNG sheet to stamp onto metasprites [src/components/sprites/SpriteTilePalette.tsx:50-220]().

```mermaid
sequenceDiagram
    participant User
    participant SpriteTilePalette as SpriteTilePalette.tsx
    participant ReduxStore as Redux Store
    participant EntitiesActions as entitiesActions

    User->>SpriteTilePalette: MouseDown / Drag Selection
    SpriteTilePalette->>SpriteTilePalette: snapX() and snapY() calculation
    SpriteTilePalette->>ReduxStore: dispatch(editorActions.setSpriteTileSelection(tiles))
    
    alt Replace Mode Active
        User->>SpriteTilePalette: Click tile to replace
        SpriteTilePalette->>EntitiesActions: editMetaspriteTile({ spriteSheetId, metaspriteTileId, changes })
        EntitiesActions->>ReduxStore: Update tile slice reference
        SpriteTilePalette->>ReduxStore: dispatch(editorActions.setReplaceSpriteTileMode(undefined))
    end
```

Sources: [src/components/sprites/SpriteTilePalette.tsx:50-151]()

### Precision Mode & Snapping
- **Snapping**: `snapX` and `snapY` restrict coordinates to 8-pixel boundaries (or 16-pixel heights in `8x16` sprite mode), unless `precisionMode` is enabled, which allows sub-tile offsets (`offsetX - 4` / `offsetY - 8`) [src/components/sprites/SpriteTilePalette.tsx:83-101]().
- **Tile Replacement**: When `replaceSpriteTileMode` is active, clicking a tile in the palette dispatches `entitiesActions.editMetaspriteTile` to update the slice coordinates (`sliceX`, `sliceY`) of an existing metasprite tile without changing its placement structure [src/components/sprites/SpriteTilePalette.tsx:103-118]().

Sources: [src/components/sprites/SpriteTilePalette.tsx:83-118]()

## Animation Timeline & Frame Management

The `SpriteAnimationTimeline` and `SpriteAnimationTimelineFrame` components handle frame sequences, reordering, batch operations, and cloning [src/components/sprites/SpriteAnimationTimeline.tsx:40-221](), [src/components/sprites/SpriteAnimationTimelineFrame.tsx:75-128]().

```mermaid
flowchart TD
    Timeline["SpriteAnimationTimeline.tsx"] --> |"SortableList"| Frame["SpriteAnimationTimelineFrame.tsx"]
    
    Frame --> |"MetaspriteCanvas"| CanvasPreview["Render Metasprite Frame"]
    Frame --> |"useContextMenu"| ContextMenu["renderSpriteFrameContextMenu"]
    
    Timeline --> |"Add Frame"| AddAction["entitiesActions.addMetasprite"]
    Timeline --> |"Clone Frame (Alt key)"| CloneAction["entitiesActions.cloneMetasprites"]
    Timeline --> |"Delete Frame"| DeleteAction["entitiesActions.removeMetasprites"]
    Timeline --> |"Move/Reorder"| MoveAction["entitiesActions.moveSpriteAnimationFrames"]
```

Sources: [src/components/sprites/SpriteAnimationTimeline.tsx:89-150](), [src/components/sprites/SpriteAnimationTimelineFrame.tsx:75-128]()

### Key Timeline Operations:
- **Alt-Key Cloning**: Holding the `Alt` key switches the add-frame action into a clone action (`entitiesActions.cloneMetasprites`), duplicating the selected or multi-selected frames directly into the timeline sequence [src/components/sprites/SpriteAnimationTimeline.tsx:99-116](), [src/components/sprites/SpriteAnimationTimeline.tsx:152-162]().
- **Multi-Selection & Range Selection**: Shift-clicking frames triggers `onSetFrameRange` to batch select contiguous ranges [src/components/sprites/SpriteAnimationTimeline.tsx:68-83](). Ctrl/Cmd-clicking toggles individual frames in multi-selection [src/components/sprites/SpriteAnimationTimeline.tsx:56-66]().
- **Drag-and-Drop Reordering**: Uses `SortableList` to support reordering frame indexes via `entitiesActions.moveSpriteAnimationFrames` [src/components/sprites/SpriteAnimationTimeline.tsx:128-150](), [src/components/sprites/SpriteAnimationTimeline.tsx:175-195]().

Sources: [src/components/sprites/SpriteAnimationTimeline.tsx:56-150]()

## Metasprite Tile Context Menu & Transformations

Right-clicking metasprite tiles opens a context menu generated by `renderMetaspriteTileContextMenu.tsx`, allowing quick manipulation of individual or grouped tiles [src/components/sprites/contextMenus/renderMetaspriteTileContextMenu.tsx:36-151]().

```mermaid
graph LR
    subgraph "MetaspriteTileContextMenu"
        PaletteSwitch["Switch Palette Index"]
        LayerOrdering["Bring to Front / Send to Back"]
        Flipping["Flip Horizontal / Vertical"]
        Deletion["Delete Tile(s)"]
    end
    
    PaletteSwitch --> |"dispatch"| EditTiles["entitiesActions.editMetaspriteTiles"]
    LayerOrdering --> |"dispatch"| FrontBack["sendMetaspriteTilesToFront / Back"]
    Flipping --> |"dispatch"| FlipTiles["flipX / flipYMetaspriteTiles"]
    Deletion --> |"dispatch"| RemoveTiles["entitiesActions.removeMetaspriteTiles"]
```

Sources: [src/components/sprites/contextMenus/renderMetaspriteTileContextMenu.tsx:36-151]()

### Tile Operations:
- **Palette Assignment**: Assigns active object palettes (`MonoOBJPalette`, custom palettes) via `entitiesActions.editMetaspriteTiles` [src/components/sprites/contextMenus/renderMetaspriteTileContextMenu.tsx:57-65]().
- **Z-Index Layering**: Moves tiles forward or backward within the metasprite array using `entitiesActions.sendMetaspriteTilesToFront` and `entitiesActions.sendMetaspriteTilesToBack` [src/components/sprites/contextMenus/renderMetaspriteTileContextMenu.tsx:78-99]().
- **Flipping**: Toggles horizontal (`flipX`) or vertical (`flipY`) attributes on selected tile items [src/components/sprites/contextMenus/renderMetaspriteTileContextMenu.tsx:107-132]().

Sources: [src/components/sprites/contextMenus/renderMetaspriteTileContextMenu.tsx:36-151]()

## Sprite Compilation and Tile Detection

When building a project, sprite sheets undergo optimization and tile hashing via helper utilities in `tileData.ts` and compilation routines [src/shared/lib/tiles/tileData.ts:1-64]()

- **Tile Hashing & Lookup**: `toTileLookup` hashes raw `Uint8Array` tile buffers to eliminate duplicate tiles across sprite sheets, reducing overall VRAM usage [src/shared/lib/tiles/tileData.ts:18-29]().
- **Tilemap Mapping**: `tilesAndLookupToTilemap` constructs tile index arrays mapped against unique tile lookup hashes during ROM export [src/shared/lib/tiles/tileData.ts:42-59]().

Sources: [src/shared/lib/tiles/tileData.ts:18-64]()

Sources: [src/components/sprites/MetaspriteEditor.tsx](), [src/components/sprites/SpriteTilePalette.tsx](), [src/components/sprites/SpriteAnimationTimeline.tsx](), [src/components/sprites/SpriteAnimationTimelineFrame.tsx](), [src/components/sprites/MetaspriteGrid.tsx](), [src/components/sprites/contextMenus/renderMetaspriteTileContextMenu.tsx](), [src/shared/lib/tiles/tileData.ts]()

---

# Page: Navigators & Inspectors

# Navigators & Inspectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/images/ImageNavigator.tsx
- src/components/music/navigator/SongNavigatorPane.tsx
- src/components/palettes/PaletteNavigator.tsx
- src/components/sounds/SoundNavigator.tsx
- src/components/sprites/navigator/SpriteAnimationNavigatorPane.tsx
- src/components/sprites/navigator/SpriteNavigatorPane.tsx
- src/components/world/inspector/constants/ConstantInspector.tsx
- src/components/world/inspector/scripts/ScriptUsesList.tsx
- src/components/world/inspector/variables/VariableInspector.tsx
- src/components/world/navigator/ConstantNavigatorPane.tsx
- src/components/world/navigator/CustomEventNavigatorPane.tsx
- src/components/world/navigator/PrefabNavigatorPane.tsx
- src/components/world/navigator/SceneNavigatorPane.tsx
- src/components/world/navigator/VariableNavigatorPane.tsx
- src/renderer/lib/workers/ScriptUses.worker.ts
- src/renderer/lib/workers/constantUses.ts
- src/renderer/lib/workers/createWorkerClient.ts
- src/renderer/lib/workers/scriptUses.ts
- src/store/features/clipboard/clipboardActions.ts
- src/store/features/clipboard/clipboardHelpers.ts
- src/store/features/clipboard/clipboardTypes.ts
- src/store/features/editor/hooks/useNavigatorSearch.ts
- src/store/features/entities/reducers/constantsReducers.ts
- src/store/features/entities/reducers/variablesReducers.ts
- test/components/music/navigator/SongNavigatorPane.test.tsx
- test/components/ui/hooks/use-cached-scroll.test.tsx
- test/store/features/clipboard/clipboardActions.test.ts
- test/store/features/entities/reducers/constantsReducers.test.ts
- test/store/features/entities/reducers/variablesReducers.test.ts

</details>



This section documents the navigator panes and inspector routing architecture in GB Studio. The navigator and inspector subsystems provide the hierarchical sidebar interface that lets developers manage world entities (scenes, actors, triggers, prefabs), custom events, global resources (constants, variables), and project assets (sprites, sounds, music, palettes, backgrounds). These components synchronize directly with the Redux store (`src/store/`) and leverage virtualized lists and workers to maintain performance.

---

## 1. Navigator Panes Architecture

GB Studio organizes sidebar navigation into specialized panes rendered inside sidebar containers. Navigators are divided into entity-based navigators (scenes, actors, triggers, prefabs, custom events, variables, constants) and asset-based navigators (sprites, sounds, music, palettes, images).

Each navigator uses a unified list abstraction built around `FlatList` and `EntityListItem` or `EntityListItemDnD` components to render collapsible folder trees and individual items.

### Variable and Constant Navigators
* **`VariableNavigatorPane`**: Located at `src/components/world/navigator/VariableNavigatorPane.tsx`, this component reads global variables via `selectGlobalVariablesAll` [src/components/world/navigator/VariableNavigatorPane.tsx:34](). It integrates with virtual file system helpers to support folder nesting, drag-and-drop reparenting via `useFlatListReparentDnD` [src/components/world/navigator/VariableNavigatorPane.tsx:19](), and keyboard-driven renaming.
* **`ConstantNavigatorPane`**: Located at `src/components/world/navigator/ConstantNavigatorPane.tsx`, this component manages user-defined constants and engine constants (`engine::*`) [src/components/world/navigator/ConstantNavigatorPane.tsx:40](). It provides context menus for renaming and deletion via `entitiesActions` [src/components/world/navigator/ConstantNavigatorPane.tsx:178]().

### Asset Navigators
Asset navigators (`SoundNavigator`, `SpriteNavigatorPane`, etc.) load asset collections using entity selectors and construct virtual file system nodes via `buildAssetNavigatorItems` [src/components/sounds/SoundNavigator.tsx:52](). They support inline search toggles, rename handlers through project actions (e.g., `projectActions.renameSoundAsset` [src/components/sounds/SoundNavigator.tsx:78]()), and context-sensitive deletion.

```mermaid
graph TD
    A["RootState"] --> B["variableSelectors / constantSelectors"]
    B --> C["VariableNavigatorPane.tsx"]
    B --> D["ConstantNavigatorPane.tsx"]
    C --> E["FlatList"]
    D --> E
    E --> F["EntityListItemDnD"]
    F --> G["entitiesActions.renameVariable"]
    F --> H["entitiesActions.renameConstant"]

    subgraph "Sources"
        style A fill:none,stroke:none
        C1["src/components/world/navigator/VariableNavigatorPane.tsx:30-235"]
        C2["src/components/world/navigator/ConstantNavigatorPane.tsx:42-344"]
    end
```
*Sources: [src/components/world/navigator/VariableNavigatorPane.tsx:30-234](), [src/components/world/navigator/ConstantNavigatorPane.tsx:42-343]()*, [src/components/sounds/SoundNavigator.tsx:32-194](), [src/components/sprites/navigator/SpriteNavigatorPane.tsx:44-270]()

---

## 2. Search Hooks & Filtering

Navigator search functionality is controlled by the custom hook `useNavigatorSearch` [src/store/features/editor/hooks/useNavigatorSearch.ts](). This hook maintains search state (whether search is enabled and the active search term string) scoped by navigator type (e.g., `"variables"`, `"constants"`, `"sounds"`, `"sprites"`).

When a search term is active, navigators switch from rendering a hierarchical tree structure via `buildEntityNavigatorItems` or `buildAssetNavigatorItems` to a filtered flat list matching the uppercase query string against entity names or display labels [src/components/world/navigator/VariableNavigatorPane.tsx:53]().

```mermaid
graph TD
    A["User Input"] --> B["useNavigatorSearch.ts"]
    B --> C["searchTerm State"]
    C --> D["VariableNavigatorPane.tsx"]
    C --> E["ConstantNavigatorPane.tsx"]
    D --> F["buildEntityNavigatorItems / FlatList Filter"]
    E --> F

    subgraph "Sources"
        style A fill:none,stroke:none
        S1["src/store/features/editor/hooks/useNavigatorSearch.ts"]
        S2["src/components/world/navigator/VariableNavigatorPane.tsx:47-90"]
    end
```
*Sources: [src/store/features/editor/hooks/useNavigatorSearch.ts](), [src/components/world/navigator/VariableNavigatorPane.tsx:47-90]()*, [src/components/sounds/SoundNavigator.tsx:44-54]()

---

## 3. Inspector Routing & Selection State

When an item is selected in a navigator pane, the renderer dispatches an action (such as `editorActions.selectVariable` [src/components/world/navigator/VariableNavigatorPane.tsx:93]() or `editorActions.selectConstant` [src/components/world/navigator/ConstantNavigatorPane.tsx:161]()). This updates the global editor state (`state.editor.type` and `state.editor.entityId`).

The `WorldInspector` and root inspector routers inspect `state.editor.type` to determine which inspector component to mount in the right sidebar. For example:
* If `state.editor.type === "variable"`, the router mounts `VariableInspector` [src/components/world/inspector/variables/VariableInspector.tsx]().
* If `state.editor.type === "constant"`, the router mounts `ConstantInspector`.

`VariableInspector` extracts the variable by ID using `variableSelectors.selectById` [src/components/world/inspector/variables/VariableInspector.tsx:89](), loads variable usage references asynchronously via web workers (`findVariableUses` [src/components/world/inspector/variables/VariableInspector.tsx:44]()), and provides form inputs for renaming, type selection (`number` vs `array` with length clamping), and symbol generation.

```mermaid
graph TD
    A["Navigator Selection Action"] --> B["Redux Store: state.editor"]
    B --> C["WorldInspector Router"]
    C -->|"type === variable"| D["VariableInspector.tsx"]
    C -->|"type === constant"| E["ConstantInspector.tsx"]
    D --> F["variableSelectors.selectById"]
    D --> G["findVariableUses worker"]

    subgraph "Sources"
        style A fill:none,stroke:none
        I1["src/components/world/inspector/variables/VariableInspector.tsx:86-128"]
        I2["src/components/world/navigator/VariableNavigatorPane.tsx:92-95"]
    end
```
*Sources: [src/components/world/inspector/variables/VariableInspector.tsx:86-128](), [src/components/world/navigator/VariableNavigatorPane.tsx:92-95]()*, [src/components/world/inspector/constants/ConstantInspector.tsx]()

---

## 4. State Management & Data Flow

State modifications initiated from inspectors and navigators are handled by Redux case reducers located in `src/store/features/entities/reducers/`.

### Variable Reducers (`variablesReducers.ts`)
* **`addVariable`**: Generates a unique UUID and default symbol (`var_<name>` or `var_<index>`), clamping array lengths to a minimum of `1` [src/store/features/entities/reducers/variablesReducers.ts:30-68]().
* **`setVariableType`**: Switches a variable between number and array types, preserving its ID, name, and symbol while adjusting length properties [src/store/features/entities/reducers/variablesReducers.ts:70-99]().
* **`renameVariable`**: Updates the variable name and recalculates its code symbol if the preferred symbol changes [src/store/features/entities/reducers/variablesReducers.ts:117-146]().

### Constant Reducers (`constantsReducers.ts`)
* **`addConstant`**: Creates user constants with default values and `const_<name>` symbols [src/store/features/entities/reducers/constantsReducers.ts:30-48]().
* **`editConstant`**: Patches constant values and updates symbol bindings [src/store/features/entities/reducers/constantsReducers.ts:50-74]().

```mermaid
graph TD
    A["VariableInspector Input Events"] --> B["entitiesActions.renameVariable"]
    A --> C["entitiesActions.setVariableType"]
    B --> D["variablesReducers.ts"]
    C --> D
    D --> E["variablesAdapter (Entity Adapter)"]
    E --> F["Redux Store State"]

    subgraph "Sources"
        style A fill:none,stroke:none
        R1["src/store/features/entities/reducers/variablesReducers.ts:70-146"]
        R2["src/store/features/entities/reducers/constantsReducers.ts:50-93"]
    end
```
*Sources: [src/store/features/entities/reducers/variablesReducers.ts:70-146](), [src/store/features/entities/reducers/constantsReducers.ts:50-93]()*, [test/store/features/entities/reducers/variablesReducers.test.ts:79-117]()

---

# Page: Scripting System

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/forms/ValueSelect.tsx
- src/components/forms/VariableIndexInput.tsx
- src/components/forms/VariableIndexSelect.tsx
- src/components/script/fields/ScriptEventFormInput.tsx
- src/components/world/inspector/scripts/CustomEventInspector.tsx
- src/lib/compiler/scriptBuilder/scriptBuilder.ts
- src/lib/compiler/scriptBuilder/scriptBuilderBase.ts
- src/lib/compiler/scriptBuilder/types.ts
- src/lib/events/scriptCommands.js
- src/shared/lib/scriptValue/format.ts
- src/shared/lib/scriptValue/helpers.ts
- src/shared/lib/scriptValue/types.ts
- src/store/features/entities/reducers/customEventsReducers.ts
- test/compiler/scriptBuilder.test.ts
- test/components/forms/VariableIndexSelect.test.tsx
- test/scriptValue/helpers.test.ts
- test/store/features/entities/reducers/customEventsReducers.test.ts

</details>



The Scripting System powers game logic, interactions, and dialogues across GB Studio. It bridges visual editor components with a robust event definition format and compilation engine that emits Game Boy Virtual Machine (GBVM) assembly code. For details on how scripts are compiled into bytecode, see [Script Compilation](#6.2).

## Architecture Overview

The scripting architecture connects React-based UI components in the renderer process with Redux state management and compiler modules. User interactions dispatch actions to modify normalized script structures (`ScriptEventNormalized`), which are later walked and compiled.

```mermaid
graph TD
    subgraph "Renderer UI Space"
        SE["ScriptEditor"]
        ASEM["AddScriptEventMenu"]
        SEF["ScriptEventForm"]
    end
    
    subgraph "State & Data Space"
        RD["Redux Store"]
        EN["entitiesActions"]
        SEN["ScriptEventNormalized"]
    end
    
    subgraph "Compilation Space"
        SB["ScriptBuilder"]
        SBB["ScriptBuilderBase"]
        EV["generateGBVMData"]
    end
    
    SE --> SEF
    SEF --> EN
    ASEM --> EN
    EN --> RD
    RD --> SEN
    SEN --> SB
    SB --> SBB
    SBB --> EV
```

Sources:
- [src/components/script/ScriptEditor.tsx]()
- [src/lib/compiler/scriptBuilder/scriptBuilder.ts]()
- [src/lib/compiler/scriptBuilder/scriptBuilderBase.ts]()

---

## 4.1 Script Editor

The Script Editor interface provides a hierarchical, drag-and-drop enabled workspace for editing game event flows. It manages components such as `ScriptEditor`, `ScriptEventForm`, and `AddScriptEventMenu`, supporting auto-labels, field inputs, and custom event titles.

For deep technical details on the script editor UI, component structures, add-event menus, and field inputs, see [Script Editor](#4.1).

Sources:
- [src/components/script/ScriptEditor.tsx]()
- [src/components/script/ScriptEventForm.tsx]()

---

## 4.2 Event System

The Event System defines commands, parameters, and handler loading mechanics. Commands are enumerated in `scriptCommands.js` and paired with definitions inside `src/lib/events`. Trusted and untrusted handlers govern plugin script execution, while script-walking utilities traverse and evaluate event trees.

For details on event definitions, handler loading, and script-walking logic, see [Event System](#4.2).

Sources:
- [src/lib/events/scriptCommands.js]()
- [src/lib/compiler/scriptBuilder/scriptBuilder.ts]()

---

## 4.3 Variables & Values

Variables and Constants define the mutable state and static symbols available during gameplay. Complex logic is supported through Reverse Polish Notation (RPN) expressions, variable naming structures, reference scopes, and project data tables.

For information on variable scoping, RPN optimization helpers, and data tables, see [Variables & Values](#4.3).

Sources:
- [src/shared/lib/scriptValue/types.ts]()
- [src/shared/lib/scriptValue/helpers.ts]()

---

## 4.4 Text & Dialogue System

The Text & Dialogue System handles string lexing, font mapping, specialized control codes, dialogue and menu event handlers, and the dialogue review interface. Text strings are processed into bytecode chunks via lexing routines.

For details on font mappings, text codes, and dialogue rendering, see [Text & Dialogue System](#4.4).

Sources:
- [src/shared/lib/compiler/lexText.ts]()
- [src/lib/compiler/scriptBuilder/scriptBuilderBase.ts]()

---

# Page: Script Editor

# Script Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/forms/DataTableInput.tsx
- src/components/forms/VariableElementSelect.tsx
- src/components/script/events/ScriptEventFormField.tsx
- src/components/script/events/customEventArgs.ts
- src/components/script/events/scriptEventFormFields.tsx
- src/components/script/fields/ScriptEventFormMatharea.tsx
- src/components/script/fields/ScriptEventFormTextarea.tsx
- src/components/script/fields/VariableFieldInput.tsx
- src/components/script/fields/fieldHelpers.ts
- src/components/script/fields/useVariableFieldContext.ts
- src/components/script/hooks/useScriptEventTitle.tsx
- src/components/script/menus/AddScriptEventMenu.tsx
- src/components/ui/globalStyle.tsx
- src/components/ui/scripting/ScriptEvents.tsx
- src/components/ui/scripting/style.ts
- src/components/ui/theme/ThemeInterface.ts
- src/components/ui/theme/ThemeProvider.tsx
- src/components/ui/theme/darkTheme.ts
- src/components/ui/theme/darkThemeWin.ts
- src/components/ui/theme/lightTheme.ts
- src/components/ui/theme/lightThemeWin.ts
- src/components/ui/toolbar/style.ts
- src/renderer/lib/theme.ts
- src/renderer/lib/variables.tsx
- src/renderer/lib/workers/ConstantUses.worker.ts
- src/shared/lib/scriptDataTable/csv.ts
- src/shared/lib/scripts/autoLabel.ts
- test/autoLabel/autoLabel.test.ts
- test/components/forms/DataTableInput.test.tsx
- test/components/forms/VariableElementSelect.test.tsx
- test/components/script/events/ScriptEventForm.test.ts
- test/components/script/events/customEventArgs.test.ts
- test/components/script/fields/VariableFieldInput.test.tsx
- test/components/script/fields/fieldHelpers.test.ts
- test/components/script/hooks/useScriptEventTitle.test.ts
- test/renderer/lib/variables.test.js
- test/rpn/arrayVariables.test.ts
- test/scriptValue/types.test.ts
- test/shared/lib/scriptDataTable/csv.test.ts

</details>



This document details the Script Editor UI in GB Studio, covering the `ScriptEvents` presentation components, the `AddScriptEventMenu` system, specialized field inputs (such as `DataTableInput`), auto-label generation, and script event title resolution.

For details on how script handlers are structured, see [Event System](#4.2). For compilation details, see [Script Compilation](#6.2).

## System Overview & Architecture

The Script Editor system bridges the user interface components with the Redux store entities and schema definitions. The diagram below maps the natural language UI concepts to their concrete code entities in the codebase.

```mermaid
graph TD
    subgraph "Natural Language UI Space"
        UIHeader["Script Event Header"]
        UIBranch["Branch Header"]
        UIAddMenu["Add Event Menu"]
        UIFields["Field Inputs & Data Tables"]
        UILabel["Auto-Labels & Titles"]
    end

    subgraph "Code Entity Space"
        ScriptEventsComp["src/components/ui/scripting/ScriptEvents.tsx"]
        StyleComp["src/components/ui/scripting/style.ts"]
        AddMenuComp["src/components/script/menus/AddScriptEventMenu.tsx"]
        DataTableComp["src/components/forms/DataTableInput.tsx"]
        AutoLabelLib["src/shared/lib/scripts/autoLabel.ts"]
        TitleHook["src/components/script/hooks/useScriptEventTitle.tsx"]
        VarLib["src/renderer/lib/variables.tsx"]
    end

    UIHeader --> ScriptEventsComp
    UIBranch --> ScriptEventsComp
    UIHeader --> StyleComp
    UIAddMenu --> AddMenuComp
    UIFields --> DataTableComp
    UIFields --> VarLib
    UILabel --> AutoLabelLib
    UILabel --> TitleHook
```

Sources: [src/components/ui/scripting/ScriptEvents.tsx:1-120](), [src/components/script/menus/AddScriptEventMenu.tsx:1-120](), [src/shared/lib/scripts/autoLabel.ts:1-75](), [src/components/script/hooks/useScriptEventTitle.tsx:1-20]()

## ScriptEvents UI Components

The foundational visual primitives for scripting are defined in `src/components/ui/scripting/ScriptEvents.tsx` and styled via `src/components/ui/scripting/style.ts`. These components handle nesting levels, conditional styling, comments, breakpoints, and drag-and-drop handles.

- `ScriptEventHeader`: Renders the draggable header for an event, managing collapse/expand carets (`ArrowIcon`), multi-select checkboxes, breakpoint markers (`BreakpointIcon`), and context/menu actions [src/components/ui/scripting/ScriptEvents.tsx:39-183]().
- `ScriptEventBranchHeader`: Used for conditional branches (e.g., `if`, `else`, `switch`), providing nested headers with custom collapse states and branch fields [src/components/ui/scripting/ScriptEvents.tsx:185-223]().
- `ScriptEventPlaceholder`: Renders drop targets during drag-and-drop reordering operations [src/components/ui/scripting/ScriptEvents.tsx:29]().
- `ScriptEventFormWrapper`: Encapsulates form parameter panels beneath expanded event headers [src/components/ui/scripting/ScriptEvents.tsx:225-231]().

```mermaid
graph TD
    subgraph "ScriptEvents Component Hierarchy"
        SEH["ScriptEventHeader\n(src/components/ui/scripting/ScriptEvents.tsx)"]
        SEBH["ScriptEventBranchHeader\n(src/components/ui/scripting/ScriptEvents.tsx)"]
        SEFW["ScriptEventFormWrapper\n(src/components/ui/scripting/ScriptEvents.tsx)"]
        SEPH["ScriptEventPlaceholder\n(src/components/ui/scripting/ScriptEvents.tsx)"]
        
        Style["StyledScriptEventHeader\n(src/components/ui/scripting/style.ts)"]
        
        SEH --> Style
        SEBH --> Style
    end
```

Sources: [src/components/ui/scripting/ScriptEvents.tsx:1-231](), [src/components/ui/scripting/style.ts:12-255]()

## Add Event Menus & Instantiation

The `AddScriptEventMenu` component (`src/components/script/menus/AddScriptEventMenu.tsx`) provides a searchable, categorized dropdown interface for inserting new script events.

When a user selects an event from the menu, `instanciateScriptEvent` constructs a normalized script event object. It flattens nested field groups, applies preset configuration values, and resolves fallback identifiers (such as `LAST_SCENE`, `LAST_VARIABLE`, `LAST_ACTOR`) using current entity contexts.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Menu as "AddScriptEventMenu\n(AddScriptEventMenu.tsx)"
    participant Inst as "instanciateScriptEvent\n(AddScriptEventMenu.tsx)"
    participant Redux as "Redux Store\n(entitiesActions)"

    User->>Menu: "Search or select event type"
    Menu->>Inst: "Pass ScriptEventDef & InstanciateOptions"
    Inst->>Inst: "Flatten field schemas & resolve presets"
    Inst->>Inst: "Substitute default IDs (LAST_SCENE, etc.)"
    Inst-->>Menu: "Return Omit<ScriptEventNormalized, id>"
    Menu->>Redux: "Dispatch addScriptEvents action"
```

Sources: [src/components/script/menus/AddScriptEventMenu.tsx:58-205]()

## Field Inputs & Variables System

Script parameters are edited via specialized inputs. Complex structures like data tables use `DataTableInput` (`src/components/forms/DataTableInput.tsx`), which provides a scrollable, zoomable matrix supporting CSV variable insertion, cell selection, and row management.

Variable selection across fields is powered by `useVariableFieldContext` (`src/components/script/fields/useVariableFieldContext.ts`) and `namedVariablesByContext` (`src/renderer/lib/variables.tsx`), which aggregate local variables, temporary variables, custom event parameters, and global variables.

```mermaid
graph TD
    subgraph "Variable & Field Context System"
        Ctx["useVariableFieldContext\n(useVariableFieldContext.ts)"]
        NamedVars["namedVariablesByContext\n(renderer/lib/variables.tsx)"]
        CustomVars["namedCustomEventVariables\n(renderer/lib/variables.tsx)"]
        GlobalVars["namedGlobalVariables\n(renderer/lib/variables.tsx)"]
        TableInput["DataTableInput\n(DataTableInput.tsx)"]

        Ctx --> NamedVars
        NamedVars --> CustomVars
        NamedVars --> GlobalVars
        TableInput --> Ctx
    end
```

Sources: [src/components/script/fields/useVariableFieldContext.ts:11-43](), [src/renderer/lib/variables.tsx:46-62](), [src/components/forms/DataTableInput.tsx:41-122]()

## Auto-Labels and Event Titles

To display descriptive summaries on collapsed script event headers without opening their forms, GB Studio utilizes auto-label generators (`src/shared/lib/scripts/autoLabel.ts`) and title hooks (`src/components/script/hooks/useScriptEventTitle.tsx`).

`getAutoLabel` extracts command arguments, resolves field lookups, and translates properties (such as actor coordinates, directions, and animation speeds) into formatted display tokens.

```typescript
// Example usage of getAutoLabel during header rendering
const label = getAutoLabel(command, args, scriptEventDefs);
```

```mermaid
graph TD
    subgraph "Auto-Label & Title Pipeline"
        Header["ScriptEditorEvent Header"]
        TitleHook["useScriptEventTitle\n(useScriptEventTitle.tsx)"]
        AutoLabel["getAutoLabel\n(autoLabel.ts)"]
        ScriptVal["scriptValueToAutoLabel\n(autoLabel.ts)"]
        Defs["ScriptEventHandlers\n(handlerTypes.ts)"]

        Header --> TitleHook
        TitleHook --> AutoLabel
        AutoLabel --> ScriptVal
        AutoLabel --> Defs
    end
```

Sources: [src/shared/lib/scripts/autoLabel.ts:74-209](), [src/components/script/hooks/useScriptEventTitle.tsx:1-50]()

## Redux Integration & Performance

The Script Editor dispatches state changes directly to the Redux store using entity actions. To maintain high performance with large scripts containing hundreds of events, the editor implements lazy loading, visibility-based rendering via intersection observers, and throttled Redux dispatches for high-frequency input fields.

Sources: [src/components/script/ScriptEditor.tsx:16-106](), [src/components/script/ScriptEditorEvent.tsx:67-586]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jest.config.js
- src/components/forms/ArraySet.tsx
- src/lib/compiler/compileEntityEvents.ts
- src/lib/events/eventArraySet.js
- src/lib/events/eventArrayShuffle.js
- src/lib/events/eventIfValueInArray.js
- src/lib/events/eventLaunchProjectileSlot.js
- src/lib/events/scriptCommands.js
- src/lib/project/migration/legacy/migrateLegacyProjectVersions.ts
- src/lib/scriptEventsHandlers/handlerCommon.ts
- src/lib/scriptEventsHandlers/handlerTypes.ts
- src/lib/scriptEventsHandlers/trustedHandler.ts
- src/lib/scriptEventsHandlers/untrustedHandler.ts
- src/shared/lib/scripts/eventHelpers.ts
- src/shared/lib/scripts/walk.ts
- test/__mocks__/styleMock.js
- test/helpers/walk.test.ts
- test/main/preload.test.ts
- test/scriptEventHandlers/handler-compare.test.ts
- test/scriptEventHandlers/handlers.test.ts
- test/scriptEventHandlers/handlersCommon.test.ts
- test/setup.ts
- test/shared/lib/scripts/eventHelpers.test.ts

</details>



The Event System is the core mechanism that drives game logic and interactive behaviors in GB Studio games. It provides a structured way to define in-game actions, responses, and the flow of gameplay. This page documents the architecture, handler loading, trusted/untrusted execution, and script walking mechanisms in `src/lib/events` and `src/shared/lib/scripts` that power game logic.

Since this is a parent page, it provides a high-level overview. For detailed references, see the child pages:
- [Actor, Camera & Movement Events](#4.2.1)
- [Control Flow, Variable & Data Events](#4.2.2)

---

## Event Definition Format & Handlers

Events are defined as modular handler objects located in `src/lib/events/` (or provided by plugins). Each event handler module exports metadata, field schemas, an optional `autoLabel` generator, and a `compile` function.

```mermaid
classDiagram
    class "ScriptEventDef" {
        +string id
        +array fields
        +function autoLabel()
        +function compile()
        +boolean waitUntilAfterInitFade
        +boolean allowChildrenBeforeInitFade
    }

    class "HandlerLoader" {
        +loadScriptEventHandlerFromTrustedString()
        +loadScriptEventHandlerFromUntrustedString()
    }

    "HandlerLoader" --> "ScriptEventDef" : "Produces"
```

**Script Event Handler Structure**

Sources: [test/scriptEventHandlers/handlers.test.ts:72-113](), [src/lib/scriptEventsHandlers/untrustedHandler.ts:1-30]()

---

## Handler Loading: Trusted vs. Untrusted Handlers

GB Studio supports both built-in/trusted script event handlers and untrusted third-party plugin handlers. Trusted handlers execute directly in the Node/Electron host context, whereas untrusted handlers run isolated inside a QuickJS WebAssembly sandbox for security.

```mermaid
flowchart TD
    subgraph "Handler Loading Pipeline"
        InputSource["Plugin / Handler Code"] --> LoaderCheck{{"Source Trusted?"}}
        LoaderCheck -->|Trusted| TrustedLoader["loadScriptEventHandlerFromTrustedString\n(src/lib/scriptEventsHandlers/trustedHandler.ts)"]
        LoaderCheck -->|Untrusted| UntrustedLoader["loadScriptEventHandlerFromUntrustedString\n(src/lib/scriptEventsHandlers/untrustedHandler.ts)"]
        
        TrustedLoader --> QJSInstance["Host Execution Context"]
        UntrustedLoader --> QuickJSVM["QuickJS WASM Sandbox Environment\n(getQuickJSInstance)"]
    end
```

**Trusted vs. Untrusted Handler Loading**

Sources: [src/lib/scriptEventsHandlers/untrustedHandler.ts:37-43](), [test/scriptEventHandlers/handlers.test.ts:1-25]()

---

## Script Walking

Scripts in GB Studio consist of trees of event objects with nested child paths (such as `true`, `false`, or custom control flow blocks). The `walk.ts` module provides utilities to traverse these trees, remap references (such as actor mappings), and calculate auto-fade timing.

```mermaid
flowchart TD
    subgraph "Script Walking & Manipulation"
        ScriptInput["Script Events Array / Normalized Lookup"] --> WalkFunc["walkScript / walkNormalizedScript\n(src/shared/lib/scripts/walk.ts)"]
        WalkFunc --> FilterCheck{{"Commented / Filtered?"}}
        FilterCheck -->|Yes| Skip["Skip Event"]
        FilterCheck -->|No| Visit["Execute Callback on Node"]
        Visit --> Recurse["Walk Children & Custom Events"]
    end
```

**Script Walking Pipeline**

Sources: [src/shared/lib/scripts/walk.ts:52-149](), [test/helpers/walk.test.ts:36-61]()

---

## Event Compilation

During the compilation pipeline, entity scripts are processed by `compileEntityEvents.ts`, which instantiates a `ScriptBuilder` and invokes the `compile` method of each matching `ScriptEventDef`.

```mermaid
flowchart LR
    subgraph "Compilation Pipeline"
        EntityScript["Entity Script Events"] --> CompileEntity["compileEntityEvents\n(src/lib/compiler/compileEntityEvents.ts)"]
        CompileEntity --> ScriptBuilder["ScriptBuilder / ScriptBuilderBase"]
        ScriptBuilder --> HandlerCompile["Handler.compile(input, helpers)"]
        HandlerCompile --> GBVM["GBVM Assembly Output"]
    end
```

**Entity Event Compilation Flow**

Sources: [src/lib/compiler/compileEntityEvents.ts:38-119](), [src/lib/compiler/compileEntityEvents.ts:121-195]()

---

## Sub-Topics

- For actor, camera, projectile, timer, and scene events, see [Actor, Camera & Movement Events](#4.2.1).
- For control flow, conditions, loops, variables, data, and audio events, see [Control Flow, Variable & Data Events](#4.2.2).

---

# Page: Actor, Camera & Movement Events

# Actor, Camera & Movement Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/forms/ActorSelect.tsx
- src/components/forms/PropertySelect.tsx
- src/components/forms/UnitsSelectButtonInputOverlay.tsx
- src/lib/events/eventActorCollisionsDisable.js
- src/lib/events/eventActorCollisionsEnable.js
- src/lib/events/eventActorEmote.js
- src/lib/events/eventActorGetDirection.js
- src/lib/events/eventActorGetPosition.js
- src/lib/events/eventActorHide.js
- src/lib/events/eventActorInvoke.js
- src/lib/events/eventActorMoveRelative.js
- src/lib/events/eventActorMoveTo.js
- src/lib/events/eventActorMoveToVariables.js
- src/lib/events/eventActorSetAnimate.js
- src/lib/events/eventActorSetAnimationSpeed.js
- src/lib/events/eventActorSetDirection.js
- src/lib/events/eventActorSetFrame.js
- src/lib/events/eventActorSetFrameToVariable.js
- src/lib/events/eventActorSetMovementSpeed.js
- src/lib/events/eventActorSetPosition.js
- src/lib/events/eventActorSetPositionRelative.js
- src/lib/events/eventActorSetPositionToVariables.js
- src/lib/events/eventActorSetSprite.js
- src/lib/events/eventActorShow.js
- src/lib/events/eventActorStopUpdateScript.js
- src/lib/events/eventCameraLock.js
- src/lib/events/eventCameraMoveTo.js
- src/lib/events/eventCameraSetLock.js
- src/lib/events/eventCameraShake.js
- src/lib/events/eventIfActorDistanceFromActor.js
- src/lib/events/eventIfActorRelativeToActor.js
- src/lib/events/eventLaunchProjectile.js
- src/lib/events/eventOverlayHide.js
- src/lib/events/eventOverlayMoveTo.js
- src/lib/events/eventOverlayShow.js
- src/lib/events/eventScenePopAllState.js
- src/lib/events/eventScenePopState.js
- src/lib/events/eventScenePushState.js
- src/lib/events/eventSceneResetState.js
- src/lib/events/eventSceneSwitch.js
- src/lib/events/eventTextCloseNonModal.js
- src/lib/events/eventTimerDisable.js
- src/lib/events/eventTimerRestart.js
- src/lib/events/eventTimerScriptSet.js
- src/lib/events/eventWait.js
- src/lib/events/eventWeaponAttack.js
- src/shared/lib/scripts/context.ts
- test/events/eventActorMoveRelative.test.js
- test/events/eventActorMoveTo.test.js
- test/events/eventActorSetDirection.test.js
- test/events/eventActorSetFrame.test.js
- test/events/eventActorSetPosition.test.js
- test/events/eventActorSetPositionRelative.test.js
- test/events/eventCameraLock.test.js
- test/events/eventCameraMoveTo.test.js
- test/events/eventCameraShake.test.js
- test/events/eventIfActorAtPosition.test.js
- test/events/eventIfActorDirection.test.js
- test/events/eventIfActorDistanceFromActor.test.js
- test/events/eventTimerDisable.test.js
- test/events/eventTimerRestart.test.js
- test/events/eventTimerScriptSet.test.js
- test/events/eventVariableSetToValue.test.js
- test/events/eventWait.test.js
- test/scriptEventHandlers/__snapshots__/handler-compare.test.ts.snap
- test/scriptEventHandlers/_files/testEventMoveTo.js

</details>



This page serves as a comprehensive technical reference for actor, camera, projectile, timer, and scene events within the GB Studio scripting system. It covers event definitions, field configurations, UI selection logic, and how these events translate into compiled Game Boy Virtual Machine (GBVM) outputs via compilation helper functions.

---

## 1. Actor Positioning and Movement Events

Actor events control entity placement, relative and absolute movement, navigation speed, animation frames, and orientation facing.

### Absolute and Relative Movement
Movement events allow actors (including the player and NPC instances) to travel to specific coordinates or relative offsets using tiles or pixels.

* **`EVENT_ACTOR_MOVE_TO`**: Moves an actor to an absolute coordinate (`x`, `y`) with configurable collision checking (`collideWith`), movement types (horizontal/vertical priority), and direction locks.
  * Defined in `[src/lib/events/eventActorMoveTo.js:3-218]()`.
  * Delegates compilation to `actorMoveToScriptValues` [src/lib/events/eventActorMoveTo.js:186-197]().
* **`EVENT_ACTOR_MOVE_RELATIVE`**: Shifts an actor by a relative offset from their current position.
  * Defined in `[src/lib/events/eventActorMoveRelative.js:3-206]`.
  * Delegates compilation to `actorMoveRelativeByScriptValues` [src/lib/events/eventActorMoveRelative.js:182-193]().

### Position and State Modification
* **`EVENT_ACTOR_SET_POSITION`**: Instantly teleports an actor to absolute grid coordinates without pathfinding or movement animation.
  * Defined in `[src/lib/events/eventActorSetPosition.js:3-89]()`.
  * Compiles via `actorSetPositionToScriptValues` [src/lib/events/eventActorSetPosition.js:69-72]().
* **`EVENT_ACTOR_SET_DIRECTION`**: Forces an actor to face a specific direction (`up`, `down`, `left`, `right`).
  * Defined in `[src/lib/events/eventActorSetDirection.js:3-49]()`.
  * Compiles via `actorSetDirectionToScriptValue` [src/lib/events/eventActorSetDirection.js:36-39]().
* **`EVENT_ACTOR_SET_FRAME`**: Sets a specific animation frame index for an actor's current sprite sheet.
  * Defined in `[src/lib/events/eventActorSetFrame.js:3-50]()`.
  * Compiles via `actorSetFrameToScriptValue` [src/lib/events/eventActorSetFrame.js:37-40]().

### Actor Selection UI
The editor provides the `ActorSelectComponent` (`[src/components/forms/ActorSelect.tsx:46-231]()`) to populate target dropdown lists based on the active script context (global, entity, prefab, or custom event slots like `$self$` and `player`).

Sources: `[src/lib/events/eventActorMoveTo.js]`, `[src/lib/events/eventActorMoveRelative.js]`, `[src/lib/events/eventActorSetPosition.js]`, `[src/lib/events/eventActorSetDirection.js]`, `[src/lib/events/eventActorSetFrame.js]`, `[src/components/forms/ActorSelect.tsx]`

---

## 2. Camera Operations and Effects

Camera events manipulate the viewport position, tracking behavior, and screen shake effects.

### Camera Movement & Shaking
* **`EVENT_CAMERA_MOVE_TO`**: Pans the viewport to specific target coordinates (`x`, `y`) in tiles or pixels at a given movement speed or instantly.
  * Defined in `[src/lib/events/eventCameraMoveTo.js:3-84]()`.
  * Compiles via `cameraMoveToScriptValues` [src/lib/events/eventCameraMoveTo.js:65-68]().
* **`EVENT_CAMERA_SHAKE`**: Applies a screen shake effect along horizontal, vertical, or diagonal axes for a specified duration (in seconds or frames) and magnitude.
  * Defined in `[src/lib/events/eventCameraShake.js:3-140]()`.
  * Compiles via `cameraShakeScriptValue` [src/lib/events/eventCameraShake.js:96-130]().

Sources: `[src/lib/events/eventCameraMoveTo.js]`, `[src/lib/events/eventCameraShake.js]`

---

## 3. Projectiles, Timers, and Scene Flow

### Projectiles
* **`EVENT_LAUNCH_PROJECTILE`**: Spawns a projectile sprite from a source actor with configurable angle, speed, lifetime, and hit-detection behaviors.
  * Defined in `[src/lib/events/eventLaunchProjectile.js:3-273]()`.

### Timers
* **`EVENT_SET_TIMER_SCRIPT`**: Configures periodic timer ticks (timers 1–4) executing attached sub-scripts at set intervals measured in time or frames.
  * Defined in `[src/lib/events/eventTimerScriptSet.js:3-119]()`.
  * Compiles via `timerScriptSet` [src/lib/events/eventTimerScriptSet.js:97-107]().

### Scene Management
* **`EVENT_SWITCH_SCENE`**: Transitions the game state to a new scene ID at specified coordinates with optional entry direction and fade speeds.
  * Defined in `[src/lib/events/eventSceneSwitch.js:3-91]()`.
  * Compiles via `sceneSwitchUsingScriptValues` [src/lib/events/eventSceneSwitch.js:73-82]().

Sources: `[src/lib/events/eventLaunchProjectile.js]`, `[src/lib/events/eventTimerScriptSet.js]`, `[src/lib/events/eventSceneSwitch.js]`

---

## 4. Compilation and GBVM Data Flow

When the project compilation pipeline processes script events, individual event definitions invoke script builder helper methods to emit corresponding GBVM bytecode operations.

```mermaid
graph TD
  A["EventDefinition"] -->|InputData| B["eventActorMoveTo.compile"]
  A2["EventDefinition"] -->|InputData| C["eventCameraMoveTo.compile"]
  A3["EventDefinition"] -->|InputData| D["eventTimerScriptSet.compile"]
  
  B -->|Calls| E["actorMoveToScriptValues"]
  C -->|Calls| F["cameraMoveToScriptValues"]
  D -->|Calls| G["timerScriptSet"]

  E -->|Emits| H["GBVM Bytecode"]
  F -->|Emits| H
  G -->|Emits| H

  subgraph "Code Entity Space"
    E
    F
    G
    H
  end

  subgraph "Natural Language Space"
    A
    B
    C
    D
  end
```

Sources: `[src/lib/events/eventActorMoveTo.js]`, `[src/lib/events/eventCameraMoveTo.js]`, `[src/lib/events/eventTimerScriptSet.js]`

---

# Page: Control Flow, Variable & Data Events

# Control Flow, Variable & Data Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/forms/FadeSpeedSelect.tsx
- src/components/forms/MathOperatorSelect.tsx
- src/components/forms/OperatorSelect.tsx
- src/components/forms/OverlayColorSelect.tsx
- src/lib/events/eventCallCustomEvent.js
- src/lib/events/eventDataClear.js
- src/lib/events/eventDataLoad.js
- src/lib/events/eventDataPeek.js
- src/lib/events/eventDataSave.js
- src/lib/events/eventEngineFieldSet.js
- src/lib/events/eventEngineFieldStore.js
- src/lib/events/eventIdle.js
- src/lib/events/eventIfActorAtPosition.js
- src/lib/events/eventIfActorDirection.js
- src/lib/events/eventIfDataSaved.js
- src/lib/events/eventIfInput.js
- src/lib/events/eventIfVariableCompare.js
- src/lib/events/eventIfVariableFalse.js
- src/lib/events/eventIfVariableFlagsCompare.js
- src/lib/events/eventIfVariableTrue.js
- src/lib/events/eventIfVariableValue.js
- src/lib/events/eventInputAwait.js
- src/lib/events/eventInputScriptRemove.js
- src/lib/events/eventInputScriptSet.js
- src/lib/events/eventLoopFor.js
- src/lib/events/eventLoopWhile.js
- src/lib/events/eventMusicPlay.js
- src/lib/events/eventMusicRoutine.js
- src/lib/events/eventMusicStop.js
- src/lib/events/eventMuteChannel.js
- src/lib/events/eventSeedRng.js
- src/lib/events/eventSwitch.js
- src/lib/events/eventVariableAddFlags.js
- src/lib/events/eventVariableClearFlags.js
- src/lib/events/eventVariableDec.js
- src/lib/events/eventVariableInc.js
- src/lib/events/eventVariableMath.js
- src/lib/events/eventVariableMathEvaluate.js
- src/lib/events/eventVariableSetFlags.js
- src/lib/events/eventVariableSetToFalse.js
- src/lib/events/eventVariableSetToTrue.js
- src/lib/events/eventVariableSetToValue.js
- test/events/eventActorEmote.test.js
- test/events/eventActorGetPosition.test.js
- test/events/eventActorInvoke.test.js
- test/events/eventActorMoveToVariables.test.js
- test/events/eventActorSetPositionToVariables.test.js
- test/events/eventMusicPlay.test.js
- test/events/eventMusicStop.test.js
- test/events/eventSpritesHide.test.js
- test/events/eventSpritesShow.test.js
- test/events/eventVariableMath.test.js
- test/events/eventVariablesReset.test.js

</details>



### Purpose and Scope
This reference page documents the technical implementation of control flow, variable manipulation, math evaluation, engine field interaction, save/load systems, and input/music scripting events in GB Studio. These event definitions reside in `src/lib/events/` and translate high-level editor arguments into lower-level Game Boy Virtual Machine (GBVM) compilation instructions via script compilation helpers.

---

## 1. Control Flow Events

Control flow events alter the sequential execution of script instructions based on state evaluations, input polling, spatial checks, or iterative loops. They manage branching execution paths (`true` and `else` branches) and structured lookups.

### Conditionals and Branching
Conditionals evaluate variables, actor properties, input states, or bitwise flags against comparison criteria. 
- **Variable Comparisons**: Evaluated via operators (`==`, `!=`, `<`, `>`, `<=`, `>=`) mapped to GBVM comparison codes like `.EQ`, `.NE`, `.LT`, `.GT`, `.LTE`, `.GTE` [src/lib/events/eventIfVariableValue.js:78-96]().
- **Flag Comparisons**: Bitwise operations check individual bits within a byte/word variable using `.B_AND` masks [src/lib/events/eventIfVariableFlagsCompare.js:67-89]().
- **Spatial Position**: Actors can be evaluated against absolute tile or pixel coordinate bounds [src/lib/events/eventIfActorAtPosition.js:10-18]().

### Switch Statements
The `EVENT_SWITCH` definition parses up to 16 discrete constant values (`value0` through `value15`) against a target variable, routing execution to corresponding case branches or falling back to an `else` branch via `caseVariableConstValue` [src/lib/events/eventSwitch.js:101-121]().

```mermaid
graph TD
    Input["User Event Input"] --> Switch["src/lib/events/eventSwitch.js"]
    Switch --> Compile["compile(input, helpers)"]
    Compile --> Helper["caseVariableConstValue()"]
    Helper --> GBVM["GBVM Bytecode Emission"]

    style Input fill:#none,stroke:#333,stroke-width:2px
    style Switch fill:#none,stroke:#333,stroke-width:2px
    style Compile fill:#none,stroke:#333,stroke-width:2px
    style Helper fill:#none,stroke:#333,stroke-width:2px
    style GBVM fill:#none,stroke:#333,stroke-width:2px
```
*Figure 1: Control Flow Event to Code Entity Mapping.*

**Sources:** `src/lib/events/eventSwitch.js`, `src/lib/events/eventIfActorAtPosition.js`, `src/lib/events/eventIfVariableFlagsCompare.js`, `src/lib/events/eventIfVariableValue.js`, `src/lib/events/eventCallCustomEvent.js`

---

## 2. Variable & Math Events

Variables store game state numeric values (typically 16-bit integers from `-32768` to `32767`). Math events support arithmetic operations (`set`, `add`, `sub`, `mul`, `div`, `mod`) and text-area math expression evaluations.

### Math Operations and Parsing
Arithmetic modifications are processed by `src/lib/events/eventVariableMath.js`, mapping operation choices to GBVM execution primitives (`.ADD`, `.SUB`, `.MUL`, `.DIV`, `.MOD`) [src/lib/events/eventVariableMath.js:161-211]().
Complex string-based calculations utilize `src/lib/events/eventVariableMathEvaluate.js`, which passes infix mathematical expressions to `variableEvaluateExpression` for RPN compilation [src/lib/events/eventVariableMathEvaluate.js:42-45]().

```mermaid
graph TD
    MathUI["Math Event UI"] --> MathScript["src/lib/events/eventVariableMath.js"]
    MathScript --> OpCheck{"Operation Type"}
    OpCheck -->|"set"| SetVal["variableSetToValue()"]
    OpCheck -->|"arithmetic"| MathOp["variablesOperation()"]
    MathOp --> Emit["GBVM Instruction Stream"]

    style MathUI fill:#none,stroke:#333,stroke-width:2px
    style MathScript fill:#none,stroke:#333,stroke-width:2px
    style OpCheck fill:#none,stroke:#333,stroke-width:2px
    style SetVal fill:#none,stroke:#333,stroke-width:2px
    style MathOp fill:#none,stroke:#333,stroke-width:2px
    style Emit fill:#none,stroke:#333,stroke-width:2px
```
*Figure 2: Variable Math Evaluation Flow.*

**Sources:** `src/lib/events/eventVariableMath.js`, `src/lib/events/eventVariableSetToValue.js`, `src/lib/events/eventVariableMathEvaluate.js`

---

## 3. Engine Field Events

Engine fields allow runtime modification of low-level Game Boy hardware registers and engine parameters (such as camera deadzones, scroll speeds, or sound configurations).

- **Setting Engine Fields**: `src/lib/events/eventEngineFieldSet.js` reads an `engineFieldKey` and updates it via `engineFieldSetToScriptValue` or resets it to defaults if unassigned [src/lib/events/eventEngineFieldSet.js:51-57]().
- **Storing Engine Fields**: `src/lib/events/eventEngineFieldStore.js` reads engine parameters and saves them into target game variables using `engineFieldStoreInVariable` [src/lib/events/eventEngineFieldStore.js:42-45]().

**Sources:** `src/lib/events/eventEngineFieldStore.js`, `src/lib/events/eventEngineFieldSet.js`

---

## 4. Input & Music Scripting Events

Input scripts register custom callback interrupts triggered by user gamepad actions, while music events control sound playback channels and sequence routines.

- **Input Scripts**: `src/lib/events/eventInputScriptSet.js` binds a block of event instructions to specific joypad combinations (`input`) via `inputScriptSet`, with configurable override flags [src/lib/events/eventInputScriptSet.js:50-57]().
- **Custom Scripts**: `src/lib/events/eventCallCustomEvent.js` invokes user-defined custom scripts using `callScript` [src/lib/events/eventCallCustomEvent.js:37-40]().

**Sources:** `src/lib/events/eventInputScriptSet.js`, `src/lib/events/eventCallCustomEvent.js`

---

# Page: Variables & Values

# Variables & Values

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/forms/ReferencesSelect.tsx
- src/components/forms/VariableSelect.tsx
- src/components/ui/form/DialogueTextarea.tsx
- src/components/ui/form/MathTextarea.tsx
- src/lib/events/eventDataTable.js
- src/lib/events/helpers.js
- src/lib/project/migration/versions/420to500.ts
- src/shared/lib/rpn/helpers.ts
- src/shared/lib/rpn/shuntingYard.ts
- src/shared/lib/rpn/tokenizer.ts
- src/shared/lib/rpn/types.ts
- src/shared/lib/variables/extractVariableReferences.ts
- src/shared/lib/variables/variableIds.ts
- src/shared/lib/variables/variableNames.ts
- src/shared/lib/variables/variablesInText.ts
- test/compiler/determineUsedAssets.test.ts
- test/components/forms/AddReferenceMenu.test.ts
- test/components/forms/ReferencesSelect.test.tsx
- test/components/forms/ValueSelect.test.tsx
- test/components/forms/VariableSelect.test.tsx
- test/components/ui/form/VariableMentions.test.tsx
- test/events/eventDataTable.test.js
- test/helpers/rpn/shuntingYard.test.ts
- test/helpers/variableNames.test.js
- test/migrate/versions/migrate420to500.test.ts
- test/shared/lib/variables/variableIds.test.ts
- test/variables/extractVariableReferences.test.ts
- test/variables/variablesInText.test.ts

</details>



This document explains the variable and value systems in GB Studio, which allow storing, manipulating, and referencing data in game scripts. These systems form the foundation for game state management, conditional logic, and mathematical operations. For information about using text and dialogue in your game, see [Text & Dialogue System](#4.4).

## Variable System

GB Studio provides three distinct types of variables to manage game data across scripts, supplemented by custom event parameter variables:

```mermaid
graph TD
    subgraph "Variable System Architecture"
        G["Global Variables (UUID / V0-V511)"] --> |"globalVariableCode()"| State["redux: state.project.present.entities.variables"]
        L["Local Variables (L0-L511)"] --> |"localVariableCode()"| Context["ScriptEditorContext / Entity Scope"]
        T["Temporary Variables (T0-L511)"] --> |"tempVariableCode()"| Runtime["Short-lived Operations"]
        CE["Custom Event Variables (V0-Vn)"] --> |"customEventVariableName()"| CustomEvent["Custom Event Definition"]
    end
```
*Diagram 1: Bridging variable types to code entity helpers.*

Sources: [src/components/forms/VariableSelect.tsx:155-164](), [src/shared/lib/variables/variableNames.ts:10-60]()

### Global Variables

Global variables persist throughout the game's runtime and can be accessed across any scene, actor, or trigger. They are represented in the state via UUID keys or legacy indices, mapped via `globalVariableCode()` [src/shared/lib/variables/variableNames.ts:58-60]().

### Local & Temporary Variables

- **Local Variables (`L0-L511`)**: Scoped to specific parent entities (such as actors or triggers), managed via `localVariableCode()` and `localVariableName()` [src/shared/lib/variables/variableNames.ts:32-44]().
- **Temporary Variables (`T0-T511`)**: Short-lived variables used for intermediate calculations within expression evaluations or helper routines [src/shared/lib/variables/variableNames.ts:50-56]().

Sources: [src/shared/lib/variables/variableNames.ts:1-73]()

---

## Value Types & RPN Expressions

GB Studio's value system relies on structured script values (`ScriptValue`) and Reverse Polish Notation (RPN) precompilation for mathematical and logical operations.

```mermaid
graph TD
    subgraph "Expression Processing Pipeline"
        ExprInput["MathTextarea / ValueSelect Input"] --> Tokenizer["tokenize() [src/shared/lib/rpn/tokenizer.ts]"]
        Tokenizer --> ShuntingYard["shuntingYard() [src/shared/lib/rpn/shuntingYard.ts]"]
        ShuntingYard --> RPNTokens["RPNToken[] (VAL, VAR, FUN, OP)"]
        RPNTokens --> ScriptValue["expressionToScriptValue() [src/shared/lib/scriptValue/helpers.ts]"]
    end
```
*Diagram 2: Bridging math text input to RPN tokens and ScriptValue structures.*

Sources: [src/components/ui/form/MathTextarea.tsx:1-10](), [src/shared/lib/rpn/types.ts:1-110]()

### Expression Syntax & Operators

Expressions supported by `MathTextarea` [src/components/ui/form/MathTextarea.tsx:1-133]() and evaluated via RPN include:
- **Arithmetic**: `+`, `-`, `*`, `/`, `%` [src/shared/lib/rpn/types.ts:1-23]()
- **Comparisons**: `==`, `!=`, `<`, `<=`, `>`, `>=` [src/shared/lib/rpn/types.ts:1-23]()
- **Bitwise & Logical**: `<<`, `>>`, `&`, `|`, `^`, `~`, `&&`, `||` [src/shared/lib/rpn/types.ts:1-23]()
- **Functions**: `abs()`, `min()`, `max()`, `len()`, `atan2()`, `isqrt()`, `rnd()` [src/components/ui/form/MathTextarea.tsx:21-50](), [src/shared/lib/rpn/types.ts:26-36]()

Sources: [src/components/ui/form/MathTextarea.tsx:21-133](), [src/shared/lib/rpn/types.ts:1-47]()

---

## Variable Reference Extraction

To analyze project dependencies and perform migrations, GB Studio scans script events using `extractVariableIdsFromScriptEvent` [src/shared/lib/variables/extractVariableReferences.ts:83-159]().

```mermaid
flowchart TD
    Event["ScriptEvent args"] --> CheckField["Check scriptEventDefs fieldsLookup"]
    CheckField -->|variable / union| Direct["Extract Variable ID"]
    CheckField -->|matharea| Expr["extractExpressionVariableIds()"]
    CheckField -->|text / textarea| Dialogue["extractDialogueVariableIds()"]
    CheckField -->|dataTable| Table["Extract Table Variable Elements"]
    Direct & Expr & Dialogue & Table --> Set["Normalized Variable ID Set"]
```

Sources: [src/shared/lib/variables/extractVariableReferences.ts:83-159](), [src/shared/lib/variables/variablesInText.ts:1-43]()

---

## Migration & Compatibility

Resource migrations (such as version updates from 4.2.0 to 5.0.0) automatically update legacy string-based variables and data tables into structured script values and global definitions [src/lib/project/migration/versions/420to500.ts:54-175]().

```typescript
// Example migration transforming legacy Data Table variables to ScriptValues
// Sources: src/lib/project/migration/versions/420to500.ts:54-86
```

Sources: [src/lib/project/migration/versions/420to500.ts:1-220](), [test/migrate/versions/migrate420to500.test.ts:1-191]()

---

## UI Components & Forms

Several specialized form components handle variable selection, renaming, and math inputs:

1. **`VariableSelect`**: Provides dropdown options grouped by scope, supporting inline renaming (`VariableRenameInput`, `VariableRenameButton`) and Alt-click navigation to variable definitions [src/components/forms/VariableSelect.tsx:35-230](), [test/components/forms/VariableSelect.test.tsx:15-66]().
2. **`MathTextarea`**: Uses `react-mentions` with custom token highlighting (`Mentions__TokenVar`, `Mentions__TokenOp`, `Mentions__TokenFun`, `Mentions__TokenConst`) for mathematical expressions [src/components/ui/form/MathTextarea.tsx:1-248]().
3. **`DialogueTextarea`**: Handles dialogue text strings containing embedded variables (`$V0$`), character selectors (`#V0#`), and text control tokens [src/components/ui/form/DialogueTextarea.tsx:33-180]().

Sources: [src/components/forms/VariableSelect.tsx:1-352](), [src/components/ui/form/MathTextarea.tsx:1-248](), [src/components/ui/form/DialogueTextarea.tsx:1-180]()

---

# Page: Text & Dialogue System

# Text & Dialogue System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/forms/TextWaitInputSelect.tsx
- src/components/forms/TextWaitTimeSelect.tsx
- src/lib/compiler/compileEmotes.ts
- src/lib/compiler/compileFonts.ts
- src/lib/compiler/compileSprites.ts
- src/lib/events/eventMenu.js
- src/lib/events/eventReplaceTileXY.js
- src/lib/events/eventReplaceTileXYSequence.js
- src/lib/events/eventTextChoice.js
- src/lib/events/eventTextDialogue.js
- src/lib/events/eventTextDraw.js
- src/lib/events/eventTextSetAnimationSpeed.js
- src/lib/fonts/fontData.ts
- src/lib/project/loadScriptEventHandlers.ts
- src/shared/lib/compiler/lexText.ts
- src/shared/lib/helpers/fonts.ts
- src/shared/lib/text/textCodes.ts
- src/store/features/scriptEventDefs/scriptEventDefsState.ts
- test/data/fonts/font-mono.png
- test/data/fonts/font-vwf.png
- test/fonts/compileFonts.test.ts
- test/fonts/fontMapping.test.ts
- test/fonts/lexText.test.ts
- test/text/textCodes.test.ts

</details>



The Text & Dialogue System in GB Studio handles the creation, formatting, lexing, and rendering of in-game text, dialogue boxes, and menus. This system provides developers with tools to construct interactive conversations, manage fonts and character mappings, and process specialized control codes.

For information about scripting events that use text, see [Scripting System](#4) and [Event System](#4.2).

## Overview of Text & Dialogue Processing

The text pipeline parses raw strings from dialogue and menu events, lexes them into discrete tokens, applies font-specific character mappings, and compiles them into Game Boy compatible bytecode or preview structures.

```mermaid
flowchart LR
    subgraph "Editor Interface"
        DE["DialogueTextarea"]
        ME["ScriptEventFormTextarea"]
        DP["DialoguePreview"]
        MP["MenuPreview"]
    end
    
    subgraph "Text Processing"
        LT["lexText"]
        TT["TokenTypes"]
        FM["resolveMapping"]
        ES["encodeString"]
    end
    
    subgraph "Game Engine"
        TR["TextRenderer"]
        TB["TextBoxes"]
        MN["Menus"]
    end
    
    DE --> LT
    ME --> LT
    LT --> TT
    TT --> FM
    FM --> ES
    ES --> TR
    TR --> TB
    TR --> MN
    DE --> DP
    DP --> TR
    MP --> TR
```

Sources:
- [src/shared/lib/compiler/lexText.ts:1-63]()
- [src/shared/lib/helpers/fonts.ts:1-107]()
- [src/lib/events/eventTextDialogue.js:1-56]()
- [src/lib/events/eventMenu.js:1-167]()

---

## Text Lexing & Tokenization

When processing input strings, `lexText` breaks the text down into typed tokens representing control codes, variables, character codes, and text segments [src/shared/lib/compiler/lexText.ts:65-104]().

```mermaid
flowchart TD
    Input["InputTextString"] --> Lexer["lexText"]
    Lexer --> Tokens["TokenList"]
    
    subgraph "Token Types"
        TXT["text"]
        VAR["variable"]
        CHAR["char"]
        SPD["speed"]
        FNT["font"]
        GOTO["gotoxy"]
        INP["input"]
        WAIT["wait"]
    end
    
    Tokens --> TXT
    Tokens --> VAR
    Tokens --> CHAR
    Tokens --> SPD
    Tokens --> FNT
    Tokens --> GOTO
    Tokens --> INP
    Tokens --> WAIT
```

Sources:
- [src/shared/lib/compiler/lexText.ts:11-63]()
- [src/shared/lib/compiler/lexText.ts:65-260]()

---

## Font Mapping & Character Encoding

Fonts are loaded and parsed via `readFileToFontData`, which reads tile indices, widths, and character mapping definitions from accompanying JSON metadata [src/lib/fonts/fontData.ts:40-64](). Character substitution and encoding are handled by `encodeString` and `lexTextWithMapping` [src/shared/lib/helpers/fonts.ts:40-107]().

```mermaid
graph TD
    subgraph "Font Sources"
        FD["FontMetadataJSON"]
        FI["FontPNGImage"]
    end
    
    subgraph "Font Processing"
        RFF["readFileToFontData"]
        RES["resolveMapping"]
        ENC["encodeString"]
        LWM["lexTextWithMapping"]
    end
    
    subgraph "Output"
        CFD["CompiledFontData"]
    end
    
    FD --> RFF
    FI --> RFF
    RFF --> CFD
    RES --> ENC
    ENC --> LWM
```

Sources:
- [src/lib/fonts/fontData.ts:40-151]()
- [src/shared/lib/helpers/fonts.ts:12-107]()
- [test/fonts/fontMapping.test.ts:14-121]()

---

## Dialogue and Menu Events

Dialogue, choices, and menus are defined through specialized script event handlers that compile user inputs into engine helper calls.

### Text Dialogue Event (`EVENT_TEXT`)
Configures text speed, multi-line text bodies, avatars, layout boundaries, and dismissal conditions [src/lib/events/eventTextDialogue.js:3-271]().

### Menu Event (`EVENT_MENU`)
Allows users to define up to 8 distinct choice options, binding the selected option index to a target variable [src/lib/events/eventMenu.js:3-167]().

### Choice Event (`EVENT_CHOICE`)
Presents a binary true/false choice dialogue mapped to a variable via `textChoice` [src/lib/events/eventTextChoice.js:3-62]().

```mermaid
flowchart TD
    subgraph "Event Definitions"
        ET["EVENT_TEXT"]
        EM["EVENT_MENU"]
        EC["EVENT_CHOICE"]
    end
    
    subgraph "Compilation Helpers"
        CT["compileText"]
        TM["textMenu"]
        TC["textChoice"]
    end
    
    subgraph "Engine Runtime"
        GBVM["GBVM Bytecode"]
    end
    
    ET --> CT --> GBVM
    EM --> TM --> GBVM
    EC --> TC --> GBVM
```

Sources:
- [src/lib/events/eventTextDialogue.js:3-286]()
- [src/lib/events/eventMenu.js:3-177]()
- [src/lib/events/eventTextChoice.js:3-62]()

---

## Dialogue Review View & UI Components

The editor includes specialized UI components for authoring and previewing dialogue structures:
- `DialogueTextarea`: Provides specialized text input with syntax support for script codes [src/lib/events/eventTextDialogue.js:43-56]().
- Script event handlers are loaded dynamically via `loadAllScriptEventHandlers`, supporting both core handlers and untrusted plugin extensions [src/lib/project/loadScriptEventHandlers.ts:18-129]().

Sources:
- [src/lib/events/eventTextDialogue.js:43-56]()
- [src/lib/project/loadScriptEventHandlers.ts:18-131]()

---

# Page: Asset Systems

# Asset Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/lib/helpers/pngSize.ts
- src/lib/project/assets.ts
- src/lib/project/loadAvatarData.ts
- src/lib/project/loadBackgroundData.ts
- src/lib/project/loadEmoteData.ts
- src/lib/project/loadFontData.ts
- src/lib/project/loadMusicData.ts
- src/lib/project/loadSoundData.ts
- src/lib/project/loadSpriteData.ts
- src/lib/project/loadTilesetData.ts
- test/lib/helpers/pngSize.test.ts

</details>



The asset systems in GB Studio provide the foundation for managing and editing various game resources such as graphics, music, sound effects, fonts, and color palettes. These systems handle importing, editing, storing, and compiling assets for use in Game Boy games.

## Overview

GB Studio's asset systems are designed to work within the technical constraints of the Game Boy hardware while providing modern editing tools. The asset framework encompasses:

- **Visual assets**: Backgrounds, tilesets, sprites, UI elements
- **Audio assets**: Music tracks, sound effects
- **Typography**: Fonts and character mappings
- **Color management**: Palettes for both DMG (original Game Boy) and CGB (Game Boy Color) modes

The following diagram shows the relationship between the various asset types in GB Studio:

```mermaid
graph TD
    subgraph "AssetTypes"
        Backgrounds["Backgrounds"]
        Sprites["Sprites"]
        Music["Music"]
        Sound["Sound Effects"]
        Fonts["Fonts"]
        Palettes["Palettes"]
        Emotes["Emotes"]
        Avatars["Avatars"]
        Tilesets["Tilesets"]
    end

    subgraph "AssetManagement"
        AssetStorage["Asset Storage\n(Files + Project Data)"]
        AssetEditors["Asset Editors\n(SpriteEditor, MusicEditor, etc.)"]
        AssetCompilers["Asset Compilers"]
    end

    subgraph "GameIntegration"
        GameData["Game Data"]
        GBVM["GBVM Runtime"]
    end

    Backgrounds --> AssetStorage
    Sprites --> AssetStorage
    Music --> AssetStorage
    Sound --> AssetStorage
    Fonts --> AssetStorage
    Palettes --> AssetStorage
    Emotes --> AssetStorage
    Avatars --> AssetStorage
    Tilesets --> AssetStorage

    AssetStorage --> AssetEditors
    AssetEditors --> AssetStorage
    AssetStorage --> AssetCompilers
    AssetCompilers --> GameData
    GameData --> GBVM
```

Sources: 
- [src/lib/project/loadFontData.ts:14-92]()
- [src/lib/project/loadSpriteData.ts:16-77]()
- [src/lib/project/loadBackgroundData.ts:16-60]()
- [src/lib/project/loadSoundData.ts:28-53]()

## Asset Data Structures

All assets in GB Studio follow a common structure pattern with specialized fields for each asset type. Assets are defined as TypeScript interfaces and have counterpart resource types for serialization. Asset loaders inspect filesystem paths, parse file headers (such as PNG dimensions via `pngSize`), and load companion `.gbsres` metadata using `getAssetResource` [src/lib/project/assets.ts:112-124]().

The core asset types and their key properties are:

### Visual Assets

| Asset Type | Description | Key Properties | Loader File |
|------------|-------------|----------------|-------------|
| Background | Game scenes and environment | `width`, `height`, `tileColors`, `filename` | [src/lib/project/loadBackgroundData.ts:16-60]() |
| Tileset | Reusable graphical tiles | `width`, `height`, `filename` | [src/lib/project/loadTilesetData.ts:16-54]() |
| Sprite | Animated characters/objects | `states`, `animations`, `frames`, `tiles` | [src/lib/project/loadSpriteData.ts:16-77]() |
| Emote | Small emotion indicators | `width`, `height`, `filename` | [src/lib/project/loadEmoteData.ts:12-39]() |
| Avatar | Character portraits | `width`, `height`, `filename` | [src/lib/project/loadAvatarData.ts:15-40]() |

### Audio Assets

| Asset Type | Description | Key Properties | Loader File |
|------------|-------------|----------------|-------------|
| Music | Background music tracks | `filename`, `settings`, `type` | [src/lib/project/loadMusicData.ts:11-32]() |
| Sound | Sound effects | `filename`, `type`, `numEffects` | [src/lib/project/loadSoundData.ts:28-53]() |

### Typography and Color

| Asset Type | Description | Key Properties | Loader File |
|------------|-------------|----------------|-------------|
| Font | Character sets | `width`, `height`, `filename`, `mapping`, `table` | [src/lib/project/loadFontData.ts:14-92]() |
| Palette | Color sets | `colors` (4-color array) | [src/lib/project/assets.ts:112-124]() |

Sources:
- [src/lib/project/loadFontData.ts:14-92]()
- [src/lib/project/loadSpriteData.ts:16-77]()
- [src/lib/project/loadBackgroundData.ts:16-60]()
- [src/lib/project/loadSoundData.ts:28-53]()
- [src/lib/project/loadAvatarData.ts:15-40]()
- [src/lib/project/loadTilesetData.ts:16-54]()
- [src/lib/project/loadMusicData.ts:11-32]()
- [src/lib/project/loadEmoteData.ts:12-39]()
- [src/lib/project/assets.ts:112-124]()

## Asset Loading & Sub-Topics

As a parent page, this section outlines the major subsystems governing assets. For deep technical details, implementations, and workflow guides, consult the respective child pages:

- **[Music Editor](#5.1)** — Learn about the tracker and piano roll music editor, tracker state/document slices, instruments, and UGE/MOD file handling as well as audio emulation.
- **[Sound Effects](#5.2)** — Explore sound effect asset loading and compilation across formats like FXHammer (`.sav`), VGM/VGZ, and WAV files.
- **[Backgrounds & Tilesets](#5.3)** — Review background and tileset image parsing, tile data helpers, validation rules, and dimension checks via `pngSize` [src/lib/helpers/pngSize.ts:43-70]().
- **[Palettes & Color](#5.4)** — Understand color management, DMG/CGB/SGB color modes, custom palette pickers, and Redux reducers for color data.
- **[Asset Loading Pipeline](#5.5)** — Examine directory globbing, file watchers, asset type inference (`potentialAssetFolders` in [src/lib/project/assets.ts:12-110]()), and asynchronous loaders for all asset classes.

Sources:
- [src/lib/project/assets.ts:12-124]()
- [src/lib/helpers/pngSize.ts:43-70]()
- [src/lib/project/loadFontData.ts:94-114]()
- [src/lib/project/loadSpriteData.ts:79-97]()

---

# Page: Music Editor

# Music Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/apps/gbs-music-web/components/MusicWebSettingsPane.tsx
- src/apps/gbs-music-web/components/StandaloneMusicPage.tsx
- src/components/music/SongDocument.tsx
- src/components/music/form/DutyCycleSelect.tsx
- src/components/music/form/EffectCodeSelect.tsx
- src/components/music/form/EffectParamsForm.tsx
- src/components/music/form/InstrumentSelect.tsx
- src/components/music/form/InstrumentSelectButton.tsx
- src/components/music/form/NoiseMacroEditorForm.tsx
- src/components/music/form/OctaveOffsetSelect.tsx
- src/components/music/form/OctaveOffsetSelectButton.tsx
- src/components/music/form/PitchSelect.tsx
- src/components/music/form/SweepTimeSelect.tsx
- src/components/music/form/TrackerStepSelect.tsx
- src/components/music/form/TrackerStepSelectButton.tsx
- src/components/music/form/WaveEditorForm.tsx
- src/components/music/form/subpattern/InstrumentSubpatternScript.tsx
- src/components/music/form/subpattern/InstrumentSubpatternTracker.tsx
- src/components/music/form/subpattern/helpers.ts
- src/components/music/form/subpattern/style.ts
- src/components/music/piano/PianoRollSequenceBar.tsx
- src/components/music/piano/PianoRollSustainOverlay.tsx
- src/components/music/piano/SongPianoRoll.tsx
- src/components/music/piano/helpers.ts
- src/components/music/piano/style.ts
- src/components/music/piano/types.ts
- src/components/music/sequence/SequenceEditor.tsx
- src/components/music/sequence/style.tsx
- src/components/music/toolbar/SongContextBar.tsx
- src/components/music/toolbar/SongEditorToolsPanel.tsx
- src/components/music/tracker/SongTracker.tsx
- src/components/music/tracker/SongTrackerPattern.tsx
- src/components/music/tracker/TrackerHeaderCell.tsx
- src/components/music/tracker/TrackerKeyboard.tsx
- src/components/music/tracker/helpers.ts
- src/components/music/tracker/style.ts
- src/components/ui/form/SelectButton.tsx
- src/shared/lib/uge/mod2uge/import.ts
- src/shared/lib/uge/song.ts
- src/shared/lib/uge/types.ts
- src/shared/lib/uge/ugeHelper.ts
- src/shared/lib/uge/ugiHelper.ts
- src/store/features/tracker/trackerState.ts
- src/store/features/trackerDocument/trackerDocumentHelpers.ts
- src/store/features/trackerDocument/trackerDocumentMiddleware.ts
- src/store/features/trackerDocument/trackerDocumentState.ts
- test/components/music/piano/helpers.test.ts
- test/components/music/tracker/helpers.test.ts
- test/data/music/sparse.uge
- test/renderer/lib/uge/song_template_v5.uge
- test/renderer/lib/uge/song_template_v6.uge
- test/renderer/lib/uge/ugeHelper.test.js
- test/shared/lib/uge/song.test.ts
- test/shared/lib/uge/ugeHelper.test.ts
- test/store/features/trackerDocument/trackerDocumentMiddleware.test.ts
- test/uge/mod2uge.test.ts
- test/uge/ugiHelper.test.ts

</details>



The Music Editor in GB Studio is a specialized component for creating and editing chiptune music for Game Boy games. It supports the UGE (Universal Game Boy Engine) music format and provides both tracker-style and piano roll interfaces for music composition tailored to the Game Boy's sound hardware capabilities.

For information about runtime audio playback, note previews, and binjgb WebAssembly emulator integration, see [Music Playback & Emulation](#5.1.1).
For information about implementing sound effects in your game, see [Sound Effects](#5.2).

## Overview

The Music Editor provides two main interaction views managed by `trackerState` (`[src/store/features/tracker/trackerState.ts:75-126]()`):

1. **Tracker View (`SongTracker`)**: A traditional music tracker interface implemented in `[src/components/music/tracker/SongTracker.tsx:73-110]()` featuring a grid of notes, instruments, and effects.
2. **Piano Roll View (`SongPianoRoll`)**: A visual piano-roll interface implemented in `[src/components/music/piano/SongPianoRoll.tsx:94-115]()` allowing intuitive note placement, dragging, and duration adjustments.

Both views operate on the same underlying song document schema, allowing seamless switching between editing paradigms using tools provided in `SongEditorToolsPanel` (`[src/components/music/toolbar/SongEditorToolsPanel.tsx:87-155]()`).

```mermaid
graph TB
    subgraph "Music Editor Architecture"
        direction TB
        MusicWebApp["StandaloneMusicPage\n[StandaloneMusicPage.tsx]"]
        Tools["SongEditorToolsPanel\n[SongEditorToolsPanel.tsx]"]
        Tracker["SongTracker\n[SongTracker.tsx]"]
        Piano["SongPianoRoll\n[SongPianoRoll.tsx]"]
        DocSlice["trackerDocumentState\n[trackerDocumentState.ts]"]
        TrackerState["trackerState\n[trackerState.ts]"]
    end

    MusicWebApp --> Tools
    MusicWebApp --> Tracker
    MusicWebApp --> Piano
    Tools --> TrackerState
    Tracker --> TrackerState
    Tracker --> DocSlice
    Piano --> TrackerState
    Piano --> DocSlice

    class Tracker,Piano,DocSlice,TrackerState highlight
```

Sources:
- [src/components/music/tracker/SongTracker.tsx:73-110]()
- [src/components/music/piano/SongPianoRoll.tsx:94-115]()
- [src/apps/gbs-music-web/components/StandaloneMusicPage.tsx:92-125]()
- [src/store/features/tracker/trackerState.ts:75-126]()
- [src/store/features/trackerDocument/trackerDocumentState.ts:40-51]()

## Tracker State and Document Slices

The Music Editor separates UI state from document data by splitting state management into two distinct Redux slices:

1. **`trackerState` (`[src/store/features/tracker/trackerState.ts:75-126]()`)**: Manages UI state such as the active `view` (`"tracker"` or `"roll"`), active editing `tool` (`"pencil"`, `"eraser"`, `"selection"`), current octave offset, selection rectangles, channel muting status (`channelStatus`), and playback coordinates (`playbackSequence`, `playbackRow`).
2. **`trackerDocumentState` (`[src/store/features/trackerDocument/trackerDocumentState.ts:40-51]()`)**: Manages the core `Song` object structure (sequence arrays, pattern data, and instrument definitions), tracking modifications and coordinating file operations.

Changes to the tracker document trigger validation and persistence middleware (`[src/store/features/trackerDocument/trackerDocumentMiddleware.ts:47-90]()`), which intercepts navigation or song-switching actions to prompt users regarding unsaved changes (`[src/store/features/trackerDocument/trackerDocumentMiddleware.ts:18-43]()`).

```mermaid
graph TD
    subgraph "State Management Layer"
        Store["Redux Store"]
        TS["trackerState\n[trackerState.ts]"]
        TDS["trackerDocumentState\n[trackerDocumentState.ts]"]
        Middleware["trackerMiddleware\n[trackerDocumentMiddleware.ts]"]
    end

    Store --> TS
    Store --> TDS
    TDS --> Middleware
    Middleware --> |"Check Unsaved Changes"| API["API.dialog.confirmUnsavedChangesTrackerDialog"]
    Middleware --> |"Save UGE"| SaveAction["saveSongFile()"]

    class TS,TDS,Middleware highlight
```

Sources:
- [src/store/features/tracker/trackerState.ts:75-126]()
- [src/store/features/trackerDocument/trackerDocumentState.ts:40-51]()
- [src/store/features/trackerDocument/trackerDocumentMiddleware.ts:47-90]()

## UGE File Handling

Songs in GB Studio are represented as Universal Game Boy Engine (`.uge`) files. The `trackerDocumentState` slice provides asynchronous thunks for loading, creating, and saving song files through renderer API bindings (`[src/store/features/trackerDocument/trackerDocumentState.ts:64-106]()`).

- **`loadSongFile`**: Asynchronously calls `API.tracker.loadUGEFile(path)` to parse a UGE file into a Redux-compatible `Song` model (`[src/store/features/trackerDocument/trackerDocumentState.ts:81-87]()`).
- **`saveSongFile`**: Retrieves the active `Song` from the current store tree and serializes it to disk via `API.tracker.saveUGEFile(song)` (`[src/store/features/trackerDocument/trackerDocumentState.ts:89-106]()`).
- **`addNewSongFile`**: Initializes a fresh UGE template asset (`[src/store/features/trackerDocument/trackerDocumentState.ts:64-79]()`).

Sources:
- [src/store/features/trackerDocument/trackerDocumentState.ts:64-106]()

## Instruments and Subpatterns

The editor supports three distinct instrument types mapped to Game Boy audio channels: **Duty Instruments**, **Wave Instruments**, and **Noise Instruments** (`[src/store/features/trackerDocument/trackerDocumentState.ts:128-216]()`). 

Users can modify instrument properties (such as duty cycles, volume envelopes, wave table data, and polynomial counters) or configure subpatterns for arpeggios and effect macros directly from inspector panes (`[src/apps/gbs-music-web/components/StandaloneMusicPage.tsx:18-35]()`). Reducers like `editDutyInstrument`, `editWaveInstrument`, and `editNoiseInstrument` update specific properties within the loaded `Song` entity (`[src/store/features/trackerDocument/trackerDocumentState.ts:128-216]()`).

Sources:
- [src/store/features/trackerDocument/trackerDocumentState.ts:128-216]()
- [src/apps/gbs-music-web/components/StandaloneMusicPage.tsx:18-35]()

## Music Playback & Emulation

For detailed documentation on how playback is coordinated, note preview synthesis, and how the editor integrates with the `binjgb` WebAssembly Game Boy emulator, see [Music Playback & Emulation](#5.1.1).

Sources:
- [src/components/music/SongTracker.tsx:73-90]()
- [src/components/music/SongPianoRoll.tsx:94-110]()

---

# Page: Music Playback & Emulation

# Music Playback & Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .prettierignore
- appData/wasm/binjgb/binjgb.js
- appData/wasm/binjgb/binjgb.wasm
- src/apps/gbs-music-web/components/MusicWebInstrumentsPane.tsx
- src/apps/gbs-music-web/components/ui/MobileOverlay.tsx
- src/apps/gbs-music-web/components/ui/style.ts
- src/apps/shared/webpack.rules.js
- src/components/forms/SoundEffectSelect.tsx
- src/components/music/UgePlayer.tsx
- src/components/music/form/InstrumentTester.tsx
- src/components/music/helpers/compiler.ts
- src/components/music/helpers/emulator.ts
- src/components/music/helpers/musicSession.ts
- src/components/music/helpers/notePreview.ts
- src/components/music/helpers/player.ts
- src/components/music/helpers/storage.ts
- src/components/music/hooks/useMusicNotePreview.ts
- src/lib/README.md
- src/lib/types/asset-source.d.ts
- src/renderer/lib/README.md
- src/shared/lib/README.md
- src/shared/lib/music/types.ts
- src/store/features/electron/electronActions.ts
- src/store/features/soundfx/soundfxActions.ts

</details>



### Purpose and Scope
This document details the technical architecture of music playback and Game Boy hardware emulation within GB Studio's music editor environment. It covers the `binjgb` WebAssembly (WASM) integration, the `EmulatorController` wrapper, the `MusicSession` communication layer, the player runtime orchestration (`player.ts`), and the real-time note preview subsystem (`notePreview.ts`, `useMusicNotePreview.ts`).

---

## 1. Core Architecture & Component Mapping

The music playback system bridges the Redux-driven tracker UI with a headless Game Boy execution environment running inside a WebAssembly container (`binjgb`). Audio rendering, song sequencing, channel muting, and instrument previews are handled by coordinated modules across the renderer and audio worker layers.

```mermaid
title "MusicPlaybackArchitecture"
graph TD
    subgraph "React UI Layer"
        UgePlayer["UgePlayer.tsx"]
        InstrumentTester["InstrumentTester.tsx"]
        NotePreviewHook["useMusicNotePreview.ts"]
    end

    subgraph "IPC & Session Layer"
        NotePreviewHelpers["notePreview.ts"]
        MusicSession["musicSession.ts"]
    end

    subgraph "Player & Emulation Runtime"
        Player["player.ts"]
        Emulator["emulator.ts"]
        WasmModule["binjgb.wasm / binjgb.js"]
    end

    UgePlayer -->|"API.music.openMusic"| MusicSession
    InstrumentTester -->|"playPreview"| NotePreviewHook
    NotePreviewHook -->|"playDuty/Wave/Noise"| NotePreviewHelpers
    NotePreviewHelpers -->|"sendToMusicWindow (preview)"| MusicSession
    MusicSession -->|"player.play / player.loadSong"| Player
    Player -->|"emulator.step"| Emulator
    Emulator -->|"Binjgb module calls"| WasmModule
```

**Sources:**
- `src/components/music/UgePlayer.tsx:21-101`
- `src/components/music/helpers/musicSession.ts:22-321`
- `src/components/music/helpers/player.ts:1-244`
- `src/components/music/helpers/emulator.ts:1-309`
- `src/components/music/helpers/notePreview.ts:1-58`
- `src/components/music/hooks/useMusicNotePreview.ts:1-122`
- `src/components/music/form/InstrumentTester.tsx:53-204`

---

## 2. The `binjgb` WebAssembly Emulator Integration

GB Studio embeds the `binjgb` Game Boy emulator compiled to WebAssembly (`binjgb.wasm`) to emulate the DMG sound chip (APU) registers precisely (`hUGETracker` player ROM execution).

### Emulator Controller (`emulator.ts`)
The `createEmulator` function instantiates an `EmulatorController` object that manages the WebAssembly memory heap, lifecycle hooks, and Web Audio API streaming [src/components/music/helpers/emulator.ts:93-309]:

- **Initialization & Memory Allocation**: `init(romData: Uint8Array)` calculates required ROM alignment sizes, allocates a buffer block via `Module._malloc`, copies the ROM into the WebAssembly heap (`Module.HEAP8`), and invokes `Module._emulator_new_simple(...)` [src/components/music/helpers/emulator.ts:170-194].
- **Audio Buffer Streaming**: Audio is pulled from the emulator using `Module._get_audio_buffer_ptr` and `Module._get_audio_buffer_capacity` with an `audioBufferSize` of `2048` samples [src/components/music/helpers/emulator.ts:61-61, 218-222]. Left and right channels are extracted into `Float32Array` buffers and scheduled through an `AudioContext` graph connected to a `masterGain` node [src/components/music/helpers/emulator.ts:63-65, 225-231].
- **Tone & Metronome Support**: The emulator controller provides fallback tone generation (`playTone`) using native `OscillatorNode` and `GainNode` instances for metronome clicks and standalone sound effect tests [src/components/music/helpers/emulator.ts:136-162].
- **Channel Control**: Individual APU channels (Duty 1, Duty 2, Wave, Noise) can be dynamically muted or unmuted via `_set_audio_channel_mute` [src/components/music/helpers/emulator.ts:22-26, 43-43].

```mermaid
title "EmulatorDataFlow"
sequenceDiagram
    participant Player as player.ts
    participant EmuCtrl as emulator.ts (EmulatorController)
    participant Wasm as binjgb.wasm (Module)
    participant Audio as Web Audio API (AudioContext)

    Player->>EmuCtrl: step("run") / step("frame")
    EmuCtrl->>Wasm: _emulator_run_until_f64()
    Wasm-->>EmuCtrl: APU audio registers updated
    EmuCtrl->>Wasm: _get_audio_buffer_ptr()
    Wasm-->>EmuCtrl: Uint8Array PCM audio data
    EmuCtrl->>EmuCtrl: Convert to Float32Array (Channel 0 & 1)
    EmuCtrl->>Audio: Schedule AudioBufferSourceNode
    Audio-->>Speaker: Hardware audio output
```

**Sources:**
- `src/components/music/helpers/emulator.ts:1-309`
- `appData/wasm/binjgb/binjgb.wasm:1-343`

---

## 3. Music Session Protocol & IPC Data Flow

The music editor utilizes a session abstraction (`musicSession.ts`) to manage asynchronous commands between UI views and the underlying audio player runtime.

### Packet Handling (`musicSession.ts`)
The `createMusicSession` factory exposes `open`, `send`, and `subscribe` methods [src/components/music/helpers/musicSession.ts:16-20]. Incoming `MusicDataPacket` actions are processed sequentially:
- `load-song`: Resets the player, loads the incoming `Song` structure, and sets initial playback positions [src/components/music/helpers/musicSession.ts:54-75].
- `play`: Configures metronome status, reset points, and starts tracker playback [src/components/music/helpers/musicSession.ts:79-103].
- `preview`: Dynamically constructs a single-pattern temporary `Song` containing the specific duty, wave, or noise instrument parameters and triggers a note preview [src/components/music/helpers/musicSession.ts:153-198].
- `export-song`: Renders the song into WAV, MP3, or FLAC formats using external encoding modules [src/components/music/helpers/musicSession.ts:199-220].

### Player Runtime (`player.ts`)
The core player (`player.ts`) compiles a specialized driver ROM containing `hUGE` tracker routines and runs a continuous 64Hz `setInterval` step loop to advance the emulator state [src/components/music/helpers/player.ts:152-210]. It manages stereo channel muting/soloing arrays and synchronization callbacks (`onIntervalCallback`) for UI row/sequence tracking [src/components/music/helpers/player.ts:28-33, 59-80, 212-243].

**Sources:**
- `src/components/music/helpers/musicSession.ts:1-321`
- `src/components/music/helpers/player.ts:1-244`
- `src/components/music/UgePlayer.tsx:21-101`
- `src/shared/lib/music/types.ts:1-130`

---

## 4. Note Preview Subsystem

When users interact with the piano roll, tracker grid, or instrument testing panels, the note preview subsystem instantly synthesizes audio feedback without disrupting main song playback.

### Implementation Stack
1. **Instrument Testers & UI Hooks**: `InstrumentTester` and `useMusicNotePreview` watch for parameter modifications or explicit note trigger events [src/components/music/form/InstrumentTester.tsx:53-204, src/components/music/hooks/useMusicNotePreview.ts:102-121].
2. **Throttling**: `playMusicNotePreviewThrottled` applies a 100ms throttle limit with leading and trailing execution edges to prevent audio buffer saturation during rapid editing [src/components/music/hooks/useMusicNotePreview.ts:26-100].
3. **Dispatch Helpers (`notePreview.ts`)**: Depending on the active channel type (Duty 0/1, Wave 2, Noise 3), specific preview dispatch functions (`playDutyNotePreview`, `playWaveNotePreview`, `playNoiseNotePreview`) package the instrument descriptor, frequency/note data, effect codes (`effectCode`, `effectParam`), and dispatch the payload across the IPC/session bridge [src/components/music/helpers/notePreview.ts:1-58].

```mermaid
title "NotePreviewPipeline"
graph LR
    UserAction["User Clicks Note / Test Button"] --> Hook["useMusicNotePreview.ts"]
    Hook --> Throttle["Throttled Preview Scheduler (100ms)"]
    Throttle --> NotePreview["notePreview.ts helpers"]
    NotePreview --> IPC["API.music.sendToMusicWindow"]
    IPC --> MusicSession["musicSession.ts (action: preview)"]
    MusicSession --> PreviewSong["Construct Temporary previewSong"]
    PreviewSong --> Player["player.playPreview()"]
    Player --> PreviewEmu["previewEmulator (binjgb)"]
```

**Sources:**
- `src/components/music/helpers/notePreview.ts:1-58`
- `src/components/music/hooks/useMusicNotePreview.ts:1-122`
- `src/components/music/form/InstrumentTester.tsx:53-204`
- `src/components/music/helpers/player.ts:1-244`

---

# Page: Sound Effects

# Sound Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/forms/MovementTypeSelect.tsx
- src/components/forms/PrioritySelect.tsx
- src/components/images/ImageNavigator.tsx
- src/components/music/navigator/SongNavigatorPane.tsx
- src/components/palettes/PaletteNavigator.tsx
- src/components/sounds/SoundNavigator.tsx
- src/components/sprites/navigator/SpriteAnimationNavigatorPane.tsx
- src/components/sprites/navigator/SpriteNavigatorPane.tsx
- src/lib/compiler/sounds/compileFXHammer.ts
- src/lib/compiler/sounds/compileSound.ts
- src/lib/compiler/sounds/compileVGM.ts
- src/lib/compiler/sounds/compileWav.ts
- src/lib/events/eventSoundPlayEffect.js
- src/store/features/editor/hooks/useNavigatorSearch.ts
- test/components/music/navigator/SongNavigatorPane.test.tsx
- test/events/eventSoundPlayEffect.test.js

</details>



This document details the sound effect assets, compilation pipelines (FXHammer, VGM, WAV), and sound playback actions in GB Studio. The system supports built-in synthesized effects (beeps, tones, crashes) as well as imported custom sound formats tailored to Game Boy hardware capabilities.

For information about music playback and composition, see [Music Editor](#5.1).

## Overview of the Sound Effects System

GB Studio provides multiple mechanisms for audio feedback through its sound effect system. Sound effects can be triggered via script events, player actions, or UI interactions. The compiler translates custom assets and script parameters into Game Boy-compatible code, while the runtime/emulator handles live playback.

```mermaid
flowchart TD
    A["GameEvents"] --> B["eventSoundPlayEffect.js"]
    C["SoundNavigator.tsx"] --> D["Project Assets"]
    
    B --> E["compileSound.ts"]
    
    E --> F["compileWav.ts"]
    E --> G["compileVGM.ts"]
    E --> H["compileFXHammer.ts"]
    
    F --> I["Game Boy Audio Hardware"]
    G --> I
    H --> I
```

Sources:
- [src/lib/events/eventSoundPlayEffect.js:109-145]()
- [src/lib/compiler/sounds/compileSound.ts:51-72]()
- [src/components/sounds/SoundNavigator.tsx:32-193]()

## Sound Effect Asset Compilation

Custom sound assets are processed during the ROM build pipeline via `compileSound` [src/lib/compiler/sounds/compileSound.ts:51](). Depending on the asset type (`wav`, `vgm`, or `fxhammer`), specialized compilers format the audio data into C source files and header definitions with appropriate banking and channel mute masks.

```mermaid
flowchart TD
    A["compileSound"] --> B{"sound.type"}
    B -->|"wav"| C["compileWav"]
    B -->|"vgm"| D["compileVGM"]
    B -->|"fxhammer"| E["compileFXHammer"]
    
    C --> F["8kHz 8-bit PCM Data"]
    D --> G["Register Write Stream"]
    E --> H["FX Hammer Bank Data"]
```

### WAV Compilation (`compileWav`)
The WAV compiler (`compileWav.ts`) reads audio files using `wavefile`, enforces uncompressed 8-bit mono output at ~8kHz sample rates (resampling and channel-merging if necessary), and converts the PCM samples into packed byte arrays for Game Boy playback [src/lib/compiler/sounds/compileWav.ts:14-103]().

### VGM Compilation (`compileVGM`)
The VGM compiler (`compileVGM.ts`) processes `.vgm` or `.vgz` (gzipped) files. It validates version numbers (minimum version `0x161`), parses data streams for Game Boy-specific register writes (`0xb3`), handles delays, and constructs a stream of audio register configurations accompanied by a channel mute mask [src/lib/compiler/sounds/compileVGM.ts:28-220]().

### FX Hammer Compilation (`compileFXHammer`)
The FX Hammer compiler (`compileFXHammer.ts`) parses specialized `.fxh` or tracker sound banks containing up to 60 sound effects [src/lib/compiler/sounds/compileFXHammer.ts:172-236](). It iterates through each effect slot, compiles channel parameters (duty cycles, volumes, frequencies, panning), applies optimization flags, and outputs bank-switched data with individual mute masks.

Sources:
- [src/lib/compiler/sounds/compileSound.ts:1-72]()
- [src/lib/compiler/sounds/compileWav.ts:14-103]()
- [src/lib/compiler/sounds/compileVGM.ts:28-220]()
- [src/lib/compiler/sounds/compileFXHammer.ts:28-236]()

## Sound Effect Script Action (`EVENT_SOUND_PLAY_EFFECT`)

In the scripting system, sound effects are triggered using the `EVENT_SOUND_PLAY_EFFECT` definition (`src/lib/events/eventSoundPlayEffect.js`) [src/lib/events/eventSoundPlayEffect.js:3]().

```mermaid
classDiagram
    class EventSoundPlayEffect {
        +id: "EVENT_SOUND_PLAY_EFFECT"
        +fields: Array
        +compile(input, helpers)
    }
    
    class CompilationHelpers {
        +soundPlayBeep(pitch, frames, priority)
        +soundStartTone(period, frames, priority)
        +soundPlayCrash(frames, priority)
        +soundPlay(type, priority, effect)
        +waitScriptValue(value)
    }
    
    EventSoundPlayEffect --> CompilationHelpers: "Uses helpers during compilation"
```

The editor provides fields for selecting the sound type (`beep`, `tone`, `crash`, or custom sound effects), priority (`low`, `medium`, `high`), pitch, frequency, duration, wait flags, and effect indices [src/lib/events/eventSoundPlayEffect.js:6-107](). During compilation, the `compile` function evaluates the input parameters and emits the appropriate GBVM / helper calls (`soundPlayBeep`, `soundStartTone`, `soundPlayCrash`, or `soundPlay`), optionally inserting a `waitScriptValue` helper call if `wait` is enabled [src/lib/events/eventSoundPlayEffect.js:109-145]().

Sources:
- [src/lib/events/eventSoundPlayEffect.js:1-153]()

## Sound Navigator UI

The `SoundNavigator` component (`src/components/sounds/SoundNavigator.tsx`) manages the asset list for sound effects within the editor sidebar [src/components/sounds/SoundNavigator.tsx:32](). 

It supports:
- Hierarchical folder navigation via `buildAssetNavigatorItems` and `useToggleableList` [src/components/sounds/SoundNavigator.tsx:36-54]().
- Real-time search filtering using `useNavigatorSearch("sounds")` [src/components/sounds/SoundNavigator.tsx:45-49]().
- Inline renaming and context menus dispatching `projectActions.renameSoundAsset` and `projectActions.removeSoundAsset` [src/components/sounds/SoundNavigator.tsx:74-107]().

Sources:
- [src/components/sounds/SoundNavigator.tsx:1-194]()

---

# Page: Backgrounds & Tilesets

# Backgrounds & Tilesets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/world/entities/scenes/SceneInfo.tsx
- src/components/world/entities/scenes/SceneMetadata.tsx
- src/components/world/entities/scenes/SceneTitle.tsx
- src/components/world/entities/scenes/hooks/useSceneLabelOffsets.ts
- src/components/world/inspector/scenes/tilemap/SceneTilemapInfoPane.tsx
- src/components/world/inspector/scenes/tilemap/SceneTilemapPalettePane.tsx
- src/lib/compiler/compileImages.ts
- src/lib/compiler/compileSceneTilemaps.ts
- src/lib/helpers/validation.ts
- src/lib/sprites/readSpriteData.ts
- src/lib/tiles/readFileToTiles.ts
- src/renderer/lib/sprites/detect.ts
- src/shared/lib/resources/compression.ts
- src/shared/lib/sprites/spriteData.ts
- src/shared/lib/tiles/indexedImage.ts
- src/shared/lib/tiles/sceneTilemapData.ts
- src/shared/lib/tiles/tileData.ts
- src/store/features/assets/assetsMiddleware.ts
- src/store/features/assets/assetsState.ts
- src/store/features/entities/reducers/projectLifecycleReducers.ts
- src/store/features/entities/reducers/scenesReducers.ts
- src/store/features/entities/reducers/tilesetsReducers.ts
- test/compiler/_files/assets/sprites/box_16px.png
- test/compiler/_files/assets/sprites/box_16px_mirror.png
- test/compiler/_files/assets/sprites/box_8px.png
- test/compiler/_files/assets/sprites/box_8x16px.png
- test/compiler/_files/assets/sprites/sprite_occlude.png
- test/compiler/compileImages.test.ts
- test/compiler/compileSceneTilemaps.test.ts
- test/compiler/sprites/compileSprites.test.ts
- test/components/world/SceneTilePalette.test.tsx
- test/resources/compression.test.ts
- test/shared/lib/tiles/sceneTilemapData.test.ts
- test/store/features/assets/assetsMiddleware.test.ts
- test/store/features/assets/assetsState.test.ts
- test/store/features/entities/reducers/projectLifecycleReducers.test.ts
- test/store/features/entities/reducers/scenesReducers.test.ts
- test/store/features/entities/reducers/tilesetsReducers.test.ts

</details>



This page describes the background and tileset system in GB Studio, including how background images are processed, how tilesets are created and managed, how scene tilemaps are structured and compiled, and how validation and editor tools interact with these asset pipelines. For sprite assets, see [Sprite Editor](#3.4).

## Overview & Architecture

Backgrounds in GB Studio comprise static visual worlds built from 8×8 pixel hardware tiles. Tilesets are collections of these unique tiles, allowing multiple scenes or backgrounds to share tile data and conserve Game Boy VRAM. 

The compilation and validation pipeline bridges high-level project assets (`Background` and `Tileset` resource definitions) into low-level Game Boy VRAM blocks, tilemaps, and attribute tables.

```mermaid
flowchart TB
    subgraph "Asset Pipeline"
        Background["Background Resource\n(`Background`)"]
        Tileset["Tileset Resource\n(`Tileset`)"]
    end

    subgraph "Compilation Functions"
        CompileImage["`compileImage()`\n(`src/lib/compiler/compileImages.ts`)"]
        CompileTilemap["`compileTilemapLayers()`\n(`src/lib/compiler/compileSceneTilemaps.ts`)"]
        ReadFileToIndexed["`readFileToIndexedImage()`\n(`lib/tiles/readFileToTiles.ts`)"]
        BuildImageData["`buildImageData()`\n(`src/lib/compiler/compileImages.ts`)"]
    end

    subgraph "Compiled Output"
        Precompiled["`PrecompiledBackgroundData` /\n`PrecompiledSceneTilemapData`"]
    end

    Background --> CompileImage
    Tileset --> CompileTilemap
    CompileImage --> ReadFileToIndexed
    CompileImage --> BuildImageData
    CompileTilemap --> Precompiled
    BuildImageData --> Precompiled
```

Sources: [src/lib/compiler/compileImages.ts:1-420](), [src/lib/compiler/compileSceneTilemaps.ts:1-264]()

## Asset Structures & Redux State

Tilesets and background resources are managed via Redux entities and slices. When tileset assets are loaded (`loadTileset`), their dimensions are checked against detected image properties, and underlying grid arrays (`tileCollisions`, `tileColors`, and `autotiles`) are resized or updated [src/store/features/entities/reducers/tilesetsReducers.ts:55-82]().

Scenes support two rendering structures: traditional background-based scenes and layered tilemap scenes. When tilemap layers are enabled (`setTilemapLayersEnabled`), a `tilemap` object is initialized with layer arrays, dimensions matching the scene width and height, and color attribute grids [src/store/features/entities/reducers/scenesReducers.ts:141-154]().

```mermaid
flowchart LR
    subgraph "Store State"
        Scene["`SceneNormalized`\n(`src/store/features/entities/reducers/scenesReducers.ts`)"]
        Tilesets["`Tileset` Registry\n(`src/store/features/entities/reducers/tilesetsReducers.ts`)"]
    end

    subgraph "Tilemap Data Helpers (`shared/lib/tiles/sceneTilemapData.ts`)"
        BuildLookup["`buildSceneTilesetLookup()`"]
        EncodeRef["`encodeSceneTileRef()`"]
        DecodeRef["`decodeSceneTileRef()`"]
        ResolveAutotiles["`resolveSceneAutotiles()`"]
    end

    Scene --> BuildLookup
    Tilesets --> BuildLookup
    BuildLookup --> DecodeRef
    EncodeRef --> DecodeRef
    Scene --> ResolveAutotiles
```

Sources: [src/shared/lib/tiles/sceneTilemapData.ts:1-761](), [src/store/features/entities/reducers/scenesReducers.ts:1-2339](), [src/store/features/entities/reducers/tilesetsReducers.ts:1-433]()

## Image & Tileset Compilation Pipeline

Background images are compiled via `compileImage` in `src/lib/compiler/compileImages.ts`, which handles monochrome, auto-colored, and auto-colored with DMG override modes [src/lib/compiler/compileImages.ts:128-194](). 

Key steps in `compileImage`:
1. **Color Extraction & Mode Resolution**: Determines whether to parse palettes using `readFileToPalettes`, `readFileToPalettesUsingTiles`, or fallback to manual indexing (`readFileToIndexedImage`) [src/lib/compiler/compileImages.ts:161-193]().
2. **Tile Flipping**: If CGB tile flipping is enabled (`autoTileFlipEnabled` or image overrides), `autoFlipTiles` optimizes unique tile counts by mirroring tiles [src/lib/compiler/compileImages.ts:112-118]().
3. **Common Tileset Integration**: Appends shared tileset data (`readCommonTileset`) to the background's tile set [src/lib/compiler/compileImages.ts:70-80]().

For multi-layer tilemap scenes, `compileTilemapLayers` processes layers by flattening them via `flattenTilemapLayers`, mapping tile references through `buildSceneTilesetLookup`, and allocating VRAM targets depending on whether CGB color-only mode (`imageTileAllocationColorOnly`) or default allocation (`imageTileAllocationDefault`) is active [src/lib/compiler/compileSceneTilemaps.ts:59-200]().

Sources: [src/lib/compiler/compileImages.ts:1-420](), [src/lib/compiler/compileSceneTilemaps.ts:1-264]()

## Tile Data & Lookup Helpers

Scene tilemaps encode references across multiple external tilesets rather than a single monolithic sheet. The module `src/shared/lib/tiles/sceneTilemapData.ts` provides encoding and decoding routines:
- `encodeSceneTileRef(offset, tileIndex)`: Encodes a tile's absolute offset and local index into a packed numeric reference [src/shared/lib/tiles/sceneTilemapData.ts:1-86]().
- `buildSceneTilesetLookup(tilemap)`: Constructs a `SceneTilesetLookup` index containing entry boundaries and offset ranges for each tileset referenced in a scene [src/shared/lib/tiles/sceneTilemapData.ts:71-92]().
- `resolveSceneAutotiles`: Evaluates 2x2 and 9-slice autotile rules based on neighbor connectivity masks (`AUTOTILE_VARIANT_MASKS` and `AUTOTILE_MASK_TO_VARIANT`) [src/shared/lib/tiles/sceneTilemapData.ts:97-183]().

Sources: [src/shared/lib/tiles/sceneTilemapData.ts:1-761](), [test/shared/lib/tiles/sceneTilemapData.test.ts:1-234]()

## Validation & Asset Middleware

Backgrounds and scene tilemaps are validated prior to build or during editing via helper functions in `src/lib/helpers/validation.ts`:
- `getBackgroundInfo`: Invokes `compileImage` inside a try/catch block, collecting any warnings (such as excess auto-palettes or tile overflows) and returning `BackgroundInfo` containing tile counts and attribute maps [src/lib/helpers/validation.ts:23-64]().
- `getSceneTilemapInfo`: Compiles scene tilemaps using `compileSceneTilemaps` to verify tile budget limits [src/lib/helpers/validation.ts:71-96]().

These checks are driven by Redux middleware (`src/store/features/assets/assetsMiddleware.ts`), which debounces asset information requests and caches results to prevent redundant image parsing [test/store/features/assets/assetsMiddleware.test.ts:16-53]().

Sources: [src/lib/helpers/validation.ts:1-96](), [test/store/features/assets/assetsMiddleware.test.ts:1-241]()

## Editor UI Components

The visual editing of tilesets and tilemaps is managed through components such as `SceneTilemapPalettePane` (`src/components/world/inspector/scenes/tilemap/SceneTilemapPalettePane.tsx`). 

Key UI capabilities include:
- **Tileset Selection**: Integrates `TilesetSelect` to switch between project tilesets [src/components/world/inspector/scenes/tilemap/SceneTilemapPalettePane.tsx:23]().
- **Painting & Tool Modes**: Supports brush painting, erasing, priority tile toggling, and collision editing tabs [src/components/world/inspector/scenes/tilemap/SceneTilemapPalettePane.tsx:205-216]().
- **Autotile Overlays**: Renders specialized autotile selections and unset default overlays (`TilesetUnsetDefaultsOverlay`) for rapid scene construction [src/components/world/inspector/scenes/tilemap/SceneTilemapPalettePane.tsx:50-55]().

Sources: [src/components/world/inspector/scenes/tilemap/SceneTilemapPalettePane.tsx:1-923](), [test/components/world/SceneTilePalette.test.tsx:1-240]()

---

# Page: Palettes & Color

# Palettes & Color

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/forms/AnimationStateSelect.tsx
- src/components/forms/AutoTileFlipSelect.tsx
- src/components/forms/AvatarSelect.tsx
- src/components/forms/BackgroundSelect.tsx
- src/components/forms/BackgroundSelectButton.tsx
- src/components/forms/ColorCorrectionSelect.tsx
- src/components/forms/ColorModeOverrideSelect.tsx
- src/components/forms/ColorModeSelect.tsx
- src/components/forms/ColorSlider.tsx
- src/components/forms/ConstantSelect.tsx
- src/components/forms/CustomPalettePicker.tsx
- src/components/forms/EmoteSelect.tsx
- src/components/forms/EngineFieldSelect.tsx
- src/components/forms/FontSelect.tsx
- src/components/forms/MusicSelect.tsx
- src/components/forms/ObjPaletteSelect.tsx
- src/components/forms/PaletteIndexSelect.tsx
- src/components/forms/PaletteSelect.tsx
- src/components/forms/PaletteSelectButton.tsx
- src/components/forms/SceneSelect.tsx
- src/components/forms/SceneTypeSelect.tsx
- src/components/forms/SpriteSheetSelect.tsx
- src/components/forms/SpriteSheetSelectButton.tsx
- src/components/forms/TilesetSelect.tsx
- src/components/palettes/PalettePage.tsx
- src/components/ui/form/Select.tsx
- src/lib/events/eventActorSetState.js
- src/store/features/entities/reducers/palettesReducers.ts
- test/components/forms/CustomPalettePicker.test.tsx
- test/store/features/entities/reducers/palettesReducers.test.ts

</details>



## Purpose and Scope
This page details the palette management and color systems in GB Studio. It covers how colors and palettes are defined, stored in Redux via palette reducers, rendered through specialized selection UI components, and customized using the `CustomPalettePicker` component with 5-bit Game Boy Color (GBC) color conversions. It also outlines the distinctions between DMG (Game Boy monochrome), CGB (Game Boy Color), and SGB (Super Game Boy) color modes.

Sources: `src/components/forms/CustomPalettePicker.tsx:1-40](), [src/components/forms/PaletteSelect.tsx:1-50](), [src/store/features/entities/reducers/palettesReducers.ts:1-30]()

---

## Color Modes & Game Boy Color Architecture
GB Studio projects support multiple hardware color profiles to target original monochrome and color Game Boy hardware:
- **Mono (DMG)**: Uses 4 shades of color derived from 2-bit values per pixel. Palettes map these indices to configurable or preset monochrome tones.
- **Color (CGB)**: Leverages native Game Boy Color palettes containing up to 8 background palette slots and 8 sprite palette slots, each consisting of 4 RGB555 colors (5 bits per red, green, blue channel).
- **Super Game Boy (SGB)**: Extends standard DMG palettes with custom SGB packet commands for border and color mapping.

Color options and settings are configured via specialized selection components like `ColorModeSelect.tsx` and `ColorCorrectionSelect.tsx`, ensuring assets validate against the target hardware constraints.

Sources: `src/components/forms/PaletteSelectButton.tsx:73-98](), [src/components/forms/PaletteIndexSelect.tsx:30-63]()

---

## Palette State Management & Reducers
Palettes are stored in the normalized entities state of the Redux store. The palette Redux slice manages creation, updates, deletion, and renaming of custom background and sprite palettes.

Key actions handled by `palettesReducers.ts` include:
- Adding new custom palettes with default Game Boy color sets (`#E8F8E0`, `#B0F088`, `#509878`, `#202850`).
- Updating individual color entries (colors 0 through 3) for a specific palette ID.
- Localising palettes for preview rendering and compilation context.

```mermaid
graph TD
  A["PaletteAction"] --> B["palettesReducers.ts"]
  B --> C["EntitiesState"]
  C --> D["PaletteEntityLookup"]
  C --> E["PaletteEntityList"]

  subgraph "Code Entities"
    B
    C
  end
```
Sources: `src/store/features/entities/reducers/palettesReducers.ts:1-60](), [src/components/palettes/PalettePage.tsx:1-20]()

---

## Palette Selection UI Components
GB Studio provides several UI controls to associate palettes with scenes, actors, and backgrounds:

- **`PaletteSelectButton`**: Renders a compact button displaying a `PaletteBlock` color preview. It includes an `alt` modifier shortcut that dispatches navigation actions to jump directly to the Palette editor section.
- **`PaletteSelect`**: A searchable dropdown component (`CreatableSelect`) that lists available palettes and provides an embedded edit button to pop up the `CustomPalettePicker`.
- **`PaletteIndexSelect`**: Allows selecting sprite palette indices (1-8) for entities, automatically resolving scene-specific or default sprite palette overrides.

```mermaid
graph TD
  PS["PaletteSelectButton.tsx"] --> PB["PaletteBlock.tsx"]
  PS --> PSel["PaletteSelect.tsx"]
  PSel --> CPP["CustomPalettePicker.tsx"]
  PIS["PaletteIndexSelect.tsx"] --> PSel

  subgraph "Code Space Components"
    PS
    PSel
    PIS
    CPP
  end
```
Sources: `src/components/forms/PaletteSelectButton.tsx:1-226](), [src/components/forms/PaletteSelect.tsx:1-128](), [src/components/forms/PaletteIndexSelect.tsx:18-120]()

---

## Custom Palette Picker & Color Conversions
The `CustomPalettePicker` component (`CustomPalettePicker.tsx`) allows users to visually configure individual colors within a 4-color palette. It provides tabs for **RGB**, **HSB**, and **Hex** inputs.

### 5-bit GBC Color Constraints
The Game Boy Color hardware natively stores colors using 15-bit RGB (5 bits per channel, values 0–31). The picker handles color clamping and conversion via helper functions:
- `rgb5BitToGBCHex`: Converts 5-bit integer components into Game Boy Color hex strings.
- `hex2GBChex`: Maps standard 24-bit web hex colors to the closest representable GBC 15-bit raw hex value.
- `HSVtoGBCHex`: Translates hue, saturation, and value slider parameters into valid GBC palette entries.

```mermaid
graph TD
  ColorInput["UserColorInput"] --> Picker["CustomPalettePicker.tsx"]
  Picker --> Conv["rgb5BitToGBCHex / hex2GBChex"]
  Conv --> Store["ReduxPaletteUpdateAction"]
  Store --> State["entitiesSelectors.ts"]

  subgraph "Code Entity Space"
    Picker
    Conv
    Store
  end
```
Sources: `src/components/forms/CustomPalettePicker.tsx:1-140](), [src/store/features/entities/entitiesSelectors.ts:1-50]()

---

# Page: Asset Loading Pipeline

# Asset Loading Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/assets/templatePreview/plugin.png
- src/components/world/entities/scenes/SceneInfo.tsx
- src/components/world/entities/scenes/SceneMetadata.tsx
- src/components/world/entities/scenes/SceneTitle.tsx
- src/lib/compiler/compileImages.ts
- src/lib/helpers/pngSize.ts
- src/lib/helpers/validation.ts
- src/lib/pluginManager/watchGlobalPlugins.ts
- src/lib/project/assets.ts
- src/lib/project/createProject.ts
- src/lib/project/loadAvatarData.ts
- src/lib/project/loadBackgroundData.ts
- src/lib/project/loadEmoteData.ts
- src/lib/project/loadEngineSchema.ts
- src/lib/project/loadFontData.ts
- src/lib/project/loadMusicData.ts
- src/lib/project/loadSoundData.ts
- src/lib/project/loadSpriteData.ts
- src/lib/project/loadTilesetData.ts
- src/lib/project/watchProject.ts
- src/lib/templates/templateManager.ts
- src/store/features/assets/assetsMiddleware.ts
- src/store/features/assets/assetsState.ts
- test/__mocks__/chokidar.js
- test/__mocks__/node-fetch.js
- test/compiler/compileImages.test.ts
- test/compiler/loadEngineSchema.test.ts
- test/lib/helpers/pngSize.test.ts
- test/lib/pluginManager/watchGlobalPlugins.test.ts
- test/lib/project/watchProject.test.ts
- test/project/createProject.test.ts
- test/store/features/assets/assetsMiddleware.test.ts
- test/store/features/assets/assetsState.test.ts

</details>



The Asset Loading Pipeline is responsible for discovering, parsing, validating, watching, and caching all game assets—including fonts, sprites, emotes, avatars, backgrounds, tilesets, music, and sound effects—across the project directory and loaded plugins. It bridges raw file system files with the Redux state tree and the compilation engine.

---

## 1. Asset Loaders & Parsers

GB Studio provides specialized loader functions for each asset type. These functions locate assets using glob patterns in both the core project directories (`assets/<type>/**`) and installed plugins (`plugins/*/**/<type>/**`), extract image dimensions using `pngSize`, compute file checksums and inodes for change detection, and parse accompanying sidecar JSON metadata files where applicable.

For instance, font loading [src/lib/project/loadFontData.ts:14-92]() reads a `.png` file along with an optional `.json` metadata file containing character mappings (`mapping` and `table`):

```ts
const loadFontData =
  (projectRoot: string) =>
  async (filename: string): Promise<FontResourceAsset | null> => {
    // Parses asset path and reads font resource metadata
    ...
  };
```

Similarly, sprite loading [src/lib/project/loadSpriteData.ts:16-77]() scans for sprite sheets, computes file checksums, records inode stats, and initializes default multi-movement animation state metadata structures.

```mermaid
graph TD
    sub5["loadAllFontData"] -->|glob| lf["loadFontData"]
    lf -->|pngSize| pr1["Font Resource Asset"]
    sub6["loadAllSpriteData"] -->|glob| ls["loadSpriteData"]
    ls -->|checksumFile| pr2["Sprite Resource Asset"]
    sub7["loadAllBackgroundData"] -->|glob| lb["loadBackgroundData"]
    lb -->|pngSize| pr3["Background Resource Asset"]
    sub8["loadAllEmoteData"] -->|glob| le["loadEmoteData"]
    le -->|pngSize| pr4["Emote Resource Asset"]
```

*Diagram 1: Core asset loaders mapping file paths to resource assets via helper modules.*

Sources:
- `src/lib/project/loadFontData.ts:14-116` [src/lib/project/loadFontData.ts:14-116]()
- `src/lib/project/loadSpriteData.ts:16-97` [src/lib/project/loadSpriteData.ts:16-97]()
- `src/lib/project/loadEmoteData.ts:12-40` [src/lib/project/loadEmoteData.ts:12-40]()
- `src/lib/project/loadBackgroundData.ts:16-61` [src/lib/project/loadBackgroundData.ts:16-61]()

---

## 2. Asset Validation & Compilation Helpers

Before assets are rendered or compiled, validation utilities analyze their tile usage and color distribution to detect constraints violations (e.g., exceeding background tile limits or unique palette counts). 

The validation module [src/lib/helpers/validation.ts:23-64]() executes `compileImage` [src/lib/compiler/compileImages.ts:128-138]() to extract tilemaps, attributes, and auto-generated palettes:

```ts
export const getBackgroundInfo = async (
  background: Background,
  commonTileset: TilesetAsset | undefined,
  is360: boolean,
  uiPalette: HexPalette | undefined,
  colorMode: ColorModeSetting,
  colorCorrection: ColorCorrectionSetting,
  autoTileFlipEnabled: boolean,
  projectPath: string,
): Promise<BackgroundInfo> => {
  ...
};
```

Scene tilemaps are similarly evaluated via `getSceneTilemapInfo` [src/lib/helpers/validation.ts:71-96]() to compute tile allocation requirements and report compilation warnings.

```mermaid
graph TD
    val["getBackgroundInfo"] -->|calls| ci["compileImage"]
    ci -->|reads PNG| rfi["readFileToIndexedImage"]
    ci -->|allocates tiles| alloc["imageTileAllocationDefault"]
    val -->|returns| info["BackgroundInfo with tile count & warnings"]
```

*Diagram 2: Background validation pipeline flow.*

Sources:
- `src/lib/helpers/validation.ts:23-96` [src/lib/helpers/validation.ts:23-96]()
- `src/lib/compiler/compileImages.ts:128-218` [src/lib/compiler/compileImages.ts:128-218]()

---

## 3. Asset Watching & File System Synchronization

File system monitoring is driven by `chokidar` through `watchProject.ts` [src/lib/project/watchProject.ts:7-31]() and `watchGlobalPlugins.ts` [src/lib/pluginManager/watchGlobalPlugins.ts:8-15](). These modules monitor specific asset folders (`assets/sprites`, `assets/backgrounds`, `assets/music`, `assets/sounds`, `assets/fonts`, `assets/avatars`, `assets/emotes`, `assets/tilesets`, `assets/ui`, `assets/sgb`) and trigger granular callbacks when files are added, changed, or unlinked.

```ts
const watchProject = (
  projectPath: string,
  callbacks: {
    onChangedSprite: WatchCallback;
    onChangedBackground: WatchCallback;
    onChangedUI: WatchCallback;
    onChangedMusic: WatchCallback;
    onChangedSound: WatchCallback;
    onChangedFont: WatchCallback;
    onChangedAvatar: WatchCallback;
    onChangedEmote: WatchCallback;
    onChangedTileset: WatchCallback;
    ...
  }
) => { ... }
```

Watchers implement stability thresholds (`awaitWriteFinish`) to prevent partial reads while assets are being saved or copied into the project tree.

Sources:
- `src/lib/project/watchProject.ts:7-215` [src/lib/project/watchProject.ts:7-215]()
- `src/lib/pluginManager/watchGlobalPlugins.ts:8-69` [src/lib/pluginManager/watchGlobalPlugins.ts:8-69]()

---

## 4. Redux Middleware & State Management

Asset metadata state is managed via custom Redux middleware [src/store/features/assets/assetsMiddleware.ts](). The middleware intercepts asset actions (such as `loadBackgroundAssetInfo` and `loadSceneTilemapAssetInfo`), debounces rapid re-computations [test/store/features/assets/assetsMiddleware.test.ts:16-53](), checks cached asset hashes, and dispatches updated asset info and warnings back into the Redux store.

```mermaid
graph TD
    act["Action: loadBackgroundAssetInfo"] --> mid["assetsMiddleware"]
    mid -->|checks cache| cache{"Hash valid & timestamp current?"}
    cache -->|No| val["getBackgroundInfo"]
    val -->|Dispatch| set["Action: setBackgroundAssetInfo"]
    cache -->|Yes| skip["Skip computation"]
```

*Diagram 3: Asset middleware caching and execution flow.*

Sources:
- `src/store/features/assets/assetsMiddleware.ts:1-150` [src/store/features/assets/assetsMiddleware.ts:1-150]()
- `test/store/features/assets/assetsMiddleware.test.ts:16-127` [test/store/features/assets/assetsMiddleware.test.ts:16-127]()

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- src/components/forms/AddReferenceMenu.tsx
- src/consts.ts
- src/lang/en.json
- src/lib/compiler/buildArtifactParsers.ts
- src/lib/compiler/buildMakeScript.ts
- src/lib/compiler/buildManifest.ts
- src/lib/compiler/buildModuleUsage.ts
- src/lib/compiler/compileData.ts
- src/lib/compiler/generateGBVMData.ts
- src/lib/compiler/makeBuild.ts
- src/lib/compiler/precompile/determineUsedAssets.ts
- src/shared/lib/compiler/memoryLayout.ts
- src/shared/lib/entities/entitiesHelpers.ts
- src/shared/lib/entities/entitiesTypes.ts
- src/shared/lib/resources/types.ts
- src/store/features/entities/entitiesState.ts
- src/store/features/settings/settingsState.ts
- test/compiler/_files/build-usage-example.o
- test/compiler/buildArtifactParsers.test.ts
- test/compiler/buildMakeScript.test.ts
- test/compiler/buildManifest.test.ts
- test/compiler/buildModuleUsage.test.ts
- test/compiler/compileData.test.ts
- test/compiler/generateGBVMData.test.ts
- test/dummydata.ts
- test/helpers/entitiesHelpers.test.ts
- test/resources/types.test.ts

</details>



Purpose and Scope: This parent page provides a high-level overview of how GB Studio transforms a game project into a functional Game Boy ROM. The compilation system coordinates asset precompilation, script generation via the Game Boy Virtual Machine (GBVM), memory layout allocation, and final ROM building. 

For deep technical details, see the child pages:
- [GB Compiler System](#6.1) — Detail `compileData`, GBVM data generation, bootstrap, prefab application and the make/eject build steps.
- [Script Compilation](#6.2) — Explain `ScriptBuilder`/`ScriptBuilderBase` GBVM emission, script values, RPN precompilation and entity event compilation.
- [Asset Compilation](#6.3) — Document used-asset determination, sprite/font/emote/tilemap compilation and VRAM/bank allocation.
- [Build Orchestration & ROM Usage](#6.4) — Detail `buildProject`/`buildWorker`/`buildRunner` threading, build manifests, artifact parsers and memory usage reporting.
- [Debugger](#6.5) — Document the in-app debugger: build log, script pane, VRAM/variables panes, GBVM grammar and resource links.

## Overview of the Compilation Process

The GB Studio compilation pipeline takes the normalized project state from Redux and processes it through a series of deterministic transformation phases. These include determining used assets [src/lib/compiler/precompile/determineUsedAssets.ts:41-51](), running precompilation passes, generating C/assembly structures [src/lib/compiler/compileData.ts](), and invoking the external toolchain to output final binaries.

```mermaid
flowchart TD
    subgraph "Project Resources"
        ProjectData["Project Data"] --> DetermineAssets["determineUsedAssets"]
    end

    subgraph "Precompilation & Generation"
        DetermineAssets --> CompileData["compileData"]
        CompileData --> PrecompileAssets["Backgrounds, Sprites, Fonts, Music"]
        PrecompileAssets --> ScriptCompilation["Entity & Script Compilation"]
        ScriptCompilation --> GBVMData["GBVM Data & C Headers"]
    end

    subgraph "Build & Linking"
        GBVMData --> BuildProject["buildProject / makeBuild"]
        BuildProject --> GBDK["GBDK Toolchain & Linker"]
        GBDK --> ROMFile["Game Boy ROM (.gb / .gbc)"]
    end
```

Sources:
- [src/lib/compiler/compileData.ts:1-142]()
- [src/lib/compiler/precompile/determineUsedAssets.ts:41-51]()

---

## Child Page Summaries

### 6.1 GB Compiler System
The core compiler coordinator (`compileData`) orchestrates the end-to-end translation of project structures into compilation targets. It applies entity prefabs (`applyPrefabs`), initializes bootstrap routines (`compileScriptEngineInit`), and drives the emission of low-level C files and headers. For details, see [GB Compiler System](#6.1).

Sources:
- [src/lib/compiler/compileData.ts:1-142]()
- [src/lib/compiler/applyPrefabs.ts]()

### 6.2 Script Compilation
The script subsystem translates high-level event blocks and math expressions into Game Boy Virtual Machine (GBVM) bytecode. `ScriptBuilder` and its base classes handle RPN expression precompilation, stack allocations, and target-specific entity event compilation. For details, see [Script Compilation](#6.2).

Sources:
- [src/lib/compiler/compileData.ts:7-7]()
- [src/shared/lib/scripts/walk.ts]()

### 6.3 Asset Compilation
Before code emission, the compiler executes an asset determination pass (`determineUsedAssets`) to prune unused resources. Assets like backgrounds, tilesets, sprites, fonts, and emotes are optimized, packed, and mapped to specific VRAM banks and memory slots. For details, see [Asset Compilation](#6.3).

Sources:
- [src/lib/compiler/precompile/determineUsedAssets.ts:41-51]()
- [src/lib/compiler/compileData.ts:231-236]()

### 6.4 Build Orchestration & ROM Usage
Build execution is managed across background worker threads (`buildWorker`, `buildRunner`, `buildProject`). This layer handles incremental build manifests, parses output artifacts, and tracks memory footprints across ROM banks and WRAM. For details, see [Build Orchestration & ROM Usage](#6.4).

Sources:
- [src/lib/compiler/buildManifest.ts]()
- [src/lib/compiler/buildArtifactParsers.ts]()

### 6.5 Debugger
The built-in debugger ties compilation symbols back to the live runtime. It provides inspection over script execution stacks, active VRAM tilemaps, variable scopes, and memory usage tabs. For details, see [Debugger](#6.5).

Sources:
- [CHANGELOG.md:28-31]()

---

# Page: GB Compiler System

# GB Compiler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- src/components/forms/AddReferenceMenu.tsx
- src/components/ui/hooks/use-flatlist-reparent-dnd.ts
- src/components/ui/hooks/use-restore-scroll.ts
- src/components/ui/hooks/use-save-scroll.ts
- src/components/ui/icons/Icons.tsx
- src/components/ui/lists/EntityListItem.tsx
- src/components/ui/lists/EntityListItemDnD.tsx
- src/components/ui/lists/FlatList.tsx
- src/components/ui/lists/FlatListOuterDropTarget.tsx
- src/components/ui/lists/SortableList.tsx
- src/components/ui/lists/style.ts
- src/consts.ts
- src/lang/en.json
- src/lib/compiler/applyPrefabs.ts
- src/lib/compiler/buildArtifactParsers.ts
- src/lib/compiler/buildMakeScript.ts
- src/lib/compiler/buildManifest.ts
- src/lib/compiler/buildModuleUsage.ts
- src/lib/compiler/compileBootstrap.ts
- src/lib/compiler/compileData.ts
- src/lib/compiler/generateGBVMData.ts
- src/lib/compiler/makeBuild.ts
- src/lib/compiler/precompile/determineUsedAssets.ts
- src/shared/lib/compiler/memoryLayout.ts
- src/shared/lib/entities/entitiesHelpers.ts
- src/shared/lib/entities/entitiesTypes.ts
- src/shared/lib/resources/types.ts
- src/store/features/entities/entitiesState.ts
- src/store/features/settings/settingsState.ts
- test/compiler/_files/build-usage-example.o
- test/compiler/buildArtifactParsers.test.ts
- test/compiler/buildMakeScript.test.ts
- test/compiler/buildManifest.test.ts
- test/compiler/buildModuleUsage.test.ts
- test/compiler/compileData.test.ts
- test/compiler/generateGBVMData.test.ts
- test/dummydata.ts
- test/helpers/entitiesHelpers.test.ts
- test/resources/types.test.ts

</details>



The GB Compiler System is the core module responsible for transforming a GB Studio project workspace into a deployable Game Boy ROM, web export, or Analogue Pocket build. This document details the end-to-end compilation orchestration via `compileData`, prefab expansion, GBVM data generation, engine bootstrap initialization, and the final make/eject build steps.

Sources: [src/lib/compiler/compileData.ts:1-136](), [src/lib/compiler/applyPrefabs.ts:1-50]()

---

## 1. Main Compilation Orchestrator (`compileData`)

The core entry point for project compilation is `compileData` (defined in `src/lib/compiler/compileData.ts`). It coordinates the entire build pipeline by reading the normalized project state, determining required assets, resolving prefabs, and compiling scenes, actors, triggers, assets, and scripts into GBVM structures.

```mermaid
flowchart TD
    subgraph "Compilation Pipeline"
        start([Start compileData]) --> applyPrefabs["applyPrefabs()"]
        applyPrefabs --> determineAssets["determineUsedAssets()"]
        determineAssets --> precompileAssets["Precompile Backgrounds, Sprites, Fonts, Emotes"]
        precompileAssets --> compileScripts["Compile Entity & Global Scripts"]
        compileScripts --> generateGBVM["Generate GBVM DataStructures"]
        generateGBVM --> makeBuild["makeBuild()"]
        makeBuild --> finish([ROM / Web / Pocket Output])
    end
    
    style compileData fill:none,stroke:#000,stroke-width:2px
```
Sources: [src/lib/compiler/compileData.ts:1-135](), [src/lib/compiler/applyPrefabs.ts:1-40]()

During execution, `compileData` performs these primary responsibilities:
1. **Prefab Resolution**: Calls `applyPrefabs` to inline and override prefab actor/trigger properties [src/lib/compiler/compileData.ts:135]().
2. **Asset Determination**: Executes `determineUsedAssets` to prune unused backgrounds, sprites, sound effects, tilesets, and fonts [src/lib/compiler/precompile/determineUsedAssets.ts:41-51]().
3. **Asset Precompilation**: Converts raw asset files (PNGs, WAVs, UGE tracker modules) into hardware-ready Game Boy tile data, tilemaps, and attributes.
4. **Script & GBVM Generation**: Invokes script builders and GBVM data generators to output C headers and source files.

Sources: [src/lib/compiler/compileData.ts:1-140](), [src/lib/compiler/precompile/determineUsedAssets.ts:35-75]()

---

## 2. Prefab Application (`applyPrefabs`)

Before assets are processed or scripts compiled, GB Studio resolves actor and trigger prefabs. The function `applyPrefabs` (located in `src/lib/compiler/applyPrefabs.ts`) takes the project resources and merges prefab base definitions with instance-specific overrides (`prefabScriptOverrides`).

```mermaid
flowchart LR
    projectResources["ProjectResources"] --> applyPrefabs["applyPrefabs()"]
    actorPrefabs["Actor Prefabs Lookup"] --> applyPrefabs
    triggerPrefabs["Trigger Prefabs Lookup"] --> applyPrefabs
    
    applyPrefabs --> resolvedActors["Resolved Actors with Inlined Scripts"]
    applyPrefabs --> resolvedTriggers["Resolved Triggers with Inlined Scripts"]
    
    style applyPrefabs fill:none,stroke:#000,stroke-width:2px
```
Sources: [src/lib/compiler/applyPrefabs.ts:1-60]()

- **Property Merging**: Non-positional properties (sprite sheets, palettes, movement speed, scripts) are inherited from the prefab definition.
- **Script Overrides**: Instance-level overrides stored in `prefabScriptOverrides` are applied over the base prefab script events.

Sources: [src/lib/compiler/applyPrefabs.ts:1-45]()

---

## 3. GBVM Data Generation & Bootstrap

Once assets and entities are prepared, `generateGBVMData.ts` and `compileBootstrap.ts` transform them into C structures and initialization routines consumable by GBDK.

```mermaid
flowchart TB
    subgraph DataGeneration ["generateGBVMData.ts"]
        compileScene["compileScene()"]
        compileBackground["compileBackground()"]
        compileSpriteSheet["compileSpriteSheet()"]
        compilePalette["compilePalette()"]
    end
    
    subgraph Bootstrap ["compileBootstrap.ts"]
        compileBootstrapInit["compileScriptEngineInit()"]
    end
    
    sceneData["Scene & Actor Entities"] --> compileScene
    backgroundData["Precompiled Backgrounds"] --> compileBackground
    spriteData["Precompiled Sprites"] --> compileSpriteSheet
    
    compileScene --> cOutput["C Struct Definitions (.c / .h)"]
    compileBackground --> cOutput
    compileSpriteSheet --> cOutput
    compileBootstrapInit --> cOutput
    
    style DataGeneration fill:none,stroke:#000,stroke-width:2px
    style Bootstrap fill:none,stroke:#000,stroke-width:2px
```
Sources: [src/lib/compiler/generateGBVMData.ts:100-155](), [src/lib/compiler/compileBootstrap.ts:1-50]()

### GBVM Data Generation (`generateGBVMData.ts`)
- **Scenes and Actors**: Maps actor coordinates, collision groups, and script pointers into `const struct actor_t` and `const struct scene_t` structures [src/lib/compiler/generateGBVMData.ts:142-147]().
- **Palettes**: Converts DMG and CGB color definitions into `const struct palette_t` arrays [src/lib/compiler/generateGBVMData.ts:149]().

### Bootstrap Initialization (`compileBootstrap.ts`)
- `compileScriptEngineInit` builds the startup initialization sequence executed when the Game Boy boots, configuring initial engine states, variable defaults, camera bounds, and starting scene hooks [src/lib/compiler/compileBootstrap.ts:1-60]().

Sources: [src/lib/compiler/generateGBVMData.ts:100-160](), [src/lib/compiler/compileBootstrap.ts:1-60]()

---

## 4. Make & Eject Build Steps

The final phase of compilation is handled by `makeBuild.ts`, which invokes GBDK toolchain binaries (`lcc`, `gbspack`) to build the ROM, or ejects web/engine project templates.

```mermaid
flowchart TD
    cFiles["Generated C & ASM Files"] --> makeBuild["makeBuild()"]
    makeBuild --> checkTools["Verify buildTools binaries"]
    checkTools --> lcc["Compile with LCC"]
    lcc --> gbspack["Pack Banks with gbspack"]
    gbspack --> link["Link ROM (.gb / .gbc)"]
    
    link --> outputs["Build Outputs"]
    outputs --> rom["ROM Output"]
    outputs --> web["Web Build Export"]
    outputs --> pocket["Analogue Pocket Build"]
    
    style makeBuild fill:none,stroke:#000,stroke-width:2px
```
Sources: [src/lib/compiler/makeBuild.ts:1-80]()

### Make Build Steps (`makeBuild.ts`)
1. **Tool Verification**: Ensures valid platform-specific binaries for rgbds and gbdk exist in `buildToolsRoot`.
2. **Compilation**: Invokes `lcc` to compile generated C source files and assemble ASM scripts into object files (`.o`).
3. **Bank Packing**: Uses `gbspack` to optimize code distribution across ROM memory banks according to size layouts.
4. **Linking**: Produces the final `.gb` or `.gbc` ROM image, alongside Web (`binjgb` web templates) and Analogue Pocket export bundles.

Sources: [src/lib/compiler/makeBuild.ts:1-95](), [src/consts.ts:25-30]()

---

# Page: Script Compilation

# Script Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jest.config.js
- src/components/forms/ValueSelect.tsx
- src/components/forms/VariableIndexInput.tsx
- src/components/forms/VariableIndexSelect.tsx
- src/components/forms/VariableSelect.tsx
- src/components/script/fields/ScriptEventFormInput.tsx
- src/components/ui/form/DialogueTextarea.tsx
- src/components/ui/form/MathTextarea.tsx
- src/components/world/inspector/scripts/CustomEventInspector.tsx
- src/lib/compiler/compileEntityEvents.ts
- src/lib/compiler/scriptBuilder/scriptBuilder.ts
- src/lib/compiler/scriptBuilder/scriptBuilderBase.ts
- src/lib/compiler/scriptBuilder/types.ts
- src/lib/events/eventLaunchProjectileSlot.js
- src/lib/scriptEventsHandlers/handlerCommon.ts
- src/lib/scriptEventsHandlers/handlerTypes.ts
- src/lib/scriptEventsHandlers/trustedHandler.ts
- src/lib/scriptEventsHandlers/untrustedHandler.ts
- src/shared/lib/rpn/helpers.ts
- src/shared/lib/rpn/shuntingYard.ts
- src/shared/lib/rpn/tokenizer.ts
- src/shared/lib/rpn/types.ts
- src/shared/lib/scriptValue/format.ts
- src/shared/lib/scriptValue/helpers.ts
- src/shared/lib/scriptValue/types.ts
- src/store/features/entities/reducers/customEventsReducers.ts
- test/__mocks__/styleMock.js
- test/compiler/scriptBuilder.test.ts
- test/components/forms/ValueSelect.test.tsx
- test/components/forms/VariableIndexSelect.test.tsx
- test/components/forms/VariableSelect.test.tsx
- test/helpers/rpn/shuntingYard.test.ts
- test/main/preload.test.ts
- test/scriptEventHandlers/handler-compare.test.ts
- test/scriptEventHandlers/handlers.test.ts
- test/scriptEventHandlers/handlersCommon.test.ts
- test/scriptValue/helpers.test.ts
- test/setup.ts
- test/store/features/entities/reducers/customEventsReducers.test.ts

</details>



This page details how GB Studio transforms visual scripts and expressions into executable Game Boy Virtual Machine (GBVM) code. It covers the core compiler classes `ScriptBuilder` and `ScriptBuilderBase`, the script value system, RPN precompilation, constant folding, and entity event compilation.

## 1. Overview & Architecture of Script Compilation

The script compilation infrastructure is split across two primary classes:
- `ScriptBuilderBase`: An abstract base class (`[src/lib/compiler/scriptBuilder/scriptBuilderBase.ts:101-184]`) responsible for low-level GBVM instruction emission, managing label counters, dependency tracking, local variable allocations, and header inclusions (`vm.i`, `data/game_globals.i`).
- `ScriptBuilder`: Extends `ScriptBuilderBase` (`[src/lib/compiler/scriptBuilder/scriptBuilder.ts:104-112]`) to provide a stable, high-level public API utilized by engine event plugins and compiler handlers (managing actors, custom events, movement, and script values).

```mermaid
flowchart TB
    subgraph NaturalLanguage["Natural Language Space"]
        VisualEvents["Visual Script Events\n(Actor Move, Display Text)"]
        ScriptValues["Infix Expressions & Variables"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CompileEntityEvents["compileEntityEvents.ts"]
        ScriptBuilderBase["ScriptBuilderBase\n(Low-level GBVM emission)"]
        ScriptBuilder["ScriptBuilder\n(High-level plugin/event API)"]
        ScriptValueHelpers["precompileScriptValue\noptimiseScriptValue"]
    end

    VisualEvents --> CompileEntityEvents
    ScriptValues --> ScriptValueHelpers
    CompileEntityEvents --> ScriptBuilder
    ScriptBuilder --> ScriptBuilderBase
    ScriptValueHelpers --> ScriptBuilder
```

Sources:
- [src/lib/compiler/scriptBuilder/scriptBuilderBase.ts:101-184]()
- [src/lib/compiler/scriptBuilder/scriptBuilder.ts:104-112]()

---

## 2. Script Values, RPN Precompilation & Constant Folding

Mathematical expressions, variables, constants, and properties inside scripts are represented via the `ScriptValue` type system (`[src/shared/lib/scriptValue/types.ts:208-210]`). Before compilation into GBVM stack instructions, scripts undergo optimization and RPN conversion.

### Optimization & Constant Folding

The function `optimiseScriptValue` (`[src/shared/lib/scriptValue/helpers.ts:29-215]`) traverses the `ScriptValue` AST. If both operands of an operation (such as `add`, `sub`, `mul`, `div`, `mod`, or bitwise operators) resolve to numbers (`number`), constant folding is performed at compile time, eliminating runtime overhead.

```mermaid
flowchart TB
    subgraph Input["Script Value AST"]
        RawVal["ScriptValueExpression / Operation"]
    end

    subgraph Processing["Optimization Pipeline"]
        Opt["optimiseScriptValue()"]
        CheckConst{"Are both operands constants?"}
        Fold["Constant Folding\n(Compile-time math evaluation)"]
        Precompile["precompileScriptValue()\nGenerate RPN & Fetch Ops"]
    end

    subgraph Output["Compilation Target"]
        RPNOps["RPN Operations Array"]
        FetchOps["Fetch Operations Array"]
    end

    RawVal --> Opt
    Opt --> CheckConst
    CheckConst -- Yes --> Fold
    CheckConst -- No --> Precompile
    Fold --> Output
    Precompile --> Output
```

Sources:
- [src/shared/lib/scriptValue/helpers.ts:29-215]()
- [src/shared/lib/scriptValue/types.ts:208-210]()

### RPN Precompilation

When values cannot be folded statically, `precompileScriptValue` (`[src/lib/compiler/scriptBuilder/scriptBuilder.ts:169-170]`) breaks down the expression into:
1. **Fetch Operations (`PrecompiledValueFetch`)**: Instructions to load variable values, properties, or engine fields into local workspace registers/stack locations.
2. **RPN Operations (`PrecompiledValueRPNOperation`)**: Postfix tokens processed by the shunting yard algorithm (`[src/shared/lib/rpn/shuntingYard.ts]`) and emitted via `_performValueRPN`.

Sources:
- [src/lib/compiler/scriptBuilder/scriptBuilder.ts:169-175]()
- [src/shared/lib/scriptValue/helpers.ts:1-22]()

---

## 3. Entity Event Compilation

Entity events (attached to scenes, actors, triggers, or custom events) are compiled iteratively via `compileEntityEvents` (`[src/lib/compiler/compileEntityEvents.ts]`). 

Each event dictionary object specifies a `command` string that matches a registered script handler. The compiler orchestrates code generation by stepping through each event node, resolving nested child lists (such as `true` and `false` branches of conditional events), and feeding instructions into the `ScriptBuilder` output buffer.

```mermaid
sequenceDiagram
    participant Engine as "compileData.ts"
    participant CE as "compileEntityEvents.ts"
    participant SB as "ScriptBuilder"
    participant Handler as "Script Event Handler"

    Engine->>CE: compileEntityEvents(events, options)
    loop For each event in list
        CE->>Handler: Execute handler(event, helpers)
        Handler->>SB: Call high-level methods (e.g. actorSetActive, _addCmd)
        alt Has Children / Sub-blocks
            SB->>CE: Recursive compilation of children
        end
    end
    SB-->>Engine: Output ASM string array
```

Sources:
- [src/lib/compiler/compileEntityEvents.ts]()
- [src/lib/compiler/scriptBuilder/scriptBuilder.ts:104-115]()

---

## 4. Stack Management and Memory Safety

Because the Game Boy Virtual Machine (GBVM) relies on a stack-based architecture, maintaining balance is critical for preventing stack corruption.

### Stack Neutrality

`ScriptBuilderBase` tracks stack depth pointers (`stackPtr`) and provides assertion helpers (`_assertStackNeutral`) to verify that blocks leave the stack balanced after execution. Temporary variables and local values are managed via scoped local allocations (`_declareLocal`), which allocate safe offsets in the local frame (`.LOCAL_ACTOR`, `.LOCAL_TMP0`, etc.).

```mermaid
flowchart LR
    subgraph StackOp["Stack Management"]
        Push["_stackPushConst() / _stackPush()"]
        Exec["VM Execution / Call"]
        Pop["Stack Clean / Pop"]
        Check["_assertStackNeutral(stackPtr)"]
    end

    Push --> Exec --> Pop --> Check
```

Sources:
- [src/lib/compiler/scriptBuilder/scriptBuilderBase.ts:111-184]()
- [src/lib/compiler/scriptBuilder/scriptBuilder.ts:193-193]()

---

# Page: Asset Compilation

# Asset Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/forms/ReferencesSelect.tsx
- src/components/world/entities/scenes/hooks/useSceneLabelOffsets.ts
- src/components/world/inspector/scenes/tilemap/SceneTilemapInfoPane.tsx
- src/components/world/inspector/scenes/tilemap/SceneTilemapPalettePane.tsx
- src/lib/compiler/compileEmotes.ts
- src/lib/compiler/compileFonts.ts
- src/lib/compiler/compileSceneTilemaps.ts
- src/lib/compiler/compileSprites.ts
- src/lib/fonts/fontData.ts
- src/shared/lib/resources/compression.ts
- src/shared/lib/tiles/sceneTilemapData.ts
- src/store/features/entities/reducers/projectLifecycleReducers.ts
- src/store/features/entities/reducers/scenesReducers.ts
- src/store/features/entities/reducers/tilesetsReducers.ts
- test/compiler/compileSceneTilemaps.test.ts
- test/compiler/determineUsedAssets.test.ts
- test/components/forms/AddReferenceMenu.test.ts
- test/components/forms/ReferencesSelect.test.tsx
- test/components/world/SceneTilePalette.test.tsx
- test/data/fonts/font-mono.png
- test/data/fonts/font-vwf.png
- test/fonts/compileFonts.test.ts
- test/resources/compression.test.ts
- test/shared/lib/tiles/sceneTilemapData.test.ts
- test/store/features/entities/reducers/projectLifecycleReducers.test.ts
- test/store/features/entities/reducers/scenesReducers.test.ts
- test/store/features/entities/reducers/tilesetsReducers.test.ts

</details>



This page documents the asset compilation process in GB Studio, detailing how used assets are determined, how sprites, fonts, emotes, and tilemaps are compiled, and how VRAM and memory banks are allocated for Game Boy hardware execution.

For information about script compilation, see [Script Compilation](#6.2). For the overall compilation pipeline, see [GB Compiler System](#6.1).

## Overview

The asset compilation subsystem transforms project resources (PNG images, sprite definitions, fonts, and emotes) into optimized Game Boy binary data structures (`.c` / `.h` files) via the compiler pipeline.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        A["determineUsedAssets"] --> B["compileSprite"]
        A --> C["compileTilemapLayers"]
        A --> D["readFileToFontData"]
        A --> E["compileEmotes"]
        B --> F["vramData Allocation"]
        C --> F
        D --> G["CompiledFontData"]
        E --> H["PrecompiledEmoteData"]
    end

    subgraph "Natural Language Space"
        Project["Project Resources"] --> AssetAnalysis["Analyze Asset References"]
        AssetAnalysis --> Sprites["Sprite Sheets"]
        AssetAnalysis --> Tilemaps["Tilemaps & Backgrounds"]
        AssetAnalysis --> Fonts["Fonts & Dialogue"]
        AssetAnalysis --> Emotes["Emotes"]
        Sprites --> VRAM["VRAM Bank Mapping"]
        Tilemaps --> VRAM
    end

    Project --> A
    Sprites --> B
    Tilemaps --> C
    Fonts --> D
    Emotes --> E
```

Sources:
- [src/lib/compiler/compileSprites.ts:68-217]()
- [src/lib/compiler/compileSceneTilemaps.ts:59-108]()
- [src/lib/fonts/fontData.ts:40-151]()

## Asset Determination Process

Before compilation, GB Studio scans scenes, actors, triggers, and scripts to determine precisely which assets are referenced, pruning unused resources to fit within Game Boy memory limits.

```mermaid
flowchart TD
    subgraph "determineUsedAssets Pipeline"
        Project["Project Data"] --> ScanScenes["Scan Scenes & Actors"]
        ScanScenes --> ScanScripts["Scan Script Events & Text"]
        ScanScripts --> BuildRefList["Build Referenced Asset Lists"]
        BuildRefList --> ReferencedSprites["ReferencedSprite[]"]
        BuildRefList --> ReferencedTilesets["ReferencedTileset[]"]
        BuildRefList --> ReferencedFonts["ReferencedFont[]"]
    end
```

Sources:
- [src/lib/compiler/compileSprites.ts:10-20]()
- [src/lib/compiler/compileSceneTilemaps.ts:96-108]()

## Sprite Compilation

Sprites are compiled via `compileSprite`, which takes a `ReferencedSprite` and handles canvas dimensions, frame extraction, tile optimization, and VRAM bank assignment.

```mermaid
flowchart TD
    subgraph "compileSprite"
        SpriteSheet["ReferencedSprite"] --> ExtractFrames["Extract Animation Frames"]
        ExtractFrames --> OptimiseTiles["optimiseTiles"]
        OptimiseTiles --> TileAllocation["spriteTileAllocationDefault / ColorOnly"]
        TileAllocation --> BuildMetasprites["Construct Metasprite OAM Data"]
        BuildMetasprites --> VRAMSplit["Split into vramData Bank 0 & 1"]
    end
```

`compileSprite` determines sprite modes (`8x16` or `8x8`), optimizes tile redundancy, computes engine-order animations via `animationMapBySpriteType`, and separates tile data into VRAM banks (`vramData: [number[], number[]]`) [src/lib/compiler/compileSprites.ts:68-217]().

Sources:
- [src/lib/compiler/compileSprites.ts:68-217]()
- [src/shared/lib/sprites/helpers.ts:1-10]()

## Tilemap and Background Compilation

Scene tilemaps and backgrounds are compiled via `compileTilemapLayers` in `compileSceneTilemaps.ts`. This function processes layers, flattens tile references, resolves autotiles, and builds optimized tilesets.

```mermaid
flowchart TD
    subgraph "compileTilemapLayers"
        Scene["Scene & SceneTilemapData"] --> LoadTilesets["Read Tilesets Files"]
        LoadTilesets --> Flatten["flattenTilemapLayers"]
        Flatten --> CGBAutoFlip["Auto-Flip & CGB Attributes"]
        CGBAutoFlip --> Deduplicate["Deduplicate Unique Tiles"]
        Deduplicate --> Allocate["Image Tile Allocation (VRAM0/1)"]
        Allocate --> Output["PrecompiledSceneTilemapData"]
    end
```

The compiler handles 360-degree scenes, logo screens, and validates tile counts against `MAX_BACKGROUND_TILES` and `MAX_BACKGROUND_TILES_CGB` [src/lib/compiler/compileSceneTilemaps.ts:142-210]().

Sources:
- [src/lib/compiler/compileSceneTilemaps.ts:59-220]()
- [src/shared/lib/tiles/sceneTilemapData.ts:15-46]()

## Font Compilation

Fonts are parsed from PNG font sheets with optional JSON metadata mapping via `readFileToFontData` [src/lib/fonts/fontData.ts:40-52]().

```mermaid
flowchart TD
    subgraph "readFileToFontData"
        PNG["Font PNG File"] --> ReadImage["readFileToIndexedImage"]
        ReadImage --> SliceChars["Slice 8x8 Characters"]
        SliceChars --> Trim["trimIndexedImageHorizontal"]
        Trim --> UniqueLookup["Hash & Build Unique Tile Table"]
        UniqueLookup --> CompileOutput["CompiledFontData (table, widths, data)"]
    end
```

The font compiler detects 1-bit vs multi-shade usage, calculates variable-width spacing (`isVariableWidth`), constructs character tables, and outputs 2bpp tile data [src/lib/fonts/fontData.ts:47-150]().

Sources:
- [src/lib/fonts/fontData.ts:40-151]()

## Emote Compilation

Emotes are compiled by extracting small 16x16 or 8x8 character expressions referenced in script events, converting them to 2bpp tile representations, and packing them into fixed-size emote banks for runtime dialogue prompts.

Sources:
- [src/lib/compiler/compileEmotes.ts:1-50]()

## VRAM and Bank Allocation

Game Boy memory allocation divides tile storage across VRAM Bank 0 and Bank 1 (for Game Boy Color projects). 

| Allocation Strategy | Target Mode | Implementation |
|---|---|---|
| `spriteTileAllocationDefault` | DMG / GBC Default | Allocates sprites across standard limits |
| `spriteTileAllocationColorOnly` | GBC Color-Only | Maximizes tile slots across both VRAM banks |
| `imageTileAllocationDefault` | Backgrounds (DMG/GBC) | Deduplicates background tiles and assigns bank flags |

Tile attributes incorporate palette indices, X/Y flip flags, priority bits, and VRAM bank selectors (`FLAG_VRAM_BANK_1`) [src/lib/compiler/compileSceneTilemaps.ts:188-200]() [src/lib/compiler/compileSprites.ts:50-66]().

Sources:
- [src/lib/compiler/compileSprites.ts:18-217]()
- [src/lib/compiler/compileSceneTilemaps.ts:180-200]()

---

# Page: Build Orchestration & ROM Usage

# Build Orchestration & ROM Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/apps/gb-studio-cli/gb-studio-cli.ts
- src/apps/gb-studio/main.ts
- src/apps/gb-studio/project/initProject.ts
- src/components/debugger/DebuggerDataUsage.tsx
- src/components/debugger/DebuggerRomUsage.tsx
- src/components/forms/SceneBackgroundTypeDropdown.tsx
- src/components/ui/debugger/LinkButton.tsx
- src/components/world/inspector/actors/ActorScripts.tsx
- src/components/world/inspector/scenes/SceneInspector.tsx
- src/components/world/inspector/triggers/TriggerScripts.tsx
- src/lib/compiler/buildArtifactParsers.ts
- src/lib/compiler/buildMakeScript.ts
- src/lib/compiler/buildManifest.ts
- src/lib/compiler/buildModuleUsage.ts
- src/lib/compiler/buildProject.ts
- src/lib/compiler/buildResult.ts
- src/lib/compiler/buildRunner.ts
- src/lib/compiler/buildUsage.ts
- src/lib/compiler/buildWorker.ts
- src/lib/compiler/makeBuild.ts
- src/renderer/lib/api/setup.ts
- src/shared/lib/compiler/buildAssetUsage.ts
- src/shared/lib/compiler/buildUsageItems.ts
- src/shared/lib/compiler/memoryLayout.ts
- src/store/features/buildGame/buildGameActions.ts
- src/store/features/debugger/debuggerState.ts
- src/store/features/editor/editorActions.ts
- src/store/features/project/projectActions.ts
- test/compiler/_files/build-usage-example.o
- test/compiler/buildArtifactParsers.test.ts
- test/compiler/buildMakeScript.test.ts
- test/compiler/buildManifest.test.ts
- test/compiler/buildModuleUsage.test.ts
- test/compiler/buildProject.test.ts
- test/compiler/buildRunner.test.ts
- test/compiler/buildUsage.test.ts
- test/compiler/buildWorker.test.ts
- test/components/debugger/DebuggerDataUsage.test.tsx
- test/components/world/SceneInspectorTilemapControls.test.tsx
- test/main/main.test.ts
- test/shared/lib/compiler/buildAssetUsage.test.ts
- test/shared/lib/compiler/buildUsageItems.test.ts
- test/store/features/buildGame/buildGameActions.test.ts

</details>



This section details the internal architecture governing project compilation threads, worker orchestration, build manifests, artifact parsing, and memory usage reporting within GB Studio. It explains how project resources are marshaled across threads, how build tasks are dispatched, and how compiler artifacts are analyzed to populate the in-app debugger's ROM and RAM usage panels.

---

## 1. Thread Orchestration (`buildProject`, `buildWorker`, `buildRunner`)

The build orchestration pipeline is structured to prevent blocking the Electron main or renderer processes during heavy compilation steps (such as running the Small Device C Compiler / `lcc`, assembling via `rgbds`, and linking). 

The orchestration flow involves three primary layers:
1. **`buildProject`**: Initiated from the main process or CLI, this function orchestrates high-level project compilation, web exports, and platform-specific packaging [src/lib/compiler/buildProject.ts:25-93]. It maintains cancellation handles via `cancelCompileStepsInProgress` [src/lib/compiler/buildProject.ts:95-99].
2. **`buildRunner`**: Manages the runtime execution environment, spawning background workers or runner processes to execute compilation steps asynchronously.
3. **`buildWorker`**: Operates within a Node.js `worker_threads` context (`isMainThread === false`) [src/lib/compiler/buildWorker.ts:1-12, 174-176]. It loads script handlers, compiles data via `compileData`, ejects build templates, resolves sources, and invokes `makeBuild` [src/lib/compiler/buildWorker.ts:49-135]. Communication back to the parent thread occurs via `parentPort.postMessage` transmitting `BuildTaskResponse` packets (`progress`, `warning`, `complete`) [src/lib/compiler/buildWorker.ts:28-48, 157-159].

### Diagram: Build Threading and Orchestration

```mermaid
graph TD
    A["RendererProcess / CLI"] -->|Calls| B["buildProject\nsrc/lib/compiler/buildProject.ts"]
    B -->|Spawns| C["buildRunner\nsrc/lib/compiler/buildRunner.ts"]
    C -->|Spawns Worker| D["buildWorker\nsrc/lib/compiler/buildWorker.ts"]
    D -->|Executes| E["compileData\nsrc/lib/compiler/compileData.ts"]
    D -->|Executes| F["ejectBuild\nsrc/lib/compiler/ejectBuild.ts"]
    D -->|Executes| G["makeBuild\nsrc/lib/compiler/makeBuild.ts"]
    G -->|Spawns CLI Tools| H["lcc / rgbds\nsrc/lib/helpers/cli/spawn.ts"]
    D -->|Post Message| C
    C -->|Returns Result| B
```

Sources: `[src/lib/compiler/buildProject.ts:25-99]`, `[src/lib/compiler/buildWorker.ts:1-176]`, `[src/lib/compiler/makeBuild.ts:40-149]()`

---

## 2. Build Manifests & Source Resolution

Once project resources are compiled and ejected into the temporary build root, a build manifest is created to track all generated assets, source files, and expected linker outputs.

The `BuildManifest` structure tracks paths required by the make script and artifact parsers:
* **`buildRoot`**: Absolute path to the build output directory [src/lib/compiler/buildManifest.ts]().
* **`cartType`**: Target cartridge mapper type (`mbc1`, `mbc3`, `mbc5`, etc.) [src/lib/compiler/buildManifest.ts]().
* **`sources`**: List of resolved source files (`.c`, `.s`) generated during ejection and data compilation [src/lib/compiler/buildManifest.ts]().
* **`artifacts`**: Paths to the final compilation outputs, including `romPath`, map files (`mapPath`), and symbol mapping files (`noiPath`) [test/main/main.test.ts:74-83].

### Diagram: Build Manifest and Artifact Pipeline

```mermaid
graph TD
    subgraph "Compilation Phase"
        I1["Project Resources"] --> I2["compileData\nsrc/lib/compiler/compileData.ts"]
        I2 --> I3["ejectBuild\nsrc/lib/compiler/ejectBuild.ts"]
    end
    subgraph "Manifest Construction"
        I3 --> I4["resolveBuildSources\nsrc/lib/compiler/buildManifest.ts"]
        I4 --> I5["createBuildManifest\nsrc/lib/compiler/buildManifest.ts"]
    end
    subgraph "Outputs"
        I5 --> I6["BuildManifest\nsrc/lib/compiler/buildManifest.ts"]
        I6 --> I7["Artifacts:\nromPath, mapPath, noiPath\ntest/main/main.test.ts"]
    end
```

Sources: `[src/lib/compiler/buildManifest.ts]()`, `[src/lib/compiler/buildWorker.ts:89-98]`, `[test/main/main.test.ts:74-83]`

---

## 3. Artifact Parsers & Analysis

Following a successful link step, GB Studio analyzes map files, object files, and symbol output to determine resource distribution. 

* **`romUsage` & `parseRomUsage`**: Parses compiler-generated usage reports or `.map` files to extract memory bank boundaries (`ROM_0`, `ROM_X`, `WRAM_LO`, `WRAM_HI_0`) [src/lib/compiler/buildUsage.ts:2, test/compiler/buildUsage.test.ts:7-13].
* **`analyseBuildObjects`**: Inspects object files (`.o`) to attribute memory consumption back to specific origins: the core engine, game project data, plugins, or the GBDK runtime [src/lib/compiler/buildModuleUsage.ts]().
* **`analyseMusicDriverUsage`**: Calculates RAM and ROM footprints dedicated to sound drivers (e.g., UGE sound engine code) [src/lib/compiler/buildModuleUsage.ts:8, 23].

Sources: `[src/lib/compiler/buildUsage.ts:1-16]`, `[src/lib/compiler/buildModuleUsage.ts]()`, `[test/compiler/buildUsage.test.ts:1-34]`

---

## 4. Memory Usage Reporting & ROM Sizing

Memory statistics are aggregated via `collectBuildUsage` and returned inside a `UsageData` payload (`complete`, `partial`, or `unavailable`) [src/lib/compiler/buildUsage.ts:78-95].

### Memory Calculation and ROM Sizing

The `calculateMemoryUsage` function processes raw bank statistics against cartridge capacity constraints [src/lib/compiler/buildUsage.ts:252-254]. It maps ROM consumption to standard Game Boy ROM size boundaries (`128 KiB`, `256 KiB`, `512 KiB`, `1 MiB`, `2 MiB`, `4 MiB`) [src/lib/compiler/buildUsage.ts:17-24]:
* **`rom.used`**: Exact byte count utilized by the ROM image [src/lib/compiler/buildUsage.ts:31-34].
* **`rom.size`**: Current power-of-two ROM size tier required to fit the build [src/lib/compiler/buildUsage.ts:124-138].
* **`rom.maxSize`**: Maximum capacity supported by the selected cartridge mapper type (`cartType`) [src/lib/compiler/buildUsage.ts:32, 97-100].
* **`rom.nextSize`**: The next available ROM tier if the current size is exceeded [src/lib/compiler/buildUsage.ts:33, 129-131].

### UI Integration (`DebuggerRomUsage`)

The renderer displays these metrics inside the debugger panel via `DebuggerRomUsage`, rendering progress bars, overflow warnings, and granular breakdowns for Bank 0, Banked ROM, and WRAM [src/components/debugger/DebuggerRomUsage.tsx:90-125]. If a build fails or completes partially, warnings and plugin footprints are still extracted and displayed [src/components/debugger/DebuggerRomUsage.tsx:151-179].

### Diagram: Memory Usage Reporting Data Flow

```mermaid
graph TD
    M1["Linker Output (.map, .noi, .o)"] --> M2["romUsage\nsrc/lib/compiler/romUsage.ts"]
    M2 --> M3["calculateMemoryUsage\nsrc/lib/compiler/buildUsage.ts"]
    M3 --> M4["collectBuildUsage\nsrc/lib/compiler/buildUsage.ts"]
    M4 --> M5["UsageData Store Payload\nsrc/store/features/debugger/debuggerState.ts"]
    M5 --> M6["DebuggerRomUsage UI\nsrc/components/debugger/DebuggerRomUsage.tsx"]
```

Sources: `[src/lib/compiler/buildUsage.ts:1-140]`, `[src/components/debugger/DebuggerRomUsage.tsx:1-125]`, `[src/store/features/debugger/debuggerState.ts]()`

---

# Page: Debugger

# Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/debugger/DebuggerActorLink.tsx
- src/components/debugger/DebuggerBuildLog.tsx
- src/components/debugger/DebuggerCustomEventLink.tsx
- src/components/debugger/DebuggerSceneLink.tsx
- src/components/debugger/DebuggerScriptCtxBreadcrumb.tsx
- src/components/debugger/DebuggerScriptPane.tsx
- src/components/debugger/DebuggerState.tsx
- src/components/debugger/DebuggerTriggerLink.tsx
- src/components/debugger/DebuggerVRAMPane.tsx
- src/components/debugger/DebuggerVariablesPane.tsx
- src/components/ui/form/CodeEditor.tsx
- src/components/ui/form/prism/gbvm.grammar.ts
- src/components/ui/links/ResourceLinkedText.tsx
- src/components/ui/util/ScrollTo.tsx
- src/shared/lib/debugger/types.ts
- src/shared/lib/helpers/resourceLinks.ts
- test/helpers/resourceLinks.test.ts
- test/store/features/editor/editorNavigationActions.test.ts

</details>



## Purpose & Scope

The in-app debugger in GB Studio provides real-time diagnostics, build log aggregation, script execution tracing across multiple threads, and deep introspection into Game Boy memory (VRAM) and runtime variables. This page documents the UI components, state management integration, syntax highlighting engines, and resource-linking systems that make up the debugger architecture.

---

## 1. Build Log & Resource Links

The build log component manages output streams generated during project compilation and ROM building. It handles automatic scrolling pins, error/warning classification, and interactive console links that jump directly to offending actors, triggers, scenes, or custom events in the editor.

The terminal output is rendered via `DebuggerBuildLog`, which monitors Redux console slices (`state.console.output`, `state.console.warnings`, and `state.console.status`) [src/components/debugger/DebuggerBuildLog.tsx:112-114](). When the build is active, it truncates the view to the latest 500 lines for performance, switching to full output on completion [src/components/debugger/DebuggerBuildLog.tsx:115-117]().

```mermaid
graph TD
    A["RootState.console"] -->|"output/warnings"| B["DebuggerBuildLog"]
    B -->|"BuildLogLine"| C["ResourceLinkedText"]
    C -->|"parseLinkedText"| D["shared/lib/helpers/resourceLinks"]
    C -->|"Click Event"| E["editorActions.openEditorResourceById"]
    E -->|"Navigation/Selection"| F["Editor Viewport"]

    sub5["Code Entity Space"]
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```

*Sources: [src/components/debugger/DebuggerBuildLog.tsx:1-184](), [src/components/ui/links/ResourceLinkedText.tsx:1-83]()*

---

## 2. Script Pane & Execution Context

The script debugger pane (`DebuggerScriptPane`) provides visibility into running game threads, active instruction pointers, and GBVM assembly instructions. It allows developers to switch between running threads and inspect call stacks.

Key sub-components include `DebuggerScriptCtxBreadcrumb` which maps the current thread's `ScriptEditorCtx` to navigable entity links (`DebuggerActorLink`, `DebuggerSceneLink`, `DebuggerTriggerLink`, and `DebuggerCustomEventLink`) [src/components/debugger/DebuggerScriptPane.tsx:121-228](), [src/components/debugger/DebuggerScriptCtxBreadcrumb.tsx:1-58]().

```mermaid
graph TD
    A["state.debug.scriptContexts"] -->|"currentThread"| B["DebuggerScriptPane"]
    B -->|"closestGBVMSymbol"| C["CodeViewer"]
    B -->|"scriptCtx"| D["DebuggerScriptCtxBreadcrumb"]
    D -->|"entityType === actor"| E["DebuggerActorLink"]
    D -->|"entityType === scene"| F["DebuggerSceneLink"]
    E -->|"dispatch"| G["editorActions.openEditorResourceById"]

    sub6["Code Entity Space"]
    style B fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```

*Sources: [src/components/debugger/DebuggerScriptPane.tsx:1-418](), [src/components/debugger/DebuggerScriptCtxBreadcrumb.tsx:1-58]() [src/components/debugger/DebuggerActorLink.tsx:1-39]()*

---

## 3. VRAM & Variables Inspection Panes

### VRAM Pane (`DebuggerVRAMPane`)
The VRAM inspection interface renders tile data directly from the emulator runtime using an HTML5 `<canvas>` element [src/components/debugger/DebuggerVRAMPane.tsx:36-44](). It communicates with the renderer backend via `API.debugger.setBackgroundPreviewType` to switch between tileset view, background view, and UI overlay view [src/components/debugger/DebuggerVRAMPane.tsx:80-82](). Mouse movement handlers calculate tile addresses, banks, and VRAM regions (sprites, shared, UI elements, backgrounds) [src/components/debugger/DebuggerVRAMPane.tsx:146-182]().

### Variables Pane (`DebuggerVariablesPane`)
The variables pane (`DebuggerVariablesPane`) displays all active project variables, their current runtime values, and memory symbols. It supports search filtering (`debuggerVariablesFilter`), starred watched variables (`debuggerWatchedVariables`), and inline numeric editing via `NumberInput` which dispatches updates back to the emulator instance [src/components/debugger/DebuggerVariablesPane.tsx:1-168]().

```mermaid
graph TD
    A["state.debug"] -->|"vramPreview"| B["DebuggerVRAMPane"]
    A -->|"variableDataBySymbol"| C["DebuggerVariablesPane"]
    B -->|"API.debugger.setBackgroundPreviewType"| D["Renderer API"]
    C -->|"editSettings / watch"| E["Redux Store"]

    sub7["Code Entity Space"]
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```

*Sources: [src/components/debugger/DebuggerVRAMPane.tsx:1-282](), [src/components/debugger/DebuggerVariablesPane.tsx:1-390]()*

---

## 4. GBVM Grammar & Highlighting

GBVM assembly inspection in code viewers is powered by a custom Prism.js grammar (`gbvmGrammar`) integrated into `CodeEditor` and `CodeViewer` components [src/components/ui/form/CodeEditor.tsx:1-246](). 

The `CodeViewer` component parses line contents and maps lines starting with `GBVM$` to `GBVMLabel`, which queries the Redux entity store for matching `scriptEventSelectors` to display human-readable script event titles alongside raw instructions [src/components/ui/form/CodeEditor.tsx:205-246]().

*Sources: [src/components/ui/form/CodeEditor.tsx:1-286]()*

---

# Page: Project Management

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- appData/engine/engine.json
- src/lib/project/ejectEngineChangelog.ts
- src/lib/project/loadProjectData.ts
- src/lib/project/migration/helpers.ts
- src/lib/project/migration/migrateProjectResources.ts
- src/lib/project/migration/versions/410to420.ts
- test/migrate/migrateProjectResources.test.ts
- test/migrate/migrationHelpers.test.ts
- test/migrate/versions/migrate410to420.test.ts

</details>



This document provides an overview of GB Studio's project management system, which handles project creation, templates, settings, versioning, and migration. It covers how projects are structured, managed, and migrated between different versions of the GB Studio engine. For information about building and exporting projects, see [Build & Export](#7.3).

## Overview & Scoping

Project management in GB Studio governs the entire lifecycle of a game project—from initialization using templates (`appData/templates`), through loading and resource saving (`src/lib/project/loadProjectData.ts`), to resource versioning and migration (`src/lib/project/migration/migrateProjectResources.ts`). 

This page acts as a high-level parent guide. For deep technical implementations, refer to the following child pages:
- [Templates & Projects](#7.1) — Explain project templates in `appData/templates`, project creation, `.gbsproj`/`.gbsres` resource format, loading and saving.
- [Settings](#7.2) — Detail the settings state, settings page sections, engine fields and app preferences.
- [Build & Export](#7.3) — Document `buildGame` actions, ROM/web/Pocket export, web templates and engine ejection.
- [Migration & Versioning](#7.4) — Explain project resource migrations, legacy version migration, engine changelog and migrate warnings.

Sources: [src/lib/project/loadProjectData.ts:78-104](), [src/lib/project/migration/migrateProjectResources.ts:46-57]()

## Project Templates & Formats

GB Studio uses structured project files (`.gbsproj`) alongside directory-based resource schemas (`.gbsres`) to track entities, metadata, and assets. Built-in templates provide starting configurations for new projects.

```mermaid
graph TD
    subgraph "Project Structure Space"
        Proj["Project File (.gbsproj)"] -->|metadata| Meta[ProjectMetadataResource]
        Proj -->|schema| EngineSchema[EngineSchema]
        ResFolder["Resource Folders"] -->|scenes| Scenes[Scene Resources]
        ResFolder -->|assets| Assets[Backgrounds, Sprites, Music]
    end
    
    subgraph "Code Entity Space"
        LoadProj["loadProjectData.ts"] -->|loadProject| Proj
        Migrate["migrateProjectResources.ts"] -->|updates| ResFolder
    end

    Proj -.->|processed by| LoadProj
    ResFolder -.->|loaded by| LoadProj
```

Sources: [appData/templates/blank/project.gbsproj](), [src/lib/project/loadProjectData.ts:78-104]()

## Settings & Configuration

Project settings control core engine behaviors, build targets, audio configurations, and custom engine fields defined in `appData/engine/engine.json`. Engine fields allow developers to tweak gameplay variables (such as platformer physics velocities and accelerations) directly from the editor UI.

For details, see [Settings](#7.2).

Sources: [appData/engine/engine.json:1-48]()

## Migration & Versioning

Projects maintain a version string (`_version`) and release marker (`_release`) inside their metadata. When loading an older project, `loadProjectData.ts` invokes legacy and resource migration pipelines (`migrateProjectResources.ts`) to upgrade events and engine field schemas safely without mutating original structures.

```mermaid
graph TD
    subgraph "Migration Flow"
        Original["Original Project JSON"] -->|isProjectMetadataResource?| Check{Legacy vs Resource}
        Check -->|Legacy| LegacyMigrate["migrateLegacyProject"]
        Check -->|Modern| LoadRes["loadProjectResources"]
        LegacyMigrate --> Pipeline["migrateProjectResources"]
        LoadRes --> Pipeline
        Pipeline -->|Applies version steps| Latest["Latest Project Version"]
    end

    subgraph "Code Entity Space"
        Pipeline -->|defined in| Migrators["migrateProjectResources.ts"]
        Migrators -->|uses helper| Apply[applyProjectResourcesMigration]
    end
```

Sources: [src/lib/project/loadProjectData.ts:78-95](), [src/lib/project/migration/migrateProjectResources.ts:46-57](), [src/lib/project/migration/helpers.ts:33-51]()

## Build & Export

Project build orchestration manages compilation workflows, exporting to ROM formats, web targets, and Analogue Pocket targets, as well as engine ejection for advanced C/Assembly modifications.

For details, see [Build & Export](#7.3).

Sources: [src/lib/project/ejectEngineChangelog.ts:1-27]()

---

# Page: Templates & Projects

# Templates & Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- appData/templates/blank/assets/fonts/gbs-mono.png.gbsres
- appData/templates/blank/assets/fonts/gbs-var.png.gbsres
- appData/templates/blank/project.gbsproj
- appData/templates/blank/project/settings.gbsres
- appData/templates/gbhtml/assets/fonts/gbs-mono.png.gbsres
- appData/templates/gbhtml/assets/fonts/gbs-var.png.gbsres
- appData/templates/gbhtml/project.gbsproj
- appData/templates/gbhtml/project/settings.gbsres
- appData/templates/gbs2/assets/backgrounds/sample_town.png
- appData/templates/gbs2/assets/sounds/Tronimal_Sound_Effects.sav
- appData/templates/gbs2/assets/sprites/drumkit.png
- appData/templates/gbs2/assets/sprites/keyboard.png
- appData/templates/gbs2/assets/sprites/npc008.png
- appData/templates/gbs2/assets/tilesets/flowers.png
- appData/templates/gbs2/assets/tilesets/waterfall.png
- appData/templates/gbs2/project.gbsproj
- appData/templates/gbs2/project/settings.gbsres
- src/assets/templatePreview/plugin.png
- src/components/app/Splash.tsx
- src/components/ui/splash/Splash.tsx
- src/components/ui/splash/credits/Credits.tsx
- src/components/ui/splash/credits/style.ts
- src/components/ui/splash/style.ts
- src/lib/helpers/fs/writeFileAndFlush.ts
- src/lib/helpers/fs/writeFileWithBackup.ts
- src/lib/helpers/promiseLimit.ts
- src/lib/pluginManager/watchGlobalPlugins.ts
- src/lib/project/createProject.ts
- src/lib/project/loadEngineSchema.ts
- src/lib/project/loadProjectResources.ts
- src/lib/project/saveProjectData.ts
- src/lib/project/watchProject.ts
- src/lib/templates/templateManager.ts
- src/shared/lib/resources/paths.ts
- src/shared/lib/resources/save.ts
- test/__mocks__/chokidar.js
- test/__mocks__/node-fetch.js
- test/compiler/loadEngineSchema.test.ts
- test/helpers/fs/writeFileAndFlush.test.ts
- test/helpers/fs/writeFileWithBackup.test.ts
- test/helpers/promiseLimit.test.ts
- test/lib/pluginManager/watchGlobalPlugins.test.ts
- test/lib/project/watchProject.test.ts
- test/project/createProject.test.ts
- test/resources/paths.test.ts
- test/resources/save.test.ts
- test/save-load/saveProjectData.test.ts
- tsconfig.json

</details>



## Purpose and Overview

This document details the architecture and implementation of project templates, project file formats (`.gbsproj` and `.gbsres`), and the project lifecycle pipeline in GB Studio. It covers how templates are stored in `appData/templates`, how new projects are instantiated via `createProject`, how resources are serialized and loaded via TypeBox schemas (`loadProjectResources.ts` and `save.ts`), and how real-time file system monitoring is handled by `watchProject.ts`. For configuration details, see [Settings](#7.2), and for building and export routines, see [Build & Export](#7.3).

Sources: [appData/templates/gbs2/project.gbsproj:1-8](), [src/lib/project/createProject.ts:1-64](), [src/lib/project/loadProjectResources.ts:1-209]()

## Project Structure & Resource Formats

GB Studio separates project-level metadata from individual game resources. The root of every project contains a main project descriptor file (`.gbsproj`), while discrete assets, scenes, actors, triggers, scripts, and settings are organized into individual resource files (`.gbsres`) across `project/`, `assets/`, and `plugins/` directories.

```mermaid
graph TD
    subgraph "Code Entity Space: File System & Serialization"
        PG["project.gbsproj"] -->|Metadata| PMR["ProjectMetadataResource"]
        subgraph "src/shared/lib/resources/save.ts"
            ER["encodeResource()"]
            BRE["buildResourceExportBuffer()"]
        end
        subgraph "src/lib/project/loadProjectResources.ts"
            LPR["loadProjectResources()"]
            RL["ResourceLookup"]
        end
        PMR --> LPR
        ER --> BRE
        LPR --> RL
    end
```

Sources: [appData/templates/gbs2/project.gbsproj:1-8](), [src/shared/lib/resources/save.ts:67-142](), [src/lib/project/loadProjectResources.ts:84-112]()

The base project metadata file (`project.gbsproj`) stores high-level project configurations, resource types, and versioning info:

```json
{
  "_resourceType": "project",
  "name": "___PROJECT_NAME___",
  "author": "___AUTHOR___",
  "notes": "",
  "_version": "4.2.0",
  "_release": "10"
}
```

Sources: [appData/templates/gbs2/project.gbsproj:1-8](), [appData/templates/gbhtml/project.gbsproj:1-8](), [appData/templates/blank/project.gbsproj:1-8]()

Individual resources are encoded using `encodeResource` in `src/shared/lib/resources/save.ts`, which extracts IDs, strips internal runtime attributes (`__type`), and outputs formatted JSON to disk:

```typescript
export const encodeResource = <T extends Record<string, unknown>>(
  resourceType: string,
  data: T,
): string => {
  const {
    id,
    __type,
    ...rest
  } = data;
  return JSON.stringify(
    {
      _resourceType: resourceType,
      id,
      ...rest,
    },
    null,
    2,
  );
};
```

Sources: [src/shared/lib/resources/save.ts:67-88]()

Sources: [appData/templates/gbs2/project.gbsproj:1-8](), [src/shared/lib/resources/save.ts:67-88]()

## Project Templates & Creation Pipeline

Project templates are located in `appData/templates/` (supporting templates such as `gbs2`, `gbhtml`, and `blank`) or provided via external global plugins. When a user creates a project via the splash screen (`Splash.tsx`), the application invokes the `createProject` module.

```mermaid
graph TD
    subgraph "Code Entity Space: createProject.ts"
        CP["createProject(options)"] -->|Checks existence| EX["fs.existsSync(projectPath)"]
        CP -->|Reads template metadata| RTD["fs.readJSON(templateDataPath)"]
        RTD -->|Validates via TypeBox| VC["Value.Check(ProjectMetadataResource)"]
        VC -->|Copies template directory| CPYS["copy(templatePath, projectPath, ignore)"]
        CPYS -->|Filters paths| SITP["shouldIgnoreTemplatePath()"]
        CPYS -->|Writes final gbsproj| WJSON["fs.writeJSON(projectDataPath)"]
    end
```

Sources: [src/lib/project/createProject.ts:28-62](), [src/components/app/Splash.tsx:106-198]()

The template instantiation process follows these precise programmatic steps:
1. **Sanitization**: The project name is normalized using `stripInvalidFilenameCharacters` [src/lib/project/createProject.ts:29]().
2. **Path Resolution**: Determines whether the template is a global plugin or a core template under `projectTemplatesRoot` [src/lib/project/createProject.ts:32-35]().
3. **Metadata Validation**: Reads `project.gbsproj` from the template root and validates it against the `ProjectMetadataResource` schema using `@sinclair/typebox/value` [src/lib/project/createProject.ts:46-49]().
4. **Placeholder Injection**: Overwrites `projectMetadata.name` with the sanitized folder name and `projectMetadata.author` with `os.userInfo().username` [src/lib/project/createProject.ts:51-52]().
5. **Directory Duplication**: Copies the template directory while ignoring build artifacts, backups (`.bak`), root plugin metadata (`plugin.json`), and root thumbnails (`thumbnail.png`) via `shouldIgnoreTemplatePath` [src/lib/project/createProject.ts:55-57]().
6. **Finalization**: Unlinks the temporary `.gbsproj` and writes the configured project descriptor to `[projectFolderName].gbsproj` [src/lib/project/createProject.ts:59-60]().

Sources: [src/lib/project/createProject.ts:17-62](), [test/project/createProject.test.ts:43-127]()

Sources: [src/lib/project/createProject.ts:1-64](), [src/components/app/Splash.tsx:106-198]()

## Loading, Saving & File Watching

Once a project is active, its state is continuously synchronized with the file system through asynchronous loading, batched saving, and chokidar-based file watching.

```mermaid
graph LR
    subgraph "Code Entity Space: Resource Lifecycles"
        G["glob('{project,assets,plugins}/**/*.gbsres')"] -->|Concurrent load| PL["promiseLimit()"]
        PL -->|TypeBox Cast & Validation| VC2["Value.Check() & Value.Cast()"]
        VC2 -->|Populates ResourceLookup| RL["loadProjectResources()"]
        
        RL -->|User edits state| BRE["buildResourceExportBuffer()"]
        BRE -->|Writes buffers| WBUF["WriteFile[] array"]
        
        WBUF -->|File system events| WP["watchProject()"]
        WP -->|Chokidar watchers| CB["onChangedSprite / onChangedBackground"]
    end
```

Sources: [src/lib/project/loadProjectResources.ts:84-209](), [src/shared/lib/resources/save.ts:90-142](), [src/lib/project/watchProject.ts:7-151]()

- **Resource Loading (`loadProjectResources.ts`)**: Uses glob to discover all `.gbsres` files, loads them using a concurrency limiter (`promiseLimit` set to 8 concurrent reads), and uses TypeBox schemas to safely cast and validate resources into a structured `ResourceLookup` dictionary before populating the Redux store [src/lib/project/loadProjectResources.ts:37-209]().
- **Resource Saving (`save.ts`)**: `buildResourceExportBuffer` generates a buffer of file write operations (`WriteFile[]`) containing pre-computed MD5 checksums (`SparkMD5.hash`) for all modified scenes, actors, triggers, assets, and settings [src/shared/lib/resources/save.ts:90-142]().
- **File Watching (`watchProject.ts`)**: Initializes `chokidar` watchers across asset roots (`assets/sprites`, `assets/backgrounds`, `assets/music`, etc.) with debounced write finish thresholds (e.g., `stabilityThreshold: 1000` ms) to dynamically react to external modifications or plugin additions [src/lib/project/watchProject.ts:7-151]().

Sources: [src/lib/project/loadProjectResources.ts:84-209](), [src/shared/lib/resources/save.ts:90-142](), [src/lib/project/watchProject.ts:7-151]()

## Versioning & Migration

GB Studio projects include tracking metadata within `project.gbsproj`:
- `_version`: Represents the semantic version of GB Studio that last wrote or initialized the project (e.g., `"4.2.0"`) [appData/templates/gbs2/project.gbsproj:6]().
- `_release`: Tracks schema release milestones for internal upgrade checks (e.g., `"10"`) [appData/templates/gbs2/project.gbsproj:7]().

When older projects are loaded, resource migrations evaluate these version markers to transform deprecated property structures or upgrade resource JSON schemas automatically.

Sources: [appData/templates/gbs2/project.gbsproj:6-7](), [appData/templates/gbhtml/project.gbsproj:6-7](), [appData/templates/blank/project.gbsproj:6-7]()

---

# Page: Settings

# Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/app/App.tsx
- src/components/app/Preferences.tsx
- src/components/settings/SettingsPage.tsx
- src/components/settings/section/SettingsSectionCart.tsx
- src/components/settings/section/SettingsSectionColor.tsx
- src/components/settings/section/SettingsSectionControls.tsx
- src/components/settings/section/SettingsSectionEngineFields.tsx
- src/components/settings/section/SettingsSectionSGB.tsx
- src/components/settings/section/SettingsSectionSceneTypes.tsx
- src/components/settings/section/SettingsSectionSprites.tsx
- src/components/settings/section/SettingsSectionUI.tsx
- src/components/settings/style.tsx
- src/components/ui/form/AppSelect.tsx
- src/components/ui/form/SearchableSettingRow.tsx
- src/components/ui/form/SettingRow.tsx
- src/components/ui/loading/LoadingPane.tsx
- src/components/ui/panels/FloatingPanel.tsx
- src/components/ui/splitpane/SplitPaneHeader.tsx
- src/components/ui/splitpane/style.ts
- src/components/ui/toolbar/Toolbar.tsx
- src/components/world/inspector/scenes/tilemap/SceneTilemapLayersPane.tsx
- src/store/features/engine/engineState.ts
- src/store/features/engine/hooks/useEnabledSceneTypeIds.ts
- src/store/features/engine/hooks/useEngineFieldsDefaultValues.ts
- src/store/features/engine/hooks/useGroupedEngineFields.ts
- test/store/features/metadata/metadataState.test.ts
- test/store/features/project/loadProject.test.ts
- test/store/features/project/saveProject.test.ts
- test/store/features/settings/settingsState.test.ts

</details>



This page details the settings system in GB Studio, covering project configuration state, Redux management, settings page sections, custom engine fields, and global application preferences.

## 1. Overview & Architecture

The settings architecture spans project-level configuration (`SettingsState`), engine schema definitions (`EngineState`), and global editor preferences (`Preferences`). These systems ensure that game parameters, hardware compatibility flags, and user environment choices persist across editor sessions and drive the compilation pipeline.

```mermaid
graph TD
    subgraph "Code Entity Space"
        SS["settingsState.ts"]
        ES["engineState.ts"]
        PF["Preferences.tsx"]
        SP["SettingsPage.tsx"]
        API["renderer/lib/api.ts"]
    end

    subgraph "Natural Language Space"
        ProjectSettings["Project Configuration Hub"]
        EngineSchema["Engine Fields & Scene Types"]
        AppPrefs["Global Application Preferences"]
        EditorUI["Settings UI Sections"]
    end

    ProjectSettings -->|"managed by"| SS
    EngineSchema -->|"managed by"| ES
    AppPrefs -->|"managed by"| PF
    EditorUI -->|"rendered by"| SP
    PF -->|"invokes IPC"| API

    class SS,ES,PF,SP,API highlight
```
Sources: [src/store/features/engine/engineState.ts:1-74](), [src/components/app/Preferences.tsx:48-207](), [src/components/app/App.tsx:10-11]()

---

## 2. Settings State & Redux Reducers

Project settings are maintained in the Redux store via `settingsState.ts` and tested extensively in `test/store/features/settings/settingsState.test.ts`. They control initial player coordinates, world scrolling, display modes, debugging flags, and script event presets.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        SR["settingsState.ts reducer"]
        ACT["settingsActions"]
        TR["settingsState.test.ts"]
    end

    subgraph "Actions"
        A1["editSettings"]
        A2["editPlayerStartAt"]
        A3["addScriptEventPreset"]
        A4["resizeTilemapLayers"]
    end

    TR -->|"invokes"| ACT
    ACT -->|"dispatches"| A1
    ACT -->|"dispatches"| A2
    ACT -->|"dispatches"| A3
    ACT -->|"dispatches"| A4
    A1 -->|"updates"| SR
    A2 -->|"updates"| SR
    A3 -->|"updates"| SR
    A4 -->|"anchors start position"| SR

    class SR,ACT,TR highlight
```

Key Redux actions include:
- `editSettings`: Updates arbitrary configuration properties on the active project resource [test/store/features/settings/settingsState.test.ts:16-25]().
- `editPlayerStartAt`: Modifies `startSceneId`, `startX`, and `startY` while ensuring player bounds remain anchored during tilemap resizing operations [test/store/features/settings/settingsState.test.ts:27-40]().
- `addScriptEventPreset`: Registers custom script event preset configurations mapped to event IDs [test/store/features/settings/settingsState.test.ts:195-217]().

Sources: [test/store/features/settings/settingsState.test.ts:1-217]()

---

## 3. Settings Page Sections & UI Layout

The settings page UI (`SettingsPage.tsx`) provides structured layout controls using specialized form primitive components defined in `SettingRow.tsx`. 

```mermaid
classDiagram
    class SettingRow {
        $indent: number
        $isCheckbox: boolean
    }
    class SettingRowLabel {
        $sectionHeading: boolean
        $disabled: boolean
    }
    class SettingRowInput {
        width: 300px
    }
    class SettingRowUnits {
        margin-left: 10px
    }
    class SettingsSidebarContainer {
        container-type: inline-size
    }

    SettingRow --> SettingRowLabel : contains
    SettingRow --> SettingRowInput : contains
    SettingRow --> SettingRowUnits : contains
    SettingsSidebarContainer --> SettingRow : wraps
```

The settings interface is partitioned into functional categories:
- **Game Settings**: Initial spawn point, move speed, animation speed, and facing direction.
- **Color & Display**: Color modes (`mono`, `mixed`, `color`), correction settings, and default palettes.
- **SGB & Hardware**: Super Game Boy support, cartridge types (`mbc3`, `mbc5`), and batteryless flags.
- **Controls & UI**: Custom control bindings, default fonts, and editor scaling.
- **Build & Debug**: Compiler presets, debug file generation, and warning log triggers.

Sources: [src/components/ui/form/SettingRow.tsx:1-154](), [src/components/app/App.tsx:10-11]()

---

## 4. Engine Fields & Scene Types

Engine configurations are governed by `engineState.ts`, which loads the engine schema (`EngineSchema`) containing fields, scene types, constants, and lookup tables [src/store/features/engine/engineState.ts:1-74]().

```mermaid
classDiagram
    class EngineState {
        loaded: boolean
        fields: EngineFieldSchema[]
        lookup: Record~string, EngineFieldSchema~
        sceneTypes: SceneTypeSchema[]
        consts: Record~string, number~
        defaultEngineFieldId: string
    }

    class EngineFieldSchema {
        key: string
        sceneType: string
        label: string
        group: string
        type: EngineFieldType
        cType: EngineFieldCType
        defaultValue: any
        min: number
        max: number
    }

    class SceneTypeSchema {
        key: string
        label: string
        files: string[]
        collisionTiles: CollisionTileDef[]
        extraActorCollisionFlags: ExtraActorCollisionFlagDef[]
    }

    EngineState --> EngineFieldSchema : fields
    EngineState --> SceneTypeSchema : sceneTypes
```

Engine fields support multiple types (`number`, `slider`, `checkbox`, `select`, `label`, `togglebuttons`, `mask`, `animationstate`) and C types (`UBYTE`, `UWORD`, `BYTE`, `WORD`, `define`) [src/store/features/engine/engineState.ts:11-21](). Scene types define specialized collision tiles and extra actor collision flags [src/store/features/engine/engineState.ts:51-65]().

Sources: [src/store/features/engine/engineState.ts:1-131]()

---

## 5. Application Preferences

Global editor preferences are managed via `Preferences.tsx` and external helper components like `AppSelect.tsx` [src/components/app/Preferences.tsx:1-207](), [src/components/ui/form/AppSelect.tsx:1-60]().

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        PF["Preferences.tsx"]
        AS["AppSelect.tsx"]
        API["API.settings"]
        DL["API.dialog"]
    end

    subgraph "User Actions"
        U1["Select Tmp Directory"]
        U2["Configure External Image/Music Editor"]
        U3["Configure Emulator Path"]
        U4["Set UI Zoom Scale"]
        U5["Set Tracker Key Bindings"]
    end

    U1 -->|"calls"| DL
    U1 -->|"saves"| API
    U2 -->|"uses"| AS
    U3 -->|"uses"| AS
    U4 -->|"persists"| API
    U5 -->|"persists"| API

    class PF,AS,API,DL highlight
```

Key preference items include:
- **Temporary Directory (`tmpDir`)**: Configurable via directory pickers and restored via `API.paths.getTmpPath()` [src/components/app/Preferences.tsx:62-132]().
- **External Applications**: Image and music editor executable paths selected through `AppSelect` components [src/components/app/Preferences.tsx:183-200](), [src/components/ui/form/AppSelect.tsx:14-60]().
- **UI Zoom & Key Bindings**: UI scale scaling values and tracker key input modes (linear vs. piano) [src/components/app/Preferences.tsx:29-39](), [src/components/app/Preferences.tsx:72-88]().

Sources: [src/components/app/Preferences.tsx:1-207](), [src/components/ui/form/AppSelect.tsx:1-60]()

---

## 6. Compilation & Runtime Impact

Project settings and engine fields dictate compilation behaviors. The build system reads these values to construct command-line flags, generate GBVM memory layouts, and configure cart headers (`mbc3`/`mbc5`, CGB color flags, audio drivers).

Sources: [src/store/features/engine/engineState.ts:100-127](), [src/components/app/Preferences.tsx:48-70]()

---

# Page: Build & Export

# Build & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/apps/gb-studio-cli/gb-studio-cli.ts
- src/apps/gb-studio/main.ts
- src/apps/gb-studio/project/initProject.ts
- src/components/app/PluginsManager.tsx
- src/components/debugger/DebuggerRomUsage.tsx
- src/components/forms/PluginTypeSelect.tsx
- src/components/music/piano/PianoRollPlaybackController.tsx
- src/components/plugins/PluginManagerPlugins.tsx
- src/components/plugins/PluginManagerRepos.tsx
- src/components/plugins/style.tsx
- src/components/ui/hooks/use-vertical-split-pane.ts
- src/lib/compiler/buildProject.ts
- src/lib/compiler/buildResult.ts
- src/lib/compiler/buildRunner.ts
- src/lib/compiler/buildUsage.ts
- src/lib/compiler/buildWorker.ts
- src/lib/compiler/ejectBuild.ts
- src/lib/compiler/enginePlugins.ts
- src/lib/electron/dialog/confirmDeletePluginRepository.ts
- src/lib/pluginManager/globalPlugins.ts
- src/lib/pluginManager/project.ts
- src/lib/pluginManager/repo.ts
- src/lib/pluginManager/types.ts
- src/lib/project/ejectEngineToDir.ts
- src/renderer/lib/api/setup.ts
- src/shared/lib/plugins/pluginHelpers.ts
- src/store/features/buildGame/buildGameActions.ts
- src/store/features/debugger/debuggerState.ts
- src/store/features/project/projectActions.ts
- src/store/features/tracker/trackerActions.ts
- src/store/features/tracker/trackerHelpers.ts
- src/store/features/webTemplates/webTemplatesState.ts
- test/compiler/buildProject.test.ts
- test/compiler/buildRunner.test.ts
- test/compiler/buildUsage.test.ts
- test/compiler/buildWorker.test.ts
- test/compiler/enginePluginAttribution.test.ts
- test/compiler/enginePlugins.test.ts
- test/components/ui/hooks/use-vertical-split-pane.test.ts
- test/helpers/pluginHelpers.test.ts
- test/main/main.test.ts
- test/store/features/buildGame/buildGameActions.test.ts
- test/store/features/tracker/trackerState.test.ts

</details>



This page documents the build and export system in GB Studio, which compiles project resources into playable Game Boy ROMs (`.gb`/`.gbc`), Web builds, and Analogue Pocket (`.pocket`) binaries. It covers the `buildGame` action lifecycle, thread orchestration, engine ejection, export targets, and web template handling.

---

## Purpose & Scope

The build and export subsystem bridges visual project state (scenes, actors, triggers, scripts, assets) with native build toolchains (GBDK, RGBDS) and emulators (`binjgb`). It provides both Electron GUI integration via Redux middleware and headless CLI capabilities (`gb-studio-cli`), while tracking memory consumption and artifact generation.

---

## 1. Build Orchestration & `buildGame` Actions

The build process is initialized through Redux actions (`buildGameActions`) managed by middleware that invokes background worker threads (`src/lib/compiler/buildWorker.ts`) via runner utilities (`src/lib/compiler/buildRunner.ts`).

```mermaid
flowchart TB
    subgraph "Code Entity Space"
        BGAction["buildGameActions.ts"] -->|dispatches| BGWorker["buildWorker.ts"]
        BGWorker -->|calls| CompData["compileData.ts"]
        BGWorker -->|calls| EjectBld["ejectBuild.ts"]
        BGWorker -->|calls| MakeBld["makeBuild.ts"]
        BGWorker -->|invokes| BldRunner["buildRunner.ts"]
    end
    
    subgraph "Natural Language Space"
        UserReq["User Request / GUI Button"] --> BGAction
        BuildPipeline["Full Compilation Pipeline"] --> BGWorker
    end
```

Sources:
- [src/lib/compiler/buildWorker.ts:49-135]()
- [src/lib/compiler/buildRunner.ts:1-74]()
- [src/lib/compiler/buildProject.ts:25-93]()

---

## 2. Engine Ejection (`ejectBuild`)

When a project is built or explicitly ejected, the engine source code is prepared via `ejectBuild` (`src/lib/compiler/ejectBuild.ts`). This process copies the default core engine, applies local project overrides from `assets/engine`, prunes unused scene type files, and patches engine field `#define` macros.

```mermaid
flowchart TD
    Start["ejectBuild()"] --> Clean["Clear outputRoot using rmdir"]
    Clean --> CopyDefault["Copy defaultEngineRoot (ignoring git/tests)"]
    CopyDefault --> CheckLocal["Copy local project core (assets/engine)"]
    CheckLocal --> Prune["Filter & remove unused scene type files"]
    Prune --> Plugins["Apply engine plugins via applyEnginePlugins"]
    Plugins --> Defines["Patch C defines from engineFieldValues"]
    Defines --> OutputDirs["Ensure include/data, src/data, obj, build/rom"]
```

During engine ejection, the compiler evaluates `engineSchema.fields` that specify a `cType === "define"` and a `file` attribute, replacing default values with project-specific settings configured in the editor [src/lib/compiler/ejectBuild.ts:158-207]().

Sources:
- [src/lib/compiler/ejectBuild.ts:48-215]()
- [src/lib/compiler/enginePlugins.ts:1-50]()

---

## 3. ROM, Web, and Pocket Export Formats

Once the compilation worker completes the preparation and make phases, `buildProject` (`src/lib/compiler/buildProject.ts`) handles target-specific packaging:

| Build Type | Processing Steps | Output Artifacts |
| :--- | :--- | :--- |
| **ROM** | Invokes `makeBuild` to assemble object files via RGBDS/GBDK into a ROM binary. | `build/rom/game.gb`, `.map`, `.noi` [test/main/main.test.ts:74-83]() |
| **Web** | Performs ROM build, then executes `exportWebBuild` to copy emulator assets and inject custom web templates. | `build/web/` containing HTML, JS, and ROM files [src/lib/compiler/buildProject.ts:65-75]() |
| **Pocket** | Performs ROM build, creates `build/pocket` directory, and copies the ROM binary. | `build/pocket/game.gb` (or custom romFilename) [src/lib/compiler/buildProject.ts:76-81]() |

Sources:
- [src/lib/compiler/buildProject.ts:25-93]()
- [src/lib/compiler/buildWorker.ts:49-135]()

---

## 4. Web Templates & Customization

Web exports rely on web templates that define the wrapper HTML, JavaScript runtime, and emulator initialization for browser deployment. 

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        WebBuild["webBuild.ts"] -->|reads template| TemplateDir["Web Template Directory"]
        WebBuild -->|injects metadata| HTMLOutput["index.html"]
        WebBuild -->|copies binary| RomCopy["game.gb"]
    end
    
    subgraph "Natural Language Space"
        CustomTemplate["Custom Web Template"] --> TemplateDir
        BrowserExport["Browser Export Package"] --> HTMLOutput
    end
```

Projects can specify a custom web template via `project.settings.webTemplate` or fall back to the default web template [src/lib/compiler/buildProject.ts:65-75]().

Sources:
- [src/lib/compiler/buildProject.ts:65-75]()
- [src/apps/gb-studio/main.ts:52-54]()

---

## 5. Build Artifacts & Memory Usage Tracking

The build system generates a `BuildManifest` containing artifact paths and cart type information [test/main/main.test.ts:74-83](). Memory usage and ROM capacity are calculated via `collectBuildUsage` and `calculateMemoryUsage`, evaluating bank utilization against limits like MBC3 or MBC5 capacities [test/compiler/buildUsage.test.ts:94-128]().

Sources:
- [src/lib/compiler/buildUsage.ts:97-150]()
- [test/main/main.test.ts:74-83]()
- [src/components/debugger/DebuggerRomUsage.tsx:90-125]()

---

# Page: Migration & Versioning

# Migration & Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- appData/engine/engine.json
- src/lib/project/ejectEngineChangelog.ts
- src/lib/project/loadProjectData.ts
- src/lib/project/migration/helpers.ts
- src/lib/project/migration/legacy/migrateLegacyProjectVersions.ts
- src/lib/project/migration/migrateProjectResources.ts
- src/lib/project/migration/versions/410to420.ts
- src/lib/project/migration/versions/420to500.ts
- src/shared/lib/scripts/walk.ts
- src/shared/lib/variables/extractVariableReferences.ts
- test/helpers/walk.test.ts
- test/migrate/migrateProjectResources.test.ts
- test/migrate/migrationHelpers.test.ts
- test/migrate/versions/migrate410to420.test.ts
- test/migrate/versions/migrate420to500.test.ts
- test/variables/extractVariableReferences.test.ts

</details>



## Purpose and Scope

This document details the architecture and implementation of project resource migrations, legacy version migration, engine changelogs, and version verification in GB Studio (`https://github.com/chrismaltby/gb-studio`). It covers how projects transition across application releases, how resource transformations (`migrateProjectResources`) are pipelined, how legacy version files (`migrateLegacyProject`) are upgraded, and how custom engine version changes (`ejectEngineChangelog`) are tracked.

Sources: [src/lib/project/loadProjectData.ts:34-94](), [src/lib/project/migration/migrateProjectResources.ts:46-57]()

---

## 1. Project Resource Migrations Architecture

When a project is loaded via `loadProject` in `src/lib/project/loadProjectData.ts`, the project JSON file is inspected. If it contains metadata resources (`isProjectMetadataResource`), standard resource loading is executed. Otherwise, legacy migration is triggered [src/lib/project/loadProjectData.ts:84-90](). 

Subsequent resource changes across minor/patch increments are processed sequentially through an array of `ProjectResourcesMigration` objects via `migrateProjectResources`.

```mermaid
flowchart TD
    A["loadProject (loadProjectData.ts)"] --> B{"isProjectMetadataResource"}
    B -->|"No"| C["migrateLegacyProject (legacy/)"]
    B -->|"Yes"| D["loadProjectResources"]
    C --> E["migrateProjectResources (migrateProjectResources.ts)"]
    D --> E
    E --> F["applyProjectResourcesMigration"]
    F --> G["Return Migrated CompressedProjectResources"]

    sub:CodeEntities
    A --- loadProjectData.ts
    C --- migrateLegacyProject.ts
    E --- migrateProjectResources.ts
    F --- helpers.ts
```

### Key Functions and Migration Chaining
- `loadProject`: Entry point that orchestrates loading script event handlers, reading project JSON, running legacy or modern resource loaders, and passing results to `migrateProjectResources` [src/lib/project/loadProjectData.ts:78-94]().
- `migrateProjectResources`: Reduces an array of incremental version migrations (`migrate410r1To420r1`, `migrate420r10To500r1`, etc.) over the `CompressedProjectResources` structure [src/lib/project/migration/migrateProjectResources.ts:24-57]().
- `pipeMigrationFns`: Combines multiple script-event or resource-level transformation functions into a single step [src/lib/project/migration/versions/410to420.ts:8-9](), [src/lib/project/migration/versions/420to500.ts:4]().

Sources: [src/lib/project/loadProjectData.ts:78-96](), [src/lib/project/migration/migrateProjectResources.ts:24-57]()

---

## 2. Legacy Version Migration

Older projects lacking `_version` metadata or structured under pre-4.0 schemas must undergo legacy migration. The legacy migration pipeline resides in `src/lib/project/migration/legacy/`.

```mermaid
flowchart LR
    A["ProjectData (v1 - v4.1)"] --> B["migrateLegacyProject"]
    B --> C["migrateLegacyProjectVersions"]
    C --> D["mapScenesScript / mapScript"]
    D --> E["CompressedProjectResources"]

    sub:CodeEntities
    B --- migrateLegacyProject.ts
    C --- migrateLegacyProjectVersions.ts
    D --- walk.ts
```

### Legacy Migration Mechanics
- `migrateLegacyProject`: Converts flat or legacy-structured project dicts into the modern compressed entity resource model.
- `mapScenesScript` / `mapScript`: Recursively traverse actor scripts, trigger scripts, and scene-level events within `src/shared/lib/scripts/walk.ts` to upgrade command argument schemas [src/lib/project/migration/legacy/migrateLegacyProjectVersions.ts:17-21]().

Sources: [src/lib/project/loadProjectData.ts:34-90](), [src/shared/lib/scripts/walk.ts:52-72]()

---

## 3. Incremental Version Migrations

Incremental migrations handle structural modifications between minor releases (e.g., transitioning from `4.2.0-r10` to `5.0.0-r1`). These migrations frequently involve upgrading script argument shapes, converting scalar numbers to `ScriptValue` objects, or injecting default engine field values.

```mermaid
flowchart TD
    sub:MigrationPipeline ["Incremental Migration Pipeline (migrateProjectResources.ts)"]
    A["migrate410r1To420r1"] --> B["migrate420r1To420r2"]
    B --> C["migrate420r2To420r3"]
    C --> D["..."]
    D --> E["migrate420r10To500r1"]
    E --> F["migrate500r1To500r2"]

    sub:CodeEntities
    E --- 420to500.ts
    F --- 420to500.ts
```

### Example: Variable & Data Table Migration (`4.2.0` to `5.0.0`)
When migrating from version `4.2.0` to `5.0.0`, `migrate420r10To500r1Variables` scans all script events using `extractVariableIdsFromScriptEvent` to discover unnamed global variable references and instantiate corresponding global variable records [src/lib/project/migration/versions/420to500.ts:110-175]().

```typescript
export const migrate420r10To500r1Variables: ProjectResourcesMigrationFn = (
  resources,
  context,
) => {
  // Extracts and populates missing global variables referenced in scripts
  ...
};
```

Sources: [src/lib/project/migration/versions/420to500.ts:110-185](), [src/shared/lib/variables/extractVariableReferences.ts:83-159]()

---

## 4. Engine Changelog & Ejection

GB Studio tracks engine version deltas in `src/lib/project/ejectEngineChangelog.ts`. This file exports an array of `EngineChange` entries documenting modified files, bug fixes, and feature additions per engine revision (`X.Y.Z-eN`).

```typescript
type EngineChange = {
  version: string;
  description: string;
  modifiedFiles: string[];
};
```

```mermaid
sequenceDiagram
    participant Editor as "Project Editor"
    participant EngineLog as "ejectEngineChangelog.ts"
    participant Schema as "engine.json"

    Editor->>EngineLog: ejectEngineChangelog(currentVersion)
    EngineLog->>EngineLog: Find version index in changes[]
    EngineLog->>EngineLog: Flatten & uniq modifiedFiles
    EngineLog->>Editor: Return EngineChange[] & File diff list
    Editor->>Schema: loadEngineSchema()
    Schema->>Editor: EngineSchema
```

### Key Functions
- `isKnownEngineVersion`: Verifies if a given string matches any tracked engine release [src/lib/project/ejectEngineChangelog.ts:819-821]().
- Engine schema version alignment is validated against `appData/engine/engine.json` [appData/engine/engine.json:1-3]().

Sources: [src/lib/project/ejectEngineChangelog.ts:5-9](), [appData/engine/engine.json:1-3]()

---

## 5. Migration Testing & Validation

Migration reliability is guaranteed by comprehensive test suites located under `test/migrate/`. These tests assert that legacy or older resource layouts transform precisely into target schema definitions without mutating input references.

```mermaid
flowchart LR
    A["Jest Test Suite"] --> B["migrate410to420.test.ts"]
    A --> C["migrate420to500.test.ts"]
    A --> D["migrateProjectResources.test.ts"]
    B --> E["Verify Event Args Upgrades"]
    C --> F["Verify Variable Extraction"]

    sub:CodeEntities
    B --- migrate410to420.test.ts
    C --- migrate420to500.test.ts
    D --- migrateProjectResources.test.ts
```

Sources: [test/migrate/versions/migrate420to500.test.ts:1-161](), [test/migrate/versions/migrate410to420.test.ts:1-95]()

---

# Page: Developer Tools

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/chores.yml
- .github/workflows/main.yml
- .github/workflows/web.yml
- .nvmrc
- LICENSE
- README.md
- gbstudio.gif
- src/apps/gb-studio/forge.config.js
- src/assets/app/icon/128x128.png
- src/assets/app/icon/16x16.png
- src/assets/app/icon/256x256.png
- src/assets/app/icon/32x32.png
- src/assets/app/icon/48x48.png
- src/assets/app/icon/512x512.png

</details>



This page provides an overview of tools, workflows, and extension points available for developers working with or extending GB Studio. These utilities allow programmatic building, internationalization, UI customization, plugin integration, testing, and automated maintenance. 

For deep technical details on specific sub-topics, see the respective child pages:
- [CLI Tools](#8.1)
- [Internationalization](#8.2)
- [UI Theming](#8.3)
- [Plugin System](#8.4)
- [Testing & CI](#8.5)
- [Credits & Contributors Pipeline](#8.6)

## Overview & Development Setup

GB Studio is structured as an Electron application paired with build-time compilation tools (`gb-studio-cli`, `fetchDependencies.ts`). Setting up a local development environment requires Node.js 24 LTS as specified in `[.nvmrc:1]`, corepack, and fetching platform-specific tool binaries (such as GBDK and GBVM) via `npm run fetch-deps` [README.md:25-42]().

Title: "Developer Tools and Code Entities"
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Dev["Developer Workspace"]
        CLI["CLI Commands"]
        L10N["Localization Files"]
        CI["CI Workflows"]
    end

    subgraph "Code Entity Space"
        PackageJson["package.json"]
        NvmRc[".nvmrc"]
        FetchDeps["src/scripts/fetchDependencies.ts"]
        LangDir["src/lang/"]
        Workflows[".github/workflows/main.yml"]
    end

    Dev --> NvmRc
    Dev --> PackageJson
    CLI --> FetchDeps
    L10N --> LangDir
    CI --> Workflows
```
Sources: [README.md:25-47](), [.nvmrc:1](), [.github/workflows/main.yml:1-41]()

## CLI Tools

The command-line interface (`gb-studio-cli`) enables programmatic building, packaging, and exporting of `.gbsproj` projects without needing the graphical editor UI [README.md:49-59](). It supports target exports for GBDK source trees, standalone Game Boy ROMs (`make:rom`), Analogue Pocket assets (`make:pocket`), and web browser bundles (`make:web`) [README.md:70-106]().

For detailed documentation on commands, webpack configurations, and helper scripts, see [CLI Tools](#8.1).

Sources: [README.md:49-115]()

## Internationalization

GB Studio supports multi-language UI translation through structured JSON locale dictionaries located in the `src/lang/` directory [README.md:138-141](). The system handles right-to-left (RTL) layout flags, key section organization, and provides helper scripts to scan for missing translation keys against the English base dictionary [README.md:142-148]().

For detailed information on the translation system, initialization, and character encodings, see [Internationalization](#8.2).

Sources: [README.md:138-148]()

## UI Theming

The application layout is styled using a centralized theme system supporting light and dark modes, high-contrast options, and platform-specific window variants. Styles and UI primitives coordinate with a dynamic theme provider to maintain visual consistency across all editor windows.

For detailed documentation on themes, global styles, and component styling, see [UI Theming](#8.3).

Sources: [src/apps/gb-studio/forge.config.js:93-160]()

## Plugin System

GB Studio features an extensible plugin architecture allowing developers to inject custom script events, UI panes, custom export formats, and compiler engine extensions. Plugins can be loaded at the global user level or scoped locally to specific projects via the plugin manager UI.

For comprehensive documentation on the plugin manager, repository structures, and engine plugins, see [Plugin System](#8.4).

Sources: [src/apps/gb-studio/forge.config.js:153-160]()

## Testing & CI

Automated validation relies on Jest test suites, component snapshots, and isolated fixture projects stored under `test/projects`. Continuous integration is governed by GitHub Actions workflows defined in `.github/workflows/` which handle cross-platform compilation, test execution, and release artifact generation [.github/workflows/main.yml:1-190]().

Title: "CI Pipeline and Workflow Entities"
```mermaid
flowchart TD
    subgraph "CI Pipeline"
        Trigger["GitHub Push / Schedule"]
        TestJob["Test Job (ubuntu-latest)"]
        DeployJob["Matrix Build Job"]
    end

    subgraph "Code Entities"
        MainYml[".github/workflows/main.yml"]
        WebYml[".github/workflows/web.yml"]
        ChoresYml[".github/workflows/chores.yml"]
        JestConfig["jest.config.js"]
    end

    Trigger --> MainYml
    Trigger --> WebYml
    Trigger --> ChoresYml
    MainYml --> TestJob
    TestJob --> JestConfig
    TestJob --> DeployJob
```
For complete details on Jest configurations, mock strategies, and CI pipelines, see [Testing & CI](#8.5).

Sources: [.github/workflows/main.yml:1-190](), [.github/workflows/web.yml:1-74](), [.github/workflows/chores.yml:1-65]()

## Credits & Contributors Pipeline

GB Studio maintains up-to-date acknowledgments of community contributors and Patreon supporters via automated sync scripts. Data files (`contributors.json` and `patrons.json`) are synchronized against GitHub and Patreon APIs during scheduled nightly chores or pre-release pipeline steps [.github/workflows/chores.yml:30-49]().

For detailed information on the data structures and fetch scripts, see [Credits & Contributors Pipeline](#8.6).

Sources: [.github/workflows/main.yml:98-107](), [.github/workflows/chores.yml:30-49]()

---

# Page: CLI Tools

# CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/apps/gb-studio-cli/gb-studio-cli.ts
- src/apps/gb-studio-cli/webpack.cli.config.js
- src/apps/gb-studio/main.ts
- src/apps/gb-studio/project/initProject.ts
- src/apps/gb-studio/webpack.main.config.js
- src/apps/gbs-music-web/components/MusicWebStatusBanner.tsx
- src/apps/gbs-music-web/components/hooks/useMusicWebUpdate.ts
- src/apps/gbs-music-web/lang/auditMusicWebL10N.js
- src/apps/gbs-music-web/lang/musicWebL10NManifest.json
- src/apps/gbs-music-web/lang/musicWebLocales.js
- src/apps/gbs-music-web/lang/musicWebLocalesPlugin.js
- src/apps/gbs-music-web/lib/reloadOnError.ts
- src/components/debugger/DebuggerRomUsage.tsx
- src/lib/compiler/buildProject.ts
- src/lib/compiler/buildResult.ts
- src/lib/compiler/buildRunner.ts
- src/lib/compiler/buildUsage.ts
- src/lib/compiler/buildWorker.ts
- src/renderer/lib/api/setup.ts
- src/shared/lib/uge/display.ts
- src/store/features/buildGame/buildGameActions.ts
- src/store/features/debugger/debuggerState.ts
- src/store/features/project/projectActions.ts
- test/compiler/buildProject.test.ts
- test/compiler/buildRunner.test.ts
- test/compiler/buildUsage.test.ts
- test/compiler/buildWorker.test.ts
- test/main/main.test.ts
- test/store/features/buildGame/buildGameActions.test.ts

</details>



GB Studio provides a command-line interface (CLI) tool (`gb-studio-cli`) that enables building and exporting GB Studio projects without using the graphical user interface. This document explains how to install, use, and integrate the CLI tools in your workflows, detailing its webpack configuration, helper scripts, and command execution flow.

For information about the actual build system that powers both the CLI and GUI, see [Build & Export](#7.3).

## Installation and Build Configuration

The GB Studio CLI can be built from source code using the provided webpack configuration specifically tailored for the CLI application (`src/apps/gb-studio-cli/webpack.cli.config.js`).

### Installing from Source

```bash
# Clone the repository (if you haven't already)
git clone https://github.com/chrismaltby/gb-studio.git
cd gb-studio

# Install dependencies
corepack enable
yarn
npm run fetch-deps

# Build the CLI
npm run make:cli

# Make the CLI globally accessible
yarn link

# Verify installation
$(yarn bin gb-studio-cli) -V
```

Sources: [README.md:49-68]()

### Webpack Configuration for CLI

The CLI is bundled independently from the Electron application using a dedicated webpack configuration file (`src/apps/gb-studio-cli/webpack.cli.config.js`). This bundles entry points such as `src/apps/gb-studio-cli/gb-studio-cli.ts` into a standalone Node-compatible executable script.

Sources: [src/apps/gb-studio-cli/webpack.cli.config.js:1-50]()

## Command Reference

The GB Studio CLI (`src/apps/gb-studio-cli/gb-studio-cli.ts`) parses arguments to execute build actions via core compilation helpers like `buildProject` [src/lib/compiler/buildProject.ts:25-93]() and `buildWorker` [src/lib/compiler/buildWorker.ts:49-135]().

### Export Project

Exports a complete GBDK project from a `.gbsproj` file:

```bash
$(yarn bin gb-studio-cli) export path/to/project.gbsproj out/
```

### Export Data Only

Exports only the `src/data` and `include/data` directories:

```bash
$(yarn bin gb-studio-cli) export -d path/to/project.gbsproj out/
```

### Make ROM

Compiles a project into a Game Boy ROM file:

```bash
$(yarn bin gb-studio-cli) make:rom path/to/project.gbsproj out/game.gb
```

### Make Pocket

Creates an Analogue Pocket compatible build:

```bash
$(yarn bin gb-studio-cli) make:pocket path/to/project.gbsproj out/game.pocket
```

### Make Web

Creates a web-playable version of the game:

```bash
$(yarn bin gb-studio-cli) make:web path/to/project.gbsproj out/
```

Sources: [README.md:70-105](), [src/lib/compiler/buildProject.ts:25-93]()

## Architecture and Command Execution Flow

The CLI tool integrates with GB Studio's core compilation pipeline, mirroring the capabilities available in the GUI application [src/store/features/buildGame/buildGameActions.ts:37-124]().

### CLI Command Flow and Code Entities

The following diagram bridges natural language operations to the underlying code entities (`gb-studio-cli.ts`, `buildProject.ts`, `buildWorker.ts`) responsible for processing commands:

```mermaid
flowchart LR
    User["User"] --> |"CLI Arguments"| CLI["gb-studio-cli.ts"]
    CLI --> |"export / make:*"| BuildProj["buildProject.ts"]
    BuildProj --> |"Spawn Worker"| Worker["buildWorker.ts"]
    Worker --> |"Compile Data"| CompileData["compileData.ts"]
    Worker --> |"Eject Build"| EjectBuild["ejectBuild.ts"]
    Worker --> |"Make Binary"| MakeBuild["makeBuild.ts"]
    MakeBuild --> |"Artifacts"| Output["Build Artifacts (.gb, .pocket, web)"]
```

Sources: [src/apps/gb-studio-cli/gb-studio-cli.ts:1-50](), [src/lib/compiler/buildProject.ts:25-93](), [src/lib/compiler/buildWorker.ts:49-135]()

### CLI in the GB Studio Architecture

```mermaid
graph TB
    subgraph "Interface Layer"
        GUI["Electron GUI src/apps/gb-studio/main.ts"]
        CLI["CLI Tool src/apps/gb-studio-cli/gb-studio-cli.ts"]
    end
    
    subgraph "Core Engine"
        Project["Project Loader src/lib/project/loadProjectData.ts"]
        Compiler["Compilation Pipeline src/lib/compiler/compileData.ts"]
        Worker["Build Worker src/lib/compiler/buildWorker.ts"]
    end
    
    subgraph "Output Layer"
        ROM["Game Boy ROM .gb"]
        Web["Web Build /web"]
        Pocket["Pocket Build .pocket"]
    end
    
    GUI --> Project
    CLI --> Project
    Project --> Compiler
    Compiler --> Worker
    Worker --> ROM
    Worker --> Web
    Worker --> Pocket
```

Sources: [src/apps/gb-studio-cli/gb-studio-cli.ts:1-50](), [src/lib/compiler/buildWorker.ts:49-135]()

## Integration with Dependencies and Helper Scripts

The CLI relies on platform binaries (such as `rgbds` and `gbdk`) fetched via helper scripts.

### Dependency Fetching System

```mermaid
flowchart TB
    CLI["gb-studio-cli"] --> |"Requires Toolchain"| GBDK["GBDK & RGBDS Binaries"]
    FetchDeps["fetchDependencies.ts"] --> |"Downloads Binaries"| GBDK
    
    subgraph "Platform Targets"
        Darwin_ARM["darwin-arm64"]
        Darwin_X64["darwin-x64"]
        Linux_X64["linux-x64"]
        Win32_X64["win32-x64"]
    end
    
    GBDK --> Darwin_ARM
    GBDK --> Darwin_X64
    GBDK --> Linux_X64
    GBDK --> Win32_X64
```

Sources: [src/scripts/fetchDependencies.ts:11-41]()

## CI/CD Integration

The GB Studio CLI is used in automated build pipelines and matrix testing workflows.

### GitHub Actions Workflow

```mermaid
flowchart TD
    Push["Push to Repository"] --> CI["GitHub Actions CI .github/workflows/main.yml"]
    CI --> Test["Run Tests"]
    Test --> |"Success"| BuildMatrix["Start Build Matrix"]
    
    BuildMatrix --> OS["Build across OS Targets"]
    OS --> |"Uses CLI"| FetchDeps["Fetch Dependencies"]
    FetchDeps --> Package["Build Package & Run CLI Tests"]
```

Sources: [.github/workflows/main.yml:14-171]()

## Use Cases

| Use Case | Description | Example Command |
|----------|-------------|----------------|
| Automated Builds | Integrate GB Studio games into CI/CD pipelines | `gb-studio-cli make:rom project.gbsproj build/game.gb` |
| Batch Processing | Process multiple projects via shell scripts | Script running `make:rom` on multiple inputs |
| Headless Environments | Build games on remote servers without GUI | `gb-studio-cli make:web project.gbsproj public_html/` |

Sources: [README.md:70-105]()

## Limitations

1. Project authoring and visual editing should be performed via the Electron GUI editor.
2. The CLI is focused on compilation, building, and exporting.
3. Platform binary toolchains must be fetched and present for compilation steps to succeed.

Sources: [README.md:49-68]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/apps/gb-studio/menu.ts
- src/components/ui/hooks/use-select-all.ts
- src/components/world/WorldHelp.tsx
- src/lang/de.json
- src/lang/es.json
- src/lang/fr-FR.json
- src/lang/fr.json
- src/lang/id.json
- src/lang/it-IT.json
- src/lang/it.json
- src/lang/ja.json
- src/lang/ko.json
- src/lang/pl.json
- src/lang/pt-BR.json
- src/lang/pt-PT.json
- src/lang/ru.json
- src/lang/sco.json
- src/lang/zh-CN.json
- src/lib/helpers/appSettings.ts
- src/lib/helpers/getTmp.ts
- src/lib/helpers/updateChecker.ts
- src/lib/lang/initElectronL10N.ts
- src/lib/project/migrateWarning.ts
- src/renderer/lib/helpers/dom.ts
- src/shared/lib/helpers/promise.ts
- src/shared/lib/menu/types.ts
- test/__mocks__/electron-settings.js

</details>



This page provides full technical details on the internationalization (i18n) and localization (l10n) system in GB Studio. It covers language file organization in `src/lang/`, backend initialization logic in `src/lib/lang/initElectronL10N.ts`, translation lookups, encoding handling, and runtime language switching across the Electron main and renderer processes.

## Initialization and Localization Pipeline

The localization system initializes during application startup in the Electron main process via `initElectronL10N.ts`. It detects the user's preferred language via app settings or system locale, reads the corresponding JSON locale file from disk, and populates the translation lookup store using `setL10NData`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSetting["User Setting (localesSettingKey)"]
        SystemLocale["System Locale (app.getLocale())"]
        JSONFiles["Locale Files (src/lang/*.json)"]
    end

    subgraph "Code Entity Space"
        GetAppLocale["getAppLocale() in initElectronL10N.ts"]
        LoadLang["loadLanguage(locale) in initElectronL10N.ts"]
        SetData["setL10NData() in shared/lib/lang/l10n.ts"]
        EnDefaults["Default English Fallback (en.json)"]
    end

    UserSetting -->|"checked first"| GetAppLocale
    SystemLocale -->|"fallback if unset"| GetAppLocale
    GetAppLocale -->|"returns locale string"| LoadLang
    EnDefaults -->|"setL10NData(en)"| LoadLang
    JSONFiles -->|"fs.readFileSync()"| LoadLang
    LoadLang -->|"setL10NData(translation)"| SetData
```

Sources: [src/lib/lang/initElectronL10N.ts:1-73](), [src/lang/pl.json:1-5]()

### Key Initialization Functions

- `locales`: Scans `localesRoot` using `globSync` to discover all available `.json` translation files and extracts their base names [src/lib/lang/initElectronL10N.ts:12-15]().
- `getAppLocale()`: Asynchronously resolves the locale string by checking project/app settings (`LOCALE_SETTING_KEY`) or falling back to the operating system's locale via `app.getLocale()` [src/lib/lang/initElectronL10N.ts:17-21]().
- `loadLanguage(locale)`: Resets translation state to default English (`en.json`), checks if the target locale is a global plugin translation (`lang.json`), reads and parses the JSON file synchronously with `fs.readFileSync`, and updates the l10n lookup table via `setL10NData` [src/lib/lang/initElectronL10N.ts:28-71](). If parsing fails or the file is missing, it logs warnings and falls back to English [src/lib/lang/initElectronL10N.ts:58-63]().

Sources: [src/lib/lang/initElectronL10N.ts:12-71]()

## Language Files & Structure

Language files are stored as UTF-8 encoded JSON documents in `src/lang/`. Each file contains a root object mapping string keys to translated values, alongside control flags such as `RTL`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        LangJSON["src/lang/pl.json, ja.json, de.json, etc."]
        Keys["Semantic Keys (ACTOR, NAV_GAME_WORLD)"]
    end

    subgraph "Code Entity Space"
        L10NLookup["L10NLookup Type Definition"]
        GetTranslation["getTranslation() helper"]
    end

    LangJSON -->|"parsed as"| L10NLookup
    Keys -->|"looked up by"| GetTranslation
```

Sources: [src/lang/pl.json:1-15](), [src/lib/lang/initElectronL10N.ts:7-40]()

### Structure Example

```json
{
  "RTL": false,
  "GBSTUDIO_DESCRIPTION": "Visual retro game maker",
  "GBSTUDIO_COPYRIGHT": "Distributed under MIT license.",

  "// 1": "UI -------------------------------------------------------",
  "ACTOR": "Actor",
  "TRIGGER": "Trigger",
  "SCENE": "Scene",
  "PROJECT": "Project",

  "// 2": "Navigator ------------------------------------------------",
  "NAV_GAME_WORLD": "Game World",
  "NAV_SPRITES": "Sprites"
}
```

Sources: [src/lang/pl.json:1-21](), [src/lang/ja.json:1-17]()

## Translation Key Patterns

Translation keys follow strict naming prefixes reflecting their UI context:

| Prefix / Pattern | Target UI Context | Code Examples |
|------------------|-------------------|---------------|
| *(None)* | General Entities & Labels | `ACTOR`, `TRIGGER`, `SCENE`, `PROJECT`, `CONSTANT` [src/lang/pl.json:8-14]() |
| `NAV_` | Navigator & Sidebar Views | `NAV_GAME_WORLD`, `NAV_SPRITES`, `NAV_BACKGROUNDS`, `NAV_MUSIC` [src/lang/pl.json:17-27]() |
| `TOOLBAR_` | Main Toolbar & Actions | `TOOLBAR_MODIFIED`, `TOOLBAR_ZOOM_IN`, `TOOLBAR_EXPORT_ROM` [src/lang/pl.json:30-40]() |
| `TOOL_` | Canvas & Editor Tools | `TOOL_SELECT_LABEL`, `TOOL_BRUSH`, `TOOL_FILL` [src/lang/pl.json:46-56]() |
| `SIDEBAR_` | Inspector & Sidebar Tabs | `SIDEBAR_NAVIGATION`, `SIDEBAR_STARTING_SCENE`, `SIDEBAR_SCENES` [src/lang/pl.json:71-91]() |
| `FIELD_` | Form Fields & Inspectors | `FIELD_NAME`, `FIELD_DESCRIPTION`, `FIELD_MOVEMENT_TYPE` [src/lang/pl.json:104-118]() |

Sources: [src/lang/pl.json:7-118](), [src/lang/ja.json:5-113]()

## Dynamic Interpolation and Encodings

The localization parser supports runtime variable substitution using bracketed placeholders (e.g., `{size}`, `{number}`) which are interpolated when strings are retrieved for rendering.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Template["Translation String with {size}"]
        Values["Runtime Variables (size: 8)"]
    end

    subgraph "Code Entity Space"
        Interpolate["String Formatter / getTranslation()"]
        RenderedUI["Rendered Component Text"]
    end

    Template -->|"input template"| Interpolate
    Values -->|"injects parameters"| Interpolate
    Interpolate -->|"produces formatted string"| RenderedUI
```

Sources: [src/lang/pl.json:55-57](), [src/lang/ja.json:50-52]()

### Encodings and RTL Support
- **Encodings**: All locale files [src/lang/pl.json](), [src/lang/ja.json](), [src/lang/zh-CN.json]() are read using UTF-8 encoding via `fs.readFileSync(..., "utf-8")` [src/lib/lang/initElectronL10N.ts:39,53](). This ensures full multi-byte support for East Asian characters (Japanese, Simplified Chinese, Korean) and Cyrillic script.
- **RTL Flag**: The boolean `RTL` property at the top of each locale dictionary [src/lang/pl.json:2]() dictates whether right-to-left layout rules should be applied by the renderer container.

Sources: [src/lang/pl.json:2](), [src/lang/ja.json:2](), [src/lib/lang/initElectronL10N.ts:39-53]()

---

# Page: UI Theming

# UI Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/forms/DMGPaletteSelectButton.tsx
- src/components/forms/DMGPaletteSelectModal.tsx
- src/components/forms/InputPicker.tsx
- src/components/ui/buttons/style.ts
- src/components/ui/form/CheckboxField.tsx
- src/components/ui/form/InputGroup.tsx
- src/components/ui/form/Slider.tsx
- src/components/ui/form/ToggleButtonGroup.tsx
- src/components/ui/form/layout/FormLayout.tsx
- src/components/ui/form/layout/style.ts
- src/components/ui/form/style.ts
- src/components/ui/globalStyle.tsx
- src/components/ui/scripting/ScriptEvents.tsx
- src/components/ui/scripting/style.ts
- src/components/ui/tabs/style.ts
- src/components/ui/theme/ThemeInterface.ts
- src/components/ui/theme/ThemeProvider.tsx
- src/components/ui/theme/darkTheme.ts
- src/components/ui/theme/darkThemeWin.ts
- src/components/ui/theme/lightTheme.ts
- src/components/ui/theme/lightThemeWin.ts
- src/components/ui/toolbar/style.ts
- src/renderer/lib/theme.ts
- src/stories/app/AppToolbar.stories.tsx
- src/stories/ui/form/layout/FormLayout.stories.tsx
- test/components/forms/PaletteSelectButton.test.tsx

</details>



This page details the UI theming system in GB Studio, including theme definitions (`ThemeInterface`), built-in light/dark and Windows variant themes, the global styling system (`GlobalStyle`), and the theme provider architecture (`ThemeProvider`).

Sources: [src/components/ui/theme/ThemeInterface.ts:1-182](), [src/components/ui/theme/darkTheme.ts:1-179](), [src/components/ui/theme/lightTheme.ts:1-178](), [src/components/ui/globalStyle.tsx:1-111]()

## Theme Architecture & Interface

The UI theming system is built on top of `styled-components` and relies on `ThemeInterface` to enforce a strict contract for all color palettes, typography rules, and layout dimensions across the application.

Title: Theme Architecture and Code Flow
```mermaid
flowchart TD
    A["ThemeInterface"] --> B["lightTheme.ts"]
    A --> C["darkTheme.ts"]
    A --> D["lightThemeWin.ts"]
    A --> E["darkThemeWin.ts"]
    B --> F["ThemeProvider.tsx"]
    C --> F
    D --> F
    E --> F
    F --> G["GlobalStyle src/components/ui/globalStyle.tsx"]
    F --> H["Styled Components src/components/ui/buttons/style.ts"]
```
Sources: [src/components/ui/theme/ThemeInterface.ts:1-172](), [src/components/ui/theme/lightTheme.ts:1-3](), [src/components/ui/theme/darkTheme.ts:1-3](), [src/components/ui/globalStyle.tsx:1-111]()

The `ThemeInterface` defines typography settings (font sizes for general text, menus, and toolbars) and comprehensive color definitions for tokens, toolbars, buttons, menus, inputs, cards, sidebars, panels, scripting, trackers, and prefabs. It also injects `DefaultTheme` into `styled-components`.

```typescript
export interface ThemeInterface {
  name: string;
  type: "light" | "dark";
  typography: {
    fontSize: string;
    menuFontSize: string;
    toolbarFontSize: string;
  };
  colors: { ... };
  borderRadius: number;
}
```
Sources: [src/components/ui/theme/ThemeInterface.ts:1-182]()

## Built-in Themes and Platform Variants

GB Studio ships with multiple built-in theme implementations providing tailored styling for standard desktop environments as well as Windows-specific adjustments (e.g., borders, shadows, gradients).

Title: Built-in Themes Class and File Hierarchy
```mermaid
classDiagram
    class ThemeInterface {
        +string name
        +string type
        +Object typography
        +Object colors
        +number borderRadius
    }
    class lightTheme {
        +name = "Light"
        +type = "light"
    }
    class darkTheme {
        +name = "Dark"
        +type = "dark"
    }
    class lightThemeWin {
        +name = "Light Windows"
        +type = "light"
    }
    class darkThemeWin {
        +name = "Dark Windows"
        +type = "dark"
    }
    ThemeInterface <|-- lightTheme
    ThemeInterface <|-- darkTheme
    ThemeInterface <|-- lightThemeWin
    ThemeInterface <|-- darkThemeWin
```
Sources: [src/components/ui/theme/ThemeInterface.ts:1-182](), [src/components/ui/theme/lightTheme.ts:1-178](), [src/components/ui/theme/darkTheme.ts:1-179]()

| Theme Identifier | File Path | Description |
|------------------|-----------|-------------|
| Light | [src/components/ui/theme/lightTheme.ts]() | Standard light theme for macOS/Linux/Web |
| Dark | [src/components/ui/theme/darkTheme.ts]() | Standard dark theme for macOS/Linux/Web |
| Light Windows | [src/components/ui/theme/lightThemeWin.ts]() | Windows-tailored light theme variants |
| Dark Windows | [src/components/ui/theme/darkThemeWin.ts]() | Windows-tailored dark theme variants |

Sources: [src/components/ui/theme/lightTheme.ts:1-178](), [src/components/ui/theme/darkTheme.ts:1-179]()

## Global Styles and Font Loading

Global CSS rules, custom font declarations (such as the Public Pixel font used in Canvas elements and UI accents), root CSS custom properties (like note colors and instrument color scales), scrollbar styles, and base body constraints are managed by `GlobalStyle` created using `createGlobalStyle`.

```typescript
const GlobalStyle = createGlobalStyle`
  :root {
    --note-bg-color-red: hsl(0deg 69% 85%);
    --note-border-color-red: hsl(0deg 71% 64%);
    ...
  }
  body {
    background: ${(props) => props.theme.colors.background};
    color: ${(props) => props.theme.colors.text};
    caret-color: ${(props) => props.theme.colors.highlight};
  }
  ...
`;
```

Sources: [src/components/ui/globalStyle.tsx:12-111]()

## Theme Provider and Component Integration

The `ThemeProvider` component wraps the renderer application tree, making the selected theme object accessible to all descendant styled-components via React context. Components extract theme tokens directly through interpolation functions in `styled-components`.

For example, button styles consume `props.theme.colors.button.background`, `props.theme.colors.button.border`, and `props.theme.borderRadius`:

```typescript
export const StyledButton = styled.button<StyledButtonProps>`
  font-size: ${(props) => props.theme.typography.fontSize};
  border-radius: ${(props) => props.theme.borderRadius}px;
  background: ${(props) => props.theme.colors.button.background};
  border: 1px solid ${(props) => props.theme.colors.button.border};
  color: ${(props) => props.theme.colors.button.text};
  ...
`;
```

Sources: [src/components/ui/buttons/style.ts:15-62](), [src/components/ui/tabs/style.ts:20-85]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/app/PluginsManager.tsx
- src/components/forms/PluginTypeSelect.tsx
- src/components/plugins/PluginManagerPlugins.tsx
- src/components/plugins/PluginManagerRepos.tsx
- src/components/plugins/style.tsx
- src/lib/compiler/ejectBuild.ts
- src/lib/compiler/enginePlugins.ts
- src/lib/electron/dialog/confirmDeletePluginRepository.ts
- src/lib/pluginManager/globalPlugins.ts
- src/lib/pluginManager/project.ts
- src/lib/pluginManager/repo.ts
- src/lib/pluginManager/types.ts
- src/lib/project/ejectEngineToDir.ts
- src/shared/lib/plugins/pluginHelpers.ts
- test/compiler/enginePluginAttribution.test.ts
- test/compiler/enginePlugins.test.ts
- test/helpers/pluginHelpers.test.ts

</details>



The Plugin System in GB Studio allows extending application functionality and game engine behavior through custom plugins. Plugins enable developers to add custom script events, engine modifications, themes, localizations, project templates, and asset packs without modifying core source code. This page details the implementation of plugin data structures, repository management, scope separation, engine plugin compilation pipelines, and the React-based plugins UI.

## 8.4.1 Plugin Metadata & Types

Plugins are defined by a manifest file (`plugin.json`) adhering to schemas defined using `@sinclair/typebox`. The plugin type dictates whether a plugin operates globally across the application or locally within a specific project.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Plugin Manifest"] --> B["Plugin Types"]
        B --> C["Global Types (Themes, Lang, Templates)"]
        B --> D["Project Types (Events, Engine, Assets)"]
    end
    subgraph "CodeEntitySpace"
        E["src/lib/pluginManager/types.ts::PluginType"] --> F["src/lib/pluginManager/types.ts::PluginMetadata"]
        F --> G["src/shared/lib/plugins/pluginHelpers.ts::isGlobalPluginType"]
    end
```
Sources:
- [src/lib/pluginManager/types.ts:1-46]()
- [src/shared/lib/plugins/pluginHelpers.ts:23-27]()

`PluginType` supports several categories (`assetPack`, `enginePlugin`, `eventsPlugin`, `webTemplatePlugin`, `theme`, `lang`, `template`) [src/lib/pluginManager/types.ts:4-15](). The metadata schema enforces required identifiers, versions, Game Boy Studio version constraints (`gbsVersion`), and optional alternate engine rules (`engineAltRules`) [src/lib/pluginManager/types.ts:28-43]().

Sources:
- [src/lib/pluginManager/types.ts:1-46]()

---

## 8.4.2 Repository Management & Fetching

Repositories supply metadata catalogs listing available plugins. The core repository is complemented by user-added repositories stored in app settings.

```mermaid
sequenceDiagram
    participant UI as "PluginsManagerPlugins.tsx"
    participant Repo as "repo.ts::getGlobalPluginsList"
    participant Fetch as "node-fetch"
    participant Store as "settingsGet/Update"
    
    UI->>Repo: getReposList()
    Repo->>Store: settingsGet("plugins:repositories")
    Store-->>Repo: storedUserRepositories
    Repo-->>UI: reposList
    UI->>Repo: getGlobalPluginsList(force)
    loop For each repository
        Repo->>Fetch: fetch(repo.url)
        Fetch-->>Repo: JSON metadata
        Repo->>Repo: Value.Cast(PluginRepositoryMetadata, data)
    end
    Repo-->>UI: PluginRepositoryMetadata[]
```
Sources:
- [src/lib/pluginManager/repo.ts:48-142]()
- [src/components/plugins/PluginManagerPlugins.tsx:89-108]()

Key functions in `src/lib/pluginManager/repo.ts`:
- `getReposList()`: Aggregates the `corePluginRepository` with valid user-configured repositories [src/lib/pluginManager/repo.ts:65-68]().
- `addUserRepo(url)`: Fetches repository metadata from a URL, validates it against `PluginRepositoryMetadata`, computes a checksum ID via `checksumString`, and updates app settings [src/lib/pluginManager/repo.ts:70-94]().
- `getGlobalPluginsList(force)`: Fetches, validates, and caches repository plugin manifests with a 1-hour TTL [src/lib/pluginManager/repo.ts:119-142]().
- `addPluginToProject(projectPath, pluginId, repoId)`: Downloads plugin zip archives from repository distribution URLs into project plugin directories or global directories depending on plugin type [src/lib/pluginManager/repo.ts:151-214]().

Sources:
- [src/lib/pluginManager/repo.ts:1-214]()

---

## 8.4.3 Global vs. Project Plugins

GB Studio separates plugins into two operational scopes:

### Global Plugins
Stored in the Electron user data directory (`userData/plugins`), global plugins affect all projects [src/lib/pluginManager/globalPlugins.ts:12-16](). These include themes (`theme`), localizations (`lang`), and templates (`template`) [src/shared/lib/plugins/pluginHelpers.ts:23-27]().
- Managed via functions in `src/lib/pluginManager/globalPlugins.ts`:
  - `getGlobalPluginsPath()`: Resolves the absolute path using `app.getPath("userData")` [src/lib/pluginManager/globalPlugins.ts:12-16]().
  - `getPluginsInstalledGlobally()`: Scans for `plugin.json` files and extracts installed versions [src/lib/pluginManager/globalPlugins.ts:24-45]().
  - `removeGlobalPlugin(pluginId)`: Prompts for deletion confirmation and removes the directory using `rimraf` [src/lib/pluginManager/globalPlugins.ts:47-61]().

### Project Plugins
Stored within a project's local `plugins/` folder, project plugins apply strictly to the open project [src/lib/pluginManager/project.ts:7-28](). These include script events (`eventsPlugin`), engine modifications (`enginePlugin`), and asset packs (`assetPack`) [src/lib/pluginManager/types.ts:4-15]().
- Managed via `src/lib/pluginManager/project.ts`:
  - `getPluginsInProject(projectPath)`: Globs `**/plugin.json` relative to the project root directory [src/lib/pluginManager/project.ts:7-28]().

```mermaid
flowchart TD
    subgraph "Scope Separation"
        A["Plugin Installation"] --> B{"Is Global Type?"}
        B -- Yes --> C["Global Path: userData/plugins"]
        B -- No --> D["Project Path: <project>/plugins"]
        C --> E["globalPlugins.ts::getPluginsInstalledGlobally"]
        D --> F["project.ts::getPluginsInProject"]
    end
```
Sources:
- [src/lib/pluginManager/globalPlugins.ts:12-45]()
- [src/lib/pluginManager/project.ts:7-28]()
- [src/shared/lib/plugins/pluginHelpers.ts:23-27]()

---

## 8.4.4 Engine Plugins & Compilation

Engine plugins (`enginePlugin`) modify or extend the C/Assembly game engine source code during the compilation phase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Project Build Pipeline"] --> B["Scan Engine Plugins"]
        B --> C["Sort by Order Field"]
        C --> D["Check File Collisions"]
        D --> E["Apply to Ejected Output Root"]
    end
    subgraph "CodeEntitySpace"
        F["src/lib/compiler/ejectBuild.ts::ejectBuild"] --> G["src/lib/compiler/enginePlugins.ts::applyEnginePlugins"]
        G --> H["src/lib/compiler/enginePlugins.ts::buildSortedEnginePluginList"]
        H --> I["src/lib/compiler/enginePlugins.ts::warnOnPluginFileCollisions"]
    end
```
Sources:
- [src/lib/compiler/ejectBuild.ts:149-156]()
- [src/lib/compiler/enginePlugins.ts:53-124,126-157]()

Key compilation routines in `src/lib/compiler/enginePlugins.ts`:
- `buildSortedEnginePluginList(pluginsPath)`: Scans for `engine` subdirectories, reads their `plugin.json` manifests to retrieve execution `order`, and sorts plugins ascending by order [src/lib/compiler/enginePlugins.ts:86-124]().
- `warnOnPluginFileCollisions(...)`: Iterates over plugin engine files and warns if a file overwrites one written by a previously processed plugin [src/lib/compiler/enginePlugins.ts:53-84]().
- `applyEnginePlugins(...)`: Integrates sorted engine plugins into the build output root (`outputRoot`), validates version compatibilities, and processes alternate engine rules [src/lib/compiler/enginePlugins.ts:126-228]().

Sources:
- [src/lib/compiler/enginePlugins.ts:53-228]()
- [src/lib/compiler/ejectBuild.ts:149-156]()

---

## 8.4.5 Plugins UI & Component Architecture

The plugins user interface allows users to view, filter, install, update, and manage plugins and repositories via dedicated React components.

```mermaid
flowchart LR
    subgraph "UI Component Hierarchy"
        A["PluginsManager (PluginsManager.tsx)"] --> B["PluginsManagerPlugins (PluginManagerPlugins.tsx)"]
        A --> C["PluginsManagerRepos (PluginsManagerRepos.tsx)"]
        B --> D["FlatList & EntityListItem"]
        B --> E["PluginTypeSelect"]
        B --> F["DropdownButton"]
    end
```
Sources:
- [src/components/app/PluginsManager.tsx:9-24]()
- [src/components/plugins/PluginManagerPlugins.tsx:63-108]()
- [src/components/forms/PluginTypeSelect.tsx:18-56]()

Component responsibilities:
- `PluginsManager`: Root container managing state toggling between the plugin browser view and repository management view [src/components/app/PluginsManager.tsx:9-24]().
- `PluginsManagerPlugins`: Main interface providing search input (`searchTerm`), type dropdown filtering (`typeFilter`), repository filtering (`repoFilter`), and plugin installation state actions [src/components/plugins/PluginManagerPlugins.tsx:63-108]().
- `PluginTypeSelect`: Renders dropdown options for filtering specific plugin categories (`assetPack`, `eventsPlugin`, `enginePlugin`, `theme`, `lang`, `template`) [src/components/forms/PluginTypeSelect.tsx:18-36]().

Sources:
- [src/components/app/PluginsManager.tsx:1-24]()
- [src/components/plugins/PluginManagerPlugins.tsx:1-207]()
- [src/components/forms/PluginTypeSelect.tsx:1-56]()

---

# Page: Testing & CI

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/chores.yml
- .github/workflows/main.yml
- .github/workflows/web.yml
- .nvmrc
- LICENSE
- README.md
- gbstudio.gif
- jest.config.js
- src/apps/gb-studio/forge.config.js
- src/assets/app/icon/128x128.png
- src/assets/app/icon/16x16.png
- src/assets/app/icon/256x256.png
- src/assets/app/icon/32x32.png
- src/assets/app/icon/48x48.png
- src/assets/app/icon/512x512.png
- src/lib/compiler/compileEntityEvents.ts
- src/lib/events/eventCameraSetLock.js
- src/lib/events/eventLaunchProjectileSlot.js
- src/lib/scriptEventsHandlers/handlerCommon.ts
- src/lib/scriptEventsHandlers/handlerTypes.ts
- src/lib/scriptEventsHandlers/trustedHandler.ts
- src/lib/scriptEventsHandlers/untrustedHandler.ts
- test/__mocks__/styleMock.js
- test/events/eventActorMoveRelative.test.js
- test/events/eventActorMoveTo.test.js
- test/events/eventActorSetDirection.test.js
- test/events/eventActorSetFrame.test.js
- test/events/eventActorSetPosition.test.js
- test/events/eventActorSetPositionRelative.test.js
- test/events/eventCameraLock.test.js
- test/events/eventCameraMoveTo.test.js
- test/events/eventCameraShake.test.js
- test/events/eventIfActorAtPosition.test.js
- test/events/eventIfActorDirection.test.js
- test/events/eventVariableSetToValue.test.js
- test/main/preload.test.ts
- test/scriptEventHandlers/__snapshots__/handler-compare.test.ts.snap
- test/scriptEventHandlers/_files/testEventMoveTo.js
- test/scriptEventHandlers/handler-compare.test.ts
- test/scriptEventHandlers/handlers.test.ts
- test/scriptEventHandlers/handlersCommon.test.ts
- test/setup.ts

</details>



## Purpose and Scope

This page documents the testing infrastructure, Jest configuration, mocking strategies, test suites, snapshot verification, and GitHub Actions CI/CD workflows utilized in GB Studio (`https://github.com/chrismaltby/gb-studio`). It covers how unit tests validate compiler logic, how QuickJS sandboxing isolates plugin event handlers, and how automated pipelines ensure cross-platform build stability.

---

## 1. Jest Configuration & Test Environment

GB Studio uses [Jest](https://jestjs.io/) combined with `ts-jest` to execute unit and integration tests across the codebase. The test environment is configured in `jest.config.js` and initialized using `test/setup.ts`.

### Configuration Details

The test suite runs under a `node` test environment, searching both `src/` and `test/` roots for files matching extension patterns (`ts`, `tsx`, `js`, `jsx`, `json`, `node`) [jest.config.js:1-6](). Code coverage is collected across all source files while omitting declaration files, vendor scripts, and Storybook stories [jest.config.js:7-12]().

Path aliases defined in TypeScript or webpack are mapped to Jest-compatible paths using `moduleNameMapper` [jest.config.js:16-37](). This includes redirection for raw CSS loaders (`styleMock.js`), renderer API bridges (`apiMock.ts`), UUID generation (`uuid.ts`), and localization helpers.

```typescript
// Example module mapping configuration snippet from jest.config.js
module.exports = {
  preset: "ts-jest",
  testEnvironment: "node",
  roots: ["<rootDir>/src", "<rootDir>/test"],
  setupFilesAfterEnv: ["./test/setup.ts"],
  moduleNameMapper: {
    "^!!raw-loader!(.*)\\.css$": "<rootDir>/test/__mocks__/styleMock.js",
    "^renderer/lib/api": "<rootDir>/test/__mocks__/apiMock.ts",
    "^uuid$": "<rootDir>/test/__mocks__/uuid.ts",
    consts: "<rootDir>/src/consts.ts",
    "^store/(.*)$": "<rootDir>/src/store/$1",
    "^lib/(.*)$": "<rootDir>/src/lib/$1",
  }
};
```

### Global Test Setup

The file `test/setup.ts` extends Jest expectations with `@testing-library/jest-dom` and `jest-extended` matchers [test.setup.ts:1-9](). It also populates the global scope with required Electron/Webpack entry point globals and the API mock interface [test.setup.ts:11-24]().

```mermaid
graph TD
  A["jest.config.js"] -->|Load Preset & Aliases| B["test/setup.ts"]
  B -->|Extend Matchers| C["jest-extended"]
  B -->|Bind Globals| D["APIMock & Webpack Entries"]
  D --> E["Test Suites (src/ & test/)"]

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `jest.config.js:1-38`, `test/setup.ts:1-24`*

---

## 2. Mocks & Test Fixtures

To isolate modules from Electron runtime dependencies and native bindings, GB Studio implements comprehensive mocks inside the `test/__mocks__/` directory.

### Key Mocks

* **`apiMock.ts`**: Simulates the IPC bridge (`window.API`) exposed to the renderer process, allowing tests to dispatch editor actions without an active Electron window.
* **`uuid.ts`**: Provides deterministic or lightweight UUID generation during unit testing.
* **`styleMock.js`**: Intercepts CSS and raw loader imports (`!!raw-loader!*.css`) to return empty strings during test execution.

---

## 3. Script Event & Snapshot Testing

Script event handlers—both built-in and untrusted plugins—are rigorously tested for functional correctness and output stability across trusted and sandboxed QuickJS environments [test/scriptEventHandlers/handlers.test.ts:20-54]().

### Handler Comparison & Snapshot Tests

The suite `test/scriptEventHandlers/handler-compare.test.ts` executes compiler tests comparing outputs from both trusted loaders (`loadScriptEventHandlerFromTrustedString`) and sandboxed QuickJS WebAssembly runtimes (`loadScriptEventHandlerFromUntrustedString`) [test/scriptEventHandlers/handler-compare.test.ts:36-64](). 

After each test execution, the QuickJS memory state is audited via `TestQuickJSWASMModule` to assert zero memory leaks:

```typescript
afterEach(async () => {
  const qjs = await getQuickJSInstance();
  const testQJS = new TestQuickJSWASMModule(qjs);
  testQJS.assertNoMemoryAllocated();
});
```

Snapshots stored in `test/scriptEventHandlers/__snapshots__/handler-compare.test.ts.snap` track changes to compiled Game Boy Virtual Machine (GBVM) assembly instructions, ensuring that script compiler refactorings do not inadvertently alter emitted ROM opcodes.

```mermaid
graph TD
  A["handlers.test.ts"] -->|Load Trusted Handler| B["trustedHandler.ts"]
  A -->|Load Untrusted Handler| C["untrustedHandler.ts"]
  C -->|Execute in VM| D["QuickJSWASMModule"]
  D -->|Verify Memory| E["TestQuickJSWASMModule"]
  F["handler-compare.test.ts"] -->|Compare Assembly| G["handler-compare.test.ts.snap"]

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `test/scriptEventHandlers/handlers.test.ts:20-60`, `test/scriptEventHandlers/handler-compare.test.ts:36-64`*

---

## 4. GitHub Actions CI/CD Workflows

Continuous Integration and deployment are orchestrated through GitHub Actions workflows located in `.github/workflows/`.

### 1. Main CI/CD Pipeline (`main.yml`)

The primary pipeline triggers on pushes to development branches (`develop`, `main`, `gbs-next`, and feature/fix prefixes) [.github/workflows/main.yml:1-13]().

* **`test` Job**: Runs on `ubuntu-latest` using Node.js `24.16.0`. It enables Corepack, installs dependencies via `yarn`, and runs `yarn test` [.github/workflows/main.yml:20-41]().
* **`deploy` Job**: Triggered only after the `test` job passes. It uses a build matrix across multiple OS targets (`macos-14`, `ubuntu-latest`, and ARM Linux) to compile platform-specific packages (`.zip`, `.dmg`, `.AppImage`, `.deb`, `.rpm`, and Windows Squirrel/Zip binaries) [.github/workflows/main.yml:42-190]().

```table
| Matrix Target | OS Runner | Artifact Outputs |
| :--- | :--- | :--- |
| `mac` / `mac-intel` | `macos-14` | macOS ARM/Intel `.zip` bundles with code signing & notarization |
| `linux` / `linux-arm64` | `ubuntu-latest` / `ubuntu-22.04-arm` | AppImage, `.deb`, and `.rpm` packages |
| `win32` / `win64` | `ubuntu-latest` (with Wine) | Windows Win32/x64 `.zip` and Squirrel installers |
```

```mermaid
graph TD
  A[Push / Workflow Dispatch] --> B["test job (ubuntu-latest)"]
  B -->|yarn test passes| C["deploy job (Matrix Strategy)"]
  C --> D["macOS ARM & Intel Builds"]
  C --> E["Linux x64 & ARM64 Builds"]
  C --> F["Windows Win32 & x64 Builds"]
  D & E & F --> G["Upload Artifacts (actions/upload-artifact)"]

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `.github/workflows/main.yml:1-191`*

### 2. Coverage Report & Documentation (`web.yml`)

Triggered on pushes to `develop`, this workflow generates unit test coverage reports and builds Storybook components, deploying the resulting static files to GitHub Pages [.github/workflows/web.yml:1-74]().

### 3. Nightly Chores (`chores.yml`)

Scheduled via cron (`0 2 * * *`), this workflow automates maintenance tasks [.|.github/workflows/chores.yml:1-5](). It executes script helpers (`fetch-contributors`, `fetch-patrons`), formats source code with Prettier, and commits updates back to the repository [.github/workflows/chores.yml:30-65]().

*Sources: `.github/workflows/web.yml:1-75`, `.github/workflows/chores.yml:1-66`*

---

# Page: Credits & Contributors Pipeline

# Credits & Contributors Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- contributors.json
- patrons.json
- src/components/app/Splash.tsx
- src/components/ui/splash/Splash.tsx
- src/components/ui/splash/credits/Credits.tsx
- src/components/ui/splash/credits/style.ts
- src/components/ui/splash/style.ts
- src/lib/credits/getPatronsFromGithub.ts
- src/lib/project/loadProjectResources.ts
- src/scripts/fetchContributors.ts
- src/scripts/fetchPatrons.ts
- src/shared/lib/resources/paths.ts
- src/shared/lib/resources/save.ts
- test/resources/paths.test.ts
- test/resources/save.test.ts
- tsconfig.json

</details>



## Purpose & Scope

The Credits & Contributors Pipeline automates the collection, synchronization, and rendering of project contributors and financial supporters (patrons). It bridges external APIs (GitHub and Patreon) with static data files (`contributors.json` and `patrons.json`) and renders them dynamically within the GB Studio Electron application interface via the splash screen and credits overlay.

Sources: `[src/scripts/fetchContributors.ts:1-5]`, `[src/scripts/fetchPatrons.ts:1-5]`, `[src/components/app/Splash.tsx:29-31]()`

---

## 1. Data Structures & Schema

GB Studio stores contributor and patron records in JSON files located at the repository root. These files are referenced directly via TypeScript path aliases configured in `tsconfig.json`.

- **`contributors.json`**: An array of contributor records mapping GitHub usernames to their contribution tiers (`"gold"` or `"silver"`).
- **`patrons.json`**: An object containing categorized arrays (`goldTier`, `silverTier`, and `pastPatrons`) representing Patreon supporters.

```json
[
  {
    "login": "chrismaltby",
    "html_url": "https://github.com/chrismaltby",
    "group": "gold"
  }
]
```
`[contributors.json:1-6]()`

```json
{
  "goldTier": [
    {
      "id": "111731287",
      "type": "user",
      "attributes": {
        "full_name": "Diante Clark"
      }
    }
  ],
  "silverTier": [],
  "pastPatrons": []
}
```
`[patrons.json:1-16]`, `[patrons.json:125-125]()`

Sources: `[contributors.json:1-6]`, `[patrons.json:1-16]`, `[tsconfig.json:29-32]()`

---

## 2. Synchronization & Fetch Scripts

Synchronization scripts are executed via Node.js during release or development maintenance to query external APIs and overwrite local storage files.

### GitHub Contributors Fetcher (`fetchContributors.ts`)
- Utilizes `@octokit/rest` to query repository contributors using pagination (`octokit.paginate`) `[src/scripts/fetchContributors.ts:2-28]()`.
- Requires the `CREDITS_GITHUB_ACCESS_TOKEN` environment variable `[src/scripts/fetchContributors.ts:7-12]()`.
- Filters out bot accounts matching `[bot]` and sorts contributors by contribution volume descending `[src/scripts/fetchContributors.ts:39-46]()`.
- Assigns contributors with 10 or more contributions to the `"gold"` group, and others to `"silver"` `[src/scripts/fetchContributors.ts:51-51]()`.
- Writes the resulting array to `contributors.json` using `fs-extra` `[src/scripts/fetchContributors.ts:55-58]()`.

### Patreon Patrons Fetcher (`fetchPatrons.ts`)
- Connects to the Patreon API v2 OAuth2 endpoint (`https://www.patreon.com/api/oauth2/v2`) `[src/scripts/fetchPatrons.ts:22-22]()`.
- Requires `PATREON_ACCESS_TOKEN` and `PATREON_CAMPAIGN_ID` environment variables `[src/scripts/fetchContributors.ts:7-14]()`.
- Evaluates entitled tiers against constant identifiers (`GOLD_TIER_ID`, `SILVER_TIER_ID`) `[src/scripts/fetchPatrons.ts:19-20]()`.
- Merges newly fetched active patrons with existing records to archive lapsed supporters into `pastPatrons`, ensuring historical attribution is preserved `[src/scripts/fetchPatrons.ts:163-183]()`.

```mermaid
graph TD
  subgraph "GitHub Pipeline"
    FC["src/scripts/fetchContributors.ts"] -->|Octokit REST API| GH["GitHub API"]
    GH -->|List Contributors| CJ["contributors.json"]
  end
  subgraph "Patreon Pipeline"
    FP["src/scripts/fetchPatrons.ts"] -->|OAuth2 v2 API| PT["Patreon API"]
    PT -->|Campaign Members| PJ["patrons.json"]
  end
```
*Diagram: External API synchronization flow mapping fetch scripts to data stores.*

Sources: `[src/scripts/fetchContributors.ts:1-62]`, `[src/scripts/fetchPatrons.ts:1-195]()`

---

## 3. Runtime Consumption & UI Rendering

The application loads these datasets at startup to render credits within the splash window and the full-screen animated credits modal.

- **Data Loading**: `src/components/app/Splash.tsx` imports static data from `contributors.json`, `contributors-external.json`, and `patrons.json` while asynchronously fetching runtime patron updates via `API.app.getPatrons()` `[src/components/app/Splash.tsx:29-31]`, `[src/components/app/Splash.tsx:121-139]()`.
- **Credits Overlay**: `src/components/ui/splash/credits/Credits.tsx` manages keyboard navigation (Escape to close) and touch/pointer pause handling `[src/components/ui/splash/credits/Credits.tsx:40-81]()`.
- **Styling & Animation**: `src/components/ui/splash/credits/style.ts` implements infinite vertical scrolling (`scrollAnim`), HTML5 canvas background rendering with dynamic color gradients (`CreditsBackground`), and text-gradient animations for gold-tier contributors (`goldPersonAnimation`) `[src/components/ui/splash/credits/style.ts:15-122]`, `[src/components/ui/splash/credits/Credits.tsx:159-242]()`.

```mermaid
graph TD
  CJ["contributors.json"] --> SP["src/components/app/Splash.tsx"]
  PJ["patrons.json"] --> SP
  SP -->|Patrons State| CR["src/components/ui/splash/credits/Credits.tsx"]
  CR --> ST["src/components/ui/splash/credits/style.ts"]
  ST -->|CSS Keyframes & Gradients| UI["Splash Credits View"]
```
*Diagram: Data consumption flow from static and synchronized json files to UI component rendering.*

Sources: `[src/components/app/Splash.tsx:29-140]`, `[src/components/ui/splash/credits/Credits.tsx:40-101]`, `[src/components/ui/splash/credits/style.ts:5-206]()`

---

# Page: GBS Music Web App

# GBS Music Web App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/apps/gbs-music-web/components/MusicWebApp.tsx
- src/apps/gbs-music-web/components/MusicWebCredits.tsx
- src/apps/gbs-music-web/components/MusicWebSplash.tsx
- src/apps/gbs-music-web/components/MusicWebToolbar.tsx
- src/apps/gbs-music-web/components/MusicWebViewSelect.tsx
- src/apps/gbs-music-web/components/assets/piano.png
- src/apps/gbs-music-web/components/assets/piano_dark.png
- src/apps/gbs-music-web/components/assets/tracker.png
- src/apps/gbs-music-web/components/assets/tracker_dark.png
- src/apps/gbs-music-web/components/hooks/useMusicWorkspace.ts
- src/apps/gbs-music-web/components/ui/icons/app_music_icon_180.png
- src/apps/gbs-music-web/data/musicExamples.ts
- src/apps/gbs-music-web/index.html
- src/apps/gbs-music-web/lib/adapters.ts
- src/apps/gbs-music-web/lib/api.ts
- src/apps/gbs-music-web/lib/songBackup.ts
- src/apps/gbs-music-web/manifest.json
- src/apps/gbs-music-web/static/favicon.ico
- src/apps/gbs-music-web/static/gbs-music-web-og-image.jpg
- src/apps/gbs-music-web/static/icons/app_music_icon_180.png
- src/apps/gbs-music-web/static/icons/app_music_icon_256.png
- src/apps/gbs-music-web/store/backupMusicMiddleware.ts
- src/apps/gbs-music-web/store/configureStore.ts
- src/apps/gbs-music-web/store/projectListeners.ts
- src/apps/gbs-music-web/webpack.music.web.config.js
- src/components/music/midi/musicMidiController.ts
- src/components/ui/hooks/use-local-storage-state.ts
- src/store/features/project/projectListeners.ts
- test/apps/gbs-music-web/adapters.test.ts
- test/apps/gbs-music-web/projectListeners.test.ts
- test/uge/ugwHelper.test.ts

</details>



## Purpose and Scope

The `src/apps/gbs-music-web` directory houses the standalone, browser-based chiptune music editor app for GB Studio. It adapts the core hUGETracker functionality into a progressive web application (PWA) capable of running entirely within modern web browsers without requiring the full Electron-based desktop editor environment. 

This page serves as a high-level parent overview of the architecture, workspace management, UI components, and build configurations powering the music web app. For detailed implementation specifics, refer to the child pages:
- [Music Web Shell & Workspace](#9.1)
- [Music Web UI & Localization](#9.2)

```mermaid
graph TD
    Root["MusicWebRoot.tsx"] --> App["MusicWebApp.tsx"]
    App --> Splash["MusicWebSplash.tsx"]
    App --> Toolbar["MusicWebToolbar.tsx"]
    App --> Standalone["StandaloneMusicPage.tsx"]
    
    Toolbar --> WorkspaceHook["useMusicWorkspace.ts"]
    WorkspaceHook --> Adapters["adapters.ts"]
    WorkspaceHook --> Backup["songBackup.ts"]
    
    App --> Store["configureStore.ts"]
    Store --> Reducer["rootReducer.ts"]

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Figure 1: High-level component hierarchy and code entity relationships in the GBS Music Web App.*

Sources: 
- `src/apps/gbs-music-web/components/MusicWebApp.tsx:1-228`
- `src/apps/gbs-music-web/components/MusicWebSplash.tsx:1-263`
- `src/apps/gbs-music-web/components/MusicWebToolbar.tsx:1-341`
- `src/apps/gbs-music-web/components/hooks/useMusicWorkspace.ts:1-288`
- `src/apps/gbs-music-web/lib/adapters.ts:1-683`
- `src/apps/gbs-music-web/store/configureStore.ts:1-29`

---

## 9.1 Music Web Shell & Workspace

The music web shell manages the top-level application state, view routing between the splash screen and editor workspace, document persistence via the File System Access API, and automatic song backups. 

The `MusicWebApp` component (`[src/apps/gbs-music-web/components/MusicWebApp.tsx:52-205]()`) serves as the root container. It monitors unsaved modifications via `useUnsavedChangesGuard` (`[src/apps/gbs-music-web/components/MusicWebApp.tsx:77-80]()`) and coordinates workspace loading routines supplied by `useMusicWorkspace` (`[src/apps/gbs-music-web/components/hooks/useMusicWorkspace.ts:79]()`). When running in browsers lacking persistent file system permissions, it falls back to single-document mode and in-memory document maps (`[src/apps/gbs-music-web/lib/adapters.ts:48-51]()`).

For deep technical documentation on application shells, workspace hooks, filesystem adapters, API shims, and Redux store configuration, see [Music Web Shell & Workspace](#9.1).

Sources:
- `src/apps/gbs-music-web/components/MusicWebApp.tsx:52-205`
- `src/apps/gbs-music-web/components/hooks/useMusicWorkspace.ts:79-77`
- `src/apps/gbs-music-web/lib/adapters.ts:48-81`
- `src/apps/gbs-music-web/store/configureStore.ts:1-29`

---

## 9.2 Music Web UI & Localization

The user interface of the music web app supports dual editing modes—the traditional tracker grid and a piano roll view—selectable via `MusicWebViewSelect` (`[src/apps/gbs-music-web/components/MusicWebViewSelect.tsx:72-147]()`). It includes responsive channel/instrument configuration panes, touch-friendly mobile overlays, update notification banners, and localized string resolution tied to the music web L10N manifest pipeline.

```mermaid
graph TD
    Config["configureStore.ts"] --> Store[Redux Store]
    Store --> Toolbar["MusicWebToolbar.tsx"]
    Store --> ViewSelect["MusicWebViewSelect.tsx"]
    ViewSelect --> Tracker["Tracker View"]
    ViewSelect --> Roll["Piano Roll View"]
    
    Toolbar --> Dialogs["AboutDialog & KeyboardHelpDialog"]
    Store --> L10n["l10n Manifest Pipeline"]

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Figure 2: UI state and view dispatch flow connecting Redux state to display components.*

For detailed information on instrument panes, dialog modals, mobile overlay handling, and the localization pipeline, see [Music Web UI & Localization](#9.2).

Sources:
- `src/apps/gbs-music-web/components/MusicWebViewSelect.tsx:72-147`
- `src/apps/gbs-music-web/components/MusicWebToolbar.tsx:1-341`
- `src/apps/gbs-music-web/store/configureStore.ts:1-29`

---

## Build and Asset Bundling Pipeline

The GBS Music Web App is compiled independently using a dedicated Webpack configuration (`[src/apps/gbs-music-web/webpack.music.web.config.js:170-209]`). It employs optimization strategies such as asset chunking for `.uge` template and example files (`[src/apps/gbs-music-web/webpack.music.web.config.js:150-168]()`) and static precompression via `PrecompressAssetsPlugin` (`[src/apps/gbs-music-web/webpack.music.web.config.js:58-104]()`) to generate gzip and Brotli compressed bundles.

```mermaid
graph TD
    Config["webpack.music.web.config.js"] --> Rules["Rule Set & Aliases"]
    Rules --> Template["template.uge Asset Generator"]
    Rules --> Examples["examples/*.uge Chunking"]
    Config --> Plugin["PrecompressAssetsPlugin"]
    Plugin --> Output["out/music-web/ Bundle"]

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Figure 3: Webpack build and asset emission pipeline for `src/apps/gbs-music-web`.*

Sources:
- `src/apps/gbs-music-web/webpack.music.web.config.js:58-104`
- `src/apps/gbs-music-web/webpack.music.web.config.js:150-209`

---

# Page: Music Web Shell & Workspace

# Music Web Shell & Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/apps/gbs-music-web/components/MusicWebApp.tsx
- src/apps/gbs-music-web/components/MusicWebCredits.tsx
- src/apps/gbs-music-web/components/MusicWebSettingsPane.tsx
- src/apps/gbs-music-web/components/MusicWebSplash.tsx
- src/apps/gbs-music-web/components/MusicWebToolbar.tsx
- src/apps/gbs-music-web/components/MusicWebViewSelect.tsx
- src/apps/gbs-music-web/components/StandaloneMusicPage.tsx
- src/apps/gbs-music-web/components/assets/piano.png
- src/apps/gbs-music-web/components/assets/piano_dark.png
- src/apps/gbs-music-web/components/assets/tracker.png
- src/apps/gbs-music-web/components/assets/tracker_dark.png
- src/apps/gbs-music-web/components/hooks/useMusicWorkspace.ts
- src/apps/gbs-music-web/components/ui/icons/app_music_icon_180.png
- src/apps/gbs-music-web/data/musicExamples.ts
- src/apps/gbs-music-web/index.html
- src/apps/gbs-music-web/lib/adapters.ts
- src/apps/gbs-music-web/lib/api.ts
- src/apps/gbs-music-web/lib/songBackup.ts
- src/apps/gbs-music-web/manifest.json
- src/apps/gbs-music-web/static/favicon.ico
- src/apps/gbs-music-web/static/gbs-music-web-og-image.jpg
- src/apps/gbs-music-web/static/icons/app_music_icon_180.png
- src/apps/gbs-music-web/static/icons/app_music_icon_256.png
- src/apps/gbs-music-web/store/backupMusicMiddleware.ts
- src/apps/gbs-music-web/store/configureStore.ts
- src/apps/gbs-music-web/store/projectListeners.ts
- src/apps/gbs-music-web/webpack.music.web.config.js
- src/components/music/SongDocument.tsx
- src/components/music/midi/musicMidiController.ts
- src/components/music/piano/PianoRollSequenceBar.tsx
- src/components/music/piano/SongPianoRoll.tsx
- src/components/music/piano/style.ts
- src/components/music/sequence/SequenceEditor.tsx
- src/components/music/sequence/style.tsx
- src/components/music/toolbar/SongContextBar.tsx
- src/components/music/toolbar/SongEditorToolsPanel.tsx
- src/components/music/tracker/SongTracker.tsx
- src/components/music/tracker/SongTrackerPattern.tsx
- src/components/music/tracker/TrackerHeaderCell.tsx
- src/components/music/tracker/TrackerKeyboard.tsx
- src/components/music/tracker/style.ts
- src/components/ui/hooks/use-local-storage-state.ts
- src/store/features/project/projectListeners.ts
- src/store/features/tracker/trackerState.ts
- src/store/features/trackerDocument/trackerDocumentMiddleware.ts
- src/store/features/trackerDocument/trackerDocumentState.ts
- test/apps/gbs-music-web/adapters.test.ts
- test/apps/gbs-music-web/projectListeners.test.ts
- test/store/features/trackerDocument/trackerDocumentMiddleware.test.ts
- test/uge/ugwHelper.test.ts

</details>



The `gbs-music-web` application (`src/apps/gbs-music-web/`) provides a standalone, browser-based version of the GB Studio music editor. It adapts the desktop tracker environment (UGE tracker, piano roll, instruments, and audio playback) to run entirely within standard web browsers without requiring the full Electron host shell. This page details the container application (`MusicWebApp`), the startup splash view, toolbar navigation, workspace state hooks, browser adapters, API shims, Redux store configuration, and song persistence/backup mechanisms.

---

## 1. MusicWebApp & Shell Architecture

`MusicWebApp` serves as the root React component for the standalone music web application. It monitors the active workspace state—switching between the landing/splash interface (`MusicWebSplash`) when no song or directory is loaded, and the full workspace editor (`StandaloneMusicPage`) when a song is active.

```mermaid
graph TD
    MA["MusicWebApp.tsx"] -->|State: no active song| S["MusicWebSplash.tsx"]
    MA -->|State: song/workspace loaded| W["StandaloneMusicPage.tsx"]
    W --> TB["MusicWebToolbar.tsx"]
    W --> SD["SongDocument.tsx"]
    W --> TR["SongTracker.tsx"]
    W --> PR["SongPianoRoll.tsx"]

    sub5["Sources"]
    style sub5 fill:none,stroke:none
    click MA href ""
    click S href ""
    click W href ""
    click TB href ""
```
*Sources: `src/apps/gbs-music-web/components/MusicWebApp.tsx` [0-100](), `src/apps/gbs-music-web/components/MusicWebSplash.tsx` [1-50](), `src/apps/gbs-music-web/components/StandaloneMusicPage.tsx` [1-100]()*,

---

## 2. Splash Screen & Project Onboarding

The splash screen (`MusicWebSplash`) manages project creation, example song selection (`musicExamples.ts`), file importing, and localization/theme preferences in browser environments where file system paths are virtualized or handled via the File System Access API.

- **Example Songs**: Loads preset `.uge` projects embedded via `musicExamples.ts` for quick auditioning.
- **Preferences**: Integrates theme and locale dropdowns (`MusicWebPreferencesDropdowns.tsx`) directly into the startup shell.
- **Restore Panel**: Detects previously edited sessions from local storage or cached backup buffers.

Sources: `src/apps/gbs-music-web/components/MusicWebSplash.tsx` [1-200](), `src/apps/gbs-music-web/data/musicExamples.ts` [1-50]()

---

## 3. Toolbar & Context Integration

The workspace toolbar (`MusicWebToolbar`) adapts the desktop menu structure for web browsers. It provides file operations (New, Open, Save, Close Workspace), edit controls (Undo/Redo), view toggles (Tracker vs. Piano Roll), and fullscreen management (`use-web-fullscreen`).

```mermaid
graph TD
    T["MusicWebToolbar.tsx"] --> FM["File Menu (New/Open/Save/Close)"]
    T --> EM["Edit Menu (Undo/Redo)"]
    T --> VM["View Menu (Tracker/PianoRoll/Fullscreen)"]
    T --> PM["Preferences Menu (Theme/Locale)"]
    T --> SC["SongContextBar.tsx"]
    SC --> PT["Play / Pause / Stop Controls"]
    SC --> POS["Position Display (Order/Row)"]

    sub6["Sources"]
    style sub6 fill:none,stroke:none
    click T href ""
    click SC href ""
```
*Sources: `src/apps/gbs-music-web/components/MusicWebToolbar.tsx` [1-230](), `src/components/music/toolbar/SongContextBar.tsx` [1-150]()*,

---

## 4. Workspace Hooks & File System Management

The workspace lifecycle is managed by custom hooks such as `useMusicWorkspace.ts`. Because browsers sandbox file access, this hook bridges native OS directory handles (via the HTML File System Access API) with the Redux tracker state (`trackerDocumentState.ts`), enabling users to open local `.uge` files, edit them, and save back directly to disk or download exported assets.

- **File Handlers**: Maps browser `FileSystemFileHandle` objects to internal song assets.
- **Unsaved Changes Flow**: Triggers confirmation dialogs when switching songs or closing workspaces with uncommitted modifications.

Sources: `src/apps/gbs-music-web/components/hooks/useMusicWorkspace.ts` [1-100](), `src/store/features/trackerDocument/trackerDocumentState.ts` [60-110]()

---

## 5. Adapters & Browser API Shim

To run code designed for Electron inside standard browsers, `gbs-music-web` implements a comprehensive API shim (`src/apps/gbs-music-web/lib/api.ts`) and data adapters (`src/apps/gbs-music-web/lib/adapters.ts`). 

```mermaid
graph TD
    subgraph Browser ["Browser Environment"]
        AW["MusicWebApp.tsx"]
        API_SHIM["api.ts (Browser Shim)"]
        ADAPTERS["adapters.ts"]
    end

    subgraph Native ["Desktop/Electron APIs"]
        IPC["Electron IPC Bridge"]
        FS["Node.js fs / Dialogs"]
    end

    AW --> API_SHIM
    API_SHIM -->|Emulates| IPC
    API_SHIM -->|Maps via| ADAPTERS
    ADAPTERS -->|Fallback to File API / IndexedDB| Storage["Browser Storage / LocalStorage"]

    sub7["Sources"]
    style sub7 fill:none,stroke:none
    click API_SHIM href ""
    click ADAPTERS href ""
```
*Sources: `src/apps/gbs-music-web/lib/api.ts` [1-100](), `src/apps/gbs-music-web/lib/adapters.ts` [1-100]()*,

---

## 6. Redux Store Configuration & Song Backup

The Redux store for the music web app is configured separately from the main GB Studio editor to optimize bundle size and focus exclusively on tracker state, instrument slices, and audio playback engines.

- **Store Configuration**: `src/apps/gbs-music-web/store/configureStore.ts` sets up the root reducer combining `tracker`, `trackerDocument`, and `editor` slices.
- **Song Backup Middleware**: `backupMusicMiddleware.ts` and `songBackup.ts` serialize working song states into local storage or IndexedDB at regular intervals, preventing data loss on accidental tab closures or crashes.

```mermaid
graph TD
    AC["Action Dispatched"] --> MW["backupMusicMiddleware.ts"]
    MW --> SB["songBackup.ts"]
    SB --> LS["Browser LocalStorage / IndexedDB"]
    AC --> TR_DOC["trackerDocumentState.ts (Redux Store)"]

    sub8["Sources"]
    style sub8 fill:none,stroke:none
    click MW href ""
    click SB href ""
    click TR_DOC href ""
```
*Sources: `src/apps/gbs-music-web/store/configureStore.ts` [1-80](), `src/apps/gbs-music-web/lib/songBackup.ts` [1-50](), `src/apps/gbs-music-web/store/backupMusicMiddleware.ts` [1-40]()*,

---

# Page: Music Web UI & Localization

# Music Web UI & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/apps/gb-studio-cli/webpack.cli.config.js
- src/apps/gb-studio/webpack.main.config.js
- src/apps/gbs-music-web/components/MusicWebChannelPane.tsx
- src/apps/gbs-music-web/components/MusicWebChannelsBar.tsx
- src/apps/gbs-music-web/components/MusicWebInstrumentsPane.tsx
- src/apps/gbs-music-web/components/MusicWebStatusBanner.tsx
- src/apps/gbs-music-web/components/dialog/AboutDialog.tsx
- src/apps/gbs-music-web/components/dialog/ConfirmUnsavedChangesDialog.tsx
- src/apps/gbs-music-web/components/dialog/style.ts
- src/apps/gbs-music-web/components/hooks/useMusicWebUpdate.ts
- src/apps/gbs-music-web/components/ui/MobileOverlay.tsx
- src/apps/gbs-music-web/components/ui/style.ts
- src/apps/gbs-music-web/lang/auditMusicWebL10N.js
- src/apps/gbs-music-web/lang/musicWebL10NManifest.json
- src/apps/gbs-music-web/lang/musicWebLocales.js
- src/apps/gbs-music-web/lang/musicWebLocalesPlugin.js
- src/apps/gbs-music-web/lib/reloadOnError.ts
- src/components/music/form/InstrumentTester.tsx
- src/components/music/helpers/notePreview.ts
- src/components/music/hooks/useMusicNotePreview.ts
- src/components/music/navigator/ChannelsView.tsx
- src/components/music/piano/PatternChannelNotes.tsx
- src/components/music/piano/PianoKeyboard.tsx
- src/components/music/piano/PianoRollCrosshair.tsx
- src/components/music/piano/PianoRollPatternBlock.tsx
- src/shared/lib/uge/display.ts

</details>



## Purpose and Scope
This page details the user interface components, mobile overlays, dialog modals, update notification system, and the localization (L10N) manifest pipeline powering the standalone browser-based chiptune music editor located in `src/apps/gbs-music-web/`.

---

## 1. Channel and Instrument Panes

The music web application presents a responsive interface for managing Game Boy audio channels (Duty 1, Duty 2, Wave, and Noise) and their associated instruments. The primary components handling this are `MusicWebChannelsBar`, `MusicWebChannelPane`, `MusicWebInstrumentsPane`, and `InstrumentTester`.

### Channel Toolbar & Panes
- **`MusicWebChannelsBar`**: Renders a mobile-optimized toolbar at the bottom of the viewport (`[src/apps/gbs-music-web/components/MusicWebChannelsBar.tsx:51-116]()`). It maps over `channels` (`[src/shared/lib/music/constants.ts]()`) to render interactive channel buttons, tracks active status icons (`ChannelSoloIcon`, `ChannelMuteIcon`), and provides quick triggers for effects and settings.
- **`MusicWebChannelPane`**: Provides detailed controls for the currently selected channel (`[src/apps/gbs-music-web/components/MusicWebChannelPane.tsx:65-184]()`). It calculates solo and mute states via Redux selectors (`[src/apps/gbs-music-web/components/MusicWebChannelPane.tsx:67-83]()`), dispatches IPC or action payloads to mute/solo channels (`[src/apps/gbs-music-web/components/MusicWebChannelPane.tsx:85-110]()`), and embeds an `InstrumentSelect` component (`[src/components/music/form/InstrumentSelect.tsx]()`) coupled with an instrument editor trigger.
- **`MusicWebInstrumentsPane`**: Lists duty, wave, and noise instruments categorized by type (`[src/apps/gbs-music-web/components/MusicWebInstrumentsPane.tsx:246-322]()`). Selecting an instrument updates the tracker slice in Redux (`[src/apps/gbs-music-web/components/MusicWebInstrumentsPane.tsx:214-226]()`) and shifts the active overlay view.
- **`InstrumentTester`**: Allows users to preview instrument sounds across standard test pitches (`[src/components/music/form/InstrumentTester.tsx:53-204]()`). It listens for instrument parameter mutations using `lodash/debounce` (`[src/components/music/form/InstrumentTester.tsx:118-126]()`) and dispatches note previews (`[src/components/music/helpers/notePreview.ts:8-58]`) via `API.music.sendToMusicWindow` (`[src/components/music/helpers/notePreview.ts:15-24]()`).

```mermaid
graph TD
    UI[MusicWebChannelsBar.tsx] -->|onOpenChannel| CPane[MusicWebChannelPane.tsx]
    CPane -->|uses| ISelect[InstrumentSelect.tsx]
    CPane -->|onViewInstrument| IPane[MusicWebInstrumentsPane.tsx]
    IPane -->|dispatches| ReduxStore[trackerActions]
    CPane -->|dispatches preview| Tester[InstrumentTester.tsx]
    Tester -->|calls| NotePreview[notePreview.ts]
```
*Sources: `src/apps/gbs-music-web/components/MusicWebChannelsBar.tsx:51-116`, `src/apps/gbs-music-web/components/MusicWebChannelPane.tsx:65-184`, `src/apps/gbs-music-web/components/MusicWebInstrumentsPane.tsx:246-323`, `src/components/music/form/InstrumentTester.tsx:53-204`, `src/components/music/helpers/notePreview.ts:1-58`*

---

## 2. Mobile Overlay & UI Shell Primitives

To support mobile and small-form-factor browsers without losing tracker density, `gbs-music-web` implements a robust mobile shell and overlay system using `styled-components`.

### Styling & Layout Mechanics
- **`StyledMobileToolbar`**: Establishes a fixed 50px bottom toolbar (`[src/apps/gbs-music-web/components/ui/style.ts:4-28]()`) with flex scaling for toolbar buttons.
- **`StyledMobileOverlayContainer`**: Manages sliding drawer transformations (`[src/apps/gbs-music-web/components/ui/style.ts:98-147]()`) using `translateY` transitions (`[src/apps/gbs-music-web/components/ui/style.ts:82-88]()`). It handles dynamic full-height states, border radius rounding, and touch drag-handling flags.
- **`MobileOverlay`**: Wraps pane components inside touch-responsive gesture containers, supporting swipe-to-dismiss behaviors and focus management.

```mermaid
graph TD
    Toolbar[MusicWebChannelsBar.tsx] -->|Click Event| OverlayState[tracker.mobileOverlayView]
    OverlayState -->|Renders| Container[StyledMobileOverlayContainer.tsx]
    Container -->|Contains| Content[StyledMobileOverlayContent.tsx]
    Content -->|Displays Pane| ActivePane[MusicWebChannelPane.tsx or MusicWebInstrumentsPane.tsx]
```
*Sources: `src/apps/gbs-music-web/components/ui/style.ts:4-186`*

---

## 3. Dialogs & Update Banners

User interactions requiring confirmation or updates rely on dedicated modal and banner components.

### Modal and Banner Components
- **`ConfirmUnsavedChangesDialog`**: Intercepts navigation or file-closing operations when unsaved edits exist (`[src/apps/gbs-music-web/components/dialog/ConfirmUnsavedChangesDialog.tsx:20-62]()`). It locks focus using `react-focus-lock` (`[src/apps/gbs-music-web/components/dialog/ConfirmUnsavedChangesDialog.tsx:39]()`), listens for `Escape` key dismissals (`[src/apps/gbs-music-web/components/dialog/ConfirmUnsavedChangesDialog.tsx:26-36]()`), and triggers save, discard, or cancel callbacks (`[src/apps/gbs-music-web/components/dialog/ConfirmUnsavedChangesDialog.tsx:51-57]()`).
- **`AboutDialog`**: Renders application metadata, copyright info, and version strings.
- **`MusicWebStatusBanner`**: Displays active update notifications or background compilation errors fetched through `useMusicWebUpdate`.

```mermaid
graph TD
    UnsavedEvent[Close / New File Requested] --> CheckState{Has Unsaved Changes?}
    CheckState -->|Yes| Dialog[ConfirmUnsavedChangesDialog.tsx]
    Dialog -->|User clicks save| SaveAction[onSave]
    Dialog -->|User clicks discard| DiscardAction[onDiscard]
    Dialog -->|User clicks cancel| CancelAction[onCancel]
    CheckState -->|No| Proceed[Proceed with Action]
```
*Sources: `src/apps/gbs-music-web/components/dialog/ConfirmUnsavedChangesDialog.tsx:20-62`*

---

## 4. Localization (L10N) Manifest Pipeline

The music web app utilizes a dedicated localization bundle pipeline to ensure small bundle sizes while supporting multi-language translation keys.

### Pipeline Architecture
- **`musicWebL10NManifest.json`**: Acts as the explicit allow-list manifest containing all translation keys required by the music web application (`[src/apps/gbs-music-web/lang/musicWebL10NManifest.json:1-205]()`).
- **`musicWebLocalesPlugin.js`**: A build-time webpack/rollup plugin that reads `musicWebL10NManifest.json`, extracts only the matching strings from the core GB Studio localization dictionaries, and outputs `musicWebLocales.js`.
- **`auditMusicWebL10N.js`**: A verification script used during testing/CI to guarantee that all keys referenced in `gbs-music-web` components exist within the manifest.

```mermaid
graph TD
    Manifest[musicWebL10NManifest.json] -->|Read Keys| Plugin[musicWebLocalesPlugin.js]
    CoreL10N[Core GB Studio Locales] -->|Filter by Manifest| Plugin
    Plugin -->|Generate Bundle| LocalesJS[musicWebLocales.js]
    LocalesJS -->|Consumed by| L10N[l10n.ts]
```
*Sources: `src/apps/gbs-music-web/lang/musicWebL10NManifest.json:1-205`*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- src/components/forms/AddReferenceMenu.tsx
- src/components/forms/ValueSelect.tsx
- src/components/forms/VariableIndexInput.tsx
- src/components/forms/VariableIndexSelect.tsx
- src/components/script/fields/ScriptEventFormInput.tsx
- src/components/world/inspector/scripts/CustomEventInspector.tsx
- src/consts.ts
- src/lang/de.json
- src/lang/en.json
- src/lang/es.json
- src/lang/fr-FR.json
- src/lang/fr.json
- src/lang/id.json
- src/lang/it-IT.json
- src/lang/it.json
- src/lang/ja.json
- src/lang/ko.json
- src/lang/pl.json
- src/lang/pt-BR.json
- src/lang/pt-PT.json
- src/lang/ru.json
- src/lang/sco.json
- src/lang/zh-CN.json
- src/lib/compiler/compileData.ts
- src/lib/compiler/generateGBVMData.ts
- src/lib/compiler/precompile/determineUsedAssets.ts
- src/lib/compiler/scriptBuilder/scriptBuilder.ts
- src/lib/compiler/scriptBuilder/scriptBuilderBase.ts
- src/lib/compiler/scriptBuilder/types.ts
- src/shared/lib/entities/entitiesHelpers.ts
- src/shared/lib/entities/entitiesTypes.ts
- src/shared/lib/resources/types.ts
- src/shared/lib/scriptValue/format.ts
- src/shared/lib/scriptValue/helpers.ts
- src/shared/lib/scriptValue/types.ts
- src/shared/lib/uge/mod2uge/import.ts
- src/shared/lib/uge/song.ts
- src/shared/lib/uge/types.ts
- src/shared/lib/uge/ugeHelper.ts
- src/shared/lib/uge/ugiHelper.ts
- src/store/features/entities/entitiesState.ts
- src/store/features/entities/reducers/customEventsReducers.ts
- src/store/features/settings/settingsState.ts
- test/compiler/compileData.test.ts
- test/compiler/generateGBVMData.test.ts
- test/compiler/scriptBuilder.test.ts
- test/components/forms/VariableIndexSelect.test.tsx
- test/components/music/tracker/helpers.test.ts
- test/data/music/sparse.uge
- test/dummydata.ts
- test/helpers/entitiesHelpers.test.ts
- test/renderer/lib/uge/song_template_v5.uge
- test/renderer/lib/uge/song_template_v6.uge
- test/renderer/lib/uge/ugeHelper.test.js
- test/resources/types.test.ts
- test/scriptValue/helpers.test.ts
- test/shared/lib/uge/song.test.ts
- test/shared/lib/uge/ugeHelper.test.ts
- test/store/features/entities/reducers/customEventsReducers.test.ts
- test/uge/mod2uge.test.ts
- test/uge/ugiHelper.test.ts

</details>



## Purpose and Scope
This document defines GB Studio-specific terminology, domain jargon, and abbreviations used throughout the codebase and editor UI. It maps high-level game design concepts to their underlying data structures, compilation pipelines, Redux state slices, and code entities.

---

## 1. Runtime and Compilation Terminology

### GBVM (Game Boy Virtual Machine)
GBVM is the custom stack-based virtual machine interpreter executed on the Game Boy hardware. It reads compiled bytecode generated by the compiler pipeline and handles game flow, actor movement, text rendering, and conditional execution.
- **Code Pointers**: `src/lib/compiler/scriptBuilder/scriptBuilderBase.ts:101-3693()`, `src/lib/compiler/scriptBuilder/scriptBuilder.ts()`

### RPN (Reverse Polish Notation)
An algebraic notation format used by GB Studio to parse and compile complex mathematical expressions, variable assignments, and script values into stack operations.
- **Code Pointers**: `src/shared/lib/rpn/tokenizer.ts()`, `src/shared/lib/rpn/shuntingYard.ts()`

### VRAM Bank (Video RAM Bank)
The Game Boy Color features two 8KB banks of Video RAM (VRAM Bank 0 and VRAM Bank 1). GB Studio uses VRAM bank switching to double the available tile graphics or attribute data on CGB hardware.
- **Code Pointers**: `src/consts.ts:156-157()`, `src/lib/compiler/compileData.ts()`

```mermaid
graph TD
    subcode["Natural Language & Runtime Concepts"]
        GBVM["GBVM Bytecode Interpreter"]
        RPN["RPN Expression Parser"]
        VRAM["VRAM Bank 0 & 1 CGB Memory"]
    end
    
    subcode_code["Code Entities & Compilers"]
        ScriptBuilderBase["src/lib/compiler/scriptBuilder/scriptBuilderBase.ts"]
        ShuntingYard["src/shared/lib/rpn/shuntingYard.ts"]
        CompileData["src/lib/compiler/compileData.ts"]
    end

    GBVM --> ScriptBuilderBase
    RPN --> ShuntingYard
    VRAM --> CompileData
```
*Diagram 1: Bridging Runtime Concepts to Code Entities*

Sources:
- `src/lib/compiler/scriptBuilder/scriptBuilderBase.ts:101-184()`
- `src/shared/lib/rpn/shuntingYard.ts()`
- `src/consts.ts:156-158()`

---

## 2. Entities and World Structure

### Actor
An interactive entity residing in a scene (such as NPCs, interactive objects, or the player character). Actors contain sprite sheets, movement speeds, collision groups, and multiple event scripts (`script`, `startScript`, `updateScript`, etc.).
- **Code Pointers**: `src/shared/lib/resources/types.ts:164-195()`, `src/store/features/entities/adapters.ts()`

### Trigger
An invisible bounding box (defined by width, height, and coordinates) within a scene. When the player enters or leaves the bounding box, associated scripts execute.
- **Code Pointers**: `src/shared/lib/resources/types.ts:219-234()`, `src/store/features/entities/reducers/triggersReducers.ts()`

### Prefab
A reusable template configuration for actors or triggers. Instantiating a prefab creates a linked entity that inherits base properties and scripts, supporting local overrides.
- **Code Pointers**: `src/shared/lib/resources/types.ts:199-252()`, `src/lib/compiler/applyPrefabs.ts()`

### Scene
A distinct gameplay space (such as a room, overworld map, or menu) defined by a background asset, tileset, collisions, and a collection of actors and triggers.
- **Code Pointers**: `src/shared/lib/resources/types.ts()`

```mermaid
graph TD
    subcode2["Design Entity Concepts"]
        ActorConcept["Actor Entity"]
        TriggerConcept["Trigger Box"]
        PrefabConcept["Prefab Template"]
        SceneConcept["Scene Container"]
    end
    
    subcode2_code["Redux & Resource Schemas"]
        ActorResource["src/shared/lib/resources/types.ts:ActorResource"]
        TriggerResource["src/shared/lib/resources/types.ts:TriggerResource"]
        ActorPrefabResource["src/shared/lib/resources/types.ts:ActorPrefabResource"]
        SceneResource["src/shared/lib/resources/types.ts:SceneResource"]
    end

    ActorConcept --> ActorResource
    TriggerConcept --> TriggerResource
    PrefabConcept --> ActorPrefabResource
    SceneConcept --> SceneResource
```
*Diagram 2: Bridging Entity Concepts to Resource Schemas*

Sources:
- `src/shared/lib/resources/types.ts:164-252()`
- `src/lib/compiler/applyPrefabs.ts()`

---

## 3. Graphics and Audio Asset Terminology

### Metasprite
A composite sprite structure composed of multiple hardware tiles arranged together to form a single multi-tile character or animation frame.
- **Code Pointers**: `src/shared/lib/entities/entitiesTypes.ts()`, `src/shared/lib/entities/entitiesHelpers.ts:220-222()`

### Autotile
A tilemap helper feature supporting 2x2 Wang tiles and 9-slice rules that automatically selects appropriate corner, edge, or center graphics when painting tilesets in the editor.
- **Code Pointers**: `CHANGELOG.md:15()`, `src/lib/compiler/compileTilesets.ts()`

### UGE (Ultimate Game Boy Talk / Tracker Song)
A module music file format originating from the HUGETracker ecosystem, used natively by GB Studio's integrated tracker and compiled into audio playback drivers.
- **Code Pointers**: `src/shared/lib/uge/ugeHelper.ts()`, `src/shared/lib/uge/song.ts()`

Sources:
- `src/shared/lib/entities/entitiesHelpers.ts:220-229()`
- `src/shared/lib/uge/ugeHelper.ts()`
- `CHANGELOG.md:12-16()`