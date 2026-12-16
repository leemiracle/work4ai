<!-- source: DeepWiki mcp.deepwiki.com · repo AssetRipper/AssetRipper · page 5 Configuration System · fetched 2026-11-16 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Localizations/en_US.json](Localizations/en_US.json)
- [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs](Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/LightmapTextureAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/LightmapTextureAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExportCollection.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureArrayAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureAssetExporter.cs)
- [Source/AssetRipper.Export.UnityProjects/Textures/TextureExportCollection.cs](Source/AssetRipper.Export.UnityProjects/Textures/TextureExportCollection.cs)
- [Source/AssetRipper.Export/Configuration/SerializedSettings.cs](Source/AssetRipper.Export/Configuration/SerializedSettings.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs](Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs)
- [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs](Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs)
- [Source/AssetRipper.IO.Files/LocalFileSystem.cs](Source/AssetRipper.IO.Files/LocalFileSystem.cs)
- [Source/AssetRipper.Import/AssetRipperRuntimeInformation.cs](Source/AssetRipper.Import/AssetRipperRuntimeInformation.cs)
- [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs](Source/AssetRipper.Import/Configuration/CoreConfiguration.cs)
- [Source/AssetRipper.Import/Logging/FileLoggerBase.cs](Source/AssetRipper.Import/Logging/FileLoggerBase.cs)
- [Source/AssetRipper.Import/Logging/Logger.cs](Source/AssetRipper.Import/Logging/Logger.cs)
- [Source/AssetRipper.Processing/Configuration/ProcessingSettings.cs](Source/AssetRipper.Processing/Configuration/ProcessingSettings.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/SpriteSheetMetaDataExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/SpriteSheetMetaDataExtensions.cs)

</details>



## Purpose and Scope

The Configuration System provides centralized management of all user-configurable settings that control AssetRipper's import, processing, and export behavior. This system exposes settings through multiple interfaces (web UI, command line, saved files), maintains their persistence, and provides type-safe access for all components in the processing pipeline.

For detailed information on specific settings categories, refer to the child pages:
- For import options, see [Import Settings](#5.1).
- For asset transformation options, see [Processing Settings](#5.2).
- For output format options, see [Export Settings](#5.3).

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:9-30]()

---

## Architecture Overview

The configuration system uses a hierarchical structure where configuration data is managed by `CoreConfiguration` and split across distinct sub-models (`ImportSettings`, `ProcessingSettings`, and `ExportSettings`).

Title: Configuration Architecture
```mermaid
graph TB
    subgraph "Code Entity Space: Configuration Hierarchy"
        CoreConfig["CoreConfiguration (AssetRipper.Import.Configuration)"]
        ImportSet["ImportSettings (AssetRipper.Import.Configuration)"]
        ProcessSet["ProcessingSettings (AssetRipper.Processing.Configuration)"]
        ExportSet["ExportSettings (AssetRipper.Export.Configuration)"]
        
        CoreConfig -- "contains" --> ImportSet
        CoreConfig -- "contains" --> ProcessSet
        CoreConfig -- "contains" --> ExportSet
    end
    
    subgraph "Persistence & UI"
        SerializedSettings["SerializedSettings (AssetRipper.Export.Configuration)"]
        SettingsPage["SettingsPage (Web UI)"]
        SettingsGenerator["SettingsPageGenerator (Source Generator)"]
    end
    
    SettingsGenerator -- "generates" --> SettingsPage
    SettingsPage -- "updates" --> CoreConfig
    SerializedSettings -- "serializes/deserializes" --> CoreConfig
```

Sources: [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:16-20](), [Source/AssetRipper.Export.Configuration/SerializedSettings.cs:9-10]()

---

## Core Configuration Classes

`CoreConfiguration` serves as the central container managing root paths, project settings, and storage containers such as `SingletonDataStorage` and `ListDataStorage` [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:42-45](). Settings are structured into three primary record classes:

- **`ImportSettings`**: Manages script content levels, streaming assets handling, and fallback Unity versions. For details, see [Import Settings](#5.1).
- **`ProcessingSettings`**: Governs optimization and transformation flags like prefab outlining and mesh separation. For details, see [Processing Settings](#5.2).
- **`ExportSettings`**: Controls project file formats and serialization parameters. For details, see [Export Settings](#5.3).

Sources: [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:8-50]()

---

## Data Storage and Persistence

The system handles configuration persistence via `SerializedSettings`, which serializes and deserializes the configuration state to and from disk using `JsonSerializer`. 

Title: Settings Persistence Flow
```mermaid
graph LR
    subgraph "Code Entity Space: Persistence"
        SerializedSettings["SerializedSettings (AssetRipper.Export.Configuration)"]
        CoreConfig["CoreConfiguration (AssetRipper.Import.Configuration)"]
        JsonSerializer["JsonSerializer (System.Text.Json)"]
        File["AssetRipper.Settings.json"]
    end

    CoreConfig -- "gathers settings" --> SerializedSettings
    SerializedSettings -- "serializes" --> JsonSerializer
    JsonSerializer -- "writes to disk" --> File
    File -- "reads from disk" --> JsonSerializer
    JsonSerializer -- "deserializes" --> SerializedSettings
    SerializedSettings -- "applies to" --> CoreConfig
```

Sources: [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:42-50]()

---

## Web UI Integration

The web interface provides an interactive configuration form implemented in `SettingsPage.cs` [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:9-10](). To maintain synchronization between configuration properties and UI controls, AssetRipper generates binding logic via source generation as seen in `SettingsPage.g.cs` [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:14-75]().

Sources: [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.cs:17-30](), [Source/AssetRipper.GUI.Web/Pages/Settings/SettingsPage.g.cs:14-75]()

---

## Pipeline Integration

Settings flow into the processing and export pipelines by influencing how asset collections are constructed and exported. Component exporters query the configuration instance during execution to determine format conversion rules, filtering options, and directory layouts [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:61-125]().

Sources: [Source/AssetRipper.Import/Configuration/CoreConfiguration.cs:64-69](), [Source/AssetRipper.Export.UnityProjects/ProjectExporter.Overrides.cs:61-125]()

---

