<!-- source: DeepWiki mcp.deepwiki.com · repo jupyter/notebook · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/package.json](app/package.json)
- [buildutils/package.json](buildutils/package.json)
- [packages/application-extension/package.json](packages/application-extension/package.json)
- [packages/application-extension/src/index.ts](packages/application-extension/src/index.ts)
- [packages/application/package.json](packages/application/package.json)
- [packages/application/src/app.ts](packages/application/src/app.ts)
- [packages/application/src/shell.ts](packages/application/src/shell.ts)
- [packages/application/style/base.css](packages/application/style/base.css)
- [packages/application/style/sidepanel.css](packages/application/style/sidepanel.css)
- [packages/application/test/shell.spec.ts](packages/application/test/shell.spec.ts)
- [packages/console-extension/src/index.ts](packages/console-extension/src/index.ts)
- [packages/docmanager-extension/package.json](packages/docmanager-extension/package.json)
- [packages/docmanager-extension/src/index.ts](packages/docmanager-extension/src/index.ts)
- [packages/help-extension/package.json](packages/help-extension/package.json)
- [packages/lab-extension/package.json](packages/lab-extension/package.json)
- [packages/lab-extension/src/index.ts](packages/lab-extension/src/index.ts)
- [packages/notebook-extension/package.json](packages/notebook-extension/package.json)
- [packages/notebook-extension/src/index.ts](packages/notebook-extension/src/index.ts)
- [packages/terminal-extension/package.json](packages/terminal-extension/package.json)
- [packages/terminal-extension/src/index.ts](packages/terminal-extension/src/index.ts)
- [packages/terminal-extension/tsconfig.json](packages/terminal-extension/tsconfig.json)
- [packages/tree-extension/package.json](packages/tree-extension/package.json)
- [packages/ui-components/package.json](packages/ui-components/package.json)
- [yarn.lock](yarn.lock)

</details>



This document provides an overview of the Jupyter Notebook v7+ architecture, explaining the core components, their relationships, and the extension mechanism that powers the application. The architecture is based on JupyterLab's extensible framework but adapted to provide a focused notebook experience.

## High-Level Architecture

Jupyter Notebook is built on a modular, plugin-based architecture that allows for extensibility and customization. The application is composed of a core framework with functionality provided through extensions.

```mermaid
graph TB
    subgraph "Core"
        NA["NotebookApp"]
        NS["NotebookShell"]
        PS["Plugin System"]
    end

    subgraph "Extensions"
        APP_EXT["application-extension"]
        NB_EXT["notebook-extension"]
        TREE_EXT["tree-extension"]
        DOCMAN_EXT["docmanager-extension"]
        TERM_EXT["terminal-extension"]
        OTHER["...other extensions"]
    end

    subgraph "JupyterLab Components"
        JL_APP["@jupyterlab/application"]
        JL_APPUTILS["@jupyterlab/apputils"]
        JL_NB["@jupyterlab/notebook"]
        JL_DOCMAN["@jupyterlab/docmanager"]
    end

    NA --- NS
    NA --- PS
    
    PS --> APP_EXT
    PS --> NB_EXT
    PS --> TREE_EXT
    PS --> DOCMAN_EXT
    PS --> TERM_EXT
    PS --> OTHER
    
    APP_EXT --> JL_APP
    NB_EXT --> JL_NB
    DOCMAN_EXT --> JL_DOCMAN
    APP_EXT & NB_EXT & TREE_EXT & DOCMAN_EXT & TERM_EXT --> JL_APPUTILS
```

Sources: [packages/application/src/app.ts:1-233](), [packages/application/src/shell.ts:1-496](), [app/package.json:1-438]()

## Core Application Components

### NotebookApp

`NotebookApp` is the main application class that extends JupyterLab's `JupyterFrontEnd`. It's responsible for initializing the application, managing plugins, and providing core services.

