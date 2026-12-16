<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · extra page IL2CPP Runtime Integration · fetched 2026-11-16 -->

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

