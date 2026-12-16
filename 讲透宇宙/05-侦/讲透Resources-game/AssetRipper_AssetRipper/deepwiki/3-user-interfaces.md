<!-- source: DeepWiki mcp.deepwiki.com · repo AssetRipper/AssetRipper · page 3 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.GUI.Free/Program.cs](Source/AssetRipper.GUI.Free/Program.cs)
- [Source/AssetRipper.GUI.Web/AppJsonSerializerContext.cs](Source/AssetRipper.GUI.Web/AppJsonSerializerContext.cs)
- [Source/AssetRipper.GUI.Web/AssetRipper.GUI.Web.csproj](Source/AssetRipper.GUI.Web/AssetRipper.GUI.Web.csproj)
- [Source/AssetRipper.GUI.Web/Dialogs.cs](Source/AssetRipper.GUI.Web/Dialogs.cs)
- [Source/AssetRipper.GUI.Web/Pages/Commands.cs](Source/AssetRipper.GUI.Web/Pages/Commands.cs)
- [Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs](Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs)
- [Source/AssetRipper.GUI.Web/StaticContent/js/commands_page.js](Source/AssetRipper.GUI.Web/StaticContent/js/commands_page.js)
- [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs](Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs)
- [Source/AssetRipper.GUI.Web/WelcomeMessage.cs](Source/AssetRipper.GUI.Web/WelcomeMessage.cs)

</details>





AssetRipper offers multiple user interface options for interacting with the application, allowing users to extract and process Unity game assets across different platforms and workflows.

## Interface Types

AssetRipper provides three primary ways to interact with its core systems:

1.  **Web Interface** - A browser-based UI running on a local ASP.NET Core web server [Source/AssetRipper.GUI.Web/AssetRipper.GUI.Web.csproj:17](). It serves as the primary engine for visual interaction and asset browsing.
2.  **Desktop GUI** - A native application window (`AssetRipper.GUI.Free`) that hosts the web interface [Source/AssetRipper.GUI.Free/Program.cs:1-3]().
3.  **Command Line Tools** - Specialized console applications and development utilities for testing, automation, and specific extraction tasks.

### Interaction Architecture

The following diagram illustrates how different interface entry points interact with the `WebApplicationLauncher` and the core `GameFileLoader`.

```mermaid
flowchart TD
    User(["User"])
    User -->|"Interacts with"| GUI["Desktop GUI Window"]
    User -->|"Interacts with"| WebBrowser["Web Browser"]
    User -->|"Interacts with"| CLI["Command Line Tools"]
    
    WebBrowser -->|"Connects to"| WebServer["WebApplicationLauncher (AssetRipper.GUI.Web)"]
    GUI -->|"Wraps"| WebServer
    
    WebServer -->|"Invokes"| GFL["GameFileLoader (Core)"]
    CLI -->|"Directly uses"| Core["AssetRipper Core Components"]
    
    subgraph "Core Components"
        GFL
        Core
    end
```

Sources:
- [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:30-69]()
- [Source/AssetRipper.GUI.Free/Program.cs:1-3]()

## Architecture Overview

The user interfaces follow a layered architecture where the `AssetRipper.GUI.Web` project provides the backend logic, routing, and HTML generation for both standalone browser usage and the desktop application.

### Code Entity Mapping

This diagram maps specific code entities within the GUI projects to their functional roles in the UI lifecycle.

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        Desktop["AssetRipper.GUI.Free.Program"]
        Web["Direct Browser Access"]
    end
    
    subgraph "Web Server Layer (AssetRipper.GUI.Web)"
        Launcher["WebApplicationLauncher"]
        API["AssetAPI"]
        BasePage["DefaultPage"]
        Cmds["Commands (ICommand)"]
    end
    
    subgraph "Core Processing Layer"
        GFL["GameFileLoader"]
        Exp["ProjectExporter"]
    end
    
    Desktop -->|"Calls Launch()"| Launcher
    Web -->|"HTTP Requests"| Launcher
    
    Launcher -->|"Maps Routes to"| API
    Launcher -->|"Renders"| BasePage
    Launcher -->|"Maps POST to"| Cmds
    
    Cmds -->|"Calls LoadAndProcess()"| GFL
    Cmds -->|"Calls ExportUnityProject()"| GFL
    
    GFL -->|"Orchestrates"| Exp
```

Sources:
- [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:71-122]()
- [Source/AssetRipper.GUI.Web/Pages/Commands.cs:34-161]()

## Web Interface

The web interface is built on ASP.NET Core and uses a custom page rendering system. It provides a standard layout through backend page classes [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:156-167](), which include menus for file operations, viewing assets, export settings, and localization.

Key features include:
*   **Asset API**: Endpoints for retrieving images, audio, models, and font data directly from the loaded game files [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:187-194]().
*   **Vue.js Integration**: Used in `VuePage` and `CommandsPage` for dynamic UI elements like path validation and directory checks [Source/AssetRipper.GUI.Web/Pages/CommandsPage.cs:5-6](), [Source/AssetRipper.GUI.Web/StaticContent/js/commands_page.js:1-109]().
*   **Configuration Management**: The `ConfigurationFilesPage` allows users to manage configurations via POST requests [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:168-177]().

For details, see [Web Interface](#3.1).

## Desktop GUI

The desktop GUI (`AssetRipper.GUI.Free`) bridges the local web server with the host operating system, particularly for native file dialogs. When `NativeDialog.Supported` is true, the application can invoke system-native "Open File" or "Select Folder" windows [Source/AssetRipper.GUI.Web/Dialogs.cs:7-16]().

Sources:
- [Source/AssetRipper.GUI.Free/Program.cs:1-3]()
- [Source/AssetRipper.GUI.Web/Dialogs.cs:9-11]()

For details, see [Desktop GUI](#3.2).

## Command System

User actions in the web-based UIs are encapsulated in the `ICommand` interface within `Commands.cs` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:34-161](). These commands handle the transition from HTTP requests to core library calls.

| Command | Role | Core Interaction |
| :--- | :--- | :--- |
| `LoadFolder` | Loads a directory of Unity files | `GameFileLoader.LoadAndProcess` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:84]() |
| `ExportUnityProject` | Generates a reconstructed project | `GameFileLoader.ExportUnityProject` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:110]() |
| `ExportPrimaryContent` | Exports assets without project metadata | `GameFileLoader.ExportPrimaryContent` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:136]() |
| `Reset` | Clears all loaded data | `GameFileLoader.Reset` [Source/AssetRipper.GUI.Web/Pages/Commands.cs:158]() |

Sources:
- [Source/AssetRipper.GUI.Web/Pages/Commands.cs:62-161]()

## Command Line Tools

In addition to the primary GUI, the codebase includes several command-line utility tools designed for development, testing, and specific extraction tasks. 

For details, see [Command Line Tools](#3.3).

## Localization

The user interface supports multiple languages. The `Localization` class loads the selected language code [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:89](), and pages render localized strings dynamically.

Sources:
- [Source/AssetRipper.GUI.Web/WebApplicationLauncher.cs:89]()

---