```mermaid
classDiagram
    JupyterFrontEnd <|-- NotebookApp
    NotebookApp *-- NotebookShell: creates
    NotebookApp o-- LabStatus: has
    NotebookApp --> JupyterFrontEndPlugin: registers

    class NotebookApp {
        +name: string
        +namespace: string
        +status: LabStatus
        +restored: Promise~void~
        +version: string
        +info: JupyterLab.IInfo
        +paths: JupyterFrontEnd.IPaths
        +registerPluginModule(mod)
        +registerPluginModules(mods)
    }

    class NotebookShell {
        +top: Widget
        +menu: Widget
        +leftHandler: SidePanelHandler
        +rightHandler: SidePanelHandler
        +currentWidget: Widget
        +add(widget, area, options)
        +widgets(area)
        +expandLeft()
        +collapseLeft()
        +expandRight()
        +collapseRight()
    }
```

Sources: [packages/application/src/app.ts:27-175]()

### NotebookShell

The `NotebookShell` class implements the user interface structure of the application. It divides the UI into several areas:

```mermaid
graph TB
    subgraph "NotebookShell"
        TOP["Top Area"]
        MENU["Menu Area"]
        
        subgraph "Main Content"
            LEFT["Left Panel"]
            MAIN["Main Area"]
            RIGHT["Right Panel"]
            DOWN["Down Panel"]
        end
    end

    TOP --> MENU
    MENU --> MAIN
    LEFT --> MAIN
    MAIN --> RIGHT
    MAIN --> DOWN
```

The shell allows widgets to be added to specific areas and manages the visibility and layout of these areas. Key components include:

- **Top Area**: Contains the Jupyter logo and other top-level elements
- **Menu Area**: Contains application menus
- **Main Area**: Displays the primary content (notebook, file editor, etc.)
- **Left Panel**: Houses navigation and utility widgets (file browser, etc.)
- **Right Panel**: Contains property editors and other tools
- **Down Panel**: Additional panels shown at the bottom

Sources: [packages/application/src/shell.ts:77-468](), [packages/application/style/base.css:1-111](), [packages/application/style/sidepanel.css:1-49]()

## Plugin Architecture

Jupyter Notebook uses a plugin-based architecture where functionality is implemented as plugins that register with the application. Each plugin is defined as a `JupyterFrontEndPlugin` object with properties such as:

- `id`: A unique identifier for the plugin
- `autoStart`: Whether the plugin should be activated automatically
- `requires`: Dependencies required by the plugin
- `optional`: Optional dependencies
- `provides`: Tokens that the plugin provides to other plugins
- `activate`: The function that initializes the plugin

```mermaid
graph TB
    APP["NotebookApp"]
    PLUGIN_REG["Plugin Registry"]
    
    subgraph "Plugin System"
        P1["Plugin 1"]
        P2["Plugin 2"]
        P3["Plugin 3"]
        
        TOKEN1["Token 1"]
        TOKEN2["Token 2"]
        TOKEN3["Token 3"]
    end
    
    APP --> PLUGIN_REG
    PLUGIN_REG -- "registers" --> P1 & P2 & P3
    
    P1 -- "provides" --> TOKEN1
    P2 -- "provides" --> TOKEN2
    P3 -- "provides" --> TOKEN3
    
    P2 -- "requires" --> TOKEN1
    P3 -- "requires" --> TOKEN1 & TOKEN2
```

Sources: [packages/application/src/app.ts:142-169](), [packages/application-extension/src/index.ts:136-467](), [packages/notebook-extension/src/index.ts:90-150]()

### Plugin Registration and Loading

Plugins are registered with the application during initialization and loaded based on their dependencies. The application resolves the dependency graph and activates plugins in the appropriate order.

