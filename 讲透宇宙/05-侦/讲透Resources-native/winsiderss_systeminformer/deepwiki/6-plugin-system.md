<!-- source: DeepWiki mcp.deepwiki.com · repo winsiderss/systeminformer · page 6 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SystemInformer/include/phplug.h](SystemInformer/include/phplug.h)
- [SystemInformer/plugin.c](SystemInformer/plugin.c)
- [plugins/DotNetTools/DotNetTools.vcxproj](plugins/DotNetTools/DotNetTools.vcxproj)
- [plugins/ExtendedNotifications/ExtendedNotifications.vcxproj](plugins/ExtendedNotifications/ExtendedNotifications.vcxproj)
- [plugins/ExtendedServices/ExtendedServices.vcxproj](plugins/ExtendedServices/ExtendedServices.vcxproj)
- [plugins/HardwareDevices/HardwareDevices.vcxproj](plugins/HardwareDevices/HardwareDevices.vcxproj)
- [plugins/NetworkTools/NetworkTools.vcxproj](plugins/NetworkTools/NetworkTools.vcxproj)
- [plugins/OnlineChecks/OnlineChecks.vcxproj](plugins/OnlineChecks/OnlineChecks.vcxproj)
- [plugins/ToolStatus/ToolStatus.vcxproj](plugins/ToolStatus/ToolStatus.vcxproj)
- [plugins/Updater/Updater.vcxproj](plugins/Updater/Updater.vcxproj)
- [plugins/UserNotes/UserNotes.vcxproj](plugins/UserNotes/UserNotes.vcxproj)
- [plugins/WindowExplorer/WindowExplorer.vcxproj](plugins/WindowExplorer/WindowExplorer.vcxproj)

</details>



The Plugin System in System Informer provides a modular, extensible framework that allows the core application to be augmented and customized through dynamically loadable plugins. This enables System Informer to support a wide variety of features—ranging from extended monitoring capabilities to UI enhancements—without modifying core binaries.

Plugins integrate with the main application through a well-defined callback mechanism, providing hooks for reacting to system events, extending menus, and contributing to the user interface and property dialogs.

## Plugin Architecture

At a high level, System Informer has a **Plugin Manager** responsible for discovery, loading, and lifetime management of plugins. Plugins are loaded as DLLs from the `plugins\` directory and registered by name in an AVL tree for quick lookup. Each plugin implements a set of callbacks (enumerated in `PH_PLUGIN_CALLBACK`) which the system invokes on various events or actions.

The core application interacts with plugins primarily through the **Callback System**, which dispatches notifications such as menu initializations, process updates, UI events, and provider changes. This enables plugins to dynamically modify menus, add UI controls, and provide custom data views.

```mermaid
graph TD
    CoreApp["Core Application"]
    PluginMgr["Plugin Manager"]
    Callbacks["Callback System"]
    PluginInterface["Plugin DLL Interface"]
    
    CoreApp --> PluginMgr
    PluginMgr -- "Loads, manages plugins" --> PluginInterface
    PluginInterface -- "Registers callbacks" --> Callbacks
    
    CoreApp -.-> Callbacks

    subgraph Plugins
        ToolStatus["ToolStatus Plugin"]
        ExtendedTools["ExtendedTools Plugin"]
        NetworkTools["NetworkTools Plugin"]
        HardwareDevices["HardwareDevices Plugin"]
        Updater["Updater Plugin"]
        ExtendedNotifications["ExtendedNotifications Plugin"]
        DotNetTools["DotNetTools Plugin"]
        UserNotes["UserNotes Plugin"]
        OnlineChecks["OnlineChecks Plugin"]
        WindowExplorer["WindowExplorer Plugin"]
        ExtendedServices["ExtendedServices Plugin"]
    end

    Callbacks -- "Invokes event callbacks" --> ToolStatus
    Callbacks -- "Invokes event callbacks" --> ExtendedTools
    Callbacks -- "Invokes event callbacks" --> NetworkTools
    Callbacks -- "Invokes event callbacks" --> HardwareDevices
    Callbacks -- "Invokes event callbacks" --> Updater
    Callbacks -- "Invokes event callbacks" --> ExtendedNotifications
    Callbacks -- "Invokes event callbacks" --> DotNetTools
    Callbacks -- "Invokes event callbacks" --> UserNotes
    Callbacks -- "Invokes event callbacks" --> OnlineChecks
    Callbacks -- "Invokes event callbacks" --> WindowExplorer
    Callbacks -- "Invokes event callbacks" --> ExtendedServices

    ToolStatus --> CoreApp
    ExtendedTools --> CoreApp
    NetworkTools --> CoreApp
    HardwareDevices --> CoreApp
    Updater --> CoreApp
