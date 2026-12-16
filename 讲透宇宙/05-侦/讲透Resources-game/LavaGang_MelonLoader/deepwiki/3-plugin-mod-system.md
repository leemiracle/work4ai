<!-- source: DeepWiki mcp.deepwiki.com · repo LavaGang/MelonLoader · page 3 Plugin & Mod System · fetched 2026-11-16 -->

# Plugin & Mod System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs](MelonLoader/Attributes/MelonAdditionalCreditsAttribute.cs)
- [MelonLoader/Core.cs](MelonLoader/Core.cs)
- [MelonLoader/InternalUtils/BootstrapInterop.cs](MelonLoader/InternalUtils/BootstrapInterop.cs)
- [MelonLoader/MelonEvents.cs](MelonLoader/MelonEvents.cs)
- [MelonLoader/Melons/Events/MelonAction.cs](MelonLoader/Melons/Events/MelonAction.cs)
- [MelonLoader/Melons/Events/MelonEvent.cs](MelonLoader/Melons/Events/MelonEvent.cs)
- [MelonLoader/Melons/Melon.cs](MelonLoader/Melons/Melon.cs)
- [MelonLoader/Melons/MelonAssembly.cs](MelonLoader/Melons/MelonAssembly.cs)
- [MelonLoader/Melons/MelonBase.cs](MelonLoader/Melons/MelonBase.cs)
- [MelonLoader/Melons/MelonFolderHandler.cs](MelonLoader/Melons/MelonFolderHandler.cs)
- [MelonLoader/Melons/MelonHandler.cs](MelonLoader/Melons/MelonHandler.cs)
- [MelonLoader/Melons/MelonMod.cs](MelonLoader/Melons/MelonMod.cs)
- [MelonLoader/Melons/MelonPlugin.cs](MelonLoader/Melons/MelonPlugin.cs)
- [MelonLoader/Melons/MelonPreprocessor.cs](MelonLoader/Melons/MelonPreprocessor.cs)
- [MelonLoader/Melons/MelonTypeBase.cs](MelonLoader/Melons/MelonTypeBase.cs)
- [MelonLoader/Utils/MelonLogger.cs](MelonLoader/Utils/MelonLogger.cs)

</details>



## Introduction

The Plugin & Mod System is the core of MelonLoader's extensibility architecture, providing a structured way to load and manage user-created code that extends or modifies Unity games. This system distinguishes between two primary types of extensions:

- **Plugins**: Load early in the bootstrap process and can extend MelonLoader's functionality
- **Mods**: Load after plugins and focus on modifying game content and behavior

This page explains the architecture, loading process, lifecycle, and integration points of MelonLoader's Plugin & Mod system. For information on how to create your own mods, see [Creating Mods](#3.1). For details on the events system that mods can hook into, see [Events System](#3.2).

## Architecture Overview

MelonLoader uses a hierarchical class structure for its Plugin & Mod system, with both types deriving from a common base.

```mermaid
classDiagram
    direction TB
    
    class MelonBase {
        +Info: MelonInfoAttribute
        +MelonAssembly: MelonAssembly
        +LoggerInstance: MelonLogger.Instance
        +HarmonyInstance: Harmony
        +Register()
        +OnInitializeMelon()
        +OnDeinitializeMelon()
        +OnEarlyInitializeMelon()
        +OnLateInitializeMelon()
    }
    
    class MelonTypeBase~T~ {
        +static TypeName: string
        +static RegisteredMelons: ReadOnlyCollection~T~
    }
    
    class MelonPlugin {
        +OnPreInitialization()
        +OnApplicationEarlyStart()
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
    
    MelonBase <|-- MelonTypeBase~T~
    MelonTypeBase~T~ <|-- MelonPlugin
    MelonTypeBase~T~ <|-- MelonMod
```

Sources: [MelonLoader/Melons/MelonBase.cs:16-686](), [MelonLoader/Melons/MelonTypeBase.cs:1-43](), [MelonLoader/Melons/MelonPlugin.cs:1-103](), [MelonLoader/Melons/MelonMod.cs:1-108]()

