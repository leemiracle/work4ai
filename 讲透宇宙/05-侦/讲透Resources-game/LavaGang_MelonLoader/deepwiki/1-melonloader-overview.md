<!-- source: DeepWiki mcp.deepwiki.com · repo LavaGang/MelonLoader · page 1 MelonLoader Overview · fetched 2026-11-16 -->

# MelonLoader Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj](Dependencies/CompatibilityLayers/Demeo/Demeo.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj](Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs](Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs)
- [Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs](Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs)
- [Dependencies/MelonStartScreen/MelonStartScreen.csproj](Dependencies/MelonStartScreen/MelonStartScreen.csproj)
- [Dependencies/MelonStartScreen/ProgressParser.cs](Dependencies/MelonStartScreen/ProgressParser.cs)
- [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj](Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj)
- [Dependencies/SupportModules/Mono/Mono.csproj](Dependencies/SupportModules/Mono/Mono.csproj)
- [MelonLoader/InternalUtils/UnityInformationHandler.cs](MelonLoader/InternalUtils/UnityInformationHandler.cs)
- [MelonLoader/MelonLaunchOptions.cs](MelonLoader/MelonLaunchOptions.cs)
- [MelonLoader/MelonLoader.csproj](MelonLoader/MelonLoader.csproj)
- [MelonLoader/MelonUtils.cs](MelonLoader/MelonUtils.cs)
- [README.md](README.md)

</details>



MelonLoader is the world's first universal mod loader for Unity games, compatible with both IL2CPP and Mono backends. It provides a framework for loading, organizing, and executing mods while offering an extensive API for mod developers.

