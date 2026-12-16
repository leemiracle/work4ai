<!-- source: DeepWiki mcp.deepwiki.com · repo chrismaltby/gb-studio · page 1 Overview · fetched 2026-11-12 -->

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

