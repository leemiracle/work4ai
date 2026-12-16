<!-- source: DeepWiki mcp.deepwiki.com · repo deathmarine/Luyten · page 7 Configuration · fetched 2026-11-16 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/us/deathmarine/luyten/ConfigSaver.java](src/us/deathmarine/luyten/ConfigSaver.java)
- [src/us/deathmarine/luyten/LuytenPreferences.java](src/us/deathmarine/luyten/LuytenPreferences.java)

</details>



This page provides a comprehensive overview of Luyten's configuration system, detailing how user preferences and decompiler settings are managed, stored, and retrieved. For information about specific decompiler settings, see [Decompiler Settings](#5.2).

## Overview

Luyten's configuration system manages various aspects of the application, including decompiler behavior, UI preferences, and window positioning. The system uses Java's Preferences API to persist settings between application sessions, storing them in platform-specific locations (Windows registry, macOS plist files, or appropriate Linux locations).

```mermaid
flowchart TD
    subgraph "Configuration System"
        ConfigSaver["ConfigSaver"]
        LuytenPreferences["LuytenPreferences"]
        WindowPosition["WindowPosition"]
        DecompilerSettings["DecompilerSettings"]
        
        ConfigSaver -->|manages| LuytenPreferences
        ConfigSaver -->|manages| WindowPosition
        ConfigSaver -->|manages| DecompilerSettings
    end
    
    subgraph "Storage Backend"
        JavaPrefs["Java Preferences API"]
    end
    
    ConfigSaver -->|persists to/loads from| JavaPrefs
    
    subgraph "Application Components"
        UI["User Interface"]
        Decompiler["Decompilation Process"]
    end
    
    LuytenPreferences -->|configures| UI
    DecompilerSettings -->|configures| Decompiler
    WindowPosition -->|configures| UI
```

**Diagram: Configuration System Overview**

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:1-223]()

## Configuration Components

Luyten's configuration system consists of three main components, all managed by the `ConfigSaver` class:

1. **Decompiler Settings** - Control how Java bytecode is decompiled
2. **Window Positions** - Store the size and location of application windows
3. **Luyten Preferences** - Manage application-specific settings like themes and UI behavior

```mermaid
classDiagram
    ConfigSaver "1" --> "1" DecompilerSettings : manages
    ConfigSaver "1" --> "2" WindowPosition : manages
    ConfigSaver "1" --> "1" LuytenPreferences : manages
    
    class ConfigSaver {
        -DecompilerSettings decompilerSettings
        -WindowPosition mainWindowPosition
        -WindowPosition findWindowPosition
        -LuytenPreferences luytenPreferences
        +getLoadedInstance()
        -loadConfig()
        +saveConfig()
        +getDecompilerSettings()
        +getMainWindowPosition()
        +getFindWindowPosition()
        +getLuytenPreferences()
    }
    
    class DecompilerSettings {
        +flattenSwitchBlocks
        +forceExplicitImports
        +showSyntheticMembers
        +excludeNestedTypes
        +forceExplicitTypeArguments
        +retainRedundantCasts
        +includeErrorDiagnostics
        +unicodeOutputEnabled
        +language
    }
    
    class WindowPosition {
        +isFullScreen
        +windowWidth
        +windowHeight
        +windowX
        +windowY
    }
    
    class LuytenPreferences {
        +themeXml
        +fileOpenCurrentDirectory
        +fileSaveCurrentDirectory
        +font_size
        +isPackageExplorerStyle
        +isFilterOutInnerClassEntries
        +isSingleClickOpenEnabled
        +isExitByEscEnabled
    }
```

**Diagram: Configuration Class Structure**

Sources: 
- [src/us/deathmarine/luyten/ConfigSaver.java:11-223]()
- [src/us/deathmarine/luyten/LuytenPreferences.java:10-87]()

## Singleton Configuration Pattern

Luyten uses a singleton pattern for its configuration management to ensure that all parts of the application use the same configuration instance.

### Implementation

The `ConfigSaver` class implements a thread-safe singleton pattern:

1. Private constructor prevents direct instantiation
2. Static `getLoadedInstance()` method provides access to the single instance
3. Double-checked locking pattern ensures thread safety

```mermaid
sequenceDiagram
    participant Application as "Application Component"
    participant ConfigSaver as "ConfigSaver"
    participant JavaPrefs as "Java Preferences API"
    
    Application->>ConfigSaver: getLoadedInstance()
    alt First call
        ConfigSaver->>ConfigSaver: new ConfigSaver()
        ConfigSaver->>ConfigSaver: loadConfig()
        ConfigSaver->>JavaPrefs: Read preferences
        JavaPrefs-->>ConfigSaver: Return stored values
    else Subsequent calls
        ConfigSaver-->>Application: Return existing instance
    end
    Application->>ConfigSaver: getDecompilerSettings()/getLuytenPreferences()/etc.
    ConfigSaver-->>Application: Return requested configuration
```

**Diagram: Configuration Loading Sequence**

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:36-54](), [src/us/deathmarine/luyten/ConfigSaver.java:59-97]()

## Configuration Persistence

Luyten persists configuration using the Java Preferences API, which handles platform-specific storage:

- Windows: Registry under `HKEY_CURRENT_USER/Software/JavaSoft/Prefs/us/deathmarine/luyten`
- macOS: Property list files in user's preferences directory
- Linux: Typically in `~/.java/.userPrefs`

