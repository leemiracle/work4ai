<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-gui · page 7 Configuration and Preferences · fetched 2026-11-16 -->

# Configuration and Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/src/main/java/org/jd/gui/api/API.java](api/src/main/java/org/jd/gui/api/API.java)
- [api/src/main/java/org/jd/gui/spi/SourceLoader.java](api/src/main/java/org/jd/gui/spi/SourceLoader.java)
- [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java](app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java)
- [app/src/main/java/org/jd/gui/service/sourceloader/SourceLoaderService.java](app/src/main/java/org/jd/gui/service/sourceloader/SourceLoaderService.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java](services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java)
- [services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java](services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java)
- [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java](services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java)
- [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java](services/src/main/java/org/jd/gui/view/component/ClassFilePage.java)
- [services/src/main/java/org/jd/gui/view/component/DynamicPage.java](services/src/main/java/org/jd/gui/view/component/DynamicPage.java)
- [services/src/main/java/org/jd/gui/view/component/TextPage.java](services/src/main/java/org/jd/gui/view/component/TextPage.java)

</details>



The Configuration and Preferences system in JD-GUI manages user settings that control the behavior of the application, including decompilation options, source code display, and external source loading. This document explains how JD-GUI stores, retrieves, and applies user preferences throughout the application.

## Overview of the Configuration System

JD-GUI uses a hierarchical configuration system that persists settings in an XML file. The configuration includes both application-level settings (like window position and recent files) and preference-level settings that control the behavior of different components.

```mermaid
flowchart TD
    subgraph "Configuration Management"
        Config["Configuration"]
        ConfigPersister["ConfigurationPersister"]
        ConfigXml["ConfigurationXmlPersisterProvider"]
        PreferencesMap["Map&lt;String, String&gt;"]
        
        Config -- "contains" --> PreferencesMap
        ConfigPersister -- "interface" --> ConfigXml
        ConfigXml -- "load/save" --> Config
    end
    
    subgraph "Preference Consumers"
        ClassFilePage["ClassFilePage"]
        SourceSaver["ClassFileSourceSaverProvider"]
        MavenLoader["MavenOrgSourceLoaderProvider"]
        DynamicPage["DynamicPage"]
        
        PreferencesMap -- "read by" --> ClassFilePage
        PreferencesMap -- "read by" --> SourceSaver
        PreferencesMap -- "read by" --> MavenLoader
        PreferencesMap -- "read by" --> DynamicPage
    end
    
    subgraph "Preference Change System"
        PrefChangeListener["PreferencesChangeListener"]
        
        ClassFilePage -- "implements" --> PrefChangeListener
        DynamicPage -- "implements" --> PrefChangeListener
        
        PrefChangeListener -- "calls" --> ClassFilePage
        PrefChangeListener -- "calls" --> DynamicPage
    end
    
    subgraph "Preference UI"
        PrefPanel["PreferencesPanel"]
        DecompilerPref["ClassFileDecompilerPreferencesProvider"]
        SaverPref["ClassFileSaverPreferencesProvider"]
        MavenPref["MavenOrgSourceLoaderPreferencesProvider"]
        
        PrefPanel -- "interface" --> DecompilerPref
        PrefPanel -- "interface" --> SaverPref
        PrefPanel -- "interface" --> MavenPref
        
        DecompilerPref -- "updates" --> PreferencesMap
        SaverPref -- "updates" --> PreferencesMap
        MavenPref -- "updates" --> PreferencesMap
    end
```

Sources: [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:24-293](), [api/src/main/java/org/jd/gui/api/API.java:50-50](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:27-334]()

## Configuration File Management

JD-GUI stores configuration and preferences in an XML file. The location of this file varies by platform:

- On Linux: `$XDG_CONFIG_HOME/jd-gui.cfg` or `~/.config/jd-gui.cfg`
- On Windows: `%APPDATA%/jd-gui.cfg`
- Fallback: `jd-gui.cfg` in the current directory

The XML file stores:
- Window position and size
- Recent files and directories
- Look and feel settings
- User preferences (decompiler options, source loading preferences, etc.)

