<!-- source: DeepWiki mcp.deepwiki.com · repo mgechev/ngrev · page 5 Angular Analysis Engine · fetched 2026-11-16 -->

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

