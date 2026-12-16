<!-- source: DeepWiki mcp.deepwiki.com · repo jupyter/notebook · page 1 Overview · fetched 2026-11-19 -->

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

