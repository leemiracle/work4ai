<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/BepInEx.Core.csproj](BepInEx.Core/BepInEx.Core.csproj)
- [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj](BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj)
- [BepInEx.sln](BepInEx.sln)
- [README.md](README.md)

</details>



BepInEx is a plugin and modding framework for Unity Mono, Unity IL2CPP, and .NET Framework/Core games. The framework injects into the target process, patches assemblies, and loads user plugins without modifying the original game files.

This document provides a high-level overview of BepInEx's architecture, components, and execution model. For detailed architectural layers, see [Architecture Overview](#1.1). For platform-specific details, see [Supported Platforms](#1.2). For project organization, see [Project Structure](#1.3).

Sources: [README.md:5-26](), [BepInEx.sln:1-171]()

## What is BepInEx?

BepInEx (Bepis Injector Extensible) is a modding framework that enables runtime modification of game behavior through a plugin system. The framework uses native code injection (via UnityDoorstop for Unity games) or launcher executables (for .NET games) to initialize before the target application's main code executes [README.md:15-16]().

Core capabilities:
- Cross-platform support: Windows, Linux, macOS (platform-dependent by runtime) [README.md:19-26]()
- Multiple runtime targets: Unity Mono, Unity IL2CPP, .NET Framework, .NET Core/CoreCLR [README.md:15]()
- Plugin lifecycle management with dependency resolution and version handling [BepInEx.Core/BepInEx.Core.csproj:1-14]()
- Per-plugin configuration using INI-style `ConfigFile` [README.md:15-69]()
- Centralized logging through `ManualLogSource` and listeners [README.md:15-69]()
- Pre-load assembly patching via `AssemblyPatcher` system [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:1-15]()
- Interoperability with other modding frameworks through plugin loaders [README.md:43-56]()

Sources: [README.md:15-56](), [BepInEx.Core/BepInEx.Core.csproj:1-14](), [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:1-15]()

## Architecture Overview

BepInEx uses a layered architecture with clear separation between injection, initialization, core services, and runtime-specific implementations. All runtime targets share the same `BepInEx.Core` and `BepInEx.Preloader.Core` libraries [BepInEx.Core/BepInEx.Core.csproj:1-4](), [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:1-5]().

```mermaid
graph TB
    subgraph EntryPoints["Entry Point Layer"]
        Doorstop["UnityDoorstop"]
        NetLauncher["BepInEx.NET.Framework.Launcher"]
    end
    
    subgraph PreloaderLayer["Preloader Layer"]
        MonoPreloader["BepInEx.Unity.Mono.Preloader"]
        IL2CPPPreloader["BepInEx.Unity.IL2CPP"]
        NetFrameworkPreloader["BepInEx.NET.Framework.Launcher"]
        NetCorePreloader["BepInEx.NET.CoreCLR"]
        PreloaderCore["BepInEx.Preloader.Core"]
    end
    
    subgraph CoreLayer["Core Framework Layer"]
        Core["BepInEx.Core"]
        BaseChainloader["BaseChainloader"]
        TypeLoader["TypeLoader"]
        AssemblyPatcher["AssemblyPatcher"]
    end
    
    subgraph RuntimeLayer["Runtime Adapter Layer"]
        UnityMono["BepInEx.Unity.Mono"]
        UnityIL2CPP["BepInEx.Unity.IL2CPP"]
        NetFramework["BepInEx.NET.Common"]
        NetCore["BepInEx.NET.CoreCLR"]
    end
    
    subgraph UserLayer["User Content Layer"]
        Plugins["UserPlugins"]
        Patchers["PatcherPlugins"]
    end
    
    Doorstop --> MonoPreloader
    Doorstop --> IL2CPPPreloader
    NetLauncher --> NetFrameworkPreloader
    NetLauncher --> NetCorePreloader
    
    MonoPreloader --> PreloaderCore
    IL2CPPPreloader --> PreloaderCore
    NetFrameworkPreloader --> PreloaderCore
    NetCorePreloader --> PreloaderCore
    
    PreloaderCore --> Core
    PreloaderCore --> AssemblyPatcher
    
    Core --> BaseChainloader
    Core --> TypeLoader
    
    BaseChainloader --> UnityMono
    BaseChainloader --> UnityIL2CPP
    BaseChainloader --> NetFramework
    BaseChainloader --> NetCore
    
    UnityMono --> Plugins
    UnityIL2CPP --> Plugins
    NetFramework --> Plugins
    NetCore --> Plugins
    
    AssemblyPatcher --> Patchers
```

**Diagram: BepInEx Layered Architecture with Project Names**

The architecture consists of four primary layers:
1. **Entry Point Layer** — Native injection (UnityDoorstop) or launcher executables initiate BepInEx loading [README.md:60]()
2. **Preloader Layer** — Runtime-specific preloaders converge to `BepInEx.Preloader.Core` for shared initialization logic [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:1-5]()
3. **Core Framework Layer** — `BepInEx.Core` provides cross-platform plugin infrastructure, with `BaseChainloader` orchestrating plugin loading and `TypeLoader` handling assembly scanning [BepInEx.Core/BepInEx.Core.csproj:1-8]()
4. **Runtime Adapter Layer** — Platform-specific implementations adapt the core framework to each runtime environment [BepInEx.sln:6-43]()