The diagram shows the inheritance hierarchy of MelonLoader's mod system. All mods and plugins derive from `MelonBase`, which provides common functionality such as registration, lifecycle hooks, and access to utilities like logging and Harmony patching.

## Loading Process

MelonLoader loads mods and plugins in a carefully structured sequence to ensure dependencies are satisfied and components initialize in the correct order.

```mermaid
flowchart TB
    A["Core.Initialize()"] --> B["MelonFolderHandler.ScanForFolders()"]
    B --> C["Load UserLibs"]
    C --> D["Load Plugins"]
    D --> E["Start Support Module"]
    E --> F["Load Mods"]
    
    subgraph "For Each Melon Assembly"
    G["Load Assembly Definition"] --> H["Extract Melon Attributes"]
    H --> I["Create Melon Instance"]
    I --> J["Register Melon"]
    J --> K["Check Compatibility"]
    K --> L["Setup Event Subscriptions"]
    end
    
    F --> G
```

Sources: [MelonLoader/Core.cs:119-120](), [MelonLoader/Core.cs:146-147](), [MelonLoader/Melons/MelonFolderHandler.cs:11-188](), [MelonLoader/Melons/MelonAssembly.cs:163-310]()

### Folder Structure and Scanning

MelonLoader scans specific directories to identify and load mods and plugins:

1. **UserLibs Directory**: For shared libraries used by multiple mods/plugins
2. **Plugins Directory**: For plugins that need to load early
3. **Mods Directory**: For mods that modify game behavior

MelonLoader also supports nested folder structures with manifests, allowing for more complex mod packaging.

```mermaid
flowchart LR
    A["MelonEnvironment Base Directory"] --> B["UserLibs/"]
    A --> C["Plugins/"]
    A --> D["Mods/"]
    
    C --> E["Plugin1/"]
    C --> F["Plugin2.dll"]
    
    D --> G["Mod1/"]
    D --> H["Mod2.dll"]
    
    E --> I["manifest.json"]
    E --> J["Plugin1.dll"]
    
    G --> K["manifest.json"]
    G --> L["Mod1.dll"]
    G --> M["UserLibs/"]
    
    M --> N["Mod1Dependency.dll"]
```

Sources: [MelonLoader/Melons/MelonFolderHandler.cs:23-187]()

## Melon Registration and Lifecycle

When a mod or plugin is loaded, it goes through several steps from discovery to full operation.

```mermaid
sequenceDiagram
    participant ML as MelonLoader Core
    participant MA as MelonAssembly
    participant MB as MelonBase
    
    ML->>MA: LoadMelonAssembly(path)
    MA->>MA: Extract Attributes
    MA->>MB: Create Instance
    MB->>MB: Register()
    MB->>MB: OnEarlyInitializeMelon()
    MB->>ML: Add to RegisteredMelons
    
    Note over MB: After Game Initialization
    ML->>MB: OnInitializeMelon()
    
    Note over MB: After First Unity 'Start' Messages
    ML->>MB: OnLateInitializeMelon()
    
    Note over MB: During Game Operation
    ML->>MB: Various Callbacks (OnUpdate, etc.)
    
    Note over MB: Application Quit
    ML->>MB: OnDeinitializeMelon()
```

Sources: [MelonLoader/Melons/MelonBase.cs:376-435](), [MelonLoader/Melons/MelonAssembly.cs:216-307]()

### Registration Process

The registration process involves:

1. **Assembly Loading**: Loading the DLL and extracting metadata
2. **Attribute Processing**: Reading MelonLoader-specific attributes that define the mod's properties
3. **Instance Creation**: Creating an instance of the Melon class
4. **Compatibility Checking**: Verifying compatibility with the game and MelonLoader version
5. **Event Registration**: Subscribing to appropriate lifecycle events

This is handled by the `MelonBase.Register()` method [MelonLoader/Melons/MelonBase.cs:376-435]()

### Compatibility Checks

MelonLoader provides extensive compatibility checking to ensure mods work with the intended:

- Game (name and developer)
- Game version
- Process name
- Platform (Windows, Linux)
- Domain (Mono, IL2CPP)
- MelonLoader version
- MelonLoader build hash

