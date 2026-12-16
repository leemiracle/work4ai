<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · page 4 Runtime Environments · fetched 2026-11-16 -->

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

