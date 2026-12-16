<!-- source: DeepWiki mcp.deepwiki.com · repo klembot/twinejs · page 2 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- electron-builder.config.js
- icons/app-preview-no-padding.ico
- icons/app-preview-no-padding.png
- icons/app-release-no-padding.ico
- icons/app-release-no-padding.png
- index.html
- package-lock.json
- package.json

</details>



This document describes the high-level system architecture of Twine, which is available as both a web application and a desktop application built with Electron. It covers the core components, their interactions, and data flow between systems. Since this is a parent overview page, please refer to the dedicated child pages for detailed breakdowns:

- For web application specifics, see [Web Application](#2.1)
- For desktop application specifics, see [Desktop Application](#2.2)
- For data flow specifics, see [Data Flow](#2.3)
- For state management specifics, see [State Management](#2.4)

## Core Architecture

Twine has two deployment forms: a web application running in browsers and a desktop application built with Electron [README.md:8](). Both versions share core utilities for managing stories, UI components, preferences, and internationalization.

### Diagram: Twine Core Architecture

```mermaid
graph TB
    User["User"] --> |"interacts with"| TwineApp["Twine Application"]

    subgraph "Application Architecture"
        TwineApp --> WebApp["Web Version"]
        TwineApp --> ElectronApp["Desktop Version (Electron)"]
        
        WebApp --> CoreUtils["Core Utilities"]
        ElectronApp --> CoreUtils
        
        CoreUtils --> StorySystem["Story Management System"]
        CoreUtils --> UIComponents["UI Component System"]
        CoreUtils --> PrefsSystem["Preferences System"]
        CoreUtils --> I18nSystem["Internationalization System"]
        
        StorySystem --> StoryFormats["Story Format Management"]
        StorySystem --> StoryConverter["Story Format Conversion"]
        StorySystem --> PassageSystem["Passage Management"]
    end
```

Sources:
- package.json
- README.md
- index.html

## Web Application Architecture

The web version runs entirely in the browser and uses `localStorage` to persist stories. It's built with React and related tooling as specified in [package.json:16-55](). The application bootstrap and routing entry point is initialized via [index.html:13]().

For details on bootstrap execution, route definitions, and context providers, see [Web Application](#2.1).

### Diagram: Web Application Architecture

```mermaid
graph TB
    User["User"] --> |"interacts with"| WebApp["Web App Entry Point (index.tsx)"]
    
    subgraph "Web Application Components"
        WebApp --> ReactDOM["React DOM Rendering"]
        WebApp --> AppState["Application State Management"]
        
        ReactDOM --> UIComponents["UI Component Tree"]
        
        AppState --> LocalStorage["Browser localStorage API"]
        AppState --> PreferencesStorage["Preferences Storage"]
        
        UIComponents --> StoryEditor["Story Editor Components"]
        UIComponents --> StoryLibrary["Story Library Components"]
        UIComponents --> StoryFormatMgmt["Story Format Management UI"]
    end
```

Sources:
- index.html
- package.json

## Desktop Application Architecture

The desktop application is built using Electron, consisting of a main process (Node.js) and a renderer process (Chromium). The main process handles file system operations, menu creation, and native IPC routing.

For details on main process startup, menu bars, scratch files, and IPC channels, see [Desktop Application](#2.2).

### Diagram: Electron Application Architecture

```mermaid
graph TB
    User["User"] --> |"interacts with"| ElectronApp["Electron App"]
    
    subgraph "Electron Application Structure"
        ElectronApp --> MainProcess["Main Process (Node.js)"]
        ElectronApp --> RendererProcess["Renderer Process (Chromium)"]
        
        MainProcess --> IPC["Inter-Process Communication (ipc.ts)"]
        MainProcess --> FileSystem["File System Operations"]
        MainProcess --> MenuBar["Menu Bar (menu-bar.ts)"]
        MainProcess --> AppInit["App Initialization (init-app.ts)"]
        
        RendererProcess --> WebApp["Web App (React)"]
        
        IPC <--> WebApp
        
        subgraph "Main Process Components"
            AppInit --> LoadPrefs["Load Preferences (app-prefs.ts)"]
            AppInit --> InitLocales["Initialize Locales (locales.ts)"]
            AppInit --> CreateWindow["Create Browser Window"]
            AppInit --> BackupDir["Backup Story Directory"]
            
            FileSystem --> StoryDir["Story Directory Management (story-directory.ts)"]
            FileSystem --> StoryFiles["Story File Operations (story-file.ts)"]
            FileSystem --> ScratchDir["Scratch Directory Management"]
            
            StoryFiles --> LoadStories["loadStories()"]
            StoryFiles --> SaveStory["saveStoryHtml()"]
            StoryFiles --> DeleteStory["deleteStory()"]
            StoryFiles --> RenameStory["renameStory()"]
        end
    end
```

Sources:
- src/electron/main-process/init-app.ts
- src/electron/main-process/menu-bar.ts
- src/electron/main-process/story-directory.ts
- src/electron/main-process/story-file.ts
- src/electron/main-process/app-prefs.ts

The desktop application initialization flow begins with `initApp()` in [src/electron/main-process/init-app.ts:63-85](), which performs locale initialization, creates story directories, sets up backups, registers IPC handlers, and spawns the main window.

## Story Data Model and Flow

The story system manages creating, editing, importing, exporting, and converting stories between formats. Core data structures are `Story` and `Passage` objects.

For details on data movement from persistence loaders to export targets, see [Data Flow](#2.3).

### Diagram: Story Data Model and Flow

```mermaid
graph LR
    subgraph "Input Formats"
        TweeText["Twee Text Format"]
        HTMLImport["HTML Import (importStories)"]
    end

    subgraph "Internal Data Model"
        StoryObj["Story Object"]
        StoryObj --> |"contains"| PassagesObj["Passage Objects"]
        StoryObj --> |"contains"| MetadataObj["Story Metadata (name, ifid, etc.)"]
        StoryObj --> |"contains"| JavaScriptObj["Story JavaScript"]
        StoryObj --> |"contains"| StylesheetObj["Story Stylesheet"]
        PassagesObj --> |"have"| TagsObj["Tags"]
        PassagesObj --> |"have"| LinksObj["Links to Other Passages"]
    end

    subgraph "Persistence"
        WebStorage["Browser localStorage (web version)"]
        FileSystemStorage["File System (desktop version)"]
    end

    subgraph "Output Formats"
        PublishedHTML["Published HTML"]
        ExportedTwee["Exported Twee (storyToTwee)"]
    end

    TweeText --> |"storyFromTwee()"| StoryObj
    HTMLImport --> |"importStories()"| StoryObj
    
    StoryObj --> |"storyToTwee()"| ExportedTwee
    StoryObj --> |"build()"| PublishedHTML
    
    StoryObj --> |"save()"| WebStorage
    StoryObj --> |"saveStoryHtml()"| FileSystemStorage
```

Sources:
- src/util/twee.ts
- src/util/import.ts
- src/electron/main-process/story-file.ts

Key parsing and serialization utilities include:
1. `storyFromTwee()` in [src/util/twee.ts:137-272]()
2. `storyToTwee()` in [src/util/twee.ts:277-322]()
3. `importStories()` in [src/util/import.ts:130-159]()

In the desktop version, file operations are driven by `loadStories()` [src/electron/main-process/story-file.ts:31-54]() and `saveStoryHtml()` [src/electron/main-process/story-file.ts:60-104]().

## State Management Architecture

Twine manages application state using a React Context and reducer pattern hosted under `src/store`. 

For details on action creators, reducers, undo/redo mechanics, and persistence middleware, see [State Management](#2.4).

### Diagram: State Management Architecture

```mermaid
graph TB
    subgraph "State Store Architecture"
        RootContext["React Store Context"] --> Reducer["Thunk Reducer Store"]
        Reducer --> StoriesStore["Stories Store Module"]
        Reducer --> PrefsStore["Preferences Store Module"]
        Reducer --> UndoStore["Undo/Redo Wrapper Layer"]
        
        UndoStore --> Persistence["Persistence Layer (localStorage / IPC)"]
    end
```

Sources:
- package.json

## Build and Release Process

The build process is defined via scripts in `package.json` and `electron-builder.config.js`.

### Diagram: Build and Release Process

```mermaid
graph LR
    subgraph "Build and Release Process"
        Source["Source Code"] --> CleanDir["clean script (rimraf)"]
        
        CleanDir --> BuildWeb["build:web (tsc + vite)"]
        CleanDir --> BuildElectronMain["build:electron-main (tsc)"]
        
        BuildWeb --> CopyToRenderer["Copy to Renderer Directory"]
        BuildWeb --> CreateWebZip["Create Web ZIP Archive"]
        
        CopyToRenderer --> BuildElectronBundle["build:electron-bundle (electron-builder)"]
        BuildElectronMain --> BuildElectronBundle
        
        BuildElectronBundle --> |"GitHub Actions"| CreateRelease["Create GitHub Release"]
        
        CreateWebZip --> |"GitHub Actions"| CreateRelease
    end
```

Sources:
- package.json
- electron-builder.config.js

The main build process starts with the `build` script in [package.json:116](), which cleans artifacts, compiles TypeScript, bundles Vite assets, and packages via `electron-builder`. macOS builds support automated notarization configured through [electron-builder.config.js:9-47]().

---

