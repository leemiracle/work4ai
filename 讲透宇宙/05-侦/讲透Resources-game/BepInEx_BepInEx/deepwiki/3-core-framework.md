<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · page 3 Core Framework · fetched 2026-11-16 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/BepInEx.Core.csproj](BepInEx.Core/BepInEx.Core.csproj)
- [BepInEx.Core/Bootstrap/TypeLoader.cs](BepInEx.Core/Bootstrap/TypeLoader.cs)
- [BepInEx.Core/Utility.cs](BepInEx.Core/Utility.cs)
- [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj](BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj)
- [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs](BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs)
- [README.md](README.md)

</details>



The Core Framework is the foundational system of BepInEx that provides the essential infrastructure for plugin loading, execution, and management. It handles plugin discovery, dependency resolution, assembly patching, configuration management, and logging across different runtime environments.

This page focuses on the internal architecture and components of the Core Framework itself. For information about creating plugins that use this framework, see [Creating Your First Plugin](#2.3). For details on the preloader system that prepares the environment for the core framework, see [Preloader System](#5.1).

## Framework Architecture

The Core Framework is composed of several interconnected systems that work together to provide the foundation for BepInEx's plugin ecosystem. The diagrams below illustrate the main components, class relationships, and workflow methods of the Core Framework.

### Core Component Class Structure

```mermaid
classDiagram
    class BaseChainloader {
        +Dictionary~string, PluginInfo~ Plugins
        +Initialize()
        +DiscoverPlugins()
        +ModifyLoadOrder()
        +Execute()
        +LoadPlugins()
    }
    
    class TypeLoader {
        +FindPluginTypes()
        +LoadAssemblyCache()
        +SaveAssemblyCache()
    }
    
    class PluginInfo {
        +BepInPlugin Metadata
        +IEnumerable~BepInProcess~ Processes
        +IEnumerable~BepInDependency~ Dependencies
        +IEnumerable~BepInIncompatibility~ Incompatibilities
        +string Location
        +object Instance
    }
    
    class BepInPlugin {
        +string GUID
        +string Name
        +Version Version
    }
    
    class ConfigFile {
        +CoreConfig
        +Bind()
        +Save()
    }
    
    class Logger {
        +LogSources
        +LogListeners
        +Log()
        +CreateLogSource()
    }
    
    class AssemblyPatcher {
        +LoadAssemblyDirectories()
        +AddPatchersFromDirectory()
        +PatchAndLoad()
    }
    
    BaseChainloader --> PluginInfo : "manages"
    BaseChainloader --> TypeLoader : "uses"
    PluginInfo --> BepInPlugin : "contains"
    BaseChainloader --> ConfigFile : "uses"
    BaseChainloader --> Logger : "uses"
    AssemblyPatcher --> TypeLoader : "uses"
```

Sources: `BepInEx.Core/Bootstrap/BaseChainloader.cs:1-498]`, `[BepInEx.Core/Bootstrap/TypeLoader.cs:52-184]`, `[BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:21-181]`

### Framework Execution Pipeline and Code Entities

```mermaid
flowchart TD
    subgraph "PreloadPhase"
        AssemblyPatcher["AssemblyPatcher.AddPatchersFromDirectory()"] --> TypeLoaderFind["TypeLoader.FindPluginTypes()"]
    end
    subgraph "BootstrapPhase"
        BaseChainloader["BaseChainloader.Initialize()"] --> Discover["BaseChainloader.DiscoverPlugins()"]
        Discover --> Sort["Utility.TopologicalSort()"]
        Sort --> Load["BaseChainloader.LoadPlugins()"]
    end
    subgraph "Infrastructure"
        Config["ConfigFile.Bind()"]
        Log["Logger.CreateLogSource()"]
    end
```

Sources: `[BepInEx.Core/Bootstrap/TypeLoader.cs:128-184]`, `[BepInEx.Core/Utility.cs:130-171]`, `[BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:131-181]`

The Core Framework consists of several key components:

1.  **`BaseChainloader`**: The central component responsible for plugin discovery, dependency resolution, and loading [BepInEx.Core/Bootstrap/BaseChainloader.cs:1-50]().
2.  **`TypeLoader`**: Handles the discovery and loading of plugin types from assemblies, utilizing metadata caching [BepInEx.Core/Bootstrap/TypeLoader.cs:52-184]().
3.  **`AssemblyPatcher`**: Handles assembly patching and modification before loading using Mono.Cecil [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:21-181]().
4.  **`ConfigFile`**: Provides configuration management for BepInEx and plugins.
5.  **`Logger`**: Provides a centralized logging system and manual log sources.

## Plugin System

The BepInEx Plugin System defines how plugins are structured, discovered, and loaded into the game environment. It provides necessary metadata attributes (`BepInPlugin`, `BepInProcess`, `BepInDependency`, `BepInIncompatibility`) for developers to create modular extensions and handle strict dependency graphs.

For complete details on plugin definition, attributes, discovery rules, and metadata structures, see [Plugin System](#3.1).

Sources: `[BepInEx.Core/Bootstrap/TypeLoader.cs:52-184]()`

## Chainloader and Bootstrap

The `BaseChainloader` is the core component responsible for orchestrating the entire plugin loading process. It utilizes `TypeLoader` to scan assemblies via Mono.Cecil, sorts dependencies topologically using `Utility.TopologicalSort`, and loads plugins into memory during the bootstrap phase.

For deep technical details on the bootstrap pipeline, assembly scanning, and caching mechanisms, see [Chainloader and Bootstrap](#3.2).

Sources: `[BepInEx.Core/Bootstrap/TypeLoader.cs:128-184]`, `[BepInEx.Core/Utility.cs:130-171]`

## Assembly Patching

The Assembly Patching system manages `AssemblyPatcher` and patcher plugins (`BasePatcher`) to modify target managed assemblies before they are loaded into the runtime application context. This enables runtime hooking, instrumentation, and core game patching via attributes like `TargetAssemblyAttribute` and `TargetTypeAttribute`.

For detailed information on patcher discovery, execution order, and patching rules, see [Assembly Patching](#3.3).

Sources: `[BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:21-181]()`

## Configuration System

The BepInEx Configuration System provides a standardized way for both the BepInEx framework and individual plugins to manage settings and preferences through `ConfigFile` and `ConfigEntry<T>`. It handles persistence, parsing, and reactive setting bindings.

For comprehensive configuration guides and API usage, see [Configuration System](#3.4).

Sources: `[BepInEx.Core/Configuration/ConfigFile.cs:1-100]()`

## Logging System

The Logging System provides a unified interface for BepInEx and its plugins to output messages, warnings, and errors via `ManualLogSource` and `Logger`. It supports multiple log levels (`LogLevel`) and fans out log messages to registered log listeners and sinks.

For implementation details on log sources, listeners, and sinks, see [Logging System](#3.5).

Sources: `[BepInEx.Core/Logging/Logger.cs:1-100]()`

## Summary

The Core Framework is the foundation of BepInEx, providing essential infrastructure for plugin loading, dependency resolution, assembly patching, configuration management, and logging. It consists of several interconnected components that work together to create a robust modding framework.

The main components of the Core Framework are:

-   **`BaseChainloader`**: Central component for plugin management.
-   **`TypeLoader`**: Handles type discovery, assembly analysis, and caching.
-   **`AssemblyPatcher`**: Handles pre-load assembly modifications.
-   **`ConfigFile`**: Provides configuration management.
-   **`Logger`**: Provides a centralized logging system.

Together, these components form a cohesive framework that enables the development and execution of plugins across different runtime environments.

Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:1-50]`, `[BepInEx.Core/Bootstrap/TypeLoader.cs:52-184]`, `[BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:21-181]`

---

