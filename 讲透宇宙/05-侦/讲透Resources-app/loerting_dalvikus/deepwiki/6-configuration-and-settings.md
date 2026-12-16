<!-- source: DeepWiki mcp.deepwiki.com · repo loerting/dalvikus · page 6 Configuration and Settings · fetched 2026-11-16 -->

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/FileSelector.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/FileSelector.kt)

</details>



The Configuration and Settings system manages persistent application preferences, user customization options, and tool configurations in Dalvikus. This system provides type-safe settings management with categorized organization and a Compose-based user interface for configuration modification.

For information about visual theming and styling configuration, see [Themes and Visual Styling](#6.2). For build-time configuration and dependency management, see [Build Configuration](#7.1).

## Settings Management Architecture

The settings system is built around a centralized configuration manager that coordinates persistent storage, type validation, and UI integration across the application.

### Core Settings Architecture

```mermaid
graph TB
    subgraph "Settings Management Core"
        DS["DalvikusSettings"]
        PS["PreferencesSettings"]
        PREFS["Java Preferences"]
    end
    
    subgraph "Setting Types"
        IS["IntSetting"]
        BS["BooleanSetting"]
        SS["StringSetting"]
        SOS["StringOptionSetting"] 
        FS["FileSetting"]
    end
    
    subgraph "Categories"
        GENERAL["SettingsCategory.GENERAL"]
        EDITOR["SettingsCategory.EDITOR"]
        SMALI["SettingsCategory.SMALI"]
        DECOMPILER["SettingsCategory.DECOMPILER"]
        SIGNING["SettingsCategory.SIGNING"]
    end
    
    subgraph "External Integration"
        ATL["AndroidToolsLocator"]
        OPCODES["Smali Opcodes"]
        JADX["JADX Library"]
        CFR["CFR Library"]
    end
    
    DS --> PS
    PS --> PREFS
    DS --> IS
    DS --> BS
    DS --> SS
    DS --> SOS
    DS --> FS
    
    IS --> GENERAL
    IS --> EDITOR
    IS --> SMALI
    BS --> GENERAL
    BS --> DECOMPILER
    SOS --> GENERAL
    SOS --> DECOMPILER
    FS --> SIGNING
    SS --> SIGNING
    
    DS --> ATL
    DS --> OPCODES
    DS --> JADX
    DS --> CFR
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:15-167](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:39-45]()

The `DalvikusSettings` class serves as the central configuration manager, implementing a settings list pattern where each setting is represented by a strongly-typed `Setting<T>` instance. The system uses the multiplatform-settings library via `PreferencesSettings` to provide cross-platform persistence backed by Java Preferences.

## Setting Types and Categories

Dalvikus implements five distinct setting types, each providing specialized validation and UI components for different data types.

### Setting Type Implementation

| Setting Type | Purpose | Validation | UI Component |
|-------------|---------|------------|--------------|
| `IntSetting` | Numeric values with bounds | Min/max constraints with step increments | Number field with +/- buttons |
| `BooleanSetting` | Binary configuration flags | None required | Switch toggle |
| `StringSetting` | Text input with pattern validation | Regex pattern matching | Text field with error display |
| `StringOptionSetting` | Selection from predefined options | Option key validation | Dropdown menu |
| `FileSetting` | File path configuration | File existence and extension checks | Path field with file picker |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:64-344]()

### Settings Categories and Configuration Options

```mermaid
graph LR
    subgraph "GENERAL Category"
        GPS["theme_palette_style<br/>PaletteStyle selection"]
        CFU["check_for_updates<br/>boolean flag"]
    end
    
    subgraph "EDITOR Category" 
        FS["font_size<br/>8-30sp range"]
        MFS["max_file_size<br/>0-1024kB limit"]
    end
    
    subgraph "SMALI Category"
        API["api_level<br/>1-34 range<br/>Opcodes.getDefault()"]
    end
    
    subgraph "DECOMPILER Category"
        DI["decompiler_implementation<br/>jadx/cfr/vineflower"]
        DV["decompiler_verbose<br/>boolean flag"]
    end
    
    subgraph "SIGNING Category"
        AP["adb_path<br/>Android ADB executable"]
        ZP["zipalign_path<br/>zipalign executable"]
        KF["keystore_file<br/>keystore/p12/pfx files"]
        KA["key_alias<br/>alphanumeric string"]
    end
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:21-113]()

