<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · page 2 Getting Started · fetched 2026-11-16 -->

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