For details, see [Architecture Overview](#1.1).

Sources: [BepInEx.sln:6-43](), [README.md:15-17](), [BepInEx.Core/BepInEx.Core.csproj:1-29](), [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:1-15]()

## Execution Flow

BepInEx follows a multi-stage initialization pipeline from process injection through plugin execution. The sequence converges at the `BepInEx.Preloader.Core` layer [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:1-5]().

```mermaid
sequenceDiagram
    participant GameProcess as "GameProcess"
    participant EntryPoint as "EntryPoint"
    participant Preloader as "BepInEx.Preloader.Core"
    participant AssemblyPatcher as "AssemblyPatcher"
    participant TypeLoader as "TypeLoader"
    participant BaseChainloader as "BaseChainloader"
    participant PluginInstance as "PluginInstance"
    
    GameProcess->>EntryPoint: "Process starts"
    EntryPoint->>Preloader: "Inject BepInEx"
    
    Note over Preloader: "Initialize Paths, Setup Logging, Detect Platform"
    
    Preloader->>AssemblyPatcher: "Load patcher plugins"
    AssemblyPatcher->>TypeLoader: "Scan patchers directory"
    TypeLoader-->>AssemblyPatcher: "Cached metadata or fresh scan"
    
    Note over AssemblyPatcher: "Execute patchers and modify game assemblies"
    
    alt IL2CPP Runtime
        Note over Preloader: "Generate IL2CPP interop using Cpp2IL & Il2CppInterop"
    end
    
    Preloader->>BaseChainloader: "Initialize chainloader"
    BaseChainloader->>TypeLoader: "Scan plugins directory"
    TypeLoader-->>BaseChainloader: "Plugin metadata (cached)"
    
    Note over BaseChainloader: "Filter by GUID/Version and validate dependencies"
    Note over BaseChainloader: "Topological sort by dependencies"
    
    loop For each plugin (dependency order)
        BaseChainloader->>PluginInstance: "Load assembly and instantiate"
    end
```

**Diagram: BepInEx Initialization and Plugin Loading Sequence**

Key stages include process injection, environment setup via the preloader, assembly patching, plugin discovery via `TypeLoader`, topological sort dependency resolution in `BaseChainloader`, and final plugin instantiation [BepInEx.Core/BepInEx.Core.csproj:1-14](), [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:1-15]().

Sources: [README.md:60-69](), [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:1-15]()

## Supported Platforms

BepInEx supports multiple platforms and runtime environments, ranging from Unity Mono and IL2CPP to standard .NET applications [README.md:15-26](). 

For specific platform compatibility charts and implementation details, see [Supported Platforms](#1.2) and the individual runtime pages ([Unity Mono](#4.1), [Unity IL2CPP](#4.2), [.NET Framework](#4.3), [.NET Core](#4.4)).

Sources: [README.md:19-26]()

## Plugin System Components

The plugin system provides infrastructure for plugin discovery, metadata handling, dependency resolution, and lifecycle management [BepInEx.Core/BepInEx.Core.csproj:1-14]().

```mermaid
classDiagram
    class BaseChainloader {
        +Dictionary~string,PluginInfo~ PluginInfos
        +void Initialize()
        +List~PluginInfo~ Discover(string directory)
        +List~PluginInfo~ ModifyLoadOrder()
        +void Execute()
    }
    
    class TypeLoader {
        +Dictionary~string,CachedAssembly~ LoadAssemblyCache(string cachePath)
        +Dictionary~string,CachedAssembly~ ScanDirectory(string path)
    }
    
    class PluginInfo {
        +BepInPlugin Metadata
        +IEnumerable~BepInProcess~ Processes
        +IEnumerable~BepInDependency~ Dependencies
        +IEnumerable~BepInIncompatibility~ Incompatibilities
        +string Location
        +object Instance
    }
    
    class BaseUnityPlugin {
        +ManualLogSource Logger
        +ConfigFile Config
        +PluginInfo Info
    }
    
    class BasePlugin {
        +ManualLogSource Log
        +ConfigFile Config
        +virtual void Load()
    }
    
    class BepInPlugin {
        +string GUID
        +string Name
        +string Version
    }
    
    class BepInDependency {
        +string DependencyGUID
        +DependencyFlags Flags
    }
    
    BaseChainloader --> TypeLoader : "uses for scanning"
    BaseChainloader --> PluginInfo : "manages collection"
    PluginInfo --> BepInPlugin : "metadata"
    PluginInfo --> BepInDependency : "dependencies"
    PluginInfo --> BaseUnityPlugin : "instance Unity"
    PluginInfo --> BasePlugin : "instance .NET"
```

**Diagram: Plugin System Class Structure (Code Entity Space)**

| Component | Purpose |
|-----------|---------|
| `BaseChainloader` | Orchestrates plugin discovery, dependency resolution, and loading sequence |
| `TypeLoader` | Scans assemblies, extracts metadata, manages assembly caches for performance |
| `PluginInfo` | Stores plugin metadata (GUID, version, dependencies, incompatibilities) |
| `BaseUnityPlugin` | Base class for Unity Mono/IL2CPP plugins (`MonoBehaviour`) |
| `BasePlugin` | Base class for .NET Framework/Core plugins |
| `BepInPlugin` | Attribute marking plugin classes with GUID, name, and version |
| `BepInDependency` | Attribute declaring hard/soft dependencies on other plugins |

For detailed plugin system documentation, see [Plugin System](#3.1) and [Chainloader and Bootstrap](#3.2).

Sources: [BepInEx.Core/BepInEx.Core.csproj:1-29](), [BepInEx.sln:6-20]()

## Project Structure & Dependencies

BepInEx is organized into a modular solution structure separating core logic, preloader components, and platform-specific runtime adapters [BepInEx.sln:1-171](). 

For a comprehensive solution breakdown and project organization details, see [Project Structure](#1.3).

Sources: [BepInEx.sln:1-171](), [README.md:58-69]()

## Getting Started

To start using BepInEx:
1. See [Installation](#2.1) for setting up BepInEx in a target game environment.
2. See [Configuration](#2.2) for managing configuration options and paths.
3. See [Creating Your First Plugin](#2.3) for writing a basic plugin.

Sources: [README.md:29-40]()

---