The system organizes settings into five logical categories, each represented by `SettingsCategory` enum values with associated icons and localized names. The SIGNING category demonstrates integration with external Android development tools through automatic tool discovery via `AndroidToolsLocator`.

## Configuration Storage and Access

The settings system provides type-safe access patterns and automatic persistence management through a centralized API.

### Settings Access and Persistence

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant DS as "DalvikusSettings"
    participant SETTING as "Setting<T>"
    participant PS as "PreferencesSettings"
    participant PREFS as "Java Preferences"
    
    APP->>DS: get<T>(key)
    DS->>SETTING: find setting by key
    SETTING-->>DS: return typed value
    DS-->>APP: return T value
    
    Note over APP,PREFS: Save Operation
    APP->>DS: saveAll()
    DS->>SETTING: save(settings)
    SETTING->>PS: putT(key, value)
    PS->>PREFS: store preference
    
    Note over APP,PREFS: Load Operation  
    APP->>DS: loadAll()
    DS->>SETTING: load(settings)
    SETTING->>PS: getT(key, default)
    PS->>PREFS: retrieve preference
    PREFS-->>PS: stored value
    PS-->>SETTING: typed value
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:120-147]()

The `DalvikusSettings` class provides a generic `get<T>(key)` operator that performs runtime type checking and returns strongly-typed values. Settings persistence occurs through the `saveAll()` and `loadAll()` methods, which delegate to individual setting instances for type-specific serialization.

## User Interface Integration

The settings system includes comprehensive UI components built with Compose, providing immediate feedback and validation for configuration changes.

### Settings UI Architecture

```mermaid
graph TB
    subgraph "Settings View Components"
        SV["Settings View"]
        SC["Settings Category Tabs"]
        SE["Setting Editors"]
    end
    
    subgraph "Editor Components"
        ITE["IntSetting.Editor()"]
        BTE["BooleanSetting.Editor()"] 
        STE["StringSetting.Editor()"]
        SOTE["StringOptionSetting.Editor()"]
        FTE["FileSetting.Editor()"]
    end
    
    subgraph "Specialized UI"
        FSD["FileSelectorDialog"]
        EDM["ExposedDropdownMenuBox"]
        TF["OutlinedTextField"]
        SW["Switch"]
    end
    
    SV --> SC
    SC --> SE
    SE --> ITE
    SE --> BTE
    SE --> STE
    SE --> SOTE
    SE --> FTE
    
    FTE --> FSD
    SOTE --> EDM
    ITE --> TF
    STE --> TF
    BTE --> SW
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:83-343](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/FileSelector.kt:28-92]()

Each setting type implements its own `Editor()` composable function, providing specialized UI components with real-time validation feedback. The `FileSetting` type integrates with `FileSelectorDialog` for file system navigation, while `StringOptionSetting` uses Material 3's `ExposedDropdownMenuBox` for option selection.

## Android Tools Integration

The settings system automatically discovers and configures Android SDK tools required for APK processing and deployment operations.

### Tool Discovery and Configuration

```mermaid
graph LR
    subgraph "AndroidToolsLocator Integration"
        ATL["AndroidToolsLocator"]
        ADB_FIND["findAdb()"]
        ZIP_FIND["findZipalign()"]
    end
    
    subgraph "Default Path Resolution"
        ADB_DEFAULT["adb_path default<br/>AndroidToolsLocator result"]
        ZIP_DEFAULT["zipalign_path default<br/>AndroidToolsLocator result"]
        KEY_DEFAULT["keystore_file default<br/>~/.dalvikus.keystore"]
    end
    
    subgraph "File Validation"
        EXISTS["File.exists()"]
        EXTENSION["extension validation"]
        EXECUTABLE["executable checks"]
    end
    
    ATL --> ADB_FIND
    ATL --> ZIP_FIND
    ADB_FIND --> ADB_DEFAULT
    ZIP_FIND --> ZIP_DEFAULT
    
    ADB_DEFAULT --> EXISTS
    ZIP_DEFAULT --> EXISTS
    KEY_DEFAULT --> EXISTS
    
    EXISTS --> EXTENSION
    EXTENSION --> EXECUTABLE
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:19](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:82-112](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:244-248]()

The system uses `AndroidToolsLocator` to automatically discover ADB and zipalign executables during initialization, providing sensible defaults for users with standard Android SDK installations. `FileSetting` instances perform runtime validation through the `isValid()` method, checking file existence and extension constraints to ensure tool availability.

---

