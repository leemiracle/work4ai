<!-- source: DeepWiki mcp.deepwiki.com · repo Konloch/bytecode-viewer · page 6 Additional Features · fetched 2026-11-16 -->

# Additional Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java](src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/plugin/strategies/CompiledJavaPluginLaunchStrategy.java](src/main/java/the/bytecode/club/bytecodeviewer/plugin/strategies/CompiledJavaPluginLaunchStrategy.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/Exporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/Exporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/ImportResource.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/ImportResource.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ClassResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ClassResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DirectoryResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DirectoryResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/FileResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/FileResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/XAPKResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/XAPKResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ZipResourceImporter.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ZipResourceImporter.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java](src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedComponents.java](src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedComponents.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedStrings.java](src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedStrings.java)
- [src/main/resources/translations/english.json](src/main/resources/translations/english.json)
- [src/main/resources/translations/mandarin.json](src/main/resources/translations/mandarin.json)
- [src/main/resources/translations/russian.json](src/main/resources/translations/russian.json)

</details>



This page documents important supplementary features in Bytecode Viewer that enhance its usability and functionality beyond the core decompilation and analysis capabilities. Here, we cover the settings and configuration system, internationalization support, and export functionality. For information about resource handling and importing, see [Resource Handling](#2.2).

## Settings and Configuration System

Bytecode Viewer includes a comprehensive settings management system that persists user preferences across sessions and provides configuration options for various aspects of the application.

### Settings Architecture

The settings system uses a serialization mechanism to save and load user preferences to a settings file on disk.

**Settings Lifecycle Diagram**

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["UI Components"]
    end
    
    subgraph "Memory Storage"
        Config["Configuration Class"]
        Settings["Settings Variables"]
    end
    
    subgraph "Persistence"
        Storage["settings.bcv File"]
    end
    
    UI -->|"User Changes Settings"| Config
    UI -->|"Updates UI"| Settings
    Config -->|"saveSettingsAsync()"| Save["SettingsSerializer.saveSettings()"]
    Save -->|"Write Settings"| Storage
    Storage -->|"App Start"| Preload["preloadSettingsFile()"]
    Preload -->|"Load Critical Settings\n(Theme/Language)"| Config
    Storage -->|"App Start"| Load["loadSettings()"]
    Load -->|"Restore All Settings"| UI
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:18-457]()

### Settings Categories

Bytecode Viewer's settings can be categorized into several groups:

| Category | Description | Examples |
|----------|-------------|----------|
| Decompiler Options | Settings for each decompiler | Procyon, CFR, FernFlower specific options |
| UI Preferences | Visual and interface settings | Font size, theme, tab display options |
| External Tools | Paths to required external tools | Python, Java, Javac paths |
| Import/Export | Settings for file processing | APK conversion methods |
| System | General application behavior | Update checking, crash reporting |

### Settings Storage

The settings are stored in a simple line-by-line text file, with each setting on its own line. The `SettingsSerializer` class handles:

1. **Saving settings** - Collects all settings from UI components and Configuration class and writes them to the settings file
2. **Preloading settings** - Loads critical settings (theme/language) before UI initialization
3. **Loading settings** - Restores all settings to the UI components after startup

Example of key settings stored:
- Decompiler selection for each pane
- Window state (maximized/normal)
- Last open directory
- Preferred external tool paths
- Selected language

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/SettingsSerializer.java:51-211]()

## Internationalization System

Bytecode Viewer supports multiple languages through a comprehensive internationalization system that allows the entire user interface to be translated.

### Supported Languages

The application supports over 30 languages, making it accessible to users worldwide.

**Language Support Architecture**

```mermaid
classDiagram
    class Language {
        <<enum>>
        -String resourcePath
        -String readableName
        -String htmlIdentifier
        -Set~String~ languageCode
        -Map~String, String~ translationMap
        +setLanguageTranslations()
        +getTranslation()
        +getHTMLPath()
    }
    
    class TranslatedComponents {
        <<enum>>
        -TranslatedComponentReference componentReference
        +getTranslatedComponentReference()
    }
    
    class TranslatedStrings {
        <<enum>>
        -String text
        +setText()
        +toString()
    }
    
    class Configuration {
        +Language language
    }
    
    Language --o Configuration : selected language
    Language --> TranslatedComponents : updates
    Language --> TranslatedStrings : updates
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java:19-211](), [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedStrings.java:19-181](), [src/main/java/the/bytecode/club/bytecodeviewer/translation/TranslatedComponents.java:19-275]()

### Translation System

Bytecode Viewer's translation system is built around JSON resource files that map translation keys to localized strings:

1. Each supported language has a JSON file containing translations
2. The translation files follow a common structure with matching keys
3. Two types of translatable elements:
   - `TranslatedComponents` - UI components that update when language changes
   - `TranslatedStrings` - Constant strings used in messages and dialogs

```mermaid
flowchart TD
    User["User Selects Language"] -->|"Sets"| ConfLang["Configuration.language"]
    ConfLang -->|"Calls"| SetLang["Language.setLanguageTranslations()"]
    SetLang -->|"Loads"| TransFile["Translation JSON File"]
    TransFile -->|"Updates"| CompRefs["TranslatedComponentReference"]
    TransFile -->|"Updates"| Strings["TranslatedStrings"]
    CompRefs -->|"Triggers"| Translate["translate() Events"]
    Translate -->|"Updates"| UIComp["UI Components"]
    Strings -->|"Used In"| Messages["Application Messages"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java:110-147](), [src/main/resources/translations/english.json:1-272](), [src/main/resources/translations/mandarin.json:1-270](), [src/main/resources/translations/russian.json:1-270]()

