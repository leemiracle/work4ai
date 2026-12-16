# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.ts](main.ts)
- [package.json](package.json)
- [src/electron/config.ts](src/electron/config.ts)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document provides a technical overview of **ngrev**, an Electron-based desktop application for reverse engineering Angular projects. ngrev performs static code analysis to visualize the structure and relationships between Angular modules, components, services, and other architectural elements without requiring the target application to be running.

The tool enables developers to navigate Angular project dependencies, understand module hierarchies, and explore component relationships through interactive graph visualizations. For specific information about the user interface components, see [User Interface](#4). For details about the Angular analysis pipeline, see [Angular Analysis Engine](#5).

## System Architecture Overview

ngrev implements a multi-process Electron architecture that separates concerns between application lifecycle management, user interface rendering, and intensive Angular code analysis tasks.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "Electron Main Process"
        MainTS["main.ts<br/>Application Lifecycle"]
        BackgroundApp["BackgroundApp<br/>IPC Coordinator"]
        ConfigTS["config.ts<br/>Configuration Management"]
        MenuSystem["Application Menu<br/>Theme & Settings"]
    end
    
    subgraph "Angular Renderer Process"
        AppComponent["AppComponent<br/>Main UI Controller"]
        HomeComponent["HomeComponent<br/>Project Selection"]
        VisualizerComponent["VisualizerComponent<br/>Graph Display"]
        NetworkComponent["NetworkComponent<br/>vis.js Integration"]
    end
    
    subgraph "Background Parser Process"
        ParserJS["parser.js<br/>Angular Analysis"]
        SymbolIndex["SymbolIndex<br/>Symbol Management"]
        StateSystem["State Classes<br/>DirectiveState, ModuleState"]
    end
    
    subgraph "External Dependencies"
        NGAST["ngast<br/>Angular AST Parser"]
        VisJS["vis.js<br/>Graph Visualization"]
        ElectronFramework["Electron Framework"]
    end
    
    MainTS --> BackgroundApp
    MainTS --> ConfigTS
    MainTS --> MenuSystem
    BackgroundApp -.->|"IPC Messages"| AppComponent
    AppComponent --> HomeComponent
    AppComponent --> VisualizerComponent
    VisualizerComponent --> NetworkComponent
    BackgroundApp -.->|"Commands"| ParserJS
    ParserJS --> SymbolIndex
    ParserJS --> StateSystem
    ParserJS --> NGAST
    NetworkComponent --> VisJS
    MainTS --> ElectronFramework
```

*Sources: [main.ts:1-131](), [package.json:1-113]()*

## Core Technologies

ngrev integrates several key technologies to deliver its reverse engineering capabilities:

| Technology | Purpose | Version | Usage |
|------------|---------|---------|-------|
| **Electron** | Desktop application framework | 11.1.0 | Main process, BrowserWindow management |
| **Angular** | UI framework | 11.0.3 | Renderer process, component architecture |
| **ngast** | Angular AST parsing | 0.6.2 | Static code analysis of Angular projects |
| **vis.js** | Graph visualization | 4.18.1 | Interactive network diagrams |
| **TypeScript** | Language | 4.0.5 | Type-safe development |
| **fuse.js** | Fuzzy search | 2.6.2 | Symbol search functionality |

*Sources: [package.json:43-58]()*

## Multi-Process Design

### Process Communication Architecture

```mermaid
sequenceDiagram
    participant Main as "main.ts<br/>Main Process"
    participant BG as "BackgroundApp<br/>IPC Layer"
    participant Parser as "parser.js<br/>Analysis Process"
    participant UI as "Angular Renderer<br/>UI Process"
    
    Main->>BG: "Initialize with config"
    Main->>UI: "Load renderer window"
    UI->>BG: "Select Angular project"
    BG->>Parser: "LoadProjectRequest"
    Parser->>Parser: "ngast.WorkspaceSymbols"
    Parser-->>BG: "Analysis complete"
    BG-->>UI: "Project loaded"
    UI->>BG: "Request visualization data"
    BG->>Parser: "GetVisualizationConfig"
    Parser-->>BG: "Graph nodes & edges"
    BG-->>UI: "Render graph"
```

*Sources: [main.ts:97-98](), [src/electron/model/background-app]() (referenced)*

The application employs three distinct processes:

1. **Main Process** ([main.ts:48-101]()): Manages Electron application lifecycle, creates BrowserWindow, initializes menu system and configuration
2. **Renderer Process**: Hosts the Angular UI application with components for project selection and graph visualization  
3. **Background Parser Process**: Performs intensive Angular code analysis using the `ngast` library, isolated from UI thread

## Configuration and Theme System

### Configuration Management

```mermaid
graph LR
    UserData["userData directory"]
    ConfigJSON["config.json<br/>User Settings"]
    ThemesDir["themes/<br/>Custom Themes"]
    BuiltInThemes["Built-in Themes<br/>assets/*.theme.json"]
    
    UserData --> ConfigJSON
    UserData --> ThemesDir
    ConfigTS["config.ts<br/>getConfig()"] --> UserData
    ConfigTS --> BuiltInThemes
    ConfigTS --> ConfigInterface["Config Interface<br/>showLibs, showModules, theme"]
```

*Sources: [src/electron/config.ts:16-54]()*

The configuration system manages:
- **User preferences**: `showLibs`, `showModules` flags for filtering visualization
- **Theme selection**: Active theme and available theme registry
- **Persistence**: Configuration stored in Electron `userData` directory
- **Custom themes**: Support for user-defined themes in `[userData]/themes/` directory

## Key Component Overview

### Application Entry Points

The application bootstrap follows this sequence:

1. **[main.ts:108]()**: Electron `app.ready` event triggers window creation
2. **[main.ts:48-65]()**: `createWindow()` function initializes BrowserWindow with Angular renderer
3. **[main.ts:97-98]()**: `BackgroundApp` instance created for IPC coordination
4. **[main.ts:46-49]()**: Application menu system established with theme and visibility toggles

### Menu System Integration

```mermaid
graph TD
    MainTS --> MenuBuild["Menu.buildFromTemplate()"]
    MenuBuild --> AppMenuTemplate["applicationMenuTemplate<br/>Theme & View Options"]
    MenuBuild --> DevMenuTemplate["devMenuTemplate<br/>Development Tools"]
    
    AppMenuTemplate --> ThemeChange["themeChange()<br/>Theme Selection"]
    AppMenuTemplate --> LibsToggle["libsToggle()<br/>Show/Hide Libraries"]
    AppMenuTemplate --> ModulesToggle["modulesOnlyToggle()<br/>Modules Only View"]
    
    ThemeChange --> SetConfigProps["setConfigProps()<br/>Persist Settings"]
    LibsToggle --> SetConfigProps
    ModulesToggle --> SetConfigProps
```

*Sources: [main.ts:21-46]()*

## Data Flow Overview

### Project Analysis Pipeline

The core data transformation follows this pipeline:

1. **Project Selection**: User selects `tsconfig.json` file through file dialog
2. **Angular Parsing**: `ngast.WorkspaceSymbols` parses Angular project structure  
3. **Symbol Indexing**: `SymbolIndex` organizes components, modules, pipes, services
4. **State Management**: Various state classes (`DirectiveState`, `ModuleState`) represent different views
5. **Visualization Config**: Graph nodes and edges generated for `vis.js` rendering
6. **Interactive Display**: `NetworkComponent` renders interactive graph with navigation capabilities

The application maintains separation between analysis (background process) and visualization (UI process) to ensure responsive user interaction during intensive parsing operations.

*Sources: [package.json:52](), [README.md:7-8]()*

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/app/home/home.component.ts](src/app/home/home.component.ts)
- [src/app/shared/utils.ts](src/app/shared/utils.ts)

</details>



This document covers the installation process for ngrev and the basic workflow for analyzing Angular projects. It provides step-by-step instructions for getting started with reverse engineering Angular applications using the graphical interface.

For information about the underlying system architecture, see [System Architecture](#2). For details about the Angular analysis engine, see [Angular Analysis Engine](#5).

## Purpose and System Requirements

ngrev is an Electron-based desktop application that performs static code analysis on Angular projects. The tool requires no runtime execution of your Angular application and works directly with TypeScript source code and configuration files.

### Angular Compatibility Requirements

| Requirement | Details |
|-------------|---------|
| Angular Version | v11 or newer (Ivy compiler required) |
| TypeScript Configuration | Valid `tsconfig.json` or `tsconfig.app.json` |
| Project Structure | Standard Angular CLI structure recommended |
| Dependencies | Project dependencies must be installed (`node_modules`) |

**Sources:** [README.md:37-46]()

## Installation by Platform

ngrev is distributed as platform-specific binaries through GitHub releases. The application is unsigned, which may require additional security permissions on some platforms.

### Installation Process

```mermaid
flowchart TD
    Start["User wants to install ngrev"] --> Releases["Navigate to GitHub releases page"]
    Releases --> Platform{"Select platform"}
    
    Platform -->|macOS| DMG["Download *.dmg file"]
    Platform -->|Linux| AppImage["Download *.AppImage file"]  
    Platform -->|Windows| EXE["Download *.exe file"]
    
    DMG --> MacInstall["Install application<br/>Allow in Security & Privacy"]
    AppImage --> LinuxRun["Make executable: chmod +x<br/>Run *.AppImage"]
    EXE --> WinInstall["Run installer"]
    
    MacInstall --> Complete["ngrev ready to use"]
    LinuxRun --> Complete
    WinInstall --> Complete
```

### Platform-Specific Instructions

#### macOS Installation
1. Download the latest `*.dmg` file from releases
2. Install the application by opening the DMG
3. Navigate to `System Preferences → Security & Privacy → General`
4. Allow the unsigned application to run

#### Linux Installation  
1. Download the latest `*.AppImage` file from releases
2. Make the file executable: `chmod +x *.AppImage`
3. Run the AppImage directly: `./ngrev-*.AppImage`

#### Windows Installation
1. Download the latest `*.exe` file from releases  
2. Run the installer executable
3. Follow the installation wizard

**Sources:** [README.md:13-31]()

## Basic Usage Workflow

The primary workflow involves selecting an Angular project's TypeScript configuration file and navigating through the generated visualization.

### Project Loading Flow

```mermaid
sequenceDiagram
    participant User
    participant HomeComponent
    participant FileDialogService
    participant AppComponent
    participant BackgroundApp
    
    User->>HomeComponent: "Click 'Select Project'"
    HomeComponent->>FileDialogService: "open({properties: ['openFile']})"
    FileDialogService->>User: "Display file dialog"
    User->>FileDialogService: "Select tsconfig.app.json"
    FileDialogService->>HomeComponent: "Return {filePaths: [path]}"
    HomeComponent->>AppComponent: "Emit ProjectLoadEvent"
    AppComponent->>BackgroundApp: "Load project via IPC"
    BackgroundApp->>AppComponent: "Analysis complete"
    AppComponent->>User: "Display visualization"
```

### Core Components in Usage Flow

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `HomeComponent` | Project selection interface | `loadProject()` |
| `FileDialogService` | File system dialog integration | `open()` |
| `ProjectLoadEvent` | Data structure for project loading | `tsconfig` property |
| `AppComponent` | Main application orchestrator | Project event handling |

**Sources:** [src/app/home/home.component.ts:18-25]()

## Project Selection Process

The project loading process is initiated through the `HomeComponent` which provides the main interface for selecting Angular projects.

### File Selection Implementation

The file selection uses Electron's native file dialog through the `FileDialogService`:

```mermaid
graph LR
    UserClick["User clicks 'Select Project'"] --> Dialog["FileDialogService.open()"]
    Dialog --> ElectronDialog["Electron native file dialog"]
    ElectronDialog --> FileReturn["Return filePaths array"]
    FileReturn --> Validation["Validate tsconfig selection"]
    Validation --> Emit["Emit ProjectLoadEvent"]
    Emit --> Analysis["Begin Angular analysis"]
```

### Required File Types

| File Pattern | Description | Purpose |
|--------------|-------------|---------|
| `tsconfig.json` | Root TypeScript configuration | Project-wide analysis |
| `tsconfig.app.json` | Application-specific config | Recommended for Angular CLI |
| `src/tsconfig.app.json` | CLI default location | Standard Angular CLI structure |

The `HomeComponent.loadProject()` method at [src/app/home/home.component.ts:18-25]() handles the file dialog interaction and emits a `ProjectLoadEvent` containing the selected tsconfig path.

**Sources:** [src/app/home/home.component.ts:1-33](), [README.md:43-46]()

## Initial Navigation

Once a project is loaded, ngrev provides several navigation mechanisms for exploring the Angular application structure.

### Primary Navigation Elements

```mermaid
graph TD
    LoadedProject["Project Loaded"] --> MainView["VisualizerComponent"]
    MainView --> GraphView["NetworkComponent<br/>(vis.js visualization)"]
    MainView --> QuickAccess["QuickAccessComponent<br/>(Symbol search)"]
    MainView --> StateNav["StateNavigationComponent<br/>(History navigation)"]
    MainView --> Metadata["MetadataComponent<br/>(Symbol details)"]
    
    GraphView --> VisualInteraction["Click nodes/edges<br/>to navigate"]
    QuickAccess --> SymbolSearch["Search components,<br/>modules, services"]
    StateNav --> HistoryNav["Back/forward through<br/>analysis states"]
    Metadata --> DetailView["View symbol properties<br/>and relationships"]
```

### Error Handling

The application includes error formatting utilities for user feedback. The `formatError()` function at [src/app/shared/utils.ts:1-13]() provides standardized error message formatting for display to users when project loading or analysis fails.

**Sources:** [src/app/shared/utils.ts:1-17](), [README.md:43-58]()

## Theme Customization

ngrev supports custom themes through JSON configuration files placed in the Electron user data directory.

### Custom Theme Setup

1. Locate Electron userData directory: `[userData]/themes/`
2. Create theme file: `[theme-name].theme.json`
3. Follow the structure of existing themes like `dark.theme.json`
4. Restart ngrev to apply the theme

The theme system integrates with components like `HomeComponent` which uses theme properties for styling via the `backgroundColor` getter at [src/app/home/home.component.ts:27-32]().

**Sources:** [README.md:33-35](), [src/app/home/home.component.ts:27-32]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.ts](main.ts)
- [package.json](package.json)
- [src/electron/config.ts](src/electron/config.ts)
- [src/electron/helpers/process.ts](src/electron/helpers/process.ts)
- [src/electron/model/background-app.ts](src/electron/model/background-app.ts)
- [src/electron/parser.ts](src/electron/parser.ts)
- [yarn.lock](yarn.lock)

</details>



This document describes the multi-process architecture of ngrev, an Electron-based desktop application for reverse engineering Angular projects. It covers the overall system design, process separation, inter-process communication patterns, and data flow between the main application components.

For information about the user interface components and Angular frontend architecture, see [User Interface](#4). For details about the Angular analysis engine and state management, see [Angular Analysis Engine](#5).

## Architecture Overview

ngrev follows a three-process Electron architecture that separates concerns between application lifecycle management, user interface rendering, and intensive Angular project analysis tasks.

```mermaid
graph TB
    subgraph "Main Process"
        MainTS["main.ts"]
        BackgroundApp["BackgroundApp"]
        ConfigTS["config.ts"]
        MenuSystem["Menu System"]
    end
    
    subgraph "Renderer Process"
        AngularApp["Angular Application"]
        IPCClient["IPC Client"]
    end
    
    subgraph "Parser Process"
        ParserTS["parser.ts"]
        BackgroundAppParser["BackgroundApp (Parser)"]
        StateSystem["State Management"]
        ProjectModel["Project Model"]
    end
    
    MainTS --> BackgroundApp
    MainTS --> ConfigTS
    MainTS --> MenuSystem
    
    BackgroundApp <--> IPCClient
    IPCClient <--> AngularApp
    
    BackgroundApp <--> BackgroundAppParser
    BackgroundAppParser --> ParserTS
    ParserTS --> StateSystem
    ParserTS --> ProjectModel
    
    ConfigTS -.-> BackgroundApp
    MenuSystem -.-> BackgroundApp
```

**System Architecture Overview**

The architecture separates three distinct responsibilities:

- **Main Process**: Application lifecycle, window management, menu system, and configuration
- **Renderer Process**: Angular-based user interface and visualization components  
- **Parser Process**: Heavy computational work for analyzing Angular projects and managing analysis state

Sources: [main.ts:1-131](), [src/electron/model/background-app.ts:1-219](), [src/electron/parser.ts:1-263](), [src/electron/config.ts:1-71]()

## Process Architecture and Responsibilities

### Main Process (`main.ts`)

The main process serves as the application coordinator and is responsible for:

```mermaid
graph LR
    MainProcess["main.ts"] --> WindowMgmt["Window Management"]
    MainProcess --> MenuMgmt["Menu Management"] 
    MainProcess --> ConfigMgmt["Configuration"]
    MainProcess --> BackgroundCoord["Background Coordination"]
    
    WindowMgmt --> BrowserWindow["BrowserWindow Creation"]
    MenuMgmt --> AppMenu["applicationMenuTemplate"]
    MenuMgmt --> DevMenu["devMenuTemplate"]
    ConfigMgmt --> ConfigRead["getConfig()"]
    ConfigMgmt --> ConfigWrite["setConfigProps()"]
    BackgroundCoord --> BackgroundAppInit["BackgroundApp.init()"]
```

**Main Process Responsibilities**

Key responsibilities include:
- Creating and managing the `BrowserWindow` instance with appropriate web preferences
- Building application menus using `applicationMenuTemplate` and `devMenuTemplate`
- Initializing the `BackgroundApp` coordinator with configuration from `getConfig()`
- Handling application lifecycle events (ready, window-all-closed, activate)

The main process creates a maximized window and enables Node.js integration for the renderer process at [main.ts:54-65]().

Sources: [main.ts:48-101](), [src/electron/config.ts:16-54]()

### Renderer Process (Angular Application)

The renderer process hosts the Angular application that provides the user interface. While detailed UI architecture is covered in [User Interface](#4), key integration points include:

- IPC communication with the main process for project loading and data requests
- Visualization rendering using vis.js for graph display
- State navigation and history management
- Symbol search and metadata display

### Parser Process (`parser.ts`)

The parser process handles the computationally intensive work of analyzing Angular projects:

```mermaid
graph TB
    ParserProcess["parser.ts - BackgroundApp"] --> ProjectLoader["Project Loading"]
    ParserProcess --> StateManager["State Management"]
    ParserProcess --> SymbolIndexer["Symbol Indexing"]
    ParserProcess --> IPCHandler["IPC Message Handling"]
    
    ProjectLoader --> NGASTParser["ngast Library Integration"]
    ProjectLoader --> ProjectModel["Project Model Creation"]
    
    StateManager --> AppState["AppState"]
    StateManager --> DirectiveState["DirectiveState"]
    StateManager --> ModuleState["ModuleState"]
    StateManager --> TemplateState["TemplateState"]
    
    SymbolIndexer --> SymbolIndex["SymbolIndex.getIndex()"]
    SymbolIndexer --> SymbolData["SymbolData Processing"]
    
    IPCHandler --> LoadProject["LoadProject Handler"]
    IPCHandler --> GetData["GetData Handler"]
    IPCHandler --> StateTransition["StateTransition Handler"]
```

**Parser Process Architecture**

The parser process maintains:
- A `Project` instance for loading and parsing Angular projects using the ngast library
- A stack of `State` objects representing different views of the analyzed project
- A `SymbolIndex` for fast lookups of Angular symbols (components, modules, pipes, etc.)
- IPC message handlers for responding to requests from the main process

The parser implements a state-based navigation system where each state represents a different perspective on the Angular project (e.g., component view, module view, template view).

Sources: [src/electron/parser.ts:29-262](), [src/electron/model/background-app.ts:44-218]()

## Inter-Process Communication

Communication between processes uses Electron's IPC mechanism with a message-based protocol defined in the `Message` enum:

```mermaid
sequenceDiagram
    participant R as "Renderer Process"
    participant M as "Main Process<br/>(BackgroundApp)"
    participant P as "Parser Process<br/>(BackgroundApp)"
    
    R->>M: "LoadProject IPC"
    M->>P: "LoadProjectRequest"
    P->>P: "Project.load(tsconfig)"
    P->>P: "Create AppState"
    P->>M: "LoadProjectResponse"
    M->>R: "Success/Error Status"
    
    R->>M: "GetData IPC"
    M->>P: "GetDataRequest"
    P->>P: "state.getData()"
    P->>M: "GetDataResponse"
    M->>R: "VisualizationConfig"
    
    R->>M: "DirectStateTransition IPC"
    M->>P: "DirectStateTransitionRequest"
    P->>P: "Create Next State"
    P->>M: "DirectStateTransitionResponse"
    M->>R: "Transition Result"
```

**IPC Communication Flow**

The `BackgroundApp` class in the main process acts as an IPC coordinator, using a `SlaveProcess` wrapper to manage communication with the forked parser process. A `TaskQueue` ensures sequential processing of requests to prevent race conditions.

Key IPC message types include:
- `LoadProject`: Initialize project analysis with tsconfig path
- `GetData`: Retrieve current visualization data
- `DirectStateTransition`: Navigate to a specific symbol or state
- `GetSymbols`: Retrieve all project symbols for search functionality
- `ToggleLibs`/`ToggleModules`: Toggle display options

The parser process uses a `ParentProcess` class to handle incoming messages and send responses back through the Node.js process messaging system.

Sources: [src/electron/model/background-app.ts:52-217](), [src/electron/parser.ts:34-255](), [src/electron/helpers/process.ts:121-179]()

## Data Flow Architecture

Data flows through the system in a unidirectional pattern from Angular project source code to rendered visualizations:

```mermaid
graph LR
    TSConfig["tsconfig.json"] --> NGASTLib["ngast Library"]
    NGASTLib --> WorkspaceSymbols["WorkspaceSymbols"]
    WorkspaceSymbols --> ProjectModel["Project Model"]
    ProjectModel --> SymbolIndex["SymbolIndex"]
    
    SymbolIndex --> StateFactory["State Factory"]
    StateFactory --> AppState["AppState"]
    StateFactory --> DirectiveState["DirectiveState"] 
    StateFactory --> ModuleState["ModuleState"]
    
    AppState --> VisualizationConfig["VisualizationConfig"]
    DirectiveState --> VisualizationConfig
    ModuleState --> VisualizationConfig
    
    VisualizationConfig --> IPCResponse["IPC Response"]
    IPCResponse --> AngularRenderer["Angular Renderer"]
    AngularRenderer --> VisJSNetwork["vis.js Network"]
```

**Data Transformation Pipeline**

The data transformation pipeline processes Angular source code through several stages:

1. **Project Loading**: The `Project` class loads a TypeScript configuration and uses ngast to parse Angular metadata
2. **Symbol Indexing**: `SymbolIndex.getIndex()` creates a searchable index of all Angular symbols
3. **State Creation**: Different `State` subclasses represent various views of the project (overview, component details, module structure)
4. **Visualization Generation**: Each state's `getData()` method produces a `VisualizationConfig` with nodes and edges for graph rendering
5. **UI Rendering**: The Angular renderer receives the data via IPC and renders it using vis.js

The system maintains a stack of states to support navigation history, allowing users to drill down into components and navigate back through their exploration path.

Sources: [src/electron/parser.ts:42-91](), [src/electron/parser.ts:201-220](), [src/electron/parser.ts:127-154]()

## Configuration Management

The configuration system manages user preferences, themes, and application settings:

```mermaid
graph TB
    ConfigTS["config.ts"] --> GetConfig["getConfig()"]
    ConfigTS --> SetConfigProps["setConfigProps()"]
    
    GetConfig --> UserDataPath["app.getPath('userData')"]
    GetConfig --> ConfigFile["config.json"]
    GetConfig --> ThemeFiles["themes/*.json"]
    GetConfig --> BuiltInThemes["Built-in Themes"]
    
    SetConfigProps --> WriteConfig["writeFileSync()"]
    
    MainTS["main.ts"] --> ThemeChange["themeChange()"]
    MainTS --> LibsToggle["libsToggle()"]
    MainTS --> ModulesToggle["modulesOnlyToggle()"]
    
    ThemeChange --> SetConfigProps
    LibsToggle --> SetConfigProps  
    ModulesToggle --> SetConfigProps
```

**Configuration Architecture**

Configuration management handles:
- **Theme System**: Built-in themes loaded from assets directory, plus user-defined themes from userData/themes
- **Display Options**: `showLibs` and `showModules` flags control what symbols are displayed
- **Persistence**: Configuration stored in JSON format in Electron's userData directory

The configuration is initialized in the main process and passed to both the UI and parser processes. Menu actions in the main process update configuration and trigger corresponding changes in the parser process via IPC.

Sources: [src/electron/config.ts:16-70](), [main.ts:21-44]()

---

# Page: Inter-Process Communication

# Inter-Process Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/app.component.ts](src/app/app.component.ts)
- [src/electron/helpers/process.ts](src/electron/helpers/process.ts)
- [src/electron/model/background-app.ts](src/electron/model/background-app.ts)
- [src/electron/parser.ts](src/electron/parser.ts)

</details>



This document describes the inter-process communication (IPC) architecture that enables coordination between ngrev's three main processes: the Electron main process, the Angular renderer process, and the background parser process. The IPC system handles project loading, state transitions, data retrieval, and configuration management across process boundaries.

For information about the state management system that operates within the parser process, see [State Management System](#5.1). For details about the Angular UI components that initiate IPC calls, see [User Interface](#4).

## Architecture Overview

ngrev uses a three-process architecture where each process has distinct responsibilities:

```mermaid
graph TB
    subgraph RendererProcess["Angular Renderer Process"]
        AppComponent["AppComponent"]
        StateManager["StateManager"]
        ProjectProxy["ProjectProxy"] 
        IPCBus["IPCBus"]
    end
    
    subgraph MainProcess["Electron Main Process"]
        BackgroundApp["BackgroundApp"]
        TaskQueue["TaskQueue"]
        IpcMain["ipcMain handlers"]
    end
    
    subgraph ParserProcess["Background Parser Process"]
        BackgroundAppParser["BackgroundApp (parser)"]
        ParentProcess["ParentProcess"]
        ProjectAnalysis["Project & State Analysis"]
    end
    
    AppComponent --> IPCBus
    IPCBus -.->|"Electron IPC"| IpcMain
    IpcMain --> BackgroundApp
    BackgroundApp --> TaskQueue
    TaskQueue -.->|"Node.js child_process"| ParentProcess
    ParentProcess --> BackgroundAppParser
    BackgroundAppParser --> ProjectAnalysis
    
    ProjectAnalysis -.->|"Response"| ParentProcess
    ParentProcess -.->|"Node.js child_process"| TaskQueue
    TaskQueue --> BackgroundApp
    BackgroundApp --> IpcMain
    IpcMain -.->|"Electron IPC"| IPCBus
    IPCBus --> AppComponent
```

Sources: [src/app/app.component.ts:1-179](), [src/electron/model/background-app.ts:1-219](), [src/electron/parser.ts:1-263]()

## Process Coordination Layer

The `BackgroundApp` class in the main process serves as the central coordinator, managing communication between the Angular renderer and the parser process:

```mermaid
sequenceDiagram
    participant UI as "AppComponent"
    participant IPC as "IPCBus"
    participant Main as "BackgroundApp"
    participant Queue as "TaskQueue"
    participant Slave as "SlaveProcess"
    participant Parser as "BackgroundApp (parser)"
    
    UI->>IPC: "Project operation request"
    IPC->>Main: "Electron IPC message"
    Main->>Queue: "Enqueue task"
    Queue->>Slave: "Forward to child process"
    Slave->>Parser: "Node.js IPC message"
    Parser->>Parser: "Process request"
    Parser-->>Slave: "Response"
    Slave-->>Queue: "Task completion"
    Queue-->>Main: "Result"
    Main-->>IPC: "Success/error status"
    IPC-->>UI: "UI update"
```

The coordination layer includes several key components:

- **TaskQueue**: Serializes requests to prevent race conditions [src/electron/model/background-app.ts:26-42]()
- **SlaveProcess**: Manages the child parser process lifecycle [src/electron/helpers/process.ts:148-179]()
- **ParentProcess**: Handles IPC message routing in the parser process [src/electron/helpers/process.ts:121-146]()

Sources: [src/electron/model/background-app.ts:44-218](), [src/electron/helpers/process.ts:121-179]()

## IPC Message Types and Protocol

The system defines strongly-typed message structures for all IPC communications:

| Message Type | Purpose | Request Data | Response Data |
|--------------|---------|--------------|---------------|
| `LoadProject` | Initialize Angular project analysis | `tsconfig`, `showLibs`, `showModules` | Error status or success |
| `DirectStateTransition` | Navigate to specific symbol state | Symbol `id` | Availability boolean |
| `GetData` | Retrieve visualization data | None | `VisualizationConfig` |
| `GetSymbols` | Get all project symbols | None | `IdentifiedStaticSymbol[]` |
| `GetMetadata` | Get symbol metadata | Symbol `id` | `Metadata` object |
| `PrevState` | Navigate to previous state | None | Availability boolean |
| `ToggleLibs` | Toggle library visibility | None | Success status |
| `ToggleModules` | Toggle module visibility | None | Success status |

The message protocol uses a request-response pattern with typed interfaces:

```mermaid
classDiagram
    class IPCRequest {
        +topic: Message
    }
    
    class LoadProjectRequest {
        +topic: Message.LoadProject
        +tsconfig: string
        +showLibs: boolean
        +showModules: boolean
    }
    
    class DirectStateTransitionRequest {
        +topic: Message.DirectStateTransition
        +id: string
    }
    
    class GetDataRequest {
        +topic: Message.GetData
    }
    
    IPCRequest <|-- LoadProjectRequest
    IPCRequest <|-- DirectStateTransitionRequest
    IPCRequest <|-- GetDataRequest
```

Sources: [src/electron/helpers/process.ts:6-111](), [src/shared/ipc-constants.ts]()

## Renderer Process IPC Integration

The Angular renderer process uses several services to coordinate IPC communications:

```mermaid
graph LR
    subgraph AngularServices["Angular Services"]
        AppComponent["AppComponent"]
        StateManager["StateManager"] 
        ProjectProxy["ProjectProxy"]
        IPCBus["IPCBus"]
    end
    
    subgraph IPCOperations["IPC Operations"]
        LoadProject["Load Project"]
        StateTransition["State Transition"]
        GetData["Get Visualization Data"]
        ToggleSettings["Toggle Display Settings"]
    end
    
    AppComponent --> StateManager
    AppComponent --> ProjectProxy
    StateManager --> IPCBus
    ProjectProxy --> IPCBus
    
    IPCBus --> LoadProject
    IPCBus --> StateTransition
    IPCBus --> GetData
    IPCBus --> ToggleSettings
```

Key integration points in the renderer:

- **AppComponent**: Orchestrates UI interactions and delegates to service layers [src/app/app.component.ts:117-135]()
- **StateManager**: Manages application state transitions via IPC [src/app/app.component.ts:120-134]()
- **IPCBus**: Abstracts Electron IPC communication patterns [src/app/app.component.ts:89-110]()

The renderer also handles menu-driven IPC messages from the main process:

```typescript
// Theme change from menu
this._ipcBus.on(Message.ChangeTheme, (_: any, theme: string) => {
  this._ngZone.run(() => {
    this.theme = this.themes[theme];
    this._cd.markForCheck();
  });
});
```

Sources: [src/app/app.component.ts:88-111](), [src/app/model/ipc-bus.ts]()

## Parser Process Message Handling

The background parser process handles incoming requests through the `BackgroundApp` class, which maintains application state and coordinates with the Angular analysis engine:

```mermaid
graph TD
    subgraph ParserMessageFlow["Parser Process Message Flow"]
        ParentProcess["ParentProcess"]
        MessageRouter["Message Router"]
        ProjectManager["Project Manager"]
        StateStack["State Stack"]
        SymbolIndex["SymbolIndex"]
    end
    
    ParentProcess --> MessageRouter
    MessageRouter --> ProjectManager
    MessageRouter --> StateStack
    StateStack --> SymbolIndex
    
    MessageRouter -.->|"LoadProject"| ProjectManager
    MessageRouter -.->|"DirectStateTransition"| StateStack
    MessageRouter -.->|"GetData"| StateStack
    MessageRouter -.->|"GetSymbols"| SymbolIndex
```

Key message handlers in the parser process:

- **LoadProject**: Creates new `Project` instance and initializes `AppState` [src/electron/parser.ts:35-92]()
- **DirectStateTransition**: Navigates between different analysis states [src/electron/parser.ts:115-155]()
- **GetData**: Retrieves current state's visualization configuration [src/electron/parser.ts:201-220]()
- **GetSymbols**: Returns all indexed project symbols [src/electron/parser.ts:157-181]()

The parser maintains a stack of `State` objects representing the current analysis context [src/electron/parser.ts:31]().

Sources: [src/electron/parser.ts:29-262](), [src/electron/helpers/process.ts:121-146]()

## Error Handling and Status Management

The IPC system includes comprehensive error handling across all process boundaries:

```mermaid
graph LR
    subgraph ErrorFlow["Error Handling Flow"]
        ParserError["Parser Process Error"]
        MainError["Main Process Error"]
        RendererError["Renderer Process Error"]
    end
    
    subgraph StatusTypes["Status Types"]
        Success["Status.Success"]
        Failure["Status.Failure"]
    end
    
    ParserError --> MainError
    MainError --> RendererError
    
    Success -.-> RendererError
    Failure -.-> RendererError
```

Error handling mechanisms:

- **Parser Process**: Wraps request handlers in try-catch blocks [src/electron/helpers/process.ts:136-144]()
- **Main Process**: Uses success/error helper functions for consistent responses [src/electron/model/background-app.ts:14-20]()
- **Task Queue**: Ensures error recovery doesn't block subsequent operations [src/electron/model/background-app.ts:36-41]()

The system displays user-friendly error dialogs for critical failures like project parsing errors [src/app/app.component.ts:127-134]().

Sources: [src/electron/helpers/process.ts:134-145](), [src/electron/model/background-app.ts:14-20](), [src/app/app.component.ts:127-134]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [main.ts](main.ts)
- [src/app/home/home.component.html](src/app/home/home.component.html)
- [src/app/home/home.component.scss](src/app/home/home.component.scss)
- [src/app/model/configuration.ts](src/app/model/configuration.ts)
- [src/electron/config.ts](src/electron/config.ts)
- [src/electron/menu/application_menu_template.ts](src/electron/menu/application_menu_template.ts)
- [src/electron/menu/dev_menu_template.ts](src/electron/menu/dev_menu_template.ts)

</details>



This document covers how ngrev manages application settings, user preferences, themes, and their persistence across application sessions. Configuration management encompasses both the Electron main process configuration system and the Angular renderer process configuration service, including their synchronization via IPC.

For information about IPC message routing and coordination, see [Inter-Process Communication](#2.1). For details about the theme system's color mapping and visual styling, see [User Interface](#4).

## Configuration Architecture Overview

ngrev employs a dual-layer configuration architecture where the Electron main process manages persistent storage and the Angular renderer process provides a service interface for UI components.

```mermaid
graph TB
    subgraph "Main Process Configuration"
        getConfig["getConfig()"] --> ConfigFile["config.json<br/>User Data Directory"]
        setConfigProps["setConfigProps()"] --> ConfigFile
        ConfigFile --> ThemeFiles["Built-in & Custom Themes"]
        ConfigFile --> UserPrefs["User Preferences<br/>showLibs, showModules"]
    end
    
    subgraph "Menu System Integration"
        applicationMenuTemplate["applicationMenuTemplate()"] --> MenuItems["Menu Items<br/>Checkboxes & Radio Buttons"]
        MenuItems --> MenuActions["Menu Click Handlers"]
        MenuActions --> ConfigUpdates["Configuration Updates"]
    end
    
    subgraph "Renderer Process Configuration"
        ConfigurationService["Configuration Service"] --> IPCBus["IPCBus"]
        IPCBus --> ConfigMessage["Message.Config"]
    end
    
    subgraph "Application Lifecycle"
        MainProcess["main.ts initialization"] --> BackgroundApp["BackgroundApp.init()"]
        BackgroundApp --> InitialConfig["Initial Configuration"]
    end
    
    getConfig --> MenuItems
    ConfigUpdates --> setConfigProps
    ConfigMessage --> getConfig
    InitialConfig --> getConfig
    
    ConfigFile -.-> FileSystem["File System<br/>userData/config.json<br/>userData/themes/"]
```

**Configuration Flow Architecture**

Sources: [src/electron/config.ts:1-71](), [main.ts:1-131](), [src/electron/menu/application_menu_template.ts:1-122](), [src/app/model/configuration.ts:1-21]()

## Configuration Storage System

The configuration storage system is implemented in the `getConfig()` and `setConfigProps()` functions, which manage a JSON file in the Electron user data directory.

### Storage Structure

| Configuration Property | Type | Purpose | Default Value |
|----------------------|------|---------|---------------|
| `showLibs` | boolean | Controls visibility of library dependencies | `false` |
| `showModules` | boolean | Controls modules-only visualization mode | `false` |
| `theme` | string | Active theme name | `DefaultTheme` |
| `themes` | object | Available theme definitions | Built-in themes |

### Storage Implementation

The `getConfig()` function implements a fallback strategy for configuration loading:

1. **Primary Config**: Attempts to load `config.json` from user data directory
2. **Theme Discovery**: Scans for custom themes in `themes/` subdirectory  
3. **Built-in Fallback**: Merges built-in themes from assets directory
4. **Default Generation**: Creates default configuration if files are missing

```mermaid
flowchart TD
    Start["getConfig() called"] --> ReadConfig["Read config.json"]
    ReadConfig --> ConfigExists{"Config file exists?"}
    
    ConfigExists -->|Yes| ParseConfig["Parse JSON config"]
    ConfigExists -->|No| DefaultConfig["Return default config"]
    
    ParseConfig --> ReadThemes["Read themes directory"]
    ReadThemes --> ThemesExist{"Custom themes exist?"}
    
    ThemesExist -->|Yes| MergeThemes["Merge custom + built-in themes"]
    ThemesExist -->|No| BuiltInThemes["Use built-in themes only"]
    
    MergeThemes --> FinalConfig["Return merged configuration"]
    BuiltInThemes --> FinalConfig
    DefaultConfig --> BuiltInThemes
    
    FinalConfig --> End["Configuration ready"]
```

**Configuration Loading Flow**

Sources: [src/electron/config.ts:16-54]()

### Configuration Persistence

The `setConfigProps()` function handles configuration updates with atomic file operations:

```mermaid
sequenceDiagram
    participant Caller as "Configuration Caller"
    participant setConfigProps as "setConfigProps()"
    participant FileSystem as "File System"
    
    Caller->>setConfigProps: "Update config properties"
    setConfigProps->>FileSystem: "Read existing config.json"
    FileSystem-->>setConfigProps: "Current configuration or empty"
    setConfigProps->>setConfigProps: "Object.assign(existing, updates)"
    setConfigProps->>FileSystem: "writeFileSync(merged config)"
    FileSystem-->>setConfigProps: "Write complete"
    setConfigProps-->>Caller: "Configuration updated"
```

**Configuration Update Sequence**

Sources: [src/electron/config.ts:56-70]()

## Theme Management System

Theme management involves both built-in themes packaged with the application and custom user themes stored in the user data directory.

### Theme Discovery Process

The theme system scans multiple locations to build the complete theme catalog:

1. **Built-in Themes**: Located in `assets/*.theme.json` files
2. **Custom Themes**: Located in `userData/themes/*.json` files  
3. **Theme Merging**: Custom themes override built-in themes with the same name

```mermaid
graph LR
    subgraph "Built-in Themes"
        AssetsDir["assets/"] --> ThemeFiles["*.theme.json files"]
        ThemeFiles --> BuiltInMap["builtInThemesMap"]
    end
    
    subgraph "Custom Themes"
        UserData["userData/themes/"] --> CustomFiles["*.json files"]
        CustomFiles --> CustomMap["Custom themes array"]
    end
    
    subgraph "Theme Resolution"
        BuiltInMap --> ThemeMerge["Object.assign()"]
        CustomMap --> ThemeMerge
        ThemeMerge --> FinalThemes["Final themes object"]
    end
    
    FinalThemes --> ConfigThemes["config.themes"]
```

**Theme Discovery and Merging**

Sources: [src/electron/config.ts:8-14](), [src/electron/config.ts:29-32](), [src/electron/config.ts:46-52]()

## User Preferences Management

User preferences are managed through boolean flags that control visualization behavior and are persisted in the configuration file.

### Preference Toggle Functions

The main process defines toggle functions that update preferences and propagate changes:

| Function | Configuration Property | Menu Integration | IPC Message |
|----------|----------------------|------------------|-------------|
| `themeChange()` | `theme` | Radio button selection | `Message.ChangeTheme` |
| `libsToggle()` | `showLibs` | Checkbox state | `Message.ToggleLibsMenuAction` |
| `modulesOnlyToggle()` | `showModules` | Checkbox state | `Message.ToggleModulesMenuAction` |

```mermaid
flowchart TD
    MenuClick["Menu Item Clicked"] --> Handler["Menu Click Handler"]
    Handler --> ToggleFunction["Toggle Function<br/>(libsToggle, modulesOnlyToggle)"]
    
    ToggleFunction --> ReadConfig["getConfig()"]
    ReadConfig --> FlipValue["Flip boolean value"]
    FlipValue --> UpdateConfig["setConfigProps(newValue)"]
    
    UpdateConfig --> SendIPC["Send IPC Message"]
    SendIPC --> RendererUpdate["Renderer Process Update"]
    
    RendererUpdate --> UIRefresh["UI Component Refresh"]
```

**Preference Update Flow**

Sources: [main.ts:21-33](), [src/electron/menu/application_menu_template.ts:42-63]()

## Menu Integration

The application menu system reflects configuration state through checkbox and radio button menu items that are synchronized with the configuration.

### Menu State Synchronization

The `applicationMenuTemplate()` function creates menu items that display current configuration state:

```mermaid
graph TB
    subgraph "Menu Template Generation"
        applicationMenuTemplate["applicationMenuTemplate()"] --> MenuStructure["Menu Structure"]
        
        MenuStructure --> ThemeSubmenu["Themes Submenu"]
        MenuStructure --> LibsCheckbox["Show libs Checkbox"]
        MenuStructure --> ModulesCheckbox["Show modules only Checkbox"]
    end
    
    subgraph "Dynamic Menu State"
        getConfig --> CurrentTheme["config.theme"]
        getConfig --> ShowLibsState["config.showLibs"]
        getConfig --> ShowModulesState["config.showModules"]
        
        CurrentTheme --> ThemeRadio["Radio button checked state"]
        ShowLibsState --> LibsChecked["Checkbox checked state"]
        ShowModulesState --> ModulesChecked["Checkbox checked state"]
    end
    
    ThemeRadio --> ThemeSubmenu
    LibsChecked --> LibsCheckbox
    ModulesChecked --> ModulesCheckbox
```

**Menu Configuration State Binding**

### Menu Click Handlers

Menu items include click handlers that update configuration and notify the renderer process:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Menu as "Menu Item"
    participant Handler as "Click Handler"
    participant Config as "Configuration"
    participant IPC as "IPC System"
    participant Renderer as "Renderer Process"
    
    User->>Menu: "Click menu item"
    Menu->>Handler: "Execute click handler"
    Handler->>Config: "Update configuration"
    Config-->>Handler: "Configuration updated"
    Handler->>IPC: "Send IPC message"
    IPC->>Renderer: "Notify configuration change"
    Renderer->>Renderer: "Update UI state"
```

**Menu Action Processing**

Sources: [src/electron/menu/application_menu_template.ts:28-40](), [src/electron/menu/application_menu_template.ts:47-51](), [src/electron/menu/application_menu_template.ts:58-62]()

## IPC Configuration Communication

Configuration data flows between the main and renderer processes through the IPC system using the `Configuration` service and `IPCBus`.

### Renderer Process Configuration Service

The Angular `Configuration` service provides a promise-based interface for accessing configuration data from the renderer process:

```mermaid
graph LR
    subgraph "Angular Renderer Process"
        Component["UI Component"] --> ConfigService["Configuration Service"]
        ConfigService --> getConfigMethod["getConfig()"]
        getConfigMethod --> IPCBus["IPCBus.send()"]
    end
    
    subgraph "IPC Communication"
        IPCBus --> MessageConfig["Message.Config"]
        MessageConfig --> MainProcess["Main Process Handler"]
    end
    
    subgraph "Main Process Response"
        MainProcess --> getConfigFunction["getConfig() function"]
        getConfigFunction --> ConfigData["Configuration Data"]
        ConfigData --> IPCResponse["IPC Response"]
    end
    
    IPCResponse --> ConfigPromise["Promise<Config>"]
    ConfigPromise --> ThemeAssignment["Theme assignment & defaults"]
    ThemeAssignment --> FinalConfig["Final Configuration"]
```

**Configuration IPC Flow**

The service includes default value assignment to ensure configuration completeness:

```mermaid
flowchart TD
    IPCResponse["IPC Response Received"] --> AssignThemes["config.themes = Object.assign()"]
    AssignThemes --> CheckTheme["config.theme exists?"]
    
    CheckTheme -->|No| DefaultTheme["config.theme = DefaultTheme"]
    CheckTheme -->|Yes| ReturnConfig["Return configuration"]
    DefaultTheme --> ReturnConfig
    
    ReturnConfig --> ComponentUsage["Component receives configuration"]
```

**Configuration Post-processing**

Sources: [src/app/model/configuration.ts:13-19]()

## Configuration Initialization

Configuration is initialized during application startup through the main process lifecycle and the `BackgroundApp` initialization.

```mermaid
sequenceDiagram
    participant App as "Electron App"
    participant Main as "main.ts"
    participant Config as "Configuration System"
    participant BackgroundApp as "BackgroundApp"
    participant Menu as "Menu System"
    
    App->>Main: "Application ready event"
    Main->>Config: "getConfig()"
    Config-->>Main: "Initial configuration"
    Main->>Menu: "Build menu with config state"
    Menu-->>Main: "Menu template created"
    Main->>BackgroundApp: "backgroundApp.init(config)"
    BackgroundApp-->>Main: "Background app initialized"
    Main->>Main: "Create main window"
```

**Application Configuration Initialization**

Sources: [main.ts:97-98](), [main.ts:35-49]()

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/electron/model/project.ts](src/electron/model/project.ts)
- [src/electron/model/symbol-index.ts](src/electron/model/symbol-index.ts)
- [src/shared/data-format.ts](src/shared/data-format.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document covers the fundamental data types and structures that form the backbone of ngrev's visualization and analysis capabilities. These structures handle the representation of Angular projects as graphs, the indexing of symbols, and the configuration of visualizations.

For information about how these data structures are populated during Angular project analysis, see [Angular Analysis Engine](#5). For details on how they are consumed by the UI components, see [Visualization Components](#4.3).

## Graph Representation System

The core visualization system in ngrev represents Angular projects as directed graphs using a standardized graph data structure. The primary interfaces define nodes, edges, and complete graph configurations.

### Graph Structure

```mermaid
graph TB
    subgraph "Core Graph Types"
        Graph["Graph&lt;T&gt;<br/>nodes: Node&lt;T&gt;[]<br/>edges: Edge[]"]
        Node["Node&lt;T&gt;<br/>id: string<br/>label: string<br/>data?: T<br/>type?: SymbolType<br/>styles?: BoxTheme"]
        Edge["Edge<br/>from: string<br/>to: string<br/>direction?: Direction<br/>data?: any<br/>dashes?: boolean"]
    end
    
    subgraph "Symbol Classification"
        SymbolType["SymbolType<br/>angular: boolean<br/>type: SymbolTypes"]
        SymbolTypes["SymbolTypes enum<br/>Provider, Component<br/>Directive, Module<br/>Pipe, HtmlElement<br/>LazyModule, etc."]
    end
    
    subgraph "Configuration"
        VisualizationConfig["VisualizationConfig&lt;T&gt;<br/>layout?: Layout<br/>title: string<br/>graph: Graph&lt;T&gt;"]
        Layout["Layout enum<br/>HierarchicalLRDirected<br/>HierarchicalUDDirected<br/>Regular"]
        Direction["Direction enum<br/>From, To, Both"]
    end
    
    Graph --> Node
    Graph --> Edge
    Node --> SymbolType
    SymbolType --> SymbolTypes
    Edge --> Direction
    VisualizationConfig --> Graph
    VisualizationConfig --> Layout
```

The `Graph<T>` interface serves as the primary container for visualization data, where the generic type `T` represents the data payload attached to each node. Each `Node<T>` contains an identifier, display label, optional data payload, symbol type classification, and styling information. The `Edge` interface connects nodes with directional relationships and optional metadata.

Sources: [src/shared/data-format.ts:5-8](), [src/shared/data-format.ts:37-43](), [src/shared/data-format.ts:51-57]()

### Symbol Type Classification

The symbol classification system categorizes different Angular constructs for proper visualization and analysis:

| Symbol Type | Description | Usage |
|------------|-------------|-------|
| `Provider` | Injectable services and providers | Dependency injection analysis |
| `Component` | Angular components | Component hierarchy visualization |
| `Directive` | Structural and attribute directives | Template analysis |
| `Module` | NgModules | Module dependency graphs |
| `Pipe` | Transform pipes | Data flow analysis |
| `HtmlElement` | Plain HTML elements | Template structure |
| `LazyModule` | Lazy-loaded modules | Route-based module loading |

Sources: [src/shared/data-format.ts:10-23](), [src/shared/data-format.ts:32-35]()

## Symbol Indexing System

The symbol indexing system provides efficient lookup and categorization of Angular symbols discovered during project analysis. It maps symbol identifiers to both the raw symbol data and factory functions for creating appropriate state objects.

### Symbol Index Architecture

```mermaid
graph LR
    subgraph "Symbol Processing Pipeline"
        WorkspaceSymbols["WorkspaceSymbols<br/>(from ngast)"]
        SymbolIndexImpl["SymbolIndexImpl<br/>getIndex()<br/>clear()"]
        Index["Index<br/>Map&lt;string, SymbolData&gt;"]
    end
    
    subgraph "Symbol Data Structure"
        SymbolData["SymbolData&lt;T&gt;<br/>stateFactory: StateFactory<br/>symbol: Symbol&lt;T&gt;"]
        StateFactory["StateFactory<br/>() => State"]
    end
    
    subgraph "State Types"
        ProviderState["ProviderState"]
        PipeState["PipeState"] 
        DirectiveState["DirectiveState"]
        ModuleTreeState["ModuleTreeState"]
    end
    
    WorkspaceSymbols --> SymbolIndexImpl
    SymbolIndexImpl --> Index
    Index --> SymbolData
    SymbolData --> StateFactory
    StateFactory --> ProviderState
    StateFactory --> PipeState
    StateFactory --> DirectiveState
    StateFactory --> ModuleTreeState
```

The `SymbolIndex` singleton maintains a `Map<string, SymbolData<AnnotationNames>>` that associates symbol IDs with their corresponding data and state factory functions. When the `getIndex()` method is called with a `WorkspaceSymbols` context, it populates the index by iterating through different symbol types (injectables, pipes, modules, directives, components) and creating appropriate `SymbolData` entries.

Sources: [src/electron/model/symbol-index.ts:18](), [src/electron/model/symbol-index.ts:25-74]()

### Symbol Identification

Each symbol is uniquely identified using a combination of its file path and name:

```typescript
// From getId function
const symbolId = `${symbol.path}#${symbol.name}`;
```

This identifier format enables precise symbol lookup and prevents naming conflicts between symbols in different files. Additional utility functions classify symbols based on their file paths:

- `isAngularSymbol()` - Detects Angular framework symbols by checking for `node_modules/@angular` in the path
- `isThirdParty()` - Identifies third-party library symbols by checking for `node_modules` in the path

Sources: [src/shared/data-format.ts:85-87](), [src/shared/data-format.ts:96-102]()

## Configuration and Metadata Structures

The configuration system manages application settings, visualization parameters, and symbol metadata.

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "Application Configuration"
        Config["Config<br/>showLibs: boolean<br/>showModules: boolean<br/>theme: string<br/>themes: {[key: string]: Theme}"]
        Theme["Theme<br/>(from color-map)"]
    end
    
    subgraph "Visualization Configuration"
        VisualizationConfig2["VisualizationConfig&lt;T&gt;<br/>layout?: Layout<br/>title: string<br/>graph: Graph&lt;T&gt;"]
        Layout2["Layout<br/>HierarchicalLRDirected<br/>HierarchicalUDDirected<br/>Regular"]
    end
    
    subgraph "Symbol Metadata"
        Metadata["Metadata<br/>properties: StringPair[]<br/>filePath?: string | null"]
        StringPair["StringPair<br/>key: string<br/>value: string | null"]
        IdentifiedStaticSymbol["IdentifiedStaticSymbol<br/>id: string<br/>name: string<br/>annotation: AnnotationNames<br/>path: string"]
    end
    
    Config --> Theme
    VisualizationConfig2 --> Layout2
    Metadata --> StringPair
```

The `Config` interface controls global application behavior including library visibility (`showLibs`), module display (`showModules`), and theme selection. The `VisualizationConfig<T>` interface wraps graph data with layout preferences and titles for specific visualizations.

The `Metadata` interface provides a flexible key-value structure for attaching additional information to symbols, including file path references and arbitrary properties as `StringPair` objects.

Sources: [src/shared/data-format.ts:65-70](), [src/shared/data-format.ts:72-76](), [src/shared/data-format.ts:78-83]()

## Project Data Model

The project data model provides a high-level container for Angular project analysis results.

### Project Structure

```mermaid
graph LR
    subgraph "Project Loading"
        Project["Project<br/>projectSymbols?: WorkspaceSymbols<br/>load(tsconfig: string)"]
        WorkspaceSymbols2["WorkspaceSymbols<br/>(from ngast library)"]
        TsConfig["tsconfig.json<br/>(Angular project config)"]
    end
    
    TsConfig --> Project
    Project --> WorkspaceSymbols2
    WorkspaceSymbols2 --> SymbolIndexing["Symbol Indexing Process"]
```

The `Project` class serves as the entry point for loading and analyzing Angular projects. Its `load()` method accepts a path to a `tsconfig.json` file and creates a `WorkspaceSymbols` instance that represents the entire analyzed project structure.

Sources: [src/electron/model/project.ts:3-12]()

## Data Flow Integration

These core data structures work together in a well-defined pipeline:

1. **Project Loading**: `Project.load()` creates `WorkspaceSymbols` from tsconfig.json
2. **Symbol Indexing**: `SymbolIndex.getIndex()` processes `WorkspaceSymbols` into indexed `SymbolData` entries
3. **State Creation**: `StateFactory` functions create appropriate state objects for different symbol types
4. **Graph Generation**: State objects generate `VisualizationConfig<T>` containing `Graph<T>` data
5. **Rendering**: Graph data is consumed by visualization components

This architecture provides a clean separation between data representation, indexing, state management, and visualization concerns while maintaining type safety throughout the pipeline.

Sources: [src/shared/data-format.ts:1-103](), [src/electron/model/symbol-index.ts:1-82](), [src/electron/model/project.ts:1-12]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/app.component.html](src/app/app.component.html)
- [src/app/app.component.ts](src/app/app.component.ts)
- [src/app/components/visualizer/visualizer.component.ts](src/app/components/visualizer/visualizer.component.ts)
- [src/app/shared/spinner/spinner.component.html](src/app/shared/spinner/spinner.component.html)
- [src/app/shared/spinner/spinner.component.scss](src/app/shared/spinner/spinner.component.scss)
- [src/app/shared/spinner/spinner.component.ts](src/app/shared/spinner/spinner.component.ts)
- [src/main.ts](src/main.ts)

</details>



The User Interface section covers the Angular-based frontend architecture of ngrev, including the main components responsible for project loading, graph visualization, navigation, and user interactions. The UI is built as an Electron renderer process that communicates with the main process via IPC messaging.

For detailed information about specific UI subsystems, see [Application Shell](#4.1), [Project Loading Interface](#4.2), [Visualization Components](#4.3), and [Navigation and Search](#4.4). For details about the underlying data structures that drive the UI, see [Core Data Structures](#3).

## Frontend Architecture Overview

The ngrev UI follows a hierarchical Angular component architecture with `AppComponent` serving as the root orchestrator. The application uses reactive patterns with RxJS observables for state management and change detection optimization with `OnPush` strategy throughout.

### Component Hierarchy

```mermaid
graph TD
    AppComponent["AppComponent<br/>Main orchestrator"] --> HomeComponent["HomeComponent<br/>Project selection"]
    AppComponent --> VisualizerComponent["VisualizerComponent<br/>Graph container"]
    AppComponent --> QuickAccessComponent["QuickAccessComponent<br/>Symbol search"]
    AppComponent --> StateNavigationComponent["StateNavigationComponent<br/>History navigation"]
    AppComponent --> SpinnerComponent["SpinnerComponent<br/>Loading indicator"]
    
    VisualizerComponent --> NetworkComponent["NetworkComponent<br/>vis.js integration"]
    VisualizerComponent --> MetadataComponent["MetadataComponent<br/>Symbol details"]
    VisualizerComponent --> ColorLegendComponent["ColorLegendComponent<br/>Type legend"]
    
    AppComponent --> StateManager["StateManager<br/>State coordination"]
    AppComponent --> ProjectProxy["ProjectProxy<br/>Data interface"]
    AppComponent --> IPCBus["IPCBus<br/>Process communication"]
    AppComponent --> Configuration["Configuration<br/>Settings management"]
```

Sources: [src/app/app.component.ts:1-179](), [src/app/app.component.html:1-36](), [src/app/components/visualizer/visualizer.component.ts:1-215]()

### UI State Management

The UI operates in distinct modes based on application state, with conditional rendering controlled by reactive properties:

| State | Condition | Components Rendered |
|-------|-----------|-------------------|
| Initial | `!projectSet` | `HomeComponent` |
| Loading | `projectSet && loading` | `SpinnerComponent` |
| Visualization | `initialized` | `VisualizerComponent`, `QuickAccessComponent`, `StateNavigationComponent` |
| Navigation | `manager.getHistory().length > 1` | Back button, `StateNavigationComponent` |

### Data Flow Architecture

```mermaid
graph LR
    User["User Action"] --> AppComponent["AppComponent<br/>Event coordination"]
    AppComponent --> StateManager["StateManager<br/>State transitions"]
    AppComponent --> ProjectProxy["ProjectProxy<br/>Data fetching"]
    
    ProjectProxy --> IPCBus["IPCBus<br/>IPC messaging"]
    IPCBus --> BackgroundProcess["Background Process<br/>Angular analysis"]
    
    BackgroundProcess --> VisualizationConfig["VisualizationConfig<br/>Graph data"]
    VisualizationConfig --> VisualizerComponent["VisualizerComponent<br/>Data processing"]
    VisualizerComponent --> NetworkComponent["NetworkComponent<br/>vis.js rendering"]
    
    StateManager --> Memento["Memento<br/>State snapshots"]
    StateManager --> StateNavigationComponent["StateNavigationComponent<br/>History display"]
    
    Configuration["Configuration<br/>Theme management"] --> Theme["Theme<br/>Color schemes"]
    Theme --> VisualizerComponent
    Theme --> HomeComponent["HomeComponent"]
```

Sources: [src/app/app.component.ts:56-86](), [src/app/app.component.ts:117-135](), [src/app/components/visualizer/visualizer.component.ts:53-151]()

## Theme System Integration

The UI implements a comprehensive theme system that cascades through all components. Theme management is centralized in the `Configuration` service and propagated via input properties:

```mermaid
graph TD
    Configuration["Configuration<br/>Theme management"] --> AppComponent["AppComponent<br/>theme: Theme"]
    AppComponent --> VisualizerComponent["VisualizerComponent<br/>@Input() theme"]
    AppComponent --> HomeComponent["HomeComponent<br/>@Input() theme"]
    AppComponent --> QuickAccessComponent["QuickAccessComponent<br/>@Input() theme"]
    AppComponent --> StateNavigationComponent["StateNavigationComponent<br/>@Input() theme"]
    AppComponent --> SpinnerComponent["SpinnerComponent<br/>@Input() theme"]
    
    VisualizerComponent --> ColorMapping["Color mapping<br/>SymbolTypes → BoxTheme"]
    VisualizerComponent --> ArrowStyling["Arrow styling<br/>theme.arrow"]
```

Sources: [src/app/app.component.ts:64-70](), [src/app/app.component.ts:89-94](), [src/app/components/visualizer/visualizer.component.ts:58-87]()

## Change Detection Strategy

The UI uses `OnPush` change detection strategy throughout to optimize performance. Manual change detection triggering is implemented via `ChangeDetectorRef.markForCheck()` calls in response to asynchronous operations:

- State transitions [src/app/app.component.ts:167-169]()
- Theme changes [src/app/app.component.ts:91-93]()
- Metadata loading [src/app/components/visualizer/visualizer.component.ts:166-169]()
- IPC message handling [src/app/app.component.ts:96-101]()

## Event Handling Patterns

The UI implements several event handling patterns for user interactions:

### Symbol Selection Flow
1. User selects symbol in `QuickAccessComponent`
2. `AppComponent.selectSymbol()` extracts symbol ID [src/app/app.component.ts:151-155]()
3. `AppComponent.tryChangeState()` initiates state transition [src/app/app.component.ts:137-149]()
4. `StateManager` processes the transition
5. UI updates via change detection

### Keyboard Navigation
Global keyboard event handling for navigation:
- Backspace key triggers `prevState()` when quick access is hidden [src/app/app.component.ts:77-85]()
- History navigation through `StateNavigationComponent`

### IPC Integration
The UI responds to IPC messages from the main process:
- Theme changes via `Message.ChangeTheme` [src/app/app.component.ts:89-94]()
- Menu actions for toggling libraries/modules [src/app/app.component.ts:95-110]()

Sources: [src/app/app.component.ts:77-111](), [src/app/app.component.ts:151-178]()

---

# Page: Application Shell

# Application Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/app.component.html](src/app/app.component.html)
- [src/app/app.component.ts](src/app/app.component.ts)
- [src/app/shared/spinner/spinner.component.html](src/app/shared/spinner/spinner.component.html)
- [src/app/shared/spinner/spinner.component.scss](src/app/shared/spinner/spinner.component.scss)
- [src/app/shared/spinner/spinner.component.ts](src/app/shared/spinner/spinner.component.ts)

</details>



The Application Shell is the top-level orchestrator of ngrev's Angular user interface, implemented as the `AppComponent`. This component manages the overall application state, coordinates child components, handles project loading, and provides the foundation for state navigation and theme management. 

For information about the individual child components like the visualizer and home screen, see [Visualization Components](#4.3) and [Project Loading Interface](#4.2). For details about the underlying state management system, see [State Management System](#5.1).

## Core Orchestration Role

The `AppComponent` serves as the central coordinator for the entire user interface. It manages the application's primary workflow: project selection, Angular analysis, and interactive visualization. The component conditionally renders different views based on the current application state and coordinates data flow between child components.

The component maintains several key state properties that determine which UI components are displayed:
- `projectSet` - Controls whether to show the home screen or visualization interface
- `loading` - Manages loading spinner visibility during async operations  
- `initialized` - Tracks when analysis data is ready for visualization

**Component State Management**
```mermaid
stateDiagram-v2
    [*] --> Home : "!projectSet"
    Home --> Loading : "onProject()"
    Loading --> Visualization : "initialized && !loading"
    Loading --> Error : "catch error"
    Error --> Home : "reset"
    Visualization --> Loading : "tryChangeState()"
    Loading --> Visualization : "state change complete"
    
    state Loading {
        [*] --> SpinnerVisible
        SpinnerVisible --> SpinnerHidden : "_stopLoading()"
    }
```

Sources: [src/app/app.component.ts:31-40](), [src/app/app.component.html:16-35]()

## Component Hierarchy and Dependencies

The `AppComponent` orchestrates five main child components, each responsible for specific aspects of the user interface. The component uses Angular's dependency injection to access core services for state management, project data, and inter-process communication.

**Application Shell Architecture**
```mermaid
graph TD
    AppComponent["AppComponent<br/>Main Orchestrator"] --> HomeComponent["HomeComponent<br/>Project Selection"]
    AppComponent --> VisualizerComponent["VisualizerComponent<br/>Graph Visualization"]
    AppComponent --> QuickAccessComponent["QuickAccessComponent<br/>Symbol Search"]
    AppComponent --> StateNavigationComponent["StateNavigationComponent<br/>History Navigation"]
    AppComponent --> SpinnerComponent["SpinnerComponent<br/>Loading Indicator"]
    
    AppComponent --> StateManager["StateManager<br/>State & History"]
    AppComponent --> ProjectProxy["ProjectProxy<br/>Data Interface"]
    AppComponent --> IPCBus["IPCBus<br/>Process Communication"]
    AppComponent --> Configuration["Configuration<br/>Settings & Themes"]
    
    StateManager --> |"getCurrentState()"| VisualizationConfig["VisualizationConfig<br/>Graph Data"]
    StateManager --> |"getHistory()"| MementoArray["Memento[]<br/>State History"]
    
    Configuration --> |"getConfig()"| ConfigObject["Config<br/>Themes & Settings"]
    ProjectProxy --> |"getSymbols()"| SymbolArray["IdentifiedStaticSymbol[]<br/>Search Data"]
```

The constructor initializes these dependencies and sets up reactive streams for window resizing and keyboard events. Configuration is loaded asynchronously to initialize themes and display settings.

Sources: [src/app/app.component.ts:56-86](), [src/app/app.component.html:1-36]()

## State Navigation and History Management

The application shell implements a sophisticated navigation system that allows users to move through different views of their Angular project. The `StateManager` maintains a history of visited states as `Memento` objects, enabling both forward navigation to new states and backward navigation through history.

**State Navigation Flow**
```mermaid
sequenceDiagram
    participant User
    participant AppComponent
    participant StateManager
    participant ChildComponent
    
    User->>AppComponent: "Select symbol/node"
    AppComponent->>AppComponent: "tryChangeState(id)"
    AppComponent->>StateManager: "tryChangeState(id)"
    StateManager->>StateManager: "Create new state"
    StateManager-->>AppComponent: "State changed"
    AppComponent->>ChildComponent: "Update visualization"
    
    Note over User,ChildComponent: Back Navigation
    User->>AppComponent: "Backspace key / Back button"
    AppComponent->>AppComponent: "prevState()"
    AppComponent->>StateManager: "getHistory()"
    StateManager-->>AppComponent: "Memento[]"
    AppComponent->>AppComponent: "restoreMemento(previous)"
    AppComponent->>StateManager: "restoreMemento(memento)"
    StateManager-->>AppComponent: "State restored"
```

The component provides multiple navigation mechanisms:
- **Keyboard shortcut**: Backspace key triggers `prevState()` when quick access is hidden
- **Back button**: Visible when history contains multiple states
- **State navigation bar**: Allows jumping to any previous state
- **Symbol selection**: Direct navigation via `tryChangeState()`

Sources: [src/app/app.component.ts:172-177](), [src/app/app.component.ts:137-149](), [src/app/app.component.ts:78-85](), [src/app/app.component.html:1-13]()

## Project Loading and Error Handling

The application shell manages the complete project loading workflow, from file selection through Angular analysis completion. The `onProject()` method coordinates this multi-step process and provides comprehensive error handling.

The loading sequence involves:
1. Setting `projectSet = true` to hide the home component
2. Activating loading spinner via `_startLoading()`
3. Delegating to `StateManager.loadProject()` for Angular analysis
4. Populating symbol search data via `ProjectProxy.getSymbols()`
5. Deactivating spinner and enabling visualization

When errors occur during project loading, the application displays a native Electron error dialog with detailed error information and returns to the home screen. This ensures users receive clear feedback about parsing failures and can attempt to load a different project.

**Loading State Management**
```mermaid
stateDiagram-v2
    [*] --> ReadyForProject
    ReadyForProject --> Loading : "onProject()"
    Loading --> SymbolsLoaded : "success"
    Loading --> ErrorState : "catch error"
    SymbolsLoaded --> Visualization : "analysis complete"
    ErrorState --> ReadyForProject : "show error dialog"
    
    state Loading {
        [*] --> SpinnerActive
        SpinnerActive --> ProjectParsing : "manager.loadProject()"
        ProjectParsing --> SymbolExtraction : "project loaded"
        SymbolExtraction --> SpinnerInactive : "_stopLoading()"
    }
```

Sources: [src/app/app.component.ts:117-135](), [src/app/app.component.ts:45-52]()

## Theme and Configuration Integration

The application shell integrates with ngrev's theme system and responds to configuration changes from the Electron main process. Theme data is loaded during component initialization and applied throughout the component tree via property binding.

The component listens for IPC messages to handle menu-driven configuration changes:
- `Message.ChangeTheme` - Updates the active theme when changed via application menu
- `Message.ToggleLibsMenuAction` - Shows/hides library dependencies in visualization
- `Message.ToggleModulesMenuAction` - Shows/hides module relationships in visualization

These menu actions trigger state reloading to reflect the new configuration in the visualization. The `NgZone.run()` wrapper ensures Angular change detection runs properly for IPC-triggered updates.

| Configuration Property | Purpose | Default Source |
|----------------------|---------|----------------|
| `theme` | Active color scheme | `config.themes[config.theme]` |
| `themes` | Available color schemes | `config.themes` |
| `showLibs` | Display library dependencies | `config.showLibs` |
| `showModules` | Display module relationships | `config.showModules` |

Sources: [src/app/app.component.ts:64-70](), [src/app/app.component.ts:89-111]()

## Responsive Design and Window Management

The application shell implements responsive design through reactive window width monitoring. The `maxWidth$` observable tracks window resize events with debouncing to optimize performance during continuous resizing.

This reactive width value is passed to the `StateNavigationComponent` to enable responsive layout adjustments for the navigation breadcrumb system. The component uses RxJS operators to create an efficient resize handling pipeline that starts with the current window width and updates on subsequent resize events.

Sources: [src/app/app.component.ts:72-76](), [src/app/app.component.html:7-14]()

---

# Page: Project Loading Interface

# Project Loading Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [src/app/home/home.component.html](src/app/home/home.component.html)
- [src/app/home/home.component.scss](src/app/home/home.component.scss)
- [src/app/home/home.component.ts](src/app/home/home.component.ts)
- [src/app/model/configuration.ts](src/app/model/configuration.ts)
- [src/app/shared/utils.ts](src/app/shared/utils.ts)

</details>



This document covers the user interface components and mechanisms responsible for project selection and loading in ngrev. The project loading interface allows users to select Angular projects by choosing their `tsconfig.json` files, which initiates the analysis pipeline. 

For information about the core analysis engine that processes the loaded projects, see [Angular Analysis Engine](#5). For details about the overall application shell that coordinates this interface, see [Application Shell](#4.1).

## Purpose and Scope

The project loading interface handles the initial user interaction flow where users select Angular projects for analysis. This system is implemented primarily through the `HomeComponent` and associated services, providing a simple file selection dialog that accepts `tsconfig.json` files as project entry points.

## Component Architecture

The project loading interface is built around the `HomeComponent` class, which serves as the primary entry point for project selection.

```mermaid
graph TD
    HomeComponent["HomeComponent<br/>Project Selection UI"]
    FileDialogService["FileDialogService<br/>File System Access"]
    ProjectLoadEvent["ProjectLoadEvent<br/>Event Data Structure"]
    AppComponent["AppComponent<br/>Parent Orchestrator"]
    Theme["Theme<br/>Visual Styling"]
    
    HomeComponent --> FileDialogService
    HomeComponent --> ProjectLoadEvent
    AppComponent --> HomeComponent
    Theme --> HomeComponent
    
    HomeComponent -.->|"@Output() project"| AppComponent
    AppComponent -.->|"@Input() theme"| HomeComponent
```

**Component Structure:**

| Property | Type | Purpose |
|----------|------|---------|
| `theme` | `Theme` | Input property for visual styling |
| `project` | `EventEmitter<ProjectLoadEvent>` | Output event emitter for project selection |
| `_dialog` | `FileDialogService` | Injected service for file system access |

Sources: [src/app/home/home.component.ts:6-33]()

## Project Selection Flow

The project loading process follows a straightforward user interaction pattern centered around the `loadProject()` method.

### User Interface Elements

The interface presents a minimal design with a single action button:

```mermaid
sequenceDiagram
    participant User
    participant HomeComponent
    participant FileDialogService
    participant AppComponent
    
    User->>HomeComponent: "Click 'Select Project' button"
    HomeComponent->>FileDialogService: "open({properties: ['openFile', 'multiSelections']})"
    FileDialogService->>FileDialogService: "Display OS file dialog"
    FileDialogService-->>HomeComponent: "Promise<{filePaths: string[]}>"
    HomeComponent->>HomeComponent: "Check filePaths[0] exists"
    HomeComponent->>AppComponent: "project.emit({tsconfig: filePaths[0]})"
```

The HTML template contains only essential elements:
- A wrapper div with theme-based background styling
- A button with the `ngrev-button` directive that triggers project loading

Sources: [src/app/home/home.component.html:1-4](), [src/app/home/home.component.ts:18-25]()

## File Dialog Integration

The `FileDialogService` handles the native file system interaction through Electron's file dialog capabilities.

### Dialog Configuration

The file dialog is configured with specific properties:
- `openFile`: Allows selection of individual files
- `multiSelections`: Enables selection of multiple files (though only the first is used)

### File Path Processing

```mermaid
flowchart TD
    DialogOpen["FileDialog.open()"]
    Response["filePaths: string[]"]
    Validation["Check filePaths[0] exists"]
    EmitEvent["Emit ProjectLoadEvent"]
    
    DialogOpen --> Response
    Response --> Validation
    Validation -->|"Valid path"| EmitEvent
    Validation -->|"No path"| NoAction["No action taken"]
```

The component expects `tsconfig.json` files as project entry points, though the file dialog itself doesn't enforce specific file extensions.

Sources: [src/app/home/home.component.ts:19-24]()

## Event Handling and Data Flow

### ProjectLoadEvent Structure

The `ProjectLoadEvent` interface defines the data structure emitted when a project is selected:

```typescript
// From home module
interface ProjectLoadEvent {
  tsconfig: string;  // File path to the selected tsconfig.json
}
```

### Event Emission Pattern

The component uses Angular's `@Output()` decorator pattern:
1. User interaction triggers `loadProject()`
2. File dialog returns selected file paths
3. First valid path is wrapped in `ProjectLoadEvent`
4. Event is emitted to parent `AppComponent`

Sources: [src/app/home/home.component.ts:14](), [src/app/home/home.component.ts:22]()

## Theme Integration

The component integrates with ngrev's theme system through the `backgroundColor` getter property.

### Theme Property Binding

```mermaid
graph LR
    ConfigService["Configuration Service"]
    AppComponent["AppComponent"]
    HomeComponent["HomeComponent"]
    BackgroundStyle["Dynamic Background"]
    
    ConfigService --> AppComponent
    AppComponent -.->|"@Input() theme"| HomeComponent
    HomeComponent --> BackgroundStyle
```

### Background Color Logic

The `backgroundColor` getter implements safe theme access:
- Returns `undefined` if no theme is provided
- Extracts `background` property from the current theme
- Applied directly to the wrapper div via `[style.background-color]` binding

Sources: [src/app/home/home.component.ts:27-32](), [src/app/home/home.component.html:1]()

## Component Styling Architecture

The styling system uses SCSS with a flexible layout approach:

| Selector | Properties | Purpose |
|----------|------------|---------|
| `:host` | `width: 100%; height: 100%` | Full viewport coverage |
| `.wrapper` | `display: flex; flex-direction: column; justify-content: center` | Centered vertical layout |

The styling ensures the component fills the available space and centers the project selection button both horizontally and vertically.

Sources: [src/app/home/home.component.scss:1-12]()

## Integration with Application Architecture

The `HomeComponent` operates as a specialized child component within the broader application shell, handling the specific responsibility of project initialization while delegating file system operations to dedicated services and emitting results to parent components for further processing.

Sources: [src/app/home/home.component.ts:1-4](), [src/app/home/home.component.ts:16]()

---

# Page: Visualization Components

# Visualization Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/quick-access/quick-access.component.html](src/app/components/quick-access/quick-access.component.html)
- [src/app/components/visualizer/metadata/metadata.component.html](src/app/components/visualizer/metadata/metadata.component.html)
- [src/app/components/visualizer/metadata/metadata.component.ts](src/app/components/visualizer/metadata/metadata.component.ts)
- [src/app/components/visualizer/network/network.component.ts](src/app/components/visualizer/network/network.component.ts)
- [src/app/components/visualizer/visualizer.component.html](src/app/components/visualizer/visualizer.component.html)
- [src/app/components/visualizer/visualizer.component.ts](src/app/components/visualizer/visualizer.component.ts)
- [src/main.ts](src/main.ts)

</details>



This section covers the frontend visualization system responsible for rendering graph-based representations of Angular project structure. The visualization components transform analyzed Angular symbols into interactive network graphs using the vis.js library. This includes the main graph rendering, node interaction handling, metadata display, and visual theming.

For information about the underlying data structures that feed these visualization components, see [Core Data Structures](#3). For details about the Angular analysis engine that produces the symbol data, see [Angular Analysis Engine](#5).

## Architecture Overview

The visualization system follows a layered component architecture where data flows from high-level visualization configurations down to low-level rendering components.

### Component Hierarchy

```mermaid
graph TD
    VisualizerComponent["VisualizerComponent<br/>Main Orchestrator"] --> NetworkComponent["NetworkComponent<br/>vis.js Wrapper"]
    VisualizerComponent --> MetadataComponent["MetadataComponent<br/>Symbol Details"]
    VisualizerComponent --> ColorLegendComponent["ColorLegendComponent<br/>Type Legend"]
    
    NetworkComponent --> VisJS["vis.js Network<br/>Graph Rendering"]
    NetworkComponent --> ExportToImageService["ExportToImageService<br/>Image Export"]
    
    VisualizerComponent --> StateManager["StateManager<br/>Metadata Retrieval"]
    NetworkComponent --> IPCBus["IPCBus<br/>Menu Commands"]
    
    AppComponent["AppComponent"] --> VisualizerComponent
    AppComponent --> |"theme$"| VisualizerComponent
    AppComponent --> |"data: VisualizationConfig"| VisualizerComponent
```

Sources: [src/app/components/visualizer/visualizer.component.ts:1-214](), [src/app/components/visualizer/network/network.component.ts:1-122](), [src/app/components/visualizer/metadata/metadata.component.ts:1-14]()

### Data Transformation Pipeline

The visualization system transforms structured data through several stages before rendering:

```mermaid
graph LR
    VisualizationConfig["VisualizationConfig<br/>{graph, layout, title}"] --> DataProcessing["Data Processing<br/>VisualizerComponent"]
    
    DataProcessing --> NodeStyling["Node Styling<br/>Apply Theme Colors"]
    DataProcessing --> EdgeStyling["Edge Styling<br/>Apply Arrows & Colors"] 
    DataProcessing --> LayoutConfig["Layout Configuration<br/>Hierarchical/Regular"]
    
    NodeStyling --> DataSet1["DataSet<Node>"]
    EdgeStyling --> DataSet2["DataSet<Edge>"]
    LayoutConfig --> Options["vis.js Options"]
    
    DataSet1 --> NetworkConfig["NetworkConfig"]
    DataSet2 --> NetworkConfig
    Options --> NetworkConfig
    
    NetworkConfig --> VisJSNetwork["vis.js Network<br/>DOM Rendering"]
```

Sources: [src/app/components/visualizer/visualizer.component.ts:54-151]()

## Core Components

### VisualizerComponent

The `VisualizerComponent` serves as the main orchestrator for graph visualization, handling data transformation, theming, and coordinating child components.

#### Key Responsibilities

| Responsibility | Implementation Details |
|---|---|
| **Data Transformation** | Converts `VisualizationConfig<any>` input to `NetworkConfig` for vis.js rendering |
| **Theme Application** | Maps symbol types to visual styles using `Theme` objects and `BoxTheme` configurations |
| **Layout Management** | Configures hierarchical vs regular layouts based on `Layout` enum values |
| **Node Interaction** | Handles selection, highlighting, and context menu events from network |
| **Metadata Display** | Retrieves and displays symbol metadata through `StateManager.getMetadata()` |

The component uses RxJS streams to combine data and theme inputs:

```typescript
combineLatest([this._data, this.theme$]).pipe(
  map(([data, theme]: [VisualizationConfig<any>, Theme]) => {
    // Transform data with theming applied
  })
)
```

Sources: [src/app/components/visualizer/visualizer.component.ts:53-151]()

#### Symbol Type Mapping

The component maintains a mapping between internal symbol types and display names:

| Symbol Type | Display Name | Usage |
|---|---|---|
| `SymbolTypes.Component` | "Component" | Angular components |
| `SymbolTypes.Directive` | "Directive" | Angular directives |
| `SymbolTypes.Module` | "Module" | Angular modules |
| `SymbolTypes.LazyModule` | "Lazy Module" | Lazy-loaded modules |
| `SymbolTypes.Provider` | "Provider" | Injectable services |
| `SymbolTypes.Pipe` | "Pipe" | Angular pipes |

Sources: [src/app/components/visualizer/visualizer.component.ts:12-24]()

### NetworkComponent

The `NetworkComponent` provides a thin wrapper around the vis.js `Network` class, handling DOM integration and event management.

#### Event Handling System

```mermaid
sequenceDiagram
    participant User
    participant NetworkComponent
    participant VisJSNetwork["vis.js Network"]
    participant VisualizerComponent
    
    User->>VisJSNetwork: "Single Click"
    VisJSNetwork->>NetworkComponent: "click event"
    NetworkComponent->>NetworkComponent: "setTimeout(200ms)"
    NetworkComponent->>VisualizerComponent: "highlight.emit(nodeId)"
    
    User->>VisJSNetwork: "Double Click"
    VisJSNetwork->>NetworkComponent: "doubleClick event"
    NetworkComponent->>NetworkComponent: "clearTimeout()"
    NetworkComponent->>VisualizerComponent: "select.emit(nodeId)"
    
    User->>VisJSNetwork: "Right Click"
    VisJSNetwork->>NetworkComponent: "oncontext event"
    NetworkComponent->>VisualizerComponent: "contextMenu.emit(nodeId)"
```

Sources: [src/app/components/visualizer/network/network.component.ts:74-120]()

#### Key Features

| Feature | Implementation | Code Location |
|---|---|---|
| **View Persistence** | Maintains scale and position when updating data for same title | [network.component.ts:31-47]() |
| **Zone Management** | Runs vis.js operations outside Angular zone for performance | [network.component.ts:30-48]() |
| **Export Integration** | Enables image export by providing canvas element to service | [network.component.ts:50-53]() |
| **IPC Integration** | Listens for `Message.FitView` commands to fit graph to viewport | [network.component.ts:78-80]() |

### MetadataComponent

The `MetadataComponent` provides a simple tabular display for symbol metadata.

#### Structure

The component renders metadata as a themed table with key-value pairs:

```html
<table *ngIf="metadata" [style.background]="theme.legend.background">
  <thead [style.color]="theme.legend.title">
    <th [style.border]="theme.legend.border">Name</th>
    <th [style.border]="theme.legend.border">Value</th>
  </thead>
  <tbody [style.color]="theme.legend.font">
    <tr *ngFor="let pair of metadata.properties">
      <td [style.border]="theme.legend.border">{{pair.key}}</td>
      <td [style.border]="theme.legend.border">{{pair.value}}</td>
    </tr>
  </tbody>
</table>
```

Sources: [src/app/components/visualizer/metadata/metadata.component.html:1-12](), [src/app/components/visualizer/metadata/metadata.component.ts:1-14]()

## User Interaction Flow

The visualization system supports multiple interaction patterns for exploring Angular project structure:

### Node Selection and Navigation

```mermaid
stateDiagram-v2
    [*] --> GraphDisplayed: "Load Project"
    
    GraphDisplayed --> NodeHighlighted: "Single Click Node"
    NodeHighlighted --> MetadataShown: "StateManager.getMetadata()"
    MetadataShown --> GraphDisplayed: "Click Elsewhere"
    
    GraphDisplayed --> NodeSelected: "Double Click Node"
    NodeSelected --> StateTransition: "select.emit(nodeId)"
    StateTransition --> NewGraphDisplayed: "New VisualizationConfig"
    NewGraphDisplayed --> GraphDisplayed: "Navigation Complete"
    
    GraphDisplayed --> ContextMenu: "Right Click Node"
    ContextMenu --> FileOpen: "Select 'Open File'"
    ContextMenu --> NodeSelected: "Select 'Select'"
    ContextMenu --> MetadataShown: "Select 'View Metadata'"
    ContextMenu --> GraphDisplayed: "Cancel"
```

Sources: [src/app/components/visualizer/visualizer.component.ts:154-213](), [src/app/components/visualizer/network/network.component.ts:92-120]()

### Context Menu Operations

The `VisualizerComponent` creates native Electron context menus with the following options:

| Menu Item | Condition | Action |
|---|---|---|
| **Open File** | `metadata.filePath` exists | Opens file in system default application |
| **Select** | Always available | Triggers node selection and state transition |
| **View Metadata** | `metadata` exists | Displays metadata in MetadataComponent |

The context menu uses Electron's native `Menu` and `MenuItem` APIs:

```typescript
const { Menu, MenuItem } = window.require('electron').remote;
const menu = new Menu();
menu.append(new MenuItem({
  label: 'Open File',
  click() {
    window.require('electron').shell.openPath(metadata.filePath);
  }
}));
```

Sources: [src/app/components/visualizer/visualizer.component.ts:172-213]()

## Layout and Rendering Configuration

### Layout Types

The visualization system supports multiple layout algorithms configured through the `Layout` enum:

| Layout Type | Configuration | Use Case |
|---|---|---|
| **Hierarchical (Default)** | `sortMethod: 'directed'`, `direction: 'LR'` | Component dependency trees |
| **Regular** | `hierarchical: false`, `improvedLayout: true` | Non-hierarchical relationships |
| **Hierarchical UD** | `direction: 'UD'`, `nodeSpacing: 200` | Top-down module structures |

Sources: [src/app/components/visualizer/visualizer.component.ts:88-112]()

### Node and Edge Styling

The vis.js configuration applies consistent styling across all visualizations:

```typescript
nodes: {
  shape: 'box',
  shapeProperties: {
    borderRadius: 1,
    interpolation: true,
    borderDashes: false
  }
}
```

Edge styling includes directional arrows based on the `Direction` enum:
- `Direction.To` → `arrows: 'to'`
- `Direction.From` → `arrows: 'from'`  
- `Direction.Both` → `arrows: 'from, to'`

Sources: [src/app/components/visualizer/visualizer.component.ts:72-86](), [src/app/components/visualizer/visualizer.component.ts:138-147]()

---

# Page: Navigation and Search

# Navigation and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/app.component.ts](src/app/app.component.ts)
- [src/app/components/state-navigation/state-navigation.component.ts](src/app/components/state-navigation/state-navigation.component.ts)

</details>



This document covers the navigation and search functionality in ngrev's user interface. The system provides two primary mechanisms for navigating through Angular project analysis: **state-based history navigation** and **symbol search**. The state navigation allows users to move through their analysis history, while the quick access search enables rapid symbol lookup and navigation.

For information about the overall UI architecture, see [User Interface](#4). For details about the underlying state management system, see [State Management System](#5.1).

## Purpose and Components

The navigation and search system consists of two main components:

| Component | Purpose | Location |
|-----------|---------|----------|
| `StateNavigationComponent` | Visual history navigation with breadcrumb-style interface | [src/app/components/state-navigation/state-navigation.component.ts]() |
| `QuickAccessComponent` | Symbol search and quick navigation | Referenced in [src/app/app.component.ts:22]() |

## State Navigation System

### History Navigation Component

The `StateNavigationComponent` provides a visual breadcrumb-style interface for navigating through analysis history using `Memento` objects.

#### Core Navigation Flow

```mermaid
graph LR
    User["User Interaction"] --> StateNav["StateNavigationComponent"]
    StateNav --> Memento["Memento Selection"]
    Memento --> AppComponent["AppComponent.restoreMemento()"]
    AppComponent --> StateManager["StateManager.restoreMemento()"]
    StateManager --> VisualizationUpdate["Update Visualization"]
    
    StateNav --> Tooltip["Tooltip Display"]
    StateNav --> VisibleItems["getRenderableItems()"]
    VisibleItems --> ResponsiveDisplay["Responsive Display Logic"]
```

**Sources:** [src/app/components/state-navigation/state-navigation.component.ts:1-94](), [src/app/app.component.ts:157-164]()

### State Navigation Properties

The component manages several key properties for navigation functionality:

```typescript
@Input() states: Memento[] = [];
@Input() maxWidth: number;
@Input() theme: Theme;
@Output() select: EventEmitter<Memento>;
```

**Key Methods:**
- `changeState(state: Memento)` - Triggers state change navigation [src/app/components/state-navigation/state-navigation.component.ts:49-51]()
- `getRenderableItems()` - Calculates visible navigation items based on screen width [src/app/components/state-navigation/state-navigation.component.ts:73-93]()
- `getBackgroundColor(memento: Memento)` - Determines visual styling based on state type [src/app/components/state-navigation/state-navigation.component.ts:57-71]()

**Sources:** [src/app/components/state-navigation/state-navigation.component.ts:25-37](), [src/app/components/state-navigation/state-navigation.component.ts:49-93]()

### Responsive Navigation Display

The navigation component implements responsive behavior to handle varying screen widths:

```mermaid
graph TD
    MaxWidth["maxWidth Input"] --> Calculate["Math.floor(width / BoxWidth)"]
    Calculate --> Check{"maxBoxes >= states.length?"}
    Check -->|Yes| ShowAll["Display All States"]
    Check -->|No| Split["Split Display Logic"]
    Split --> FirstHalf["First Half of States"]
    Split --> MetaMemento["MetaMemento (...) Indicator"]  
    Split --> SecondHalf["Last Half of States"]
    FirstHalf --> CombinedDisplay["Combined Display Array"]
    MetaMemento --> CombinedDisplay
    SecondHalf --> CombinedDisplay
```

**Sources:** [src/app/components/state-navigation/state-navigation.component.ts:73-93]()

## Quick Access Search System

### Search Integration in AppComponent

The main application component integrates the search functionality through the `QuickAccessComponent`:

```typescript
@ViewChild(QuickAccessComponent) quickAccess?: QuickAccessComponent;
```

**Sources:** [src/app/app.component.ts:43]()

### Symbol Search Workflow

```mermaid
sequenceDiagram
    participant User
    participant QuickAccess as "QuickAccessComponent"
    participant AppComponent
    participant ProjectProxy
    participant StateManager
    
    User->>QuickAccess: "Enter Search Query"
    Note over QuickAccess: "Search through queryList symbols"
    QuickAccess->>AppComponent: "selectSymbol(symbolPair)"
    AppComponent->>AppComponent: "tryChangeState(symbolPair.value.id)"
    AppComponent->>StateManager: "tryChangeState(id)"
    StateManager-->>AppComponent: "State Change Result"
    AppComponent->>AppComponent: "Update Loading State"
```

**Sources:** [src/app/app.component.ts:151-155](), [src/app/app.component.ts:137-149]()

### Symbol Data Structure

The search system operates on a list of identified symbols structured as key-value pairs:

```typescript
queryList: KeyValue<string, IdentifiedStaticSymbol>[] = [];
queryObject: string[] = ['value.name', 'value.filePath'];
```

The `queryList` is populated during project loading: [src/app/app.component.ts:122-125]()

**Sources:** [src/app/app.component.ts:34-35](), [src/app/app.component.ts:122-125]()

## Keyboard Navigation

### Backspace Navigation

The application implements global keyboard navigation for enhanced user experience:

```mermaid
graph LR
    KeyDown["document.keydown"] --> Filter["Filter: BACKSPACE key"]
    Filter --> QuickAccessCheck["quickAccess?.hidden === true"]
    QuickAccessCheck --> PrevState["AppComponent.prevState()"]
    PrevState --> GetHistory["StateManager.getHistory()"]
    GetHistory --> RestoreMemento["restoreMemento(previousState)"]
```

The keyboard handler implementation: [src/app/app.component.ts:78-85]()

**Navigation Logic:**
- Listens for `BACKSPACE` key events globally
- Only triggers when `QuickAccessComponent` is hidden (not in search mode)
- Navigates to the previous state in history

**Sources:** [src/app/app.component.ts:78-85](), [src/app/app.component.ts:172-177]()

### Previous State Navigation

The `prevState()` method implements backward navigation through the history stack:

```typescript
prevState(): void {
  const mementos = this.manager.getHistory();
  if (mementos.length > 1) {
    this.restoreMemento(mementos[mementos.length - 2]);
  }
}
```

**Sources:** [src/app/app.component.ts:172-177]()

## State Change Management

### State Transition Process

```mermaid
graph TD
    SymbolSelection["Symbol Selection"] --> TryChangeState["tryChangeState(id)"]
    TryChangeState --> StartLoading["_startLoading()"]
    StartLoading --> StateManager["StateManager.tryChangeState(id)"]
    StateManager --> Success{"Success?"}
    Success -->|Yes| StopLoading1["_stopLoading()"]
    Success -->|No| StopLoading2["_stopLoading()"]
    
    MementoRestore["Memento Restore"] --> RestoreMemento["restoreMemento(memento)"]
    RestoreMemento --> StateManagerRestore["StateManager.restoreMemento(memento)"]
    StateManagerRestore --> Result{"Success?"}
    Result --> StopLoading3["_stopLoading()"]
```

**Key Methods:**
- `tryChangeState(id: string)` - Attempts to navigate to a specific symbol state [src/app/app.component.ts:137-149]()
- `restoreMemento(memento: Memento)` - Restores a previous application state [src/app/app.component.ts:157-164]()
- `selectSymbol(symbolPair)` - Handles symbol selection from search results [src/app/app.component.ts:151-155]()

**Sources:** [src/app/app.component.ts:137-164]()

## Integration with Application State

The navigation and search components integrate with the broader application state management through the `StateManager` and maintain visual consistency through the theming system. The navigation breadcrumbs reflect the current state type through color coding based on the first node's type in each memento's visualization configuration.

**Sources:** [src/app/components/state-navigation/state-navigation.component.ts:57-71](), [src/app/app.component.ts:56-63]()

---

# Page: Angular Analysis Engine

# Angular Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/electron/formatters/model-formatter.ts](src/electron/formatters/model-formatter.ts)
- [src/electron/helpers/process.ts](src/electron/helpers/process.ts)
- [src/electron/model/project.ts](src/electron/model/project.ts)
- [src/electron/model/symbol-index.ts](src/electron/model/symbol-index.ts)
- [src/electron/parser.ts](src/electron/parser.ts)
- [src/electron/states/directive.state.ts](src/electron/states/directive.state.ts)

</details>



This document covers the core analysis engine that powers ngrev's ability to parse, understand, and visualize Angular projects. The analysis engine is responsible for loading TypeScript projects, extracting Angular symbols using the ngast library, indexing those symbols, and creating different analytical views through the state management system.

For information about the user interface that displays analysis results, see [User Interface](#4). For details about the state management system specifically, see [State Management System](#5.1).

## Architecture Overview

The Angular Analysis Engine operates as a background process that coordinates between the ngast library for Angular AST parsing and ngrev's internal state system for creating different analytical views.

### Analysis Engine Components
```mermaid
graph TB
    subgraph "Analysis Engine Core"
        BackgroundApp["BackgroundApp<br/>Main Coordinator"]
        Project["Project<br/>tsconfig Loader"]
        SymbolIndex["SymbolIndex<br/>Symbol Registry"]
    end
    
    subgraph "External Parser"
        NGAST["ngast.WorkspaceSymbols<br/>Angular AST Parser"]
    end
    
    subgraph "State System"
        StateFactory["StateFactory<br/>State Creation"]
        AppState["AppState<br/>Project Overview"]
        DirectiveState["DirectiveState<br/>Component Analysis"]
        ModuleTreeState["ModuleTreeState<br/>Module Analysis"]
        ProviderState["ProviderState<br/>Service Analysis"]
        PipeState["PipeState<br/>Pipe Analysis"]
    end
    
    subgraph "Data Processing"
        ModelFormatter["model-formatter<br/>Metadata Extraction"]
        DataFormat["data-format<br/>Visualization Config"]
    end
    
    %% Loading Flow
    BackgroundApp --> Project
    Project --> NGAST
    NGAST --> SymbolIndex
    
    %% Symbol Processing
    SymbolIndex --> StateFactory
    StateFactory --> AppState
    StateFactory --> DirectiveState
    StateFactory --> ModuleTreeState
    StateFactory --> ProviderState
    StateFactory --> PipeState
    
    %% Data Transformation
    DirectiveState --> ModelFormatter
    ModelFormatter --> DataFormat
    
    %% IPC Communication
    ParentProcess["ParentProcess<br/>IPC Handler"] --> BackgroundApp
    
    style BackgroundApp fill:#e1f5fe
    style SymbolIndex fill:#f3e5f5
    style NGAST fill:#e8f5e8
```

Sources: [src/electron/parser.ts:29-262](), [src/electron/model/project.ts:3-12](), [src/electron/model/symbol-index.ts:25-81]()

## Project Loading Process

The analysis engine follows a specific sequence to load and parse Angular projects through the `BackgroundApp` class coordination.

### Project Loading Workflow
```mermaid
sequenceDiagram
    participant UI as "Renderer Process"
    participant BG as "BackgroundApp"
    participant Proj as "Project"
    participant WS as "WorkspaceSymbols"
    participant SI as "SymbolIndex"
    participant AS as "AppState"
    
    UI->>BG: "LoadProjectRequest(tsconfig)"
    BG->>BG: "states.forEach(s => s.destroy())"
    BG->>SI: "SymbolIndex.clear()"
    BG->>Proj: "new Project()"
    Proj->>WS: "new WorkspaceSymbols(tsconfig)"
    WS-->>Proj: "Angular symbols parsed"
    Proj-->>BG: "project.projectSymbols"
    BG->>BG: "allModules = getAllModules()"
    BG->>BG: "find bootstrap module"
    BG->>AS: "new AppState(projectSymbols, showLibs, showModules)"
    AS-->>BG: "Initial state created"
    BG-->>UI: "LoadProjectResponse"
```

The loading process performs these key operations:

1. **State Cleanup**: [src/electron/parser.ts:38-41]() - Destroys existing states and clears the symbol index
2. **Project Creation**: [src/electron/parser.ts:43-46]() - Creates new `Project` instance and loads the tsconfig.json
3. **Symbol Parsing**: [src/electron/model/project.ts:6-11]() - Uses ngast's `WorkspaceSymbols` to parse the Angular project
4. **Bootstrap Detection**: [src/electron/parser.ts:47-51]() - Identifies the root module with bootstrap components
5. **Initial State**: [src/electron/parser.ts:56]() - Creates the first `AppState` with project-wide view

Sources: [src/electron/parser.ts:35-92](), [src/electron/model/project.ts:6-11]()

## Symbol Processing Pipeline

The `SymbolIndex` class creates a comprehensive registry of all Angular symbols found in the project, mapping each symbol to its corresponding state factory for navigation.

### Symbol Indexing Process
```mermaid
graph LR
    subgraph "ngast Symbol Extraction"
        WS["WorkspaceSymbols"] --> getAllInjectable["getAllInjectable()"]
        WS --> getAllPipes["getAllPipes()"]
        WS --> getAllModules["getAllModules()"]
        WS --> getAllDirectives["getAllDirectives()"]
        WS --> getAllComponents["getAllComponents()"]
    end
    
    subgraph "Symbol Index Mapping"
        getAllInjectable --> ProviderFactory["ProviderState Factory"]
        getAllPipes --> PipeFactory["PipeState Factory"]
        getAllModules --> ModuleFactory["ModuleTreeState Factory"]
        getAllDirectives --> DirectiveFactory["DirectiveState Factory"]
        getAllComponents --> ComponentFactory["DirectiveState Factory"]
    end
    
    subgraph "Index Storage"
        ProviderFactory --> IndexMap["Map<string, SymbolData>"]
        PipeFactory --> IndexMap
        ModuleFactory --> IndexMap
        DirectiveFactory --> IndexMap
        ComponentFactory --> IndexMap
    end
    
    IndexMap --> getId["getId(symbol)"] 
    getId --> StateFactory["StateFactory Function"]
```

The indexing system creates mappings between symbol identifiers and their analysis capabilities:

| Symbol Type | ngast Method | State Factory | Purpose |
|-------------|--------------|---------------|---------|
| Services | `getAllInjectable()` | `ProviderState` | Dependency injection analysis |
| Pipes | `getAllPipes()` | `PipeState` | Pipe usage analysis |
| Modules | `getAllModules()` | `ModuleTreeState` | Module dependency trees |
| Directives | `getAllDirectives()` | `DirectiveState` | Directive relationships |
| Components | `getAllComponents()` | `DirectiveState` | Component analysis |

Sources: [src/electron/model/symbol-index.ts:28-74]()

## State-Based Analysis Architecture

The analysis engine uses a state pattern where each state represents a different analytical perspective of the Angular project. States are created on-demand and manage their own data transformation logic.

### State Navigation System
```mermaid
graph TB
    subgraph "State Management"
        StateStack["states: State[]<br/>Navigation Stack"]
        CurrentState["getCurrentState()<br/>Active Analysis"]
    end
    
    subgraph "State Types"
        AppState["AppState<br/>Project Overview<br/>showLibs, showModules"]
        DirectiveState["DirectiveState<br/>Component/Directive View<br/>dependencies, providers"]
        TemplateState["TemplateState<br/>Template Analysis<br/>element tree"]
        ModuleTreeState["ModuleTreeState<br/>Module Dependencies<br/>import/export tree"]
        ProviderState["ProviderState<br/>Service Analysis<br/>injection hierarchy"]
        PipeState["PipeState<br/>Pipe Analysis<br/>usage patterns"]
    end
    
    subgraph "State Transitions"
        DirectStateTransition["DirectStateTransitionRequest<br/>id: string"]
        NextState["nextState(id)<br/>State Navigation"]
        PrevState["PrevStateRequest<br/>History Navigation"]
    end
    
    StateStack --> CurrentState
    CurrentState --> AppState
    CurrentState --> DirectiveState
    CurrentState --> TemplateState
    CurrentState --> ModuleTreeState
    CurrentState --> ProviderState
    CurrentState --> PipeState
    
    DirectStateTransition --> NextState
    NextState --> StateStack
    PrevState --> StateStack
    
    AppState --> DirectiveState
    DirectiveState --> TemplateState
```

Each state implements the `State` base class and provides:

- **getData()**: Returns `VisualizationConfig` for graph rendering
- **getMetadata(id)**: Returns detailed information about specific symbols  
- **nextState(id)**: Creates transition to related analysis views

Sources: [src/electron/parser.ts:115-155](), [src/electron/states/directive.state.ts:31-206]()

## Data Transformation Pipeline

The analysis engine transforms raw Angular symbols into visualization-ready data through a multi-stage pipeline involving metadata extraction and graph structure creation.

### Symbol to Visualization Flow
```mermaid
graph LR
    subgraph "Input Symbols"
        ComponentSymbol["ComponentSymbol<br/>ngast type"]
        DirectiveSymbol["DirectiveSymbol<br/>ngast type"] 
        InjectableSymbol["InjectableSymbol<br/>ngast type"]
    end
    
    subgraph "Metadata Extraction"
        getDirectiveMetadata["getDirectiveMetadata()<br/>selector, changeDetection"]
        getInjectableMetadata["getInjectableMetadata()<br/>dependencies"]
        getId["getId(symbol)<br/>unique identifier"]
    end
    
    subgraph "Graph Structure"
        Node["Node<T><br/>id, label, type, data"]
        Edge["Edge<br/>from, to, direction"]
        VisualizationConfig["VisualizationConfig<br/>title, graph"]
    end
    
    subgraph "Type Classification"
        SymbolTypes["SymbolTypes<br/>Component, Directive, Provider, Meta"]
        isAngularSymbol["isAngularSymbol()<br/>framework vs user code"]
        isThirdParty["isThirdParty()<br/>library detection"]
    end
    
    ComponentSymbol --> getDirectiveMetadata
    DirectiveSymbol --> getDirectiveMetadata
    InjectableSymbol --> getInjectableMetadata
    
    ComponentSymbol --> getId
    DirectiveSymbol --> getId
    InjectableSymbol --> getId
    
    getDirectiveMetadata --> Node
    getId --> Node
    SymbolTypes --> Node
    isAngularSymbol --> Node
    
    Node --> VisualizationConfig
    Edge --> VisualizationConfig
```

The `DirectiveState` class demonstrates the complete transformation process:

1. **Symbol Analysis**: [src/electron/states/directive.state.ts:82-93]() - Creates primary node from directive/component
2. **Dependency Processing**: [src/electron/states/directive.state.ts:110-128]() - Analyzes dependencies and providers
3. **Graph Construction**: [src/electron/states/directive.state.ts:129-140]() - Builds nodes and edges for visualization
4. **Metadata Attachment**: [src/electron/states/directive.state.ts:42-57]() - Associates detailed symbol information

Sources: [src/electron/states/directive.state.ts:81-206](), [src/electron/formatters/model-formatter.ts:46-72]()

## IPC Communication Protocol

The analysis engine communicates with the main Electron process through a structured IPC protocol defined in the `ParentProcess` class, handling various analysis requests and responses.

### Analysis Engine IPC Messages
```mermaid
graph TB
    subgraph "Request Types"
        LoadProject["LoadProjectRequest<br/>tsconfig, showLibs, showModules"]
        GetData["GetDataRequest<br/>current state data"]
        GetSymbols["GetSymbolsRequest<br/>all project symbols"]
        GetMetadata["GetMetadataRequest<br/>symbol details"]
        DirectTransition["DirectStateTransitionRequest<br/>navigate to symbol"]
        PrevState["PrevStateRequest<br/>navigation history"]
        ToggleLibs["ToggleLibsRequest<br/>show/hide libraries"]
        ToggleModules["ToggleModulesRequest<br/>show/hide modules"]
    end
    
    subgraph "Response Types"
        LoadResponse["LoadProjectResponse<br/>success/error"]
        DataResponse["GetDataResponse<br/>VisualizationConfig"]
        SymbolsResponse["GetSymbolsResponse<br/>IdentifiedStaticSymbol[]"]
        MetadataResponse["GetMetadataResponse<br/>Metadata object"]
        TransitionResponse["DirectStateTransitionResponse<br/>navigation success"]
        PrevResponse["PrevStateResponse<br/>history available"]
        LibsResponse["ToggleLibsResponse<br/>view updated"]
        ModulesResponse["ToggleModulesResponse<br/>view updated"]
    end
    
    LoadProject --> LoadResponse
    GetData --> DataResponse
    GetSymbols --> SymbolsResponse
    GetMetadata --> MetadataResponse
    DirectTransition --> TransitionResponse
    PrevState --> PrevResponse
    ToggleLibs --> LibsResponse
    ToggleModules --> ModulesResponse
```

The analysis engine maintains state across IPC calls and coordinates between different analysis operations through the message handling system in `BackgroundApp`.

Sources: [src/electron/helpers/process.ts:6-111](), [src/electron/parser.ts:35-255]()

---

# Page: State Management System

# State Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/electron/formatters/model-formatter.ts](src/electron/formatters/model-formatter.ts)
- [src/electron/states/app-module.state.ts](src/electron/states/app-module.state.ts)
- [src/electron/states/app.state.ts](src/electron/states/app.state.ts)
- [src/electron/states/directive.state.ts](src/electron/states/directive.state.ts)
- [src/electron/states/template.state.ts](src/electron/states/template.state.ts)

</details>



This document covers the state management system used in ngrev to represent different views and perspectives of an analyzed Angular project. The system provides a structured way to navigate between different aspects of the codebase, from high-level application overview to detailed component analysis.

For information about the Angular symbol processing and indexing that feeds into this state system, see [Symbol Processing](#5.2). For details about module-specific analysis, see [Module Analysis](#5.3).

## Purpose and Architecture

The state management system implements a navigation pattern where each `State` represents a specific view or perspective of the analyzed Angular project. States encapsulate the logic for generating visualization data, providing metadata, and handling transitions to related states.

### State Class Hierarchy

```mermaid
classDiagram
    class State {
        <<abstract>>
        +stateSymbolId: string
        +context: WorkspaceSymbols
        +getMetadata(id: string): Metadata | null
        +nextState(id: string): State | null
        +getData(): VisualizationConfig
    }
    
    class AppState {
        -states: State[]
        -_showLibs: boolean
        -_showModules: boolean
        +showLibs: boolean
        +showModules: boolean
        +getData(): VisualizationConfig
    }
    
    class DirectiveState {
        -symbols: NodeMap
        -directive: DirectiveSymbol | ComponentSymbol
        -showControl: boolean
        +getMetadata(id: string): Metadata | null
        +nextState(id: string): State | null
        +addProviderNodes(): void
    }
    
    class TemplateState {
        -symbols: NodeMap
        -directive: ComponentSymbol
        +getMetadata(id: string): Metadata | null
        +nextState(id: string): State | null
        +addTemplateNodes(): void
    }
    
    class AppModuleState {
        -symbols: NodeMap
        -module: NgModuleSymbol
        +getMetadata(id: string): Metadata | null
        +nextState(id: string): State | null
        +_appendSet(): void
    }
    
    State <|-- AppState
    State <|-- DirectiveState
    State <|-- TemplateState
    State <|-- AppModuleState
    
    DirectiveState --> TemplateState : "transitions to"
    TemplateState --> DirectiveState : "transitions to"
    AppState *-- State : "composite of"
```

Sources: [src/electron/states/directive.state.ts:31-206](), [src/electron/states/template.state.ts:28-143](), [src/electron/states/app-module.state.ts:27-164](), [src/electron/states/app.state.ts:20-106]()

## Core State Classes

### AppState - Application Overview

The `AppState` class serves as the root composite state that aggregates data from multiple other states to provide an application-wide view. It maintains a collection of individual states and combines their visualization data.

| Property | Type | Purpose |
|----------|------|---------|
| `states` | `State[]` | Collection of individual state instances |
| `_showLibs` | `boolean` | Controls visibility of third-party library symbols |
| `_showModules` | `boolean` | Controls module-based vs flat view |

The `AppState` initializes by creating state instances for all modules, directives, components, services, and pipes found in the workspace, as shown in [src/electron/states/app.state.ts:84-105]().

### DirectiveState - Component and Directive Analysis

The `DirectiveState` handles detailed analysis of individual components and directives, including their dependencies and providers. It can display template relationships for components and provider/dependency graphs.

Key features:
- **Provider Analysis**: Visualizes dependencies and providers through `addProviderNodes()` method
- **Template Navigation**: Can transition to `TemplateState` for component template analysis
- **Circular Reference Handling**: Prevents infinite loops in dependency graphs

The state maintains a `NodeMap` to track symbols and their relationships [src/electron/states/directive.state.ts:23-25]().

### TemplateState - Template Structure Analysis

The `TemplateState` provides detailed analysis of Angular component templates, showing the DOM structure and directive usage within templates.

```mermaid
graph TD
    TemplateState["TemplateState"] --> ComponentSymbol["ComponentSymbol"]
    TemplateState --> TemplateNodes["Template AST Nodes"]
    
    subgraph "Template Analysis"
        TemplateNodes --> HtmlElement["HTML Elements"]
        TemplateNodes --> DirectiveUsage["Directive Usage"]
        TemplateNodes --> ChildComponents["Child Components"]
    end
    
    HtmlElement --> ElementMetadata["Element Metadata<br/>name, attributes, references"]
    DirectiveUsage --> DirectiveSymbol["DirectiveSymbol"]
    ChildComponents --> ComponentTransition["Transition to DirectiveState"]
    
    DirectiveSymbol --> ThirdPartyCheck["Third Party Check"]
    ThirdPartyCheck -->|"isThirdParty = false"| AllowNavigation["Allow Navigation"]
    ThirdPartyCheck -->|"isThirdParty = true"| BlockNavigation["Block Navigation"]
```

Sources: [src/electron/states/template.state.ts:28-143]()

### AppModuleState - Module-Focused View

The `AppModuleState` provides a module-centric view showing declarations, exports, and providers within a specific Angular module. It categorizes symbols by type and creates appropriate transitions.

The state processes three main categories:
- **Declarations**: Components, directives, and pipes declared in the module
- **Exports**: Public symbols exported by the module  
- **Providers**: Services and other injectable symbols provided by the module

Sources: [src/electron/states/app-module.state.ts:94-119]()

## State Transition System

States implement navigation between different views through the `nextState()` method. The transition logic varies by state type and considers factors like symbol types and third-party restrictions.

```mermaid
stateDiagram-v2
    [*] --> AppState : "Initial application load"
    
    AppState --> ModuleTreeState : "Navigate to module"
    AppState --> AppModuleState : "Module details"
    AppState --> DirectiveState : "Component/directive details"
    
    DirectiveState --> TemplateState : "Component template (if ComponentSymbol)"
    DirectiveState --> DirectiveState : "Navigate to related directive"
    DirectiveState --> ProviderState : "Navigate to service dependency"
    
    TemplateState --> DirectiveState : "Navigate to child component"
    
    AppModuleState --> DirectiveState : "Navigate to component/directive"
    AppModuleState --> ProviderState : "Navigate to injectable"
    AppModuleState --> PipeState : "Navigate to pipe"
    
    state "Third Party Check" as ThirdPartyCheck
    DirectiveState --> ThirdPartyCheck : "Before navigation"
    TemplateState --> ThirdPartyCheck : "Before navigation"
    ThirdPartyCheck --> [*] : "Block if third party"
    ThirdPartyCheck --> DirectiveState : "Allow if first party"
```

Third-party symbol navigation is restricted because "ngtsc does not allow us to resolve many of the properties we need for third-party symbols" [src/electron/states/template.state.ts:56-61]().

Sources: [src/electron/states/directive.state.ts:59-79](), [src/electron/states/template.state.ts:48-67](), [src/electron/states/app-module.state.ts:53-74]()

## Data Generation and Visualization

Each state generates visualization data through the `getData()` method, which returns a `VisualizationConfig` object containing nodes and edges for graph rendering.

### Node and Edge Generation Pattern

```mermaid
flowchart TD
    StateClass["State Class"] --> GetData["getData() method"]
    GetData --> NodeArray["Node[] array"]
    GetData --> EdgeArray["Edge[] array"]
    
    NodeArray --> NodeProps["Node Properties:<br/>- id: string<br/>- label: string<br/>- type: SymbolType<br/>- data?: Symbol"]
    EdgeArray --> EdgeProps["Edge Properties:<br/>- from: string<br/>- to: string<br/>- direction?: Direction"]
    
    NodeProps --> VisualizationConfig["VisualizationConfig"]
    EdgeProps --> VisualizationConfig
    
    VisualizationConfig --> GraphData["graph: {nodes, edges}"]
    VisualizationConfig --> Title["title: string"]
    VisualizationConfig --> Layout["layout?: Layout"]
```

Sources: [src/electron/states/directive.state.ts:81-140](), [src/electron/states/template.state.ts:69-94]()

## Metadata System

States provide contextual metadata for symbols through the `getMetadata()` method, which delegates to specialized formatters in the model-formatter module.

| Symbol Type | Formatter Function | Key Properties |
|-------------|-------------------|----------------|
| Component/Directive | `getDirectiveMetadata()` | Selector, Component flag, Change Detection, Export |
| Injectable | `getInjectableMetadata()` | Name, Dependencies |  
| Pipe | `getPipeMetadata()` | Name, Pure flag |
| Template Element | `getElementMetadata()` | Name, Directives, Attributes, References |
| Module | `getModuleMetadata()` | Name |

The metadata system handles null cases gracefully and provides fallback behavior for symbols that cannot be analyzed (such as third-party symbols).

Sources: [src/electron/formatters/model-formatter.ts:24-91](), [src/electron/states/directive.state.ts:42-57](), [src/electron/states/template.state.ts:35-46]()

---

# Page: Symbol Processing

# Symbol Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/electron/formatters/model-formatter.ts](src/electron/formatters/model-formatter.ts)
- [src/electron/model/project.ts](src/electron/model/project.ts)
- [src/electron/model/symbol-index.ts](src/electron/model/symbol-index.ts)
- [src/electron/states/directive.state.ts](src/electron/states/directive.state.ts)
- [src/electron/states/pipe.state.ts](src/electron/states/pipe.state.ts)
- [src/electron/states/provider.state.ts](src/electron/states/provider.state.ts)

</details>



This document covers how ngrev processes Angular symbols extracted by the ngast library into indexed data structures that can be visualized and navigated. Symbol processing is the bridge between raw Angular code analysis and the interactive graph visualization, transforming parsed symbols into stateful objects that support metadata extraction, navigation, and relationship mapping.

For information about the state management system that consumes processed symbols, see [State Management System](#5.1). For details about specific module analysis workflows, see [Module Analysis](#5.3).

## Symbol Processing Pipeline

The symbol processing system transforms Angular symbols from their raw ngast format into indexed, stateful representations that support visualization and navigation. The pipeline operates in several distinct phases:

```mermaid
flowchart TD
    subgraph "Input Phase"
        TSConfig["tsconfig.json"]
        WSSymbols["WorkspaceSymbols"]
    end
    
    subgraph "Symbol Extraction Phase"
        Components["getAllComponents()"]
        Directives["getAllDirectives()"]
        Modules["getAllModules()"]
        Pipes["getAllPipes()"]
        Injectables["getAllInjectable()"]
    end
    
    subgraph "Processing Phase"
        SymbolIndex["SymbolIndex.getIndex()"]
        StateFactories["StateFactory Creation"]
        IDGeneration["getId() Symbol Identification"]
    end
    
    subgraph "Output Phase"
        IndexMap["Index Map<string, SymbolData>"]
        StateObjects["State Objects"]
        VisualizationConfig["VisualizationConfig"]
    end
    
    TSConfig --> WSSymbols
    WSSymbols --> Components
    WSSymbols --> Directives
    WSSymbols --> Modules
    WSSymbols --> Pipes
    WSSymbols --> Injectables
    
    Components --> SymbolIndex
    Directives --> SymbolIndex
    Modules --> SymbolIndex
    Pipes --> SymbolIndex
    Injectables --> SymbolIndex
    
    SymbolIndex --> StateFactories
    SymbolIndex --> IDGeneration
    StateFactories --> IndexMap
    IDGeneration --> IndexMap
    
    IndexMap --> StateObjects
    StateObjects --> VisualizationConfig
```

**Sources:** [src/electron/model/project.ts:6-11](), [src/electron/model/symbol-index.ts:28-74]()

## Symbol Index System

The `SymbolIndex` class serves as the central registry for all Angular symbols in a workspace. It creates a mapping from unique symbol identifiers to `SymbolData` objects that contain both the original symbol and a factory function for creating appropriate state objects.

```mermaid
classDiagram
    class SymbolIndex {
        -symbolsIndex: Index
        +getIndex(context: WorkspaceSymbols) Index
        +clear() void
    }
    
    class SymbolData {
        +stateFactory: StateFactory
        +symbol: Symbol
    }
    
    class StateFactory {
        <<interface>>
        +call() State
    }
    
    class Index {
        <<Map>>
        string --> SymbolData
    }
    
    SymbolIndex --> Index
    Index --> SymbolData
    SymbolData --> StateFactory
    SymbolData --> Symbol
    
    note for SymbolIndex "Singleton instance manages symbol-to-state mapping"
    note for SymbolData "Combines symbol with its state factory"
    note for StateFactory "Creates appropriate State subclass instance"
```

The indexing process follows a consistent pattern for each symbol type:

| Symbol Type | ngast Method | State Class | Purpose |
|-------------|--------------|-------------|---------|
| Components | `getAllComponents()` | `DirectiveState` | Component visualization and navigation |
| Directives | `getAllDirectives()` | `DirectiveState` | Directive analysis and dependencies |
| Modules | `getAllModules()` | `ModuleTreeState` | Module hierarchy and relationships |
| Pipes | `getAllPipes()` | `PipeState` | Pipe dependency analysis |
| Injectables | `getAllInjectable()` | `ProviderState` | Service dependency tracking |

**Sources:** [src/electron/model/symbol-index.ts:25-81]()

## Symbol Identification and Metadata Extraction

### Symbol ID Generation

Each symbol receives a unique identifier through the `getId()` function, which creates consistent string identifiers used throughout the visualization system. These IDs serve as keys in the symbol index and node identifiers in the graph visualization.

```mermaid
flowchart LR
    subgraph "Symbol Types"
        Component["ComponentSymbol"]
        Directive["DirectiveSymbol"]
        Injectable["InjectableSymbol"]
        Pipe["PipeSymbol"]
        Module["NgModuleSymbol"]
    end
    
    subgraph "ID Generation"
        GetId["getId(symbol)"]
        UniqueId["Unique String ID"]
    end
    
    subgraph "Index Mapping"
        IndexKey["Index Key"]
        NodeId["Graph Node ID"]
        StateSymbolId["State.symbolId"]
    end
    
    Component --> GetId
    Directive --> GetId
    Injectable --> GetId
    Pipe --> GetId
    Module --> GetId
    
    GetId --> UniqueId
    UniqueId --> IndexKey
    UniqueId --> NodeId
    UniqueId --> StateSymbolId
```

**Sources:** [src/electron/model/symbol-index.ts:34-72](), [src/shared/data-format.ts]()

### Metadata Formatters

The `model-formatter.ts` module provides specialized functions for extracting displayable metadata from different symbol types:

```mermaid
graph TD
    subgraph "Formatter Functions"
        GetDirectiveMeta["getDirectiveMetadata()"]
        GetInjectableMeta["getInjectableMetadata()"]
        GetPipeMeta["getPipeMetadata()"]
        GetModuleMeta["getModuleMetadata()"]
        GetElementMeta["getElementMetadata()"]
    end
    
    subgraph "Symbol Input"
        DirectiveSymbol["DirectiveSymbol | ComponentSymbol"]
        InjectableSymbol["InjectableSymbol"]
        PipeSymbol["PipeSymbol"]
        NgModuleSymbol["NgModuleSymbol"]
        TemplateNode["TemplateNode"]
    end
    
    subgraph "Metadata Output"
        DirectiveMeta["Selector, Component Type, Change Detection"]
        InjectableMeta["Name, Dependencies"]
        PipeMeta["Name, Pure Status"]
        ModuleMeta["Name, File Path"]
        ElementMeta["Name, Directives, Attributes"]
    end
    
    DirectiveSymbol --> GetDirectiveMeta --> DirectiveMeta
    InjectableSymbol --> GetInjectableMeta --> InjectableMeta
    PipeSymbol --> GetPipeMeta --> PipeMeta
    NgModuleSymbol --> GetModuleMeta --> ModuleMeta
    TemplateNode --> GetElementMeta --> ElementMeta
```

**Sources:** [src/electron/formatters/model-formatter.ts:24-91]()

## Symbol Type Processing

### Directive and Component Processing

The `DirectiveState` class handles processing for both directives and components, creating visualization nodes that include dependency and provider relationships:

```mermaid
graph TB
    subgraph "DirectiveState Processing"
        DirectiveSymbol["DirectiveSymbol | ComponentSymbol"]
        MainNode["Main Directive/Component Node"]
        TemplateNode["Template Node (Components only)"]
        DependenciesNode["Dependencies Meta Node"]
        ProvidersNode["Providers Meta Node"]
        
        DirectiveSymbol --> MainNode
        DirectiveSymbol --> TemplateNode
        DirectiveSymbol --> DependenciesNode
        DirectiveSymbol --> ProvidersNode
    end
    
    subgraph "Dependency Analysis"
        GetDependencies["getDependencies()"]
        GetProviders["getProviders()"]
        InjectableNodes["Injectable Symbol Nodes"]
        
        GetDependencies --> InjectableNodes
        GetProviders --> InjectableNodes
    end
    
    subgraph "Edge Creation"
        MainEdges["Main → Template/Dependencies/Providers"]
        DependencyEdges["Dependencies → Injectable Nodes"]
        ProviderEdges["Providers → Injectable Nodes"]
    end
    
    DirectiveSymbol --> GetDependencies
    DirectiveSymbol --> GetProviders
    
    MainNode --> MainEdges
    DependenciesNode --> DependencyEdges
    ProvidersNode --> ProviderEdges
```

**Sources:** [src/electron/states/directive.state.ts:81-206]()

### Injectable Processing

The `ProviderState` class processes injectable symbols (services) and their dependency chains:

```mermaid
flowchart TD
    subgraph "ProviderState Processing"
        InjectableSymbol["InjectableSymbol"]
        MainNode["Main Provider Node"]
        Dependencies["getDependencies()"]
        DepNodes["Dependency Provider Nodes"]
    end
    
    subgraph "Circular Reference Handling"
        ExistingMap["existing[id] tracking"]
        SelfReference["Self-reference detection"]
        EdgeCreation["Filtered edge creation"]
    end
    
    InjectableSymbol --> MainNode
    InjectableSymbol --> Dependencies
    Dependencies --> DepNodes
    
    DepNodes --> ExistingMap
    ExistingMap --> SelfReference
    SelfReference --> EdgeCreation
    
    note for ExistingMap "Prevents duplicate nodes"
    note for SelfReference "Handles provider self-injection"
```

**Sources:** [src/electron/states/provider.state.ts:52-112]()

### Pipe Processing

The `PipeState` class handles pipe symbols and their injectable dependencies:

```mermaid
graph LR
    subgraph "PipeState Processing"
        PipeSymbol["PipeSymbol"]
        MainPipeNode["Main Pipe Node"]
        PipeDependencies["Pipe Dependencies"]
        InjectableDeps["Injectable Dependencies"]
    end
    
    PipeSymbol --> MainPipeNode
    PipeSymbol --> PipeDependencies
    PipeDependencies --> InjectableDeps
    
    MainPipeNode --> InjectableDeps
```

**Sources:** [src/electron/states/pipe.state.ts:57-112]()

## Third-Party Symbol Handling

The system includes special handling for third-party symbols that cannot be fully analyzed due to compilation limitations:

```mermaid
flowchart TD
    subgraph "Third-Party Detection"
        Symbol["Angular Symbol"]
        IsThirdParty["isThirdParty(symbol)"]
        ThirdPartyFlag["Third-party symbol identified"]
        FirstPartyFlag["First-party symbol identified"]
    end
    
    subgraph "Navigation Restrictions"
        NavigationRequest["nextState() call"]
        ThirdPartyCheck["Third-party check"]
        NavigationBlocked["Return null (no navigation)"]
        NavigationAllowed["Return new State"]
    end
    
    Symbol --> IsThirdParty
    IsThirdParty -->|true| ThirdPartyFlag
    IsThirdParty -->|false| FirstPartyFlag
    
    NavigationRequest --> ThirdPartyCheck
    ThirdPartyCheck -->|third-party| NavigationBlocked
    ThirdPartyCheck -->|first-party| NavigationAllowed
    
    note for NavigationBlocked "ngtsc limitations prevent analysis"
    note for NavigationAllowed "Full symbol analysis available"
```

The limitation exists because the Angular compiler (`ngtsc`) does not expose sufficient metadata for third-party symbols, preventing ngrev from creating meaningful visualizations or allowing navigation to external dependencies.

**Sources:** [src/electron/states/directive.state.ts:69-72](), [src/electron/states/provider.state.ts:44-49](), [src/electron/states/pipe.state.ts:47-52]()

---

# Page: Module Analysis

# Module Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/electron/states/app-module.state.ts](src/electron/states/app-module.state.ts)
- [src/electron/states/module-tree.state.ts](src/electron/states/module-tree.state.ts)
- [src/electron/states/module.state.ts](src/electron/states/module.state.ts)

</details>



This document explains how ngrev analyzes Angular modules, extracts their contents, and creates visualizations of module structure and dependencies. The module analysis system processes `NgModuleSymbol` objects from the ngast library to generate detailed graphs showing declarations, providers, exports, and inter-module relationships. For information about the broader state management system, see [State Management System](#5.1). For details about symbol processing, see [Symbol Processing](#5.2).

## Module State Classes

ngrev implements three distinct state classes for different perspectives of module analysis, each extending the base `State` class and providing specialized visualization capabilities.

```mermaid
classDiagram
    class State {
        +symbolId: string
        +context: WorkspaceSymbols
        +getMetadata(id: string): Metadata
        +nextState(nodeId: string): State
        +getData(): VisualizationConfig
    }
    
    class AppModuleState {
        -symbols: NodeMap
        -module: NgModuleSymbol
        +constructor(context, module)
        +getMetadata(id: string): Metadata
        +nextState(nodeId: string): State
        +getData(): VisualizationConfig
        -_appendSet(): void
    }
    
    class ModuleState {
        -symbols: NodeMap
        -module: NgModuleSymbol
        +constructor(context, module)
        +getMetadata(id: string): Metadata
        +nextState(nodeId: string): State
        +getData(): VisualizationConfig
        -_appendSet(): void
    }
    
    class ModuleTreeState {
        -data: VisualizationConfig
        -symbols: NodeMap
        -rootContext: WorkspaceSymbols
        -module: NgModuleSymbol
        +constructor(rootContext, module)
        +getMetadata(id: string): Metadata
        +nextState(id: string): State
        +getData(): VisualizationConfig
        -_getModuleGraph(): Graph
        +destroy(): void
    }
    
    State <|-- AppModuleState
    State <|-- ModuleState
    State <|-- ModuleTreeState
```

The key differences between these classes are:

| State Class | Purpose | Visualization Structure |
|-------------|---------|------------------------|
| `AppModuleState` | Flat view of module contents | Direct connections from module to all contents |
| `ModuleState` | Categorized view of module contents | Grouped under category nodes ($$declarations, $$exports, etc.) |
| `ModuleTreeState` | Module dependency relationships | Shows imports/exports between modules |

Sources: [src/electron/states/app-module.state.ts:27-32](), [src/electron/states/module.state.ts:36-41](), [src/electron/states/module-tree.state.ts:36-41]()

## Module Content Analysis

### AppModuleState Analysis

The `AppModuleState` provides a flat visualization where all module contents connect directly to the module node. It processes three main categories of module contents:

```mermaid
graph TD
    ModuleNode["NgModuleSymbol"] --> Declarations["getDeclarations()"]
    ModuleNode --> Exports["getExports()"]
    ModuleNode --> Providers["getProviders()"]
    
    Declarations --> PipeDecl["PipeSymbol"]
    Declarations --> DirectiveDecl["DirectiveSymbol"]
    Declarations --> ComponentDecl["ComponentSymbol"]
    
    Exports --> PipeExp["PipeSymbol"]
    Exports --> DirectiveExp["DirectiveSymbol"]
    Exports --> ComponentExp["ComponentSymbol"]
    
    Providers --> Injectable["InjectableSymbol"]
    
    PipeDecl --> AppendSet1["_appendSet(currentModuleId, node, nodes, SymbolTypes.Pipe, edges)"]
    DirectiveDecl --> AppendSet2["_appendSet(currentModuleId, node, nodes, SymbolTypes.Directive, edges)"]
    ComponentDecl --> AppendSet3["_appendSet(currentModuleId, node, nodes, SymbolTypes.Component, edges)"]
    Injectable --> AppendSet4["_appendSet(currentModuleId, provider, nodes, SymbolTypes.Provider, edges)"]
```

Sources: [src/electron/states/app-module.state.ts:94-119]()

### ModuleState Analysis

The `ModuleState` provides a more structured visualization by grouping module contents under category nodes. It uses predefined category identifiers:

| Category Constant | Value | Purpose |
|------------------|-------|---------|
| `BootstrapId` | `'$$bootstrap'` | Components bootstrapped by the module |
| `DeclarationsId` | `'$$declarations'` | Components, directives, and pipes declared |
| `ExportsId` | `'$$exports'` | Symbols exported for use by other modules |
| `ProvidersId` | `'$$providers'` | Services provided by the module |

```mermaid
graph TD
    Module["NgModuleSymbol"] --> Bootstrap["$$bootstrap"]
    Module --> Declarations["$$declarations"]
    Module --> Exports["$$exports"]
    Module --> Providers["$$providers"]
    
    Bootstrap --> BootstrapComponents["ComponentSymbol[]"]
    Declarations --> DeclarationPipes["PipeSymbol[]"]
    Declarations --> DeclarationComponents["ComponentSymbol[] | DirectiveSymbol[]"]
    Exports --> ExportPipes["PipeSymbol[]"]
    Exports --> ExportComponents["ComponentSymbol[] | DirectiveSymbol[]"]
    Providers --> InjectableServices["InjectableSymbol[]"]
    
    BootstrapComponents --> BSType["SymbolTypes.ComponentOrDirective"]
    DeclarationPipes --> DPType["SymbolTypes.Pipe"]
    DeclarationComponents --> DCType["SymbolTypes.ComponentOrDirective"]
    ExportPipes --> EPType["SymbolTypes.Pipe"]
    ExportComponents --> ECType["SymbolTypes.ComponentOrDirective"]
    InjectableServices --> ISType["SymbolTypes.Provider"]
```

Sources: [src/electron/states/module.state.ts:31-34](), [src/electron/states/module.state.ts:100-191]()

## Module Dependency Analysis

### ModuleTreeState Implementation

The `ModuleTreeState` focuses on inter-module relationships, using a `Trie` data structure for efficient module indexing and lookup:

```mermaid
graph TD
    ModuleTreeState["ModuleTreeState"] --> ModuleIndex["ModuleIndex: Trie<NgModuleSymbol>"]
    ModuleTreeState --> GetModuleGraph["_getModuleGraph(module)"]
    
    ModuleIndex --> TrieInsert["ModuleIndex.insert(getId(m), m)"]
    TrieInsert --> SplitStrategy["(str: string) => str.split(/\/|#/)"]
    
    GetModuleGraph --> GetImports["module.getImports()"]
    GetImports --> FilterImports["filter((m?: NgModuleSymbol) => !!m)"]
    FilterImports --> CreateNodes["Create Node<NgModuleSymbol>[]"]
    CreateNodes --> CreateEdges["Create edges with Direction.To"]
    
    CreateNodes --> MainNode["{ id: getId(module), label: module.name, data: module, type: SymbolTypes.Module }"]
    CreateNodes --> ImportNodes["imports.map(m => ({ id: getId(m), label: m.name, data: m, type: SymbolTypes.Module }))"]
    
    CreateEdges --> EdgeStructure["{ from: nodes[0].id, to: n.id, direction: Direction.To, dashes: isLazyModule }"]
```

The `ModuleIndex` uses a path-based splitting strategy where module identifiers are split on `/` or `#` characters for hierarchical organization.

Sources: [src/electron/states/module-tree.state.ts:23](), [src/electron/states/module-tree.state.ts:91-129]()

## Symbol Metadata Extraction

All module state classes implement consistent metadata extraction for different symbol types through the `getMetadata()` method:

```mermaid
flowchart TD
    GetMetadata["getMetadata(id: string)"] --> LookupSymbol["symbols[id].data"]
    LookupSymbol --> CheckType{"symbol instanceof ?"}
    
    CheckType -->|DirectiveSymbol/ComponentSymbol| DirectiveMeta["getDirectiveMetadata(symbol)"]
    CheckType -->|InjectableSymbol| InjectableMeta["getInjectableMetadata(symbol)"]
    CheckType -->|PipeSymbol| PipeMeta["getPipeMetadata(symbol)"]
    CheckType -->|NgModuleSymbol| ModuleMeta["getModuleMetadata(symbol)"]
    CheckType -->|Unknown| ReturnNull["return null"]
    
    DirectiveMeta --> MetadataResult["Metadata"]
    InjectableMeta --> MetadataResult
    PipeMeta --> MetadataResult
    ModuleMeta --> MetadataResult
```

The metadata formatters are imported from the model-formatter module and provide structured information about each symbol type for display in the UI.

Sources: [src/electron/states/app-module.state.ts:34-51](), [src/electron/states/module.state.ts:43-58](), [src/electron/states/module-tree.state.ts:60-66]()

## State Navigation and Third-Party Filtering

The module analysis system implements navigation guards to prevent navigation to third-party symbols that cannot be properly analyzed by ngtsc:

```mermaid
flowchart TD
    NextState["nextState(nodeId: string)"] --> CheckCurrentNode{"nodeId === this.symbolId"}
    CheckCurrentNode -->|true| ReturnNull1["return null"]
    CheckCurrentNode -->|false| GetSymbol["symbols[nodeId].data"]
    
    GetSymbol --> CheckThirdParty{"isThirdParty(symbol)"}
    CheckThirdParty -->|true| ReturnNull2["return null"]
    CheckThirdParty -->|false| DetermineState{"symbol instanceof ?"}
    
    DetermineState -->|DirectiveSymbol/ComponentSymbol| DirectiveState["new DirectiveState(context, symbol)"]
    DetermineState -->|InjectableSymbol| ProviderState["new ProviderState(context, symbol)"]
    DetermineState -->|PipeSymbol| PipeState["new PipeState(context, symbol)"]
    DetermineState -->|NgModuleSymbol| ModuleTreeState["new ModuleTreeState(context, symbol)"]
```

This navigation system allows users to drill down from module-level views into detailed analysis of individual components, services, and pipes.

Sources: [src/electron/states/app-module.state.ts:53-74](), [src/electron/states/module.state.ts:60-81](), [src/electron/states/module-tree.state.ts:73-85]()

---

# Page: Build and Distribution

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [auto-update.ts](auto-update.ts)
- [dev-app-update.yml](dev-app-update.yml)
- [electron-builder.json](electron-builder.json)
- [package.json](package.json)
- [src/app/home/home.component.html](src/app/home/home.component.html)
- [src/app/home/home.component.scss](src/app/home/home.component.scss)
- [src/app/model/configuration.ts](src/app/model/configuration.ts)
- [utils.ts](utils.ts)
- [yarn.lock](yarn.lock)

</details>



This document covers the build pipeline, packaging, and distribution mechanisms for ngrev. It explains how the Angular frontend and Electron main process are compiled, bundled, and packaged into distributable executables for Windows, macOS, and Linux platforms.

For information about the development workflow and testing, see [Development Guide](#7). For details about configuration management during builds, see [Configuration Management](#2.2).

## Build Pipeline Overview

The ngrev build system consists of multiple coordinated stages that transform TypeScript source code into platform-specific distributable applications.

### Build Architecture

```mermaid
graph TD
    subgraph "Source Code"
        TS["TypeScript Files<br/>main.ts, auto-update.ts"]
        Angular["Angular App<br/>src/app/"]
        Shared["Shared Code<br/>src/shared/"]
    end
    
    subgraph "Compilation Stage"
        TSC["electron:serve-tsc<br/>tsc -p tsconfig.serve.json"]
        NgBuild["ng build<br/>--base-href ./"]
    end
    
    subgraph "Packaging Stage"
        ElectronBuilder["electron-builder<br/>build -mwl"]
        Config["electron-builder.json<br/>Configuration"]
    end
    
    subgraph "Distribution"
        Windows["Windows<br/>portable, zip"]
        Mac["macOS<br/>dmg, zip"]
        Linux["Linux<br/>AppImage, zip"]
    end
    
    TS --> TSC
    Angular --> NgBuild
    Shared --> TSC
    Shared --> NgBuild
    
    TSC --> ElectronBuilder
    NgBuild --> ElectronBuilder
    Config --> ElectronBuilder
    
    ElectronBuilder --> Windows
    ElectronBuilder --> Mac
    ElectronBuilder --> Linux
```

Sources: [package.json:29-36](), [electron-builder.json:1-39]()

### Build Script Architecture

The build system is orchestrated through npm scripts that handle different build scenarios:

| Script | Purpose | Command |
|--------|---------|---------|
| `build` | Production build | `npm run build:app -- -c production` |
| `build:app` | Main build process | `npm run electron:serve-tsc && ng build --base-href ./` |
| `build:dev` | Development build | `npm run build:app -- -c dev` |
| `electron:build` | Full packaging | `CSC_IDENTITY_AUTO_DISCOVERY=false npm run build && electron-builder build -mwl` |
| `electron:serve-tsc` | Main process compilation | `tsc -p tsconfig.serve.json` |

Sources: [package.json:29-36]()

## Development Build Process

The development build process supports hot reloading and rapid iteration during development.

### Development Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant NPM as npm Scripts
    participant TSC as TypeScript Compiler
    participant NG as Angular CLI
    participant Electron as Electron Process
    
    Dev->>NPM: npm start
    NPM->>NPM: npm-run-all -p electron:serve ng:serve
    
    par Parallel Execution
        NPM->>NG: ng serve -c web -o
        NG-->>NPM: Dev server on port 4200
    and
        NPM->>NPM: wait-on tcp:4200
        NPM->>TSC: electron:serve-tsc
        TSC-->>NPM: main.js, auto-update.js compiled
        NPM->>Electron: npx electron . --serve
    end
    
    Electron-->>Dev: Application running with hot reload
```

The development build uses the `--serve` flag to enable hot reloading and connects to the Angular development server.

Sources: [package.json:28,32-34](), [utils.ts:1-2]()

## Production Build Process

Production builds optimize the application for distribution and remove development dependencies.

### Production Build Steps

```mermaid
graph LR
    subgraph "Pre-build"
        A["electron:serve-tsc<br/>Compile main process"]
        B["ng build<br/>--base-href ./"]
    end
    
    subgraph "Build Optimization"
        C["Production mode<br/>-c production"]
        D["Asset optimization<br/>Minification, bundling"]
    end
    
    subgraph "File Preparation"
        E["File filtering<br/>electron-builder.json"]
        F["Asset copying<br/>dist/assets/icons"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
```

The production build process includes:

1. **TypeScript Compilation**: Main process files compiled via `tsc -p tsconfig.serve.json`
2. **Angular Build**: Frontend compiled with production optimizations
3. **File Filtering**: Only necessary files included based on `electron-builder.json` patterns
4. **Asset Processing**: Icons and assets copied to distribution directories

Sources: [package.json:29-30,33](), [electron-builder.json:7-26]()

## Packaging and Distribution

The packaging system uses `electron-builder` to create platform-specific distributables.

### Platform-Specific Packaging

```mermaid
graph TD
    subgraph "Build Output"
        Dist["dist/<br/>Compiled Angular app"]
        MainJS["main.js<br/>Electron main process"]
        Assets["src/assets/<br/>Icons and resources"]
    end
    
    subgraph "electron-builder Configuration"
        Files["files array<br/>Include/exclude patterns"]
        Win["win config<br/>portable, zip targets"]
        Mac["mac config<br/>dmg, zip targets"]
        Linux["linux config<br/>AppImage, zip targets"]
    end
    
    subgraph "Distribution Output"
        WinOut["release/<br/>ngrev-setup.exe<br/>ngrev-win.zip"]
        MacOut["release/<br/>ngrev.dmg<br/>ngrev-mac.zip"]
        LinuxOut["release/<br/>ngrev.AppImage<br/>ngrev-linux.zip"]
    end
    
    Dist --> Files
    MainJS --> Files
    Assets --> Files
    
    Files --> Win
    Files --> Mac  
    Files --> Linux
    
    Win --> WinOut
    Mac --> MacOut
    Linux --> LinuxOut
```

### File Inclusion Patterns

The `electron-builder.json` configuration defines which files are included in the final package:

**Included Files**:
- All files by default (`"**/*"`)
- Compiled JavaScript from main process (`src/electron/**/*.js`)
- Shared code (`src/shared/**/*.js`) 
- Assets directory (`src/assets/`)

**Excluded Files**:
- TypeScript source files (`"!**/*.ts"`)
- Development configuration (`"!angular.json"`, `"!karma.conf.js"`)
- Source directories (`"!src/"` with specific exceptions)
- Test and build files (`"!e2e/"`, `"!hooks/"`)

Sources: [electron-builder.json:7-26]()

### Platform Distribution Targets

| Platform | Formats | Configuration |
|----------|---------|---------------|
| Windows | `portable`, `zip` | Uses `dist/assets/icons` for icons |
| macOS | `dmg`, `zip` | Uses `dist/assets/icons` for icons |
| Linux | `AppImage`, `zip` | Uses `dist/assets/icons` for icons |

Sources: [electron-builder.json:27-38]()

## Auto-Update System

The auto-update system uses `electron-updater` to provide seamless application updates.

### Update Flow Architecture

```mermaid
sequenceDiagram
    participant App as ngrev Application
    participant Updater as autoUpdater
    participant GitHub as GitHub Releases
    participant User as User
    
    App->>Updater: checkForUpdates()
    Updater->>GitHub: Check for new releases
    
    alt Update Available
        GitHub-->>Updater: New version found
        Updater->>User: Show update dialog
        User->>Updater: Confirm update
        Updater->>GitHub: downloadUpdate()
        GitHub-->>Updater: Download complete
        Updater->>User: Show install dialog
        User->>Updater: Confirm install
        Updater->>App: quitAndInstall()
    else No Update
        GitHub-->>Updater: Current version is latest
        Updater->>App: Log "up to date"
    end
```

### Update Configuration

The auto-updater handles different environments:

- **Production**: Uses GitHub releases for update distribution
- **Development**: Uses local `dev-app-update.yml` configuration
- **Error Handling**: Shows error dialogs for failed updates
- **User Interaction**: Prompts user before downloading and installing

Key configuration points:
- `autoUpdater.autoDownload = false` - Requires user confirmation
- Development mode detected via `isDev` flag from `utils.ts`
- Update configuration path set via `updateConfigPath` in development

Sources: [auto-update.ts:1-48](), [dev-app-update.yml:1-42]()

## CI/CD Pipeline

The GitHub Actions workflow automates building and releasing across multiple platforms.

### CI/CD Workflow

```mermaid
graph TD
    subgraph "Trigger Events"
        Push["git push<br/>Any branch"]
        Tag["git tag<br/>v1.0.0 format"]
    end
    
    subgraph "Build Matrix"
        Mac["macos-latest<br/>Node.js 12"]
        Ubuntu["ubuntu-latest<br/>Node.js 12"]
        Windows["windows-latest<br/>Node.js 12"]
    end
    
    subgraph "Build Steps"
        Checkout["actions/checkout@v1"]
        Setup["actions/setup-node@v1"]
        Install["yarn && cd fixtures/ng-11 && yarn"]
        Test["xvfb-action + yarn e2e"]
        Build["samuelmeuli/action-electron-builder"]
    end
    
    subgraph "Output"
        Artifacts["Build artifacts"]
        Release["GitHub Release<br/>(if tagged)"]
    end
    
    Push --> Mac
    Push --> Ubuntu
    Push --> Windows
    Tag --> Mac
    Tag --> Ubuntu
    Tag --> Windows
    
    Mac --> Checkout
    Ubuntu --> Checkout
    Windows --> Checkout
    
    Checkout --> Setup
    Setup --> Install
    Install --> Test
    Test --> Build
    
    Build --> Artifacts
    Build --> Release
```

### Automated Release Process

The CI/CD pipeline includes:

1. **Multi-Platform Builds**: Simultaneous builds on macOS, Ubuntu, and Windows
2. **Dependency Installation**: Installs both main and fixture dependencies
3. **End-to-End Testing**: Runs `yarn e2e` with xvfb for headless testing
4. **Conditional Releases**: Automatically creates GitHub releases for version tags
5. **Artifact Generation**: Produces platform-specific distributables

The release condition `${{ startsWith(github.ref, 'refs/tags/v') }}` ensures that only tagged commits trigger releases.

Sources: [.github/workflows/build.yml:1-37]()

### Build Environment Requirements

- **Node.js Version**: 12.x (specified in workflow)
- **Platform Support**: macOS, Ubuntu, Windows
- **Testing Requirements**: xvfb for headless testing on Linux
- **Token Authentication**: Uses `github_token` for release publishing

Sources: [.github/workflows/build.yml:16,32](), [package.json:110-112]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fixtures/ng-11/index.ts](fixtures/ng-11/index.ts)
- [fixtures/ng-11/package.json](fixtures/ng-11/package.json)
- [fixtures/ng-11/services.ts](fixtures/ng-11/services.ts)
- [fixtures/ng-11/tsconfig.json](fixtures/ng-11/tsconfig.json)
- [fixtures/ng-11/yarn.lock](fixtures/ng-11/yarn.lock)
- [package.json](package.json)
- [src/app/home/file-dialog.service.ts](src/app/home/file-dialog.service.ts)
- [src/app/home/home.component.ts](src/app/home/home.component.ts)
- [src/app/shared/utils.ts](src/app/shared/utils.ts)
- [yarn.lock](yarn.lock)