These checks are performed during registration and can prevent incompatible mods from loading, reducing crashes and unexpected behavior.

Sources: [MelonLoader/Melons/MelonBase.cs:276-371]()

## Plugin vs. Mod: Key Differences

Plugins and mods serve different purposes and have different lifecycle events available to them.

| Aspect | MelonPlugin | MelonMod |
|--------|-------------|----------|
| **Loading Time** | Early (before mods) | After plugins and support module |
| **Primary Purpose** | Extend MelonLoader functionality | Modify game content/behavior |
| **Harmony Patching** | Early (MelonHarmonyEarlyInit) | Regular (MelonHarmonyInit) |
| **Unique Callbacks** | OnPreInitialization<br>OnApplicationEarlyStart<br>OnPreModsLoaded<br>OnApplicationStarted | OnSceneWasLoaded<br>OnSceneWasInitialized<br>OnSceneWasUnloaded |
| **Intended Use** | Framework extensions, tools for modders | Game content modifications |

Sources: [MelonLoader/Melons/MelonPlugin.cs:7-102](), [MelonLoader/Melons/MelonMod.cs:7-107]()

## Event System Integration

MelonLoader provides a sophisticated event system that both plugins and mods can subscribe to. These events correspond to various points in the Unity lifecycle.

```mermaid
flowchart TB
    subgraph "MelonLoader Startup"
        A["OnPreInitialization"] --> B["OnApplicationEarlyStart"]
        B --> C["OnPreModsLoaded"]
        C --> D["OnPreSupportModule"]
        D --> E["OnApplicationStart"]
        E --> F["OnApplicationLateStart"]
    end
    
    subgraph "Game Runtime"
        G["OnUpdate"]
        H["OnFixedUpdate"]
        I["OnLateUpdate"]
        J["OnGUI"]
        K["OnSceneWasLoaded"]
        L["OnSceneWasInitialized"]
        M["OnSceneWasUnloaded"]
    end
    
    subgraph "Game Shutdown"
        N["OnApplicationQuit"]
        O["OnApplicationDefiniteQuit"]
    end
    
    F --> G
    F --> H
    F --> I
    F --> J
    F --> K
    F --> L
    F --> M
    
    G --> N
    N --> O
```

Sources: [MelonLoader/MelonEvents.cs:1-100](), [MelonLoader/Melons/Events/MelonEvent.cs:1-248]()

### Subscription Model

MelonLoader's event system uses a priority-based subscription model that allows melons to:

1. Subscribe to events with a specific priority (affecting execution order)
2. Unsubscribe from events when no longer needed
3. Set up one-time event handlers
4. Automatically unsubscribe when a melon is unregistered

The system also provides error handling to prevent one mod's exception from affecting others.

Sources: [MelonLoader/Melons/Events/MelonEvent.cs:28-57](), [MelonLoader/Melons/Events/MelonAction.cs:1-37]()

## Loading Process In Detail

The following diagram illustrates the specific steps that occur during the loading of plugins and mods:

```mermaid
flowchart TB
    A["Core.Initialize()"] --> B1["MelonFolderHandler.ScanForFolders()"]
    B1 --> B2["Identify UserLibs, Plugins, Mods Directories"]
    B2 --> C["Load UserLibs (MelonFolderHandler.LoadMelons)"]
    C --> D["Load Plugins (MelonFolderHandler.LoadMelons)"]
    D --> E1["PreProcessFolder - Find DLLs"]
    E1 --> E2["MelonAssembly.LoadMelonAssembly()"]
    E2 --> E3["Extract Melon Attributes"]
    E3 --> E4["Create Melon Instances"]
    E4 --> F["MelonBase.RegisterSorted() - Order by dependencies & priority"]
    F --> G["Plugin.Register() for each plugin"]
    G --> H["OnPreInitialization Event"]
    H --> I["OnApplicationEarlyStart Event"]
    I --> J["Load Mods (Same process as plugins)"]
    J --> K["Support Module Setup"]
    K --> L["OnApplicationStart Event"]
    L --> M["OnInitializeMelon() for each melon"]
    M --> N["OnApplicationLateStart Event"]
    N --> O["OnLateInitializeMelon() for each melon"]
```