```mermaid
flowchart TD
    Start["Application Start"] --> ConfigFileCheck["Check Configuration File"]
    ConfigFileCheck -- "Exists" --> LoadConfig["Load Configuration"]
    ConfigFileCheck -- "Not Found" --> CreateDefault["Create Default Configuration"]
    
    subgraph "Configuration File Determination"
        SysProperty["Check System Property 'jd.cfg'"]
        PlatformCheck["Check Platform"]
        LinuxPath["Linux: $XDG_CONFIG_HOME or ~/.config"]
        WindowsPath["Windows: %APPDATA%"]
        DefaultPath["Default: jd-gui.cfg in current dir"]
        
        SysProperty -- "Defined" --> UseSpecified["Use Specified Path"]
        SysProperty -- "Not Defined" --> PlatformCheck
        PlatformCheck -- "Linux" --> LinuxPath
        PlatformCheck -- "Windows" --> WindowsPath
        PlatformCheck -- "Other" --> DefaultPath
    end
    
    LoadConfig -- "Parse XML" --> ConfigObj["Configuration Object"]
    CreateDefault --> ConfigObj
    
    ConfigObj -- "Provides" --> Preferences["Preferences Map"]
    
    Application["Application Components"] -- "Access via API" --> Preferences
    
    AppClose["Application Close"] --> SaveConfig["Save Configuration"]
    SaveConfig --> WriteXML["Write XML File"]
```

Sources: [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:30-66](), [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:68-185](), [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:206-292]()

### XML Configuration Structure

The configuration file has the following structure:

```xml
<configuration>
    <gui>
        <mainWindow>
            <location x="100" y="100"/>
            <size w="800" h="600"/>
            <maximize>false</maximize>
        </mainWindow>
        <lookAndFeel>com.sun.java.swing.plaf.gtk.GTKLookAndFeel</lookAndFeel>
    </gui>
    <recentFilePaths>
        <filePath>/path/to/recent/file.jar</filePath>
        <!-- More recent files... -->
    </recentFilePaths>
    <recentDirectories>
        <loadPath>/path/to/load/directory</loadPath>
        <savePath>/path/to/save/directory</savePath>
    </recentDirectories>
    <preferences>
        <ClassFileDecompilerPreferences.escapeUnicodeCharacters>false</ClassFileDecompilerPreferences.escapeUnicodeCharacters>
        <ClassFileDecompilerPreferences.realignLineNumbers>true</ClassFileDecompilerPreferences.realignLineNumbers>
        <!-- More preferences... -->
    </preferences>
</configuration>
```

Sources: [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:214-286]()

## Preference Categories

JD-GUI has several categories of preferences that control different aspects of the application:

### Decompiler Preferences

Controls how Java class files are decompiled:

| Preference Key | Description | Default |
|----------------|-------------|---------|
| `ClassFileDecompilerPreferences.escapeUnicodeCharacters` | Escape Unicode characters in decompiled source | `false` |
| `ClassFileDecompilerPreferences.realignLineNumbers` | Adjust line numbers to match original source | `false` |

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java:17-18](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:28-29]()

### Source Saver Preferences

Controls how decompiled source code is saved to disk:

| Preference Key | Description | Default |
|----------------|-------------|---------|
| `ClassFileSaverPreferences.writeLineNumbers` | Include original line numbers in saved source | `true` |
| `ClassFileSaverPreferences.writeMetadata` | Include metadata comments in saved source | `true` |

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java:17-18](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:26-30]()

### Maven Source Loader Preferences

Controls how JD-GUI fetches original source code from Maven repositories:

| Preference Key | Description | Default |
|----------------|-------------|---------|
| `MavenOrgSourceLoaderPreferencesProvider.activated` | Enable source loading from Maven.org | `true` |
| `MavenOrgSourceLoaderPreferencesProvider.filters` | Package name filters for source loading | See below |

Default filters: `+org +com.google +com.springsource +com.sun -com +java +javax +sun +sunw +spring +springframework +springmodules +tomcat +maven +edu`

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java:22-27](), [services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java:76-78]()

### Other Preferences

| Preference Key | Description | Default |
|----------------|-------------|---------|
| `JdGuiPreferences.errorBackgroundColor` | Error highlighting color | `0xFF6666` |
| `JdGuiPreferences.jdCoreVersion` | JD-Core version information | From manifest |

