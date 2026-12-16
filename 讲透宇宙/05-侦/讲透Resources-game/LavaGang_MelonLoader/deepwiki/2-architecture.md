<!-- source: DeepWiki mcp.deepwiki.com · repo LavaGang/MelonLoader · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj](Dependencies/CompatibilityLayers/Demeo/Demeo.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj](Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj)
- [Dependencies/MelonStartScreen/MelonStartScreen.csproj](Dependencies/MelonStartScreen/MelonStartScreen.csproj)
- [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj](Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj)
- [Dependencies/SupportModules/Mono/Mono.csproj](Dependencies/SupportModules/Mono/Mono.csproj)
- [MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs](MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs)
- [MelonLoader/Core.cs](MelonLoader/Core.cs)
- [MelonLoader/InternalUtils/BootstrapInterop.cs](MelonLoader/InternalUtils/BootstrapInterop.cs)
- [MelonLoader/MelonLoader.csproj](MelonLoader/MelonLoader.csproj)
- [MelonLoader/Melons/MelonAssembly.cs](MelonLoader/Melons/MelonAssembly.cs)
- [MelonLoader/Melons/MelonBase.cs](MelonLoader/Melons/MelonBase.cs)
- [MelonLoader/Melons/MelonFolderHandler.cs](MelonLoader/Melons/MelonFolderHandler.cs)
- [MelonLoader/Melons/MelonHandler.cs](MelonLoader/Melons/MelonHandler.cs)
- [MelonLoader/Melons/MelonPreprocessor.cs](MelonLoader/Melons/MelonPreprocessor.cs)
- [MelonLoader/Properties/BuildInfo.cs](MelonLoader/Properties/BuildInfo.cs)
- [MelonLoader/Utils/MelonLogger.cs](MelonLoader/Utils/MelonLogger.cs)

</details>



This document provides a high-level overview of MelonLoader's architecture, explaining how the different components interact to enable modding in Unity games. For specific details about installing MelonLoader, see [MelonLoader Overview](#1), and for information about creating mods, see [Creating Mods](#3.1).

## Overview

MelonLoader is a universal mod loader for Unity games that supports both Mono and IL2Cpp backends. Its architecture is designed to be modular, flexible, and performant, allowing it to work across a wide range of Unity games regardless of their underlying technology.

```mermaid
graph TD
    A["Game Executable"] --> B["Proxy DLL"]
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
        J -->|"IL2Cpp"| L["IL2Cpp Support Module"]
        L --> M["IL2Cpp Assembly Generator"]
    end
    
    subgraph "User Content"
        F --> N["Plugins"]
        F --> O["Mods"]
    end
    
    D --- P["MelonStartScreen"]
```

Sources: 
- [MelonLoader/Core.cs:20-228]()
- [MelonLoader/MelonLoader.csproj:1-68]()

## Bootstrap Process

When a game starts, MelonLoader goes through a bootstrap process to initialize all necessary components:

1. The **Proxy DLL** intercepts the game startup by replacing a Unity engine DLL.
2. The **Bootstrap** loads the MelonLoader assemblies and starts the initialization process.
3. The **Core** component initializes the environment, sets up event handlers, and loads support modules.

```mermaid
sequenceDiagram
    participant G as "Game Executable"
    participant P as "Proxy DLL"
    participant B as "Bootstrap"
    participant C as "Core"
    participant S as "Support Module"
    
    G->>P: Load engine DLL
    P->>B: Initialize bootstrap
    B->>C: Initialize core
    C->>C: Load config & options
    C->>C: Setup utilities and fixes
    C->>C: Initialize compatibility layers
    C->>C: Scan for melon folders
    C->>C: Load UserLibs
    C->>C: Load plugins
    C->>C: Fire pre-initialization events
    C->>C: Initialize IL2Cpp generator (if needed)
    C->>C: Load mods
    C->>S: Setup support module
    S->>C: Register Unity callbacks
    C->>C: Fire application start events
```

Sources:
- [MelonLoader/Core.cs:26-164]()
- [MelonLoader/InternalUtils/BootstrapInterop.cs:77-107]()

## Core Components

### MelonAssembly and Melon Types

The mod system is built around the concept of "Melons" - plugins and mods that extend game functionality:

