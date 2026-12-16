<!-- source: DeepWiki mcp.deepwiki.com · repo mgechev/ngrev · page 2 System Architecture · fetched 2026-11-16 -->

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

