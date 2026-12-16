# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitpod.yml](.gitpod.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [app/package.json](app/package.json)
- [buildutils/package.json](buildutils/package.json)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/examples/Notebook/examples_index.rst](docs/source/examples/Notebook/examples_index.rst)
- [notebook/__init__.py](notebook/__init__.py)
- [notebook/__main__.py](notebook/__main__.py)
- [notebook/app.py](notebook/app.py)
- [nx.json](nx.json)
- [packages/application-extension/package.json](packages/application-extension/package.json)
- [packages/application/package.json](packages/application/package.json)
- [packages/docmanager-extension/package.json](packages/docmanager-extension/package.json)
- [packages/docmanager-extension/tsconfig.json](packages/docmanager-extension/tsconfig.json)
- [packages/help-extension/package.json](packages/help-extension/package.json)
- [packages/lab-extension/package.json](packages/lab-extension/package.json)
- [packages/notebook-extension/package.json](packages/notebook-extension/package.json)
- [packages/terminal-extension/package.json](packages/terminal-extension/package.json)
- [packages/tree-extension/package.json](packages/tree-extension/package.json)
- [packages/ui-components/package.json](packages/ui-components/package.json)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_app.py](tests/test_app.py)
- [ui-tests/test/jupyter_server_config.py](ui-tests/test/jupyter_server_config.py)
- [yarn.lock](yarn.lock)

</details>



This document provides a comprehensive introduction to the Jupyter Notebook repository, detailing its purpose, architecture, core components, and extension system. Jupyter Notebook is a web-based interactive computing environment that enables users to create and share documents containing live code, visualizations, narrative text, and equations.

## Purpose and Scope

Jupyter Notebook version 7 represents a significant architectural evolution from previous versions. While maintaining the familiar notebook interface, it has been rebuilt using:

- JupyterLab components for the frontend
- Jupyter Server for the Python backend