Sources: [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:25-26](), [app/src/main/java/org/jd/gui/service/configuration/ConfigurationXmlPersisterProvider.java:178-182]()

## Preferences Access and Integration

Components in JD-GUI access preferences through the API interface using the `getPreferences()` method, which returns a `Map<String, String>`.

```mermaid
sequenceDiagram
    participant Component as "Application Component"
    participant API as "API Interface"
    participant Config as "Configuration"
    participant Persister as "ConfigurationXmlPersisterProvider"
    
    Component->>API: getPreferences()
    API->>Config: getPreferences()
    Config-->>API: Map<String, String>
    API-->>Component: Map<String, String>
    
    Component->>Component: Read preference with key
    
    Note over Component: Apply preference
    
    alt Preference Changes
        Component->>Component: User changes setting
        Component->>API: Save preference
        API->>Config: Update preference
        Config->>Persister: save(configuration)
        Persister->>Persister: Write XML file
    end
    
    alt Component implements PreferencesChangeListener
        API->>Component: preferencesChanged(preferences)
        Component->>Component: Apply updated preferences
    end
```

Sources: [api/src/main/java/org/jd/gui/api/API.java:50-50](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:48-54](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:216-226]()

### Preference Access Pattern

Components typically access preferences using a helper method that provides default values when a preference is not set:

```java
// Typical pattern for accessing preferences
protected static boolean getPreferenceValue(Map<String, String> preferences, String key, boolean defaultValue) {
    String v = preferences.get(key);
    return (v == null) ? defaultValue : Boolean.valueOf(v);
}
```

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:98-101](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:147-150]()

## Preference Change Propagation

JD-GUI uses the `PreferencesChangeListener` interface to notify components when preferences change. Components that implement this interface receive updates when any preference is modified.

Key components that implement this interface:
- `ClassFilePage`: Redecompiles class files when preferences change
- `DynamicPage`: Delegates changes to its child pages

When preferences change, the application calls `preferencesChanged(Map<String, String>)` on all registered listeners.

```mermaid
flowchart TD
    subgraph "Preferences System"
        PrefPanel["Preferences Dialog"]
        PrefMap["Preferences Map"]
        EventSystem["Change Event System"]
        
        PrefPanel -- "Updates" --> PrefMap
        PrefPanel -- "Triggers" --> EventSystem
    end
    
    subgraph "Listener Components"
        ClassFilePage["ClassFilePage"]
        DynamicPage["DynamicPage"]
        OtherComponents["Other Components"]
        
        ClassFilePage -- "implements" --> PCL["PreferencesChangeListener"]
        DynamicPage -- "implements" --> PCL
        OtherComponents -- "implements" --> PCL
    end
    
    EventSystem -- "Notifies" --> PCL
    PCL -- "preferencesChanged()" --> ClassFilePage
    PCL -- "preferencesChanged()" --> DynamicPage
    PCL -- "preferencesChanged()" --> OtherComponents
    
    subgraph "Response Actions"
        ClassFilePage -- "Redecompile" --> DecompileAction["Decompile with new settings"]
        DynamicPage -- "Delegate" --> ChildPage["Forward to child page"]
        OtherComponents -- "Update" --> ComponentAction["Apply preference changes"]
    end
```

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:216-226](), [services/src/main/java/org/jd/gui/view/component/DynamicPage.java:87-87]()

## Preference Panels UI

JD-GUI uses a preferences dialog that contains multiple preference panels, each implemented as a `PreferencesPanel`. These panels are grouped by functionality:

### Decompiler Preferences Panel

The `ClassFileDecompilerPreferencesProvider` creates a panel with options for:
- Escaping Unicode characters
- Realigning line numbers

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileDecompilerPreferencesProvider.java:16-58]()

### Source Saver Preferences Panel

The `ClassFileSaverPreferencesProvider` creates a panel with options for:
- Writing line numbers
- Including metadata in saved source

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/ClassFileSaverPreferencesProvider.java:16-57]()

### Maven Source Loader Preferences Panel