```

This architecture cleanly separates concerns, enabling each plugin to focus on its domain while the core handles orchestration and integration.

Sources:  
- [SystemInformer/plugin.c:20-100]()  
- [SystemInformer/include/phplug.h:20-90]()  

## Plugin Loading and Initialization

Plugins are loaded during application startup if enabled in settings and not disabled individually. The loading process enumerates plugin DLLs from the plugins directory and invokes their load callbacks.

Control factors for plugin loading include:

- Master flag `PhPluginsEnabled` (default enabled)
- Command line argument `-noplugins` disables loading all plugins
- Per-plugin disable list configured via settings `DisabledPlugins`
- Native vs default plugins loading options

The loading sequence roughly follows:

```mermaid
flowchart TD
    Start["Application Startup"] --> CheckEnabled{"Are plugins enabled?"}
    CheckEnabled -- "No" --> SkipLoading["Skip plugin loading"]
    CheckEnabled -- "Yes" --> CmdLineCheck{"Is -noplugins command line present?"}
    CmdLineCheck -- "Yes" --> SkipLoading
    CmdLineCheck -- "No" --> LoadPlugins["Call PhLoadPlugins()"]
    LoadPlugins --> InvokeLoadCallbacks["Invoke each plugin's Load callback"]
    InvokeLoadCallbacks --> ContinueInit["Continue application initialization"]
    SkipLoading --> ContinueInit
```

This allows the application to respect user preferences and command-line flags controlling plugin activation.

Sources:  
- [SystemInformer/main.c:210-213]()  
- [SystemInformer/plugin.c:55-100]()  

## Plugin Lifecycle and Callback System

Each plugin implements a set of standardized callbacks enumerated by `PH_PLUGIN_CALLBACK`. These include lifecycle events such as:

- `PluginCallbackLoad` — Initialization when plugin is loaded, receiving optional parameters
- `PluginCallbackUnload` — Cleanup when plugin is unloading or session is ending
- `PluginCallbackShowOptions` — Display plugin options dialog
- `PluginCallbackMenuItem` — Handle menu item commands
- `PluginCallbackTreeNewMessage` — React to messages in custom tree views
- `PluginCallbackPhSvcRequest` — Handle privileged service requests
- `PluginCallbackMenuHook` — Hook menu event processing

Plugins register callback handlers at load time. The core and various subsystems dispatch events via the callback system, enabling plugins to respond dynamically to user actions, UI events, and background updates.

```mermaid
sequenceDiagram
    participant App as System Informer
    participant PM as Plugin Manager
    participant DLL as Plugin DLL
    participant CB as Callback Dispatcher

    App->>PM: Initialize Plugin System
    PM->>DLL: Load DLL, call PluginCallbackLoad
    DLL->>PM: Register callback handlers
    App->>CB: Raise event (e.g., process update)
    CB->>DLL: Invoke corresponding callback
    DLL-->>App: Return handling results or modifications