This page explains the purpose, architecture, and core components of MelonLoader. For installation instructions, see [Installation Guide](#1.1). For using MelonLoader from the command line, see [Command Line Options](#1.2).

## Core Architecture

MelonLoader uses a modular design to support different Unity backends and provide a unified interface for mod developers. The system operates through several key components that work together to load and manage mods.

```mermaid
flowchart TD
    A["Game Executable"] --> B["Proxy DLL (version.dll)"]
    B --> C["Bootstrap"]
    C --> D["MelonLoader Core"]
    
    subgraph "Core Components"
        D --> E["Assembly Resolution"]
        D --> F["Mod Loading"]
        D --> G["Compatibility Layers"]
        D --> H["Events System"]
        D --> I["Preferences System"]
    end
    
    subgraph "Platform-Specific"
        D --> J{"Game Type"}
        J -->|"Mono"| K["Mono Support Module"]
        J -->|"IL2CPP"| L["IL2CPP Support Module"]
        L --> M["IL2CPP Assembly Generator"]
    end
    
    subgraph "User Content"
        F --> N["Plugins"]
        F --> O["Mods"]
    end
    
    D --> P["MelonStartScreen"]
```

**MelonLoader Architecture**

Sources: [MelonLoader/MelonLoader.csproj:1-68](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:1-46](), [Dependencies/SupportModules/Mono/Mono.csproj:1-23](), [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj:1-21](), [Dependencies/MelonStartScreen/MelonStartScreen.csproj:1-24]()

### Bootstrap Process

When a Unity game loads, MelonLoader is injected through a proxy DLL (by default `version.dll`). This proxy bootstraps the MelonLoader core, which then initializes all the required components. The bootstrap sets up the environment, configures paths, and prepares the game for mod loading.

```mermaid
sequenceDiagram
    participant Game as "Game Executable"
    participant Proxy as "Proxy DLL"
    participant Bootstrap as "Bootstrap.dll"
    participant Core as "MelonLoader.dll"
    
    Game->>Proxy: Load DLL
    Proxy->>Bootstrap: Initialize
    Bootstrap->>Bootstrap: Setup environment
    Bootstrap->>Core: Load and initialize
    Core->>Core: Configure paths
    Core->>Core: Setup logging
    Core->>Core: Initialize core systems
    Core->>Game: Return control with hooks in place
```

**Bootstrap Sequence**

Sources: [README.md:94-122](), [MelonLoader/MelonUtils.cs:31-54]()

### Directory Structure

MelonLoader creates a specific directory structure in the game's installation folder:

| Directory | Description |
|-----------|-------------|
| `MelonLoader/` | Contains MelonLoader core files |
| `MelonLoader/Logs/` | Contains log files |
| `MelonLoader/Dependencies/` | Contains dependencies like IL2CPP support |
| `Plugins/` | Contains plugin mods (loaded before the game) |
| `Mods/` | Contains regular mods (loaded after game initialization) |
| `UserData/` | Contains mod settings and preferences |
| `UserLibs/` | Contains user-provided libraries for mods |

Sources: [README.md:26-34](), [MelonLoader/MelonUtils.cs:31-54]()

## Mod Loading System

MelonLoader differentiates between two types of mods:

1. **Plugins**: Loaded earlier in the game's lifecycle, intended for core functionality
2. **Mods**: Standard mods that modify or extend game features

The mod loading process follows a specific sequence to ensure dependencies are correctly resolved.

```mermaid
flowchart TD
    A["Core.Initialize"] --> B["MelonHandler Setup"]
    B --> C["MelonFolderHandler.ScanForFolders"]
    C --> D["Load UserLibs"]
    D --> E["Load Plugins"]
    E --> F["PreSetup/Start Support Module"]
    F --> G["Load Mods"]
    
    subgraph "Per Melon Processing"
        H["MelonAssembly.LoadMelons"] --> I["Extract Melon Attributes"]
        I --> J["Create Melon Instances"]
        J --> K["MelonBase.Register"]
        K --> L["Compatibility Checks"]
        L --> M["OnEarlyInitializeMelon"]
        M --> N["Subscribe to Events"]
    end
    
    G --> H
```

**Mod Loading Flow**

Sources: [MelonLoader/MelonUtils.cs:48]()

### Melon Types

MelonLoader uses a base class called `MelonBase` from which both `MelonPlugin` and `MelonMod` derive. These classes define the entry points and lifecycle hooks for mods.

```mermaid
classDiagram
    class MelonBase {
        +Info: MelonInfo
        +Games: MelonGameAttribute[]
        +Priority: int
        +Location: string
        +OnInitializeMelon()
        +OnDeinitializeMelon()
    }
    
    class MelonPlugin {
        +OnPreModsLoaded()
        +OnApplicationStarted()
    }
    
    class MelonMod {
        +OnSceneWasLoaded()
        +OnSceneWasInitialized()
        +OnSceneWasUnloaded()
        +OnUpdate()
        +OnLateUpdate()
        +OnFixedUpdate()
        +OnGUI()
    }
    
    MelonBase <|-- MelonPlugin
    MelonBase <|-- MelonMod
```

**Melon Class Hierarchy**

Sources: [README.md:50-53]()

## Event System

MelonLoader's event system enables mods to react to different stages of the game's lifecycle. These events are managed through the `MelonEvents` class which provides a subscription model.

```mermaid
classDiagram
    class MelonEventBase~T~ {
        +Subscribe(T action, int priority, bool unsubscribeOnFirstInvocation)
        +Unsubscribe(T action)
        +Invoke(Action~T~ delegateInvoker)
    }
    
    class MelonEvent {
        +Subscribe(Action action)
        +Unsubscribe(Action action)
        +Invoke()
    }
    
    class MelonEvent~T~ {
        +Subscribe(Action~T~ action)
        +Unsubscribe(Action~T~ action)
        +Invoke(T arg)
    }
    
    class MelonEvents {
        +OnPreInitialization
        +OnApplicationStart
        +OnApplicationLateStart
        +OnSceneWasLoaded
        +OnSceneWasInitialized
        +OnSceneWasUnloaded
        +OnApplicationQuit
    }
    
    MelonEventBase~T~ <|-- MelonEvent
    MelonEventBase~T~ <|-- MelonEvent~T~
    MelonEvents -- MelonEvent : contains
    MelonEvents -- MelonEvent~T~ : contains
```

**Event System Architecture**

Key events include:
- `OnApplicationStart`: Called when the game has started
- `OnSceneWasLoaded`: Called when a new scene is loaded
- `OnUpdate`: Called every frame
- `OnApplicationQuit`: Called when the game is closing

Sources: [CHANGELOG.md:235-251]()

## Preferences System

MelonLoader includes a preferences system that allows mods to save and load settings. This system uses TOML files to store configuration data.

```mermaid
flowchart TD
    A["MelonPreferences"] --> B["MelonPreferences_Category"]
    B --> C["MelonPreferences_Entry"]
    
    subgraph "File Management"
        D["File.cs"]
        E["IO/Watcher.cs"]
        F["TomlMapper.cs"]
    end
    
    A --> D
    D --> E
    D --> F
    
    C --> G["ValueValidator"]
    G --> H["ValueRange"]
```

**Preferences System**

The preferences system hierarchically organizes settings by category and entry, allowing mods to store and retrieve values of various types.

Sources: [MelonLoader/MelonLoader.csproj:40](), [CHANGELOG.md:376-394]()

## Platform Support

MelonLoader supports both major Unity runtime backends: Mono and IL2CPP. This is a key feature that allows it to work with virtually any Unity game.

### Mono Support

For games using the Mono backend, MelonLoader hooks directly into the .NET runtime and provides a simpler integration as the game's assemblies are already in .NET format.

### IL2CPP Support

For games using IL2CPP (IL To C++), MelonLoader employs a sophisticated assembly generation pipeline to create C# representations of the game's code from the compiled C++ binaries.

```mermaid
flowchart TD
    A["Il2CppAssemblyGenerator.Run"] --> B{"Check if regeneration needed"}
    B -->|"No changes"| C["Skip generation"]
    B -->|"Changes detected"| D["Setup packages"]
    
    D --> E["Setup Cpp2IL"]
    D --> F["Setup Il2CppInterop"]
    D --> G["Setup UnityDependencies"]
    D --> H["Setup DeobfuscationMap"]
    
    E & F & G & H --> I["Execute Cpp2IL"]
    I --> J["Execute Il2CppInterop"]
    J --> K["Move generated assemblies"]
    K --> L["Clean up old files"]
    L --> M["Update configuration"]
```

**IL2CPP Assembly Generation Pipeline**

Sources: [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj:1-21](), [Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs:1-142](), [Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs:1-24]()

## Compatibility Layers

MelonLoader uses compatibility layers to handle differences between games and Unity versions. These layers provide specific fixes and adjustments for certain games to ensure MelonLoader works correctly.

```mermaid
flowchart LR
    A["MelonLoader Core"] --> B["MelonCompatibilityLayer"]
    B --> C{"Game Analysis"}
    
    C --> D["Game Name"]
    C --> E["Game Developer"]
    C --> F["Unity Backend"]
    
    D & E & F --> G["Identify Compatible Layers"]
    
    G --> H["Load Compatibility Modules"]
    
    subgraph "Example Layers"
        I["IPA Compatibility"]
        J["Il2CppUnityTls"]
        K["EOS"]
        L["Demeo"]
    end
    
    H --> I & J & K & L
```

**Compatibility Layer System**

Sources: [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj:1-14](), [CHANGELOG.md:102-102](), [CHANGELOG.md:176-177]()

## Visual Feedback and Customization

MelonLoader provides visual feedback during the loading process, especially for IL2CPP games where assembly generation can take time.

### Start Screen

The MelonStartScreen component displays loading progress and customizable visuals while the mod loader initializes.

```mermaid
flowchart TD
    A["MelonStartScreen"] --> B["LoadingScreen"]
    B --> C["ProgressParser"]
    C --> D["Step Progress Tracking"]
    
    B --> E["UI Components"]
    E --> F["Background"]
    E --> G["Progress Bar"]
    E --> H["Logo"]
    E --> I["Text Elements"]
    
    B --> J["Theme System"]
    J --> K["Customizable Colors"]
    J --> L["Custom Images"]
```

**Start Screen System**

Sources: [Dependencies/MelonStartScreen/MelonStartScreen.csproj:1-24](), [Dependencies/MelonStartScreen/ProgressParser.cs:1-365]()

### Loader Configuration

MelonLoader can be configured through a configuration file located at `./UserData/Loader.cfg`. This file allows users to modify various aspects of MelonLoader's behavior.

| Category | Setting | Description |
|----------|---------|-------------|
| loader | disable | Disables MelonLoader entirely |
| loader | debug_mode | Enables debug mode for extra logging |
| loader | force_quit | Forces game process to quit when closing |
| loader | disable_start_screen | Disables the MelonLoader start screen |
| console | hide_warnings | Hides warning messages |
| console | hide_console | Hides the console window |
| console | console_on_top | Forces console to stay on top |
| logs | max_logs | Sets maximum number of log files |
| unityengine | force_regeneration | Forces IL2CPP assemblies to regenerate |

Sources: [README.md:125-175](), [MelonLoader/MelonLaunchOptions.cs:1-206]()

## Game Information Handling

MelonLoader extracts and uses information about the Unity game it's loaded into, such as the game name, developer, and Unity version.

```mermaid
flowchart TD
    A["UnityInformationHandler.Setup"] --> B["Read Game Info"]
    B --> C{"Information found?"}
    C -->|"Yes"| D["Store Game Info"]
    C -->|"No"| E["Read Game Info Fallback"]
    
    A --> F["Check Unity Version"]
    F --> G{"Version found?"}
    G -->|"Yes"| H["Store Version"]
    G -->|"No"| I["Read Version Fallback"]
    
    D & H --> J["Log Game Information"]
```

**Game Information Extraction Process**

Sources: [MelonLoader/InternalUtils/UnityInformationHandler.cs:1-252]()

## Conclusion

MelonLoader provides a robust and flexible framework for modding Unity games, with support for both Mono and IL2CPP backends. Its modular architecture and comprehensive event system make it accessible to mod developers while ensuring compatibility across a wide range of games.

For information on developing mods using MelonLoader, see [Creating Mods](#3.1). For details on MelonLoader's architecture, see [Architecture](#2).

---

