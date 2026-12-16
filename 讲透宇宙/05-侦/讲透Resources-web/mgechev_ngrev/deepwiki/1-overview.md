<!-- source: DeepWiki mcp.deepwiki.com · repo mgechev/ngrev · page 1 Overview · fetched 2026-11-16 -->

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