```mermaid
classDiagram
    class MelonAssembly {
        +Assembly Assembly
        +string Location
        +string Hash
        +LoadedMelons: ReadOnlyCollection~MelonBase~
        +LoadMelons()
        +UnregisterMelons()
    }
    
    class MelonBase {
        +MelonAssembly MelonAssembly
        +MelonInfoAttribute Info
        +int Priority
        +HarmonyInstance: HarmonyLib.Harmony
        +LoggerInstance: MelonLogger.Instance
        +Register()
        +Unregister()
        +OnInitializeMelon()
        +OnDeinitializeMelon()
    }
    
    class MelonPlugin {
        +OnPreModsLoaded()
        +OnApplicationStarted()
    }
    
    class MelonMod {
        +OnUpdate()
        +OnLateUpdate()
        +OnGUI()
        +OnSceneWasLoaded()
        +OnSceneWasInitialized()
        +OnSceneWasUnloaded()
        +OnFixedUpdate()
    }
    
    MelonBase <|-- MelonPlugin
    MelonBase <|-- MelonMod
    MelonAssembly "1" -- "*" MelonBase: contains
```

Sources:
- [MelonLoader/Melons/MelonAssembly.cs:16-311]()
- [MelonLoader/Melons/MelonBase.cs:14-685]()

### Mod Loading Process

MelonLoader follows a specific process to load mods in the correct order:

```mermaid
flowchart TD
    A["Core.Initialize()"] --> B["MelonFolderHandler.ScanForFolders()"]
    B --> C["Load UserLibs"]
    C --> D["Load Plugins"]
    D --> E["PreInitialization Events"]
    E --> F["Load Mods"]
    F --> G["Setup Support Module"]
    G --> H["Application Start Events"]
    
    subgraph "For Each Melon Assembly"
        I["MelonAssembly.LoadMelons()"] --> J["Extract Melon attributes"]
        J --> K["Create Melon instances"]
        K --> L["MelonBase.Register()"]
        L --> M["Compatibility checks"]
        M --> N["OnEarlyInitializeMelon()"]
        N --> O["Subscribe to events"]
    end
    
    F -.-> I
```

Sources:
- [MelonLoader/Core.cs:26-164]()
- [MelonLoader/Melons/MelonFolderHandler.cs:9-189]()
- [MelonLoader/Melons/MelonBase.cs:372-436]()

## Events System

MelonLoader uses an event system to notify mods about different stages in the game lifecycle:

```mermaid
classDiagram
    class MelonEventBase~T~ {
        +Subscribe(T action, int priority, bool unsubOnFirstInvocation)
        +Unsubscribe(T action)
        +Invoke()
        -List~MelonAction~ _actions
    }
    
    class MelonEvent {
        +Subscribe(Action action, int priority, bool unsubOnFirstInvocation)
        +Unsubscribe(Action action)
        +Invoke()
    }
    
    class MelonEvents {
        +OnPreInitialization: MelonEvent
        +OnApplicationStart: MelonEvent
        +OnApplicationLateStart: MelonEvent
        +OnSceneWasLoaded: MelonEvent~int~
        +OnSceneWasInitialized: MelonEvent~int~
        +OnSceneWasUnloaded: MelonEvent~int~
        +OnUpdate: MelonEvent
        +OnLateUpdate: MelonEvent
        +OnGUI: MelonEvent
        +OnApplicationQuit: MelonEvent
    }
    
    MelonEventBase~T~ <|-- MelonEvent
    MelonEvents -- MelonEvent : contains
```

The event system allows mods to hook into various parts of the game's lifecycle, from initialization to scene loading to regular update loops.

Sources:
- [MelonLoader/Melons/MelonBase.cs:18-29]()
- [MelonLoader/Melons/MelonBase.cs:462-504]()

## Platform Support

MelonLoader supports both Mono and IL2Cpp Unity backends through specialized support modules:

```mermaid
flowchart TD
    subgraph "Platform Support"
        A["MelonLoader Core"] --> B{"Game Type?"}
        B -->|"Mono"| C["Mono Support Module"]
        B -->|"IL2Cpp"| D["IL2Cpp Support Module"]
        
        D --> E["IL2Cpp Assembly Generator"]
        E --> F["Cpp2IL"]
        E --> G["IL2CppInterop"]
        
        C --> H["Unity Mono Interface"]
        D --> I["Unity IL2Cpp Interface"]
    end
    
    J["Unity Game"] --- B
```

### IL2Cpp Support

For IL2Cpp games, MelonLoader includes a sophisticated assembly generation system:

```mermaid
flowchart TD
    A["IL2CppAssemblyGenerator.Run()"] --> B{"Check if regeneration needed"}
    B -->|"No changes"| C["Skip generation"]
    B -->|"Changes detected"| D["Setup packages"]
    
    D --> E["Setup Cpp2IL"]
    D --> F["Setup IL2CppInterop"]
    D --> G["Setup UnityDependencies"]
    D --> H["Setup DeobfuscationMap"]
    
    E & F & G & H --> I["Execute Cpp2IL"]
    I --> J["Execute IL2CppInterop"]
    J --> K["Move generated assemblies"]
    K --> L["Update configuration"]
```

