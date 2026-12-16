# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/extensions.json](.vscode/extensions.json)
- [README.md](README.md)

</details>



## Introduction

The ChatGPT Desktop Application is a cross-platform desktop wrapper for OpenAI's ChatGPT service. Built using the Tauri framework, it provides native desktop integration for ChatGPT on Windows, macOS, and Linux. This document provides a high-level overview of the application's purpose, architecture, and features, as well as its relationship to its successor, Noi.

For detailed information about the system architecture, refer to [System Architecture](#2). For information about the transition to Noi, see [Transition to Noi](#8).

Sources: [README.md:1-24]()

## Application Structure

The ChatGPT Desktop Application follows a hybrid architecture pattern combining web technologies with native capabilities. At its core, it uses the Tauri framework to create a desktop application that wraps web content within native OS windows.

```mermaid
graph TB
    subgraph "Application Architecture"
        subgraph "Frontend (React + Vite)"
            UI["User Interface"]
            Titlebar["Titlebar Component"]
            AskPanel["Ask Component"]
            Settings["Settings Component"]
        end
        
        subgraph "Tauri Bridge Layer"
            Commands["Command System"]
            Events["Event System"]
            Webviews["Multi-Webview System"]
        end
        
        subgraph "Backend (Rust)"
            CoreFunctions["Core Functions"]
            WindowManagement["Window Management"]
            ConfigSystem["Configuration System"]
        end
        
        subgraph "System Integration"
            NativeDialogs["Native Dialogs"]
            Shell["Shell Access"]
            OSIntegration["OS Integration"]
        end
    end
    
    UI --> Commands
    Titlebar --> Commands
    AskPanel --> Commands
    Settings --> Commands
    
    Commands --> CoreFunctions
    Events --> CoreFunctions
    Webviews --> WindowManagement
    
    CoreFunctions --> NativeDialogs
    CoreFunctions --> Shell
    WindowManagement --> OSIntegration
    ConfigSystem --> OSIntegration
```

The application is structured into distinct layers:
1. **Frontend**: React-based user interface components
2. **Tauri Bridge**: Connects web UI with native capabilities through commands and events
3. **Backend**: Rust-based core functions handling application logic
4. **System Integration**: Interfaces with the host operating system

Sources: [.vscode/extensions.json:1-4](), [README.md:3-4]()

## Multi-Webview Approach

A key distinguishing feature of the ChatGPT Desktop Application is its multi-webview architecture. Instead of using a single webview for the entire application, it divides the user interface into specialized webviews:

```mermaid
graph TB
    subgraph "Main Application Window"
        subgraph "Titlebar Webview"
            TitleControls["Window Controls"]
            URLDisplay["URL Display"]
            Navigation["Navigation Controls"]
        end
        
        subgraph "Main Content Webview"
            ChatGPTInterface["ChatGPT Interface"]
            WebContent["Web Content"]
        end
        
        subgraph "Ask Webview"
            PromptInput["Prompt Input"]
            AskControls["Ask Controls"]
        end
    end
    
    TitleControls --> |"window:control"| MainWindow["Window Management System"]
    URLDisplay --> |"displays"| CurrentURL["Current URL"]
    Navigation --> |"navigation:control"| WebContent
    
    PromptInput --> |"ask:send"| ChatGPTInterface
    AskControls --> |"ask:control"| ChatGPTInterface
    
    MainWindow --> |"manages"| TitlebarWebview["Titlebar Webview"]
    MainWindow --> |"manages"| ContentWebview["Main Content Webview"]
    MainWindow --> |"manages"| AskWebview["Ask Webview"]
```

This multi-webview approach offers several advantages:
- Specialized UI components for different functions
- Improved performance and resource management
- Enhanced user experience with native-like controls

For more details on the multi-webview system, see [Multi-Webview System](#2.3).

Sources: [README.md:24]() (showing the application interface in the GIF)

## Command System for Communication

The application uses a command-based communication system to enable interaction between the frontend (JavaScript/React) and backend (Rust). This provides a structured way to perform operations like managing windows, handling user input, and accessing native features.

```mermaid
sequenceDiagram
    participant UI as React UI
    participant CMD as Command System
    participant Backend as Rust Backend
    participant System as OS/Native Features
    
    UI->>CMD: invoke("command_name", params)
    CMD->>Backend: Execute core::cmd::command_name()
    Backend->>System: Perform native operation
    System-->>Backend: Operation result
    Backend-->>CMD: Return result
    CMD-->>UI: Handle response in UI
```

The command system serves as the primary communication bridge between the different layers of the application, enabling cohesive operation across web and native boundaries. For more details, see [Command System](#3).

Sources: [.vscode/extensions.json:2]() (indicating Tauri and Rust technology stack)

## Key Features

The ChatGPT Desktop Application provides a range of features to enhance the ChatGPT experience:

| Feature | Description |
|---------|-------------|
| Cross-platform support | Available for Windows, macOS, and Linux |
| Native desktop integration | System notifications, tray icon, etc. |
| Custom user interface | Specialized UI for improved interaction with ChatGPT |
| Separate "Ask" panel | Quick access for sending prompts to ChatGPT |
| Custom titlebar | Enhanced window controls and navigation |
| Theming support | Customizable application appearance |

For more detailed information about specific features, see [Features](#6).

Sources: [README.md:3-4](), [README.md:24]()

## Relation to Noi

The ChatGPT Desktop Application is now considered a predecessor to Noi, which is described as "a successor to the ChatGPT desktop application concept." While this application is specifically focused on providing a desktop interface for ChatGPT, Noi is positioned as a more powerful AI wrapper application with expanded capabilities.

```mermaid
graph LR
    subgraph "Application Evolution"
        ChatGPTDesktop["ChatGPT Desktop Application"]
        Noi["Noi"]
        OfficialApp["Official OpenAI Apps"]
    end
    
    ChatGPTDesktop --> |"evolved into"| Noi
    ChatGPTDesktop --> |"co-exists with"| OfficialApp
    
    subgraph "Version Timeline"
        V110["Version 1.1.0 (Previous)"]
        V20["Version 2.0 (Development)"]
    end
    
    V110 --> V20
```

As noted in the README, OpenAI has released an official macOS version of ChatGPT, with a Windows version planned. The project maintainers are currently focusing on developing version 2.0 with differentiating features to provide value beyond the official applications.

For more details about the transition and future directions, see [Transition to Noi](#8).

Sources: [README.md:15-22]()

## Current Status

The project is undergoing evolution:

1. **Previous stable version**: v1.1.0 is available for users who want the prior implementation
2. **Development focus**: Version 2.0 is currently in development with a focus on differentiating features
3. **Successor application**: Noi is being developed as a more powerful AI wrapper application

The project team is actively seeking differentiating features for v2.0 to provide value beyond the official OpenAI desktop applications.

Sources: [README.md:15-22]()

---

# Page: System Architecture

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

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/core/cmd.rs](src-tauri/src/core/cmd.rs)
- [src-tauri/src/core/constant.rs](src-tauri/src/core/constant.rs)
- [src-tauri/src/core/mod.rs](src-tauri/src/core/mod.rs)
- [src-tauri/src/core/setup.rs](src-tauri/src/core/setup.rs)
- [src-tauri/src/core/window.rs](src-tauri/src/core/window.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src/hooks/useTheme.tsx](src/hooks/useTheme.tsx)
- [src/view/Titlebar.tsx](src/view/Titlebar.tsx)

</details>



This document describes the architecture of the ChatGPT desktop application's backend system, which is built using Rust and the Tauri framework. The backend is responsible for managing windows, handling commands from the frontend, and providing access to native system functionality. For information about the frontend architecture, see [Frontend Architecture](#2.2).

## Overview

The ChatGPT desktop application uses Tauri as its foundation, which allows it to wrap web content in a native desktop application. The backend is written in Rust and serves as the bridge between the web-based UI and native system capabilities.

```mermaid
graph TD
    subgraph "Backend Architecture"
        Main["main.rs (Entry Point)"]
        CoreMod["core module"]
        
        subgraph "Core Components"
            CmdMod["cmd.rs (Command Handlers)"]
            SetupMod["setup.rs (Application Setup)"]
            WindowMod["window.rs (Window Management)"]
            ConstantMod["constant.rs (Constants)"]
            ConfMod["conf.rs (Configuration)"]
            TemplateMod["template.rs (Templates)"]
        end
        
        Main -->|imports| CoreMod
        CoreMod -->|contains| CmdMod
        CoreMod -->|contains| SetupMod
        CoreMod -->|contains| WindowMod
        CoreMod -->|contains| ConstantMod
        CoreMod -->|contains| ConfMod
        CoreMod -->|contains| TemplateMod
        
        TauriPlugins["Tauri Plugins (OS, Shell, Dialog)"]
        Main -->|uses| TauriPlugins
    end
```

Sources:
- [src-tauri/src/main.rs:1-28]()
- [src-tauri/src/core/mod.rs:1-7]()

## Entry Point and Initialization

The application starts in `main.rs`, which:
1. Initializes Tauri
2. Registers plugins for OS functionality, shell commands, and dialog operations
3. Sets up command handlers for frontend-backend communication
4. Calls the initialization function in `setup.rs`

```mermaid
sequenceDiagram
    participant Main as "main.rs"
    participant Builder as "Tauri::Builder"
    participant Setup as "setup::init"
    participant AppConf as "AppConf"
    participant Window as "Window Creation"
    participant Webviews as "Webviews Setup"
    
    Main->>Builder: Builder::default()
    Main->>Builder: plugin(tauri_plugin_os::init())
    Main->>Builder: plugin(tauri_plugin_shell::init())
    Main->>Builder: plugin(tauri_plugin_dialog::init())
    Main->>Builder: invoke_handler(generate_handler![...])
    Main->>Builder: setup(setup::init)
    Main->>Builder: run(generate_context!())
    
    Builder->>Setup: Call setup::init
    Setup->>AppConf: AppConf::load()
    Setup->>Window: Create core window
    Setup->>Webviews: Create main webview
    Setup->>Webviews: Create titlebar webview
    Setup->>Webviews: Create ask webview
    Setup->>Window: Set up window event handlers
```

Sources:
- [src-tauri/src/main.rs:7-28]()
- [src-tauri/src/core/setup.rs:20-258]()

## Command System Architecture

The command system is a critical part of the backend architecture as it enables bidirectional communication between the frontend (React) and the backend (Rust). Commands are defined using the `#[command]` attribute in Rust and are invoked from the frontend using Tauri's `invoke` function.

```mermaid
graph TD
    subgraph "Frontend (React)"
        InvokeCall["invoke('command_name', params)"]
    end
    
    subgraph "Backend (Rust)"
        CommandHandler["#[command] fn command_name()"]
        AppWindowManager["App Window Manager"]
        WebviewManager["Webview Manager"]
        ConfigManager["Configuration Manager"]
    end
    
    InvokeCall -->|sends request| CommandHandler
    CommandHandler -->|accesses| AppWindowManager
    CommandHandler -->|manipulates| WebviewManager
    CommandHandler -->|reads/writes| ConfigManager
    CommandHandler -->|returns result| InvokeCall
```

The command system handles several types of operations:

| Command Category | Examples | Purpose |
|------------------|----------|---------|
| View Navigation | `view_reload`, `view_url`, `view_go_forward`, `view_go_back` | Control the navigation of the main webview |
| Window Management | `window_pin`, `open_settings` | Control window behavior and create new windows |
| Ask Interface | `set_view_ask`, `ask_sync`, `ask_send` | Manage the ask interface and send messages |
| Configuration | `get_app_conf`, `set_theme` | Access and modify application configuration |

Sources:
- [src-tauri/src/core/cmd.rs:1-193]()
- [src-tauri/src/main.rs:12-24]()

## Window and Webview Architecture

The application uses a multi-webview approach within a single window, with separate webviews for different UI components:

```mermaid
graph TD
    subgraph "Core Window"
        MainWebview["Main Webview (ChatGPT content)"]
        TitlebarWebview["Titlebar Webview (navigation controls)"]
        AskWebview["Ask Webview (input interface)"]
    end
    
    SetupInit["setup::init()"] -->|creates| CoreWindow["Core Window"]
    CoreWindow -->|contains| MainWebview
    CoreWindow -->|contains| TitlebarWebview
    CoreWindow -->|contains| AskWebview
    
    MainWebview -->|loads| ChatGPTURL["https://chatgpt.com"]
    TitlebarWebview -->|loads| IndexHTML1["index.html (React app)"]
    AskWebview -->|loads| IndexHTML2["index.html (React app)"]
    
    ResizeEventHandler["Window Resize Event Handler"] -->|adjusts| MainWebview
    ResizeEventHandler -->|adjusts| TitlebarWebview
    ResizeEventHandler -->|adjusts| AskWebview
```

The layout of these webviews differs between macOS and other platforms:

**macOS Layout:**
- Titlebar webview at the top
- Main webview in the middle
- Ask webview at the bottom (when enabled)

**Other Platforms Layout:**
- Main webview at the top
- Ask webview in the middle (when enabled)
- Titlebar webview at the bottom

This architecture allows for a native-like UI experience while maintaining the benefits of web technologies.

Sources:
- [src-tauri/src/core/setup.rs:56-167]()
- [src-tauri/src/core/constant.rs:1-2]()

## Webview Communication

The webviews communicate with each other through the Tauri event system and command invocations:

```mermaid
sequenceDiagram
    participant MainView as "Main Webview"
    participant TitlebarView as "Titlebar Webview"
    participant AskView as "Ask Webview"
    participant BackendCmd as "Backend Commands"
    
    MainView->>TitlebarView: Emit 'navigation:change' event
    Note right of MainView: When URL changes
    
    TitlebarView->>BackendCmd: Invoke 'view_reload'
    BackendCmd->>MainView: Reload content
    
    TitlebarView->>BackendCmd: Invoke 'view_go_back'
    BackendCmd->>MainView: Navigate back
    
    TitlebarView->>BackendCmd: Invoke 'set_view_ask'
    BackendCmd->>AskView: Show/hide and resize
    
    AskView->>BackendCmd: Invoke 'ask_send'
    BackendCmd->>MainView: Execute ChatAsk.submit()
```

The main webview has an initialization script that monitors URL changes and forwards them to the titlebar webview:

```javascript
// Simplified version of INIT_SCRIPT in constant.rs
window.addEventListener('DOMContentLoaded', function() {
    function handleUrlChange() {
        const url = window.location.href;
        window.__TAURI__.webviewWindow.WebviewWindow.getByLabel('titlebar')
            .emit('navigation:change', { url });
    }
    // ... event listeners for URL changes
});
```

Sources:
- [src-tauri/src/core/constant.rs:6-45]()
- [src-tauri/src/core/cmd.rs:62-87]()
- [src/view/Titlebar.tsx:72-92]()

## Command Implementation Details

The backend commands are implemented as Rust functions decorated with the `#[command]` attribute. They typically perform operations on webviews, manipulate the application configuration, or adjust the window layout.

For example, the `view_reload` command:

```mermaid
graph TD
    InvokeViewReload["Frontend: invoke('view_reload')"] -->|calls| ViewReloadFunc["Backend: cmd::view_reload()"]
    ViewReloadFunc -->|gets| CoreWindow["app.get_window('core')"]
    CoreWindow -->|gets| MainWebview["get_webview('main')"]
    MainWebview -->|executes| ReloadJS["eval('window.location.reload()')"]
```

And the more complex `set_view_ask` command which manages the visibility and layout of the ask interface:

```mermaid
graph TD
    InvokeSetViewAsk["Frontend: invoke('set_view_ask', {enabled})"] -->|calls| SetViewAskFunc["Backend: cmd::set_view_ask()"]
    
    SetViewAskFunc -->|updates| AppConfig["AppConf: ask_mode setting"]
    SetViewAskFunc -->|gets| Windows["app.get_window('core')"]
    Windows -->|gets| MainView["get_webview('main')"]
    Windows -->|gets| TitlebarView["get_webview('titlebar')"]
    Windows -->|gets| AskView["get_webview('ask')"]
    
    SetViewAskFunc -->|calculates| NewSizes["Calculate new sizes based on ask_mode"]
    NewSizes -->|updates| MainViewSize["Main webview size & position"]
    NewSizes -->|updates| TitlebarViewSize["Titlebar webview size & position"]
    NewSizes -->|updates| AskViewSize["Ask webview size & position"]
```

Sources:
- [src-tauri/src/core/cmd.rs:8-45]()
- [src-tauri/src/core/cmd.rs:105-192]()

## Configuration Management

The application manages configuration through the `AppConf` structure, which is loaded at startup and can be modified by various commands:

```mermaid
graph TD
    AppConf["AppConf Structure"]
    
    GetAppConf["get_app_conf command"] -->|loads| AppConf
    SetTheme["set_theme command"] -->|updates| AppConf
    WindowPin["window_pin command"] -->|updates| AppConf
    SetViewAsk["set_view_ask command"] -->|updates| AppConf
    
    AppConf -->|persists to| DiskStorage["Config File on Disk"]
    AppConf -->|influences| ApplicationBehavior["Application Behavior"]
```

Configuration changes often trigger UI updates or application behavior changes, such as:
- Changing the theme reloads the application
- Toggling the ask mode resizes and repositions webviews
- Pinning/unpinning the window updates the window's always-on-top state

Sources:
- [src-tauri/src/core/cmd.rs:49-60]()
- [src-tauri/src/core/cmd.rs:89-98]()
- [src-tauri/src/core/cmd.rs:100-103]()

## Platform-Specific Considerations

The backend architecture includes conditional compilation to handle differences between macOS and other platforms:

```mermaid
graph TD
    Setup["setup.rs"]
    
    Setup -->|"#[cfg(target_os = 'macos')]"| MacOSSpecific["macOS-specific code"]
    Setup -->|"#[cfg(not(target_os = 'macos'))]"| OtherPlatforms["Other platforms code"]
    
    MacOSSpecific -->|includes| TitleBarStyle["TitleBarStyle::Overlay"]
    MacOSSpecific -->|includes| MacLayout["Main in middle, Titlebar on top"]
    
    OtherPlatforms -->|includes| DefaultLayout["Main on top, Titlebar on bottom"]
```

Key platform differences include:
- macOS uses an overlay title bar style and hidden title
- Different layout arrangement of webviews
- Different positioning calculations when resizing the window

Sources:
- [src-tauri/src/core/setup.rs:33-38]()
- [src-tauri/src/core/setup.rs:111-136]()
- [src-tauri/src/core/setup.rs:138-167]()
- [src-tauri/src/core/cmd.rs:140-191]()

## Download Handling

The backend handles file downloads through a specialized event handler registered with the main webview:

```mermaid
sequenceDiagram
    participant MainView as "Main Webview"
    participant DownloadHandler as "Download Event Handler"
    participant FileSystem as "File System"
    participant ShellPlugin as "Shell Plugin"
    
    MainView->>DownloadHandler: DownloadEvent::Requested
    DownloadHandler->>FileSystem: Determine download path
    FileSystem-->>DownloadHandler: Path to save file
    
    MainView->>DownloadHandler: DownloadEvent::Finished
    alt download successful
        DownloadHandler->>ShellPlugin: Open downloaded file
        ShellPlugin->>FileSystem: Open file using OS default app
    end
```

This ensures that downloaded files are saved to the user's download directory and automatically opened when the download completes.

Sources:
- [src-tauri/src/core/setup.rs:58-94]()

## Backend-Frontend Interaction Architecture

The overall architecture of how the backend and frontend interact can be summarized as follows:

```mermaid
graph TD
    subgraph "Frontend (React)"
        TitlebarComponent["Titlebar.tsx"]
        AskComponent["Ask.tsx"]
        SettingsComponent["Settings.tsx"]
        ThemeHook["useTheme.tsx"]
    end
    
    subgraph "Backend (Tauri/Rust)"
        MainFile["main.rs"]
        CommandSystem["cmd.rs"]
        WindowManagement["window.rs"]
        AppSetup["setup.rs"]
    end
    
    TitlebarComponent -->|"invoke('view_reload')"| CommandSystem
    TitlebarComponent -->|"invoke('view_go_back')"| CommandSystem
    TitlebarComponent -->|"invoke('set_theme')"| CommandSystem
    TitlebarComponent -->|"invoke('window_pin')"| CommandSystem
    AskComponent -->|"invoke('ask_send')"| CommandSystem
    AskComponent -->|"invoke('ask_sync')"| CommandSystem
    SettingsComponent -->|"invoke('get_app_conf')"| CommandSystem
    ThemeHook -->|Listens for theme changes| WindowManagement
    
    CommandSystem -->|Updates webview content| TitlebarComponent
    CommandSystem -->|Updates webview size| AskComponent
    WindowManagement -->|Opens new window| SettingsComponent
    AppSetup -->|Initializes| CommandSystem
```

Sources:
- [src-tauri/src/main.rs:12-24]()
- [src/view/Titlebar.tsx:72-92]()
- [src/hooks/useTheme.tsx:1-23]()

## Conclusion

The backend architecture of the ChatGPT desktop application is built on Tauri and Rust, providing a robust foundation for the application. It uses a multi-webview approach to create a seamless UI experience, with commands serving as the communication bridge between the frontend and backend. The architecture is designed to be cross-platform while accounting for platform-specific differences, particularly between macOS and other operating systems.

This architecture enables the application to provide native desktop features around the ChatGPT web application, including window management, theming, and the custom ask interface.

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/capabilities/desktop.json](src-tauri/capabilities/desktop.json)
- [src/App.tsx](src/App.tsx)
- [src/main.tsx](src/main.tsx)
- [src/view/Ask.tsx](src/view/Ask.tsx)
- [tsconfig.json](tsconfig.json)

</details>



This document provides a detailed explanation of the React-based frontend architecture of the ChatGPT desktop application. It covers the component structure, state management, and how the frontend interfaces with the Tauri backend. For information about the Rust/Tauri backend structure, see [Backend Architecture](#2.1). For details on how multiple webviews work together, see [Multi-Webview System](#2.3).

## Overview

The ChatGPT desktop application uses a React frontend built with TypeScript and bundled with Vite. The frontend is divided into multiple specialized webviews, each serving a specific purpose within the application. This approach allows for more granular control over different UI areas while maintaining a cohesive user experience.

```mermaid
graph TD
    subgraph "Frontend Architecture"
        ReactEntry["main.tsx (Entry Point)"]
        AppComponent["App.tsx (View Router)"]
        
        subgraph "View Components"
            TitlebarView["Titlebar.tsx"]
            AskView["Ask.tsx"]
            SettingsView["Settings.tsx"]
        end
        
        subgraph "Supporting Components"
            Hooks["React Hooks"]
            Utils["Utility Functions"]
            Icons["Icon Components"]
        end
    end
    
    ReactEntry -->|"Renders"| AppComponent
    AppComponent -->|"Routes based on webview.label"| TitlebarView
    AppComponent -->|"Routes based on webview.label"| AskView
    AppComponent -->|"Routes based on webview.label"| SettingsView
    
    TitlebarView -->|"Uses"| Hooks
    AskView -->|"Uses"| Hooks
    AskView -->|"Uses"| Icons
    SettingsView -->|"Uses"| Hooks
    
    TitlebarView -->|"Invokes Tauri commands"| TauriBackend
    AskView -->|"Invokes Tauri commands"| TauriBackend
    SettingsView -->|"Invokes Tauri commands"| TauriBackend
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [src/main.tsx](), [src/App.tsx](), [src/view/Ask.tsx](), [tsconfig.json]()

## Directory Structure

The frontend codebase follows a modular structure with dedicated directories for different component types, as defined in the TypeScript configuration:

| Directory       | Purpose                                        |
|-----------------|------------------------------------------------|
| `src/view/`     | Main view components (Titlebar, Ask, Settings) |
| `src/hooks/`    | React hooks for state and functionality        |
| `src/components/`| Reusable UI components                        |
| `src/utils/`    | Utility functions and helpers                  |
| `src/icons/`    | Icon components                                |
| `src/layout/`   | Layout components and templates                |

This organization promotes code reusability and separation of concerns, making the codebase more maintainable.

Sources: [tsconfig.json:23-32]()

## Component Architecture

The application uses a component-based architecture with a routing mechanism based on the current webview label. The main components and their flow are described below:

```mermaid
classDiagram
    class main.tsx {
        Entry point
        Renders App component
    }
    
    class App {
        webview: getCurrentWebview()
        Renders view based on webview.label
    }
    
    class Titlebar {
        Controls window interactions
        Displays URL and navigation controls
    }
    
    class Ask {
        inputRef
        message: useState("")
        handleInput()
        handleSend()
        Keyboard shortcuts
    }
    
    class Settings {
        Application settings
    }
    
    class useInfo {
        Provides system information
        isMac, etc.
    }
    
    main.tsx --> App
    App --> Titlebar : if webview.label === "titlebar"
    App --> Ask : if webview.label === "ask"
    App --> Settings : if webview.label === "settings"
    Ask --> useInfo : Uses hook
```

Sources: [src/main.tsx](), [src/App.tsx](), [src/view/Ask.tsx]()

### Entry Point and Routing

The application starts at `main.tsx`, which renders the `App` component. The `App` component acts as a simple router that renders different views based on the webview label.

```typescript
// Simplified representation of the routing mechanism
const viewMap = {
  titlebar: <Titlebar />,
  ask: <Ask />,
  settings: <Settings />,
};

export default function App() {
  const webview = getCurrentWebview();
  return viewMap[webview.label] || null;
}
```

This approach allows each webview to have its own dedicated React component tree, while still being part of the same application.

Sources: [src/main.tsx:1-12](), [src/App.tsx:1-16]()

## Key Components

### Ask Component

The Ask component serves as the input interface for communicating with ChatGPT. It consists of a textarea for message input and a send button.

Key features of the Ask component:

1. **State Management**: Uses React's `useState` to track the current message
2. **Debounced Message Syncing**: Syncs message to backend with debounce to reduce overhead
3. **Keyboard Shortcuts**: Supports platform-specific keyboard shortcuts (Cmd+Enter for Mac, Ctrl+Enter for Windows/Linux)
4. **Command Integration**: Communicates with the backend using Tauri's `invoke` function

```mermaid
sequenceDiagram
    participant User
    participant AskComponent as "Ask Component"
    participant TauriBackend as "Tauri Backend"
    participant MainWebview as "Main ChatGPT Webview"
    
    User->>AskComponent: Types message
    AskComponent->>TauriBackend: invoke('ask_sync', {message})
    Note over AskComponent,TauriBackend: Debounced (300ms)
    
    User->>AskComponent: Presses Send button
    AskComponent->>TauriBackend: invoke('ask_send', {message})
    TauriBackend->>MainWebview: Submit message to ChatGPT
    MainWebview->>User: Display response
    
    User->>AskComponent: Presses Cmd+Enter/Ctrl+Enter
    AskComponent->>TauriBackend: invoke('ask_send', {message})
    TauriBackend->>MainWebview: Submit message to ChatGPT
    MainWebview->>User: Display response
```

Sources: [src/view/Ask.tsx]()

## State Management

The application uses React's built-in state management solutions:

1. **Local Component State**: `useState` hook for component-specific state
2. **Custom Hooks**: Encapsulated functionality and state in reusable hooks like `useInfo`

Example from the Ask component:

```typescript
// Local state for message input
const [message, setMessage] = useState('');

// Using custom hook for platform information
const { isMac } = useInfo();
```

This approach keeps state management simple and localized to where it's needed, avoiding unnecessary complexity.

Sources: [src/view/Ask.tsx:10-11]()

## Frontend-Backend Communication

The frontend communicates with the Tauri backend through the `invoke` function, which calls Rust commands defined in the backend. This creates a bridge between the web-based UI and native functionality.

Common patterns of communication:

1. **Command Invocation**: Frontend components call specific backend commands
2. **Event Listening**: Components can listen for events emitted by the backend
3. **State Synchronization**: Regular syncing of state between frontend and backend

```mermaid
graph TD
    subgraph "Frontend Components"
        Titlebar["Titlebar Component"]
        Ask["Ask Component"]
        Settings["Settings Component"]
    end
    
    subgraph "Tauri Communication Layer"
        Invoke["invoke() function"]
        Listen["listen() function"]
    end
    
    subgraph "Backend Commands"
        AskSync["ask_sync command"]
        AskSend["ask_send command"]
        ViewCommands["view_* commands"]
        ThemeCommands["theme commands"]
    end
    
    Titlebar -->|"invoke()"| Invoke
    Ask -->|"invoke()"| Invoke
    Settings -->|"invoke()"| Invoke
    
    Invoke -->|"Calls"| AskSync
    Invoke -->|"Calls"| AskSend
    Invoke -->|"Calls"| ViewCommands
    Invoke -->|"Calls"| ThemeCommands
    
    Listen -->|"Notifies"| Titlebar
    Listen -->|"Notifies"| Ask
    Listen -->|"Notifies"| Settings
```

Sources: [src/view/Ask.tsx:14-24](), [src/view/Ask.tsx:37-49]()

Example from the Ask component showing communication with the backend:

```typescript
// Syncing message to backend
useEffect(() => {
  const syncMessage = debounce(async () => {
    try {
      await invoke('ask_sync', { message: JSON.stringify(message) });
    } catch (error) {
      console.error('Error syncing message:', error);
    }
  }, 300);

  syncMessage();
  return () => syncMessage.cancel();
}, [message]);

// Sending message to ChatGPT
const handleSend = async () => {
  if (!message) return;
  try {
    await invoke('ask_send', { message: JSON.stringify(message) });
  } catch (error) {
    console.error('Error sending message:', error);
  }
  setMessage('');
  // Reset input field and focus
};
```

Sources: [src/view/Ask.tsx:13-49]()

## Permissions and Capabilities

The frontend's interaction with the operating system and backend is governed by the capabilities defined in the Tauri configuration. These capabilities determine what actions the frontend can perform, such as creating windows, accessing the file system, or executing shell commands.

Key capabilities include:

- Window management (`window:*`)
- Webview operations (`webview:*`) 
- Event handling (`event:*`)
- Shell command execution (`shell:*`)
- OS information access (`os:*`)

Sources: [src-tauri/capabilities/desktop.json:11-44]()

## Styling and Theming

The application uses a combination of Tailwind CSS utility classes for styling components. The Ask component demonstrates this approach:

```html
<div className="relative flex h-full dark:bg-app-gray-2/[0.98] bg-gray-100 dark:text-slate-200 items-center gap-1">
  <!-- Component content -->
</div>
```

The use of `dark:` prefixed classes indicates support for dark mode, which is part of the application's theming system. For more details on the theming implementation, see [Theming](#6.2).

Sources: [src/view/Ask.tsx:52-68]()

## Summary

The ChatGPT desktop application's frontend architecture is built on React and TypeScript, with a focus on:

1. **Component-Based Design**: Discrete components for specific functionalities
2. **Multi-Webview Approach**: Specialized webviews for different parts of the interface
3. **Tauri Integration**: Seamless communication with native features through the Tauri backend
4. **Simplified State Management**: Local state and custom hooks for state management
5. **Modern Styling**: Tailwind CSS for responsive and themeable UI

This architecture enables a desktop-like experience while leveraging web technologies for UI development, creating a responsive and intuitive interface for interacting with ChatGPT.

---

# Page: Multi-Webview System

# Multi-Webview System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/capabilities/desktop.json](src-tauri/capabilities/desktop.json)
- [src-tauri/src/core/cmd.rs](src-tauri/src/core/cmd.rs)
- [src-tauri/src/core/constant.rs](src-tauri/src/core/constant.rs)
- [src-tauri/src/core/mod.rs](src-tauri/src/core/mod.rs)
- [src-tauri/src/core/setup.rs](src-tauri/src/core/setup.rs)
- [src-tauri/src/core/window.rs](src-tauri/src/core/window.rs)
- [src/hooks/useTheme.tsx](src/hooks/useTheme.tsx)
- [src/view/Ask.tsx](src/view/Ask.tsx)
- [src/view/Titlebar.tsx](src/view/Titlebar.tsx)

</details>



## Purpose and Scope

This document describes the multi-webview architecture used in the ChatGPT desktop application. Unlike traditional desktop web wrappers that use a single webview, this application employs multiple specialized webviews within a single window to create a cohesive user interface while maintaining separation of concerns. This page explains how these webviews are created, positioned, and how they communicate with each other.

For details on the overall system architecture, see [System Architecture](#2). For information about the command system that enables communication between webviews, see [Command System](#3).

## Webview Components Overview

The application employs three distinct webviews within a single window:

```mermaid
graph TD
    subgraph "Core Window"
        MW["Main Webview (label: 'main')"]
        TW["Titlebar Webview (label: 'titlebar')"]
        AW["Ask Webview (label: 'ask')"]
    end
    
    MW -->|"displays"| CG["ChatGPT content"]
    TW -->|"displays"| TB["Navigation controls and settings"]
    AW -->|"displays"| AI["Message input interface"]
    
    MW -.->|"URL changes"| TW
    AW -.->|"sends messages to"| MW
```

Sources: [src-tauri/src/core/setup.rs:56-104](), [src-tauri/src/core/constant.rs:1-2]()

### Main Webview

The main webview is the primary content area that displays the ChatGPT interface. It loads the ChatGPT web application directly from "https://chatgpt.com".

**Key characteristics:**
- Label: `"main"`
- Contains the actual ChatGPT web interface
- Initialized with special scripts including message handling functionality
- Occupies the largest portion of the window

Sources: [src-tauri/src/core/setup.rs:56-94](), [src-tauri/src/core/constant.rs:6-45]()

### Titlebar Webview

The titlebar webview provides a custom navigation interface with controls for back/forward navigation, reload, settings, and theme switching.

**Key characteristics:**
- Label: `"titlebar"`
- Contains custom React UI for navigation and controls
- Fixed height defined by `TITLEBAR_HEIGHT` (28.0 pixels)
- Position varies by platform (top on macOS, bottom on other platforms)

Sources: [src-tauri/src/core/setup.rs:96-100](), [src/view/Titlebar.tsx:20-178](), [src-tauri/src/core/constant.rs:1]()

### Ask Webview

The ask webview provides a message input interface that allows users to send messages to ChatGPT.

**Key characteristics:**
- Label: `"ask"`
- Contains a textarea for message input
- Can be toggled on/off via the UI
- Fixed height defined by `ASK_HEIGHT` (120.0 pixels) when enabled
- Position varies by platform (bottom on all platforms, but positioned differently relative to titlebar)

Sources: [src-tauri/src/core/setup.rs:102-104](), [src/view/Ask.tsx:8-70](), [src-tauri/src/core/constant.rs:2]()

## Webview Creation and Initialization

The webviews are created during application initialization in the `setup.rs` file:

```mermaid
sequenceDiagram
    participant App as "App (main.rs)"
    participant Setup as "setup::init()"
    participant Window as "Core Window"
    participant MainView as "Main Webview"
    participant TitlebarView as "Titlebar Webview"
    participant AskView as "Ask Webview"
    
    App->>Setup: Call init()
    Setup->>Setup: Load AppConf
    Setup->>Window: Create core window
    Setup->>MainView: Create WebviewBuilder with "main" label
    Setup->>MainView: Set URL to "https://chatgpt.com"
    Setup->>MainView: Add initialization scripts
    Setup->>TitlebarView: Create WebviewBuilder with "titlebar" label
    Setup->>TitlebarView: Set URL to "index.html"
    Setup->>AskView: Create WebviewBuilder with "ask" label
    Setup->>AskView: Set URL to "index.html"
    Setup->>Window: Add main_view as child
    Setup->>Window: Add titlebar_view as child
    Setup->>Window: Add ask_view as child
    Setup->>Window: Set up resize event handler
```

Sources: [src-tauri/src/core/setup.rs:20-258]()

## Platform-Specific Webview Layout

The application uses different layouts for macOS and other platforms (Windows, Linux). These differences accommodate platform-specific UI conventions.

### macOS Layout

```mermaid
graph TD
    subgraph "Window Layout (macOS)"
        direction TB
        TB["Titlebar Webview (top)"]
        MAIN["Main Webview (middle)"]
        ASK["Ask Webview (bottom)"]
    end
    
    TB -->|"height: TITLEBAR_HEIGHT"| MAIN
    MAIN -->|"main content area"| ASK
    ASK -->|"height: ASK_HEIGHT (if enabled)"| EDGE["Window Edge"]
```

### Windows/Linux Layout

```mermaid
graph TD
    subgraph "Window Layout (Windows/Linux)"
        direction TB
        MAIN["Main Webview (top)"]
        ASK["Ask Webview (middle)"]
        TB["Titlebar Webview (bottom)"]
    end
    
    MAIN -->|"main content area"| ASK
    ASK -->|"height: ASK_HEIGHT (if enabled)"| TB
    TB -->|"height: TITLEBAR_HEIGHT"| EDGE["Window Edge"]
```

Sources: [src-tauri/src/core/setup.rs:111-167](), [src-tauri/src/core/setup.rs:198-251]()

## Webview Positioning Calculation

The exact positioning of webviews is calculated using a combination of:
- Window size (width and height)
- Scale factor (for high DPI displays)
- Constants (`TITLEBAR_HEIGHT`, `ASK_HEIGHT`)
- Ask mode status (enabled or disabled)

For example, on macOS:
- Titlebar: Positioned at (0, 0) with width of window and height of `TITLEBAR_HEIGHT`
- Main: Positioned at (0, `TITLEBAR_HEIGHT`) with width of window and height of (window height - titlebar height - ask height)
- Ask: Positioned at (0, window height - `ASK_HEIGHT`) with width of window and height of `ASK_HEIGHT`

Sources: [src-tauri/src/core/setup.rs:107-167](), [src-tauri/src/core/cmd.rs:105-191]()

## Webview Resizing

When the window is resized, each webview's position and size are recalculated:

```mermaid
flowchart TB
    WindowEvent["Window Resize Event"] -->|"triggers"| EventHandler["Resize Event Handler"]
    EventHandler -->|"get"| Size["New Window Size"]
    EventHandler -->|"calculate"| Positions["New Webview Positions"]
    EventHandler -->|"calculate"| Sizes["New Webview Sizes"]
    Positions -->|"set"| MainView["Main Webview"]
    Positions -->|"set"| TitlebarView["Titlebar Webview"] 
    Positions -->|"set"| AskView["Ask Webview"]
    Sizes -->|"set"| MainView
    Sizes -->|"set"| TitlebarView
    Sizes -->|"set"| AskView
```

Sources: [src-tauri/src/core/setup.rs:180-251]()

## Inter-Webview Communication

The webviews communicate with each other through several mechanisms:

### Event-Based Communication

The main webview emits events about URL changes that the titlebar webview listens for:

```mermaid
sequenceDiagram
    participant Main as "Main Webview"
    participant TitleBar as "Titlebar Webview"
    
    Main->>Main: URL changes
    Main->>TitleBar: Emit 'navigation:change' event
    TitleBar->>TitleBar: Update URL display
    TitleBar->>TitleBar: Update navigation controls
```

Sources: [src-tauri/src/core/constant.rs:6-45](), [src/view/Titlebar.tsx:52-64]()

### Command-Based Communication

React components in the titlebar and ask webviews invoke Tauri commands that manipulate the main webview:

```mermaid
sequenceDiagram
    participant Ask as "Ask Webview"
    participant Command as "Tauri Command System"
    participant Main as "Main Webview"
    
    Ask->>Command: invoke('ask_send')
    Command->>Main: eval("ChatAsk.submit()")
    Main->>Main: Submit message to ChatGPT
    
    Ask->>Command: invoke('ask_sync', { message })
    Command->>Main: eval("ChatAsk.sync(message)")
    Main->>Main: Sync message to input field
```

Sources: [src/view/Ask.tsx:25-49](), [src-tauri/src/core/cmd.rs:72-87](), [src-tauri/src/core/cmd.rs:62-70]()

## Ask Mode Toggle

The ask webview can be toggled on/off using the ask mode feature:

```mermaid
sequenceDiagram
    participant Titlebar as "Titlebar Webview"
    participant Command as "Tauri Command System"
    participant Config as "Application Configuration"
    participant Window as "Core Window"
    
    Titlebar->>Titlebar: User clicks Ask button
    Titlebar->>Command: invoke('set_view_ask', { enabled: !currentState })
    Command->>Config: Update ask_mode in config
    Command->>Window: Recalculate webview positions and sizes
    Command->>Window: Set ask webview height (ASK_HEIGHT or 0)
    Command->>Window: Apply new layout
```

Sources: [src/view/Titlebar.tsx:89-92](), [src-tauri/src/core/cmd.rs:105-191]()

## Initialization Scripts

The main webview is initialized with special scripts that enable features like:
- URL change monitoring
- Link click handling (to open external links in the default browser)
- Communication with other webviews

The initialization script defined in `INIT_SCRIPT` monitors URL changes and notifies the titlebar webview whenever the URL changes, allowing the titlebar to update its navigation state.

Sources: [src-tauri/src/core/constant.rs:6-45](), [src-tauri/src/core/setup.rs:93-94]()

## Capabilities and Permissions

The multi-webview system relies on several Tauri capabilities to function properly:

- `webview:allow-create-webview`: For creating multiple webviews
- `webview:allow-set-webview-focus`: For focusing on specific webviews
- `event:allow-emit`, `event:allow-listen`: For inter-webview communication
- `window:allow-start-dragging`: For the custom titlebar functionality

These capabilities are defined in the desktop.json capabilities file.

Sources: [src-tauri/capabilities/desktop.json:1-45]()

## Summary

The multi-webview system in the ChatGPT desktop application provides a flexible architecture that:

1. Separates concerns by using dedicated webviews for different UI components
2. Enables custom UI elements while preserving the original ChatGPT interface
3. Provides platform-specific layouts that follow UI conventions
4. Facilitates communication between different parts of the application
5. Allows toggling features like the ask interface

This approach creates a more integrated and native-feeling desktop experience compared to a simple browser wrapper, while maintaining full access to the ChatGPT web application's features.

---

# Page: Command System

# Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/capabilities/desktop.json](src-tauri/capabilities/desktop.json)
- [src-tauri/src/core/cmd.rs](src-tauri/src/core/cmd.rs)
- [src-tauri/src/core/setup.rs](src-tauri/src/core/setup.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src/view/Ask.tsx](src/view/Ask.tsx)
- [src/view/Titlebar.tsx](src/view/Titlebar.tsx)

</details>



The Command System is a core architectural component of the ChatGPT desktop application that enables seamless communication between the frontend (React) and backend (Rust). It provides a structured way for the web-based UI to invoke native functionality through Tauri's Command API, allowing the application to perform operations like controlling webviews, managing window state, handling user input, and changing application settings.

For information about the overall system architecture, see [System Architecture](#2).

## Command System Architecture

The Command System follows a request-response pattern where frontend components invoke named commands that are handled by registered Rust functions in the backend. This architecture creates a clean separation between UI and native functionality.

```mermaid
flowchart TD
    subgraph "Frontend (React)"
        UI["UI Components"]
        InvokeAPI["invoke() API"]
    end
    
    subgraph "Tauri Middleware"
        CommandBridge["Command Bridge"]
    end
    
    subgraph "Backend (Rust)"
        CommandHandler["Command Handler Registry"]
        CommandFunctions["Command Functions"]
    end
    
    UI -->|"invoke('command_name', params)"| InvokeAPI
    InvokeAPI -->|"Pass command request"| CommandBridge
    CommandBridge -->|"Route to registered handler"| CommandHandler
    CommandHandler -->|"Execute function"| CommandFunctions
    CommandFunctions -->|"Return result"| CommandBridge
    CommandBridge -->|"Resolve Promise with result"| InvokeAPI
    InvokeAPI -->|"Return data"| UI
```

Sources:
- [src-tauri/src/main.rs:7-28]()
- [src-tauri/src/core/cmd.rs:1-193]()
- [src/view/Titlebar.tsx:20-77]()
- [src/view/Ask.tsx:8-49]()

### Command Registration

Commands are defined in Rust as functions decorated with the `#[command]` attribute from Tauri. These commands are registered with the Tauri application builder using the `invoke_handler` method with `tauri::generate_handler!`.

```mermaid
flowchart LR
    subgraph "Command Definition"
        CmdRs["cmd.rs"]
        ViewReload["#[command]\nview_reload()"]
        ViewUrl["#[command]\nview_url()"]
        AskSend["#[command]\nask_send()"]
        SetTheme["#[command]\nset_theme()"]
    end
    
    subgraph "Command Registration"
        MainRs["main.rs"]
        TauriBuilder["tauri::Builder::default()"]
        InvokeHandler[".invoke_handler()"]
        GenerateHandler["tauri::generate_handler![]"]
    end
    
    CmdRs --> ViewReload
    CmdRs --> ViewUrl
    CmdRs --> AskSend
    CmdRs --> SetTheme
    
    ViewReload --> GenerateHandler
    ViewUrl --> GenerateHandler
    AskSend --> GenerateHandler
    SetTheme --> GenerateHandler
    
    GenerateHandler --> InvokeHandler
    InvokeHandler --> TauriBuilder
```

Sources:
- [src-tauri/src/main.rs:12-24]()
- [src-tauri/src/core/cmd.rs:8-103]()

## Command Categories

The application's commands can be categorized into several functional groups:

### View Management Commands

Commands that control navigation and state of the webviews:

| Command | Purpose | Source |
|---------|---------|--------|
| `view_reload` | Reload the current page in the main webview | [src-tauri/src/core/cmd.rs:8-16]() |
| `view_url` | Get the current URL of the main webview | [src-tauri/src/core/cmd.rs:18-26]() |
| `view_go_forward` | Navigate forward in the main webview | [src-tauri/src/core/cmd.rs:28-36]() |
| `view_go_back` | Navigate backward in the main webview | [src-tauri/src/core/cmd.rs:38-46]() |

### Window Management Commands

Commands that control window behavior:

| Command | Purpose | Source |
|---------|---------|--------|
| `window_pin` | Toggle the "always on top" state of the window | [src-tauri/src/core/cmd.rs:48-60]() |
| `set_view_ask` | Enable or disable the ask interface and adjust view layouts | [src-tauri/src/core/cmd.rs:105-192]() |

### Communication Commands

Commands that handle message interaction between the UI and ChatGPT:

| Command | Purpose | Source |
|---------|---------|--------|
| `ask_sync` | Synchronize the message content with the main view | [src-tauri/src/core/cmd.rs:62-70]() |
| `ask_send` | Submit the message to ChatGPT | [src-tauri/src/core/cmd.rs:72-87]() |

### Configuration Commands

Commands that manage application settings:

| Command | Purpose | Source |
|---------|---------|--------|
| `get_app_conf` | Retrieve the current application configuration | [src-tauri/src/core/cmd.rs:100-103]() |
| `set_theme` | Change the application theme | [src-tauri/src/core/cmd.rs:89-98]() |

Sources:
- [src-tauri/src/core/cmd.rs:1-193]()
- [src-tauri/src/main.rs:12-24]()

## Command Flow

The command flow follows a defined sequence from frontend invocation to backend execution and response.

```mermaid
sequenceDiagram
    participant UI as React Component
    participant Invoke as invoke() API
    participant Tauri as Tauri Middleware
    participant Handler as Command Handler
    participant Backend as Rust Backend Logic
    
    UI->>Invoke: invoke('command_name', params)
    Invoke->>Tauri: Pass command request
    Tauri->>Handler: Find registered handler
    Handler->>Backend: Execute command function
    
    alt Command returns value
        Backend->>Handler: Return result
        Handler->>Tauri: Pass result back
        Tauri->>Invoke: Resolve promise with result
        Invoke->>UI: Return data to component
    else Command has no return value
        Backend->>Handler: Complete execution
        Handler->>Tauri: Signal completion
        Tauri->>Invoke: Resolve promise (void)
        Invoke->>UI: Command completed
    end
```

### Example: Handling Theme Change

```mermaid
sequenceDiagram
    participant ThemeButton as Theme Button
    participant Titlebar as Titlebar Component
    participant Invoke as invoke() API
    participant CmdHandler as Command Handler
    participant SetTheme as set_theme() function
    participant AppConf as AppConf System
    
    ThemeButton->>Titlebar: User clicks theme button
    Titlebar->>Invoke: invoke('set_theme', { theme: 'dark' })
    Invoke->>CmdHandler: Route to set_theme handler
    CmdHandler->>SetTheme: Execute with theme parameter
    SetTheme->>AppConf: Load current configuration
    AppConf->>AppConf: Update theme setting
    AppConf->>AppConf: Save configuration
    SetTheme->>SetTheme: Restart application
    SetTheme->>CmdHandler: Command complete
    CmdHandler->>Invoke: Command executed
    Invoke->>Titlebar: Promise resolved
```

Sources:
- [src/view/Titlebar.tsx:94-109]()
- [src-tauri/src/core/cmd.rs:89-98]()

## Integration with UI Components

The application's UI components use the Command System extensively to interact with the backend. Here are some key examples:

### Titlebar Component Integration

The Titlebar component uses multiple commands to control application behavior:

```mermaid
flowchart TD
    subgraph "Titlebar.tsx"
        RefreshBtn["Refresh Button"]
        NavigationBtns["Navigation Buttons"]
        PinBtn["Pin Button"]
        ThemeBtn["Theme Button"]
        AskBtn["Ask Button"]
    end
    
    subgraph "Command System"
        ViewReload["view_reload"]
        ViewGoBack["view_go_back"]
        ViewGoForward["view_go_forward"]
        WindowPin["window_pin"]
        SetTheme["set_theme"]
        SetViewAsk["set_view_ask"]
    end
    
    RefreshBtn -->|"invoke()"| ViewReload
    NavigationBtns -->|"invoke()"| ViewGoBack
    NavigationBtns -->|"invoke()"| ViewGoForward
    PinBtn -->|"invoke()"| WindowPin
    ThemeBtn -->|"invoke()"| SetTheme
    AskBtn -->|"invoke()"| SetViewAsk
```

Sources:
- [src/view/Titlebar.tsx:72-117]()

### Ask Component Integration

The Ask component communicates with the backend to synchronize message content and send messages:

```mermaid
flowchart TD
    subgraph "Ask.tsx"
        MessageInput["Message Textarea"]
        SendButton["Send Button"]
        MessageSync["useEffect Hook"]
    end
    
    subgraph "Command System"
        AskSync["ask_sync"]
        AskSend["ask_send"]
    end
    
    MessageInput -->|"onChange"| MessageSync
    MessageSync -->|"invoke('ask_sync')"| AskSync
    SendButton -->|"onClick"| AskSend
    MessageInput -->|"hotkey (Ctrl/Cmd+Enter)"| AskSend
```

Sources:
- [src/view/Ask.tsx:13-49]()

## Command Implementation Details

### View Management Commands

The view management commands demonstrate how the Command System interacts with the Tauri webview API:

```mermaid
flowchart TD
    subgraph "Frontend"
        RefreshAction["Refresh Action"]
        BackAction["Back Action"]
        ForwardAction["Forward Action"]
    end
    
    subgraph "Command Handlers"
        ViewReload["view_reload()"]
        ViewBack["view_go_back()"]
        ViewForward["view_go_forward()"]
    end
    
    subgraph "Webview Operations"
        WebviewEval["webview.eval()"]
        HistoryBack["window.history.back()"]
        HistoryForward["window.history.forward()"]
        LocationReload["window.location.reload()"]
    end
    
    RefreshAction -->|"invoke()"| ViewReload
    BackAction -->|"invoke()"| ViewBack
    ForwardAction -->|"invoke()"| ViewForward
    
    ViewReload -->|"calls"| WebviewEval
    ViewBack -->|"calls"| WebviewEval
    ViewForward -->|"calls"| WebviewEval
    
    WebviewEval -->|"executes"| LocationReload
    WebviewEval -->|"executes"| HistoryBack
    WebviewEval -->|"executes"| HistoryForward
```

Sources:
- [src-tauri/src/core/cmd.rs:8-46]()
- [src/view/Titlebar.tsx:72-82]()

### Message Handling Commands

The message handling commands showcase how user input from the frontend is processed by the backend:

```mermaid
flowchart TD
    subgraph "Ask Component"
        TextInput["Textarea Input"]
        SendBtn["Send Button"]
    end
    
    subgraph "Command System"
        AskSyncCmd["ask_sync command"]
        AskSendCmd["ask_send command"]
    end
    
    subgraph "Backend Operations"
        ChatAskSync["ChatAsk.sync() JS"]
        ChatAskSubmit["ChatAsk.submit() JS"]
    end
    
    TextInput -->|"onChange"| AskSyncCmd
    SendBtn -->|"onClick"| AskSendCmd
    
    AskSyncCmd -->|"webview.eval()"| ChatAskSync
    AskSendCmd -->|"webview.eval()"| ChatAskSubmit
```

Sources:
- [src-tauri/src/core/cmd.rs:62-87]()
- [src/view/Ask.tsx:14-48]()

## Command System Capabilities and Permissions

The Command System's capabilities are defined in the application's capabilities configuration, which specifies what system resources and operations are allowed:

| Permission Category | Description | Example Permissions |
|---------------------|-------------|---------------------|
| Window | Window management capabilities | `window:allow-create`, `window:allow-start-dragging` |
| Webview | Webview manipulation capabilities | `webview:allow-create-webview`, `webview:allow-set-webview-focus` |
| Event | Event system interaction | `event:allow-emit`, `event:allow-listen` |
| Shell | System shell access | `shell:allow-open`, `shell:allow-execute` |
| OS | Operating system information access | `os:allow-platform`, `os:allow-version` |

Sources:
- [src-tauri/capabilities/desktop.json:17-44]()

## Conclusion

The Command System is a crucial architectural component that bridges the frontend React interface with the backend Rust functionality in the ChatGPT desktop application. It provides a well-structured interface for performing native operations, managing the application state, and enabling rich user interactions.

The system is designed around a small set of focused commands that each handle specific responsibilities, such as webview navigation, configuration management, window behavior, and message handling. This design enables clean separation of concerns between the UI layer and the native functionality layer.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [tsconfig.json](tsconfig.json)

</details>



This page documents the configuration system of the ChatGPT desktop application, covering the configuration files that control the application's behavior, dependencies, and build process. The configuration system bridges the Tauri-based native backend with the React frontend.

## Configuration Overview

The ChatGPT desktop application uses a multi-layered configuration approach spanning several key files:

```mermaid
graph TD
    subgraph "Configuration System"
        TauriConfig["tauri.conf.json"]
        RustDeps["Cargo.toml"]
        NPMDeps["package.json"]
        TSConfig["tsconfig.json"]
    end

    TauriConfig --> AppConfig["Application Configuration"]
    TauriConfig --> BuildProcess["Build Process Configuration"]
    RustDeps --> BackendDeps["Backend Dependencies"]
    NPMDeps --> FrontendDeps["Frontend Dependencies"]
    NPMDeps --> BuildScripts["Build Scripts"]
    TSConfig --> TypescriptSettings["TypeScript Settings"]
```

Sources: [src-tauri/tauri.conf.json](), [src-tauri/Cargo.toml](), [package.json](), [tsconfig.json]()

## Tauri Configuration

The primary configuration file controlling the native application shell is `tauri.conf.json`. This file defines how Tauri bridges the web frontend with native capabilities.

```mermaid
graph TD
    subgraph "tauri.conf.json"
        Identity["Application Identity"]
        Build["Build Settings"]
        App["App Settings"]
        Bundle["Bundle Settings"]
    end

    Identity --> ProductName["productName: ChatGPT"]
    Identity --> AppID["identifier: com.nofwl.chatgpt"]
    Identity --> Version["version: from package.json"]
    
    Build --> DevCmd["beforeDevCommand: pnpm dev"]
    Build --> BuildCmd["beforeBuildCommand: pnpm build"]
    Build --> DevURL["devUrl: http://localhost:1420"]
    Build --> DistPath["frontendDist: ../dist"]
    
    App --> GlobalTauri["withGlobalTauri: true"]
    App --> Windows["windows: []"]
    App --> Security["security: csp: null"]
    
    Bundle --> Active["active: true"]
    Bundle --> Targets["targets: all"]
    Bundle --> Icons["icon: multiple platform icons"]
```

### Application Identity

```json
{
  "productName": "ChatGPT",
  "version": "../package.json",
  "identifier": "com.nofwl.chatgpt"
}
```

This defines the application name, version (referenced from package.json), and the unique application identifier used for installation and system integration.

### Build Configuration

```json
"build": {
  "beforeDevCommand": "pnpm dev",
  "devUrl": "http://localhost:1420",
  "beforeBuildCommand": "pnpm build",
  "frontendDist": "../dist"
}
```

These settings control the development server URL and the commands executed before development/production builds.

### App Configuration

```json
"app": {
  "withGlobalTauri": true,
  "windows": [],
  "security": {
    "csp": null
  }
}
```

Note that the `windows` array is empty because windows are created programmatically in the Rust code rather than declaratively in the configuration.

### Bundle Configuration

```json
"bundle": {
  "active": true,
  "targets": "all",
  "icon": [
    "icons/32x32.png",
    "icons/128x128.png",
    "icons/128x128@2x.png",
    "icons/icon.icns",
    "icons/icon.ico"
  ]
}
```

This section defines bundling options and application icons for different platforms and resolutions.

Sources: [src-tauri/tauri.conf.json:1-29]()

## Rust Dependencies Configuration

The Rust backend dependencies are defined in `Cargo.toml`, specifying the Tauri framework version and other libraries used by the backend.

```mermaid
graph TD
    subgraph "Cargo.toml Dependencies"
        TauriCore["Tauri Core"]
        TauriPlugins["Tauri Plugins"]
        Utilities["Utility Libraries"]
        AsyncRuntime["Async Runtime"]
    end

    TauriCore --> TauriMain["tauri v2.0.0-beta"]
    TauriCore --> TauriBuild["tauri-build v2.0.0-beta"]
    
    TauriPlugins --> ShellPlugin["tauri-plugin-shell"]
    TauriPlugins --> DialogPlugin["tauri-plugin-dialog"]
    TauriPlugins --> OSPlugin["tauri-plugin-os"]
    
    Utilities --> SerdeJSON["serde + serde_json"]
    Utilities --> Logging["log v0.4.21"]
    Utilities --> ErrorHandling["anyhow v1.0.83"]
    Utilities --> RegexLib["regex v1.10.4"]
    Utilities --> Versioning["semver v1.0.23"]
    
    AsyncRuntime --> Tokio["tokio v1.37.0"]
```

### Key Dependencies

The backend uses several important dependency groups:

1. **Tauri Core**
   ```toml
   [build-dependencies]
   tauri-build = { version = "2.0.0-beta", features = [] }

   [dependencies]
   tauri = { version = "2.0.0-beta", features = ["unstable", "devtools"] }
   ```

2. **Tauri Plugins**
   ```toml
   tauri-plugin-shell = "2.0.0-beta"
   tauri-plugin-dialog = "2.0.0-beta"
   tauri-plugin-os = "2.0.0-beta.4"
   ```

3. **Utility Libraries**
   ```toml
   serde = { version = "1", features = ["derive"] }
   serde_json = "1"
   once_cell = "1.19.0"
   log = "0.4.21"
   anyhow = "1.0.83"
   dark-light = "1.1.1"
   regex = "1.10.4"
   semver = "1.0.23"
   ```

4. **Async Runtime**
   ```toml
   tokio = { version = "1.37.0", features = ["macros"] }
   ```

Sources: [src-tauri/Cargo.toml:1-29]()

## Frontend Configuration

The frontend configuration is split between NPM dependencies and TypeScript configuration.

### NPM Dependencies

```mermaid
graph TD
    subgraph "package.json"
        ProdDeps["Production Dependencies"]
        DevDeps["Development Dependencies"]
        Scripts["Build Scripts"]
    end
    
    ProdDeps --> TauriAPI["@tauri-apps/api v2.0.0-beta.15"]
    ProdDeps --> TauriPlugins["Tauri Plugins (os, shell)"]
    ProdDeps --> ReactCore["React v18.3.1 + react-dom"]
    ProdDeps --> UILibs["UI Libraries (clsx, react-router-dom)"]
    
    DevDeps --> TauriCLI["@tauri-apps/cli v2.0.0-beta.22"]
    DevDeps --> BuildTools["Build Tools (vite, typescript)"]
    DevDeps --> CSSTools["CSS Tools (tailwindcss)"]
    
    Scripts --> Dev["dev: vite"]
    Scripts --> Build["build: tsc && vite build"]
    Scripts --> Tauri["tauri: tauri"]
```

#### Production Dependencies

```json
"dependencies": {
  "@tauri-apps/api": "2.0.0-beta.15",
  "@tauri-apps/plugin-os": "2.0.0-beta.7",
  "@tauri-apps/plugin-shell": "2.0.0-beta.8",
  "clsx": "^2.1.1",
  "lodash": "^4.17.21",
  "react": "^18.3.1",
  "react-dom": "^18.3.1",
  "react-hotkeys-hook": "^4.5.0",
  "react-router-dom": "^6.23.0"
}
```

#### Development Dependencies

```json
"devDependencies": {
  "@tailwindcss/typography": "^0.5.13",
  "@tauri-apps/cli": "2.0.0-beta.22",
  "@types/lodash": "^4.17.1",
  "@types/node": "^20.12.12",
  "@types/react": "^18.3.1",
  "@types/react-dom": "^18.3.0",
  "@vitejs/plugin-react": "^4.2.1",
  "autoprefixer": "^10.4.19",
  "postcss": "^8.4.38",
  "tailwindcss": "^3.4.3",
  "typescript": "^5.4.5",
  "vite": "^5.2.11",
  "vite-tsconfig-paths": "^4.3.2"
}
```

#### Build Scripts

```json
"scripts": {
  "dev": "vite",
  "build": "tsc && vite build",
  "preview": "vite preview",
  "tauri": "tauri"
}
```

Sources: [package.json:1-38]()

### TypeScript Configuration

The TypeScript configuration in `tsconfig.json` defines compiler options and path aliases.

```mermaid
graph TD
    subgraph "tsconfig.json"
        CompilerOpts["Compiler Options"]
        ProjectSettings["Project Settings"]
    end
    
    CompilerOpts --> TargetSettings["Target Settings"]
    CompilerOpts --> ModuleSettings["Module Settings"]
    CompilerOpts --> PathAliases["Path Aliases"]
    CompilerOpts --> LintingRules["Linting Rules"]
    
    TargetSettings --> ESTarget["target: ES2020"]
    TargetSettings --> LibSettings["lib: ES2020, DOM, DOM.Iterable"]
    
    ModuleSettings --> ModuleType["module: ESNext"]
    ModuleSettings --> JSXMode["jsx: react-jsx"]
    ModuleSettings --> ModuleResolution["moduleResolution: bundler"]
    
    PathAliases --> BaseURL["baseUrl: ."]
    PathAliases --> Paths["paths: ~/*, ~components/*, etc."]
    
    LintingRules --> Strict["strict: true"]
    LintingRules --> NoUnusedLocals["noUnusedLocals: true"]
    
    ProjectSettings --> Include["include: src"]
    ProjectSettings --> References["references: tsconfig.node.json"]
```

#### Path Aliases

A key feature of the TypeScript configuration is the path alias system:

```json
"baseUrl": ".",
"paths": {
  "~/*": ["src/*"],
  "~components/*": ["src/components/*"],
  "~view/*": ["src/view/*"],
  "~hooks/*": ["src/hooks/*"],
  "~utils/*": ["src/utils/*"],
  "~icons/*": ["src/icons/*"],
  "~layout/*": ["src/layout/*"]
}
```

These aliases allow developers to use shortcuts like `import Component from '~components/Component'` instead of relative paths, making imports cleaner and more maintainable.

Sources: [tsconfig.json:1-36]()

## Build Process Configuration Flow

The following diagram shows how configuration files interact during the build process:

```mermaid
graph TD
    subgraph "Configuration Files"
        TauriConf["tauri.conf.json"]
        PackageJSON["package.json"]
        CargoToml["Cargo.toml"]
        TSConfig["tsconfig.json"]
    end
    
    subgraph "Build Process"
        TauriCLI["@tauri-apps/cli"]
        ViteBuild["Vite Build System"]
        RustBuild["Rust/Cargo Build"]
    end
    
    subgraph "Output"
        FrontendBundle["Frontend Bundle"]
        RustBinary["Rust Binary"]
        NativeApp["Native Application"]
    end
    
    TauriConf -- "configures" --> TauriCLI
    PackageJSON -- "defines scripts" --> TauriCLI
    PackageJSON -- "defines dependencies" --> ViteBuild
    CargoToml -- "defines dependencies" --> RustBuild
    TSConfig -- "configures" --> ViteBuild
    
    TauriCLI -- "triggers" --> ViteBuild
    TauriCLI -- "triggers" --> RustBuild
    
    ViteBuild -- "produces" --> FrontendBundle
    RustBuild -- "produces" --> RustBinary
    
    FrontendBundle -- "embedded in" --> NativeApp
    RustBinary -- "becomes" --> NativeApp
```

### Build Process Flow

1. When running `pnpm tauri dev`:
   - Tauri CLI reads `tauri.conf.json`
   - Executes `beforeDevCommand` (pnpm dev)
   - Vite starts development server at `devUrl`
   - Tauri creates and configures the application window

2. When running `pnpm tauri build`:
   - Tauri CLI reads `tauri.conf.json`
   - Executes `beforeBuildCommand` (pnpm build)
   - TypeScript type-checks the code
   - Vite builds and bundles the React application
   - Cargo builds the Rust backend
   - Tauri packages everything into a native application

Sources: [src-tauri/tauri.conf.json:5-10](), [package.json:6-10]()

## Configuration Dependencies Table

| Configuration File | Primary Purpose | Dependent Systems |
|--------------------|----------------|------------------|
| tauri.conf.json | Application metadata and build settings | Tauri CLI, application window behavior |
| Cargo.toml | Rust backend dependencies | Rust compiler, backend functionality |
| package.json | Frontend dependencies and build scripts | NPM/PNPM, Vite, React |
| tsconfig.json | TypeScript compiler settings | TypeScript compiler, import paths |

## Summary

The ChatGPT desktop application uses a comprehensive configuration system with multiple files that work together:

1. **tauri.conf.json** controls application identity, build process, and native packaging
2. **Cargo.toml** manages Rust dependencies for the Tauri backend
3. **package.json** defines frontend dependencies and build scripts
4. **tsconfig.json** configures TypeScript compilation and path aliases

These configuration files create a seamless development experience and produce a native application that wraps the web-based ChatGPT interface using Tauri's capabilities.

---

# Page: Building and Development

# Building and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



This document outlines the steps and information needed to set up a development environment, build, and contribute to the ChatGPT desktop application. For information about the application's architecture, see [System Architecture](#2).

## Development Environment Setup

Before you begin development, ensure you have the following prerequisites installed:

### Prerequisites

- Node.js (>= 18.18)
- pnpm package manager
- Rust (>= 1.77.1)
- Platform-specific build tools:
  - **Windows**: Visual Studio C++ Build Tools
  - **macOS**: Xcode Command Line Tools
  - **Linux**: Various dependencies (specific to distribution)

### Initial Setup

1. Clone the repository
   ```bash
   git clone https://github.com/lencx/ChatGPT.git
   cd ChatGPT
   ```

2. Install dependencies
   ```bash
   pnpm install
   ```

Sources: [package.json:1-38](), [src-tauri/Cargo.toml:1-30]()

## Project Structure for Building

The ChatGPT application follows a Tauri structure with Rust code for the backend and React for the frontend.

### Key Configuration Files

| File | Purpose |
|------|---------|
| `package.json` | Defines Node dependencies, version, and build scripts |
| `src-tauri/tauri.conf.json` | Configures Tauri application behavior and build settings |
| `src-tauri/Cargo.toml` | Defines Rust dependencies and metadata for the backend |
| `tsconfig.json` | TypeScript configuration |

### Project Structure Diagram

```mermaid
flowchart LR
    subgraph "Frontend"
        PJ["package.json"] --> BD["Build Direction"]
        PJ --> TS["TypeScript Setup"]
    end
    
    subgraph "Backend"
        TC["tauri.conf.json"] --> CT["Cargo.toml"]
        CT --> RS["Rust Source"]
        RS --> MR["main.rs"]
    end
    
    BD --> TC
    TC --> BL["Build Logic"]
    
    BL --> FN["Final Output"]
```

Sources: [package.json:1-38](), [src-tauri/tauri.conf.json:1-30](), [src-tauri/Cargo.toml:1-30]()

## Development Workflow

### Available Scripts

The application uses the following npm scripts defined in `package.json`:

| Command | Description |
|---------|-------------|
| `pnpm dev` | Starts the Vite development server |
| `pnpm build` | Runs TypeScript compiler and builds the frontend with Vite |
| `pnpm preview` | Previews the built frontend |
| `pnpm tauri` | Runs Tauri CLI commands |

### Running in Development Mode

To start the development environment:

```bash
pnpm tauri dev
```

This command:
1. Starts the Vite development server at http://localhost:1420
2. Compiles the Rust code
3. Launches the application with hot reloading for the frontend

### Development Workflow Diagram

```mermaid
flowchart TD
    Start["Developer starts work"] --> Command["pnpm tauri dev"]
    
    Command --> ViteServer["Vite Development Server"]
    Command --> RustCompile["Rust Compilation"]
    
    ViteServer --> Frontend["React Frontend"]
    RustCompile --> Backend["Tauri Backend"]
    
    Frontend --> HMR["Hot Module Replacement"]
    Backend --> NativeFeatures["Native Features"]
    
    HMR --> ReactUpdate["Frontend Changes Applied"]
    
    subgraph "Development Loop"
        ReactUpdate -.-> MakeFrontendChanges["Make Frontend Changes"]
        MakeFrontendChanges -.-> HMR
        
        NativeFeatures -.-> MakeBackendChanges["Make Backend Changes"]
        MakeBackendChanges -.-> RestartApp["Restart Application"]
        RestartApp -.-> RustCompile
    end
```

Sources: [package.json:5-11](), [src-tauri/tauri.conf.json:5-10]()

## Build System

### Build Configuration

The build process is configured in `src-tauri/tauri.conf.json`:

```json
"build": {
  "beforeDevCommand": "pnpm dev",
  "devUrl": "http://localhost:1420",
  "beforeBuildCommand": "pnpm build",
  "frontendDist": "../dist"
}
```

This specifies:
- Commands to run before development and build
- Development server URL
- Location of frontend distribution files

### Script Workflow

```mermaid
flowchart TD
    subgraph "npm Scripts"
        dev["pnpm dev"] --> vite["Vite Dev Server"]
        build["pnpm build"] --> ts["TypeScript Compile"]
        ts --> vb["Vite Build"]
        tauriDev["pnpm tauri dev"] --> dev
        tauriDev --> rustDev["Tauri Development Mode"]
        tauriBuild["pnpm tauri build"] --> build
        tauriBuild --> rustBuild["Tauri Production Build"]
    end
    
    vite --> hmr["Hot Module Replacement"]
    rustDev --> runDev["Run App in Dev Mode"]
    
    vb --> dist["Frontend Dist Files"]
    rustBuild --> cargoBuild["Cargo Build --release"]
    
    dist --> bundle["Tauri Bundler"]
    cargoBuild --> bundle
    
    bundle --> installers["Platform Installers"]
```

Sources: [package.json:5-11](), [src-tauri/tauri.conf.json:5-10]()

### Building for Production

To create a production build:

```bash
pnpm tauri build
```

For a development build with debug symbols:

```bash
pnpm tauri build --debug
```

The build process flow:

```mermaid
flowchart TB
    Start["Start Build Process"] --> Frontend["Frontend Build"]
    Start --> Backend["Backend Build"]
    
    Frontend --> Vite["Vite"]
    Vite --> TypeScript["TypeScript Compile"]
    TypeScript --> Bundle["Bundle Assets"]
    Bundle --> DistDir["dist/ Directory"]
    
    Backend --> Cargo["Cargo Build"]
    Cargo --> RustCompile["Rust Compile"]
    RustCompile --> TauriOutput["Tauri Binary"]
    
    DistDir --> Bundler["Tauri Bundler"]
    TauriOutput --> Bundler
    
    Bundler --> Windows[".msi/.exe"]
    Bundler --> MacOS[".dmg/.app"]
    Bundler --> Linux[".AppImage/.deb"]
```

Sources: [src-tauri/tauri.conf.json:5-28](), [package.json:5-11]()

## Dependencies

### Frontend Dependencies

From `package.json`, the key dependencies are:

| Dependency | Version | Purpose |
|------------|---------|---------|
| @tauri-apps/api | 2.0.0-beta.15 | Tauri API for frontend |
| @tauri-apps/plugin-os | 2.0.0-beta.7 | OS information plugin |
| @tauri-apps/plugin-shell | 2.0.0-beta.8 | Shell command execution |
| react | ^18.3.1 | UI framework |
| react-dom | ^18.3.1 | DOM rendering for React |
| react-router-dom | ^6.23.0 | Routing library |

### Backend Dependencies

From `src-tauri/Cargo.toml`, the key dependencies are:

| Dependency | Version | Purpose |
|------------|---------|---------|
| tauri | 2.0.0-beta | Core Tauri framework |
| tauri-build | 2.0.0-beta | Build utilities for Tauri |
| tauri-plugin-shell | 2.0.0-beta | Shell integration |
| tauri-plugin-dialog | 2.0.0-beta | Native dialog support |
| tauri-plugin-os | 2.0.0-beta.4 | OS information access |
| tokio | 1.37.0 | Async runtime |
| serde | 1 | Serialization framework |

Sources: [package.json:12-22](), [src-tauri/Cargo.toml:13-29]()

## Cross-Platform Considerations

The application is configured to build for multiple platforms as specified in `tauri.conf.json`:

```json
"bundle": {
  "active": true,
  "targets": "all",
  "icon": [
    "icons/32x32.png",
    "icons/128x128.png",
    "icons/128x128@2x.png",
    "icons/icon.icns",
    "icons/icon.ico"
  ]
}
```

### Platform-Specific Setup

#### Windows
- Microsoft C++ Build Tools
- Visual Studio with "Desktop Development with C++" workload

#### macOS
- Xcode Command Line Tools (`xcode-select --install`)
- For Apple Silicon: Rust toolchain configured for `aarch64-apple-darwin`

#### Linux
- Common dependencies: `libwebkit2gtk-4.0-dev build-essential curl wget`
- Distribution-specific dependencies may vary

### Building for Specific Platforms

```bash
# Windows
pnpm tauri build --target windows

# macOS
pnpm tauri build --target macos

# Linux
pnpm tauri build --target linux
```

Sources: [src-tauri/tauri.conf.json:18-28](), [src-tauri/Cargo.toml:1-30]()

## Application Metadata

The application is configured with the following metadata:

- **Product Name**: ChatGPT
- **Identifier**: com.nofwl.chatgpt
- **Version**: 2.0.0 (defined in package.json)
- **Description**: ChatGPT Desktop Application (Unofficial)
- **Authors**: lencx <cxin1314@gmail.com>
- **License**: AGPL-3.0

Sources: [src-tauri/tauri.conf.json:1-4](), [package.json:1-5](), [src-tauri/Cargo.toml:1-9](), [README.md:1-24]()

---

# Page: Features

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src-tauri/capabilities/desktop.json](src-tauri/capabilities/desktop.json)
- [src-tauri/src/core/cmd.rs](src-tauri/src/core/cmd.rs)
- [src-tauri/src/core/setup.rs](src-tauri/src/core/setup.rs)
- [src/view/Ask.tsx](src/view/Ask.tsx)
- [src/view/Titlebar.tsx](src/view/Titlebar.tsx)

</details>



This document provides a comprehensive overview of the key features of the ChatGPT desktop application. This Tauri-based desktop wrapper for the ChatGPT service offers enhanced functionality beyond what's available in the standard web interface. For information about the overall system architecture, see [System Architecture](#2).

## Multi-Webview Architecture

The ChatGPT desktop application utilizes a unique multi-webview approach instead of a traditional single webview. This architecture provides a more native-like user experience with specialized interface components.

```mermaid
graph TB
    subgraph "MainWindow"["Core Window (tauri::Window)"]
        MainView["main_view (WebviewBuilder)
        URL: https://chatgpt.com"]
        TitlebarView["titlebar_view (WebviewBuilder)
        URL: index.html"]
        AskView["ask_view (WebviewBuilder)
        URL: index.html"]
    end
    
    SetupInit["setup::init()"] -->|creates| MainWindow
    MainWindow -->|contains| MainView
    MainWindow -->|contains| TitlebarView
    MainWindow -->|contains| AskView
    
    TitlebarView -->|navigates| MainView
    TitlebarView -->|"invoke('view_reload')"| MainView
    AskView -->|"invoke('ask_send')"| MainView
```

The application organizes these webviews differently based on the operating system:
- On macOS: The titlebar view is at the top, main content in the middle, and ask view at the bottom
- On Windows/Linux: The main content is at the top, ask view in the middle, and titlebar at the bottom

This layout is managed during window resizing to maintain proper proportions and positions.

Sources: [src-tauri/src/core/setup.rs:56-167](), [src-tauri/src/core/cmd.rs:106-191]()

## User Interface Components

### Custom Titlebar

The application implements a custom titlebar that provides navigation controls and application settings.

```mermaid
graph LR
    subgraph "Titlebar Component"
        UrlDisplay["URL Display"]
        BackButton["Back Button"] 
        ForwardButton["Forward Button"]
        ReloadButton["Reload Button"]
        AskToggle["Ask Mode Toggle"]
        ThemeToggle["Theme Toggle"]
        PinToggle["Pin Toggle"]
        SettingsButton["Settings Button"]
    end
    
    BackButton -->|"invoke('view_go_back')"| TauriCmd["Tauri Commands"]
    ForwardButton -->|"invoke('view_go_forward')"| TauriCmd
    ReloadButton -->|"invoke('view_reload')"| TauriCmd
    AskToggle -->|"invoke('set_view_ask')"| TauriCmd
    PinToggle -->|"invoke('window_pin')"| TauriCmd
    ThemeToggle -->|"invoke('set_theme')"| TauriCmd
    UrlDisplay -->|"open(url)"| WebBrowser["Web Browser"]
    SettingsButton -->|"invoke('open_settings')"| TauriCmd
```

Key features of the titlebar include:
- URL display with clickable hostname for opening in external browser
- Back and forward navigation controls
- Reload button for refreshing the ChatGPT webview
- Toggle for enabling/disabling the Ask interface
- Pin/unpin window button for keeping the app window on top
- Theme switcher (system/light/dark)
- Settings button

The titlebar automatically hides on macOS when not hovered, providing a cleaner interface that follows platform conventions.

Sources: [src/view/Titlebar.tsx:20-177]()

### Ask Interface

The Ask interface provides a dedicated text input area for sending messages to ChatGPT without interacting with the standard web interface.

```mermaid
sequenceDiagram
    participant User
    participant AskComponent as "Ask Component"
    participant TauriCmd as "Tauri Commands"
    participant ChatGPTWeb as "ChatGPT Webview"
    
    User->>AskComponent: Type message
    AskComponent->>TauriCmd: invoke('ask_sync', {message})
    TauriCmd->>ChatGPTWeb: ChatAsk.sync()
    
    User->>AskComponent: Press Send button or Cmd/Ctrl+Enter
    AskComponent->>TauriCmd: invoke('ask_send')
    TauriCmd->>ChatGPTWeb: ChatAsk.submit()
    ChatGPTWeb->>AskComponent: Focus back to input
```

Key features of the Ask interface:
- Text input area for composing messages
- Real-time syncing of message content with the main webview
- Keyboard shortcuts for sending messages (Cmd+Enter on macOS, Ctrl+Enter on Windows/Linux)
- Send button with tooltip showing the keyboard shortcut
- Automatic focus management

Sources: [src/view/Ask.tsx:8-70](), [src-tauri/src/core/cmd.rs:62-87]()

## Theming System

The application supports three theme options: system, light, and dark. The theme can be changed through the titlebar UI.

```mermaid
graph TB
    ThemeIcon["themeIcon (determined by current theme)"]
    TauriCmd["cmd::set_theme()"]
    AppConf["AppConf JSON"]
    AppRestart["App.restart()"]
    
    ThemeIcon -->|onClick| HandleTheme["handleTheme(theme)"]
    HandleTheme -->|"invoke('set_theme', {theme})"| TauriCmd
    TauriCmd -->|"conf.amend({'theme': theme})"| AppConf
    TauriCmd -->|"app.restart()"| AppRestart
    AppRestart -->|reloads with new theme| ThemeIcon
```

The theme system works by:
1. Storing the current theme in the application configuration
2. Applying the theme to the application window
3. Cycling through themes when the theme icon is clicked (system → light → dark → system)
4. Restarting the application to apply the theme change

The theme affects the appearance of all webviews, providing a consistent visual experience.

Sources: [src/view/Titlebar.tsx:98-109](), [src-tauri/src/core/cmd.rs:89-98]()

## Window Management

The application includes several window management features to enhance usability:

### Pin to Top

The window can be pinned to stay on top of other applications, which is useful for referencing ChatGPT responses while working in other applications.

```mermaid
graph LR
    PinIcon["PinIcon/UnPinIcon"]
    HandlePin["handlePin(isPin)"]
    TauriCmd["cmd::window_pin()"]
    AppConf["AppConf"]
    Window["Window"]
    
    PinIcon -->|onClick| HandlePin
    HandlePin -->|"invoke('window_pin', {pin})"| TauriCmd
    TauriCmd -->|"conf.amend({'stay_on_top': pin})"| AppConf
    TauriCmd -->|"window.set_always_on_top(pin)"| Window
```

Sources: [src/view/Titlebar.tsx:84-87](), [src-tauri/src/core/cmd.rs:48-60]()

### Cross-Platform Layout

The application adjusts its layout based on the operating system to provide the most native-like experience:

```mermaid
graph TB
    subgraph "Initial Setup"
        Setup["setup::init()"]
    end
    
    subgraph "Platform-Specific Layout"
        MacLayout["macOS Layout
        - Titlebar at top
        - Main content in middle
        - Ask at bottom"]
        
        OtherLayout["Windows/Linux Layout
        - Main content at top
        - Ask in middle
        - Titlebar at bottom"]
    end
    
    Setup -->|"#[cfg(target_os = 'macos')]"| MacLayout
    Setup -->|"#[cfg(not(target_os = 'macos'))]"| OtherLayout
```

The layout is preserved during window resizing through the `on_window_event` handler, which recalculates the position and size of each webview.

Sources: [src-tauri/src/core/setup.rs:111-251]()

## File Download Handling

The application provides built-in handling for files downloaded through the ChatGPT interface:

```mermaid
sequenceDiagram
    participant User
    participant MainView as "Main Webview"
    participant DownloadHandler as "Download Event Handler"
    participant FileSystem as "File System"
    participant Shell as "Shell"
    
    User->>MainView: Initiate download
    MainView->>DownloadHandler: DownloadEvent::Requested
    DownloadHandler->>FileSystem: Get download directory
    DownloadHandler->>FileSystem: Create file path
    FileSystem-->>DownloadHandler: Path created
    
    Note over DownloadHandler: Download in progress...
    
    DownloadHandler->>DownloadHandler: DownloadEvent::Finished
    alt success
        DownloadHandler->>Shell: Open file
    end
```

When a file is downloaded:
1. The application determines the appropriate download directory
2. The file is saved to the specified location
3. Upon successful download, the file is automatically opened using the system's default application

Sources: [src-tauri/src/core/setup.rs:58-94]()

## Configuration System

User preferences and application settings are managed through a configuration system that persists between sessions:

```mermaid
graph TB
    AppConf["AppConf struct"]
    JsonFile["Configuration JSON file"]
    TauriCommands["Tauri Commands"]
    UI["User Interface"]
    
    AppConf -->|"load()"| JsonFile
    JsonFile -->|deserialized to| AppConf
    UI -->|user changes setting| TauriCommands
    TauriCommands -->|"conf.amend()"| AppConf
    AppConf -->|"save()"| JsonFile
```

The configuration includes settings for:
- Theme preference (system/light/dark)
- Window pin status (stay on top)
- Ask mode status (enabled/disabled)
- macOS titlebar visibility

These settings are loaded when the application starts and updated when the user changes preferences through the UI.

Sources: [src-tauri/src/core/cmd.rs:48-60](), [src-tauri/src/core/cmd.rs:89-111]()

## Cross-Platform Support

The application is designed to run on Windows, macOS, and Linux, with platform-specific adaptations:

```mermaid
graph TD
    subgraph "Platform Detection"
        PlatformCheck["Platform detection
        #[cfg(target_os = '...')]"]
    end
    
    subgraph "Platform-Specific Features"
        MacOS["macOS:
        - Title bar overlay style
        - Hidden native title
        - Different webview layout"]
        
        WindowsLinux["Windows/Linux:
        - Standard window style
        - Alternative webview layout"]
    end
    
    PlatformCheck -->|is macOS| MacOS
    PlatformCheck -->|is Windows/Linux| WindowsLinux
```

The application adapts to each platform by:
- Using platform-specific window styling (overlay titlebar on macOS)
- Adjusting the layout of webviews based on the platform
- Providing appropriate keyboard shortcuts (Cmd vs Ctrl)
- Handling platform-specific behaviors for features like file downloads

Sources: [src-tauri/src/core/setup.rs:32-38](), [src-tauri/capabilities/desktop.json:12-16]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/capabilities/desktop.json](src-tauri/capabilities/desktop.json)
- [src-tauri/src/core/cmd.rs](src-tauri/src/core/cmd.rs)
- [src-tauri/src/core/setup.rs](src-tauri/src/core/setup.rs)
- [src/App.tsx](src/App.tsx)
- [src/main.tsx](src/main.tsx)
- [src/view/Ask.tsx](src/view/Ask.tsx)
- [src/view/Titlebar.tsx](src/view/Titlebar.tsx)

</details>



This document provides a detailed technical overview of the user interface components in the ChatGPT desktop application. It covers the multi-webview architecture, component implementations, and their interactions through the Tauri command system. For information about the theming system, see [Theming](#6.2).

## UI Architecture Overview

The ChatGPT desktop application uses a multi-webview approach within a single window. Rather than using a traditional single webview, the application divides its UI into specialized webviews for different functions, providing better control over the interface layout and improving the native feel.

### WebView Structure

```mermaid
graph TB
    subgraph "Main Window"
        T["Titlebar Webview"]
        M["Main Webview (ChatGPT content)"]
        A["Ask Webview"]
    end

    T -->|"controls"| M
    A -->|"sends messages to"| M
```

Sources:
- [src-tauri/src/core/setup.rs:56-104]()
- [src/App.tsx:7-16]()

The main window contains three separate webviews:
1. **Titlebar Webview**: Contains navigation controls, URL display, and application settings
2. **Main Webview**: Displays the actual ChatGPT content loaded from `https://chatgpt.com`
3. **Ask Webview**: Provides a text input interface for sending messages to ChatGPT

### Platform-Specific WebView Layout

```mermaid
graph TB
    subgraph "macOS Layout"
        Mac_T["Titlebar Webview (top)"]
        Mac_M["Main Webview (middle)"]
        Mac_A["Ask Webview (bottom)"]
    end

    subgraph "Windows/Linux Layout"
        Win_M["Main Webview (top)"]
        Win_A["Ask Webview (middle)"]
        Win_T["Titlebar Webview (bottom)"]
    end
```

Sources:
- [src-tauri/src/core/setup.rs:111-167]()
- [src-tauri/src/core/cmd.rs:140-191]()

## Component Implementation

### React Component Structure

The application's UI is composed of React components rendered conditionally based on the webview label:

```mermaid
graph TB
    subgraph "React Components"
        TC["src/view/Titlebar.tsx"]
        AC["src/view/Ask.tsx"]
        SC["src/view/Settings.tsx"]
    end
    
    subgraph "App Entry"
        AE["src/App.tsx"]
        ME["src/main.tsx"]
    end
    
    subgraph "Webviews"
        TW["Webview(label: 'titlebar')"]
        AW["Webview(label: 'ask')"]
        MW["Webview(label: 'main')"]
    end
    
    ME -->|"renders"| AE
    AE -->|"renders based on webview.label"| TC
    AE -->|"renders based on webview.label"| AC
    AE -->|"renders based on webview.label"| SC
    
    TC -->|"displayed in"| TW
    AC -->|"displayed in"| AW
```

Sources:
- [src/App.tsx:1-16]()
- [src/main.tsx:1-12]()

## Main UI Components

### Titlebar Component

The Titlebar component provides navigation controls and application settings. It's implemented in `src/view/Titlebar.tsx`.

```mermaid
graph LR
    subgraph "Titlebar Component Functions"
        handleRefresh["handleRefresh()"]
        handleGoBack["handleGoBack()"]
        handleGoForward["handleGoForward()"]
        handlePin["handlePin(isPin)"]
        handleAsk["handleAsk()"]
        handleTheme["handleTheme(theme)"]
        handleOpenUrl["handleOpenUrl()"]
        handleSetting["handleSetting()"]
    end

    subgraph "UI Elements"
        URL["URL Display"]
        Back["Back Button"]
        Forward["Forward Button"]
        Reload["Reload Button"]
        Ask["Ask Toggle"]
        Pin["Pin/Unpin Button"]
        Theme["Theme Toggle"]
        Settings["Settings Button"]
    end

    Back -->|"onClick"| handleGoBack
    Forward -->|"onClick"| handleGoForward
    Reload -->|"onClick"| handleRefresh
    Ask -->|"onClick"| handleAsk
    Pin -->|"onClick"| handlePin
    Theme -->|"onClick"| handleTheme
    URL -->|"onClick"| handleOpenUrl
    Settings -->|"onClick"| handleSetting
```

Sources:
- [src/view/Titlebar.tsx:20-178]()

Key features:
- URL display with hostname extraction
- Navigation controls (back, forward, refresh)
- Window pin/unpin functionality
- Ask mode toggle
- Theme switching (system, light, dark)
- Settings access

### Ask Interface

The Ask Interface provides a text input area for sending messages to ChatGPT. It's implemented in `src/view/Ask.tsx`.

```mermaid
graph TB
    subgraph "Ask Component"
        Input["textarea (input ref)"]
        Send["SendIcon"]
        Shortcuts["Keyboard Shortcuts (meta+enter / ctrl+enter)"]
    end

    Input -->|"onChange"| handleInput["handleInput()"]
    handleInput -->|"updates"| message["message state"]
    message -->|"triggers useEffect"| syncMessage["syncMessage (debounced)"]
    
    Send -->|"onClick"| handleSend["handleSend()"]
    Shortcuts -->|"trigger"| handleSend
    
    syncMessage -->|"invokes"| askSync["ask_sync command"]
    handleSend -->|"invokes"| askSend["ask_send command"]
    handleSend -->|"clears"| message
```

Sources:
- [src/view/Ask.tsx:8-70]()

Key features:
- Text input area with autofocus
- Send button
- Keyboard shortcuts (⌘+Enter on macOS, Ctrl+Enter on Windows/Linux)
- Real-time message synchronization with the main webview via debounced updates

## Component Interactions

The UI components interact with each other through Tauri commands defined in `src-tauri/src/core/cmd.rs`.

### Command Flow Sequence

```mermaid
sequenceDiagram
    participant TB as "Titlebar Component"
    participant AS as "Ask Component"
    participant CMD as "Tauri Command System"
    participant MV as "Main Webview"
    
    TB->>CMD: invoke('view_reload')
    CMD->>MV: eval("window.location.reload()")
    
    TB->>CMD: invoke('view_go_back')
    CMD->>MV: eval("window.history.back()")
    
    TB->>CMD: invoke('view_go_forward')
    CMD->>MV: eval("window.history.forward()")
    
    TB->>CMD: invoke('set_view_ask', {enabled: true/false})
    CMD->>AS: Set size and position
    
    AS->>CMD: invoke('ask_sync', {message: JSON.stringify(message)})
    CMD->>MV: eval("ChatAsk.sync(...)")
    
    AS->>CMD: invoke('ask_send')
    CMD->>MV: eval("ChatAsk.submit()")
    CMD->>AS: Set focus back to Ask input
```

Sources:
- [src-tauri/src/core/cmd.rs:8-92]()
- [src/view/Ask.tsx:14-49]()
- [src/view/Titlebar.tsx:72-116]()

### Command System Implementation

```mermaid
graph TB
    subgraph "React UI Commands"
        handleRefresh["handleRefresh()"]
        handleGoBack["handleGoBack()"] 
        handleGoForward["handleGoForward()"]
        handlePin["handlePin(isPin)"]
        handleAsk["handleAsk()"]
        handleTheme["handleTheme(theme)"]
        handleSend["handleSend()"]
        syncMessage["syncMessage()"]
    end
    
    subgraph "Tauri Command Handlers"
        view_reload["#[command] view_reload(app)"]
        view_go_back["#[command] view_go_back(app)"]
        view_go_forward["#[command] view_go_forward(app)"]
        window_pin["#[command] window_pin(app, pin)"]
        set_theme["#[command] set_theme(app, theme)"]
        set_view_ask["#[command] set_view_ask(app, enabled)"]
        ask_send["#[command] ask_send(app)"]
        ask_sync["#[command] ask_sync(app, message)"]
    end
    
    handleRefresh -->|"invoke()"| view_reload
    handleGoBack -->|"invoke()"| view_go_back
    handleGoForward -->|"invoke()"| view_go_forward
    handlePin -->|"invoke()"| window_pin
    handleAsk -->|"invoke()"| set_view_ask
    handleTheme -->|"invoke()"| set_theme
    
    handleSend -->|"invoke()"| ask_send
    syncMessage -->|"invoke()"| ask_sync
```

Sources:
- [src/view/Titlebar.tsx:72-117]()
- [src/view/Ask.tsx:14-49]()
- [src-tauri/src/core/cmd.rs:8-98]()

## WebView Layout Management

The application dynamically positions and sizes the webviews based on window size, platform, and user preferences. This management is implemented in both initial setup and in response to events.

### WebView Positioning System

```mermaid
graph TB
    subgraph "Window Layout Events"
        Init["Initial Window Setup (setup.rs)"]
        Resize["Window Resize Event (on_window_event)"]
        AskToggle["Ask Mode Toggle (set_view_ask)"]
    end
    
    subgraph "Layout Calculations"
        ScaleFactor["Scale Factor"]
        Constants["TITLEBAR_HEIGHT, ASK_HEIGHT"]
        WindowSize["Window Size"]
        AskModeEnabled["Ask Mode Enabled"]
    end
    
    subgraph "Platform-Specific Layout"
        MacLayout["macOS Layout (#[cfg(target_os = 'macos')])"]
        WinLayout["Windows/Linux Layout (#[cfg(not(target_os = 'macos'))])"]
    end
    
    Init -->|"triggers"| CalcLayout["Calculate Layout"]
    Resize -->|"triggers"| CalcLayout
    AskToggle -->|"triggers"| CalcLayout
    
    ScaleFactor -->|"used in"| CalcLayout
    Constants -->|"used in"| CalcLayout
    WindowSize -->|"used in"| CalcLayout
    AskModeEnabled -->|"used in"| CalcLayout
    
    CalcLayout -->|"applies"| SetViewProps["set_view_properties()"]
    SetViewProps -->|"platform specific"| MacLayout
    SetViewProps -->|"platform specific"| WinLayout
```

Sources:
- [src-tauri/src/core/setup.rs:110-254]()
- [src-tauri/src/core/cmd.rs:106-191]()

## Platform-Specific UI Differences

The application has different UI layouts for macOS versus Windows/Linux platforms:

| Feature | macOS | Windows/Linux |
|---------|-------|---------------|
| Titlebar Position | Top | Bottom |
| Window Controls | Native macOS controls with overlay | Custom controls in titlebar |
| Main Webview Position | Below titlebar | Top of window |
| Ask Webview Position | Bottom | Above titlebar |
| Titlebar Hidden State | Supports hiding and showing on hover | Always visible |

The platform-specific layouts are implemented using conditional compilation with `#[cfg(target_os = "macos")]` and `#[cfg(not(target_os = "macos"))]`.

Sources:
- [src-tauri/src/core/setup.rs:111-167]()
- [src-tauri/src/core/cmd.rs:140-191]()
- [src/view/Titlebar.tsx:30-32]()

---

# Page: Theming

# Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/core/cmd.rs](src-tauri/src/core/cmd.rs)
- [src-tauri/src/core/constant.rs](src-tauri/src/core/constant.rs)
- [src-tauri/src/core/mod.rs](src-tauri/src/core/mod.rs)
- [src-tauri/src/core/setup.rs](src-tauri/src/core/setup.rs)
- [src-tauri/src/core/window.rs](src-tauri/src/core/window.rs)
- [src/hooks/useTheme.tsx](src/hooks/useTheme.tsx)
- [src/view/Titlebar.tsx](src/view/Titlebar.tsx)

</details>



This document describes the theming system in the ChatGPT desktop application. It outlines how themes are implemented, configured, switched, and applied throughout the application. The theming system provides different visual appearances for the application, including light mode, dark mode, and system-based theming.

## Theme Types

The application supports three theme options:

| Theme Name | Description | UI Representation |
|------------|-------------|-------------------|
| `system` | Uses the system's default theme setting | System icon in the titlebar |
| `light` | Forces light theme regardless of system setting | Light icon in the titlebar |
| `dark` | Forces dark theme regardless of system setting | Dark icon in the titlebar |

Sources: [src/view/Titlebar.tsx:98-109]()

## Theme Architecture

The theming system spans both the frontend (React) and backend (Tauri/Rust) components of the application. This architecture enables persistent theme settings while providing a responsive user interface.

```mermaid
graph TD
    subgraph "Frontend Components"
        TitlebarComponent["Titlebar Component"]
        ThemeIcon["Theme Icons\n(System/Light/Dark)"]
        ThemeHook["useTheme Hook"]
        UIComponents["UI Components"]
    end
    
    subgraph "Backend Services"
        SetThemeCommand["set_theme Command"]
        AppConf["AppConf Configuration"]
        WindowTheme["Window Theme Setting"]
    end
    
    TitlebarComponent -->|"Contains"| ThemeIcon
    ThemeIcon -->|"onClick → handleTheme()"| SetThemeCommand
    ThemeHook -->|"Provides theme state to"| UIComponents
    TitlebarComponent -->|"Uses"| ThemeHook
    
    SetThemeCommand -->|"Updates"| AppConf
    SetThemeCommand -->|"app.restart()"| WindowTheme
    WindowTheme -->|"onThemeChanged event"| ThemeHook
```

Sources: 
- [src/view/Titlebar.tsx:24-25]()
- [src/hooks/useTheme.tsx:1-23]()
- [src-tauri/src/core/cmd.rs:90-98]()

## Theme Configuration and Storage

Themes are stored in the application configuration managed by the `AppConf` system. When a user changes the theme, the application:

1. Updates the theme setting in configuration
2. Saves the configuration
3. Restarts the application to apply the new theme

During application initialization, the theme is applied to the window using `AppConf::get_theme(&handle)`.

```mermaid
sequenceDiagram
    participant User
    participant Titlebar as "Titlebar Component"
    participant Cmd as "Tauri Commands"
    participant AppConf as "App Configuration"
    participant App as "Application"
    
    User->>Titlebar: Click theme icon
    Titlebar->>Titlebar: handleTheme(theme)
    Titlebar->>Cmd: invoke('set_theme', { theme })
    Cmd->>AppConf: Update theme setting
    Cmd->>App: app.restart()
    App->>App: Initialize with new theme
    App->>Titlebar: Display with updated theme
```

Sources: 
- [src-tauri/src/core/cmd.rs:90-98]()
- [src-tauri/src/core/setup.rs:44]()

## Theme Switching Implementation

The theme switching UI is implemented in the `Titlebar` component. When a user clicks the theme icon, it cycles through available themes in this order: system → light → dark → system.

The theme switching logic in the Titlebar component:

```typescript
const themeIcon = useMemo(() => {
  switch (theme) {
    case 'system':
      return <ThemeSystem title="Light" action onClick={() => handleTheme('light')} />
    case 'light':
      return <ThemeLight title="Dark" action onClick={() => handleTheme('dark')} />
    case 'dark':
      return <ThemeDark title="System" action onClick={() => handleTheme('system')} />
    default:
      return <ThemeSystem title="System" action onClick={() => handleTheme('system')} />
  }
}, [theme]);
```

Sources: [src/view/Titlebar.tsx:98-109]()

The `handleTheme` function invokes the `set_theme` Tauri command:

```typescript
const handleTheme = (theme: string) => {
  invoke('set_theme', { theme });
};
```

Sources: [src/view/Titlebar.tsx:94-96]()

## Frontend Theme Integration

Frontend components access the current theme through the `useTheme` hook, which:

1. Initializes with a default theme of 'light'
2. Listens for theme changes from the Tauri window
3. Provides the current theme to React components

Here's how the hook is implemented:

```typescript
export default function useTheme() {
  const [theme, setTheme] = useState<string | null>('light');

  useEffect(() => {
    let unlisten: Function;
    (async () => {
      let win = getCurrentWindow();
      setTheme(await win.theme() || '');
      unlisten = await win.onThemeChanged(({ payload: newTheme }) => {
        setTheme(newTheme);
      });
    })()

    return () => {
      unlisten?.();
    };
  }, [])

  return theme;
}
```

Sources: [src/hooks/useTheme.tsx:4-23]()

## Backend Theme Implementation

When a theme change is requested, the backend handles it through the `set_theme` command in `cmd.rs`:

```rust
#[command]
pub fn set_theme(app: AppHandle, theme: String) {
    let conf = AppConf::load(&app).unwrap();
    conf.amend(serde_json::json!({"theme": theme}))
        .unwrap()
        .save(&app)
        .unwrap();

    app.restart();
}
```

This command:
1. Loads the current application configuration
2. Amends it with the new theme value
3. Saves the updated configuration
4. Restarts the application to apply the new theme

During application initialization, the theme is applied to the window through the setup process:

```rust
core_window = core_window
    .resizable(true)
    .inner_size(800.0, 600.0)
    .min_inner_size(300.0, 200.0)
    .theme(Some(AppConf::get_theme(&handle)));
```

Sources: 
- [src-tauri/src/core/cmd.rs:90-98]()
- [src-tauri/src/core/setup.rs:40-44]()

## CSS Implementation

The application uses CSS classes to implement theme-specific styling, particularly using the `dark:` prefix for Tailwind CSS dark mode variants. For example, in the Titlebar component:

```html
<div data-tauri-drag-region className="flex group pr-2 h-full cursor-default select-none dark:bg-app-gray-2 justify-between">
```

When the dark theme is active, the `dark:bg-app-gray-2` class applies a dark gray background to the titlebar.

Sources: [src/view/Titlebar.tsx:135-138]()

## Theme State During Runtime

The Titlebar component maintains the current theme state and synchronizes it with the backend:

1. The theme state is initialized using `useState`
2. When the component mounts, it retrieves the current theme from the app configuration
3. When the user changes the theme, it updates both the local state and the backend configuration

```typescript
const [theme, setTheme] = useState('system');

useEffect(() => {
  invoke<I.AppConf>('get_app_conf')
    .then((v) => {
      setTheme(v.theme);
      // Other state settings
    });
  // Other effect code
}, [])
```

Sources: [src/view/Titlebar.tsx:24-43]()

## Conclusion

The theming system in the ChatGPT desktop application provides a flexible way to customize the visual appearance of the application. It spans both the frontend and backend, with the frontend handling UI controls and immediate feedback, and the backend handling persistence and application-wide theme application.

The system demonstrates a clean separation of concerns between the frontend and backend, with well-defined interfaces for theme management.

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)

</details>



This page documents the third-party dependencies used by the ChatGPT desktop application. It covers both frontend dependencies (JavaScript/TypeScript packages) and backend dependencies (Rust crates), explaining their purpose and role in the system architecture.

## Frontend Dependencies

The frontend of the ChatGPT desktop application is built with React and uses various NPM packages to provide functionality.

### React Ecosystem

| Dependency | Version | Purpose |
|------------|---------|---------|
| react | ^18.3.1 | Core React library for UI components |
| react-dom | ^18.3.1 | React rendering for web browsers |
| react-router-dom | ^6.23.0 | Routing library for navigation |
| react-hotkeys-hook | ^4.5.0 | Keyboard shortcuts management |

Sources: [package.json:12-21]()

### Tauri Integration

| Dependency | Version | Purpose |
|------------|---------|---------|
| @tauri-apps/api | 2.0.0-beta.15 | JavaScript API for interacting with Tauri backend |
| @tauri-apps/plugin-os | 2.0.0-beta.7 | OS information and functionality |
| @tauri-apps/plugin-shell | 2.0.0-beta.8 | Shell command execution |

Sources: [package.json:12-21]()

### UI Utilities

| Dependency | Version | Purpose |
|------------|---------|---------|
| clsx | ^2.1.1 | Utility for constructing CSS class strings |
| lodash | ^4.17.21 | JavaScript utility library |

Sources: [package.json:12-21]()

## Backend Dependencies

The backend is built with Rust and the Tauri framework, which provides the bridge between the web-based UI and native capabilities.

### Tauri Framework

| Dependency | Version | Purpose |
|------------|---------|---------|
| tauri | 2.0.0-beta | Core Tauri framework |
| tauri-build | 2.0.0-beta | Build utilities for Tauri |
| tauri-plugin-shell | 2.0.0-beta | Shell command execution |
| tauri-plugin-dialog | 2.0.0-beta | Native dialog functionality |
| tauri-plugin-os | 2.0.0-beta.4 | OS information and functionality |

Sources: [src-tauri/Cargo.toml:13-29]()

### System Integration

| Dependency | Version | Purpose |
|------------|---------|---------|
| tokio | 1.37.0 | Asynchronous runtime for Rust |
| dark-light | 1.1.1 | System theme detection |
| semver | 1.0.23 | Semantic versioning support |

Sources: [src-tauri/Cargo.toml:13-29]()

### Utility Libraries

| Dependency | Version | Purpose |
|------------|---------|---------|
| serde | 1.* | Serialization/deserialization framework |
| serde_json | 1.* | JSON support for serde |
| once_cell | 1.19.0 | Lazy statics and initialization utilities |
| log | 0.4.21 | Logging infrastructure |
| anyhow | 1.0.83 | Error handling utilities |
| regex | 1.10.4 | Regular expression support |

Sources: [src-tauri/Cargo.toml:13-29]()

## Development Dependencies

The project uses several development dependencies for building and bundling the application.

### Frontend Development

| Dependency | Version | Purpose |
|------------|---------|---------|
| @tauri-apps/cli | 2.0.0-beta.22 | Tauri command-line interface |
| typescript | ^5.4.5 | TypeScript compiler |
| vite | ^5.2.11 | Frontend build tool and dev server |
| tailwindcss | ^3.4.3 | Utility-first CSS framework |
| postcss | ^8.4.38 | CSS transformation tool |
| autoprefixer | ^10.4.19 | PostCSS plugin for CSS compatibility |

Sources: [package.json:23-37]()

## Dependency Flow by Layer

The following diagram shows how dependencies flow between different layers of the application architecture.

```mermaid
graph TB
    subgraph "FrontendLayer"
        React["React (UI Components)"]
        TauriAPI["@tauri-apps/api"]
        TauriPluginsJS["Tauri Plugins (JS)"]
        UIUtils["UI Utilities (clsx, lodash)"]
    end
    
    subgraph "BackendLayer"
        TauriCore["tauri (Core Framework)"]
        TauriPluginsRust["Tauri Plugins (Rust)"]
        Tokio["tokio (Async Runtime)"]
        Serde["serde (Serialization)"]
        Utilities["Utility Libraries"]
    end
    
    React --> TauriAPI
    TauriAPI --> TauriCore
    TauriPluginsJS --> TauriPluginsRust
    TauriCore --> Tokio
    TauriCore --> Serde
    TauriCore --> Utilities
```

Sources: [package.json:12-21](), [src-tauri/Cargo.toml:13-29]()

## Frontend Dependencies Detail

The following diagram shows the relationships between frontend dependencies and how they interact with each other.

```mermaid
graph TD
    subgraph "ReactEcosystem"
        React["react"]
        ReactDOM["react-dom"]
        ReactRouter["react-router-dom"]
        ReactHotkeys["react-hotkeys-hook"]
    end
    
    subgraph "TauriIntegration"
        TauriAPI["@tauri-apps/api"]
        TauriOS["@tauri-apps/plugin-os"]
        TauriShell["@tauri-apps/plugin-shell"]
    end
    
    subgraph "UIUtilities"
        CLSX["clsx"]
        Lodash["lodash"]
    end
    
    React --> ReactDOM
    React --> ReactRouter
    React --> ReactHotkeys
    
    ReactDOM --> TauriAPI
    ReactRouter --> TauriAPI
    
    TauriAPI --> TauriOS
    TauriAPI --> TauriShell
```

Sources: [package.json:12-21]()

## Backend Dependencies Detail

The following diagram shows the relationships between backend dependencies and how they support the Tauri framework.

```mermaid
graph TD
    subgraph "TauriFramework"
        TauriCore["tauri"]
        TauriBuild["tauri-build"]
        TauriPluginShell["tauri-plugin-shell"]
        TauriPluginDialog["tauri-plugin-dialog"]
        TauriPluginOS["tauri-plugin-os"]
    end
    
    subgraph "SystemIntegration"
        Tokio["tokio"]
        DarkLight["dark-light"]
        Semver["semver"]
    end
    
    subgraph "UtilityLibraries"
        Serde["serde"]
        SerdeJSON["serde_json"]
        OnceCell["once_cell"]
        Log["log"]
        Anyhow["anyhow"]
        Regex["regex"]
    end
    
    TauriCore --> TauriBuild
    TauriCore --> TauriPluginShell
    TauriCore --> TauriPluginDialog
    TauriCore --> TauriPluginOS
    
    TauriCore --> Tokio
    TauriCore --> DarkLight
    
    TauriCore --> Serde
    Serde --> SerdeJSON
    TauriCore --> OnceCell
    TauriCore --> Log
    TauriCore --> Anyhow
    TauriCore --> Regex
```

Sources: [src-tauri/Cargo.toml:13-29]()

## Cross-Layer Command Flow with Dependencies

This diagram illustrates how commands flow between the frontend and backend, highlighting the dependencies involved in this process.

```mermaid
graph TB
    subgraph "UserInterfaceReact"
        ReactComponents["React Components (App.tsx, Titlebar.tsx)"]
        TauriHooks["Tauri API Hooks"]
    end
    
    subgraph "TauriBridge"
        TauriAPI["@tauri-apps/api"]
        TauriCMD["Tauri invoke() Command System"]
    end
    
    subgraph "BackendRust"
        CoreCMD["core/cmd.rs (view_reload, ask_send, set_theme)"]
        TauriPlugins["Tauri Plugins (shell, dialog, os)"]
        CoreUtils["Core Utilities (serde, tokio)"]
    end
    
    ReactComponents --> TauriHooks
    TauriHooks --> TauriAPI
    TauriAPI --> TauriCMD
    TauriCMD --> CoreCMD
    CoreCMD --> TauriPlugins
    CoreCMD --> CoreUtils
```

Sources: [package.json:12-21](), [src-tauri/Cargo.toml:13-29]()

## Build System Dependencies

This diagram shows how the build system dependencies interact to create the final application.

```mermaid
graph LR
    subgraph "ConfigFiles"
        PackageJSON["package.json"]
        TauriConfig["tauri.conf.json"]
        CargoTOML["Cargo.toml"]
    end
    
    subgraph "FrontendBuild"
        TypeScript["typescript"]
        Vite["vite"]
        TailwindCSS["tailwindcss"]
        PostCSS["postcss"]
    end
    
    subgraph "BackendBuild"
        TauriBuild["tauri-build"]
        RustCompiler["Rust Compiler"]
    end
    
    subgraph "Integration"
        TauriCLI["@tauri-apps/cli"]
    end
    
    PackageJSON --> TypeScript
    PackageJSON --> Vite
    PackageJSON --> TailwindCSS
    
    TypeScript --> Vite
    TailwindCSS --> PostCSS --> Vite
    Vite --> TauriCLI
    
    CargoTOML --> TauriBuild
    CargoTOML --> RustCompiler
    TauriBuild --> RustCompiler --> TauriCLI
    
    TauriConfig --> TauriCLI
    TauriCLI --> FinalApp["Final Application Binary"]
```

Sources: [package.json:23-37](), [src-tauri/Cargo.toml:13-14]()

## Dependencies and the Multi-Webview Architecture

This diagram illustrates how the dependencies support the multi-webview architecture of the ChatGPT desktop application.

```mermaid
graph TD
    subgraph "WebviewComponents"
        MainWebview["Main Webview (ChatGPT content)"]
        TitlebarWebview["Titlebar Webview"]
        AskWebview["Ask Webview"]
    end
    
    subgraph "ReactComponents"
        App["App.tsx"]
        Titlebar["Titlebar.tsx"]
        Ask["Ask.tsx"]
    end
    
    subgraph "TauriDependencies"
        TauriAPI["@tauri-apps/api"]
        TauriCore["tauri"]
        WindowAPI["window.rs (Window Management)"]
    end
    
    App --> MainWebview
    App --> TitlebarWebview
    App --> AskWebview
    
    Titlebar --> TitlebarWebview
    Ask --> AskWebview
    
    TauriAPI --> TauriCore
    TauriCore --> WindowAPI
    WindowAPI --> MainWebview
    WindowAPI --> TitlebarWebview
    WindowAPI --> AskWebview
```

Sources: [package.json:12-21](), [src-tauri/Cargo.toml:16-17]()

This page provides an overview of the dependencies used in the ChatGPT desktop application and how they interact with each other across the frontend and backend layers. The application leverages the Tauri framework to create a cross-platform desktop experience with a web-based UI, using React for the frontend and Rust for native capabilities.

---

# Page: Transition to Noi

# Transition to Noi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document outlines the transition from the ChatGPT Desktop Application to its successor, Noi. It covers the motivation behind the transition, the relationship between the two applications, and provides guidance for users interested in moving to the new platform. For information about the current ChatGPT desktop application architecture, see [System Architecture](#2).

## Background on the Transition

The ChatGPT Desktop Application was developed as a wrapper for OpenAI's ChatGPT service, providing desktop access across multiple platforms (Windows, macOS, and Linux). However, with OpenAI's release of official native applications for macOS (and Windows in development), the original ChatGPT Desktop Application faced a decision point about its future direction.

In response, the developer began work on Noi, positioned as a successor application with expanded capabilities beyond the original ChatGPT wrapper functionality.

```mermaid
timeline
    title "ChatGPT Desktop Application Evolution Timeline"
    section ChatGPT Desktop
        "Initial Development" : "Cross-platform wrapper"
        "v1.1.0" : "Last major version before transition"
    section Market Changes
        "OpenAI Official Apps" : "macOS version released"
        "Windows version announced" : "By OpenAI"
    section Future Direction
        "Noi Development" : "Successor application"
        "ChatGPT v2.0" : "Potential new features"
```

Sources: [README.md:15-18]()

## Relationship Between Applications

Noi is described as "a more powerful AI wrapper application" and a "successor to the ChatGPT desktop application concept." While built on the experience and knowledge gained from developing the ChatGPT Desktop Application, Noi represents an evolution rather than just an updated version.

```mermaid
graph TD
    subgraph "Application Evolution"
        ChatGPT["ChatGPT Desktop Application"]
        Noi["Noi"]
        
        ChatGPT -->|"Evolved into"| Noi
    end
    
    subgraph "Key Differences"
        Wrapper["ChatGPT-specific wrapper"]
        MultiAI["More powerful AI wrapper"]
        
        Wrapper --- ChatGPT
        MultiAI --- Noi
    end
```

Sources: [README.md:15-16]()

## Current Status of ChatGPT Desktop

The original ChatGPT Desktop Application continues to exist alongside Noi, with the following status:

- The previous major version (v1.1.0) remains available for download
- The developer is exploring differentiating features for a potential v2.0 of the ChatGPT application
- Users who prefer official solutions can use OpenAI's native applications where available

```mermaid
graph TB
    subgraph "ChatGPT Desktop Options"
        Original["ChatGPT Desktop v1.1.0"]
        Future["Potential ChatGPT Desktop v2.0"]
        Official["OpenAI Official Applications"]
        Noi["Noi (Successor Application)"]
    end
    
    User["User"] --> Original
    User --> Official
    User --> Noi
    Original -.->|"Potential upgrade path"| Future
```

Sources: [README.md:17-22]()

## Migration Considerations

Users interested in transitioning from the ChatGPT Desktop Application to Noi should consider the following:

| Consideration | Details |
|---------------|---------|
| Availability | Noi is available at https://github.com/lencx/Noi |
| Functionality | Noi offers expanded capabilities beyond just ChatGPT interaction |
| Support | The original ChatGPT Desktop Application continues to be available |
| Official Alternatives | OpenAI's native applications provide an official solution |

Sources: [README.md:15-22]()

## Technical Relationship

While specific technical details about Noi's implementation are not provided in the source materials, we can infer that Noi likely builds upon the technical foundation established with the ChatGPT Desktop Application, which includes:

```mermaid
graph TD
    subgraph "Technical Foundation"
        Tauri["Tauri Framework"]
        React["React Frontend"]
        Rust["Rust Backend"]
    end
    
    subgraph "Evolution Path"
        ChatGPT["ChatGPT Desktop App"]
        Noi["Noi Application"]
    end
    
    Tauri --> ChatGPT
    React --> ChatGPT
    Rust --> ChatGPT
    
    ChatGPT -->|"Technical knowledge &\nexperience transferred"| Noi
```

Sources: [README.md:15-16]()

## Future Development

The developer has indicated two parallel development paths:

1. Exploring differentiating features for ChatGPT Desktop v2.0
2. Continuing development of Noi as a more comprehensive AI wrapper application

As the landscape of AI applications continues to evolve, these development paths may converge or diverge based on market needs and technological advancements.

```mermaid
graph LR
    subgraph "Development Paths"
        ChatGPTv2["ChatGPT Desktop v2.0\n(Differentiating Features)"]
        NoiDev["Noi Development\n(Expanded AI Capabilities)"]
    end
    
    Developer["Developer (lencx)"] --> ChatGPTv2
    Developer --> NoiDev
    
    ChatGPTv2 -->|"May inform"| NoiDev
    NoiDev -->|"May inform"| ChatGPTv2
```

Sources: [README.md:21-22]()

## Conclusion

The transition from ChatGPT Desktop Application to Noi represents an evolution in approach to AI desktop applications. While the original application served specifically as a ChatGPT wrapper, Noi aims to provide a more comprehensive platform for AI interaction. Users interested in the expanded capabilities should explore Noi, while those preferring the focused ChatGPT experience can continue with the existing application or explore OpenAI's official solutions.

For the most current information about Noi and its capabilities, users should refer to the official repository at https://github.com/lencx/Noi.

Sources: [README.md:15-22]()