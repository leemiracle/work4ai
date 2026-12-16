<!-- source: DeepWiki mcp.deepwiki.com · repo LavaGang/MelonLoader · page 4 Platform Support · fetched 2026-11-16 -->

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj](Dependencies/CompatibilityLayers/Demeo/Demeo.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj](Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj)
- [Dependencies/MelonStartScreen/MelonStartScreen.csproj](Dependencies/MelonStartScreen/MelonStartScreen.csproj)
- [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj](Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj)
- [Dependencies/SupportModules/Mono/Mono.csproj](Dependencies/SupportModules/Mono/Mono.csproj)
- [MelonLoader.sln](MelonLoader.sln)
- [MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs](MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs)
- [MelonLoader/MelonLoader.csproj](MelonLoader/MelonLoader.csproj)
- [MelonLoader/Pastel/Pastel.cs](MelonLoader/Pastel/Pastel.cs)
- [MelonLoader/Utils/NativeLibrary.cs](MelonLoader/Utils/NativeLibrary.cs)

</details>



This document provides an overview of MelonLoader's platform support capabilities, including its compatibility with different Unity backends (Mono and IL2CPP) and operating systems (Windows and Linux). For details about IL2CPP-specific features, see [IL2CPP Support](#4.1), and for information about compatibility layers, see [Compatibility Layers](#4.2).

## Supported Platforms

MelonLoader is designed to work with Unity games across multiple platforms and runtimes. The following table summarizes current platform support:

| Platform | Support Status | Notes |
|----------|---------------|-------|
| Windows (Mono) | Full Support | Stable and well-tested |
| Windows (IL2CPP) | Full Support | Requires assembly generation |
| Linux (Mono) | Full Support | Added in v0.6.0 |
| Linux (IL2CPP) | Full Support | Added in v0.6.0 |
| macOS | Limited Support | May work via Unix compatibility |

Sources: [CHANGELOG.md:202-213]()

## Unity Backend Architecture

MelonLoader employs a modular architecture to support both Mono and IL2CPP Unity backends through dedicated support modules. These modules handle backend-specific functionality and bridge the gap between the different runtime environments.

```mermaid
flowchart TD
    subgraph "MelonLoader Core"
        A["MelonLoader.dll"]
    end

    subgraph "Backend Support"
        B["Mono Support Module"]
        C["IL2CPP Support Module"]
    end

    subgraph "Platform-Specific Components"
        D["NativeLibrary Loading"]
        E["IL2CPP Assembly Generator"]
    end

    A --- B
    A --- C
    C --- E
    B --- D
    C --- D
```

Sources: [MelonLoader.sln:23-32](), [Dependencies/SupportModules/Mono/Mono.csproj:1-22](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:1-45]()

### Mono Support

Mono support is the traditional Unity runtime environment, using .NET Framework. MelonLoader provides dedicated support for Mono games through the Mono Support Module.

Key features:
- Targeted at .NET Framework 3.5
- Direct integration with Unity's Mono runtime
- No need for special assembly generation steps
- Uses Unity's standard reflection systems

Sources: [Dependencies/SupportModules/Mono/Mono.csproj:1-22]()

### IL2CPP Support

IL2CPP (Intermediate Language to C++) is Unity's newer approach that converts .NET assemblies to C++ for better performance and platform compatibility. Supporting IL2CPP games requires additional steps due to the loss of reflection capabilities.

Key features:
- Targeted at .NET 6
- Requires generation of managed assemblies from IL2CPP data
- Uses IL2CppInterop (formerly Unhollower) for runtime type interoperability
- Updated to use CoreCLR (.NET 6) for IL2CPP games in v0.6.0

```mermaid
flowchart TD
    A["Game Executable (IL2CPP)"] --> B["MelonLoader Bootstrap"]
    B --> C["IL2CPP Support Module"]
    C --> D["IL2CPP Assembly Generator"]
    D --> E["Cpp2IL"]
    D --> F["IL2CppInterop"]
    E --> G["Decompiled IL2CPP Assemblies"]
    F --> H["Generated Interop Assemblies"]
    H --> I["Mods"]
```

Sources: [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj:1-21](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:1-45](), [CHANGELOG.md:202-205]()

## Operating System Support

### Windows Support

Windows is the primary platform for MelonLoader with full support for both Mono and IL2CPP games.

Features:
- Native library loading via Windows-specific APIs
- Console and UI integration specific to Windows
- Extensive compatibility testing and support

### Linux Support

Linux support was added in MelonLoader v0.6.0, providing cross-platform capabilities.

Features:
- Native library loading using Linux-specific methods
- Switched to .NET 6 CoreCLR for IL2CPP games
- Special handling for terminal and environment differences

