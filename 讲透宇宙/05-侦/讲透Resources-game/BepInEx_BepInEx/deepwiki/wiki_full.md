# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/BepInEx.Core.csproj](BepInEx.Core/BepInEx.Core.csproj)
- [BepInEx.Core/Bootstrap/BaseChainloader.cs](BepInEx.Core/Bootstrap/BaseChainloader.cs)
- [BepInEx.Core/Contract/PluginInfo.cs](BepInEx.Core/Contract/PluginInfo.cs)
- [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj](BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj)
- [README.md](README.md)
- [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs](Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs)
- [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs](Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs)
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs](Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs)

</details>



This page provides a comprehensive technical overview of BepInEx's architectural design, explaining how the framework's layers interact to enable plugin and modding functionality across Unity Mono, Unity IL2CPP, .NET Framework, and .NET Core. For platform-specific details, see Supported Platforms. For plugin development, see Plugin System.

Sources:
- [README.md:15-18]()

## Layered Architecture

BepInEx employs a modular four-layer architecture that separates native process injection, environment initialization, core framework services, and runtime-specific adapters.

### High-Level System Layers and Code Entity Mapping

The following diagram associates high-level architectural layers and components directly with their corresponding code entities, files, and classes in the codebase.

```mermaid
graph TB
    subgraph Layer1["Layer 1: Entry Points"]
        Doorstop["UnityDoorstop<br/>(Native Injection)"]
        NETLauncher["NetPreloader<br/>Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs"]
    end
    
    subgraph Layer2["Layer 2: Preloader"]
        UnityMonoPreloader["UnityPreloader.Run()<br/>Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs"]
        IL2CPPPreloader["Preloader.Run()<br/>Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs"]
        NETFrameworkPreloader["NetPreloader.Start()<br/>Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs"]
        NETCorePreloader["NetCorePreloader.Start()<br/>Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs"]
    end
    
    subgraph Layer3["Layer 3: Core Framework"]
        BaseChainloader["BaseChainloader~TPlugin~<br/>BepInEx.Core/Bootstrap/BaseChainloader.cs"]
        TypeLoader["TypeLoader<br/>BepInEx.Core/Bootstrap/TypeLoader.cs"]
        AssemblyPatcher["AssemblyPatcher<br/>BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs"]
        PluginInfo["PluginInfo<br/>BepInEx.Core/Contract/PluginInfo.cs"]
    end
    
    subgraph Layer4["Layer 4: Runtime Adapters"]
        CoreLib["BepInEx.Core<br/>BepInEx.Core/BepInEx.Core.csproj"]
        PreloaderLib["BepInEx.Preloader.Core<br/>BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj"]
    end
    
    Doorstop --> UnityMonoPreloader
    Doorstop --> IL2CPPPreloader
    NETLauncher --> NETFrameworkPreloader
    NETLauncher --> NETCorePreloader
    
    UnityMonoPreloader --> AssemblyPatcher
    IL2CPPPreloader --> AssemblyPatcher
    NETFrameworkPreloader --> AssemblyPatcher
    NETCorePreloader --> AssemblyPatcher
    
    AssemblyPatcher --> BaseChainloader
    BaseChainloader --> TypeLoader
    BaseChainloader --> PluginInfo
    
    BaseChainloader --> CoreLib
    AssemblyPatcher --> PreloaderLib
```
Sources:
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:38-96]()
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:25-88]()
- [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs:41-157]()
- [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs:19-74]()
- [BepInEx.Core/Bootstrap/BaseChainloader.cs:15-161]()
- [BepInEx.Core/Contract/PluginInfo.cs:13-48]()

### Project Structure and Dependencies

| Project | Target Frameworks | Purpose | Source Reference |
|---------|------------------|---------|------------------|
| `BepInEx.Core` | `net35`, `netstandard2.0` | Core plugin system, configuration, logging, utilities | [BepInEx.Core/BepInEx.Core.csproj:1-8]() |
| `BepInEx.Preloader.Core` | `net35`, `netstandard2.0` | Early initialization, assembly patching, patcher loader | [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:1-8]() |
| `BepInEx.Unity.Mono.Preloader` | `net35`, `netstandard2.0` | Unity Mono preloader execution | [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:1-152]() |
| `BepInEx.Unity.IL2CPP` | `net6.0` | Unity IL2CPP runtime adapter & integration | [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:1-106]() |
| `BepInEx.NET.Framework.Launcher` | `net40`, `net452` | .NET Framework entry point and preloader | [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs:1-192]() |
| `BepInEx.NET.CoreCLR` | `netcoreapp3.1`, `net6.0` | .NET Core/CoreCLR runtime adapter | [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs:1-77]() |

Sources:
- [BepInEx.Core/BepInEx.Core.csproj:1-8]()
- [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:1-8]()
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:38-96]()
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:25-88]()
- [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs:41-157]()
- [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs:19-74]()

---

## Plugin Loading Pipeline

The bootstrap and loading sequence coordinates discovery, assembly patching, dependency ordering, and plugin instantiation.

### Pipeline Execution Flow and Code Entities

```mermaid
sequenceDiagram
    participant Entry as "Entry Point / Doorstop"
    participant Preloader as "UnityPreloader.Run()<br/>UnityPreloader.cs"
    participant Patcher as "AssemblyPatcher<br/>AssemblyPatcher.cs"
    participant Chainloader as "BaseChainloader~TPlugin~<br/>BaseChainloader.cs"
    participant TypeLoader as "TypeLoader<br/>TypeLoader.cs"
    participant PluginInst as "Plugin Instance<br/>PluginInfo.cs"
    
    Entry->>Preloader: Run() / Start()
    Note over Preloader: Initialize HarmonyBackendFix,<br/>ConsoleManager, Paths
    Preloader->>Patcher: new AssemblyPatcher(...)
    Patcher->>Patcher: AddPatchersFromDirectory()
    Patcher->>Patcher: PatchAndLoad()
    Preloader->>Chainloader: Initialize()
    Chainloader->>TypeLoader: FindPluginTypes()
    TypeLoader-->>Chainloader: Plugin metadata dictionary
    Note over Chainloader: ModifyLoadOrder()<br/>Topological sort by dependencies
    loop For each resolved plugin
        Chainloader->>PluginInst: Assembly.LoadFrom() & Instantiate
        PluginInst-->>Chainloader: Instance created
        Chainloader->>Chainloader: Fire PluginLoaded event
    end
    Chainloader->>Chainloader: Fire Finished event
```
Sources:
- [BepInEx.Core/Bootstrap/BaseChainloader.cs:139-161]()
- [BepInEx.Core/Bootstrap/TypeLoader.cs:128-184]()
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:38-96]()
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:25-88]()

### Bootstrap Process Steps

1. **Native Injection / Entry Point**: Doorstop or `.NET Launcher` executes the preloader entry point (`UnityPreloader.Run()` [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:38-96](), `Preloader.Run()` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:25-88](), `NetPreloader.Start()` [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs:41-157](), or `NetCorePreloader.Start()` [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs:19-74]()).
2. **Preloader Setup**: Initializes logging listeners (`PreloaderConsoleListener`, `DiskLogListener`), sets game executable paths via `Paths.SetExecutablePath()`, and configures backend fixes like `HarmonyBackendFix.Initialize()` [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:42]().
3. **Assembly Patching**: Instantiates `AssemblyPatcher`, loads patcher plugins from `BepInEx/patchers`, and patches game assemblies in-memory or on disk prior to execution [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:77-91](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:68-79]().
4. **Chainloader Initialization**: Instantiates the runtime-specific chainloader (inheriting from `BaseChainloader<TPlugin>`) [BepInEx.Core/Bootstrap/BaseChainloader.cs:15-161](), setting up loggers and creating plugin directories.
5. **Plugin Discovery & Resolution**: Uses `TypeLoader` to scan assemblies, extracting metadata into `PluginInfo` objects [BepInEx.Core/Contract/PluginInfo.cs:13-48](), checking GUID uniqueness, target BepInEx versions [BepInEx.Core/Bootstrap/BaseChainloader.cs:102-110](), and sorting via dependency graphs.
6. **Instantiation & Event Dispatch**: Loads assemblies, runs module initializers, instantiates plugins, and triggers `PluginLoaded` and `Finished` events [BepInEx.Core/Bootstrap/BaseChainloader.cs:131-137]().

Sources:
- [BepInEx.Core/Bootstrap/BaseChainloader.cs:15-161]()
- [BepInEx.Core/Bootstrap/TypeLoader.cs:128-184]()
- [BepInEx.Core/Contract/PluginInfo.cs:13-48]()
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:38-96]()
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:25-88]()

---

## Core Components and Class Relationships

The core framework classes manage plugin lifecycles, metadata caching, and assembly patching.

```mermaid
classDiagram
    class BaseChainloader~TPlugin~ {
        +Dictionary~string,PluginInfo~ Plugins
        +List~string~ DependencyErrors
        +Initialize(gameExePath)
        +ToPluginInfo(typeDefinition, assemblyLocation)$ PluginInfo
        #HasBepinPlugins(assemblyDefinition)$ bool
        #PluginTargetsWrongBepin(pluginInfo)$ bool
    }
    
    class TypeLoader {
        +HashSet~string~ SearchDirectories$
        +FindPluginTypes~T~(directory, typeSelector, assemblyFilter, cacheName)$ Dictionary
    }
    
    class PluginInfo {
        +BepInPlugin Metadata
        +IEnumerable~BepInProcess~ Processes
        +IEnumerable~BepInDependency~ Dependencies
        +IEnumerable~BepInIncompatibility~ Incompatibilities
        +string Location
        +object Instance
        +string TypeName
        +Save(BinaryWriter)
        +Load(BinaryReader)
    }
    
    class AssemblyPatcher {
        +PatcherContext PatcherContext
        +AddPatchersFromDirectory(string)
        +LoadAssemblyDirectories(IEnumerable~string~)
        +PatchAndLoad()
    }
    
    BaseChainloader --> TypeLoader : "scans types via"
    BaseChainloader --> PluginInfo : "creates/manages"
    AssemblyPatcher --> TypeLoader : "loads assemblies"
    PluginInfo ..|> ICacheable : "implements cache serialization"
```
Sources:
- [BepInEx.Core/Bootstrap/BaseChainloader.cs:15-122]()
- [BepInEx.Core/Contract/PluginInfo.cs:13-117]()

### Component Responsibilities

- **`BaseChainloader<TPlugin>`**: Validates plugin metadata (`ToPluginInfo`) [BepInEx.Core/Bootstrap/BaseChainloader.cs:28-90](), checks target BepInEx compatibility (`PluginTargetsWrongBepin`) [BepInEx.Core/Bootstrap/BaseChainloader.cs:102-110](), and coordinates loading.
- **`PluginInfo`**: Implements `ICacheable` to serialize/deserialize metadata cache entries [BepInEx.Core/Contract/PluginInfo.cs:50-113]().
- **`AssemblyPatcher`**: Manages patcher loading and execution across platforms [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:77-91](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:68-79]().

Sources:
- [BepInEx.Core/Bootstrap/BaseChainloader.cs:28-110]()
- [BepInEx.Core/Contract/PluginInfo.cs:50-113]()

---

## Summary

BepInEx's architecture maintains strict separation between native entry points, platform preloader implementations, core orchestration (`BaseChainloader`, `TypeLoader`, `AssemblyPatcher`), and runtime adapters. This enables robust and extensible modding support across Unity Mono, Unity IL2CPP, .NET Framework, and .NET Core environments.

Sources:
- [README.md:15-25]()
- [BepInEx.Core/Bootstrap/BaseChainloader.cs:15-161]()

---

# Page: Supported Platforms

# Supported Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/BepInEx.Core.csproj](BepInEx.Core/BepInEx.Core.csproj)
- [BepInEx.Preloader.Core/AssemblyBuildInfo.cs](BepInEx.Preloader.Core/AssemblyBuildInfo.cs)
- [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj](BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj)
- [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs](BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs)
- [BepInEx.Preloader.Core/PlatformUtils.cs](BepInEx.Preloader.Core/PlatformUtils.cs)
- [README.md](README.md)

</details>



This page documents all runtime environments, operating systems, and architectures that BepInEx supports. It provides a comprehensive overview of platform compatibility, stability status, platform detection routines, and runtime environment specifications.

For detailed implementation information about specific runtime environments, see [Unity Mono](#4.1), [Unity IL2CPP](#4.2), [.NET Framework](#4.3), and [.NET Core](#4.4). For information about the overall architecture, see [Architecture Overview](#1.1).

## Runtime Environments & Target Frameworks

BepInEx targets four distinct runtime environments, compiled against specific target frameworks defined in core project configuration files such as `BepInEx.Core.csproj` and `BepInEx.Preloader.Core.csproj`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Core["BepInEx.Core<br/>Target: net35/netstandard2.0"]
        PreloaderCore["BepInEx.Preloader.Core<br/>Target: net35/netstandard2.0"]
        PlatformUtils["BepInEx.Preloader.Core.PlatformUtils<br/>SetPlatform()"]
        AssemblyBuildInfo["BepInEx.Preloader.Core.AssemblyBuildInfo<br/>DetermineInfo()"]
    end

    subgraph "Runtime Environment Space"
        UnityMono["Unity Mono Runtime<br/>Target: net35/netstandard2.0<br/>Status: Stable"]
        UnityIL2CPP["Unity IL2CPP Runtime<br/>Target: net6.0<br/>Status: Beta"]
        NETFramework[".NET Framework Runtime<br/>Target: net40/net452<br/>Status: Beta"]
        NETCore[".NET Core Runtime<br/>Target: netcoreapp3.1/net6.0<br/>Status: Beta"]
    end

    Core --> UnityMono
    PreloaderCore --> PlatformUtils
    PlatformUtils --> AssemblyBuildInfo
    UnityMono --> UnityMonoGames["Unity Games<br/>Mono scripting backend"]
    UnityIL2CPP --> UnityIL2CPPGames["Unity Games<br/>IL2CPP scripting backend"]
    NETFramework --> NETFrameworkGames[".NET Framework Games<br/>XNA, FNA, MonoGame"]
    NETCore --> NETCoreGames[".NET Core Games<br/>Modern .NET applications"]
```

Sources: [README.md:15-26](), [BepInEx.Core/BepInEx.Core.csproj:4](), [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:4](), [BepInEx.Preloader.Core/PlatformUtils.cs:40-136](), [BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71-150]()

## Platform Compatibility Matrix

The following table details exact platform support for each runtime environment as defined by the project compatibility chart:

| Runtime Environment | Windows | Linux | macOS | ARM | Stability | Notes |
|---------------------|---------|-------|-------|-----|-----------|-------|
| **Unity Mono** | ✔️ x86/x64 | ✔️ x86/x64 | ✔️ x64 | N/A | **Stable** | Broadest platform support |
| **Unity IL2CPP** | ✔️ x86/x64 | ✔️ x64 | ❌ | ❌ | Beta | Requires bundled .NET 6.0 runtime |
| **.NET Framework** | ✔️ x86 | Mono | Mono | N/A | Beta | Windows-native, others via Mono compatibility |
| **.NET Core** | ✔️ x64 | ✔️ x64 | N/A | N/A | Beta | Modern .NET, cross-platform |

Sources: [README.md:19-26]()

## Platform Detection and Assembly Inspection

BepInEx performs runtime platform detection and assembly inspection using dedicated preloader utilities. `PlatformUtils` determines OS versions (including Windows registry checks via `RtlGetVersion()`, Wine version detection, and POSIX `uname` calls), while `AssemblyBuildInfo` analyzes target runtimes and target framework attributes of loaded assemblies.

```mermaid
graph LR
    subgraph "Platform Detection Flow"
        Env["Environment.OSVersion"] --> PU["BepInEx.Preloader.Core.PlatformUtils.SetPlatform()"]
        PU --> Win["Windows / RtlGetVersion() / Wine"]
        PU --> Lin["Linux / uname_linux()"]
        PU --> Mac["macOS / uname_osx()"]
        PU --> Arch["Determine Architecture / Is64Bit"]
    end

    subgraph "Assembly Analysis"
        AD["AssemblyDefinition"] --> ABI["BepInEx.Preloader.Core.AssemblyBuildInfo.DetermineInfo()"]
        ABI --> RT["TargetRuntime / TargetFrameworkAttribute"]
        ABI --> ArchCheck["Module.Architecture & Attributes"]
    end
```

Sources: [BepInEx.Preloader.Core/PlatformUtils.cs:40-136](), [BepInEx.Preloader.Core/AssemblyBuildInfo.cs:25-149]()

## Target Framework Details

Each BepInEx component targets specific .NET frameworks to match the runtime capabilities of the host applications:

| BepInEx Component | Target Frameworks | Purpose |
|-------------------|-------------------|---------|
| `BepInEx.Core` | `net35`, `netstandard2.0` | Core plugin system, logging, configuration |
| `BepInEx.Preloader.Core` | `net35`, `netstandard2.0` | Preloading and assembly patching |
| `BepInEx.Unity.Mono` | `net35`, `netstandard2.0` | Unity Mono runtime adapter |
| `BepInEx.Unity.IL2CPP` | `net6.0` | Unity IL2CPP runtime adapter |
| `BepInEx.NET.Framework.Launcher` | `net40`, `net452` | .NET Framework launcher executable |
| `BepInEx.NET.CoreCLR` | `netcoreapp3.1`, `net6.0` | .NET Core runtime adapter |

- **Why .NET 3.5 for Unity Mono?** Unity's legacy Mono runtime utilizes the .NET 3.5 profile for maximum compatibility across older Unity titles. `netstandard2.0` targets are maintained for NuGet package interoperability [BepInEx.Core/BepInEx.Core.csproj:4]().
- **Why .NET 6.0 for IL2CPP?** IL2CPP builds compile C# to native binaries, requiring BepInEx to host a standalone modern CoreCLR runtime (.NET 6.0) to execute the plugin framework and handle interop bridging.

Sources: [BepInEx.Core/BepInEx.Core.csproj:4](), [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:4]()

## External Dependencies by Platform

Runtime environments depend on external native and managed libraries bundled or downloaded during the build process:

| Runtime Environment | Key External Libraries & Versions | Purpose |
|---------------------|-----------------------------------|---------|
| **Unity Mono** | UnityDoorstop v4.6.0, HarmonyX v2.10.2, MonoMod v22.7.31.1, Cecil v0.10.4 | Native process injection, runtime patching, assembly manipulation |
| **Unity IL2CPP** | UnityDoorstop v4.6.0, dotnet-runtime v6.0.7, Il2CppInterop v1.5.3, Cpp2IL v2022.1.0 | Native injection, bundled CoreCLR, managed wrapper generation, binary analysis |
| **.NET Framework / Core** | HarmonyX v2.10.2, MonoMod v22.7.31.1 | Runtime patching and utility methods |

Sources: [README.md:60-69]()

## Platform-Specific Limitations

- **Unity IL2CPP**: macOS and ARM architectures are unsupported due to code signing constraints and native interop complexities. Initial game launch involves generating interop assemblies, adding an initial startup delay.
- **.NET Framework**: Non-Windows environments require an external Mono runtime installation. Native execution is restricted primarily to x86 targets for legacy compatibility.
- **.NET Core**: Validated primarily on Windows x64; Linux execution depends on proper target framework configuration and runtime availability.

Sources: [README.md:15-26]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.sln](BepInEx.sln)
- [Runtimes/NET/BepInEx.NET.Common/BepInEx.NET.Common.csproj](Runtimes/NET/BepInEx.NET.Common/BepInEx.NET.Common.csproj)

</details>



This page explains the organization of the BepInEx solution, the major projects it contains, and how they relate to each other. This is a high-level overview of the repository structure intended for developers who want to understand the codebase organization. For detailed information on building and contributing to BepInEx, see [Building BepInEx](#6.1). For details on the architectural layers and their responsibilities, see [Architecture Overview](#1.1).

Sources: [BepInEx.sln:1-171]()

## Solution Organization

The BepInEx repository is organized as a Visual Studio solution containing multiple C# projects grouped by runtime target and functionality. The solution follows a layered architecture where core functionality is shared across all runtime implementations, while platform-specific code resides in dedicated runtime projects.

```mermaid
graph TB
    subgraph "Solution Root"
        BepInExSln["BepInEx.sln"]
        DirBuildProps["Directory.Build.props"]
        BuildProj["build/Build.csproj"]
    end
    
    subgraph "Core Projects"
        Core["BepInEx.Core"]
        PreloaderCore["BepInEx.Preloader.Core"]
    end
    
    subgraph "Shared Code"
        SharedProj["BepInEx.Shared.projitems"]
        NetSharedProj["BepInEx.NET.Shared.shproj"]
    end
    
    subgraph "Unity Runtime"
        UnityCommon["BepInEx.Unity.Common"]
        UnityMono["BepInEx.Unity.Mono"]
        UnityMonoPreloader["BepInEx.Unity.Mono.Preloader"]
        UnityIL2CPP["BepInEx.Unity.IL2CPP"]
    end
    
    subgraph "NET Runtime"
        NETCommon["BepInEx.NET.Common"]
        NETFrameworkLauncher["BepInEx.NET.Framework.Launcher"]
        NETCoreCLR["BepInEx.NET.CoreCLR"]
    end
    
    BepInExSln --> Core
    BepInExSln --> PreloaderCore
    BepInExSln --> SharedProj
    BepInExSln --> NetSharedProj
    BepInExSln --> UnityCommon
    BepInExSln --> UnityMono
    BepInExSln --> UnityMonoPreloader
    BepInExSln --> UnityIL2CPP
    BepInExSln --> NETCommon
    BepInExSln --> NETFrameworkLauncher
    BepInExSln --> NETCoreCLR
    BepInExSln --> BuildProj
    
    DirBuildProps -.-> Core
    DirBuildProps -.-> PreloaderCore
    
    SharedProj -.->|"imported by"| Core
    SharedProj -.->|"imported by"| PreloaderCore
    SharedProj -.->|"imported by"| UnityMono
    SharedProj -.->|"imported by"| UnityMonoPreloader
    SharedProj -.->|"imported by"| UnityIL2CPP
    
    NetSharedProj -.->|"imported by"| NETFrameworkLauncher
    NetSharedProj -.->|"imported by"| NETCoreCLR
```

Sources: [BepInEx.sln:1-171]()

## Core Projects

The core projects contain platform-agnostic functionality shared across all BepInEx implementations.

### BepInEx.Core

The `BepInEx.Core` project is the foundation of the BepInEx framework. It provides the core plugin system, logging infrastructure, configuration management, and dependency resolution logic that all runtime implementations use.

**Key Characteristics:**
- **Target Frameworks:** `net35` and `netstandard2.0` for maximum compatibility [BepInEx.Core/BepInEx.Core.csproj:4]()
- **Primary Dependencies:**
  - `HarmonyX` (2.10.2) - Runtime method patching [BepInEx.Core/BepInEx.Core.csproj:11]()
  - `MonoMod.Utils` (22.7.31.1) - Assembly manipulation utilities [BepInEx.Core/BepInEx.Core.csproj:13]()
  - `SemanticVersioning` (2.0.2) - Version parsing and comparison [BepInEx.Core/BepInEx.Core.csproj:12]()
- **Location:** [BepInEx.Core/]()

Sources: [BepInEx.Core/BepInEx.Core.csproj:1-29]()

### BepInEx.Preloader.Core

The `BepInEx.Preloader.Core` project handles initialization logic that runs before the main application code. This includes assembly patching, environment setup, and coordination between native injection points and the core framework.

**Key Characteristics:**
- **Target Frameworks:** `net35` and `netstandard2.0` [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:4]()
- **Primary Dependencies:**
  - References `BepInEx.Core` [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:7]()
  - `HarmonyX` (2.10.2) [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:11]()
  - `MonoMod.RuntimeDetour` (22.7.31.1) - Runtime IL manipulation [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:12]()
  - `MonoMod.Utils` (22.7.31.1) [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:13]()
- **Location:** [BepInEx.Preloader.Core/]()

Sources: [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:1-15]()

## Runtime-Specific Projects

Runtime-specific projects implement the platform bindings and entry points for different target environments. Each runtime target consists of one or more projects that adapt the core framework to the specific platform requirements.

```mermaid
graph LR
    subgraph "Unity Mono Target"
        UMPreloader["BepInEx.Unity.Mono.Preloader"]
        UMRuntime["BepInEx.Unity.Mono"]
        UMCommon["BepInEx.Unity.Common"]
    end
    
    subgraph "Unity IL2CPP Target"
        UIL2CPP["BepInEx.Unity.IL2CPP"]
        UIL2CPPCommon["BepInEx.Unity.Common"]
    end
    
    subgraph ".NET Framework Target"
        NETFWLauncher["BepInEx.NET.Framework.Launcher"]
        NETCommon1["BepInEx.NET.Common"]
    end
    
    subgraph ".NET CoreCLR Target"
        NETCoreCLRRuntime["BepInEx.NET.CoreCLR"]
        NETCommon2["BepInEx.NET.Common"]
    end
    
    UMPreloader --> PreloaderCore["BepInEx.Preloader.Core"]
    UMRuntime --> Core["BepInEx.Core"]
    UMRuntime --> UMCommon
    
    UIL2CPP --> PreloaderCore
    UIL2CPP --> Core
    UIL2CPP --> UIL2CPPCommon
    
    NETFWLauncher --> PreloaderCore
    NETFWLauncher --> Core
    NETFWLauncher --> NETCommon1
    
    NETCoreCLRRuntime --> PreloaderCore
    NETCoreCLRRuntime --> Core
    NETCoreCLRRuntime --> NETCommon2
    
    PreloaderCore --> Core
```

Sources: [BepInEx.sln:6-171]()

### Unity Runtime Projects

**BepInEx.Unity.Mono** and **BepInEx.Unity.Mono.Preloader**

The Unity Mono target consists of two projects:
- `BepInEx.Unity.Mono.Preloader` - Doorstop entry point and initialization for Unity Mono games [BepInEx.sln:10-11]()
- `BepInEx.Unity.Mono` - MonoBehaviour-based plugin infrastructure and Unity-specific APIs [BepInEx.sln:8-9]()

These projects target `net35` and `netstandard2.0` to support older Unity versions.

**Location:** [Runtimes/Unity/BepInEx.Unity.Mono/](), [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/]()

**BepInEx.Unity.IL2CPP**

The Unity IL2CPP target is a single project that handles the complex IL2CPP interop pipeline. It targets `net6.0` because it requires modern .NET runtime features for the interop generation and native bridging. [BepInEx.sln:20-21]()

**Location:** [Runtimes/Unity/BepInEx.Unity.IL2CPP/]()

**BepInEx.Unity.Common**

Shared utilities and common code for both Unity Mono and Unity IL2CPP implementations. This reduces duplication between the two Unity runtime targets. [BepInEx.sln:40-41]()

**Location:** [Runtimes/Unity/BepInEx.Unity.Common/]()

Sources: [BepInEx.sln:8-11](), [BepInEx.sln:20-21](), [BepInEx.sln:40-41]()

### .NET Runtime Projects

**BepInEx.NET.Framework.Launcher**

A standalone executable that launches .NET Framework applications (targeting `net40` and `net452`) and injects BepInEx before the main application runs. This project uses a launcher-based approach since .NET Framework applications don't have an equivalent to Unity's Doorstop. [BepInEx.sln:16-17]()

**Location:** [Runtimes/NET/BepInEx.NET.Framework.Launcher/]()

**BepInEx.NET.CoreCLR**

Provides BepInEx support for modern .NET Core and .NET 5+ applications, targeting `netcoreapp3.1` and `net6.0`. [BepInEx.sln:29-30]()

**Location:** [Runtimes/NET/BepInEx.NET.CoreCLR/]()

**BepInEx.NET.Common**

Shared code for .NET Framework and .NET CoreCLR implementations, reducing duplication between the two .NET runtime targets [Runtimes/NET/BepInEx.NET.Common/BepInEx.NET.Common.csproj:4-6]().

**Location:** [Runtimes/NET/BepInEx.NET.Common/]()

Sources: [BepInEx.sln:16-17](), [BepInEx.sln:27-32](), [Runtimes/NET/BepInEx.NET.Common/BepInEx.NET.Common.csproj:1-18]()

## Shared Projects

BepInEx uses MSBuild Shared Projects (`.shproj`) to share code across multiple projects without creating a separate assembly. This allows compile-time code sharing while maintaining flexibility for each runtime target.

### BepInEx.Shared

The `BepInEx.Shared` project contains common utility code, constants, and helper classes used across core and runtime projects. The shared project items (`.projitems` file) are imported into multiple projects.

**Imported By:**
- `BepInEx.Core` [BepInEx.sln:63]()
- `BepInEx.Preloader.Core` [BepInEx.sln:59]()
- `BepInEx.Unity.Mono` [BepInEx.sln:66]()
- `BepInEx.Unity.Mono.Preloader` [BepInEx.sln:65]()
- `BepInEx.Unity.IL2CPP` [BepInEx.sln:60]()

Sources: [BepInEx.sln:56-66]()

### BepInEx.NET.Shared

Contains .NET-specific shared code for the .NET Framework and .NET CoreCLR implementations. [BepInEx.sln:31-32]()

**Imported By:**
- `BepInEx.NET.Framework.Launcher` [BepInEx.sln:61-62]()
- `BepInEx.NET.CoreCLR` [BepInEx.sln:57-58]()

Sources: [BepInEx.sln:31-32](), [BepInEx.sln:57-58](), [BepInEx.sln:61-62]()

## Solution Folders and Organization

The Visual Studio solution uses solution folders to organize projects logically. These folders don't correspond to physical directories but provide visual grouping in IDEs.

| Solution Folder | Contents | Purpose |
|----------------|----------|---------|
| **Unity** | `BepInEx.Unity.Mono`, `BepInEx.Unity.Mono.Preloader`, `BepInEx.Unity.IL2CPP`, `BepInEx.Unity.Common` | All Unity-related runtime implementations |
| **Unity → Mono** | `BepInEx.Unity.Mono`, `BepInEx.Unity.Mono.Preloader` | Unity Mono-specific projects |
| **Unity → IL2CPP** | `BepInEx.Unity.IL2CPP` | Unity IL2CPP-specific project |
| **Unity → Doorstop** | Configuration files for Doorstop | Doorstop injection configurations |
| **NET** | `BepInEx.NET.Framework.Launcher`, `BepInEx.NET.Common`, `BepInEx.NET.CoreCLR`, `BepInEx.NET.Shared` | All .NET-related runtime implementations |
| **Shared** | `Directory.Build.props` | Shared configuration |
| **Markdown** | `README.md` | Documentation files |

Sources: [BepInEx.sln:14-50](), [BepInEx.sln:154-166]()

## Project Dependencies

The following diagram shows the dependency relationships between major projects:

```mermaid
graph TB
    BepInExCore["BepInEx.Core<br/>(net35, netstandard2.0)"]
    PreloaderCore["BepInEx.Preloader.Core<br/>(net35, netstandard2.0)"]
    
    UnityMono["BepInEx.Unity.Mono<br/>(net35, netstandard2.0)"]
    UnityMonoPreloader["BepInEx.Unity.Mono.Preloader<br/>(net35, netstandard2.0)"]
    UnityIL2CPP["BepInEx.Unity.IL2CPP<br/>(net6.0)"]
    UnityCommon["BepInEx.Unity.Common<br/>(net35, netstandard2.0)"]
    
    NETFramework["BepInEx.NET.Framework.Launcher<br/>(net40, net452)"]
    NETCoreCLR["BepInEx.NET.CoreCLR<br/>(netcoreapp3.1, net6.0)"]
    NETCommon["BepInEx.NET.Common<br/>(net35, netstandard2.0)"]
    
    PreloaderCore -->|"ProjectReference"| BepInExCore
    
    UnityMonoPreloader -->|"ProjectReference"| PreloaderCore
    UnityMono -->|"ProjectReference"| BepInExCore
    UnityMono -->|"ProjectReference"| UnityCommon
    
    UnityIL2CPP -->|"ProjectReference"| PreloaderCore
    UnityIL2CPP -->|"ProjectReference"| BepInExCore
    UnityIL2CPP -->|"ProjectReference"| UnityCommon
    
    NETFramework -->|"ProjectReference"| PreloaderCore
    NETFramework -->|"ProjectReference"| BepInExCore
    NETFramework -->|"ProjectReference"| NETCommon
    
    NETCoreCLR -->|"ProjectReference"| PreloaderCore
    NETCoreCLR -->|"ProjectReference"| BepInExCore
    NETCoreCLR -->|"ProjectReference"| NETCommon
    
    BepInExCore -.->|"PackageReference"| HarmonyX["HarmonyX 2.10.2"]
    BepInExCore -.->|"PackageReference"| MonoModUtils["MonoMod.Utils 22.7.31.1"]
    BepInExCore -.->|"PackageReference"| SemanticVer["SemanticVersioning 2.0.2"]
    
    PreloaderCore -.->|"PackageReference"| HarmonyX2["HarmonyX 2.10.2"]
    PreloaderCore -.->|"PackageReference"| MonoModRT["MonoMod.RuntimeDetour 22.7.31.1"]
    
    UnityCommon -.->|"PackageReference"| AssetRipperPrimitives["AssetRipper.Primitives 3.2.0"]
    UnityCommon -.->|"PackageReference"| MonoModUtils2["MonoMod.Utils 22.7.31.1"]
```

Sources: [BepInEx.Core/BepInEx.Core.csproj:1-29](), [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:1-15](), [BepInEx.sln:1-171](), [Runtimes/Unity/BepInEx.Unity.Common/BepInEx.Unity.Common.csproj:1-14]()

## Build Configuration

The solution uses a shared `Directory.Build.props` file to configure common MSBuild properties across all projects. This ensures consistent versioning, output paths, and compiler settings.

**Build Configurations:**
- **Debug** - Development builds with full debugging information [BepInEx.sln:69]()
- **Release** - Optimized builds for distribution [BepInEx.sln:72]()
- **Release_Unity** - Release builds specifically for Unity targets [BepInEx.sln:71]()
- **Release_NetFramework** - Release builds specifically for .NET Framework targets [BepInEx.sln:70]()

Sources: [BepInEx.sln:68-72]()

## Build System

The `build/Build.csproj` project contains the Cake Frosting build automation scripts. This project orchestrates the complete build process including compilation, dependency downloading, packaging, and distribution [BepInEx.sln:52-53]().

**Location:** [build/Build.csproj]()

For detailed information on the build system, see [Build System Architecture](#6.1.1).

Sources: [BepInEx.sln:52-53]()

## Target Framework Matrix

The following table summarizes the target frameworks used by each project:

| Project | Target Frameworks | Reason |
|---------|------------------|--------|
| `BepInEx.Core` | `net35`, `netstandard2.0` | Maximum compatibility with old Unity and .NET Framework games [BepInEx.Core/BepInEx.Core.csproj:4]() |
| `BepInEx.Preloader.Core` | `net35`, `netstandard2.0` | Maximum compatibility with old Unity and .NET Framework games [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:4]() |
| `BepInEx.Unity.Mono` | `net35`, `netstandard2.0` | Unity Mono games often use older .NET versions |
| `BepInEx.Unity.Mono.Preloader` | `net35`, `netstandard2.0` | Unity Mono games often use older .NET versions |
| `BepInEx.Unity.IL2CPP` | `net6.0` | Requires modern .NET for IL2CPP interop generation |
| `BepInEx.Unity.Common` | `net35`, `netstandard2.0` | Shared code for Unity runtimes [Runtimes/Unity/BepInEx.Unity.Common/BepInEx.Unity.Common.csproj:5]() |
| `BepInEx.NET.Framework.Launcher` | `net40`, `net452` | Targets .NET Framework games |
| `BepInEx.NET.CoreCLR` | `netcoreapp3.1`, `net6.0` | Targets modern .NET Core/.NET 5+ games |
| `BepInEx.NET.Common` | `net35`, `netstandard2.0` | Shared code for .NET runtimes [Runtimes/NET/BepInEx.NET.Common/BepInEx.NET.Common.csproj:5]() |

Sources: [BepInEx.Core/BepInEx.Core.csproj:4](), [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:4](), [Runtimes/Unity/BepInEx.Unity.Common/BepInEx.Unity.Common.csproj:5](), [Runtimes/NET/BepInEx.NET.Common/BepInEx.NET.Common.csproj:1-18]()

## Physical Directory Structure

While the solution file provides logical organization, the physical directory structure on disk is organized as follows:

```
BepInEx/
├── BepInEx.Core/                    # Core framework project
├── BepInEx.Preloader.Core/          # Preloader core project
├── BepInEx.Shared/                  # Shared project items
├── Runtimes/
│   ├── Unity/
│   │   ├── BepInEx.Unity.Mono/
│   │   ├── BepInEx.Unity.Mono.Preloader/
│   │   ├── BepInEx.Unity.IL2CPP/
│   │   ├── BepInEx.Unity.Common/
│   │   └── Doorstop/                # Doorstop config files
│   └── NET/
│       ├── BepInEx.NET.Framework.Launcher/
│       ├── BepInEx.NET.CoreCLR/
│       ├── BepInEx.NET.Common/
│       └── BepInEx.NET.Shared/
├── build/                           # Build system (Cake Frosting)
├── Directory.Build.props            # Shared MSBuild properties
├── BepInEx.sln                      # Visual Studio solution
└── README.md                        # Documentation
```

Sources: [BepInEx.sln:1-171]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/BepInEx.Core.csproj](BepInEx.Core/BepInEx.Core.csproj)
- [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj](BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj)
- [README.md](README.md)
- [docs/BUILDING.md](docs/BUILDING.md)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)

</details>



This page provides an overview of how to begin using the BepInEx modding framework, covering initial setup, directory structures, core configuration concepts, and plugin types. For detailed, step-by-step instructions, see the child pages:
- Installation instructions: [Installation](#2.1)
- Configuration options and paths system: [Configuration](#2.2)
- Creating custom plugins: [Creating Your First Plugin](#2.3)

## Framework Overview

BepInEx is a plugin and modding framework designed for Unity (Mono and IL2CPP) and .NET applications [README.md:15-16](). It injects itself into the target process at startup via native hooks or launchers, initializes its core systems via `BaseChainloader`, and manages user plugins and patchers.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Target Application"
        GameProcess["Game Process"]
        GameAssemblies["Game Assemblies"]
    end
    
    subgraph "BepInEx.Core"
        BaseChainloader["BaseChainloader"]
        TypeLoader["TypeLoader"]
        ConfigFile["ConfigFile"]
        Logger["ManualLogSource"]
        Paths["Paths"]
    end
    
    subgraph "User Content"
        RegularPlugins["Regular Plugins"]
        PatcherPlugins["Patcher Plugins"]
    end
    
    GameProcess --> |"Launches with injection"| BaseChainloader
    BaseChainloader --> TypeLoader
    TypeLoader --> |"Scans for metadata"| RegularPlugins
    TypeLoader --> |"Scans for metadata"| PatcherPlugins
    BaseChainloader --> |"Loads and initializes"| RegularPlugins
    PatcherPlugins --> |"Patches before game loads"| GameAssemblies
    RegularPlugins --> |"Modifies at runtime"| GameAssemblies
    BaseChainloader --> Paths
    RegularPlugins --> ConfigFile
    RegularPlugins --> Logger
```

Sources: [README.md:15-26]()

## Installation Summary

The installation process typically involves extracting release archives containing core binaries (such as `BepInEx.Core.dll` and `BepInEx.Preloader.Core.dll`) directly into the target application's root directory, along with platform-specific injection libraries (like UnityDoorstop). 

For platform-specific requirements, file layouts, and troubleshooting, see [Installation](#2.1).

Sources: [README.md:35-37]()

## Configuration Summary

Once installed and launched for the first time, BepInEx generates core configuration files alongside path directory structures managed by the `Paths` class. Configuration files (such as `BepInEx.cfg`) use an INI-style format to control logging, console output, and plugin loading behaviors.

For a full breakdown of the paths system and configuration settings, see [Configuration](#2.2).

Sources: [README.md:15-26]()

## Plugin Types and Architecture

BepInEx supports two distinct classes of plugins that operate at different phases of the application lifecycle:

1. **Regular Plugins**: Extend runtime behavior, loaded by `BaseChainloader` from the `BepInEx/plugins/` directory [README.md:15-26](). They use attributes like `BepInPlugin` for metadata registration [BepInEx.Core/BepInEx.Core.csproj:1-8]().
2. **Patcher Plugins**: Modify application assemblies before execution via the preloader pipeline, residing in `BepInEx/patchers/`.

### Plugin Metadata and Structure

```mermaid
classDiagram
    class BepInPlugin {
        +string GUID
        +string Name
        +Version Version
    }
    
    class BepInDependency {
        +string DependencyGUID
        +DependencyFlags Flags
    }
    
    class YourPlugin {
        +ManualLogSource Logger
        +ConfigFile Config
    }
    
    class YourPatcher {
        +static void Patch(AssemblyDefinition)
    }
    
    BepInPlugin --> YourPlugin : "Marks"
    BepInDependency --> YourPlugin : "Optional: Load order"
```

Sources: [BepInEx.Core/BepInEx.Core.csproj:1-15]()

For detailed tutorials on writing your first plugin, handling dependencies, and implementing lifecycle hooks, see [Creating Your First Plugin](#2.3).

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Runtimes/Unity/Doorstop/doorstop_config_il2cpp.ini](Runtimes/Unity/Doorstop/doorstop_config_il2cpp.ini)
- [Runtimes/Unity/Doorstop/doorstop_config_mono.ini](Runtimes/Unity/Doorstop/doorstop_config_mono.ini)
- [Runtimes/Unity/Doorstop/run_bepinex_il2cpp.sh](Runtimes/Unity/Doorstop/run_bepinex_il2cpp.sh)
- [Runtimes/Unity/Doorstop/run_bepinex_mono.sh](Runtimes/Unity/Doorstop/run_bepinex_mono.sh)

</details>



This document provides technical installation instructions for BepInEx across all supported runtime environments and platforms. It details distribution packages, platform-specific file layouts, native injection mechanisms via UnityDoorstop, launch script parameters, and verification procedures. For configuration options after setup, see [Configuration](#2.2). For details on internal bootstrap execution, see [Preloader System](#5.1).

## Distribution Packages

BepInEx generates pre-built distribution packages tailored for specific runtime targets, operating systems, and architectures. The build system defines these packages programmatically [build/Program.cs:42-57]().

### Package Naming Convention

Distribution archives follow a standardized naming pattern:
```
BepInEx-{Engine}.{Runtime}-{OS}-{Arch}[-{Framework}]-{Version}.zip
```

**Available Distribution Matrix:**

| Engine | Runtime | Operating System | Architecture | Framework Target | Notes |
|--------|---------|------------------|--------------|------------------|-------|
| Unity.Mono | Mono | Windows | x86, x64 | - | Stable, proxy DLL injection |
| Unity.Mono | Mono | Linux | x86, x64 | - | Stable, script-based launcher |
| Unity.Mono | Mono | macOS | x64 | - | Stable, script-based launcher |
| Unity.IL2CPP | IL2CPP | Windows | x86, x64 | - | Bleeding Edge, includes .NET 6 CoreCLR |
| Unity.IL2CPP | IL2CPP | Linux | x64 | - | Bleeding Edge, includes .NET 6 CoreCLR |
| Unity.IL2CPP | IL2CPP | macOS | x64 | - | Bleeding Edge, limited support |
| NET.Framework | Framework | Windows | x86 | net40, net452 | AppDomain launcher-based |
| NET.CoreCLR | CoreCLR | Windows | x64 | netcoreapp3.1, net6.0 | AssemblyLoadContext launcher |

```mermaid
graph TB
    User["User"] --> GameType["Determine Game Target"]
    GameType --> UnityCheck{"Unity Engine?"}
    UnityCheck -->|Yes| MonoCheck{"Mono or IL2CPP?"}
    UnityCheck -->|No| NETCheck{".NET Framework or CoreCLR?"}
    
    MonoCheck -->|Mono| UnityMono["BepInEx.Unity.Mono<br/>[build/Program.cs:254-273]()"]
    MonoCheck -->|IL2CPP| UnityIL2CPP["BepInEx.Unity.IL2CPP<br/>[build/Program.cs:274-280]()"]
    
    NETCheck -->|Framework| NETFramework["BepInEx.NET.Framework<br/>[build/Program.cs:285-289]()"]
    NETCheck -->|CoreCLR| NETCore["BepInEx.NET.CoreCLR<br/>[build/Program.cs:290-294]()"]
```
Sources: [build/Program.cs:42-57](), [README.md:19-26]()

### Download Sources

- **Stable Releases:** [GitHub Releases](https://github.com/BepInEx/BepInEx/releases)
- **Bleeding Edge Builds:** [builds.bepinex.dev](https://builds.bepinex.dev/projects/bepinex_be)

Sources: [README.md:31-37]()

## Installation by Runtime Environment

### Unity Mono Installation

Unity Mono targets rely on `UnityDoorstop` to proxy native execution into the managed preloader entry point `BepInEx.Unity.Mono.Preloader.dll` [Runtimes/Unity/Doorstop/doorstop_config_mono.ini:9]().

#### Windows Installation

1. Download the matching architecture archive (`BepInEx-Unity.Mono-win-x86-{version}.zip` or `win-x64`).
2. Extract contents directly to the game's root directory containing the primary executable.
3. Verify the layout:
   - `doorstop_config.ini` [Runtimes/Unity/Doorstop/doorstop_config_mono.ini:1-39]()
   - `winhttp.dll` (x86) or `version.dll` (x64)
   - `BepInEx/core/BepInEx.Unity.Mono.Preloader.dll` [Runtimes/Unity/Doorstop/doorstop_config_mono.ini:9]()

**Target Directory Layout:**
```
GameRoot/
├── GameExecutable.exe
├── doorstop_config.ini
├── winhttp.dll (or version.dll)
├── .doorstop_version
└── BepInEx/
    ├── core/
    │   ├── BepInEx.Unity.Mono.Preloader.dll
    │   ├── BepInEx.Core.dll
    │   └── 0Harmony.dll
    ├── plugins/
    ├── patchers/
    └── config/
```

Sources: [build/Program.cs:254-273](), [Runtimes/Unity/Doorstop/doorstop_config_mono.ini:1-39]()

#### Linux / macOS Installation

1. Extract the Linux or macOS distribution archive into the game root.
2. Make the launch wrapper executable:
   ```bash
   chmod +x run_bepinex.sh
   ```
3. Configure `run_bepinex.sh` by assigning the target game executable name to `executable_name` [Runtimes/Unity/Doorstop/run_bepinex_mono.sh:15]().
4. Launch via `./run_bepinex.sh` [Runtimes/Unity/Doorstop/run_bepinex_mono.sh:8]()

**Key Shell Script Variables:**

| Variable | Code Reference | Purpose |
|----------|----------------|---------|
| `executable_name` | [Runtimes/Unity/Doorstop/run_bepinex_mono.sh:15]() | Target executable file or `.app` bundle |
| `target_assembly` | [Runtimes/Unity/Doorstop/run_bepinex_mono.sh:35]() | Preloader DLL entry point (`BepInEx.Unity.Mono.Preloader.dll`) |
| `dll_search_path_override` | [Runtimes/Unity/Doorstop/run_bepinex_mono.sh:52]() | Core library search path (`BepInEx/core`) |
| `debug_enable` | [Runtimes/Unity/Doorstop/run_bepinex_mono.sh:55]() | Enables Mono debugger server |

Sources: [Runtimes/Unity/Doorstop/run_bepinex_mono.sh:1-202]()

### Unity IL2CPP Installation

IL2CPP builds inject a bundled .NET 6 CoreCLR runtime (`dotnet/libcoreclr`) via Doorstop to execute managed IL2CPP bridge layers [Runtimes/Unity/Doorstop/doorstop_config_il2cpp.ini:43-47]().

#### Windows IL2CPP Installation

1. Extract `BepInEx-Unity.IL2CPP-win-{arch}-{version}.zip` to the game root directory.
2. Confirm configuration properties in `doorstop_config.ini`:
   ```ini
   [General]
   enabled = true
   target_assembly = BepInEx\core\BepInEx.Unity.IL2CPP.dll

   [Il2Cpp]
   coreclr_path = dotnet\coreclr.dll
   corlib_dir = dotnet
   ```
3. Start the game executable. Initialization will initialize CoreCLR and generate managed wrappers under `BepInEx/interop/`.

Sources: [Runtimes/Unity/Doorstop/doorstop_config_il2cpp.ini:1-47](), [build/Program.cs:274-280]()

#### Linux / macOS IL2CPP Installation

1. Extract the package and make `run_bepinex.sh` executable.
2. Set `executable_name` and confirm CoreCLR paths in `run_bepinex.sh`:
   ```sh
   target_assembly="BepInEx/core/BepInEx.Unity.IL2CPP.dll" [Runtimes/Unity/Doorstop/run_bepinex_il2cpp.sh:35]()
   coreclr_path="dotnet/libcoreclr" [Runtimes/Unity/Doorstop/run_bepinex_il2cpp.sh:66]()
   corlib_dir="dotnet" [Runtimes/Unity/Doorstop/run_bepinex_il2cpp.sh:69]()
   ```
3. Execute `./run_bepinex.sh` [Runtimes/Unity/Doorstop/run_bepinex_il2cpp.sh:8]().

Sources: [Runtimes/Unity/Doorstop/run_bepinex_il2cpp.sh:1-202]()

### .NET Framework and CoreCLR Installation

Non-Unity managed environments utilize explicit launcher executables or custom host entry points.

1. **.NET Framework:** Run via `BepInEx.NET.Framework.Launcher.exe --target "path\to\game.exe"` [build/Program.cs:285-289]().
2. **.NET CoreCLR:** Execute via `dotnet exec` using the bundled `runtimeconfig.json` and `BepInEx.NET.CoreCLR.dll` [build/Program.cs:290-294]().

Sources: [build/Program.cs:285-294]()

## Verification and Diagnostics

To confirm a successful installation, inspect the output artifacts:
1. `BepInEx/LogOutput.log` generated upon bootstrap.
2. Console window output (Unity Mono).

**Common Failure Modes:**
- **Architecture Mismatch:** Wrong target architecture leads to missing log files or silent native crash.
- **Script Permissions:** Unix environments fail to execute if `run_bepinex.sh` lacks execute bits.

Sources: [README.md:58-70]()

## Code-to-System Architecture Mapping

The following diagram bridges the natural language concepts of installation targets to concrete code entities, files, and scripts in the repository:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MonoConfig["Mono Doorstop Configuration"]
        IL2CPPConfig["IL2CPP Doorstop Configuration"]
        MonoLaunch["Mono Shell Launch Script"]
        IL2CPPLaunch["IL2CPP Shell Launch Script"]
    end
    
    subgraph "CodeEntitySpace"
        CFG1["Runtimes/Unity/Doorstop/doorstop_config_mono.ini"]
        CFG2["Runtimes/Unity/Doorstop/doorstop_config_il2cpp.ini"]
        SH1["Runtimes/Unity/Doorstop/run_bepinex_mono.sh"]
        SH2["Runtimes/Unity/Doorstop/run_bepinex_il2cpp.sh"]
        DLL1["BepInEx.Unity.Mono.Preloader.dll"]
        DLL2["BepInEx.Unity.IL2CPP.dll"]
    end
    
    MonoConfig --> CFG1
    IL2CPPConfig --> CFG2
    MonoLaunch --> SH1
    IL2CPPLaunch --> SH2
    
    CFG1 -->|"target_assembly"| DLL1
    CFG2 -->|"target_assembly"| DLL2
    SH1 -->|"target_assembly"| DLL1
    SH2 -->|"target_assembly"| DLL2
```
Sources: [Runtimes/Unity/Doorstop/doorstop_config_mono.ini:1-39](), [Runtimes/Unity/Doorstop/doorstop_config_il2cpp.ini:1-47](), [Runtimes/Unity/Doorstop/run_bepinex_mono.sh:1-40](), [Runtimes/Unity/Doorstop/run_bepinex_il2cpp.sh:1-40]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Configuration/ConfigFile.cs](BepInEx.Core/Configuration/ConfigFile.cs)
- [BepInEx.Core/Logging/DiskLogListener.cs](BepInEx.Core/Logging/DiskLogListener.cs)
- [BepInEx.Core/Paths.cs](BepInEx.Core/Paths.cs)
- [BepInEx.Preloader.Core/EnvVars.cs](BepInEx.Preloader.Core/EnvVars.cs)

</details>



This page explains how to configure BepInEx after installation, including the directory structure, Doorstop injection settings, and the paths system. For detailed information about runtime configuration management and plugin-specific configuration files, see [Configuration System](#3.4).

## Overview

BepInEx configuration consists of two main layers:

1. **Entry Point Configuration** - Controls how BepInEx injects into the game process via Doorstop (Unity) or launcher (.NET)
2. **Runtime Configuration** - Controls BepInEx behavior during execution, including paths, logging, and per-plugin settings

This page focuses on the first layer and the directory structure. Runtime configuration details are covered in [Configuration System](#3.4).

Sources: `[BepInEx.Core/Paths.cs:1-147]()`

## Directory Structure

BepInEx uses a standardized directory layout within the game's root directory. After installation, the structure appears as follows:

Title: BepInEx Directory Layout
```mermaid
graph TB
    subgraph "GameRootDirectory"
        GameExe["Game.exe"]
        
        subgraph "BepInExRootPath"
            Core["core/"]
            Config["config/"]
            Plugins["plugins/"]
            Patchers["patchers/"]
            Cache["cache/"]
            Interop["interop/"]
            
            BepInExCfg["config/BepInEx.cfg"]
        end
        
        Doorstop["doorstop_config.ini"]
        RunScript["run_bepinex.sh"]
        DotnetDir["dotnet/"]
    end
    
    Config --> BepInExCfg
```

**Directory Purposes:**

| Directory | Purpose | Set By (`Paths`) |
|-----------|---------|------------------|
| `BepInEx/core/` | Core BepInEx assemblies | `Paths.BepInExAssemblyDirectory` `[BepInEx.Core/Paths.cs:41]()` |
| `BepInEx/config/` | Configuration files for BepInEx and plugins | `Paths.ConfigPath` `[BepInEx.Core/Paths.cs:67]()` |
| `BepInEx/plugins/` | User plugin assemblies | `Paths.PluginPath` `[BepInEx.Core/Paths.cs:90]()` |
| `BepInEx/patchers/` | Assembly patcher plugins | `Paths.PatcherPluginPath` `[BepInEx.Core/Paths.cs:82]()` |
| `BepInEx/cache/` | Assembly metadata cache for fast startup | `Paths.CachePath` `[BepInEx.Core/Paths.cs:77]()` |
| `BepInEx/interop/` | Generated IL2CPP interop assemblies (IL2CPP only) | N/A |

Sources: `[BepInEx.Core/Paths.cs:39-90]()`

## Paths System

The `Paths` class in `[BepInEx.Core/Paths.cs:12-147]()` centralizes all directory and file path management. It is initialized early during preloader startup via the `SetExecutablePath` method `[BepInEx.Core/Paths.cs:102-143]()`.

### Path Initialization Flow

Title: Paths Initialization Data Flow
```mermaid
graph LR
    Preloader["PreloaderStartup"] --> SetExecutablePath["Paths.SetExecutablePath()"]
    
    SetExecutablePath --> ExecutablePath["ExecutablePath"]
    SetExecutablePath --> ProcessName["ProcessName"]
    
    ExecutablePath --> GameRootPath["GameRootPath"]
    ProcessName --> GameDataPath["GameDataPath"]
    
    GameDataPath --> ManagedPath["ManagedPath"]
    GameRootPath --> BepInExRootPath["BepInExRootPath"]
    
    BepInExRootPath --> ConfigPath["ConfigPath"]
    BepInExRootPath --> PluginPath["PluginPath"]
    BepInExRootPath --> PatcherPluginPath["PatcherPluginPath"]
    BepInExRootPath --> BepInExAssemblyDirectory["BepInExAssemblyDirectory"]
    BepInExRootPath --> CachePath["CachePath"]
    
    ConfigPath --> BepInExConfigPath["BepInExConfigPath"]
```

### Key Path Properties

| Property | Description | Code Reference |
|----------|-------------|----------------|
| `ExecutablePath` | Full path to game executable | `[BepInEx.Core/Paths.cs:56]()` |
| `ProcessName` | Executable filename without extension | `[BepInEx.Core/Paths.cs:95]()` |
| `GameRootPath` | Game installation directory | `[BepInEx.Core/Paths.cs:62]()` |
| `GameDataPath` | Unity game data directory | `[BepInEx.Core/Paths.cs:36]()` |
| `ManagedPath` | Managed assemblies directory | `[BepInEx.Core/Paths.cs:31]()` |
| `BepInExRootPath` | BepInEx root directory | `[BepInEx.Core/Paths.cs:51]()` |
| `ConfigPath` | Configuration files directory | `[BepInEx.Core/Paths.cs:67]()` |
| `BepInExConfigPath` | Main BepInEx configuration file | `[BepInEx.Core/Paths.cs:72]()` |
| `PluginPath` | Plugin directory | `[BepInEx.Core/Paths.cs:90]()` |
| `PatcherPluginPath` | Patcher plugin directory | `[BepInEx.Core/Paths.cs:82]()` |
| `CachePath` | Metadata cache directory | `[BepInEx.Core/Paths.cs:77]()` |
| `DllSearchPaths` | Assembly resolution search paths | `[BepInEx.Core/Paths.cs:100]()` |

**Platform-Specific Behavior:**

On macOS, `GameRootPath` is computed differently due to the `.app` bundle structure `[BepInEx.Core/Paths.cs:111-113]`:
- For `MyGame.app/Contents/MacOS/MyGame`, `GameRootPath` = parent directory 4 levels up
- This places BepInEx outside the `.app` bundle for easier access

Sources: `[BepInEx.Core/Paths.cs:12-147]()`

## Doorstop Configuration

Doorstop is the native injection library used for Unity games. Its configuration differs between Windows and Unix-like systems.

### Windows Configuration (INI File)

On Windows, Doorstop reads `doorstop_config.ini` from the game's root directory. The configuration file uses standard INI format with sections.

**Unity Mono Configuration**:

```ini
[General]
enabled = true
target_assembly = BepInEx\core\BepInEx.Unity.Mono.Preloader.dll
redirect_output_log = false
boot_config_override =
ignore_disable_switch = false

[UnityMono]
dll_search_path_override = "BepInEx\core"
debug_enabled = false
debug_start_server = true
debug_address = 127.0.0.1:10000
debug_suspend = false
```

**Unity IL2CPP Configuration**:

```ini
[General]
enabled = true
target_assembly = BepInEx\core\BepInEx.Unity.IL2CPP.dll
redirect_output_log = false
boot_config_override =
ignore_disable_switch = false

[UnityMono]
dll_search_path_override =
debug_enabled = false
debug_start_server = true
debug_address = 127.0.0.1:10000
debug_suspend = false

[Il2Cpp]
coreclr_path = dotnet\coreclr.dll
corlib_dir = dotnet
```

Sources: `[BepInEx.Preloader.Core/EnvVars.cs:1-48]()`

### Linux/macOS Configuration (Shell Script)

On Unix-like systems, configuration is embedded in the `run_bepinex.sh` launch script. The script sets variables at the top and exports them as environment variables before launching the game.

**Shell Script Configuration**:

```bash
# General Config Options
enabled="1"
target_assembly="BepInEx/core/BepInEx.Unity.Mono.Preloader.dll"
boot_config_override=
ignore_disable_switch="0"

# Mono Options
dll_search_path_override="BepInEx/core"
debug_enable="0"
debug_start_server="0"
debug_address="127.0.0.1:10000"
debug_suspend="0"

# CoreCLR options (IL2CPP)
coreclr_path="dotnet/libcoreclr"
corlib_dir="dotnet"
```

Sources: `[BepInEx.Preloader.Core/EnvVars.cs:1-48]()`

### Doorstop Environment Variables

The shell script converts configuration to environment variables before launching the game. The `EnvVars` class in `[BepInEx.Preloader.Core/EnvVars.cs:10-48]()` provides static properties to access these variables.

Title: Doorstop Environment Variable Mapping
```mermaid
graph LR
    subgraph "ConfigurationSources"
        INI["doorstop_config.ini"]
        Script["run_bepinex.sh"]
        CLI["CommandLineArgs"]
    end
    
    subgraph "EnvVars"
        ENV_ENABLED["DOORSTOP_ENABLED"]
        ENV_TARGET["EnvVars.DOORSTOP_INVOKE_DLL_PATH"]
        ENV_MANAGED_DIR["EnvVars.DOORSTOP_MANAGED_FOLDER_DIR"]
        ENV_PROCESS_PATH["EnvVars.DOORSTOP_PROCESS_PATH"]
        ENV_DLL_SEARCH_DIRS["EnvVars.DOORSTOP_DLL_SEARCH_DIRS"]
        ENV_MONO_LIB_PATH["EnvVars.DOORSTOP_MONO_LIB_PATH"]
    end
    
    subgraph "NativeLoader"
        Doorstop["libdoorstop"]
    end
    
    INI --> ENV_ENABLED
    Script --> ENV_TARGET
    CLI --> ENV_DLL_SEARCH_DIRS
    
    ENV_ENABLED --> Doorstop
    ENV_TARGET --> Doorstop
    ENV_MANAGED_DIR --> Doorstop
    ENV_PROCESS_PATH --> Doorstop
    ENV_DLL_SEARCH_DIRS --> Doorstop
    ENV_MONO_LIB_PATH --> Doorstop
```

**Environment Variable Mapping:**

| INI/Script Setting | Environment Variable | `EnvVars` Property | Purpose |
|-------------------|---------------------|--------------------|---------|
| `enabled` | `DOORSTOP_ENABLED` | N/A | Enable/disable Doorstop injection |
| `target_assembly` | `DOORSTOP_INVOKE_DLL_PATH` | `EnvVars.DOORSTOP_INVOKE_DLL_PATH` `[BepInEx.Preloader.Core/EnvVars.cs:16]()` | Path to preloader assembly |
| `managed_folder_dir` | `DOORSTOP_MANAGED_FOLDER_DIR` | `EnvVars.DOORSTOP_MANAGED_FOLDER_DIR` `[BepInEx.Preloader.Core/EnvVars.cs:21]()` | Path to game's Managed folder |
| `process_path` | `DOORSTOP_PROCESS_PATH` | `EnvVars.DOORSTOP_PROCESS_PATH` `[BepInEx.Preloader.Core/EnvVars.cs:26]()` | Full path to game executable |
| `dll_search_path_override` | `DOORSTOP_DLL_SEARCH_DIRS` | `EnvVars.DOORSTOP_DLL_SEARCH_DIRS` `[BepInEx.Preloader.Core/EnvVars.cs:31]()` | Array of paths where Mono searches DLLs |
| `mono_lib_path` | `DOORSTOP_MONO_LIB_PATH` | `EnvVars.DOORSTOP_MONO_LIB_PATH` `[BepInEx.Preloader.Core/EnvVars.cs:36]()` | Path to the DLL that contains mono imports |

Sources: `[BepInEx.Preloader.Core/EnvVars.cs:1-48]()`

## BepInEx Configuration File

The main BepInEx configuration file is located at `BepInEx/config/BepInEx.cfg` and uses INI format. It controls core framework behavior such as console window visibility, logging configuration, and plugin loading filters.

The `ConfigFile.CoreConfig` property `[BepInEx.Core/Configuration/ConfigFile.cs:40]()` provides a static instance of `ConfigFile` for the main BepInEx configuration, initialized with `Paths.BepInExConfigPath`.

**Example Structure:**

```ini
[Logging.Console]
Enabled = true
LogLevels = Fatal, Error, Warning, Message, Info

[Logging.Disk]
Enabled = true
LogLevels = Fatal, Error, Warning, Message, Info

[Preloader]
EnableConsole = true
```

Sources: `[BepInEx.Core/Paths.cs:72()`, `[BepInEx.Core/Configuration/ConfigFile.cs:40]()`

## Plugin-Specific Configuration

Individual plugins can create their own configuration files in the `BepInEx/config/` directory using the `ConfigFile` class `[BepInEx.Core/Configuration/ConfigFile.cs:14-38]`. These files are typically named after the plugin's GUID:

- `BepInEx/config/com.example.myplugin.cfg`

Plugin configuration files follow INI format, with sections and key-value pairs managed in a thread-safe manner by `ConfigFile` `[BepInEx.Core/Configuration/ConfigFile.cs:12]`.

Sources: `[BepInEx.Core/Paths.cs:67()`, `[BepInEx.Core/Configuration/ConfigFile.cs:14-38]()`

## Configuration Loading Order

Title: Configuration Loading Sequence
```mermaid
graph TB
    Start["ProcessStart"] --> Doorstop["1. Doorstop Reads INI/Script"]
    
    Doorstop --> Inject["2. Doorstop Injects Preloader"]
    
    Inject --> PathsInit["3. Paths.SetExecutablePath()"]
    
    PathsInit --> PreloaderCfg["4. Read BepInEx.cfg"]
    
    PreloaderCfg --> ChainloaderStart["5. Chainloader Starts"]
    
    ChainloaderStart --> PluginCfg["6. Plugins Load Configs"]
    
    PluginCfg --> Runtime["7. Runtime Active"]
```

Sources: `[BepInEx.Preloader.Core/EnvVars.cs:38-47()`, `[BepInEx.Core/Paths.cs:102-143]()`

## Common Configuration Scenarios

### Disabling BepInEx Temporarily

**Windows (`doorstop_config.ini`):**
```ini
[General]
enabled = false
```

**Linux/macOS:**
```bash
export DOORSTOP_DISABLE=1
./Game.x86_64
```

### Custom Plugin Directory

Modify the plugin path dynamically after `Paths.SetExecutablePath()` is invoked:

```csharp
Paths.SetPluginPath("CustomPlugins");
```

Sources: `[BepInEx.Core/Paths.cs:145-146]()`

---

# Page: Creating Your First Plugin

# Creating Your First Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Contract/Attributes.cs](BepInEx.Core/Contract/Attributes.cs)
- [BepInEx.Core/Contract/IPlugin.cs](BepInEx.Core/Contract/IPlugin.cs)
- [BepInEx.Core/Properties/AssemblyInfo.cs](BepInEx.Core/Properties/AssemblyInfo.cs)
- [BepInEx.Preloader.Core/Patching/Attributes.cs](BepInEx.Preloader.Core/Patching/Attributes.cs)
- [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs](BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs)
- [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs](Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs)

</details>



This page walks through the essential steps to create a functional BepInEx plugin, including required metadata attributes, base class selection, and basic plugin structure. This page focuses on the plugin authoring perspective. For information about the plugin loading pipeline and discovery mechanism, see [Plugin System](#3.1). For advanced dependency management, see [Dependencies and Incompatibilities](#3.1.2).

---

## Runtime-Specific Base Classes

BepInEx provides different base class definitions depending on the target runtime environment. Your plugin must inherit from the appropriate base class for your target platform.

### Diagram: Runtime Base Classes to Code Entities
```mermaid
graph TB
    Plugin["Your Plugin Class"]
    
    UnityMonoBase["BaseUnityPlugin<br/>BepInEx.Unity.Mono.BaseUnityPlugin"]
    IL2CPPBase["BasePlugin<br/>BepInEx.Unity.IL2CPP.BasePlugin"]
    NETBase["BasePlugin<br/>BepInEx.NET.Common.BasePlugin"]
    
    MonoBehaviour["UnityEngine.MonoBehaviour"]
    
    Plugin -->|"Unity Mono"| UnityMonoBase
    Plugin -->|"Unity IL2CPP"| IL2CPPBase
    Plugin -->|".NET Framework/Core"| NETBase
    
    UnityMonoBase --> MonoBehaviour
```
Sources: [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:1-53](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:1-32]()

### Base Class Selection by Runtime

| Runtime Environment | Base Class | Namespace | Inherits From |
|---------------------|------------|-----------|---------------|
| Unity Mono | `BaseUnityPlugin` [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:11]() | `BepInEx.Unity.Mono` | `MonoBehaviour` |
| Unity IL2CPP | `BasePlugin` [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:7]() | `BepInEx.Unity.IL2CPP` | (none) |
| .NET Framework | `BasePlugin` | `BepInEx.NET.Common` | (none) |
| .NET Core/CoreCLR | `BasePlugin` | `BepInEx.NET.Common` | (none) |

**Key Differences:**
- **Unity Mono**: `BaseUnityPlugin` inherits from `MonoBehaviour`, allowing use of Unity lifecycle methods (`Awake`, `Start`, `Update`, etc.) and attachment to GameObjects.
- **Unity IL2CPP**: `BasePlugin` provides the `AddComponent<T>()` method for adding IL2CPP-compatible components to Unity scenes via `IL2CPPChainloader.AddUnityComponent<T>()` [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:31]().
- **.NET**: `BasePlugin` provides a foundation for general .NET applications and hooks.

Sources: [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:11](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:7-32]()

---

## Required Metadata: BepInPlugin Attribute

Every plugin must be decorated with the `BepInPlugin` attribute [BepInEx.Core/Contract/Attributes.cs:18-77](), which provides essential metadata for plugin discovery and loading.

### Diagram: BepInPlugin Structure
```mermaid
graph LR
    Attr["BepInPlugin<br/>BepInEx.BepInPlugin"]
    GUID["GUID<br/>(string)"]
    Name["Name<br/>(string)"]
    Version["Version<br/>(SemanticVersioning.Version)"]
    
    Attr --> GUID
    Attr --> Name
    Attr --> Version
    
    GUID --> GUIDDesc["Unique identifier<br/>Must remain stable"]
    Name --> NameDesc["Display name<br/>Can change"]
    Version --> VersionDesc["Semantic version<br/>Parsed via TryParseLongVersion"]
```
Sources: [BepInEx.Core/Contract/Attributes.cs:19-77]()

### BepInPlugin Constructor Parameters

The `BepInPlugin` attribute constructor requires three string parameters [BepInEx.Core/Contract/Attributes.cs:24-29]():

| Parameter | Type | Description | Stability |
|-----------|------|-------------|-----------|
| `GUID` | `string` | Unique identifier for the plugin. Used for dependency resolution and conflict detection [BepInEx.Core/Contract/Attributes.cs:32-34](). | Must NOT change between versions |
| `Name` | `string` | Human-readable name displayed in logs and UI [BepInEx.Core/Contract/Attributes.cs:38-40](). | Can change between versions |
| `Version` | `string` | Semantic version string (e.g., "1.2.3") [BepInEx.Core/Contract/Attributes.cs:43-46](). | Should increment with releases |

**GUID Conventions:**
- Use reverse domain notation: `"com.author.pluginname"`
- Or namespace-style: `"AuthorName.PluginName"`
- Must be globally unique across all BepInEx plugins

**Version Format:**
The version string is parsed as a semantic version using `TryParseLongVersion` [BepInEx.Core/Contract/Attributes.cs:48-64](). Supported formats:
- Semantic versioning: `"1.2.3"`, `"2.0.0-beta.1"`
- System.Version format: `"1.2.3.4"` (fourth component is ignored)

Sources: [BepInEx.Core/Contract/Attributes.cs:19-77]()

---

## Basic Plugin Structure

### Unity Mono Example

```csharp
using BepInEx;
using BepInEx.Unity.Mono;

namespace MyMods
{
    [BepInPlugin("com.author.myfirstplugin", "My First Plugin", "1.0.0")]
    public class MyPlugin : BaseUnityPlugin
    {
        void Awake()
        {
            Logger.LogInfo("Plugin MyFirstPlugin is loaded!");
            
            // Plugin initialization code
        }
        
        void Update()
        {
            // Called every frame (MonoBehaviour lifecycle)
        }
    }
}
```

The plugin is automatically instantiated and attached to the manager GameObject when loaded.

Sources: [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:1-53]()

### Unity IL2CPP Example

```csharp
using BepInEx;
using BepInEx.Unity.IL2CPP;

namespace MyMods
{
    [BepInPlugin("com.author.myfirstplugin", "My First Plugin", "1.0.0")]
    public class MyPlugin : BasePlugin
    {
        public override void Load()
        {
            Log.LogInfo("Plugin MyFirstPlugin is loaded!");
            
            // Plugin initialization code
            
            // Add IL2CPP components if needed
            // AddComponent<MyCustomComponent>();
        }
    }
}
```

IL2CPP plugins must implement the abstract `Load()` method [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:22](). They do not inherit from `MonoBehaviour`, but can add IL2CPP-compatible components using `AddComponent<T>()` [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:31]().

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:7-32]()

### .NET Framework/Core Example

```csharp
using BepInEx;

namespace MyMods
{
    [BepInPlugin("com.author.myfirstplugin", "My First Plugin", "1.0.0")]
    public class MyPlugin
    {
        public void Load()
        {
            // Plugin initialization code
        }
    }
}
```

Sources: [BepInEx.Core/Contract/Attributes.cs:1-77]()

---

## Plugin Initialization and Lifecycle

### Diagram: Plugin Initialization Flow
```mermaid
sequenceDiagram
    participant CL as "BaseChainloader"
    participant TL as "TypeLoader"
    participant Plugin as "Plugin Instance"
    participant Logger as "ManualLogSource"
    participant Config as "ConfigFile"
    
    CL->>TL: "Scan plugin directory"
    TL-->>CL: "Plugin metadata"
    
    Note over CL: "Dependency resolution & Topological sort"
    
    CL->>Plugin: "Instantiate plugin (constructor)"
    
    Note over Plugin: "Constructor execution"
    Plugin->>Logger: "Logger.CreateLogSource(metadata.Name)"
    Plugin->>Config: "new ConfigFile(...) path resolution"
    
    alt Unity Mono
        Plugin->>Plugin: "Awake() called by Unity engine"
    else IL2CPP
        CL->>Plugin: "Load() method invocation"
    end
```
Sources: [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:17-36](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:9-16]()

### Constructor Behavior

All base plugin classes automatically initialize core services in their constructor:

**Unity Mono** [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:17-36]():
1. Retrieves `BepInPlugin` metadata using `MetadataHelper.GetMetadata(this)` [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:19]()
2. Populates `Info` containing metadata, dependencies, and process filters [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:24-31]()
3. Creates a `ManualLogSource` via `BepInEx.Logging.Logger.CreateLogSource(metadata.Name)` [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:33]()
4. Initializes `Config` using `Utility.CombinePaths(Paths.ConfigPath, metadata.GUID + ".cfg")` [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:35]()

**IL2CPP** [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:9-16]():
1. Retrieves metadata via `MetadataHelper.GetMetadata(this)` [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:11]()
2. Creates `Log` via `Logger.CreateLogSource(metadata.Name)` [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:13]()
3. Initializes `Config` via `ConfigFile` constructor [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:15]()

Sources: [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:17-36](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:9-16]()

---

## Plugin Services

### Diagram: Plugin Services Architecture
```mermaid
graph TB
    BasePlugin["BasePlugin / BaseUnityPlugin"]
    
    Logger["Logger / Log<br/>(BepInEx.Logging.ManualLogSource)"]
    Config["Config<br/>(BepInEx.Configuration.ConfigFile)"]
    Info["Info<br/>(BepInEx.PluginInfo)"]
    
    BasePlugin --> Logger
    BasePlugin --> Config
    BasePlugin --> Info
    
    Logger --> LogOutput["Log Sink / File"]
    Config --> CfgStorage["{GUID}.cfg"]
```
Sources: [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:38-52](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:18-20]()

### ManualLogSource (Logger / Log)

Provides per-plugin logging functionality. Log messages are prefixed with the plugin name.

- Unity Mono property: `Logger` [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:46]()
- IL2CPP property: `Log` [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:18]()

### ConfigFile

Provides per-plugin configuration management using INI-style format. The configuration file is automatically created at `BepInEx/config/{GUID}.cfg` [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:35](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:15]().

Sources: [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:38-52](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:18-20]()

---

## Optional Metadata Attributes

### BepInDependency: Declaring Dependencies

Specifies that your plugin depends on another plugin [BepInEx.Core/Contract/Attributes.cs:79-179]().

```csharp
[BepInPlugin("com.author.pluginname", "Plugin Name", "1.0.0")]
[BepInDependency("com.other.dependency", BepInDependency.DependencyFlags.HardDependency)]
public class MyPlugin : BaseUnityPlugin
{
}
```

Sources: [BepInEx.Core/Contract/Attributes.cs:82-179]()

---

## Summary

To create a BepInEx plugin:
1. Choose the appropriate base class (`BaseUnityPlugin` or `BasePlugin`).
2. Add the `BepInPlugin` attribute with unique GUID, name, and version [BepInEx.Core/Contract/Attributes.cs:18-77]().
3. Implement entry points (`Awake()` or `Load()`).
4. Leverage built-in `Logger` / `Log` and `Config` services [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:46](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:18-20]().

Sources: [BepInEx.Core/Contract/Attributes.cs:1-179](), [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:1-53](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/BasePlugin.cs:1-32]()

---

# Page: Core Framework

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

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Contract/Attributes.cs](BepInEx.Core/Contract/Attributes.cs)
- [BepInEx.Preloader.Core/Patching/Attributes.cs](BepInEx.Preloader.Core/Patching/Attributes.cs)
- [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs](BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs)
- [Runtimes/NET/BepInEx.NET.Common/BasePlugin.cs](Runtimes/NET/BepInEx.NET.Common/BasePlugin.cs)

</details>



The Plugin System handles the discovery, loading, execution, and lifecycle management of plugins across all runtime environments supported by BepInEx. This page provides a high-level overview of the plugin architecture, discovery pipelines, and core contracts. 

For detailed information on metadata and attributes, see [Plugin Attributes and Metadata](#3.1.1). For dependency resolution, version ranges, and incompatibility handling, see [Dependencies and Incompatibilities](#3.1.2).

## Architecture Overview

The plugin framework revolves around several key classes responsible for representing plugins, metadata, and the chainloader pipeline.

Title: "Plugin System Core Components"
```mermaid
classDiagram
    class BaseChainloader {
        +Dictionary~string, PluginInfo~ Plugins
        +Initialize()
        +DiscoverPlugins()
        +ModifyLoadOrder()
        +LoadPlugins()
        +Execute()
    }
    
    class TypeLoader {
        +FindPluginTypes()
        +LoadAssemblyCache()
        +SaveAssemblyCache()
    }

    class BasePlugin {
        +ManualLogSource Log
        +ConfigFile Config
        +Harmony HarmonyInstance
        +Load()
        +Unload()
    }

    class BepInPlugin {
        +string GUID
        +string Name
        +Version Version
    }

    class BepInDependency {
        +string DependencyGUID
        +DependencyFlags Flags
        +Range VersionRange
    }

    BaseChainloader --> TypeLoader : uses
    BaseChainloader --> BepInPlugin : manages metadata
    BasePlugin --> BepInPlugin : configured by
    BepInDependency --> BepInPlugin : references
```

Sources:
- [BepInEx.Core/Contract/Attributes.cs:19-76]()
- [Runtimes/NET/BepInEx.NET.Common/BasePlugin.cs:7-30]()
- [BepInEx.Preloader.Core/Patching/Attributes.cs:12-80]()

## Plugin Discovery and Loading Pipeline

The plugin loading process is managed by `BaseChainloader` in coordination with `TypeLoader`, scanning plugin assemblies using `Mono.Cecil` to extract metadata and resolve execution order.

Title: "Plugin Discovery and Loading Sequence"
```mermaid
sequenceDiagram
    participant BaseChainloader as "BaseChainloader"
    participant TypeLoader as "TypeLoader"
    participant AssemblyScan as "Assembly Scan"

    BaseChainloader->>BaseChainloader: Execute()
    BaseChainloader->>BaseChainloader: DiscoverPlugins()
    BaseChainloader->>TypeLoader: FindPluginTypes()
    TypeLoader->>AssemblyScan: Scan plugin DLLs
    TypeLoader->>TypeLoader: Extract BepInPlugin metadata via Cecil
    TypeLoader-->>BaseChainloader: Return discovered plugin definitions
    BaseChainloader->>BaseChainloader: ModifyLoadOrder()
    BaseChainloader->>BaseChainloader: LoadPlugins()
```

Sources:
- [BepInEx.Core/Contract/Attributes.cs:66-76]()
- [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs:9-21]()

## Plugin Attributes and Metadata

Plugins are identified and configured using declarative attributes placed on plugin classes. These attributes define unique identifiers, human-friendly names, semantic versions, target processes, and dependencies.

For detailed documentation on attribute parameters, GUID formatting rules, process filtering, and metadata parsing, see [Plugin Attributes and Metadata](#3.1.1).

Sources:
- [BepInEx.Core/Contract/Attributes.cs:19-179]()
- [BepInEx.Preloader.Core/Patching/Attributes.cs:12-106]()

## Dependencies and Incompatibilities

BepInEx supports hard and soft dependencies, semantic version range matching, and plugin incompatibility declarations. The chainloader builds a directed graph of these requirements and performs topological sorting to determine the execution sequence.

For detailed information on version range syntax, dependency flags, graph resolution algorithms, and error reporting, see [Dependencies and Incompatibilities](#3.1.2).

Sources:
- [BepInEx.Core/Contract/Attributes.cs:82-179]()

## Plugin Lifecycle and Base Classes

Plugins inherit from environment-specific base classes that expose logging sources, configuration files, and patching hooks. For example, `BasePlugin` initializes a dedicated `ManualLogSource`, a scoped `ConfigFile`, and a `Harmony` instance upon construction.

```csharp
public abstract class BasePlugin
{
    protected BasePlugin()
    {
        var metadata = MetadataHelper.GetMetadata(this);
        HarmonyInstance = new Harmony("BepInEx.Plugin." + metadata.GUID);
        Log = Logger.CreateLogSource(metadata.Name);
        Config = new ConfigFile(Utility.CombinePaths(Paths.ConfigPath, metadata.GUID + ".cfg"), false, metadata);
    }
    // ...
}
```

Sources:
- [Runtimes/NET/BepInEx.NET.Common/BasePlugin.cs:7-30]()

---

# Page: Plugin Attributes and Metadata

# Plugin Attributes and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Bootstrap/BaseChainloader.cs](BepInEx.Core/Bootstrap/BaseChainloader.cs)
- [BepInEx.Core/Contract/Attributes.cs](BepInEx.Core/Contract/Attributes.cs)
- [BepInEx.Core/Contract/PluginInfo.cs](BepInEx.Core/Contract/PluginInfo.cs)
- [BepInEx.Preloader.Core/Patching/Attributes.cs](BepInEx.Preloader.Core/Patching/Attributes.cs)
- [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs](BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs)

</details>



This page documents the attribute system used to define plugins in BepInEx and the metadata they provide. These attributes are essential for proper plugin identification, dependency management, and loading. For information about how plugins are loaded, see [Chainloader and Bootstrap](#3.2), and for information about plugin dependencies, see [Dependencies and Incompatibilities](#3.1.2).

## Overview

BepInEx uses C# attributes to mark classes as plugins and to define important metadata about them. These attributes are analyzed during plugin discovery and used to create a structured loading order, enforce dependencies, and verify compatibility.

```mermaid
classDiagram
    class BepInPlugin {
        +string GUID
        +string Name
        +Version Version
        +BepInPlugin(string GUID, string Name, string Version)
    }
    
    class BepInDependency {
        +string DependencyGUID
        +DependencyFlags Flags
        +Range VersionRange
        +BepInDependency(string DependencyGUID, DependencyFlags Flags)
        +BepInDependency(string guid, string version)
        +enum DependencyFlags
    }
    
    class BepInIncompatibility {
        +string IncompatibilityGUID
        +BepInIncompatibility(string IncompatibilityGUID)
    }
    
    class BepInProcess {
        +string ProcessName
        +BepInProcess(string ProcessName)
    }
    
    class PluginInfo {
        +BepInPlugin Metadata
        +IEnumerable~BepInProcess~ Processes
        +IEnumerable~BepInDependency~ Dependencies
        +IEnumerable~BepInIncompatibility~ Incompatibilities
        +string Location
        +object Instance
        +string TypeName
    }
    
    PluginInfo --> "1" BepInPlugin : contains
    PluginInfo --> "*" BepInProcess : contains
    PluginInfo --> "*" BepInDependency : contains
    PluginInfo --> "*" BepInIncompatibility : contains
```

Sources: [BepInEx.Core/Contract/Attributes.cs:12-234](), [BepInEx.Core/Contract/PluginInfo.cs:8-117]()

## Core Plugin Attributes

### BepInPlugin (Required)

The `BepInPlugin` attribute is **mandatory** for all plugins and provides the core identity information. It must be applied to the main plugin class.

```csharp
[BepInPlugin("com.example.plugin", "Example Plugin", "1.0.0")]
public class ExamplePlugin : BaseUnityPlugin
{
    // Plugin code
}
```

The attribute has three required parameters:

| Parameter | Description | Rules |
|-----------|-------------|-------|
| GUID | Unique identifier | Must only contain alphanumeric characters, dots, underscores, and hyphens |
| Name | Human-readable name | Should be descriptive and user-friendly |
| Version | Plugin version | Uses semantic versioning (SemVer) |

If any of these parameters are invalid (e.g., empty GUID, null name, invalid version format), the plugin will be skipped during loading. The `TryParseLongVersion` method [BepInEx.Core/Contract/Attributes.cs:48-64]() handles parsing the version string, falling back to a `System.Version` parse if `SemanticVersioning.Version.TryParse` fails.

Sources: [BepInEx.Core/Contract/Attributes.cs:19-76](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:53-70]()

### BepInProcess (Optional)

The `BepInProcess` attribute specifies which game processes the plugin should run on. If not specified, the plugin will run on all processes.

```csharp
[BepInPlugin("com.example.plugin", "Example Plugin", "1.0.0")]
[BepInProcess("GameExecutable.exe")]
[BepInProcess("AlternateExecutable.exe")]
public class ExamplePlugin : BaseUnityPlugin
{
    // Plugin code
}
```

You can apply multiple `BepInProcess` attributes to target multiple executables. If at least one of them matches the current process name, the plugin will be loaded.

Sources: [BepInEx.Core/Contract/Attributes.cs:214-234](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:245-258]()

### BepInDependency (Optional)

The `BepInDependency` attribute defines dependencies on other plugins. This ensures that dependent plugins are loaded in the correct order.

```csharp
[BepInPlugin("com.example.plugin", "Example Plugin", "1.0.0")]
[BepInDependency("com.example.dependency", BepInDependency.DependencyFlags.HardDependency)]
[BepInDependency("com.example.optional", BepInDependency.DependencyFlags.SoftDependency)]
[BepInDependency("com.example.versioned", ">=2.0.0")]
public class ExamplePlugin : BaseUnityPlugin
{
    // Plugin code
}
```

Dependencies can be defined as either:
- **Hard dependencies** (default): The plugin will not load if the dependency is missing. This is represented by `DependencyFlags.HardDependency` [BepInEx.Core/Contract/Attributes.cs:94]().
- **Soft dependencies**: The plugin will still load even if the dependency is missing. This is represented by `DependencyFlags.SoftDependency` [BepInEx.Core/Contract/Attributes.cs:99]().
- **Version-specific dependencies**: The plugin requires a specific version range of the dependency. This uses `SemanticVersioning.Range` [BepInEx.Core/Contract/Attributes.cs:151]() for parsing.

For version-specific dependencies, BepInEx uses the semantic versioning range format (e.g., `>=1.0.0`, `^2.0.0`, `~1.2.0`). The constructor `BepInDependency(string guid, string version)` [BepInEx.Core/Contract/Attributes.cs:135]() is used for versioned dependencies, which internally calls `Range.Parse(version)` [BepInEx.Core/Contract/Attributes.cs:138]().

Sources: [BepInEx.Core/Contract/Attributes.cs:82-172](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:346-400]()

### BepInIncompatibility (Optional)

The `BepInIncompatibility` attribute specifies plugins that are incompatible with the current plugin. If any incompatible plugins are loaded, the current plugin will not load.

```csharp
[BepInPlugin("com.example.plugin", "Example Plugin", "1.0.0")]
[BepInIncompatibility("com.example.incompatible")]
public class ExamplePlugin : BaseUnityPlugin
{
    // Plugin code
}
```

Sources: [BepInEx.Core/Contract/Attributes.cs:177-208](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:266-291]()

## Patcher Plugin Attributes

Patcher plugins, which operate during the preloader phase, use a separate set of attributes to define their metadata and targeting information.

### PatcherPluginInfoAttribute (Required for Patcher Plugins)

The `PatcherPluginInfoAttribute` is analogous to `BepInPlugin` but is used specifically for patcher plugins. It provides the unique identifier, name, and version for a patcher plugin.

```csharp
[PatcherPluginInfo("com.example.patcher", "Example Patcher", "1.0.0")]
public class ExamplePatcher
{
    // Patcher code
}
```

Like `BepInPlugin`, it requires a GUID, Name, and Version. The `TryParseLongVersion` method [BepInEx.Preloader.Core/Patching/Attributes.cs:41-57]() handles version parsing.

Sources: [BepInEx.Preloader.Core/Patching/Attributes.cs:9-79]()

### TargetAssemblyAttribute (Optional for Patcher Methods)

The `TargetAssemblyAttribute` specifies which assembly a patcher method intends to modify.

```csharp
[TargetAssembly("Assembly-CSharp.dll")]
public static void PatchMethod(AssemblyDefinition assembly)
{
    // Patch logic
}
```

The `TargetAssembly` property [BepInEx.Preloader.Core/Patching/Attributes.cs:105]() holds the short filename of the assembly. A special constant `TargetAssemblyAttribute.AllAssemblies` [BepInEx.Preloader.Core/Patching/Attributes.cs:91]() can be used to target all possible assemblies.

Sources: [BepInEx.Preloader.Core/Patching/Attributes.cs:85-106]()

### TargetTypeAttribute (Optional for Patcher Methods)

The `TargetTypeAttribute` allows a patcher method to target a specific type within an assembly.

```csharp
[TargetType("Assembly-CSharp.dll", "Namespace.ClassName")]
public static void PatchSpecificType(AssemblyDefinition assembly)
{
    // Patch logic for a specific type
}
```

This attribute takes both the `TargetAssembly` [BepInEx.Preloader.Core/Patching/Attributes.cs:125]() and the full `TargetType` name [BepInEx.Preloader.Core/Patching/Attributes.cs:130]() as parameters.

Sources: [BepInEx.Preloader.Core/Patching/Attributes.cs:111-131]()

## Plugin Metadata Processing

The diagram below illustrates how BepInEx processes plugin attributes and builds the plugin metadata structure:

```mermaid
flowchart TD
    A["AssemblyDiscovery"] --> B["TypeAnalysis"]
    B --> C{"HasBepInPlugin"}
    C -->|"Yes"| D["ExtractPluginMetadata"]
    C -->|"No"| E["SkipType"]
    
    D --> F["ValidateGUID"]
    F -->|"Valid"| G["ExtractProcessFilters"]
    F -->|"Invalid"| E
    
    G --> H["ExtractDependencies"]
    H --> I["ExtractIncompatibilities"]
    
    I --> J["CreatePluginInfo"]
    J --> K["AddtoPluginList"]
    
    subgraph "ValidationSteps"
        F
        L["ValidateVersion"]
        M["ValidateName"]
    end
    
    F --> L
    L -->|"Valid"| M
    L -->|"Invalid"| E
    M -->|"Valid"| G
    M -->|"Invalid"| E
```

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:28-90]()

## PluginInfo Class

The `PluginInfo` class serves as a container for all plugin metadata and is used throughout the plugin loading process. It encapsulates the following information:

| Property | Type | Description |
|----------|------|-------------|
| Metadata | BepInPlugin | Core plugin information (GUID, name, version) |
| Processes | IEnumerable\<BepInProcess\> | List of processes this plugin targets |
| Dependencies | IEnumerable\<BepInDependency\> | List of plugin dependencies |
| Incompatibilities | IEnumerable\<BepInIncompatibility\> | List of incompatible plugins |
| Location | string | File path to the plugin DLL |
| Instance | object | The instantiated plugin object (null until loaded) |
| TypeName | string | Full name of the plugin class |

The `PluginInfo` class also implements the `ICacheable` interface, allowing BepInEx to cache plugin metadata between game launches to improve loading speed.

Sources: [BepInEx.Core/Contract/PluginInfo.cs:13-117]()

## PatcherPluginMetadata Class

For patcher plugins, the `PatcherPluginMetadata` class [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs:9]() stores cached information about a patcher. It primarily holds the `TypeName` [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs:14]() of the patcher. This class also implements `ICacheable` [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs:9](), enabling efficient caching of patcher information.

Sources: [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs:9-20]()

## Plugin Discovery and Loading

The following diagram illustrates how plugins are discovered, analyzed, and loaded:

```mermaid
sequenceDiagram
    participant Chainloader as BaseChainloader
    participant TypeLoader as TypeLoader
    participant Cecil as MonoCecil
    participant PluginInstance as PluginInstance
    
    Chainloader->>TypeLoader: FindPluginTypes()
    TypeLoader->>Cecil: Read assemblies from plugins directory
    Cecil-->>TypeLoader: Return assembly definitions
    TypeLoader->>Cecil: Analyze types for BepInPlugin attribute
    Cecil-->>TypeLoader: Return matching types
    TypeLoader-->>Chainloader: Return plugin info list
    
    Chainloader->>Chainloader: ModifyLoadOrder()
    Note over Chainloader: Group plugins by GUID<br/>Skip duplicate GUIDs<br/>Filter by process name<br/>Check incompatibilities<br/>Sort by dependencies
    
    loop For each plugin
        Chainloader->>Chainloader: Check dependencies
        Chainloader->>PluginInstance: Load plugin
        PluginInstance-->>Chainloader: Return plugin instance
        Chainloader->>Chainloader: Store in Plugins dictionary
    end
```

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:188-427]()

## Best Practices

### GUID Conventions

The plugin GUID should be globally unique and follow these conventions:
- Use reverse domain notation (e.g., `com.company.project.plugin`)
- Keep it consistent between versions
- Only use alphanumeric characters, dots, underscores, and hyphens

### Version Management

- Use semantic versioning (SemVer) for your plugin versions
- Increment the version number for each release
- Major version changes indicate breaking changes
- Minor version changes indicate new features
- Patch version changes indicate bug fixes

### Dependency Management

- Only declare hard dependencies when your plugin absolutely requires another plugin
- Use soft dependencies when your plugin can function without the dependency
- Be specific with version requirements when necessary
- Test your plugin both with and without its soft dependencies

### Process Targeting

- Only specify process names if your plugin is designed for specific executables
- For multi-executable games, consider which processes actually need your plugin
- Test your plugin on all targeted processes

## Technical Implementation

BepInEx uses Mono.Cecil to analyze assemblies and extract plugin metadata at runtime. The metadata is then used to create a dependency graph, which determines the order in which plugins are loaded.

The `BaseChainloader` class handles the overall plugin loading process and validation checks. The `MetadataHelper` class provides utilities for working with custom attributes.

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:28-90](), [BepInEx.Core/Contract/Attributes.cs:12-234]()

## Common Issues and Troubleshooting

### Plugin Not Loading

If your plugin isn't loading, check the following:
- Ensure the `BepInPlugin` attribute is present and has valid parameters
- Check that the GUID doesn't contain invalid characters
- Verify that the version string is in a valid format
- If using `BepInProcess`, confirm that the process name is correct
- Check the BepInEx console or log for specific errors

### Dependency Issues

If your plugin has dependency issues:
- Ensure all hard dependencies are installed
- Check that version requirements for dependencies are met
- Verify that there are no circular dependencies
- Look for incompatibility conflicts

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:346-400]()

---

# Page: Dependencies and Incompatibilities

# Dependencies and Incompatibilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Bootstrap/BaseChainloader.cs](BepInEx.Core/Bootstrap/BaseChainloader.cs)
- [BepInEx.Core/Contract/Attributes.cs](BepInEx.Core/Contract/Attributes.cs)
- [BepInEx.Core/Contract/PluginInfo.cs](BepInEx.Core/Contract/PluginInfo.cs)
- [BepInEx.Preloader.Core/Patching/Attributes.cs](BepInEx.Preloader.Core/Patching/Attributes.cs)
- [BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs](BepInEx.Preloader.Core/Patching/PatcherPluginMetadata.cs)

</details>



This document explains how BepInEx handles plugin dependencies and incompatibilities at the framework level. It covers the attribute system for declaring dependencies between plugins (`BepInDependency`), incompatibility handling (`BepInIncompatibility`), semantic version range parsing, hard versus soft dependencies, and the resolution pipeline implemented within `BaseChainloader<TPlugin>` that ensures plugins load in correct topological order.

For information about the broader plugin loading pipeline, see [Chainloader and Bootstrap](#3.2). For details on plugin metadata attributes like `BepInPlugin`, see [Plugin Attributes and Metadata](#3.1.1).

---

## Overview

BepInEx provides a declarative attribute-based system for expressing dependencies and incompatibilities between plugins. Plugin authors annotate plugin classes with `BepInDependency` and `BepInIncompatibility`, and the chainloader parses these using Mono.Cecil during plugin discovery to execute validation, filtering, and topological sorting before instantiation.

```mermaid
graph TB
    PluginClass["Plugin Class with Attributes<br/>(BaseUnityPlugin)"]
    Discovery["BaseChainloader<TPlugin>.ToPluginInfo()"]
    PluginInfo["PluginInfo Object"]
    ModifyLoadOrder["BaseChainloader<TPlugin>.ModifyLoadOrder()"]
    TopologicalSort["Utility.TopologicalSort()"]
    LoadPlugins["BaseChainloader<TPlugin>.LoadPlugins()"]
    ValidationLoop["Runtime Dependency Validation Loop"]
    
    PluginClass -->|"Scanned by"| Discovery
    Discovery -->|"Returns"| PluginInfo
    PluginInfo -->|"Exposes Dependencies[]<br/>and Incompatibilities[]"| ModifyLoadOrder
    ModifyLoadOrder -->|"Filters conflicts"| TopologicalSort
    TopologicalSort -->|"Outputs sorted GUIDs"| LoadPlugins
    LoadPlugins -->|"Invokes"| ValidationLoop
    ValidationLoop -->|"Verifies hard dependencies<br/>and SemVer ranges"| ValidationLoop
```
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:28-90](), [BepInEx.Core/Contract/Attributes.cs:82-208](), [BepInEx.Core/Contract/PluginInfo.cs:13-35]()

---

## BepInDependency Attribute

The `BepInDependency` attribute declares that a plugin depends on another plugin. Dependencies are loaded prior to the dependent plugin.

### Basic Usage

```csharp
[BepInPlugin("com.example.myplugin", "My Plugin", "1.0.0")]
[BepInDependency("com.example.library")]  // Hard dependency
public class MyPlugin : BaseUnityPlugin { }
```

### Hard vs Soft Dependencies

The `DependencyFlags` enum distinguishes between two types of dependencies:

| Flag | Behavior | Use Case |
|------|----------|----------|
| `HardDependency` | Plugin will not load if dependency is missing or version mismatch occurs | Required functionality, will crash or fail without it |
| `SoftDependency` | Plugin loads even if dependency is absent, but dependency loads first if present | Optional integrations, compatibility bridges |

```csharp
// Hard dependency (default)
[BepInDependency("com.example.required", BepInDependency.DependencyFlags.HardDependency)]

// Soft dependency
[BepInDependency("com.example.optional", BepInDependency.DependencyFlags.SoftDependency)]
```
Sources: [BepInEx.Core/Contract/Attributes.cs:82-114](), [BepInEx.Core/Contract/Attributes.cs:88-100]()

### Version Ranges

When specifying a version range, the dependency is automatically treated as a hard dependency. Version ranges use semantic versioning syntax via the `SemanticVersioning.Range` library.

```csharp
// Exact version
[BepInDependency("com.example.library", "1.2.3")]

// Minimum version
[BepInDependency("com.example.library", ">=1.0.0")]

// Range
[BepInDependency("com.example.library", ">=1.0.0 <2.0.0")]

// Compatible versions (^)
[BepInDependency("com.example.library", "^1.2.3")]  // >=1.2.3 <2.0.0
```

The `VersionRange` property stores the parsed range using the `SemanticVersioning.Range` type. The chainloader validates that the loaded plugin version satisfies this range.
Sources: [BepInEx.Core/Contract/Attributes.cs:116-143](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:362-364]()

### Metadata Extraction via Mono.Cecil

Dependencies are extracted from compiled plugin assemblies using Mono.Cecil during the discovery phase via `BepInDependency.FromCecilType`:

```mermaid
graph LR
    CecilType["TypeDefinition<br/>(Mono.Cecil)"]
    FromCecilType["BepInDependency.FromCecilType()"]
    CustomAttrs["CustomAttribute[]"]
    DependencyList["IEnumerable&lt;BepInDependency&gt;"]
    TargetPluginInfo["PluginInfo.Dependencies"]
    
    CecilType -->|"Reads attributes"| FromCecilType
    FromCecilType -->|"Parses arguments"| CustomAttrs
    CustomAttrs -->|"Constructs"| DependencyList
    DependencyList -->|"Assigned to"| TargetPluginInfo
```
Sources: [BepInEx.Core/Contract/Attributes.cs:171-179](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:73-74]()

---

## BepInIncompatibility Attribute

The `BepInIncompatibility` attribute declares that a plugin cannot coexist with another plugin identified by its GUID. If both plugins are present, the one processed later will be skipped.

### Usage

```csharp
[BepInPlugin("com.example.newimpl", "New Implementation", "2.0.0")]
[BepInIncompatibility("com.example.oldimpl")]  // Cannot load with old implementation
public class NewPlugin : BaseUnityPlugin { }
```

Multiple incompatibilities can be declared by stacking the attribute:

```csharp
[BepInIncompatibility("com.example.conflictA")]
[BepInIncompatibility("com.example.conflictB")]
public class MyPlugin : BaseUnityPlugin { }
```

### Incompatibility Resolution

During load order modification, the chainloader evaluates each plugin's incompatibilities against:
1. Plugins already loaded into the active session (`Plugins` dictionary).
2. Plugins currently being processed in the active discovery batch (`pluginsByGuid` dictionary).

If any incompatible plugin is detected, the current plugin is removed from the load queue, and an error entry is logged to `DependencyErrors`.
Sources: [BepInEx.Core/Contract/Attributes.cs:174-208](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:266-284]()

---

## Dependency Resolution Algorithm

The chainloader processes discovered plugins through several structured stages prior to instantiation.

### Stage 1: Version Selection

When multiple plugins with identical GUIDs are discovered across assemblies, only the highest version is selected for loading. Older or duplicate versions are skipped.
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:226-264]()

### Stage 2: Process Filtering

Plugins marked with `BepInProcess` attributes are filtered against the active process name (`Paths.ProcessName`). If process filters are defined and none match the current executable, the plugin is skipped.
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:246-258]()

### Stage 3: Incompatibility Filtering

The chainloader checks incompatibilities against already loaded plugins and active batch members, pruning conflicting entries.
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:266-284]()

### Stage 4: BepInEx Version Check

The chainloader verifies that each plugin targets a compatible BepInEx version by reading `TargettedBepInExVersion` from the assembly's reference to `BepInEx.Core`.

Version compatibility rules:
- Major version must match exactly (`pluginTarget.Major != CurrentAssemblyVersion.Major`).
- Minor version must not exceed the current BepInEx minor version.
- Build number must not exceed the current BepInEx build if minor versions match.

```csharp
// From BaseChainloader.cs
if (pluginTarget.Major != CurrentAssemblyVersion.Major) return true;  // Incompatible
if (pluginTarget.Minor > CurrentAssemblyVersion.Minor) return true;   // Incompatible
if (pluginTarget.Minor < CurrentAssemblyVersion.Minor) return false;  // Compatible
return pluginTarget.Build > CurrentAssemblyVersion.Build;             // Check build
```

If a target version mismatch occurs, a warning is logged, though execution may proceed unless constrained by hard rules.
Sources: [BepInEx.Core/Contract/PluginInfo.cs:48](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:76-78](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:102-110](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:285-291]()

### Stage 5: Topological Sort

The surviving plugins are sorted using `Utility.TopologicalSort` to establish a dependency-safe load order. This ensures dependency `B` loads before dependent `A`.
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:261-262](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:295-305]()

---

## Runtime Dependency Validation

Even after topological sorting, each plugin's dependencies are validated during the loading phase inside `LoadPlugins`.

### Validation Loop Flow

```mermaid
sequenceDiagram
    participant Chainloader as BaseChainloader<TPlugin>
    participant Validator as Runtime Validation Loop
    participant Store as Plugins / processedPlugins
    
    Chainloader->>Validator: Iterate sorted PluginInfo list
    loop For each plugin and dependency
        Validator->>Store: Query dependency GUID existence
        alt Dependency exists
            Validator->>Validator: Validate VersionRange satisfaction
        else Dependency missing
            Validator->>Validator: Check if HardDependency
        end
        alt Check fails & HardDependency
            Validator->>Chainloader: Mark plugin invalid / add to missingDependencies
        else Check passes
            Validator->>Chainloader: Proceed to instantiation
        end
    end
```
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:343-424]()

### Dependency Existence Check

```csharp
// Check if dependency was processed in this batch
var dependencyExists = processedPlugins.TryGetValue(dependency.DependencyGUID, out var pluginVersion);

// Or if it was loaded in a previous batch
if (!dependencyExists)
{
    dependencyExists = Plugins.TryGetValue(dependency.DependencyGUID, out var pluginInfo);
    pluginVersion = pluginInfo?.Metadata.Version;
}
```
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:121](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:353-360]()

### Version Range Validation

If a dependency specifies a `VersionRange`, the resolved version must satisfy it:

```csharp
if (!dependencyExists || 
    dependency.VersionRange != null && !dependency.VersionRange.IsSatisfied(pluginVersion))
{
    if (IsHardDependency(dependency))
        missingDependencies.Add(dependency);
}
```
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:362-368]()

### Invalid Dependency Chain Detection

If a plugin depends on another plugin that failed its initialization checks, the dependent plugin is skipped to prevent cascading faults:

```csharp
if (invalidPlugins.Contains(dependency.DependencyGUID) && IsHardDependency(dependency))
{
    dependsOnInvalidPlugin = true;
    break;
}
```
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:372-376](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:381-388]()

---

## Error Messages and Diagnostics

The chainloader accumulates dependency errors in the `DependencyErrors` collection, surfacing detailed error descriptions.

| Error Type | Message Format | Cause |
|------------|----------------|-------|
| Incompatibility | `Could not load [Plugin] because it is incompatible with: [list]` | Plugin conflicts with an active plugin |
| Version Mismatch | `Plugin [Plugin] targets a wrong version of BepInEx (...)` | Incompatible BepInEx core dependency |
| Missing Dependency | `Could not load [Plugin] because it has missing dependencies: [list]` | Hard dependency not found or version unsatisfied |
| Invalid Chain | `Skipping [Plugin] because it has a dependency that was not loaded.` | Cascading failure from a broken dependency link |

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:127](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:280-283](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:287-290](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:390-399]()

---

## Caching of Dependency Metadata

Dependency and incompatibility attributes implement the `ICacheable` interface, enabling caching by `TypeLoader` to optimize startup performance.

### Serialization Format

```csharp
// BepInDependency serialization implementation
void Save(BinaryWriter bw)
{
    bw.Write(DependencyGUID);
    bw.Write((int)Flags);
    bw.Write(VersionRange?.ToString() ?? string.Empty);
}

// BepInIncompatibility serialization implementation
void Save(BinaryWriter bw) => bw.Write(IncompatibilityGUID);
```

Cached metadata is stored in disk cache files such as `BepInEx/cache/chainloader_typeloader.dat`.
Sources: [BepInEx.Core/Contract/Attributes.cs:155-159](), [BepInEx.Core/Contract/Attributes.cs:195-197](), [BepInEx.Core/Contract/PluginInfo.cs:64-72]()

---

## Best Practices

1. **Use Semantic Versioning** - Ensure plugin version strings conform to SemVer to allow robust range matching.
2. **Declare Hard Dependencies Explicitly** - Prevent silent failures by enforcing required libraries via `BepInDependency`.
3. **Utilize Soft Dependencies for Optional Features** - Keep core logic functional when optional enhancement mods are missing.
4. **Monitor `DependencyErrors`** - Inspect chainloader diagnostics when troubleshooting missing plugin loads.

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:127]()

---

# Page: Chainloader and Bootstrap

# Chainloader and Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Bootstrap/BaseChainloader.cs](BepInEx.Core/Bootstrap/BaseChainloader.cs)
- [BepInEx.Core/Contract/PluginInfo.cs](BepInEx.Core/Contract/PluginInfo.cs)
- [Runtimes/NET/BepInEx.NET.Common/NetChainloader.cs](Runtimes/NET/BepInEx.NET.Common/NetChainloader.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs)
- [Runtimes/Unity/BepInEx.Unity.Mono/Bootstrap/UnityChainloader.cs](Runtimes/Unity/BepInEx.Unity.Mono/Bootstrap/UnityChainloader.cs)

</details>



The Chainloader is BepInEx's plugin loader and orchestrator. It discovers, validates, resolves dependencies for, and loads all user plugins at runtime. This document covers the `BaseChainloader<TPlugin>` base class, the `TypeLoader` assembly scanning system, and the complete plugin loading pipeline from initialization through plugin instantiation.

For detailed information about plugin discovery and the caching mechanism, see [Plugin Discovery and Caching](#3.2.1). For dependency resolution algorithms and topological sorting, see [Dependency Resolution](#3.2.2). For information about plugin attributes and metadata, see [Plugin Attributes and Metadata](#3.1.1).

## Overview

The Chainloader is the central component responsible for loading all plugins in a BepInEx-enabled application. It bridges the gap between the preloader layer (which handles assembly patching) and the runtime layer (which executes plugin code). Every runtime target (Unity Mono, Unity IL2CPP, .NET Framework, .NET Core) implements its own chainloader by inheriting from `BaseChainloader<TPlugin>`.

**Key Responsibilities:**
- Discovering plugin assemblies in the plugin directory
- Scanning assemblies for valid plugin types
- Validating plugin metadata (GUID, version, name)
- Filtering plugins by process name and compatibility
- Resolving plugin dependencies and incompatibilities
- Loading plugins in dependency order
- Instantiating and initializing plugin instances
- Managing plugin lifecycle events

```mermaid
graph TB
    subgraph "Preloader Phase"
        Preloader["Preloader"]
        AssemblyPatcher["AssemblyPatcher"]
    end
    
    subgraph "Core Framework"
        BaseChainloader["BaseChainloader<TPlugin>"]
        TypeLoader["TypeLoader"]
        PluginInfo["PluginInfo"]
    end
    
    subgraph "Runtime Implementations"
        UnityChainloader["UnityChainloader<br/>(BaseUnityPlugin)"]
        IL2CPPChainloader["IL2CPPChainloader<br/>(BasePlugin)"]
        NETChainloader[".NET Chainloaders<br/>(BasePlugin)"]
    end
    
    subgraph "User Content"
        UserPlugins["User Plugins"]
    end
    
    Preloader --> AssemblyPatcher
    AssemblyPatcher --> BaseChainloader
    BaseChainloader --> TypeLoader
    TypeLoader --> PluginInfo
    
    BaseChainloader --> UnityChainloader
    BaseChainloader --> IL2CPPChainloader
    BaseChainloader --> NETChainloader
    
    UnityChainloader --> UserPlugins
    IL2CPPChainloader --> UserPlugins
    NETChainloader --> UserPlugins
```

**Diagram: Chainloader Architecture within BepInEx**

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:15-121](), [BepInEx.Core/Bootstrap/PluginInfo.cs:13-48]()

## BaseChainloader<TPlugin> Architecture

`BaseChainloader<TPlugin>` is an abstract generic base class that provides the core plugin loading logic. The generic type parameter `TPlugin` specifies the base type that all plugins must inherit from in that runtime environment.

### Class Structure

```mermaid
classDiagram
    class BaseChainloader~TPlugin~ {
        +Dictionary~string, PluginInfo~ Plugins
        +List~string~ DependencyErrors
        +event Action~PluginInfo~ PluginLoaded
        +event Action Finished
        +Initialize(string gameExePath)
        +Execute()
        +LoadPlugins(string[] paths) IList~PluginInfo~
        #DiscoverPlugins() IList~PluginInfo~
        #ModifyLoadOrder(IList~PluginInfo~) IList~PluginInfo~
        #LoadPlugin(PluginInfo, Assembly) TPlugin*
        +ToPluginInfo(TypeDefinition, string) PluginInfo$
    }
    
    class UnityChainloader {
        +GameObject ManagerObject$
        +BaseUnityPlugin LoadPlugin()
    }
    
    class IL2CPPChainloader {
        +BasePlugin LoadPlugin()
    }
    
    class NetChainloader {
        +BasePlugin LoadPlugin()
    }
    
    BaseChainloader~TPlugin~ <|-- UnityChainloader
    BaseChainloader~TPlugin~ <|-- IL2CPPChainloader
    BaseChainloader~TPlugin~ <|-- NetChainloader
    BaseChainloader~TPlugin~ ..> PluginInfo : manages
```

**Diagram: BaseChainloader Class Hierarchy**

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:15-138](), [Runtimes/Unity/BepInEx.Unity.Mono/Bootstrap/UnityChainloader.cs:24-174](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs:18-146](), [Runtimes/NET/BepInEx.NET.Common/NetChainloader.cs:8-28]()

### Core Properties and Collections

| Property | Type | Description |
|----------|------|-------------|
| `Plugins` | `Dictionary<string, PluginInfo>` | All successfully loaded plugins indexed by GUID |
| `DependencyErrors` | `List<string>` | Error messages for plugins that failed to load |
| `PluginLoaded` | `event Action<PluginInfo>` | Fired after each plugin is successfully loaded |
| `Finished` | `event Action` | Fired after all plugins have been processed |

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:121-137]()

### Static Helper Methods

The `BaseChainloader<TPlugin>` provides several static methods for validating plugin metadata:

- **`ToPluginInfo(TypeDefinition type, string assemblyLocation)`** - Converts a Cecil `TypeDefinition` to a `PluginInfo` instance, validating subtype constraints, GUID formatting, version values, and process/dependency metadata [BepInEx.Core/Bootstrap/BaseChainloader.cs:28-90]().
- **`HasBepinPlugins(AssemblyDefinition ass)`** - Quick check to determine if an assembly potentially contains BepInEx plugins [BepInEx.Core/Bootstrap/BaseChainloader.cs:92-100]().
- **`PluginTargetsWrongBepin(PluginInfo pluginInfo)`** - Validates if a plugin targets an incompatible BepInEx version [BepInEx.Core/Bootstrap/BaseChainloader.cs:102-110]().

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:28-110]()

## TypeLoader and Assembly Discovery

`TypeLoader` is a static utility class that handles assembly scanning, type discovery, and metadata caching using Mono.Cecil without loading assemblies into the primary AppDomain. 

For deep technical details on assembly scanning, Cecil resolution, and binary metadata caching, see [Plugin Discovery and Caching](#3.2.1).

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:197-211]()

## Initialization Process

The chainloader initialization follows a specific sequence that sets up paths and logging infrastructure before plugin loading:

```mermaid
sequenceDiagram
    participant Entry as "Entry Point"
    participant CL as "Chainloader"
    participant Paths as "Paths"
    participant Logger as "Logger"
    participant Console as "ConsoleManager"
    
    Entry->>CL: Initialize(gameExePath)
    
    alt gameExePath provided
        CL->>Paths: SetExecutablePath(gameExePath)
    end
    
    CL->>CL: InitializeLoggers()
    
    alt Console enabled
        CL->>Console: CreateConsole()
        CL->>Logger: Add ConsoleLogListener
        CL->>Console: SetConsoleTitle(ConsoleTitle)
    end
    
    alt Disk logging enabled
        CL->>Logger: Add DiskLogListener
    end
    
    CL->>CL: Create plugin directories
    
    CL->>Logger: Log "Chainloader initialized"
```

**Diagram: Chainloader Initialization Sequence**

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:139-161](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:163-186]()

## Plugin Loading Pipeline

The `Execute()` method orchestrates the complete plugin loading pipeline, transitioning from discovery to sorting and per-plugin instantiation:

- **Discovery:** Scans directories for assemblies containing plugin definitions [BepInEx.Core/Bootstrap/BaseChainloader.cs:197-211]().
- **Filtering & Validation:** Groups by GUID to resolve duplicate versions, checks process name filters, incompatibilities, and target BepInEx versions [BepInEx.Core/Bootstrap/BaseChainloader.cs:219-306]().
- **Topological Sorting:** Orders plugins based on their declaration order and explicit dependencies [BepInEx.Core/Bootstrap/BaseChainloader.cs:270](). For detailed sorting algorithms and version range selection rules, see [Dependency Resolution](#3.2.2).
- **Loading:** Loads assemblies via `Assembly.LoadFrom()`, executes module constructors, and instantiates the plugin objects [BepInEx.Core/Bootstrap/BaseChainloader.cs:334-427]().

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:311-427]()

## Runtime-Specific Implementations

Different runtime targets implement their own chainloaders with platform-specific plugin instantiation:

### Unity Mono: UnityChainloader
`UnityChainloader` inherits from `BaseChainloader<BaseUnityPlugin>` [Runtimes/Unity/BepInEx.Unity.Mono/Bootstrap/UnityChainloader.cs:24](). It creates a persistent `ManagerObject` GameObject and adds plugins as MonoBehaviour components via `GameObject.AddComponent()` [Runtimes/Unity/BepInEx.Unity.Mono/Bootstrap/UnityChainloader.cs:120](), [Runtimes/Unity/BepInEx.Unity.Mono/Bootstrap/UnityChainloader.cs:173-174]().

Sources: [Runtimes/Unity/BepInEx.Unity.Mono/Bootstrap/UnityChainloader.cs:24-174]()

### Unity IL2CPP: IL2CPPChainloader
`IL2CPPChainloader` inherits from `BaseChainloader<BasePlugin>` [Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs:18](). It hooks `il2cpp_runtime_invoke` to trigger plugin execution and interop assembly preloading [Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs:68-94](), and instantiates plugins as standard .NET objects [Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs:138-145]().

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs:18-146]()

### .NET Framework / .NET Core: NetChainloader
`NetChainloader` inherits from `BaseChainloader<BasePlugin>` [Runtimes/NET/BepInEx.NET.Common/NetChainloader.cs:8](). It instantiates plugins as plain C# classes without graphical runtime hooks [Runtimes/NET/BepInEx.NET.Common/NetChainloader.cs:19-28]().

Sources: [Runtimes/NET/BepInEx.NET.Common/NetChainloader.cs:8-28]()

---

# Page: Plugin Discovery and Caching

# Plugin Discovery and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Bootstrap/TypeLoader.cs](BepInEx.Core/Bootstrap/TypeLoader.cs)
- [BepInEx.Core/Utility.cs](BepInEx.Core/Utility.cs)
- [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs](BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs)

</details>



## Purpose and Scope

This document explains how BepInEx discovers plugins and patchers from assemblies and caches their metadata to optimize startup performance via `BepInEx.Bootstrap.TypeLoader`. The discovery process scans directories for plugin assemblies, extracts metadata using Mono.Cecil, and stores it in a binary cache to avoid repeated scanning on subsequent launches.

For information about how discovered plugins are loaded and executed, see [Dependency Resolution](#3.2.2). For details on plugin attributes and metadata structure, see [Plugin Attributes and Metadata](#3.1.1).

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:1-184]()

---

## System Overview

The plugin discovery and caching system consists of three primary components:

1. **`TypeLoader`** - Core scanning and caching engine defined in `BepInEx.Core/Bootstrap/TypeLoader.cs`
2. **`ICacheable` Interface** - Contract for serializable metadata
3. **Hash-Based Validation** - Cache invalidation mechanism using MD5 hashes via `Utility.HashStream`

The system is used by both `BaseChainloader` (for regular plugins) and `AssemblyPatcher` (for patcher plugins) to discover their respective plugin types without loading assemblies into memory prematurely.

### Discovery and Caching Flow

```mermaid
flowchart TD
    Start["TypeLoader.FindPluginTypes<T>()"] --> ScanDir["Directory.GetFiles()"]
    ScanDir --> NextDll["Next DLL File"]
    NextDll --> ReadBytes["File.ReadAllBytes()"]
    ReadBytes --> ComputeHash["Utility.HashStream()"]
    ComputeHash --> CheckCache{"cache.TryGetValue()\n& Hash Matches?"}
    
    CheckCache -->|Yes| UseCached["Use Cached Metadata"]
    CheckCache -->|No| ReadCecil["AssemblyDefinition.ReadAssembly()"]
    
    ReadCecil --> ApplyFilter{"assemblyFilter()\nPasses?"}
    ApplyFilter -->|No| StoreEmpty["Store Empty List"]
    ApplyFilter -->|Yes| ScanTypes["ass.MainModule.Types"]
    
    ScanTypes --> ApplySelector["typeSelector()\nto Each Type"]
    ApplySelector --> CollectMetadata["Collect Metadata"]
    
    UseCached --> MoreDlls{"More DLLs?"}
    StoreEmpty --> MoreDlls
    CollectMetadata --> MoreDlls
    
    MoreDlls -->|Yes| NextDll
    MoreDlls -->|No| SaveCache["TypeLoader.SaveAssemblyCache()"]
    SaveCache --> ReturnResults["Return Dictionary<string, List<T>>"]
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:128-184](), [BepInEx.Core/Utility.cs:1-179]()

---

## TypeLoader Class

The `TypeLoader` class in [BepInEx.Core/Bootstrap/TypeLoader.cs]() is the central component for plugin discovery and caching.

### Key Static Members

| Member | Type | Purpose |
|--------|------|---------|
| `CecilResolver` | `DefaultAssemblyResolver` | Resolves assembly references during Cecil scanning |
| `ReaderParameters` | `ReaderParameters` | Default parameters for Cecil assembly reading |
| `SearchDirectories` | `HashSet<string>` | Additional directories for assembly resolution |
| `AssemblyResolve` | `AssemblyResolveEventHandler` | Event fired when type resolution fails |

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:56-81]()

### FindPluginTypes Method

The primary discovery method has the following signature:

```csharp
public static Dictionary<string, List<T>> FindPluginTypes<T>(
    string directory,
    Func<TypeDefinition, string, T> typeSelector,
    Func<AssemblyDefinition, bool> assemblyFilter = null,
    string cacheName = null
) where T : ICacheable, new()
```

**Parameters:**
- `directory` - Root path to scan for assemblies
- `typeSelector` - Function that converts a `TypeDefinition` to metadata type `T`, returns `null` if type should be skipped
- `assemblyFilter` - Optional quick filter to skip entire assemblies
- `cacheName` - Name of cache file; if `null`, caching is disabled

**Returns:** Dictionary mapping assembly file paths to lists of discovered plugin metadata.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:128-133]()

---

## Discovery Process Details

### Step 1: Directory Scanning

The discovery process begins by recursively scanning the specified directory for all `.dll` files:

```csharp
foreach (var dll in Directory.GetFiles(Path.GetFullPath(directory), "*.dll", SearchOption.AllDirectories))
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:142]()

### Step 2: Hash Computation

For each assembly, the entire file is read into memory and an MD5 hash is computed:

```csharp
using var dllMs = new MemoryStream(File.ReadAllBytes(dll));
var hash = Utility.HashStream(dllMs);
hashes[dll] = hash;
```

The `Utility.HashStream` method processes the stream to compute the hash efficiently without excessive memory allocation.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:145-147]()

### Step 3: Cache Lookup

If a cache name was provided, the system checks if a cached entry exists with a matching hash:

```csharp
if (cache != null && cache.TryGetValue(dll, out var cacheEntry))
    if (hash == cacheEntry.Hash)
    {
        result[dll] = cacheEntry.CacheItems;
        continue;
    }
```

If the hash matches, the cached metadata is used directly, skipping Cecil analysis entirely.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:149-154]()

### Step 4: Cecil Assembly Reading

On a cache miss, the assembly is read using Mono.Cecil's `AssemblyDefinition`:

```csharp
using var ass = AssemblyDefinition.ReadAssembly(dllMs, ReaderParameters);
```

This reads the assembly metadata without loading it into the CLR, avoiding premature type initialization and dependency loading.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:156]()

### Step 5: Assembly Filtering

If an assembly filter was provided, it determines whether the assembly should be examined:

```csharp
if (!assemblyFilter?.Invoke(ass) ?? false)
{
    result[dll] = new List<T>();
    continue;
}
```

This is used to quickly skip assemblies that don't reference BepInEx or don't contain relevant attributes.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:159-163]()

### Step 6: Type Selection

Each type in the assembly's main module is passed to the type selector function:

```csharp
var matches = ass.MainModule.Types
                 .Select(t => typeSelector(t, dll))
                 .Where(t => t != null).ToList();
result[dll] = matches;
```

The type selector examines the type's attributes and base classes to determine if it represents a valid plugin, returning metadata if it does or `null` if it should be skipped.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:165-168]()

### Type Selector Flow

```mermaid
flowchart TD
    TypeDef["TypeDefinition from Cecil"] --> CheckInterface{"type.IsInterface || type.IsAbstract?"}
    CheckInterface -->|Yes| ReturnNull1["Return null"]
    CheckInterface -->|No| CheckBase{"type.IsSubtypeOf()"}
    
    CheckBase -->|No| ReturnNull2["Return null"]
    CheckBase -->|AssemblyResolutionException| ReturnNull3["Return null"]
    CheckBase -->|Yes| ExtractAttr["BepInPluginInfoAttribute.FromCecilType()"]
    
    ExtractAttr --> ValidateGUID{"GUID Valid?"}
    ValidateGUID -->|No| LogWarn1["Log Warning"] --> ReturnNull4["Return null"]
    ValidateGUID -->|Yes| ValidateVersion{"Version Valid?"}
    ValidateVersion -->|No| LogWarn2["Log Warning"] --> ReturnNull5["Return null"]
    ValidateVersion -->|Yes| ExtractDeps["Extract Dependencies and Processes"]
    
    ExtractDeps --> CreateInfo["Create PluginMetadata / PluginInfo"]
    CreateInfo --> Return["Return Metadata"]
```

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:28-90](), [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:66-114]()

---

## Caching System

### ICacheable Interface

The caching system requires metadata types to implement the `ICacheable` interface defined in `BepInEx.Core/Bootstrap/TypeLoader.cs`:

```csharp
public interface ICacheable
{
    void Save(BinaryWriter bw);
    void Load(BinaryReader br);
}
```

This interface defines how plugin metadata is serialized to and deserialized from binary format.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:13-30]()

### CachedAssembly Structure

Cached data for each assembly is stored in a `CachedAssembly<T>` wrapper:

```csharp
public class CachedAssembly<T> where T : ICacheable
{
    public List<T> CacheItems { get; set; }
    public string Hash { get; set; }
}
```

The `Hash` field stores the MD5 hash of the assembly bytes, used to detect when the assembly has been modified.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:32-47]()

### Cache Loading and Saving

The `LoadAssemblyCache<T>` and `SaveAssemblyCache<T>` methods handle disk persistence under `BepInEx/cache/` with the naming pattern `{cacheName}_typeloader.dat`. If caching is disabled via `EnableAssemblyCache`, `LoadAssemblyCache` returns `null` and `SaveAssemblyCache` is bypassed.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:68-72](), [BepInEx.Core/Bootstrap/TypeLoader.cs:185-280]()

---

## Cecil Assembly Resolution

### Resolution Strategy

The `TypeLoader` configures a `DefaultAssemblyResolver` to handle assembly references during scanning:

```csharp
static TypeLoader()
{
    CecilResolver = new DefaultAssemblyResolver();
    ReaderParameters = new ReaderParameters { AssemblyResolver = CecilResolver };
    CecilResolver.ResolveFailure += CecilResolveOnFailure;
}
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:75-81]()

### Resolution Search Paths

When Cecil needs to resolve an assembly reference, `CecilResolveOnFailure` searches multiple directories:

1. `Paths.BepInExAssemblyDirectory`
2. `Paths.PluginPath`
3. `Paths.PatcherPluginPath`
4. `Paths.ManagedPath`
5. Any directories in `TypeLoader.SearchDirectories`

```csharp
var resolveDirs = new[]
{
    Paths.BepInExAssemblyDirectory,
    Paths.PluginPath,
    Paths.PatcherPluginPath,
    Paths.ManagedPath
}.Concat(SearchDirectories);
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:83-109]()

### Assembly Resolution Flow

```mermaid
flowchart LR
    AssemblyRef["AssemblyNameReference"] --> CecilResolve["TypeLoader.CecilResolveOnFailure()"]
    CecilResolve --> SearchBepInEx["Search BepInExAssemblyDirectory"]
    SearchBepInEx --> Found1{"Found?"}
    Found1 -->|Yes| Return1["Return AssemblyDefinition"]
    Found1 -->|No| SearchPlugin["Search PluginPath"]
    
    SearchPlugin --> Found2{"Found?"}
    Found2 -->|Yes| Return2["Return AssemblyDefinition"]
    Found2 -->|No| SearchPatcher["Search PatcherPluginPath"]
    
    SearchPatcher --> Found3{"Found?"}
    Found3 -->|Yes| Return3["Return AssemblyDefinition"]
    Found3 -->|No| SearchManaged["Search ManagedPath"]
    
    SearchManaged --> Found4{"Found?"}
    Found4 -->|Yes| Return4["Return AssemblyDefinition"]
    Found4 -->|No| CustomResolve["Fire AssemblyResolve Event"]
    
    CustomResolve --> Return5["Return Result or null"]
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:83-109]()

---

## Error Handling

### BadImageFormatException

When scanning encounters non-managed assemblies (native DLLs, corrupted files), it catches `BadImageFormatException` and logs at debug level:

```csharp
catch (BadImageFormatException e)
{
    Logger.Log(LogLevel.Debug,
               $"Skipping loading {dll} because it's not a valid .NET assembly. Full error: {e.Message}");
}
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:170-174]()

### AssemblyResolutionException

When examining a type's base class, if Cecil cannot resolve a referenced assembly, the type is silently skipped:

```csharp
catch (AssemblyResolutionException)
{
    return null;
}
```

Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:35-42]()

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:170-178](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:35-42]()

---

## System Integration Diagram

```mermaid
graph TB
    subgraph "Discovery Consumers"
        BaseChainloader["BaseChainloader"]
        AssemblyPatcher["AssemblyPatcher"]
    end
    
    subgraph "TypeLoader System"
        FindPluginTypes["TypeLoader.FindPluginTypes<T>()"]
        LoadCache["TypeLoader.LoadAssemblyCache<T>()"]
        SaveCache["TypeLoader.SaveAssemblyCache<T>()"]
        CecilResolver["TypeLoader.CecilResolveOnFailure()"]
        ReaderParams["TypeLoader.ReaderParameters"]
    end
    
    subgraph "Serialization"
        ICacheable["ICacheable Interface"]
        PluginInfo["PluginInfo"]
        CachedAssembly["CachedAssembly<T>"]
    end
    
    subgraph "Utilities"
        HashStream["Utility.HashStream()"]
        TryResolveDll["Utility.TryResolveDllAssembly()"]
    end
    
    subgraph "File System"
        PluginDir["Paths.PluginPath"]
        PatcherDir["Paths.PatcherPluginPath"]
        CacheDir["Paths.CachePath"]
    end
    
    BaseChainloader -->|"DiscoverPluginsFrom()"| FindPluginTypes
    BaseChainloader -->|"ToPluginInfo, HasBepinPlugins"| FindPluginTypes
    AssemblyPatcher -->|"AddPatchersFromDirectory()"| FindPluginTypes
    AssemblyPatcher -->|"ToPatcherPlugin, HasPatcherPlugins"| FindPluginTypes
    
    FindPluginTypes --> LoadCache
    FindPluginTypes --> SaveCache
    FindPluginTypes --> ReaderParams
    FindPluginTypes --> HashStream
    
    ReaderParams --> CecilResolver
    CecilResolver --> TryResolveDll
    
    LoadCache --> CacheDir
    SaveCache --> CacheDir
    FindPluginTypes --> PluginDir
    FindPluginTypes --> PatcherDir
    
    PluginInfo -.->|implements| ICacheable
    SaveCache -.->|serializes| ICacheable
    LoadCache -.->|deserializes| ICacheable
    LoadCache --> CachedAssembly
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs](), [BepInEx.Core/Bootstrap/BaseChainloader.cs:197-211](), [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:131-222]()

---

# Page: Dependency Resolution

# Dependency Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Bootstrap/BaseChainloader.cs](BepInEx.Core/Bootstrap/BaseChainloader.cs)
- [BepInEx.Core/Bootstrap/TypeLoader.cs](BepInEx.Core/Bootstrap/TypeLoader.cs)
- [BepInEx.Core/Contract/PluginInfo.cs](BepInEx.Core/Contract/PluginInfo.cs)
- [BepInEx.Core/Utility.cs](BepInEx.Core/Utility.cs)
- [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs](BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs)

</details>



## Purpose and Scope

This document details the dependency resolution system in BepInEx, which determines the correct load order for plugins and validates their dependencies before loading. The system ensures that plugins load in an order that satisfies their dependency requirements, detects circular dependencies, and handles version conflicts, incompatibilities, and missing dependencies.

For information about how plugins are discovered and their metadata is cached, see [Plugin Discovery and Caching](). For details on plugin attributes and metadata, see [Plugin Attributes and Metadata]().

Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:15-111]()`

## Overview

Dependency resolution in BepInEx operates as a two-phase system:

1. **Planning Phase** (`ModifyLoadOrder`): Filters plugins, selects versions, checks incompatibilities, and performs topological sorting to determine load order.
2. **Execution Phase** (`LoadPlugins`): Validates dependencies during actual loading and handles load-time failures.

This separation allows the system to detect issues early and provide comprehensive error messages before any plugin code executes.

```mermaid
graph TB
    DiscoverPlugins["DiscoverPlugins()"]
    ModifyLoadOrder["ModifyLoadOrder()"]
    LoadPlugins["LoadPlugins()"]
    
    DiscoverPlugins --> ModifyLoadOrder
    ModifyLoadOrder --> LoadPlugins
    
    subgraph "Planning Phase"
        GroupByGUID["Group by GUID"]
        SelectVersion["Select Highest Version"]
        CheckProcess["Check Process Filters"]
        CheckIncompat["Check Incompatibilities"]
        CheckBepInEx["Check BepInEx Version"]
        TopoSort["Topological Sort"]
        
        ModifyLoadOrder --> GroupByGUID
        GroupByGUID --> SelectVersion
        SelectVersion --> CheckProcess
        CheckProcess --> CheckIncompat
        CheckIncompat --> CheckBepInEx
        CheckBepInEx --> TopoSort
    end
    
    subgraph "Execution Phase"
        ValidateDeps["Validate Dependencies"]
        LoadAssembly["Load Assembly"]
        InstantiatePlugin["Instantiate Plugin"]
        
        LoadPlugins --> ValidateDeps
        ValidateDeps --> LoadAssembly
        LoadAssembly --> InstantiatePlugin
    end
```
Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:15-128]()`

## Plugin Selection and Filtering

### GUID-Based Grouping and Version Selection

The first step in dependency resolution groups all discovered plugins by their GUID. When multiple plugins share the same GUID, only the highest version is selected for loading. This prevents duplicate plugin loading and ensures consistent behavior.

```mermaid
graph LR
    Plugins["Discovered Plugins"]
    Group["Group by GUID"]
    Select["Select Highest Version"]
    Filtered["Filtered Plugin List"]
    
    Plugins --> Group
    Group --> Select
    Select --> Filtered
    
    subgraph "Example"
        P1["MyPlugin v1.0.0"]
        P2["MyPlugin v1.5.0"]
        P3["MyPlugin v1.2.0"]
        Selected["MyPlugin v1.5.0<br/>(selected)"]
        
        P1 -.->|same GUID| Selected
        P2 -.->|highest version| Selected
        P3 -.->|same GUID| Selected
    end
```
Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:28-90]`, `[BepInEx.Core/Contract/PluginInfo.cs:13-48]()`

The implementation uses collections to organize discovered items:

| Stage | Data Structure | Purpose |
|-------|---------------|---------|
| Input | `IList<PluginInfo>` | All discovered plugins |
| Grouping | `IGrouping<string, PluginInfo>` | Plugins grouped by GUID |
| Output | `Dictionary<string, PluginInfo>` | Selected plugins by GUID |

Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:121]()`

### Process Filtering

Each plugin can specify process filters via `BepInProcess` attributes (`Processes`). If a plugin specifies any process filters, it will only load if the current process name matches at least one filter. Plugins without process filters load in all processes.

```mermaid
graph TB
    Plugin["Plugin with Process Filters"]
    HasFilters{"Has Process<br/>Filters?"}
    MatchesProcess{"Matches Current<br/>Process?"}
    Skip["Skip Plugin"]
    Include["Include Plugin"]
    
    Plugin --> HasFilters
    HasFilters -->|No| Include
    HasFilters -->|Yes| MatchesProcess
    MatchesProcess -->|No| Skip
    MatchesProcess -->|Yes| Include
```
Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:72-83]`, `[BepInEx.Core/Contract/PluginInfo.cs:21-24]()`

### Incompatibility Detection

Plugins can declare incompatibilities with other plugins using the `BepInIncompatibility` attribute (`Incompatibilities`). During dependency resolution, the system checks if any incompatible plugins are present. If an incompatibility is detected, the plugin is excluded from loading and an error is logged.

Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:74]`, `[BepInEx.Core/Contract/PluginInfo.cs:31-35]()`

### BepInEx Version Validation

Each plugin targets a specific BepInEx version (`TargettedBepInExVersion`) based on the version of `BepInEx.Core` it was compiled against. The system validates that plugins target a compatible BepInEx version using `PluginTargetsWrongBepin`:

- **Major version** must match exactly (`CurrentAssemblyVersion.Major`)
- **Minor version** of plugin must not exceed current BepInEx minor version
- **Build number** is checked only if minor versions match

```mermaid
graph TB
    CheckMajor{"Major Version<br/>Matches?"}
    CheckMinor{"Plugin Minor ><br/>BepInEx Minor?"}
    CheckBuild{"Plugin Build ><br/>BepInEx Build?"}
    Compatible["Compatible"]
    Incompatible["Incompatible<br/>(Warning Only)"]
    
    CheckMajor -->|No| Incompatible
    CheckMajor -->|Yes| CheckMinor
    CheckMinor -->|Yes| Incompatible
    CheckMinor -->|No| CheckBuild
    CheckBuild -->|Yes| Incompatible
    CheckBuild -->|No| Compatible
```
Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:102-110]`

## Topological Sorting

After filtering, the remaining plugins are topologically sorted based on their dependencies. This ensures that each plugin loads after all its dependencies have been loaded.

### Algorithm Implementation

The topological sort uses a depth-first search (DFS) algorithm that detects cyclic dependencies. The algorithm is implemented in the `Utility.TopologicalSort` method.

```mermaid
graph TB
    Start["Start DFS"]
    Visit["Visit(node)"]
    CheckVisited{"visited.Contains(node)"}
    CheckSorted{"!sorted.Contains(node)"}
    CyclicDep["Cyclic Dependency<br/>Error"]
    MarkVisited["visited.Add(node)"]
    PushStack["stack.Push(node)"]
    VisitDeps["dependencySelector(node).Any(dep => !Visit(dep, stack))"]
    MarkSorted["sorted.Add(node)"]
    AddToResult["sorted_list.Add(node)"]
    PopStack["stack.Pop()"]
    Return["Return"]
    
    Start --> Visit
    Visit --> CheckVisited
    CheckVisited -->|Yes| CheckSorted
    CheckVisited -->|No| MarkVisited
    CheckSorted -->|Yes| Return
    CheckSorted -->|No| CyclicDep
    MarkVisited --> PushStack
    PushStack --> VisitDeps
    VisitDeps -->|false (all deps visited)| MarkSorted
    VisitDeps -->|true (dep fails or cycle)| CyclicDep
    MarkSorted --> AddToResult
    AddToResult --> PopStack
    PopStack --> Return
```
Sources: `[BepInEx.Core/Utility.cs:130-170]()`

The algorithm maintains three data structures:

| Data Structure | Type | Purpose |
|---------------|------|---------|
| `visited` | `HashSet<TNode>` | Tracks which nodes have been visited in the current DFS |
| `sorted` | `HashSet<TNode>` | Tracks which nodes have been fully processed |
| `sorted_list` | `List<TNode>` | The final sorted order (output) |
| `currentStack` | `Stack<TNode>` | Current path being explored (for cycle detection) |

Sources: `[BepInEx.Core/Utility.cs:133-140]()`

### Cyclic Dependency Detection

When a cyclic dependency is detected, `Utility.TopologicalSort` throws an exception containing the full cycle path constructed from `currentStack`.

Sources: `[BepInEx.Core/Utility.cs:141-144]()`

### Dependency Graph Construction

Before sorting, dependencies are extracted via `PluginInfo.Dependencies` (`BepInDependency`) to build the dependency graph structure passed into `Utility.TopologicalSort`.

```mermaid
graph LR
    subgraph "Dependency Graph Example"
        PluginA["Plugin A"]
        PluginB["Plugin B"]
        PluginC["Plugin C"]
        PluginD["Plugin D"]
        
        PluginD -->|depends on| PluginB
        PluginD -->|depends on| PluginC
        PluginC -->|depends on| PluginA
        PluginB -->|depends on| PluginA
    end
    
    subgraph "Load Order Result"
        Order["1. Plugin A<br/>2. Plugin B<br/>3. Plugin C<br/>4. Plugin D"]
    end
```
Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:73]`, `[BepInEx.Core/Contract/PluginInfo.cs:26-28]()`

## Dependency Validation

After topological sorting determines the load order, each plugin's dependencies are validated during the actual loading phase.

### Hard vs. Soft Dependencies

Dependencies are evaluated using `BepInDependency` metadata. Hard dependencies cause the dependent plugin to fail if the dependency is missing or invalid, whereas soft dependencies do not block loading if absent.

```mermaid
graph TB
    CheckDep["Check Dependency"]
    Exists{"Dependency<br/>Exists?"}
    CheckVersion{"Version<br/>Satisfies?"}
    IsHard{"Is Hard<br/>Dependency?"}
    LoadPlugin["Load Plugin"]
    SkipPlugin["Skip Plugin<br/>(Log Error)"]
    WarnVersion["Warn About Version"]
    
    CheckDep --> Exists
    Exists -->|No| IsHard
    Exists -->|Yes| CheckVersion
    IsHard -->|Yes| SkipPlugin
    IsHard -->|No| LoadPlugin
    CheckVersion -->|No| IsHard
    CheckVersion -->|Yes| LoadPlugin
```
Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:73]`, `[BepInEx.Core/Contract/PluginInfo.cs:26-28]()`

### Version Range Validation

Dependencies can specify version ranges using semantic versioning. The system checks if the loaded dependency version satisfies the required range before allowing dependent plugins to initialize.

Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:73]`, `[BepInEx.Core/Contract/PluginInfo.cs:26-28]()`

### Invalid Plugin Propagation

When a plugin fails to load due to missing dependencies, any other plugins that have a hard dependency on this invalid plugin will also fail to load, preventing cascading runtime errors.

```mermaid
graph TB
    PluginA["Plugin A<br/>(loads successfully)"]
    PluginB["Plugin B<br/>(missing dependency, fails)"]
    PluginC["Plugin C<br/>(hard dep on B)"]
    PluginD["Plugin D<br/>(soft dep on B)"]
    
    PluginA -->|loads| Success["✓ Loaded"]
    PluginB -->|fails| Invalid["✗ Invalid"]
    PluginC -->|hard dep| Invalid
    PluginD -->|soft dep| Success
```
Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:127]`

## Error Collection and Reporting

Throughout the dependency resolution process, errors are collected in `DependencyErrors` (`List<string>`) to provide a comprehensive log of all dependency-related failures.

Sources: `[BepInEx.Core/Bootstrap/BaseChainloader.cs:127]()`

## Key Data Structures

### PluginInfo

The `PluginInfo` class contains all metadata needed for dependency resolution:

```mermaid
classDiagram
    class PluginInfo {
        +BepInPlugin Metadata
        +IEnumerable~BepInDependency~ Dependencies
        +IEnumerable~BepInIncompatibility~ Incompatibilities
        +IEnumerable~BepInProcess~ Processes
        +Version TargettedBepInExVersion
        +string Location
        +object Instance
        +string TypeName
        +Save(BinaryWriter bw)
        +Load(BinaryReader br)
    }
    class BepInPlugin {
        +string GUID
        +string Name
        +Version Version
    }
    class BepInDependency {
        +string DependencyGUID
        +VersionRange VersionRange
        +DependencyFlags Flags
    }
    class BepInIncompatibility {
        +string IncompatibilityGUID
        +VersionRange VersionRange
    }
    class BepInProcess {
        +string ProcessName
    }
    
    PluginInfo "1" *-- "1" BepInPlugin : has
    PluginInfo "1" *-- "*" BepInDependency : has
    PluginInfo "1" *-- "*" BepInIncompatibility : has
    PluginInfo "1" *-- "*" BepInProcess : has
```
Sources: `[BepInEx.Core/Contract/PluginInfo.cs:13-117]()`

---

# Page: Assembly Patching

# Assembly Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Bootstrap/TypeLoader.cs](BepInEx.Core/Bootstrap/TypeLoader.cs)
- [BepInEx.Core/Utility.cs](BepInEx.Core/Utility.cs)
- [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs](BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs)
- [BepInEx.Preloader.Core/Patching/BasePatcher.cs](BepInEx.Preloader.Core/Patching/BasePatcher.cs)
- [BepInEx.Preloader.Core/Patching/PatcherContext.cs](BepInEx.Preloader.Core/Patching/PatcherContext.cs)

</details>



Assembly Patching is a core feature of BepInEx that allows for modifying game assemblies before they are loaded into memory. This system serves as the foundation for advanced modding capabilities, enabling developers to transform game code by injecting, removing, or altering functionality at a low level.

## Purpose and Scope

This document explains BepInEx's assembly patching system, focusing on how it discovers, modifies, and loads assemblies. Unlike the Plugin System, which operates on already-loaded game code, assembly patching occurs during the preloading phase, allowing for deeper modifications to the game's assemblies before they're loaded by the runtime.

## Overview

Assembly patching in BepInEx works by intercepting assemblies before they're loaded by the runtime, applying modifications using Mono.Cecil, and then loading the modified assemblies. This process is managed by the `AssemblyPatcher` class (`[BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:21]`) and executed through patcher plugins extending `BasePatcher` (`[BepInEx.Preloader.Core/Patching/BasePatcher.cs:9]`).

The following diagram bridges the high-level conceptual patching workflow directly to its underlying code entities in the codebase:

```mermaid
graph TD
    subgraph "Conceptual Layer"
        CP["Assembly Interception"] --> PP["Patcher Plugin Discovery"]
        PP --> MP["Applying Patches"]
        MP --> LD["Loading Modified Assemblies"]
    end

    subgraph "Code Entity Space"
        AP["BepInEx.Preloader.Core.Patching.AssemblyPatcher"] --> TL["BepInEx.Bootstrap.TypeLoader.FindPluginTypes"]
        TL --> BP["BepInEx.Preloader.Core.Patching.BasePatcher"]
        BP --> PC["BepInEx.Preloader.Core.Patching.PatcherContext"]
        PC --> PD["BepInEx.Preloader.Core.Patching.PatchDefinition"]
    end

    CP -.-> AP
    PP -.-> TL
    MP -.-> PD
    LD -.-> AP
```
Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:21-39](), [BepInEx.Core/Bootstrap/TypeLoader.cs:128-184](), [BepInEx.Preloader.Core/Patching/BasePatcher.cs:9-51]()

## Key Components

### AssemblyPatcher

The central class `AssemblyPatcher` (`[BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:21]`) orchestrates the entire patching process. It is responsible for loading assemblies, discovering patcher plugins, and executing patch routines.

```mermaid
classDiagram
    class AssemblyPatcher {
        +PatcherContext PatcherContext
        +AddPatchersFromDirectory(string directory)
        +Dispose()
    }
    
    class PatcherContext {
        +Dictionary~string, AssemblyDefinition~ AvailableAssemblies
        +Dictionary~string, string~ AvailableAssembliesPaths
        +List~BasePatcher~ PatcherPlugins
        +List~PatchDefinition~ PatchDefinitions
        +Dictionary~string, Assembly~ LoadedAssemblies
        +string DumpedAssembliesPath
    }
    
    class PatchDefinition {
        +TargetAssemblyAttribute TargetAssembly
        +TargetTypeAttribute TargetType
        +BasePatcher Instance
        +MethodInfo MethodInfo
        +string FullName
    }

    class BasePatcher {
        +ManualLogSource Log
        +ConfigFile Config
        +PatcherPluginInfoAttribute Info
        +PatcherContext Context
        +Initialize()
        +Finalizer()
    }
    
    AssemblyPatcher --> "1" PatcherContext : Contains
    PatcherContext --> "*" PatchDefinition : Stores
    PatcherContext --> "*" BasePatcher : Manages
```
Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:21-38](), [BepInEx.Preloader.Core/Patching/PatcherContext.cs:10-103](), [BepInEx.Preloader.Core/Patching/BasePatcher.cs:9-51]()

### PatcherContext

`PatcherContext` (`[BepInEx.Preloader.Core/Patching/PatcherContext.cs:60]`) holds the state of the patching session, tracking `AvailableAssemblies`, `LoadedAssemblies`, `PatcherPlugins`, and generated `PatchDefinitions`.

Sources: [BepInEx.Preloader.Core/Patching/PatcherContext.cs:60-103]()

### BasePatcher

`BasePatcher` (`[BepInEx.Preloader.Core/Patching/BasePatcher.cs:9]`) serves as the base class for all patcher plugins, supplying a per-plugin `Log` source, a dedicated `Config` file instance, and lifecycle hooks like `Initialize()` and `Finalizer()` (`[BepInEx.Preloader.Core/Patching/BasePatcher.cs:44-50]`).

Sources: [BepInEx.Preloader.Core/Patching/BasePatcher.cs:9-51]()

### Patch Definitions

`PatchDefinition` (`[BepInEx.Preloader.Core/Patching/PatcherContext.cs:10]`) represents an individual patch mapping created from a patcher plugin's methods marked with `TargetAssemblyAttribute` or `TargetTypeAttribute`.

Sources: [BepInEx.Preloader.Core/Patching/PatcherContext.cs:10-55]()

## The Assembly Patching Process

The assembly patching workflow executes sequentially through discovery, preparation, and application phases.

```mermaid
sequenceDiagram
    participant AP as AssemblyPatcher
    participant TL as TypeLoader
    participant PC as PatcherContext
    participant BP as BasePatcher

    AP->>TL: FindPluginTypes(directory, ToPatcherPlugin, HasPatcherPlugins)
    TL-->>AP: Discovered Patcher Metadata
    
    loop For each patcher plugin
        AP->>BP: Activator.CreateInstance & Set Context
        AP->>BP: Discover TargetAssemblies / TargetTypes
        BP-->>PC: Register PatchDefinition
    end

    AP->>BP: Initialize()
    loop For each PatchDefinition
        AP->>BP: Invoke Patch Method on Target Assembly/Type
    end
    AP->>BP: Finalizer()
```
Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:131-210](), [BepInEx.Core/Bootstrap/TypeLoader.cs:128-184]()

### 1. Loading and Discovering Patchers

`AssemblyPatcher.AddPatchersFromDirectory` (`[BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:131]`) locates patcher assemblies using `TypeLoader.FindPluginTypes` (`[BepInEx.Core/Bootstrap/TypeLoader.cs:128]`).

Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:131-223](), [BepInEx.Core/Bootstrap/TypeLoader.cs:128-184]()

### 2. Applying Patches

Methods on `BasePatcher` subclasses decorated with `TargetAssemblyAttribute` or `TargetTypeAttribute` are invoked by the patcher engine to modify Cecil `AssemblyDefinition` and `TypeDefinition` instances before runtime loading.

Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:162-207]()

## Creating a Patcher Plugin

To create a patcher plugin, inherit from `BasePatcher` (`[BepInEx.Preloader.Core/Patching/BasePatcher.cs:9]`) and define methods with appropriate targets.

### Basic Patcher Structure

```csharp
[PatcherPluginInfo("com.example.patcher", "Example Patcher", "1.0.0")]
public class ExamplePatcher : BasePatcher
{
    public override void Initialize()
    {
        // Setup code
    }

    [TargetAssembly("Assembly-CSharp.dll")]
    public void PatchGameAssembly(AssemblyDefinition assembly)
    {
        // Modify assembly via Mono.Cecil
    }

    public override void Finalizer()
    {
        // Cleanup code
    }
}
```
Sources: [BepInEx.Preloader.Core/Patching/BasePatcher.cs:9-51](), [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:162-207]()

### Patch Method Requirements

- Assembly-level patches require a first parameter of type `AssemblyDefinition` or `ref AssemblyDefinition` (`[BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:179-180]()`).
- Type-level patches require a first parameter of type `TypeDefinition` (`[BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:181]()`).
- Return types can be `void` or `bool` (returning `true` signals that modifications were made and the assembly should be updated) (`[BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:388-401]()`).

Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:175-207](), [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:388-401]()

## Configuration Options

| Configuration Key | Default | Description |
|-------------------|---------|-------------|
| `Preloader.DumpAssemblies` | `false` | Saves patched assemblies to disk for debugging |
| `Preloader.LoadDumpedAssemblies` | `false` | Loads patched assemblies from disk instead of memory |
| `Caching.EnableAssemblyCache` | `true` | Enables/disables metadata caching in `TypeLoader` |

Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:532-545](), [BepInEx.Core/Bootstrap/TypeLoader.cs:68-71]()

## Assembly Caching

`TypeLoader` implements an assembly metadata caching mechanism (`[BepInEx.Core/Bootstrap/TypeLoader.cs:68-71]`) that compares assembly stream hashes against stored cache files (`[BepInEx.Core/Bootstrap/TypeLoader.cs:139-154]()`) to bypass redundant parsing.

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:68-181]()

## Conclusion

The Assembly Patching system provides low-level modification capabilities via Mono.Cecil during the preloading phase, empowering plugin authors to alter game execution flows securely before runtime loading.

Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:21-528]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Configuration/ConfigEntryBase.cs](BepInEx.Core/Configuration/ConfigEntryBase.cs)
- [BepInEx.Core/Configuration/ConfigFile.cs](BepInEx.Core/Configuration/ConfigFile.cs)
- [BepInEx.Core/Configuration/TomlTypeConverter.cs](BepInEx.Core/Configuration/TomlTypeConverter.cs)
- [BepInEx.Core/Logging/DiskLogListener.cs](BepInEx.Core/Logging/DiskLogListener.cs)
- [BepInEx.Core/Paths.cs](BepInEx.Core/Paths.cs)

</details>



## Purpose and Scope

This document explains BepInEx's configuration management system, which provides persistent storage for plugin settings in INI-style configuration files. The system handles automatic configuration file creation, path management via `Paths` [BepInEx.Core/Paths.cs:12](), serialization via `TomlTypeConverter` [BepInEx.Core/Configuration/TomlTypeConverter.cs:13](), and per-plugin configuration isolation using `ConfigFile` [BepInEx.Core/Configuration/ConfigFile.cs:14]().

For information about the logging system, see [Logging System](#3.5). For the overall plugin system architecture, see [Plugin System](#3.1).

Sources: `BepInEx.Core/Paths.cs:1-12`, `BepInEx.Core/Configuration/ConfigFile.cs:1-15`, `BepInEx.Core/Configuration/TomlTypeConverter.cs:10-15`

## Overview

The configuration system provides each plugin with its own `ConfigFile` instance that persists settings to disk. Configuration files are stored in the `BepInEx/config/` directory with filenames based on each plugin's GUID. The `Paths` class provides centralized management of all configuration-related paths.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        BaseUnityPlugin["BaseUnityPlugin"]
        BasePluginIL2CPP["BasePlugin"]
        BasePluginNET["BasePlugin"]
        ConfigFileClass["ConfigFile"]
        PathsClass["Paths"]
        TomlConv["TomlTypeConverter"]
    end
    
    subgraph "NaturalLanguageSpace"
        ConfigSys["Configuration System"]
        PathMgmt["Path Management"]
        Serialization["Serialization Engine"]
    end
    
    ConfigSys -->|"managed by"| ConfigFileClass
    PathMgmt -->|"implemented by"| PathsClass
    Serialization -->|"performed by"| TomlConv
    
    BaseUnityPlugin -->|"instantiates"| ConfigFileClass
    BasePluginIL2CPP -->|"instantiates"| ConfigFileClass
    BasePluginNET -->|"instantiates"| ConfigFileClass
    ConfigFileClass -->|"relies on"| PathsClass
    ConfigFileClass -->|"uses"| TomlConv
```
Sources: `BepInEx.Core/Paths.cs:65-73`, `BepInEx.Core/Configuration/ConfigFile.cs:14-38`, `BepInEx.Core/Configuration/TomlTypeConverter.cs:13-103`

## ConfigFile Class

The `ConfigFile` class is the core component of the configuration system [BepInEx.Core/Configuration/ConfigFile.cs:14](). Each plugin receives its own `ConfigFile` instance automatically during plugin construction. The configuration file is created in memory immediately, but not written to disk until settings are added or `ConfigFile.TrySave()` [BepInEx.Core/Configuration/ConfigFile.cs:37]() / `Save()` is called explicitly.

### `ConfigFile` Members and Initialization

The constructor accepts a `configPath`, a boolean `saveOnInit`, and optional `ownerMetadata` (`BepInPlugin`) [BepInEx.Core/Configuration/ConfigFile.cs:27-38]():

```csharp
public ConfigFile(string configPath, bool saveOnInit, BepInPlugin ownerMetadata)
{
    _ownerMetadata = ownerMetadata;
    if (configPath == null) throw new ArgumentNullException(nameof(configPath));
    configPath = Path.GetFullPath(configPath);
    ConfigFilePath = configPath;

    if (File.Exists(ConfigFilePath))
        Reload();
    else if (saveOnInit) TrySave();
}
```
[BepInEx.Core/Configuration/ConfigFile.cs:27-38]()

Global configuration is exposed via `CoreConfig` [BepInEx.Core/Configuration/ConfigFile.cs:40]():
```csharp
public static ConfigFile CoreConfig { get; } = new(Paths.BepInExConfigPath, true);
```
[BepInEx.Core/Configuration/ConfigFile.cs:40]()

Sources: `BepInEx.Core/Configuration/ConfigFile.cs:14-41`

## Paths System

The `Paths` class provides centralized management of all BepInEx-related directories and file paths [BepInEx.Core/Paths.cs:12](). It is a static class initialized early during preloader execution via `SetExecutablePath` [BepInEx.Core/Paths.cs:102]().

### Configuration-Related Paths

| Path Property | Description | Example Value | Source Citation |
|---|---|---|---|
| `ConfigPath` | Directory containing all config files | `{GameRoot}/BepInEx/config` | [BepInEx.Core/Paths.cs:134]() |
| `BepInExConfigPath` | Path to the global BepInEx configuration file | `{GameRoot}/BepInEx/config/BepInEx.cfg` | [BepInEx.Core/Paths.cs:135]() |
| `BepInExRootPath` | Root BepInEx directory | `{GameRoot}/BepInEx` | [BepInEx.Core/Paths.cs:133]() |

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        SetExec["Paths.SetExecutablePath"]
        ConfigPathProp["Paths.ConfigPath"]
        BepConfigProp["Paths.BepInExConfigPath"]
        RootPathProp["Paths.BepInExRootPath"]
    end
    
    subgraph "NaturalLanguageSpace"
        PathInitialization["Path Initialization Pipeline"]
        GlobalConfigPath["Global Configuration Path"]
    end
    
    SetExec -->|"computes"| RootPathProp
    RootPathProp -->|"combines into"| ConfigPathProp
    ConfigPathProp -->|"targets"| BepConfigProp
    
    PathInitialization --> SetExec
    GlobalConfigPath --> BepConfigProp
```
Sources: `BepInEx.Core/Paths.cs:102-143`

## Type Conversion and Serialization

The `TomlTypeConverter` static class handles serialization and deserialization of setting values to and from strings [BepInEx.Core/Configuration/TomlTypeConverter.cs:13]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        TomlClass["TomlTypeConverter"]
        ConvMethod["TomlTypeConverter.ConvertToString"]
        ValMethod["TomlTypeConverter.ConvertToValue"]
        AddConv["TomlTypeConverter.AddConverter"]
        Dict["TomlTypeConverter.TypeConverters"]
    end
    
    subgraph "NaturalLanguageSpace"
        SerializationSys["Serialization System"]
    end
    
    SerializationSys --> TomlClass
    TomlClass --> ConvMethod
    TomlClass --> ValMethod
    TomlClass --> AddConv
    ConvMethod --> Dict
    ValMethod --> Dict
    AddConv --> Dict
```

### Supported Types and Converters

`TomlTypeConverter` maintains a dictionary of type converters (`TypeConverters`) [BepInEx.Core/Configuration/TomlTypeConverter.cs:16]() supporting:
- `string` [BepInEx.Core/Configuration/TomlTypeConverter.cs:18]()
- `bool` [BepInEx.Core/Configuration/TomlTypeConverter.cs:29]()
- Integral types (`sbyte`, `byte`, `short`, `ushort`, `int`, `uint`, `long`, `ulong`) [BepInEx.Core/Configuration/TomlTypeConverter.cs:37-76]()
- Floating-point types (`float`, `double`, `decimal`) [BepInEx.Core/Configuration/TomlTypeConverter.cs:80-94]()
- `Enum` types [BepInEx.Core/Configuration/TomlTypeConverter.cs:98-102]()

Custom type converters can be added via `TomlTypeConverter.AddConverter(Type type, TypeConverter converter)` [BepInEx.Core/Configuration/TomlTypeConverter.cs:154]().

Sources: `BepInEx.Core/Configuration/TomlTypeConverter.cs:13-167`

## Configuration Entries and Binding

Settings inside a `ConfigFile` are represented by `ConfigEntryBase` and its generic subclass `ConfigEntry<T>` [BepInEx.Core/Configuration/ConfigEntryBase.cs:12,62]().

### `ConfigEntry<T>` and `ConfigEntryBase`

`ConfigEntry<T>` encapsulates the strongly-typed `Value` property, which triggers `OnSettingChanged` and clamps values using acceptable value ranges [BepInEx.Core/Configuration/ConfigEntryBase.cs:31-43,145-150]():

```csharp
public T Value
{
    get => _typedValue;
    set
    {
        value = ClampValue(value);
        if (Equals(_typedValue, value))
            return;

        _typedValue = value;
        OnSettingChanged(this);
    }
}
```
[BepInEx.Core/Configuration/ConfigEntryBase.cs:31-43]()

`ConfigEntryBase` provides base serialization methods (`GetSerializedValue()` and `SetSerializedValue(string value)`) [BepInEx.Core/Configuration/ConfigEntryBase.cs:123,128]() and documentation generation (`WriteDescription(StreamWriter writer)`) [BepInEx.Core/Configuration/ConfigEntryBase.cs:160]() that outputs setting types, default values, and acceptable ranges to the configuration file.

Sources: `BepInEx.Core/Configuration/ConfigEntryBase.cs:1-181`

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Logging/BepInExLogInterpolatedStringHandler.cs](BepInEx.Core/Logging/BepInExLogInterpolatedStringHandler.cs)
- [BepInEx.Core/Logging/ConsoleLogListener.cs](BepInEx.Core/Logging/ConsoleLogListener.cs)
- [BepInEx.Core/Logging/HarmonyLogSource.cs](BepInEx.Core/Logging/HarmonyLogSource.cs)
- [BepInEx.Core/Logging/Logger.cs](BepInEx.Core/Logging/Logger.cs)
- [BepInEx.Core/Logging/ManualLogSource.cs](BepInEx.Core/Logging/ManualLogSource.cs)
- [BepInEx.Core/Logging/TraceLogSource.cs](BepInEx.Core/Logging/TraceLogSource.cs)
- [BepInEx.Preloader.Core/Logging/PreloaderConsoleListener.cs](BepInEx.Preloader.Core/Logging/PreloaderConsoleListener.cs)
- [BepInEx.Preloader.Core/RuntimeFixes/ConsoleSetOutFix.cs](BepInEx.Preloader.Core/RuntimeFixes/ConsoleSetOutFix.cs)

</details>



The BepInEx Logging System provides a robust framework for recording and displaying diagnostic information during plugin loading and execution. It supports multiple output methods, configurable log levels, and platform-specific console handling for Windows, Linux, and macOS environments.

For information about the Configuration System, see [Configuration System](#3.4).

## Overview

The logging system in BepInEx provides flexible logging capabilities with the following features:

- Multiple log sources supporting different output targets
- Hierarchical log levels for message categorization
- Cross-platform console support
- Plugin-specific log sources
- Customizable output formatting

```mermaid
flowchart TD
    subgraph "Logging System"
        Logger["Logger<br>(Central Logging Hub)"]
        LogSource["Log Sources<br>(ManualLogSource)"]
        LogListeners["Log Listeners"]
        ConsoleManager["ConsoleManager"]
    end
    
    subgraph "Platform-Specific Drivers"
        IConsoleDriver["IConsoleDriver<br>(Interface)"]
        WindowsDriver["WindowsConsoleDriver"]
        LinuxDriver["LinuxConsoleDriver"]
    end
    
    subgraph "Output Targets"
        Console["Console Output"]
        File["Log Files"]
        Unity["Unity Debug Log"]
    end
    
    subgraph "Plugins"
        PluginA["Plugin A"]
        PluginB["Plugin B"]
    end
    
    Logger --> LogSource
    Logger --> LogListeners
    Logger --> ConsoleManager
    
    ConsoleManager --> IConsoleDriver
    IConsoleDriver --> WindowsDriver
    IConsoleDriver --> LinuxDriver
    
    WindowsDriver --> Console
    LinuxDriver --> Console
    
    LogListeners --> Console
    LogListeners --> File
    LogListeners --> Unity
    
    PluginA --> LogSource
    PluginB --> LogSource
```

Sources: [BepInEx.Core/Logging/Logger.cs:12-73]()

## Core Components

### Logger Class

At the center of the logging system is the `Logger` class [BepInEx.Core/Logging/Logger.cs:12-13](), which serves as the main entry point for all logging operations. It manages log sources and listeners and routes log messages to appropriate outputs.

The `Logger` class maintains two collections: `Listeners` [BepInEx.Core/Logging/Logger.cs:34-35]() for `ILogListener` implementations and `Sources` [BepInEx.Core/Logging/Logger.cs:39]() for `ILogSource` implementations. When a log event is triggered by a source, the `Logger.InternalLogEvent` method [BepInEx.Core/Logging/Logger.cs:41-44]() is invoked, which then iterates through all registered listeners and calls their `LogEvent` method if the log level matches the listener's `LogLevelFilter` [BepInEx.Core/Logging/Logger.cs:85-87]().

The `Logger` also provides `CreateLogSource(string sourceName)` [BepInEx.Core/Logging/Logger.cs:68-73]() to instantiate and register new log sources.

Sources: [BepInEx.Core/Logging/Logger.cs:12-73]()

### Log Levels

BepInEx uses a hierarchical log level system to categorize messages by importance:

| Log Level | Description | Typical Use |
|-----------|-------------|-------------|
| None | No logging | Disable logging completely |
| Fatal | Critical errors that cause application to crash | Unrecoverable errors |
| Error | Errors that prevent normal operation | Failed plugin loading |
| Warning | Potentially harmful situations | Deprecated API usage |
| Message | Standard information | Startup information |
| Info | Detailed information | Operation details |
| Debug | Diagnostic information for troubleshooting | Internal logic flow |
| All | All possible log messages | Verbose diagnostic logging |

Sources: [BepInEx.Core/Logging/Logger.cs:28-29]()

### Log Sources

Log sources represent the origin of log messages. BepInEx provides the `ManualLogSource` class [BepInEx.Core/Logging/ManualLogSource.cs:10-11]() for plugins to create their own logging sources. Each plugin typically has its own log source, identified by the plugin's name.

The `ManualLogSource` class implements the `ILogSource` interface and provides methods like `Log(LogLevel level, object data)` [BepInEx.Core/Logging/ManualLogSource.cs:35]() and convenience methods such as `LogFatal`, `LogError`, `LogWarning`, `LogMessage`, `LogInfo`, and `LogDebug` [BepInEx.Core/Logging/ManualLogSource.cs:54-120](). These methods raise the `LogEvent` [BepInEx.Core/Logging/ManualLogSource.cs:25]() which is then handled by the central `Logger`.

Additionally, BepInEx uses interpolated string handlers (`BepInExLogInterpolatedStringHandler` and its derivatives) [BepInEx.Core/Logging/BepInExLogInterpolatedStringHandler.cs:17-167]() to conditionally skip string formatting if no listener is interested in the specific log level, optimizing performance [BepInEx.Core/Logging/BepInExLogInterpolatedStringHandler.cs:38-39]().

```mermaid
classDiagram
    class Logger {
        +Listeners: ICollection~ILogListener~
        +Sources: ICollection~ILogSource~
        +ListenedLogLevels: LogLevel
        +InternalLogEvent(sender, eventArgs)
        +Log(level, data)
        +CreateLogSource(sourceName): ManualLogSource
    }
    
    interface ILogSource {
        +SourceName: string
        +LogEvent: EventHandler~LogEventArgs~
        +Dispose()
    }
    
    class ManualLogSource {
        +SourceName: string
        +LogEvent: EventHandler~LogEventArgs~
        +Log(level, data)
        +Log(level, BepInExLogInterpolatedStringHandler)
        +LogFatal(data)
        +LogError(data)
        +LogWarning(data)
        +LogMessage(data)
        +LogInfo(data)
        +LogDebug(data)
    }
    
    interface ILogListener {
        +LogLevelFilter: LogLevel
        +LogEvent(sender, eventArgs)
        +Dispose()
    }
    
    class ConsoleLogListener {
        +LogLevelFilter: LogLevel
        +LogEvent(sender, eventArgs)
    }
    
    class PreloaderConsoleListener {
        +LogEvents: List~LogEventArgs~
        +LogLevelFilter: LogLevel
        +LogEvent(sender, eventArgs)
    }

    class TraceLogSource {
        +IsListening: bool
        +CreateSource(): ILogSource
        +Write(message)
        +WriteLine(message)
        +TraceEvent(...)
    }

    class HarmonyLogSource {
        +SourceName: string
        +LogEvent: EventHandler~LogEventArgs~
        +Dispose()
    }
    
    Logger "1" *-- "1" Logger.LogListenerCollection : manages
    Logger "1" *-- "1" Logger.LogSourceCollection : manages
    Logger.LogSourceCollection --> "0..*" ILogSource : contains
    Logger.LogListenerCollection --> "0..*" ILogListener : contains
    ILogSource <|-- ManualLogSource
    ILogSource <|-- TraceLogSource
    ILogSource <|-- HarmonyLogSource
    ILogListener <|-- ConsoleLogListener
    ILogListener <|-- PreloaderConsoleListener
```
Sources: [BepInEx.Core/Logging/Logger.cs:12-176](), [BepInEx.Core/Logging/ManualLogSource.cs:10-121](), [BepInEx.Core/Logging/BepInExLogInterpolatedStringHandler.cs:17-167](), [BepInEx.Core/Logging/TraceLogSource.cs:1-85](), [BepInEx.Core/Logging/HarmonyLogSource.cs:1-42](), [BepInEx.Core/Logging/ConsoleLogListener.cs:1-29](), [BepInEx.Preloader.Core/Logging/PreloaderConsoleListener.cs:1-30]()

### Log Listeners

Log listeners receive log messages from log sources and process them according to their implementation. BepInEx provides several built-in listeners:

- **ConsoleLogListener**: Outputs logs to the console [BepInEx.Core/Logging/ConsoleLogListener.cs:9-29](). It uses `ConsoleManager.SetConsoleColor` [BepInEx.Core/Logging/ConsoleLogListener.cs:22]() to colorize output based on log level and writes to `ConsoleManager.ConsoleStream` [BepInEx.Core/Logging/ConsoleLogListener.cs:23]().
- **PreloaderConsoleListener**: Used during the preloading phase, this listener buffers log messages in a static `LogEvents` list [BepInEx.Preloader.Core/Logging/PreloaderConsoleListener.cs:20]() until the main logging system is fully initialized.
- **TraceLogSource**: This special `ILogSource` acts as a bridge, routing messages from the .NET `System.Diagnostics.Trace` API into the BepInEx logging system [BepInEx.Core/Logging/TraceLogSource.cs:1-85](). It maps `TraceEventType` to BepInEx `LogLevel` [BepInEx.Core/Logging/TraceLogSource.cs:75-82]().
- **HarmonyLogSource**: Routes Harmony internal logger messages into the BepInEx logging framework based on configured log channels [BepInEx.Core/Logging/HarmonyLogSource.cs:1-42]().

Sources: [BepInEx.Core/Logging/ConsoleLogListener.cs:1-29](), [BepInEx.Preloader.Core/Logging/PreloaderConsoleListener.cs:1-30](), [BepInEx.Core/Logging/TraceLogSource.cs:1-85](), [BepInEx.Core/Logging/HarmonyLogSource.cs:1-42]()

## Logging During Startup

BepInEx has a specialized system for handling logs during the preloading phase before the main logging system is fully initialized.

```mermaid
sequenceDiagram
    participant Game as Game Process
    participant Preloader as Preloader
    participant PreloaderLogger as PreloaderLogger
    participant ConsoleListener as PreloaderConsoleListener
    participant CoreLogger as Logger
    
    Game->>Preloader: Start preloading
    Preloader->>PreloaderLogger: Create temporary logger
    PreloaderLogger->>ConsoleListener: Register listener
    
    Note over PreloaderLogger, ConsoleListener: Logging events stored temporarily in PreloaderConsoleListener.LogEvents
    
    Preloader->>PreloaderLogger: Log preloader events
    PreloaderLogger->>ConsoleListener: Store log events
    
    Preloader->>CoreLogger: Initialize main logger
    CoreLogger->>CoreLogger: Set up log listeners
    
    Note over ConsoleListener, CoreLogger: Transfer preloader logs to main logger
    
    ConsoleListener->>CoreLogger: Replay stored log events
```

Sources: [BepInEx.Preloader.Core/Logging/PreloaderConsoleListener.cs:1-30]()

Additionally, the `ConsoleSetOutFix` [BepInEx.Preloader.Core/RuntimeFixes/ConsoleSetOutFix.cs:9-27]() redirects `Console.SetOut` calls to a `LoggedTextWriter` [BepInEx.Preloader.Core/RuntimeFixes/ConsoleSetOutFix.cs:30-49](), ensuring that any output written directly to `Console.Out` is also captured by a dedicated `ManualLogSource` named "Console" [BepInEx.Preloader.Core/RuntimeFixes/ConsoleSetOutFix.cs:12]().

Sources: [BepInEx.Preloader.Core/RuntimeFixes/ConsoleSetOutFix.cs:1-49]()

## Configuration Options

The logging system can be configured through the BepInEx configuration file. Key configuration options include:

| Option | Description | Default |
|--------|-------------|---------|
| Logging.Console.LogLevels | Only displays the specified log levels in the console output. | Fatal \| Error \| Warning \| Message \| Info |
| Harmony.Logger.LogChannels | Specifies which Harmony log channels to listen to. | Warn \| Error |

Sources: [BepInEx.Core/Logging/ConsoleLogListener.cs:11-14](), [BepInEx.Preloader.Core/Logging/PreloaderConsoleListener.cs:12-15](), [BepInEx.Core/Logging/HarmonyLogSource.cs:10-14]()

## Best Practices for Plugins

When implementing logging in plugins, developers should follow these best practices:

1. Use the provided `Logger` property instead of creating a new log source.
2. Choose appropriate log levels for different message types.
3. Include context information in log messages.
4. Avoid excessive logging in performance-critical code.
5. Use structured messages or interpolated string handlers when logging complex data to take advantage of deferred evaluation.

---

# Page: Runtime Environments

# Runtime Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.sln](BepInEx.sln)
- [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs](Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs)
- [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs](Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs)
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs](Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs)

</details>



This page provides a high-level overview of the different runtime environments BepInEx supports and how it adapts to each execution target [BepInEx.sln:6-39](). BepInEx is architected to inject and operate across various application types, prioritizing Unity games and general .NET applications through specialized runtime adapters and preloader implementations.

For installation instructions, see [Getting Started](#2), and for underlying core systems, see [Core Framework](#3). Detailed specifications for each target environment are covered in their respective child pages: [Unity Mono](#4.1), [Unity IL2CPP](#4.2), [.NET Framework](#4.3), and [.NET Core](#4.4).

Sources:
- [BepInEx.sln:6-39]()

## Runtime Adaptation Architecture

The runtime adaptation system relies on modular projects defined in the solution [BepInEx.sln:6-39](). Each target environment implements its own bootstrapping logic while leveraging shared components from `BepInEx.Core` and `BepInEx.Preloader.Core`.

```mermaid
graph TD
    subgraph "Code Entity Space: Core"
        Core["BepInEx.Core"]
        Preloader["BepInEx.Preloader.Core"]
    end
    
    subgraph "Code Entity Space: Adapters"
        UnityCommon["BepInEx.Unity.Common"]
        NetCommon["BepInEx.NET.Common"]
    end
    
    subgraph "Code Entity Space: Runtimes"
        UnityMono["BepInEx.Unity.Mono.Preloader: UnityPreloader"]
        UnityIL2CPP["BepInEx.Unity.IL2CPP: Preloader"]
        NetFrameworkLauncher["BepInEx.NET.Framework.Launcher: NetPreloader"]
        NetCoreCLR["BepInEx.NET.CoreCLR: NetCorePreloader"]
    end
    
    Core --> Preloader
    Preloader --> UnityCommon
    Preloader --> NetCommon
    UnityCommon --> UnityMono
    UnityCommon --> UnityIL2CPP
    NetCommon --> NetFrameworkLauncher
    NetCommon --> NetCoreCLR
```

Sources:
- [BepInEx.sln:6-39]()

## Runtime Environment Characteristics

Each runtime environment imposes distinct constraints regarding assembly loading, execution models, and metadata availability:

| Runtime | Target Frameworks | Special Considerations | Key Projects |
|---------|-------------------|------------------------|------------------|
| Unity Mono | net35, netstandard2.0 | Traditional Mono runtime, direct access to managed APIs | `BepInEx.Unity.Mono`, `BepInEx.Unity.Mono.Preloader` [BepInEx.sln:8-11]() |
| Unity IL2CPP | net6.0 | C# compiled to C++, requires managed interop layer | `BepInEx.Unity.IL2CPP` [BepInEx.sln:20-21]() |
| .NET Framework | net40, net452 | Windows-centric legacy .NET applications | `BepInEx.NET.Framework.Launcher` [BepInEx.sln:16-17]() |
| .NET Core | netstandard2.1 | Cross-platform modern .NET Core/CoreCLR | `BepInEx.NET.CoreCLR` [BepInEx.sln:29-30]() |

Sources:
- [BepInEx.sln:8-17]()
- [BepInEx.sln:20-30]()

## Execution Flow Across Environments

The initialization sequence bridges application startup to environment-specific preloader entrypoints. 

```mermaid
sequenceDiagram
    participant App as "Application Process"
    participant UnityMonoPreloader as "UnityPreloader.Run()"
    participant IL2CPPPreloader as "Preloader.Run()"
    participant NetLauncher as "NetPreloader.Start()"
    participant CoreCLRPreloader as "NetCorePreloader.Start()"
    
    App->>App: Launch Process
    alt Unity Mono
        App->>UnityMonoPreloader: Doorstop Mono Injection
        UnityMonoPreloader->>UnityMonoPreloader: "UnityPatches.Apply()"
    else Unity IL2CPP
        App->>IL2CPPPreloader: Doorstop IL2CPP Injection
        IL2CPPPreloader->>IL2CPPPreloader: "Il2CppInteropManager.Initialize()"
    else .NET Framework
        App->>NetLauncher: Launcher Bootstrap
        NetLauncher->>NetLauncher: "AssemblyPatcher.PatchAndLoad()"
    else .NET Core
        App->>CoreCLRPreloader: StartupHook Integration
        CoreCLRPreloader->>CoreCLRPreloader: "NetChainloader"
    end
```

Sources:
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:24-106]()
- [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs:19-75]()
- [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs:41-160]()
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:38-95]()

## Unity Runtime Environments

BepInEx provides specialized support for Unity applications, adapting to either the Mono runtime or the IL2CPP compilation backend.

### Unity Mono Support

Unity Mono targets games built with Unity's traditional Mono runtime environment. It initializes via Doorstop injection, executing `UnityPreloader.Run()` [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:38-39]() to apply runtime patches and scan managed directories using `AssemblyPatcher` [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:77-91](). MonoBehaviour-based plugins are then loaded and executed within the game's native game loop.

For details, see [Unity Mono](#4.1).

Sources:
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:38-95]()

### Unity IL2CPP Support

Unity IL2CPP converts managed C# code into native C++, stripping standard managed metadata. The `BepInEx.Unity.IL2CPP` runtime uses `Preloader.Run()` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:24-25]() to initialize `Il2CppInteropManager` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:66-66](), generating managed proxy assemblies and setting up native detours to bridge managed code to the underlying `GameAssembly` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:99-102]().

For details, see [Unity IL2CPP](#4.2).

Sources:
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:24-106]()

## .NET Runtime Environments

BepInEx extends support beyond Unity to standard .NET applications across multiple framework generations.

### .NET Framework Support

The `.NET Framework` implementation uses `BepInEx.NET.Framework.Launcher` to wrap and execute target applications. `NetPreloader.Start()` [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs:41-42]() validates architecture compatibility between the game executable and BepInEx binaries [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs:93-102](), executes assembly patching [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs:111-149](), and invokes the application entry point via reflection [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs:160-180]().

For details, see [.NET Framework](#4.3).

Sources:
- [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs:41-180]()

### .NET Core Support

Modern .NET Core and CoreCLR applications are supported via `BepInEx.NET.CoreCLR` [BepInEx.sln:29-30](). The `NetCorePreloader.Start()` [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs:19-20]() method initializes logging sources [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs:28-28](), discovers assemblies within the game root path [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs:26-26](), executes preloader patching [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs:55-66](), and initializes `NetChainloader` [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs:72-74]().

For details, see [.NET Core](#4.4).

Sources:
- [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs:19-75]()

---

# Page: Unity Mono

# Unity Mono

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Contract/IPlugin.cs](BepInEx.Core/Contract/IPlugin.cs)
- [BepInEx.Core/Properties/AssemblyInfo.cs](BepInEx.Core/Properties/AssemblyInfo.cs)
- [Runtimes/Unity/BepInEx.Unity.Common/UnityInfo.cs](Runtimes/Unity/BepInEx.Unity.Common/UnityInfo.cs)
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/EntrypointPatcher.cs](Runtimes/Unity/BepInEx.Unity.Mono.Preloader/EntrypointPatcher.cs)
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs](Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs)
- [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs](Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs)
- [Runtimes/Unity/BepInEx.Unity.Mono/BepInEx.Unity.Mono.csproj](Runtimes/Unity/BepInEx.Unity.Mono/BepInEx.Unity.Mono.csproj)

</details>



## Purpose and Scope

This document covers BepInEx's support for Unity games that use the Mono runtime. Unity Mono is a runtime adapter that allows BepInEx to function within Unity games compiled with the traditional Mono compiler. For information about Unity games using IL2CPP compilation, see [Unity IL2CPP](#4.2).

The Unity Mono adapter enables plugin loading, patching, and execution within Mono-based Unity games while handling Unity-specific requirements and conventions.

Sources:
- [Runtimes/Unity/BepInEx.Unity.Mono/BepInEx.Unity.Mono.csproj:1-23]()

## Unity Mono in BepInEx Architecture

Unity Mono is a critical runtime adapter within the BepInEx ecosystem, enabling the framework to support games created with Unity's traditional Mono compiler. It bridges the core BepInEx functionality with the specific requirements of Unity Mono games.

```mermaid
graph TD
    subgraph "BepInEx Framework"
        Core["BepInEx.Core"]
        Preloader["BepInEx.Preloader.Core"]
    end
    
    subgraph "Runtime Adapters"
        MonoAdapter["Unity Mono Adapter"]
        IL2CPPAdapter["Unity IL2CPP Adapter"]
        NETFrameworkAdapter[".NET Framework Adapter"]
        NETCoreAdapter[".NET Core Adapter"]
    end
    
    subgraph "Unity Mono Components"
        MonoMain["BepInEx.Unity.Mono"]
        MonoPreloader["BepInEx.Unity.Mono.Preloader"]
        UnityCommon["BepInEx.Unity.Common"]
    end
    
    Core --> Preloader
    Preloader --> MonoAdapter
    Preloader --> IL2CPPAdapter
    Preloader --> NETFrameworkAdapter
    Preloader --> NETCoreAdapter
    
    MonoAdapter --> MonoMain
    MonoAdapter --> MonoPreloader
    MonoAdapter --> UnityCommon
```

Sources: 
- [Runtimes/Unity/BepInEx.Unity.Mono/BepInEx.Unity.Mono.csproj:1-23]()

## Components of Unity Mono Adapter

The Unity Mono adapter consists of several key components that work together to provide BepInEx functionality in Unity Mono games:

```mermaid
classDiagram
    class BepInExCore {
        "Core functionality"
    }
    
    class UnityMonoAdapter {
        "Unity Mono specific implementation"
        ".NET 3.5 / .NET Standard 2.0"
        "HarmonyX integration"
    }
    
    class UnityMonoPreloader {
        "Early initialization"
        "Assembly patching"
        "Environment setup"
    }
    
    class UnityCommon {
        "Shared Unity utilities"
        "Cross-runtime helpers"
    }
    
    BepInExCore <-- UnityMonoAdapter : depends on
    UnityMonoAdapter <-- UnityMonoPreloader : initializes
    UnityMonoAdapter --> UnityCommon : uses
```

The Unity Mono adapter is primarily built for .NET Framework 3.5 (the most common framework used by Unity games until recent versions) and also supports .NET Standard 2.0 for newer Unity games. It leverages HarmonyX for runtime patching and interacts with Unity's engine APIs to properly integrate with the game environment.

Sources:
- [Runtimes/Unity/BepInEx.Unity.Mono/BepInEx.Unity.Mono.csproj:1-23]()

## Runtime Detection and Platform Support

BepInEx uses sophisticated platform detection to determine the appropriate runtime adapter to use. The Unity Mono adapter is selected when BepInEx detects:

1. The game is built with Unity
2. The game uses the Mono runtime (not IL2CPP)

The platform detection can determine:
- Operating system (Windows, macOS, Linux)
- Runtime architecture (32-bit vs 64-bit)
- .NET framework version and type

```mermaid
flowchart TD
    Start["Game Start"] --> DetectPlatform["Detect Platform"]
    DetectPlatform --> IsUnity{"Is Unity Game?"}
    
    IsUnity -->|Yes| IsIL2CPP{"Is IL2CPP?"}
    IsUnity -->|No| UseNetAdapter["Use .NET Adapter"]
    
    IsIL2CPP -->|Yes| UseIL2CPPAdapter["Use Unity IL2CPP Adapter"]
    IsIL2CPP -->|No| UseMonoAdapter["Use Unity Mono Adapter"]
    
    UseMonoAdapter --> DetectMonoVersion["Detect .NET Version"]
    DetectMonoVersion --> Is35{"Is .NET 3.5?"}
    
    Is35 -->|Yes| Use35["Use .NET 3.5 Build"]
    Is35 -->|No| UseStandard["Use .NET Standard 2.0 Build"]
```

The platform detection leverages the `PlatformUtils` class to determine the operating system and its version, which helps BepInEx adapt its behavior to the specific environment [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs:47]().

Sources:
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs:47]()

## Framework Version Detection

BepInEx's Unity Mono adapter needs to work with different .NET framework versions that Unity games might use. The `UnityInfo` class attempts to determine the Unity version, which can indirectly inform the expected .NET framework version [Runtimes/Unity/BepInEx.Unity.Common/UnityInfo.cs:62]().

| Framework Type | Description | Typical Unity Version |
|---------------|-------------|----------------------|
| .NET Framework 3.5 | Traditional framework used by older Unity games | Unity 5.x and earlier, some Unity 2017-2019 |
| .NET Standard 2.0 | Modern standard for cross-platform compatibility | Unity 2018.x and newer |

The Unity Mono adapter can work with either of these frameworks, though it's primarily optimized for .NET Framework 3.5 as that remains the most common for Mono-based Unity games. The `BepInEx.Unity.Mono.csproj` targets both `net35` and `netstandard2.0` [Runtimes/Unity/BepInEx.Unity.Mono/BepInEx.Unity.Mono.csproj:4]().

Sources:
- [Runtimes/Unity/BepInEx.Unity.Mono/BepInEx.Unity.Mono.csproj:4]()
- [Runtimes/Unity/BepInEx.Unity.Common/UnityInfo.cs:62]()

## Execution Flow

The execution flow of BepInEx in a Unity Mono game follows these general steps:

```mermaid
sequenceDiagram
    participant Game as "Unity Game Process"
    participant Doorstop as "Doorstop/Unity Doorstop"
    participant MonoPreloader as "Unity Mono Preloader"
    participant BepInExCore as "BepInEx Core"
    participant Chainloader as "Plugin Chainloader"
    participant Plugins as "Plugins"
    
    Game->>Doorstop: Start game
    Doorstop->>MonoPreloader: Inject & initialize (UnityPreloaderRunner.PreloaderPreMain)
    MonoPreloader->>MonoPreloader: Detect platform (PlatformUtils.SetPlatform)
    MonoPreloader->>MonoPreloader: Set up Mono environment (Paths.SetExecutablePath)
    MonoPreloader->>MonoPreloader: Load critical assemblies (LoadCriticalAssemblies)
    MonoPreloader->>MonoPreloader: Patch assemblies (EntrypointPatcher.PatchEntrypoint)
    MonoPreloader->>BepInExCore: Initialize core (UnityPreloader.Run)
    BepInExCore->>Chainloader: Initialize (UnityChainloader.StaticStart)
    Chainloader->>Chainloader: Discover plugins
    Chainloader->>Chainloader: Resolve dependencies
    Chainloader->>Plugins: Load plugins
    Plugins->>Game: Modify game behavior
```

The Unity Mono adapter follows this flow and handles Unity-specific aspects like:
- Ensuring compatibility with Unity's Mono implementation
- Proper timing of plugin loading to align with Unity's lifecycle
- Patching Unity-specific methods and assemblies as needed

The `UnityPreloaderRunner.PreloaderPreMain` method is the initial entry point for the BepInEx preloader in Unity Mono environments [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs:45-60](). It sets up paths, loads critical assemblies like `Mono.Cecil.dll` and `0Harmony.dll` [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs:31-43](), and then calls `PreloaderMain` to run the actual preloader [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs:59]().

The `EntrypointPatcher` is responsible for injecting the `UnityChainloader.StaticStart` method call into a Unity assembly's entry point, typically `UnityEngine.dll` or `UnityEngine.CoreModule.dll` [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/EntrypointPatcher.cs:40-128](). This ensures that BepInEx's plugin loading process begins at an appropriate time during the game's startup.

Sources:
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs:31-60]()
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/EntrypointPatcher.cs:40-128]()

## Unity Package Dependencies

The Unity Mono adapter has several key package dependencies that enable it to function with Unity's Mono runtime:

| Package | Version | Purpose |
|---------|---------|---------|
| UnityEngine | 5.6.1 | Core Unity engine types |
| Unity.InputSystem | 1.5.0 | Support for Unity's input system |
| HarmonyX | 2.10.2 | Method patching and interception |

These dependencies allow BepInEx to interact with Unity's APIs and modify game behavior at runtime.

Sources:
- [Runtimes/Unity/BepInEx.Unity.Mono/BepInEx.Unity.Mono.csproj:19-22]()

## Technical Implementation Details

The Unity Mono adapter is designed to target the specific requirements of Unity's Mono runtime:

- It's built primarily for .NET Framework 3.5, which aligns with many Unity games [Runtimes/Unity/BepInEx.Unity.Mono/BepInEx.Unity.Mono.csproj:4]()
- It leverages HarmonyX for runtime method patching and interception [Runtimes/Unity/BepInEx.Unity.Mono/BepInEx.Unity.Mono.csproj:19]()
- It includes a dedicated preloader (`BepInEx.Unity.Mono.Preloader`) that initializes BepInEx before the game's main code executes [Runtimes/Unity/BepInEx.Unity.Mono/BepInEx.Unity.Mono.csproj:15]()
- It provides integration with Unity's engine APIs through the referenced `UnityEngine` package [Runtimes/Unity/BepInEx.Unity.Mono/BepInEx.Unity.Mono.csproj:20]()

### MonoBehaviour-based Plugins

Plugins for Unity Mono games typically inherit from `BaseUnityPlugin`, which itself inherits from `UnityEngine.MonoBehaviour` [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:11](). This allows plugins to leverage Unity's component model and lifecycle methods (e.g., `Awake`, `Start`, `Update`).

The `BaseUnityPlugin` constructor automatically retrieves plugin metadata using `MetadataHelper.GetMetadata` and initializes a `PluginInfo` object [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:19-31](). It also creates a `ManualLogSource` for plugin-specific logging [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:33]() and a `ConfigFile` for configuration management [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:35]().

```mermaid
classDiagram
    class UnityEngineMonoBehaviour {
        "+Awake()"
        "+Start()"
        "+Update()"
    }

    class BaseUnityPlugin {
        "+PluginInfo Info"
        "#ManualLogSource Logger"
        "+ConfigFile Config"
        "+BaseUnityPlugin()"
    }

    UnityEngineMonoBehaviour <|-- BaseUnityPlugin
```

Sources:
- [Runtimes/Unity/BepInEx.Unity.Mono/BepInEx.Unity.Mono.csproj:1-23]()
- [Runtimes/Unity/BepInEx.Unity.Mono/BaseUnityPlugin.cs:11-53]()

### Doorstop Injection

Doorstop is the primary injection method for BepInEx in Unity Mono games. It works by modifying the game's startup process to load BepInEx's preloader DLL before the game's own managed code.

1. **Doorstop Configuration**: Doorstop is configured to invoke `BepInEx.Unity.Mono.Preloader.dll`. The path to this DLL, the game's executable path, and other relevant directories are passed as environment variables (`DOORSTOP_INVOKE_DLL_PATH`, `DOORSTOP_PROCESS_PATH`, `DOORSTOP_MANAGED_FOLDER_DIR`) [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs:49-55]().
2. **Preloader Execution**: When the game starts, Doorstop loads and executes the `UnityPreloaderRunner.PreloaderPreMain` method [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs:45]().
3. **Environment Setup**: `PreloaderPreMain` sets up BepInEx's internal `Paths` based on the Doorstop-provided environment variables [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs:49-55]().
4. **Critical Assembly Loading**: It then force-loads critical assemblies like `Mono.Cecil.dll` and `0Harmony.dll` to ensure BepInEx uses its own versions [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs:31-43]().
5. **Assembly Resolution**: An `AppDomain.CurrentDomain.AssemblyResolve` event handler (`LocalResolve`) is registered to help resolve BepInEx's assemblies and plugin assemblies from the correct directories [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs:58-59]().
6. **Patcher Execution**: The `UnityPreloader.Run()` method is called, which triggers the `AssemblyPatcher` system. The `EntrypointPatcher` then modifies a core Unity assembly (e.g., `UnityEngine.CoreModule.dll`) to call `UnityChainloader.StaticStart` at an early stage of the game's initialization [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs:70]() [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/EntrypointPatcher.cs:40-128]().

Sources:
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloaderRunner.cs:31-109]()
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/EntrypointPatcher.cs:40-128]()

## Summary

The Unity Mono adapter is a crucial component of BepInEx that enables the framework to function with Unity games that use the traditional Mono compiler. It provides:

1. Seamless integration with Unity's Mono runtime
2. Support for .NET Framework 3.5 and .NET Standard 2.0
3. Efficient method patching through HarmonyX
4. Proper handling of Unity-specific environment requirements
5. A dedicated preloader for early initialization and assembly patching
6. `BaseUnityPlugin` for MonoBehaviour-based plugin development
7. Doorstop as the primary injection mechanism

---

# Page: Unity IL2CPP

# Unity IL2CPP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Runtimes/NET/BepInEx.NET.Common/NetChainloader.cs](Runtimes/NET/BepInEx.NET.Common/NetChainloader.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj](Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs)
- [Runtimes/Unity/BepInEx.Unity.Mono/Bootstrap/UnityChainloader.cs](Runtimes/Unity/BepInEx.Unity.Mono/Bootstrap/UnityChainloader.cs)

</details>



This document provides a high-level overview of BepInEx's support for Unity IL2CPP games. IL2CPP is Unity's ahead-of-time (AOT) compilation technology that converts C# source code into native C++ binaries (`GameAssembly.dll` or `libil2cpp.so`) alongside type metadata (`global-metadata.dat`). Because native binaries cannot be directly modified or loaded by managed .NET code, BepInEx implements a sophisticated pipeline to generate managed wrappers and bridge the gap between .NET Core (CoreCLR) and the native runtime.

As a parent page, this section covers the general architecture, configuration, and project structure. For detailed technical specifications, refer to the child pages:
- [IL2CPP Interop Generation](#4.2.1) — Detail the Cpp2IL and Il2CppInterop.Generator pipeline for creating managed wrappers
- [IL2CPP Runtime Integration](#4.2.2) — Explain how Il2CppInterop.Runtime bridges managed code to native IL2CPP

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:1-53](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs:1-150]()

---

## Architecture and Components

The IL2CPP runtime target (`BepInEx.Unity.IL2CPP`) runs on a bundled .NET Core / CoreCLR environment injected into the game process via native loaders. It relies on several core classes to orchestrate preloading, interop generation, and chainloading.

```mermaid
graph TB
    subgraph "Native Side"
        GameAsm["GameAssembly.dll/so"]
        Metadata["global-metadata.dat"]
    end

    subgraph "BepInEx Preloader & Core"
        Preloader["BepInEx.Preloader.Core"]
        InteropMgr["Il2CppInteropManager<br/>Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs"]
    end

    subgraph "Runtime Bridge & Chainloader"
        Runtime["Il2CppInterop.Runtime"]
        Chainloader["IL2CPPChainloader<br/>Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs"]
    end

    GameAsm --> InteropMgr
    Metadata --> InteropMgr
    InteropMgr --> Runtime
    Runtime --> Chainloader
    Chainloader --> Plugins["User Plugins"]

    style InteropMgr fill:#f9f9f9
    style Chainloader fill:#f9f9f9
```
*Figure 1: High-level component relationship mapping natural subsystems to classes such as `IL2CPPChainloader` and `Il2CppInteropManager`.*

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs:18-150](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:1-26]()

---

## IL2CPP Interop Generation Pipeline

Because IL2CPP compiles managed code to native instructions, plugins cannot directly reference game classes. BepInEx resolves this by dynamically generating managed wrapper assemblies (`Il2Cpp*.dll`) on startup. 

The pipeline uses `Cpp2IL` to analyze the native `GameAssembly` and `global-metadata.dat`, producing dummy assemblies. These dummy assemblies are then processed by `Il2CppInterop.Generator` to output functional interop wrappers that perform P/Invoke calls into the native runtime.

For deep technical details on analysis layers, generator options, assembly caching, and hash verification, see [IL2CPP Interop Generation](#4.2.1).

```mermaid
graph LR
    Native["Native Binaries<br/>GameAssembly & Metadata"] --> Cpp2IL["Cpp2IL Core"]
    Cpp2IL --> Dummy["Dummy Assemblies"]
    Dummy --> Generator["Il2CppInterop.Generator"]
    Generator --> InteropAsm["Interop Assemblies<br/>BepInEx/interop/*.dll"]
    InteropAsm --> Runtime["Il2CppInterop.Runtime"]

    style Cpp2IL fill:#f9f9f9
    style Generator fill:#f9f9f9
    style InteropAsm fill:#f9f9f9
```
*Figure 2: Flow of IL2CPP interop assembly generation from native binaries to managed wrappers.*

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:15-26](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs:92-93]()

---

## IL2CPP Runtime Integration

Once interop assemblies are generated and loaded, BepInEx bridges managed calls to the native IL2CPP runtime using `Il2CppInterop.Runtime`. 

The `IL2CPPChainloader` (`[Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs:18-150]()`) hooks native export functions such as `il2cpp_runtime_invoke` via native detour libraries (e.g., MonoMod RuntimeDetour, Iced, and Dobby). This hook intercepts early game execution (triggered on `Internal_ActiveSceneChanged`), initializes logging sources via `IL2CPPLogSource` and `IL2CPPUnityLogSource`, and starts plugin loading (`IL2CPPChainloader.Execute()`).

For detailed information on runtime type registration, method marshalling, memory management, and hooking mechanisms, see [IL2CPP Runtime Integration](#4.2.2).

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/IL2CPPChainloader.cs:56-146]()

---

## Project Dependencies and Configuration

The IL2CPP project configuration references specific interop and analysis packages required to bridge CoreCLR with IL2CPP.

```xml
<!-- Example Package References in BepInEx.Unity.IL2CPP.csproj -->
<PackageReference Include="Il2CppInterop.Runtime" Version="1.5.3" />
<PackageReference Include="Il2CppInterop.Generator" Version="1.5.3" />
<PackageReference Include="Il2CppInterop.HarmonySupport" Version="1.5.3" />
<PackageReference Include="Samboy063.Cpp2IL.Core" Version="2022.1.0-development.1452" />
<PackageReference Include="MonoMod.RuntimeDetour" Version="22.7.31.1" />
```

### Core Configuration Settings
- `UpdateInteropAssemblies`: Controls whether BepInEx checks for updates and regenerates interop assemblies.
- `UnityBaseLibrariesSource`: Source endpoint for downloading matching Unity base libraries (`UnityEngine.dll`, etc.) for wrapper generation.
- `PreloadIL2CPPInteropAssemblies`: Determines whether all interop assemblies are preloaded into the `AppDomain` in parallel prior to plugin execution.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:15-26]()

---

# Page: IL2CPP Interop Generation

# IL2CPP Interop Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs)
- [nuget.config](nuget.config)

</details>



This document covers the interop assembly generation process for IL2CPP games. This is the multi-stage pipeline that transforms native IL2CPP binaries and metadata into managed assemblies that plugins can reference and use.

For information about how the generated interop assemblies are used at runtime to bridge managed code to native IL2CPP, see [IL2CPP Runtime Integration](#4.2.2). For general IL2CPP support architecture, see [Unity IL2CPP](#4.2).

## Purpose

IL2CPP games compile C# code to native C++ during the Unity build process. This eliminates the managed IL code and type metadata that BepInEx normally relies on for plugin interaction. The interop generation pipeline solves this by:

1. **Analyzing the native binary** (`GameAssembly.dll`/`.so`) and metadata file (`global-metadata.dat`) to recover type information
2. **Generating dummy assemblies** that describe the game's types but contain no implementation
3. **Creating interop assemblies** that provide managed wrappers around native function calls via P/Invoke

This allows plugins to be written against familiar C# types while the interop runtime handles marshalling calls to/from native code.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:1-113]()

## Generation Manager

The `Il2CppInteropManager` class orchestrates the entire generation process and is invoked during preloader initialization.

```mermaid
graph TB
    Preloader["Preloader.Run()"]
    Init["Il2CppInteropManager.Initialize()"]
    CheckGen["CheckIfGenerationRequired()"]
    Generate["GenerateInteropAssemblies()"]
    SetupRuntime["Il2CppInteropRuntime.Create()"]
    
    Preloader --> Init
    Init --> CheckGen
    CheckGen -->|"Hash mismatch or no cache"| Generate
    CheckGen -->|"Hash match"| SetupRuntime
    Generate --> SetupRuntime
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:39-143]()

## Configuration Options

The generation process is controlled by several configuration entries that affect behavior and output:

| Configuration Key | Default | Purpose |
|------------------|---------|---------|
| `UpdateInteropAssemblies` | `true` | Whether to automatically regenerate when outdated [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:48-55]() |
| `UnityBaseLibrariesSource` | `https://unity.bepinex.dev/libraries/{VERSION}.zip` | URL template for Unity base library downloads [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:57-65]() |
| `UnhollowerDeobfuscationRegex` | `""` | RegEx for renaming obfuscated type/member names [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:67-74]() |
| `ScanMethodRefs` | `Environment.Is64BitProcess` | Enable xref scanning for dead method detection [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:76-79]() |
| `DumpDummyAssemblies` | `false` | Save Cpp2IL dummy assemblies to disk [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:81-85]() |
| `IL2CPPInteropAssembliesPath` | `{BepInEx}` | Base path for interop assembly storage [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:86-94]() |
| `PreloadIL2CPPInteropAssemblies` | `true` | Automatically load interop assemblies before plugins [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:96-102]() |
| `GlobalMetadataPath` | `{GameDataPath}/il2cpp_data/Metadata/global-metadata.dat` | Path to IL2CPP metadata file [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:104-113]() |

**Path Placeholders**: The path configurations support `{BepInEx}`, `{ProcessName}`, and `{GameDataPath}` template substitution [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:86-113]().

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:48-113]()

## Generation Pipeline Architecture

The generation process follows a linear pipeline with distinct stages:

```mermaid
graph LR
    subgraph Inputs["Input Files"]
        GameAsm["GameAssembly.dll/so"]
        Metadata["global-metadata.dat"]
        UnityLibs["Unity Base Libraries"]
    end
    
    subgraph Stage1["Stage 1: Cpp2IL"]
        Cpp2IL["LibCpp2IlBinaryRegistry & Cpp2IL"]
        DummyAsm["AsmResolver AssemblyDefinitions"]
    end
    
    subgraph Stage2["Stage 2: Il2CppInterop.Generator"]
        InteropGen["Il2CppInteropGenerator"]
        InteropAsm["Interop Assemblies"]
    end
    
    subgraph Output["Output & Caching"]
        HashFile["assembly-hash.txt"]
    end
    
    GameAsm --> Cpp2IL
    Metadata --> Cpp2IL
    Cpp2IL --> DummyAsm
    
    DummyAsm --> InteropGen
    UnityLibs --> InteropGen
    InteropGen --> InteropAsm
    InteropAsm --> HashFile
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:39-46]()

## Hash-Based Regeneration Detection

To avoid unnecessary regeneration on every game launch, the manager computes hashes of all input files and dependencies to validate cache integrity.

```mermaid
flowchart TD
    Start["CheckIfGenerationRequired"]
    DirExists{"interop/ directory exists?"}
    HashExists{"assembly-hash.txt exists?"}
    Compute["ComputeHash"]
    Compare{"Hash matches stored hash?"}
    UpdateCfg{"UpdateInteropAssemblies config = true?"}
    
    Start --> DirExists
    DirExists -->|No| GenRequired["Return true"]
    DirExists -->|Yes| HashExists
    HashExists -->|No| UpdateCfg
    HashExists -->|Yes| Compute
    Compute --> Compare
    Compare -->|Match| NoGen["Return false"]
    Compare -->|Mismatch| UpdateCfg
    UpdateCfg -->|No| LogWarn["Log warning"]
    UpdateCfg -->|Yes| GenRequired
    LogWarn --> NoGen
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:125-143]()

## Unity Base Libraries Download

Before generation can begin, Unity's base libraries (`mscorlib.dll`, `UnityEngine.dll`, etc.) must be available for the interop generator to reference.

```mermaid
sequenceDiagram
    participant Manager as Il2CppInteropManager
    participant Config as UnityBaseLibrariesSource
    participant FS as File System
    participant HTTP as HTTP Client
    
    Manager->>Config: Resolve URL template with version
    Manager->>FS: Check unity-libs/ directory
    
    alt File exists locally
        FS-->>Manager: Use existing file
    else File missing
        Manager->>HTTP: Download ZIP
        HTTP-->>Manager: ZIP stream
        Manager->>FS: Save to unity-libs/
    end
    
    Manager->>FS: Extract ZIP to unity-libs/
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:57-65]()

## Stage 1: Cpp2IL Execution and Assembly Conversion

Cpp2IL analyzes the native IL2CPP binary and metadata to reconstruct type definitions as managed assemblies (`AsmResolver.DotNet.AssemblyDefinition`). 

BepInEx includes an internal converter class (`AsmToCecilConverter`) that bridges `AsmResolver` assemblies to Mono.Cecil `AssemblyDefinition` formats when needed by downstream patching or compilation steps.

```mermaid
graph TB
    subgraph Cpp2ILInputs["Inputs"]
        GameAsm["GameAssembly Path"]
        MetaPath["global-metadata.dat Path"]
    end
    
    subgraph Cpp2ILProcessing["Processing"]
        Init["LibCpp2IlBinaryRegistry & InstructionSetRegistry"]
        Build["Build Dummy Assemblies"]
    end
    
    subgraph Conversion["AsmToCecilConverter"]
        AsmRes["AsmResolver AssemblyDefinition"]
        Cecil["Mono.Cecil AssemblyDefinition"]
    end
    
    GameAsm --> Init
    MetaPath --> Init
    Init --> Build
    Build --> AsmRes
    AsmRes --> Cecil
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:39-46](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs:10-62]()

## Stage 2: Il2CppInterop.Generator Execution

Il2CppInterop.Generator transforms the dummy assemblies into full interop assemblies with P/Invoke wrappers and marshalling code.

```mermaid
graph TB
    subgraph GeneratorInputs["Inputs"]
        DummyAsm["Cpp2IL Dummy Assemblies"]
        UnityLibs["Unity Base Libraries"]
    end
    
    subgraph GenerationProcess["Pipeline"]
        Create["Il2CppInteropGenerator.Create"]
        Run["Run Generation"]
    end
    
    subgraph GeneratedOutput["Output"]
        Interop["Interop Assemblies (.dll)"]
    end
    
    DummyAsm --> Create
    UnityLibs --> Create
    Create --> Run
    Run --> Interop
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:25-30]()

## Assembly Resolution and Preloading

Generated interop assemblies must be resolvable by the CLR when plugins reference types from them. The manager sets up custom assembly resolution and supports preloading assemblies in parallel prior to plugin loading.

```mermaid
graph LR
    PluginLoad["Plugin loads reference"]
    CLR["CLR AssemblyResolve event"]
    Handler["ResolveInteropAssemblies"]
    TryResolve["TryResolveDllAssembly"]
    
    PluginLoad --> CLR
    CLR --> Handler
    Handler --> TryResolve
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:96-102]()

## Key Classes and Files

| Class / File | Role |
|------------|------|
| `Il2CppInteropManager` | Main orchestrator for generation pipeline [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:39-40]() |
| `AsmToCecilConverter` | Internal converter between `AsmResolver` and Mono.Cecil [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs:10-62]() |

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:39-143](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs:10-62]()

---

# Page: IL2CPP Runtime Integration

# IL2CPP Runtime Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Logging/IL2CPPLogSource.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Logging/IL2CPPLogSource.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Utils/Collections/CollectionExtensions.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Utils/Collections/CollectionExtensions.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Utils/Il2CppUtils.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Utils/Il2CppUtils.cs)

</details>



This document explains how the `Il2CppInterop.Runtime` library bridges managed plugin code to native IL2CPP game code during execution. This covers the runtime components that enable plugins to interact with IL2CPP games as if they were managed C# assemblies.

For information about how interop assemblies are generated from IL2CPP binaries, see [IL2CPP Interop Generation](#4.2.1). For the complete IL2CPP pipeline including generation and runtime, see [Unity IL2CPP](#4.2).

## Overview

After interop assemblies are generated, BepInEx must initialize the `Il2CppInterop.Runtime` to enable managed-to-native bridging. The runtime provides:

1. **Managed Wrapper Classes**: C# classes in interop assemblies that correspond to IL2CPP types
2. **P/Invoke Infrastructure**: Automatic marshalling between managed and native function calls
3. **Native Hooking**: Integration with Dobby (ARM) and Iced (x86/x64) for detouring native functions
4. **Type System Integration**: Runtime type information and method resolution
5. **Harmony Support**: Patching capabilities for IL2CPP methods

The runtime acts as a translation layer, intercepting calls from plugin code and forwarding them to the native `GameAssembly` through P/Invoke, while handling all necessary marshalling and type conversions.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:231-252](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:64-66]()

## Runtime Initialization Sequence

The IL2CPP runtime is initialized during the preloader phase, after interop assemblies are generated or loaded from cache.

Diagram: IL2CPP Runtime Initialization Flow
```mermaid
sequenceDiagram
    participant Preloader as "Preloader"
    participant Manager as "Il2CppInteropManager"
    participant Runtime as "Il2CppInterop.Runtime"
    participant Detour as "Il2CppInteropDetourProvider"
    participant GameAsm as "GameAssembly"
    
    Preloader->>Manager: Initialize()
    
    Note over Manager: "Set environment variable IL2CPP_INTEROP_DATABASES_LOCATION"
    
    Manager->>Manager: Register AssemblyResolve handler
    Manager->>Manager: GenerateInteropAssemblies()
    
    Manager->>Runtime: Il2CppInteropRuntime.Create(config)
    Note over Runtime: "RuntimeConfiguration: UnityVersion, DetourProvider"
    
    Manager->>Runtime: AddLogger(interopLogger)
    Manager->>Runtime: AddHarmonySupport()
    
    Runtime->>Detour: Create detour provider
    Detour->>Detour: Initialize INativeDetour (Dobby or Iced)
    
    Runtime->>Runtime: Start()
    
    Note over Runtime: "Initialize type system, load metadata databases, set up P/Invoke"
    
    Runtime->>GameAsm: Resolve native function pointers
    
    Preloader->>Manager: PreloadInteropAssemblies()
    Manager->>Manager: Parallel.ForEach(dll files)
    Manager->>Manager: Assembly.Load(name)
    
    Note over Preloader,GameAsm: "Runtime ready for plugin code"
```

**Initialization Process**

The initialization occurs in [`Il2CppInteropManager.Initialize()`](Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:231-252)():

1. **Environment Setup**: Sets `IL2CPP_INTEROP_DATABASES_LOCATION` environment variable to the interop assembly path
2. **Assembly Resolution**: Registers an `AssemblyResolve` handler to load interop assemblies from the designated directory
3. **Generation Check**: Calls `GenerateInteropAssemblies()` which conditionally regenerates assemblies if needed
4. **Runtime Creation**: Creates `Il2CppInteropRuntime` instance with configuration specifying Unity version and detour provider
5. **Logging Integration**: Adds BepInEx logger to forward Il2CppInterop log messages
6. **Harmony Integration**: Calls `AddHarmonySupport()` to enable HarmonyX patching of IL2CPP methods
7. **Runtime Start**: Calls `Start()` to initialize the type system and native function resolution

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:231-252](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:64-66]()

## Runtime Configuration

The `RuntimeConfiguration` object specifies critical parameters for the runtime:

| Configuration Property | Value | Purpose |
|------------------------|-------|---------|
| `UnityVersion` | Parsed from `UnityInfo.Version` | Enables version-specific IL2CPP behavior and structure layouts |
| `DetourProvider` | `Il2CppInteropDetourProvider` | Provides native hooking implementation for method detours |

The Unity version is extracted from the game's metadata and converted to a three-component version (`Major.Minor.Build`) to match Il2CppInterop's expected format.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:244-248]()

## Managed-to-Native Bridge Architecture

The runtime enables plugin code to call IL2CPP game methods through automatically generated P/Invoke wrappers in interop assemblies.

Diagram: Managed to Native Bridge Architecture
```mermaid
graph TB
    subgraph "Plugin Code Space"
        Plugin["User Plugin"]
        InteropClass["Interop Assembly Class"]
    end
    
    subgraph "Il2CppInterop.Runtime"
        RuntimeCore["Il2CppInterop.Runtime"]
        TypeSystem["IL2CPP Type System"]
        Marshaller["Marshalling Layer"]
        PInvoke["P/Invoke Handlers"]
    end
    
    subgraph "Native Game Space"
        GameAssembly["GameAssembly"]
        Il2CppFunctions["il2cpp_* Runtime Functions"]
        GameMethods["Native Game Methods"]
    end
    
    Plugin-->InteropClass
    InteropClass-->RuntimeCore
    RuntimeCore-->TypeSystem
    RuntimeCore-->Marshaller
    Marshaller-->PInvoke
    PInvoke-->GameAssembly
    GameAssembly-->Il2CppFunctions
    GameAssembly-->GameMethods
    
    TypeSystem-.->|"Method Resolution"|PInvoke
    RuntimeCore-.->|"Type Information"|TypeSystem
```

**Bridge Components**

| Component | Responsibility | Location |
|-----------|---------------|----------|
| **Interop Assembly Classes** | Generated wrapper classes matching IL2CPP types | `BepInEx/interop/*.dll` |
| **Il2CppInterop.Runtime** | Core runtime infrastructure, type system, marshalling | NuGet package dependency |
| **Marshalling Layer** | Converts managed objects to native pointers and vice versa | Runtime internal |
| **P/Invoke Handlers** | Generated DllImport functions targeting GameAssembly | Interop assemblies |
| **IL2CPP Runtime Functions** | Native `il2cpp_*` functions for object manipulation | GameAssembly |

**Execution Flow**

When plugin code calls a method on an interop class:

1. The interop class method contains a P/Invoke declaration targeting `GameAssembly`
2. The runtime's marshalling layer converts managed parameters to native pointers
3. The P/Invoke call invokes the native function pointer in `GameAssembly`
4. Return values are marshalled back to managed types
5. The result is returned to plugin code

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:244-252](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:21]()

## Native Hooking and Detour System

The runtime uses a detour provider to enable hooking of native IL2CPP methods, which is essential for Harmony patches and method interception.

Diagram: Native Hooking and Detour Architecture
```mermaid
graph TB
    subgraph "BepInEx Hook Integration"
        DetourProvider["Il2CppInteropDetourProvider"]
        DetourWrapper["Il2CppInteropDetour"]
    end
    
    subgraph "Il2CppInterop Native Hooks"
        INativeDetour["INativeDetour"]
        DobbyDetour["Dobby Detour"]
        IcedDetour["Iced Detour"]
    end
    
    subgraph "Native Game"
        OriginalMethod["Original Native Method"]
        Trampoline["Trampoline"]
        DetourTarget["Detour Target"]
    end
    
    DetourProvider-->|"Create"|DetourWrapper
    DetourWrapper-->|"Wraps"|INativeDetour
    INativeDetour-->|"Platform-specific"|DobbyDetour
    INativeDetour-->|"Platform-specific"|IcedDetour
    
    DobbyDetour-->|"Patch"|OriginalMethod
    IcedDetour-->|"Patch"|OriginalMethod
    
    INativeDetour-->|"Generate"|Trampoline
    OriginalMethod-.->|"Jump to"|DetourTarget
    DetourTarget-.->|"Can call"|Trampoline
```

**Detour Provider Implementation**

The [`Il2CppInteropDetourProvider`](Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Il2CppInteropDetourProvider.cs:6-10)() implements the `IDetourProvider` interface required by `Il2CppInterop.Runtime`. It creates detours by:

1. Accepting an original function pointer (`nint original`) and a managed delegate target
2. Calling `INativeDetour.Create()` to create a platform-specific detour
3. Wrapping the native detour in an `Il2CppInteropDetour` adapter

The `Il2CppInteropDetour` wrapper ([Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Il2CppInteropDetourProvider.cs:12-30]()) provides the `IDetour` interface, delegating to the underlying `INativeDetour`:

| Method | Purpose |
|--------|---------|
| `Apply()` | Activates the detour, redirecting the original method |
| `GenerateTrampoline<T>()` | Creates a delegate to call the original unpatched method |
| `Dispose()` | Removes the detour and restores original method |

**Platform-Specific Hooking**

- **Dobby** (ARM/ARM64): Used on ARM-based platforms (mobile, Apple Silicon)
- **Iced** (x86/x64): Used on Intel/AMD platforms (Windows, Linux x64)

The runtime automatically selects the appropriate hooking library based on the current architecture.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Il2CppInteropDetourProvider.cs](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:17](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:244-248]()

## DllImport Resolution for GameAssembly

Since IL2CPP compiles all game code into a single native library (`GameAssembly.dll` on Windows, `libil2cpp.so` on Linux), the runtime must resolve P/Invoke calls to this library.

**Custom DllImport Resolver**

The preloader registers a custom `DllImportResolver` ([Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:97-105]()) for the `Il2CppInterop.Runtime.IL2CPP` assembly:

```csharp
DllImportResolver(string libraryName, Assembly assembly, DllImportSearchPath? searchPath)
{
    if (libraryName == "GameAssembly")
        return NativeLibrary.Load(Il2CppInteropManager.GameAssemblyPath, assembly, searchPath);
    
    return IntPtr.Zero;
}
```

This resolver intercepts any P/Invoke attempts to load "GameAssembly" and redirects them to the actual GameAssembly path.

**GameAssembly Path Resolution**

The path to GameAssembly is determined by [`Il2CppInteropManager.GameAssemblyPath`](Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:121-123)():

1. **Environment Variable**: Checks `BEPINEX_GAME_ASSEMBLY_PATH` environment variable
2. **Default Path**: Falls back to `{GameRootPath}/GameAssembly.{LibrarySuffix}` where:
   - Windows: `GameAssembly.dll`
   - Linux: `GameAssembly.so` (or `libil2cpp.so`)
   - macOS: `GameAssembly.dylib`

This flexible resolution allows overriding the GameAssembly location for non-standard game layouts.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:64](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:97-105](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:121-123]()

## Assembly Resolution and Preloading

The runtime must be able to resolve and load interop assemblies both on-demand and proactively.

Diagram: Assembly Resolution and Preloading Flow
```mermaid
graph LR
    subgraph "Assembly Resolution"
        AppDomain["AppDomain.AssemblyResolve"]
        Resolver["ResolveInteropAssemblies"]
        TryResolve["Utility.TryResolveDllAssembly"]
    end
    
    subgraph "Preloading (Optional)"
        PreloadConfig["PreloadIL2CPPInteropAssemblies"]
        PreloadMethod["PreloadInteropAssemblies"]
        ParallelLoad["Parallel.ForEach"]
    end
    
    subgraph "Interop Assembly Storage"
        InteropPath["IL2CPPInteropAssemblyPath"]
        DllFiles["*.dll files"]
    end
    
    AppDomain-->Resolver
    Resolver-->TryResolve
    TryResolve-->InteropPath
    
    PreloadConfig-->|"If enabled"|PreloadMethod
    PreloadMethod-->ParallelLoad
    ParallelLoad-->InteropPath
    InteropPath-->DllFiles
```

**On-Demand Resolution**

The [`ResolveInteropAssemblies`](Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:223-229)() handler is registered with `AppDomain.CurrentDomain.AssemblyResolve` during initialization:

1. Extracts the assembly name from the resolve request
2. Calls `Utility.TryResolveDllAssembly()` to search the interop directory
3. Returns the loaded assembly if found, or null otherwise

**Proactive Preloading**

The [`PreloadInteropAssemblies`](Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:405-433)() method optionally preloads all interop assemblies before plugin execution:

| Aspect | Details |
|--------|---------|
| **Configuration** | `IL2CPP.PreloadIL2CPPInteropAssemblies` (default: true) |
| **Timing** | Called after chainloader initialization, before plugin loading |
| **Implementation** | Parallel loading of all .dll files in the interop directory |
| **Exclusions** | Skips `netstandard.dll` and `Il2Cppnetstandard.dll` |
| **Load Method** | Uses `Assembly.Load(name)` to respect preloader patches |

Preloading ensures all interop types are available before plugins run and can improve plugin load performance by avoiding on-demand resolution overhead.

**Interop Assembly Path Configuration**

The path is configurable via [`IL2CPPInteropAssembliesPath`](Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:86-94)() config entry, supporting placeholders:
- `{BepInEx}`: Replaced with `Paths.BepInExRootPath`
- `{ProcessName}`: Replaced with `Paths.ProcessName`

Default path: `{BepInEx}/interop` (typically `BepInEx/interop`)

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:223-229](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:405-433](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:86-94](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:140]()

## Harmony Integration

The runtime integrates with HarmonyX to enable patching of IL2CPP methods through the interop layer.

**Harmony Support Activation**

During runtime initialization, [`AddHarmonySupport()`](Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:250)() is called to register Il2CppInterop's Harmony integration. This enables:

1. **IL2CPP Method Patching**: Harmony patches can target methods in interop assemblies
2. **Automatic Detour Generation**: Harmony uses the detour provider to create native hooks
3. **Trampoline Integration**: Original method calls work through the native trampoline system
4. **Type System Integration**: Harmony understands IL2CPP type hierarchies

**Package Dependencies**

The integration requires:
- `Il2CppInterop.HarmonySupport`: Provides Harmony adapter for IL2CPP
- `HarmonyX`: Core patching library

These are specified in [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:16-19]().

**Patching Flow**

When a plugin creates a Harmony patch for an IL2CPP method:

1. Harmony resolves the method in the interop assembly
2. Il2CppInterop translates the managed method to its native function pointer
3. A native detour is created using the detour provider
4. The patch method is compiled to a native delegate
5. The detour redirects the native function to the patch delegate
6. The original method remains callable via trampoline

This enables traditional Harmony prefix/postfix/transpiler patterns to work with IL2CPP games.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:250](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:16-19]()

## Runtime Environment Variables

The runtime uses environment variables for configuration and communication:

| Variable | Set By | Purpose |
|----------|--------|---------|
| `IL2CPP_INTEROP_DATABASES_LOCATION` | BepInEx | Tells Il2CppInterop where to find/store metadata databases |
| `BEPINEX_GAME_ASSEMBLY_PATH` | User (optional) | Overrides GameAssembly location for non-standard layouts |

The `IL2CPP_INTEROP_DATABASES_LOCATION` is set to the interop assembly path at [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:237](), ensuring the runtime can persist and load type metadata caches.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:237](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:121-123]()

## Runtime Dependencies and .NET 6.0 Requirement

IL2CPP support requires .NET 6.0 runtime because `Il2CppInterop.Runtime` targets modern .NET:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `net6.0` | Target Framework | Required by Il2CppInterop libraries |
| `Il2CppInterop.Runtime` | External | Core managed-to-native bridge |
| `Il2CppInterop.HarmonySupport` | External | Harmony integration |
| `Iced` | External | x86/x64 disassembly and hooking |
| `Dobby` | Bundled | ARM/ARM64 native hooking |

The .NET 6.0 runtime is bundled with BepInEx IL2CPP distributions and loaded via CoreCLR hosting. Unity's IL2CPP runtime does not conflict with the bundled .NET runtime as they operate in separate process spaces.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:4](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:16-26]()

## Utility Functions

The `BepInEx.Unity.IL2CPP` project includes several utility functions to aid in IL2CPP integration:

### `Il2CppUtils.AddComponent`

The `Il2CppUtils.AddComponent` method ([Runtimes/Unity/BepInEx.Unity.IL2CPP/Utils/Il2CppUtils.cs:14-23]()) provides a way to add managed components to Unity `GameObject`s in an IL2CPP environment.

```csharp
public static Il2CppObjectBase AddComponent(Type t)
{
    if (managerGo == null)
        managerGo = new GameObject { hideFlags = HideFlags.HideAndDontSave, name = "BepInEx_Manager" };

    if (!ClassInjector.IsTypeRegisteredInIl2Cpp(t))
        ClassInjector.RegisterTypeInIl2Cpp(t);

    return managerGo.AddComponent(Il2CppType.From(t));
}
```

This method ensures that the managed type `t` is registered with the IL2CPP runtime via `ClassInjector.RegisterTypeInIl2Cpp(t)` before attempting to add it as a component to a `GameObject`. It uses a static `GameObject` named `BepInEx_Manager` to host these components.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Utils/Il2CppUtils.cs:14-23]()

### `CollectionExtensions`

The `BepInEx.Unity.IL2CPP.Utils.Collections.CollectionExtensions` class ([Runtimes/Unity/BepInEx.Unity.IL2CPP/Utils/Collections/CollectionExtensions.cs:5-17]()) provides extension methods to wrap managed `System.Collections` enumerators and enumerables to their IL2CPP counterparts and vice-versa.

| Method | Purpose |
|---|---|
| `WrapToIl2Cpp(this System.Collections.IEnumerator self)` | Wraps a managed `IEnumerator` into an IL2CPP `Il2CppSystem.Collections.IEnumerator`. |
| `WrapToManaged(this IEnumerator self)` | Wraps an IL2CPP `IEnumerator` into a managed `System.Collections.IEnumerator`. |
| `WrapToIl2Cpp(this System.Collections.IEnumerable self)` | Wraps a managed `IEnumerable` into an IL2CPP `Il2CppSystem.Collections.IEnumerable`. |
| `WrapToManaged(this IEnumerable self)` | Wraps an IL2CPP `IEnumerable` into a managed `System.Collections.IEnumerable`. |

These methods are crucial for seamless interaction between managed plugin code and IL2CPP game code when dealing with collections.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Utils/Collections/CollectionExtensions.cs:5-17]()

## Error Handling and Diagnostics

The runtime includes comprehensive logging integration:

**Logger Setup**

During initialization, a BepInEx logger is added to the runtime ([Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:241-242]()):
```csharp
var interopLogger = LoggerFactory.CreateLogger("Il2CppInterop");
// ... later ...
.AddLogger(interopLogger)
```

This forwards all `Il2CppInterop` log messages to BepInEx's logging system, including:
- Type resolution issues
- Native method binding failures
- Marshalling errors
- Detour creation problems

**IL2CPPLogSource**

The [`IL2CPPLogSource`](Runtimes/Unity/BepInEx.Unity.IL2CPP/Logging/IL2CPPLogSource.cs:7-25)() registers a callback delegate using `il2cpp_register_log_callback` ([Runtimes/Unity/BepInEx.Unity.IL2CPP/Logging/IL2CPPLogSource.cs:11-12]()) to capture native log entries coming directly from the IL2CPP runtime and forward them into the BepInEx logging infrastructure.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:144-148](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:241-242](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Logging/IL2CPPLogSource.cs:7-25]()

---

# Page: .NET Framework

# .NET Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Runtimes/NET/BepInEx.NET.Framework.Launcher/BepInEx.NET.Framework.Launcher.csproj](Runtimes/NET/BepInEx.NET.Framework.Launcher/BepInEx.NET.Framework.Launcher.csproj)
- [Runtimes/NET/BepInEx.NET.Framework.Launcher/Program.cs](Runtimes/NET/BepInEx.NET.Framework.Launcher/Program.cs)
- [Runtimes/NET/BepInEx.NET.Shared/SharedEntrypoint.cs](Runtimes/NET/BepInEx.NET.Shared/SharedEntrypoint.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Il2CppInteropDetourProvider.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Il2CppInteropDetourProvider.cs)
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/BepInEx.Unity.Mono.Preloader.csproj](Runtimes/Unity/BepInEx.Unity.Mono.Preloader/BepInEx.Unity.Mono.Preloader.csproj)

</details>



## Purpose and Scope

This document details how BepInEx adapts to and functions within .NET Framework applications through the `BepInEx.NET.Framework.Launcher` project [Runtimes/NET/BepInEx.NET.Framework.Launcher/BepInEx.NET.Framework.Launcher.csproj:1-21](). It covers the architecture, proxy launcher approach, assembly resolution systems, and implementation details of BepInEx's .NET Framework runtime adapter. For information about .NET Core support, see [.NET Core](#4.4).

Sources: [Runtimes/NET/BepInEx.NET.Framework.Launcher/BepInEx.NET.Framework.Launcher.csproj:1-21]()

## Architecture Overview

BepInEx provides a dedicated runtime adapter for .NET Framework applications utilizing a proxy launcher approach. Instead of injecting via native hooking libraries like Doorstop (commonly used in Unity Mono), the launcher executable acts as the primary process entry point, hosting the `AppDomain` and initializing the preloader before loading the target application binaries.

```mermaid
graph TD
    Launcher["BepInEx.NET.Framework.Launcher.Program"] -->|calls| OuterMain["NetPreloaderRunner.OuterMain"]
    OuterMain -->|registers| RemoteResolve["SharedEntrypoint.RemoteResolve"]
    OuterMain -->|registers| LocalResolve["SharedEntrypoint.LocalResolve"]
    OuterMain -->|calls| PreloaderMain["NetPreloaderRunner.PreloaderMain"]
    PreloaderMain -->|invokes| NetPreloader["BepInEx.Preloader.Core.NetPreloader.Start"]
    NetPreloader -->|loads| Chainloader["BepInEx.Core.Chainloader"]
```
Sources: [Runtimes/NET/BepInEx.NET.Framework.Launcher/Program.cs:1-91](), [Runtimes/NET/BepInEx.NET.Shared/SharedEntrypoint.cs:1-83]()

## Components and Implementation

The .NET Framework runtime adapter consists of several key classes handling process execution, assembly resolution, and preloader bootstrapping.

### Program and NetPreloaderRunner

The entry point of the launcher is `BepInEx.NET.Framework.Launcher.Program.Main` [Runtimes/NET/BepInEx.NET.Framework.Launcher/Program.cs:25-58](). It configures `ResolveDirectories` for debugging or production paths [Runtimes/NET/BepInEx.NET.Framework.Launcher/Program.cs:13-44](), attaches the remote assembly resolver, and passes control to `NetPreloaderRunner.OuterMain` [Runtimes/NET/BepInEx.NET.Framework.Launcher/Program.cs:48]().

`NetPreloaderRunner` handles platform setup via `PlatformUtils.SetPlatform()` [Runtimes/NET/BepInEx.NET.Framework.Launcher/Program.cs:83](), registers the executable path via `Paths.SetExecutablePath(filename)` [Runtimes/NET/BepInEx.NET.Framework.Launcher/Program.cs:85](), wires up local assembly resolution (`SharedEntrypoint.LocalResolve`) [Runtimes/NET/BepInEx.NET.Framework.Launcher/Program.cs:87](), initializes logging and the console manager, and starts the preloader via `NetPreloader.Start(args)` [Runtimes/NET/BepInEx.NET.Framework.Launcher/Program.cs:71]().

```mermaid
classDiagram
    class Program {
        +List~string~ ResolveDirectories
        +Main(string[] args)
        +ReadExit()
    }
    class NetPreloaderRunner {
        +PreloaderMain(string[] args)
        +OuterMain(string[] args, string filename)
    }
    class SharedEntrypoint {
        +RemoteResolve(List~string~ resolveDirectories) ResolveEventHandler
        +LocalResolve(object sender, ResolveEventArgs args) Assembly
    }
    class LocalUtility {
        +TryResolveDllAssembly(AssemblyName assemblyName, string directory, out Assembly assembly) bool
    }

    Program --> NetPreloaderRunner : "calls OuterMain"
    Program --> SharedEntrypoint : "uses RemoteResolve"
    NetPreloaderRunner --> SharedEntrypoint : "uses LocalResolve"
    SharedEntrypoint --> LocalUtility : "calls TryResolveDllAssembly"
```
Sources: [Runtimes/NET/BepInEx.NET.Framework.Launcher/Program.cs:1-91](), [Runtimes/NET/BepInEx.NET.Shared/SharedEntrypoint.cs:1-144]()

### Assembly Resolution (`SharedEntrypoint`)

Because BepInEx core assemblies and plugins reside in subdirectories (`BepInEx/core`, `BepInEx/plugins`), standard runtime assembly loading fails without custom resolution handlers. `SharedEntrypoint` provides two crucial methods:

- `RemoteResolve`: Returns a `ResolveEventHandler` that iterates through specified `resolveDirectories`, recursively scanning subdirectories for matching `.dll` or `.exe` files and loading them via `Assembly.LoadFrom` [Runtimes/NET/BepInEx.NET.Framework.Launcher/Program.cs:46](), [Runtimes/NET/BepInEx.NET.Shared/SharedEntrypoint.cs:16-64]().
- `LocalResolve`: Intercepts `AppDomain.CurrentDomain.AssemblyResolve` events to locate already loaded assemblies or resolve missing ones from `Paths.BepInExAssemblyDirectory`, `Paths.PatcherPluginPath`, and `Paths.PluginPath` [Runtimes/NET/BepInEx.NET.Shared/SharedEntrypoint.cs:66-82]().

Sources: [Runtimes/NET/BepInEx.NET.Shared/SharedEntrypoint.cs:1-83]()

## Execution Flow

When launched, the launcher initializes the environment, sets up assembly resolvers, and triggers the preloader before yielding control to the application workflow.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Prog as "Program.Main"
    participant AppDom as "AppDomain.CurrentDomain"
    participant Runner as "NetPreloaderRunner"
    participant Preloader as "NetPreloader"
    
    User->>Prog: Execute launcher EXE
    Prog->>AppDom: Add AssemblyResolve (RemoteResolve)
    Prog->>Runner: OuterMain(args, filename)
    Runner->>Runner: PlatformUtils.SetPlatform()
    Runner->>Runner: Paths.SetExecutablePath(filename)
    Runner->>AppDom: Add AssemblyResolve (LocalResolve)
    Runner->>Runner: PreloaderMain(args)
    Runner->>Preloader: NetPreloader.Start(args)
    Preloader->>Preloader: Initialize Core & Chainloader
```
Sources: [Runtimes/NET/BepInEx.NET.Framework.Launcher/Program.cs:25-90]()

## Target Framework Support

The launcher project targets multiple .NET Framework versions to guarantee backwards compatibility across legacy and modern desktop applications:

| Target Framework | Project Setting | Description |
|------------------|-----------------|-------------|
| .NET Framework 4.0 | `net40` | Legacy compatibility for older framework runtimes [Runtimes/NET/BepInEx.NET.Framework.Launcher/BepInEx.NET.Framework.Launcher.csproj:5]() |
| .NET Framework 4.5.2 | `net452` | Modernized APIs and broader feature support [Runtimes/NET/BepInEx.NET.Framework.Launcher/BepInEx.NET.Framework.Launcher.csproj:5]() |

Additionally, the project is constrained to the `x86` platform target by default (`<PlatformTarget>x86</PlatformTarget>`) [Runtimes/NET/BepInEx.NET.Framework.Launcher/BepInEx.NET.Framework.Launcher.csproj:8]().

Sources: [Runtimes/NET/BepInEx.NET.Framework.Launcher/BepInEx.NET.Framework.Launcher.csproj:1-21]()

## Dependencies and Libraries

The project integrates core BepInEx modules and third-party libraries for patching and reference assembly compilation:

| Dependency | Type | Purpose |
|------------|------|---------|
| `BepInEx.Core` | Project Reference | Core plugin system, chainloader, and configuration infrastructure [Runtimes/NET/BepInEx.NET.Framework.Launcher/BepInEx.NET.Framework.Launcher.csproj:12]() |
| `BepInEx.NET.Common` | Project Reference | Shared .NET runtime utilities and base plugin definitions [Runtimes/NET/BepInEx.NET.Framework.Launcher/BepInEx.NET.Framework.Launcher.csproj:13]() |
| `BepInEx.Preloader.Core` | Project Reference | Early-stage patching and bootstrapper pipeline [Runtimes/NET/BepInEx.NET.Framework.Launcher/BepInEx.NET.Framework.Launcher.csproj:14]() |
| `HarmonyX` (v2.10.2) | Package Reference | Runtime method interception and patching framework [Runtimes/NET/BepInEx.NET.Framework.Launcher/BepInEx.NET.Framework.Launcher.csproj:17]() |
| `Microsoft.NETFramework.ReferenceAssemblies` | Package Reference | Compilation reference assemblies for legacy frameworks [Runtimes/NET/BepInEx.NET.Framework.Launcher/BepInEx.NET.Framework.Launcher.csproj:18]() |

Sources: [Runtimes/NET/BepInEx.NET.Framework.Launcher/BepInEx.NET.Framework.Launcher.csproj:11-21]()

---

# Page: .NET Core

# .NET Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Runtimes/NET/BepInEx.NET.Common/BasePlugin.cs](Runtimes/NET/BepInEx.NET.Common/BasePlugin.cs)
- [Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj](Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj)
- [Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs](Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs)
- [Runtimes/NET/BepInEx.NET.Shared/BepInEx.NET.Shared.shproj](Runtimes/NET/BepInEx.NET.Shared/BepInEx.NET.Shared.shproj)
- [build/DistributionTarget.cs](build/DistributionTarget.cs)

</details>



This page documents BepInEx's .NET Core runtime adaptation system, which enables the framework to function with applications and games built on .NET Core and .NET 5+ platforms. For information about other runtime environments, see [Unity Mono](#4.1), [Unity IL2CPP](#4.2), or [.NET Framework](#4.3).

## Overview

BepInEx's .NET Core support extends the modding framework to applications built on modern .NET platforms (Core, 5+). It implements the necessary adapters and launchers to hook into .NET Core processes, initialize the core framework, and enable plugin loading in these environments.

```mermaid
graph TD
    BepInExCore["BepInEx.Core"] --> PreloaderCore["BepInEx.Preloader.Core"]
    BepInExCore --> PluginSys["Plugin System"]
    
    PreloaderCore --> NetCommon["BepInEx.NET.Common"]
    NetCommon --> CoreCLRProj["BepInEx.NET.CoreCLR"]
    NetCommon --> FrameworkLauncher["BepInEx.NET.Framework.Launcher"]
    
    CoreCLRProj --> NetCoreApps[".NET Core Applications"]
    FrameworkLauncher --> NetFrameworkApps[".NET Framework Applications"]
```
Sources: [Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj:12-13]()

## Architecture

The .NET Core implementation in BepInEx is part of the broader runtime adaptation system, leveraging a shared infrastructure defined in `BepInEx.NET.Shared` and specialized initialization logic in `BepInEx.NET.CoreCLR`.

```mermaid
classDiagram
    class BaseChainloader {
        +Dictionary~string, PluginInfo~ Plugins
        +Initialize()
        +DiscoverPlugins()
        +ModifyLoadOrder()
        +LoadPlugins()
        +Execute()
    }
    
    class StartupHook {
        +List~string~ ResolveDirectories
        +Initialize()
        +TryDetermineAssemblyNameFromDotnet()
        +TryDetermineAssemblyNameFromStubExecutable()
        +TryDetermineAssemblyNameFromCurrentAssembly()
    }
    
    class NetCorePreloaderRunner {
        +PreloaderMain()
        +OuterMain(string filename)
    }
    
    class NetCorePreloader {
        +Start()
    }
    
    StartupHook --> NetCorePreloaderRunner : calls OuterMain()
    NetCorePreloaderRunner --> NetCorePreloader : calls Start()
    NetCorePreloader --> BaseChainloader : uses
```
Sources: [Runtimes/NET/BepInEx.NET.Shared/BepInEx.NET.Shared.shproj:1-16](), [Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs:10-176]()

## Key Components

### BepInEx.NET.CoreCLR Project

The `BepInEx.NET.CoreCLR` project is the primary implementation for .NET Core support, targeting `netcoreapp3.1` and `net6.0` [Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj:5](). It handles:
1. Startup hook initialization via `StartupHook.Initialize()` [Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs:16-86]().
2. Assembly resolution hook binding through `AppDomain.CurrentDomain.AssemblyResolve` [Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs:58]().
3. Preloader orchestration via `NetCorePreloaderRunner.OuterMain()` and `NetCorePreloaderRunner.PreloaderMain()` [Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs:144-175]().

Sources: [Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj:1-17](), [Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs:10-176]()

### BepInEx.NET.Common Project

The `BepInEx.NET.Common` project supplies shared foundational plugin structures such as `BasePlugin`, which initializes Harmony instances, manual log sources, and per-plugin configuration files [Runtimes/NET/BepInEx.NET.Common/BasePlugin.cs:7-29]().

Sources: [Runtimes/NET/BepInEx.NET.Common/BasePlugin.cs:1-30]()

### Shared Implementation

Both .NET Framework and .NET Core runtimes share assembly resolution routines via `BepInEx.NET.Shared`, specifically using `SharedEntrypoint.RemoteResolve()` and `SharedEntrypoint.LocalResolve()` [Runtimes/NET/BepInEx.NET.Shared/SharedEntrypoint.shproj:1-16](), [Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs:58](), [Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs:171]().

Sources: [Runtimes/NET/BepInEx.NET.Shared/BepInEx.NET.Shared.shproj:1-16]()

## Initialization Process

The execution flow during startup of a .NET Core application hooked by BepInEx is orchestrated by `StartupHook` and `NetCorePreloaderRunner`:

```mermaid
sequenceDiagram
    participant App as ".NET Core App"
    participant Hook as "StartupHook"
    participant Shared as "SharedEntrypoint"
    participant Runner as "NetCorePreloaderRunner"
    participant Preloader as "NetCorePreloader"
    
    App->>Hook: Initialize() via .NET Startup Hook
    Hook->>Hook: TryDetermineAssemblyNameFromDotnet() / Stub / Current
    Hook->>Shared: AppDomain.CurrentDomain.AssemblyResolve += RemoteResolve()
    Hook->>Runner: OuterMain(assemblyFilename)
    Runner->>Runner: SetPlatform() & SetExecutablePath()
    Runner->>Shared: AppDomain.CurrentDomain.AssemblyResolve += LocalResolve
    Runner->>Runner: PreloaderMain()
    Runner->>Preloader: Start()
```
Sources: [Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs:10-176]()

## Assembly Resolution and Loading

.NET Core utilizes dynamic assembly resolution mechanisms hooked through `AppDomain.CurrentDomain.AssemblyResolve` [Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs:58](). `StartupHook` registers `SharedEntrypoint.RemoteResolve()` against search directories like `BepInEx/core` [Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs:55-58](), while `NetCorePreloaderRunner` registers `SharedEntrypoint.LocalResolve()` [Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs:171]().

```mermaid
graph TD
    ResolveReq["Assembly Resolution Request"] --> LoadedCheck{"Is assembly already loaded?"}
    LoadedCheck -- Yes --> ReturnLoaded["Return loaded assembly"]
    LoadedCheck -- No --> LocalRes["SharedEntrypoint.LocalResolve()"]
    LocalRes --> LocalFound{"Found in BepInEx directories?"}
    LocalFound -- Yes --> ReturnLoaded
    LocalFound -- No --> RemoteRes["SharedEntrypoint.RemoteResolve()"]
    RemoteRes --> RemoteFound{"Found in ResolveDirectories?"}
    RemoteFound -- Yes --> ReturnLoaded
    RemoteFound -- No --> ReturnNull["Return null"]
```
Sources: [Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs:58](), [Runtimes/NET/BepInEx.NET.CoreCLR/HookEntrypoint.cs:171]()

## Target Compatibility

The project targets modern .NET runtimes as defined in project configurations:
- `.NET Core 3.1` [Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj:5]()
- `.NET 6.0+` [Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj:5]()

Sources: [Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj:1-17]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Preloader.Core/AssemblyBuildInfo.cs](BepInEx.Preloader.Core/AssemblyBuildInfo.cs)
- [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs](BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs)
- [BepInEx.Preloader.Core/PlatformUtils.cs](BepInEx.Preloader.Core/PlatformUtils.cs)

</details>



## Purpose and Scope

This section covers internal implementation details and advanced systems within BepInEx. These topics are intended for framework developers who need to extend BepInEx's core functionality, advanced plugin developers requiring deep integration with internals, and troubleshooters diagnosing complex loading or compatibility issues. 

As a parent page, this document provides a high-level overview of BepInEx's advanced sub-systems. Detailed technical descriptions, architecture breakdowns, and implementation specifics are delegated to the child pages: [Preloader System](#5.1), [IL2CPP Interop](#5.2), [Memory Allocation and Hooking](#5.3), [Console Management](#5.4), and [Utility Systems](#5.5).

---

## System Overview

BepInEx's advanced systems operate across multiple layers of the framework lifecycle, managing platform detection, assembly preprocessing, caching, and runtime integration through specific core classes and modules.

```mermaid
graph TB
    subgraph "Initialization & Platform"
        Preloader["Preloader System<br/>(5.1)"]
        PlatformUtils["PlatformUtils.SetPlatform()<br/>[BepInEx.Preloader.Core/PlatformUtils.cs:40-136]()"]
        ChainloaderLogHelper["ChainloaderLogHelper.PrintLogInfo()<br/>[BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:36-50]()"]
    end
    
    subgraph "Assembly Processing"
        AssemblyPatcher["AssemblyPatcher<br/>[BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs]()"]
        TypeLoader["TypeLoader<br/>[BepInEx.Core/Bootstrap/TypeLoader.cs]()"]
        AssemblyBuildInfo["AssemblyBuildInfo.DetermineInfo()<br/>[BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71-150]()"]
    end
    
    subgraph "Runtime & Low-Level"
        ConsoleManagement["Console Management<br/>(5.4)"]
        UtilitySystems["Utility Systems<br/>(5.5)"]
        MemoryHooking["Memory & Hooking<br/>(5.3)"]
        IL2CPPInterop["IL2CPP Interop<br/>(5.2)"]
    end
    
    Preloader --> PlatformUtils
    PlatformUtils --> ChainloaderLogHelper
    Preloader --> AssemblyPatcher
    
    AssemblyPatcher --> TypeLoader
    TypeLoader --> AssemblyBuildInfo
    
    Preloader --> ConsoleManagement
    AssemblyPatcher --> UtilitySystems
    TypeLoader --> UtilitySystems
    
    Preloader --> IL2CPPInterop
    IL2CPPInterop --> MemoryHooking
```

Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs](), [BepInEx.Core/Bootstrap/TypeLoader.cs](), [BepInEx.Preloader.Core/PlatformUtils.cs:40-136](), [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:36-50]()

---

## Core Advanced Systems

### Platform Detection and Initialization

The preloader performs early platform detection via `PlatformUtils.SetPlatform()` [BepInEx.Preloader.Core/PlatformUtils.cs:40-136]() to configure environment-specific behaviors, bypass OS version restrictions, and detect architecture or virtualization layers like Wine [BepInEx.Preloader.Core/PlatformUtils.cs:79-90](). The results are subsequently formatted and logged by `ChainloaderLogHelper.PrintLogInfo()` [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:36-50](). For detailed initialization flows, see [Preloader System](#5.1).

Sources: [BepInEx.Preloader.Core/PlatformUtils.cs:40-136](), [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:36-50]()

---

### Assembly Metadata Caching and Build Analysis

`TypeLoader` implements a caching system to optimize startup times by persisting discovered assembly metadata using `ICacheable` and `CachedAssembly<T>` [BepInEx.Core/Bootstrap/TypeLoader.cs:17-47](). Concurrently, `AssemblyBuildInfo.DetermineInfo()` analyzes target runtimes, target frameworks via `TargetFrameworkAttribute`, and CPU architecture flags to ensure environment compatibility [BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71-150]().

```mermaid
graph TB
    AssemblyDef["AssemblyDefinition"]
    DetermineInfo["AssemblyBuildInfo.DetermineInfo()<br/>[BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71-150]()"]
    
    CheckRuntime["Check MainModule.Runtime"]
    Net1["Net_1_0 / Net_1_1 / Net_2_0"]
    Net4["Net_4_0+ → TargetFrameworkAttribute"]
    
    ParseAttr["Parse Framework & Version"]
    CheckArch["Check MainModule.Architecture<br/>& ModuleAttributes"]
    
    Result["AssemblyBuildInfo Result"]
    
    AssemblyDef --> DetermineInfo
    DetermineInfo --> CheckRuntime
    
    CheckRuntime --> Net1
    CheckRuntime --> Net4
    Net4 --> ParseAttr
    
    DetermineInfo --> CheckArch
    Net1 --> Result
    ParseAttr --> Result
    CheckArch --> Result
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:17-47](), [BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71-150]()

---

### Assembly Patching Pipeline

The `AssemblyPatcher` manages pre-load assembly modification using `Mono.Cecil`. It discovers patcher plugins implementing `BasePatcher` and executes targeted modifications before assemblies are loaded into memory. For more details on assembly resolution and helper utilities, see [Utility Systems](#5.5).

Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:21-548]()

---

## Subsection Guide

The following child pages provide detailed coverage of specific advanced systems:

- [Preloader System](#5.1) — Details preloader initialization, platform detection, and environment setup.
- [IL2CPP Interop](#5.2) — Covers IL2CPP interop architecture, assembly generation, and managed-native bridging.
- [Memory Allocation and Hooking](#5.3) — Documents native memory allocation, hooking systems, and detour generation.
- [Console Management](#5.4) — Explains platform-specific console drivers, TTY handling, and console output redirection.
- [Utility Systems](#5.5) — Documents shared utilities including assembly resolution, hashing, topological sorting, and Cecil helpers.

---

## When to Use These Systems

- **Framework Extension Developers** must understand preloader hooks, `PlatformUtils` [BepInEx.Preloader.Core/PlatformUtils.cs:40-136](), and `AssemblyPatcher` pipelines to extend core loading mechanics.
- **Advanced Plugin Developers** utilize `TypeLoader` caching structures and utility helpers for complex assembly inspection.
- **Troubleshooters** analyze `AssemblyBuildInfo` [BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71-150]() and log outputs from `ChainloaderLogHelper` [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:36-50]() to resolve architecture mismatches or load-order errors.

Sources: [BepInEx.Preloader.Core/PlatformUtils.cs:40-136](), [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:36-50](), [BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71-150]()

---

# Page: Preloader System

# Preloader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Preloader.Core/AssemblyBuildInfo.cs](BepInEx.Preloader.Core/AssemblyBuildInfo.cs)
- [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs](BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs)
- [BepInEx.Preloader.Core/PlatformUtils.cs](BepInEx.Preloader.Core/PlatformUtils.cs)
- [BepInEx.Preloader.Core/RuntimeFixes/HarmonyBackendFix.cs](BepInEx.Preloader.Core/RuntimeFixes/HarmonyBackendFix.cs)
- [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs](Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs)
- [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs](Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs)
- [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs](Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs)

</details>



The Preloader System is a critical early-stage component of BepInEx that initializes the modding environment before any game code runs. It is responsible for platform detection (`PlatformUtils`), environment setup (`HarmonyBackendFix`), runtime patching, and assembly loading/patching (`AssemblyPatcher`). The Preloader executes before the Chainloader and plugin systems, providing the foundation for BepInEx's modding capabilities across different runtimes.

For information about the Chainloader that loads plugins after preloading, see [Chainloader and Bootstrap](#3.2).

## Overview

The Preloader System acts as the first major component initialized in BepInEx's execution flow. It prepares the environment for mod loading and provides platform-specific initialization before the core framework starts.

Title: Preloader Execution Flow
```mermaid
sequenceDiagram
    participant G as "GameProcess"
    participant D as "Entrypoint/Doorstop"
    participant P as "UnityPreloader.Run()"
    participant AP as "AssemblyPatcher"
    participant C as "BepInEx Core"
    participant CL as "Chainloader"
    
    G->>D: Start game
    D->>P: Initialize preloader
    P->>P: PlatformUtils.SetPlatform()
    P->>P: ChainloaderLogHelper.PrintLogInfo()
    
    alt IL2CPP Runtime
        P->>P: Il2CppInteropManager.Initialize()
    end
    
    P->>AP: new AssemblyPatcher()
    AP->>AP: AddPatchersFromDirectory()
    AP->>AP: LoadAssemblyDirectories()
    AP->>AP: PatchAndLoad()
    P->>C: Initialize BepInEx core
    C->>CL: Initialize Chainloader
    CL->>CL: Continue loading process
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:24-95](), [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:38-95](), [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs:41-157](), [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs:19-75]()

## Preloader Architecture

The Preloader System uses a combination of core components in `BepInEx.Preloader.Core` and platform-specific implementations to adapt to different runtime environments.

Title: Preloader Class Architecture
```mermaid
classDiagram
    class PlatformUtils {
        +bool ProcessIs64Bit
        +Version WindowsVersion
        +string WineVersion
        +void SetPlatform()
    }
    
    class ChainloaderLogHelper {
        +PrintLogInfo(ManualLogSource log)
        +RewritePreloaderLogs()
        +string GetPlatformString()
    }
    
    class AssemblyPatcher {
        +PatcherContext PatcherContext
        +AddPatchersFromDirectory(string path)
        +LoadAssemblyDirectories(string[] dirs)
        +PatchAndLoad()
    }
    
    class UnityPreloader {
        +Run()
        +AllocateConsole()
    }
    
    class IL2CPP_Preloader {
        +Run()
    }
    
    class NetPreloader {
        +Start(string[] args)
    }
    
    class NetCorePreloader {
        +Start()
    }
    
    class Il2CppInteropManager {
        +Initialize()
    }
    
    PlatformUtils <-- UnityPreloader : uses
    ChainloaderLogHelper <-- UnityPreloader : uses
    AssemblyPatcher <-- UnityPreloader : uses
    Il2CppInteropManager <-- IL2CPP_Preloader : uses
```

Sources: [BepInEx.Preloader.Core/PlatformUtils.cs:9-136](), [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:11-159](), [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:20-152](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:15-106]()

## Runtime-Specific Preloaders

BepInEx supports multiple runtime environments through specialized preloader implementations:

| Runtime | Preloader Class | Source File | Primary Responsibilities |
|---------|----------------|-------------|--------------------------|
| Unity Mono | `UnityPreloader` | BepInEx.Unity.Mono.Preloader | Hooks into Unity Mono runtime, handles assembly patching for traditional Unity games |
| Unity IL2CPP | `Preloader` | BepInEx.Unity.IL2CPP | Handles IL2CPP interop generation and enables modding for IL2CPP Unity games |
| .NET Framework | `NetPreloader` | BepInEx.NET.Framework.Launcher | Targets .NET Framework applications, handles assembly patching and loading |
| .NET Core | `NetCorePreloader` | BepInEx.NET.CoreCLR | Supports .NET Core applications |

Sources: [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:20-152](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:15-106](), [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs:21-192](), [Runtimes/NET/BepInEx.NET.CoreCLR/NetCorePreloader.cs:14-77]()

## Initialization Process

When BepInEx starts, the Preloader follows a structured initialization flow across all supported runtimes:

### 1. Console and Logging Setup

The Preloader initializes the logging system early in the boot process to capture information about the environment:

Title: Logging and Console Initialization Flow
```mermaid
flowchart TD
    A["Preloader Start"] --> B["ConsoleManager.Initialize()"]
    B --> C["new PreloaderConsoleListener()"]
    C --> D["Logger.Listeners.Add()"]
    D --> E["ConsoleManager.CreateConsole()"]
    E --> F["Logger.Listeners.Add(new ConsoleLogListener())"]
    F --> G["ChainloaderLogHelper.PrintLogInfo()"]
```

Sources: [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:45-68](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:32-54](), [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:36-53]()

### 2. Platform Detection

The Preloader detects details about the operating system and runtime environment using `PlatformUtils.SetPlatform()` [BepInEx.Preloader.Core/PlatformUtils.cs:40]():

- Operating System (Windows/Linux/macOS) via native `uname` or `RtlGetVersion`
- OS Version and Wine detection (`PlatformUtils.WineVersion`)
- Architecture (x86/x64/ARM) via PE kind and system inspection
- Process bitness (`PlatformUtils.ProcessIs64Bit`)
- CLR and Unity version details

The `ChainloaderLogHelper.GetPlatformString()` method [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:52]() formats this detected information for the log output.

Sources: [BepInEx.Preloader.Core/PlatformUtils.cs:40-136](), [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:55-143]()

### 3. Assembly Patching

One of the most important functions of the Preloader is to discover, load, and patch game assemblies via `AssemblyPatcher`:

Title: Assembly Patcher Pipeline
```mermaid
flowchart TD
    A["new AssemblyPatcher()"] --> B["assemblyPatcher.AddPatchersFromDirectory()"]
    B --> C["assemblyPatcher.LoadAssemblyDirectories()"]
    C --> D["assemblyPatcher.PatchAndLoad()"]
    D --> E["Initialize Chainloader"]
```

The `AssemblyPatcher` discovers patcher plugins (DLLs in the patchers directory), loads available assemblies, and applies patches to them before the game execution continues.

Sources: [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:77-91](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:68-79](), [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs:111-148]()

## IL2CPP Specific Functionality

For Unity games using IL2CPP, the Preloader performs specialized tasks:

- Initializes `Il2CppInteropManager` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:66]()
- Sets up custom DLL import resolvers for `GameAssembly` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:97]()
- Loads generated interop assemblies to allow managed plugins to interact with native IL2CPP classes.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:64-105]()

## Configuration Options

The Preloader System is configured through BepInEx's configuration system (`ConfigFile.CoreConfig`):

| Configuration | Section | Option | Description |
|--------------|---------|--------|-------------|
| Runtime Patches | Preloader | ApplyRuntimePatches | Enables/disables runtime patches (`UnityPreloader`) |
| Entrypoint Assembly | Preloader.Entrypoint | Assembly | The local filename of the .NET executable to target (`NetPreloader`) |
| Harmony Backend | Preloader | HarmonyBackend | Specifies which MonoMod backend to use for Harmony patches (`HarmonyBackendFix`) |

Sources: [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:24-28](), [Runtimes/NET/BepInEx.NET.Framework.Launcher/NetPreloader.cs:27-31](), [BepInEx.Preloader.Core/RuntimeFixes/HarmonyBackendFix.cs:9-14]()

## Differences Between Runtimes

The Preloader's behavior varies across platforms to suit each runtime environment:

### Unity Mono
Focuses on injecting into the Unity engine runtime, applying runtime fixes (`UnityPatches`), initializing `UnityInfo`, and setting up SRE support [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:42-64]().

### Unity IL2CPP
Focuses on setting up `Il2CppInteropManager`, mapping native DLL imports, and bridging native methods to managed code [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:28-105]().

### .NET Framework and .NET Core
Performs bitness and framework compatibility checks using `AssemblyBuildInfo.DetermineInfo()` [BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71]() to ensure the launcher architecture matches the target application binary.

Sources: [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/UnityPreloader.cs:42-64](), [Runtimes/Unity/BepInEx.Unity.IL2CPP/Preloader.cs:28-105](), [BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71-150]()

## Summary

The Preloader System provides early-stage initialization, robust platform detection via `PlatformUtils`, comprehensive logging via `ChainloaderLogHelper`, and modular assembly patching via `AssemblyPatcher`. It ensures that all target environments—whether Unity Mono, IL2CPP, .NET Framework, or .NET Core—are correctly prepared before loading the core framework and plugins.

---

# Page: IL2CPP Interop

# IL2CPP Interop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj](Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs)
- [nuget.config](nuget.config)

</details>



## Purpose and Scope

This document provides a deep dive into BepInEx's IL2CPP interop architecture, covering the internal mechanisms that enable plugin development for Unity IL2CPP games. IL2CPP interop is the most complex component of BepInEx, requiring multi-stage assembly generation and managed-to-native bridging to overcome the fundamental challenge that IL2CPP compiles C# code to native C++.

For general information about using BepInEx with IL2CPP games, see [Unity IL2CPP](#4.2). For details about the generation pipeline from a user perspective, see [IL2CPP Interop Generation](#4.2.1). For runtime behavior and plugin integration, see [IL2CPP Runtime Integration](#4.2.2).

This document focuses on the internal architecture, algorithms, and implementation details relevant to framework developers and advanced users.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:1-53]()

## The IL2CPP Challenge

Unity IL2CPP (Intermediate Language to C++) is an ahead-of-time (AOT) compilation technology that converts .NET IL code to C++ source code, which is then compiled to native machine code. This presents several fundamental challenges for a modding framework:

| Challenge | Impact | BepInEx Solution |
|-----------|--------|------------------|
| **No Managed Reflection** | Game types are native C++ structs, not .NET types | Generate managed wrapper assemblies that mirror game types |
| **No Runtime Assembly Loading** | Cannot use `Assembly.Load` or dynamic code generation | Pre-generate all interop assemblies at game startup |
| **Native Function Pointers** | Game methods are native functions, not managed methods | Use P/Invoke and native hooking (Dobby/Iced) |
| **Metadata Separation** | Type information stored in `global-metadata.dat`, not assemblies | Parse metadata file to reconstruct type definitions |
| **Platform-Specific Code** | Native code differs by CPU architecture | Bundle platform-specific hooking libraries |

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:1-40]()

## Architecture Overview

The IL2CPP interop system consists of three major subsystems that work together to bridge the gap between native IL2CPP code and managed plugin code:

```mermaid
graph TB
    subgraph "IL2CPP Game"
        GameAssembly["GameAssembly.dll/so"]
        GlobalMetadata["global-metadata.dat"]
    end
    
    subgraph "Stage 1: Analysis"
        Cpp2IL["Cpp2IL"]
        LibCpp2IL["LibCpp2IL"]
        DummyAsm["DummyAssemblies"]
    end
    
    subgraph "Stage 2: Generation"
        Il2CppInteropGen["Il2CppInterop.Generator"]
        InteropAsm["InteropAssemblies"]
    end
    
    subgraph "Stage 3: Runtime"
        Il2CppInteropRT["Il2CppInterop.Runtime"]
        NativeDetour["NativeDetours"]
        Plugins["UserPlugins"]
    end
    
    subgraph "Orchestration"
        Il2CppInteropMgr["Il2CppInteropManager"]
        HashCheck["HashCheck"]
        UnityLibs["UnityBaseLibraries"]
    end
    
    GameAssembly --> Cpp2IL
    GlobalMetadata --> Cpp2IL
    Cpp2IL --> LibCpp2IL
    LibCpp2IL --> DummyAsm
    
    DummyAsm --> Il2CppInteropGen
    UnityLibs --> Il2CppInteropGen
    Il2CppInteropGen --> InteropAsm
    
    InteropAsm --> Il2CppInteropRT
    Il2CppInteropRT --> Plugins
    Il2CppInteropRT --> NativeDetour
    NativeDetour -.->|Hook| GameAssembly
    
    Il2CppInteropMgr --> HashCheck
    HashCheck -->|Yes| Cpp2IL
    HashCheck -->|No| InteropAsm
    Il2CppInteropMgr --> UnityLibs
```

**IL2CPP Interop Architecture: Three-Stage Pipeline**

The system operates in three distinct stages:

1. **Analysis Stage (Cpp2IL)**: Analyzes native game binary and metadata to reconstruct type definitions as dummy assemblies
2. **Generation Stage (Il2CppInterop.Generator)**: Creates managed wrapper assemblies with P/Invoke declarations
3. **Runtime Stage (Il2CppInterop.Runtime)**: Provides runtime support for invoking native methods and managing object lifecycles

`Il2CppInteropManager` orchestrates all three stages and implements intelligent caching to avoid regeneration on subsequent launches.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:39-143]()

## Il2CppInteropManager

`Il2CppInteropManager` is the central orchestrator for the entire IL2CPP interop pipeline. It manages initialization, dependency downloading, assembly generation, and caching.

### Key Responsibilities

```mermaid
graph LR
    Init["Il2CppInteropManager"]
    CheckGen["CheckIfGenerationRequired"]
    ComputeHash["ComputeHash"]
    Download["DownloadUnityAssemblies"]
    RunCpp2IL["RunCpp2Il"]
    RunGen["RunIl2CppInteropGenerator"]
    Preload["PreloadInteropAssemblies"]
    
    Init --> CheckGen
    CheckGen --> ComputeHash
    CheckGen -->|Needed| Download
    Download --> RunCpp2IL
    RunCpp2IL --> RunGen
    Init --> Preload
```

**Il2CppInteropManager Initialization Flow**

| Method | Responsibility | Key Logic |
|--------|----------------|-----------|
| `Initialize()` | Entry point, sets up environment | Sets up environment variables, registers assembly resolver, calls generation pipeline |
| `CheckIfGenerationRequired()` | Determines if regeneration is needed | Compares stored hash with computed hash, respects `UpdateInteropAssemblies` config |
| `ComputeHash()` | Creates hash of all input files | Hashes `GameAssembly.dll`, Unity base libraries, rename map, and dependency versions |
| `GenerateInteropAssemblies()` | Orchestrates generation pipeline | Clears old assemblies, downloads Unity libs, runs Cpp2IL, runs generator, saves hash |
| `ResolveInteropAssemblies()` | Assembly resolution handler | Resolves assemblies from `IL2CPPInteropAssemblyPath` directory |
| `PreloadInteropAssemblies()` | Eager loading optimization | Loads all interop assemblies in parallel before plugin loading |

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:39-143]()

### Configuration System

`Il2CppInteropManager` exposes several configuration options that control generation behavior:

| Configuration Entry | Default | Purpose |
|---------------------|---------|---------|
| `UpdateInteropAssemblies` | `true` | Whether to regenerate assemblies when outdated |
| `UnityBaseLibrariesSource` | `https://unity.bepinex.dev/libraries/{VERSION}.zip` | URL template for Unity base libraries |
| `UnhollowerDeobfuscationRegex` | Empty | Regex for deobfuscating type names |
| `ScanMethodRefs` | `Environment.Is64BitProcess` | Whether to scan for method references (xref) |
| `DumpDummyAssemblies` | `false` | Whether to save Cpp2IL output to `BepInEx/dummy` |
| `IL2CPPInteropAssembliesPath` | `{BepInEx}` | Base path for interop assemblies |
| `PreloadIL2CPPInteropAssemblies` | `true` | Whether to preload all assemblies before plugins |
| `GlobalMetadataPath` | `{GameDataPath}/il2cpp_data/Metadata/global-metadata.dat` | Path to metadata file |

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:48-114]()

### Hash-Based Caching

The system uses hashing to determine when regeneration is necessary. The hash includes:

1. **GameAssembly.dll/so**: The native game binary
2. **Unity Base Libraries**: All `.dll` files in `unity-libs` directory
3. **Rename Map**: `DeobfuscationMap.csv.gz` if present
4. **Dependency Versions**: `Il2CppInterop.Generator` and `Cpp2IL` assembly versions

```mermaid
sequenceDiagram
    participant Manager as Il2CppInteropManager
    participant Check as CheckIfGenerationRequired
    participant File as HashPath
    
    Manager->>Check: Start initialization
    Check->>File: Check if interop dir exists
    File-->>Check: Directory exists
    Check->>File: Read hash-assembly.txt
    File-->>Check: Stored hash
    Check->>Manager: Compute current hash
    Manager->>Manager: Hash GameAssembly and Libs
    Manager-->>Check: Current hash
    Check->>Check: Compare hashes
    alt Hashes match
        Check-->>Manager: Skip regeneration
    else Hashes differ
        Check-->>Manager: Trigger regeneration
    end
```

**Hash-Based Regeneration Decision Flow**

The hash is stored in `BepInEx/interop/assembly-hash.txt` after successful generation. On subsequent launches, if the hash matches, regeneration is skipped entirely.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:121-143]()

## Interop Assembly Generation Pipeline

### Stage 1: Cpp2IL Dummy Assembly Generation

Cpp2IL analyzes the native IL2CPP binary to reconstruct the original .NET type structure. It produces dummy assemblies in `AsmResolver.DotNet.AssemblyDefinition` format that describe all types, methods, fields, and properties from the game.

```mermaid
graph TB
    subgraph "Inputs"
        GameBinary["GameAssemblyPath"]
        Metadata["GlobalMetadataPath"]
    end
    
    subgraph "Cpp2IL Processing"
        LibCpp2IL["LibCpp2IlBinaryRegistry"]
        InstructionSet["InstructionSetRegistry"]
    end
    
    subgraph "Output"
        AsmResolverAsm["AsmResolver Assemblies"]
    end
    
    GameBinary --> LibCpp2IL
    Metadata --> LibCpp2IL
    InstructionSet --> LibCpp2IL
    LibCpp2IL --> AsmResolverAsm
```

**Cpp2IL Dummy Assembly Generation Process**

#### Key Steps

1. **Initialization**: Registers instruction sets (`X86InstructionSet`) and built-in binary support (`LibCpp2IlBinaryRegistry`)
2. **Architecture Detection**: Automatically detects instruction set (x86/x86-64) and binary format
3. **Type Reconstruction**: Reconstructs all types with their methods, fields, and properties via Cpp2IL core APIs

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:41-46]()

### Stage 2: Il2CppInterop Wrapper Generation

`Il2CppInterop.Generator` takes the dummy assemblies from Cpp2IL and generates full interop assemblies with P/Invoke declarations and marshalling code. These assemblies allow plugins to interact with game types as if they were regular managed types.

#### Generated Assembly Structure

For each game assembly, Il2CppInterop generates a corresponding interop assembly with:

1. **Type Wrappers**: Classes that wrap IL2CPP native types
2. **P/Invoke Declarations**: `[DllImport("GameAssembly")]` methods for native calls
3. **Pointer Fields**: `IntPtr` fields storing native object pointers
4. **Marshalling Code**: Conversion between managed and native representations

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:18-21]()

## Assembly Format Conversion

Cpp2IL outputs assemblies in `AsmResolver.DotNet.AssemblyDefinition` format, while Il2CppInterop.Generator can work with `AsmResolver` and `Mono.Cecil.AssemblyDefinition` formats. BepInEx includes an internal converter class to bridge between these formats when needed.

### AsmToCecilConverter

This internal class converts `AsmResolver` assemblies to `Mono.Cecil` assemblies on-demand implementing `IAssemblyResolver`:

```mermaid
classDiagram
    class AsmToCecilConverter {
        -Dictionary~string, AsmResolverAssembly~ asmResolverDictionary
        -Dictionary~string, AssemblyDefinition~ cecilDictionary
        -Dictionary~AsmResolverAssembly, AssemblyDefinition~ asmToCecil
        +Resolve(name) AssemblyDefinition
        +Resolve(name, parameters) AssemblyDefinition
        +ConvertAll() List~AssemblyDefinition~
        -Convert(asmResolverAssembly) AssemblyDefinition
    }
    
    class IAssemblyResolver {
        <<interface>>
        +Resolve(name) AssemblyDefinition
        +Dispose()
    }
    
    AsmToCecilConverter ..|> IAssemblyResolver
```

**AsmToCecilConverter Class Diagram**

#### Conversion Process

1. **In-Memory Serialization**: Writes `AsmResolver` assembly to `MemoryStream` using `WriteManifest()`
2. **Cecil Reading**: Reads the stream with `AssemblyDefinition.ReadAssembly()`
3. **Caching**: Stores conversions in dictionaries to avoid redundant conversion
4. **Lazy Conversion**: Only converts assemblies as they're requested

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs:1-63]()

## Dependencies and Integration

The IL2CPP interop system relies on several external packages and integrates with multiple BepInEx subsystems.

### External Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `Il2CppInterop.Generator` | 1.5.3 | Generates interop assemblies from dummy assemblies |
| `Il2CppInterop.Runtime` | 1.5.3 | Runtime support for managed-native bridging |
| `Il2CppInterop.HarmonySupport` | 1.5.3 | Enables HarmonyX patching of IL2CPP methods |
| `Il2CppInterop.ReferenceLibs` | 1.0.0 | Reference assemblies (compile-only) |
| `Samboy063.Cpp2IL.Core` | 2022.1.0-development.1452 | Analyzes IL2CPP binaries to reconstruct types |
| `Iced` | 1.21.0 | x86/x64 disassembly and hooking support |
| `HarmonyX` | 2.10.2 | Patching framework |
| `MonoMod.RuntimeDetour` | 22.7.31.1 | Native hooking infrastructure |

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:16-26]()

### NuGet Feed Configuration

IL2CPP-specific packages are sourced from custom NuGet feeds:

```xml
<add key="BepInEx" value="https://nuget.bepinex.dev/v3/index.json" />
<add key="Samboy" value="https://nuget.samboy.dev/v3/index.json" />
```

Sources: [nuget.config:1-7]()

### Build Output Cleanup

The IL2CPP project includes a post-build target that removes unnecessary system assemblies and dependency json files:

```xml
<Target Name="DeleteSys" AfterTargets="Build">
    <ItemGroup>
        <FilesToDelete Include="$(OutputPath)System.*.dll"/>
        <FilesToDelete Include="$(OutputPath)*.deps.json"/>
    </ItemGroup>
    <Delete Files="@(FilesToDelete)"/>
</Target>
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:45-51]()

## Target Framework and Runtime

The IL2CPP runtime targets .NET 6.0 and allows unsafe blocks:

```xml
<TargetFramework>net6.0</TargetFramework>
<AllowUnsafeBlocks>true</AllowUnsafeBlocks>
```

Unsafe code blocks are enabled for direct memory manipulation and native pointer handling.

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/BepInEx.Unity.IL2CPP.csproj:1-9]()

---

# Page: Memory Allocation and Hooking

# Memory Allocation and Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/BaseNativeDetour.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/BaseNativeDetour.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Dobby/DobbyDetour.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Dobby/DobbyDetour.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Funchook/FunchookDetour.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Funchook/FunchookDetour.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs)

</details>



This document provides a technical overview of memory allocation and hooking mechanisms in BepInEx. It explains how BepInEx manages memory allocation for runtime modifications and implements function hooking across different runtime environments. This is particularly important for understanding how plugins can modify game behavior at runtime, especially in IL2CPP environments where traditional reflection-based approaches are limited.

## Memory Allocation Overview

BepInEx needs to allocate memory for various hooking operations, particularly when intercepting and modifying method calls in the target application. The approach to memory allocation varies significantly depending on the runtime environment (Mono vs. IL2CPP) due to their different memory management models.

```mermaid
graph TD
    subgraph "Memory_Allocation_System"
        direction TB
        A["Memory Allocation Strategy"]
        A --> B["Mono/.NET Runtime"]
        A --> C["IL2CPP Runtime"]
        
        B --> D["Dynamic Method Generation"]
        B --> E["System.Reflection.Emit"]
        
        C --> F["Native Memory Allocation"]
        C --> G["Unmanaged Memory Access"]
        
        H["Utility.CLRSupportsDynamicAssemblies"] --> B
    end
```

Sources: [BepInEx.Core/Utility.cs:24-26]()

### Runtime Environment Detection

BepInEx must determine which runtime environment it's operating in to use the appropriate memory allocation strategy. The `CLRSupportsDynamicAssemblies` property in the `Utility` class serves this purpose by checking if the current environment supports dynamic method generation.

```mermaid
flowchart TD
    A["CheckSRE()"] --> B{"Try Create\nCustomAttributeBuilder"}
    B -->|Success| C["Set sreEnabled = true"]
    B -->|PlatformNotSupportedException| D["Set sreEnabled = false"]
    C --> E["Return true"]
    D --> F["Return false"]
```

Sources: [BepInEx.Core/Utility.cs:32-54]()

The runtime detection is implemented in the `CheckSRE()` method, which attempts to create a `CustomAttributeBuilder` instance. If this operation succeeds, the environment supports reflection emit capabilities. If it throws a `PlatformNotSupportedException`, the environment (likely IL2CPP) does not support dynamic code generation.

## Hooking Mechanisms

Hooking is the process of intercepting function calls to modify their behavior. BepInEx employs different hooking strategies depending on the runtime environment and the specific requirements of the plugin.

```mermaid
graph TD
    subgraph "Hooking_System"
        direction TB
        A["Hooking Mechanisms"]
        A --> B["Method Detours"]
        A --> C["Virtual Method Table Patching"]
        A --> D["IL Code Injection"]
        
        B --> B1["Harmony Patching"]
        
        C --> C1["IL2CPP VTable Manipulation"]
        
        D --> D1["Mono.Cecil"]
        D --> D2["ILRepack"]
    end
```

### Method Detours in Managed Environments

In managed environments (.NET Framework, Mono), BepInEx can utilize reflection and dynamic method generation to create method detours. This approach allows for redirecting calls from the original method to a modified version provided by a plugin.

```mermaid
sequenceDiagram
    participant Game as "Game Method"
    participant Detour as "Detour Trampoline"
    participant Plugin as "Plugin Method"
    participant Original as "Original Method Body"
    
    Game->>Detour: Call original method
    Detour->>Plugin: Redirect to prefix
    Plugin->>Plugin: Execute prefix logic
    alt Skip original method
        Plugin->>Plugin: Execute postfix logic
        Plugin->>Game: Return modified result
    else Execute original method
        Plugin->>Original: Call original implementation
        Original->>Plugin: Return original result
        Plugin->>Plugin: Execute postfix logic
        Plugin->>Game: Return possibly modified result
    end
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs:1-150]()

### IL2CPP Native Hooking

In IL2CPP environments, C# code is compiled to native C++ code, which requires a different approach to hooking. BepInEx needs to allocate unmanaged memory and manipulate memory at the native level.

The `INativeDetour` interface [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs:14-16]() defines the contract for native detours, providing methods to create, apply, undo, and free native hooks. It also handles the generation of trampolines, which are essential for calling the original method from a hooked method.

```mermaid
classDiagram
    direction RL
    class INativeDetour {
        <<interface>>
        +nint OriginalMethodPtr
        +nint DetourMethodPtr
        +nint TrampolinePtr
        +Create(nint original, T target)
        +CreateAndApply(nint from, T to, out T original)
        +Apply()
        +Undo()
        +Free()
        +GenerateTrampoline<T>()
    }

    class BaseNativeDetour~T~ {
        #nint OriginalMethodPtr
        #nint DetourMethodPtr
        #nint TrampolinePtr
        #Delegate DetourMethod
        #bool IsPrepared
        #MethodInfo TrampolineMethod
        +Apply()
        +Undo()
        +Free()
        +GenerateTrampoline(MethodBase signature)
        +GenerateTrampoline<TDelegate>()
        #PrepareImpl()
        #ApplyImpl()
        #UndoImpl()
        #FreeImpl()
    }

    class DobbyDetour {
        +DobbyDetour(nint originalMethodPtr, Delegate detourMethod)
        #ApplyImpl()
        #PrepareImpl()
        #UndoImpl()
        #FreeImpl()
    }

    class FunchookDetour {
        -nint funchookInstance
        +FunchookDetour(nint originalMethodPtr, Delegate detourMethod)
        #ApplyImpl()
        #PrepareImpl()
        #UndoImpl()
        #FreeImpl()
        -EnsureSuccess(FunchookResult result, string methodName)
    }

    class CacheDetourWrapper {
        -INativeDetour _wrapped
        -List~object~ _cache
        +CacheDetourWrapper(INativeDetour wrapped, Delegate target)
        +Dispose()
        +Apply()
        +Undo()
        +Free()
        +GenerateTrampoline(MethodBase signature)
        +GenerateTrampoline<T>()
        +OriginalMethodPtr
        +DetourMethodPtr
        +TrampolinePtr
    }

    INativeDetour <|-- BaseNativeDetour
    INativeDetour <|-- CacheDetourWrapper
    BaseNativeDetour <|-- DobbyDetour
    BaseNativeDetour <|-- FunchookDetour
```
Sources:
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs:14-16]()
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs:28-51]()
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs:89-96]()
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs:100-142]()
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/BaseNativeDetour.cs:9-98]()
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Dobby/DobbyDetour.cs:5-21]()
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Funchook/FunchookDetour.cs:6-38]()

The `INativeDetour.Create` method [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs:32-51]() selects the appropriate native detour provider (Dobby or Funchook) based on the `DetourProviderType` configuration [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs:17-20](). It also includes logic to `FollowExportThunks` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs:58-87]() to resolve PE export stubs to the actual function prologue, which is crucial for some hooking libraries.

The `BaseNativeDetour<T>` class [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/BaseNativeDetour.cs:9-98]() provides a common base for native detour implementations, handling the `IDetour` interface and managing the detour lifecycle (prepare, apply, undo, free).

Two primary native detour providers are implemented:
*   **DobbyDetour**: Utilizes the Dobby hooking library. It prepares the detour by calling `DobbyLib.Prepare` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Dobby/DobbyDetour.cs:13-15]() and applies it with `DobbyLib.Commit` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Dobby/DobbyDetour.cs:9](). Undoing the detour involves `DobbyLib.Destroy` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Dobby/DobbyDetour.cs:18]().
*   **FunchookDetour**: Uses the Funchook library. It creates a `funchookInstance` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Funchook/FunchookDetour.cs:12-13]() and uses `FunchookLib.Prepare` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Funchook/FunchookDetour.cs:18-20]() for preparation, `FunchookLib.Install` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Funchook/FunchookDetour.cs:15]() for application, and `FunchookLib.Uninstall` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Funchook/FunchookDetour.cs:24]() for undoing. Error handling is provided by `EnsureSuccess` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Funchook/FunchookDetour.cs:31-37]().

For CoreCLR environments, `CacheDetourWrapper` [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs:100-142]() is used to prevent delegates from being garbage collected, ensuring the detour remains active.

```mermaid
flowchart TD
    A["Plugin hook request"] --> B{"Environment\nType?"}
    B -->|Mono| C["Use reflection emit"]
    B -->|IL2CPP| D["INativeDetour.Create<T>(original, target)"]
    D --> D1{"DetourProviderType\nConfig?"}
    D1 -->|Dobby| E["DobbyDetour(original, target)"]
    D1 -->|Funchook| F["FunchookDetour(original, target)"]
    D1 -->|Default| G["CreateDefault(original, target)"]
    E --> H["DobbyLib.Prepare(original, detour, &trampoline)"]
    F --> I["FunchookLib.Prepare(instance, &trampoline, detour)"]
    G --> H
    G --> I
    H --> J["TrampolinePtr set"]
    I --> J
    J --> K["INativeDetour.Apply()"]
    K --> L["DobbyLib.Commit(original)"]
    K --> M["FunchookLib.Install(instance, 0)"]
    L --> N["Hook installed"]
    M --> N
    N --> O["INativeDetour.GenerateTrampoline<T>()"]
    O --> P["Marshal.GetDelegateForFunctionPointer<TDelegate>(TrampolinePtr)"]
    P --> Q["Original method callable via trampoline"]
```
Sources:
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs:32-51]()
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs:17-20]()
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Dobby/DobbyDetour.cs:13-15]()
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Dobby/DobbyDetour.cs:9]()
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Funchook/FunchookDetour.cs:18-20]()
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/Funchook/FunchookDetour.cs:15]()
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs:89-96]()
[Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/BaseNativeDetour.cs:72-79]()

## Memory Management Considerations

When dealing with memory allocation, especially in IL2CPP environments, proper memory management is crucial to prevent leaks and ensure stability.

| Environment | Memory Allocation Approach | Memory Management Responsibility |
|-------------|----------------------------|----------------------------------|
| Mono/.NET   | Managed allocations via CLR | Managed by GC                   |
| IL2CPP      | Native memory allocations  | Manual cleanup required          |

### Memory Allocation Safety

BepInEx includes utility methods to help perform operations safely, especially those that could cause memory issues. The `TryDo` method executes an action and captures any exceptions that occur, which is useful when performing memory operations that might fail.

```mermaid
flowchart TD
    A["TryDo(action, out exception)"] --> B{"Execute\naction"}
    B -->|Success| C["Return true"]
    B -->|Exception| D["Set exception\nparameter"]
    D --> E["Return false"]
```

Sources: [BepInEx.Core/Utility.cs:62-75]()

## Performance Implications

Memory allocation and hooking have performance implications that plugin developers should be aware of:

1.  **Startup Performance**: Extensive hooking during startup can increase loading times
2.  **Runtime Performance**: Hooks add overhead to method calls
3.  **Memory Overhead**: Each hook consumes memory resources

```mermaid
graph TD
    subgraph "Performance_Impacts"
        direction TB
        A["Performance Considerations"]
        A --> B["Startup Performance"]
        A --> C["Runtime Performance"]
        A --> D["Memory Footprint"]
        
        B --> B1["Time to install hooks"]
        B --> B2["Time to allocate memory"]
        
        C --> C1["Hook call overhead"]
        C --> C2["Additional instructions"]
        
        D --> D1["Memory for trampolines"]
        D --> D2["Cache effects"]
    end
```

Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Hook/INativeDetour.cs:1-150]()

## Best Practices for Plugin Developers

When utilizing BepInEx's memory allocation and hooking capabilities, plugin developers should follow these best practices:

1.  **Minimize Hook Count**: Only hook methods that need modification
2.  **Handle Errors**: Implement proper error handling for hook installation failures
3.  **Consider Runtime**: Be aware of the different requirements for Mono vs. IL2CPP environments
4.  **Memory Cleanup**: Ensure proper cleanup of native resources in IL2CPP environments by calling `Dispose()` on `INativeDetour` instances.
5.  **Performance Testing**: Test the performance impact of hooks, especially in frequently called methods

## Summary

BepInEx's memory allocation and hooking system provides a powerful mechanism for modifying game behavior at runtime. By detecting the runtime environment and adapting its approach accordingly, BepInEx enables plugins to work across a wide range of games and platforms. The system handles the complexities of memory management and function interception, allowing plugin developers to focus on implementing game modifications.

The memory allocation strategies and hooking mechanisms described in this document form the foundation of BepInEx's ability to support flexible and powerful plugins, particularly in challenging environments like IL2CPP where traditional reflection-based approaches are limited.

---

# Page: Console Management

# Console Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Console/ConsoleManager.cs](BepInEx.Core/Console/ConsoleManager.cs)
- [BepInEx.Core/Console/IConsoleDriver.cs](BepInEx.Core/Console/IConsoleDriver.cs)
- [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs](BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs)
- [BepInEx.Core/Console/Unix/TtyHandler.cs](BepInEx.Core/Console/Unix/TtyHandler.cs)
- [BepInEx.Core/Console/Unix/UnixStream.cs](BepInEx.Core/Console/Unix/UnixStream.cs)
- [BepInEx.Core/Console/Windows/ConsoleEncoding/ConsoleEncoding.PInvoke.cs](BepInEx.Core/Console/Windows/ConsoleEncoding/ConsoleEncoding.PInvoke.cs)
- [BepInEx.Core/Console/Windows/ConsoleEncoding/ConsoleEncoding.cs](BepInEx.Core/Console/Windows/ConsoleEncoding/ConsoleEncoding.cs)
- [BepInEx.Core/Console/Windows/ConsoleWindow.cs](BepInEx.Core/Console/Windows/ConsoleWindow.cs)
- [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs](BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs)

</details>



This document describes BepInEx's cross-platform console management system, which handles creation, configuration, and output redirection for console windows and terminal interfaces. The system abstracts platform-specific console APIs through a driver-based architecture, supporting Windows native consoles, Unix TTY interfaces, and various output redirection strategies.

For information about the logging system that writes to these consoles, see [Logging System](#3.5). For configuration management details, see [Configuration System](#3.4).

## Overview

The console management system provides a unified interface for interacting with platform-specific console and terminal APIs. It handles console creation, stream redirection, encoding configuration, and visual presentation (colors, titles) across Windows and Unix platforms.

**Sources:** [BepInEx.Core/Console/ConsoleManager.cs:1-157](), [BepInEx.Core/Console/IConsoleDriver.cs:1-26]()

### Architecture

Title: Console Architecture and Driver Mapping

```mermaid
graph TB
    subgraph "Public API Layer"
        ConsoleManager["ConsoleManager"]
    end
    
    subgraph "Driver Interface"
        IConsoleDriver["IConsoleDriver"]
    end
    
    subgraph "Platform Drivers"
        WindowsDriver["WindowsConsoleDriver"]
        LinuxDriver["LinuxConsoleDriver"]
    end
    
    subgraph "Platform-Specific Utilities"
        ConsoleWindow["ConsoleWindow"]
        TtyHandler["TtyHandler"]
        UnixStreamHelper["UnixStreamHelper"]
    end
    
    subgraph "External Systems"
        Preloader["Preloader"]
        Logger["Logging System"]
        Config["ConfigFile"]
    end
    
    ConsoleManager --> IConsoleDriver
    IConsoleDriver --> WindowsDriver
    IConsoleDriver --> LinuxDriver
    
    WindowsDriver --> ConsoleWindow
    LinuxDriver --> TtyHandler
    LinuxDriver --> UnixStreamHelper
    
    Preloader --> ConsoleManager
    Logger --> ConsoleManager
    ConsoleManager --> Config
```

**Sources:** [BepInEx.Core/Console/ConsoleManager.cs:79-108](), [BepInEx.Core/Console/IConsoleDriver.cs:6-26]()

## Driver Interface

The `IConsoleDriver` interface defines the contract that all platform-specific console implementations must fulfill. It provides methods for console lifecycle management, output stream access, and visual configuration.

### Interface Definition

| Member | Type | Purpose |
|--------|------|---------|
| `StandardOut` | `TextWriter` | Stream writing to process standard output |
| `ConsoleOut` | `TextWriter` | Stream writing to console window/terminal |
| `ConsoleActive` | `bool` | Indicates if console is currently active |
| `ConsoleIsExternal` | `bool` | Indicates if console is separate window (Windows) or integrated (Unix) |
| `Initialize()` | Method | Configures driver based on environment |
| `CreateConsole()` | Method | Allocates new console window |
| `DetachConsole()` | Method | Closes and releases console |
| `PreventClose()` | Method | Disables console close button/functionality |
| `SetConsoleColor()` | Method | Changes foreground text color |
| `SetConsoleTitle()` | Method | Updates console window title |

**Sources:** [BepInEx.Core/Console/IConsoleDriver.cs:6-26]()

### Driver Initialization Flow

Title: ConsoleDriver Initialization Sequence

```mermaid
sequenceDiagram
    participant Preloader
    participant ConsoleManager
    participant PlatformHelper
    participant Driver as "WindowsConsoleDriver / LinuxConsoleDriver"
    participant Console as "ConsoleWindow"
    
    Preloader->>ConsoleManager: Initialize(alreadyActive, useManagedEncoder)
    ConsoleManager->>PlatformHelper: Detect platform
    
    alt Windows Platform
        ConsoleManager->>Driver: new WindowsConsoleDriver()
    else Unix Platform
        ConsoleManager->>Driver: new LinuxConsoleDriver()
    end
    
    ConsoleManager->>Driver: Initialize(alreadyActive, useManagedEncoder)
    Driver->>Driver: Setup stream handles
    Driver-->>ConsoleManager: Driver ready
    
    opt ConsoleEnabled == true
        ConsoleManager->>Driver: CreateConsole(codepage)
        Driver->>Console: Allocate/attach console
        Driver->>Driver: Configure encoding
        Driver->>Driver: Create output streams
        Console-->>Driver: Console active
    end
    
    opt PreventClose == true
        ConsoleManager->>Driver: PreventClose()
        Driver->>Console: Disable close button
    end
```

**Sources:** [BepInEx.Core/Console/ConsoleManager.cs:97-132]()

## Windows Console Driver

The `WindowsConsoleDriver` manages Windows native console windows through Win32 API calls. It handles console allocation, standard output redirection, and encoding configuration for Windows environments.

**Sources:** [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:13-180]()

### Console Window Management

The Windows driver uses the `ConsoleWindow` class to interact with kernel32.dll and user32.dll APIs:

Title: Windows Console Window Management Flow

```mermaid
graph TD
    subgraph "WindowsConsoleDriver"
        Initialize["Initialize"]
        CreateConsole["CreateConsole"]
        GetOutHandle["GetOutHandle"]
        OpenFileStream["OpenFileStream"]
    end
    
    subgraph "ConsoleWindow"
        Attach["Attach / AllocConsole"]
        GetStdHandle["GetStdHandle"]
        CreateFile["CreateFile CONOUT$"]
        SetStdHandle["SetStdHandle"]
        PreventClose["PreventClose / DeleteMenu"]
        Detach["Detach / FreeConsole"]
    end
    
    subgraph "Handles"
        OriginalStdout["OriginalStdoutHandle"]
        ConsoleOut["ConsoleOutHandle"]
    end
    
    CreateConsole --> Attach
    Attach --> GetStdHandle
    Attach --> CreateFile
    Attach --> SetStdHandle
    
    GetStdHandle --> OriginalStdout
    CreateFile --> ConsoleOut
    
    GetOutHandle --> OriginalStdout
    GetOutHandle --> ConsoleOut
    
    OpenFileStream --> OriginalStdout
    OpenFileStream --> ConsoleOut
    
    CreateConsole --> OpenFileStream
```

**Sources:** [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:88-122](), [BepInEx.Core/Console/Windows/ConsoleWindow.cs:50-87]()

### Output Redirection Strategy

The Windows driver supports three redirection modes configured via `ConsoleOutRedirectType`:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `Auto` | Uses original stdout if available, falls back to console out | Default, works in most scenarios |
| `ConsoleOut` | Redirects to console window, closes original stdout | Unity games with no stdout |
| `StandardOut` | Keeps original stdout, console for visual only | .NET applications with stdout |

The redirection logic is implemented in `GetOutHandle()`:

Title: Output Handle Selection Flow

```mermaid
flowchart TD
    Start["GetOutHandle"] --> CheckConfig{"ConfigConsoleOutRedirectType"}
    
    CheckConfig -->|ConsoleOut| ReturnConsole["Return ConsoleWindow.ConsoleOutHandle"]
    CheckConfig -->|StandardOut| ReturnStdout["Return ConsoleWindow.OriginalStdoutHandle"]
    CheckConfig -->|Auto| CheckStdout{"OriginalStdoutHandle != IntPtr.Zero"}
    
    CheckStdout -->|Yes| ReturnStdout
    CheckStdout -->|No| ReturnConsole
    
    ReturnConsole --> End["Handle returned"]
    ReturnStdout --> End
```

**Sources:** [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:164-179]()

### Stream Creation

The driver creates `FileStream` instances from native handles, with compatibility handling for different Unity/Mono versions:

- **CoreCLR (.NET 6.0+)**: Uses `System.ConsolePal+WindowsConsoleStream` internal type
- **Mono/Unity**: Uses `FileStream` constructor with `SafeFileHandle` or `IntPtr` parameter

This fallback mechanism addresses Unity 2018.4 crashes when using `SafeFileHandle` on older Mono versions.

**Sources:** [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:19-23](), [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:144-162]()

### Console Window Features

#### Foreground Window Restoration

When allocating a new console, the driver preserves the game window focus:

1. Store current foreground window via `GetForegroundWindow()` [BepInEx.Core/Console/Windows/ConsoleWindow.cs:65]()
2. Call `AllocConsole()` (which steals focus) [BepInEx.Core/Console/Windows/ConsoleWindow.cs:67]()
3. Restore original foreground window via `SetForegroundWindow()` [BepInEx.Core/Console/Windows/ConsoleWindow.cs:73]()

**Sources:** [BepInEx.Core/Console/Windows/ConsoleWindow.cs:62-74]()

#### Close Button Removal

The `PreventClose()` method disables the console close button by removing the `SC_CLOSE` menu item from the system menu:

```
GetSystemMenu(hwnd) → DeleteMenu(SC_CLOSE)
```

**Sources:** [BepInEx.Core/Console/Windows/ConsoleWindow.cs:89-99]()

#### Dynamic Library Loading

User32.dll is explicitly loaded from `System32` to prevent DLL hijacking in games that ship modified user32.dll.

**Sources:** [BepInEx.Core/Console/Windows/ConsoleWindow.cs:126-132]()

## Unix Console Driver

The `LinuxConsoleDriver` handles Unix/Linux terminal interfaces, supporting both Mono's built-in TTY driver and a custom BepInEx TTY implementation.

**Sources:** [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:10-113]()

### TTY Driver Selection

Title: LinuxConsoleDriver TTY Selection Logic

```mermaid
flowchart TD
    Start["LinuxConsoleDriver Static Constructor"] --> CheckForce{"ForceBepInExTTYDriver config enabled"}
    
    CheckForce -->|Yes| UseCustom["UseMonoTtyDriver = false"]
    CheckForce -->|No| CheckMono{"System.ConsoleDriver type exists"}
    
    CheckMono -->|No| UseCustom
    CheckMono -->|Yes| CheckParam{"System.ParameterizedStrings type exists"}
    
    CheckParam -->|Yes| UseMono["UseMonoTtyDriver = true"]
    CheckParam -->|No| UseCustom
    
    UseMono --> End["Driver mode set"]
    UseCustom --> End
```

The driver selects between Mono's terminfo driver (when available) or BepInEx's custom ANSI code generator based on runtime capabilities.

**Sources:** [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:19-32]()

### Stream Duplication

Unix systems treat console output as a file descriptor. The driver duplicates stdout (fd 1) to maintain separate streams:

1. Check if stdout is a TTY via `UnixStreamHelper.isatty(1)` [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:54]()
2. Create duplicate stream via `UnixStreamHelper.CreateDuplicateStream(1)` [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:56]()
3. Wrap duplicate in `StreamWriter` for managed access [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:62]()

**Sources:** [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:54-56]()

### Mono TTY Driver Integration

When using Mono's built-in driver, BepInEx creates a custom `ConsoleWriter` and injects it into Mono's internal `TermInfoDriver`:

```
ConsoleWriter.CreateConsoleStreamWriter()
↓
Set as TermInfoDriver.stdout field
```

This allows BepInEx to intercept console writes while letting Mono handle terminfo parsing.

**Sources:** [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:58-68]()

### Terminal Information Parsing

The custom TTY implementation uses `TtyHandler` to parse terminfo database files and extract terminal capabilities.

#### Terminfo Database Search

Title: TtyHandler Database Search Pipeline

```mermaid
graph TD
    Start["TtyHandler.GetTtyInfo"] --> GetEnv["Get TERM environment variable"]
    GetEnv --> SearchLocations["Search known terminfo locations"]
    
    SearchLocations --> Check1{"/usr/share/terminfo exists"}
    Check1 -->|Yes| TryDir1["TtyHandler.TryTermInfoDir"]
    Check1 -->|No| Check2
    
    TryDir1 -->|Found| ParseFile["TtyInfoParser.Parse"]
    TryDir1 -->|Not found| Check2{"/etc/terminfo exists"}
    
    Check2 -->|Yes| TryDir2["TtyHandler.TryTermInfoDir"]
    Check2 -->|No| Check3
    
    TryDir2 -->|Found| ParseFile
    TryDir2 -->|Not found| Check3{"/usr/lib/terminfo exists"}
    
    Check3 -->|Yes| TryDir3["TtyHandler.TryTermInfoDir"]
    Check3 -->|No| Default
    
    TryDir3 -->|Found| ParseFile
    TryDir3 -->|Not found| Default["Return TtyInfo.Default"]
    
    ParseFile --> ExtractColors["Extract MaxColors and ANSI codes"]
    ExtractColors --> End["Return TtyInfo"]
    Default --> End
```

**Sources:** [BepInEx.Core/Console/Unix/TtyHandler.cs:58-96]()

#### Terminfo Binary Format

The `TtyInfoParser` reads compiled terminfo files to extract color capabilities:

| Offset | Size | Content |
|--------|------|---------|
| 0x00 | 2 bytes | Magic number (0x11A or 0x21E) |
| 0x04 | 2 bytes | Boolean field count |
| 0x06 | 2 bytes | Integer field count |
| 0x08 | 2 bytes | String offset count |
| 0x0C | Variable | Terminal name (null-terminated) |
| ... | Variable | Boolean fields |
| ... | Variable | Integer fields (includes MaxColors at offset 13) |
| ... | Variable | String offsets |

**Sources:** [BepInEx.Core/Console/Unix/TtyHandler.cs:106-166]()

### ANSI Color Code Generation

Both TTY implementations generate ANSI escape sequences for color output:

```
Standard colors (0-7):   \u001B[30-37m
Bright colors (8-15):    \u001B[82-97m
```

The ANSI color mapping array translates `ConsoleColor` enum values to terminal color codes.

**Sources:** [BepInEx.Core/Console/Unix/TtyHandler.cs:101-104](), [BepInEx.Core/Console/Unix/TtyHandler.cs:163-165]()

## Configuration Options

The console system exposes several configuration entries in the `[Logging.Console]` section:

### Configuration Table

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `Enabled` | `bool` | `true` | Master switch for console creation |
| `PreventClose` | `bool` | `false` | Disable console close button (Windows only) |
| `ShiftJisEncoding` | `bool` | `false` | Use Shift-JIS (CP932) instead of UTF-8 encoding |
| `StandardOutType` | `ConsoleOutRedirectType` | `Auto` | Output redirection strategy (Windows only) |
| `ForceBepInExTTYDriver` | `bool` | `false` | Force custom TTY driver instead of Mono's (Unix only) |

**Sources:** [BepInEx.Core/Console/ConsoleManager.cs:29-54](), [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:12-18]()

### Command-Line Override

The `--enable-console` command-line argument overrides the `Enabled` configuration:

```
game.exe --enable-console true
```

This allows runtime control without modifying configuration files.

**Sources:** [BepInEx.Core/Console/ConsoleManager.cs:58-77]()

## Public API Surface

The `ConsoleManager` static class provides the primary interface for console interaction:

### Initialization Methods

```csharp
// Called by preloader during bootstrap
ConsoleManager.Initialize(bool alreadyActive, bool useManagedEncoder)
```

**Sources:** [BepInEx.Core/Console/ConsoleManager.cs:97-108]()

### Lifecycle Methods

```csharp
// Create console window (Windows) or configure TTY (Unix)
ConsoleManager.CreateConsole();

// Close console window and restore original state
ConsoleManager.DetachConsole();
```

**Sources:** [BepInEx.Core/Console/ConsoleManager.cs:116-142]()

### Visual Configuration Methods

```csharp
// Set console title bar text or terminal title
ConsoleManager.SetConsoleTitle(string title);

// Change foreground text color
ConsoleManager.SetConsoleColor(ConsoleColor color);
```

**Sources:** [BepInEx.Core/Console/ConsoleManager.cs:144-156]()

### Stream Access Properties

```csharp
// Original process stdout (never null)
TextWriter standardOut = ConsoleManager.StandardOutStream;

// Console window/terminal output (null if console inactive)
TextWriter consoleOut = ConsoleManager.ConsoleStream;

// Check if console is currently active
bool active = ConsoleManager.ConsoleActive;
```

**Sources:** [BepInEx.Core/Console/ConsoleManager.cs:84-94]()

## Platform-Specific Behavior

### Windows

- **Console Type**: External native console window (separate process)
- **Creation**: Via `AllocConsole()` Win32 API [BepInEx.Core/Console/Windows/ConsoleWindow.cs:67]()
- **Encoding**: Configurable CP932 (Shift-JIS) or UTF-8 with optional managed encoder [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:95-120]()
- **Stream Handling**: Separate handles for original stdout and console output [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:109-120]()
- **Close Prevention**: Removes system menu close button [BepInEx.Core/Console/Windows/ConsoleWindow.cs:97-98]()
- **Colors**: Native Win32 console colors via `Kon` library [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:139-140]()

**Sources:** [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:13-179]()

### Unix/Linux

- **Console Type**: Integrated terminal (same process as game)
- **Creation**: Not applicable (terminal already exists) [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:86]()
- **Encoding**: UTF-8 (standard Unix behavior) [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:73]()
- **Stream Handling**: Duplicated stdout file descriptor [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:56]()
- **Close Prevention**: Not supported (terminal controlled by parent process) [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:45-48]()
- **Colors**: ANSI escape sequences via terminfo database or hardcoded codes [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:99-100]()
- **Title**: ANSI escape sequence `\u001B]2;{title}\u0007` [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:111]()

**Sources:** [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:10-113]()

## Encoding Handling

### Windows Encoding

The Windows driver supports two encoding modes:

1. **Native Encoding** (default): Uses `ConsoleEncoding.ConsoleCodePage` to set kernel32 console code page without resetting `Console.Out` [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:95-97]()
2. **Managed Encoding**: Uses UTF-8 `StreamWriter` with BOM-less encoding (`Utility.UTF8NoBom`) [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:117-118]()

**Sources:** [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:95-120]()

### Unix Encoding

Unix systems consistently use UTF-8 encoding, respecting the terminal's locale settings. No special encoding configuration is required.

**Sources:** [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:73-75]()

## Integration with Logging System

The console management system provides output streams that the logging system writes to. The typical flow is:

Title: Logging and Console Integration Data Flow

```mermaid
sequenceDiagram
    participant Plugin
    participant Logger
    participant ConsoleListener
    participant ConsoleManager
    participant Driver as "WindowsConsoleDriver / LinuxConsoleDriver"
    participant Console as "Console Output / TTY"
    
    Plugin->>Logger: Log message
    Logger->>ConsoleListener: Distribute log event
    ConsoleListener->>ConsoleManager: Get ConsoleStream
    ConsoleManager->>Driver: Access ConsoleOut property
    Driver-->>ConsoleListener: Return TextWriter
    ConsoleListener->>Console: Write formatted message
```

The separation of concerns allows console management to focus on platform abstraction while logging handles message formatting and routing.

**Sources:** [BepInEx.Core/Console/ConsoleManager.cs:79-94]()

## Error Handling

### Windows

- **AllocConsole() Failures**: Ignores error code 5 (console already allocated), throws `Win32Exception` for other errors [BepInEx.Core/Console/Windows/ConsoleWindow.cs:68-70]()
- **Handle Allocation**: Returns `TextWriter.Null` if stdout handle is `IntPtr.Zero` [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:105-106]()
- **FileStream Construction**: Falls back between `SafeFileHandle` and `IntPtr` constructors for Unity compatibility [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:155-162]()

**Sources:** [BepInEx.Core/Console/Windows/ConsoleWindow.cs:66-70](), [BepInEx.Core/Console/Windows/WindowsConsoleDriver.cs:100-112]()

### Unix

- **isatty() Check**: Detects if stdout is redirected to file/pipe, disabling color output [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:93-94]()
- **Terminfo Lookup**: Gracefully falls back to `TtyInfo.Default` if terminal database not found [BepInEx.Core/Console/Unix/TtyHandler.cs:88]()
- **External Console Request**: Logs warning that Unix cannot spawn external console [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:86]()

**Sources:** [BepInEx.Core/Console/Unix/LinuxConsoleDriver.cs:54-86]()

---

# Page: Utility Systems

# Utility Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/Bootstrap/TypeLoader.cs](BepInEx.Core/Bootstrap/TypeLoader.cs)
- [BepInEx.Core/Paths.cs](BepInEx.Core/Paths.cs)
- [BepInEx.Core/Utility.cs](BepInEx.Core/Utility.cs)
- [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs](BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs)

</details>



This document covers the shared utility systems and helper functions used throughout BepInEx. These utilities provide essential functionality for assembly resolution, dependency sorting, type inspection, hashing, file operations, and caching. They form the foundation that supports plugin loading, assembly patching, and other core framework operations.

For information about how these utilities are used in plugin loading, see [Plugin Discovery and Caching](#3.2.1) and [Dependency Resolution](#3.2.2). For assembly patching utilities, see [Assembly Patching](#3.3).

## Overview

The utility systems in BepInEx are primarily implemented in two locations:

- **`BepInEx.Core/Utility.cs`** - General-purpose utility functions for assembly resolution, sorting, hashing, and Cecil operations [BepInEx.Core/Utility.cs:1-179]()
- **`BepInEx.Core/Bootstrap/TypeLoader.cs`** - Specialized utilities for assembly scanning, type discovery, and metadata caching [BepInEx.Core/Bootstrap/TypeLoader.cs:1-184]()

These utilities are designed to be stateless and reusable across different components of the framework. They handle common tasks that would otherwise be duplicated across the chainloader, assembly patcher, and preloader systems.

Sources: [BepInEx.Core/Utility.cs:1-179](), [BepInEx.Core/Bootstrap/TypeLoader.cs:1-184]()

## Utility System Architecture

The following diagram shows how the utility systems are integrated into BepInEx's core components:

### Diagram: Utility System Integration
```mermaid
graph TB
    subgraph "Core Components"
        Chainloader["BaseChainloader"]
        AssemblyPatcher["AssemblyPatcher"]
        Preloader["Preloader"]
    end
    
    subgraph "BepInEx.Core/Utility.cs"
        TopologicalSort["TopologicalSort"]
        TryResolveDllAssembly["TryResolveDllAssembly"]
        IsSubtypeOf["IsSubtypeOf"]
        HashStream["HashStream"]
        CombinePaths["CombinePaths"]
        TryParseAssemblyName["TryParseAssemblyName"]
    end
    
    subgraph "BepInEx.Core/Bootstrap/TypeLoader.cs"
        FindPluginTypes["FindPluginTypes"]
        LoadAssemblyCache["LoadAssemblyCache"]
        SaveAssemblyCache["SaveAssemblyCache"]
        CecilResolveOnFailure["CecilResolveOnFailure"]
    end
    
    Chainloader --> TopologicalSort
    Chainloader --> FindPluginTypes
    Chainloader --> LoadAssemblyCache
    Chainloader --> SaveAssemblyCache
    Chainloader --> TryResolveDllAssembly
    
    AssemblyPatcher --> FindPluginTypes
    AssemblyPatcher --> TryParseAssemblyName
    
    Preloader --> CombinePaths
    
    FindPluginTypes --> HashStream
    FindPluginTypes --> CecilResolveOnFailure
    
    CecilResolveOnFailure --> TryResolveDllAssembly
    CecilResolveOnFailure --> TryParseAssemblyName
```

Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:1-181](), [BepInEx.Core/Utility.cs:1-179](), [BepInEx.Core/Bootstrap/TypeLoader.cs:1-184]()

## Assembly Resolution System

The assembly resolution system provides mechanisms for locating and loading assemblies from various directories. This is critical for supporting plugin dependencies and resolving Cecil assembly references during patching.

### TryResolveDllAssembly

The `TryResolveDllAssembly` method searches for an assembly in a directory tree and loads it using a provided loader function. It supports both runtime assembly loading (`Assembly.LoadFrom`) and Cecil assembly loading (`AssemblyDefinition.ReadAssembly`).

**Key Features:**
- Searches directory and all subdirectories recursively [BepInEx.Core/Utility.cs:1-179]()
- Generic loader function allows flexibility in how assemblies are loaded [BepInEx.Core/Utility.cs:1-179]()
- Returns `false` if assembly cannot be found or loaded [BepInEx.Core/Utility.cs:1-179]()

### Diagram: TryResolveDllAssembly Flow
```mermaid
flowchart TD
    Start["TryResolveDllAssembly"]
    CheckDir{"DirectoryExists"}
    GetSubdirs["GetSubdirectories"]
    IterateDirs["IterateDirectories"]
    TryDll["TryDllExtension"]
    TryExe["TryExeExtension"]
    FileExists{"FileExists"}
    CallLoader["CallLoaderFunction"]
    LoadSuccess{"LoadSuccessful"}
    ReturnTrue["ReturnTrue"]
    ReturnFalse["ReturnFalse"]
    
    Start --> CheckDir
    CheckDir -->|No| ReturnFalse
    CheckDir -->|Yes| GetSubdirs
    GetSubdirs --> IterateDirs
    IterateDirs --> TryDll
    TryDll --> FileExists
    FileExists -->|No| TryExe
    FileExists -->|Yes| CallLoader
    TryExe --> FileExists
    CallLoader --> LoadSuccess
    LoadSuccess -->|Yes| ReturnTrue
    LoadSuccess -->|No| IterateDirs
    IterateDirs -->|Done| ReturnFalse
```

Sources: [BepInEx.Core/Utility.cs:1-179]()

### Cecil Assembly Resolution

`TypeLoader` maintains a `DefaultAssemblyResolver` that handles assembly resolution for Mono.Cecil operations [BepInEx.Core/Bootstrap/TypeLoader.cs:75-81](). When Cecil fails to resolve an assembly reference, the `CecilResolveOnFailure` handler searches multiple standard directories [BepInEx.Core/Bootstrap/TypeLoader.cs:83-109]().

**Search Order:**
1. `Paths.BepInExAssemblyDirectory` - BepInEx's own assemblies [BepInEx.Core/Paths.cs:39-41]()
2. `Paths.PluginPath` - User plugins [BepInEx.Core/Paths.cs:90-90]()
3. `Paths.PatcherPluginPath` - Patcher plugins [BepInEx.Core/Paths.cs:82-84]()
4. `Paths.ManagedPath` - Game's managed assemblies [BepInEx.Core/Paths.cs:30-32]()
5. Additional directories in `TypeLoader.SearchDirectories` [BepInEx.Core/Bootstrap/TypeLoader.cs:64-64]()

### Diagram: CecilResolveOnFailure Sequence
```mermaid
sequenceDiagram
    participant Cecil as "AssemblyDefinition"
    participant Resolver as "CecilResolveOnFailure"
    participant Parser as "TryParseAssemblyName"
    participant TryResolve as "TryResolveDllAssembly"
    
    Cecil->>Resolver: AssemblyNameReference
    Resolver->>Parser: Parse full name
    Parser-->>Resolver: AssemblyName
    
    loop For each directory
        Resolver->>TryResolve: Search for assembly
        TryResolve-->>Resolver: AssemblyDefinition or null
        
        alt Found
            Resolver-->>Cecil: AssemblyDefinition
        end
    end
    
    alt Not found in standard dirs
        Resolver->>Resolver: Fire AssemblyResolve event
        Resolver-->>Cecil: User-provided result or null
    end
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:83-109](), [BepInEx.Core/Bootstrap/TypeLoader.cs:75-81](), [BepInEx.Core/Paths.cs:30-41](), [BepInEx.Core/Paths.cs:82-90]()

## Topological Sorting

The `TopologicalSort` method implements a depth-first search algorithm to order nodes by their dependencies. This is essential for loading plugins in the correct order [BepInEx.Core/Utility.cs:130-171]().

### Algorithm Details

**Input:**
- `nodes` - Collection of items to sort [BepInEx.Core/Utility.cs:130-131]()
- `dependencySelector` - Function that returns dependencies for each node [BepInEx.Core/Utility.cs:131-131]()

**Output:**
- Collection sorted from least dependencies to most [BepInEx.Core/Utility.cs:128-128]()
- Throws exception on cyclic dependency detection [BepInEx.Core/Utility.cs:129-129]()

### Diagram: TopologicalSort Flow
```mermaid
flowchart TD
    Start["TopologicalSort"]
    Init["InitializeCollections"]
    ForEachNode["ForEachNode"]
    CreateStack["CreateStack"]
    Visit["VisitNode"]
    VisitSuccess{"VisitSuccess"}
    BuildCycleError["BuildCycleError"]
    ThrowException["ThrowException"]
    Continue["Continue"]
    ReturnSorted["ReturnSortedList"]
    
    Start --> Init
    Init --> ForEachNode
    ForEachNode --> CreateStack
    CreateStack --> Visit
    Visit --> VisitSuccess
    VisitSuccess -->|No| BuildCycleError
    BuildCycleError --> ThrowException
    VisitSuccess -->|Yes| Continue
    Continue --> ForEachNode
    ForEachNode -->|Done| ReturnSorted
```

Sources: [BepInEx.Core/Utility.cs:130-171]()

## Hashing and Verification

BepInEx uses MD5 hashing for cache validation and assembly verification.

### Hash Functions

- `HashStream` - Reads stream and computes MD5 hash [BepInEx.Core/Utility.cs:146-146]()
- Used by `TypeLoader.FindPluginTypes` to hash assembly files [BepInEx.Core/Bootstrap/TypeLoader.cs:146-146]()

### Diagram: Cache Validation Flow
```mermaid
sequenceDiagram
    participant FindPluginTypes
    participant LoadCache as "LoadAssemblyCache"
    participant Hash as "HashStream"
    participant SaveCache as "SaveAssemblyCache"
    
    FindPluginTypes->>LoadCache: Load cache
    LoadCache-->>FindPluginTypes: Cached data
    
    loop For each DLL
        FindPluginTypes->>Hash: Calculate hash
        Hash-->>FindPluginTypes: Hash string
        
        alt Cache hit with matching hash
            FindPluginTypes->>FindPluginTypes: Use cached metadata
        else Cache miss or hash mismatch
            FindPluginTypes->>FindPluginTypes: Scan assembly with Cecil
        end
    end
    
    FindPluginTypes->>SaveCache: Save updated cache
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:142-181]()

## Cecil Type Utilities

BepInEx provides utilities for working with Mono.Cecil type definitions during assembly scanning and patching.

### IsSubtypeOf and Integration Pattern

Checks if a Cecil `TypeDefinition` is a subtype of a runtime `Type` [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:73-74]().

### Diagram: Cecil Integration
```mermaid
classDiagram
    class TypeLoader {
        +DefaultAssemblyResolver CecilResolver
        +ReaderParameters ReaderParameters
        +AssemblyDefinition CecilResolveOnFailure()
    }
    
    class Utility {
        +bool IsSubtypeOf(TypeDefinition, Type)
        +bool TryResolveDllAssembly(AssemblyName, string, ReaderParameters, out AssemblyDefinition)
    }
    
    class AssemblyPatcher {
        +PatcherPluginMetadata ToPatcherPlugin(TypeDefinition, string)
    }
    
    TypeLoader --> Utility : uses
    AssemblyPatcher --> TypeLoader : uses FindPluginTypes
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:52-82](), [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:66-114]()

## File System Utilities

### Path Manipulation

- **`CombinePaths`** - Combines multiple path segments [BepInEx.Core/Utility.cs:83-83]()
- **`ParentDirectory`** - Traverses up the directory tree [BepInEx.Core/Utility.cs:91-97]()

Sources: [BepInEx.Core/Utility.cs:83-97]()

## Assembly Caching System

The `TypeLoader` implements a caching system to avoid repeatedly scanning assembly files for plugin metadata [BepInEx.Core/Bootstrap/TypeLoader.cs:52-184]().

### Diagram: Cache Architecture
```mermaid
graph TB
    subgraph "Cache File Structure"
        CacheFile["CacheFileDat"]
        Header["EntryCount"]
        
        subgraph "Assembly Entry"
            EntryId["AssemblyPath"]
            Hash["MD5Hash"]
            ItemCount["ItemCount"]
            ItemData["ICacheableSave"]
        end
    end
    
    subgraph "ICacheable Interface"
        PluginInfo["PluginInfo"]
        SaveMethod["Save"]
        LoadMethod["Load"]
    end
    
    CacheFile --> Header
    Header --> EntryId
    EntryId --> Hash
    Hash --> ItemCount
    ItemCount --> ItemData
    
    PluginInfo -.implements.- SaveMethod
    PluginInfo -.implements.- LoadMethod
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:17-47]()

### ICacheable Interface

```csharp
public interface ICacheable
{
    void Save(BinaryWriter bw);
    void Load(BinaryReader br);
}
```
Implemented by `PluginInfo`, `BepInDependency`, and `BepInIncompatibility` [BepInEx.Core/Bootstrap/TypeLoader.cs:17-30]().

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:17-30]()

## Other Utilities

### CLR Capability Detection

- **`CLRSupportsDynamicAssemblies`** - Detects if the current runtime supports `System.Reflection.Emit` [BepInEx.Core/Utility.cs:26-26]().

### TryDo Pattern

- **`TryDo`** - Wraps an action with exception handling [BepInEx.Core/Utility.cs:63-76]().

Sources: [BepInEx.Core/Utility.cs:26-76]()

## Summary

The utility systems provide essential infrastructure for BepInEx's operation across assembly resolution, dependency sorting, caching, hashing, and Cecil integration [BepInEx.Core/Utility.cs:1-179](), [BepInEx.Core/Bootstrap/TypeLoader.cs:1-184]().

Sources: [BepInEx.Core/Utility.cs:1-179](), [BepInEx.Core/Bootstrap/TypeLoader.cs:1-184]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/ISSUE_TEMPLATE/bug_report_new.yaml](.github/ISSUE_TEMPLATE/bug_report_new.yaml)
- [docs/BUILDING.md](docs/BUILDING.md)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)

</details>



This page guides contributors through the development workflow, build system, and CI/CD pipeline for the BepInEx project. It outlines how to set up a development environment, build the project, understand automated processes, and contribute effectively.

As a parent page, this section provides high-level architectural summaries and workflow overviews. For detailed instructions, refer to the child pages:
- [Building BepInEx](#6.1) — Detailed guide on the build system, `build.sh`/`build.ps1` scripts, and Cake Frosting tasks.
- [CI/CD Pipeline](#6.2) — Comprehensive documentation of GitHub Actions workflows, build configurations, and automated releases.
- [Project Structure](#6.3) — In-depth walkthrough of the solution structure, project organization, and shared configuration properties.

Sources: [docs/BUILDING.md:1-48](), [docs/CONTRIBUTING.md:1-129]()

---

## Development Environment Setup

To contribute code or documentation to BepInEx, set up your local workspace with the required dependencies and toolchains.

### Prerequisites

BepInEx uses a Cake-based build system that requires [.NET 6.0 SDK](https://dotnet.microsoft.com/download) or newer [docs/BUILDING.md:9](). Git is required for version control [docs/CONTRIBUTING.md:81-91]().

### Cloning and Branching

Clone the repository and configure your upstream remotes according to the standard contribution guidelines [docs/CONTRIBUTING.md:81-91]():

```bash
git clone https://github.com/BepInEx/BepInEx.git
cd BepInEx
git remote add upstream https://github.com/<upstream-owner>/BepInEx.git
```

Sources: [docs/CONTRIBUTING.md:81-91](), [docs/BUILDING.md:7-9]()

---

## 6.1 Building BepInEx

BepInEx utilizes an automated build project powered by Cake Frosting (`build/Build.csproj`) [docs/BUILDING.md:7](). Developers can trigger compilation and packaging via platform-specific shell scripts [docs/BUILDING.md:11-38]().

For detailed task definitions, script flags, and dependency caching mechanics, see [Building BepInEx](#6.1).

### Build System Architecture

```mermaid
graph TD
    Developer["Developer"] --> ScriptWin["build.cmd / build.ps1"]
    Developer --> ScriptLinux["build.sh"]
    ScriptWin --> BuildProject["build/Build.csproj"]
    ScriptLinux --> BuildProject
    BuildProject --> CakeFrosting["Cake.Frosting Engine"]
    CakeFrosting --> TargetCompile["Compile Target"]
    CakeFrosting --> TargetMakeDist["MakeDist Target"]
    CakeFrosting --> TargetPublish["Publish Target"]
    TargetCompile & TargetMakeDist & TargetPublish --> OutputDir["bin/dist Outputs"]
```
**Figure 6.1.1: Build System Workflow and Cake Frosting Integration**

Sources: [docs/BUILDING.md:6-48]()

---

## 6.2 CI/CD Pipeline

The BepInEx project uses GitHub Actions workflows located in `.github/workflows/` to automate pull request verification, continuous integration builds, and release packaging.

For a complete breakdown of workflow definitions, environment variables, and publishing steps, see [CI/CD Pipeline](#6.2).

### Pipeline Workflows

```mermaid
graph TD
    TriggerPush["Push to master or branch"] --> WorkflowMain["build.yml"]
    TriggerPR["Open/Update Pull Request"] --> WorkflowPR["build_pr.yml"]
    WorkflowPR --> WorkflowComment["comment_pr.yml"]
    WorkflowMain --> Artifacts["GitHub Artifacts & BleedingEdge"]
    WorkflowComment --> PRFeedback["PR Comment with Artifact Links"]
```
**Figure 6.2.1: CI/CD Workflow Execution Pipeline**

Sources: [.github/workflows/build.yml:1-79](), [.github/workflows/build_pr.yml:1-24](), [.github/workflows/comment_pr.yml:1-64]()

---

## 6.3 Project Structure

The BepInEx solution consists of multiple sub-projects organized for modular execution across platforms like Unity Mono, IL2CPP, and standard .NET runtimes. Global build parameters, language version constraints (`LangVersion`), and output directories are standardized via root properties [Directory.Build.props:1-26]().

For a complete breakdown of project directories, shared libraries, and inter-project references, see [Project Structure](#6.3).

Sources: [Directory.Build.props:1-26]()

---

## Contribution Workflow

All contributions are vetted through GitHub pull requests following a structured review lifecycle [docs/CONTRIBUTING.md:64-129](). Contributors must adhere to formatting and style rules defined in `.editorconfig` [.editorconfig:1-118]().

```mermaid
graph TD
    ForkRepo["Fork BepInEx Repository"] --> CloneLocal["Clone Local Repository"]
    CloneLocal --> TopicBranch["Create Topic Branch"]
    TopicBranch --> ModifyCode["Implement Changes"]
    ModifyCode --> CommitChanges["Commit Logical Chunks"]
    CommitChanges --> PushRemote["Push to Origin Fork"]
    PushRemote --> OpenPR["Open Pull Request to master"]
    OpenPR --> ReviewProcess{Code Review}
    ReviewProcess -- "Changes Requested" --> ModifyCode
    ReviewProcess -- "Approved" --> MergeMaster["Merge into master"]
```
**Figure 6.2.2: Standard Contribution and Pull Request Lifecycle**

Sources: [docs/CONTRIBUTING.md:78-129]()

---

# Page: Building BepInEx

# Building BepInEx

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [build.ps1](build.ps1)
- [build.sh](build.sh)
- [build/Build.csproj](build/Build.csproj)
- [build/Program.cs](build/Program.cs)

</details>



## Purpose and Scope

This document provides a high-level overview of the BepInEx build system, including how to invoke build scripts, select build types, and understand the general build pipeline. BepInEx uses a C#-based build automation framework powered by Cake Frosting.

For detailed technical information, refer to the child pages:
- For the Cake Frosting build script structure and task dependencies, see [Build System Architecture](#6.1.1).
- For details on how external dependencies (such as Doorstop, Dobby, and the .NET Runtime) are downloaded and cached, see [Dependency Management](#6.1.2).
- For documentation on how distribution packages and archives are created and structured, see [Distribution Packaging](#6.1.3).

Sources: [build.sh:1](), [build.ps1:1](), [build/Build.csproj:1-18]()

## Running a Build

BepInEx provides cross-platform entry scripts that wrap the Cake Frosting build system [build/Program.cs:22-25](). These scripts invoke the C# build project located at `build/Build.csproj` [build/Build.csproj:1-18]().

**Linux/macOS:**
```bash
./build.sh [arguments]
```

**Windows:**
```powershell
.\build.ps1 [arguments]
```

Both scripts execute the underlying command: [build.sh:1](), [build.ps1:1]()
```bash
dotnet run --project ./build/Build.csproj -- [arguments]
```

### Common Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--target` | Target Cake task to run | `Default` |
| `--build-type` | Build type: `Release`, `Development`, or `BleedingEdge` | `Development` |
| `--build-id` | Build ID for BleedingEdge builds | `-1` |
| `--last-build-commit` | Last build commit for changelog generation | `""` |
| `--nuget-api-key` | NuGet API key for package publishing | `""` |
| `--nuget-source` | NuGet source URL | `https://nuget.bepinex.dev/v3/index.json` |

Sources: [build.sh:1](), [build.ps1:1](), [build/Program.cs:72-78]()

## Build System Architecture

The build system is built on **Cake Frosting**, utilizing strongly-typed C# classes to define build contexts and tasks [build/Program.cs:22-129](). The central `BuildContext` class manages global properties, versioning logic, directory paths, and configuration variables [build/Program.cs:27-114](). 

Tasks are executed in a directed acyclic graph based on explicit dependencies like `[IsDependentOn(typeof(CleanTask))]` [build/Program.cs:131-133](). 

For a complete breakdown of task flow, dependency graphs, and execution pipelines, see [Build System Architecture](#6.1.1).

```mermaid
graph TB
    EntryScript["build.sh / build.ps1"] --> DotNetRun["dotnet run --project build/Build.csproj"]
    DotNetRun --> CakeHost["CakeHost (Cake Frosting)"]
    CakeHost --> BuildContext["BuildContext"]
    BuildContext --> CleanTask["CleanTask"]
    BuildContext --> CompileTask["CompileTask"]
    BuildContext --> DownloadTask["DownloadDependenciesTask"]
    BuildContext --> MakeDistTask["MakeDistTask"]
    BuildContext --> PublishTask["PublishTask"]
```

Sources: [build/Program.cs:22-129]()

## Dependency Management

To produce complete distribution environments for various runtimes, BepInEx downloads and bundles specific external native libraries and runtimes. The build system manages these binaries by caching them locally under `bin/.dep_cache/` [build/Program.cs:66]().

Key external dependencies managed by the system include:
- **UnityDoorstop** (`DoorstopVersion = "4.6.0"`) [build/Program.cs:36]()
- **.NET Runtime** (`DotnetRuntimeVersion = "6.0.7"`) [build/Program.cs:37]()
- **Dobby Hooking Library** (`DobbyVersion = "1.0.5"`) [build/Program.cs:38]()

For details on how dependencies are fetched, verified, and cached across builds, see [Dependency Management](#6.1.2).

Sources: [build/Program.cs:36-41](), [build/Program.cs:66]()

## Distribution Packaging

BepInEx targets multiple runtime environments across operating systems and architectures, producing 13 distinct distribution packages (covering Unity Mono, Unity IL2CPP, .NET Framework, and .NET CoreCLR) [build/Program.cs:43-58](). 

The packaging phase gathers compiled binaries, injects platform configuration files (such as `doorstop_config.ini` or launch shell scripts), structures the standard `BepInEx/` folder hierarchy (`core/`, `plugins/`, `patchers/`), and archives them into final `.zip` bundles alongside build metadata (`info.json`).

For full details on target matrices, package structures, and archive generation, see [Distribution Packaging](#6.1.3).

Sources: [build/Program.cs:43-58]()

## Build Types

The build system supports three primary project build types via `ProjectBuildType` [build/Program.cs:29-34](), which govern version strings and output behaviors:

1. **Release**: Generates official stable versions without suffixes (e.g., `5.4.21`) [build/Program.cs:31](), [build/Program.cs:96]().
2. **Development**: Default local build type appending a `dev` suffix and short commit hash (e.g., `5.4.21-dev+abc1234`) [build/Program.cs:32](), [build/Program.cs:97](), [build/Program.cs:106]().
3. **BleedingEdge**: Used for CI pipeline automation, appending build numbers and commit hashes (e.g., `5.4.21-be.123+abc1234`) [build/Program.cs:33](), [build/Program.cs:98](), [build/Program.cs:106]().

Sources: [build/Program.cs:29-34](), [build/Program.cs:94-107]()

---

# Page: Build System Architecture

# Build System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/GitTasks.cs](build/GitTasks.cs)
- [build/Program.cs](build/Program.cs)

</details>



This document details the structure and organization of BepInEx's build system, which uses Cake Frosting (C#-based build automation). The build system orchestrates compilation, dependency downloads, distribution packaging, and publishing across multiple platforms and runtime targets.

For information about how external dependencies are managed, see [Dependency Management](#6.1.2). For details on distribution package creation, see [Distribution Packaging](#6.1.3). For the overall CI/CD workflows, see [CI/CD Pipeline](#6.2).

Sources: [build/Program.cs:23-25](), [build/Program.cs:93-100]()

## Overview

BepInEx uses **Cake Frosting**, a .NET-based build automation system that allows build scripts to be written in C# rather than traditional scripting languages. The build system is contained in a self-executing project and can be invoked through platform-specific wrapper scripts.

The build system supports three build types defined in `BuildContext.ProjectBuildType`:
- **Release**: Stable versioned builds without version suffixes
- **Development**: Local development builds with `-dev` suffix
- **BleedingEdge**: Automated CI builds with `-be.{BuildId}` suffix

Sources: [build/Program.cs:23-34](), [build/Program.cs:93-100]()

## Entry Point Architecture

The build system uses a two-tier entry mechanism: platform-specific shell scripts invoke a .NET Core project that contains the actual Cake build logic (`build/Program.cs`).

```mermaid
flowchart LR
    subgraph "Platform Entry Points"
        BuildSh["build.sh"]
        BuildPs1["build.ps1"]
    end
    
    subgraph "Cake Frosting Project"
        ProgramCs["build/Program.cs"]
    end
    
    subgraph "Cake Framework"
        CakeHost["CakeHost"]
        FrostingContext["FrostingContext"]
    end
    
    BuildSh -->|"dotnet run --project"| ProgramCs
    BuildPs1 -->|"dotnet run --project"| ProgramCs
    ProgramCs -->|"new CakeHost()"| CakeHost
    CakeHost -->|"UseContext<BuildContext>()"| FrostingContext
    CakeHost -->|"Run(args)"| TaskExecution["Task Execution"]
```

Sources: [build/Program.cs:23-25]()

### Shell Scripts

The entry points are minimal wrappers that invoke the build project with `dotnet run`:

- `build.sh`: `dotnet run --project ./build/Build.csproj -- "$@"`
- `build.ps1`: `dotnet run --project build/Build.csproj -- $args`

These scripts forward all command-line arguments to the Cake build system, allowing users to specify tasks and parameters.

Sources: [build/Program.cs:23-25]()

### Cake Host Initialization

The `build/Program.cs` file serves as the entry point for the Cake application [build/Program.cs:23-25](). It creates a `CakeHost` that uses `BuildContext` and runs with the provided arguments:

```csharp
return new CakeHost()
       .UseContext<BuildContext>()
       .Run(args);
```

Sources: [build/Program.cs:23-25]()

## BuildContext Class

The `BuildContext` class extends `FrostingContext` and serves as the central configuration store for the entire build process [BuildContext] [build/Program.cs:27-114](). It contains version information, build configuration, directory paths, and distribution target definitions.

### Key Properties and Fields

| Property/Field | Type | Purpose | Code Reference |
|---|---|---|---|
| `BuildType` | `ProjectBuildType` enum | Controls build variant (Release/Development/BleedingEdge) | [build/Program.cs:73]() |
| `BuildId` | `int` | Numeric identifier for BleedingEdge builds | [build/Program.cs:74]() |
| `LastBuildCommit` | `string` | Previous commit hash for changelog generation | [build/Program.cs:75]() |
| `NugetApiKey` | `string` | Authentication key for NuGet publishing | [build/Program.cs:76]() |
| `NugetSource` | `string` | NuGet feed URL | [build/Program.cs:77]() |
| `RootDirectory` | `DirectoryPath` | Repository root directory | [build/Program.cs:64]() |
| `OutputDirectory` | `DirectoryPath` | Build output directory (`bin`) | [build/Program.cs:65]() |
| `CacheDirectory` | `DirectoryPath` | Dependency cache directory (`bin/.dep_cache`) | [build/Program.cs:66]() |
| `DistributionDirectory` | `DirectoryPath` | Final distributions directory (`bin/dist`) | [build/Program.cs:67]() |
| `VersionPrefix` | `string` | Base version from Directory.Build.props | [build/Program.cs:70]() |
| `CurrentCommit` | `GitCommit` | Current Git commit information | [build/Program.cs:71]() |
| `Distributions` | `DistributionTarget[]` | Array of target platform configurations | [build/Program.cs:43-58]() |

Sources: [build/Program.cs:27-92]()

### Version Suffix Generation

The `VersionSuffix` property generates the appropriate version suffix based on build type [build/Program.cs:94-100]():

```csharp
ProjectBuildType.Release      => ""
ProjectBuildType.Development  => "dev"
ProjectBuildType.BleedingEdge => $"be.{BuildId}"
```

The final `BuildPackageVersion` combines the prefix with the suffix and commit hash for non-release builds [build/Program.cs:102-107]().

Sources: [build/Program.cs:94-107]()

### Distribution Target Definitions

The `Distributions` array defines all distribution configurations covering platform and runtime combinations [build/Program.cs:43-58]():

```csharp
new("Unity.Mono", "win-x86"),
new("Unity.Mono", "win-x64"),
new("Unity.Mono", "linux-x86"),
new("Unity.Mono", "linux-x64"),
new("Unity.Mono", "macos-x64"),
new("Unity.IL2CPP", "win-x86"),
new("Unity.IL2CPP", "win-x64"),
new("Unity.IL2CPP", "linux-x64"),
new("Unity.IL2CPP", "macos-x64"),
new("NET.Framework", "win-x86", "net40"),
new("NET.Framework", "win-x86", "net452"),
new("NET.CoreCLR", "win-x64", "netcoreapp3.1"),
new("NET.CoreCLR", "win-x64", "net6.0")
```

Sources: [build/Program.cs:43-58]()

### External Dependency Versions

The `BuildContext` also defines version constants for external dependencies [build/Program.cs:36-38]():

| Constant | Version | Purpose | Code Reference |
|---|---|---|---|
| `DoorstopVersion` | 4.6.0 | UnityDoorstop native injector | [build/Program.cs:36]() |
| `DotnetRuntimeVersion` | 6.0.7 | .NET CoreCLR runtime for IL2CPP | [build/Program.cs:37]() |
| `DobbyVersion` | 1.0.5 | Native hooking library for IL2CPP | [build/Program.cs:38]() |

Sources: [build/Program.cs:36-38]()

## Task Dependency Graph

The build system is organized as a directed acyclic graph (DAG) of tasks with explicit dependencies declared using the `[IsDependentOn]` attribute (e.g., `CompileTask` depends on `CleanTask`) [build/Program.cs:116-133]().

```mermaid
flowchart TD
    CleanTask["CleanTask"]
    CompileTask["CompileTask"]
    DownloadDependenciesTask["DownloadDependenciesTask"]
    
    CompileTask -->|"IsDependentOn"| CleanTask
```

Sources: [build/Program.cs:116-156]()

### Task Execution Order

When a task is invoked, Cake automatically resolves and executes its dependencies in topological order. For example, running `Compile` executes `Clean` first [build/Program.cs:131-133]().

Sources: [build/Program.cs:116-156]()

## Build Tasks

### CleanTask

**Class**: `CleanTask` [build/Program.cs:117]()  
**Task Name**: `Clean` [build/Program.cs:116]()  
**Dependencies**: None [build/Program.cs:117]()

Removes previous build artifacts while preserving the dependency cache [build/Program.cs:119-128]():

1. Creates and cleans the output directory (`bin`) [build/Program.cs:121-122]()
2. Excludes `.dep_cache` subdirectory from cleaning [build/Program.cs:123]()
3. Recursively cleans all `bin` and `obj` directories in BepInEx projects [build/Program.cs:126-127]()

```csharp
ctx.CleanDirectory(ctx.OutputDirectory,
                   f => !f.Path.FullPath.Contains(".dep_cache"));
```

Sources: [build/Program.cs:116-129]()

### CompileTask

**Class**: `CompileTask` [build/Program.cs:133]()  
**Task Name**: `Compile` [build/Program.cs:131]()  
**Dependencies**: `CleanTask` [build/Program.cs:132]()

Compiles the entire BepInEx solution using `dotnet build` [build/Program.cs:135-155]():

1. Configures build settings for Release configuration [build/Program.cs:137-140]()
2. For non-Release builds, adds MSBuild properties (`VersionSuffix`, `SourceRevisionId`, `RepositoryBranch`) [build/Program.cs:141-152]()
3. Executes `DotNetBuild` on the root directory [build/Program.cs:154]()

Sources: [build/Program.cs:131-156]()

### DownloadDependenciesTask

**Class**: `DownloadDependenciesTask` [build/Program.cs:159]()  
**Task Name**: `DownloadDependencies` [build/Program.cs:158]()  
**Dependencies**: None [build/Program.cs:159]()

Downloads and caches external dependencies [build/Program.cs:159-182](). This task is independent of compilation and can run in parallel. See [Dependency Management](#6.1.2) for detailed information about the dependency caching mechanism.

Sources: [build/Program.cs:158-182]()

## Build Configuration Parameters

The build system accepts several command-line arguments that modify its behavior [BuildContext] [build/Program.cs:61-78]():

| Argument | Type | Default | Purpose |
|---|---|---|---|
| `--build-type` | `ProjectBuildType` | `Development` | Sets build variant |
| `--build-id` | `int` | `-1` | Build number for BleedingEdge versions |
| `--last-build-commit` | `string` | `""` | Previous commit for changelog generation |
| `--nuget-api-key` | `string` | `""` | API key for NuGet publishing |
| `--nuget-source` | `string` | `https://nuget.bepinex.dev/v3/index.json` | Target NuGet feed |

Sources: [build/Program.cs:61-78]()

## Build System Integration

```mermaid
flowchart TB
    subgraph "Local Development"
        DevCmd["build.sh / build.ps1"]
    end
    
    subgraph "Cake Build System"
        BuildCsproj2["Build.csproj"]
        BuildContext["BuildContext"]
        CleanTask["CleanTask"]
        CompileTask["CompileTask"]
    end
    
    subgraph "Outputs"
        BinDir["bin/"]
    end
    
    DevCmd -->|"dotnet run"| BuildCsproj2
    BuildCsproj2 --> BuildContext
    BuildContext --> CleanTask
    CleanTask --> CompileTask
    CompileTask --> BinDir
```

The build system integrates with both local development workflows and CI/CD automation through shell entry points invoking `Build.csproj` and `BuildContext` [build/Program.cs:23-78]().

Sources: [build/Program.cs:23-78](), [build/GitTasks.cs:4-12]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/DependencyCache.cs](build/DependencyCache.cs)
- [build/DownloadTasks.cs](build/DownloadTasks.cs)
- [build/Program.cs](build/Program.cs)

</details>



## Purpose and Scope

This document explains how the BepInEx build system manages external dependencies that are bundled with BepInEx distributions. These dependencies include native libraries (`UnityDoorstop`, `Dobby`) and the `.NET Runtime` required for IL2CPP support. The dependency management system ensures these external components are downloaded, cached, and included in distribution packages without requiring manual intervention or committing large binary files to the repository.

For information about how runtime dependencies are resolved during plugin loading, see [Dependency Resolution](#3.2.2). For information about how the complete distribution packages are assembled, see [Distribution Packaging](#6.1.3).

Sources: [build/Program.cs:36-114]()

## Overview

The BepInEx build system downloads three categories of external dependencies managed by `BuildContext` and `DownloadDependenciesTask`:

| Dependency | Purpose | Target Platforms | Version Constant |
|------------|---------|------------------|------------------|
| UnityDoorstop | Native code injection for Unity games | Unity Mono, Unity IL2CPP | `BuildContext.DoorstopVersion` |
| Dobby | Native hooking library for ARM/ARM64 | Unity IL2CPP | `BuildContext.DobbyVersion` |
| .NET Runtime (CoreCLR) | Managed runtime for IL2CPP | Unity IL2CPP | `BuildContext.DotnetRuntimeVersion` |

These dependencies are platform-specific, with separate binaries for Windows, Linux, and macOS across different architectures.

Sources: [build/Program.cs:36-58]()

## Dependency Version Management

### Version Constants

All dependency versions are defined as constants in the `BuildContext` class (`build/Program.cs`), ensuring consistency across the build pipeline and enabling easy version updates.

```csharp
public const string DoorstopVersion = "4.6.0";
public const string DotnetRuntimeVersion = "6.0.7";
public const string DobbyVersion = "1.0.5";
```

These constants are used throughout the build system to construct download URLs via `BuildContext.DoorstopZipUrl()` and `BuildContext.DobbyZipUrl()`, and validate cached dependencies via `DependencyCache`.

Sources: [build/Program.cs:36-39](), [build/Program.cs:109-113]()

### Download URL Generation

Each dependency has an associated method or constant in `BuildContext` that generates the appropriate download URL based on the required architecture:

- **Doorstop URLs**: Platform-specific releases from `NeighTools/UnityDoorstop` repository (`BuildContext.DoorstopZipUrl`)
- **Dobby URLs**: Platform-specific releases from `BepInEx/Dobby` fork (`BuildContext.DobbyZipUrl`)
- **.NET Runtime URL**: Single bundled CoreCLR release (`BuildContext.DotnetRuntimeZipUrl`)

Sources: [build/Program.cs:40-42](), [build/Program.cs:109-113]()

## Dependency Download Pipeline

### Cache Directory Structure

The build system uses a dedicated cache directory (`CacheDirectory`, pointing to `bin/.dep_cache/`) managed by `DependencyCache` to store downloaded dependencies and avoid redundant network traffic.

```mermaid
graph TB
    subgraph "Code Entity Space"
        BuildContext["BuildContext<br/>(build/Program.cs)"]
        CacheDirectory["CacheDirectory<br/>(bin/.dep_cache/)"]
        CacheJson["cache.json<br/>(DependencyCache)"]
        DoorstopDir["doorstop/<br/>(UnityDoorstop binaries)"]
        DobbyDir["dobby/<br/>(Dobby binaries)"]
        DotnetDir["dotnet/<br/>(CoreCLR runtime)"]
    end

    BuildContext -->|Defines paths| CacheDirectory
    CacheDirectory --> CacheJson
    CacheDirectory --> DoorstopDir
    CacheDirectory --> DobbyDir
    CacheDirectory --> DotnetDir
    
    DoorstopDir --> WinDoorstop["doorstop_win/"]
    DoorstopDir --> LinuxDoorstop["doorstop_linux/"]
    DoorstopDir --> MacosDoorstop["doorstop_macos/"]
    
    DobbyDir --> WinDobby["dobby_win/"]
    DobbyDir --> LinuxDobby["dobby_linux/"]
    DobbyDir --> MacosDobby["dobby_macos/"]

    subgraph "Natural Language Space"
        OutputDir["Output Directory (bin/)"]
    end

    OutputDir --> CacheDirectory
```
*Figure 1: Code-to-Directory mapping for dependency caching in `BuildContext`.*

Sources: [build/Program.cs:64-67](), [build/Program.cs:164-166]()

### DownloadDependenciesTask and Caching Flow

The `DownloadDependenciesTask` class orchestrates the download and caching of all external dependencies. It interacts closely with `DependencyCache` (`build/DependencyCache.cs`) and `DownloadTasks` (`build/DownloadTasks.cs`).

```mermaid
sequenceDiagram
    participant BuildContext as BuildContext
    participant Task as DownloadDependenciesTask
    participant Cache as DependencyCache
    participant HttpClient as DownloadTasks.DownloadFile
    participant Unzip as DownloadTasks.UnzipFile
    
    BuildContext->>Task: Run(BuildContext ctx)
    Task->>Cache: new DependencyCache(ctx, cacheFile)
    Task->>Cache: Refresh("NeighTools/UnityDoorstop", DoorstopVersion, action)
    Cache->>Cache: TryGetValue(name, out curKey)
    alt Version mismatch or missing
        Cache->>Task: execute Action process()
        Task->>HttpClient: DownloadZipFiles(DoorstopVersion, versions)
        HttpClient-->>Unzip: Stream zip content
        Unzip-->>Task: Extract to doorstopDir
        Cache->>Cache: cache[name] = key
    end
    Task->>Cache: Save()
```
*Figure 2: Sequence of operations in `DownloadDependenciesTask` and `DependencyCache`.*

Sources: [build/Program.cs:158-181](), [build/DependencyCache.cs:7-22](), [build/DownloadTasks.cs:26-40]()

### Download and Extraction Logic

The extraction and network communication are handled as asynchronous tasks inside `DownloadTasks`:
1. `DownloadTasks.DownloadFiles()` and `DownloadTasks.DownloadZipFiles()` invoke `DownloadFile` using `HttpClient` with progress bars provided by `Spectre.Console` [build/DownloadTasks.cs:14-39]().
2. `DownloadTasks.UnzipFile()` opens the archive using `ZipFile.OpenRead` and extracts entries while preserving path structures [build/DownloadTasks.cs:61-88]().
3. `DependencyCache.Refresh()` verifies whether the cached key matches the target version string before triggering downloads [build/DependencyCache.cs:14-19]().

Sources: [build/DependencyCache.cs:7-22](), [build/DownloadTasks.cs:1-89]()

## Dependency Usage in Distributions

### Integration into Build Pipeline

The build system integrates dependencies into final distributions via tasks like `MakeDistTask`, which declares dependencies on `DownloadDependenciesTask` to guarantee that all assets reside in `CacheDirectory` prior to packaging.

```mermaid
graph TD
    subgraph "Classes & Tasks in build/Program.cs"
        CleanTask["CleanTask"]
        CompileTask["CompileTask"]
        DownloadDependenciesTask["DownloadDependenciesTask"]
        MakeDistTask["MakeDistTask"]
    end

    CleanTask --> CompileTask
    CompileTask --> MakeDistTask
    DownloadDependenciesTask -->|Provides binary cache| MakeDistTask
```
*Figure 3: Task dependencies involving `DownloadDependenciesTask`.*

Sources: [build/Program.cs:116-128](), [build/Program.cs:131-156](), [build/Program.cs:158-181]()

## Runtime Configuration

Downloaded binaries are bundled with configuration files specifying entry points, search paths, and coreCLR initialization properties:
- **Mono Configuration**: Configures `target_assembly` to point to `BepInEx\core\BepInEx.Unity.Mono.Preloader.dll` and sets `dll_search_path_override`.
- **IL2CPP Configuration**: Configures `target_assembly` to point to `BepInEx\core\BepInEx.Unity.IL2CPP.dll`, alongside `coreclr_path` and `corlib_dir`.

Sources: [build/Program.cs:167-203]()

## Platform-Specific Considerations

The build system populates distinct assets per platform architecture:
- **Windows**: Downloads x86 and x64 distributions for Unity Mono and .NET Framework; x64 for IL2CPP and CoreCLR.
- **Linux / macOS**: Supports x64/ARM configurations via specific RID mappings defined in `BuildContext.Distributions`.

Sources: [build/Program.cs:43-58]()

---

# Page: Distribution Packaging

# Distribution Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj](Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj)
- [Runtimes/NET/BepInEx.NET.Shared/BepInEx.NET.Shared.shproj](Runtimes/NET/BepInEx.NET.Shared/BepInEx.NET.Shared.shproj)
- [build/DistributionTarget.cs](build/DistributionTarget.cs)
- [build/Program.cs](build/Program.cs)

</details>



## Purpose and Scope

This document explains how the distribution packages are created and structured during the BepInEx build process. It covers the package layout, platform-specific file organization, and the automated packaging system that creates release artifacts. For information about the build system architecture that orchestrates this process, see [Build System Architecture](#6.1.1). For details on how external dependencies are downloaded and cached, see [Dependency Management](#6.1.2).

The distribution packaging system is implemented in the `MakeDistTask` and `PublishTask` classes within the Cake Frosting build script (`build/Program.cs`).

Sources: [build/Program.cs:209-363]()

## Distribution Matrix

BepInEx generates distinct distribution packages to support all combinations of runtime environments, operating systems, architectures, and framework targets. The `BuildContext.Distributions` array defines these targets [build/Program.cs:42-57]().

| Engine | Runtime | OS | Architecture | Framework | Target Name |
|--------|---------|-------|--------------|-----------|-------------|
| Unity | Mono | Windows | x86 | - | Unity.Mono-win-x86 |
| Unity | Mono | Windows | x64 | - | Unity.Mono-win-x64 |
| Unity | Mono | Linux | x86 | - | Unity.Mono-linux-x86 |
| Unity | Mono | Linux | x64 | - | Unity.Mono-linux-x64 |
| Unity | Mono | macOS | x64 | - | Unity.Mono-macos-x64 |
| Unity | IL2CPP | Windows | x86 | - | Unity.IL2CPP-win-x86 |
| Unity | IL2CPP | Windows | x64 | - | Unity.IL2CPP-win-x64 |
| Unity | IL2CPP | Linux | x64 | - | Unity.IL2CPP-linux-x64 |
| Unity | IL2CPP | macOS | x64 | - | Unity.IL2CPP-macos-x64 |
| NET | Framework | Windows | x86 | net40 | NET.Framework-win-x86-net40 |
| NET | Framework | Windows | x86 | net452 | NET.Framework-win-x86-net452 |
| NET | CoreCLR | Windows | x64 | netcoreapp3.1 | NET.CoreCLR-win-x64-netcoreapp3.1 |
| NET | CoreCLR | Windows | x64 | net6.0 | NET.CoreCLR-win-x64-net6.0 |

Sources: [build/Program.cs:42-57]()

### Distribution Target Definition

The `DistributionTarget` struct encapsulates the properties of each distribution initialized within `BuildContext` [build/Program.cs:42-57](), [build/DistributionTarget.cs:3-57]().

```mermaid
graph TB
    BuildContext["BuildContext"] --> Distributions["Distributions<br/>array"]
    Distributions --> DistTarget["DistributionTarget struct<br/>(build/DistributionTarget.cs:3)"]
    DistTarget --> DistributionIdentifier["DistributionIdentifier<br/>e.g., 'Unity.Mono', 'NET.Framework'"]
    DistTarget --> RuntimeIdentifier["RuntimeIdentifier<br/>e.g., 'win-x86', 'linux-x64'"]
    DistTarget --> FrameworkTarget["FrameworkTarget<br/>(optional)<br/>e.g., 'net40', 'net6.0'"]
    
    DistributionIdentifier --> Engine["Engine<br/>'Unity' or 'NET'"]
    DistributionIdentifier --> Runtime["Runtime<br/>'Mono', 'IL2CPP',<br/>'Framework', 'CoreCLR'"]
    RuntimeIdentifier --> Os["Os<br/>'win', 'linux', 'macos'"]
    RuntimeIdentifier --> Arch["Arch<br/>'x86', 'x64'"]
    
    DistTarget --> Computed["Computed Properties"]
    Computed --> DllExtension["DllExtension<br/>ClearOsName / DllExtension"]
    Computed --> DllPrefix["DllPrefix"]
    Computed --> Target["Target<br/>Full package name"]
```

Sources: [build/Program.cs:42-57](), [build/DistributionTarget.cs:3-57]()

## Package Directory Structure

Each distribution package follows a standardized directory structure, with platform-specific variations:

### Base Structure (All Distributions)

```
<Target>/
├── BepInEx/
│   ├── core/           # Core BepInEx assemblies
│   ├── plugins/        # User plugin directory (empty)
│   └── patchers/       # Patcher plugin directory (empty)
└── changelog.txt       # Auto-generated changelog
```

### Unity Mono Distribution Structure

```
Unity.Mono-<os>-<arch>/
├── libdoorstop.so/dylib OR doorstop_*.dll   # Doorstop native library
├── .doorstop_version                        # Doorstop version marker
├── doorstop_config.ini OR run_bepinex.sh    # Platform-specific launcher
├── BepInEx/
│   ├── core/
│   │   ├── BepInEx.Unity.Mono.Preloader.dll
│   │   ├── BepInEx.Core.dll
│   │   ├── BepInEx.Unity.Common.dll
│   │   ├── 0Harmony.dll
│   │   ├── MonoMod.*.dll
│   │   └── [other dependencies]
│   ├── plugins/
│   └── patchers/
└── changelog.txt
```

### Unity IL2CPP Distribution Structure

```
Unity.IL2CPP-<os>-<arch>/
├── libdoorstop.so/dylib OR doorstop_*.dll
├── .doorstop_version
├── doorstop_config.ini OR run_bepinex.sh
├── dotnet/                                   # Bundled .NET 6.0 runtime
│   ├── coreclr.dll/so/dylib
│   ├── System.*.dll
│   └── [CoreCLR libraries]
├── BepInEx/
│   ├── core/
│   │   ├── BepInEx.Unity.IL2CPP.dll
│   │   ├── BepInEx.Core.dll
│   │   ├── BepInEx.Unity.Common.dll
│   │   ├── libdobby.so/dylib OR dobby.dll  # Native hooking library
│   │   ├── Il2CppInterop.*.dll
│   │   ├── Cpp2IL.Core.dll
│   │   └── [other dependencies]
│   ├── plugins/
│   └── patchers/
└── changelog.txt
```

### .NET Framework Distribution Structure

```
NET.Framework-win-x86-<framework>/
├── BepInEx.NET.Framework.Launcher.exe       # Entry point executable
├── BepInEx/
│   ├── core/
│   │   ├── BepInEx.NET.Framework.dll
│   │   ├── BepInEx.Core.dll
│   │   ├── BepInEx.NET.Common.dll
│   │   └── [dependencies]
│   ├── plugins/
│   └── patchers/
└── changelog.txt
```

### .NET CoreCLR Distribution Structure

```
NET.CoreCLR-win-x64-<framework>/
├── BepInEx.NET.CoreCLR.dll                  # Entry point library
├── BepInEx.NET.CoreCLR.runtimeconfig.json
├── BepInEx.NET.CoreCLR.deps.json
├── BepInEx/
│   ├── core/
│   │   ├── BepInEx.Core.dll
│   │   ├── BepInEx.NET.Common.dll
│   │   └── [dependencies]
│   ├── plugins/
│   └── patchers/
└── changelog.txt
```

Sources: [build/Program.cs:238-296]()

## Distribution Creation Pipeline

The distribution packaging process consists of several stages orchestrated by Cake Frosting build tasks:

```mermaid
graph LR
    CompileTask["CompileTask<br/>(build/Program.cs:131)"]
    DownloadDependenciesTask["DownloadDependenciesTask<br/>(build/Program.cs:158)"]
    MakeDistTask["MakeDistTask<br/>(build/Program.cs:209)"]
    PublishTask["PublishTask<br/>(build/Program.cs:319)"]
    
    CompileTask --> MakeDistTask
    DownloadDependenciesTask --> MakeDistTask
    MakeDistTask --> PublishTask
```

Sources: [build/Program.cs:130-363]()

### MakeDistTask Implementation

The `MakeDistTask` orchestrates the creation of all distribution packages [build/Program.cs:209-298](). The task executes the following steps for each distribution:

#### Step 1: Directory Initialization

```mermaid
graph TB
    MakeDistTask["MakeDistTask.Run<br/>(build/Program.cs:209)"] --> CreateDist["Create DistributionDirectory<br/>(ctx.DistributionDirectory)"]
    CreateDist --> CleanDist["Clean existing content<br/>(ctx.CleanDirectory)"]
    CleanDist --> GenChangelog["Generate changelog from Git<br/>(ctx.GitLogTip, ctx.GitLog)"]
    
    GenChangelog --> LoopStart["For each DistributionTarget in ctx.Distributions"]
    LoopStart --> CreateTarget["Create target directory<br/>(ctx.CreateDirectory)"]
    CreateTarget --> CreateBepInEx["Create BepInEx/ structure<br/>(ctx.CreateDirectory)"]
    CreateBepInEx --> CreateCore["Create BepInEx/core/<br/>(ctx.CreateDirectory)"]
    CreateCore --> CreatePlugins["Create BepInEx/plugins/<br/>(ctx.CreateDirectory)"]
    CreatePlugins --> CreatePatchers["Create BepInEx/patchers/<br/>(ctx.CreateDirectory)"]
    CreatePatchers --> WriteChangelog["Write changelog.txt<br/>(ctx.FileWriteText)"]
```

The changelog is generated by querying Git for commits since the last tag:
- Commit count: `git rev-list --count <lastTag>..HEAD`
- Commit log: `git log --no-merges --pretty="format:* (%h) [%an] %s" <lastTag>..HEAD`

Sources: [build/Program.cs:216-243]()

#### Step 2: Core Assembly Copying

```mermaid
graph TB
    FindSource["Locate source directory<br/>(ctx.OutputDirectory.Combine(dist.DistributionIdentifier))"]
    CheckFramework{"Framework<br/>target?<br/>(dist.FrameworkTarget != null)"}
    AppendFramework["Append framework subdirectory<br/>(sourceDir.Combine(dist.FrameworkTarget))"]
    CopyCore["Copy all files to BepInEx/core/<br/>(ctx.CopyFiles)"]
    
    FindSource --> CheckFramework
    CheckFramework -->|Yes| AppendFramework
    CheckFramework -->|No| CopyCore
    AppendFramework --> CopyCore
```

The source directory structure:
- `bin/Unity.Mono/` → Unity Mono assemblies
- `bin/Unity.IL2CPP/` → Unity IL2CPP assemblies
- `bin/NET.Framework/net40/` → .NET Framework 4.0 assemblies
- `bin/NET.Framework/net452/` → .NET Framework 4.5.2 assemblies
- `bin/NET.CoreCLR/netcoreapp3.1/` → .NET Core 3.1 assemblies
- `bin/NET.CoreCLR/net6.0/` → .NET 6.0 assemblies

Sources: [build/Program.cs:247-252]()

#### Step 3: Platform-Specific File Handling

The distribution packaging diverges based on the engine type (Unity vs .NET) and runtime (Mono vs IL2CPP, Framework vs CoreCLR):

```mermaid
graph TB
    CheckEngine{"Engine<br/>type?<br/>(dist.Engine)"}
    
    UnityBlock["Unity Distribution"]
    NETBlock[".NET Distribution"]
    
    CheckEngine -->|Unity| UnityBlock
    CheckEngine -->|.NET| NETBlock
    
    UnityBlock --> CopyDoorstop["Copy Doorstop files<br/>from cache/doorstop/<br/>(ctx.CopyFile, ctx.CopyFiles)"]
    CopyDoorstop --> CopyDoorstopLib["Copy libdoorstop.*<br/>to target root"]
    CopyDoorstopLib --> CopyVersion["Copy .doorstop_version<br/>(ctx.FileWriteText)"]
    CopyVersion --> CheckOS{"OS?<br/>(dist.Os)"}
    
    CheckOS -->|Windows| CopyIni["Copy doorstop_config_*.ini<br/>as doorstop_config.ini<br/>(ctx.CopyFile)"]
    CheckOS -->|Linux/macOS| CopyScript["Copy run_bepinex_*.sh<br/>as run_bepinex.sh<br/>(ctx.CopyFile)"]
    
    CopyIni --> CheckRuntime{"Runtime?<br/>(dist.Runtime)"}
    CopyScript --> CheckRuntime
    
    CheckRuntime -->|IL2CPP| CopyDobby["Copy Dobby<br/>native library<br/>(ctx.CopyFile)"]
    CheckRuntime -->|Mono| Done1["Done"]
    CopyDobby --> CopyDotnet["Copy dotnet runtime<br/>to target/dotnet/<br/>(ctx.CopyDirectory)"]
    CopyDotnet --> Done1
    
    NETBlock --> CheckNETRuntime{"Runtime?<br/>(dist.Runtime)"}
    CheckNETRuntime -->|Framework| DelConfig["Delete Launcher.exe.config<br/>(ctx.DeleteFile)"]
    CheckNETRuntime -->|CoreCLR| MoveCoreFiles["Move CoreCLR files<br/>to target root<br/>(ctx.MoveFile)"]
    DelConfig --> MoveLauncher["Move Launcher.exe<br/>to target root<br/>(ctx.MoveFile)"]
    MoveLauncher --> Done2["Done"]
    MoveCoreFiles --> Done2
```

Sources: [build/Program.cs:254-296]()

##### Unity Platform Handling

For Unity distributions, Doorstop files are copied from the dependency cache:

**Doorstop Library Location:**
- Source: `cache/doorstop/doorstop_<os>/<arch>/libdoorstop.*`
- Destination: `<target>/libdoorstop.so` or `doorstop_<version>.dll`

**Doorstop Configuration:**
- Windows Mono: `Runtimes/Unity/Doorstop/doorstop_config_mono.ini`
- Windows IL2CPP: `Runtimes/Unity/Doorstop/doorstop_config_il2cpp.ini`
- Linux/macOS Mono: `Runtimes/Unity/Doorstop/run_bepinex_mono.sh`
- Linux/macOS IL2CPP: `Runtimes/Unity/Doorstop/run_bepinex_il2cpp.sh`

Key configuration differences:
- **Mono**: `target_assembly = BepInEx\core\BepInEx.Unity.Mono.Preloader.dll`
- **Mono**: `dll_search_path_override = BepInEx\core`
- **IL2CPP**: `target_assembly = BepInEx\core\BepInEx.Unity.IL2CPP.dll`
- **IL2CPP**: `coreclr_path = dotnet\coreclr.dll` (or `dotnet/libcoreclr` on Unix)
- **IL2CPP**: `corlib_dir = dotnet`

Sources: [build/Program.cs:256-280]()

##### Unity IL2CPP Additional Files

IL2CPP distributions require two additional components:

1. **Dobby Native Hooking Library:**
   - Source: `cache/dobby/dobby_<os>/<libdobby_<arch>.*>`
   - Destination: `BepInEx/core/<lib>dobby.<ext>`
   - Provides ARM/ARM64 native function hooking

2. **.NET 6.0 Runtime:**
   - Source: `cache/dotnet/<runtime_identifier>/`
   - Destination: `<target>/dotnet/`
   - Complete CoreCLR runtime

Sources: [build/Program.cs:274-280]()

##### .NET Platform Handling

**.NET Framework distributions** move the launcher executable to the package root and delete the unused config file:
- `BepInEx.NET.Framework.Launcher.exe` → root directory
- Delete `BepInEx.NET.Framework.Launcher.exe.config`

**.NET CoreCLR distributions** move the entry point and runtime configuration files to the root, as defined in projects like `BepInEx.NET.CoreCLR.csproj`:
- `BepInEx.NET.CoreCLR.dll` [Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj:1-17]()
- `BepInEx.NET.CoreCLR.runtimeconfig.json`
- `BepInEx.NET.CoreCLR.deps.json`

Sources: [build/Program.cs:282-295](), [Runtimes/NET/BepInEx.NET.CoreCLR/BepInEx.NET.CoreCLR.csproj:1-17]()

## Package Finalization

### PublishTask Implementation

The `PublishTask` performs final packaging and metadata generation [build/Program.cs:319-363]().

#### Zip Archive Creation

Each distribution directory is compressed into a versioned ZIP file:

**Naming Convention:**
```
BepInEx-<Target>-<Version>.zip
```

**Examples:**
- `BepInEx-Unity.Mono-win-x86-6.0.0-pre.1+abcd123.zip`
- `BepInEx-Unity.IL2CPP-linux-x64-6.0.0-be.42+abcd123.zip`
- `BepInEx-NET.Framework-win-x86-net452-6.0.0.zip`

**Version Format:**
- **Release**: `<VersionPrefix>` (e.g., `6.0.0`)
- **Development**: `<VersionPrefix>-dev+<CommitSha>` (e.g., `6.0.0-dev+abcd123`)
- **BleedingEdge**: `<VersionPrefix>-be.<BuildId>+<CommitSha>` (e.g., `6.0.0-be.42+abcd123`)

Sources: [build/Program.cs:101-106](), [build/Program.cs:328-335]()

#### Build Metadata Generation

The task generates an `info.json` file containing build metadata and artifact information:

```json
{
  "id": "42",
  "date": "2024-01-15T10:30:00.000Z",
  "changelog": "<ul><li>(<code>abcd123</code>) [Author] Commit message</li>...</ul>",
  "hash": "abcd123456789...",
  "short_hash": "abcd123",
  "artifacts": [
    {
      "file": "BepInEx-Unity.Mono-win-x86-6.0.0-be.42+abcd123.zip",
      "description": "BepInEx Unity (Mono) for Windows (x86) games"
    }
  ]
}
```

Sources: [build/Program.cs:338-362]()

## Distribution Output Structure

After the `PublishTask` completes, the `bin/dist/` directory contains all generated `.zip` packages and metadata files [build/Program.cs:209-363]().

Sources: [build/Program.cs:209-363]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/build_pr.yml](.github/workflows/build_pr.yml)
- [.github/workflows/comment_pr.yml](.github/workflows/comment_pr.yml)
- [Directory.Build.props](Directory.Build.props)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline used for BepInEx. It covers the automated build, testing, and distribution processes that ensure consistent and reliable releases of the framework. 

For detailed information on the workflows, see [Build Workflows](#6.2.1). For release mechanics, see [Release Process](#6.2.2).

## Overview

BepInEx uses GitHub Actions as its primary CI/CD platform, combined with a custom build system built on the Cake/Frosting framework (`build/Program.cs`). The pipeline automates the entire process from compiling the code to creating distribution packages for various platforms and runtimes, and finally publishing artifacts and packages to the appropriate distribution channels.

### CI/CD Pipeline Architecture

```mermaid
flowchart TB
    subgraph "GitHub"
        Push["Code Push"]
        PR["Pull Request"]
        
        subgraph "GitHub Actions"
            BuildWorkflow["Build Workflow\n(.github/workflows/build.yml)"]
            PRWorkflow["PR Workflow\n(.github/workflows/build_pr.yml)"]
            CommentWorkflow["Comment Workflow\n(.github/workflows/comment_pr.yml)"]
            
            BuildWorkflow -->|"Triggers"| BuildTask["Cake Frosting Build Tasks"]
            PRWorkflow -->|"Triggers"| BuildTask
            BuildTask --> Artifacts["Build Artifacts"]
            Artifacts -->|"Triggers"| CommentWorkflow
        end
    end
    
    subgraph "Build System"
        BuildTask -->|"Executes"| CompileTask["CompileTask"]
        BuildTask -->|"Executes"| DepTask["DownloadDependenciesTask"]
        BuildTask -->|"Executes"| DistTask["MakeDistTask"]
        BuildTask -->|"Executes"| PublishTask["PublishTask"]
        BuildTask -->|"Executes"| NuGetTask["PushNuGetTask"]
    end
    
    subgraph "Distribution Channels"
        PublishTask -->|"BleedingEdge"| BepInBuilds["BepInBuilds Server"]
        NuGetTask -->|"Release/BleedingEdge"| NuGetServer["BepInEx NuGet Server"]
        PublishTask --> GitHubArtifacts["GitHub Artifacts"]
        PublishTask -->|"BleedingEdge"| Discord["Discord Notifications"]
    end
    
    Push -->|"Triggers"| BuildWorkflow
    PR -->|"Triggers"| PRWorkflow
```

Sources: [.github/workflows/build.yml:1-79](), [.github/workflows/build_pr.yml:1-24](), [.github/workflows/comment_pr.yml:1-64]()

## Build System

BepInEx uses the Cake/Frosting build system to define its build tasks and processes. The build system configuration is managed across solution properties and custom program logic [Directory.Build.props:1-26]().

### Build Tasks

The build system defines several tasks that are executed as part of the build process. For details on the build system architecture, see [Build System Architecture](#6.1.1).

| Task | Description | Dependencies |
|------|-------------|--------------|
| `CleanTask` | Cleans up old build artifacts | None |
| `CompileTask` | Compiles the BepInEx solution | `CleanTask` |
| `DownloadDependenciesTask` | Downloads external dependencies like Doorstop, Dobby, and .NET runtime | None |
| `MakeDistTask` | Creates distribution packages for different platforms | `CompileTask`, `DownloadDependenciesTask` |
| `PushNuGetTask` | Publishes NuGet packages | None |
| `PublishTask` | Creates ZIP packages and uploads them | `MakeDistTask`, `PushNuGetTask` |
| `DefaultTask` | Default task if none specified | `CompileTask` |

Sources: [Directory.Build.props:1-26]()

## GitHub Actions Workflows

BepInEx uses three main GitHub Actions workflows to automate its build and deployment processes. For detailed information on these workflows, see [Build Workflows](#6.2.1).

### Main Build Workflow

The main build workflow (`.github/workflows/build.yml`) is triggered on every push to the repository [.github/workflows/build.yml:1-3]. It performs key steps including determining build types, fetching last successful commits for changelogs, invoking `./build.sh`, and uploading artifacts [.github/workflows/build.yml:12-78]().

```mermaid
sequenceDiagram
    actor Developer
    participant GitHub as GitHub Repository
    participant Actions as GitHub Actions
    participant Build as Build Script
    participant BepInBuilds as BepInBuilds Server
    participant Discord as Discord Webhook
    
    Developer->>GitHub: Push commit
    GitHub->>Actions: Trigger build.yml
    
    Actions->>Actions: Collect build info
    
    alt is master branch and BepInEx repo
        Actions->>Actions: Set build_type to "BleedingEdge"
        Actions->>GitHub: Get last successful commit
    else
        Actions->>Actions: Set build_type to "Development"
    end
    
    Actions->>Build: Run build.sh --target Publish
    Build->>Build: Clean, Compile, Download Dependencies
    Build->>Build: Make distributions
    Build->>Build: Create artifacts
    
    alt BleedingEdge build
        Build->>BepInBuilds: Upload artifacts via curl
        Actions->>Actions: Generate changelog
        Actions->>Discord: Send notification with changelog
    end
    
    Build->>Actions: Upload artifacts
```

Sources: [.github/workflows/build.yml:1-79]()

### PR Build and Comment Workflows

- **PR Build Workflow** (`.github/workflows/build_pr.yml`): Triggered on pull requests to `master` or `v5-lts` branches, compiling code and uploading intermediate test artifacts [.github/workflows/build_pr.yml:1-24]().
- **PR Comment Workflow** (`.github/workflows/comment_pr.yml`): Runs upon successful completion of PR builds to upsert direct download links for the PR artifacts via `nightly.link` [.github/workflows/comment_pr.yml:1-82]().

Sources: [.github/workflows/build_pr.yml:1-24](), [.github/workflows/comment_pr.yml:1-82]()

## Build Types and Versioning

BepInEx uses three build types, each with different versioning schemes and distribution channels. For more details, see [Release Process](#6.2.2).

| Build Type | Trigger | Version Format | Example | Distribution |
|------------|---------|----------------|---------|--------------|
| Release | Manual | `{VersionPrefix}` [Directory.Build.props:3]() | `6.0.0` | GitHub Releases, NuGet |
| Development | Any push (non-master) | `{VersionPrefix}-dev+{ShortSha}` [.github/workflows/build.yml:28]() | `6.0.0-dev+a1b2c3d` | GitHub Actions Artifacts [.github/workflows/build.yml:74-78]() |
| BleedingEdge | Push to master (BepInEx repo) [.github/workflows/build.yml:18-20]() | `{VersionPrefix}-be.{BuildId}+{ShortSha}` [.github/workflows/build.yml:28-29]() | `6.0.0-be.657+a1b2c3d` | BepInBuilds, GitHub Actions Artifacts, NuGet [.github/workflows/build.yml:43-78](), [Directory.Build.props:21]() |

Sources: [.github/workflows/build.yml:12-29](), [Directory.Build.props:3,21]()

## Distribution Process and Environment

Packages are created for Unity Mono, Unity IL2CPP, .NET Framework, and .NET Core runtimes across multiple target operating systems and architectures. 

The execution environment runs in an Ubuntu runner on GitHub Actions, setting up .NET 8.0 to execute cross-platform build scripts and publish targets [.github/workflows/build.yml:7-39](), [.github/workflows/build_pr.yml:10-16]().

Sources: [.github/workflows/build.yml:7-39](), [.github/workflows/build_pr.yml:10-16]()

## Summary

BepInEx's CI/CD pipeline automates the build, test, and distribution lifecycle across multiple platforms and runtimes. For a deeper technical dive into specific sub-topics, refer to the child pages:
- [Build Workflows](#6.2.1)
- [Release Process](#6.2.2)

Sources: [.github/workflows/build.yml:1-79](), [.github/workflows/build_pr.yml:1-24](), [Directory.Build.props:1-26]()

---

# Page: Build Workflows

# Build Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/build_pr.yml](.github/workflows/build_pr.yml)
- [.github/workflows/comment_pr.yml](.github/workflows/comment_pr.yml)
- [Directory.Build.props](Directory.Build.props)

</details>



This document details the GitHub Actions workflows that automate building, testing, and distributing BepInEx. These workflows orchestrate the compilation process, manage build artifacts, and handle deployment to various distribution channels.

For information about the underlying Cake Frosting build system that these workflows invoke, see [Build System Architecture](#6.1.1). For details on the release process and distribution channels, see [Release Process](#6.2.2).

## Overview

BepInEx uses three GitHub Actions workflows to handle different build scenarios:

```mermaid
graph TB
    subgraph "Trigger_Events"
        PushMaster["git push to master"]
        PushOther["git push to other branches"]
        PullRequest["Pull Request to master/v5-lts"]
        PRComplete["PR Workflow Completion"]
    end
    
    subgraph "GitHub_Actions_Workflows"
        BuildYML["build.yml Main Build Workflow"]
        BuildPRYML["build_pr.yml PR Build Workflow"]
        CommentPRYML["comment_pr.yml PR Comment Workflow"]
    end
    
    subgraph "Build_Types"
        BleedingEdge["BleedingEdge Build build-id: run_number + 600"]
        Development["Development Build suffix: dev"]
        PRBuild["PR Build Development type No version suffix"]
    end
    
    subgraph "Outputs"
        GitHubArtifacts["GitHub Actions Artifacts"]
        BepisBuilds["BepisBuilds FTP BleedingEdge only"]
        Discord["Discord Webhook Notification"]
        NuGet["NuGet Package Push"]
        PRComment["PR Comment with artifact links"]
    end
    
    PushMaster --> BuildYML
    PushOther --> BuildYML
    PullRequest --> BuildPRYML
    
    BuildYML -->|master branch| BleedingEdge
    BuildYML -->|other branches| Development
    BuildPRYML --> PRBuild
    
    BleedingEdge --> GitHubArtifacts
    BleedingEdge --> BepisBuilds
    BleedingEdge --> Discord
    BleedingEdge --> NuGet
    Development --> GitHubArtifacts
    PRBuild --> GitHubArtifacts
    
    BuildPRYML --> PRComplete
    PRComplete --> CommentPRYML
    CommentPRYML --> PRComment
```

Sources: [.github/workflows/build.yml:1-79](), [.github/workflows/build_pr.yml:1-24](), [.github/workflows/comment_pr.yml:1-64]()

## Main Build Workflow

The primary build workflow defined in `build.yml` executes on every push to any branch. It determines the appropriate build type and manages artifact distribution.

### Trigger and Build Type Determination

The workflow determines the build type using a GitHub Actions script:

```mermaid
flowchart TD
    Start["Workflow Triggered on push"] --> CheckOwner{"Owner is BepInEx AND Branch is master?"}
    
    CheckOwner -->|Yes| SetBleeding["buildType = BleedingEdge, buildId = runNumber + 600"]
    CheckOwner -->|No| SetDev["buildType = Development, buildId = -1"]
    
    SetBleeding --> GetLastCommit["Get last successful master commit nrwl/last-successful-commit-action"]
    SetDev --> Build["Execute build.sh"]
    
    GetLastCommit --> Build
    
    Build --> CallCake["./build.sh --target Publish --build-type $buildType --build-id $buildId"]
```

The build type determination logic is implemented in [.github/workflows/build.yml:16-29]():

- **BleedingEdge**: Triggered when pushing to `master` branch in the official `BepInEx/BepInEx` repository
- **Development**: All other push events (other branches, forks)
- **Build ID**: For BleedingEdge builds, uses `runNumber + 600` to maintain continuity with legacy build numbering

Sources: [.github/workflows/build.yml:12-29]()

### Build Execution

The workflow sets up the build environment and invokes the Cake Frosting build system:

| Step | Action | Purpose |
|------|--------|---------|
| Checkout | `actions/checkout@v3` with `fetch-depth: 0` | Full Git history required for changelog generation |
| Setup .NET | `actions/setup-dotnet@v4` with .NET 8.0 | Build system requires .NET 8.0 SDK |
| Build | `./build.sh --target Publish` | Invokes Cake Frosting tasks with build parameters |

The build command passes several arguments to the build system:

- `--build-type`: Controls version suffix and build behavior
- `--build-id`: Numeric identifier for BleedingEdge builds
- `--last-build-commit`: Previous successful commit SHA for changelog generation
- `--nuget-api-key`: API key for pushing NuGet packages

Sources: [.github/workflows/build.yml:37-42]()

### Artifact Distribution

The workflow distributes build artifacts through multiple channels based on build type:

```mermaid
graph TB
    subgraph "Artifact_Generation"
        BuildComplete["Build Complete bin/dist/*.zip"]
    end
    
    subgraph "Distribution_Channels"
        GitHubUpload["GitHub Actions Upload Artifact actions/upload-artifact@v4"]
        BepisFTP["BepisBuilds FTP Upload curl --upload-file"]
        DiscordWebhook["Discord Notification joelwmale/webhook-action"]
        NuGetPush["NuGet Package Push DotNetNuGetPush task"]
    end
    
    subgraph "Conditional_Logic"
        IsBleeding{"Build Type == BleedingEdge?"}
        HasFTPCreds{"BEPISBUILDS_HOST secret exists?"}
        HasDiscordCreds{"BEPINEX_DISCORD_WEBHOOK secret exists?"}
        HasNuGetKey{"BEPIN_DEV_NUGET_KEY secret exists?"}
    end
    
    BuildComplete --> GitHubUpload
    BuildComplete --> IsBleeding
    
    IsBleeding -->|Yes| HasFTPCreds
    IsBleeding -->|Yes| HasDiscordCreds
    IsBleeding -->|Yes| HasNuGetKey
    
    HasFTPCreds -->|Yes| BepisFTP
    HasDiscordCreds -->|Yes| DiscordWebhook
    HasNuGetKey -->|Yes| NuGetPush
```

#### GitHub Actions Artifacts

All builds upload artifacts to GitHub Actions regardless of build type [.github/workflows/build.yml:74-78]():

- **Artifact Name**: `BepInEx_CI_{buildType}_{shortSHA}_{buildId}`
- **Contents**: All `.zip` files from `bin/dist/`
- **Retention**: According to repository settings (typically 90 days)

#### BepisBuilds FTP Upload

BleedingEdge builds upload to the BepisBuilds server [.github/workflows/build.yml:43-49]():

```bash
artifacts_list=$(find ./bin/dist -maxdepth 1 -type f | tr '\n' ',')
artifacts_list=${artifacts_list::-1}
curl --upload-file "{${artifacts_list}}" \
     --ftp-pasv --ftp-skip-pasv-ip \
     --ftp-create-dirs --ftp-method singlecwd \
     --disable-epsv \
     "ftp://$BEPISBUILDS_AUTH@$BEPISBUILDS_HOST:$BEPISBUILDS_PORT/bepinex_be/artifacts/$BUILD_ID/"
```

The upload only occurs if the `BEPISBUILDS_HOST` secret is configured.

#### Discord Notification

BleedingEdge builds trigger Discord notifications with changelog information [.github/workflows/build.yml:56-73]():

- **Changelog Generation**: Git log between last successful commit and current HEAD [.github/workflows/build.yml:50-55]()
- **Notification Format**: Discord embed with title, URL, changelog, and BepisBuilds link
- **Conditional**: Only sent if `BEPINEX_DISCORD_WEBHOOK` secret is configured

#### NuGet Package Distribution

The workflow automatically pushes NuGet packages for non-Development builds if the API key is provided. The actual push logic is implemented in the `PushNuGetTask` in the build system.

Sources: [.github/workflows/build.yml:43-78]()

## PR Build Workflow

The `build_pr.yml` workflow executes for pull requests targeting the `master` or `v5-lts` branches. It produces Development-type builds without version suffixes for testing purposes.

```mermaid
flowchart LR
    PROpened["Pull Request to master/v5-lts"] --> BuildPR["build_pr.yml Workflow"]
    
    BuildPR --> Checkout["Checkout PR Branch"]
    Checkout --> SetupDotnet["Setup .NET 8.0"]
    SetupDotnet --> RunBuild["./build.sh --target Publish"]
    RunBuild --> UploadArtifact["Upload Artifacts name: BepInEx_CI"]
    
    UploadArtifact --> TriggerComment["Trigger comment_pr.yml"]
```

Key differences from the main build workflow:

- **Target Branches**: Triggers on pull requests to `master` or `v5-lts` [.github/workflows/build_pr.yml:5-7]()
- **No Build Type Argument**: Defaults to `Development` [.github/workflows/build_pr.yml:16-18]()
- **No Build ID**: Omits build numbering
- **Simplified Artifact Name**: Uses generic `BepInEx_CI` name
- **No Distribution**: Does not upload to BepisBuilds or push NuGet packages

Sources: [.github/workflows/build_pr.yml:1-24]()

## PR Comment Workflow

The `comment_pr.yml` workflow executes after PR builds complete successfully, automatically posting artifact download links to the pull request.

### Workflow Trigger

```mermaid
flowchart TD
    BuildPRComplete["build_pr.yml Completes"] --> TriggerCommentWF["workflow_run event workflows: Build PR, types: completed"]
    
    TriggerCommentWF --> CheckSuccess{"Event type == pull_request AND conclusion == success?"}
    
    CheckSuccess -->|Yes| RunScript["Execute GitHub Script Action"]
    CheckSuccess -->|No| Skip["Skip Workflow"]
    
    RunScript --> GetArtifacts["Fetch Workflow Artifacts via API"]
    GetArtifacts --> BuildMessage["Build Comment Body with nightly.link URLs"]
    BuildMessage --> UpsertComment["Create or Update PR Comment"]
```

The workflow uses the `workflow_run` trigger to execute after `build_pr.yml` completes [.github/workflows/comment_pr.yml:3-10]().

### Comment Generation

The workflow implements an `upsertComment` function to create or update comments [.github/workflows/comment_pr.yml:18-38]():

1. **Marker Injection**: Adds `<!-- bot: nightly-link -->` marker to identify bot-generated comments
2. **Existing Comment Detection**: Searches for existing comments with the marker
3. **Update or Create**: Updates existing comment if found, otherwise creates new comment

The comment body includes download links using the [nightly.link](https://nightly.link) service.

Sources: [.github/workflows/comment_pr.yml:1-64]()

## Build Type Comparison

| Aspect | BleedingEdge | Development | PR Build |
|--------|-------------|-------------|----------|
| **Trigger** | Push to `master` in official repo | Push to any other branch | Pull request to `master` or `v5-lts` |
| **Version Suffix** | `be.{buildId}+{shortSHA}` | `dev+{shortSHA}` | `dev` |
| **Build ID** | `runNumber + 600` | `-1` (unused) | N/A |
| **Changelog** | Generated from last successful commit | Not generated | Not generated |
| **GitHub Artifacts** | ✓ | ✓ | ✓ |
| **BepisBuilds Upload** | ✓ (if configured) | ✗ | ✗ |
| **Discord Notification** | ✓ (if configured) | ✗ | ✗ |
| **NuGet Push** | ✓ (if configured) | ✗ | ✗ |
| **PR Comment** | ✗ | ✗ | ✓ |

Sources: [.github/workflows/build.yml:16-21](), [.github/workflows/build_pr.yml:5-7]()

## Integration with Build System

The workflows invoke the Cake Frosting build system through the `build.sh` bootstrap script. The relationship between workflow parameters and build system arguments:

```mermaid
flowchart LR
    subgraph "GitHub_Actions"
        WFParams["Workflow Parameters build-type, build-id, last-build-commit, nuget-api-key"]
    end
    
    subgraph "Shell_Script"
        BuildSh["build.sh"]
    end
    
    subgraph "Cake_Frosting"
        BuildContext["BuildContext Constructor Arguments"]
        Properties["Properties BuildType, BuildId, LastBuildCommit, NugetApiKey"]
        VersionLogic["Version Suffix Logic VersionSuffix property"]
    end
    
    subgraph "Build_Tasks"
        CompileTask["CompileTask MSBuild properties"]
        MakeDistTask["MakeDistTask Changelog generation"]
        PushNuGetTask["PushNuGetTask Conditional execution"]
    end
    
    WFParams --> BuildSh
    BuildSh --> BuildContext
    BuildContext --> Properties
    Properties --> VersionLogic
    
    VersionLogic --> CompileTask
    Properties --> MakeDistTask
    Properties --> PushNuGetTask
```

### Argument Mapping

The workflow passes arguments via command-line flags that the Cake build system consumes [.github/workflows/build.yml:42]():

- `--build-type {value}`: Maps to `BuildContext.BuildType` enum
- `--build-id {value}`: Maps to `BuildContext.BuildId` integer
- `--last-build-commit {value}`: Maps to `BuildContext.LastBuildCommit` string
- `--nuget-api-key {value}`: Maps to `BuildContext.NugetApiKey` string

### Build Type Effects

The `BuildType` parameter affects multiple aspects of the build, including the `VersionSuffix` and `BuildPackageVersion` properties defined in the build script. The `VersionPrefix` is defined in `Directory.Build.props` as `6.0.0` [Directory.Build.props:3]().

Sources: [.github/workflows/build.yml:40-42](), [Directory.Build.props:3]()

## Workflow File Locations

| Workflow | File Path | Purpose |
|----------|-----------|---------|
| Main Build | [.github/workflows/build.yml]() | Primary build workflow for all pushes |
| PR Build | [.github/workflows/build_pr.yml]() | Build workflow for pull requests |
| PR Comment | [.github/workflows/comment_pr.yml]() | Automated PR artifact link posting |

Sources: [.github/workflows/build.yml:1](), [.github/workflows/build_pr.yml:1](), [.github/workflows/comment_pr.yml:1]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/build_pr.yml](.github/workflows/build_pr.yml)
- [.github/workflows/comment_pr.yml](.github/workflows/comment_pr.yml)
- [Directory.Build.props](Directory.Build.props)
- [build/Program.cs](build/Program.cs)

</details>



This document describes the release process for BepInEx, including build types, version numbering, distribution channels, and the automated workflows that publish builds to various platforms. This covers the final stages of the CI/CD pipeline where compiled distributions are packaged and deployed.

For information about the build system architecture and compilation process, see [Build System Architecture](#6.1.1). For details on CI/CD workflows and build automation, see [Build Workflows](#6.2.1).

## Build Types

BepInEx supports three distinct build types that determine versioning, distribution channels, and automation behavior:

Title: Build Type Classification and Distribution Mapping
```mermaid
graph LR
    subgraph "Build Type Classification"
        Trigger["Git Event"]
        
        IsMaster{"Branch == master<br/>Owner == BepInEx?"}
        IsTagged{"Is Tagged<br/>Commit?"}
        
        Release["Release Build<br/>Version: X.Y.Z"]
        BleedingEdge["BleedingEdge Build<br/>Version: X.Y.Z-be.N+hash"]
        Development["Development Build<br/>Version: X.Y.Z-dev+hash"]
    end
    
    subgraph "Distribution Targets"
        GHRelease["GitHub Releases<br/>Stable Versions"]
        BepisBuilds["builds.bepinex.dev<br/>BleedingEdge Builds"]
        GHActions["GitHub Actions<br/>Artifacts"]
    end
    
    Trigger --> IsMaster
    IsMaster -->|Yes| BleedingEdge
    IsMaster -->|No| Development
    
    IsTagged -->|Yes| Release
    
    Release --> GHRelease
    BleedingEdge --> BepisBuilds
    BleedingEdge --> GHActions
    Development --> GHActions
```
Sources: [build/Program.cs:27-34](), [build/Program.cs:94-100](), [.github/workflows/build.yml:17-21]()

### Release Builds

Release builds are created from tagged commits and represent stable, production-ready versions. These builds:

- Have no version suffix (e.g., `6.0.0`)
- Are manually triggered by creating a Git tag
- Are published to GitHub Releases
- Optionally published to NuGet if configured

The `ProjectBuildType.Release` enum value is set when the build system detects a tagged commit.

Sources: [build/Program.cs:27-34](), [build/Program.cs:96](), [build/Program.cs:105]()

### BleedingEdge Builds

BleedingEdge builds are automatically created from every push to the `master` branch in the official BepInEx repository. These builds:

- Include version suffix with build number: `6.0.0-be.601+a1b2c3d`
- Are automatically uploaded to `builds.bepinex.dev`
- Generate changelogs since the last successful build
- Trigger Discord notifications
- Are published to NuGet if API key is configured

The build ID starts at 600 (offset from GitHub Actions run numbers) and increments with each build.

Sources: [build/Program.cs:98](), [.github/workflows/build.yml:17-21](), [.github/workflows/build.yml:29]()

### Development Builds

Development builds are created from pushes to non-master branches and pull requests. These builds:

- Include version suffix: `6.0.0-dev+a1b2c3d`
- Are uploaded as GitHub Actions artifacts
- Do not trigger automatic deployment
- Are useful for testing feature branches

Sources: [build/Program.cs:97](), [build/Program.cs:102-107]()

## Version Numbering System

BepInEx uses semantic versioning with build metadata to uniquely identify each build:

| Build Type | Version Format | Example |
|------------|----------------|---------|
| Release | `{VersionPrefix}` | `6.0.0` |
| BleedingEdge | `{VersionPrefix}-be.{BuildId}+{ShortHash}` | `6.0.0-be.601+a1b2c3d` |
| Development | `{VersionPrefix}-dev+{ShortHash}` | `6.0.0-dev+a1b2c3d` |

The `VersionPrefix` is defined in [Directory.Build.props:3]() and represents the base semantic version (major.minor.patch). The build system constructs the full version in the `BuildPackageVersion` property:

Sources: [build/Program.cs:91](), [build/Program.cs:94-107](), [Directory.Build.props:3]()

## Distribution Channels

Title: Distribution Channels and Artifact Routing
```mermaid
graph TB
    subgraph "Build System Output"
        MakeDist["MakeDistTask<br/>Creates Distributions"]
        Publish["PublishTask<br/>Zips + Metadata"]
        PushNuGet["PushNuGetTask<br/>NuGet Publishing"]
    end
    
    subgraph "Artifact Structure"
        DistDir["bin/dist/<br/>Zip Files"]
        InfoJSON["info.json<br/>Metadata File"]
        NuGetPkgs["bin/NuGet/<br/>*.nupkg Files"]
    end
    
    subgraph "Distribution Channels"
        BepisBuildsServer["builds.bepinex.dev<br/>FTP Upload<br/>BleedingEdge Only"]
        GitHubReleases["GitHub Releases<br/>Tagged Releases"]
        NuGetOrg["nuget.bepinex.dev<br/>or NuGet.org"]
        GHArtifacts["GitHub Actions<br/>Artifacts API"]
        PRComments["nightly.link<br/>PR Download Links"]
    end
    
    MakeDist --> DistDir
    Publish --> InfoJSON
    PushNuGet --> NuGetPkgs
    
    DistDir -->|BleedingEdge| BepisBuildsServer
    DistDir -->|Release| GitHubReleases
    DistDir --> GHArtifacts
    InfoJSON --> BepisBuildsServer
    NuGetPkgs -->|Non-Dev| NuGetOrg
    
    GHArtifacts -->|PR Builds| PRComments
```
Sources: [.github/workflows/build.yml:43-49]()

### GitHub Releases

Stable releases (created from Git tags) are manually uploaded to GitHub Releases. The release includes:

- All platform-specific distribution zip files
- Release notes and changelog
- Tag-based version number

This channel is used for official, production-ready releases that users install manually.

Sources: [.github/workflows/build.yml:43-49]()

### BepisBuilds (builds.bepinex.dev)

BleedingEdge builds are automatically uploaded to `builds.bepinex.dev` via FTP. The upload includes:

- All distribution zip files
- `info.json` metadata file with build information
- Organized by build ID in directory structure: `/bepinex_be/artifacts/{BuildId}/`

The upload is performed using curl with FTP in the GitHub Actions workflow:

Sources: [.github/workflows/build.yml:43-49]()

### NuGet Feed

NuGet packages are conditionally published to a NuGet feed (default: `https://nuget.bepinex.dev/v3/index.json`) when:

1. The build type is not `Development`
2. The `nuget-api-key` argument is provided

The `PushNuGetTask` publishes all `*.nupkg` files from the `bin/NuGet/` directory using `dotnet nuget push`.

Sources: [build/Program.cs:76](), [build/Program.cs:83]()

### GitHub Actions Artifacts

All builds (Release, BleedingEdge, and Development) upload zip files as GitHub Actions artifacts:

- Artifact name format: `BepInEx_CI_{BuildType}_{ShortHash}_{BuildId}`
- Contains all distribution zip files
- Available for 90 days by default
- Accessible via GitHub Actions UI

Sources: [.github/workflows/build.yml:74-78](), [.github/workflows/build_pr.yml:20-24]()

### PR Comment Links

Pull request builds automatically generate download links via the `comment_pr.yml` workflow. This workflow:

1. Triggers after successful PR build completion
2. Uses `nightly.link` to create temporary download URLs
3. Posts or updates a comment on the PR with artifact links
4. Uses a marker comment (`<!-- bot: nightly-link -->`) to update existing comments

Sources: [.github/workflows/comment_pr.yml:1-64]()

## BleedingEdge Build Workflow

BleedingEdge builds represent the automated, continuous delivery pipeline for the master branch:

Title: BleedingEdge Pipeline Sequence
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub
    participant Actions as GitHub Actions
    participant Build as Build Script
    participant FTP as BepisBuilds FTP
    participant Discord as Discord Webhook
    
    Dev->>GH: Push to master
    GH->>Actions: Trigger build.yml
    
    Actions->>Actions: Detect branch == master
    Actions->>Actions: Set BuildType = BleedingEdge
    Actions->>Actions: Get last successful commit
    
    Actions->>Build: ./build.sh --target Publish --build-type BleedingEdge --build-id {runNumber} --last-build-commit {hash}
    
    Build->>Build: Compile all projects
    Build->>Build: Create distributions
    Build->>Build: Generate changelog (last commit..HEAD)
    Build->>Build: Create info.json
    Build->>Build: Zip all distributions
    
    Build-->>Actions: Artifacts ready
    
    Actions->>Actions: Find all zip files in bin/dist
    
    Actions->>FTP: Upload via curl FTP to /bepinex_be/artifacts/{BuildId}/
    
    Actions->>Actions: Generate changelog HTML
    
    Actions->>Discord: POST webhook Build notification with changelog
    
    Actions->>Actions: Upload artifacts to GitHub Actions
```
Sources: [.github/workflows/build.yml:1-79]()

### Changelog Generation

BleedingEdge builds generate two types of changelogs:

1. **Build Script Changelog** - Text format for inclusion in distribution:
    * Generated during `MakeDistTask`
    * Shows commit count since last tag
    * Formatted as: `* (hash) [author] message`
    * Written to `changelog.txt` in each distribution

2. **GitHub Actions Changelog** - HTML format for Discord notification:
    * Generated by workflow using git log
    * Compares last successful build commit to current HEAD
    * Formatted as: `- (\`hash\`) [author] message`
    * Embedded in Discord webhook payload

Sources: [.github/workflows/build.yml:50-55]()

### Discord Notification

BleedingEdge builds trigger Discord notifications via webhook:

Title: Discord Notification Flow
```mermaid
graph LR
    subgraph "Notification Trigger"
        BuildSuccess["BleedingEdge Build<br/>Completes Successfully"]
        WebhookCheck{"BEPINEX_DISCORD_WEBHOOK<br/>Secret Exists?"}
    end
    
    subgraph "Notification Content"
        Embed["Discord Embed<br/>Title: Build #N<br/>URL: GitHub Actions Run<br/>Color: #17C64A<br/>Description: Changelog"]
        Link["Link to BepisBuilds:<br/>builds.bepinex.dev/projects/bepinex_be"]
    end
    
    BuildSuccess --> WebhookCheck
    WebhookCheck -->|Yes| Embed
    Embed --> Link
```
Sources: [.github/workflows/build.yml:56-73]()

The notification includes:
- Build number (e.g., "BepInEx Bleeding Edge build #601")
- Link to the GitHub Actions run
- Full changelog since last successful build
- Link to BepisBuilds artifacts page

Sources: [.github/workflows/build.yml:56-73]()

## Stable Release Process

Stable releases follow a manual process rather than automated deployment:

### Steps for Creating a Stable Release

1. **Update Version Number**
    * Edit [Directory.Build.props:3]() to set `VersionPrefix`
    * Commit the version change

2. **Create Git Tag**
    * Tag the commit with the version number (e.g., `v6.0.0`)
    * Push the tag to GitHub

3. **Build Locally or via CI**
    * The build system detects the tag and sets `BuildType = Release`
    * Version suffix is empty, resulting in clean version number

4. **Manual Upload to GitHub Releases**
    * Create a new release on GitHub
    * Upload all distribution zip files
    * Write release notes
    * Publish the release

Sources: [build/Program.cs:94-100](), [Directory.Build.props:3]()

### Release Build Characteristics

Release builds differ from BleedingEdge builds:

| Characteristic | Release | BleedingEdge |
|----------------|---------|--------------|
| Trigger | Manual tag | Auto (master push) |
| Version Suffix | None | `-be.{BuildId}+{hash}` |
| Distribution | GitHub Releases | BepisBuilds FTP |
| Changelog | Manual | Auto-generated |
| Discord Notification | No | Yes |

Sources: [build/Program.cs:94-107]()

## Build Metadata and Artifacts

The publishing tasks create an `info.json` metadata file that describes each build:

```json
{
  "id": "601",
  "date": "2024-01-15T10:30:00.0000000Z",
  "changelog": "<ul><li>(<code>a1b2c3d</code>) [Author] Commit message</li></ul>",
  "hash": "a1b2c3d4e5f6...",
  "short_hash": "a1b2c3d",
  "artifacts": [
    {
      "file": "BepInEx-Unity.Mono-win-x86-6.0.0-be.601+a1b2c3d.zip",
      "description": "BepInEx Unity (Mono) for Windows (x86) games"
    }
  ]
}
```

This file:
- Is uploaded alongside zip files to BepisBuilds
- Contains build identification and changelog
- Lists all distribution artifacts with descriptions
- Uses ISO 8601 date format

Sources: [.github/workflows/build.yml:43-49]()

## Pull Request Build Process

Pull request builds provide temporary artifacts for testing feature branches:

Title: Pull Request CI Sequence
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Repository
    participant BuildPR as build_pr.yml
    participant CommentPR as comment_pr.yml
    participant Nightly as nightly.link
    
    Dev->>GH: Create/Update PR
    GH->>BuildPR: Trigger PR build
    
    BuildPR->>BuildPR: ./build.sh --target Publish
    BuildPR->>BuildPR: Upload artifacts
    
    BuildPR-->>CommentPR: Build completed
    
    CommentPR->>GH: Query artifacts API
    GH-->>CommentPR: Artifact IDs
    
    CommentPR->>CommentPR: Generate nightly.link URLs
    
    CommentPR->>GH: Create/Update PR comment with download links
    
    Dev->>Nightly: Click download link
    Nightly->>GH: Proxy artifact download
    GH-->>Dev: Artifact zip file
```
Sources: [.github/workflows/build_pr.yml:1-24](), [.github/workflows/comment_pr.yml:1-64]()

### PR Build Workflow

The `build_pr.yml` workflow:

1. Triggers on pull requests targeting the `master` branch
2. Checks out the PR branch with full history
3. Runs `./build.sh --target Publish` (no special arguments)
4. Defaults to `Development` build type
5. Uploads all zip files with artifact name `BepInEx_CI`

Sources: [.github/workflows/build_pr.yml:1-24]()

### PR Comment Automation

The `comment_pr.yml` workflow:

1. Triggers when `build_pr.yml` completes successfully
2. Uses GitHub Actions API to retrieve artifact IDs
3. Generates download URLs via `nightly.link` service
4. Searches for existing comment with marker `<!-- bot: nightly-link -->`
5. Updates existing comment or creates new one
6. Provides direct download links without requiring GitHub login

The `upsertComment` function ensures only one comment per PR is maintained, updating it on subsequent builds.

Sources: [.github/workflows/comment_pr.yml:18-38]()

## Distribution Package Structure

Each distribution is packaged with platform-specific files and configuration. The distribution process creates the following layout:

```
BepInEx-{Target}-{Version}.zip
├── BepInEx/
│   ├── core/
│   │   ├── BepInEx.*.dll (framework assemblies)
│   │   ├── 0Harmony.dll
│   │   ├── Mono.Cecil.dll
│   │   └── (IL2CPP only) libdobby.so/dll/dylib
│   ├── plugins/ (empty directory)
│   └── patchers/ (empty directory)
├── doorstop_config.ini (Windows, Unity only)
├── run_bepinex.sh (Linux/macOS, Unity only)
├── libdoorstop.so/dll/dylib (Unity only)
├── .doorstop_version (Unity only)
├── dotnet/ (IL2CPP only)
│   └── (CoreCLR runtime files)
├── BepInEx.NET.Framework.Launcher.exe (NET.Framework only)
├── BepInEx.NET.CoreCLR.* (NET.CoreCLR only)
└── changelog.txt
```

Sources: [build/Program.cs:43-58]()

### Platform-Specific Files

Different runtime targets include different bootstrap mechanisms:

| Target | Entry Point | Configuration |
|--------|-------------|---------------|
| Unity.Mono | UnityDoorstop | doorstop_config_mono.ini / run_bepinex_mono.sh |
| Unity.IL2CPP | UnityDoorstop + CoreCLR | doorstop_config_il2cpp.ini / run_bepinex_il2cpp.sh + dotnet/ |
| NET.Framework | Launcher executable | BepInEx.NET.Framework.Launcher.exe |
| NET.CoreCLR | CoreCLR loader | BepInEx.NET.CoreCLR.* assemblies |

Sources: [build/Program.cs:43-58]()

### Doorstop Configuration Files

Unity distributions include platform-specific Doorstop configuration:

**Windows:** `doorstop_config.ini` with INI-style configuration
- Sets `target_assembly` to appropriate preloader DLL
- Configures `dll_search_path_override` for Mono
- Specifies `coreclr_path` and `corlib_dir` for IL2CPP

**Linux/macOS:** `run_bepinex.sh` shell script with embedded configuration
- Detects executable architecture (x86/x64)
- Sets environment variables (`DOORSTOP_*`, `LD_PRELOAD`)
- Handles Steam launch integration
- Resolves symlinks to find actual executable

Sources: [build/Program.cs:43-58]()

## NuGet Package Publishing

NuGet packages are built automatically during compilation and optionally published during the release process:

Title: NuGet Publishing Pipeline
```mermaid
graph TB
    subgraph "NuGet Package Generation"
        Compile["Compile Task<br/>DotNetBuild"]
        DirBuildProps["Directory.Build.props<br/>GeneratePackageOnBuild=true"]
        Projects["BepInEx.*.csproj<br/>Projects"]
    end
    
    subgraph "NuGet Output"
        NuGetDir["bin/NuGet/<br/>*.nupkg Files"]
        PackageTypes["BepInEx.Core.nupkg<br/>BepInEx.Unity.Mono.nupkg<br/>BepInEx.Unity.IL2CPP.nupkg<br/>etc."]
    end
    
    subgraph "Publishing Decision"
        ShouldRun{"Non-Development<br/>AND<br/>NuGet API Key<br/>Provided?"}
        Push["DotNetNuGetPush"]
        Skip["Skip Publishing"]
    end
    
    subgraph "Target Feed"
        Feed["NuGet Feed<br/>Default: nuget.bepinex.dev"]
    end
    
    DirBuildProps --> Compile
    Projects --> Compile
    Compile --> NuGetDir
    NuGetDir --> PackageTypes
    
    PackageTypes --> ShouldRun
    ShouldRun -->|Yes| Push
    ShouldRun -->|No| Skip
    Push --> Feed
```
Sources: [build/Program.cs:76](), [Directory.Build.props:20-22]()

### NuGet Publishing Conditions

NuGet packages are published when:
1. The `--nuget-api-key` argument is provided (not empty)
2. The build type is either `Release` or `BleedingEdge`

Development builds skip NuGet publishing to avoid polluting the feed with test builds.

Sources: [build/Program.cs:76]()

### Package Configuration

NuGet package metadata is defined in [Directory.Build.props:1-26]():

| Property | Value |
|----------|-------|
| PackageLicenseExpression | LGPL-2.1-only |
| PackageProjectUrl | https://github.com/BepInEx/BepInEx |
| PackageIcon | logo.png |
| Authors | BepInEx |
| Copyright | Copyright © 2022 BepInEx Team |

All projects inherit these properties, ensuring consistent package metadata across the framework.

Sources: [Directory.Build.props:1-26]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.sln](BepInEx.sln)
- [Runtimes/NET/BepInEx.NET.Shared/BepInEx.NET.Shared.projitems](Runtimes/NET/BepInEx.NET.Shared/BepInEx.NET.Shared.projitems)
- [Runtimes/Unity/BepInEx.Unity.Common/BepInEx.Unity.Common.csproj](Runtimes/Unity/BepInEx.Unity.Common/BepInEx.Unity.Common.csproj)

</details>



This page explains the organization of the BepInEx solution, the major projects it contains, and how they relate to each other. This is a high-level overview of the repository structure intended for developers who want to understand the codebase organization. For detailed information on building and contributing to BepInEx, see [Building BepInEx](#6.1). For details on the architectural layers and their responsibilities, see [Architecture Overview](#1.1).

## Solution Organization

The BepInEx repository is organized as a Visual Studio solution containing multiple C# projects grouped by runtime target and functionality. The solution follows a layered architecture where core functionality is shared across all runtime implementations, while platform-specific code resides in dedicated runtime projects.

```mermaid
graph TB
    subgraph "Solution Root"
        BepInExSln["BepInEx.sln"]
        DirBuildProps["Directory.Build.props"]
        BuildProj["build/Build.csproj"]
    end
    
    subgraph "Core Projects"
        Core["BepInEx.Core"]
        PreloaderCore["BepInEx.Preloader.Core"]
    end
    
    subgraph "Shared Code"
        SharedProj["BepInEx.Shared.projitems"]
        NetSharedProj["BepInEx.NET.Shared.shproj"]
    end
    
    subgraph "Unity Runtime"
        UnityCommon["BepInEx.Unity.Common"]
        UnityMono["BepInEx.Unity.Mono"]
        UnityMonoPreloader["BepInEx.Unity.Mono.Preloader"]
        UnityIL2CPP["BepInEx.Unity.IL2CPP"]
    end
    
    subgraph "NET Runtime"
        NETCommon["BepInEx.NET.Common"]
        NETFrameworkLauncher["BepInEx.NET.Framework.Launcher"]
        NETCoreCLR["BepInEx.NET.CoreCLR"]
    end
    
    BepInExSln --> Core
    BepInExSln --> PreloaderCore
    BepInExSln --> SharedProj
    BepInExSln --> NetSharedProj
    BepInExSln --> UnityCommon
    BepInExSln --> UnityMono
    BepInExSln --> UnityMonoPreloader
    BepInExSln --> UnityIL2CPP
    BepInExSln --> NETCommon
    BepInExSln --> NETFrameworkLauncher
    BepInExSln --> NETCoreCLR
    BepInExSln --> BuildProj
    
    DirBuildProps -.-> Core
    DirBuildProps -.-> PreloaderCore
    
    SharedProj -.->|"imported by"| Core
    SharedProj -.->|"imported by"| PreloaderCore
    SharedProj -.->|"imported by"| UnityMono
    SharedProj -.->|"imported by"| UnityMonoPreloader
    SharedProj -.->|"imported by"| UnityIL2CPP
    
    NetSharedProj -.->|"imported by"| NETFrameworkLauncher
    NetSharedProj -.->|"imported by"| NETCoreCLR
```

Sources: [BepInEx.sln:1-171]()

## Core Projects

The core projects contain platform-agnostic functionality shared across all BepInEx implementations.

### BepInEx.Core

The `BepInEx.Core` project is the foundation of the BepInEx framework. It provides the core plugin system, logging infrastructure, configuration management, and dependency resolution logic that all runtime implementations use.

**Key Characteristics:**
- **Target Frameworks:** `net35` and `netstandard2.0` for maximum compatibility [BepInEx.Core/BepInEx.Core.csproj:4]()
- **Primary Dependencies:**
  - `HarmonyX` (2.10.2) - Runtime method patching [BepInEx.Core/BepInEx.Core.csproj:11]()
  - `MonoMod.Utils` (22.7.31.1) - Assembly manipulation utilities [BepInEx.Core/BepInEx.Core.csproj:13]()
  - `SemanticVersioning` (2.0.2) - Version parsing and comparison [BepInEx.Core/BepInEx.Core.csproj:12]()
- **Location:** [BepInEx.Core/]()

Sources: [BepInEx.Core/BepInEx.Core.csproj:1-29]()

### BepInEx.Preloader.Core

The `BepInEx.Preloader.Core` project handles initialization logic that runs before the main application code. This includes assembly patching, environment setup, and coordination between native injection points and the core framework.

**Key Characteristics:**
- **Target Frameworks:** `net35` and `netstandard2.0` [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:4]()
- **Primary Dependencies:**
  - References `BepInEx.Core` [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:7]()
  - `HarmonyX` (2.10.2) [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:11]()
  - `MonoMod.RuntimeDetour` (22.7.31.1) - Runtime IL manipulation [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:12]()
  - `MonoMod.Utils` (22.7.31.1) [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:13]()
- **Location:** [BepInEx.Preloader.Core/]()

Sources: [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:1-15]()

## Runtime-Specific Projects

Runtime-specific projects implement the platform bindings and entry points for different target environments. Each runtime target consists of one or more projects that adapt the core framework to the specific platform requirements.

```mermaid
graph LR
    subgraph "Unity Mono Target"
        UMPreloader["BepInEx.Unity.Mono.Preloader"]
        UMRuntime["BepInEx.Unity.Mono"]
        UMCommon["BepInEx.Unity.Common"]
    end
    
    subgraph "Unity IL2CPP Target"
        UIL2CPP["BepInEx.Unity.IL2CPP"]
        UIL2CPPCommon["BepInEx.Unity.Common"]
    end
    
    subgraph ".NET Framework Target"
        NETFWLauncher["BepInEx.NET.Framework.Launcher"]
        NETCommon1["BepInEx.NET.Common"]
    end
    
    subgraph ".NET CoreCLR Target"
        NETCoreCLRRuntime["BepInEx.NET.CoreCLR"]
        NETCommon2["BepInEx.NET.Common"]
    end
    
    UMPreloader --> PreloaderCore["BepInEx.Preloader.Core"]
    UMRuntime --> Core["BepInEx.Core"]
    UMRuntime --> UMCommon
    
    UIL2CPP --> PreloaderCore
    UIL2CPP --> Core
    UIL2CPP --> UIL2CPPCommon
    
    NETFWLauncher --> PreloaderCore
    NETFWLauncher --> Core
    NETFWLauncher --> NETCommon1
    
    NETCoreCLRRuntime --> PreloaderCore
    NETCoreCLRRuntime --> Core
    NETCoreCLRRuntime --> NETCommon2
    
    PreloaderCore --> Core
```

Sources: [BepInEx.sln:6-171]()

### Unity Runtime Projects

**BepInEx.Unity.Mono** and **BepInEx.Unity.Mono.Preloader**

The Unity Mono target consists of two projects:
- `BepInEx.Unity.Mono.Preloader` - Doorstop entry point and initialization for Unity Mono games [BepInEx.sln:10-11]()
- `BepInEx.Unity.Mono` - MonoBehaviour-based plugin infrastructure and Unity-specific APIs [BepInEx.sln:8-9]()

These projects target `net35` and `netstandard2.0` to support older Unity versions.

Location: [Runtimes/Unity/BepInEx.Unity.Mono/](), [Runtimes/Unity/BepInEx.Unity.Mono.Preloader/]()

**BepInEx.Unity.IL2CPP**

The Unity IL2CPP target is a single project that handles the complex IL2CPP interop pipeline. It targets `net6.0` because it requires modern .NET runtime features for the interop generation and native bridging. [BepInEx.sln:20-21]()

Location: [Runtimes/Unity/BepInEx.Unity.IL2CPP/]()

**BepInEx.Unity.Common**

Shared utilities and common code for both Unity Mono and Unity IL2CPP implementations. This reduces duplication between the two Unity runtime targets. [BepInEx.sln:40-41]()

Location: [Runtimes/Unity/BepInEx.Unity.Common/]()

Sources: [BepInEx.sln:8-11](), [BepInEx.sln:20-21](), [BepInEx.sln:40-41]()

### .NET Runtime Projects

**BepInEx.NET.Framework.Launcher**

A standalone executable that launches .NET Framework applications (targeting `net40` and `net452`) and injects BepInEx before the main application runs. This project uses a launcher-based approach since .NET Framework applications don't have an equivalent to Unity's Doorstop. [BepInEx.sln:16-17]()

Location: [Runtimes/NET/BepInEx.NET.Framework.Launcher/]()

**BepInEx.NET.CoreCLR**

Provides BepInEx support for modern .NET Core and .NET 5+ applications, targeting `netcoreapp3.1` and `net6.0`. [BepInEx.sln:29-30]()

Location: [Runtimes/NET/BepInEx.NET.CoreCLR/]()

**BepInEx.NET.Common**

Shared code for .NET Framework and .NET CoreCLR implementations, reducing duplication between the two .NET runtime targets. [BepInEx.sln:27-28]()

Location: [Runtimes/NET/BepInEx.NET.Common/]()

Sources: [BepInEx.sln:16-17](), [BepInEx.sln:27-32]()

## Shared Projects

BepInEx uses MSBuild Shared Projects (`.shproj`) to share code across multiple projects without creating a separate assembly. This allows compile-time code sharing while maintaining flexibility for each runtime target.

### BepInEx.Shared

The `BepInEx.Shared` project contains common utility code, constants, and helper classes used across core and runtime projects. The shared project items (`.projitems` file) are imported into multiple projects.

**Imported By:**
- `BepInEx.Core` [BepInEx.sln:63]()
- `BepInEx.Preloader.Core` [BepInEx.sln:59]()
- `BepInEx.Unity.Mono` [BepInEx.sln:66]()
- `BepInEx.Unity.Mono.Preloader` [BepInEx.sln:65]()
- `BepInEx.Unity.IL2CPP` [BepInEx.sln:60]()

Sources: [BepInEx.sln:56-66]()

### BepInEx.NET.Shared

Contains .NET-specific shared code for the .NET Framework and .NET CoreCLR implementations. [BepInEx.sln:31-32]()

**Imported By:**
- `BepInEx.NET.Framework.Launcher` [BepInEx.sln:61-62]()
- `BepInEx.NET.CoreCLR` [BepInEx.sln:57-58]()

Sources: [BepInEx.sln:31-32](), [BepInEx.sln:57-58](), [BepInEx.sln:61-62]()

## Solution Folders and Organization

The Visual Studio solution uses solution folders to organize projects logically. These folders don't correspond to physical directories but provide visual grouping in IDEs.

| Solution Folder | Contents | Purpose |
|----------------|----------|---------|
| **Unity** | `BepInEx.Unity.Mono`, `BepInEx.Unity.Mono.Preloader`, `BepInEx.Unity.IL2CPP`, `BepInEx.Unity.Common` | All Unity-related runtime implementations |
| **Unity → Mono** | `BepInEx.Unity.Mono`, `BepInEx.Unity.Mono.Preloader` | Unity Mono-specific projects |
| **Unity → IL2CPP** | `BepInEx.Unity.IL2CPP` | Unity IL2CPP-specific project |
| **Unity → Doorstop** | Configuration files for Doorstop | Doorstop injection configurations |
| **NET** | `BepInEx.NET.Framework.Launcher`, `BepInEx.NET.Common`, `BepInEx.NET.CoreCLR`, `BepInEx.NET.Shared` | All .NET-related runtime implementations |
| **Shared** | `Directory.Build.props` | Shared configuration |
| **Markdown** | `README.md` | Documentation files |

Sources: [BepInEx.sln:14-50](), [BepInEx.sln:154-166]()

## Project Dependencies

The following diagram shows the dependency relationships between major projects:

```mermaid
graph TB
    BepInExCore["BepInEx.Core<br/>(net35, netstandard2.0)"]
    PreloaderCore["BepInEx.Preloader.Core<br/>(net35, netstandard2.0)"]
    
    UnityMono["BepInEx.Unity.Mono<br/>(net35, netstandard2.0)"]
    UnityMonoPreloader["BepInEx.Unity.Mono.Preloader<br/>(net35, netstandard2.0)"]
    UnityIL2CPP["BepInEx.Unity.IL2CPP<br/>(net6.0)"]
    UnityCommon["BepInEx.Unity.Common<br/>(net35, netstandard2.0)"]
    
    NETFramework["BepInEx.NET.Framework.Launcher<br/>(net40, net452)"]
    NETCoreCLR["BepInEx.NET.CoreCLR<br/>(netcoreapp3.1, net6.0)"]
    NETCommon["BepInEx.NET.Common<br/>(net35, netstandard2.0)"]
    
    PreloaderCore -->|"ProjectReference"| BepInExCore
    
    UnityMonoPreloader -->|"ProjectReference"| PreloaderCore
    UnityMono -->|"ProjectReference"| BepInExCore
    UnityMono -->|"ProjectReference"| UnityCommon
    
    UnityIL2CPP -->|"ProjectReference"| PreloaderCore
    UnityIL2CPP -->|"ProjectReference"| BepInExCore
    UnityIL2CPP -->|"ProjectReference"| UnityCommon
    
    NETFramework -->|"ProjectReference"| PreloaderCore
    NETFramework -->|"ProjectReference"| BepInExCore
    NETFramework -->|"ProjectReference"| NETCommon
    
    NETCoreCLR -->|"ProjectReference"| PreloaderCore
    NETCoreCLR -->|"ProjectReference"| BepInExCore
    NETCoreCLR -->|"ProjectReference"| NETCommon
    
    BepInExCore -.->|"PackageReference"| HarmonyX["HarmonyX 2.10.2"]
    BepInExCore -.->|"PackageReference"| MonoModUtils["MonoMod.Utils 22.7.31.1"]
    BepInExCore -.->|"PackageReference"| SemanticVer["SemanticVersioning 2.0.2"]
    
    PreloaderCore -.->|"PackageReference"| HarmonyX2["HarmonyX 2.10.2"]
    PreloaderCore -.->|"PackageReference"| MonoModRT["MonoMod.RuntimeDetour 22.7.31.1"]
    
    UnityCommon -.->|"PackageReference"| AssetRipperPrimitives["AssetRipper.Primitives 3.2.0"]
    UnityCommon -.->|"PackageReference"| MonoModUtils2["MonoMod.Utils 22.7.31.1"]
```

Sources: [BepInEx.Core/BepInEx.Core.csproj:1-29](), [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:1-15](), [BepInEx.sln:1-171](), [Runtimes/Unity/BepInEx.Unity.Common/BepInEx.Unity.Common.csproj:1-14]()

## Build Configuration

The solution uses a shared `Directory.Build.props` file to configure common MSBuild properties across all projects. This ensures consistent versioning, output paths, and compiler settings.

**Build Configurations:**
- **Debug** - Development builds with full debugging information [BepInEx.sln:69]()
- **Release** - Optimized builds for distribution [BepInEx.sln:72]()
- **Release_Unity** - Release builds specifically for Unity targets [BepInEx.sln:71]()
- **Release_NetFramework** - Release builds specifically for .NET Framework targets [BepInEx.sln:70]()

Sources: [BepInEx.sln:68-72]()

## Build System

The `build/Build.csproj` project contains the Cake Frosting build automation scripts. This project orchestrates the complete build process including compilation, dependency downloading, packaging, and distribution. [BepInEx.sln:52-53]()

Location: [build/Build.csproj]()

For detailed information on the build system, see [Build System Architecture](#6.1.1).

Sources: [BepInEx.sln:52-53]()

## Target Framework Matrix

The following table summarizes the target frameworks used by each project:

| Project | Target Frameworks | Reason |
|---------|------------------|--------|
| `BepInEx.Core` | `net35`, `netstandard2.0` | Maximum compatibility with old Unity and .NET Framework games [BepInEx.Core/BepInEx.Core.csproj:4]() |
| `BepInEx.Preloader.Core` | `net35`, `netstandard2.0` | Maximum compatibility with old Unity and .NET Framework games [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:4]() |
| `BepInEx.Unity.Mono` | `net35`, `netstandard2.0` | Unity Mono games often use older .NET versions |
| `BepInEx.Unity.Mono.Preloader` | `net35`, `netstandard2.0` | Unity Mono games often use older .NET versions |
| `BepInEx.Unity.IL2CPP` | `net6.0` | Requires modern .NET for IL2CPP interop generation |
| `BepInEx.Unity.Common` | `net35`, `netstandard2.0` | Shared code for Unity runtimes [Runtimes/Unity/BepInEx.Unity.Common/BepInEx.Unity.Common.csproj:5]() |
| `BepInEx.NET.Framework.Launcher` | `net40`, `net452` | Targets .NET Framework games |
| `BepInEx.NET.CoreCLR` | `netcoreapp3.1`, `net6.0` | Targets modern .NET Core/.NET 5+ games |
| `BepInEx.NET.Common` | `net35`, `netstandard2.0` | Shared code for .NET runtimes |

Sources: [BepInEx.Core/BepInEx.Core.csproj:4](), [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj:4](), [Runtimes/Unity/BepInEx.Unity.Common/BepInEx.Unity.Common.csproj:5]()

## Physical Directory Structure

While the solution file provides logical organization, the physical directory structure on disk is organized as follows:

```
BepInEx/
├── BepInEx.Core/                    # Core framework project
├── BepInEx.Preloader.Core/          # Preloader core project
├── BepInEx.Shared/                  # Shared project items
├── Runtimes/
│   ├── Unity/
│   │   ├── BepInEx.Unity.Mono/
│   │   ├── BepInEx.Unity.Mono.Preloader/
│   │   ├── BepInEx.Unity.IL2CPP/
│   │   ├── BepInEx.Unity.Common/
│   │   └── Doorstop/                # Doorstop config files
│   └── NET/
│       ├── BepInEx.NET.Framework.Launcher/
│       ├── BepInEx.NET.CoreCLR/
│       ├── BepInEx.NET.Common/
│       └── BepInEx.NET.Shared/
├── build/                           # Build system (Cake Frosting)
├── Directory.Build.props            # Shared MSBuild properties
├── BepInEx.sln                      # Visual Studio solution
└── README.md                        # Documentation
```

Sources: [BepInEx.sln:1-171]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Core/BepInEx.Core.csproj](BepInEx.Core/BepInEx.Core.csproj)
- [BepInEx.Core/Bootstrap/TypeLoader.cs](BepInEx.Core/Bootstrap/TypeLoader.cs)
- [BepInEx.Core/Utility.cs](BepInEx.Core/Utility.cs)
- [BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj](BepInEx.Preloader.Core/BepInEx.Preloader.Core.csproj)
- [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs](BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs)
- [README.md](README.md)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.AsmToCecilConverter.cs)
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs](Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs)
- [nuget.config](nuget.config)

</details>



This page defines key terms, jargon, abbreviations, and domain-specific concepts used within the BepInEx codebase. It provides technical definitions, data flow explanations, and direct pointers to relevant code entities.

## BepInEx

BepInEx (Bepis Injector Extensible) is a plugin and modding framework designed for Unity Mono, IL2CPP, and .NET framework games. It provides a layered architecture for injecting code, loading plugins, and modifying game behavior.
Sources: [README.md:5-15]()

## Doorstop

Doorstop is an external component used by BepInEx (primarily for Unity Mono games) to inject the BepInEx preloader into the target game process. It acts as an early execution entry point, ensuring that BepInEx code runs before the game's main executable initializes.
Sources: [README.md:60]()

## Chainloader

The Chainloader is a core component responsible for discovering, loading, and managing BepInEx plugins. It handles plugin metadata parsing, dependency resolution, and the instantiation of plugins. The `BaseChainloader<TPlugin>` class provides the foundational logic for this pipeline.
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:15-20]()

### Chainloader Plugin Discovery and Loading

The Chainloader discovers plugins by scanning specified directories for assemblies. It uses `TypeLoader.FindPluginTypes` to identify types that inherit from the plugin base type and have the `BepInPlugin` attribute.

```mermaid
graph TD
    A["BaseChainloader.Initialize"] --> B{"Plugin Directories Exist?"};
    B -- Yes --> C["Scan PluginPath"];
    C --> D["TypeLoader.FindPluginTypes"];
    D --> E{"Assembly Filter (HasBepinPlugins)"};
    E -- Yes --> F["Parse PluginInfo (ToPluginInfo)"];
    F --> G{"Plugin Metadata Valid?"};
    G -- Yes --> H["Add Plugin to Plugins Dictionary"];
    H --> I["Resolve Plugin Dependencies"];
    I --> J["Load Plugins in Topological Order"];
    J --> K["Instantiate Plugin"];
    K --> L["Trigger PluginLoaded Event"];
    L --> M["Trigger Finished Event"];
```
**Diagram: Chainloader Plugin Discovery and Loading Flow**
Sources:
- [BepInEx.Core/Bootstrap/BaseChainloader.cs:139-161]()
- [BepInEx.Core/Bootstrap/TypeLoader.cs:128-184]()

## Preloader

The Preloader is an early-stage component of BepInEx that initializes the environment, sets up logging, and performs assembly patching before the game's main code executes. It is crucial for modifying game assemblies or loading patcher plugins that need to run early in the application lifecycle.
Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:18-21]()

## IL2CPP

IL2CPP (Intermediate Language to C++ Converter) is a Unity technology that converts .NET Intermediate Language (IL) code into C++ code, which is compiled into native machine code. This improves performance and provides code obfuscation, but makes traditional reflection and patching more challenging. BepInEx provides dedicated support via runtime integration and interop generation.
Sources: [README.md:15]()

## Interop Assemblies (IL2CPP)

For IL2CPP games, BepInEx generates "interop assemblies" (also known as unhollowed assemblies). These are managed .NET assemblies that act as wrappers or proxies for the native C++ types and methods generated by IL2CPP, allowing managed BepInEx plugins to interact with the game's native IL2CPP codebase. The `Il2CppInteropManager` handles their generation and management.
Sources: [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:48-55]()

### IL2CPP Interop Assembly Generation Flow

```mermaid
graph TD
    A["Game Start"] --> B["Il2CppInteropManager.Initialize"];
    B --> C{"Check for Existing Interop Assemblies"};
    C -- No / Outdated --> D["Download Unity Base Libraries"];
    D --> E["Load GameAssembly.dll and global-metadata.dat"];
    E --> F["Cpp2IlApi.Initialize"];
    F --> G["Il2CppInterop.Generator.Generator.Generate"];
    G --> H["Save Generated Interop Assemblies"];
    H --> I["Load Interop Assemblies"];
    I --> J["BepInEx Chainloader Starts"];
    C -- Yes / Up-to-date --> J;
```
**Diagram: IL2CPP Interop Assembly Generation**
Sources:
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:47-113]()
- [Runtimes/Unity/BepInEx.Unity.IL2CPP/Il2CppInteropManager.cs:121-123]()

## Patcher Plugin

A Patcher Plugin is a special type of BepInEx plugin that runs during the preloader stage. Its primary purpose is to modify game assemblies *before* they are loaded by the Common Language Runtime (CLR). Patcher plugins typically use tools like Mono.Cecil to manipulate assembly IL code. The `AssemblyPatcher` class manages their discovery and execution.
Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:18-21]()

### Patcher Plugin Discovery and Execution

```mermaid
graph TD
    A["Preloader Initialization"] --> B["AssemblyPatcher.AddPatchersFromDirectory"];
    B --> C["TypeLoader.FindPluginTypes"];
    C --> D{"Assembly Filter (HasPatcherPlugins)"};
    D -- Yes --> E["Parse PatcherPluginMetadata (ToPatcherPlugin)"];
    E --> F["Load Patcher Plugin Assembly"];
    F --> G["Instantiate BasePatcher"];
    G --> H["Add to PatcherContext.PatcherPlugins"];
    H --> I["AssemblyPatcher.PatchAndLoad"];
    I --> J["Iterate through PatcherContext.PatcherPlugins"];
    J --> K["Call BasePatcher.Patch method"];
    K --> L["Apply IL modifications"];
    L --> M["Load Modified Assembly"];
```
**Diagram: Patcher Plugin Workflow**
Sources:
- [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:131-161]()
- [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:66-114]()

## Detour

A detour, in the context of BepInEx, refers to the technique of redirecting the execution flow of a method to a custom target method. This is typically achieved using hooking libraries like HarmonyX or MonoMod. Detours are fundamental for modifying existing game logic without directly altering the original assembly files on disk.
Sources: [README.md:61-62]()

## Mono.Cecil

Mono.Cecil is a library used by BepInEx for reading, writing, and modifying .NET assemblies. It operates at the Intermediate Language (IL) level, allowing for runtime code manipulation. It is extensively used by `AssemblyPatcher` for pre-load modifications and by `TypeLoader` for metadata extraction.
Sources: [README.md:63]()

## HarmonyX

HarmonyX is a patching library, and a fork of Harmony, used by BepInEx to create and apply runtime patches (detours) to methods in loaded assemblies. It allows plugins to inject code before, after, or instead of original methods.
Sources: [README.md:61]()

## TypeLoader

The `TypeLoader` static class is responsible for scanning assemblies and extracting metadata about types, such as plugin information or patcher metadata. It uses Mono.Cecil to read assembly definitions and caches this metadata for faster startup times.
Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:50-52]()

### TypeLoader Assembly Scanning and Caching

```mermaid
graph TD
    A["TypeLoader.FindPluginTypes"] --> B["Get DLL files from Directory"];
    B --> C{"Read DLL as AssemblyDefinition"};
    C --> D["Calculate Assembly Hash"];
    D --> E{"Check Assembly Cache"};
    E -- Cache Hit & Hash Match --> F["Return Cached Items"];
    E -- Cache Miss / Hash Mismatch --> G["Apply Assembly Filter"];
    G -- Filter Passes --> H["Iterate through Types in Assembly"];
    H --> I["Apply Type Selector"];
    I --> J["Collect Matching Types"];
    J --> K["Store Results"];
    K --> L["Save Assembly Cache"];
    L --> M["Return Results"];
```
**Diagram: TypeLoader Assembly Scanning and Caching**
Sources:
- [BepInEx.Core/Bootstrap/TypeLoader.cs:128-184]()
- [BepInEx.Core/Bootstrap/TypeLoader.cs:68-71]()

## ICacheable

The `ICacheable` interface defines a contract for objects that can be serialized to and deserialized from a binary format. This is used by `TypeLoader` to cache plugin and patcher metadata to speed up subsequent launches.
Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:17-30]()

## BepInPlugin

`BepInPlugin` is an attribute used to mark a class as a BepInEx plugin and provide essential metadata such as a unique GUID, a human-readable name, and a version string. This attribute is required for the Chainloader to discover and identify plugins.
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:44-45]()

## BepInProcess

`BepInProcess` is an attribute used to specify which game processes a plugin is intended to run on. This allows plugins to be selectively loaded based on the executable name of the target application.
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:72]()

## BepInDependency

`BepInDependency` is an attribute used to declare dependencies on other BepInEx plugins. It allows specifying required plugins, optional plugins, and version ranges, which the Chainloader uses to resolve loading order and handle conflicts.
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:72]()

## BepInIncompatibility

`BepInIncompatibility` is an attribute used to declare incompatibilities with other BepInEx plugins. If a plugin marked with this attribute is loaded alongside an incompatible plugin, the Chainloader logs a warning or prevents loading.
Sources: [BepInEx.Core/Bootstrap/BaseChainloader.cs:73]()

## Topological Sort

Topological sort is an algorithm implemented in `Utility.TopologicalSort` to order plugins based on their dependency graphs. It ensures all dependencies of a plugin are loaded prior to the plugin itself and detects cyclic dependencies.
Sources: [BepInEx.Core/Utility.cs:128-171]()