</details>



This guide covers the development environment, testing infrastructure, and build processes for contributors working on the ngrev codebase. For information about using ngrev to analyze Angular projects, see [Installation and Usage](#1.1). For details about the build and packaging system, see [Build and Distribution](#6).

## Development Environment Setup

The ngrev development environment uses npm scripts for common development tasks. The primary development workflow involves running both the Angular renderer process and the Electron main process concurrently.

### Core Development Scripts

| Script | Purpose | Description |
|--------|---------|-------------|
| `start` | Development server | Runs both `ng:serve` and `electron:serve` concurrently |
| `ng:serve` | Angular development | Serves Angular app on port 4200 with web configuration |
| `electron:serve` | Electron development | Compiles TypeScript and launches Electron with `--serve` flag |
| `build` | Production build | Builds Angular app and compiles TypeScript for production |
| `test` | Unit testing | Runs Angular unit tests without watch mode |
| `e2e` | End-to-end testing | Runs Spectron-based integration tests |

The development workflow uses `npm-run-all` to coordinate multiple processes, with `wait-on` ensuring the Angular dev server is ready before launching Electron.

**Sources:** [package.json:25-41]()

### TypeScript Configuration

The development environment uses multiple TypeScript configurations:

- Main application: Standard Angular TypeScript configuration
- Electron serve process: Uses `tsconfig.serve.json` for compiling the main process during development
- E2E tests: Uses `e2e/tsconfig.e2e.json` for Spectron test compilation

**Sources:** [package.json:33-39]()

## Test Fixtures

### Angular 11 Test Project

The `fixtures/ng-11/` directory contains a complete Angular 11 project used for testing ngrev's analysis capabilities. This fixture demonstrates various Angular constructs that ngrev must parse correctly.

```mermaid
graph TD
    TestProject["fixtures/ng-11/"]
    TestProject --> MainModule["AppModule"]
    TestProject --> Services["Service Layer"]
    TestProject --> Components["Component Layer"]
    
    MainModule --> Imports["BrowserModule, MatExpansionModule, etc."]
    MainModule --> Declarations["MainComponent, MainDirective, MainPipe"]
    MainModule --> Providers["CompositeProvider, BasicProvider"]
    
    Services --> BasicProvider["BasicProvider @Injectable"]
    Services --> CompositeProvider["CompositeProvider"]
    Services --> InjectionToken["TOKEN InjectionToken"]
    
    Components --> MainComponent["MainComponent @Component"]
    Components --> MainDirective["MainDirective @Directive"]
    Components --> MainPipe["MainPipe @Pipe"]
```

**Test Fixture Architecture**

The fixture includes comprehensive Angular patterns:

- **Dependency Injection**: `BasicProvider` service, `CompositeProvider` with dependencies, and `TOKEN` injection token
- **Component Architecture**: `MainComponent` with template and providers
- **Directives**: `MainDirective` with selector and providers  
- **Pipes**: `MainPipe` implementing `PipeTransform`
- **Module System**: `AppModule` with imports, exports, declarations, and bootstrap configuration

**Sources:** [fixtures/ng-11/index.ts:1-59](), [fixtures/ng-11/services.ts:1-7]()

### Fixture Package Configuration

The test fixture maintains its own dependency management:

- Uses Angular 11.0.3 for runtime dependencies
- Uses Angular 11.0.9 for compiler dependencies  
- Includes `ngcc` postinstall script for Ivy compatibility
- Provides complete `tsconfig.json` with decorator support

**Sources:** [fixtures/ng-11/package.json:1-27](), [fixtures/ng-11/tsconfig.json:1-13]()

## Development Utilities

### Error Handling Utilities

The `utils.ts` module provides development utilities for error formatting and node identification:

```typescript
formatError(error: unknown): string
isMetaNodeId(id: string): boolean
```

The `formatError` function handles error serialization for debugging, attempting JSON serialization with fallback handling. The `isMetaNodeId` function identifies metadata nodes in the visualization graph by checking ID format patterns.

**Sources:** [src/app/shared/utils.ts:1-17]()

### File Dialog Service

The `FileDialogService` provides file system access abstraction with special handling for automated testing:

```mermaid
graph LR
    FileDialog["FileDialogService"]
    FileDialog --> Spectron["Spectron Test Mode"]
    FileDialog --> Production["Production Mode"]
    
    Spectron --> Clipboard["electron.clipboard.readText()"]
    Production --> Dialog["electron.remote.dialog.showOpenDialog()"]
```

The service detects `RUNNING_IN_SPECTRON` environment variable to switch between test mode (using clipboard) and production mode (using native file dialog).

**Sources:** [src/app/home/file-dialog.service.ts:1-16]()

## Dependency Management

### Runtime Dependencies

Key runtime dependencies for development:

| Package | Version | Purpose |
|---------|---------|---------|
| `@angular/core` | 11.0.3 | Angular framework |
| `electron` | 11.1.0 | Desktop application framework |
| `ngast` | 0.6.2 | Angular AST analysis |
| `vis` | 4.18.1 | Graph visualization |
| `fuse.js` | 2.6.2 | Fuzzy search |

### Development Dependencies

Essential development tools:

| Package | Version | Purpose |
|---------|---------|---------|
| `electron-builder` | 22.9.1 | Application packaging |
| `spectron` | 13.0.0 | E2E testing framework |
| `@angular/cli` | 11.0.3 | Angular build tools |
| `typescript` | 4.0.5 | TypeScript compiler |
| `eslint` | 7.13.0 | Code linting |

**Sources:** [package.json:43-113](), [yarn.lock:1-114]()

## Testing Infrastructure

### End-to-End Testing

The E2E testing uses Spectron for automated Electron application testing:

- Tests run with 300-second timeout for complex analysis operations
- Uses `cross-env` for environment variable management
- Requires production build before test execution
- Integrates with `ts-node` for TypeScript test compilation

### Unit Testing

Angular unit tests use the standard Angular testing infrastructure:

- Karma test runner with Electron renderer
- Jasmine testing framework
- Coverage reporting via Istanbul
- Supports both watch and single-run modes

**Sources:** [package.json:37-39]()

## Build Process Integration

The development environment integrates with the production build system through shared configurations and scripts. Development builds use the same Angular CLI configuration with development-specific optimizations, while the TypeScript compilation process mirrors production requirements.

**Sources:** [package.json:26-36]()