The `MavenOrgSourceLoaderPreferencesProvider` creates a panel with options for:
- Enabling/disabling Maven source loading
- Configuring package filters for source loading

Sources: [services/src/main/java/org/jd/gui/service/preferencespanel/MavenOrgSourceLoaderPreferencesProvider.java:21-145]()

## Integration with Source Loading System

The preferences system integrates closely with the source loading system, particularly for controlling how JD-GUI attempts to find original source code for decompiled classes.

```mermaid
flowchart TD
    subgraph "User Interface"
        DynamicPage["DynamicPage"]
        ClassFilePage["ClassFilePage"]
    end
    
    subgraph "Preferences System"
        API["API"]
        Preferences["Preferences Map"]
        MavenPrefs["Maven Source Loader Preferences"]
        
        API -- "provides" --> Preferences
        Preferences -- "contains" --> MavenPrefs
    end
    
    subgraph "Source Loading System"
        SourceLoader["SourceLoader Interface"]
        MavenLoader["MavenOrgSourceLoaderProvider"]
        SourceLoaderService["SourceLoaderService"]
        
        SourceLoader -- "implemented by" --> MavenLoader
        SourceLoaderService -- "uses" --> MavenLoader
    end
    
    DynamicPage -- "creates" --> ClassFilePage
    DynamicPage -- "calls" --> API
    API -- "calls" --> SourceLoaderService
    
    SourceLoaderService -- "calls" --> MavenLoader
    MavenLoader -- "reads" --> MavenPrefs
    
    MavenLoader -- "downloads source" --> JavaSource["Original Java Source"]
    JavaSource -- "displayed in" --> DynamicPage
    
    subgraph "Loading Process"
        DisplayDecompiled["Display Decompiled Code"]
        TryLoadSource["Try Load Original Source"]
        CheckActivated["Check if Source Loading Activated"]
        CheckFilters["Apply Package Filters"]
        FetchSource["Fetch Source from Maven"]
        ReplaceCode["Replace Decompiled with Original"]
        
        DisplayDecompiled --> TryLoadSource
        TryLoadSource --> CheckActivated
        CheckActivated -- "Is Activated" --> CheckFilters
        CheckFilters -- "Package Matches Filter" --> FetchSource
        FetchSource -- "Source Found" --> ReplaceCode
    end
```

Sources: [services/src/main/java/org/jd/gui/service/sourceloader/MavenOrgSourceLoaderProvider.java:27-292](), [services/src/main/java/org/jd/gui/view/component/DynamicPage.java:37-113](), [app/src/main/java/org/jd/gui/service/sourceloader/SourceLoaderService.java:18-60]()

## Impact of Preferences on Decompilation

The preferences system significantly affects how Java class files are decompiled and displayed:

1. **Unicode Character Handling**: When `ClassFileDecompilerPreferences.escapeUnicodeCharacters` is enabled, Unicode characters in the decompiled source are escaped as `\uXXXX` sequences.

2. **Line Number Alignment**: When `ClassFileDecompilerPreferences.realignLineNumbers` is enabled, JD-GUI attempts to align the displayed line numbers with the original source code line numbers, making it easier to correlate with stack traces and debugging information.

3. **Source Saving Format**: When saving decompiled code, the preferences `ClassFileSaverPreferences.writeLineNumbers` and `ClassFileSaverPreferences.writeMetadata` control whether original line numbers and metadata (like file location and Java compiler version) are included in the saved file.

Sources: [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:67-73](), [services/src/main/java/org/jd/gui/view/component/ClassFilePage.java:119-134](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:72-78](), [services/src/main/java/org/jd/gui/service/sourcesaver/ClassFileSourceSaverProvider.java:99-129]()

## Summary

The Configuration and Preferences system of JD-GUI:

1. Stores settings in an XML configuration file with platform-specific locations
2. Provides a centralized API for components to access preferences
3. Offers specialized preference panels for different functionality areas:
   - Decompiler settings
   - Source saving options
   - Maven source loading configuration
4. Uses the `PreferencesChangeListener` interface to notify components of preference changes
5. Enables real-time application of changes to decompilation and display

The system is designed to be extensible, allowing additional preference categories to be added as needed while maintaining a consistent user experience for configuring application behavior.

---