```mermaid
flowchart LR
    subgraph "Platform-Specific Native Loading"
        A["NativeLibrary.cs"]
        
        subgraph "Windows"
            B["LoadLibrary()"]
            C["GetProcAddress()"]
        end
        
        subgraph "Linux"
            D["dlopen()"]
            E["dlsym()"]
        end
        
        A --> B & C
        A --> D & E
    end
```

Sources: [MelonLoader/Utils/NativeLibrary.cs:57-93](), [CHANGELOG.md:202-205]()

## Platform Detection and Runtime Adaptation

MelonLoader includes utilities to detect the current platform and Unity backend type at runtime, allowing for adaptive behavior in both the loader and mods.

### Platform Detection Methods

MelonLoader provides utility functions to determine:
- If the game is using IL2CPP (`MelonUtils.IsGameIl2Cpp()`)
- If running on Unix-based systems (`MelonUtils.IsUnix`)
- If running on macOS (`MelonUtils.IsMac`)

These methods are used throughout the codebase to adapt behavior to the current platform.

Sources: [MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs:40-42](), [MelonLoader/Pastel/Pastel.cs:114-118]()

## Support Module Architecture

Support Modules act as bridges between MelonLoader's core functionality and the specific Unity backend (Mono or IL2CPP). This modular approach allows MelonLoader to maintain consistent behavior across different platforms.

```mermaid
classDiagram
    class "MelonLoader Core" {
        +Initialize()
        +LoadMods()
    }
    
    class "Support Module Interface" {
        +Initialize()
        +PreStart()
        +Start()
    }
    
    class "Mono Support Module" {
        +Initialize()
        +PreStart()
        +Start()
        -LinkUnityFunctions()
    }
    
    class "IL2CPP Support Module" {
        +Initialize()
        +PreStart()
        +Start()
        -InitializeIL2CppInterop()
    }
    
    "MelonLoader Core" --> "Support Module Interface"
    "Support Module Interface" <|-- "Mono Support Module"
    "Support Module Interface" <|-- "IL2CPP Support Module"
```

Sources: [Dependencies/SupportModules/Mono/Mono.csproj:1-22](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:1-45]()

## Framework Targeting

MelonLoader uses different .NET Framework targets depending on the platform:

- For Mono support: .NET Framework 3.5
- For IL2CPP support: .NET 6

The main MelonLoader assembly targets both frameworks to support all game types:

```mermaid
flowchart TD
    A["MelonLoader.csproj"]
    B["net35 Target"]
    C["net6 Target"]
    D["Mono Games"]
    E["IL2CPP Games"]
    
    A --> B
    A --> C
    B --> D
    C --> E
```

Sources: [MelonLoader/MelonLoader.csproj:1-19](), [Dependencies/SupportModules/Mono/Mono.csproj:4](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:4]()

## Start Screen Support

MelonLoader includes a start screen component that works across platforms with special handling for different Unity versions and backends.

Key aspects:
- Adapts to both Mono and IL2CPP backends
- Special handling for different graphics APIs across platforms
- Multiple fallback methods for compatibility

Sources: [Dependencies/MelonStartScreen/MelonStartScreen.csproj:1-24](), [CHANGELOG.md:472-473]()

## Compatibility Layers

MelonLoader's compatibility layer system adapts to different games and platforms, loading appropriate compatibility modules based on game name, developer, and Unity backend.

```mermaid
flowchart TD
    A["MelonCompatibilityLayer.LoadModules()"]
    B["Check Game Layer"]
    C{"Is Game IL2CPP?"}
    
    subgraph "Layer Loading"
        D["Load Universal Layers"]
        E["Load Mono-Specific Layers"]
        F["Load IL2CPP-Specific Layers"]
    end
    
    A --> B
    B --> C
    C -->|No| E
    C -->|Yes| F
    B --> D
```

The compatibility layer system determines which compatibility modules to load based on:
1. Game name (e.g., "Demeo")
2. Game developer (e.g., "Stress_Level_Zero")
3. Unity backend (Mono or IL2CPP)

Sources: [MelonLoader/CompatibilityLayers/MelonCompatibilityLayer.cs:19-75](), [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj:1-14]()

## Platform-Specific Considerations

### Windows-Specific Features

- Console color support via Windows Console API
- Native library loading through Windows-specific functions

### Linux-Specific Features

- Library loading through `dlopen` and `dlsym`
- UTF-8 console encoding (added in v0.6.0)
- Terminal color handling via ANSI escape sequences

Sources: [MelonLoader/Utils/NativeLibrary.cs:57-93](), [CHANGELOG.md:202-206](), [CHANGELOG.md:59]()

## Summary

MelonLoader's platform support architecture enables it to work across different Unity backends and operating systems through:

1. Modular support modules for Mono and IL2CPP
2. Platform-specific native library loading
3. Framework targeting appropriate for each platform
4. Adaptive compatibility layers for specific games
5. Uniform API exposed to mods regardless of platform

This design allows MelonLoader to maintain consistent mod loading and execution behavior across diverse platforms while handling the technical differences internally.

---

