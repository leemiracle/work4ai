# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/en/src/README.md
- docs/en/src/editing-stories/changing-story-format.md
- docs/en/src/editing-stories/deleting.md
- docs/en/src/editing-stories/finding-replacing.md
- docs/en/src/editing-stories/index.md
- docs/en/src/editing-stories/linking-passages.md
- docs/en/src/editing-stories/renaming.md
- docs/en/src/editing-stories/stats.md
- electron-builder.config.js
- icons/app-preview-no-padding.ico
- icons/app-preview-no-padding.png
- icons/app-release-no-padding.ico
- icons/app-release-no-padding.png
- index.html
- package-lock.json
- package.json

</details>



This document provides a high-level introduction to Twine, an open-source tool for creating interactive, nonlinear stories [package.json:2-4, README.md:1-9](). Twine is available as both a web application and a desktop application built with Electron [README.md:8]().

As a parent page, this section introduces Twine's purpose, architecture, and core systems at a high level. For detailed breakdowns of specific modules and history, refer to the child pages:
- For repository structure, see [Repository Layout](#1.1).
- For user documentation and version release history, see [Project Documentation and Release History](#1.2).

## What is Twine?

Twine is a visual editor for creating interconnected passages of text [docs/en/src/README.md:14-18](). Passages are linked together, enabling readers to navigate nonlinear narratives [README.md:8](). Completed stories can be published as standalone HTML files playable in any standard web browser [docs/en/src/README.md:20-22]().

While primarily designed for interactive fiction, Twine is utilized for:
- Branching narratives and dialogue trees [docs/en/src/README.md:17-18]()
- Educational materials and game prototypes
- Visual novels and text-based experiments

Sources: [package.json:2-4](), [README.md:1-9](), [docs/en/src/README.md:1-25]()

## Application Architecture

Twine runs in two primary runtime environments: browser-based web execution and desktop Electron execution. Both share core React components, state stores, and utility logic.

**Twine System Architecture (`Code Entity Space`)**
```mermaid
graph TB
    subgraph "Renderer Process / Web App"
        Index["index.html"] --> Root["src/index.tsx"]
        Root --> App["src/components/app.tsx"]
        App --> Store["src/store (React Context + Reducer)"]
        App --> Routes["src/routes/"]
        App --> Dialogs["src/dialogs/"]
    end

    subgraph "Desktop Application (Electron)"
        Main["src/electron/main-process/index.js"] --> Init["src/electron/main-process/init-app.ts"]
        Main --> IPC["src/electron/main-process/ipc.ts"]
        Main --> Dir["src/electron/main-process/story-directory.ts"]
        Main --> File["src/electron/main-process/story-file.ts"]
        IPC --> RendererBridge["src/electron/preload/index.ts"]
    end

    RendererBridge -.-> App
```
Sources: [index.html:1-15](), [package.json:115-135](), [README.md:1-71]()

## Story Data Flow and Model

The core data unit in Twine is a `Story`, which contains multiple `Passage` objects, custom stylesheet code, script code, and metadata [docs/en/src/editing-stories/linking-passages.md:1-46]().

**Story Data Processing (`Code Entity Space`)**
```mermaid
graph LR
    subgraph "Parsers & Importers"
        Twee["src/util/twee.ts"]
        Import["src/util/import.ts"]
    end

    subgraph "Core Data Store"
        StoryObj["Story Object<br>(id, name, ifid, passages)"]
        PassageObj["Passage Object<br>(id, name, text, tags, position)"]
        StoryObj --> PassageObj
    end

    subgraph "Persistence Backends"
        LocalStorage["Browser localStorage"]
        ElectronFS["src/electron/main-process/story-file.ts"]
    end

    Twee -->|storyFromTwee| StoryObj
    Import -->|importStories| StoryObj
    StoryObj -->|save / persistence middleware| LocalStorage
    StoryObj -->|saveStoryHtml| ElectronFS
```
Sources: [README.md:1-71](), [docs/en/src/editing-stories/linking-passages.md:1-46]()

## Summary of Child Pages

For more detailed technical documentation, explore the following child sections:
- **[Repository Layout](#1.1)**: Explores `src/components`, `src/dialogs`, `src/routes`, `src/store`, `src/electron`, `docs/`, and `e2e/`.
- **[Project Documentation and Release History](#1.2)**: Covers the `docs/en` mdBook structure and historical version releases.

Sources: [package.json:1-135](), [README.md:1-71]()

---

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/book.toml
- docs/en/src/SUMMARY.md
- docs/en/src/release-notes/1-0.md
- docs/en/src/release-notes/2-11.md
- docs/en/src/release-notes/2-12.md
- docs/en/src/release-notes/2-9.md
- docs/en/src/release-notes/twee.md
- docs/en/src/release-notes/tweebox.md
- index.html
- src/app.tsx
- src/components/error/__tests__/safari-warning-card.test.tsx
- src/components/error/safari-warning-card.tsx
- src/externals.d.ts

</details>



This page provides a comprehensive map of the Twine source code repository structure. It details the organization of top-level directories, the internal layout of the `src/` directory, and how different subsystems (`src/components`, `src/dialogs`, `src/routes`, `src/store`, `src/electron`, `public/`, `docs/`, and `e2e/`) interact during application execution.

---

## 1. Root Directory Structure

The Twine repository is structured as a modern Vite-powered TypeScript React application with an integrated Electron desktop shell. 

| Directory / File | Description |
| :--- | :--- |
| `src/` | Main source code directory containing all application logic, React components, state management, routes, and desktop process code. |
| `public/` | Static assets such as icons, favicons, and uncompiled resources. |
| `docs/` | User documentation written in mdBook format (`docs/en/src/SUMMARY.md`) [docs/en/src/SUMMARY.md:1-80](). |
| `e2e/` | End-to-end smoke tests and integration tests using Playwright. |
| `index.html` | HTML entry point for the web application and Vite bundle loader [index.html:1-15](). |

```
twinejs/
├── src/
├── public/
├── docs/
├── e2e/
├── index.html
└── package.json
```

Sources: `index.html` [index.html:1-15](), `docs/en/src/SUMMARY.md` [docs/en/src/SUMMARY.md:1-80]()

---

## 2. The Source Directory (`src/`) Subsystems

The `src/` directory houses the core application logic, separated into functional domains corresponding to UI rendering, state management, desktop integration, and routing.

### Subdirectory Breakdown

*   **`src/components/`**: Reusable, atomic user interface elements, error boundaries (such as `GlobalErrorBoundary` [src/app.tsx:14-14]()), warning cards (such as `SafariWarningCard` [src/components/error/__tests__/safari-warning-card.test.tsx:3-3]()), and shared design token implementations.
*   **`src/dialogs/`**: Modal dialog stacks and overlays, including settings, passage editors, import/export dialogs, and story format managers.
*   **`src/routes`**: Top-level page views managed by the router (`<Routes />` [src/app.tsx:22-22]()), mapping application URLs to views like the story library, story editor, and play/test/proof runtimes.
*   **`src/store/`**: React Context providers, reducers, and persistence layers (`PrefsContextProvider` [src/app.tsx:15-15](), `StoryFormatsContextProvider` [src/app.tsx:18-18](), `StoriesContextProvider` [src/app.tsx:19-20](), `StateLoader` [src/app.tsx:20-20](), `LocaleSwitcher` [src/app.tsx:16-16](), `ThemeSetter` [src/app.tsx:17-17]()).
*   **`src/electron/`**: Electron desktop application main process code, IPC channel handlers, preload scripts, and native menu configurations.

Sources: `src/app.tsx` [src/app.tsx:1-29](), `src/components/error/__tests__/safari-warning-card.test.tsx` [src/components/error/__tests__/safari-warning-card.test.tsx:1-45]()

---

## 3. Application Bootstrap and Component Hierarchy

The web application entry point is defined in `index.html`, which mounts the root React component `App` from `src/app.tsx` into the DOM [index.html:1-15](). 

### Diagram: Application Bootstrap & Context Architecture

The following diagram maps natural language application startup concepts to their concrete code entities in `src/app.tsx` and `src/routes`:

```mermaid
graph TD
    subgraph "Natural Language Space"
        HTML["Web Entry Point"] --> RootApp["Root Application Component"]
        RootApp --> ErrorBoundary["Global Error Boundary"]
        RootApp --> ContextStack["State & Theme Context Providers"]
        RootApp --> Router["Application Router & Routes"]
    end

    subgraph "Code Entity Space"
        HTML_File["index.html"] --> AppComp["App() in src/app.tsx"]
        AppComp --> GlobalErr["GlobalErrorBoundary in src/components/error"]
        AppComp --> Prefs["PrefsContextProvider in src/store/prefs"]
        Prefs --> StoryFormats["StoryFormatsContextProvider in src/store/story-formats"]
        StoryFormats --> Stories["StoriesContextProvider in src/store/stories"]
        Stories --> Loader["StateLoader in src/store/state-loader"]
        Loader --> AppRoutes["Routes in src/routes"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: `index.html` [index.html:1-15](), `src/app.tsx` [src/app.tsx:1-29]()

---

## 4. System Inter-Relations and Data Flow

The repository's subsystems interact in a unidirectional data flow architecture. UI components in `src/routes` and `src/components` dispatch actions to React Context reducers located in `src/store/`. These reducers update application state, which in turn triggers persistence middleware (targeting either browser `localStorage` or Electron IPC backends).

### Diagram: Subsystem Relationship Map

```mermaid
graph LR
    subgraph "UI Layer"
        Routes["src/routes"]
        Components["src/components"]
        Dialogs["src/dialogs"]
    end

    subgraph "State Management Layer"
        Store["src/store/"]
        Stories["StoriesContextProvider"]
        Prefs["PrefsContextProvider"]
        Formats["StoryFormatsContextProvider"]
    end

    subgraph "Backend / Platform Layer"
        Electron["src/electron/"]
        Public["public/"]
    end

    Routes --> Store
    Components --> Store
    Dialogs --> Store
    Store --> Electron
    Public -.-> Routes

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: `src/app.tsx` [src/app.tsx:1-29]()

---

# Page: Project Documentation and Release History

# Project Documentation and Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/book.toml
- docs/en/src/SUMMARY.md
- docs/en/src/customizing/command-line.md
- docs/en/src/editing-stories/editing-passages.md
- docs/en/src/editing-stories/tagging.md
- docs/en/src/getting-started/basic-concepts.md
- docs/en/src/getting-started/installing.md
- docs/en/src/publishing/playing.md
- docs/en/src/publishing/scratch-folder.md
- docs/en/src/release-notes/1-0.md
- docs/en/src/release-notes/2-10.md
- docs/en/src/release-notes/2-11.md
- docs/en/src/release-notes/2-12.md
- docs/en/src/release-notes/2-9.md
- docs/en/src/release-notes/twee.md
- docs/en/src/release-notes/tweebox.md
- docs/en/src/story-library/location.md
- docs/en/src/story-library/tagging.md
- docs/en/src/troubleshooting/backups.md
- docs/en/src/troubleshooting/visual-glitches.md
- icons/app-pwa-maskable.svg
- icons/app-pwa.png
- icons/app-pwa.svg
- public/icons/favicon.svg
- public/icons/pwa-maskable.png
- public/icons/pwa.png
- src/electron/main-process/__tests__/story-directory.test.ts
- src/electron/main-process/app-prefs.ts
- src/electron/main-process/story-directory.ts

</details>



## Purpose and Scope

This page covers the technical structure of the mdBook user documentation located under `docs/en`, as well as the historical release-notes progression of Twine from its legacy 1.x Python architecture through the modern 2.x web and Electron JavaScript architecture. It also documents how application-level configurations and preferences are managed in the desktop runtime (`src/electron/main-process/app-prefs.ts`).

Sources: `docs/en/src/SUMMARY.md:1-81` [docs/en/src/SUMMARY.md]()

---

## mdBook User Documentation Architecture (`docs/en`)

Twine's user documentation is structured as an mdBook project housed in the `docs/en` directory. The master navigation and table of contents are defined in `docs/en/src/SUMMARY.md` [docs/en/src/SUMMARY.md:1-80](). The book organizes user guidance into distinct functional categories, ranging from fundamental concepts to troubleshooting and release notes.

The documentation hierarchy maps directly to the functional domains of the application, guiding users through installation, story library manipulation, passage graph editing, publishing workflows, story format integration, and release histories.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserManual"] --> B["GettingStarted"]
        A --> C["StoryLibrary"]
        A --> D["EditingStories"]
        A --> E["PublishingWorkflows"]
        A --> F["StoryFormats"]
        A --> G["ReleaseNotes"]
    end
    subgraph "CodeEntitySpace"
        B --> H["docs/en/src/getting-started/"]
        C --> I["docs/en/src/story-library/"]
        D --> J["docs/en/src/editing-stories/"]
        E --> F["docs/en/src/publishing/"]
        F --> L["docs/en/src/story-formats/"]
        G --> M["docs/en/src/release-notes/"]
    end
```
*Figure 1: Mapping of mdBook documentation sections to source files under `docs/en/src/`.*

Sources: `docs/en/src/SUMMARY.md:1-81` [docs/en/src/SUMMARY.md]()

---

## Release Notes and Version History (Twine 1.x to 2.x)

The Twine codebase has undergone a major architectural evolution:

1. **Twine 1.x Series**: Written entirely in Python as a desktop application for macOS and Windows [docs/en/src/release-notes/1-0.md:1-6](). It relied on custom Python headers and local file templates, lacking a web-native distribution.
2. **Twine 2.x Series**: Built as a modern web application using React, TypeScript, and Vite, with a desktop wrapper powered by Electron.

The release notes history tracked within `docs/en/src/release-notes/` [docs/en/src/SUMMARY.md:65-80]() highlights key milestones in the 2.x series:

- **2.9.x Series**: Introduced Progressive Web App (PWA) installation support for browser Twine, added `data-tag` attributes on passage cards for custom CSS targeting, and updated story formats like Chapbook and SugarCube [docs/en/src/release-notes/2-9.md:1-60]().
- **2.10.x Series**: Moved the story format list into an inline modal dialog rather than a dedicated screen, and added preferences to disable enhanced text editors for screen reader compatibility [docs/en/src/release-notes/2-10.md:1-23]().
- **2.11.x Series**: Replaced passage editor tag toolbars with unified dropdown dialogs, introduced automatic color assignment for new tags, and upgraded the underlying Electron runtime [docs/en/src/release-notes/2-11.md:1-48]().
- **2.12.x Series**: Enhanced passage editing persistence (immediately saving pending changes on blur), updated Electron to version 43, and patched security vulnerabilities regarding local command execution in App Twine [docs/en/src/release-notes/2-12.md:1-28]().

Sources: `docs/en/src/release-notes/1-0.md:1-6` [docs/en/src/release-notes/1-0.md](), `docs/en/src/release-notes/2-9.md:1-61` [docs/en/src/release-notes/2-9.md](), `docs/en/src/release-notes/2-10.md:1-23` [docs/en/src/release-notes/2-10.md](), `docs/en/src/release-notes/2-11.md:1-49` [docs/en/src/release-notes/2-11.md](), `docs/en/src/release-notes/2-12.md:1-28` [docs/en/src/release-notes/2-12.md]()

---

## Desktop Configuration and Application Preferences (`src/electron/main-process/app-prefs.ts`)

In the Electron desktop build, low-level operational preferences—such as folder paths for backups, story libraries, and scratch spaces—are managed independently from web storage via `src/electron/main-process/app-prefs.ts` [src/electron/main-process/app-prefs.ts:1-80]().

### Preference Data Structures and Precedence

The module defines `AppPrefName` union types governing build-specific storage configuration [src/electron/main-process/app-prefs.ts:8-13]():

```typescript
export type AppPrefName =
	| 'backupFolderPath'
	| 'disableHardwareAcceleration'
	| 'scratchFolderPath'
	| 'scratchFileCleanupAge'
	| 'storyLibraryFolderPath';
```

Preference loading is performed synchronously during main process initialization (`loadAppPrefs()`) because Electron requires configuration prior to app readiness [src/electron/main-process/app-prefs.ts:33-51](). Values are resolved following a strict precedence hierarchy:
1. Programmatic overrides via `setAppPref()` [src/electron/main-process/app-prefs.ts:54-68]()
2. Command-line arguments parsed via `minimist` [src/electron/main-process/app-prefs.ts:34-44]()
3. Persistent JSON storage in `app-prefs.json` [src/electron/main-process/app-prefs.ts:38-44]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LoadApplicationPreferences"] --> B["ParseCommandLineArgs"]
        A --> C["ReadAppPrefsJsonFile"]
        A --> D["StoreInMemoryCache"]
    end
    subgraph "CodeEntitySpace"
        B --> E["minimist(process.argv)"]
        C --> F["loadJsonFileSync('app-prefs.json')"]
        D --> G["prefs[prefName] = value"]
        G --> H["getAppPref(name)"]
        G --> I["setAppPref(name, value)"]
        I --> J["saveJsonFile('app-prefs.json', prefs)"]
    end
```
*Figure 2: Data flow and execution path for Electron app preferences management.*

Sources: `src/electron/main-process/app-prefs.ts:1-80` [src/electron/main-process/app-prefs.ts]()

---

# Page: Architecture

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

# Page: Web Application

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- index.html
- public/locales/en-US.json
- src/app.tsx
- src/components/error/__tests__/safari-warning-card.test.tsx
- src/components/error/safari-warning-card.tsx
- src/dialogs/__tests__/app-prefs.test.tsx
- src/dialogs/app-prefs.tsx
- src/externals.d.ts
- src/routes/__tests__/index.test.tsx
- src/routes/index.tsx
- src/routes/story-edit/__mocks__/story-edit-route.tsx
- src/routes/story-list/__mocks__/story-list-route.tsx
- src/routes/story-play/__mocks__/story-play-route.tsx
- src/routes/story-proof/__mocks__/story-proof-route.tsx
- src/store/prefs/defaults.ts
- src/store/prefs/prefs.types.ts
- src/test-util/fakes.ts
- src/util/__tests__/locales.test.ts
- src/util/i18n.ts

</details>



## Purpose and Scope

This document details the architecture, bootstrap sequence, routing system, and React context providers that comprise Twine's web application. It covers how the application initializes from `index.html` through `src/index.tsx` [index.html:1-15](), sets up global providers in `src/app.tsx` [src/app.tsx:1-29](), and manages client-side navigation using `src/routes/index.tsx` [src/routes/index.tsx:1-59](). For desktop application details, see [Desktop Application](#2.2).

Sources: [index.html:1-15](), [src/app.tsx:1-29](), [src/routes/index.tsx:1-59]()

---

## Architecture and Bootstrap Sequence

The web application is a single-page React application bundled via Vite. Execution begins at `index.html`, which establishes the root DOM node and loads the TypeScript module entry point `src/index.tsx` [index.html:1-15](). 

```mermaid
graph TD
    subgraph "Natural Language Space"
        HTMLPage["HTML Entry Point"] --> ScriptModule["JavaScript Module Loader"]
        ScriptModule --> ReactMount["React DOM Mount"]
        ReactMount --> RootComponent["Root Application Container"]
    end

    subgraph "Code Entity Space"
        IndexHTML["index.html"] --> IndexTSX["src/index.tsx"]
        IndexTSX --> AppComp["App() in src/app.tsx"]
        AppComp --> RootContainer["div#root"]
    end

    HTMLPage -.-> IndexHTML
    ScriptModule -.-> IndexTSX
    ReactMount -.-> AppComp
    RootComponent -.-> RootContainer
```

Sources: [index.html:1-15]()

### Bootstrap Flow

1. The browser loads `index.html`, encountering the `<div id="root"></div>` container and the ES module script pointer `src/index.tsx` [index.html:10-13]().
2. `src/index.tsx` mounts the top-level `App` component into the root DOM element.
3. The `App` component (`src/app.tsx`) establishes the global provider hierarchy and error boundary before rendering the router [src/app.tsx:13-29]().

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant HTML as "index.html"
    participant Entry as "src/index.tsx"
    participant App as "App() [src/app.tsx]"
    participant Router as "Routes() [src/routes/index.tsx]"

    Browser->>HTML: "Load index.html"
    HTML->>Entry: "Execute module src/index.tsx"
    Entry->>App: "ReactDOM.render(<App />, root)"
    App->>Router: "Mount Providers & Suspense & <Routes />"
    Router->>Browser: "Render active Route view"
```

Sources: [index.html:1-15](), [src/app.tsx:1-29](), [src/routes/index.tsx:1-59]()

---

## Context Providers and State Initialization

The `App` component defined in `src/app.tsx` wraps the entire application in a stacked hierarchy of React context providers and utility hooks [src/app.tsx:13-29](). This ensures state containers, internationalization settings, and theme configurations are available throughout the component tree.

```mermaid
graph TD
    subgraph "Code Entity Space: Provider Hierarchy"
        ErrorBoundary["GlobalErrorBoundary<br>src/components/error"] --> PrefsProvider["PrefsContextProvider<br>src/store/prefs"]
        PrefsProvider --> LocaleSwitcher["LocaleSwitcher<br>src/store/locale-switcher"]
        PrefsProvider --> ThemeSetter["ThemeSetter<br>src/store/theme-setter"]
        PrefsProvider --> FormatProvider["StoryFormatsContextProvider<br>src/store/story-formats"]
        FormatProvider --> StoriesProvider["StoriesContextProvider<br>src/store/stories"]
        StoriesProvider --> StateLoader["StateLoader<br>src/store/state-loader"]
        StateLoader --> Suspense["React.Suspense<br>fallback=LoadingCurtain"]
        Suspense --> Routes["Routes<br>src/routes/index.tsx"]
    end
```

### Provider Responsibilities

- **`GlobalErrorBoundary`**: Catches unhandled runtime errors in the component tree and displays fallback UI [src/app.tsx:14]().
- **`PrefsContextProvider`**: Manages user preferences state (themes, fonts, storage settings) via a React reducer [src/app.tsx:15]().
- **`LocaleSwitcher`**: Synchronizes i18next locale settings with the user's active preferences [src/app.tsx:16]().
- **`ThemeSetter`**: Applies CSS variables and document classes corresponding to the selected application theme (`light`, `dark`, or `system`) [src/app.tsx:17]().
- **`StoryFormatsContextProvider`**: Loads and manages available story formats (Harlowe, SugarCube, etc.) [src/app.tsx:18]().
- **`StoriesContextProvider`**: Manages stories, passages, and undo/redo history state [src/app.tsx:19]().
- **`StateLoader`**: Asynchronously bootstraps stored stories and formats from persistence backends into the React stores [src/app.tsx:20]().
- **`React.Suspense`**: Displays a `LoadingCurtain` fallback while route components are lazily evaluated [src/app.tsx:21-23]().

Sources: [src/app.tsx:1-29]()

---

## Routing System

Client-side navigation is managed by `Routes` in `src/routes/index.tsx`, utilizing `react-router-dom`'s `HashRouter` [src/routes/index.tsx:11-59](). A `HashRouter` is selected specifically to align document href locations with local story format asset loading across both web and Electron contexts [src/routes/index.tsx:14-17]().

```mermaid
graph TD
    subgraph "Code Entity Space: Route Map"
        HashRouter["HashRouter"] --> WelcomeCheck{prefs.welcomeSeen}
        WelcomeCheck -->|False| WelcomeRoute1["<WelcomeRoute />"]
        WelcomeCheck -->|True| SwitchBlock["Switch"]

        SwitchBlock --> PathRoot["Route exact path='/'<br><StoryListRoute />"]
        SwitchBlock --> PathWelcome["Route path='/welcome'<br><WelcomeRoute />"]
        SwitchBlock --> PathPlay["Route path='/stories/:storyId/play'<br><StoryPlayRoute />"]
        SwitchBlock --> PathProof["Route path='/stories/:storyId/proof'<br><StoryProofRoute />"]
        SwitchBlock --> PathTestPassage["Route path='/stories/:storyId/test/:passageId'<br><StoryTestRoute />"]
        SwitchBlock --> PathTest["Route path='/stories/:storyId/test'<br><StoryTestRoute />"]
        SwitchBlock --> PathEdit["Route path='/stories/:storyId'<br><StoryEditRoute />"]
        SwitchBlock --> PathWildcard["Route path='*'<br>Console warn + <StoryListRoute />"]
    end
```

### Route Definitions

- **` / `**: Renders the story library (`StoryListRoute`) displaying available user stories [src/routes/index.tsx:23-25]().
- **`/welcome`**: Renders the first-run welcome tutorial (`WelcomeRoute`) if `prefs.welcomeSeen` is false [src/routes/index.tsx:26-28]().
- **`/stories/:storyId/play`**: Launches the story playback environment (`StoryPlayRoute`) [src/routes/index.tsx:29-31]().
- **`/stories/:storyId/proof`**: Generates a proofing view (`StoryProofRoute`) for reviewing story content [src/routes/index.tsx:32-34]().
- **`/stories/:storyId/test/:passageId` & `/stories/:storyId/test`**: Initiates testing mode from a specific passage or story start (`StoryTestRoute`) [src/routes/index.tsx:35-40]().
- **`/stories/:storyId`**: Opens the primary story editing workspace (`StoryEditRoute`) containing the passage map and editors [src/routes/index.tsx:41-43]().
- **Catch-all (`*`)**: Logs a warning via `console.warn` and defaults to rendering `StoryListRoute` [src/routes/index.tsx:44-52]().

Sources: [src/routes/index.tsx:1-59]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/__mocks__/electron.ts
- src/__mocks__/fs-extra.ts
- src/electron/main-process/__tests__/app-prefs.test.ts
- src/electron/main-process/__tests__/hardware-acceleration.test.ts
- src/electron/main-process/__tests__/init-app.test.ts
- src/electron/main-process/__tests__/ipc.test.ts
- src/electron/main-process/__tests__/json-file.test.ts
- src/electron/main-process/__tests__/menu-bar.test.ts
- src/electron/main-process/__tests__/relaunch-dialog.test.ts
- src/electron/main-process/__tests__/scratch-file.test.ts
- src/electron/main-process/__tests__/story-file.test.ts
- src/electron/main-process/__tests__/track-file-changes.test.ts
- src/electron/main-process/init-app.ts
- src/electron/main-process/ipc.ts
- src/electron/main-process/json-file.ts
- src/electron/main-process/menu-bar.ts
- src/electron/main-process/preload.ts
- src/electron/main-process/scratch-file.ts
- src/electron/main-process/story-file.ts
- src/electron/shared/electron-shared.types.ts
- src/store/__tests__/use-story-launch.test.ts
- src/store/use-story-launch.ts

</details>



## Purpose and Scope

This page documents the technical implementation of the Electron-based desktop application for Twine. It covers the main process startup lifecycle (`initApp()`), window creation (`createWindow()`), native menu bar integration (`initMenuBar()`), Inter-Process Communication (`initIpc()`), preload scripts and security sandboxing, local filesystem story file operations (`loadStories()`, `saveStoryHtml()`), and temporary scratch file handling for playing, testing, and proofing stories (`openHtmlWithScratchFile()`). For information regarding the web version, see [Web Application](#2.1).

Sources:
- [src/electron/main-process/init-app.ts:1-85]()
- [src/electron/main-process/ipc.ts:1-162]()
- [src/electron/main-process/story-file.ts:1-139]()
- [src/electron/main-process/scratch-file.ts:1-76]()

---

## Main Process Startup and Lifecycle

The desktop application initializes through `initApp()` in [src/electron/main-process/init-app.ts:63-85](), which configures locales, sets up the story directory, schedules automated backups, initializes IPC and the menu bar, and creates the primary application window (`createWindow()`).

Title: "Main Process Startup Code Entities"
```mermaid
flowchart TB
    subgraph "MainProcessSpace"
        initApp["initApp()"] --> initLocales["initLocales()"]
        initApp --> initStoryDirectory["initStoryDirectory()"]
        initApp --> createStoryDirectory["createStoryDirectory()"]
        initApp --> backupStoryDirectory["backupStoryDirectory()"]
        initApp --> setInterval["setInterval(backupStoryDirectory, 1200000)"]
        initApp --> initIpc["initIpc()"]
        initApp --> initMenuBar["initMenuBar()"]
        initApp --> appOn["app.on('will-quit')"] --> cleanScratchDirectory["cleanScratchDirectory()"]
        initApp --> createWindow["createWindow()"]
    end
```
Sources:
- [src/electron/main-process/init-app.ts:63-85]()
- [src/electron/main-process/__tests__/init-app.test.ts:35-71]()

The `createWindow()` function instantiates a `BrowserWindow` with sandboxed web preferences, loading the compiled renderer index HTML file [src/electron/main-process/init-app.ts:16-33](). When the window is ready, user CSS is injected if present, developer tools are opened in non-packaged builds, and external navigation is intercepted to open in the system browser [src/electron/main-process/init-app.ts:35-61]().

Sources:
- [src/electron/main-process/init-app.ts:16-61]()

---

## Menu Bar Architecture

The application menu bar is constructed via `initMenuBar()` in [src/electron/main-process/menu-bar.ts:17-133](). It builds standard OS menus (Application/Twine, Edit, View, Window, Help) with localized labels and callbacks for actions like setting the story library folder (`chooseStoryDirectoryPath`), revealing the library (`revealStoryDirectory`), checking for updates (`checkForUpdate`), toggling hardware acceleration (`toggleHardwareAcceleration`), and showing developer tools [src/electron/main-process/menu-bar.ts:17-133]().

Title: "Menu Bar Code Entity Mapping"
```mermaid
flowchart LR
    subgraph "MenuCodeSpace"
        initMenuBar["initMenuBar()"] --> template["MenuItemConstructorOptions[]"]
        template --> appMenu["Application Menu / app.getName()"]
        template --> editMenu["Edit Menu (undo, redo, cut, copy, paste)"]
        template --> viewMenu["View Menu -> revealStoryDirectory()"]
        template --> windowMenu["Window Menu (minimize, close)"]
        template --> helpMenu["Help Menu -> toggleHardwareAcceleration()"]
    end
```
Sources:
- [src/electron/main-process/menu-bar.ts:17-133]()
- [src/electron/main-process/__tests__/menu-bar.test.ts:24-196]()

---

## Inter-Process Communication (IPC) and Preload

Communication between the renderer process (React application) and the main process is handled via Electron IPC. `initIpc()` in [src/electron/main-process/ipc.ts:17-162]() registers channels using both `ipcMain.handle()` (for request-response queries like `load-prefs`, `load-stories`, `load-story-formats`) and `ipcMain.on()` (for event-driven commands like `delete-story`, `rename-story`, `save-json`, `save-story-html`, and `open-html-with-scratch-file`).

To prevent data loss from rapid story edits, `save-story-html` maintains a map of debounced savers (`storySavers`) keyed by story ID, flushing all pending writes on app quit [src/electron/main-process/ipc.ts:26-31, 105-161]().

Title: "IPC Data Flow and Code Entities"
```mermaid
flowchart TB
    subgraph "CodeEntitySpace"
        Renderer["Renderer Process (React)"] --> |"ipcRenderer.invoke / send"| ipcMain["ipcMain handlers in ipc.ts"]
        ipcMain --> |"loadStories()"| storyFile["story-file.ts"]
        ipcMain --> |"loadPrefs()"| prefs["prefs.ts"]
        ipcMain --> |"loadStoryFormats()"| formats["story-formats.ts"]
        ipcMain --> |"saveStoryHtml()"| debounced["Debounced storySavers"]
        debounced --> |"writeFile / move"| fs["fs-extra File System"]
    end
```
Sources:
- [src/electron/main-process/ipc.ts:1-162]()
- [src/electron/main-process/__tests__/ipc.test.ts:22-207]()

---

## Story Files and Scratch Files

### Story Library and File Operations

Stories are stored as individual `.html` files in the user's story directory. The module [src/electron/main-process/story-file.ts]() provides core file operations:
- `loadStories()`: Reads all `.html` files in the directory, retrieves file stats and modification times (`mtime`), and begins tracking file external changes [src/electron/main-process/story-file.ts:30-53]().
- `saveStoryHtml()`: Implements a safe atomic save by writing to a temporary file in `app.getPath('temp')` before moving/overwriting the target path, checking for external modifications [src/electron/main-process/story-file.ts:59-100]().
- `deleteStory()`: Moves a story file to the system trash via `shell.trashItem()` and stops tracking it [src/electron/main-process/story-file.ts:106-118]().
- `renameStory()`: Renames the HTML file on disk when a story's title changes [src/electron/main-process/story-file.ts:124-139]().

Sources:
- [src/electron/main-process/story-file.ts:1-139]()
- [src/electron/main-process/__tests__/story-file.test.ts:30-236]()

### Scratch Files and Launching

When playing, testing, or proofing stories in the desktop application, the renderer invokes `openHtmlWithScratchFile(data, filename)` via `window.twineElectron` [src/store/__tests__/use-story-launch.test.ts:63-132](). This function validates that the filename contains no subdirectories and ends with `.html`, writes the compiled HTML string into the scratch directory (`scratchDirectoryPath()`), and opens the file using `shell.openPath()` [src/electron/main-process/scratch-file.ts:62-76](). Old scratch files are automatically cleaned up on app startup or quit [src/electron/main-process/init-app.ts:72-74](), [src/electron/main-process/scratch-file.ts:27-55]().

Sources:
- [src/electron/main-process/scratch-file.ts:1-76]()
- [src/store/__tests__/use-story-launch.test.ts:63-132]()

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/store/__tests__/state-loader.test.tsx
- src/store/persistence/electron-ipc/__tests__/save-json.test.ts
- src/store/persistence/electron-ipc/prefs/__tests__/load.test.ts
- src/store/persistence/electron-ipc/prefs/load.ts
- src/store/persistence/electron-ipc/prefs/save-middleware.ts
- src/store/persistence/electron-ipc/stories/__tests__/load.test.ts
- src/store/persistence/electron-ipc/stories/__tests__/save-middleware.test.ts
- src/store/persistence/electron-ipc/stories/load.ts
- src/store/persistence/electron-ipc/stories/save-middleware.ts
- src/store/persistence/electron-ipc/story-formats/__tests__/load.test.ts
- src/store/persistence/electron-ipc/story-formats/save-middleware.ts
- src/store/persistence/local-storage/prefs/__tests__/save-middleware.test.ts
- src/store/persistence/local-storage/prefs/save-middleware.ts
- src/store/persistence/local-storage/stories/save-middleware.ts
- src/store/persistence/local-storage/story-formats/save-middleware.ts
- src/store/prefs/__tests__/reducer.test.ts
- src/store/prefs/reducer.ts
- src/store/state-loader.tsx
- src/store/story-formats/__tests__/getters.test.ts
- src/store/story-formats/getters.ts

</details>



This document details how story data, user preferences, and story formats flow through Twine from initial loading via `StateLoader`, through state management and persistence layers (Local Storage and Electron IPC), to final export and publication.

For information about the overall architecture, see [Architecture](#2) and for specific details about Story Management, see [Story Management](#3.1).

## Data Model Overview

Twine's core data model revolves around `Story` and `Passage` objects that represent the content and structure of interactive narratives [src/store/stories.ts]().

```mermaid
graph TD
    Story["Story"] -->|contains| Passages["Passages[]"]
    Story -->|contains| Metadata["Metadata (name, ifid, etc.)"]
    Story -->|contains| JavaScript["JavaScript"]
    Story -->|contains| Stylesheet["Stylesheet"]
    Story -->|contains| TagColors["TagColors"]
    Story -->|references| StartPassage["Start Passage"]
    
    Passages -->|have| Name["Name"]
    Passages -->|have| Text["Content Text"]
    Passages -->|have| Tags["Tags[]"]
    Passages -->|have| Position["Position (left, top)"]
    Passages -->|have| Size["Size (width, height)"]
    
    Text -->|may contain| Links["Links to Other Passages"]
```
Title: Core Data Model Hierarchy
Sources: [src/store/stories.ts](), [src/util/twee.ts]()

### Story Model

The `Story` object is the primary data structure in Twine, containing all information about an interactive story [src/store/stories.ts]():

```typescript
interface Story {
    id: string;                         // Unique identifier
    name: string;                       // Story name
    ifid: string;                       // Interactive Fiction ID
    lastUpdate: Date;                   // Last modification time
    passages: Passage[];                // Array of passages
    script: string;                     // JavaScript code
    stylesheet: string;                 // CSS styles
    storyFormat: string;                // Format name (e.g., "Harlowe")
    storyFormatVersion: string;         // Format version
    startPassage: string;               // ID of starting passage
    tagColors: Record<string, string>;  // Tag color mapping
    zoom: number;                       // Editor zoom level
}
```

### Passage Model

The `Passage` object represents a single node in the story, containing both content and metadata [src/store/stories.ts]():

```typescript
interface Passage {
    id: string;              // Unique identifier
    name: string;            // Passage name
    text: string;            // Passage content
    tags: string[];          // Array of tags
    story: string;           // Parent story ID
    left: number;            // X position in editor
    top: number;             // Y position in editor
    width: number;           // Width in editor
    height: number;          // Height in editor
    selected?: boolean;      // Selection state in UI (transient)
}
```

Sources: [src/store/stories.ts]()

## State Initialization and Loading

When Twine starts up, the `StateLoader` component coordinates the loading and asynchronous initialization of story formats, user preferences, and story states [src/store/state-loader.tsx:9-94]().

### Initialization Sequence

```mermaid
graph TD
    Start["Application Startup"] --> StateLoader["StateLoader Component\n[src/store/state-loader.tsx:9-94]()"]
    StateLoader --> LoadFormats["storyFormats.load()\n[src/store/state-loader.tsx:31]()"]
    StateLoader --> LoadPrefs["prefs.load()\n[src/store/state-loader.tsx:32]()"]
    StateLoader --> LoadStories["stories.load()\n[src/store/state-loader.tsx:33]()"]
    
    LoadFormats --> InitFormats["formatsDispatch({type: 'init'})\n[src/store/state-loader.tsx:35]()"]
    LoadPrefs --> InitPrefs["prefsDispatch({type: 'init'})\n[src/store/state-loader.tsx:36]()"]
    LoadStories --> InitStories["storiesDispatch({type: 'init'})\n[src/store/state-loader.tsx:37]()"]
    
    InitFormats --> RepairFormats["formatsDispatch({type: 'repair'})\n[src/store/state-loader.tsx:57]()"]
    RepairFormats --> RepairPrefs["prefsDispatch({type: 'repair', allFormats})\n[src/store/state-loader.tsx:64]()"]
    RepairPrefs --> RepairStories["repairStories()\n[src/store/state-loader.tsx:71]()"]
    RepairStories --> Ready["Children Rendered\n[src/store/state-loader.tsx:89-93]()"]
```
Title: Initialization and Repair Pipeline
Sources: [src/store/state-loader.tsx:9-94](), [src/store/__tests__/state-loader.test.tsx:56-75]()

## Persistence and Save Middleware

State changes dispatched to the stores flow through middleware to persist modifications to either browser Local Storage or the Electron file system [src/store/persistence/local-storage/stories/save-middleware.ts:24-198](), [src/store/persistence/electron-ipc/stories/save-middleware.ts:27-119]().

### Local Storage vs Electron IPC Flow

```mermaid
graph TB
    Action["Dispatch Action\n(e.g., updateStory, createPassage)"] --> Reducer["Reducers\n[src/store/stories.ts]()"]
    Reducer --> StateUpdate["Updated Store State"]
    StateUpdate --> MiddlewareChoice{"Backend Type?"}
    
    MiddlewareChoice -->|Web Local Storage| LSFolder["saveMiddleware()\n[src/store/persistence/local-storage/stories/save-middleware.ts:24-198]()"]
    MiddlewareChoice -->|Electron IPC| IPCFolder["saveMiddleware()\n[src/store/persistence/electron-ipc/stories/save-middleware.ts:27-119]()"]
    
    LSFolder --> DoUpdateTx["doUpdateTransaction()\n[src/store/persistence/local-storage/stories/save-middleware.ts:41]()"]
    DoUpdateTx --> SaveStoryLS["saveStory()\nsavePassage()\n[src/store/persistence/local-storage/stories/save.ts]()"]
    
    IPCFolder --> CheckPersistable["isPersistableStoryChange()\nisPersistablePassageChange()\n[src/store/persistence/electron-ipc/stories/save-middleware.ts:63,94]()"]
    CheckPersistable --> TwineElectron["window.twineElectron IPC Bridge\n[src/electron/shared.ts]()"]
    TwineElectron --> MainProcess["Electron Main Process File System Write"]
```
Title: Persistence and Save Middleware Architecture
Sources: [src/store/persistence/local-storage/stories/save-middleware.ts:24-198](), [src/store/persistence/electron-ipc/stories/save-middleware.ts:27-119]()

### Handling Preference Repairs

Preferences are validated and repaired using the preference reducer, which checks data types, validates passage tag display settings, and verifies that selected proofing and story formats exist within available story formats [src/store/prefs/reducer.ts:5-115]().

Sources: [src/store/prefs/reducer.ts:5-115](), [src/store/prefs/__tests__/reducer.test.ts:39-212]()

## Import Data Flow

Twine can import stories from Twee text format or HTML files [src/util/twee.ts:137-272](), [src/util/import.ts:130-159]().

```mermaid
graph TB
    TweeText["Twee Text"] --> storyFromTwee["storyFromTwee()"]
    HTMLFile["HTML File"] --> importStories["importStories()"]
    
    storyFromTwee --> ExtractContent["Extract Content"]
    storyFromTwee --> ExtractMetadata["Extract Metadata"]
    ExtractContent --> CreatePassages["Create Passage Objects"]
    ExtractMetadata --> CreateStory["Create Story Object"]
    CreatePassages --> CreateStory
    
    importStories --> ParseDOM["Parse DOM"]
    ParseDOM --> ExtractStoryData["Extract tw-storydata"]
    ExtractStoryData --> ExtractPassageData["Extract tw-passagedata"]
    ExtractStoryData --> StoryAttrs["Process Story Attributes"]
    ExtractPassageData --> PassageObjs["Create Passage Objects"]
    StoryAttrs --> StoryObj["Create Story Object"]
    PassageObjs --> StoryObj
    
    CreateStory --> AddToStories["Add to Stories State"]
    StoryObj --> AddToStories
```
Title: Import Data Flow Architecture
Sources: [src/util/twee.ts:137-272](), [src/util/import.ts:130-159]()

### Twee Import Process

The Twee import process in `storyFromTwee()` works as follows:
1. Split the Twee source into passage blocks (lines starting with `::`).
2. Process special passages:
   - `StoryTitle` sets the story name.
   - `StoryData` sets story metadata like format, start passage, etc.
   - Passages tagged with `script` or `stylesheet` are added to the story's script or stylesheet properties.
3. Regular passages are converted to Passage objects using `passageFromTwee()`.
4. A new Story object is created with all the extracted data, including a new UUID.

Sources: [src/util/twee.ts:137-272]()

### HTML Import Process

The HTML import process in `importStories()` follows these steps:
1. Parse the HTML content into a DOM structure.
2. Find all `<tw-storydata>` elements containing story metadata.
3. For each story element:
   - Extract story attributes like name, format, and format version.
   - Extract passage data from nested `<tw-passagedata>` elements.
   - Create Passage objects from the passage data.
   - Create a Story object with the extracted data.
4. Apply default values for any missing attributes using `defaults()`.

Sources: [src/util/import.ts:130-159]()

## Editing Data Flow

The story editor UI allows users to manipulate passages and story data [src/routes/story-edit/story-edit-route.tsx:21-85](), [src/components/passage/passage-map/passage-map.tsx:72-227]().

```mermaid
graph TB
    StoryEditRoute["StoryEditRoute Component"] --> UndoableStoriesProvider["UndoableStoriesContextProvider"]
    StoryEditRoute --> PassageMap["MarqueeablePassageMap"]
    PassageMap --> PassageCards["PassageCardGroup"]
    PassageCards --> PassageCard["PassageCard Components"]
    
    PassageCard --> PassageInteraction["Passage Interactions"]
    
    PassageInteraction --> PassageSelection["Select Passage"]
    PassageInteraction --> PassageDrag["Drag Passage"]
    PassageInteraction --> PassageEdit["Edit Passage"]
    
    PassageSelection --> SelectHandler["handleSelectPassage()"]
    PassageDrag --> DragHandler["handleDragPassages()"]
    PassageEdit --> EditHandler["handleEditPassage()"]
    
    SelectHandler --> UndoableDispatch["UndoableStoriesContext.dispatch()"]
    DragHandler --> UndoableDispatch
    EditHandler --> UndoableDispatch
    
    UndoableDispatch --> RecordAction["Record Action for Undo"]
    UndoableDispatch --> UpdateStories["Update Stories State"]
    UpdateStories --> PersistChanges["Persist Changes"]
```
Title: Story Editor UI and Undoable Dispatch Flow
Sources: [src/routes/story-edit/story-edit-route.tsx:21-85](), [src/components/passage/passage-map/passage-map.tsx:72-227]()

### Editing Actions

When passages are modified:
1. UI components call handler functions (`handleSelectPassage()`, `handleDragPassages()`, `handleEditPassage()`).
2. These handlers dispatch actions to the `UndoableStoriesContext`.
3. The context records the action for undo/redo and updates the state.
4. Changes are persisted to storage via save middleware.

Sources: [src/routes/story-edit/story-edit-route.tsx:21-85]()

## Export Data Flow

Stories can be exported as Twee text or published as HTML [src/util/twee.ts:274-322]().

```mermaid
graph TB
    StoryObject["Story Object"] --> ExportChoice{"Export Format"}
    
    ExportChoice -->|Twee| ExportTwee["Export as Twee"]
    ExportChoice -->|HTML| PublishHTML["Publish as HTML"]
    
    ExportTwee --> storyToTwee["storyToTwee()"]
    storyToTwee --> FormatStoryTitle["Format StoryTitle Passage"]
    storyToTwee --> FormatStoryData["Format StoryData Passage"]
    storyToTwee --> FormatPassages["Format Each Passage"]
    FormatPassages --> passageToTwee["passageToTwee()"]
    
    PublishHTML --> LoadStoryFormat["Load Story Format"]
    LoadStoryFormat --> CompileStory["Compile with Format"]
    
    FormatStoryTitle --> CombineTwee["Combine into Twee Text"]
    FormatStoryData --> CombineTwee
    passageToTwee --> CombineTwee
    
    CombineTwee --> TweeFile["Twee Text File"]
    CompileStory --> HTMLFile["HTML File"]
```
Title: Export and Publication Flow
Sources: [src/util/twee.ts:274-322]()

### Twee Export Process

The Twee export process using `storyToTwee()`:
1. Creates special passages (`StoryTitle`, `StoryData`, scripts, stylesheets).
2. Each regular passage is formatted with `passageToTwee()`.
3. All passage text is combined into a single Twee document.
4. Special characters are escaped where necessary.

Sources: [src/util/twee.ts:274-322]()

### HTML Publishing Process

The HTML publishing process:
1. The selected story format is loaded.
2. The story data is compiled using the format's template.
3. The resulting HTML includes story metadata attributes, passage data elements, and the story format's JavaScript and CSS.
4. The HTML file is offered for download or opened directly.

Sources: [src/util/twee.ts:274-322]()

## Component Data Flow

The following diagram shows how data flows between components in the story editor:

```mermaid
graph TB
    StoryEditRoute["StoryEditRoute"] --> |"story prop"| StoryEditToolbar["StoryEditToolbar"]
    StoryEditRoute --> |"story prop"| MarqueeablePassageMap["MarqueeablePassageMap"]
    
    MarqueeablePassageMap --> |"passages, formatName props"| PassageMap["PassageMap"]
    PassageMap --> |"passages prop"| PassageConnections["PassageConnections"]
    PassageMap --> |"passages prop"| PassageCardGroup["PassageCardGroup"]
    
    PassageCardGroup --> |"passage prop"| PassageCard["PassageCard (multiple)"]
    PassageCard --> |"passage prop"| PassageEditor["PassageEditor (on edit)"]
    
    PassageEditor --> |"onChange callback"| PassageCard
    PassageCard --> |"onEdit callback"| PassageCardGroup
    PassageCardGroup --> |"onEdit callback"| PassageMap
    PassageMap --> |"onEdit callback"| MarqueeablePassageMap
    MarqueeablePassageMap --> |"handleEditPassage"| StoryEditRoute
    StoryEditRoute --> |"dispatch"| UndoableStoriesContext["UndoableStoriesContext"]
```
Title: Unidirectional Component Data Propagation
Sources: [src/routes/story-edit/story-edit-route.tsx:21-85](), [src/components/passage/passage-map/passage-map.tsx:72-227]()

### Passage Connection Detection

Passage connections (links between passages) are detected dynamically by parsing the text content of passages rather than being explicitly stored in the data model [src/components/passage/passage-connections/passage-connections.tsx]().

Sources: [src/components/passage/passage-connections/passage-connections.tsx]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/store/__tests__/defaults.test.tsx
- src/store/stories/reducer/index.ts
- src/store/stories/reducer/repair/__tests__/repair-passage.test.ts
- src/store/stories/reducer/repair/__tests__/repair-state.test.ts
- src/store/stories/reducer/repair/__tests__/repair-story.test.ts
- src/store/stories/reducer/repair/index.ts
- src/store/stories/reducer/repair/repair-state.ts
- src/store/stories/stories.types.ts
- src/store/story-formats/__tests__/reducer.test.ts

</details>



## Purpose and Scope

The Twine application manages its global state through a React context and reducer architecture anchored in `src/store`. This architecture coordinates story data, story formats, user preferences, and persistence synchronization across both web and desktop environments. 

This page provides a high-level overview of the state management system. For detailed specifications, refer to the child pages:
- Stories Store: Actions, Reducers, Getters — [Stories Store: Actions, Reducers, Getters](#2.4.1)
- Undo/Redo System — [Undo/Redo System](#2.4.2)
- Persistence Layer — [Persistence Layer](#2.4.3)

```mermaid
graph TD
    title "State Store Context Architecture"
    A["React Application"] --> B["StoriesContext src/store/stories/stories.types.ts"]
    B --> C["StoriesDispatch src/store/stories/stories.types.ts"]
    C --> D["reducer src/store/stories/reducer/index.ts"]
    D --> E["repairState src/store/stories/reducer/repair/repair-state.ts"]
```
Sources: `src/store/stories/stories.types.ts:211-214`, `src/store/stories/reducer/index.ts:14-62`, `src/store/stories/reducer/repair/repair-state.ts:5-13`

---

## Stories Store: Actions, Reducers, Getters

The stories store manages an array of `Story` objects and their child `Passage` entities (`[src/store/stories/stories.types.ts:55-116]()`). State changes are triggered via strongly-typed action creators that handle story creation, passage editing, tagging, and state repair (`[src/store/stories/stories.types.ts:122-197]()`). 

The core reducer router (`[src/store/stories/reducer/index.ts:14-62]`) delegates incoming actions to specific handlers, such as `createStory` (`[src/store/stories/reducer/index.ts:25-26]()`), `updatePassage` (`[src/store/stories/reducer/index.ts:43-49]()`), and `repairState` (`[src/store/stories/reducer/index.ts:40-41]()`). Repair routines ensure that loaded or legacy data structures conform to current schema expectations by fixing missing IDs, coordinates, or missing story formats (`[src/store/stories/reducer/repair/repair-passage.ts:1-112]()`, `[src/store/stories/reducer/repair/repair-story.ts:1-139]()`).

For detailed documentation on action payloads, reducer logic, and entity getters, see [Stories Store: Actions, Reducers, Getters](#2.4.1).

```mermaid
graph LR
    title "Action Dispatch Lifecycle"
    A["User Action"] --> B["StoriesDispatch src/store/stories/stories.types.ts"]
    B --> C["reducer src/store/stories/reducer/index.ts"]
    C --> D["StoriesState src/store/stories/stories.types.ts"]
```
Sources: `src/store/stories/stories.types.ts:122-201`, `src/store/stories/reducer/index.ts:14-62`

---

## Undo/Redo System

Twine maintains an undoable-stories context that wraps state dispatches to support history tracking. When edits are made to stories or passages, reverse-actions and reverse-thunks are constructed to enable seamless reversion of user changes.

For detailed mechanics on history stacking, reverse operations, and undoable contexts, see [Undo/Redo System](#2.4.2).

Sources: `src/store/stories/stories.types.ts:199-201`

---

## Persistence Layer

The persistence layer synchronizes the in-memory state tree with persistent storage backends, targeting local-storage for web builds and Electron IPC channels for desktop deployments. Middleware intercepts state updates to trigger asynchronous saves, while loaders and state-repair routines bootstrap application state upon startup.

For detailed documentation on backends, save middleware, and bootstrapping loaders, see [Persistence Layer](#2.4.3).

Sources: `src/store/stories/reducer/repair/repair-state.ts:5-13`

---

# Page: Stories Store: Actions, Reducers, Getters

# Stories Store: Actions, Reducers, Getters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/container/card/__tests__/selectable-card.test.tsx
- src/components/container/card/card.tsx
- src/components/container/card/selectable-card.css
- src/components/container/card/selectable-card.tsx
- src/routes/story-edit/toolbar/story/find-replace-button.tsx
- src/setupTests.ts
- src/store/persistence/electron-ipc/story-formats/load.ts
- src/store/persistence/local-storage/prefs/save.ts
- src/store/persistence/local-storage/story-formats/save.ts
- src/store/stories/__tests__/getters.test.ts
- src/store/stories/action-creators/__tests__/create-untitled-passage.test.ts
- src/store/stories/action-creators/__tests__/delete-orphaned-passages.test.ts
- src/store/stories/action-creators/__tests__/duplicate-story.test.ts
- src/store/stories/action-creators/__tests__/highlight-passages.test.ts
- src/store/stories/action-creators/__tests__/import-stories.test.ts
- src/store/stories/action-creators/__tests__/move-passages.test.ts
- src/store/stories/action-creators/__tests__/select-passage.test.ts
- src/store/stories/action-creators/__tests__/tag-color.test.ts
- src/store/stories/action-creators/__tests__/update-passage.test.ts
- src/store/stories/action-creators/__tests__/update-story.test.ts
- src/store/stories/action-creators/create-newly-linked-passages.ts
- src/store/stories/action-creators/create-story.ts
- src/store/stories/action-creators/create-untitled-passage.ts
- src/store/stories/action-creators/duplicate-story.ts
- src/store/stories/action-creators/highlight-passages.ts
- src/store/stories/action-creators/import-stories.ts
- src/store/stories/action-creators/move-passages.ts
- src/store/stories/action-creators/select-passage.ts
- src/store/stories/action-creators/tag-color.ts
- src/store/stories/action-creators/update-passage.ts
- src/store/stories/action-creators/update-story.ts
- src/store/stories/getters.ts
- src/store/stories/reducer/__tests__/create-passage.test.ts
- src/store/stories/reducer/__tests__/create-passages.test.ts
- src/store/stories/reducer/__tests__/create-story.test.ts
- src/store/stories/reducer/__tests__/update-story.test.ts
- src/store/stories/reducer/create-passage.ts
- src/store/stories/reducer/create-story.ts
- src/store/stories/reducer/repair/repair-passage.ts
- src/store/stories/reducer/repair/repair-story.ts
- src/store/stories/reducer/update-passage.ts
- src/store/stories/reducer/update-story.ts
- src/store/story-formats/reducer.ts
- src/store/story-formats/story-formats-context.tsx
- src/store/undoable-stories/__tests__/undoable-stories-context.test.tsx
- src/util/__tests__/unused-name.test.ts
- src/util/story-format/__tests__/editor-extensions.test.ts
- src/util/unused-name.ts

</details>



## Purpose and Scope
This page details the implementation of the stories state management module located under `src/store/stories/`. It covers action creators responsible for state mutations (such as story creation, duplication, and passage updates with automated link relinking), the underlying reducer mechanics, data integrity repair logic (`repairPassage`), and query getters used across the Twine interface for searching, statistics, and relationship mapping.

---

## Action Creators

Action creators in the stories store encapsulate state modification logic, often implemented as thunks via `react-hook-thunk-reducer` to handle side effects like orphaned passage deletion, newly linked passage creation, and automated link relinking during passage renames.

### Story Creation and Duplication
* `createStory`: Initializes a new story record with unique identifiers (`id`, `ifid`), assigns default story formats based on user preferences, and validates unique naming constraints. Defined in `[src/store/stories/action-creators/create-story.ts:9-39]()`.
* `duplicateStory`: Clones an existing story along with all associated passages, assigning new UUIDs to the cloned story and each passage, recalculating start passage references, and generating an unused unique name via `unusedName()`. Defined in `[src/store/stories/action-creators/duplicate-story.ts:8-40]()`.

### Passage Updates and Link Relinking
The `updatePassage` action creator performs validation checks (ensuring passage ownership and unique naming) and dispatches an update action. When passage text changes, it triggers side effects such as deleting orphaned passages and instantiating newly linked passages. When a passage is renamed, it automatically updates incoming simple, compound, and reverse links across all passages in the story using regular expression substitutions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["RenamePassageAction"] --> B["RelinkIncomingLinks"]
    end
    subgraph "Code Entity Space"
        C["updatePassage(story, passage, props, options) [src/store/stories/action-creators/update-passage.ts:15-115]()"] --> D["dispatch({type: 'updatePassage'}) [src/store/stories/action-creators/update-passage.ts:40-45]()"]
        D --> E["deleteOrphanedPassages(story, passage, props.text, oldText) [src/store/stories/action-creators/update-passage.ts:50]()"]
        D --> F["createNewlyLinkedPassages(updatedStory, passage, props.text, oldText) [src/store/stories/action-creators/update-passage.ts:57-59]()"]
        D --> G["updatePassage(story, relinkedPassage, {text: newText}, options) [src/store/stories/action-creators/update-passage.ts:105-110]()"]
    end
```
Sources: `[src/store/stories/action-creators/update-passage.ts:15-115]()`, `[src/store/stories/action-creators/create-story.ts:9-39]()`, `[src/store/stories/action-creators/duplicate-story.ts:8-40]()`

---

## Reducers and Repair Logic

The stories reducer processes actions to update the global `StoriesState` array. To safeguard against corrupted or malformed data loaded from persistence layers, the store incorporates repair logic modules.

### Passage Repair Logic
The `repairPassage` function validates passage structures against `passageDefaults`, repairing missing or malformed fields:
* Ensures a valid UUID `id` exists, generating one if missing or empty (`[src/store/stories/reducer/repair/repair-passage.ts:28-33]()`).
* Enforces correct property types based on `passageDefaults()` (`[src/store/stories/reducer/repair/repair-passage.ts:37-48]()`).
* Restricts coordinate properties (`left`, `top`) to non-negative values (`[src/store/stories/reducer/repair/repair-passage.ts:52-62]()`).
* Enforces minimum dimension constraints (`height`, `width` $\ge 5$) (`[src/store/stories/reducer/repair/repair-passage.ts:66-76]()`).
* Validates parent story linkage (`story === parentStory.id`) and resolves ID conflicts within the parent story (`[src/store/stories/reducer/repair/repair-passage.ts:80-105]()`).

Sources: `[src/store/stories/reducer/repair/repair-passage.ts:22-112]()`, `[src/store/stories/reducer/create-story.ts:5-44]()`

---

## Getters and Selectors

The getters module (`src/store/stories/getters.ts`) provides pure query functions to retrieve and analyze stories and passages without mutating state.

### Key Query Functions
* `storyWithId(stories, storyId)`: Retrieves a specific story by ID or throws an error (`[src/store/stories/getters.ts:199-207]()`).
* `passageWithId(stories, storyId, passageId)`: Retrieves a specific passage within a story by ID (`[src/store/stories/getters.ts:7-22]()`).
* `passageConnections(passages, connectionParser)`: Parses passage text to build a connection graph categorized into `fixed` and `draggable` sets, tracking standard connections, self-links, and broken links (`[src/store/stories/getters.ts:46-93]()`).
* `passagesMatchingSearch(passages, search, flags)`: Performs precise or regular-expression matching against passage text and names (`[src/store/stories/getters.ts:122-151]()`).
* `passagesMatchingFuzzySearch(passages, search, count)`: Utilizes `fuse.js` to execute fuzzy searches across passage names and content (`[src/store/stories/getters.ts:98-116]()`).
* `storyStats(story)`: Computes aggregate statistics for a story, including total characters, words, passage count, links, and broken links (`[src/store/stories/getters.ts:162-188]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["FindPassageById"] --> B["AnalyzePassageConnections"]
        B --> C["ExecuteFuzzyOrRegexSearch"]
    end
    subgraph "Code Entity Space"
        D["storyWithId(stories, storyId) [src/store/stories/getters.ts:199-207]()"] --> E["passageWithId(stories, storyId, passageId) [src/store/stories/getters.ts:7-22]()"]
        E --> F["passageConnections(passages, connectionParser) [src/store/stories/getters.ts:46-93]()"]
        F --> G["passagesMatchingSearch(passages, search, flags) [src/store/stories/getters.ts:122-151]()"]
        F --> H["passagesMatchingFuzzySearch(passages, search, count) [src/store/stories/getters.ts:98-116]()"]
    end
```
Sources: `[src/store/stories/getters.ts:1-217]()`

---

# Page: Undo/Redo System

# Undo/Redo System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/image/icon/zoom-out.tsx
- src/store/stories/action-creators/__tests__/delete-orphaned-passages.test.ts
- src/store/stories/action-creators/__tests__/update-passage.test.ts
- src/store/stories/action-creators/update-passage.ts
- src/store/stories/defaults.ts
- src/store/stories/reducer/__tests__/create-passage.test.ts
- src/store/stories/reducer/__tests__/create-passages.test.ts
- src/store/undoable-stories/__tests__/reducer.test.ts
- src/store/undoable-stories/__tests__/reverse-action.test.ts
- src/store/undoable-stories/__tests__/undoable-stories-context.test.tsx
- src/store/undoable-stories/reducer.ts
- src/store/undoable-stories/reverse-action.ts
- src/store/undoable-stories/reverse-thunk.ts
- src/util/story-format/__tests__/editor-extensions.test.ts

</details>



## Purpose and Scope
This page details the implementation of the Undo/Redo System in Twine. It covers the `UndoableStoriesContextProvider`, the undoable stories state reducer, and the mechanics of reversing both discrete stories actions via `reverseAction` (`[src/store/undoable-stories/reverse-action.ts:16-164]()`) and complex thunk operations via `reverseThunk` (`[src/store/undoable-stories/reverse-thunk.ts]()`).

---

## Undoable Stories Context and State Management

The undo/redo system sits on top of the base stories store using a React context provider (`UndoableStoriesContextProvider`) and a dedicated reducer (`[src/store/undoable-stories/reducer.ts:15-52]()`). While the base stories reducer executes changes to stories and passages, the undoable stories reducer tracks history entries, maintaining an array of `StoryChange` items and a `currentChange` pointer.

Each recorded change consists of:
- A human-readable `description`
- A `redo` action or thunk
- An `undo` action or thunk calculated at dispatch time

### Reducer Actions
The undoable stories reducer responds to two primary action types:
1. `'addChange'`: Appends a new `StoryChange` to the history stack, slicing off any invalidated future changes if the user previously undid actions (`[src/store/undoable-stories/reducer.ts:20-41]()`).
2. `'updateCurrent'`: Shifts the `currentChange` index forward or backward during undo/redo operations, bounded by `-1` and `state.changes.length - 1` (`[src/store/undoable-stories/reducer.ts:43-50]()`).

```mermaid
graph TD
    subcode ["Code Entity Space"]
        UI["Component / Caller"] -->|dispatch(action, description)| USC["UndoableStoriesContextProvider"]
        USC -->|addChange action| RED["reducer.ts: reducer()"]
        RED -->|Computes undo| RA["reverseAction.ts: reverseAction()"]
        RED -->|Computes undo for thunk| RT["reverse-thunk.ts: reverseThunk()"]
    end

    sub-nlp ["Natural Language Space"]
        UserEdits -->|Passage Modified| DispatchWithDescription
        DispatchWithDescription -->|Appends History| UndoStack
    end

    classDef default fill:none,stroke:black,stroke-width:1px;
```

Sources: `[src/store/undoable-stories/reducer.ts:15-52]()`, `[src/store/undoable-stories/__tests__/undoable-stories-context.test.tsx:39-188]()`

---

## Reverse-Action Mechanics

When a state-mutating action is dispatched with a description, `reverseAction` inspects the action type and constructs its precise counterpart (`[src/store/undoable-stories/reverse-action.ts:16-164]()`).

### Action Inversion Table

| Original Action Type | Inversion Strategy | Code Reference |
| :--- | :--- | :--- |
| `'createPassage'` | Returns a `'deletePassage'` action (or a thunk if relying on name lookup) | `[src/store/undoable-stories/reverse-action.ts:21-55]()` |
| `'createPassages'` | Returns a batch `'deletePassages'` action | `[src/store/undoable-stories/reverse-action.ts:59-86]()` |
| `'deletePassage'` | Returns a `'createPassage'` action containing the deleted passage object | `[src/store/undoable-stories/reverse-action.ts:88-93]()` |
| `'deletePassages'` | Returns a `'createPassages'` action containing all deleted passage objects | `[src/store/undoable-stories/reverse-action.ts:95-102]()` |
| `'updatePassage'` | Returns an `'updatePassage'` action reverting only modified properties back to pre-action values | `[src/store/undoable-stories/reverse-action.ts:104-120]()` |
| `'updatePassages'` | Returns an `'updatePassages'` batch action restoring previous property values per passage | `[src/store/undoable-stories/reverse-action.ts:122-143]()` |
| `'updateStory'` | Returns an `'updateStory'` action reverting modified story attributes | `[src/store/undoable-stories/reverse-action.ts:145-160]()` |

```mermaid
graph TD
    ActionIn["Action Received: StoriesAction"] --> Switch{action.type}
    Switch -->|createPassage| RevCreate["Return deletePassage or Thunk"]
    Switch -->|deletePassage| RevDelete["Return createPassage with passage object"]
    Switch -->|updatePassage| RevUpdate["Extract prior values via passageWithId() -> return updatePassage"]
    Switch -->|updateStory| RevStory["Extract prior values via storyWithId() -> return updateStory"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```

Sources: `[src/store/undoable-stories/reverse-action.ts:16-164]()`, `[src/store/undoable-stories/__tests__/reverse-action.test.ts:1-191]()`

---

## Reverse-Thunk Mechanics

While discrete actions are reversed declaratively by `reverseAction`, complex operations implemented as thunks (such as updates that cascade into orphaned passage deletions or automatic link generation) are processed by `reverseThunk` (`[src/store/undoable-stories/reverse-thunk.ts]()`). `reverseThunk` simulates or inspects the side-effects encapsulated within the thunk execution to compose an equivalent inverse thunk, ensuring compound story edits can be rolled back atomically.

Sources: `[src/store/undoable-stories/reducer.ts:24-27]()`, `[src/store/undoable-stories/reverse-thunk.ts]()`

---

# Page: Persistence Layer

# Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/storage-quota/__tests__/storage-quota.test.tsx
- src/components/storage-quota/storage-quota.css
- src/components/storage-quota/storage-quota.tsx
- src/routes/story-list/toolbar/story-list-toolbar.tsx
- src/store/__tests__/state-loader.test.tsx
- src/store/persistence/electron-ipc/__tests__/save-json.test.ts
- src/store/persistence/electron-ipc/prefs/__tests__/load.test.ts
- src/store/persistence/electron-ipc/prefs/load.ts
- src/store/persistence/electron-ipc/prefs/save-middleware.ts
- src/store/persistence/electron-ipc/stories/__tests__/load.test.ts
- src/store/persistence/electron-ipc/stories/__tests__/save-middleware.test.ts
- src/store/persistence/electron-ipc/stories/load.ts
- src/store/persistence/electron-ipc/stories/save-middleware.ts
- src/store/persistence/electron-ipc/story-formats/__tests__/load.test.ts
- src/store/persistence/electron-ipc/story-formats/save-middleware.ts
- src/store/persistence/local-storage/prefs/__tests__/save-middleware.test.ts
- src/store/persistence/local-storage/prefs/save-middleware.ts
- src/store/persistence/local-storage/stories/save-middleware.ts
- src/store/persistence/local-storage/story-formats/save-middleware.ts
- src/store/prefs/__tests__/reducer.test.ts
- src/store/prefs/reducer.ts
- src/store/state-loader.tsx
- src/store/story-formats/__tests__/getters.test.ts
- src/store/story-formats/getters.ts

</details>



## Purpose and Scope

The persistence layer abstracts storage mechanisms across Twine's deployment targets, supporting both browser-based `localStorage` and desktop-based Electron IPC backends. It handles loading, saving, and repairing state for user preferences, story formats, and stories, while coordinating application bootstrapping during startup.

Sources: `[src/store/persistence/local-storage/stories/save-middleware.ts:24-198]()`, `[src/store/persistence/electron-ipc/stories/save-middleware.ts:27-119]`, `[src/store/state-loader.tsx:9-94]()`

---

## State Loader Bootstrapping

Application startup is managed by the `StateLoader` component [src/store/state-loader.tsx:9-94](). It acts as an asynchronous gatekeeper, loading persistent state from the active storage backend and dispatching initialization and sequential repair actions before rendering child components.

The bootstrapping sequence follows a strict dependency order:
1. **Load Phase**: Asynchronously fetches raw state for story formats, user preferences, and stories using persistence hooks [src/store/state-loader.tsx:28-40]().
2. **Init Phase**: Dispatches `init` actions to the respective context reducers with the loaded payloads [src/store/state-loader.tsx:35-37]().
3. **Repair Phase**: Dispatches `repair` actions sequentially (`storyFormats` -> `prefs` -> `stories`) so downstream stores can validate and correct references against upstream dependencies [src/store/state-loader.tsx:55-87](). Specifically, preferences require loaded format metadata to validate default story/proofing format preferences [src/store/prefs/reducer.ts:51-106]().

```mermaid
sequenceDiagram
    participant StateLoader as "StateLoader"
    participant Persistence as "usePersistence"
    participant FormatsCtx as "storyFormatsContext"
    participant PrefsCtx as "prefsContext"
    participant StoriesCtx as "storiesContext"

    StateLoader->>Persistence: "storyFormats.load(), prefs.load(), stories.load()"
    Persistence-->>StateLoader: "Raw State Payloads"
    StateLoader->>FormatsCtx: "dispatch({type: 'init', state: formatsState})"
    StateLoader->>PrefsCtx: "dispatch({type: 'init', state: prefsState})"
    StateLoader->>StoriesCtx: "dispatch({type: 'init', state: storiesState})"
    StateLoader->>FormatsCtx: "dispatch({type: 'repair'})"
    StateLoader->>PrefsCtx: "dispatch({type: 'repair', allFormats})"
    StateLoader->>StoriesCtx: "useStoriesRepair()"
```

Sources: `[src/store/state-loader.tsx:9-94]`, `[src/store/__tests__/state-loader.test.tsx:56-75]`, `[src/store/prefs/reducer.ts:13-109]()`

---

## Persistence Backends

Twine isolates storage implementation details behind uniform interfaces, switching adapters based on whether the application runs in a web browser or the Electron desktop environment.

### Web Application (`localStorage`)
In web builds, data is stored directly in browser storage keys via low-level serialization utilities. Storage quotas can be monitored via the browser's native `navigator.storage.estimate()` API [src/components/storage-quota/storage-quota.tsx:30-34](). The `<StorageQuota>` component displays available free space percentage if available [src/components/storage-quota/storage-quota.tsx:45-56]().

### Desktop Application (`Electron IPC`)
In the Electron environment, `localStorage` is bypassed in favor of direct file-system persistence managed by the main process. Renderer code communicates with the main process through an IPC bridge exposed on the global `window.twineElectron` object [src/store/persistence/electron-ipc/stories/save-middleware.ts:32-36]().

Sources: `[src/components/storage-quota/storage-quota.tsx:10-57]`, `[src/store/persistence/electron-ipc/stories/save-middleware.ts:27-119]`

---

## Save Middleware Architecture

State mutations in Twine are funneled through React reducers. To ensure persistence happens automatically without cluttering components, save middleware intercepts actions immediately *after* the reducer executes.

```mermaid
graph TD
    Action["StoriesAction"] --> Reducer["storiesReducer"]
    Reducer --> SM["saveMiddleware"]
    SM --> Check{"isElectronRenderer()?"}
    Check -- "False" --> Local["LocalStorageMiddleware src/store/persistence/local-storage/stories/save-middleware.ts"]
    Check -- "True" --> Electron["ElectronIPCMiddleware src/store/persistence/electron-ipc/stories/save-middleware.ts"]
    Local --> Trans["doUpdateTransaction()"]
    Electron --> IPC["window.twineElectron.saveStory()"]
```

### Local Storage Save Middleware
The local storage middleware (`[src/store/persistence/local-storage/stories/save-middleware.ts:24-198]()`) processes story actions and batches storage operations inside transactional scopes using `doUpdateTransaction` [src/store/persistence/local-storage/stories/save-middleware.ts:41-44](). It handles entity-specific persistence rules:
- **`createStory` / `createPassage`**: Saves the parent story and associated passages to storage [src/store/persistence/local-storage/stories/save-middleware.ts:33-82]().
- **`deleteStory`**: Uses cached `lastState` references to locate passages belonging to the deleted story and purges them before removing the story record [src/store/persistence/local-storage/stories/save-middleware.ts:113-129]().
- **`updatePassage` / `updateStory`**: Checks persistable change flags (`isPersistablePassageChange`, `isPersistableStoryChange`) to avoid unnecessary disk I/O on UI-only state mutations [src/store/persistence/local-storage/stories/save-middleware.ts:131-187]().

### Electron IPC Save Middleware
The Electron save middleware (`[src/store/persistence/electron-ipc/stories/save-middleware.ts:27-119]()`) adapts actions to file-system operations. Because desktop stories are stored as individual files on disk:
- Story renames trigger special file-system handling via `twineElectron.renameStory` paired with a one-time listener `twineElectron.onceStoryRenamed` before persisting subsequent updates [src/store/persistence/electron-ipc/stories/save-middleware.ts:62-83]().
- Deletions invoke `twineElectron.deleteStory` using cached state references [src/store/persistence/electron-ipc/stories/save-middleware.ts:54-60]().

Sources: `[src/store/persistence/local-storage/stories/save-middleware.ts:24-198]`, `[src/store/persistence/electron-ipc/stories/save-middleware.ts:27-119]`, `[src/store/persistence/persistable-changes.ts]()`

---

# Page: Story System

# Story System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- public/story-formats/snowman-2.1.4/LICENSE
- public/story-formats/snowman-2.1.4/format.js
- public/story-formats/snowman-2.1.4/icon.svg
- src/store/stories/reducer/index.ts
- src/store/stories/reducer/repair/__tests__/repair-passage.test.ts
- src/store/stories/reducer/repair/__tests__/repair-state.test.ts
- src/store/stories/reducer/repair/__tests__/repair-story.test.ts
- src/store/stories/reducer/repair/index.ts
- src/store/stories/reducer/repair/repair-state.ts
- src/store/stories/stories.types.ts
- src/store/story-formats/__tests__/reducer.test.ts
- src/store/story-formats/defaults.ts

</details>



The Story System is the core component of Twine responsible for managing interactive narratives, data models, persistence, formatting, and export pipelines. It coordinates how stories and passages are structured, edited, and published across both web and desktop environments.

This page provides a high-level overview of the core story architecture. For detailed guides, see the child pages: [Story Management](#3.1), [Passage System](#3.2), [Story Formats](#3.3), [Import and Export](#3.4), and [Play, Test, and Proof Routes](#3.5).

Sources: `src/store/stories/stories.types.ts:1-215`, `src/store/story-formats/defaults.ts:1-53`

## Story Management

Story management encompasses the creation, duplication, renaming, deletion, tagging, and organization of stories within the story library route. Stories are represented as core entities containing metadata, stylesheets, scripts, and an array of child passages. State modifications are processed through centralized reducers and action dispatchers.

For details on how user interactions manipulate stories in the library view, see [Story Management](#3.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        StoryLibrary["Story Library and Management"]
        StoryActions["Story State Dispatchers"]
    end
    
    subgraph "Code Entity Space"
        StoryInterface["Story Interface (src/store/stories/stories.types.ts)"]
        StoriesReducer["reducer() (src/store/stories/reducer/index.ts)"]
        RepairState["repairState() (src/store/stories/reducer/repair/repair-state.ts)"]
    end

    StoryLibrary --> StoryInterface
    StoryActions --> StoriesReducer
    StoriesReducer --> RepairState
```

Sources: `src/store/stories/stories.types.ts:55-118`, `src/store/stories/reducer/index.ts:14-62`, `src/store/stories/reducer/repair/repair-state.ts:5-13`

## Passage System

Passages represent individual nodes or screens within an interactive story. The passage system handles their internal data structure—including coordinates (`left`, `top`), dimensions (`width`, `height`), text content, tags, and selection state. Passages are manipulated in conjunction with story-level grid settings and selection highlights.

For full implementation details on rendering, linking, and selection, see [Passage System](#3.2).

Sources: `src/store/stories/stories.types.ts:8-53`, `src/store/stories/reducer/index.ts:1-62`

## Story Formats

Story formats dictate how published stories compile and execute in the browser. Twine includes several built-in story formats such as Harlowe, Chapbook, Snowman, SugarCube, and Paperthin, configured through default registries and managed via format store reducers.

For details on loading formats, custom format extensions, and versioning, see [Story Formats](#3.3).

```mermaid
graph TD
    subgraph "Natural Language Space"
        FormatDefaults["Built-in Story Formats Registry"]
        FormatHandling["Format Store and Loading"]
    end
    
    subgraph "Code Entity Space"
        BuiltinsFunc["builtins() (src/store/story-formats/defaults.ts)"]
        FormatReducer["reducer() (src/store/story-formats/__tests__/reducer.test.ts)"]
    end

    FormatDefaults --> BuiltinsFunc
    FormatHandling --> FormatReducer
```

Sources: `src/store/story-formats/defaults.ts:1-53`, `src/store/story-formats/__tests__/reducer.test.ts:1-113`

## Import and Export

The import and export systems handle conversion between Twine's internal story data structures and external file formats, including Twee plain text syntax, HTML story archives, and published standalone HTML files.

For information on parsing algorithms, import dialogs, and archive generation, see [Import and Export](#3.4).

Sources: `src/store/stories/stories.types.ts:1-215`

## Play, Test, and Proof Routes

Publishing and testing routes allow authors to launch their stories directly from the editor. These routes manage compilation against specific story formats, injecting author scripts and stylesheets before opening the story in a preview or web/Electron runtime environment.

For details on play, test, and proof workflows, see [Play, Test, and Proof Routes](#3.5).

Sources: `src/store/stories/stories.types.ts:1-215`

---

# Page: Story Management

# Story Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jest.config.js
- src/components/control/icon-button-link.css
- src/components/route-toolbar/route-toolbar.css
- src/components/story/story-card.css
- src/components/story/story-card.tsx
- src/components/story/story-preview.css
- src/components/story/story-preview.tsx
- src/dialogs/context/reducer.ts
- src/routes/story-list/story-cards.tsx
- src/routes/story-list/story-list-route.tsx
- src/routes/story-list/toolbar/story/__tests__/create-story-button.test.tsx
- src/routes/story-list/toolbar/story/create-story-button.tsx
- src/setupTests.ts
- src/store/persistence/electron-ipc/story-formats/load.ts
- src/store/persistence/local-storage/prefs/save.ts
- src/store/persistence/local-storage/story-formats/save.ts
- src/store/stories/action-creators/__tests__/create-story.test.ts
- src/store/stories/action-creators/__tests__/duplicate-story.test.ts
- src/store/stories/action-creators/__tests__/tag-passage.test.ts
- src/store/stories/action-creators/create-story.ts
- src/store/stories/action-creators/duplicate-story.ts
- src/store/stories/action-creators/index.ts
- src/store/stories/action-creators/tag-passage.ts
- src/store/stories/reducer/create-passage.ts
- src/store/stories/reducer/create-story.ts
- src/store/stories/reducer/repair/repair-passage.ts
- src/store/stories/reducer/repair/repair-story.ts
- src/store/story-formats/reducer.ts
- src/store/story-formats/story-formats-context.tsx
- src/util/__tests__/color.test.ts
- src/util/__tests__/publish.test.ts
- src/util/color.ts
- src/util/parse-links.ts
- src/util/publish.ts

</details>



This page explains how stories are created, duplicated, renamed, deleted, tagged, and listed in the story library route (`/`) within Twine. It details the React components, action creators, reducers, and preview rendering mechanisms that power the story management subsystem.

Sources:
- [src/routes/story-list/story-list-route.tsx]()
- [src/store/stories/action-creators/create-story.ts]()
- [src/store/stories/action-creators/duplicate-story.ts]()

---

## 1. Story Library Route and Listing

The story library route serves as the main entry point when users open Twine, displaying all saved stories. It is implemented via `StoryListRoute` and `InnerStoryListRoute` [src/routes/story-list/story-list-route.tsx:24-108]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SLR["Story Library Route"]
        Filtering["Tag Filtering"]
        Sorting["Sorting by Date/Name"]
    end

    subgraph "CodeEntitySpace"
        SLR_Code["StoryListRoute / InnerStoryListRoute<br>src/routes/story-list/story-list-route.tsx"]
        PrefState["usePrefsContext<br>src/store/prefs"]
        StoriesContext["useStoriesContext<br>src/store/stories"]
        LodashOrder["orderBy<br>lodash/orderBy"]
    end

    SLR --> SLR_Code
    Filtering --> PrefState
    Sorting --> LodashOrder
    SLR_Code --> StoriesContext
```
Sources:
- [src/routes/story-list/story-list-route.tsx:24-108]()

`InnerStoryListRoute` performs the following responsibilities:
- **Filtering**: Reads `prefs.storyListTagFilter` from the preference store to filter stories possessing specific tags [src/routes/story-list/story-list-route.tsx:36-43]().
- **Sorting**: Uses Lodash's `orderBy` function to sort stories by `lastUpdate` (descending) or by `name` alphabetically, depending on `prefs.storyListSort` [src/routes/story-list/story-list-route.tsx:44-50]().
- **Deselection Cleanup**: Uses a `React.useEffect` hook to automatically deselect any stories that are no longer visible due to tag filters or search queries [src/routes/story-list/story-list-route.tsx:54-60]().
- **Click-Away Handling**: Wraps the content in a `ClickAwayListener` that dispatches `deselectAllStories()` when clicking outside story cards [src/routes/story-list/story-list-route.tsx:71-74]().

Sources:
- [src/routes/story-list/story-list-route.tsx:24-100]()

---

## 2. Story Cards and Visual Previews

Stories are rendered in the library using `StoryCards`, `StoryCard`, and `StoryPreview` components.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        SC["Story Card"]
        SP["Story Preview SVG"]
    end

    subgraph "CodeEntitySpace"
        SC_Code["StoryCard<br>src/components/story/story-card.tsx"]
        SP_Code["StoryPreview<br>src/components/story/story-preview.tsx"]
        SelectCard["SelectableCard<br>src/components/container/card/selectable-card.tsx"]
    end

    SC --> SC_Code
    SC_Code --> SelectCard
    SC_Code --> SP_Code
    SP --> SP_Code
```
Sources:
- [src/components/story/story-card.tsx:22-78]()
- [src/components/story/story-preview.tsx:10-92]()

### Story Card (`StoryCard`)
`StoryCard` wraps a `SelectableCard` displaying the story's name, last update date formatted via `Intl.DateTimeFormat`, passage count, and associated tags [src/components/story/story-card.tsx:22-78](). Double-clicking a card triggers navigation to the story editor route (`/stories/:id`) [src/routes/story-list/story-cards.tsx:52]().

### Visual Previews (`StoryPreview`)
`StoryPreview` generates a responsive SVG representation of the story map layout without needing to render a full graph [src/components/story/story-preview.tsx:10-92](). 
- It calculates deterministic hue values using `hueString(story.name)` [src/components/story/story-preview.tsx:12]().
- It maps passages to SVG circles using their coordinates (`passage.left`, `passage.top`, `passage.width`, `passage.height`) [src/components/story/story-preview.tsx:25-30]().
- It renders background and foreground glowing circles to create a miniature visual minimap of the story nodes [src/components/story/story-preview.tsx:32-79]().

Sources:
- [src/components/story/story-card.tsx:22-78]()
- [src/components/story/story-preview.tsx:10-92]()
- [src/routes/story-list/story-cards.tsx:21-64]()

---

## 3. Story Operations: Creation, Duplication, Renaming, Deletion, and Tagging

Stories undergo lifecycle manipulations managed by action creators and reducers within `src/store/stories`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Create["Create Story"]
        Duplicate["Duplicate Story"]
        Tagging["Tag Management"]
    end

    subgraph "CodeEntitySpace"
        CreateAction["createStory()<br>src/store/stories/action-creators/create-story.ts"]
        CreateReducer["createStory reducer<br>src/store/stories/reducer/create-story.ts"]
        DupAction["duplicateStory()<br>src/store/stories/action-creators/duplicate-story.ts"]
        TagAction["handleRemoveTag / handleChangeTagColor<br>src/routes/story-list/story-cards.tsx"]
    end

    Create --> CreateAction
    CreateAction --> CreateReducer
    Duplicate --> DupAction
    Tagging --> TagAction
```
Sources:
- [src/store/stories/action-creators/create-story.ts:9-39]()
- [src/store/stories/reducer/create-story.ts:5-44]()
- [src/store/stories/action-creators/duplicate-story.ts:8-40]()
- [src/routes/story-list/story-cards.tsx:27-42]()

### Creation (`createStory`)
The `createStory` thunk action creator validates that the story name is non-empty and does not collide with existing story names (case-insensitive check) [src/store/stories/action-creators/create-story.ts:16-24](). It generates a UUID via `@lukeed/uuid` and dispatches a `'createStory'` action utilizing the user's default story format from preferences [src/store/stories/action-creators/create-story.ts:14,31-35](). 

The `createStory` reducer appends the new story to the state array, applying defaults for `ifid`, `lastUpdate`, `passages`, `tags`, and `tagColors` [src/store/stories/reducer/create-story.ts:23-44]().

### Duplication (`duplicateStory`)
The `duplicateStory` action creator clones an existing story and its passages [src/store/stories/action-creators/duplicate-story.ts:8-40](). It generates new UUIDs for the story and all duplicated passages, assigns a unique unused title via `unusedName`, generates a new IFID, and points the duplicated start passage correctly [src/store/stories/action-creators/duplicate-story.ts:12-38]().

### Tagging and Tag Color Management
Tags are stored directly on individual stories (`story.tags`) and global preferences (`prefs.storyTagColors`) [src/routes/story-list/story-cards.tsx:27-42]().
- **Removing a Tag**: `handleRemoveTag` dispatches an `updateStory` action filtering out the target tag from `story.tags` [src/routes/story-list/story-cards.tsx:36-42]().
- **Changing Tag Color**: `handleChangeTagColor` updates `prefs.storyTagColors` via `setPref` [src/routes/story-list/story-cards.tsx:27-34]().

Sources:
- [src/store/stories/action-creators/create-story.ts:9-39]()
- [src/store/stories/reducer/create-story.ts:5-44]()
- [src/store/stories/action-creators/duplicate-story.ts:8-40]()
- [src/routes/story-list/story-cards.tsx:21-64]()

---

# Page: Passage System

# Passage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/src/editing-stories/navigating.md
- src/components/marquee-selection/__mocks__/marquee-selection.tsx
- src/components/marquee-selection/marquee-selection.css
- src/components/passage/__tests__/passage-card-group.test.tsx
- src/components/passage/__tests__/passage-card.test.tsx
- src/components/passage/passage-card-group.tsx
- src/components/passage/passage-card.css
- src/components/passage/passage-card.tsx
- src/components/passage/passage-connections/passage-connection-group.tsx
- src/components/passage/passage-connections/start-connection.tsx
- src/components/tag/tag-stripe.css
- src/store/stories/action-creators/__tests__/create-untitled-passage.test.ts
- src/store/stories/action-creators/__tests__/delete-orphaned-passages.test.ts
- src/store/stories/action-creators/__tests__/select-passage.test.ts
- src/store/stories/action-creators/__tests__/update-passage.test.ts
- src/store/stories/action-creators/create-newly-linked-passages.ts
- src/store/stories/action-creators/create-untitled-passage.ts
- src/store/stories/action-creators/select-passage.ts
- src/store/stories/action-creators/update-passage.ts
- src/store/stories/reducer/__tests__/create-passage.test.ts
- src/store/stories/reducer/__tests__/create-passages.test.ts
- src/store/undoable-stories/__tests__/undoable-stories-context.test.tsx
- src/util/__tests__/passage-is-empty.test.ts
- src/util/__tests__/unused-name.test.ts
- src/util/story-format/__tests__/editor-extensions.test.ts
- src/util/unused-name.ts

</details>



## Purpose and Scope

The Passage System manages the core content units of interactive stories within Twine. A passage is a discrete unit of narrative containing text, optional tags, dimensions, coordinates on the story map, and links to other passages. This page details the passage data model, rendering components, selection mechanics, editing behaviors, and store action creators responsible for passage lifecycle operations.

Sources: [src/components/passage/passage-card.tsx](), [src/store/stories/action-creators/update-passage.ts]()

## Passage Data Model

Passages are represented in the codebase as objects conforming to the `Passage` interface (`src/store/stories/stories.types.ts`), maintaining spatial positioning, content, and metadata:

| Property | Type | Description |
|----------|------|-------------|
| id | string | Unique identifier for the passage |
| name | string | Display name shown on the passage card |
| text | string | Content of the passage, including story format markup |
| tags | string[] | Array of tags associated with the passage |
| left | number | Horizontal position (in pixels) on the story map |
| top | number | Vertical position (in pixels) on the story map |
| width | number | Width of passage card (default: 100) |
| height | number | Height of passage card (default: 100) |
| selected | boolean | Whether the passage is currently selected |
| highlighted | boolean | Whether the passage is highlighted (e.g., search results) |
| story | string | Parent story ID |

```mermaid
classDiagram
    class Passage {
        +string id
        +string name
        +string text
        +string[] tags
        +number left
        +number top
        +number width
        +number height
        +boolean selected
        +boolean highlighted
        +string story
    }
    
    class Story {
        +string id
        +string name
        +Passage[] passages
        +string startPassage
        +TagColors tagColors
        +number zoom
    }
    
    Story "1" --> "*" Passage : "contains (passages)"
    Story --> "1" Passage : "startPassage"
```
Sources: [src/components/passage/passage-card.tsx](), [src/store/stories/action-creators/update-passage.ts]()

The `passageIsEmpty` utility determines whether a passage lacks text, tags, and custom dimensions.

Sources: [src/util/__tests__/passage-is-empty.test.ts](), [src/components/passage/passage-card.tsx]()

## Visual Representation and Grouping

### Passage Card Component

The `PassageCard` component [src/components/passage/passage-card.tsx]() renders individual passages on the story map. It wraps contents in a `SelectableCard` [src/components/container/card/selectable-card.tsx]() and supports dragging via `DraggableCore` [src/components/passage/passage-card.tsx:107-113]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Passage Card Rendering"]
        B["Selection Handling"]
        C["Tag Display"]
    end
    
    subgraph Code Entity Space
        A --> PC["PassageCard (src/components/passage/passage-card.tsx)"]
        PC --> SC["SelectableCard (src/components/container/card/selectable-card.tsx)"]
        B --> HM["handleMouseDown (src/components/passage/passage-card.tsx:76)"]
        C --> TS["TagStripe / TagBadges (src/components/tag/)"]
    end
```
Sources: [src/components/passage/passage-card.tsx](), [src/components/passage/__tests__/passage-card.test.tsx]()

### Passage Card Group

The `PassageCardGroup` component [src/components/passage/passage-card-group.tsx]() orders passages prior to rendering. Passages are sorted logically by `top` coordinate, then by `left` coordinate to optimize keyboard navigation and tab flows [src/components/passage/passage-card-group.tsx:18-28]().

```mermaid
classDiagram
    class PassageCardGroup {
        +Passage[] passages
        +sortPassages()
        +render()
    }
    
    class PassageCard {
        +Passage passage
        +TagColors tagColors
        +onSelect()
        +onEdit()
    }
    
    PassageCardGroup --> PassageCard : "renders sorted list"
```
Sources: [src/components/passage/passage-card-group.tsx](), [src/components/passage/__tests__/passage-card-group.test.tsx]()

## Passage Operations and Lifecycle

### Creation and Collision Avoidance

New passages are created via `createUntitledPassage` [src/store/stories/action-creators/create-untitled-passage.ts](). This utility determines an initial center point, snaps coordinates to a 25px grid if enabled [src/store/stories/action-creators/create-untitled-passage.ts:36-39](), and checks for overlapping bounding boxes using `rectsIntersect` [src/store/stories/action-creators/create-untitled-passage.ts:41-42](). If an intersection occurs, the position adjusts iteratively right, down, or left until a free space is found [src/store/stories/action-creators/create-untitled-passage.ts:44-77]().

```mermaid
graph TD
    subgraph Natural Language Space
        NC["Untitled Passage Creation"]
        CD["Collision Detection & Grid Snap"]
    end
    
    subgraph Code Entity Space
        NC --> CUP["createUntitledPassage (src/store/stories/action-creators/create-untitled-passage.ts)"]
        CD --> RI["rectsIntersect (src/util/geometry.ts)"]
        CD --> UN["unusedName (src/util/unused-name.ts)"]
        CUP --> PD["createPassage Action (src/store/stories/stories.types.ts)"]
    end
```
Sources: [src/store/stories/action-creators/create-untitled-passage.ts](), [src/store/stories/reducer/__tests__/create-passage.test.ts]()

### Updating and Link Relinking

When a passage is modified via `updatePassage` [src/store/stories/action-creators/update-passage.ts](), if its `name` changes, the system scans all other passages in the story for link references matching simple (`[[OldName]]`), compound (`[[Text|OldName]]`), or reverse (`[[OldName<-Text]]`) syntax, automatically updating them to point to the new name [src/store/stories/action-creators/update-passage.ts:62-113](). Text changes also trigger orphan cleanup [src/store/stories/action-creators/delete-orphaned-passages.ts]() and newly linked passage generation [src/store/stories/action-creators/create-newly-linked-passages.ts]().

Sources: [src/store/stories/action-creators/update-passage.ts](), [src/store/stories/action-creators/__tests__/update-passage.test.ts]()

## Selection System

Passages support direct and rect-based selection through thunk action creators [src/store/stories/action-creators/select-passage.ts]():
- `selectPassage(story, passage, exclusive)`: Selects a target passage, optionally clearing other selections if `exclusive` is true [src/store/stories/action-creators/select-passage.ts:87-115]().
- `deselectPassage(story, passage)`: Deselects an individual passage [src/store/stories/action-creators/select-passage.ts:39-57]().
- `selectPassagesInRect(story, rect, ignoreIds)`: Evaluates intersection with bounding rectangles for marquee selection [src/store/stories/action-creators/select-passage.ts:117-143]().

Sources: [src/store/stories/action-creators/select-passage.ts](), [src/store/stories/action-creators/__tests__/select-passage.test.ts]()

---

# Page: Story Formats

# Story Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- EXTENDING.md
- public/story-formats/chapbook-2.3.1/format.js
- public/story-formats/chapbook-2.3.1/logo.svg
- public/story-formats/snowman-1.5.0/LICENSE
- public/story-formats/snowman-1.5.0/format.js
- public/story-formats/snowman-1.5.0/icon.svg
- public/story-formats/snowman-2.1.4/LICENSE
- public/story-formats/snowman-2.1.4/format.js
- public/story-formats/snowman-2.1.4/icon.svg
- public/story-formats/sugarcube-2.37.3/LICENSE
- public/story-formats/sugarcube-2.37.3/format.js
- public/story-formats/sugarcube-2.37.3/icon.svg
- src/components/control/code-area/codemirror-theme.css
- src/components/tag/tag-button.tsx
- src/dialogs/passage-edit/__tests__/story-format-toolbar.test.tsx
- src/dialogs/passage-edit/story-format-toolbar.css
- src/dialogs/passage-edit/story-format-toolbar.tsx
- src/store/__tests__/format-loader.test.tsx
- src/store/__tests__/theme-setter.test.tsx
- src/store/format-loader.tsx
- src/store/persistence/electron-ipc/stories/__tests__/save-story.test.ts
- src/store/persistence/electron-ipc/stories/save-story.ts
- src/store/persistence/local-storage/prefs/__tests__/save.test.ts
- src/store/persistence/local-storage/stories/__tests__/save-middleware.test.ts
- src/store/prefs/__tests__/use-computed-theme.test.tsx
- src/store/prefs/__tests__/use-donation-check.test.tsx
- src/store/prefs/prefs-context.tsx
- src/store/stories/action-creators/__tests__/rename-story-tag.test.ts
- src/store/stories/stories-context.tsx
- src/store/story-formats/__tests__/action-creators.test.ts
- src/store/story-formats/action-creators.ts
- src/store/story-formats/defaults.ts
- src/store/story-formats/index.ts
- src/store/story-formats/story-formats.types.ts
- src/store/theme-setter.tsx
- src/store/use-publishing.ts
- src/util/__mocks__/fetch-story-format-properties.ts
- src/util/story-format/fetch-properties.ts

</details>



This page describes the story format system in Twine, which governs how interactive stories are rendered, edited, and published. Story formats act as runtime engines combining Twine story data with template code, and they can extend Twine's editor UI with custom CodeMirror syntax highlighting, toolbars, and reference parsers.

Sources: [src/store/story-formats/defaults.ts:1-53](), [EXTENDING.md:1-35]()

---

## Built-in Story Formats and Default Registry

Twine ships with a registry of built-in story formats defined in `src/store/story-formats/defaults.ts`. Each built-in entry specifies a name, bundle URL, and version number.

| Format | Default Version | Description / Specialty |
|--------|----------------|--------------------------|
| Harlowe | `3.3.9` (also includes `1.2.4`, `2.1.0`) | Default Twine 2 format; feature-rich, beginner-friendly macro syntax. |
| Chapbook | `2.3.1` (also includes `1.2.3`) | Modern minimalist format focusing on readable configuration syntax. |
| Snowman | `2.1.4` (also includes `1.5.0`) | Lightweight format utilizing underscore/JavaScript templating and Markdown. |
| SugarCube | `2.37.3` (also includes `1.0.35`) | Highly customizable macro-driven format for complex parser/choicescript-style games. |
| Paperthin | `1.0.0` | Minimal format utilized primarily as the default proofing format. |

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        DefaultRegistry["Built-in Registry"]
        FormatChooser["Format Selection UI"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Defaults[("src/store/story-formats/defaults.ts: builtins()")] --> FormatList["StoryFormat[] Array"]
        PrefsDefaults["src/store/prefs/defaults.ts"] --> DefaultPref["storyFormat & proofingFormat"]
    end

    DefaultRegistry --> Defaults
    FormatChooser --> DefaultPref
```

Sources: [src/store/story-formats/defaults.ts:1-53]()

---

## Format Store and State Types

Story format state is managed via React context and reducer patterns. The state type `StoryFormatsState` is an array of `StoryFormat` objects.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["System State Flow"]
        FormatStore["Story Formats Store"]
        ActionDispatch["Dispatch Actions"]
    end

    subgraph CodeEntitySpace["Code Entities"]
        StateTypes["src/store/story-formats/story-formats.types.ts: StoryFormatsState"] --> FormatDef["StoryFormat Union"]
        FormatDef --> UnloadedState["loadState: 'unloaded'"]
        FormatDef --> LoadingState["loadState: 'loading'"]
        FormatDef --> LoadedState["loadState: 'loaded' + properties"]
        FormatDef --> ErrorState["loadState: 'error' + loadError"]
        ActionCreators["src/store/story-formats/action-creators.ts: createFromProperties / deleteFormat"] --> ActionDispatch
    end

    FormatStore --> StateTypes
    ActionDispatch --> ActionCreators
```

Each format transitions through explicit load states defined in `src/store/story-formats/story-formats.types.ts`:
- `unloaded`: Metadata is registered, but code has not been fetched.
- `loading`: An asynchronous network or file request is in flight (`loadFormatProperties`).
- `loaded`: Code is successfully evaluated, and `properties` (`StoryFormatProperties`) are populated.
- `error`: Loading failed, storing the caught `Error` in `loadError`.

Sources: [src/store/story-formats/story-formats.types.ts:1-113](), [src/store/story-formats/action-creators.ts:1-125]()

---

## Format Loading and Hydration Mechanics

Loading formats involves fetching external JavaScript bundles and executing a JSONP callback (`window.storyFormat(...)`). Furthermore, formats can specify a `hydrate` script string to dynamically generate non-serializable properties (such as JavaScript functions or custom CodeMirror modes).

```mermaid
sequenceDiagram
    participant UI as "FormatLoader / UI"
    participant Thunk as "loadAllFormatProperties / loadFormatThunk"
    participant Fetch as "fetchStoryFormatProperties"
    participant Hydrate as "hydrate Function Evaluator"

    UI->>Thunk: Dispatches load request
    Thunk->>Fetch: Requests format URL (fetchStoryFormatProperties)
    Fetch-->>Thunk: Returns StoryFormatProperties (JSON)
    alt properties.hydrate exists
        Thunk->>Hydrate: new Function(properties.hydrate).call(hydrateResult)
        Hydrate-->>Thunk: Merges dynamic functions into properties
    end
    Thunk-->>UI: Dispatches update with loadState: 'loaded'
```

- **Format Loader Component**: `src/store/format-loader.tsx` monitors the format array, triggers `loadAllFormatProperties` on un-loaded formats, and optionally renders a progress meter via `Meter` [src/store/format-loader.tsx:1-59]().
- **Hydration Safety**: In `src/store/story-formats/action-creators.ts`, `hydrate` scripts are executed in an isolated call context. Static properties defined in JSONP cannot be overwritten by `hydrate` code [src/store/story-formats/action-creators.ts:39-89]().

Sources: [src/store/format-loader.tsx:1-59](), [src/store/story-formats/action-creators.ts:39-89]()

---

## Format Editor Extensions and Toolbars

Story formats can extend Twine's editing environment via `editorExtensions` in their properties. These extensions are version-scoped using semantic versioning (`semver`) against the running version of Twine.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Editor Extension Capabilities"]
        SyntaxHighlighting["CodeMirror Syntax Mode"]
        CustomCommands["Custom CodeMirror Commands"]
        FormatToolbar["Passage Editor Toolbar"]
        ReferenceParser["Passage Connection Parser"]
    end

    subgraph CodeEntitySpace["Code Entity Integration"]
        FormatProps["StoryFormatProperties: editorExtensions"] --> TwineSpec["twine[semverSpec]"]
        TwineSpec --> ModeDef["codeMirror.mode"]
        TwineSpec --> CmdDef["codeMirror.commands"]
        TwineSpec --> ToolbarDef["codeMirror.toolbar -> StoryFormatToolbar"]
        TwineSpec --> RefDef["references.parsePassageText"]
        ToolbarComp["src/dialogs/passage-edit/story-format-toolbar.tsx"] --> FormatToolbar
        ToolbarHook["src/store/use-format-codemirror-toolbar.ts"] --> ToolbarDef
    end

    SyntaxHighlighting --> ModeDef
    CustomCommands --> CmdDef
    FormatToolbar --> ToolbarComp
    ReferenceParser --> RefDef
```

- **StoryFormatToolbar**: Rendered inside the passage editor dialog via `src/dialogs/passage-edit/story-format-toolbar.tsx`. It calls `useFormatCodeMirrorToolbar` to fetch toolbar factories provided by the format [src/dialogs/passage-edit/story-format-toolbar.tsx:19-60]().
- **Toolbar Factory Environment**: Toolbar buttons receive editor instances and an environment object specifying `appTheme`, `foregroundColor`, and `locale` [src/store/story-formats/story-formats.types.ts:49-58]().

Sources: [src/dialogs/passage-edit/story-format-toolbar.tsx:1-136](), [src/store/story-formats/story-formats.types.ts:67-92](), [EXTENDING.md:1-172]()

---

# Page: Import and Export

# Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/src/publishing/publishing.md
- docs/en/src/story-library/creating.md
- docs/en/src/story-library/exporting.md
- src/components/image/icon/file-twee.tsx
- src/components/image/icon/index.ts
- src/dialogs/story-import/__mocks__/file-chooser.tsx
- src/dialogs/story-import/__mocks__/story-chooser.tsx
- src/dialogs/story-import/__tests__/file-chooser.test.tsx
- src/dialogs/story-import/__tests__/story-chooser.test.tsx
- src/dialogs/story-import/__tests__/story-import.test.tsx
- src/dialogs/story-import/file-chooser.tsx
- src/dialogs/story-import/story-chooser.css
- src/dialogs/story-import/story-chooser.tsx
- src/dialogs/story-import/story-import.css
- src/dialogs/story-import/story-import.tsx
- src/electron/shared/__tests__/story-filename.test.ts
- src/electron/shared/story-filename.ts
- src/route-actions/__tests__/build-actions.test.tsx
- src/route-actions/build-actions.tsx
- src/routes/story-list/toolbar/library/__tests__/archive-button.test.tsx
- src/routes/story-list/toolbar/library/archive-button.tsx
- src/store/__tests__/use-format-codemirror-mode.test.ts
- src/store/__tests__/use-format-codemirror-toolbar.test.ts
- src/store/__tests__/use-format-reference-parser.test.ts
- src/store/__tests__/use-publishing.test.ts
- src/store/__tests__/use-stories-repair.test.tsx
- src/store/persistence/electron-ipc/prefs/__tests__/save-middleware.test.ts
- src/store/use-stories-repair.tsx
- src/util/__tests__/import.test.ts
- src/util/__tests__/twee.test.ts
- src/util/import.ts
- src/util/twee.ts

</details>



This document explains the import and export mechanics in Twine, detailing how stories are loaded from external files (HTML and Twee archives), parsed into internal state models, resolved during import conflicts via dialogs, and exported or published back to files.

## Supported Formats and Model Interaction

Twine supports two primary interchange formats:
1. **HTML** (`.html`): Self-contained published story documents containing embedded `<tw-storydata>` elements.
2. **Twee** (`.twee`, `.tw`): Text-based format representing stories as passages headed by `::` markers.

The following diagram bridges natural language descriptions of these formats to the exact code functions and entities handling them in the repository:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HTMLImportFile["Published HTML Story or Archive"]
        TweeTextFile["Twee Text Source File"]
        ExportedFile["Published HTML File"]
        ExportedTwee["Twee Text Export"]
    end

    subgraph "CodeEntitySpace"
        ImportFn["importStories() in src/util/import.ts"]
        TweeImportFn["storyFromTweed() in src/util/twee.ts"]
        DomObj["domToObject() in src/util/import.ts"]
        StoryModel["Story Object in src/store/stories.ts"]
        TweeExportFn["storyToTwee() in src/util/twee.ts"]
        PublishAction["publishStory() via usePublishing"]
    end

    HTMLImportFile -->|"Parsed via DOMParser"| ImportFn
    TweeTextFile -->|"Parsed via split(::)"| TweeImportFn
    ImportFn --> DomObj
    DomObj --> StoryModel
    TweeImportFn --> StoryModel
    StoryModel -->|"Converted"| TweeExportFn
    StoryModel -->|"Built"| PublishAction
    TweeExportFn --> ExportedTwee
    PublishAction --> ExportedFile
```

Sources: [src/util/import.ts:1-159](), [src/util/twee.ts:1-338]()

## Import System Implementation

### HTML Import (`importStories`)

The HTML import pipeline parses DOM elements to populate store-compliant `Story` and `Passage` structures `[src/util/import.ts:1-130]`. The core function `importStories()` accepts an HTML string and returns an array of `Story` objects `[src/util/import.ts:130-159]`:

```mermaid
flowchart TD
    Start["importStories(html)"] --> ParseDOM["DOMParser.parseFromString(html, 'text/html')"]
    ParseDOM --> QueryStories["query(nodes, selectors.storyData)"]
    QueryStories --> DomObject["domToObject(storyEl)"]
    DomObject --> ApplyDefaults["defaults(importedStory, storyDefaults())"]
    ApplyDefaults --> ApplyPassages["Map Passages with passageDefaults()"]
    ApplyPassages --> ReturnStories["Return Story[]"]
```

Sources: [src/util/import.ts:130-159]()

The DOM parser relies on specific HTML selectors (`[src/util/import.ts:22-30]()`):
- `tw-storydata`: Main container for story metadata, script, stylesheet, zoom, and tag colors.
- `tw-passagedata`: Individual passage data (`pid`, `name`, `tags`, `position`, `size`, and text content).
- `[role=script]`: Custom user JavaScript `[src/util/import.ts:25]()`.
- `[role=stylesheet]`: Custom user CSS stylesheet `[src/util/import.ts:26]()`.
- `tw-tag`: Tag definitions and color associations `[src/util/import.ts:28]()`.

### Twee Import (`storyFromTwee`)

Twee source files are parsed by `storyFromTwee()` `[src/util/twee.ts:137-233]`. It splits source content by passage headers (`::`), converts each block into a passage object using `passageFromTwee()`, and extracts special markers:

```mermaid
flowchart TD
    Start["storyFromTwee(source)"] --> SplitMarkers["source.split(/^::/m)"]
    SplitMarkers --> MapPassages["Passage conversion via passageFromTwee()"]
    MapPassages --> FilterSpecial["Extract script and stylesheet tags"]
    FilterSpecial --> TitlePassage["Check for StoryTitle passage -> set story.name"]
    TitlePassage --> DataPassage["Check for StoryData passage -> parse JSON metadata"]
    DataPassage --> ReturnStory["Return compiled Story object"]
```

Sources: [src/util/twee.ts:137-233]()

Special Twee passages recognized during import include:
- `StoryTitle`: Sets the story name `[src/util/twee.ts:183-193]()`.
- `StoryData`: Supplies JSON metadata such as IFID, format version, and starting passage `[src/util/twee.ts:194-233]()`.
- Passages tagged with `[script]` or `[stylesheet]` merge their text into `story.script` and `story.stylesheet` respectively `[src/util/twee.ts:157-176]()`.

### Import Dialogs and Conflict Resolution

When a user imports files via the library view, Twine presents import dialogs to handle file selection and name collisions:
- `FileChooser`: Renders file inputs accepting `.html`, `.twee`, and `.tw` files `[src/dialogs/story-import/file-chooser.tsx:1-29]()`.
- `StoryChooser`: Compares imported stories against existing library stories (`existingStories`). If a filename or story title conflict is detected (`willReplaceExisting`), it prompts the user with warnings (`willReplaceExisting`) and allows selecting specific stories to import (`[src/dialogs/story-import/story-chooser.tsx:16-77]()`).
- `StoryImportDialog`: Orchestrates the file-selection, parsing, conflict-detection, and state-dispatch flow (`[src/dialogs/story-import/__tests__/story-import.test.tsx:13-135]()`).

```mermaid
graph TD
    subgraph "Dialog Component Space"
        ImportDialog["StoryImportDialog"]
        FileChooserComp["FileChooser"]
        StoryChooserComp["StoryChooser"]
    end

    subgraph "Conflict Resolution Flow"
        SelectFile["User selects file"]
        Parse["importStories() / storyFromTwee()"]
        CheckConflict["willReplaceExisting() check"]
        NoConflict["Import immediately if no conflicts"]
        Conflict["Display StoryChooser with checkboxes & warnings"]
    end

    ImportDialog --> FileChooserComp
    FileChooserComp --> SelectFile
    SelectFile --> Parse
    Parse --> CheckConflict
    CheckConflict -->|"No matches"| NoConflict
    CheckConflict -->|"Matches found"| Conflict
    Conflict --> StoryChooserComp
    StoryChooserComp -->|"User confirms selection"| ImportDialog
```

Sources: [src/dialogs/story-import/story-import.tsx](), [src/dialogs/story-import/story-chooser.tsx:16-77](), [src/dialogs/story-import/file-chooser.tsx:1-29]()

## Export and Publishing System

### Twee Export (`storyToTwee`)

Stories can be exported to Twee format directly from the build route actions `[src/route-actions/__tests__/build-actions.test.tsx:121-125]()`. The export utility constructs header lines, serializes metadata, and formats passages:

```mermaid
flowchart TD
    Start["storyToTwee(story)"] --> TitlePassage["Generate StoryTitle passage"]
    TitlePassage --> DataPassage["Generate StoryData JSON passage"]
    DataPassage --> SortPassages["Sort passages by name"]
    SortPassages --> PassageLoop["passageToTwee(passage) for each"]
    PassageLoop --> ScriptStyle["Append script / stylesheet blocks"]
    ScriptStyle --> ReturnTwee["Return complete Twee string"]
```

Sources: [src/util/twee.ts:277-322]()

Individual passages are formatted using `passageToTwee()`, which escapes special bracket characters in names and tags and serializes position/size metadata into JSON `[src/util/twee.ts:27-44]()`.

### Publishing to File (`publishStory`)

Publishing generates a self-contained HTML file embedding the story format template along with story data structures `[docs/en/src/publishing/publishing.md:1-23]()`. Initiated via `BuildActions` (`[src/route-actions/build-actions.tsx]()`), `publishStory` handles story formatting, template injection, and file dialog prompts across web and Electron environments `[src/route-actions/__tests__/build-actions.test.tsx:107-117]()`.

## Escaping and Special Characters

Both import and export subsystems utilize escaping helpers to prevent parsing disruptions:
- `escapeForTweeHeader()` / `unescapeForTweeHeader()`: Escapes brackets, curly braces, and backslashes in passage names and tags `[src/util/twee.ts:12-14]()`.
- `escapeForTweeText()` / `unescapeForTweeText()`: Escapes leading `::` sequences in passage body text `[src/util/twee.ts:20-22]()`.

Sources: [src/util/tweed.ts:12-22](), [src/util/twee.ts:328-338]()

---

# Page: Play, Test, and Proof Routes

# Play, Test, and Proof Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/electron/main-process/__tests__/ipc.test.ts
- src/electron/main-process/__tests__/scratch-file.test.ts
- src/electron/main-process/ipc.ts
- src/electron/main-process/preload.ts
- src/electron/main-process/scratch-file.ts
- src/electron/shared/electron-shared.types.ts
- src/routes/story-play/__tests__/story-play-route.test.tsx
- src/routes/story-play/story-play-route.tsx
- src/routes/story-proof/__tests__/story-proof-route.test.tsx
- src/routes/story-proof/story-proof-route.tsx
- src/routes/story-test/story-test-route.tsx
- src/store/__tests__/use-format-codemirror-mode.test.ts
- src/store/__tests__/use-format-codemirror-toolbar.test.ts
- src/store/__tests__/use-format-reference-parser.test.ts
- src/store/__tests__/use-publishing.test.ts
- src/store/__tests__/use-story-launch.test.ts
- src/store/persistence/electron-ipc/prefs/__tests__/save-middleware.test.ts
- src/store/use-story-launch.ts

</details>



Twine provides three distinct modes for previewing and verifying stories prior to final export: **Play** (standard gameplay preview), **Test** (debug mode featuring runtime diagnostics and optional starting passages), and **Proof** (structural text review). This page documents the architectural components, route handlers, hooks, and Electron integration layers that power story launching across both web and desktop environments.

---

## 1. Story Launch Architecture (`useStoryLaunch`)

The central hook governing how stories are launched across web browsers and Electron desktop environments is `useStoryLaunch()` defined in `src/store/use-story-launch.ts`. Depending on the runtime context detected by `isElectronRenderer()`, this hook returns either browser-specific window opening logic or Electron scratch file IPC calls.

```
+-----------------------------------------------------------------+
|                       Natural Language Space                    |
|                "Launch Story (Play / Test / Proof)"             |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                     Code Entity Space                           |
|                  useStoryLaunch()                               |
|               [src/store/use-story-launch.ts]()                 |
+-----------------------------------------------------------------+
           |                                         |
     [Browser Context]                        [Electron Context]
           |                                         |
           v                                         v
+-----------------------+                 +-----------------------+
| window.open()         |                 | twineElectron.        |
|                       |                 | openHtmlWithScratch   |
| [src/store/           |                 | File()                |
|  use-story-launch.ts] |                 | [src/electron/        |
+-----------------------+                 |  main-process/        |
                                          |  preload.ts]          |
                                          +-----------------------+
```

### Hook Implementation Details

The `useStoryLaunch` hook exposes three primary actions:

1. **`playStory(storyId)`**: 
   - In browser contexts, opens a new tab via `window.open` at `#/stories/${storyId}/play` [src/store/use-story-launch.ts:28-33, 53-55]().
   - In Electron contexts, publishes the story and delegates to `twineElectron.openHtmlWithScratchFile` with a filename of `play-${storyId}.html` [src/store/use-story-launch.ts:28-33]().
2. **`proofStory(storyId)`**: 
   - In browser contexts, opens a new tab at `#/stories/${storyId}/proof` [src/store/use-story-launch.ts:34-39, 56-58]().
   - In Electron contexts, generates a proofing document via `proofStory()` and writes it to a scratch file named `proof-${storyId}.html` [src/store/use-story-launch.ts:34-39]().
3. **`testStory(storyId, startPassageId)`**: 
   - In browser contexts, opens a hash route with debug options, optionally appending `/${startPassageId}` [src/store/use-story-launch.ts:40-48, 59-66]().
   - In Electron contexts, publishes the story with `formatOptions: 'debug'` and `startId: startPassageId`, writing to `test-${storyId}.html` [src/store/use-story-launch.ts:40-48]().

| Environment | Action | Target / Function Called | Citation |
| :--- | :--- | :--- | :--- |
| **Browser** | `playStory` | `window.open('#/stories/${storyId}/play', '_blank')` | [src/store/use-story-launch.ts:53-55]() |
| **Browser** | `proofStory` | `window.open('#/stories/${storyId}/proof', '_blank')` | [src/store/use-story-launch.ts:56-58]() |
| **Browser** | `testStory` | `window.open('#/stories/${storyId}/test[/:startPassageId]', '_blank')` | [src/store/use-story-launch.ts:59-66]() |
| **Electron** | `playStory` | `twineElectron.openHtmlWithScratchFile(html, 'play-${id}.html')` | [src/store/use-story-launch.ts:28-33]() |
| **Electron** | `proofStory` | `twineElectron.openHtmlWithScratchFile(html, 'proof-${id}.html')` | [src/store/use-story-launch.ts:34-39]() |
| **Electron** | `testStory` | `twineElectron.openHtmlWithScratchFile(html, 'test-${id}.html')` | [src/store/use-story-launch.ts:40-48]() |

Sources: `src/store/use-story-launch.ts`, `src/util/is-electron.ts`

---

## 2. Play, Test, and Proof Route Components

When running in web browser mode, story execution relies on dedicated React route components. Each route extracts the `storyId` (and optional `passageId` for tests) from URL parameters, compiles the story payload via the publishing store, and completely replaces the host DOM with the rendered HTML output.

```
+-----------------------------------------------------------------+
|                       Natural Language Space                    |
|             "Render Story in Browser Hash Route"                |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                     Code Entity Space                           |
|             StoryTestRoute / StoryPlayRoute                     |
|         [src/routes/story-test/story-test-route.tsx]()          |
+-----------------------------------------------------------------+
           |                                         |
           v                                         v
+-----------------------+                 +-----------------------+
| usePublishing()       |                 | replaceDom()          |
|                       |                 |                       |
| [src/store/           |                 | [src/util/            |
|  use-publishing.ts]   |                 |  replace-dom.ts]      |
+-----------------------+                 +-----------------------+
```

### Component Breakdown

* **`<StoryPlayRoute>`**: 
  - Retrieves `storyId` via `useParams()`.
  - Invokes `publishStory(storyId)` from `usePublishing()` [src/routes/story-play/__tests__/story-play-route.test.tsx:27-36]().
  - Replaces document DOM with the playable story HTML output.
* **`<StoryProofRoute>`**: 
  - Retrieves `storyId` via `useParams()`.
  - Invokes `proofStory(storyId)` to generate structural verification markup [src/routes/story-proof/__tests__/story-proof-route.test.tsx:27-37]().
* **`<StoryTestRoute>`**: 
  - Retrieves both `storyId` and `passageId` via `useParams()` [src/routes/story-test/story-test-route.tsx:10-13]().
  - Calls `publishStory(storyId, { formatOptions: 'debug', startId: passageId })` to boot the story in debugger mode from a specific starting passage [src/routes/story-test/story-test-route.tsx:19-23]().
  - Renders an `<ErrorMessage>` if publishing throws an exception [src/routes/story-test/story-test-route.tsx:36-38]().

Sources: `src/routes/story-test/story-test-route.tsx`, `src/routes/story-play/story-play-route.tsx`, `src/routes/story-proof/story-proof-route.tsx`, `src/util/replace-dom.ts`

---

## 3. Electron Scratch Files and IPC

In the Electron desktop version, stories cannot be loaded reliably via internal hash routes because raw story formats require direct execution context. Instead, Twine generates standalone HTML strings and transfers them to the Electron main process via IPC to be written to a local scratch directory and opened externally or via OS shell bindings.

### Scratch Directory Management

The scratch system is managed by `src/electron/main-process/scratch-file.ts`:
* **`scratchDirectoryPath()`**: Resolves the target directory, defaulting to `Documents/Twine/Scratch` or respecting the `scratchFolderPath` application preference [src/electron/main-process/scratch-file.ts:11-21]().
* **`cleanScratchDirectory()`**: Purges `.html` scratch files older than 3 days (or configured via `scratchFileCleanupAge`) upon application startup [src/electron/main-process/scratch-file.ts:27-55]().
* **`openHtmlWithScratchFile(data, filename)`**: Validates that filenames contain no subdirectories and end strictly in `.html`, writes the string payload to disk, and opens the file path via `shell.openPath()` [src/electron/main-process/scratch-file.ts:62-76]().

### Preload and IPC Bridge

The renderer process talks to the main process using `ipcRenderer.send('open-html-with-scratch-file', data, filename)` exposed securely through the context bridge in `src/electron/main-process/preload.ts`:

```typescript
contextBridge.exposeInMainWorld('twineElectron', {
	openHtmlWithScratchFile(data: string, filename: string) {
		ipcRenderer.send('open-html-with-scratch-file', data, filename);
	},
    // ... other IPC bindings
});
```
*(Source: [src/electron/main-process/preload.ts:29-31]())*

The main process listener registers this event in `src/electron/main-process/ipc.ts`:
```typescript
ipcMain.on(
    'open-html-with-scratch-file',
    (event, data: string, filename: string) => {
        openHtmlWithScratchFile(data, filename);
    }
);
```
*(Source: [src/electron/main-process/ipc.ts:70-75]())*

Sources: `src/electron/main-process/scratch-file.ts`, `src/electron/main-process/ipc.ts`, `src/electron/main-process/preload.ts`

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/container/__tests__/main-content.test.tsx
- src/components/container/main-content.tsx
- src/components/document-title/__tests__/document-title.test.tsx
- src/components/document-title/document-title.tsx
- src/components/passage/passage-map/graph-paper-dark.svg
- src/components/passage/passage-map/graph-paper-light.svg
- src/components/passage/passage-map/passage-map.css
- src/routes/story-edit/story-edit-route.css
- src/styles/colors.css
- src/styles/metrics.css

</details>



This page provides a high-level overview of the Twine user interface components, layout containers, design tokens, and interaction patterns. The interface is built using React components, styled via CSS variables (`[src/styles/colors.css:32-79]()`, `[src/styles/metrics.css:1-15]`), and structured to provide fluid story navigation, editing, and tool management. 

Because this is a parent page, it introduces the major interface subsystems and links to detailed child pages for deeper technical specifics.

## UI Architecture & Layout

The top-level application layout organizes routes, viewports, and interactive canvases. The container components—such as `MainContent` (`[src/components/container/main-content.tsx:14-108]()`)—manage scrolling, focus restoration, and pointer capture for infinite-canvas panning (grabbable viewports). 

The following diagram bridges the natural language concepts of the UI layout to the concrete React components and style modules in the codebase:

```mermaid
graph TD
    subgraph "Natural Language Space: UI Layout Hierarchy"
        A["Main Application Container"] --> B["Scrollable Viewport Canvas"]
        B --> C["Passage Map Surface"]
        C --> D["Interactive Passage Cards"]
    end

    subgraph "Code Entity Space: React Components & Styles"
        A_Code["MainContent\n[src/components/container/main-content.tsx:14-108]()"] --> B_Code["MainContent div\n[src/components/container/main-content.tsx:98-107]()"]
        B_Code --> C_Code["PassageMap\n[src/components/passage/passage-map/passage-map.css:3-25]()"]
        C_Code --> D_Code["PassageCard\n[src/components/passage/passage-map/passage-map.css:31-37]()"]
    end

    A -.-> A_Code
    B -.-> B_Code
    C -.-> C_Code
    D -.-> D_Code
```

Sources:
- [src/components/container/main-content.tsx:14-108]()
- [src/components/passage/passage-map/passage-map.css:3-37]()
- [src/styles/metrics.css:1-15]()

---

## 4.1 Story Editor

The story editing route provides the primary workspace for authoring stories. It renders an infinite scrollable map (`PassageMap`), coordinate transformation layers, marquee selection overlays, and zoom shortcuts. 

For details on the story editing route, passage map, marquee selection, zoom and view-center hooks, and fuzzy finder, see [Story Editor](#4.1).

Sources:
- [src/routes/story-edit/story-edit-route.css:1-30]()
- [src/components/passage/passage-map/passage-map.css:3-25]()

---

## 4.2 Passage Cards

Passage cards represent individual nodes on the story map. They display metadata, tag stripes, and truncated text excerpts, supporting drag-and-drop repositioning and multi-selection state management.

For details on how passage cards are rendered, grouped, selected, dragged, and tagged on the story map, see [Passage Cards](#4.2).

Sources:
- [src/components/passage/passage-map/passage-map.css:31-37]()

---

## 4.3 Passage Editor

The passage editor is a dedicated dialog interface that allows authors to write and edit passage text using CodeMirror integration, supported by specialized toolbars for formatting tags, story macros, and links.

For details on the passage editing dialog, text area, CodeMirror integration, passage toolbar, and format toolbar, see [Passage Editor](#4.3).

Sources:
- [src/components/container/main-content.tsx:14-108]()

---

## 4.4 Dialogs and Toolbars

Application dialogs and route toolbars manage secondary workflows such as preferences, story settings, import/export, and modal confirmations through a centralized dialog stack system.

For details on the dialog stack system, dialog cards, route toolbars, and application dialogs, see [Dialogs and Toolbars](#4.4).

Sources:
- [src/styles/metrics.css:1-15]()

---

## 4.5 Shared Component Library

Twine maintains a library of reusable UI primitives—including buttons, form inputs, tooltips, meters, error boundaries, and design tokens defined in CSS (`[src/styles/colors.css:32-79]`, `[src/styles/metrics.css:1-15]`).

The following diagram maps the shared design tokens and core UI building blocks to their stylesheet declarations:

```mermaid
graph TD
    subgraph "Natural Language Space: Design System Tokens"
        TokenGroup["Theme Colors & Baseline Grid"]
        Colors["Color Palette & Dark Mode"]
        Metrics["Spacing & Control Heights"]
    end

    subgraph "Code Entity Space: CSS Modules"
        TokenGroup --> Colors_Code["src/styles/colors.css\n[src/styles/colors.css:32-79]()"]
        TokenGroup --> Metrics_Code["src/styles/metrics.css\n[src/styles/metrics.css:1-15]()"]
        Colors --> Colors_Code
        Metrics --> Metrics_Code
    end

    TokenGroup -.-> TokenGroup
```

For reference on reusable controls, containers, error boundaries, and CSS design tokens, see [Shared Component Library](#4.5).

Sources:
- [src/styles/colors.css:32-79]()
- [src/styles/metrics.css:1-15]()

---

# Page: Story Editor

# Story Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/fuzzy-finder/__tests__/fuzzy-finder-result.test.tsx
- src/components/fuzzy-finder/__tests__/fuzzy-finder.test.tsx
- src/components/marquee-selection/__tests__/marquee-selection.test.tsx
- src/components/marquee-selection/marquee-selection.tsx
- src/components/passage/passage-map/__mocks__/passage-map.tsx
- src/components/passage/passage-map/__tests__/passage-map.test.tsx
- src/components/passage/passage-map/passage-map.tsx
- src/routes/story-edit/__tests__/marqueeable-passage-map.test.tsx
- src/routes/story-edit/__tests__/passage-fuzzy-finder.test.tsx
- src/routes/story-edit/__tests__/story-edit-route.test.tsx
- src/routes/story-edit/__tests__/use-view-center.test.tsx
- src/routes/story-edit/marqueeable-passage-map.tsx
- src/routes/story-edit/passage-fuzzy-finder.tsx
- src/routes/story-edit/story-edit-route.tsx
- src/routes/story-edit/toolbar/passage/__tests__/go-to-passage-button.test.tsx
- src/routes/story-edit/use-view-center.ts

</details>



The Story Editor is the primary interface for creating and editing interactive stories in Twine. It provides a visual canvas where authors can manage passages, construct branching paths, and modify story metadata.

## Purpose and Scope

This section documents the technical implementation of the story editing route (`StoryEditRoute`), the marquee-enabled passage map (`MarqueeablePassageMap` and `PassageMap`), marquee selection mechanics (`MarqueeSelection`), view-center and zoom hooks (`useViewCenter`, `useZoomTransition`), and the search fuzzy finder (`PassageFuzzyFinder`).

---

## Component Architecture and Routing

The story editor route is initialized through `StoryEditRoute`, which wraps the editing layout in `UndoableStoriesContextProvider` and `DialogsContextProvider` [src/routes/story-edit/story-edit-route.tsx:82-88](). The child component `InnerStoryEditRoute` fetches the active story using `useParams` and `storyWithId`, sets up view-center hooks, manages passage change handlers, and renders the `StoryEditToolbar`, `MarqueeablePassageMap`, and `PassageFuzzyFinder` [src/routes/story-edit/story-edit-route.tsx:22-77]().

### Diagram: Component Hierarchy and Code Entities

```mermaid
graph TD
            Ser["StoryEditRoute (src/routes/story-edit/story-edit-route.tsx)"] --> UnCtx["UndoableStoriesContextProvider"]
            UnCtx --> DiCtx["DialogsContextProvider"]
            DiCtx --> Inner["InnerStoryEditRoute (src/routes/story-edit/story-edit-route.tsx)"]
            Inner --> Toolbar["StoryEditToolbar (src/routes/story-edit/toolbar/story-edit-toolbar.tsx)"]
            Inner --> Main["MainContent (src/components/container/main-content.tsx)"]
            Main --> MapWrap["MarqueeablePassageMap (src/routes/story-edit/marqueeable-passage-map.tsx)"]
            Main --> Fuzzy["PassageFuzzyFinder (src/routes/story-edit/passage-fuzzy-finder.tsx)"]
            MapWrap --> Marquee["MarqueeSelection (src/components/marquee-selection/marquee-selection.tsx)"]
            MapWrap --> PassMap["PassageMap (src/components/passage/passage-map/passage-map.tsx)"]
```

Sources: [src/routes/story-edit/story-edit-route.tsx:1-88](), [src/routes/story-edit/marqueeable-passage-map.tsx:1-83](), [src/components/marquee-selection/marquee-selection.tsx:1-143](), [src/components/passage/passage-map/passage-map.tsx:1-230]()

---

## Passage Map and Marquee Selection

The map rendering layer is split into `MarqueeablePassageMap`, which coordinates marquee selection state with passage coordinates, and `PassageMap`, which handles layout scaling and card group rendering [src/routes/story-edit/marqueeable-passage-map.tsx:19-83](), [src/components/passage/passage-map/passage-map.tsx:73-230]().

### Marquee Selection Engine

The `MarqueeSelection` component binds pointer events to the container element to track drag-based rectangle selections [src/components/marquee-selection/marquee-selection.tsx:42-102](). It supports:
- **Exclusive selection**: Dragging on the background resets previous selections.
- **Additive selection**: Holding `Shift` or `Ctrl` preserves existing selections (`additive: true`) [src/components/marquee-selection/marquee-selection.tsx:91]().
- **Event suppression**: Uses `ignoreEventsOnSelector` to bypass drag initialization when interacting directly with passage cards or toolbars [src/components/marquee-selection/marquee-selection.tsx:80-85](), [src/routes/story-edit/marqueeable-passage-map.tsx:76]().

During a drag operation, `MarqueeablePassageMap` calculates intersections via `rectsIntersect` without dispatching permanent state changes, optimizing render performance [src/routes/story-edit/marqueeable-passage-map.tsx:24-48]().

Sources: [src/components/marquee-selection/marquee-selection.tsx:1-143](), [src/routes/story-edit/marqueeable-passage-map.tsx:1-83]()

---

## View Center and Zoom Hooks

Navigation and scale within the story map are managed using custom React hooks.

### View Center Management (`useViewCenter`)

The `useViewCenter` hook provides `getCenter()` and `setCenter()` functions bound to a DOM reference (`elementRef`) [src/routes/story-edit/use-view-center.ts:7-55](). 
- `getCenter()` computes the coordinates of the viewport center relative to story zoom [src/routes/story-edit/use-view-center.ts:14-29]().
- `setCenter()` scrolls the container element to center a specific point, automatically adjusting for any open dialog widths present in `DialogsContext` and `PrefsContext` [src/routes/story-edit/use-view-center.ts:31-52]().

### Diagram: View Center and Zoom Hook Architecture

```mermaid
graph TD
            Hook["useViewCenter (src/routes/story-edit/use-view-center.ts)"] --> GetC["getCenter()"]
            Hook --> SetC["setCenter(Point)"]
            GetC --> CompGet["elementRef.current.scrollLeft / clientWidth / story.zoom"]
            SetC --> CompSet["elementRef.current.scrollTo(scroll)"]
            ZoomHook["useZoomTransition (src/routes/story-edit/story-edit-route.tsx)"] --> VisZoom["visibleZoom"]
            VisZoom --> Map["PassageMap (src/components/passage/passage-map/passage-map.tsx)"]
```

Sources: [src/routes/story-edit/use-view-center.ts:1-55](), [src/routes/story-edit/story-edit-route.tsx:19-37]()

---

## Passage Fuzzy Finder

The `PassageFuzzyFinder` component enables rapid keyboard-driven navigation to specific passages [src/routes/story-edit/passage-fuzzy-finder.tsx:23-85]().

1. Registered via `useHotkeys('p', onOpen)`, pressing `p` opens the finder [src/routes/story-edit/passage-fuzzy-finder.tsx:51]().
2. Search strings are debounced using `lodash/debounce` at a 100ms interval with leading and trailing execution enabled [src/routes/story-edit/passage-fuzzy-finder.tsx:28-38]().
3. Matches are filtered using `passagesMatchingFuzzySearch` and presented as selectable results [src/routes/story-edit/passage-fuzzy-finder.tsx:39-50]().
4. Selecting a result invokes `setCenter()` to pan the viewport to the target passage and dispatches `selectPassage()` [src/routes/story-edit/passage-fuzzy-finder.tsx:59-64]().

Sources: [src/routes/story-edit/passage-fuzzy-finder.tsx:1-85]()

---

# Page: Passage Cards

# Passage Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/src/editing-stories/navigating.md
- src/components/container/card-group.css
- src/components/container/card/card-header.css
- src/components/container/card/card.css
- src/components/container/image-card.css
- src/components/passage/__tests__/passage-card-group.test.tsx
- src/components/passage/__tests__/passage-card.test.tsx
- src/components/passage/passage-card-group.tsx
- src/components/passage/passage-card.css
- src/components/passage/passage-card.tsx
- src/components/tag/__mocks__/tag-grid.tsx
- src/components/tag/__tests__/tag-grid.test.tsx
- src/components/tag/__tests__/tag-stripe.test.tsx
- src/components/tag/index.ts
- src/components/tag/tag-grid.css
- src/components/tag/tag-grid.tsx
- src/components/tag/tag-stripe.css
- src/components/tag/tag-stripe.tsx
- src/util/__tests__/passage-is-empty.test.ts

</details>



Passage Cards are visual representations of story passages in the Twine story editor interface (`src/components/passage/passage-card.tsx`). They provide a compact, card-based visualization of each passage on the story map, allowing authors to view, arrange, and manage the spatial structure of their interactive narratives.

For information about how passages are structured in the story data model, see [Passage System](#3.2). For details about editing passage content, see [Passage Editor](#4.3).

## Visual Representation and Structure

A Passage Card displays key information about a passage, including its name, tags, and an excerpt of its content (`src/components/passage/passage-card.tsx`). The card's appearance reflects the passage's state (selected, empty, highlighted).

```mermaid
graph TD
    subgraph "Code Entity Space: PassageCard Component Structure"
        PassageCard["PassageCard (src/components/passage/passage-card.tsx)"] --> DraggableCore["DraggableCore (react-draggable)"]
        DraggableCore --> SelectableCard["SelectableCard (src/components/container/card/selectable-card.tsx)"]
        SelectableCard --> TagStripe["TagStripe (src/components/tag/tag-stripe.tsx)"]
        SelectableCard --> TagBadges["TagBadges (src/components/tag/tag-badges.tsx)"]
        SelectableCard --> Heading["h2 (Passage Name)"]
        SelectableCard --> CardContent["CardContent (src/components/container/card/card-content.tsx)"]
    end
```
Sources: [src/components/passage/passage-card.tsx:29-130]()

### Card Elements

Each Passage Card consists of:
1. **Container** (`DraggableCore`) - A draggable wrapper positioned via inline styles based on the passage's coordinates (`src/components/passage/passage-card.tsx:67-75`)
2. **SelectableCard** - Handles selection state, highlighting, and double-click actions (`src/components/passage/passage-card.tsx:115-121`)
3. **TagStripe** or **TagBadges** - Renders tags depending on the `tagDisplay` prop (`'color'` or `'name'`) (`src/components/passage/passage-card.tsx:122-125`)
4. **Heading** (`<h2>`) - Shows the passage name (`src/components/passage/passage-card.tsx:123`)
5. **Content Excerpt** - Displays up to 400 characters of the passage text (`src/components/passage/passage-card.tsx:27-66`)

When a passage is empty (`passageIsEmpty(passage)`), the card renders a placeholder message that adapts to the device type (`src/components/passage/passage-card.tsx:45`, `src/components/passage/passage-card.tsx:58-65`):
- Touch devices: `"components.passageCard.placeholderTouch"` (`src/components/passage/passage-card.tsx:60-61`)
- Non-touch devices: `"components.passageCard.placeholderClick"` (`src/components/passage/passage-card.tsx:62-63`)

Sources: [src/components/passage/passage-card.tsx:29-130](), [src/util/passage-is-empty.ts:1-10]()

## User Interactions

Passage Cards support several core interactions, managed through mouse events and wrapper libraries.

### Selection and Dragging Logic

```mermaid
flowchart TD
    subgraph "Code Entity Space: Selection Handler Flow"
        MouseDown["handleMouseDown(event: MouseEvent)"] --> KeyCheck{"event.shiftKey || event.ctrlKey"}
        KeyCheck -->|"Yes"| SelectedCheck1{"passage.selected"}
        KeyCheck -->|"No"| SelectedCheck2{"!passage.selected"}
        
        SelectedCheck1 -->|"Yes"| Deselect["onDeselect(passage)"]
        SelectedCheck1 -->|"No"| SelectNonExclusive["onSelect(passage, false)"]
        
        SelectedCheck2 -->|"Yes"| SelectExclusive["onSelect(passage, true)"]
        SelectedCheck2 -->|"No"| NoOp["Do nothing"]
    end
```
Sources: [src/components/passage/passage-card.tsx:76-94]()

The selection behavior operates as follows:
- **Regular click** on an unselected passage calls `onSelect(passage, true)` for exclusive selection (`src/components/passage/passage-card.tsx:89-91`).
- **Regular click** on an already selected passage invokes no changes (`src/components/passage/passage-card.tsx:89`).
- **Ctrl/Shift + click** on an unselected passage calls `onSelect(passage, false)` to add it to the selection (`src/components/passage/passage-card.tsx:87`).
- **Ctrl/Shift + click** on a selected passage calls `onDeselect(passage)` to remove it from the selection (`src/components/passage/passage-card.tsx:84-85`).

Additionally, double-clicking any card triggers `onEdit(passage)` to open the [Passage Editor](#4.3) (`src/components/passage/passage-card.tsx:95-98`, `src/components/passage/passage-card.tsx:118`). Dragging is handled via `DraggableCore` event props (`onStart`, `onDrag`, `onStop`) (`src/components/passage/passage-card.tsx:107-113`).

Sources: [src/components/passage/passage-card.tsx:76-113]()

## Implementation Details

The `PassageCard` component is a memoized React functional component (`src/components/passage/passage-card.tsx:29`) accepting `PassageCardProps` (`src/components/passage/passage-card.tsx:14-24`).

It exposes a `data-passage-tags` DOM attribute containing a space-separated list of tags (`src/components/passage/passage-card.tsx:114`), which simplifies CSS attribute selectors and automated testing (`src/components/passage/__tests__/passage-card.test.tsx:38-45`).

Sources: [src/components/passage/passage-card.tsx:14-130]()

## Passage Card Groups

Collections of passage cards on the story map are rendered and managed by the `PassageCardGroup` component (`src/components/passage/passage-card-group.tsx:12`).

```mermaid
graph TD
    subgraph "PassageCardGroup Processing Flow"
        Input["passages: Passage[]"] --> Sort["sort((a, b) => a.top !== b.top ? a.top - b.top : a.left - b.left)"]
        Sort --> TransGroup["TransitionGroup (react-transition-group)"]
        TransGroup --> CSSAnim["CSSTransition (classNames: pop, timeout: 200)"]
        CSSAnim --> PassageCardNode["PassageCard Component Instance"]
    end
```
Sources: [src/components/passage/passage-card-group.tsx:12-38]()

`PassageCardGroup` sorts passages primarily by vertical coordinate (`top`) and secondarily by horizontal coordinate (`left`) to guarantee deterministic keyboard navigation and tabbing order (`src/components/passage/passage-card-group.tsx:18-28`). It wraps each card in a `TransitionGroup` and `CSSTransition` to execute the `.pop` mount/unmount animation (`src/components/passage/passage-card-group.tsx:31-37`).

Sources: [src/components/passage/passage-card-group.tsx:12-40]()

## Styling and Appearance

Passage cards utilize modular CSS rules (`src/components/passage/passage-card.css`) to define states and layout variants:
- `.passage-card`: Establishes absolute positioning and disables text selection (`src/components/passage/passage-card.css:4-9`).
- `.passage-card.empty`: Applies a dashed border, translucent background, and backdrop blur when a passage contains no content or tags (`src/components/passage/passage-card.css:53-58`).
- `.passage-card.empty.selected`: Applies a blue dashed border and tinted backdrop when an empty passage is selected (`src/components/passage/passage-card.css:60-64`).
- Theme support is provided via `[data-app-theme='dark']` selectors for dark mode overrides (`src/components/passage/passage-card.css:91-97`).

Sources: [src/components/passage/passage-card.css:1-97]()

---

# Page: Passage Editor

# Passage Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/__mocks__/codemirror.ts
- src/codemirror/prefix-trigger.ts
- src/components/codemirror/__tests__/indent-buttons.test.tsx
- src/components/codemirror/__tests__/undo-redo-buttons.test.tsx
- src/components/codemirror/indent-buttons.tsx
- src/components/codemirror/index.ts
- src/components/codemirror/undo-redo-buttons.tsx
- src/components/container/dialog-card/dialog-editor.tsx
- src/components/container/dialog-card/dialog-stack-expander.css
- src/components/container/dialog-card/dialog-stack-expander.tsx
- src/components/control/__mocks__/autocomplete-text-input.tsx
- src/components/control/__tests__/autocomplete-text-input.test.tsx
- src/components/control/autocomplete-text-input.tsx
- src/components/control/code-area/__mocks__/code-area.tsx
- src/components/control/code-area/code-area.css
- src/components/control/code-area/code-area.tsx
- src/components/control/text-input.tsx
- src/components/tag/__mocks__/tag-card-button.tsx
- src/components/tag/__tests__/tag-card-button.test.tsx
- src/components/tag/tag-card-button.tsx
- src/dialogs/passage-edit/__tests__/passage-edit-contents.test.tsx
- src/dialogs/passage-edit/__tests__/passage-text.test.tsx
- src/dialogs/passage-edit/__tests__/passage-toolbar.test.tsx
- src/dialogs/passage-edit/passage-edit-contents.css
- src/dialogs/passage-edit/passage-edit-contents.tsx
- src/dialogs/passage-edit/passage-text.tsx
- src/dialogs/passage-edit/passage-toolbar.tsx
- src/routes/story-list/toolbar/story/__tests__/tag-story-button.test.tsx
- src/routes/story-list/toolbar/story/tag-story-button.tsx
- src/store/__tests__/use-codemirror-passage-hints.test.tsx
- src/store/use-codemirror-passage-hints.ts

</details>



## Purpose and Scope

The Passage Editor is a core subsystem of Twine that provides the modal editing interface for individual passages within a story [src/dialogs/passage-edit/passage-text.tsx:1-182](). It handles text composition, CodeMirror-based syntax highlighting, debounced global state synchronization, passage link autocompletion [src/store/use-codemirror-passage-hints.ts:5-64](), tag management, map sizing, and passage testing controls [src/dialogs/passage-edit/passage-toolbar.tsx:31-120](). For details on the broader story map canvas, see [Story Editor](#4.1); for passage card rendering on the map, see [Passage Cards](#4.2).

Sources: [src/dialogs/passage-edit/passage-text.tsx:1-182](), [src/dialogs/passage-edit/passage-toolbar.tsx:1-120]()

## Architecture Overview

The Passage Editor is structured around two main sub-components: `PassageText`, which manages the editor instance and text buffers [src/dialogs/passage-edit/passage-text.tsx:22-182](), and `PassageToolbar`, which houses tool buttons for tags, dimensions, renaming, undo/redo, and testing [src/dialogs/passage-edit/passage-toolbar.tsx:31-120]().

```mermaid
graph TD
    subgraph "Passage Editor System"
        PassageText["PassageText"]
        PassageToolbar["PassageToolbar"]
        CodeArea["CodeArea"]
        TagCardButton["TagCardButton"]
    end
    
    subgraph "Store and Hooks"
        Prefs["usePrefsContext"]
        UndoableStories["useUndoableStoriesContext"]
        PassageHints["useCodeMirrorPassageHints"]
        FormatMode["useFormatCodeMirrorMode"]
    end
    
    PassageText --> CodeArea
    PassageText --> Prefs
    PassageText --> PassageHints
    PassageText --> FormatMode
    PassageToolbar --> TagCardButton
    PassageToolbar --> UndoableStories
```

Sources: [src/dialogs/passage-edit/passage-text.tsx:22-182](), [src/dialogs/passage-edit/passage-toolbar.tsx:31-120]()

## CodeMirror Integration and Text Area

The text editing pane is encapsulated by the `CodeArea` component [src/components/control/code-area/code-area.tsx:23-116](), which abstracts away the choice between the CodeMirror editor and a native `<textarea>` depending on user preferences (`prefs.useCodeMirror`). 

Key aspects of CodeMirror integration in `PassageText`:
- **Mode Resolution**: Uses `useFormatCodeMirrorMode` to load the appropriate syntax highlighting mode corresponding to the active story format (`storyFormat.name` and `storyFormat.version`), falling back to plain `'text'` if disabled or unavailable [src/dialogs/passage-edit/passage-text.tsx:35-36]().
- **Font Styling**: Applies `prefs.passageEditorFontFamily` and `prefs.passageEditorFontScale` directly to the container [src/dialogs/passage-edit/passage-text.tsx:168-169]().
- **Prefix Triggers**: Configures prefix triggers (`[[` and `->`) to initiate passage link autocompletion via `useCodeMirrorPassageHints` [src/dialogs/passage-edit/passage-text.tsx:147-150]().

Sources: [src/components/control/code-area/code-area.tsx:23-116](), [src/dialogs/passage-edit/passage-text.tsx:141-180]()

## Passage Toolbar

The `PassageToolbar` provides quick access to passage metadata actions through a `ButtonBar` layout [src/dialogs/passage-edit/passage-toolbar.tsx:31-120](). It includes:
- **Undo/Redo Buttons**: Enabled when CodeMirror is active, watching changes against `passage.text` [src/dialogs/passage-edit/passage-toolbar.tsx:64-70]().
- **Tag Management (`TagCardButton`)**: Allows adding, removing, and coloring tags specific to the passage via `addPassageTag`, `removePassageTag`, and `setTagColor` dispatched to the undoable stories context [src/dialogs/passage-edit/passage-toolbar.tsx:37-47](), backed by autocomplete suggestions for existing story tags [src/components/tag/tag-card-button.tsx:25-132]().
- **Dimensions (`MenuButton`)**: Sets passage box dimensions on the story map (Small 100x100, Large 200x200, Tall 200x100, Wide 100x200) through `updatePassage` [src/dialogs/passage-edit/passage-toolbar.tsx:58-110]().
- **Renaming (`RenamePassageButton`)**: Invokes renaming flows with `dontUpdateOthers: true` to prevent recursive link rewriting during name changes [src/dialogs/passage-edit/passage-toolbar.tsx:49-56]().
- **Testing (`TestPassageButton`)**: Launches a test play session starting from the edited passage [src/dialogs/passage-edit/passage-toolbar.tsx:117]().

Sources: [src/dialogs/passage-edit/passage-toolbar.tsx:31-120](), [src/components/tag/tag-card-button.tsx:25-132]()

## Debounced Updates and State Flow

To prevent performance degradation on the story map caused by continuous re-rendering during typing, `PassageText` utilizes local state coupled with a 1000ms debounced commit mechanism [src/dialogs/passage-edit/passage-text.tsx:46-109]().

```mermaid
sequenceDiagram
    participant User as "User"
    participant PT as "PassageText"
    participant Local as "localText State"
    participant Store as "UndoableStories Store"
    
    User->>PT: "Type characters in CodeArea"
    PT->>Local: "setLocalText(text)"
    PT->>PT: "scheduleCommit() via setTimeout (1000ms)"
    Note over PT: "User stops typing or timeout fires"
    PT->>Store: "onChange(text) -> dispatch updatePassage"
```

Sources: [src/dialogs/passage-edit/passage-text.tsx:46-109]()

## Passage Link Autocompletion

Passage link autocompletion is managed by the `useCodeMirrorPassageHints` hook [src/store/use-codemirror-passage-hints.ts:5-64](). When a user types `[[` or `->`, CodeMirror evaluates the current line and cursor position, expanding the search range to match existing passage names within the story [src/store/use-codemirror-passage-hints.ts:14-50](). Upon selection, it automatically appends closing brackets (`]] `) [src/store/use-codemirror-passage-hints.ts:52-56]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserTypes["User types [[ or ->"]
        PassageMatch["User enters partial name"]
    end
    
    subgraph "Code Entity Space"
        HintHook["useCodeMirrorPassageHints()"]
        EditorHint["CodeMirror.showHint()"]
        DocReplace["doc.replaceRange()"]
    end
    
    UserTypes --> HintHook
    PassageMatch --> HintHook
    HintHook --> EditorHint
    EditorHint --> DocReplace
```

Sources: [src/store/use-codemirror-passage-hints.ts:5-64]()

## User Preferences and Accessibility

The Passage Editor reads user preferences via `usePrefsContext` to configure editor behavior [src/dialogs/passage-edit/passage-text.tsx:33]():

| Preference | Key Code Entity / Effect |
|------------|--------------------------|
| `useCodeMirror` | `CodeArea` switches between `react-codemirror2` and `<textarea>` [src/components/control/code-area/code-area.tsx:96-113]() |
| `passageEditorFontFamily` | Injected into container style in `CodeArea` [src/components/control/code-area/code-area.tsx:54-58]() |
| `passageEditorFontScale` | Scales font size percentage in `CodeArea` [src/components/control/code-area/code-area.tsx:60-62]() |
| `editorCursorBlinks` | Controls CodeMirror cursor blink rate options [src/dialogs/passage-edit/__tests__/passage-text.test.tsx:195-207]() |

Accessibility is maintained by associating screen-reader-hidden labels with input fields [src/components/control/code-area/code-area.tsx:88-95]() and ensuring focus is programmatically restored upon dialog mount [src/dialogs/passage-edit/passage-text.tsx:110-139]().

Sources: [src/components/control/code-area/code-area.tsx:54-113](), [src/dialogs/passage-edit/passage-text.tsx:33](), [src/dialogs/passage-edit/__tests__/passage-text.test.tsx:195-207]()

---

# Page: Dialogs and Toolbars

# Dialogs and Toolbars

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env
- src/components/click-away-listener/click-away-listener.tsx
- src/components/container/dialog-card/__tests__/dialog-card.test.tsx
- src/components/container/dialog-card/dialog-card.css
- src/components/container/dialog-card/dialog-card.tsx
- src/components/story/__mocks__/rename-story-button.tsx
- src/components/tag/__mocks__/tag-editor.tsx
- src/components/tag/tag-editor.tsx
- src/dialogs/__tests__/app-donation.test.tsx
- src/dialogs/__tests__/passage-tags.test.tsx
- src/dialogs/__tests__/story-javascript.test.tsx
- src/dialogs/__tests__/story-search.test.tsx
- src/dialogs/__tests__/story-stylesheet.test.tsx
- src/dialogs/__tests__/story-tags.test.tsx
- src/dialogs/about-twine/__tests__/about-twine.test.tsx
- src/dialogs/about-twine/about-twine.css
- src/dialogs/about-twine/about-twine.tsx
- src/dialogs/about-twine/index.ts
- src/dialogs/app-donation.tsx
- src/dialogs/context/__tests__/dialogs.test.tsx
- src/dialogs/context/__tests__/reducer.test.ts
- src/dialogs/context/dialogs.css
- src/dialogs/context/dialogs.tsx
- src/dialogs/dialogs.types.ts
- src/dialogs/index.ts
- src/dialogs/passage-edit/__tests__/passage-edit-stack.test.tsx
- src/dialogs/passage-edit/passage-edit-stack.css
- src/dialogs/passage-edit/passage-edit-stack.tsx
- src/dialogs/passage-tags.tsx
- src/dialogs/story-details/__tests__/story-details.test.tsx
- src/dialogs/story-javascript.tsx
- src/dialogs/story-search.css
- src/dialogs/story-search.tsx
- src/dialogs/story-stylesheet.tsx
- src/dialogs/story-tags.tsx
- src/electron/main-process/__tests__/check-for-update.test.ts
- src/routes/story-edit/__tests__/use-zoom-shortcuts.test.tsx
- src/routes/story-edit/toolbar/__tests__/story-edit-toolbar.test.tsx
- src/routes/story-edit/toolbar/__tests__/zoom-buttons.test.tsx
- src/routes/story-edit/toolbar/passage/__tests__/delete-passages-button.test.tsx
- src/routes/story-edit/toolbar/passage/__tests__/deselect-all-passages-button.test.tsx
- src/routes/story-edit/toolbar/passage/delete-passages-button.tsx
- src/routes/story-edit/toolbar/passage/deselect-all-passages-button.tsx
- src/routes/story-edit/toolbar/passage/passage-actions.tsx
- src/routes/story-edit/toolbar/story-edit-toolbar.tsx
- src/routes/story-edit/toolbar/zoom-buttons.css
- src/routes/story-edit/toolbar/zoom-buttons.tsx
- src/routes/story-edit/use-zoom-shortcuts.ts
- src/store/stories/action-creators/__tests__/find-replace.test.ts
- src/store/stories/action-creators/find-replace.ts
- src/styles/animations.css
- src/test-util/story-inspector.tsx

</details>



This page documents the dialog and toolbar systems in Twine, which provide the user interface elements for interacting with stories and passages. Dialogs are floating modal cards or stacks that allow users to edit content and change settings, while toolbars provide quick access to common actions and tools.

## Dialog System Architecture

Twine's dialog system is built around a set of React components that create and manage modal windows throughout the application. The system is managed through context providers (`DialogsContextProvider`) that allow components to open, close, stack, and manipulate dialog cards.

### Dialog System to Code Mapping

The following diagram bridges natural language descriptions of the dialog infrastructure to their concrete code entities (`src/dialogs/` and `src/components/container/dialog-card/`).

```mermaid
graph TB
    subgraph "Natural Language Space"
        DialogContextProvider["Dialog Context Provider"]
        MainDialogCard["Base Dialog Card Container"]
        PassageEditStack["Stacked Passage Editors"]
        SearchDialog["Story Search & Replace Dialog"]
    end

    subgraph "Code Entity Space"
        DialogsContext["src/dialogs/context/dialogs.tsx"]
        DialogCardComp["src/components/container/dialog-card/dialog-card.tsx"]
        PassageEditStackComp["src/dialogs/passage-edit/passage-edit-stack.tsx"]
        StorySearchComp["src/dialogs/story-search.tsx"]
    end

    DialogContextProvider -->|"implemented by"| DialogsContext
    MainDialogCard -->|"implemented by"| DialogCardComp
    PassageEditStack -->|"implemented by"| PassageEditStackComp
    SearchDialog -->|"implemented by"| StorySearchComp
```

Sources: [src/dialogs/context/dialogs.tsx:1-50](), [src/components/container/dialog-card/dialog-card.tsx:32-128](), [src/dialogs/passage-edit/passage-edit-stack.tsx:29-125](), [src/dialogs/story-search.tsx:39-183]()

### Dialog Card

The `DialogCard` component (`[src/components/container/dialog-card/dialog-card.tsx:32-128]()`) serves as the container for all dialogs in the application. It provides:
- A header with a title, custom display label, and control buttons.
- Maximizable/collapsible functionality (`onChangeCollapsed`, `onChangeMaximized`).
- Highlighting animation support (`onChangeHighlighted`).
- Built-in error boundary catching (`useErrorBoundary`) to prevent crashes from propagating.
- Keyboard navigation handling (closing on `Escape`).

```tsx
export const DialogCard: React.FC<DialogCardProps> = props => {
	const {
		children,
		className,
		collapsed,
		fixedSize,
		headerDisplayLabel,
		headerLabel,
		highlighted,
		maximizable,
		maximized,
		onChangeCollapsed,
		onChangeHighlighted,
		onChangeMaximized,
		onClose
	} = props;
    ...
}
```

Sources: [src/components/container/dialog-card/dialog-card.tsx:32-128](), [src/components/container/dialog-card/dialog-card.css:5-62]()

## Specialized Dialogs

### Story Search and Replace Dialog

The `StorySearchDialog` (`[src/dialogs/story-search.tsx:39-183]()`) provides a comprehensive interface for finding and replacing text within a story's passages. It integrates with the stories context to highlight matching passages in real time using debounced dispatch calls.

```mermaid
graph TB
    subgraph "StorySearchFlow"
        UserAction["User types find/replace query"] --> SearchComponent["StorySearchDialog"]
        SearchComponent --> CheckErrors["passageReplaceError()"]
        SearchComponent --> FindMatches["passagesMatchingSearch()"]
        FindMatches --> HighlightAction["highlightPassages() dispatched via debounce"]
        HighlightAction --> PassageMapUpdate["Passage visual highlighting updated"]
        SearchComponent --> ReplaceAction["replaceInStory() dispatched"]
    end
```

Key features:
- Code areas for search queries (`find`) and replacement strings (`replace`).
- Flag selectors for matching case, including passage names, and using regular expressions (`StorySearchFlags`).
- Real-time error validation via `passageReplaceError` (`[src/dialogs/story-search.tsx:48-58]()`).

Sources: [src/dialogs/story-search.tsx:39-183](), [src/dialogs/__tests__/story-search.test.tsx:1-120]()

### Passage Edit Stack

When multiple passages are selected and opened for editing, Twine uses the `PassageEditStack` component (`[src/dialogs/passage-edit/passage-edit-stack.tsx:29-125]()`). It coordinates a collection of active passage editors, managing background dialog cards vs. the primary active dialog card.

Sources: [src/dialogs/passage-edit/passage-edit-stack.tsx:29-125](), [src/dialogs/passage-edit/passage-edit-stack.css:1-32]()

### About Twine Dialog

The `AboutTwineDialog` (`[src/dialogs/about-twine/about-twine.tsx:12-65]()`) displays application metadata, version information fetched from `getAppInfo()`, license details, code and localization contributors loaded from `credits.json`, and links to donate or view the source repository.

Sources: [src/dialogs/about-twine/about-twine.tsx:12-65]()

## Toolbar System

The toolbar system provides access to common actions in the story editor. The main container for passage operations is `PassageActions` (`[src/routes/story-edit/toolbar/passage/passage-actions.tsx:26-70]()`), which renders a `ButtonBar` containing buttons for creating, editing, renaming, deleting, testing, and selecting passages.

### Toolbar to Module Mapping

The diagram below connects toolbar UI components in the story editor to their backing code modules.

```mermaid
graph TB
    subgraph "Toolbar UI Components"
        PassageActionsUI["Passage Actions Toolbar"]
        DeleteBtnUI["Delete Passages Button"]
        RenameBtnUI["Rename Passage Button"]
        CreateBtnUI["Create Passage Button"]
    end

    subgraph "Code Implementation"
        PassageActionsCode["src/routes/story-edit/toolbar/passage/passage-actions.tsx"]
        DeletePassagesCode["src/routes/story-edit/toolbar/passage/delete-passages-button.tsx"]
        RenamePassageCode["src/components/passage/rename-passage-button.tsx"]
        CreatePassageCode["src/routes/story-edit/toolbar/passage/create-passage-button.tsx"]
    end

    PassageActionsUI -->|"rendered by"| PassageActionsCode
    DeleteBtnUI -->|"implemented by"| DeletePassagesCode
    RenameBtnUI -->|"implemented by"| RenamePassageCode
    CreateBtnUI -->|"implemented by"| CreatePassageCode
```

Sources: [src/routes/story-edit/toolbar/passage/passage-actions.tsx:26-70](), [src/routes/story-edit/toolbar/passage/delete-passages-button.tsx:14-53]()

### Delete Passages Button

The `DeletePassagesButton` (`[src/routes/story-edit/toolbar/passage/delete-passages-button.tsx:14-53]()`) allows users to delete selected passages. It includes guards to prevent deleting the start passage and handles keyboard shortcuts via `useHotkeys`.

```tsx
const disabled = React.useMemo(() => {
	if (passages.length === 0) {
		return true;
	}

	return passages.some(passage => story.startPassage === passage.id);
}, [passages, story.startPassage]);
```

Sources: [src/routes/story-edit/toolbar/passage/delete-passages-button.tsx:14-53]()

## Marquee Selection System

The marquee selection system allows users to drag-select multiple passages in the story map. It's implemented through the `MarqueeSelection` component, tracking mouse movements to construct a selection rectangle and firing selection events.

Sources: [src/components/marquee-selection/marquee-selection.tsx:1-143]()

## Passage Map Integration

The passage map component works closely with the marquee selection system and toolbars, rendering passages as cards and handling drag, drop, select, and edit interactions.

Sources: [src/components/passage/passage-map/passage-map.tsx:1-227]()

## Zoom Shortcuts

The story editor implements keyboard shortcuts for zooming using the `useZoomShortcuts` hook (`[src/routes/story-edit/use-zoom-shortcuts.ts:1-39]`), enabling users to zoom in and out using `+` and `-` keys across distinct zoom thresholds (0.3, 0.6, and 1).

Sources: [src/routes/story-edit/use-zoom-shortcuts.ts:1-39]()

---

# Page: Shared Component Library

# Shared Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/__mocks__/focus-trap-react.tsx
- src/components/container/__tests__/button-card.test.tsx
- src/components/container/__tests__/card-group.test.tsx
- src/components/container/__tests__/image-card-test.tsx
- src/components/container/button-bar/__tests__/button-bar-separator.test.tsx
- src/components/container/button-bar/__tests__/button-bar.test.tsx
- src/components/container/button-bar/button-bar-separator.css
- src/components/container/button-bar/button-bar-separator.tsx
- src/components/container/button-bar/button-bar.css
- src/components/container/card-group.tsx
- src/components/container/card/__tests__/card-content.test.tsx
- src/components/container/card/__tests__/card-header.test.tsx
- src/components/container/card/__tests__/card.test.tsx
- src/components/container/card/card-header.tsx
- src/components/container/dialog-card/__tests__/background-dialog-card.test.tsx
- src/components/container/dialog-card/background-dialog-card.tsx
- src/components/container/main-content.css
- src/components/control/__mocks__/menu-button.tsx
- src/components/control/__tests__/card-button.test.tsx
- src/components/control/__tests__/color-select.test.tsx
- src/components/control/__tests__/confirm-button.test.tsx
- src/components/control/__tests__/file-input.test.tsx
- src/components/control/__tests__/font-select.test.tsx
- src/components/control/__tests__/icon-button.test.tsx
- src/components/control/__tests__/icon-link.test.tsx
- src/components/control/__tests__/prompt-button.test.tsx
- src/components/control/__tests__/text-input.test.tsx
- src/components/control/__tests__/text-select.test.tsx
- src/components/control/card-button.css
- src/components/control/card-button.tsx
- src/components/control/color-select.css
- src/components/control/color-select.tsx
- src/components/control/confirm-button.css
- src/components/control/confirm-button.tsx
- src/components/control/file-input.css
- src/components/control/file-input.tsx
- src/components/control/font-select.tsx
- src/components/control/icon-button.tsx
- src/components/control/menu-button.css
- src/components/control/menu-button.tsx
- src/components/control/prompt-button.css
- src/components/control/prompt-button.tsx
- src/components/control/text-input.css
- src/components/control/text-select.css
- src/components/control/text-select.tsx
- src/components/error/error-message.css
- src/components/error/global-error-boundary.tsx
- src/components/error/safari-warning-card.css
- src/components/meter/__tests__/meter.tests.tsx
- src/components/meter/meter.tsx
- src/components/passage/passage-map/graph-paper-dark.svg
- src/components/passage/passage-map/graph-paper-light.svg
- src/components/story-format/__tests__/story-format-select.test.tsx
- src/components/story/__mocks__/story-preview.tsx
- src/components/story/__tests__/story-card.test.tsx
- src/components/story/__tests__/story-preview.test.tsx
- src/components/tag/__mocks__/tag-button.tsx
- src/components/tag/tag-button.css
- src/components/tooltip/__tests__/tooltip.test.tsx
- src/components/tooltip/index.ts
- src/components/tooltip/tooltip.css
- src/components/tooltip/tooltip.tsx
- src/components/visible-whitespace/__mocks__/visible-whitespace.tsx
- src/components/visible-whitespace/__tests__/visible-whitespace.test.tsx
- src/components/visible-whitespace/index.ts
- src/dialogs/story-formats/__tests__/add-story-format-button.test.tsx
- src/dialogs/story-formats/add-story-format-button.tsx
- src/dialogs/story-formats/story-formats.css
- src/routes/story-list/toolbar/story/__tests__/delete-story-button.test.tsx
- src/routes/story-list/toolbar/story/delete-story-button.tsx
- src/styles/colors.css
- src/styles/depth.css
- src/styles/metrics.css
- src/util/__tests__/geometry.test.ts
- src/util/geometry.ts

</details>



The shared component library provides a robust, accessible, and theme-aware collection of reusable UI primitives, layout containers, interactive controls, feedback indicators, and error boundaries for Twine. Located primarily under `src/components/` and styled using core stylesheets in `src/styles/`, these elements ensure visual consistency and adherence to accessibility standards (such as WCAG guidelines and `jest-axe` checks) across both web and Electron environments.

---

## 1. Controls and Interactive Elements

Interactive controls include buttons, dropdown selects, and inputs that encapsulate accessibility roles (`aria-label`, `aria-pressed`, `aria-checked`), focus trapping, and validation logic.

### Button Variants (`IconButton`, `CardButton`, `ConfirmButton`, `PromptButton`)
The base interactive control is `IconButton`, which supports optional icons, text labels, variants (`primary`, `secondary`, `danger`, `create`), and automatic tooltip anchoring when rendered in `iconOnly` mode [src/components/control/icon-button.tsx:6-86]().

Extended button patterns handle complex inline workflows:
- **`CardButton`**: Wraps an `IconButton` and manages a Popper.js floating card container (`usePopper`) coupled with a focus trap (`focus-trap-react`) to restrict keyboard navigation to the open card [src/components/control/card-button.tsx:24-83]().
- **`ConfirmButton`**: Extends `CardButton` to render a confirmation prompt with localized confirmation and cancellation controls [src/components/control/confirm-button.tsx:10-67]().
- **`PromptButton`**: Extends `CardButton` to include a text input field (`TextInput`), asynchronous or synchronous validation (`PromptButtonValidator`), and submission guards [src/components/control/prompt-button.tsx:20-151]().

### Selects and Inputs (`FontSelect`, `TextSelect`)
- **`TextSelect`**: Implements custom-styled native `<select>` dropdown elements with browser normalization (e.g., Firefox dark mode handling and custom chevron indicator overlays) [src/components/control/text-select.css:16-73]().
- **`FontSelect`**: Combines `TextSelect` and `TextInput` to allow users to select standard system or monospaced font families and scale percentages, or input custom CSS font strings and numeric scaling factors [src/components/control/font-select.tsx:19-138]().

```mermaid
title "Control Component Hierarchy to Code Entities"

graph TD
    IB["IconButton<br/>src/components/control/icon-button.tsx"] --> CB["CardButton<br/>src/components/control/card-button.tsx"]
    CB --> CFB["ConfirmButton<br/>src/components/control/confirm-button.tsx"]
    CB --> PB["PromptButton<br/>src/components/control/prompt-button.tsx"]
    
    TS["TextSelect<br/>src/components/control/text-select.css"] --> FS["FontSelect<br/>src/components/control/font-select.tsx"]
    TI["TextInput<br/>src/components/control/text-input.css"] --> FS
    TI --> PB

    subgraph "Containers"
        POPR["usePopper / FocusTrap"]
    end

    CB -.-> POPR

    Sources: src/components/control/icon-button.tsx, src/components/control/card-button.tsx, src/components/control/confirm-button.tsx, src/components/control/prompt-button.tsx, src/components/control/font-select.tsx, src/components/control/text-select.css
```

Sources: `src/components/control/icon-button.tsx`, `src/components/control/card-button.tsx`, `src/components/control/confirm-button.tsx`, `src/components/control/prompt-button.tsx`, `src/components/control/font-select.tsx`, `src/components/control/text-select.css`

---

## 2. Containers and Layout Components

Containers manage spatial relationships, alignment, and elevation for UI groups.
- **Cards & Card Groups**: Provide structured padding, borders, and floating depth shadows (`--shadow-small`, `--shadow-large`) depending on whether they act as static panels or interactive popovers [src/styles/depth.css:3-14]().
- **Button Bars**: Flexbox containers that group action buttons consistently with standard Twine spacing rules (`--ui-gap`, `--grid-size`) [src/styles/metrics.css:1-15]().

Sources: `src/styles/depth.css`, `src/styles/metrics.css`, `src/components/container/card-group.tsx`

---

## 3. Feedbacks, Meters, and Tooltips

- **Tooltips**: Automatically positioned using Popper.js relative to target elements, rendering concise textual hints when controls are rendered in icon-only modes [src/components/control/icon-button.tsx:76-82]().
- **Meters**: Visual indicator components utilized for quota tracking, audio levels, or statistical measurements across passage and story editors.

Sources: `src/components/control/icon-button.tsx`, `src/components/meter/meter.tsx`

---

## 4. Error Boundaries

- **`GlobalErrorBoundary`**: Catches unhandled React rendering errors across the component tree, preventing full application crashes and presenting fallback error messaging or recovery options to the user [src/components/error/global-error-boundary.tsx]().

Sources: `src/components/error/global-error-boundary.tsx`

---

## 5. CSS Design Tokens and Styling Architecture

Twine's visual system relies on CSS custom properties defined globally in `src/styles/`. These tokens handle multi-theme support (`[data-app-theme='dark']`), metric baselines, and typography scales.

| Token Category | Key Custom Properties | Source Files |
| -------------- | --------------------- | ------------ |
| **Colors** | `--black`, `--white`, `--dark-gray`, `--gray`, `--light-gray`, `--blue`, `--red`, `--green`, `--orange`, `--purple`, `--yellow` (with `-translucent` and `-faint` variants) | `src/styles/colors.css` |
| **Metrics** | `--grid-size` (10px), `--control-height` (40px), `--ui-gap` (20px), `--corner-round` (5px) | `src/styles/metrics.css` |
| **Depth & Shadows** | `--shadow-small`, `--shadow-large` | `src/styles/depth.css` |
| **Typography** | `--font-system`, `--font-monospaced` | `src/styles/typography.css` |

```mermaid
title "Design Token Resolution Flow"

graph TD
    ROOT[":root CSS Scope<br/>src/styles/colors.css & metrics.css"] --> LIGHT["Light Mode Defaults"]
    ROOT --> DARK["Dark Mode Scope<br/>data-app-theme=dark"]

    subgraph "Components"
        BTN["IconButton / TextSelect"]
        CARD["Card / CardButton"]
    end

    LIGHT -->|"--white, --light-gray"| BTN
    DARK -->|"--white, --light-gray"| BTN
    LIGHT -->|"--shadow-small"| CARD
    DARK -->|"--shadow-large"| CARD

    Sources: src/styles/colors.css, src/styles/metrics.css, src/styles/depth.css
```

Sources: `src/styles/colors.css`, `src/styles/metrics.css`, `src/styles/depth.css`

---

# Page: Configuration and Preferences

# Configuration and Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- public/locales/en-US.json
- src/dialogs/__tests__/app-prefs.test.tsx
- src/dialogs/app-prefs.tsx
- src/routes/index.tsx
- src/store/prefs/defaults.ts
- src/store/prefs/prefs.types.ts
- src/test-util/fakes.ts
- src/util/__tests__/locales.test.ts
- src/util/i18n.ts

</details>



The Configuration and Preferences section oversees how user preferences, application settings, visual themes, and localization (i18n) are managed within Twine. This parent page provides a high-level architectural overview of how user settings and language resources flow through the application.

For detailed technical documentation, see the child pages:
- [Preferences System](#5.1) — Details the preferences state shape, defaults, reducers, persistence, theme management, and the `AppPrefsDialog` component.
- [Internationalization](#5.2) — Explains the `i18next` configuration in web and Electron environments, locale loading, supported languages, and the translation workflow.

---

## Configuration and Preferences Architecture

Twine centralizes user settings and localization to ensure a consistent experience across both web and desktop environments. The architecture bridges user-facing controls with the underlying Redux-like React Context and translation modules.

```mermaid
graph TD
    User["User Interface"] -->|dispatches| AppPrefsDialog["src/dialogs/app-prefs.tsx"]
    AppPrefsDialog -->|updates| PrefsContext["src/store/prefs"]
    PrefsContext -->|persists via| Storage["Local Storage / IPC"]
    
    User -->|selects locale| I18nModule["src/util/i18n.ts"]
    I18nModule -->|loads JSON| LocaleFiles["public/locales/en-US.json"]

    sub-topic1["For details on preferences, see 5.1 Preferences System"]
    sub-topic2["For details on localization, see 5.2 Internationalization"]
```

**Diagram: Configuration and Localization Flow**

Sources:
- [src/dialogs/app-prefs.tsx:1-119]()
- [src/store/prefs/prefs.types.ts:1-130]()
- [src/util/i18n.ts:1-21]()
- [public/locales/en-US.json:1-58]()

---

## Preferences and Theme Management

Twine maintains a strongly-typed preferences state (`PrefsState`) defined in `src/store/prefs/prefs.types.ts`. Default values—such as default font scales, dialog widths, themes (`appTheme`), and active story formats—are initialized via `src/store/prefs/defaults.ts`. 

Users modify these settings through the application preferences dialog (`src/dialogs/app-prefs.tsx`), which dispatches updates through `PrefsContext`. Themes and editor configurations update reactively across components.

```mermaid
graph TD
    Defaults["src/store/prefs/defaults.ts"] -->|initializes| PrefsState["src/store/prefs/prefs.types.ts"]
    PrefsState -->|managed by| PrefsContext["PrefsContext"]
    PrefsContext -->|rendered in| AppPrefsDialog["src/dialogs/app-prefs.tsx"]
    AppPrefsDialog -->|triggers| SetPref["setPref action"]
```

**Diagram: Preferences State Lifecycle**

Sources:
- [src/store/prefs/defaults.ts:1-36]()
- [src/store/prefs/prefs.types.ts:1-130]()
- [src/dialogs/app-prefs.tsx:1-119]()

For complete details on the state shape, default configurations, action types, and persistence layer, see [Preferences System](#5.1).

---

## Internationalization and Localization

Language selection and UI translation are managed using `i18next` configured inside `src/util/i18n.ts`. Translation strings are stored in JSON format under directories like `public/locales/en-US.json`, supporting localized UI labels across dialogs, toolbars, and menus.

```mermaid
graph TD
    LocalePref["prefs.locale"] -->|determines language| I18nInstance["src/util/i18n.ts"]
    I18nInstance -->|fetches via HttpBackend| LocaleJSON["public/locales/en-US.json"]
    LocaleJSON -->|translates| UIComponents["React Components"]
```

**Diagram: Localization Pipeline**

Sources:
- [src/util/i18n.ts:1-21]()
- [public/locales/en-US.json:1-58]()

For complete details on supported locales, fallback rules, and translation loading, see [Internationalization](#5.2).

---

# Page: Preferences System

# Preferences System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug-report.yml
- EXTENDING.md
- docs/en/src/customizing/advanced.md
- docs/en/src/customizing/index.md
- docs/en/src/customizing/preferences.md
- public/locales/en-US.json
- src/dialogs/__tests__/app-prefs.test.tsx
- src/dialogs/app-prefs.css
- src/dialogs/app-prefs.tsx
- src/dialogs/passage-edit/__tests__/story-format-toolbar.test.tsx
- src/dialogs/passage-edit/story-format-toolbar.css
- src/dialogs/passage-edit/story-format-toolbar.tsx
- src/electron/main-process/user-css.ts
- src/routes/index.tsx
- src/store/__tests__/state-loader.test.tsx
- src/store/__tests__/theme-setter.test.tsx
- src/store/prefs/__tests__/reducer.test.ts
- src/store/prefs/defaults.ts
- src/store/prefs/prefs.types.ts
- src/store/prefs/reducer.ts
- src/store/state-loader.tsx
- src/store/story-formats/__tests__/getters.test.ts
- src/store/story-formats/getters.ts
- src/store/story-formats/index.ts
- src/store/story-formats/story-formats.types.ts
- src/store/theme-setter.tsx
- src/test-util/fakes.ts
- src/util/__tests__/locales.test.ts
- src/util/i18n.ts

</details>



The Preferences System in Twine is responsible for managing user-configurable settings across the application. It handles storage, retrieval, and modification of preferences such as UI theme, editor fonts, language settings, and other customization options. This document outlines the architecture, components, and usage of the Preferences System.

## Architecture

The Preferences System uses a React Context-based approach for state management, combined with a persistence layer for saving preferences between sessions.

```mermaid
graph TD
    User["User"] -->|"Interacts with"| UI["AppPrefsDialog"]
    UI -->|"Dispatches"| Actions["setPref Action"]
    Actions -->|"Updates"| Context["PrefsContext"]
    Context -->|"Provides"| State["PrefsState"]
    Context -->|"Save/Load"| Storage["Persistence Layer"]
    Storage -->|"Web Version"| LocalStorage["Browser Storage"]
    Storage -->|"Desktop Version"| FileSystem["Electron File System"]
```

Sources: [src/store/prefs/prefs.types.ts](), [src/dialogs/app-prefs.tsx]()

### State Structure

The preferences state (`PrefsState`) is defined as a TypeScript interface containing all user-configurable settings:

```mermaid
graph TD
    PrefsState["PrefsState"] --> Appearance["Appearance Settings"]
    PrefsState --> Editor["Editor Settings"]
    PrefsState --> StoryFormat["Story Format Settings"]
    PrefsState --> StoryList["Story List Settings"]
    
    Appearance --> appTheme["appTheme: 'dark' | 'light' | 'system'"]
    Appearance --> dialogWidth["dialogWidth: number"]
    Appearance --> locale["locale: string"]
    
    Editor --> codeEditorFontFamily["codeEditorFontFamily: string"]
    Editor --> codeEditorFontScale["codeEditorFontScale: number"]
    Editor --> passageEditorFontFamily["passageEditorFontFamily: string"]
    Editor --> passageEditorFontScale["passageEditorFontScale: number"]
    Editor --> editorCursorBlinks["editorCursorBlinks: boolean"]
    Editor --> useCodeMirror["useCodeMirror: boolean"]
    
    StoryFormat --> storyFormat["storyFormat: {name: string; version: string}"]
    StoryFormat --> proofingFormat["proofingFormat: {name: string; version: string}"]
    StoryFormat --> storyFormatListFilter["storyFormatListFilter: string"]
    StoryFormat --> disabledStoryFormatEditorExtensions["disabledStoryFormatEditorExtensions: Array"]
    
    StoryList --> storyListSort["storyListSort: 'date' | 'name'"]
    StoryList --> storyListTagFilter["storyListTagFilter: string[]"]
    StoryList --> storyTagColors["storyTagColors: Record<string, Color>"]
```

Sources: [src/store/prefs/prefs.types.ts:20-123]()

### Actions

The Preferences System supports three types of actions defined in `PrefsAction`:

1. `init` - Initializes the preferences state with values (typically from persistent storage via `StateLoader`)
2. `update` - Updates a specific preference with a new value using `setPref`
3. `repair` - Repairs preferences, particularly related to story formats, ensuring they point to valid story formats

```typescript
type PrefsAction =
	| {type: 'init'; state: Partial<PrefsState>}
	| {
			type: 'update';
			name: keyof PrefsState;
			value:
				| boolean
				| number
				| string
				| string[]
				| {name: string; version: string}
				| {name: string; version: string}[]
				| Record<string, Color>;
	  }
	| {type: 'repair'; allFormats: StoryFormat[]};
```

Sources: [src/store/prefs/prefs.types.ts:4-18](), [src/store/state-loader.tsx:63-66]()

## Default Preferences

The system defines default values for all preferences in `defaults.ts`. These values are used when a user has not explicitly set a preference or when preferences are reset.

| Preference | Default Value | Description |
|------------|---------------|-------------|
| `appTheme` | `'system'` | Uses system theme by default |
| `codeEditorFontFamily` | `'var(--font-monospaced)'` | Default font for code editor |
| `passageEditorFontFamily` | `'var(--font-system)'` | Default font for passage editor |
| `locale` | Derived from browser | Uses browser's language setting |
| `storyFormat` | `{ name: 'Harlowe', version: '3.3.9' }` | Default story format |
| `proofingFormat` | `{ name: 'Paperthin', version: '1.0.0' }` | Default proofing format |
| `useCodeMirror` | `true` | Enhanced editors enabled by default |

Sources: [src/store/prefs/defaults.ts:1-36]()

## Preferences UI

The main interface for modifying preferences is the `AppPrefsDialog` component, which renders controls for all user-configurable settings.

```mermaid
graph TD
    AppPrefsDialog["AppPrefsDialog"] --> Theme["Theme Selection"]
    AppPrefsDialog --> Language["Language Selection"]
    AppPrefsDialog --> DialogWidth["Dialog Width"]
    AppPrefsDialog --> EditorOptions["Editor Options"]
    AppPrefsDialog --> FontSettings["Font Settings"]
    
    Theme -->|"Uses"| TextSelect["TextSelect Component"]
    Language -->|"Uses"| TextSelect
    DialogWidth -->|"Uses"| TextSelect
    EditorOptions -->|"Uses"| CheckboxButton["CheckboxButton Component"]
    FontSettings -->|"Uses"| FontSelect["FontSelect Component"]
    
    TextSelect -->|"Dispatches"| setPref["setPref Action"]
    CheckboxButton -->|"Dispatches"| setPref
    FontSelect -->|"Dispatches"| setPref
```

Sources: [src/dialogs/app-prefs.tsx:1-118]()

### Preference Interactions

Some preferences have interactive constraints handled within event handlers. For example, when disabling CodeMirror (`useCodeMirror`), cursor blinking (`editorCursorBlinks`) is forced to `true` because plain text editing fields do not support custom cursor blink control via CodeMirror extensions:

```typescript
function handleUseCodeMirrorChange(value: boolean) {
	dispatch(setPref('useCodeMirror', value));

	// If we're disabling CodeMirror, force cursor blinking on because we no longer control it.

	if (!value) {
		dispatch(setPref('editorCursorBlinks', true));
	}
}
```

Sources: [src/dialogs/app-prefs.tsx:18-26]()

## Persistence and State Loading

Preferences are loaded at application startup via the `StateLoader` component, which fetches state from the persistence layer and dispatches an `init` action followed by a `repair` action:

```mermaid
graph TD
    StateLoader["StateLoader"] -->|"Loads Prefs"| Persistence["usePersistence"]
    Persistence -->|"Init State"| PrefsDispatch["prefsDispatch({type: 'init'})"]
    PrefsDispatch -->|"Repair State"| Repair["prefsDispatch({type: 'repair', allFormats})"]
    Repair -->|"Ready"| App["Render Children"]
```

Sources: [src/store/state-loader.tsx:28-67]()

## Using the Preferences System

To access and modify preferences in React components:

1. Import the preferences context hook and action creator:
   ```typescript
   import { setPref, usePrefsContext } from '../store/prefs';
   ```

2. Use the context hook to access preferences and the dispatch function:
   ```typescript
   const { dispatch, prefs } = usePrefsContext();
   ```

3. Access preference values from the `prefs` object:
   ```typescript
   const currentTheme = prefs.appTheme;
   ```

4. Update preferences using the `setPref` action creator:
   ```typescript
   dispatch(setPref('appTheme', 'dark'));
   ```

Sources: [src/dialogs/app-prefs.tsx:8-15]()

## Internationalization Support

The Preferences System integrates with i18next to provide localized UI text. Preference names and descriptions in `AppPrefsDialog` are translated using the `useTranslation` hook:

```typescript
const { t } = useTranslation();
```

Text labels for preference options are retrieved using translation keys:

```typescript
<TextSelect
	onChange={e => dispatch(setPref('appTheme', e.target.value))}
	options={[
		{label: t('dialogs.appPrefs.themeSystem'), value: 'system'},
		{label: t('dialogs.appPrefs.themeLight'), value: 'light'},
		{label: t('dialogs.appPrefs.themeDark'), value: 'dark'}
	]}
	value={prefs.appTheme}
>
	{t('dialogs.appPrefs.theme')}
</TextSelect>
```

Sources: [src/dialogs/app-prefs.tsx:15-56]()

## Theme Setter

The application applies the computed theme based on `appTheme` (`light`, `dark`, or `system`) via `useComputedTheme` and the theme setter component/hook, observing system preference media queries when set to `system`.

Sources: [src/store/prefs/use-computed-theme.tsx](), [src/store/theme-setter.tsx]()

## Summary

The Preferences System provides a flexible, type-safe mechanism to manage user settings across Twine. It handles state initialization, persistence, UI rendering via `AppPrefsDialog`, and format validation through reducers and action dispatchers.

Sources: [src/store/prefs/prefs.types.ts](), [src/store/prefs/defaults.ts](), [src/dialogs/app-prefs.tsx]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- public/locales/ca.json
- public/locales/cs.json
- public/locales/da.json
- public/locales/de.json
- public/locales/es.json
- public/locales/fi.json
- public/locales/fr.json
- public/locales/it.json
- public/locales/ja.json
- public/locales/ko.json
- public/locales/ms.json
- public/locales/nb.json
- public/locales/nl.json
- public/locales/pl.json
- public/locales/pt-BR.json
- public/locales/pt-PT.json
- public/locales/ru.json
- public/locales/tr.json
- public/locales/uk.json
- public/locales/zh-CN.json
- src/__mocks__/i18next.ts
- src/dialogs/about-twine/credits.json
- src/electron/main-process/__tests__/locales.test.ts
- src/electron/main-process/index.ts
- src/electron/main-process/locales.ts
- src/util/locales.ts

</details>



This document describes the internationalization (i18n) system in Twine, which allows the application to display its user interface in multiple languages across both web and desktop versions.

## Overview

Twine uses the `i18next` library for internationalization. Users select their preferred language through application preferences, and the system dynamically loads and applies the corresponding translations.

```mermaid
graph TD
    User["User"] --> |"selects language in"| Preferences["Preferences UI"]
    Preferences --> |"stores setting in"| PrefsSystem["Prefs System"]
    
    PrefsSystem --> |"provides locale to"| I18nInstance["i18n Instance"]
    
    I18nextLib["i18next Library"] --> |"powers"| I18nInstance
    LocaleFiles["Locale JSON Files"] --> |"loaded into"| I18nInstance
    
    I18nInstance --> |"provides translations to"| UIComponents["UI Components"]
    
    subgraph "Supported Locales"
        EnUS["en-us"]
        De["de"]
        ZhCN["zh-cn"]
        OtherLocales["Other Locales..."]
    end
    
    EnUS & De & ZhCN & OtherLocales --> LocaleFiles
```

Sources:
- [src/util/locales.ts:5-31]()
- [src/electron/main-process/locales.ts:2-68]()
- [public/locales/de.json:1-10]()
- [public/locales/zh-CN.json:1-10]()

## Supported Languages

Twine supports the following ISO 639-1 locale codes:

| Code    | Language Name         |
|---------|------------------------|
| ca      | Català                |
| cs      | Čeština               |
| da      | Dansk                 |
| de      | Deutsch               |
| en-us   | English               |
| es      | Castellano            |
| fi      | Suomi                 |
| fr      | Français              |
| it      | Italiano              |
| ko      | 한국어                |
| ms      | Bahasa Melayu         |
| nb      | Norsk bokmål          |
| nl      | Nederlands            |
| pl      | Polski                |
| pt-br   | Português Brasileiro  |
| pt-pt   | Português             |
| ru      | русский               |
| sv      | Svenska               |
| tr      | Türkçe                |
| uk      | Українська            |
| zh-cn   | 中文(简体)            |

Sources:
- [src/util/locales.ts:5-31]()
- [src/electron/main-process/locales.ts:2-24]()

## Architecture

The internationalization architecture differs between web and desktop targets while utilizing shared translation files and the `i18next` library instance.

```mermaid
flowchart TD
    subgraph "Web App Implementation"
        WebI18n["i18n instance"] --> WebInit["Initialize with HTTP backend"]
        WebInit --> WebLoad["Load translations via HTTP"]
    end
    
    subgraph "Desktop App Implementation"
        ElectronI18n["i18n instance"] --> ElectronInit["Initialize with bundled translations"]
        ElectronInit --> LoadPrefs["Load user preferences via loadPrefs"]
        LoadPrefs --> ApplyLanguage["Apply selected language via changeLanguage"]
    end
    
    subgraph "Common Components"
        TranslationFiles["Translation JSON files"]
        I18nextLib["i18next library"]
        UIComponents["UI components"]
    end
    
    TranslationFiles --> WebLoad
    TranslationFiles --> ElectronInit
    I18nextLib --> WebI18n
    I18nextLib --> ElectronI18n
    WebI18n --> UIComponents
    ElectronI18n --> UIComponents
```

Sources:
- [src/electron/main-process/locales.ts:27-79]()

### Web Application

In the web version, dynamic loading is handled via `i18next-http-backend` pointing to the `public/locales/` directory.

Sources:
- [src/electron/main-process/locales.ts:2-24]()

### Desktop Application

In the desktop (Electron) version, translation bundles are statically imported and registered via `i18n.addResourceBundle` inside `src/electron/main-process/locales.ts`.

```typescript
export async function initLocales() {
	i18n.init({
		fallbackLng: 'en-us',
		interpolation: {
			escapeValue: false
		},
		load: 'currentOnly'
	});
	i18n.addResourceBundle('ca', 'translation', ca);
	// ...
}
```

Sources:
- [src/electron/main-process/locales.ts:29-68]()

## Locale Selection and Fallbacks

When starting, the application retrieves the locale preference via `loadPrefs()` [src/electron/main-process/locales.ts:72-75](). If unavailable, it defaults to `en-us`.

The `closestAppLocale` function handles fuzzy matching for locale codes:

```mermaid
flowchart TD
    Start["code input"] --> ExactMatch{"Exact match in supported locales?"}
    ExactMatch -->|"Yes"| UseExact["Return exact code"]
    ExactMatch -->|"No"| HasHyphen{"Contains hyphen?"}
    HasHyphen -->|"Yes"| ExtractBase["Extract base language code"]
    ExtractBase --> FindRough{"Find matching locale"}
    FindRough -->|"Found"| UseRough["Return matched locale code"]
    FindRough -->|"Not found"| Fallback["Return 'en-us'"]
    HasHyphen -->|"No"| Fallback
```

Sources:
- [src/util/locales.ts:38-55]()

## Translation Files Structure

JSON translation files reside in `public/locales/` and share a hierarchical key structure (`colors`, `common`, `components`, `dialogs`).

```mermaid
graph TD
    Root["Translation JSON"] --> Colors["colors"]
    Root --> Common["common"]
    Root --> Components["components"]
    Root --> Dialogs["dialogs"]
    Colors --> ColorValues["none, red, blue, etc."]
    Common --> CommonValues["add, cancel, edit, etc."]
    Components --> ComponentValues["passageCard, fontSelect, etc."]
    Dialogs --> DialogValues["aboutTwine, appPrefs, etc."]
```

Sources:
- [public/locales/de.json:1-181]()
- [public/locales/zh-CN.json:1-180]()

## Internationalization in Code

UI components use the `useTranslation` hook from `react-i18next` to invoke the `t` translation function with hierarchical keys:

```jsx
const {t} = useTranslation();
t('common.ok')
```

Sources:
- [src/electron/main-process/locales.ts:27-79]()

## Testing Internationalization

During automated tests, `src/__mocks__/i18next.ts` replaces the standard `i18next` implementation, providing stubbed functions like `t: (value: string) => value`.

Sources:
- [src/__mocks__/i18next.ts:1-21]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- electron-builder.config.js
- icons/app-preview-no-padding.ico
- icons/app-preview-no-padding.png
- icons/app-release-no-padding.ico
- icons/app-release-no-padding.png
- package-lock.json
- package.json

</details>



This page provides a high-level overview of the build and deployment processes for Twine, covering both the standalone web application and the desktop application packaged via Electron. Twine's build system compiles TypeScript, bundles code using Vite and `electron-builder`, and automates distribution through GitHub Actions.

For detailed technical specifics regarding Vite, TypeScript web builds, Electron compilation, packaging, notarization, and `vite.config.mts`, see [Build Process](#6.1). For details on the automated CI/CD workflows, Jest, ESLint, Playwright testing, and documentation publishing, see [CI/CD Pipeline](#6.2).

Sources: [package.json:115-135](), [README.md:35-68]()

## Build Process Overview

The build process is orchestrated through scripts defined in `package.json` [package.json:115-135](). It clears previous build outputs, compiles the renderer (web) and main (Electron) processes in parallel or series, bundles artifacts using `electron-builder`, and packages web assets into distribution archives.

**Twine Build Pipeline**

```mermaid
graph TB
    Root["npm run build"] --> Clean["clean: rimraf dist electron-build"]
    Clean --> BuildElectron["build:electron"]
    BuildElectron --> BuildWeb["build:web: tsc && vite build"]
    BuildElectron --> BuildElectronMain["build:electron-main: tsc --project tsconfig.electron.json"]
    BuildWeb --> PostBuildWeb["postbuild:web: cpy & cross-replace zip"]
    BuildWeb --> BuildElectronBundle["build:electron-bundle: electron-builder"]
    BuildElectronMain --> BuildElectronBundle
    BuildElectronBundle --> Artifacts["Distributable Binaries in dist/electron/"]
    PostBuildWeb --> WebArtifacts["Web Archive in dist/"]
```

The process begins by removing legacy output directories (`dist` and `electron-build`) using `rimraf` [package.json:123](). The web application is built via `build:web` [package.json:118]() utilizing TypeScript (`tsc`) and Vite (`vite build`), generating static assets that are subsequently archived or copied into the Electron renderer structure via `postbuild:web` [package.json:119](). Concurrently, the desktop main process is compiled via `build:electron-main` [package.json:121](). Finally, `electron-builder` packages the application bundles based on rules configured in `electron-builder.config.js` [electron-builder.config.js:8-91]().

For detailed information on configuration parameters, Vite plugins, and compilation flags, see [Build Process](#6.1).

Sources: [package.json:115-135](), [electron-builder.config.js:8-91]()

## Deployment Pipeline and CI/CD

Twine uses GitHub Actions to automate continuous integration checks, test suites, documentation publishing, and binary releases. When a version tag is pushed, the release workflow builds platform-specific binaries for macOS, Windows, and Linux, handles macOS notarization via `afterSign` hooks in `electron-builder.config.js` [electron-builder.config.js:9-48](), and drafts a GitHub release.

**Twine Deployment Pipeline**

```mermaid
graph TB
    TagPush["Git Tag Push"] --> GHWorkflow["GitHub Actions Workflow"]
    GHWorkflow --> RunTests["npm test / Playwright / ESLint"]
    RunTests --> RunBuild["npm run build"]
    RunBuild --> Notarization["macOS notarization: afterSign"]
    Notarization --> CreateRelease["Draft GitHub Release"]
    CreateRelease --> Publish["Manual Publication to twinery.org & GitHub"]
```

In addition to release bundling, the CI pipeline enforces code standards and validates functionality through automated workflows encompassing unit tests (`jest`), accessibility tests (`jest-axe`), end-to-end tests (`playwright`), linting (`eslint`), and documentation generation (`mdbook`) [package.json:116-132]().

For detailed information on the specific workflow files, environment variables, and release triggers, see [CI/CD Pipeline](#6.2).

Sources: [package.json:116-132](), [electron-builder.config.js:9-48](), [README.md:46-68]()

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- electron-builder.config.js
- icons/app-preview-no-padding.ico
- icons/app-preview-no-padding.png
- icons/app-release-no-padding.ico
- icons/app-release-no-padding.png
- package-lock.json
- package.json
- src/util/__tests__/app-info.test.ts
- src/util/__tests__/svg.test.ts
- src/util/app-info.ts
- vite.config.mts

</details>



This document explains how Twine's source code is transformed into distributable web and desktop applications. It covers the build tools, configuration files like `vite.config.mts` and `electron-builder.config.js`, compilation steps, packaging, and notarization workflows. For information about the continuous integration and deployment pipeline, see [CI/CD Pipeline](#6.2).

## Overview & Build Workflow

The Twine build system compiles and packages the application into two primary forms:
1. A web application that runs in modern browsers, bundled via Vite.
2. A desktop application built with Electron for Windows, macOS, and Linux, packaged via `electron-builder`.

Sources: [package.json:115-132](), [README.md:36-52]()

Title: Build Execution and Code Entity Mapping

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        cleanStep["Clean Output Directories"]
        webBuild["Web Application Build"]
        electronMain["Electron Main Process Build"]
        electronBundle["Electron Packaging"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        pkgClean["package.json: clean script"]
        pkgWeb["package.json: build:web script"]
        viteCfg["vite.config.mts: defineConfig"]
        pkgMain["package.json: build:electron-main script"]
        pkgBundle["package.json: build:electron-bundle script"]
        ebCfg["electron-builder.config.js: module.exports"]
    end

    cleanStep --> pkgClean
    webBuild --> pkgWeb
    pkgWeb --> viteCfg
    electronMain --> pkgMain
    electronBundle --> pkgBundle
    pkgBundle --> ebCfg
```

Sources: [package.json:115-135](), [vite.config.mts:1-60](), [electron-builder.config.js:1-91]()

## Web Application Configuration (`vite.config.mts`)

The web build relies heavily on Vite, configured in `vite.config.mts`. Vite handles bundling, TypeScript integration via plugins, React support, PWA asset generation, and environment variable injection [vite.config.mts:1-60]().

Key configuration aspects within `vite.config.mts`:
- **Base Path:** Set to `./` so assets resolve correctly in relative environments [vite.config.mts:10-10]().
- **Output Directory:** Directed to `dist/web` [vite.config.mts:11-12]().
- **Environment Injection:** Injects `process.env.VITE_APP_NAME` and `process.env.VITE_APP_VERSION` from `package.json` into the application runtime, consumed via helpers like `getAppInfo()` [vite.config.mts:15-20](), [src/util/app-info.ts:1-15]().
- **Plugins:** Uses `@vitejs/plugin-react` [vite.config.mts:33-33](), `vite-plugin-checker` for ESLint/TypeScript linting overlay [vite.config.mts:22-28](), `vite-plugin-node-polyfills` for CodeMirror globals [vite.config.mts:29-32](), and `vite-plugin-pwa` for progressive web app features [vite.config.mts:34-55]().

Sources: [vite.config.mts:1-60](), [src/util/app-info.ts:1-15]()

## Build Process Steps & Script Implementation

This diagram details the sequence and parallel execution of build tasks defined in `package.json`:

```mermaid
graph TD
    buildCommand["npm run build"] --> cleanScript["run-s clean"]
    cleanScript --> buildElectron["build:electron script"]
    
    buildElectron --> parallelTasks["npm-run-all --parallel"]
    parallelTasks --> buildWeb["build:web"]
    parallelTasks --> buildElectronMain["build:electron-main"]
    
    buildWeb --> tscWeb["tsc (TypeScript Check)"]
    tscWeb --> viteBuild["vite build"]
    viteBuild --> postBuildWeb["postbuild:web script"]
    
    buildElectronMain --> tscMain["tsc --project tsconfig.electron.json"]
    
    postBuildWeb --> copyRenderer["cpy to electron-build/renderer"]
    postBuildWeb --> zipWeb["cross-replace zip web archive"]
    
    copyRenderer --> bundleSerial["build:electron-bundle"]
    tscMain --> bundleSerial
    
    bundleSerial --> electronBuilder["electron-builder --config electron-builder.config.js"]
```

Sources: [package.json:115-135]()

### 1. Cleaning
Removes previous build outputs (`dist/` and `electron-build/`) using `rimraf`:
```
npm run clean
```
Sources: [package.json:123-123]()

### 2. Web Application Build
```
npm run build:web
```
Executes TypeScript type-checking (`tsc`) followed by Vite bundling (`vite build`), outputting to `dist/web` [package.json:118-118](), [vite.config.mts:11-12](). The post-build script (`postbuild:web`) copies assets to `electron-build/renderer` and packages a web ZIP archive [package.json:119-119]().

Sources: [package.json:118-119]()

### 3. Electron Main Process Build
```
npm run build:electron-main
```
Compiles the Electron main process code utilizing `tsconfig.electron.json` [package.json:121-121]().

Sources: [package.json:121-121]()

### 4. Electron Bundling (`electron-builder.config.js`)
Packaging is handled by `electron-builder` using settings defined in `electron-builder.config.js` [electron-builder.config.js:1-91]().

Title: Electron Packaging and Code Entity Mapping

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        windowsPackaging["Windows NSIS Installer"]
        macosUniversal["macOS DMG Packaging"]
        linuxArchives["Linux ZIP Archives"]
        notarization["macOS Notarization"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        winConfig["electron-builder.config.js: win object"]
        macConfig["electron-builder.config.js: mac object"]
        linuxConfig["electron-builder.config.js: linux object"]
        afterSignHook["electron-builder.config.js: afterSign callback"]
    end

    windowsPackaging --> winConfig
    macosUniversal --> macConfig
    linuxArchives --> linuxConfig
    notarization --> afterSignHook
```

Sources: [electron-builder.config.js:1-91]()

## Platform-Specific Configurations

- **Windows:** Configured under the `win` key, producing an NSIS installer (`.exe`) with `x64` architecture support [electron-builder.config.js:86-90]().
- **macOS:** Configured under the `mac` key, producing a universal DMG installer [electron-builder.config.js:77-81](). Icons switch dynamically based on whether `pkg.version` indicates a preview release [electron-builder.config.js:5-6](), [electron-builder.config.js:79-79]().
- **Linux:** Configured under the `linux` key, generating ZIP archives for `arm64` and `x64` architectures [electron-builder.config.js:73-76]().

Sources: [electron-builder.config.js:5-6](), [electron-builder.config.js:73-90]()

## macOS Notarization Process

The notarization hook is executed in the `afterSign` callback defined in `electron-builder.config.js` [electron-builder.config.js:9-47](). It invokes `@electron/notarize` if all required Apple environment variables (`APPLE_APP_ID`, `APPLE_ID`, `APPLE_ID_PASSWORD`, `APPLE_TEAM_ID`) are present. If any variable is missing, notarization is safely skipped with a console notification [electron-builder.config.js:11-37](), [README.md:53-67]().

Sources: [electron-builder.config.js:9-47](), [README.md:53-67]()

## Build Commands Reference

| Command | Description |
|---------|-------------|
| `npm run build` | Full production build (web and desktop artifacts) [package.json:116-116]() |
| `npm run build:web` | Compile TypeScript and bundle web assets [package.json:118-119]() |
| `npm run build:electron` | Run parallel web/main compilation and bundle desktop app [package.json:120-122]() |
| `npm run clean` | Remove `dist` and `electron-build` directories [package.json:123-123]() |
| `npm start` | Start Vite development web server [package.json:126-126]() |
| `npm run start:electron` | Run Electron desktop app in development mode [package.json:128-129]() |

Sources: [package.json:116-132]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug-report.yml
- .github/workflows/create-release.yml
- .github/workflows/eslint.yml
- .github/workflows/jest.yml
- .github/workflows/playwright.yml
- .github/workflows/prettify-prs.yml
- .github/workflows/publish-docs.yml
- .gitignore
- .prettierignore
- LICENSE
- docs/en/src/customizing/advanced.md
- docs/en/src/customizing/index.md
- docs/en/src/customizing/preferences.md
- docs/en/src/editing-stories/selecting.md
- e2e/smoke-test.spec.ts
- playwright.config.ts
- src/electron/main-process/user-css.ts

</details>



This document details the Continuous Integration and Continuous Deployment (CI/CD) pipeline implemented for Twine using GitHub Actions. The pipeline automates testing, code formatting, linting, building, releasing, documentation publishing, and issue tracking templates. For information about the build process itself, see [Build Process](#6.1).

## Overview

Twine uses GitHub Actions to implement automated workflows for code quality assurance, formatting, and deployment. These workflows are defined in YAML files in the `.github/workflows/` directory and run automatically based on specific triggers such as pushing to branches, creating pull requests, or pushing tags.

```mermaid
flowchart TD
    subgraph "Twine CI/CD Pipeline"
        direction TB
        
        git[("Git Repository")] --> |"push to develop\nor pull request"| ci["CI Workflows"]
        git --> |"push tag\n(version format)"| cd["CD Workflows"]
        git --> |"push to main"| docs["Documentation\nPublishing"]
        
        subgraph "ci[CI Workflows]"
            tests["Jest Tests\n.github/workflows/jest.yml"]
            pw["Playwright Tests\n.github/workflows/playwright.yml"]
            lint["ESLint\n.github/workflows/eslint.yml"]
            prettier["Prettify PRs\n.github/workflows/prettify-prs.yml"]
            
            tests --> |"feedback"| git
            pw --> |"feedback"| git
            lint --> |"feedback"| git
            prettier --> |"auto-format"| git
        end
        
        subgraph "cd[CD Workflows]"
            release["create-release\n.github/workflows/create-release.yml"]
            
            release --> |"creates"| draft["Draft GitHub\nRelease"]
        end
        
        subgraph "docs[Documentation Publishing]"
            publishDocs["publish-docs\n.github/workflows/publish-docs.yml"]
            
            publishDocs --> |"deploys to"| twinery["twinery.org\nReference Site"]
        end
    end
```

Sources: [.github/workflows/create-release.yml:1-34](), [.github/workflows/playwright.yml:1-28](), [.github/workflows/jest.yml:1-21](), [.github/workflows/eslint.yml:1-21](), [.github/workflows/prettify-prs.yml:1-23](), [.github/workflows/publish-docs.yml:1-27]()

## CI Workflows

The Continuous Integration workflows run tests, code formatting, and quality checks whenever code is pushed to the `develop` branch or a pull request is created targeting the `develop` or `main` branches.

### Test Workflows

Twine employs two types of testing approaches, each defined in its own workflow file:

1. **Jest Tests** - Unit tests for individual components (`[.github/workflows/jest.yml:1-21]()`)
2. **Playwright Tests** - End-to-end smoke and functional tests (`[.github/workflows/playwright.yml:1-28]()`)

```mermaid
flowchart LR
    subgraph "Jest Workflow"
        jestCheckout["actions/checkout"] --> jestSetup["actions/setup-node"]
        jestSetup --> jestInstall["npm ci"]
        jestInstall --> jestTest["npm run test:coverage"]
    end
    
    subgraph "Playwright Workflow"
        pwCheckout["actions/checkout"] --> pwSetup["actions/setup-node"]
        pwSetup --> pwInstall["npm ci"]
        pwInstall --> pwBrowsers["npx playwright install"]
        pwBrowsers --> pwTest["npx playwright test"]
        pwTest --> pwArtifacts["upload-artifact@v4"]
    end
```

Sources: [.github/workflows/jest.yml:1-21](), [.github/workflows/playwright.yml:1-28]()

#### Jest Tests

The Jest workflow runs unit tests with coverage reporting [.github/workflows/jest.yml:21-21](). It is defined in [.github/workflows/jest.yml:1-21]() and triggered on pushes to `develop` and pull requests to `develop` or `main` [.github/workflows/jest.yml:3-7](). It runs on `ubuntu-latest` with Node.js 20 [.github/workflows/jest.yml:11-17]().

#### Playwright Tests

The Playwright workflow executes end-to-end browser tests [.github/workflows/playwright.yml:21-22](). It is defined in [.github/workflows/playwright.yml:1-28]() and triggers on pushes to `develop` and pull requests to `develop` or `main` [.github/workflows/playwright.yml:3-6](). Test reports are uploaded as GitHub Actions artifacts retained for 30 days [.github/workflows/playwright.yml:23-28]().

### Linting and Formatting Workflows

Code style and static analysis are enforced via ESLint and Prettier workflows.

```mermaid
flowchart TB
    subgraph "Linting and Formatting"
        esl["ESLint Workflow\n.github/workflows/eslint.yml"] --> |"npm run lint"| lintCheck["Checks Code Style"]
        pret["Prettify PRs Workflow\n.github/workflows/prettify-prs.yml"] --> |"creyD/prettier_action@v4.3"| formatCheck["Auto-formats PRs"]
    end
```

Sources: [.github/workflows/eslint.yml:1-21](), [.github/workflows/prettify-prs.yml:1-23]()

#### ESLint Workflow

Defined in [.github/workflows/eslint.yml:1-21](), the lint job runs on `ubuntu-latest` using Node.js 20 [.github/workflows/eslint.yml:11-17]() and executes `npm run lint` [.github/workflows/eslint.yml:20-21]() to catch static errors and style violations.

#### Prettify PRs Workflow

Defined in [.github/workflows/prettify-prs.yml:1-23](), this workflow triggers on pull requests targeting `develop` or via manual dispatch [.github/workflows/prettify-prs.yml:3-6](). It uses `creyD/prettier_action@v4.3` with `only_changed: true` to automatically format modified code files and commit changes back to the pull request branch [.github/workflows/prettify-prs.yml:19-23]().

## CD Workflows

The Continuous Deployment workflows handle automated GitHub releases and documentation publishing.

### Release Workflow

```mermaid
flowchart TD
    subgraph "create-release Workflow"
        direction TB
        trigger["Git Tag Push\n(version format)"] --> checkout["actions/checkout"]
        checkout --> setup["actions/setup-node"]
        setup --> install["npm install"]
        install --> test["npm run test"]
        test --> build["npm run build"]
        build --> release["softprops/action-gh-release@v1"]
        
        subgraph "Release Artifacts"
            mac["macOS DMG\n(.dmg)"]
            win["Windows Installer\n(.exe)"]
            linux["Linux Archive\n(.zip)"]
        end
        
        release --> mac & win & linux
    end
```

Sources: [.github/workflows/create-release.yml:1-34]()

The release workflow automatically creates a draft GitHub release whenever a tag matching semantic versioning `[0-9]+.[0-9]+.[0-9]+*` is pushed (excluding `2.3.*` legacy tags) [.github/workflows/create-release.yml:4-8](). Defined in [.github/workflows/create-release.yml:1-34](), it runs on `macos-latest` to support building and signing desktop application deliverables for macOS, Windows, and Linux [.github/workflows/create-release.yml:11-12]().

Key build artifacts attached to the draft release include:
- `dist/electron/twine-*.dmg` [.github/workflows/create-release.yml:30-30]()
- `dist/electron/twine-*.exe` [.github/workflows/create-release.yml:31-31]()
- `dist/electron/twine-*.zip` [.github/workflows/create-release.yml:32-32]()

### Documentation Publishing Workflow

The documentation publishing workflow deploys the mdBook user reference to twinery.org via rsync. It is defined in [.github/workflows/publish-docs.yml:1-27]() and triggered on pushes to the `main` branch or manual dispatch [.github/workflows/publish-docs.yml:3-6]().

Key steps:
1. Runs on `ubuntu-latest` [.github/workflows/publish-docs.yml:9-10]()
2. Checks out repository code [.github/workflows/publish-docs.yml:12-12]()
3. Sets up mdBook using `peaceiris/actions-mdbook@v1` [.github/workflows/publish-docs.yml:13-15]()
4. Builds documentation under `docs/en` via `mdbook build` [.github/workflows/publish-docs.yml:16-17]()
5. Securely connects and pushes output files to `twinery.org:/var/www/html/reference/en` using an SSH private key stored in repository secrets [.github/workflows/publish-docs.yml:19-27]()

## Issue and PR Templates

Twine provides structured issue templates to streamline bug reporting and feature requests. 

- **Bug Report Template**: Located at [.github/ISSUE_TEMPLATE/bug-report.yml:1-98](), this template prompts contributors and users for:
  - Clear bug descriptions [.github/ISSUE_TEMPLATE/bug-report.yml:18-24]()
  - Steps to reproduce [.github/ISSUE_TEMPLATE/bug-report.yml:25-31]()
  - Expected behavior [.github/ISSUE_TEMPLATE/bug-report.yml:32-38]()
  - Twine version number [.github/ISSUE_TEMPLATE/bug-report.yml:44-50]()
  - Target app environment (Web or Desktop) [.github/ISSUE_TEMPLATE/bug-report.yml:51-59]()
  - Operating system and browser dropdowns [.github/ISSUE_TEMPLATE/bug-report.yml:60-86]()
  - Presubmission checklists regarding search, story format verification, and code of conduct [.github/ISSUE_TEMPLATE/bug-report.yml:87-98]()

Sources: [.github/ISSUE_TEMPLATE/bug-report.yml:1-98]()

## CI/CD Environment Configuration

The pipeline relies on GitHub Secrets and specific runner configurations.

```mermaid
flowchart TD
    subgraph "CI/CD Environment Configuration"
        secrets["GitHub Secrets"] --> token["GITHUB_TOKEN"]
        secrets --> rsyncKey["TWINERY_RSYNC_PRIVATE_KEY"]
        
        config["Workflow Configurations"] --> node["Node.js 20"]
        config --> runners["Runners\n(macOS, Ubuntu)"]
        config --> caching["NPM Cache"]
    end
```

Sources: [.github/workflows/create-release.yml:1-34](), [.github/workflows/publish-docs.yml:1-27]()

### GitHub Secrets

- `GITHUB_TOKEN`: Automatically supplied by GitHub Actions for repository interactions [.github/workflows/create-release.yml:33-34]()
- `TWINERY_RSYNC_PRIVATE_KEY`: Private SSH key used to sync documentation updates to `twinery.org` [.github/workflows/publish-docs.yml:21-27]()

### Runner Environments

- **Release Workflow**: Uses `macos-latest` to ensure compatibility with macOS packaging and code signing requirements [.github/workflows/create-release.yml:11-12]().
- **Test, Lint, Prettify, and Documentation Workflows**: Use `ubuntu-latest` runners for rapid execution and cost efficiency [.github/workflows/jest.yml:11-11](), [.github/workflows/playwright.yml:10-10](), [.github/workflows/eslint.yml:11-11](), [.github/workflows/prettify-prs.yml:10-10](), [.github/workflows/publish-docs.yml:10-10]().

## Integration with Development Workflow

```mermaid
flowchart TB
    subgraph "Development Workflow and CI/CD Integration"
        dev["Developer\nLocal Environment"] --> |"commit & push"| feature["Feature Branch"]
        feature --> |"create PR"| pr["Pull Request"]
        
        pr --> |"triggers"| ciChecks["CI Checks\n(Jest, Playwright, ESLint, Prettier)"]
        ciChecks --> |"pass"| merge["Merge to develop"]
        
        merge --> |"ready for release"| tag["Create Version Tag"]
        tag --> |"triggers"| release["Release Workflow"]
        release --> |"creates"| draft["Draft GitHub Release"]
        
        merge --> |"merged to"| main["main Branch"]
        main --> |"triggers"| docs["Documentation Publishing"]
    end
```

Sources: [.github/workflows/create-release.yml:1-34](), [.github/workflows/playwright.yml:1-28](), [.github/workflows/jest.yml:1-21](), [.github/workflows/eslint.yml:1-21](), [.github/workflows/prettify-prs.yml:1-23](), [.github/workflows/publish-docs.yml:1-27]()

The CI/CD pipeline supports the software development lifecycle through these phases:
1. **Development & Pull Requests**: Developers push to feature branches and open pull requests against `develop`. The Prettify, ESLint, Jest, and Playwright workflows run automatically.
2. **Merging**: Once checks pass and code is reviewed, PRs merge into `develop`.
3. **Releasing**: Pushing a semantic version tag triggers `.github/workflows/create-release.yml`, generating installers for all major platforms.
4. **Documentation**: Merging changes to `main` triggers `.github/workflows/publish-docs.yml`, updating the reference site.

## File Structure

| File Path | Purpose |
|---|---|
| [.github/workflows/create-release.yml]() | Draft release automation for desktop targets |
| [.github/workflows/jest.yml]() | Unit test execution and code coverage |
| [.github/workflows/playwright.yml]() | End-to-end browser integration tests |
| [.github/workflows/eslint.yml]() | Static code analysis and linting |
| [.github/workflows/prettify-prs.yml]() | Automatic code formatting for pull requests |
| [.github/workflows/publish-docs.yml]() | mdBook build and rsync deployment to `twinery.org` |
| [.github/ISSUE_TEMPLATE/bug-report.yml]() | Structured bug reporting questionnaire |

Sources: [.github/workflows/create-release.yml](), [.github/workflows/playwright.yml](), [.github/workflows/jest.yml](), [.github/workflows/eslint.yml](), [.github/workflows/prettify-prs.yml](), [.github/workflows/publish-docs.yml](), [.github/ISSUE_TEMPLATE/bug-report.yml]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/config.yml
- .github/ISSUE_TEMPLATE/feature-request.yml
- .github/pull_request_template.md
- CODE_OF_CONDUCT.md
- CONTRIBUTING.md
- DESIGN_GOALS.md
- src/routes/story-test/__tests__/story-test-route.test.tsx

</details>



This guide provides high-level information for developers who want to contribute to or modify the Twine codebase. Twine is a web-native application built with React, TypeScript, and Electron [DESIGN_GOALS.md:78-96](). All code contributions are guided by specific design goals focusing on accessibility, simplicity, and being web-native [DESIGN_GOALS.md:1-119](), as well as strict contribution conventions [CONTRIBUTING.md:1-116](). 

For detailed, granular information, please explore the child pages:
- [Setting Up Development Environment](#7.1) — Instructions for environment setup, prerequisites, and contribution conventions.
- [Testing](#7.2) — Comprehensive guide to Jest unit tests, accessibility checks, and Playwright e2e smoke tests.
- [Extending Twine](#7.3) — Documentation on story format editor extensions, CodeMirror integrations, and custom styles.

```mermaid
graph TD
    DevGuide["Development Guide"] --> Setup["Setting Up Development Environment (#7.1)"]
    DevGuide --> Testing["Testing (#7.2)"]
    DevGuide --> Extending["Extending Twine (#7.3)"]
    
    Setup --> Prereqs["Node.js and npm Requirements"]
    Setup --> Conventions["Code Practices and Workflow"]
    
    Testing --> Unit["Jest Unit Tests & jest-axe"]
    Testing --> E2E["Playwright Smoke Tests"]
    
    Extending --> Formats["Story Format Extensions"]
    Extending --> CodeMirror["CodeMirror Modes & Toolbars"]
```
Sources: [CONTRIBUTING.md:1-116](), [DESIGN_GOALS.md:1-119]()

---

## 7.1. Setting Up Development Environment

Setting up a local development environment for Twine involves cloning the repository, installing dependencies via `npm install`, and running development servers for either the web or desktop (Electron) targets. Developers must familiarize themselves with Twine's core design goals, which prioritize beginners, accessibility, and web-native parity [DESIGN_GOALS.md:1-119]().

Code contributions must adhere to strict guidelines: all data modifications should route through stores under `src/store`, components under `src/components` should be controlled and receive values via props rather than direct store lookups, and code style must pass ESLint and Prettier checks [CONTRIBUTING.md:64-93](). 

For full instructions, environment configurations, and contribution workflows, see [Setting Up Development Environment](#7.1).

```mermaid
graph TD
    subgraph "Code Entity Space"
        StoreDir["src/store/"]
        ComponentDir["src/components/"]
        UtilDir["src/util/"]
        ElectronDir["src/electron/"]
    end
    
    subgraph "Natural Language Space"
        StateManagement["Data State & Actions"] --> StoreDir
        UIComponents["Controlled UI Components"] --> ComponentDir
        BusinessLogic["Business Logic & Parsers"] --> UtilDir
        DesktopShell["Desktop Main & Renderer"] --> ElectronDir
    end
```
Sources: [CONTRIBUTING.md:1-116](), [DESIGN_GOALS.md:1-119]()

---

## 7.2. Testing

Twine relies on a robust testing pyramid to ensure code quality, regression prevention, and basic accessibility compliance. Unit tests are implemented using Jest and React Testing Library, incorporating `jest-axe` for baseline accessibility checks on UI components [CONTRIBUTING.md:48-55](). Specialized test utilities like `<FakeStateProvider>` and mock stores located in `src/__mocks__` allow developers to inspect state transitions without manual wiring [CONTRIBUTING.md:56-58]().

End-to-end (E2E) testing is handled via Playwright, simulating complete user journeys and smoke tests across web and desktop workflows. Test coverage reports can be generated locally to verify that features are thoroughly tested [CONTRIBUTING.md:48-51]().

For detailed test execution commands, mock structures, and accessibility standards, see [Testing](#7.2).

```mermaid
graph LR
    TestRunner["Test Runner"] --> Jest["Jest Unit Tests"]
    TestRunner --> Playwright["Playwright E2E Tests"]
    
    Jest --> Axe["jest-axe Accessibility"]
    Jest --> ComponentTests["Component & Store Tests"]
    
    Playwright --> SmokeTests["Smoke & Integration Flows"]
```
Sources: [CONTRIBUTING.md:48-58](), [src/routes/story-test/__tests__/story-test-route.test.tsx:1-70]()

---

## 7.3. Extending Twine

Twine supports extensibility through custom story formats, editor integrations, and user-defined stylesheets. Story format editor extensions allow third-party formats to integrate deeply into Twine's UI ecosystem. CodeMirror integration provides custom modes, syntax highlighting, and toolbar extensions for passage editing.

Developers can also configure reference parsers and apply user CSS to customize the authoring environment. These extension mechanisms are documented extensively to help developers build compatible additions.

For complete documentation on extending story formats, CodeMirror modes, and toolbars, see [Extending Twine](#7.3).

```mermaid
graph TD
    subgraph "Extension Architecture"
        TwineCore["Twine Core Application"] --> StoryFormats["Story Formats Store"]
        TwineCore --> CodeMirrorEditor["CodeMirror Passage Editor"]
        TwineCore --> UserStyles["User CSS & Themes"]
        
        StoryFormats --> FormatExtensions["Format Editor Extensions"]
        CodeMirrorEditor --> CustomModes["Custom Syntaxes & Toolbars"]
    end
```
Sources: [CONTRIBUTING.md:1-116](), [DESIGN_GOALS.md:1-119]()

---

# Page: Setting Up Development Environment

# Setting Up Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/config.yml
- .github/ISSUE_TEMPLATE/feature-request.yml
- .github/pull_request_template.md
- CODE_OF_CONDUCT.md
- CONTRIBUTING.md
- DESIGN_GOALS.md
- README.md
- electron-builder.config.js
- icons/app-preview-no-padding.ico
- icons/app-preview-no-padding.png
- icons/app-release-no-padding.ico
- icons/app-release-no-padding.png
- package-lock.json
- package.json
- src/routes/story-test/__tests__/story-test-route.test.tsx

</details>



This page provides technical instructions for setting up a development environment for Twine, covering prerequisites, repository structure, the local development workflow for both web and Electron targets, and the build/distribution pipeline. For testing specifics, see [Testing](#7.2).

## Prerequisites

To work on the Twine codebase, your environment must satisfy the Node and package manager versions specified in `package.json`:

| Requirement | Version | Code Entity / Context | Sources |
|-------------|---------|-----------------------|---------|
| Node.js     | `packages.engines.node` (≥ 20) | Runtime environment | `[package.json:12-15]()` |
| npm         | `packages.engines.npm` (≥ 10) | Package manager | `[package.json:12-15]()` |
| Git         | Recent | Source control | `[README.md:26-28]()` |

Sources: `[package.json:12-15]()`, `[README.md:26-28]()`

## Getting the Source Code and Project Structure

Clone the repository and install dependencies:

```bash
git clone https://github.com/klembot/twinejs.git
cd twinejs
npm install
```

### Project Architecture & Directory Mapping

The following diagram maps high-level directory components to their corresponding codebase paths and entities:

```mermaid
graph TD
    Root["Root Directory"] --> Src["src/"]
    Root --> Public["public/"]
    Root --> Electron["src/electron/"]
    Root --> Config["package.json & Configs"]

    Src --> Components["src/components/"]
    Src --> Routes["src/routes/"]
    Src --> Store["src/store/"]
    Src --> Util["src/util/"]

    Electron --> MainProcess["src/electron/main-process/"]
    Electron --> Preload["src/electron/preload/"]

    Public --> Locales["public/locales/"]

    classDef code fill:#none,stroke:#333,stroke-width:1px;
    class Src,Public,Electron,Components,Routes,Store,Util,MainProcess,Preload,Locales code;
```

Sources: `[package.json:1-141]`, `[README.md:1-71]()`

## Development Workflow

### Web and Electron Development Flow

The development process utilizes Vite for the web renderer and Node/Electron for the desktop application wrapper.

```mermaid
graph TD
    Start["Developer Command"] --> WebStart["npm start"]
    Start --> ElectronStart["npm run start:electron"]

    WebStart --> ViteDev["vite (Vite Dev Server)"]
    ViteDev --> BrowserTarget["Browser Client\n(http://localhost:5173)"]

    ElectronStart --> CleanStep["npm run clean\n(rimraf dist electron-build)"]
    CleanStep --> BuildWebStep["npm run build:web\n(tsc & vite build)"]
    CleanStep --> BuildMainStep["npm run build:electron-main\n(tsc --project tsconfig.electron.json)"]
    
    BuildWebStep --> BootElectron["electron electron-build/main/src/electron/main-process/index.js"]
    BuildMainStep --> BootElectron
    BootElectron --> DesktopTarget["Electron Desktop App"]

    classDef process fill:#none,stroke:#333,stroke-width:1px;
    class ViteDev,CleanStep,BuildWebStep,BuildMainStep,BootElectron process;
```

Sources: `[package.json:115-135]`, `[README.md:35-45]()`

### Running the Web Version

Execute the following to start the local Vite development server:

```bash
npm start
```

This invokes the Vite server which watches files in `src/` and performs hot module replacement.

Sources: `[package.json:126]`, `[README.md:37-38]()`

### Running the Electron Desktop Version

To run the desktop application locally via Electron:

```bash
npm run start:electron
```

> **Warning**: Running the Electron development version can read from and modify local story directories. Ensure you back up your Twine storage folder before starting. Restart the process if main-process changes or initial story reloading is required.

Sources: `[package.json:128-129]`, `[README.md:40-44]()`

## Build System and Distribution

### Build Pipeline & Code Entities

The distribution pipeline compiles both web and Electron targets, packaging them via `electron-builder` configured in `electron-builder.config.js`.

```mermaid
graph LR
    BuildCmd["npm run build"] --> Clean["npm run clean"]
    Clean --> BuildWeb["npm run build:web\n(tsc && vite build)"]
    Clean --> BuildMain["npm run build:electron-main\n(tsc --project tsconfig.electron.json)"]

    BuildWeb --> CopyWeb["cpy to electron-build/renderer"]
    BuildWeb --> ZipWeb["dist/twine-version-web.zip"]

    CopyWeb --> Bundle["npm run build:electron-bundle\n(electron-builder)"]
    BuildMain --> Bundle

    Bundle --> OutputConfig["electron-builder.config.js"]
    OutputConfig --> DistFolder["dist/electron/"]

    classDef code fill:#none,stroke:#333,stroke-width:1px;
    class BuildWeb,BuildMain,Bundle,OutputConfig code;
```

Sources: `[package.json:116-123]`, `[electron-builder.config.js:1-91]`, `[README.md:46-51]()`

### macOS Notarization Environment Variables

When packaging for macOS, `electron-builder.config.js` checks for specific environment variables inside the `afterSign` hook:

| Environment Variable | Code Reference | Description |
|---------------------|----------------|-------------|
| `APPLE_APP_ID` | `process.env.APPLE_APP_ID` | Application bundle identifier (`electron-builder.config.js:41`) |
| `APPLE_ID` | `process.env.APPLE_ID` | Apple account username (`electron-builder.config.js:43`) |
| `APPLE_ID_PASSWORD` | `process.env.APPLE_ID_PASSWORD` | App-specific password (`electron-builder.config.js:44`) |
| `APPLE_TEAM_ID` | `process.env.APPLE_TEAM_ID` | Apple Developer Team ID (`electron-builder.config.js:45`) |

Sources: `[electron-builder.config.js:9-47]`, `[README.md:53-67]()`

## NPM Scripts Reference

Below is a reference of the primary scripts available in `package.json`:

| Script Name | Command / Target | Description |
|-------------|------------------|-------------|
| `npm start` | `vite` | Starts web dev server |
| `npm run start:electron` | `NODE_ENV=development npm-run-all ...` | Builds and boots Electron app |
| `npm run build` | `run-s clean build:electron` | Full production distribution build |
| `npm run build:web` | `tsc && vite build` | Compiles web bundle |
| `npm run build:electron-main` | `tsc --project tsconfig.electron.json` | Compiles Electron main process |
| `npm test` | `jest --watch` | Runs Jest unit tests |
| `npm run lint` | `eslint src` | Lints source files |
| `npm run clean` | `rimraf dist electron-build` | Clears build artifacts |

Sources: `[package.json:115-132]()`, `[README.md:35-71]()`

## Troubleshooting

1. **Node Version Mismatch**: Ensure Node.js ≥ 20 and npm ≥ 10 are active (`[package.json:12-15]()`).
2. **Stale Build Artifacts**: Run `npm run clean` to clear `dist/` and `electron-build/` (`[README.md:71]()`).
3. **Electron File Access Prompts**: Verify code signing settings or local permissions on macOS directories (`[electron-builder.config.js:50-54]()`).

Sources: `[package.json:12-15]`, `[README.md:40-71]`, `[electron-builder.config.js:9-54]()`

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/create-release.yml
- .github/workflows/eslint.yml
- .github/workflows/jest.yml
- .github/workflows/playwright.yml
- .github/workflows/publish-docs.yml
- .gitignore
- docs/en/src/editing-stories/selecting.md
- e2e/smoke-test.spec.ts
- playwright.config.ts
- public/locales/en-US.json
- src/__mocks__/fs-extra.ts
- src/__mocks__/react-transition-group.tsx
- src/components/passage/__mocks__/passage-card.tsx
- src/components/tag/__mocks__/tag-stripe.tsx
- src/dialogs/__tests__/app-prefs.test.tsx
- src/dialogs/app-prefs.tsx
- src/electron/main-process/__tests__/json-file.test.ts
- src/electron/main-process/json-file.ts
- src/routes/index.tsx
- src/routes/story-list/__mocks__/story-cards.tsx
- src/routes/story-list/__tests__/story-list-route.test.tsx
- src/store/prefs/defaults.ts
- src/store/prefs/prefs.types.ts
- src/test-util/fakes.ts
- src/util/__tests__/locales.test.ts
- src/util/i18n.ts

</details>



This page documents the testing infrastructure, tools, and practices used in the Twine codebase. It covers unit and integration testing with Jest, accessibility checks using `jest-axe`, module mocks under `src/__mocks__`, helper fakes and state inspectors in `src/test-util`, and end-to-end smoke testing with Playwright.

## Jest Unit and Integration Testing

Twine uses Jest as its primary test runner for unit and integration testing of React components, hooks, stores, and utility functions [src/dialogs/__tests__/app-prefs.test.tsx:1-215](), [src/util/__tests__/locales.test.ts:1-16](). Test files are co-located alongside source code under `__tests__` directories (e.g., [src/dialogs/__tests__/app-prefs.test.tsx]() and [src/util/__tests__/locales.test.ts]()).

Unit tests verify both isolated business logic—such as locale matching functions in `closestAppLocale()` [src/util/__tests__/locales.test.ts:3-16]()—and complex UI container behavior like preference modification in `<AppPrefsDialog>` [src/dialogs/__tests__/app-prefs.test.tsx:11-215]().

```mermaid
flowchart TD
    subgraph "JestTestExecution"
        NpmTest["npm run test"] -->|Invokes| JestRunner["Jest Test Runner"]
        JestRunner -->|Scans| AppPrefsTest["src/dialogs/__tests__/app-prefs.test.tsx"]
        JestRunner -->|Scans| LocalesTest["src/util/__tests__/locales.test.ts"]
        AppPrefsTest -->|Validates| AppPrefsDialog["AppPrefsDialog"]
        LocalesTest -->|Validates| ClosestAppLocale["closestAppLocale"]
    end
```

Sources: [src/dialogs/__tests__/app-prefs.test.tsx:1-215](), [src/util/__tests__/locales.test.ts:1-16](), [.github/workflows/create-release.yml:21-22]()

## Accessibility Testing with jest-axe

To maintain compliance with accessibility standards, component test suites integrate `jest-axe` checks [src/dialogs/__tests__/app-prefs.test.tsx:2](). Tests assert that rendered dialogs and UI elements produce no violations against WCAG rules, ensuring that interactive controls remain fully accessible to assistive technologies.

```mermaid
flowchart LR
    subgraph "AccessibilityVerification"
        RenderComp["render(AppPrefsDialog)"] -->|Injects| AxeCheck["axe(container)"]
        AxeCheck -->|Asserts| NoViolations["expect(results).toHaveNoViolations()"]
    end
```

Sources: [src/dialogs/__tests__/app-prefs.test.tsx:1-2](), [.github/workflows/jest.yml]()

## Module Mocks in `src/__mocks__`

External libraries and Node/Electron modules that cannot be executed directly within the JSDOM test environment are mocked inside the `src/__mocks__` directory. Files such as `src/__mocks__/fs-extra.ts` and `src/__mocks__/react-transition-group.tsx` provide drop-in mock implementations for unit tests, enabling clean component rendering without native file system or animation dependencies.

```mermaid
flowchart TD
    subgraph "MockingArchitecture"
        TestModule["Jest Test File"] -->|Imports| TargetModule["External Module"]
        TargetModule -.->|Intercepted By| MockFile["src/__mocks__/*"]
    end
```

Sources: [src/__mocks__/fs-extra.ts](), [src/__mocks__/react-transition-group.tsx]()

## Test Utilities, Fakes, and Inspectors in `src/test-util`

Twine provides a robust collection of test utility helpers in `src/test-util/fakes.ts` [src/test-util/fakes.ts:1-208]() to simplify test setup and state management:

- **Fakes**: `fakePassage()`, `fakeStory()`, `fakePrefs()`, `fakeAppInfo()`, `fakeLoadedStoryFormat()`, and `fakeUndoableStoryChange()` generate realistic mock objects with randomized data via `@faker-js/faker` [src/test-util/fakes.ts:1-208]().
- **State Providers**: `FakeStateProvider` wraps components with pre-configured mock React context providers during testing [src/dialogs/__tests__/app-prefs.test.tsx:5-8]().
- **Inspectors**: Components such as `PrefInspector` allow tests to inspect internal store state changes directly within the DOM tree [src/dialogs/__tests__/app-prefs.test.tsx:22-31]().

```mermaid
flowchart TD
    subgraph "TestUtilSpace"
        TestFile["AppPrefsDialogTest"] -->|Uses| FakeStateProvider["FakeStateProvider"]
        FakeStateProvider -->|Injects| FakePrefs["fakePrefs()"]
        TestFile -->|Asserts via| PrefInspector["PrefInspector"]
    end
```

Sources: [src/test-util/fakes.ts:1-208](), [src/dialogs/__tests__/app-prefs.test.tsx:5-32]()

## Playwright End-to-End Smoke Tests

End-to-end (E2E) testing is managed via Playwright, configured in `playwright.config.ts`, and executed in CI pipelines defined in `.github/workflows/playwright.yml` [,.github/workflows/playwright.yml:1-29](). Smoke tests like `e2e/smoke-test.spec.ts` exercise complete user journeys in a real browser instance—including story creation, passage editing, and story playback.

```mermaid
flowchart TD
    subgraph "PlaywrightE2EExecution"
        PlaywrightConfig["playwright.config.ts"] -->|Configures| PlaywrightRunner["Playwright Test Runner"]
        PlaywrightRunner -->|Executes| SmokeTestSpec["e2e/smoke-test.spec.ts"]
        SmokeTestSpec -->|Automates| BrowserWorkflow["Browser User Workflow"]
    end
```

Sources: [e2e/smoke-test.spec.ts](), [playwright.config.ts](), [.github/workflows/playwright.yml:1-28]()

---

# Page: Extending Twine

# Extending Twine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- EXTENDING.md
- src/__mocks__/codemirror.ts
- src/codemirror/prefix-trigger.ts
- src/components/control/code-area/code-area.css
- src/components/control/code-area/code-area.tsx
- src/dialogs/passage-edit/__tests__/story-format-toolbar.test.tsx
- src/dialogs/passage-edit/story-format-toolbar.css
- src/dialogs/passage-edit/story-format-toolbar.tsx
- src/store/__tests__/theme-setter.test.tsx
- src/store/__tests__/use-codemirror-passage-hints.test.tsx
- src/store/__tests__/use-format-codemirror-mode.test.ts
- src/store/__tests__/use-format-codemirror-toolbar.test.ts
- src/store/__tests__/use-format-reference-parser.test.ts
- src/store/__tests__/use-publishing.test.ts
- src/store/persistence/electron-ipc/prefs/__tests__/save-middleware.test.ts
- src/store/story-formats/index.ts
- src/store/story-formats/story-formats.types.ts
- src/store/theme-setter.tsx
- src/store/use-codemirror-passage-hints.ts

</details>



## Purpose and Scope

This page documents how story formats can extend Twine's user interface and editing capabilities as detailed in `[EXTENDING.md:1-35]()`. Twine allows story formats to integrate custom CodeMirror syntax highlighting modes, toolbars, custom commands, reference parsers for passage connections, and custom user styling.

Sources: `[EXTENDING.md:1-35]()`

---

## Extension Architecture and Hydration

Story formats are distributed in JSONP format (`[EXTENDING.md:37-41]()`). Because JSON cannot contain executable JavaScript functions, Twine supports a `hydrate` property (`[EXTENDING.md:42-55]`). When a format is loaded, Twine evaluates the string inside `hydrate` by binding `this` to a target object, merging the resulting functions and properties with the format's JSON data (`[EXTENDING.md:56-61]()`).

Extensions are strictly scoped under semver version specifiers within `editorExtensions.twine` (`[EXTENDING.md:85-106]()`). Twine uses the `semver` package's `satisfies()` function to match the current Twine release version against the specified semver range (`[EXTENDING.md:112-115]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Story Format JSONP Loader"] --> B["Hydrate Script Evaluation"]
      B --> C["Semantic Version Matching"]
    end
    subgraph "Code Entity Space"
      D["window.storyFormat()"] --> E["StoryFormatProperties"]
      E --> F["editorExtensions.twine"]
      F --> G["CodeMirror Mode & Toolbar Factories"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: `[EXTENDING.md:35-126]`, `[src/store/story-formats/story-formats.types.ts:67-92]()`

---

## CodeMirror Syntax Highlighting and Hints

Twine embeds [CodeMirror] within the passage editor via `[src/components/control/code-area/code-area.tsx:1-37]()`. Formats can inject custom syntax modes using `editorExtensions.twine.{range}.codeMirror.mode` (`[EXTENDING.md:127-159]()`). Additionally, Twine provides built-in autocompletion helpers for passage links using `[src/store/use-codemirror-passage-hints.ts:1-64]()`, which parses the cursor line context for `[[`, `|`, or `->` triggers to suggest matching passage names.

```mermaid
graph TD
    subgraph "Natural Language Space"
      H["Passage Text Editing"] --> I["CodeMirror Cursor Activity"]
      I --> J["Autocomplete Hint Generation"]
    end
    subgraph "Code EntitySpace"
      K["CodeArea"] --> L["useCodeMirrorPassageHints"]
      L --> M["CodeMirror.showHint()"]
      M --> N["StoryFormatProperties.editorExtensions"]
    end
    H --> K
    I --> L
    J --> M
```
Sources: `[EXTENDING.md:127-172]`, `[src/components/control/code-area/code-area.tsx:1-37]`, `[src/store/use-codemirror-passage-hints.ts:1-64]()`

---

## Format Toolbars and Commands

Story formats can register custom toolbar items and command mappings via `editorExtensions.twine.{range}.codeMirror.toolbar` and `commands` (`[src/store/story-formats/story-formats.types.ts:67-92]()`). The `[src/dialogs/passage-edit/story-format-toolbar.tsx:1-136]()` component evaluates the toolbar factory function, rendering buttons or drop-down menus (`[src/dialogs/passage-edit/story-format-toolbar.tsx:85-135]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      O["Toolbar Render Cycle"] --> P["User Command Execution"]
    end
    subgraph "Code Entity Space"
      Q["StoryFormatToolbar"] --> R["useFormatCodeMirrorToolbar"]
      R --> S["StoryFormatToolbarFactory"]
      S --> T["ButtonBar / IconButton / MenuButton"]
    end
    O --> Q
    P --> T
```
Sources: `[src/dialogs/passage-edit/story-format-toolbar.tsx:1-136]`, `[src/store/story-formats/story-formats.types.ts:25-92]()`

---

## Reference Parsers and User CSS

Story formats may also specify a `parsePassageText` function under `editorExtensions.twine.{range}.references` (`[src/store/story-formats/story-formats.types.ts:78-80]()`) to extract outgoing passage connections from passage text. For layout and styling, Twine utilizes `[src/store/theme-setter.tsx:1-17]()` to assign `data-app-theme` attributes to the `<body>` element, allowing user stylesheets and extensions to adapt to light and dark themes (`[src/store/theme-setter.tsx:7-14]()`).

Sources: `[src/store/story-formats/story-formats.types.ts:67-92]`, `[src/store/theme-setter.tsx:1-17]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/book.toml
- docs/en/src/SUMMARY.md
- docs/en/src/release-notes/1-0.md
- docs/en/src/release-notes/2-11.md
- docs/en/src/release-notes/2-12.md
- docs/en/src/release-notes/2-9.md
- docs/en/src/release-notes/twee.md
- docs/en/src/release-notes/tweebox.md
- public/locales/en-US.json
- public/story-formats/snowman-2.1.4/LICENSE
- public/story-formats/snowman-2.1.4/format.js
- public/story-formats/snowman-2.1.4/icon.svg
- src/dialogs/__tests__/app-prefs.test.tsx
- src/dialogs/app-prefs.tsx
- src/electron/main-process/__tests__/ipc.test.ts
- src/electron/main-process/__tests__/scratch-file.test.ts
- src/electron/main-process/ipc.ts
- src/electron/main-process/preload.ts
- src/electron/main-process/scratch-file.ts
- src/electron/shared/electron-shared.types.ts
- src/routes/index.tsx
- src/store/__tests__/use-story-launch.test.ts
- src/store/prefs/defaults.ts
- src/store/prefs/prefs.types.ts
- src/store/stories/reducer/index.ts
- src/store/stories/reducer/repair/__tests__/repair-passage.test.ts
- src/store/stories/reducer/repair/__tests__/repair-state.test.ts
- src/store/stories/reducer/repair/__tests__/repair-story.test.ts
- src/store/stories/reducer/repair/index.ts
- src/store/stories/reducer/repair/repair-state.ts
- src/store/stories/stories.types.ts
- src/store/story-formats/__tests__/reducer.test.ts
- src/store/story-formats/defaults.ts
- src/store/use-story-launch.ts
- src/test-util/fakes.ts
- src/util/__tests__/locales.test.ts
- src/util/i18n.ts

</details>



This page defines codebase-specific terms, architectural entities, domain concepts, and configuration primitives used across the Twine application. Each definition includes technical context, state representations, and direct code pointers into the `twinejs` repository.

---

## Core Data Entities

### Passage
A **Passage** represents an individual node of narrative content within a story. In the codebase, passages store their spatial coordinates on the story map (`top`, `left`), dimensions (`width`, `height`), text body (`text`), tags (`tags`), unique identifier (`id`), and UI interaction flags (`selected`, `highlighted`) [src/test-util/fakes.ts:16-31](). Passages belong to a specific story via their `story` foreign key property.

### Story
A **Story** is the top-level container entity comprising a collection of passages, global story scripts, stylesheets, zoom levels, and metadata [src/test-util/fakes.ts:151-188](). Stories maintain an `ifid` (Interactive Fiction Identification) string, a reference to the default `startPassage`, and configuration fields for the chosen `storyFormat` and `storyFormatVersion`.

### IFID (Interactive Fiction Identification)
An **IFID** is a universally unique identifier string assigned to every story (e.g., UUID-based format) [src/test-util/fakes.ts:160](). It ensures that compiled story outputs and source files can be uniquely tracked across exports, imports, and version control systems regardless of the story's human-readable title.

```mermaid
graph TD
    subcode["Code Entity Space: src/store/stories/stories.types.ts"]
        Story["Story Interface"] --> PassageList["Passage[] passages"]
        Story --> IFID["string ifid"]
        PassageList --> Passage["Passage Interface"]
        Passage --> PassageID["string id"]
        Passage --> PassageText["string text"]
        Passage --> PassageCoords["number top, left, width, height"]
    end
    
    subnatural["Natural Language Space"]
        NLStory["Story Entity"] -.-> Story
        NLPassage["Passage Node"] -.-> Passage
        NLIFID["Unique IFID"] -.-> IFID
    end
```
*Sources: [src/test-util/fakes.ts:16-188](), [src/store/stories/stories.types.ts:1-123]()ános*

---

## Story Formats, Publishing, and Serialization

### Story Format
A **Story Format** defines the runtime engine and parser used when playing, testing, or publishing a story. Story formats supply compiled JavaScript bundles, CSS, and metadata templates (`StoryFormatProperties`) that dictate how Twee markup or passage text renders in the player [src/test-util/fakes.ts:48-78]().

### Builtins
**Builtins** refer to the default set of bundled story formats shipped with Twine [src/store/story-formats/defaults.ts:1-53](). These include standard versions of **Harlowe**, **Chapbook**, **Snowman**, **SugarCube**, and **Paperthin**.

### Harlowe, Chapbook, Snowman, SugarCube, Paperthin
These are the specific built-in story engine implementations supported by Twine:
- **Harlowe**: The default, feature-rich story format designed for beginners and intermediate authors [src/store/prefs/defaults.ts:26-29]().
- **Chapbook**: A modern story format focusing on variable interpolation and modular design [src/store/story-formats/defaults.ts:3-11]().
- **Snowman**: A minimalist, highly customizable format exposing underscore templates.
- **SugarCube**: A sophisticated, macro-heavy format providing robust state-saving and scripting capabilities [src/store/story-formats/defaults.ts:44-52]().
- **Paperthin**: A lightweight format commonly utilized as a fallback or proofing engine [src/store/story-formats/defaults.ts:28-30]().

### Proofing Format
A **Proofing Format** is a specialized story format designated for review and editorial pass-throughs rather than final player consumption. Proofing formats typically render all passages on a single page with structural debugging info. The default proofing format is Paperthin [src/store/prefs/defaults.ts:22-25]().

### Twee
**Twee** is a plain-text source representation format for Twine stories, allowing authors to write and edit stories using standard text editors and compiler CLI tools.

### Scratch File
A **Scratch File** is a temporary HTML file generated by the Electron main process when testing or proofing a story [src/electron/main-process/scratch-file.ts](). Scratch files are written to a localized temporary directory and subjected to automated aging and cleanup routines (`cleanScratchDirectory`) [src/electron/main-process/__tests__/scratch-file.test.ts:34-]().

### Archive
An **Archive** is an aggregated JSON or HTML file containing multiple serialized stories exported from the library. Archives enable bulk backup, restoration, and migration of user work across browser storage and desktop instances.

```mermaid
graph TD
    subcode["Code Entity Space: src/store/story-formats/defaults.ts"]
        Builtins["builtins() function"] --> Chapbook["Chapbook 1.2.3 / 2.3.1"]
        Builtins --> Harlowe["Harlowe 1.2.4 / 2.1.0 / 3.3.9"]
        Builtins --> Paperthin["Paperthin 1.0.0 (Default Proofing)"]
        Builtins --> Snowman["Snowman 1.5.0 / 2.1.4"]
        Builtins --> SugarCube["SugarCube 1.0.35 / 2.37.3"]
    end

    subprefs["Code Entity Space: src/store/prefs/defaults.ts"]
        Prefs["PrefsState"] --> DefaultFormat["storyFormat: Harlowe 3.3.9"]
        Prefs --> DefaultProofing["proofingFormat: Paperthin 1.0.0"]
    end

    subnatural["Natural Language Space"]
        NLFormats["Built-in Story Engines"] -.-> Builtins
        NLProofing["Proofing View"] -.-> DefaultProofing
    end
```
*Sources: [src/store/story-formats/defaults.ts:1-53](), [src/store/prefs/defaults.ts:3-36]()*

---

## User Interface, Navigation, and Preferences

### Dialog Stack
The **Dialog Stack** is the modal management architectural pattern in Twine that maintains a nested queue of active dialog cards (e.g., Preferences, About, Passage Edit), ensuring orderly focus management, backdrop rendering, and clean dismissal behavior.

### Marquee Selection
**Marquee Selection** refers to the spatial interaction mode on the story editor map where dragging a bounding box multi-selects all intersecting passage cards.

### Prefs (Preferences)
**Prefs** represents the application-wide configuration state shape (`PrefsState`) and reducer actions managed through React context [src/store/prefs/prefs.types.ts:20-123](). It stores user customizations like theme [src/dialogs/app-prefs.tsx:47-56](), font scales [src/dialogs/app-prefs.tsx:92-115](), dialog widths [src/dialogs/app-prefs.tsx:57-69](), and locale codes [src/dialogs/app-prefs.tsx:36-45]().

### Locale Codes
**Locale Codes** are standard language identification tags (e.g., `en-US`, `fr`, `ca`, `cs`) utilized by `i18next` and utility functions like `closestAppLocale()` to resolve localized UI string translations from JSON translation dictionaries [src/store/prefs/defaults.ts:14-18](), [src/dialogs/app-prefs.tsx:9-45](), [src/electron/main-process/ipc.ts:4]().

*Sources: [src/store/prefs/prefs.types.ts:1-130](), [src/dialogs/app-prefs.tsx:1-119]()*

---

## State Management and Maintenance

### Undoable Action
An **Undoable Action** is an operation wrapped in the undo/redo middleware context (`undoable-stories`). It consists of a description string along with paired `undo` and `redo` thunks that reverse or re-apply mutations made to stories and passages [src/test-util/fakes.ts:200-208]().

### Repair
**Repair** logic encompasses automated validation and sanitization routines (`repair-state.ts`, `repair-story.ts`, `repair-passage.ts`) that inspect loaded JSON store structures or story formats, correcting missing properties, corrupted coordinate types, duplicate identifiers, or broken default references before state initialization.

*Sources: [src/test-util/fakes.ts:200-208](), [src/store/stories/reducer/repair/index.ts]()*