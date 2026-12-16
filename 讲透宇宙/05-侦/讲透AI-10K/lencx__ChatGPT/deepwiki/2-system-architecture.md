<!-- source: DeepWiki mcp.deepwiki.com · repo lencx/ChatGPT · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



This document provides a high-level overview of the ChatGPT desktop application's architecture, detailing how the different components interact to create a cross-platform desktop experience for ChatGPT. It explains the layered architecture, communication patterns, and core components of the system.

For details about specific subsystems, please refer to:
- [Backend Architecture](#2.1) for the Rust/Tauri backend implementation
- [Frontend Architecture](#2.2) for the React frontend structure
- [Multi-Webview System](#2.3) for details on how multiple webviews work together

## High-Level Architecture

The ChatGPT desktop application uses the Tauri framework to create a native desktop application that wraps the ChatGPT web service. This approach combines web technologies (React) for the UI with Rust for native functionality.

### Architecture Layers Diagram

```mermaid
graph TB
    subgraph "User_Interface_Layer"
        WebUI["Web UI (React + Vite)"]
        TitlebarView["Titlebar.tsx"]
        AskView["Ask.tsx"]
        SettingsView["Settings.tsx"]
    end
    
    subgraph "Tauri_Framework_Layer"
        TauriCore["Tauri Core"]
        WebviewMgr["Webview Manager"]
        CmdSystem["Command System (cmd.rs)"]
        EventSystem["Event System"]
    end
    
    subgraph "Native_Integration_Layer"
        OSPlugin["tauri_plugin_os"]
        ShellPlugin["tauri_plugin_shell"]
        DialogPlugin["tauri_plugin_dialog"]
    end
    
    WebUI <--> TauriCore
    TitlebarView --> CmdSystem
    AskView --> CmdSystem
    SettingsView --> WebviewMgr
    
    TauriCore --> WebviewMgr
    TauriCore --> CmdSystem
    TauriCore --> EventSystem
    
    CmdSystem --> OSPlugin
    CmdSystem --> ShellPlugin
    CmdSystem --> DialogPlugin
```

Sources: [src-tauri/src/main.rs:8-27](), [package.json:12-21]()

The architecture consists of three primary layers:

1. **User Interface Layer**: Built with React and Vite, providing the visual components and user interactions
2. **Tauri Framework Layer**: Serves as a bridge between the web UI and native capabilities
3. **Native Integration Layer**: Provides access to OS-level functionality through Tauri plugins

## Core Components

The application is structured around several key components that work together to deliver the functionality.

### Backend Structure Diagram

```mermaid
graph LR
    Main["main.rs\nApplication entry point"]
    Core["core/ module"]
    Cmd["cmd.rs\nCommand handlers"]
    Setup["setup.rs\nApp initialization"]
    Window["window.rs\nWindow management"]
    Constants["constant.rs\nApp constants"]
    
    Main -->|"imports"| Core
    Core -->|"contains"| Cmd
    Core -->|"contains"| Setup
    Core -->|"contains"| Window
    Core -->|"contains"| Constants
    
    Main -->|"registers commands"| Cmd
    Main -->|"calls"| Setup
    Setup -->|"uses"| Window
    Cmd -->|"uses"| Window
    Window -->|"uses"| Constants
```

Sources: [src-tauri/src/main.rs:4-5](), [src-tauri/src/main.rs:12-24]()

The Rust backend has a clear separation of concerns:
- `main.rs`: Entry point that configures Tauri and registers command handlers
- `cmd.rs`: Implements all command handlers that can be invoked from the frontend
- `setup.rs`: Handles application initialization, including window setup
- `window.rs`: Manages window creation and configuration
- `constant.rs`: Defines application constants

### Command Communication Flow

The application uses a command-based communication pattern to bridge the frontend and backend:

```mermaid
sequenceDiagram
    participant UI as "React UI (*.tsx)"
    participant API as "@tauri-apps/api"
    participant Tauri as "Tauri Runtime"
    participant Cmd as "cmd.rs Command Handlers"
    participant Backend as "Rust Backend Logic"
    
    UI->>API: invoke("view_reload")
    API->>Tauri: Process command
    Tauri->>Cmd: Call cmd::view_reload()
    Cmd->>Backend: Perform operation
    Backend-->>UI: Return result
    
    UI->>API: invoke("ask_send", payload)
    API->>Tauri: Process command with payload
    Tauri->>Cmd: Call cmd::ask_send(payload)
    Cmd->>Backend: Send question to ChatGPT
    Backend-->>UI: Return response
```

Sources: [src-tauri/src/main.rs:12-24](), [src-tauri/src/core/cmd.rs]()

## Multi-Webview System

One of the distinctive features of the application is its use of multiple webviews within a single window.

### Multi-Webview Architecture Diagram

```mermaid
graph TB
    MainWindow["Main Application Window"]
    
    subgraph "Webviews"
        MainWebview["Main Webview\n(ChatGPT content)"]
        TitlebarWebview["Titlebar Webview\n(Titlebar.tsx)"]
        AskWebview["Ask Webview\n(Ask.tsx)"]
    end
    
    SetupInit["setup::init()\nin setup.rs"] -->|"creates"| MainWindow
    MainWindow -->|"contains"| MainWebview
    MainWindow -->|"contains"| TitlebarWebview
    MainWindow -->|"contains"| AskWebview
    
    Constants["constant.rs"] -->|"TITLEBAR_HEIGHT"| TitlebarWebview
    Constants -->|"ASK_HEIGHT"| AskWebview
    
    TitlebarWebview -->|"controls"| MainWebview
    AskWebview -->|"sends questions to"| MainWebview
```

Sources: [src-tauri/src/core/setup.rs](), [src-tauri/src/core/window.rs](), [src-tauri/src/core/constant.rs]()

This multi-webview approach provides several benefits:
- Each webview is specialized for its specific function
- Components are isolated from each other, improving stability
- Enables different parts of the UI to operate independently

## Command System

The application exposes a set of commands that the frontend can invoke to perform various operations:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `view_reload` | Reload the current webview | `cmd::view_reload` |
| `view_url` | Get the current URL | `cmd::view_url` |
| `view_go_forward` | Navigate forward | `cmd::view_go_forward` |
| `view_go_back` | Navigate backward | `cmd::view_go_back` |
| `set_view_ask` | Toggle Ask view | `cmd::set_view_ask` |
| `get_app_conf` | Get app configuration | `cmd::get_app_conf` |
| `window_pin` | Pin window on top | `cmd::window_pin` |
| `ask_sync` | Synchronize Ask state | `cmd::ask_sync` |
| `ask_send` | Send a question | `cmd::ask_send` |
| `set_theme` | Change app theme | `cmd::set_theme` |
| `open_settings` | Open settings window | `window::open_settings` |

Sources: [src-tauri/src/main.rs:12-24](), [src-tauri/src/core/cmd.rs]()

These commands form the API surface that the frontend uses to interact with the backend and native capabilities.

## Build and Configuration System

The application build process integrates the React frontend with the Rust backend using Tauri's tooling.

### Build Process Diagram

```mermaid
graph LR
    subgraph "Configuration_Files"
        TauriConf["tauri.conf.json\nTauri configuration"]
        CargoToml["Cargo.toml\nRust dependencies"]
        PackageJSON["package.json\nNPM dependencies"]
    end
    
    subgraph "Build_Process"
        TauriCLI["Tauri CLI"]
        ViteBuild["Vite build (frontend)"]
        RustBuild["Rust build (backend)"]
    end
    
    subgraph "Output"
        DesktopApp["Native Desktop App\n(Windows/macOS/Linux)"]
    end
    
    PackageJSON -->|"defines"| ViteBuild
    CargoToml -->|"defines"| RustBuild
    TauriConf -->|"configures"| TauriCLI
    
    ViteBuild -->|"produces"| WebAssets["Web Assets"]
    RustBuild -->|"produces"| NativeBinary["Native Binary"]
    
    WebAssets -->|"embedded in"| DesktopApp
    NativeBinary -->|"becomes"| DesktopApp
    TauriCLI -->|"orchestrates"| ViteBuild
    TauriCLI -->|"orchestrates"| RustBuild
```

Sources: [src-tauri/tauri.conf.json:1-29](), [package.json:6-10]()

The build system is configured through several key files:
- `tauri.conf.json`: Configures the Tauri application, including build settings
- `package.json`: Defines the frontend dependencies and build scripts
- `Cargo.toml`: Specifies the Rust dependencies for the backend

## Plugin System

The application leverages Tauri plugins to access native functionality:

### Plugin Integration Diagram

```mermaid
graph LR
    MainApp["main.rs\nApplication"]
    
    subgraph "Tauri_Plugins"
        OSPlugin["tauri_plugin_os\nOS information"]
        ShellPlugin["tauri_plugin_shell\nShell commands"]
        DialogPlugin["tauri_plugin_dialog\nNative dialogs"]
    end
    
    MainApp -->|"registers"| OSPlugin
    MainApp -->|"registers"| ShellPlugin
    MainApp -->|"registers"| DialogPlugin
    
    subgraph "Frontend_API"
        JSAPI["@tauri-apps/api\nJavaScript API"]
    end
    
    JSAPI -->|"calls"| OSPlugin
    JSAPI -->|"calls"| ShellPlugin
    JSAPI -->|"calls"| DialogPlugin
```

Sources: [src-tauri/src/main.rs:8-11](), [package.json:12-16]()

The application uses three main plugins:
- `tauri_plugin_os`: Provides access to OS information
- `tauri_plugin_shell`: Enables executing shell commands
- `tauri_plugin_dialog`: Allows using native dialogs

## Summary

The ChatGPT desktop application employs a modern architecture with several key characteristics:

1. **Layered design**: Separates UI, framework, and native integration concerns
2. **Command-based communication**: Provides a clear API for frontend-backend interaction
3. **Multi-webview approach**: Uses specialized webviews for different UI components
4. **Plugin-based native integration**: Leverages Tauri plugins for OS-level functionality
5. **Cross-platform compatibility**: Works on Windows, macOS, and Linux

This architecture enables a desktop application that feels native while maintaining cross-platform compatibility and providing a streamlined interface to the ChatGPT service.

---