This document covers the high-level architecture, core components, extension system, and package structure of the Jupyter Notebook repository. For more detailed information about specific aspects of the system, see the [Architecture](#2) page.

## High-Level Architecture

**Jupyter Notebook System Architecture**

```mermaid
graph TB
    subgraph "Frontend (TypeScript)"
        NotebookApp["JupyterNotebookApp"]
        Shell["NotebookShell"]
        Plugins["Plugin System"]
        
        subgraph "Interface Components"
            Tree["File Browser"]
            NB["Notebook Editor"]
            Console["Console"]
            Terminal["Terminal"]
            Edit["File Editor"]
        end
    end
    
    subgraph "Backend (Python)"
        Server["Jupyter Server"]
        Handlers["URL Handlers"]
        Contents["Contents API"]
        KernelManager["Kernel Manager"]
    end
    
    User(("User")) --> Browser["Web Browser"]
    Browser --> NotebookApp
    NotebookApp --> Shell
    NotebookApp --> Plugins
    Plugins --> Tree
    Plugins --> NB
    Plugins --> Console
    Plugins --> Terminal
    Plugins --> Edit
    
    NotebookApp --> Server
    Server --> Handlers
    Server --> Contents
    Server --> KernelManager
```

Sources:
- [notebook/app.py:245-365]()
- [app/package.json:1-439]()
- [README.md:22-31]()

The architecture consists of:

1. **Frontend Layer**: TypeScript-based UI built with JupyterLab components
2. **Backend Layer**: Python-based server built on Jupyter Server
3. **Plugin System**: Extension mechanism allowing for customization and added functionality
4. **URL Handlers**: Routes for different resources (notebooks, files, terminals, etc.)

## Core Components

### Backend Components (Python)

The main server application is defined in `JupyterNotebookApp` class, which extends `LabServerApp` and `NotebookConfigShimMixin`:

```mermaid
graph TB
    JNA["JupyterNotebookApp"]
    LSA["LabServerApp"]
    NCSM["NotebookConfigShimMixin"]
    
    subgraph "URL Handlers"
        TH["TreeHandler"]
        NH["NotebookHandler"]
        FH["FileHandler"]
        CH["ConsoleHandler"]
        TerH["TerminalHandler"]
        CCH["CustomCssHandler"]
    end
    
    JNA ---|extends| LSA
    JNA ---|extends| NCSM
    JNA --> TH
    JNA --> NH
    JNA --> FH
    JNA --> CH
    JNA --> TerH
    JNA --> CCH
```

Sources:
- [notebook/app.py:245-365]()
- [notebook/app.py:133-240]()
- [notebook/app.py:50-131]()
- [notebook/__init__.py:8-19]()

The backend provides several URL handlers:

- **TreeHandler**: Directory listings and file navigation (`/tree/`)
- **NotebookHandler**: Notebook documents (`/notebooks/`)
- **FileHandler**: General file editing (`/edit/`)
- **ConsoleHandler**: Interactive console sessions (`/consoles/`)
- **TerminalHandler**: Terminal sessions (`/terminals/`)
- **CustomCssHandler**: Custom CSS for theming (`/custom/custom.css`)

### Frontend Components (TypeScript)

The frontend is organized as a set of packages:

```mermaid
graph TB
    App["@jupyter-notebook/app"]
    
    subgraph "Core Packages"
        Application["@jupyter-notebook/application"]
        ApplicationExt["@jupyter-notebook/application-extension"]
    end
    
    subgraph "Feature Extensions"
        NotebookExt["@jupyter-notebook/notebook-extension"]
        TreeExt["@jupyter-notebook/tree-extension"]
        DocManagerExt["@jupyter-notebook/docmanager-extension"]
        TerminalExt["@jupyter-notebook/terminal-extension"]
        HelpExt["@jupyter-notebook/help-extension"]
        UIComp["@jupyter-notebook/ui-components"]
    end
    
    subgraph "JupyterLab Dependencies"
        JLApp["@jupyterlab/application"]
        JLNotebook["@jupyterlab/notebook"]
        JLDocman["@jupyterlab/docmanager"]
        JLTerminal["@jupyterlab/terminal"]
        JLConsole["@jupyterlab/console"]
        JLUI["@jupyterlab/ui-components"]
    end
    
    App --> Application
    App --> ApplicationExt
    App --> NotebookExt
    App --> TreeExt
    App --> DocManagerExt
    App --> TerminalExt
    App --> HelpExt
    App --> UIComp
    
    Application --> JLApp
    NotebookExt --> JLNotebook
    DocManagerExt --> JLDocman
    TerminalExt --> JLTerminal
    UIComp --> JLUI
```

Sources:
- [app/package.json:127-192]()
- [packages/application/package.json:44-55]()
- [packages/application-extension/package.json:40-56]()
- [packages/notebook-extension/package.json:40-52]()
- [packages/tree-extension/package.json:40-57]()
- [packages/docmanager-extension/package.json:40-48]()
- [packages/terminal-extension/package.json:40-45]()
- [packages/ui-components/package.json:44-47]()

The main components are:

- **@jupyter-notebook/application**: Core application framework
- **@jupyter-notebook/application-extension**: Core application extensions
- **Feature-specific extensions**: Separate packages for notebooks, file browser, terminals, etc.
- **UI Components**: Shared UI components used across the application

## Extension System

The Jupyter Notebook uses a plugin-based architecture that enables extensions to add or modify functionality:

```mermaid
graph TB
    App["JupyterNotebookApp"]
    PluginReg["Plugin Registry"]
    
    subgraph "Core Plugins"
        AppPlugin["application-extension"]
        NBPlugin["notebook-extension"]
        TreePlugin["tree-extension"]
        DocPlugin["docmanager-extension"]
        TermPlugin["terminal-extension"]
        ConsolePlugin["console-extension"]
        HelpPlugin["help-extension"]
    end
    
    subgraph "JupyterLab Plugins"
        JLCorePlugin["@jupyterlab/application-extension"]
        JLUIPlugin["@jupyterlab/ui-components-extension"]
        JLThemePlugin["@jupyterlab/theme-light-extension"]
        JLNotebookPlugin["@jupyterlab/notebook-extension"]
        JLFilePlugin["@jupyterlab/filebrowser-extension"]
    end
    
    App --> PluginReg
    PluginReg --> AppPlugin
    PluginReg --> NBPlugin
    PluginReg --> TreePlugin
    PluginReg --> DocPlugin
    PluginReg --> TermPlugin
    PluginReg --> ConsolePlugin
    PluginReg --> HelpPlugin
    
    PluginReg --> JLCorePlugin
    PluginReg --> JLUIPlugin
    PluginReg --> JLThemePlugin
    PluginReg --> JLNotebookPlugin
    PluginReg --> JLFilePlugin
```

Sources:
- [app/package.json:214-376]()
- [notebook/app.py:329-359]()

Plugins are registered based on URL paths:

| URL Path | Activated Plugins |
|----------|-------------------|
| `/` (root) | Core application, notebook, docmanager, terminal, etc. |
| `/tree` | File browser, tree view, settings editor |
| `/notebooks` | Notebook editor, cell tools, debugger |
| `/consoles` | Console, tooltip extensions |
| `/edit` | File editor, markdown viewer |

The extension system allows Jupyter Notebook to be highly modular and customizable, with specific functionality loaded only when needed.

## Request Flow and URL Routing

When a user interacts with Jupyter Notebook, requests follow this path:

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant Server as "JupyterNotebookApp (Server)"
    participant Handler as "URL Handler"
    participant Content as "Content API"
    participant Kernel as "Kernel"
    
    User->>Browser: Navigate to URL
    Browser->>Server: HTTP Request
    Server->>Handler: Route to appropriate handler
    
    alt tree path
        Handler->>Content: List directory contents
        Content-->>Handler: Directory listing
        Handler-->>Browser: Render tree template
    else notebook path
        Handler->>Content: Get notebook content
        Content-->>Handler: Notebook JSON
        Handler-->>Browser: Render notebook template
        Browser->>Kernel: Execute code (WebSocket)
        Kernel-->>Browser: Execution results
    else file path
        Handler->>Content: Get file content
        Content-->>Handler: File data
        Handler-->>Browser: Render file template
    end
    
    Browser-->>User: Render UI
```

Sources:
- [notebook/app.py:133-204]()
- [notebook/app.py:353-358]()
- [tests/test_app.py:21-94]()

The main URL routes in Jupyter Notebook:

| URL Pattern | Handler | Purpose |
|-------------|---------|---------|
| `/tree(.*)` | TreeHandler | Directory listing/navigation |
| `/notebooks(.*)` | NotebookHandler | Notebook editing/execution |
| `/edit(.*)` | FileHandler | General file editing |
| `/consoles/(.*)` | ConsoleHandler | Interactive console sessions |
| `/terminals/(.*)` | TerminalHandler | Terminal sessions |
| `/custom/custom.css` | CustomCssHandler | Custom styling |

## Configuration and Customization

Jupyter Notebook can be configured through:

1. Command-line options
2. Configuration files
3. Environment variables
4. Custom CSS

The application supports customization through the `page_config` system, which allows setting various options like:

- Default URL
- Token security
- Custom CSS loading
- Mathjax configuration
- Server root directory

Sources:
- [notebook/app.py:50-131]()
- [notebook/app.py:221-240]()
- [notebook/app.py:254-284]()

## Summary

Jupyter Notebook v7 represents a modern reimplementation of the classic notebook interface using JupyterLab components and a plugin-based architecture. The system is highly modular and customizable, with a clear separation between frontend and backend components. The plugin system allows for loading specific functionality based on the user's current context (notebooks, file browser, terminal, etc.), creating a focused user experience that maintains compatibility with the broader Jupyter ecosystem.

---

# Page: Architecture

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

# Page: Core Application

# Core Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/package.json](app/package.json)
- [buildutils/package.json](buildutils/package.json)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/examples/Notebook/examples_index.rst](docs/source/examples/Notebook/examples_index.rst)
- [notebook/__init__.py](notebook/__init__.py)
- [notebook/__main__.py](notebook/__main__.py)
- [notebook/app.py](notebook/app.py)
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
- [tests/conftest.py](tests/conftest.py)
- [tests/test_app.py](tests/test_app.py)
- [ui-tests/test/jupyter_server_config.py](ui-tests/test/jupyter_server_config.py)
- [yarn.lock](yarn.lock)

</details>



The Core Application forms the foundation of Jupyter Notebook v7, providing the main application structure, UI shell, and integration with the Jupyter Server backend. This page describes the primary components that constitute the core notebook experience.

For information about the Plugin System that enables extensibility, see [Plugin System](#2.2).

## Overview and Purpose

The Core Application serves as the backbone of Jupyter Notebook, establishing the central architecture that enables interactive notebook editing, file management, terminal access, and other core functionality. It consists of both client-side components (TypeScript) and server-side components (Python) that work together to create a cohesive notebook environment.

Key components of the Core Application include:

1. **Client-side components**:
   - `NotebookApp`: The main application class that extends JupyterFrontEnd
   - `NotebookShell`: The UI shell that defines the application layout structure

2. **Server-side components**:
   - `JupyterNotebookApp`: The server extension class 
   - Request handlers for different routes (notebook, tree, console, etc.)

```mermaid
graph TB
    subgraph "Core Application Architecture"
        subgraph "Client-Side (Browser)"
            NA["NotebookApp"]
            NS["NotebookShell"]
        end
        
        subgraph "Server-Side (Python)"
            JNA["JupyterNotebookApp"]
            HANDLERS["Request Handlers"]
        end
        
        NA -->|"uses"| NS
        JNA -->|"registers"| HANDLERS
        HANDLERS <-->|"HTTP/WebSocket"| NA
    end
```

Sources: [packages/application/src/app.ts](), [packages/application/src/shell.ts](), [notebook/app.py]()

## Client-Side Components

### NotebookApp

The `NotebookApp` class is the central client-side application class that extends `JupyterFrontEnd` from JupyterLab. It serves as the entry point for the client-side application and manages the overall application state.

Key responsibilities:
- Initializes the application shell
- Registers document model factories
- Loads and manages plugins
- Provides application paths and configuration
- Handles application-level events
- Manages application status (busy/dirty states)

```mermaid
classDiagram
    class JupyterFrontEnd {
        +IShell shell
        +docRegistry: DocumentRegistry
        +commands: CommandRegistry
        +serviceManager
        +restored: Promise~void~
    }
    
    class NotebookApp {
        +INotebookShell shell
        +name: "Jupyter Notebook"
        +namespace: string
        +status: LabStatus
        +version: string
        +info: JupyterLab.IInfo
        +paths: JupyterFrontEnd.IPaths
        +restored: Promise~void~
    }
    
    JupyterFrontEnd <|-- NotebookApp
```

Sources: [packages/application/src/app.ts:27-135]()

### NotebookShell

The `NotebookShell` class implements the `INotebookShell` interface and provides the UI structure for the application. It extends the `Widget` class from Lumino and defines the layout of the application.

The shell is organized into several distinct areas:
- `main`: The central content area where notebooks, editors, etc. are displayed
- `top`: The top area containing the logo, title, and other widgets
- `menu`: The menu area with application menus
- `left`: The left sidebar area for file browser and other tools
- `right`: The right sidebar area for property inspector and other tools
- `down`: The bottom panel area for terminals, consoles, etc.

```mermaid
graph TD
    subgraph "NotebookShell Layout"
        ROOT["Root Layout (BoxLayout)"]
        VSPLIT["Vertical SplitPanel"]
        HSPLIT["Horizontal SplitPanel"]
        
        LEFT["Left Panel<br>(SidePanelHandler)"]
        MIDDLE["Middle Panel<br>(BoxLayout)"]
        RIGHT["Right Panel<br>(SidePanelHandler)"]
        DOWN["Down Panel<br>(TabPanel)"]
        
        TOP_W["Top Wrapper<br>(Panel)"]
        MENU_W["Menu Wrapper<br>(Panel)"]
        SPACER_T["Spacer Top<br>(Widget)"]
        MAIN["Main Panel<br>(Panel)"]
        SPACER_B["Spacer Bottom<br>(Widget)"]
        
        TOP["Top Panel<br>(PanelHandler)"]
        MENU["Menu Panel<br>(PanelHandler)"]
        
        ROOT --> VSPLIT
        VSPLIT --> HSPLIT
        VSPLIT --> DOWN
        
        HSPLIT --> LEFT
        HSPLIT --> MIDDLE
        HSPLIT --> RIGHT
        
        MIDDLE --> TOP_W
        MIDDLE --> MENU_W
        MIDDLE --> SPACER_T
        MIDDLE --> MAIN
        MIDDLE --> SPACER_B
        
        TOP_W --> TOP
        MENU_W --> MENU
    end
```

The shell uses different panel handlers to manage widgets in different areas:
- `PanelHandler`: For top and menu areas
- `SidePanelHandler`: For left and right areas (with collapse/expand functionality)
- `TabPanel`: For the down area (with tab support)

Key methods:
- `add(widget, area, options)`: Adds a widget to a specific area
- `widgets(area)`: Returns an iterator over widgets in a specific area
- `activateById(id)`: Activates a widget by its ID
- `expandLeft(id?)`, `collapseLeft()`: Control the left sidebar
- `expandRight(id?)`, `collapseRight()`: Control the right sidebar

Sources: [packages/application/src/shell.ts:26-497]()

## Server-Side Components

### JupyterNotebookApp

The `JupyterNotebookApp` class is the server-side component of the Core Application. It extends `NotebookConfigShimMixin` and `LabServerApp`, serving as the server extension that handles HTTP requests and renders pages.

```python
class JupyterNotebookApp(NotebookConfigShimMixin, LabServerApp):
    name = "notebook"
    app_name = "Jupyter Notebook"
    description = "Jupyter Notebook - A web-based notebook environment for interactive computing"
    version = version
    app_version = Unicode(version, help="The version of the application.")
    extension_url = "/"
    default_url = Unicode("/tree", config=True, help="The default URL to redirect to from `/`")
```

Key responsibilities:
- Registers handlers for different routes
- Provides configuration for the client application
- Integrates with Jupyter Server
- Defines server-side settings and configuration

Sources: [notebook/app.py:245-259]()

### Request Handlers

The server-side component includes several handlers for different routes:

```mermaid
graph LR
    subgraph "Request Handlers"
        NBH["NotebookHandler<br>/notebooks/*"]
        TH["TreeHandler<br>/tree/*"]
        CH["ConsoleHandler<br>/consoles/*"]
        TER["TerminalHandler<br>/terminals/*"]
        FH["FileHandler<br>/edit/*"]
        CSS["CustomCssHandler<br>/custom/custom.css"]
        
        NBB["NotebookBaseHandler"]
        
        NBB --> NBH
        NBB --> TH
        NBB --> CH
        NBB --> TER
        NBB --> FH
        NBB --> CSS
    end
```

Each handler inherits from `NotebookBaseHandler`, which provides common functionality:
- Authentication via `@web.authenticated` decorator
- Page configuration retrieval via `get_page_config()`
- Template rendering
- Content management

For example, the `NotebookHandler` specifically manages notebook files:
```python
class NotebookHandler(NotebookBaseHandler):
    @web.authenticated
    async def get(self, path: str = "") -> t.Any:
        path = path.strip("/")
        cm = self.contents_manager

        if await ensure_async(cm.dir_exists(path=path)):
            url = ujoin(self.base_url, "tree", url_escape(path))
            self.redirect(url)
            return None
        tpl = self.render_template("notebooks.html", page_config=self.get_page_config())
        return self.write(tpl)
```

Sources: [notebook/app.py:133-222]()

## Integration Flow

The client and server components integrate through a standard web application flow:

```mermaid
sequenceDiagram
    participant Browser as "Web Browser"
    participant Server as "JupyterNotebookApp"
    participant Handler as "NotebookBaseHandler"
    participant Client as "NotebookApp"
    
    Browser->>Server: HTTP Request (e.g., /notebooks/file.ipynb)
    Server->>Handler: Route to appropriate handler
    Handler->>Handler: get_page_config()
    Handler->>Browser: Render template with configuration
    Browser->>Client: Load JavaScript bundle
    Client->>Client: Initialize application
    Client->>Client: Load extensions/plugins
    Client->>Server: API requests via REST/WebSocket
    Server->>Client: API responses
    Client->>Browser: Update UI
```

Sources: [notebook/app.py:46-130](), [packages/application/src/app.ts:125-222]()

## Application Configuration

The Core Application's configuration is handled through several mechanisms:

1. **Client-side configuration**: Defined in `app/package.json`, which specifies:
   - Dependencies on various extensions
   - Plugin configuration
   - Singletons and mimeExtensions

2. **Server-side configuration**: Configured through:
   - Command-line arguments
   - Config files (e.g., `jupyter_notebook_config.py`)
   - Environment variables

The server passes configuration to the client through the `page_config` object in the rendered HTML template.

Sources: [app/package.json:1-438](), [notebook/app.py:57-130]()

## Extension Loading

The Core Application loads extensions defined in `app/package.json`. These extensions are organized into JupyterLab-compatible plugins that are loaded by the application.

Key extensions include:
- `@jupyter-notebook/application-extension`: Core application functionality
- `@jupyter-notebook/notebook-extension`: Notebook-specific features
- `@jupyter-notebook/tree-extension`: File browser functionality
- `@jupyter-notebook/docmanager-extension`: Document management
- `@jupyter-notebook/terminal-extension`: Terminal integration

The application uses the JupyterLab plugin system to load and manage these extensions, which are organized by route in the `jupyterlab` section of `app/package.json`:

```json
"jupyterlab": {
  "plugins": {
    "/": {
      "@jupyter-notebook/application-extension": true,
      "@jupyter-notebook/notebook-extension": true,
      // other plugins for the root route
    },
    "/tree": {
      "@jupyter-notebook/tree-extension": true,
      // other plugins for the tree route
    },
    "/notebooks": {
      // plugins for the notebooks route
    },
    // other routes
  }
}
```

This configuration specifies which plugins should be loaded for different routes, allowing the application to load only the necessary plugins for each page.

Sources: [app/package.json:221-375](), [packages/application-extension/src/index.ts:1-1100]()

## Summary

The Core Application of Jupyter Notebook combines client-side and server-side components to create a comprehensive notebook environment. The client-side `NotebookApp` and `NotebookShell` provide the user interface and functionality, while the server-side `JupyterNotebookApp` and handlers provide the backend services. 

The application is built on the JupyterLab architecture but tailored specifically for the notebook experience, providing a focused interface while maintaining extensibility through plugins. This architecture allows Jupyter Notebook to deliver a powerful yet user-friendly environment for interactive computing.

Sources: [packages/application/src/app.ts](), [packages/application/src/shell.ts](), [notebook/app.py](), [app/package.json]()

---

# Page: Plugin System

# Plugin System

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



This document describes the plugin architecture in Jupyter Notebook, explaining how the application leverages a plugin-based system for extensibility and modular design. The plugin system enables core functionality to be broken into composable pieces and allows for the easy development of extensions.

## Overview

Jupyter Notebook v7 is built on JupyterLab's plugin architecture, which provides a flexible and extensible framework for building interactive applications. The plugin system is central to how Jupyter Notebook implements its functionality, with nearly all features - from UI components to document handling - being implemented as plugins.

```mermaid
graph TB
    subgraph "Core Application Framework"
        APP["NotebookApp"]
        REG["Plugin Registry"]
        SHELL["NotebookShell"]
    end
    
    subgraph "Plugin Lifecycle"
        REGISTER["Plugin Registration"]
        RESOLVE["Dependency Resolution"]
        ACTIVATE["Plugin Activation"]
    end
    
    subgraph "Plugins by Category"
        UI["UI Plugins"]
        COMMANDS["Command Plugins"]
        SERVICES["Service Plugins"]
        HANDLERS["Handler Plugins"]
    end
    
    APP --> REG
    APP --> SHELL
    
    REG --> REGISTER
    REGISTER --> RESOLVE
    RESOLVE --> ACTIVATE
    
    ACTIVATE --> UI
    ACTIVATE --> COMMANDS
    ACTIVATE --> SERVICES
    ACTIVATE --> HANDLERS
```

Sources:
- [packages/application/src/app.ts:26-175](packages/application/src/app.ts:26-175)
- [packages/application-extension/package.json:1-70](packages/application-extension/package.json:1-70)
- [app/package.json:1-439](app/package.json:1-439)

## Plugin Structure

In Jupyter Notebook, plugins are defined using the `JupyterFrontEndPlugin` interface from JupyterLab. Each plugin is a JavaScript object with specific properties:

| Property | Description |
|----------|-------------|
| `id` | Unique identifier for the plugin |
| `description` | Human-readable description of what the plugin does |
| `autoStart` | Whether the plugin should be activated automatically |
| `requires` | Array of tokens that must be available before this plugin can activate |
| `optional` | Array of tokens that will be used if available |
| `provides` | Token that this plugin provides to other plugins |
| `activate` | Function that is called when the plugin is activated |

Here's an example of how plugins are structured in the codebase:

```mermaid
classDiagram
    class JupyterFrontEndPlugin {
        +string id
        +string description
        +boolean autoStart
        +Token[] requires
        +Token[] optional
        +Token provides
        +Function activate()
    }
    
    class ApplicationPlugin {
        +id: "@jupyter-notebook/application-extension:info"
        +autoStart: true
        +provides: JupyterLab.IInfo
        +activate(app: JupyterFrontEnd)
    }
    
    class ShellPlugin {
        +id: "@jupyter-notebook/application-extension:shell"
        +provides: INotebookShell
        +optional: [ISettingRegistry]
        +activate(app, settingRegistry)
    }
    
    JupyterFrontEndPlugin <|-- ApplicationPlugin
    JupyterFrontEndPlugin <|-- ShellPlugin
```

Sources:
- [packages/application-extension/src/index.ts:166-176](packages/application-extension/src/index.ts:166-176)
- [packages/application-extension/src/index.ts:470-503](packages/application-extension/src/index.ts:470-503)
- [packages/notebook-extension/src/index.ts:90-150](packages/notebook-extension/src/index.ts:90-150)

## Plugin Registration and Activation

Plugins are registered with the application and activated based on their dependencies. The registration process ensures that all required dependencies are satisfied before a plugin is activated.

```mermaid
sequenceDiagram
    participant App as "NotebookApp"
    participant Registry as "Plugin Registry"
    participant Plugin as "JupyterFrontEndPlugin"
    participant DependencyA as "Dependency A"
    participant DependencyB as "Dependency B"
    
    App->>Registry: registerPlugin(plugin)
    Registry->>Registry: addToGraph(plugin)
    Registry->>Registry: resolveDependencies()
    Registry->>DependencyA: activate()
    DependencyA-->>Registry: return implementation
    Registry->>DependencyB: activate()
    DependencyB-->>Registry: return implementation
    Registry->>Plugin: activate(app, depA, depB)
    Plugin-->>Registry: return implementation
    Registry-->>App: Plugin activated
```

The Jupyter Notebook application loads plugins through its `registerPluginModule` and `registerPluginModules` methods, which handle the registration of individual and multiple plugins respectively.

Sources:
- [packages/application/src/app.ts:142-169](packages/application/src/app.ts:142-169)
- [packages/application-extension/src/index.ts:125-131](packages/application-extension/src/index.ts:125-131)

## Dependency Injection System

The plugin system uses a dependency injection pattern to manage inter-plugin dependencies. Plugins can specify what services they require and optionally use, and what services they provide to other plugins.

### Token-Based Dependency Resolution

Dependencies between plugins are managed using tokens, which are unique identifiers for services provided by plugins.

```mermaid
graph LR
    subgraph "Token System"
        TOK1["INotebookShell Token"]
        TOK2["ISettingRegistry Token"]
        TOK3["ICommandPalette Token"]
    end
    
    subgraph "Plugin A"
        A["Plugin A"]
        PROVA["provides: INotebookShell"]
    end
    
    subgraph "Plugin B"
        B["Plugin B"]
        REQB["requires: INotebookShell"]
        OPTB["optional: ISettingRegistry"]
    end
    
    subgraph "Plugin C"
        C["Plugin C"]
        REQC["requires: INotebookShell, ICommandPalette"]
    end
    
    A --> PROVA
    PROVA --> TOK1
    TOK1 --> REQB
    REQB --> B
    TOK2 --> OPTB
    OPTB --> B
    TOK1 --> REQC
    TOK3 --> REQC
    REQC --> C
```

Tokens are defined using the `Token` class from the `@lumino/coreutils` package. For example, the `INotebookShell` token is defined as:

```typescript
export const INotebookShell = new Token<INotebookShell>(
  '@jupyter-notebook/application:INotebookShell'
);
```

Sources:
- [packages/application/src/shell.ts:26-28](packages/application/src/shell.ts:26-28)
- [packages/application-extension/src/index.ts:470-503](packages/application-extension/src/index.ts:470-503)
- [packages/notebook-extension/src/index.ts:511-535](packages/notebook-extension/src/index.ts:511-535)

## Plugin Configuration

The Jupyter Notebook plugin system is configured through a combination of package.json files and the application's jupyterlab property, which defines which plugins should be activated and in which contexts.

### Plugin Configuration in package.json

The `app/package.json` file contains a detailed configuration of which plugins are enabled in different contexts (routes) of the application:

```mermaid
graph TD
    subgraph "Plugin Configuration"
        ROOT["/ (Root)"]
        TREE["/tree"]
        NOTEBOOKS["/notebooks"]
        CONSOLES["/consoles"]
        EDIT["/edit"]
    
        ROOT --> ROOT_PLUGINS["- application-extension<br/>- notebook-extension<br/>- docmanager-extension<br/>- ..."]
        TREE --> TREE_PLUGINS["- tree-extension<br/>- filebrowser-extension<br/>- running-extension<br/>- ..."]
        NOTEBOOKS --> NB_PLUGINS["- cell-toolbar-extension<br/>- celltags-extension<br/>- toc-extension<br/>- ..."]
        CONSOLES --> CON_PLUGINS["- tooltip-extension"]
        EDIT --> EDIT_PLUGINS["- fileeditor-extension<br/>- markdownviewer-extension"]
    end
```

Sources:
- [app/package.json:213-376](app/package.json:213-376)

## Extension Mechanism

Jupyter Notebook supports various types of extensions, which are implemented as plugins:

### Types of Extensions

1. **UI Extensions**: Plugins that contribute UI components to the application shell
2. **Command Extensions**: Plugins that add commands to the application's command registry
3. **Document Extensions**: Plugins that add document types or viewers
4. **Service Extensions**: Plugins that provide services to other plugins

```mermaid
graph TB
    subgraph "Extension Categories"
        EXT["Extensions"]
        
        UI["UI Extensions"]
        CMD["Command Extensions"]
        DOC["Document Extensions"]
        SVC["Service Extensions"]
        
        EXT --> UI
        EXT --> CMD
        EXT --> DOC
        EXT --> SVC
    end
    
    subgraph "Example Extensions"
        APP_EXT["application-extension"]
        NOTEBOOK_EXT["notebook-extension"]
        DOCMAN_EXT["docmanager-extension"]
        TREE_EXT["tree-extension"]
        TERM_EXT["terminal-extension"]
        LAB_EXT["lab-extension"]
        
        UI --> APP_EXT
        UI --> NOTEBOOK_EXT
        
        CMD --> APP_EXT
        CMD --> NOTEBOOK_EXT
        
        DOC --> DOCMAN_EXT
        
        SVC --> TERM_EXT
        SVC --> TREE_EXT
    end
```

Sources:
- [app/package.json:127-191](app/package.json:127-191)

### Extension Development

Each extension is typically implemented as a separate package with its own `package.json` file that defines its dependencies and the plugins it provides. Extensions can be packaged and distributed independently.

Extension packages generally have the following structure:

| File/Directory | Purpose |
|----------------|---------|
| src/index.ts | Main entry point that exports the plugins |
| package.json | Package metadata, dependencies, and extension configuration |
| schema/ | JSON Schema files for extension settings |
| style/ | CSS files for styling the extension |

Sources:
- [packages/application-extension/package.json:1-70](packages/application-extension/package.json:1-70)
- [packages/notebook-extension/package.json:1-67](packages/notebook-extension/package.json:1-67)
- [packages/terminal-extension/package.json:1-59](packages/terminal-extension/package.json:1-59)

## Application Shell and Plugin Integration

Plugins interact with the application shell to add UI components to different areas. The `NotebookShell` provides distinct areas where plugins can add widgets.

```mermaid
graph TB
    subgraph "NotebookShell Areas"
        SHELL["NotebookShell"]
        
        TOP["top"]
        MENU["menu"]
        MAIN["main"]
        LEFT["left"]
        RIGHT["right"]
        DOWN["down"]
        
        SHELL --> TOP
        SHELL --> MENU
        SHELL --> MAIN
        SHELL --> LEFT
        SHELL --> RIGHT
        SHELL --> DOWN
    end
    
    subgraph "Plugin Integration"
        PLUGIN["Plugin"]
        ACTIVATE["activate()"]
        ADD["app.shell.add(widget, area)"]
        
        PLUGIN --> ACTIVATE
        ACTIVATE --> ADD
        ADD --> |"area='top'"| TOP
        ADD --> |"area='menu'"| MENU
        ADD --> |"area='main'"| MAIN
        ADD --> |"area='left'"| LEFT
        ADD --> |"area='right'"| RIGHT
        ADD --> |"area='down'"| DOWN
    end
```

Sources:
- [packages/application/src/shell.ts:77-234](packages/application/src/shell.ts:77-234)
- [packages/application/src/shell.ts:328-380](packages/application/src/shell.ts:328-380)
- [packages/application-extension/src/index.ts:470-503](packages/application-extension/src/index.ts:470-503)

## Plugin Examples

Let's examine some specific plugins to better understand how they are implemented and used in the application.

### Application Info Plugin

This plugin provides basic application information to other plugins:

```typescript
const info: JupyterFrontEndPlugin<JupyterLab.IInfo> = {
  id: '@jupyter-notebook/application-extension:info',
  autoStart: true,
  provides: JupyterLab.IInfo,
  activate: (app: JupyterFrontEnd): JupyterLab.IInfo => {
    if (!(app instanceof NotebookApp)) {
      throw new Error(`${info.id} must be activated in Jupyter Notebook.`);
    }
    return app.info;
  },
};
```

Sources:
- [packages/application-extension/src/index.ts:166-176](packages/application-extension/src/index.ts:166-176)

### Shell Plugin

This plugin provides the application shell:

```typescript
const shell: JupyterFrontEndPlugin<INotebookShell> = {
  id: '@jupyter-notebook/application-extension:shell',
  description: 'The default Jupyter Notebook application shell.',
  autoStart: true,
  provides: INotebookShell,
  optional: [ISettingRegistry],
  activate: (app: JupyterFrontEnd, settingRegistry: ISettingRegistry | null) => {
    if (!(app.shell instanceof NotebookShell)) {
      throw new Error(`${shell.id} did not find a NotebookShell instance.`);
    }
    const notebookShell = app.shell;
    
    // Load and apply settings
    if (settingRegistry) {
      settingRegistry
        .load(shell.id)
        .then((settings) => {
          const customLayout = settings.composite['layout'] as any;
          void notebookShell.restoreLayout(customLayout);
        })
        .catch((reason) => {
          console.error('Fail to load settings for the layout restorer.');
          console.error(reason);
        });
    }
    
    return notebookShell;
  },
};
```

Sources:
- [packages/application-extension/src/index.ts:470-503](packages/application-extension/src/index.ts:470-503)

### Notebook Tools Plugin

This plugin adds notebook tools to the side panel:

```typescript
const notebookToolsWidget: JupyterFrontEndPlugin<void> = {
  id: '@jupyter-notebook/notebook-extension:notebook-tools',
  description: 'A plugin to add the NotebookTools to the side panel.',
  autoStart: true,
  requires: [INotebookShell],
  optional: [INotebookTools],
  activate: (
    app: JupyterFrontEnd,
    shell: INotebookShell,
    notebookTools: INotebookTools | null
  ) => {
    const onChange = async () => {
      const current = shell.currentWidget;
      if (!(current instanceof NotebookPanel)) {
        return;
      }

      // Add the notebook tools in right area.
      if (notebookTools) {
        shell.add(notebookTools, 'right', { type: 'Property Inspector' });
      }
    };
    shell.currentChanged.connect(onChange);
  },
};
```

Sources:
- [packages/notebook-extension/src/index.ts:511-535](packages/notebook-extension/src/index.ts:511-535)

## Plugin Registration Process

When the Jupyter Notebook application starts, it registers and activates plugins according to the following process:

```mermaid
sequenceDiagram
    participant App as "NotebookApp"
    participant ModLoader as "Module Loader"
    participant Registry as "Plugin Registry"
    
    App->>ModLoader: Load extension modules
    ModLoader-->>App: Return plugin modules
    
    loop For each plugin module
        App->>App: registerPluginModule(module)
        
        loop For each plugin in module
            App->>Registry: registerPlugin(plugin)
        end
    end
    
    App->>Registry: Start application
    Registry->>Registry: Resolve plugin dependencies
    Registry->>Registry: Activate plugins in dependency order
    Registry-->>App: Application started
```

Sources:
- [packages/application/src/app.ts:142-169](packages/application/src/app.ts:142-169)

## Singleton Packages and Plugin Conflicts

To avoid conflicts between duplicate packages, Jupyter Notebook defines a list of singleton packages in its configuration:

```json
"singletonPackages": [
  "@codemirror/state",
  "@codemirror/view",
  "@jupyter-notebook/tree",
  "@jupyter/react-components",
  ...
]
```

This ensures that only one instance of these packages is loaded, preventing dependency conflicts.

Sources:
- [app/package.json:377-436](app/package.json:377-436)

## Conclusion

The plugin system is the foundation of Jupyter Notebook's architecture, enabling modular development and extensibility. Plugins are defined with clear interfaces, registered with the application, and activated in a specific order based on their dependencies. This modular approach allows for easy extension of the application with new features and customization of existing ones.

The system is designed to be:

1. **Extensible**: New functionality can be added through plugins without modifying core code
2. **Maintainable**: Plugins have clear interfaces and dependencies
3. **Flexible**: Plugins can be enabled or disabled based on context
4. **Reusable**: Plugins can provide services that other plugins can consume

This architecture enables Jupyter Notebook to evolve as a platform, with contributions from both core developers and the broader community.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/webpack.config.js](app/webpack.config.js)
- [packages/application-extension/src/index.ts](packages/application-extension/src/index.ts)
- [packages/application/src/app.ts](packages/application/src/app.ts)
- [packages/application/src/shell.ts](packages/application/src/shell.ts)
- [packages/application/style/base.css](packages/application/style/base.css)
- [packages/application/style/sidepanel.css](packages/application/style/sidepanel.css)
- [packages/application/test/shell.spec.ts](packages/application/test/shell.spec.ts)
- [packages/console-extension/src/index.ts](packages/console-extension/src/index.ts)
- [packages/docmanager-extension/src/index.ts](packages/docmanager-extension/src/index.ts)
- [packages/lab-extension/schema/interface-switcher.json](packages/lab-extension/schema/interface-switcher.json)
- [packages/lab-extension/src/index.ts](packages/lab-extension/src/index.ts)
- [packages/lab-extension/style/base.css](packages/lab-extension/style/base.css)
- [packages/lab-extension/style/index.css](packages/lab-extension/style/index.css)
- [packages/notebook-extension/schema/full-width-notebook.json](packages/notebook-extension/schema/full-width-notebook.json)
- [packages/notebook-extension/src/index.ts](packages/notebook-extension/src/index.ts)
- [packages/notebook-extension/src/trusted.tsx](packages/notebook-extension/src/trusted.tsx)
- [packages/notebook-extension/style/base.css](packages/notebook-extension/style/base.css)
- [packages/terminal-extension/src/index.ts](packages/terminal-extension/src/index.ts)
- [packages/terminal-extension/tsconfig.json](packages/terminal-extension/tsconfig.json)
- [ui-tests/test/general.spec.ts](ui-tests/test/general.spec.ts)
- [ui-tests/test/general.spec.ts-snapshots/notebook-chromium-linux.png](ui-tests/test/general.spec.ts-snapshots/notebook-chromium-linux.png)
- [ui-tests/test/general.spec.ts-snapshots/notebook-firefox-linux.png](ui-tests/test/general.spec.ts-snapshots/notebook-firefox-linux.png)
- [ui-tests/test/menus.spec.ts](ui-tests/test/menus.spec.ts)
- [ui-tests/test/menus.spec.ts-snapshots/opened-menu-view-chromium-linux.png](ui-tests/test/menus.spec.ts-snapshots/opened-menu-view-chromium-linux.png)
- [ui-tests/test/menus.spec.ts-snapshots/opened-menu-view-firefox-linux.png](ui-tests/test/menus.spec.ts-snapshots/opened-menu-view-firefox-linux.png)
- [ui-tests/test/mobile.spec.ts](ui-tests/test/mobile.spec.ts)
- [ui-tests/test/mobile.spec.ts-snapshots/notebook-chromium-linux.png](ui-tests/test/mobile.spec.ts-snapshots/notebook-chromium-linux.png)
- [ui-tests/test/mobile.spec.ts-snapshots/notebook-firefox-linux.png](ui-tests/test/mobile.spec.ts-snapshots/notebook-firefox-linux.png)
- [ui-tests/test/notebook.spec.ts](ui-tests/test/notebook.spec.ts)
- [ui-tests/test/notebook.spec.ts-snapshots/notebook-full-width-chromium-linux.png](ui-tests/test/notebook.spec.ts-snapshots/notebook-full-width-chromium-linux.png)
- [ui-tests/test/notebook.spec.ts-snapshots/notebook-full-width-firefox-linux.png](ui-tests/test/notebook.spec.ts-snapshots/notebook-full-width-firefox-linux.png)
- [ui-tests/test/utils.ts](ui-tests/test/utils.ts)

</details>



This page documents the user interface architecture of the Jupyter Notebook application (version 7). It covers the shell structure, UI components, layout system, and user interaction patterns. For information about the plugin system that powers these components, see [Plugin System](#2.2).

## Shell Layout

The Jupyter Notebook user interface is built around a shell architecture that organizes content into distinct areas. The `NotebookShell` class provides the foundational layout structure for the application.

```mermaid
graph TB
    subgraph "NotebookShell"
        TOP["Top Area (Banner)"]
        MENU["Menu Area (Navigation)"]
        HSPLIT["Main Horizontal Split"]
        DOWN["Down Panel (Optional)"]
        
        subgraph "HSPLIT"
            LEFT["Left Side Panel"]
            MIDDLE["Middle Panel"]
            RIGHT["Right Side Panel"]
        end
        
        TOP --> MENU
        MENU --> HSPLIT
        HSPLIT --> DOWN
        
        subgraph "MIDDLE"
            MAIN["Main Area (Content)"]
        end
    end
    
    classDef area fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class TOP,MENU,LEFT,MIDDLE,RIGHT,MAIN,DOWN area;
```

The shell layout consists of several key areas:
- **Top Area**: Contains the logo, skip links, and application-level information
- **Menu Area**: Houses the main menu and auxiliary widgets like kernel status
- **Main Area**: The primary content display (notebooks, terminals, etc.)
- **Left/Right Side Panels**: Collapsible panels for auxiliary tools and information
- **Down Panel**: Optional bottom panel for additional widgets (log console, etc.)

Sources: [packages/application/src/shell.ts:77-187](). [packages/application-extension/src/index.ts:470-502]()

## Shell Implementation

The `NotebookShell` class implements `JupyterFrontEnd.IShell` and `INotebookShell` interfaces, providing methods to manipulate the UI structure.

```mermaid
classDiagram
    class INotebookShell {
        <<interface>>
        +currentWidget: Widget|null
        +currentChanged: Signal
        +top: Widget
        +menu: Widget
        +leftHandler: SidePanelHandler
        +rightHandler: SidePanelHandler
        +leftCollapsed: boolean
        +rightCollapsed: boolean
        +activateById(id: string): void
        +add(widget: Widget, area?: Area): void
        +collapseTop()/expandTop(): void
        +collapseLeft()/expandLeft(id?: string): void
        +collapseRight()/expandRight(id?: string): void
        +widgets(area: Area): Iterator<Widget>
    }
    
    class NotebookShell {
        -_topWrapper: Panel
        -_menuWrapper: Panel
        -_main: Panel
        -_leftHandler: SidePanelHandler
        -_rightHandler: SidePanelHandler
        -_downPanel: TabPanel
        +currentWidget: Widget|null
        +add(widget: Widget, area?: Area, options?: IOpenOptions): void
        +activateById(id: string): void
        +collapseTop()/expandTop(): void
        +collapseLeft()/expandLeft(id?: string): void
        +collapseRight()/expandRight(id?: string): void
        +widgets(area: Area): Iterator<Widget>
    }
    
    INotebookShell <|.. NotebookShell
```

Key methods for shell manipulation:

- **add()**: Adds widgets to specific areas of the shell
- **activateById()**: Activates a widget by its ID
- **expand/collapse methods**: Toggle visibility of various shell areas

Sources: [packages/application/src/shell.ts:26-496](). [packages/application-extension/src/index.ts:704-796]()

## Widget Positioning

Widgets are positioned in the shell using the `add()` method with an area parameter. The shell tracks widgets in each area and supports custom layout configurations.

```mermaid
flowchart TD
    ADD["shell.add(widget, area, options)"] --> AREA{"Which area?"}
    
    AREA -->|"top"| TOP["_topHandler.addWidget(widget, rank)"]
    AREA -->|"menu"| MENU["_menuHandler.addWidget(widget, rank)"]
    AREA -->|"main"| MAIN["_main.addWidget(widget)"]
    AREA -->|"left"| LEFT["_leftHandler.addWidget(widget, rank)"]
    AREA -->|"right"| RIGHT["_rightHandler.addWidget(widget, rank)"]
    AREA -->|"down"| DOWN["_downPanel.addWidget(widget)"]
    
    TOP --> EMIT["Emit signals/update UI"]
    MENU --> EMIT
    MAIN --> EMIT
    LEFT --> EMIT
    RIGHT --> EMIT
    DOWN --> EMIT
```

Widget positioning is controlled by:
- **Area parameter**: Specifies which shell area receives the widget
- **Rank parameter**: Controls the ordering of widgets within an area
- **Options parameter**: Provides additional placement configuration

Sources: [packages/application/src/shell.ts:328-380](). [packages/application-extension/src/index.ts:806-996]()

## UI Components

The notebook interface includes several key UI components that enhance the user experience:

### Top Area Components

1. **Logo**: Jupyter logo that links to the tree view
2. **Skip Link**: Accessibility feature to jump to main content
3. **Title**: Editable document title with rename functionality
4. **Checkpoint Indicator**: Shows last save time

### Menu Area Components

1. **Menu Bar**: Application menus (File, Edit, View, etc.)
2. **Kernel Status**: Visual indicator of kernel state (idle, busy, etc.)
3. **Kernel Logo**: Display of the current kernel's logo
4. **Trusted Status**: Indicator for notebook trusted status

### Side Panel Components

1. **Left Panel**: File browser, table of contents
2. **Right Panel**: Notebook tools, property inspector
3. **Panel Handlers**: Logic for expanding/collapsing panels

```mermaid
graph TD
    subgraph "UI Components"
        subgraph "Top Area"
            LOGO["Jupyter Logo"]
            SKIP["Skip Link"]
            TITLE["Document Title"]
            CHECKPOINT["Last Checkpoint"]
        end
        
        subgraph "Menu Area"
            MENUBAR["Menu Bar"]
            KERNELSTATUS["Kernel Status"]
            KERNELLOGO["Kernel Logo"]
            TRUSTED["Trusted Status"]
        end
        
        subgraph "Side Panels"
            LEFT["Left Panel (File Browser, ToC)"]
            RIGHT["Right Panel (Notebook Tools)"]
        end
        
        subgraph "Down Panel"
            LOGCONSOLE["Log Console"]
        end
    end
```

Sources: [packages/application-extension/src/index.ts:181-205](). [packages/notebook-extension/src/index.ts:90-135](). [packages/notebook-extension/src/index.ts:295-353]()

## Theme and Styling

The Jupyter Notebook UI has a document-oriented design for notebooks with specific styling for optimal readability.

### Document-Oriented Design

- Notebook content is centered with a maximum width
- Drop shadow for the notebook to create visual separation
- Scrollbar positioned to the right of the page
- Extra padding at top and bottom for better spacing

### Notebook-Specific Styling

- Cell toolbars with improved positioning
- Support for full-width notebook mode
- Scrolled outputs for cells with large output content
- Special styling for kernels status indicators (busy, idle, error)

```mermaid
graph TD
    subgraph "CSS Structure"
        BASE["base.css (Core Styling)"]
        VARIABLES["variables.css (Theme Variables)"]
        SIDEPANEL["sidepanel.css (Panel Styling)"]
        
        VARIABLES --> BASE
        VARIABLES --> SIDEPANEL
        
        BASE --> COMPONENTS["UI Component Styles"]
        BASE --> NOTEBOOK["Notebook Document Styles"]
        BASE --> RESPONSIVE["Responsive Design Rules"]
        
        COMPONENTS --> LOGOS["Logo & Status Indicators"]
        COMPONENTS --> TOOLBARS["Toolbars & Controls"]
        
        NOTEBOOK --> LAYOUT["Document Layout"]
        NOTEBOOK --> CELLS["Cell Styling"]
        NOTEBOOK --> OUTPUTS["Output Area Styling"]
        
        RESPONSIVE --> DESKTOP["Desktop View"]
        RESPONSIVE --> MOBILE["Mobile View"]
    end
```

Sources: [packages/notebook-extension/style/base.css:10-145](). [packages/application/style/base.css:1-50]()

## Responsive Design

The Jupyter Notebook UI adapts to different screen sizes with specialized layouts for desktop and mobile views.

### Mobile Optimizations

- Automatic top area collapsing on small screens
- Simplified UI with hidden non-essential elements
- Touch-friendly control positioning
- Compact cell toolbars and menus

```mermaid
sequenceDiagram
    participant App as NotebookApp
    participant Shell as NotebookShell
    participant Format as FormatTracker
    
    App->>Format: Listen for formatChanged
    Format->>Shell: formatChanged.connect(onChanged)
    Note over Format,Shell: Screen size/format changes
    Format->>Shell: Signal format change
    Shell->>Shell: onChanged()
    alt is Desktop Format
        Shell->>Shell: expandTop()
    else is Mobile Format
        Shell->>Shell: collapseTop()
    end
```

Sources: [packages/application-extension/src/index.ts:705-779](). [packages/notebook-extension/style/base.css:124-145]()

## User Interactions

The notebook UI provides various ways for users to interact with the application:

### Command System

Commands are registered for common UI interactions:
- Toggling panel visibility
- Switching between full and standard width notebooks
- Activating zen mode for distraction-free editing
- Showing/hiding UI elements

### Menu Integration

Menus are dynamically populated based on the context:
- View menu with options for panels and UI elements
- File menu with notebook-specific actions
- Kernel menu for kernel operations
- Settings menu for configuration

### Panel Operations

Side panels can be:
- Expanded/collapsed via commands
- Populated with widgets dynamically
- Configured for different tool types
- Accessed through View menu or palette commands

```mermaid
graph TD
    subgraph "User Interaction Flow"
        USER["User"] -->|"Click Menu/Button"| COMMAND["Execute Command"]
        USER -->|"Keyboard Shortcut"| COMMAND
        USER -->|"Context Menu"| COMMAND
        
        COMMAND -->|"togglePanel"| PANEL["Toggle Side Panel"]
        COMMAND -->|"toggleTop"| TOP["Toggle Top Area"]
        COMMAND -->|"toggleZen"| ZEN["Toggle Zen Mode"]
        COMMAND -->|"toggleFullWidth"| WIDTH["Toggle Notebook Width"]
        
        PANEL --> UPDATE["Update UI State"]
        TOP --> UPDATE
        ZEN --> UPDATE
        WIDTH --> UPDATE
        
        UPDATE --> PERSIST["Persist Settings"]
        UPDATE --> RENDER["Re-render UI"]
    end
```

Sources: [packages/application-extension/src/index.ts:120-131](). [packages/application-extension/src/index.ts:704-796](). [packages/notebook-extension/src/index.ts:218-289]()

## Special UI Modes

The notebook UI supports several special modes to enhance the user experience:

### Zen Mode

Zen mode provides a distraction-free editing environment by:
- Activating full-screen mode
- Hiding the top header and menu
- Focusing on notebook content
- Automatically exiting when leaving full-screen

### Full-Width Notebook

Full-width mode expands the notebook to use the entire available width:
- Toggled via View menu or command
- Persisted in settings
- Useful for wide visualizations or tables

### Output Scrolling

The UI automatically handles large cell outputs:
- Outputs exceeding a threshold height become scrollable
- Behavior can be controlled through settings
- Maintains the document's overall readability

Sources: [packages/application-extension/src/index.ts:1108-1159](). [packages/notebook-extension/src/index.ts:218-289](). [packages/notebook-extension/src/index.ts:424-506]()

## Interface Switcher

For integration with the broader Jupyter ecosystem, the UI includes an interface switcher:

- Allows opening the current notebook in JupyterLab
- Option to open in NbClassic (if enabled)
- Appears in the notebook toolbar
- Preserves the current file path when switching

```mermaid
graph LR
    subgraph "Interface Switcher"
        BUTTON["Switcher Button/Menu"]
        COMMANDS["Open Commands"]
        HANDLERS["Open Handlers"]
        
        BUTTON -->|"Click"| COMMANDS
        COMMANDS -->|"Execute"| HANDLERS
        HANDLERS -->|"Open Path"| LAB["JupyterLab"]
        HANDLERS -->|"Open Path"| NBCLASSIC["NbClassic"]
    end
```

Sources: [packages/lab-extension/src/index.ts:68-221]()

## UI Component Registration

The Jupyter Notebook UI uses a registration system to add widgets to specific areas of the shell:

### Toolbar Registry

- Allows extensions to add widgets to toolbars
- Supports different toolbar areas (TopBar, Notebook)
- Used for components like kernel logo, checkpoint indicator

### Widget Integration

Components are integrated into the UI through:
- Plugin activation functions
- IToolbarWidgetRegistry 
- Shell add() method with area specification

```mermaid
sequenceDiagram
    participant Plugin as Extension Plugin
    participant Registry as ToolbarWidgetRegistry
    participant Shell as NotebookShell
    
    Plugin->>Registry: Register factory function
    Note over Plugin,Registry: toolbarRegistry.addFactory('TopBar', 'widgetId', createWidget)
    Registry->>Registry: Store factory for area
    
    Note over Registry: When toolbar created
    Registry->>Registry: Get factories for area
    Registry->>Shell: Create widgets via factories
    Shell->>Shell: Add widgets to appropriate area
```

Sources: [packages/application-extension/src/index.ts:604-614](). [packages/notebook-extension/src/index.ts:342-352]()

## Document Manipulation UI

The UI includes specialized features for document manipulation:

### Title Editing

- Clickable title in the top area
- Rename dialog with file path information
- URL updates after rename
- Extension hiding for .ipynb files in display

### Tab Title Management

- Browser tab shows current document name
- Updates on document change
- Strips .ipynb extension for cleaner display
- Automatically updates on path changes

Sources: [packages/application-extension/src/index.ts:591-698](). [packages/application-extension/src/index.ts:553-585]()

## Accessibility Features

The Jupyter Notebook UI includes several accessibility enhancements:

### Skip Link

- Hidden link that becomes visible on focus
- Allows keyboard users to skip to main content
- Added to the top of the page

### ARIA Roles

- Appropriate ARIA roles for different UI areas
- Banner role for the top panel
- Navigation role for the menu panel
- Main role for the main content area
- Complementary roles for side panels

Sources: [packages/application/src/shell.ts:91-97](). [packages/application/src/shell.ts:497-575]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitpod.yml](.gitpod.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [nx.json](nx.json)
- [packages/docmanager-extension/tsconfig.json](packages/docmanager-extension/tsconfig.json)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This guide provides instructions for developers who want to contribute to or build on top of Jupyter Notebook. It covers setting up a development environment, building the application, running tests, and the overall development workflow. For information about extending Jupyter Notebook with custom extensions, see [Extension Development](#4).

## Setting Up a Development Environment

The Jupyter Notebook repository follows a monorepo structure with both Python and TypeScript/JavaScript components. Setting up a proper development environment requires configuring both language ecosystems.

### Prerequisites

- Python 3.9 or later
- NodeJS (version specified in pyproject.toml)
- Git

### Basic Setup

```bash
# Create and activate a conda/mamba environment
mamba create -n notebook -c conda-forge python nodejs -y
mamba activate notebook

# Install package in development mode with dev dependencies
pip install -e ".[dev,docs,test]"

# Install JavaScript dependencies and build packages
jlpm
jlpm build

# Link the notebook extension and schemas
jlpm develop

# Enable the server extension
jupyter server extension enable notebook
```

After completing these steps, you can start Jupyter Notebook with:

```bash
jupyter notebook
```

Sources:
[CONTRIBUTING.md:10-72]()
[pyproject.toml:1-39]()

### Development Environment Structure

```mermaid
graph TD
    subgraph "Development Environment"
        PIP["pip install -e .[dev,docs,test]"]
        JLPM["jlpm (yarn)"]
        BUILD["jlpm build"]
        DEVELOP["jlpm develop"]
        SERVER_EXT["jupyter server extension enable notebook"]
    end
    
    subgraph "Project Components"
        PYTHON_CODE["Python Backend Code"]
        TS_CODE["TypeScript Frontend Code"]
        EXTENSIONS["Lab Extensions"]
    end
    
    PIP --> PYTHON_CODE
    JLPM --> TS_CODE
    BUILD --> EXTENSIONS
    DEVELOP --> LINK["Link Extensions to Jupyter Server"]
    SERVER_EXT --> ENABLE["Enable Notebook Extension"]
    
    PYTHON_CODE --> RUN["jupyter notebook"]
    TS_CODE --> RUN
    LINK --> RUN
    ENABLE --> RUN
```

Sources:
[CONTRIBUTING.md:10-72]()
[README.md:84-91]()

## Build System

Jupyter Notebook uses a sophisticated build system to handle both Python and TypeScript/JavaScript components.

### Python Build System

The Python components use `hatchling` as the build backend, which is specified in the `pyproject.toml` file. The build system handles packaging of Python code, as well as including compiled JavaScript assets.

```mermaid
graph LR
    subgraph "Python Build System"
        HATCH["hatchling"]
        PY_SRC["Python Source"]
        JS_ASSETS["JavaScript Assets"]
        PY_PKG["Python Package"]
    end
    
    PY_SRC --> HATCH
    JS_ASSETS --> HATCH
    HATCH --> PY_PKG
```

Sources:
[pyproject.toml:1-5]()
[pyproject.toml:77-112]()

### JavaScript Build System

The JavaScript components use a monorepo approach with package dependencies managed by Lerna and a build system that leverages nx for task caching.

```mermaid
graph TD
    subgraph "JavaScript Build System"
        JLPM["jlpm/yarn"]
        LERNA["Lerna"]
        NX["nx Task Caching"]
        WEBPACK["Webpack"]
        TS_SRC["TypeScript Source"]
        JS_LIB["JavaScript Libraries"]
    end
    
    JLPM --> LERNA
    LERNA --> NX
    NX --> WEBPACK
    TS_SRC --> WEBPACK
    WEBPACK --> JS_LIB
```

Sources:
[nx.json:1-36]()
[pyproject.toml:152-170]()

### Build Commands

| Command | Description |
|---------|-------------|
| `jlpm build` | Build all packages |
| `jlpm watch` | Watch for changes and rebuild automatically |
| `jlpm build:test` | Build tests |
| `jlpm build:prod` | Build for production |
| `hatch build` | Build Python package |

Sources:
[CONTRIBUTING.md:38-48]()
[pyproject.toml:174-184]()

### Tasks Caching

The repository uses Lerna's caching system (via nx) to speed up rebuilds by avoiding rebuilding packages that haven't changed.

```mermaid
graph TD
    subgraph "Tasks Caching System"
        CHANGE["Code Changes"]
        NX_CACHE["nx Cache"]
        CHECK["Check Dependencies"]
        BUILD_ALL["Build All"]
        BUILD_CHANGED["Build Changed Only"]
    end
    
    CHANGE --> CHECK
    CHECK --> NX_CACHE
    NX_CACHE -- "Cache Hit" --> BUILD_CHANGED
    NX_CACHE -- "Cache Miss" --> BUILD_ALL
```

You can visualize the dependency graph between packages using:

```bash
npx nx graph
```

Sources:
[CONTRIBUTING.md:142-161]()
[nx.json:3-34]()

## Development Workflow

### Code Styling and Formatting

Jupyter Notebook uses automatic code formatters to maintain consistent style:

- **Python**: Uses `black` for formatting and `ruff` for linting
- **TypeScript/JavaScript**: Uses `prettier` for formatting

The project uses pre-commit hooks to automatically format code when committing changes.

```mermaid
graph LR
    subgraph "Code Formatting Workflow"
        CODE["Write Code"]
        COMMIT["Git Commit"]
        PRECOMMIT["pre-commit Hooks"]
        FORMAT["Automatic Formatting"]
        PUSH["Git Push"]
    end
    
    CODE --> COMMIT
    COMMIT --> PRECOMMIT
    PRECOMMIT --> FORMAT
    FORMAT --> PUSH
```

Sources:
[CONTRIBUTING.md:174-220]()
[.pre-commit-config.yaml:1-87]()

### Running Tests

#### JavaScript Tests

```bash
# Build tests
jlpm run build:test

# Run tests
jlpm run test
```

#### End-to-End Tests

End-to-end tests use Playwright and are located in the `ui-tests` folder:

```bash
cd ui-tests
jlpm
jlpm playwright install

# Start Jupyter server
jlpm start

# In another terminal, run tests
jlpm test
```

You can run tests in headed mode with:

```bash
jlpm test --headed
```

```mermaid
graph TD
    subgraph "Testing Framework"
        JS_TESTS["JavaScript Unit Tests"]
        E2E_TESTS["End-to-End Tests"]
        PLAYWRIGHT["Playwright"]
        SERVER["Jupyter Server"]
        BROWSER["Browser Tests"]
    end
    
    JS_TESTS -- "jlpm run test" --> RESULTS1["Test Results"]
    E2E_TESTS --> PLAYWRIGHT
    PLAYWRIGHT --> SERVER
    SERVER --> BROWSER
    BROWSER --> RESULTS2["E2E Test Results"]
```

Sources:
[CONTRIBUTING.md:107-140]()
[pyproject.toml:52-63]()
[pyproject.toml:125-135]()

### Documentation

To build and serve the documentation:

```bash
# Build the docs
hatch run docs:build

# Serve the docs
hatch run docs:serve
```

Then access the documentation at http://localhost:8000.

Sources:
[CONTRIBUTING.md:221-238]()
[pyproject.toml:64-75]()
[pyproject.toml:114-118]()

## Contributing from the Browser

You can contribute to Jupyter Notebook without setting up a local environment, using these browser-based options:

### GitHub CodeSpaces

This repository uses the [pixi](https://pixi.sh/) package manager to set up the development environment:

```bash
# Activate development environment
pixi shell

# Build extension
jlpm build

# Start application
pixi run start
```

### Gitpod

You can use [Gitpod](https://gitpod.io/#https://github.com/jupyter/notebook) for a browser-based development environment. The Gitpod configuration automatically builds the application and documentation.

```mermaid
graph TD
    subgraph "Browser-based Development Options"
        GH["GitHub"]
        CS["CodeSpaces"]
        GP["Gitpod"]
        GH_EDITOR["GitHub Editor"]
        GH_DEV["github.dev"]
    end
    
    subgraph "Development Steps"
        EDIT["Edit Code"]
        TEST["Run Tests"]
        BUILD["Build Application"]
        PR["Create Pull Request"]
    end
    
    GH --> CS
    GH --> GP
    GH --> GH_EDITOR
    GH --> GH_DEV
    
    CS --> EDIT
    GP --> EDIT
    GH_EDITOR --> EDIT
    GH_DEV --> EDIT
    
    EDIT --> TEST
    TEST --> BUILD
    BUILD --> PR
```

Sources:
[CONTRIBUTING.md:239-250]()
[.gitpod.yml:1-59]()

## Package Dependencies and Project Structure

Jupyter Notebook has several dependencies specified in its `pyproject.toml` file, including:

- `jupyter_server>=2.4.0,<3`
- `jupyterlab>=4.4.0rc0,<4.5`
- `jupyterlab_server>=2.27.1,<3`
- `notebook_shim>=0.2,<0.3`
- `tornado>=6.2.0`

The project follows a monorepo structure with multiple packages in the `packages` directory. Each package has its own `tsconfig.json` file for TypeScript configuration.

```mermaid
graph TD
    subgraph "Jupyter Notebook Packages"
        APP["@jupyter-notebook/app"]
        APP_EXT["@jupyter-notebook/application-extension"]
        NB_EXT["@jupyter-notebook/notebook-extension"]
        DOC_EXT["@jupyter-notebook/docmanager-extension"]
        TREE_EXT["@jupyter-notebook/tree-extension"]
        TERM_EXT["@jupyter-notebook/terminal-extension"]
    end
    
    subgraph "Dependencies"
        JL["jupyterlab"]
        JS["jupyter_server"]
        JLS["jupyterlab_server"]
        NS["notebook_shim"]
    end
    
    APP --> JL
    APP --> JS
    APP_EXT --> JL
    NB_EXT --> JL
    DOC_EXT --> JL
    TREE_EXT --> JL
    TERM_EXT --> JL
    
    JS --> JLS
    APP --> JLS
    APP --> NS
```

Sources:
[pyproject.toml:33-39]()
[packages/docmanager-extension/tsconfig.json:1-14]()

## Additional Development Tools

### Pre-commit Hooks

The project uses pre-commit hooks to enforce code quality:

- Code formatting with `ruff`, `ruff-format` and `prettier`
- Checking for common issues with pre-commit hooks
- Type checking with `mypy`

To manually run pre-commit hooks:

```bash
pre-commit run
```

### Local Dependencies in Development

For testing changes in dependencies like JupyterLab packages before they're published, you can use `yalc`:

```bash
# Install yalc globally
npm install -g yalc

# Publish dependency package
yalc publish  # From the dependency package directory

# Add to Notebook
yalc add your_package  # From Notebook root directory

# Move entry from dependencies to resolutions in package.json
# Then build
jlpm install && jlpm build
```

Sources:
[CONTRIBUTING.md:73-106]()
[.pre-commit-config.yaml:1-87]()

---

# Page: Setting Up Development Environment

# Setting Up Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitpod.yml](.gitpod.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [nx.json](nx.json)
- [packages/docmanager-extension/tsconfig.json](packages/docmanager-extension/tsconfig.json)
- [pyproject.toml](pyproject.toml)

</details>



This page provides detailed instructions for setting up a development environment for the Jupyter Notebook repository. This guide is intended for developers who want to contribute to the Jupyter Notebook codebase or build extensions on top of it. For information about the build system itself, see [Build System](#3.2), and for information about the testing framework, see [Testing Framework](#3.3).

## Prerequisites

Before setting up a development environment, ensure you have the following prerequisites installed:

- **Python** (≥ 3.9)
- **NodeJS** (required to build the extension packages)
- **Git** (for version control)
- **pip** (Python package installer)

It is recommended to use a package manager like `mamba` or `conda` to create an isolated environment for development.

```mermaid
graph TD
    A["Prerequisites"] --> B["Python ≥ 3.9"]
    A --> C["NodeJS"]
    A --> D["Git"]
    A --> E["pip"]
    
    F["Package Manager (recommended)"] --> G["mamba (preferred)"]
    F --> H["conda"]
    
    I["Development Tools"] --> J["pre-commit"]
    I --> K["hatch"]
    I --> L["jlpm/yarn/npm"]
```

Sources: [CONTRIBUTING.md:8-16](), [pyproject.toml:10-13](), [pyproject.toml:72-75]()

## Local Development Environment Setup

The following steps outline how to set up a local development environment for Jupyter Notebook. Jupyter Notebook follows a monorepo structure with both Python backend and TypeScript/JavaScript frontend components.

### Step 1: Create and Activate Environment

Using `mamba` (recommended for speed) or `conda`:

```bash
# Create a new environment
mamba create -n notebook -c conda-forge python nodejs -y

# Activate the environment
mamba activate notebook
```

Sources: [CONTRIBUTING.md:15-22]()

### Step 2: Install Development Dependencies

Once your environment is activated, install the package in development mode with all required dependencies:

```bash
# Install package in development mode with development, documentation, and testing extras
pip install -e ".[dev,docs,test]"
```

This installs the notebook package with additional dependencies needed for development, documentation, and testing.

Sources: [CONTRIBUTING.md:25](), [pyproject.toml:51-75]()

### Step 3: Install and Build JavaScript Packages

Jupyter Notebook uses `jlpm` (JupyterLab's pinned version of yarn) for managing JavaScript dependencies:

```bash
# Install dependencies
jlpm

# Build packages
jlpm build

# Link the notebook extension and @jupyter-notebook schemas
jlpm develop
```

The `jlpm develop` command links the development version of the notebook extension in place, allowing you to see your changes without reinstalling the package.

Sources: [CONTRIBUTING.md:27-33](), [CONTRIBUTING.md:38-42]()

### Step 4: Enable the Server Extension

Enable the notebook server extension with:

```bash
jupyter server extension enable notebook
```

You can verify the extension is properly installed with:

```bash
jupyter server extension list
```

This should show `notebook enabled` in the output.

Sources: [CONTRIBUTING.md:35-36](), [CONTRIBUTING.md:50-65]()

## Directory Structure and Architecture

Understanding the repository structure is essential for effective development.

```mermaid
graph TD
    subgraph "Repository Structure"
        A["jupyter/notebook"]
        A --> B["notebook/ (Python package)"]
        A --> C["packages/ (TypeScript/JS packages)"]
        A --> D["tests/ (Python tests)"]
        A --> E["ui-tests/ (Frontend tests)"]
        A --> F["docs/ (Documentation)"]
    end
    
    subgraph "Python Backend"
        B --> G["notebook/app.py (Main application)"]
        B --> H["notebook/labextension/ (Built JS assets)"]
        B --> I["notebook/static/ (Static files)"]
    end
    
    subgraph "TypeScript Frontend"
        C --> J["@jupyter-notebook/app"]
        C --> K["@jupyter-notebook/application"]
        C --> L["@jupyter-notebook/application-extension"]
        C --> M["Other extension packages"]
    end
```

Sources: [pyproject.toml:77-112](), [CONTRIBUTING.md:38-39]()

## Development Workflow

### Building and Watching for Changes

During development, you'll likely want to rebuild when files change:

```bash
# Build all packages at once
jlpm build

# Watch for changes and rebuild automatically
jlpm watch
```

The watch script is particularly useful as it automatically rebuilds the app when you make changes to the source code.

Sources: [CONTRIBUTING.md:38-48]()

### Starting the Notebook Server

To start Jupyter Notebook in development mode:

```bash
jupyter notebook
```

This will start the server and open a browser window with the Notebook interface.

Sources: [CONTRIBUTING.md:67-71]()

### Development Process Flow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Setup Environment"]
    B --> C["Install Dependencies"]
    C --> D["Build Packages"]
    D --> E["Enable Extensions"]
    E --> F["Start Notebook"]
    
    F --> G["Make Code Changes"]
    G --> H["Rebuild (jlpm build) or Watch (jlpm watch)"]
    H --> I["Test Changes"]
    I --> J["Run Tests"]
    J --> K["Format Code (pre-commit)"]
    K --> L["Commit and Push"]
```

Sources: [CONTRIBUTING.md:8-71]()

## Package Dependencies and Relationships

Understanding key package dependencies can help with development and debugging.

```mermaid
graph TD
    subgraph "Core Packages"
        A["@jupyter-notebook/app"]
        B["@jupyter-notebook/application"]
        C["@jupyter-notebook/application-extension"]
    end
    
    subgraph "Frontend Dependencies"
        D["JupyterLab Packages"]
        E["@jupyterlab/application"]
        F["@jupyterlab/notebook"]
        G["@jupyterlab/docmanager"]
    end
    
    subgraph "Backend Dependencies"
        H["jupyter_server >=2.4.0,<3"]
        I["jupyterlab >=4.4.0rc0,<4.5"]
        J["jupyterlab_server >=2.27.1,<3"]
        K["notebook_shim >=0.2,<0.3"]
    end
    
    A --> B
    A --> C
    
    B --> E
    C --> E
    
    A --> H
    A --> I
    A --> J
    A --> K
```

Sources: [pyproject.toml:33-39]()

## Code Style and Pre-commit Hooks

Jupyter Notebook uses pre-commit hooks to enforce code style and quality. These are installed automatically with the development dependencies.

The key formatters and linters used are:
- **black** for Python code formatting
- **prettier** for JavaScript/TypeScript code formatting
- **ruff** for Python linting
- **mypy** for Python type checking

You can manually run the pre-commit hooks with:

```bash
pre-commit run
```

Or run hooks on all files with:

```bash
pre-commit run --all-files
```

Sources: [CONTRIBUTING.md:174-221](), [.pre-commit-config.yaml:1-87]()

## Working with Local Dependencies

When developing with local versions of Jupyter Notebook dependencies (like JupyterLab packages), use `yalc` to link them:

1. Install yalc: `npm install -g yalc`
2. From the dependency package directory: `yalc publish`
3. From the notebook repository: `yalc add your_package`
4. Move the dependency from `dependencies` to `resolutions` in package.json
5. Run: `jlpm install && jlpm build`

When you update the dependency, run `jlpm build && yalc push` from the dependency package directory and `yarn install` from the notebook repository.

Sources: [CONTRIBUTING.md:73-106]()

## Alternative Setup Methods

### Using GitHub Codespaces

You can contribute to Jupyter Notebook directly from a web browser using GitHub Codespaces:

1. Start a new Codespace from the repository
2. Run `pixi shell` to activate the development environment
3. Build the extension with `jlpm build`
4. Start the application with `pixi run start`

Sources: [CONTRIBUTING.md:241-247]()

### Using Gitpod

Alternatively, you can use Gitpod:

1. Open the repository in Gitpod: https://gitpod.io/#https://github.com/jupyter/notebook
2. The Gitpod config automatically builds the application and documentation
3. Use the terminal in Gitpod to run commands

Sources: [CONTRIBUTING.md:247-248](), [.gitpod.yml:1-59]()

## Troubleshooting Common Issues

### Package Version Conflicts

If you encounter package version conflicts, ensure your development environment matches the requirements in `pyproject.toml`:

- Python ≥ 3.9
- jupyter_server ≥ 2.4.0, < 3
- jupyterlab ≥ 4.4.0rc0, < 4.5
- jupyterlab_server ≥ 2.27.1, < 3

### JavaScript Build Issues

For JavaScript build issues:

1. Clean the build: `jlpm clean`
2. Reinstall dependencies: `jlpm`
3. Rebuild: `jlpm build`

### Extension Not Found or Not Working

If the notebook extension is not found or not working:

1. Check that it's enabled: `jupyter server extension list`
2. Re-link the extension: `jlpm develop`
3. Restart the Jupyter server

Sources: [CONTRIBUTING.md:50-65]()

## Development Environment Verification Checklist

| Component | Verification Command | Expected Result |
|-----------|----------------------|-----------------|
| Python Package | `pip list \| grep notebook` | Shows notebook installed in development mode |
| Node Packages | `jlpm workspace info` | Lists all workspace packages |
| Server Extension | `jupyter server extension list` | Shows notebook enabled |
| Build Status | `jlpm build` | Completes without errors |
| Pre-commit | `pre-commit run` | Passes all hooks |
| Notebook Server | `jupyter notebook` | Server starts, UI loads in browser |

Sources: [CONTRIBUTING.md:50-65](), [CONTRIBUTING.md:174-221]()

This comprehensive guide should help you set up your development environment for contributing to Jupyter Notebook. For more information on testing your changes, see [Testing Framework](#3.3).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [app/package.json](app/package.json)
- [app/webpack.config.js](app/webpack.config.js)
- [buildutils/package.json](buildutils/package.json)
- [packages/application-extension/package.json](packages/application-extension/package.json)
- [packages/application/package.json](packages/application/package.json)
- [packages/docmanager-extension/package.json](packages/docmanager-extension/package.json)
- [packages/help-extension/package.json](packages/help-extension/package.json)
- [packages/lab-extension/package.json](packages/lab-extension/package.json)
- [packages/notebook-extension/package.json](packages/notebook-extension/package.json)
- [packages/terminal-extension/package.json](packages/terminal-extension/package.json)
- [packages/tree-extension/package.json](packages/tree-extension/package.json)
- [packages/ui-components/package.json](packages/ui-components/package.json)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [yarn.lock](yarn.lock)

</details>



This document explains the build system for the Jupyter Notebook project, detailing how the codebase is compiled, bundled, and packaged. It covers both the JavaScript/TypeScript frontend build process and the Python packaging aspects. For information about setting up a development environment, see [Setting Up Development Environment](#3.1). For creating custom extensions, see [Creating Custom Extensions](#4.2).

## Overview

The Jupyter Notebook v7 build system consists of two main components:

1. **Frontend Build System**: Uses TypeScript, Webpack, and JupyterLab's build tools to compile, bundle, and package the web interface.
2. **Python Packaging**: Uses Hatchling to build and package the Python components and distribute the compiled frontend assets.

This build system follows a hybrid approach where TypeScript code is compiled and bundled into JavaScript, then packaged with Python code to create the final distributable package.

## Build System Architecture

```mermaid
flowchart TD
    subgraph "Frontend Build System"
        TS["TypeScript Source"] --> TSC["TypeScript Compiler\n(tsc)"]
        TSC --> JS["JavaScript Output"]
        JS --> WEBPACK["Webpack\nBundler"]
        CSS["CSS/SCSS Files"] --> WEBPACK
        WEBPACK --> BUNDLE["Bundled Assets\n(JS, CSS)"]
    end

    subgraph "Python Packaging"
        PY["Python Source"] --> HATCH["Hatchling\nBuild Backend"]
        BUNDLE --> HATCH
        HATCH --> PKG["Python Package\n(wheel/sdist)"]
    end

    subgraph "Development Tools"
        JLPM["yarn/jlpm\nPackage Manager"]
        PRECOMMIT["Pre-commit Hooks"]
        PIP["pip"]
    end

    JLPM --> TS
    JLPM --> WEBPACK
    PIP --> HATCH
    PRECOMMIT --> TS
```

Sources: [app/package.json:5-11](app/package.json:5-11), [pyproject.toml:1-4](pyproject.toml:1-4), [.pre-commit-config.yaml:5-87](pre-commit-config.yaml:5-87)

## Frontend Build System

The frontend build system is responsible for compiling TypeScript code into JavaScript and bundling it with other assets like CSS to create the web interface.

### Package Structure

Jupyter Notebook's frontend code is organized into multiple packages:

```mermaid
graph TD
    APP["@jupyter-notebook/app"] --> APPLICATION["@jupyter-notebook/application"]
    APP --> EXTENSIONS["Multiple Extensions\n(notebook, tree, docmanager, etc.)"]
    EXTENSIONS --> APPLICATION
    APPLICATION --> JUPYTERLAB["JupyterLab Core\n(@jupyterlab/*)"]
    
    subgraph "Extensions"
        NOTE["notebook-extension"]
        TREE["tree-extension"]
        DOC["docmanager-extension"]
        TERM["terminal-extension"]
        HELP["help-extension"]
        UI["ui-components"]
    end
```

Sources: [app/package.json:127-191](app/package.json:127-191), [packages/application/package.json:44-55](packages/application/package.json:44-55)

### TypeScript Compilation

Each package is individually compiled from TypeScript to JavaScript using the TypeScript compiler (`tsc`). This is defined in the `package.json` files for each package:

| Package | Build Command | Output |
|---------|--------------|--------|
| application | `tsc -b` | `lib/` |
| application-extension | `tsc -b` | `lib/` |
| notebook-extension | `tsc -b` | `lib/` |
| tree-extension | `tsc -b` | `lib/` |
| ui-components | `tsc -b` | `lib/` |

Each package has a `tsconfig.json` that controls the TypeScript compilation options.

Sources: [packages/application/package.json:32-42](packages/application/package.json:32-42), [packages/application-extension/package.json:33-38](packages/application-extension/package.json:33-38)

### Webpack Configuration

The `@jupyter-notebook/app` package contains the main Webpack configuration that bundles the compiled JavaScript into the final assets. The Webpack configuration:

1. Creates a module federation setup for extension loading
2. Manages dependency sharing between extensions
3. Generates the HTML templates
4. Optimizes the bundle size through code splitting

Key webpack configuration components:

```mermaid
flowchart TD
    WEBPACK["webpack.config.js"] --> ENTRY["Entry Points"]
    WEBPACK --> OUTPUT["Output Configuration"]
    WEBPACK --> MODULE_FED["Module Federation Plugin"]
    WEBPACK --> HTML_PLUGIN["HTML Webpack Plugin"]
    
    MODULE_FED --> SHARED["Shared Dependencies"]
    MODULE_FED --> EXTENSIONS["Extension Loading"]
    
    HTML_PLUGIN --> TEMPLATES["HTML Templates"]
    
    TEMPLATES --> |"Generates"| HTML["Final HTML Files\n(notebooks.html, tree.html, etc.)"]
```

Sources: [app/webpack.config.js:1-274](app/webpack.config.js:1-274), [app/package.json:193-211](app/package.json:193-211)

The main build scripts for the app package are defined in `app/package.json`:

```
"scripts": {
  "build": "webpack",
  "build:prod": "webpack --config ./webpack.prod.config.js",
  "clean": "rimraf build && jlpm run clean:static",
  "clean:static": "rimraf -g \"../notebook/static/!(favicons)\"",
  "watch": "webpack --config ./webpack.config.watch.js"
}
```

Sources: [app/package.json:5-11](app/package.json:5-11)

### Extension System Integration

The build system integrates JupyterLab extensions through:

1. The `jupyterlab` section in package.json files
2. Module federation for dynamically loading extensions
3. Shared dependencies to avoid duplicate code

```mermaid
graph TD
    APP["app/package.json"] --> |"Defines"| PLUGINS["Plugin Configuration"]
    APP --> |"Defines"| MIMEEXT["MIME Extensions"]
    APP --> |"Defines"| SINGLETON["Singleton Packages"]
    
    PLUGINS --> WEBPACK["Webpack Config"]
    MIMEEXT --> WEBPACK
    SINGLETON --> WEBPACK
    
    WEBPACK --> |"Generates"| BUNDLE["Extension Bundles"]
    
    subgraph "JupyterLab Extension System"
        PLUGINS
        MIMEEXT
        SINGLETON
    end
```

Sources: [app/package.json:213-436](app/package.json:213-436), [app/webpack.config.js:35-36](app/webpack.config.js:35-36)

## Python Packaging

The Python side of the build system uses Hatchling to create Python packages that include the compiled frontend assets.

### Hatchling Configuration

The project uses `pyproject.toml` to configure the build system:

```
[build-system]
requires = ["hatchling>=1.11", "jupyterlab>=4.4.0rc0,<4.5"]
build-backend = "hatchling.build"
```

Sources: [pyproject.toml:1-4](pyproject.toml:1-4)

### Build Hooks

The build process includes custom hooks for building the frontend:

```mermaid
flowchart TD
    PYPROJECT["pyproject.toml"] --> |"Configures"| HATCHLING["Hatchling Build Backend"]
    PYPROJECT --> |"Defines"| HOOKS["Build Hooks"]
    
    HOOKS --> JUPYTER_BUILDER["jupyter-builder Hook"]
    
    JUPYTER_BUILDER --> |"Executes"| NPM_BUILD["npm/yarn Build"]
    NPM_BUILD --> |"Runs"| WEBPACK["Webpack"]
    
    WEBPACK --> |"Outputs"| STATIC["Static Assets"]
    
    HATCHLING --> |"Packages"| STATIC
    HATCHLING --> |"Packages"| PY_FILES["Python Files"]
    
    HATCHLING --> WHEEL["wheel Package"]
    HATCHLING --> SDIST["sdist Package"]
```

Sources: [pyproject.toml:152-170](pyproject.toml:152-170)

Key configurations in `pyproject.toml` for the frontend build:

```
[tool.hatch.build.hooks.jupyter-builder]
dependencies = ["hatch-jupyter-builder>=0.5"]
build-function = "hatch_jupyter_builder.npm_builder"
ensured-targets = [
    "notebook/labextension/static/style.js",
]
install-pre-commit-hook = true

[tool.hatch.build.hooks.jupyter-builder.build-kwargs]
build_cmd = "build:prod"
source_dir = "packages"
build_dir = "notebook/static"
npm = ["jlpm"]
```

Sources: [pyproject.toml:152-170](pyproject.toml:152-170)

### Resource Handling

The build system configures how to include static assets and other resources in the Python package:

```
[tool.hatch.build.targets.wheel.shared-data]
"notebook/labextension" = "share/jupyter/labextensions/@jupyter-notebook/lab-extension"
"notebook/schemas/@jupyter-notebook" = "share/jupyter/lab/schemas/@jupyter-notebook"
"jupyter-config/jupyter_server_config.d" = "etc/jupyter/jupyter_server_config.d"
"notebook.svg" = "share/icons/hicolor/scalable/apps/notebook.svg"
"jupyter-notebook.desktop" = "share/applications/jupyter-notebook.desktop"
```

Sources: [pyproject.toml:81-86](pyproject.toml:81-86)

## Development Workflow

The build system supports different workflows for development and production.

### Development Build

For development:

1. Each package can be built individually with `tsc -b`
2. Watch mode is available with `tsc -b --watch` for TypeScript and `webpack --config ./webpack.config.watch.js` for Webpack
3. The `jlpm develop` command sets up a development environment

```mermaid
flowchart LR
    DEV["Developer"] --> |"Edits"| TS["TypeScript Files"]
    DEV --> |"Edits"| PY["Python Files"]
    
    TS --> |"tsc -b --watch"| JS["JavaScript Files"]
    JS --> |"webpack --watch"| BUNDLE["Bundled Assets"]
    
    BUNDLE --> |"Automatic Refresh"| BROWSER["Browser"]
    PY --> |"Restart Server"| SERVER["Jupyter Server"]
    
    SERVER --> BROWSER
```

Sources: [app/package.json:5-11](app/package.json:5-11), [packages/application/package.json:32-42](packages/application/package.json:32-42)

### Production Build

For production builds:

1. `jlpm build:prod` compiles TypeScript and runs Webpack with production optimizations
2. Python package is built with `hatch build`

```
[tool.jupyter-releaser.hooks]
before-bump-version = [
    "python -m pip install -U \"jupyterlab>=4.4.0rc0,<4.5\"",
    "jlpm",
    "jlpm run build:utils",
    "python -m pip install hatch"
]
before-build-npm = [
    "jlpm clean",
    "jlpm build:prod"
]
before-build-python = [
    "jlpm clean"
]
```

Sources: [pyproject.toml:175-188](pyproject.toml:175-188)

## Package Management

The project uses yarn/jlpm for JavaScript package management and pip for Python.

### JavaScript Dependencies

The root `app/package.json` file contains an extensive list of resolutions and dependencies:

```mermaid
graph TD
    APP_PKG["app/package.json"] --> RESOLUTIONS["Resolutions\n(Version Pinning)"]
    APP_PKG --> DEPENDENCIES["Dependencies\n(Runtime Requirements)"]
    APP_PKG --> DEV_DEPS["Dev Dependencies\n(Build Tools)"]
    
    RESOLUTIONS --> |"Ensures"| VERSION_CONSISTENCY["Version Consistency"]
    
    DEPENDENCIES --> NB_EXTS["Notebook Extensions"]
    DEPENDENCIES --> JL_EXTS["JupyterLab Extensions"]
    
    DEV_DEPS --> WEBPACK["Webpack"]
    DEV_DEPS --> CSS_LOADERS["CSS Loaders"]
    DEV_DEPS --> OTHER_TOOLS["Other Build Tools"]
```

Sources: [app/package.json:12-126](app/package.json:12-126), [app/package.json:193-211](app/package.json:193-211)

### Python Dependencies

Python dependencies are specified in `pyproject.toml`:

```
[project]
dependencies = [
    "jupyter_server>=2.4.0,<3",
    "jupyterlab>=4.4.0rc0,<4.5",
    "jupyterlab_server>=2.27.1,<3",
    "notebook_shim>=0.2,<0.3",
    "tornado>=6.2.0",
]
```

Sources: [pyproject.toml:33-39](pyproject.toml:33-39)

## Pre-commit Hooks

The build system integrates with pre-commit hooks to ensure code quality:

```
[tool.hatch.build.hooks.jupyter-builder]
install-pre-commit-hook = true
```

Sources: [pyproject.toml:158](pyproject.toml:158), [.pre-commit-config.yaml:1-87](.pre-commit-config.yaml:1-87)

## Conclusion

The Jupyter Notebook build system combines TypeScript, Webpack, and Python packaging to create a cohesive development experience. It leverages JupyterLab's extension architecture while providing a focused notebook interface. Understanding this build system is essential for contributing to or developing extensions for Jupyter Notebook.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-dist/action.yml](.github/actions/build-dist/action.yml)
- [.github/workflows/auto_author_assign.yml](.github/workflows/auto_author_assign.yml)
- [.github/workflows/binder.yml](.github/workflows/binder.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/check-release.yml](.github/workflows/check-release.yml)
- [.github/workflows/enforce-label.yml](.github/workflows/enforce-label.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/playwright-update.yml](.github/workflows/playwright-update.yml)
- [.github/workflows/prep-release.yml](.github/workflows/prep-release.yml)
- [.github/workflows/publish-changelog.yml](.github/workflows/publish-changelog.yml)
- [.github/workflows/publish-release.yml](.github/workflows/publish-release.yml)
- [.github/workflows/ui-tests.yml](.github/workflows/ui-tests.yml)
- [.github/workflows/upgrade-jupyterlab-dependencies.yml](.github/workflows/upgrade-jupyterlab-dependencies.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [RELEASE.md](RELEASE.md)
- [buildutils/src/get-latest-lab-version.ts](buildutils/src/get-latest-lab-version.ts)
- [buildutils/src/upgrade-lab-dependencies.ts](buildutils/src/upgrade-lab-dependencies.ts)
- [jupyter_config.json](jupyter_config.json)
- [packages/lab-extension/schema/interface-switcher.json](packages/lab-extension/schema/interface-switcher.json)
- [packages/lab-extension/style/base.css](packages/lab-extension/style/base.css)
- [packages/lab-extension/style/index.css](packages/lab-extension/style/index.css)
- [packages/notebook-extension/schema/full-width-notebook.json](packages/notebook-extension/schema/full-width-notebook.json)
- [packages/notebook-extension/src/trusted.tsx](packages/notebook-extension/src/trusted.tsx)
- [packages/notebook-extension/style/base.css](packages/notebook-extension/style/base.css)
- [pyproject.toml](pyproject.toml)
- [ui-tests/playwright.config.ts](ui-tests/playwright.config.ts)
- [ui-tests/test/general.spec.ts](ui-tests/test/general.spec.ts)
- [ui-tests/test/general.spec.ts-snapshots/notebook-chromium-linux.png](ui-tests/test/general.spec.ts-snapshots/notebook-chromium-linux.png)
- [ui-tests/test/general.spec.ts-snapshots/notebook-firefox-linux.png](ui-tests/test/general.spec.ts-snapshots/notebook-firefox-linux.png)
- [ui-tests/test/menus.spec.ts](ui-tests/test/menus.spec.ts)
- [ui-tests/test/menus.spec.ts-snapshots/opened-menu-view-chromium-linux.png](ui-tests/test/menus.spec.ts-snapshots/opened-menu-view-chromium-linux.png)
- [ui-tests/test/menus.spec.ts-snapshots/opened-menu-view-firefox-linux.png](ui-tests/test/menus.spec.ts-snapshots/opened-menu-view-firefox-linux.png)
- [ui-tests/test/mobile.spec.ts](ui-tests/test/mobile.spec.ts)
- [ui-tests/test/mobile.spec.ts-snapshots/notebook-chromium-linux.png](ui-tests/test/mobile.spec.ts-snapshots/notebook-chromium-linux.png)
- [ui-tests/test/mobile.spec.ts-snapshots/notebook-firefox-linux.png](ui-tests/test/mobile.spec.ts-snapshots/notebook-firefox-linux.png)
- [ui-tests/test/notebook.spec.ts](ui-tests/test/notebook.spec.ts)
- [ui-tests/test/notebook.spec.ts-snapshots/notebook-full-width-chromium-linux.png](ui-tests/test/notebook.spec.ts-snapshots/notebook-full-width-chromium-linux.png)
- [ui-tests/test/notebook.spec.ts-snapshots/notebook-full-width-firefox-linux.png](ui-tests/test/notebook.spec.ts-snapshots/notebook-full-width-firefox-linux.png)
- [ui-tests/test/utils.ts](ui-tests/test/utils.ts)

</details>



This page documents the testing framework used in the Jupyter Notebook codebase. It covers the different testing approaches, tools, and how to run tests both locally and in continuous integration environments.

## Overview

The Jupyter Notebook project uses a comprehensive testing approach that includes:

1. Python backend tests using pytest
2. JavaScript frontend tests 
3. UI tests using Playwright
4. Coverage reporting and code quality checks
5. Continuous integration via GitHub Actions

## Testing Architecture

```mermaid
graph TB
    subgraph "Python Testing" 
        PyTests["Python Tests (tests/)"]
        PyTestCmd["hatch run test:test"]
        CovCmd["hatch run cov:test"]
    end
    
    subgraph "JavaScript Testing"
        JSTests["JavaScript Tests"]
        JSTestCmd["hatch run js_test"]
    end
    
    subgraph "UI Testing"
        UITests["UI Tests (ui-tests/)"]
        PlaywrightCmd["jlpm playwright test"]
    end
    
    subgraph "Continuous Integration"
        BuildYml[".github/workflows/build.yml"]
        UITestsYml[".github/workflows/ui-tests.yml"]
        PlaywrightUpdateYml[".github/workflows/playwright-update.yml"]
    end
    
    PyTests --> PyTestCmd
    PyTests --> CovCmd
    JSTests --> JSTestCmd
    UITests --> PlaywrightCmd
    
    PyTestCmd --> BuildYml
    CovCmd --> BuildYml
    JSTestCmd --> BuildYml
    PlaywrightCmd --> UITestsYml
    PlaywrightCmd --> PlaywrightUpdateYml
```

Sources: [pyproject.toml:51-63](), [pyproject.toml:126-129](), [pyproject.toml:130-135](), [.github/workflows/build.yml:34-63](), [.github/workflows/ui-tests.yml:1-63]()

## Python Backend Testing

### Test Dependencies

The Python tests rely on several packages defined in `pyproject.toml`:

```
test = [
    "nbval",               # For notebook validation
    "pytest>=7.0",         # Testing framework
    "requests",            # HTTP requests
    "pytest-tornasync",    # For Tornado async testing
    "pytest-timeout",      # For test timeouts
    "pytest-console-scripts", # For testing scripts
    "ipykernel",           # For notebook execution
    "jupyter_server[test]>=2.4.0,<3",
    "jupyterlab_server[test]>=2.27.1,<3",
    "importlib-resources>=5.0;python_version<\"3.10\"",
]
```

### Configuration

The pytest configuration in `pyproject.toml` sets up various testing parameters:

```
[tool.pytest.ini_options]
minversion = "6.0"
xfail_strict = true
log_cli_level = "info"
addopts = [
  "-ra", "--durations=10", "--color=yes", "--doctest-modules",
   "--showlocals", "--strict-markers", "--strict-config"
]
testpaths = [
    "tests/",
]
timeout = 300
filterwarnings = [
    "error",
    "ignore:There is no current event loop:DeprecationWarning",
    # Additional warnings ignored
]
```

### Running Python Tests

Python tests can be run using the Hatch environment scripts:

```bash
# Run standard tests
hatch run test:test

# Run with coverage
hatch run cov:test
```

Sources: [pyproject.toml:51-63](), [pyproject.toml:190-209](), [pyproject.toml:126-129](), [pyproject.toml:130-135]()

## JavaScript Testing

JavaScript tests verify the frontend components and are run with:

```bash
hatch run js_test
```

This command comes from the Hatch environment scripts in `pyproject.toml`:

```
[tool.hatch.envs.default.scripts]
npm_pack = "jlpm lerna exec -- npm pack"
js_test = "jlpm run build:test && jlpm run test"
```

Sources: [pyproject.toml:120-122]()

## UI Testing with Playwright

UI tests use Playwright to test the notebook interface in real browsers. These tests verify user interactions and visual presentation.

### UI Testing Architecture

```mermaid
graph TB
    subgraph "Configuration"
        PlaywrightConfig["ui-tests/playwright.config.ts"]
        GalataConfig["@jupyterlab/galata"]
    end
    
    subgraph "Test Framework"
        Fixtures["ui-tests/test/fixtures.ts"]
        Utils["ui-tests/test/utils.ts"]
    end
    
    subgraph "Test Files"
        NotebookTest["ui-tests/test/notebook.spec.ts"]
        MobileTest["ui-tests/test/mobile.spec.ts"]
        MenusTest["ui-tests/test/menus.spec.ts"]
        GeneralTest["ui-tests/test/general.spec.ts"]
    end
    
    subgraph "Utilities"
        RunAndAdvance["runAndAdvance()"]
        WaitForKernel["waitForKernelReady()"]
        WaitForNotebook["waitForNotebook()"]
        HideAddCellButton["hideAddCellButton()"]
    end
    
    PlaywrightConfig --> GalataConfig
    PlaywrightConfig --> Fixtures
    
    Utils --> RunAndAdvance
    Utils --> WaitForKernel
    Utils --> WaitForNotebook
    Utils --> HideAddCellButton
    
    Fixtures --> NotebookTest
    Fixtures --> MobileTest
    Fixtures --> MenusTest
    Fixtures --> GeneralTest
    
    Utils --> NotebookTest
    Utils --> MobileTest
    Utils --> MenusTest
    Utils --> GeneralTest
```

Sources: [ui-tests/playwright.config.ts:1-9](), [ui-tests/test/utils.ts:1-14](), [ui-tests/test/notebook.spec.ts:1-68](), [ui-tests/test/mobile.spec.ts:1-30](), [ui-tests/test/menus.spec.ts:1-47](), [ui-tests/test/general.spec.ts:1-8]()

### Test Specs

The UI tests are organized into separate spec files:

| Test File | Description |
|-----------|-------------|
| `notebook.spec.ts` | Tests notebook functionality (title rendering, renaming, outputs scrolling, etc.) |
| `mobile.spec.ts` | Tests the responsive layout for mobile devices |
| `menus.spec.ts` | Tests menu operations and structure |
| `general.spec.ts` | Tests general UI elements and behaviors |

### Utility Functions

The UI tests use several utility functions defined in `utils.ts`:

- `runAndAdvance()`: Runs the selected cell and advances to the next
- `waitForKernelReady()`: Waits until the notebook kernel is ready
- `waitForNotebook()`: Waits for the notebook to be fully loaded
- `hideAddCellButton()`: Hides the add cell button for consistent visual testing

### Running UI Tests

To run UI tests:

```bash
# From the ui-tests directory
jlpm playwright test

# Update snapshots if needed
jlpm playwright test --update-snapshots
```

Sources: [ui-tests/test/utils.ts:1-14](), [ui-tests/test/notebook.spec.ts:10-12](), [.github/workflows/ui-tests.yml:74-76]()

## Coverage Testing

Code coverage is tracked for both Python and JavaScript code to ensure thorough testing.

### Coverage Configuration

```
[tool.coverage.report]
exclude_lines = [
  "pragma: no cover",
  "def __repr__",
  "if self.debug:",
  "if settings.DEBUG",
  "raise AssertionError",
  "raise NotImplementedError",
  "if 0:",
  "if __name__ == .__main__.:",
  "class .*\bProtocol\\):",
  "@(abc\\.)?abstractmethod",
]

[tool.coverage.run]
relative_files = true
source = ["notebook"]
```

### Running Coverage Tests

```bash
hatch run cov:test
```

Sources: [pyproject.toml:211-227](), [pyproject.toml:130-135]()

## Continuous Integration

All tests run automatically in CI using GitHub Actions workflows.

### CI Testing Architecture

```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        BuildYml[".github/workflows/build.yml"]
        UITestsYml[".github/workflows/ui-tests.yml"]
        PlaywrightUpdateYml[".github/workflows/playwright-update.yml"]
    end
    
    subgraph "Test Jobs"
        TestJob["test job"]
        CoverageJob["coverage job"]
        TestMinVersionJob["test_minimum_versions job"]
        TestPrereleasesJob["test_prereleases job"]
        UITestsJob["ui-tests job"]
        TestLintJob["test_lint job"]
        SnapshotUpdateJob["update-snapshots job"]
    end
    
    subgraph "Test Commands"
        HatchCovTest["hatch run cov:test"]
        HatchJSTest["hatch run js_test"]
        PlaywrightTest["jlpm playwright test"]
        HatchTypingTest["hatch run typing:test"]
        HatchLintBuild["hatch run lint:build"]
    end
    
    BuildYml --> TestJob
    BuildYml --> CoverageJob
    BuildYml --> TestMinVersionJob
    BuildYml --> TestPrereleasesJob
    BuildYml --> TestLintJob
    
    UITestsYml --> UITestsJob
    PlaywrightUpdateYml --> SnapshotUpdateJob
    
    TestJob --> HatchCovTest
    TestJob --> HatchJSTest
    
    UITestsJob --> PlaywrightTest
    SnapshotUpdateJob --> PlaywrightTest
    
    TestLintJob --> HatchTypingTest
    TestLintJob --> HatchLintBuild
```

Sources: [.github/workflows/build.yml:34-65](), [.github/workflows/ui-tests.yml:15-30](), [.github/workflows/playwright-update.yml:10-116]()

### Main Test Workflow

The main workflow in `.github/workflows/build.yml` runs:

- Python tests on multiple Python versions (3.9 to 3.13)
- JavaScript tests
- Integration tests
- Tests with minimum dependency versions
- Tests with pre-release dependencies
- Linting and type checking

### UI Test Workflow

The UI tests run in `.github/workflows/ui-tests.yml`:

- Runs Playwright tests on multiple browsers (Firefox, Chromium)
- Stores test artifacts (screenshots, logs)

### Updating Playwright Snapshots

A special workflow in `.github/workflows/playwright-update.yml` helps update Playwright snapshots when UI changes occur. It can be triggered by commenting on a PR with "please update playwright snapshots".

Sources: [.github/workflows/build.yml:34-104](), [.github/workflows/ui-tests.yml:15-76](), [.github/workflows/playwright-update.yml:10-117]()

## Pre-commit Hooks

The project uses pre-commit hooks defined in `.pre-commit-config.yaml` to catch issues before code is committed:

- Code formatting checks (ruff)
- Type checking (mypy)
- Linting
- JSON/YAML validation
- Spelling checks

Sources: [.pre-commit-config.yaml:5-86]()

## Running Tests Locally

You can run the tests locally with the following commands:

```bash
# Python tests
hatch run test:test

# Python tests with coverage
hatch run cov:test

# JavaScript tests
hatch run js_test

# UI tests
cd ui-tests
jlpm playwright test

# Code quality checks
hatch run lint:build
hatch run typing:test
```

Sources: [pyproject.toml:126-129](), [pyproject.toml:130-135](), [pyproject.toml:120-122](), [pyproject.toml:149-150]()

---

# Page: Extension Development

# Extension Development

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
- [setup.py](setup.py)
- [yarn.lock](yarn.lock)

</details>



This page provides a comprehensive guide for developing extensions for Jupyter Notebook v7. Extensions let you customize and enhance Jupyter Notebook by adding new functionality or modifying existing behavior.

For information about the general architecture, see [Architecture](#2). For details about the plugin system that powers extensions, see [Plugin System](#2.2).

## Extension System Overview

Jupyter Notebook v7 is built on JupyterLab components and uses its extension architecture. Extensions are plugin modules that can be registered and loaded in different areas of the application.

```mermaid
graph TD
    subgraph "Core Application"
        APP["NotebookApp"]
        SHELL["NotebookShell"]
    end
    
    subgraph "Extension System"
        PLUGIN_REG["Plugin Registry"]
        
        APP_EXT["application-extension"]
        NOTEBOOK_EXT["notebook-extension"]
        TREE_EXT["tree-extension"]
        DOCMAN_EXT["docmanager-extension"]
        TERM_EXT["terminal-extension"]
        
        JL_EXT["JupyterLab Extensions"]
    end
    
    APP --> SHELL
    APP --> PLUGIN_REG
    
    PLUGIN_REG --> APP_EXT
    PLUGIN_REG --> NOTEBOOK_EXT
    PLUGIN_REG --> TREE_EXT
    PLUGIN_REG --> DOCMAN_EXT
    PLUGIN_REG --> TERM_EXT
    PLUGIN_REG --> JL_EXT
```

Sources: [packages/application/src/app.ts](), [packages/application/src/shell.ts](), [app/package.json]()

## Plugin System

In Jupyter Notebook v7, extensions are defined as `JupyterFrontEndPlugin` objects with the following structure:

```mermaid
classDiagram
    class JupyterFrontEndPlugin {
        id: string
        description: string
        autoStart: boolean
        requires: Token[]
        optional: Token[]
        provides: Token
        activate(app, ...deps): any
    }
```

The plugin system uses dependency injection to provide services between plugins:

1. Plugins can **provide** a service by returning an implementation in the activate function
2. Other plugins can **require** that service by including its token in their requires array
3. Plugins can also list **optional** dependencies that might not be available

Sources: [packages/application-extension/src/index.ts](), [packages/notebook-extension/src/index.ts]()

## Application Areas

Extensions can be targeted to specific areas of the application:

| Extension Area | URL Path | Description |
|---------------|---------|-------------|
| Main | / | Extensions loaded in all views |
| Tree View | /tree | File browser extensions |
| Notebooks | /notebooks | Notebook-specific extensions |
| Consoles | /consoles | Console-specific extensions |
| Editor | /edit | Text editor extensions |

This is configured in the application's package.json:

```json
"jupyterlab": {
  "plugins": {
    "/": {
      "@jupyter-notebook/application-extension": true,
      "@jupyter-notebook/notebook-extension": true
    },
    "/tree": {
      "@jupyter-notebook/tree-extension": true
    },
    "/notebooks": {
      "@jupyterlab/cell-toolbar-extension": true,
      "@jupyterlab/notebook-extension": [...]
    }
  }
}
```

Sources: [app/package.json:222-374]()

## Creating Custom Extensions

The extension development workflow involves these key steps:

```mermaid
graph TD
    DIR["Create Package Directory"]
    PKG["Configure package.json"]
    TS["Configure tsconfig.json"]
    SRC["Create src/index.ts"]
    STYLE["Add style files (optional)"]
    SCHEMA["Create schema files (optional)"]
    BUILD["Build Extension (tsc -b)"]
    INSTALL["Install Extension"]
    TEST["Test Extension"]
    
    DIR --> PKG
    PKG --> TS
    TS --> SRC
    SRC --> STYLE
    STYLE --> SCHEMA
    SCHEMA --> BUILD
    BUILD --> INSTALL
    INSTALL --> TEST
```

Sources: [packages/notebook-extension/package.json](), [packages/terminal-extension/tsconfig.json]()

### Extension Package Structure

A typical extension package looks like this:

```
my-extension/
├── package.json         # Package metadata and dependencies
├── tsconfig.json        # TypeScript configuration
├── src/
│   └── index.ts         # Plugin definitions
├── style/
│   ├── index.css        # CSS styles
│   └── index.js         # Style loader
└── schema/
    └── plugin.json      # Settings schema (optional)
```

### Package Configuration

Your extension's `package.json` should include:

```json
{
  "name": "@my-org/my-extension",
  "version": "1.0.0",
  "description": "My custom extension",
  "main": "lib/index.js",
  "types": "lib/index.d.ts",
  "style": "style/index.css",
  "scripts": {
    "build": "tsc -b",
    "clean": "rimraf lib && rimraf tsconfig.tsbuildinfo",
    "watch": "tsc -b --watch"
  },
  "dependencies": {
    "@jupyter-notebook/application": "^7.4.0",
    "@jupyterlab/application": "~4.4.0"
  },
  "jupyterlab": {
    "extension": true,
    "schemaDir": "schema"
  }
}
```

Sources: [packages/application-extension/package.json](), [packages/notebook-extension/package.json]()

### Extension Implementation

In your `src/index.ts` file, define your plugin:

```typescript
import {
  JupyterFrontEnd,
  JupyterFrontEndPlugin
} from '@jupyterlab/application';

import { INotebookShell } from '@jupyter-notebook/application';

const myPlugin: JupyterFrontEndPlugin<void> = {
  id: '@my-org/my-extension:plugin',
  description: 'My custom extension',
  autoStart: true,
  requires: [INotebookShell],
  activate: (app: JupyterFrontEnd, shell: INotebookShell) => {
    console.log('My extension activated!');
    
    // Extension implementation here
  }
};

export default [myPlugin];
```

Sources: [packages/application-extension/src/index.ts](), [packages/notebook-extension/src/index.ts]()

## Extension APIs

Extensions have access to various APIs through dependency injection. The most important interfaces and services include:

```mermaid
graph TD
    subgraph "Core Interfaces"
        APP["JupyterFrontEnd"]
        SHELL["INotebookShell"]
        CMD["app.commands"]
    end
    
    subgraph "Service Tokens"
        TRACKER["INotebookTracker"]
        DOCMAN["IDocumentManager"]
        SETTINGS["ISettingRegistry"]
        TRANSLATOR["ITranslator"]
        TOOLBAR["IToolbarWidgetRegistry"]
        MAINMENU["IMainMenu"]
        ROUTER["IRouter"]
    end
    
    APP --> CMD
    APP --> SHELL
    
    CMD --> |"addCommand()"| CMD1["Register commands"]
    SHELL --> |"add(widget, area)"| SHELL1["Add UI elements"]
    TRACKER --> |"currentWidget"| TRACKER1["Access notebooks"]
    DOCMAN --> |"open(path)"| DOCMAN1["Manage documents"]
    SETTINGS --> |"load(id)"| SETTINGS1["Load settings"]
    MAINMENU --> |"addMenu()"| MAINMENU1["Add menu items"]
    ROUTER --> |"register()"| ROUTER1["Register routes"]
```

Sources: [packages/application/src/shell.ts](), [packages/application-extension/src/index.ts](), [packages/notebook-extension/src/index.ts]()

### Main Shell Areas

The NotebookShell defines several areas where widgets can be added:

| Area | Description |
|------|-------------|
| main | The main content area |
| left | Left sidebar panel |
| right | Right sidebar panel |
| top | Top area (header) |
| menu | Menu area |
| down | Bottom panel |

You can add widgets to these areas using the `shell.add()` method:

```typescript
shell.add(widget, 'main'); // Add to main area
shell.add(widget, 'left', { rank: 100 }); // Add to left sidebar with rank
```

Sources: [packages/application/src/shell.ts:328-380]()

### Adding Commands

You can register commands that users can invoke from menus, palettes, or keyboard shortcuts:

```typescript
app.commands.addCommand('my-command-id', {
  label: 'My Command',
  execute: () => {
    // Command implementation
  }
});
```

Sources: [packages/application-extension/src/index.ts:339-344](), [packages/notebook-extension/src/index.ts:271-282]()

### Using Toolbar Registry

To add widgets to toolbars, use the `IToolbarWidgetRegistry`:

```typescript
if (toolbarRegistry) {
  toolbarRegistry.addFactory('TopBar', 'myWidget', (toolbar) => {
    const widget = new Widget();
    return widget;
  });
}
```

Sources: [packages/notebook-extension/src/index.ts:342-348](), [packages/application-extension/src/index.ts:609-615]()

### Settings Registry

To handle user settings, use the `ISettingRegistry`:

```typescript
if (settingRegistry) {
  settingRegistry.load(plugin.id).then((settings) => {
    // Read settings
    const value = settings.get('mySetting').composite as boolean;
    
    // Connect to changes
    settings.changed.connect(() => {
      // Handle setting changes
    });
  });
}
```

Sources: [packages/notebook-extension/src/index.ts:247-268](), [packages/application-extension/src/index.ts:486-499]()

## Real-World Examples

Here are examples from the Jupyter Notebook codebase:

### Notebook Kernel Logo Extension

This extension displays the kernel logo in the notebook interface:

```typescript
const kernelLogo: JupyterFrontEndPlugin<void> = {
  id: '@jupyter-notebook/notebook-extension:kernel-logo',
  description: 'The kernel logo plugin.',
  autoStart: true,
  requires: [INotebookShell],
  optional: [IToolbarWidgetRegistry],
  activate: (app, shell, toolbarRegistry) => {
    // Create the logo widget
    const node = document.createElement('div');
    const img = document.createElement('img');
    
    // Update when the current notebook changes
    const onChange = async () => {
      const current = shell.currentWidget;
      if (!(current instanceof NotebookPanel)) {
        return;
      }
      
      // Get and display the kernel logo
      const name = current.sessionContext.session?.kernel?.name ?? '';
      const spec = serviceManager.kernelspecs?.specs?.kernelspecs[name];
      if (spec?.resources['logo-64x64']) {
        img.src = spec.resources['logo-64x64'];
        img.title = spec.display_name;
      }
    };
    
    // Register with the toolbar
    if (toolbarRegistry) {
      toolbarRegistry.addFactory('TopBar', 'kernelLogo', (toolbar) => {
        const widget = new Widget({ node });
        widget.addClass('jp-NotebookKernelLogo');
        return widget;
      });
    }
    
    shell.currentChanged.connect(onChange);
  }
};
```

Sources: [packages/notebook-extension/src/index.ts:295-353]()

### Application Logo Extension

This extension adds the Jupyter logo to the top of the application:

```typescript
const logo: JupyterFrontEndPlugin<void> = {
  id: '@jupyter-notebook/application-extension:logo',
  description: 'The logo plugin.',
  autoStart: true,
  activate: (app: JupyterFrontEnd) => {
    const baseUrl = PageConfig.getBaseUrl();
    const node = document.createElement('a');
    node.href = `${baseUrl}tree`;
    node.target = '_blank';
    node.rel = 'noopener noreferrer';
    const logo = new Widget({ node });

    jupyterIcon.element({
      container: node,
      elementPosition: 'center',
      padding: '2px 2px 2px 8px',
      height: '28px',
      width: 'auto',
      cursor: 'pointer',
      margin: 'auto',
    });
    logo.id = 'jp-NotebookLogo';
    app.shell.add(logo, 'top', { rank: 0 });
  }
};
```

Sources: [packages/application-extension/src/index.ts:181-205]()

## Building and Testing Extensions

The development workflow involves:

1. **Building**: Transpile TypeScript to JavaScript
   ```bash
   npm run build  # Build once
   npm run watch  # Build and watch for changes
   ```

2. **Installing**: Link your extension for development
   ```bash
   jupyter labextension develop --overwrite .
   ```

3. **Testing**: Launch Jupyter Notebook to test your extension
   ```bash
   jupyter notebook
   ```

Sources: [packages/notebook-extension/package.json:33-39](), [packages/lab-extension/package.json:32-44]()

## Conclusion

Developing extensions for Jupyter Notebook v7 allows you to customize and enhance the notebook experience. By leveraging the JupyterLab plugin architecture, you can create extensions that integrate seamlessly with the application.

For more detailed information about creating specific types of extensions, refer to the examples in the repository and the interfaces defined in the application and shell modules.

---

# Page: Extension API

# Extension API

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



This document provides a comprehensive guide to the Jupyter Notebook Extension API, detailing how extensions are structured, loaded, and interact with the application. The Extension API allows developers to enhance and customize Jupyter Notebook v7 functionality through its plugin-based architecture.

For information about creating custom extensions, see [Creating Custom Extensions](#4.2).

## Architecture Overview

Jupyter Notebook v7 is built on JupyterLab components and uses a similar extension architecture. Extensions are JavaScript/TypeScript packages that export one or more plugins which can be registered with the application.

```mermaid
graph TD
    subgraph "Jupyter Notebook Application"
        APP["NotebookApp"]
        SHELL["NotebookShell"]
        PLUGREG["Plugin Registry"]
    end
    
    subgraph "Extension System"
        EXT["Extension Package"]
        PLUGIN["JupyterFrontEndPlugin"]
        TOKEN["Tokens (Interfaces)"]
    end
    
    subgraph "Services"
        DOCMGR["IDocumentManager"]
        MAINMENU["IMainMenu"]
        CMDPAL["ICommandPalette"]
        SETTINGS["ISettingRegistry"]
    end
    
    APP --> SHELL
    APP --> PLUGREG
    
    EXT --> PLUGIN
    PLUGIN --> PLUGREG
    PLUGIN --> TOKEN
    
    PLUGIN --> DOCMGR
    PLUGIN --> MAINMENU
    PLUGIN --> CMDPAL
    PLUGIN --> SETTINGS
```

Sources: 
- [packages/application/src/app.ts:27-175]()
- [packages/application/src/shell.ts:26-494]()
- [packages/application-extension/src/index.ts:1-91]()

## Plugin Structure

Plugins in Jupyter Notebook implement the `JupyterFrontEndPlugin` interface from JupyterLab:

```mermaid
classDiagram
    class JupyterFrontEndPlugin~T~ {
        +string id
        +string description
        +boolean autoStart
        +Token[] requires
        +Token[] optional
        +Token~T~ provides
        +function activate(app, ...args)
    }
    
    class Token~T~ {
        +string name
    }
    
    class ExtensionPlugin {
        +string id
        +activate(app, ...dependencies)
    }
    
    JupyterFrontEndPlugin~T~ <|-- ExtensionPlugin
    JupyterFrontEndPlugin~T~ --> Token~T~
```

Each plugin must have:

- A unique `id` to identify it within the application
- An `activate` function called when the plugin is loaded

Plugins may also have:

- A `description` that explains its purpose
- An `autoStart` flag (default: `true`) to control activation at startup
- `requires` array of required token dependencies 
- `optional` array of optional token dependencies
- A `provides` token that other plugins can require

Sources:
- [packages/application-extension/src/index.ts:136-161]()
- [packages/notebook-extension/src/index.ts:90-151]()
- [packages/lab-extension/src/index.ts:68-221]()

## Plugin Registration

Plugins are registered with the application using the `jupyterlab` property in `package.json`:

```javascript
{
  "jupyterlab": {
    "extension": true,
    "plugins": {
      "/": {
        "@jupyter-notebook/application-extension": true,
        "@jupyter-notebook/notebook-extension": true
      },
      "/tree": {
        "@jupyter-notebook/tree-extension": true
      },
      "/notebooks": {
        "@jupyterlab/notebook-extension": [
          "@jupyterlab/notebook-extension:tools",
          "@jupyterlab/notebook-extension:search"
        ]
      }
    }
  }
}
```

The `plugins` object maps URL routes to plugins, allowing extensions to be activated only on specific pages. This enables creating specialized extensions for:

- `/` (all pages)
- `/tree` (file browser page)
- `/notebooks` (notebook editor pages)
- `/edit` (text editor pages)
- `/consoles` (console pages)

Sources:
- [app/package.json:213-437]()

## Shell Architecture

The `NotebookShell` defines the UI layout and provides APIs for adding and managing widgets. Extensions can add widgets to the following areas:

```mermaid
graph TD
    subgraph "NotebookShell"
        TOP["Top Area"]
        MENU["Menu Area"]
        LEFT["Left Sidebar"]
        MAIN["Main Area"]
        RIGHT["Right Sidebar"]
        DOWN["Down Area"]
    end
    
    WIDGET["Widget"] --> |"add(widget, 'top')"| TOP
    WIDGET --> |"add(widget, 'menu')"| MENU
    WIDGET --> |"add(widget, 'left')"| LEFT
    WIDGET --> |"add(widget, 'main')"| MAIN
    WIDGET --> |"add(widget, 'right')"| RIGHT
    WIDGET --> |"add(widget, 'down')"| DOWN
```

Key shell methods for extensions:

| Method | Description |
|--------|-------------|
| `add(widget, area, options)` | Add a widget to an area |
| `widgets(area)` | Get all widgets in an area |
| `activateById(id)` | Activate a widget by its ID |
| `expandLeft(id)`, `collapseLeft()` | Control left sidebar |
| `expandRight(id)`, `collapseRight()` | Control right sidebar |
| `expandTop()`, `collapseTop()` | Control top area |

Sources:
- [packages/application/src/shell.ts:77-494]()
- [packages/application/test/shell.spec.ts:10-183]()

## Dependency Injection System

Jupyter Notebook uses a token-based dependency injection system that allows plugins to:

1. Provide services to other plugins
2. Consume services provided by other plugins
3. Declare optional dependencies

```mermaid
graph LR
    subgraph "Provider Plugin"
        PROV["activate()"] --> SERVICE["IMyService Implementation"]
        SERVICE --> TOKEN["IMyService Token"]
    end
    
    subgraph "Consumer Plugin"
        REQ["requires: [IMyService]"]
        ACT["activate(app, myService)"]
    end
    
    TOKEN --> REQ
    REQ --> ACT
```

Common tokens include:

| Token | Description |
|-------|-------------|
| `INotebookShell` | Shell interface for widget placement |
| `IDocumentManager` | Document management operations |
| `IMainMenu` | Application main menu |
| `ICommandPalette` | Command palette interface |
| `ISettingRegistry` | Settings access and modification |
| `INotebookTracker` | Track notebook instances |
| `ITranslator` | Internationalization |
| `IRenderMimeRegistry` | MIME renderers |

Example plugin requiring dependencies:

```typescript
const plugin: JupyterFrontEndPlugin<void> = {
  id: 'my-extension:plugin',
  requires: [IMainMenu, ITranslator],
  optional: [ISettingRegistry],
  activate: (app, mainMenu, translator, settingRegistry) => {
    // Implementation using dependencies
  }
};
```

Sources:
- [packages/application-extension/src/index.ts:397-465]()
- [packages/notebook-extension/src/index.ts:218-288]()

## Creating Extensions

A typical Jupyter Notebook extension package structure:

```
my-extension/
  ├── package.json         # Package metadata and dependencies
  ├── tsconfig.json        # TypeScript configuration
  ├── src/
  │   └── index.ts         # Plugin implementation
  ├── style/
  │   └── index.css        # Extension styles
  └── schema/
      └── plugin.json      # Settings schema
```

Essential elements in `package.json`:

```javascript
{
  "name": "@jupyter-notebook/my-extension",
  "version": "1.0.0",
  "main": "lib/index.js",
  "types": "lib/index.d.ts",
  "style": "style/index.css",
  "dependencies": {
    "@jupyter-notebook/application": "^7.4.0",
    "@jupyterlab/application": "~4.4.0"
  },
  "jupyterlab": {
    "extension": true,
    "schemaDir": "schema"
  }
}
```

Basic plugin implementation in `src/index.ts`:

```typescript
import {
  JupyterFrontEnd,
  JupyterFrontEndPlugin
} from '@jupyterlab/application';

const plugin: JupyterFrontEndPlugin<void> = {
  id: 'my-extension:plugin',
  autoStart: true,
  activate: (app: JupyterFrontEnd) => {
    console.log('My extension activated!');
  }
};

export default plugin;
```

Sources:
- [packages/application-extension/package.json:1-70]()
- [packages/notebook-extension/package.json:1-66]()
- [packages/lab-extension/package.json:1-104]()

## Common Extension Patterns

### Adding Commands and Menu Items

```typescript
const plugin: JupyterFrontEndPlugin<void> = {
  id: 'my-extension:command',
  autoStart: true,
  requires: [IMainMenu, ITranslator],
  activate: (app, mainMenu, translator) => {
    const { commands } = app;
    const trans = translator.load('myextension');
    
    commands.addCommand('my-command', {
      label: trans.__('My Command'),
      execute: () => { /* implementation */ }
    });
    
    mainMenu.fileMenu.addItem({ command: 'my-command' });
  }
};
```

### Adding a Widget to the Shell

```typescript
const plugin: JupyterFrontEndPlugin<void> = {
  id: 'my-extension:widget',
  autoStart: true,
  requires: [INotebookShell],
  activate: (app, shell) => {
    const widget = new Widget();
    widget.id = 'my-widget';
    widget.title.label = 'My Widget';
    
    shell.add(widget, 'right');
  }
};
```

### Working with Settings

```typescript
const plugin: JupyterFrontEndPlugin<void> = {
  id: 'my-extension:settings',
  autoStart: true,
  requires: [ISettingRegistry],
  activate: (app, settingRegistry) => {
    settingRegistry.load(plugin.id).then(settings => {
      const mySetting = settings.get('mySetting').composite as boolean;
      
      settings.changed.connect(() => {
        // Handle settings changes
      });
    });
  }
};
```

Sources:
- [packages/application-extension/src/index.ts:325-362]() 
- [packages/notebook-extension/src/index.ts:156-188]()
- [packages/lab-extension/src/index.ts:68-221]()

## Extension Compatibility

Jupyter Notebook v7 is built on JupyterLab components, so many JupyterLab extensions are compatible with Jupyter Notebook v7, especially those that:

1. Extend document editing capabilities
2. Add new renderers
3. Enhance UI functionality

Some considerations for compatibility:

- JupyterLab extensions that modify the main layout may not work as expected
- Extensions should check for the current application context using `instanceof NotebookApp`
- Extensions can provide different functionality in Notebook vs. Lab contexts

```typescript
activate: (app: JupyterFrontEnd) => {
  if (app instanceof NotebookApp) {
    // Notebook-specific behavior
  } else if (app instanceof JupyterLab) {
    // JupyterLab-specific behavior
  }
}
```

Sources:
- [packages/application-extension/src/index.ts:142-149]()
- [packages/lab-extension/src/index.ts:104-113]()

## Best Practices

1. **Use dependency injection** to access services rather than importing them directly
2. **Handle optional dependencies gracefully** with fallbacks when services aren't available
3. **Restrict plugins to relevant pages** using the route-specific registration
4. **Use translation services** for internationalization support
5. **Follow JupyterLab extension development patterns** for maximum compatibility
6. **Minimize side effects** during plugin activation
7. **Use settings for configuration** rather than hardcoded values

Sources:
- [packages/application-extension/src/index.ts:410-463]()
- [packages/notebook-extension/src/index.ts:224-268]()

---

# Page: Creating Custom Extensions

# Creating Custom Extensions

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
- [setup.py](setup.py)
- [yarn.lock](yarn.lock)

</details>



This document provides a comprehensive technical guide for developing custom extensions for Jupyter Notebook v7+. It covers the extension architecture, development process, and best practices for creating extensions that enhance Jupyter Notebook's functionality. For information about the extension API and interfaces available to developers, see [Extension API](#4.1).

## Extension Architecture Overview

Jupyter Notebook v7+ is built on JupyterLab's plugin architecture, which uses a dependency injection system to provide services and extend functionality. Extensions in Jupyter Notebook are implemented as plugins that conform to the `JupyterFrontEndPlugin` interface.

```mermaid
graph TD
    subgraph "Extension System"
        PLUGIN["JupyterFrontEndPlugin"]
        PLUGIN --> ID["id: string"]
        PLUGIN --> AUTO["autoStart: boolean"]
        PLUGIN --> DESC["description: string"]
        PLUGIN --> REQ["requires: Token[]"]
        PLUGIN --> OPT["optional: Token[]"]
        PLUGIN --> PROV["provides: Token"]
        PLUGIN --> ACT["activate(): function"]
    end
    
    subgraph "Application"
        APP["NotebookApp"]
        SHELL["NotebookShell"]
        REGISTRY["Plugin Registry"]
    end
    
    APP --> SHELL
    APP --> REGISTRY
    REGISTRY --> PLUGIN
```

Sources: [packages/application/src/app.ts:27-213](). [packages/application-extension/src/index.ts:1-894]()

Each extension must define:
- A unique ID string
- An activation function that is called when the plugin is loaded
- Optional description
- Whether it should auto-start
- Required and optional dependencies (specified as tokens)
- What interface it provides (if any)

## Shell Architecture and Extension Points

When developing extensions, you need to understand where your UI components can be placed. Jupyter Notebook uses a shell architecture with distinct areas where widgets can be added.

```mermaid
graph TD
    subgraph "NotebookShell Areas"
        TOP["top (header area)"]
        MENU["menu (menubar area)"]
        MAIN["main (content area)"]
        LEFT["left (left sidebar)"]
        RIGHT["right (right sidebar)"]
        DOWN["down (bottom panel)"]
    end
    
    subgraph "Extension Points"
        CMD["Commands"]
        PALETTE["Command Palette"]
        TOOLBAR["Toolbar"]
        SETTINGS["Settings"]
    end
    
    SHELL["NotebookShell"] --> TOP
    SHELL --> MENU
    SHELL --> MAIN
    SHELL --> LEFT
    SHELL --> RIGHT
    SHELL --> DOWN
    
    MAIN --> TOOLBAR
    MAIN --> CMD
    CMD --> PALETTE
    CMD --> SETTINGS
```

Sources: [packages/application/src/shell.ts:77-494](). [packages/application-extension/src/index.ts:328-380]()

The shell areas include:
- `top`: Header area at the top of the page
- `menu`: Menu bar below the header
- `main`: Main content area (notebook, text editor, etc.)
- `left`: Left sidebar for file browser, etc.
- `right`: Right sidebar for property inspector, etc.
- `down`: Bottom panel for additional content

## Extension Package Structure

A Jupyter Notebook extension is structured as an npm package with specific files and configurations.

```mermaid
graph TD
    EXT["Extension Package"]
    EXT --> PKG["package.json"]
    EXT --> TSCONFIG["tsconfig.json"]
    EXT --> SRC["src/"]
    EXT --> STYLE["style/"]
    EXT --> SCHEMA["schema/"]
    
    SRC --> INDEX["index.ts"]
    STYLE --> CSS["index.css"]
    STYLE --> JS["index.js"]
    SCHEMA --> JSON["plugin.json"]
```

Sources: [packages/application-extension/package.json:1-70](). [packages/notebook-extension/package.json:1-66]()

Key components:
1. `package.json`: Defines metadata, dependencies, and build scripts
2. `tsconfig.json`: TypeScript configuration
3. `src/index.ts`: Main extension code
4. `style/`: CSS styles and style loader
5. `schema/`: JSON schema for settings (optional)

### Package.json Configuration

The `package.json` file contains essential metadata and configuration for the extension:

```json
{
  "name": "@jupyter-notebook/my-extension",
  "version": "1.0.0",
  "description": "My custom Jupyter Notebook extension",
  "main": "lib/index.js",
  "types": "lib/index.d.ts",
  "style": "style/index.css",
  "scripts": {
    "build": "tsc -b",
    "clean": "rimraf lib && rimraf tsconfig.tsbuildinfo",
    "watch": "tsc -b --watch"
  },
  "dependencies": {
    "@jupyter-notebook/application": "^7.0.0",
    "@jupyterlab/application": "~4.0.0"
  },
  "jupyterlab": {
    "extension": true,
    "schemaDir": "schema"
  }
}
```

Sources: [packages/application-extension/package.json:1-70](). [packages/notebook-extension/package.json:1-66]()

The `jupyterlab` field is crucial as it tells the system this is a JupyterLab/Notebook extension and includes:
- `extension`: Set to `true` for a frontend extension
- `schemaDir`: Directory containing settings schema
- `outputDir`: Output directory for the built extension (optional)

## Creating a Basic Extension

Let's walk through creating a basic extension for Jupyter Notebook.

### Step 1: Set up the package structure

```bash
mkdir my-notebook-extension
cd my-notebook-extension
npm init
```

Create the following files:
- `package.json`: Package metadata and dependencies
- `tsconfig.json`: TypeScript configuration
- `src/index.ts`: Main extension code
- `style/index.css`: CSS styles
- `style/index.js`: Style loader

### Step 2: Configure package.json

```json
{
  "name": "my-notebook-extension",
  "version": "0.1.0",
  "description": "My custom Jupyter Notebook extension",
  "main": "lib/index.js",
  "types": "lib/index.d.ts",
  "style": "style/index.css",
  "scripts": {
    "build": "tsc -b",
    "clean": "rimraf lib && rimraf tsconfig.tsbuildinfo",
    "watch": "tsc -b --watch"
  },
  "dependencies": {
    "@jupyter-notebook/application": "^7.0.0",
    "@jupyterlab/application": "~4.0.0",
    "@jupyterlab/apputils": "~4.0.0"
  },
  "devDependencies": {
    "rimraf": "^3.0.2",
    "typescript": "~5.0.0"
  },
  "jupyterlab": {
    "extension": true
  }
}
```

### Step 3: Implement the extension

Create the main extension file at `src/index.ts`:

```typescript
import {
  JupyterFrontEnd,
  JupyterFrontEndPlugin
} from '@jupyterlab/application';

import { ICommandPalette } from '@jupyterlab/apputils';

import { INotebookShell } from '@jupyter-notebook/application';

/**
 * A plugin that adds a command to the command palette
 */
const plugin: JupyterFrontEndPlugin<void> = {
  id: 'my-notebook-extension:plugin',
  description: 'A custom Jupyter Notebook extension',
  autoStart: true,
  requires: [ICommandPalette],
  optional: [INotebookShell],
  activate: (
    app: JupyterFrontEnd,
    palette: ICommandPalette,
    shell: INotebookShell | null
  ) => {
    const { commands } = app;
    
    const command = 'my-extension:hello-world';
    commands.addCommand(command, {
      label: 'Hello World',
      execute: () => {
        window.alert('Hello World from my extension!');
      }
    });
    
    palette.addItem({
      command,
      category: 'My Extensions'
    });
  }
};

export default plugin;
```

Sources: [packages/application-extension/src/index.ts:1-894](). [packages/notebook-extension/src/index.ts:1-151]()

### Step 4: Build and install the extension

```bash
# Build the extension
npm run build

# Install the extension
jupyter labextension install .

# or for development
jupyter labextension develop . --overwrite
```

## Extension Types and Examples

Jupyter Notebook supports various types of extensions. Let's look at examples for each type.

### Application Extensions

Application extensions add functionality to the application itself, such as adding commands, modifying menus, or handling application-level events.

**Example: Dirty Check Extension**

This extension checks if the application is dirty before closing the browser tab:

```typescript
const dirty: JupyterFrontEndPlugin<void> = {
  id: '@jupyter-notebook/application-extension:dirty',
  description: 'Check if the application is dirty before closing the browser tab.',
  autoStart: true,
  requires: [ILabStatus, ITranslator],
  activate: (
    app: JupyterFrontEnd,
    status: ILabStatus,
    translator: ITranslator
  ): void => {
    const trans = translator.load('notebook');
    const message = trans.__(
      'Are you sure you want to exit Jupyter Notebook?\n\nAny unsaved changes will be lost.'
    );

    window.addEventListener('beforeunload', (event) => {
      if (app.status.isDirty) {
        return ((event as any).returnValue = message);
      }
    });
  },
};
```

Sources: [packages/application-extension/src/index.ts:133-161]()

### UI Extensions

UI extensions add or modify UI elements like buttons, panels, and other visual components.

**Example: Logo Extension**

This extension adds the Jupyter logo to the top area:

```typescript
const logo: JupyterFrontEndPlugin<void> = {
  id: '@jupyter-notebook/application-extension:logo',
  description: 'The logo plugin.',
  autoStart: true,
  activate: (app: JupyterFrontEnd) => {
    const baseUrl = PageConfig.getBaseUrl();
    const node = document.createElement('a');
    node.href = `${baseUrl}tree`;
    node.target = '_blank';
    node.rel = 'noopener noreferrer';
    const logo = new Widget({ node });

    jupyterIcon.element({
      container: node,
      elementPosition: 'center',
      padding: '2px 2px 2px 8px',
      height: '28px',
      width: 'auto',
      cursor: 'pointer',
      margin: 'auto',
    });
    logo.id = 'jp-NotebookLogo';
    app.shell.add(logo, 'top', { rank: 0 });
  },
};
```

Sources: [packages/application-extension/src/index.ts:180-205]()

### Toolbar Extensions

Extensions can add buttons or other widgets to toolbars.

**Example: Interface Switcher Extension**

This extension adds a button to switch between different interfaces:

```typescript
const interfaceSwitcher: JupyterFrontEndPlugin<void> = {
  id: '@jupyter-notebook/lab-extension:interface-switcher',
  description: 'A plugin to add custom toolbar items to the notebook page.',
  autoStart: true,
  requires: [ITranslator],
  optional: [
    INotebookTracker,
    ICommandPalette,
    INotebookPathOpener,
    INotebookShell,
    ILabShell,
    IToolbarWidgetRegistry,
  ],
  activate: (
    app: JupyterFrontEnd,
    translator: ITranslator,
    notebookTracker: INotebookTracker | null,
    palette: ICommandPalette | null,
    notebookPathOpener: INotebookPathOpener | null,
    notebookShell: INotebookShell | null,
    labShell: ILabShell | null,
    toolbarRegistry: IToolbarWidgetRegistry | null
  ) => {
    // Implementation details
  }
};
```

Sources: [packages/lab-extension/src/index.ts:68-220]()

### Feature Extensions

Feature extensions add specific functionality to the notebook.

**Example: Full Width Notebook Extension**

This extension adds a command to toggle full-width display for notebooks:

```typescript
const fullWidthNotebook: JupyterFrontEndPlugin<void> = {
  id: '@jupyter-notebook/notebook-extension:full-width-notebook',
  description: 'A plugin to set the notebook to full width.',
  autoStart: true,
  requires: [INotebookTracker],
  optional: [ICommandPalette, ISettingRegistry, ITranslator],
  activate: (
    app: JupyterFrontEnd,
    tracker: INotebookTracker,
    palette: ICommandPalette | null,
    settingRegistry: ISettingRegistry | null,
    translator: ITranslator | null
  ) => {
    // Implementation details
  }
};
```

Sources: [packages/notebook-extension/src/index.ts:218-290]()

## Extension Development Workflow

The typical workflow for developing a Jupyter Notebook extension:

```mermaid
flowchart TD
    START["Create Extension Package"] --> DEPS["Install Dependencies"]
    DEPS --> DEV["Write Extension Code"]
    DEV --> BUILD["Build Extension"]
    BUILD --> INSTALL["Install Extension"]
    INSTALL --> TEST["Test in Notebook"]
    TEST --> ITERATE["Refine Implementation"]
    ITERATE --> DEV
    ITERATE --> PUBLISH["Publish Extension"]
```

Sources: [packages/application-extension/package.json:33-39](). [packages/lab-extension/package.json:32-43]()

1. **Create package structure** with the necessary configuration files
2. **Install dependencies** including Jupyter Notebook/Lab
3. **Write extension code** in TypeScript
4. **Build the extension** with TypeScript compiler
5. **Install the extension** using `jupyter labextension install`
6. **Test the extension** in Jupyter Notebook
7. **Iterate and refine** until the extension works as expected
8. **Publish the extension** to npm or another package registry

## Extension Integration Patterns

Jupyter Notebook extensions can integrate with the application in several ways:

### Adding Commands

Commands are a fundamental way to add functionality:

```typescript
// Add a command to the application
app.commands.addCommand('my-extension:command', {
  label: 'My Command',
  execute: () => {
    console.log('Command executed');
  }
});

// Add the command to the palette
palette.addItem({
  command: 'my-extension:command',
  category: 'My Category'
});
```

Sources: [packages/application-extension/src/index.ts:339-355](). [packages/notebook-extension/src/index.ts:271-288]()

### Adding UI Widgets

Widgets can be added to different areas of the shell:

```typescript
// Create a widget
const widget = new Widget();
widget.id = 'my-widget';

// Add to a shell area
app.shell.add(widget, 'left');

// With options
app.shell.add(widget, 'top', { rank: 100 });
```

Sources: [packages/application/src/shell.ts:328-380](). [packages/notebook-extension/src/index.ts:528-534]()

### Registering Toolbar Items

Extensions can add items to toolbars using the toolbar registry:

```typescript
if (toolbarRegistry) {
  toolbarRegistry.addFactory('Notebook', 'myButton', (panel) => {
    const button = new ToolbarButton({
      icon: someIcon,
      onClick: () => { /* action */ },
      tooltip: 'My Button'
    });
    return button;
  });
}
```

Sources: [packages/notebook-extension/src/index.ts:342-347](). [packages/lab-extension/src/index.ts:213-219]()

### Providing and Consuming Services

Extensions can provide services to other extensions:

```typescript
// Extension providing a service
const serviceProvider: JupyterFrontEndPlugin<MyService> = {
  id: 'my-extension:service',
  provides: IMyService, // Token defined elsewhere
  activate: (app) => {
    return new MyService();
  }
};

// Extension consuming a service
const serviceConsumer: JupyterFrontEndPlugin<void> = {
  id: 'my-extension:consumer',
  requires: [IMyService],
  activate: (app, myService: MyService) => {
    myService.doSomething();
  }
};
```

Sources: [packages/application-extension/src/index.ts:368-376](). [packages/application-extension/src/index.ts:397-465]()

## Best Practices

When developing extensions for Jupyter Notebook, follow these technical best practices:

### Extension Organization

1. **Unique ID**: Use a namespaced ID like `@org/package-name:plugin-name`
2. **Single Responsibility**: Each plugin should have a single, focused purpose
3. **Dependency Management**: Clearly specify required and optional dependencies
4. **Error Handling**: Properly handle errors and edge cases

### Performance Considerations

1. **Lazy Loading**: Initialize expensive resources only when needed
2. **Efficient DOM Operations**: Minimize DOM manipulations
3. **Memory Management**: Properly dispose of resources when no longer needed

### Compatibility

1. **Version Compatibility**: Specify compatible versions of Jupyter Notebook/Lab
2. **Browser Compatibility**: Test across different browsers
3. **Responsive Design**: Ensure UI works on different screen sizes

### TypeScript Best Practices

1. **Type Safety**: Use proper TypeScript types and interfaces
2. **Avoid `any`**: Avoid using the `any` type when possible
3. **Documentation**: Add JSDoc comments to document functions and interfaces

## Extension Publishing

To publish your extension:

1. **Build the extension**: `npm run build`
2. **Verify it works**: Install locally and test
3. **Update version**: Update version in `package.json`
4. **Publish to npm**: `npm publish`
5. **Share with users**: Provide installation instructions

Users can install your extension with:

```bash
pip install jupyterlab
jupyter labextension install my-notebook-extension
```

## Debugging Extensions

When debugging extensions:

1. **Browser Developer Tools**: Use browser developer tools to inspect elements, check console output, and set breakpoints
2. **Watch Mode**: Use `npm run watch` to automatically rebuild on changes
3. **Debug Logs**: Add console.log statements for debugging (remove before production)
4. **Extension Development Mode**: Install with `jupyter labextension develop . --overwrite` for easier development

## Conclusion

Creating custom extensions for Jupyter Notebook allows you to enhance the notebook interface with new features and capabilities. By understanding the extension architecture and following the patterns shown in this guide, you can develop extensions that integrate seamlessly with Jupyter Notebook.

Remember that Jupyter Notebook v7+ is built on JupyterLab's architecture, so many JupyterLab extension development resources and patterns also apply to Notebook extensions.

Sources: [packages/application/src/app.ts:27-213](). [packages/application/src/shell.ts:77-494](). [packages/application-extension/src/index.ts:1-894](). [packages/notebook-extension/src/index.ts:1-151]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-dist/action.yml](.github/actions/build-dist/action.yml)
- [.github/workflows/auto_author_assign.yml](.github/workflows/auto_author_assign.yml)
- [.github/workflows/binder.yml](.github/workflows/binder.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/check-release.yml](.github/workflows/check-release.yml)
- [.github/workflows/enforce-label.yml](.github/workflows/enforce-label.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/playwright-update.yml](.github/workflows/playwright-update.yml)
- [.github/workflows/prep-release.yml](.github/workflows/prep-release.yml)
- [.github/workflows/publish-changelog.yml](.github/workflows/publish-changelog.yml)
- [.github/workflows/publish-release.yml](.github/workflows/publish-release.yml)
- [.github/workflows/ui-tests.yml](.github/workflows/ui-tests.yml)
- [.github/workflows/upgrade-jupyterlab-dependencies.yml](.github/workflows/upgrade-jupyterlab-dependencies.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [RELEASE.md](RELEASE.md)
- [buildutils/src/get-latest-lab-version.ts](buildutils/src/get-latest-lab-version.ts)
- [buildutils/src/upgrade-lab-dependencies.ts](buildutils/src/upgrade-lab-dependencies.ts)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/examples/Notebook/examples_index.rst](docs/source/examples/Notebook/examples_index.rst)
- [jupyter_config.json](jupyter_config.json)
- [notebook/__init__.py](notebook/__init__.py)
- [notebook/__main__.py](notebook/__main__.py)
- [notebook/app.py](notebook/app.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_app.py](tests/test_app.py)
- [ui-tests/playwright.config.ts](ui-tests/playwright.config.ts)
- [ui-tests/test/jupyter_server_config.py](ui-tests/test/jupyter_server_config.py)

</details>



This document describes the continuous integration, continuous delivery, and release management processes used in the Jupyter Notebook repository. It covers how code changes are tested, validated, and ultimately released to users through automated pipelines.

## Overview

The Jupyter Notebook project uses GitHub Actions as its primary CI/CD platform, with specialized workflows for testing, building, and releasing the software. The project employs `jupyter_releaser` to manage the release process and uses Hatch as its build system.

```mermaid
flowchart TD
    subgraph "CI Process"
        PR["Pull Request"] --> CI["CI Checks"]
        CI --> Tests["Unit & Integration Tests"]
        CI --> Lint["Linting & Type Checking"]
        CI --> UITests["UI Tests"]
        CI --> MinVersion["Minimum Version Tests"]
        CI --> PreRelease["Pre-release Tests"]
        Tests --> Coverage["Code Coverage"]
    end

    subgraph "CD Process"
        Merge["Merge to main"] --> Build["Build Artifacts"]
        Build --> CheckRelease["Check Release Readiness"]
        CheckRelease --> PrepRelease["Prepare Release"]
        PrepRelease --> PublishRelease["Publish Release"]
        PublishRelease --> PublishChangelog["Publish Changelog"]
    end
    
    PR --> |"Passes all checks"| Merge
```

Sources:
- [.github/workflows/build.yml]()
- [.github/workflows/check-release.yml]()
- [.github/workflows/prep-release.yml]()
- [.github/workflows/publish-release.yml]()
- [pyproject.toml:172-188]()

## Continuous Integration

The CI system automatically runs whenever code changes are pushed to the repository or a pull request is opened. It ensures that changes meet quality standards before being merged.

### Main Build and Test Workflow

The primary CI workflow is defined in `build.yml` and includes:

1. **Building the package**: Creates both Python (`wheel` and `sdist`) and npm distributions
2. **Running tests on multiple Python versions**: Tests from 3.9 to 3.13
3. **JavaScript tests**: Validates the frontend components
4. **Documentation tests**: Ensures documentation builds correctly
5. **Minimum version testing**: Verifies compatibility with minimum dependency versions
6. **Pre-release testing**: Tests with pre-release versions of dependencies
7. **Installation tests**: Checks package installation on multiple platforms (Linux, macOS, Windows)

```mermaid
flowchart LR
    subgraph "Build Workflow"
        direction TB
        Trigger["Code Push/PR"] --> Build["Build Package"]
        Build --> PythonTests["Python Tests (3.9-3.13)"]
        Build --> JSTests["JavaScript Tests"]
        Build --> Install["Test Installation"]
        PythonTests --> Coverage["Coverage Report"]
        
        Build --> MinVersion["Minimum Version Test"]
        Build --> PreRelease["Pre-release Test"] 
        Build --> DocTests["Documentation Test"]
        Build --> LinkCheck["Check Links"]
        Build --> LintTest["Lint Test"]
    end
```

Sources:
- [.github/workflows/build.yml:24-214]()
- [.github/actions/build-dist/action.yml]()

### UI Testing Pipeline

The UI testing workflow uses Playwright to run browser-based tests that validate the user interface works correctly:

1. Builds the package from source
2. Installs the built package
3. Runs tests on both Firefox and Chromium browsers
4. Captures and compares screenshots to reference images
5. Provides a mechanism to update snapshots when UI changes are intentional

```mermaid
flowchart TD
    subgraph "UI Test Workflow"
        Build["Build Package"] --> InstallPkg["Install Package"]
        InstallPkg --> RunTests["Run Browser Tests"]
        RunTests --> |"Tests Fail"| UpdateSnapshots["Update Snapshots"]
        RunTests --> |"Tests Pass"| Success["Tests Successful"]
    end
```

Sources:
- [.github/workflows/ui-tests.yml]()
- [.github/workflows/playwright-update.yml]()
- [ui-tests/playwright.config.ts]()

### Dependency Management

The repository includes automated workflows to check for and update dependencies, particularly for JupyterLab:

1. The `upgrade-jupyterlab-dependencies.yml` workflow can be triggered manually or on a schedule
2. It checks for new JupyterLab releases and updates the package.json and pyproject.toml files
3. It creates a pull request with the updated dependencies

Sources:
- [.github/workflows/upgrade-jupyterlab-dependencies.yml]()
- [buildutils/src/upgrade-lab-dependencies.ts]()
- [buildutils/src/get-latest-lab-version.ts]()

## Release Process

The Jupyter Notebook project uses a structured release process based on `jupyter_releaser`, which automates many aspects of creating and publishing releases.

### Release Workflow Components

The release process consists of three main workflows:

1. **Prepare Release (`prep-release.yml`)**:
   - Updates version numbers
   - Creates changelog entries
   - Creates a release branch
   - Builds distribution artifacts
   - Creates a draft GitHub release

2. **Publish Release (`publish-release.yml`)**:
   - Validates the release artifacts
   - Publishes the release to PyPI
   - Publishes npm packages if applicable
   - Finalizes the GitHub release

3. **Publish Changelog (`publish-changelog.yml`)**:
   - Updates the changelog in the main branch
   - Creates a PR to merge these changes back

```mermaid
sequenceDiagram
    participant D as "Developer"
    participant PR as "prep-release workflow"
    participant PB as "publish-release workflow"
    participant PC as "publish-changelog workflow"
    participant GH as "GitHub"
    participant PyPI as "PyPI"
    
    D->>PR: Trigger with version
    PR->>GH: Create release branch
    PR->>GH: Update version
    PR->>GH: Generate changelog
    PR->>GH: Build distribution
    PR->>GH: Create draft release
    PR-->>D: Provide release URL
    
    D->>PB: Trigger with release URL
    PB->>GH: Validate release
    PB->>PyPI: Publish to PyPI
    PB->>GH: Publish GitHub release
    PB-->>D: Provide published release URL
    
    Note over D,PC: After release is published
    PC->>GH: Update changelog on main branch
    PC->>GH: Create PR for changelog
```

Sources:
- [.github/workflows/prep-release.yml]()
- [.github/workflows/publish-release.yml]()
- [.github/workflows/publish-changelog.yml]()
- [pyproject.toml:172-188]()

### Jupyter Releaser Configuration

The `jupyter_releaser` tool is configured in the `pyproject.toml` file:

```toml
[tool.jupyter-releaser.options]
version-cmd = "jlpm run release:bump --force --skip-commit"

[tool.jupyter-releaser.hooks]
before-bump-version = [
    "python -m pip install -U \"jupyterlab>=4.4.0rc0,<4.5\"",
    "jlpm",
    "jlpm run build:utils",
    "python -m pip install hatch"
]
before-build-npm = [
    "jlpm clean",
    "jlpm build:prod"
]
before-build-python = [
    "jlpm clean"
]
```

The configuration specifies:
- The command to use for version bumping
- Hooks that run before version bumping (installing dependencies)
- Hooks that run before building npm packages
- Hooks that run before building Python packages

Sources:
- [pyproject.toml:172-188]()

### Manual Release Process

While the automated process is preferred, there's also documentation for performing a manual release:

1. Set up the environment with necessary tools
2. Update the version and create a git tag
3. Build the artifacts
4. Publish the artifacts to PyPI

Sources:
- [RELEASE.md]()

## Build System

The Jupyter Notebook project uses Hatch as its build system, with custom configurations for both Python and JavaScript components.

### Python Package Building

The build system is configured in `pyproject.toml`:

1. Uses `hatchling` as the build backend
2. Defines static files to include in the package
3. Configures Jupyter extension points
4. Sets up build hooks for JavaScript/TypeScript components

```mermaid
flowchart TD
    subgraph "Python Build Process"
        Hatchling["Hatchling Build Backend"] --> BuildHooks["Build Hooks"]
        BuildHooks --> JupyterBuilder["jupyter-builder Hook"]
        JupyterBuilder --> NPM["npm/yarn Build"]
        NPM --> StaticFiles["Generate Static Files"]
        StaticFiles --> Package["Package Files"]
        Package --> Wheel["Create Wheel"]
        Package --> SDist["Create Source Distribution"]
    end
```

Sources:
- [pyproject.toml:1-115]()
- [.github/actions/build-dist/action.yml]()

### JavaScript Component Building

The JavaScript components are built as part of the Python package build process:

1. The build hooks defined in `pyproject.toml` call out to npm/yarn
2. The frontend code is compiled using webpack
3. The compiled static files are included in the Python package

Sources:
- [pyproject.toml:152-170]()
- [.github/actions/build-dist/action.yml]()

## Testing Infrastructure

The CI system runs various types of tests to ensure code quality:

### Python Tests

- Uses pytest as the test framework
- Runs tests with coverage reporting
- Tests against multiple Python versions
- Includes minimum version compatibility tests

### JavaScript Tests

- Runs unit tests for JavaScript components
- Uses npm/yarn for running tests

### UI Tests

- Uses Playwright for browser-based testing
- Tests on multiple browsers (Firefox, Chromium)
- Includes screenshot-based visual regression testing

### Integration Tests

- Verifies that the built package works correctly
- Checks that extensions are properly registered
- Tests basic functionality with jupyter_server

Sources:
- [pyproject.toml:190-227]()
- [.github/workflows/build.yml:34-65]()
- [.github/workflows/ui-tests.yml]()
- [tests/conftest.py]()

## Code Quality Tools

Several tools are used to maintain code quality:

### Linting and Static Analysis

- Ruff for Python linting
- ESLint for JavaScript linting
- Prettier for code formatting
- MyPy for Python type checking

### Pre-commit Hooks

The project uses pre-commit hooks to ensure consistent code quality before changes are committed:

```mermaid
flowchart LR
    subgraph "Pre-commit Process"
        GitCommit["Git Commit"] --> PreCommitHooks["Pre-commit Hooks"]
        PreCommitHooks --> CheckAST["Check AST"]
        PreCommitHooks --> CheckJSON["Check JSON/YAML/TOML"]
        PreCommitHooks --> Ruff["Ruff (Python Linting)"]
        PreCommitHooks --> Prettier["Prettier (JS Formatting)"]
        PreCommitHooks --> MyPy["MyPy (Type Checking)"]
        PreCommitHooks --> CodeSpell["Spelling Check"]
    end
```

Sources:
- [.pre-commit-config.yaml]()
- [pyproject.toml:229-291]()

## Deployment Targets

The built packages are published to multiple package repositories:

1. **PyPI**: The Python package is published to PyPI
2. **npm**: JavaScript packages may be published to npm
3. **conda-forge**: While not directly published by the CI/CD process, the package is made available through conda-forge

Sources:
- [.github/workflows/publish-release.yml]()
- [pyproject.toml:42-49]()

## Conclusion

The Jupyter Notebook project has a comprehensive CI/CD and release process that ensures code quality and consistent releases. The automated workflows handle testing, building, and releasing the software, while also providing mechanisms for handling special cases like UI testing and dependency updates.

The use of `jupyter_releaser` streamlines the release process, making it more consistent and less error-prone. The combination of GitHub Actions, Hatch, and pre-commit hooks provides a robust infrastructure for maintaining and evolving the project.

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [app/package.json](app/package.json)
- [buildutils/package.json](buildutils/package.json)
- [packages/application-extension/package.json](packages/application-extension/package.json)
- [packages/application/package.json](packages/application/package.json)
- [packages/docmanager-extension/package.json](packages/docmanager-extension/package.json)
- [packages/help-extension/package.json](packages/help-extension/package.json)
- [packages/lab-extension/package.json](packages/lab-extension/package.json)
- [packages/notebook-extension/package.json](packages/notebook-extension/package.json)
- [packages/terminal-extension/package.json](packages/terminal-extension/package.json)
- [packages/tree-extension/package.json](packages/tree-extension/package.json)
- [packages/ui-components/package.json](packages/ui-components/package.json)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [yarn.lock](yarn.lock)

</details>



This document provides a comprehensive overview of the configuration files and settings that control Jupyter Notebook's behavior, build processes, and development workflow. It covers package management, build systems, development tools, and runtime configurations across both JavaScript/TypeScript and Python components of the project.

## Configuration System Overview

Jupyter Notebook uses a hybrid configuration approach spanning JavaScript/TypeScript and Python ecosystems. The project follows a monorepo structure with multiple packages that each have their own configuration files.

### Configuration File Organization

```mermaid
graph TD
    subgraph "Root Level"
        PYPROJECT["pyproject.toml"]
        SETUP["setup.py (shim)"]
        PRECOMMIT[".pre-commit-config.yaml"]
        ROOT_PKG["package.json"]
    end
    
    subgraph "App Level"
        APP_PKG["app/package.json"]
    end
    
    subgraph "Package Level"
        PKG_APPEXT["application-extension/package.json"]
        PKG_APP["application/package.json"]
        PKG_NOTEBOOK["notebook-extension/package.json"]
        PKG_TREE["tree-extension/package.json"]
        PKG_OTHER["(other packages)"]
    end
    
    PYPROJECT -->|"Python packaging"| SETUP
    PYPROJECT -->|"configures"| DEV_TOOLS["Development Tools"]
    APP_PKG -->|"defines"| APP_CONFIG["App Configuration"]
    ROOT_PKG -->|"orchestrates"| APP_PKG
    ROOT_PKG -->|"coordinates"| PKG_APPEXT
    ROOT_PKG -->|"coordinates"| PKG_APP
    ROOT_PKG -->|"coordinates"| PKG_NOTEBOOK
    ROOT_PKG -->|"coordinates"| PKG_TREE
    ROOT_PKG -->|"coordinates"| PKG_OTHER
    PRECOMMIT -->|"ensures"| CODE_QUALITY["Code Quality"]
```

Sources: [pyproject.toml](), [setup.py](), [.pre-commit-config.yaml](), [app/package.json]()

## JavaScript/TypeScript Package Configuration

### Main App Package

The `app/package.json` file is the primary configuration for the JavaScript/TypeScript portion of the application:

```mermaid
graph TD
    subgraph "app/package.json Components"
        NAME["name: @jupyter-notebook/app"]
        SCRIPTS["scripts"]
        RESOLUTIONS["resolutions"]
        DEPENDENCIES["dependencies"]
        DEV_DEP["devDependencies"] 
        JL_CONFIG["jupyterlab"]
    end
    
    SCRIPTS -->|"defines"| BUILD_COMMANDS["build, clean, watch"]
    RESOLUTIONS -->|"pins versions of"| TRANSITIVE_DEPS["transitive dependencies"]
    DEPENDENCIES -->|"declares"| RUNTIME_DEPS["runtime dependencies"]
    DEV_DEP -->|"declares"| BUILD_DEPS["build tools"]
    
    JL_CONFIG -->|"configures"| PLUGINS["plugins by route"]
    JL_CONFIG -->|"registers"| MIME["MIME extensions"]
    JL_CONFIG -->|"declares"| SINGLETON["singleton packages"]
```

Sources: [app/package.json:1-438]()

Key components in the app package.json:

| Component | Purpose |
|-----------|---------|
| scripts | Define build processes (`build`, `build:prod`, `clean`, `watch`) |
| resolutions | Pin exact versions of all dependencies to ensure consistency |
| dependencies | List direct runtime dependencies (extensions, JupyterLab packages) |
| devDependencies | Build tools (webpack, loaders, bundlers) |
| jupyterlab | Configure plugin system, MIME handlers, and package sharing |

The `jupyterlab` section is particularly important as it defines which plugins are loaded for different application routes:

```
jupyterlab: {
  plugins: {
    "/": { ... },         // Root/default plugins
    "/tree": { ... },     // File browser view plugins
    "/notebooks": { ... }, // Notebook editor plugins
    "/consoles": { ... }, // Console plugins
    "/edit": { ... }      // File editor plugins
  }
}
```

Sources: [app/package.json:213-437]()

### Individual Package Configuration

Each package in the `packages/` directory has its own `package.json` with a similar structure:

```mermaid
graph TD
    subgraph "Package package.json"
        PKG_NAME["name: @jupyter-notebook/*"]
        PKG_META["metadata (version, description)"]
        PKG_FILES["files"]
        PKG_SCRIPTS["scripts"]
        PKG_DEPS["dependencies"]
        PKG_JL["jupyterlab"]
    end
    
    PKG_FILES -->|"specifies"| DIST_FILES["files to publish"]
    PKG_SCRIPTS -->|"defines"| BUILD_CMDS["build commands"]
    PKG_DEPS -->|"declares"| PKG_RUNTIME["runtime dependencies"]
    PKG_JL -->|"configures"| EXTENSION["extension settings"]
```

Sources: [packages/application-extension/package.json](), [packages/application/package.json](), [packages/notebook-extension/package.json]()

Notable package.json elements:

1. **sideEffects**: Declares whether the package has side effects (important for tree-shaking)
2. **files**: Lists files to include in the published package
3. **scripts**: Package-specific build commands
4. **jupyterlab**: Extension metadata (e.g., `extension: true`, `schemaDir: "schema"`)

## Python Packaging Configuration

### pyproject.toml

The `pyproject.toml` file configures the Python package aspects:

```mermaid
graph TD
    subgraph "pyproject.toml Structure"
        BUILD_SYSTEM["build-system"]
        PROJECT["project"]
        TOOLS["tool.*"]
    end
    
    BUILD_SYSTEM -->|"specifies"| HATCHLING["hatchling backend"]
    PROJECT -->|"defines"| METADATA["package metadata"]
    PROJECT -->|"declares"| PY_DEPS["Python dependencies"]
    PROJECT -->|"defines"| ENTRYPOINTS["entry points"]
    
    TOOLS -->|"configures"| HATCH["tool.hatch"]
    TOOLS -->|"configures"| PYTEST["tool.pytest"]
    TOOLS -->|"configures"| MYPY["tool.mypy"]
    TOOLS -->|"configures"| RUFF["tool.ruff"]
    TOOLS -->|"configures"| RELEASER["tool.jupyter-releaser"]
    
    HATCH -->|"configures"| VERSION["version handling"]
    HATCH -->|"configures"| BUILD_TARGETS["build targets"]
    HATCH -->|"configures"| ENVS["environments"]
    HATCH -->|"configures"| JUPYTER_BUILDER["jupyter-builder hook"]
```

Sources: [pyproject.toml:1-306]()

Key components of the Python configuration:

| Section | Purpose |
|---------|---------|
| build-system | Specifies hatchling as the build backend with JupyterLab dependency |
| project | Package metadata, dependencies, entry points, and URLs |
| project.optional-dependencies | Groups of optional dependencies (test, docs, dev) |
| tool.hatch.version | Version file location (`notebook/_version.py`) |
| tool.hatch.build | Configuration for wheel and sdist creation |
| tool.hatch.build.hooks.jupyter-builder | JavaScript build integration for Python packaging |
| tool.hatch.envs | Environment-specific configurations and scripts |
| tool.jupyter-releaser | Release process configuration |
| tool.pytest | Test configuration |
| tool.ruff | Linting and formatting configuration |

### JavaScript integration with Python packaging

The `tool.hatch.build.hooks.jupyter-builder` section in `pyproject.toml` defines how JavaScript components are built during Python packaging:

```
[tool.hatch.build.hooks.jupyter-builder]
dependencies = ["hatch-jupyter-builder>=0.5"]
build-function = "hatch_jupyter_builder.npm_builder"
ensured-targets = [
    "notebook/labextension/static/style.js",
]
install-pre-commit-hook = true

[tool.hatch.build.hooks.jupyter-builder.build-kwargs]
build_cmd = "build:prod"
source_dir = "packages"
build_dir = "notebook/static"
npm = ["jlpm"]
```

Sources: [pyproject.toml:152-170]()

## Development Environment Configuration

### Pre-commit Hooks

The `.pre-commit-config.yaml` file configures Git hooks for code quality checks:

```mermaid
graph LR
    subgraph "Pre-commit Configuration"
        REPOS["Git repos with hooks"]
        LOCAL["Local hooks"]
    end
    
    REPOS -->|"includes"| SYNTAX["Syntax checks"]
    REPOS -->|"includes"| LINTING["Linting (ruff)"]
    REPOS -->|"includes"| FORMATTING["Formatting"]
    REPOS -->|"includes"| TYPE_CHECKING["Type checking (mypy)"]
    
    LOCAL -->|"runs"| PRETTIER["prettier for JS/TS"]
    LOCAL -->|"runs"| INTEGRITY["npm integrity checks"]
```

Sources: [.pre-commit-config.yaml:1-87]()

The pre-commit configuration contains:

1. Standard syntax and formatting hooks
2. Python-specific checks (ruff linter, mypy type checker)
3. JavaScript/TypeScript formatting with prettier
4. Package integrity verification

### Environment Configuration

The project defines multiple environments for different development tasks in `pyproject.toml`:

```
[tool.hatch.envs.docs]
features = ["docs"]

[tool.hatch.envs.test]
features = ["test"]

[tool.hatch.envs.cov]
features = ["test"]
dependencies = ["coverage[toml]", "pytest-cov"]

[tool.hatch.envs.lint]
detached = true
dependencies = ["pre-commit"]

[tool.hatch.envs.typing]
dependencies = [ "pre-commit"]
detached = true
```

Sources: [pyproject.toml:114-151]()

## Build System

### JavaScript/TypeScript Build System

The build system for JavaScript/TypeScript relies on:

1. TypeScript compilation in each package
2. Webpack bundling at the app level

```mermaid
graph TD
    subgraph "JavaScript Build Process"
        TS_BUILD["TypeScript Compilation"]
        WEBPACK["Webpack Bundling"]
        CSS["CSS Processing"]
    end
    
    TS_BUILD -->|"generates"| JS_FILES["JavaScript files"]
    JS_FILES -->|"bundled by"| WEBPACK
    CSS -->|"processed by"| WEBPACK
    WEBPACK -->|"outputs to"| STATIC["notebook/static"]
```

Sources: [app/package.json:5-11](), [packages/application/package.json:33-42]()

Build scripts in app/package.json:
```
"scripts": {
  "build": "webpack",
  "build:prod": "webpack --config ./webpack.prod.config.js",
  "clean": "rimraf build && jlpm run clean:static",
  "clean:static": "rimraf -g \"../notebook/static/!(favicons)\"",
  "watch": "webpack --config webpack.config.watch.js"
}
```

### Python Build System

The Python build process is configured in the `tool.hatch.build` section of `pyproject.toml`:

```mermaid
graph TD
    subgraph "Python Build Process"
        JS_BUILD["JavaScript Build"]
        PY_BUILD["Python Packaging"]
        WHEEL["Wheel Creation"]
        SDIST["Source Distribution"]
    end
    
    JS_BUILD -->|"required for"| PY_BUILD
    PY_BUILD -->|"creates"| WHEEL
    PY_BUILD -->|"creates"| SDIST
    
    JS_BUILD -->|"outputs to"| STATIC["notebook/static"]
    STATIC -->|"included in"| WHEEL
    STATIC -->|"included in"| SDIST
```

Sources: [pyproject.toml:77-112](), [pyproject.toml:152-170]()

## Extension System Configuration

The plugin and extension system is configured in the `jupyterlab` section of `app/package.json`:

```mermaid
graph TD
    subgraph "Extension Configuration"
        JL_SECTION["jupyterlab section"]
        PATHS["URL path-based plugin groups"]
    end
    
    JL_SECTION -->|"configures"| MIMES["mimeExtensions"]
    JL_SECTION -->|"configures"| SINGLETONS["singletonPackages"]
    
    PATHS -->|"configures"| ROOT["/ (root plugins)"]
    PATHS -->|"configures"| TREE["/tree (file browser)"]
    PATHS -->|"configures"| NOTEBOOKS["/notebooks"]
    PATHS -->|"configures"| CONSOLES["/consoles"]
    PATHS -->|"configures"| EDIT["/edit"]
```

Sources: [app/package.json:213-437]()

The `plugins` section organizes extensions by URL path:

| Path | Purpose |
|------|---------|
| / | Base application plugins (common UI, commands) |
| /tree | File browser and related functionality |
| /notebooks | Notebook editing features |
| /consoles | Console functionality |
| /edit | Text editor features |

## Conclusion

Jupyter Notebook's configuration system is sophisticated and spans both JavaScript/TypeScript and Python ecosystems. Understanding these configuration files is essential for developers who want to contribute to the project, customize its behavior, or extend its functionality.

The key configuration files to be familiar with are:
- `app/package.json` - Main JavaScript application configuration
- `pyproject.toml` - Python packaging and tool configuration
- Individual package `package.json` files - Package-specific settings
- `.pre-commit-config.yaml` - Development workflow quality checks

This hybrid configuration approach enables the seamless integration of JavaScript frontend components with Python backend services, creating a cohesive application despite spanning multiple technology stacks.