```mermaid
sequenceDiagram
    participant NA as NotebookApp
    participant PR as PluginRegistry
    participant P1 as Plugin1
    participant P2 as Plugin2
    participant P3 as Plugin3

    NA->>PR: registerPlugin(Plugin1)
    NA->>PR: registerPlugin(Plugin2)
    NA->>PR: registerPlugin(Plugin3)
    
    NA->>PR: start()
    
    PR->>P1: resolve dependencies
    P1-->>PR: dependencies resolved
    PR->>P1: activate()
    
    PR->>P2: resolve dependencies
    Note over PR, P2: Depends on Plugin1
    P2-->>PR: dependencies resolved
    PR->>P2: activate()
    
    PR->>P3: resolve dependencies
    Note over PR, P3: Depends on Plugin1 & Plugin2
    P3-->>PR: dependencies resolved
    PR->>P3: activate()
```

Sources: [app/package.json:213-437](), [packages/application/src/app.ts:142-169]()

## Core Extensions

Jupyter Notebook includes several core extensions that provide essential functionality:

### Application Extension (`@jupyter-notebook/application-extension`)

Provides the basic application functionality:
- Logo display
- Tab title management
- Path opener
- Document handling
- RenderMime registry

Sources: [packages/application-extension/package.json:1-70](), [packages/application-extension/src/index.ts:1-100]()

### Notebook Extension (`@jupyter-notebook/notebook-extension`)

Adds notebook-specific features:
- Checkpoints indicator
- Kernel status display
- Full-width notebook toggle
- Output scrolling management
- Notebook tools integration

Sources: [packages/notebook-extension/package.json:1-67](), [packages/notebook-extension/src/index.ts:1-100]()

### Tree Extension (`@jupyter-notebook/tree-extension`)

Provides the file browser functionality:
- File navigation
- File operations
- Tree view management

Sources: [packages/tree-extension/package.json:1-72]()

### DocManager Extension (`@jupyter-notebook/docmanager-extension`)

Handles document management:
- Document opening
- Path handling
- Document widget creation

Sources: [packages/docmanager-extension/package.json:1-62](), [packages/docmanager-extension/src/index.ts:1-109]()

### Terminal Extension (`@jupyter-notebook/terminal-extension`)

Provides terminal functionality:
- Terminal creation
- Terminal routing
- Terminal redirection

Sources: [packages/terminal-extension/package.json:1-58](), [packages/terminal-extension/src/index.ts:1-106]()

### Console Extension (`@jupyter-notebook/console-extension`)

Manages console interactions:
- Console opening
- Console redirection
- Path handling

Sources: [packages/console-extension/src/index.ts:1-101]()

## UI Component System

The UI is structured using a combination of layout components:

```mermaid
graph TD
    subgraph "NotebookShell UI Structure"
        BP["BoxLayout (Root)"]
        SPV["SplitPanel (Vertical)"]
        SPH["SplitPanel (Horizontal)"]
        BLM["BoxLayout (Middle)"]
        
        TPW["Top Panel Wrapper"]
        MPW["Menu Panel Wrapper"]
        TPH["Top Handler Panel"]
        MPH["Menu Handler Panel"]
        ST["Spacer Top"]
        MA["Main Area"]
        SB["Spacer Bottom"]
        
        LHP["Left Handler Panel"]
        RHP["Right Handler Panel"]
        
        DP["Down Panel (TabPanel)"]
    end
    
    BP --> SPV
    SPV --> SPH
    SPV --> DP
    
    SPH --> LHP
    SPH --> BLM
    SPH --> RHP
    
    BLM --> TPW
    TPW --> TPH
    BLM --> MPW
    MPW --> MPH
    BLM --> ST
    BLM --> MA
    BLM --> SB
```

UI components are implemented using Lumino widgets with CSS styles defining their appearance. The main areas of the UI include:

1. **Top Panel**: Fixed at the top of the application with a height of approximately 28px
2. **Menu Panel**: Contains application menus below the top panel
3. **Main Content**: The central area where documents (notebooks, files) are displayed
4. **Side Panels**: Left and right panels that can be expanded/collapsed
5. **Down Panel**: A tabbed panel at the bottom for additional views

Sources: [packages/application/src/shell.ts:110-137](), [packages/application/style/base.css:32-96]()

## Integration with JupyterLab Components

Jupyter Notebook extensively leverages JupyterLab components:

| Component | Description | Source |
|-----------|-------------|--------|
| `@jupyterlab/application` | Core application infrastructure | app/package.json:29-30 |
| `@jupyterlab/notebook` | Notebook widget implementation | app/package.json:79-80 |
| `@jupyterlab/docmanager` | Document management | app/package.json:48-49 |
| `@jupyterlab/rendermime` | Content rendering | app/package.json:85 |
| `@jupyterlab/services` | Backend communication | app/package.json:88 |
| `@jupyterlab/ui-components` | UI elements | app/package.json:106-107 |

The application wraps these components into a focused notebook experience while still allowing for extension and customization.

Sources: [app/package.json:29-107](), [packages/application/package.json:45-55]()

## Communication Flow

The following diagram illustrates how data flows through the application:

```mermaid
sequenceDiagram
    participant User
    participant Shell as NotebookShell
    participant App as NotebookApp
    participant Extensions
    participant Services
    participant Server

    User->>Shell: Interact with UI
    Shell->>App: Handle event
    App->>Extensions: Delegate to appropriate extension
    Extensions->>Services: Make service request if needed
    Services->>Server: Send HTTP/WebSocket request
    Server-->>Services: Return response
    Services-->>Extensions: Process response
    Extensions-->>App: Update application state
    App-->>Shell: Update UI
    Shell-->>User: Display result
```

Sources: [packages/application/src/app.ts:130-135](), [packages/application-extension/src/index.ts:155-159]()

## Plugin Registry and Dependency Management

One of the key architectural features is the plugin registry that manages plugin dependencies through tokens:

```mermaid
graph TD
    subgraph "Plugin Registry"
        PR["PluginRegistry"]
        
        subgraph "Tokens"
            T1["INotebookShell"]
            T2["ILabStatus"]
            T3["INotebookTracker"]
            T4["IRendermime"]
        end
        
        subgraph "Plugins"
            P1["shell (provides INotebookShell)"]
            P2["status (provides ILabStatus)"]
            P3["notebookTracker (provides INotebookTracker)"]
            P4["rendermime (provides IRendermime)"]
            P5["kernelStatus (requires INotebookShell)"]
        end
    end
    
    P1 -- "provides" --> T1
    P2 -- "provides" --> T2
    P3 -- "provides" --> T3
    P4 -- "provides" --> T4
    
    P5 -- "requires" --> T1
    P5 -- "requires" --> T2
```

This dependency injection system allows plugins to be loaded in the correct order and ensures that services are available when needed.

Sources: [packages/application-extension/src/index.ts:471-503](), [packages/notebook-extension/src/index.ts:359-417]()

## Cross-Page Communication

Jupyter Notebook manages multiple page types (notebooks, tree view, terminal, etc.) through different routes:

```mermaid
graph LR
    Browser["Web Browser"]
    
    subgraph "Routes"
        Tree["/tree"]
        Notebooks["/notebooks"]
        Edit["/edit"]
        Terminals["/terminals"]
        Consoles["/consoles"]
    end
    
    subgraph "Page Handlers"
        TH["Tree Handler"]
        NH["Notebook Handler"]
        EH["Edit Handler"]
        TEH["Terminal Handler"]
        CH["Console Handler"]
    end
    
    Browser --> Tree & Notebooks & Edit & Terminals & Consoles
    
    Tree --> TH
    Notebooks --> NH
    Edit --> EH
    Terminals --> TEH
    Consoles --> CH
```

Each page type loads the appropriate plugins and extensions based on configuration in the application's package.json.

Sources: [app/package.json:315-368](), [packages/application-extension/src/index.ts:368-376]()

## Summary

The Jupyter Notebook architecture follows a modular, plugin-based design that leverages JupyterLab components while providing a more focused notebook experience. The core consists of the NotebookApp and NotebookShell classes, with functionality provided through a system of extensions. The UI is organized into distinct areas that can be customized and extended through the plugin system.

This architecture enables a highly flexible application that can be tailored to specific use cases while maintaining a cohesive user experience.

---