This process creates C# representations of the game's code, enabling mod development despite IL2Cpp's optimization.

Sources:
- [Dependencies/SupportModules/Mono/Mono.csproj:1-23]()
- [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:1-46]()
- [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj:1-21]()

## Compatibility Layers

MelonLoader includes a compatibility layer system to handle differences between games and Unity versions:

```mermaid
flowchart LR
    A["MelonLoader Core"] --> B["MelonCompatibilityLayer"]
    B --> C{"Game Analysis"}
    
    C --> D["Game Name"]
    C --> E["Game Developer"]
    C --> F["Unity Version"]
    C --> G["Backend Type"]
    
    D & E & F & G --> H["Identify Compatible Layers"]
    
    H --> I["Load Compatibility Modules"]
    
    I --> J["Game-specific fixes"]
    I --> K["Unity version fixes"]
    I --> L["Platform-specific fixes"]
```

These layers allow MelonLoader to work with different games and handle specific quirks or requirements. For example, the Demeo compatibility layer provides specific support for the VR game Demeo.

Sources:
- [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj:1-14]()

## Utility Systems

### Logger System

MelonLoader includes a robust logging system to help with debugging and information display:

```mermaid
classDiagram
    class MelonLogger {
        +DefaultMelonColor: Color
        +DefaultTextColor: Color
        +Msg(string txt)
        +Warning(string txt)
        +Error(string txt)
        +Error(string txt, Exception ex)
    }
    
    class Instance {
        +string Name
        +Color DrawingColor
        +Msg(string txt)
        +Warning(string txt)
        +Error(string txt)
    }
    
    MelonLogger --> Instance : creates
```

Each melon gets its own logger instance with customizable colors for easy identification in the console output.

Sources:
- [MelonLoader/Utils/MelonLogger.cs:9-350]()

### Preferences System

The preferences system allows mods to save and load settings:

```mermaid
graph TD
    A["MelonPreferences"] --> B["MelonPreferences_Category"]
    B --> C["MelonPreferences_Entry"]
    
    subgraph "File Management"
        D["File.cs"]
        E["IO/Watcher.cs"]
        F["TomlMapper.cs"]
    end
    
    A --- D
    D --- E
    D --- F
    
    C --- G["ValueValidator"]
    G --- H["ValueRange"]
```

Preferences are stored in TOML files, managed by the Tomlet library, allowing mods to easily persist settings between game sessions.

## Start Screen

MelonLoader includes a customizable start screen that displays when generating assemblies or loading mods:

```mermaid
graph TD
    A["MelonStartScreen"] --> B["Custom UI Elements"]
    A --> C["Animation System"]
    A --> D["Theme Support"]
    
    B --> E["Progress Bar"]
    B --> F["Logo Display"]
    B --> G["Version Text"]
    
    D --> H["Theme Selection"]
    D --> I["Custom Images"]
```

Sources:
- [Dependencies/MelonStartScreen/MelonStartScreen.csproj:1-24]()

## Integration with Unity

MelonLoader integrates with Unity through support modules that provide callbacks for various Unity events:

```mermaid
sequenceDiagram
    participant U as "Unity Game"
    participant S as "Support Module"
    participant M as "MelonEvents"
    participant P as "Plugins/Mods"
    
    U->>S: Start game
    S->>M: OnApplicationStart
    M->>P: Notify mods
    
    U->>S: Load scene
    S->>M: OnSceneWasLoaded
    M->>P: Notify mods
    
    U->>S: Initialize scene
    S->>M: OnSceneWasInitialized
    M->>P: Notify mods
    
    U->>S: Update frame
    S->>M: OnUpdate
    M->>P: Notify mods
    
    U->>S: Late update
    S->>M: OnLateUpdate
    M->>P: Notify mods
    
    U->>S: Fixed update
    S->>M: OnFixedUpdate
    M->>P: Notify mods
    
    U->>S: OnGUI
    S->>M: OnGUI
    M->>P: Notify mods
    
    U->>S: Unload scene
    S->>M: OnSceneWasUnloaded
    M->>P: Notify mods
    
    U->>S: Quit application
    S->>M: OnApplicationQuit
    M->>P: Notify mods
```

This integration allows mods to hook into the game's lifecycle and respond to various events.

## Summary

MelonLoader's architecture is designed to be modular and flexible, with separate components handling different aspects of the mod loading process. The core manages initialization and coordination, while support modules handle platform-specific functionality. The mod system, based around MelonBase, MelonPlugin, and MelonMod classes, provides a structured way for mods to interact with the game. Events and compatibility layers ensure that mods work across a wide range of Unity games and versions.

Understanding this architecture is essential for both mod developers and those looking to contribute to MelonLoader itself.

---