```

This flow supports decoupled extensibility while preserving thread safety and lifecycle integrity.

Sources:  
- [SystemInformer/include/phplug.h:90-102]()  
- [SystemInformer/plugin.c:50-85]()  

## Plugin Settings and Controls

Plugin enablement and behavior are controlled through application settings:

| Setting                        | Description                                                  | Default       |
|--------------------------------|--------------------------------------------------------------|---------------|
| `EnablePlugins`                | Master switch enabling or disabling all plugins              | TRUE (enabled)|
| `DisabledPlugins`              | Pipe-separated list of plugin base names to disable          | (empty)       |
| `EnablePluginsNative`          | Allows loading of native plugins (alternative loading path)  | FALSE (disabled)|
| `ShowPluginLoadErrors`         | Whether plugin load failures are shown to the user           | TRUE (enabled)|
| `EnableDefaultSafePlugins`     | Whether default safe plugins are automatically loaded         | TRUE (enabled)|

Disabled plugin lists are managed with string operations that add or remove plugin names from a pipe-separated string, ensuring dynamic control over plugin participation.

Sources:  
- [SystemInformer/plugin.c:120-210]()  

## Plugin Build System

Each plugin is developed as a Dynamic Link Library (DLL) project. The plugin source files, including C and C++ code, are compiled with the System Informer SDK headers that expose plugin interfaces and callback definitions.

The build outputs DLLs placed in the `plugins\` subdirectory of the System Informer installation, where they are discovered and loaded at runtime.

```mermaid
flowchart LR
    SourceCode["Plugin Source Code"] --> BuildSystem["Build System (MSBuild, CMake)"]
    BuildSystem --> PluginDLL["Plugin DLL (e.g. ExtendedTools.dll)"]
    PluginDLL --> PluginsDir["plugins\\ directory"]
    PluginsDir --> SystemInformer["System Informer Host"]
```

Each plugin project file (e.g., `ExtendedTools.vcxproj`, `Updater.vcxproj`) defines configurations for multiple architectures and links with dependent libraries like bcrypt or system APIs.

Sources:  
- [plugins/ExtendedTools/ExtendedTools.vcxproj:1-140]()  
- [plugins/Updater/Updater.vcxproj:1-131]()  
- [plugins/HardwareDevices/HardwareDevices.vcxproj:1-144]()  
- [plugins/ToolStatus/ToolStatus.vcxproj:1-128]()  
- [plugins/WindowExplorer/WindowExplorer.vcxproj:1-122]()  

## Built-in Plugins Overview

System Informer ships with numerous built-in plugins, each with specialized functionalities. Detailed documentation for each plugin is contained in their dedicated child pages.

- **[Plugin Architecture and Integration](#6.1)**  
  Documents core plugin registration, callback types, lifecycle management, interface exposure, and UI/menu integration mechanisms including the ToolStatus interface.

- **[ExtendedTools Plugin](#6.2)**  
  Delivers in-depth hardware and network monitoring, including disk, network, GPU, and NPU stats, ETW and WFP hooks, firewall tab, advanced graphing, SMBIOS/TPM/firmware viewers, object management, and PresentMon frame analysis.

- **[Updater Plugin](#6.3)**  
  Implements the auto-update workflow with version checks, secure download and cryptographic verification, multi-server failover logic, and a wizard-based UI for update operations.

- **[ToolStatus Plugin](#6.4)**  
  Extends the user interface with customizable toolbar, status bar, embedded search box, graph integration, taskbar progress support, and toolbar customization dialogs.

- **[ExtendedNotifications Plugin](#6.5)**  
  Adds notification filtering and event logging capabilities, with fine-grained filter management for processes, services, and devices, exposed through an options dialog.

- **[Additional Plugins](#6.6)**  
  Covers a range of other plugins including HardwareDevices (device monitoring), NetworkTools (network utilities), DotNetTools (CLR inspection), UserNotes (process annotations), OnlineChecks (VirusTotal integration), WindowExplorer, and ExtendedServices.

- **[AgentTools Plugin (MCP)](#6.7)**  
  Provides an AI agent integration layer exposing System Informer data and controls via the Model Context Protocol, with child pages documenting the action schema, tool handlers, and server/consent layer.

Sources:  
- [SystemInformer/plugin.c:70-88]()  
- [plugins/ExtendedTools/ExtendedTools.vcxproj:1-140]()  
- [plugins/Updater/Updater.vcxproj:1-131]()  
- [plugins/ToolStatus/ToolStatus.vcxproj:1-128]()  
- [plugins/ExtendedNotifications/ExtendedNotifications.vcxproj:1-82]()  
- [plugins/HardwareDevices/HardwareDevices.vcxproj:1-144]()  
- [plugins/NetworkTools/NetworkTools.vcxproj:1-115]()  

## Relationship Between Natural Language and Code Entities

To bridge conceptual understanding with code navigation, the following diagrams relate common system names to code entities.

### Diagram 1: Plugin System Core Components and Corresponding Code

```mermaid
graph TD
    "PluginManager"["Plugin Manager"] -->|"Manages plugin structs"| "PH_PLUGIN"
    "PluginManager" -->|"Calls plugin loader"| "PhLoadPlugin"
    "PhLoadPlugin" -->|"Implemented in"| "SystemInformer/plugin.c:59-90"

    "CallbackSystem" -->|"Enumerates callbacks"| "PH_PLUGIN_CALLBACK"
    "PH_PLUGIN_CALLBACK" -->|"Definition in"| "SystemInformer/include/phplug.h:90-102"

    "PluginSettings" -->|"Managed via"| "PhGetStringSetting"
    "PhGetStringSetting" -->|"Defined in"| "SystemInformer/settings.c:15-80"