Sources: [MelonLoader/Core.cs:117-164](), [MelonLoader/Melons/MelonFolderHandler.cs:47-91](), [MelonLoader/Melons/MelonBase.cs:376-467]()

## Identifying and Managing Mods

Mods and plugins are identified using attributes attached to their assemblies:

```csharp
// Example assembly attributes for a mod
[assembly: MelonInfo(typeof(MyNamespace.MyMod), "My Cool Mod", "1.0.0", "Author Name")]
[assembly: MelonGame("Game Developer", "Game Name")]
```

These attributes provide information used for:
- Display in logs and UI
- Compatibility checking
- Dependency resolution
- Priority determination

MelonLoader extracts these attributes during the loading process using reflection.

Sources: [MelonLoader/Melons/MelonAssembly.cs:238-283]()

## Advanced Features

### Harmony Integration

Both plugins and mods have automatic access to a Harmony instance for patching game methods:

1. **Plugins**: Harmony patches are applied during `MelonHarmonyEarlyInit`
2. **Mods**: Harmony patches are applied during `MelonHarmonyInit`

By default, MelonLoader calls `HarmonyInstance.PatchAll()` automatically, but this can be disabled with the `[HarmonyDontPatchAll]` attribute.

Sources: [MelonLoader/Melons/MelonPlugin.cs:41-52](), [MelonLoader/Melons/MelonMod.cs:37-41]()

### Dependency Management

MelonLoader supports sorting mods and plugins based on dependencies:

```mermaid
flowchart LR
    A["Find all melons"] --> B["Build dependency graph"]
    B --> C["Perform topological sort"]
    C --> D["Sort by priority"]
    D --> E["Register in order"]
```

This ensures that mods load in the correct order, with dependencies loaded before the mods that require them.

Sources: [MelonLoader/Melons/MelonBase.cs:62-78]()

### Logger Integration

Each melon automatically gets its own logger instance that prefixes console output with the melon's name and uses the melon's designated color:

```
[MyMod] This is a log message
[AnotherMod] This is a message from a different mod
```

This helps users identify which mod is generating specific log messages.

Sources: [MelonLoader/Utils/MelonLogger.cs:160-237]()

## Melon States and Lifecycle

Throughout its lifecycle, a melon transitions through several states:

1. **Loading**: Assembly is loaded from disk
2. **Initialization**: Melon instance is created and registered
3. **Running**: Melon receives callbacks during game operation
4. **Unloading**: Melon is unregistered (when game quits or manually)

Each state has associated callbacks that melons can override to perform operations at the appropriate time.

```mermaid
stateDiagram-v2
    [*] --> Loading
    Loading --> Initialization: MelonAssembly.LoadMelonAssembly()
    Initialization --> Running: Register()
    Running --> Unloading: Unregister()
    Unloading --> [*]
    
    state Loading {
        [*] --> ExtractAttributes: From assembly
        ExtractAttributes --> CreateInstance
    }
    
    state Initialization {
        [*] --> OnEarlyInitializeMelon
        OnEarlyInitializeMelon --> RegisterEvents
        RegisterEvents --> PrintInfo
    }
    
    state Running {
        [*] --> OnInitializeMelon: After app start
        OnInitializeMelon --> OnLateInitializeMelon: After Unity Start messages
        OnLateInitializeMelon --> ReceiveEvents: Regular callbacks
    }
    
    state Unloading {
        [*] --> OnDeinitializeMelon
        OnDeinitializeMelon --> UnpatchHarmony
        UnpatchHarmony --> UnsubscribeEvents
    }
```

Sources: [MelonLoader/Melons/MelonBase.cs:253-273](), [MelonLoader/Melons/MelonBase.cs:376-552]()

## Conclusion

MelonLoader's plugin and mod system provides a robust framework for extending and modifying Unity games. The clear separation between plugins (which extend MelonLoader) and mods (which modify games) allows for a clean architecture while providing powerful capabilities to mod developers.

The comprehensive lifecycle events, automatic Harmony integration, dependency management, and compatibility checking make MelonLoader a sophisticated and user-friendly modding platform for Unity games.

---