### Saving and Loading Process

The configuration system uses reflection to dynamically handle the `LuytenPreferences` fields, making it extensible for future preferences:

1. **Loading**: Reads values from Java Preferences API and populates configuration objects
2. **Saving**: Iterates through configuration objects and writes values to Java Preferences API

Sources: 
- [src/us/deathmarine/luyten/ConfigSaver.java:135-157]()
- [src/us/deathmarine/luyten/ConfigSaver.java:109-133]()
- [src/us/deathmarine/luyten/ConfigSaver.java:168-186]()

## Decompiler Settings

The `ConfigSaver` manages Procyon decompiler settings that control the output of the decompilation process. These include:

| Setting | Description | Default |
|---------|-------------|---------|
| flattenSwitchBlocks | Simplifies switch statement structure | false |
| forceExplicitImports | Always use explicit import statements | false |
| showSyntheticMembers | Show compiler-generated members | false |
| excludeNestedTypes | Exclude nested type declarations | false |
| forceExplicitTypeArguments | Always use explicit type arguments | false |
| retainRedundantCasts | Keep casts that aren't necessary | false |
| includeErrorDiagnostics | Include error diagnostic information | false |
| unicodeOutputEnabled | Enable Unicode output | false |
| language | Decompilation output language | Java |

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:13-21](), [src/us/deathmarine/luyten/ConfigSaver.java:73-89]()

## Luyten Preferences

The `LuytenPreferences` class manages application-specific settings that control UI behavior and appearance:

| Preference | Description | Default |
|------------|-------------|---------|
| themeXml | Theme file for syntax highlighting | "eclipse.xml" |
| fileOpenCurrentDirectory | Last directory used for opening files | "" |
| fileSaveCurrentDirectory | Last directory used for saving files | "" |
| font_size | Font size for code display | 10 |
| isPackageExplorerStyle | Use package explorer style navigation | true |
| isFilterOutInnerClassEntries | Hide inner class entries in navigation | true |
| isSingleClickOpenEnabled | Open files with single click | true |
| isExitByEscEnabled | Exit application with Escape key | false |

Sources: [src/us/deathmarine/luyten/LuytenPreferences.java:14-22]()

## Window Position Management

Luyten tracks window positions for both the main window and find dialog to restore them between sessions:

| Position Property | Description |
|-------------------|-------------|
| isFullScreen | Whether the window is in full-screen mode |
| windowWidth | Width of the window |
| windowHeight | Height of the window |
| windowX | X-coordinate of the window position |
| windowY | Y-coordinate of the window position |

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:23-29](), [src/us/deathmarine/luyten/ConfigSaver.java:99-107](), [src/us/deathmarine/luyten/ConfigSaver.java:159-165]()

## Configuration Access Pattern

Application components access configuration through a consistent pattern:

```mermaid
sequenceDiagram
    participant Component as "Application Component"
    participant ConfigSaver as "ConfigSaver"
    
    Component->>ConfigSaver: getLoadedInstance()
    ConfigSaver-->>Component: Return singleton instance
    Component->>ConfigSaver: getLuytenPreferences()
    ConfigSaver-->>Component: Return LuytenPreferences
    Component->>ConfigSaver: getDecompilerSettings()
    ConfigSaver-->>Component: Return DecompilerSettings
    
    Note over Component,ConfigSaver: After updating settings
    
    Component->>ConfigSaver: saveConfig()
    ConfigSaver->>JavaPrefs: Store changes
```

**Diagram: Configuration Access Pattern**

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:44-54](), [src/us/deathmarine/luyten/ConfigSaver.java:135-157]()

## Implementation Details

### Reflection-Based Preference Handling

The `ConfigSaver` uses Java reflection to dynamically handle `LuytenPreferences` properties, making it easy to add new preferences without modifying the saving/loading code:

1. Iterates through all non-static fields in `LuytenPreferences`
2. Uses field name as the preference key
3. Handles different data types (String, boolean, int) appropriately
4. Gets default values from a newly instantiated `LuytenPreferences` object

This approach simplifies maintenance and extension of preferences.

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:109-133](), [src/us/deathmarine/luyten/ConfigSaver.java:168-186](), [src/us/deathmarine/luyten/LuytenPreferences.java:3-9]()

## Relationship with Other System Components

The configuration system interacts with several other components of Luyten:

```mermaid
flowchart TD
    subgraph "Configuration System"
        ConfigSaver["ConfigSaver"]
        LuytenPreferences["LuytenPreferences"]
        DecompilerSettings["DecompilerSettings"]
    end
    
    subgraph "UI Components"
        MainWindow["MainWindow"]
        OpenFile["OpenFile"]
        MainMenuBar["MainMenuBar"]
    end
    
    subgraph "Decompilation"
        Model["Model"]
        Procyon["Procyon Decompiler"]
    end
    
    ConfigSaver -->|provides settings to| MainWindow
    ConfigSaver -->|provides preferences to| MainMenuBar
    LuytenPreferences -->|configures| OpenFile
    DecompilerSettings -->|configures| Model
    Model -->|uses| Procyon
```

**Diagram: Configuration Integration with System Components**

Sources: [src/us/deathmarine/luyten/ConfigSaver.java:208-222]()

---