```

Sources:
- [SystemInformer/plugin.c:59-90]()
- [SystemInformer/include/phplug.h:90-102]()

### Diagram 2: Example Plugin - ExtendedTools in Codebase and Build System

```mermaid
graph LR
    "ExtendedTools" -->|Project file| "plugins/ExtendedTools/ExtendedTools.vcxproj"
    "ExtendedTools" -->|Source files| "plugins/ExtendedTools/**/*.c and *.cpp"
    "BuildOutput" -->|DLL artifact| "ExtendedTools.dll"
    "ExtendedTools.dll" --|Loaded by|--> "PhLoadPlugin"
```

Sources:
- [plugins/ExtendedTools/ExtendedTools.vcxproj:1-140]()
- [SystemInformer/plugin.c:59-90]()

## Summary

The Plugin System in System Informer is a foundational extensibility mechanism enabling modular feature development without altering core application code. It is based on a centralized Plugin Manager, a rich callback interface, and an organized loading lifecycle influenced by user settings and command-line options.

Plugins extend both the user interface and underlying data providers through clear, well-documented callback points. The system ships with a comprehensive set of built-in plugins covering hardware monitoring, network tools, UI enhancements, update management, and more, each developed as isolated DLLs and integrated via the plugin framework.

For exhaustive technical details on the plugin lifecycle, callback registration, UI integration, and individual plugin internals, consult the child pages dedicated to each plugin and the overall plugin architecture.

---

# Child Page Links

- [Plugin Architecture and Integration](#6.1)  
- [ExtendedTools Plugin](#6.2)  
- [Updater Plugin](#6.3)  
- [ToolStatus Plugin](#6.4)  
- [ExtendedNotifications Plugin](#6.5)  
- [Additional Plugins](#6.6)  
- [AgentTools Plugin (MCP)](#6.7)  

---

Sources:  
- [SystemInformer/plugin.c:20-210]()  
- [SystemInformer/include/phplug.h:20-102]()  
- [SystemInformer/main.c:210-213]()  
- [plugins/ExtendedTools/ExtendedTools.vcxproj:1-140]()  
- [plugins/Updater/Updater.vcxproj:1-131]()  
- [plugins/ToolStatus/ToolStatus.vcxproj:1-128]()  
- [plugins/HardwareDevices/HardwareDevices.vcxproj:1-144]()  
- [plugins/NetworkTools/NetworkTools.vcxproj:1-115]()  
- [plugins/ExtendedNotifications/ExtendedNotifications.vcxproj:1-82]()  
- [plugins/WindowExplorer/WindowExplorer.vcxproj:1-122]()

---