### Translation Implementation

The internationalization system uses several key components:

1. **Language Enum**: Defines all supported languages with their resource paths and language codes
2. **Translation Lookup**: Maps language codes to Language enum values
3. **TranslatedComponents**: Enum of UI elements that support translation
4. **TranslatedStrings**: Enum of constant strings that support translation
5. **ComponentReference**: Connects translation keys to component update actions

When the language changes, the system:
1. Loads the appropriate JSON translation file
2. Updates all registered component references
3. Updates all translated constant strings
4. Triggers UI refresh to show the new translations

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/translation/Language.java:110-147]()

## Export Functionality

Bytecode Viewer provides robust export capabilities, allowing users to save decompiled or modified code in various formats.

### Export System Architecture

The export system is designed to support multiple export formats through a common interface:

```mermaid
flowchart TD
    subgraph "User Interface"
        ExportMenu["Export Menu Options"]
    end
    
    subgraph "Export Interface"
        Exporter["Exporter Interface"]
        SaveJar["Save as JAR"]
        SaveZip["Save as ZIP"]
        SaveDex["Save as DEX"]
        SaveApk["Save as APK"]
    end
    
    subgraph "Resources"
        Container["ResourceContainer"]
        Classes["Class Files"]
        Resources["Resource Files"]
    end
    
    ExportMenu -->|"User Selects"| Exporter
    Exporter -->|"Implementation"| SaveJar
    Exporter -->|"Implementation"| SaveZip
    Exporter -->|"Implementation"| SaveDex
    Exporter -->|"Implementation"| SaveApk
    
    SaveJar & SaveZip & SaveDex & SaveApk -->|"Process"| Container
    Container -->|"Contains"| Classes
    Container -->|"Contains"| Resources
    
    SaveJar & SaveZip & SaveDex & SaveApk -->|"Write To"| FileSystem["File System"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/exporting/Exporter.java:19-28]()

### Import-Export Relationship

Bytecode Viewer's export functionality is closely related to its import system, as resources that can be imported can typically be exported as well. The system supports:

| File Format | Import Support | Export Support | Notes |
|-------------|---------------|---------------|-------|
| JAR | ✓ | ✓ | Java Archive - Primary format |
| ZIP | ✓ | ✓ | Generic archive format |
| Class | ✓ | ✓ | Individual class files |
| APK | ✓ | ✓ | Android Application Package |
| DEX | ✓ | ✓ | Dalvik Executable |
| XAPK | ✓ | - | Compressed APK (Import only) |
| Directory | ✓ | ✓ | Folder of files |

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/ImportResource.java:30-95](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/DirectoryResourceImporter.java:43-109](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/XAPKResourceImporter.java:46-102]()

### Export Process

The export process generally follows these steps:

1. User selects export format from the menu
2. Application prepares the appropriate exporter
3. Exporter prompts user for export location
4. Resource container contents are processed according to the export format
5. For formats requiring conversion (APK/DEX), additional processing is performed
6. Files are written to the selected location

Different export formats involve specific handling:
- **JAR/ZIP Export**: Classes and resources are packaged directly
- **DEX Export**: Java classes are converted to DEX format
- **APK Export**: Resources are packaged as an Android application

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ClassResourceImporter.java:37-65](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/ZipResourceImporter.java:32-46](), [src/main/java/the/bytecode/club/bytecodeviewer/resources/importing/impl/FileResourceImporter.java:32-46]()

## Resource Handling Integration

Bytecode Viewer's additional features work in concert with its resource handling system to provide a cohesive user experience:

```mermaid
flowchart TD
    subgraph "Feature Integration"
        Settings["Settings System"]
        Language["Internationalization"]
        ImportSystem["Resource Importers"]
        ExportSystem["Resource Exporters"]
    end
    
    subgraph "Resource Management"
        ResourceContainer["ResourceContainer"]
        ResourceClasses["Class Resources"]
        ResourceFiles["File Resources"]
    end
    
    Settings -->|"Configures"| ImportSystem
    Settings -->|"Configures"| ExportSystem
    Language -->|"Translates"| UserInterface["User Interface"]
    
    ImportSystem -->|"Populates"| ResourceContainer
    ResourceContainer -->|"Contains"| ResourceClasses
    ResourceContainer -->|"Contains"| ResourceFiles
    ResourceContainer -->|"Provides Data To"| ExportSystem
    
    UserInterface -->|"Controls"| ImportSystem
    UserInterface -->|"Controls"| ExportSystem
    UserInterface -->|"Displays"| ResourceContainer
```

These additional features enhance Bytecode Viewer's functionality by providing a customizable, internationalized interface with flexible import and export capabilities, making it a versatile tool for Java and Android reverse engineering.

---

