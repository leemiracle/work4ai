<!-- source: DeepWiki mcp.deepwiki.com · repo deepnight/ldtk · page 4 Data System · fetched 2026-11-12 -->

# Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/img/stripesLight.png
- app/assets/tpl/editProject.html
- app/package.json
- docs/JSON_DOC.md
- docs/JSON_SCHEMA.json
- docs/MINIMAL_JSON_SCHEMA.json
- docs/version.txt
- src/docGenerator/DocGenerator.hx
- src/electron.renderer/Const.hx
- src/electron.renderer/data/Project.hx
- src/electron.renderer/display/LayerRender.hx
- src/electron.renderer/page/CrashReport.hx
- src/electron.renderer/ui/ProjectLoader.hx
- src/electron.renderer/ui/ProjectSaver.hx
- src/electron.renderer/ui/modal/panel/EditProject.hx

</details>



The LDtk Data System is responsible for managing, storing, loading, saving, and exporting project data. This includes the internal data structures, file formats, backup mechanisms, and export options for LDtk projects. This document covers how LDtk handles project data throughout its lifecycle.

For information about specific data definitions like Layers, Entities, and Tilesets, see [Core Concepts](#2).

## Project Structure

The core of LDtk's data system is the `Project` class, which contains all data related to a single LDtk project. A project consists of:

1. Metadata (version info, settings, etc.)
2. Worlds and levels
3. Definitions (entities, layers, tilesets, enums)
4. Import/export settings

```mermaid
classDiagram
    class Project {
        filePath: dn.FilePath
        iid: String
        defs: Definitions
        worlds: Array~World~
        backupOnSave: Bool
        externalLevels: Bool
        exportTiled: Bool
        simplifiedExport: Bool
        generateUniqueId_UUID()
        toJson()
        clone()
        fixRelativePath()
    }
    
    class World {
        identifier: String
        iid: String
        levels: Array~Level~
        worldLayout: WorldLayout
    }
    
    class Level {
        identifier: String
        iid: String
        layerInstances: Array~LayerInstance~
        fieldInstances: Array~FieldInstance~
        bgRelPath: String
        externalRelPath: String
        toJson()
    }
    
    class Definitions {
        entities: Array~EntityDef~
        layers: Array~LayerDef~
        tilesets: Array~TilesetDef~
        enums: Array~EnumDef~
        externalEnums: Array~EnumDef~
    }
    
    Project "1" *-- "1" Definitions
    Project "1" *-- "1..*" World
    World "1" *-- "0..*" Level
```

Sources: [src/electron.renderer/data/Project.hx:1-772]()</file>, [docs/JSON_DOC.md:4-50]()

## JSON Data Format

LDtk projects are stored in JSON format. The structure consists of:

1. Root project data with metadata and settings
2. A definitions section containing all types (entities, layers, etc.)
3. Worlds containing levels
4. Levels containing layer instances

The schema is documented in `JSON_SCHEMA.json` and a human-readable version in `JSON_DOC.md`.

```mermaid
graph TD
    subgraph "LDtk JSON Root"
        ProjectSettings["Project Settings"]
        Defs["Definitions"]
        Worlds["Worlds Array"]
        Levels["Levels Array"]
        TOC["Table of Contents"]
    end
    
    subgraph "Definitions"
        EntityDefs["Entity Definitions"]
        LayerDefs["Layer Definitions"]
        TilesetDefs["Tileset Definitions"]
        EnumDefs["Enum Definitions"]
    end
    
    subgraph "Level Structure"
        LevelMetadata["Level Metadata"]
        LayerInstances["Layer Instances"]
        EntityInstances["Entity Instances"]
        FieldInstances["Field Instances"]
    end
    
    ProjectSettings --> Worlds
    ProjectSettings --> TOC
    ProjectSettings --> Defs
    ProjectSettings --> Levels
    
    Defs --> EntityDefs
    Defs --> LayerDefs
    Defs --> TilesetDefs
    Defs --> EnumDefs
    
    Worlds --> Levels
    Levels --> LevelMetadata
    Levels --> LayerInstances
    LayerInstances --> EntityInstances
    EntityInstances --> FieldInstances
```

Sources: [docs/JSON_DOC.md:1-205](), [docs/JSON_SCHEMA.json:1-395](), [docs/MINIMAL_JSON_SCHEMA.json:1-200]()

## Project Loading Process

Loading a project involves reading the JSON file, parsing it, and creating the appropriate in-memory structures.

```mermaid
sequenceDiagram
    participant App
    participant ProjectLoader
    participant NT as NT (File System)
    participant Project
    participant CommandRunner
    
    App->>ProjectLoader: new(filePath, onLoad, onError)
    ProjectLoader->>NT: checkPermissions(filePath)
    ProjectLoader->>NT: readFileString(filePath)
    NT-->>ProjectLoader: raw JSON string
    ProjectLoader->>ProjectLoader: parse JSON
    ProjectLoader->>Project: fromJson(filePath, json)
    
    alt externalLevels is true
        loop for each level
            ProjectLoader->>NT: readFileString(levelPath)
            NT-->>ProjectLoader: level JSON
            ProjectLoader->>Project: Level.fromJson(...)
        end
    end
    
    ProjectLoader->>Project: resetQuickLevelAccesses()
    ProjectLoader->>CommandRunner: runMultipleCommands(AfterLoad)
    ProjectLoader->>App: onLoad(project)
```

Project loading can encounter several error types:
- ProjectNotFound
- ExternalDirMissing
- FileRead
- JsonParse
- ProjectInit
- UnsupportedWinNetDrive

Sources: [src/electron.renderer/ui/ProjectLoader.hx:1-231]()

## Project Saving Process

Saving a project is a multi-step process handled by the `ProjectSaver` class, which uses a state machine to manage the saving workflow.

```mermaid
stateDiagram-v2
    [*] --> InQueue
    InQueue --> PreChecks
    PreChecks --> BeforeSavingActions
    BeforeSavingActions --> BeforeSavingCustomCommands
    BeforeSavingCustomCommands --> AutoLayers
    AutoLayers --> Backup
    Backup --> CheckLevelCache
    CheckLevelCache --> SavingMainFile
    SavingMainFile --> SavingExternLevels
    SavingExternLevels --> WritingImages
    WritingImages --> ExportingTiled
    ExportingTiled --> WritingSimplifiedFormat
    WritingSimplifiedFormat --> AfterSavingCustomCommands
    AfterSavingCustomCommands --> Done
    Done --> [*]
```

Key components of the saving process:
1. **Pre-Checks**: Verify file permissions and paths
2. **Before Actions**: Run custom commands and hooks
3. **Backup**: Create backups if enabled
4. **Level Caching**: Ensure levels are cached for faster saving
5. **File Writing**: Write the main file and external levels
6. **Exports**: Generate PNG images, Tiled files, and simplified format
7. **Post Actions**: Run after-save commands

Sources: [src/electron.renderer/ui/ProjectSaver.hx:1-55](), [src/electron.renderer/ui/ProjectSaver.hx:95-220]()

## Export Options

LDtk supports multiple export formats to integrate with different game engines and workflows.

| Export Format | Description | Configuration |
|--------------|-------------|---------------|
| Standard JSON | The complete project in LDtk's JSON format | Default export |
| External Levels | Separates level data into individual files | Set `externalLevels` to true |
| PNG Export | Exports visual representations as PNG images | Set `imageExportMode` to specify format |
| Tiled TMX | Exports to Tiled map editor format | Set `exportTiled` to true |
| Simplified Format | Streamlined JSON with just essential data | Set `simplifiedExport` to true |

The PNG export supports several modes:
- None: Don't export images
- OneImagePerLayer: Export each layer as a separate image
- OneImagePerLevel: Export each level as a merged image
- LayersAndLevels: Export both individual layers and merged levels

```mermaid
graph TD
    subgraph "Export Options"
        Main["Project JSON"]
        ExtLevels["External Level Files"]
        PNG["PNG Images"]
        Tiled["Tiled TMX"]
        Simplified["Simplified Format"]
    end
    
    subgraph "PNG Export Modes"
        PerLayer["One Per Layer"]
        PerLevel["One Per Level"]
        Both["Layers & Levels"]
    end
    
    Main --> ExtLevels
    Main --> PNG
    Main --> Tiled
    Main --> Simplified
    
    PNG --> PerLayer
    PNG --> PerLevel
    PNG --> Both
```

Sources: [src/electron.renderer/ui/modal/panel/EditProject.hx:104-328](), [app/assets/tpl/editProject.html:14-85]()

## Backup System

LDtk includes a robust backup system to protect against data loss:

1. **On-Save Backups**: Optional backups created whenever a project is saved
2. **Crash Backups**: Automatic backups created during crashes
3. **Backup Limit**: Configurable limit to control disk usage

Backups are stored in:
- Default location: `<projectDir>/<projectName>/backups/`
- Or a custom directory specified in project settings

The backup naming format is: `<projectId>_<dateTime>_<optional_suffix>`

```mermaid
flowchart TD
    Save["Save Project Action"]
    Check{"backupOnSave\nenabled?"}
    Dir["Create Backup Dir"]
    Clone["Clone Project"]
    Write["Write Backup Files"]
    Continue["Continue Save Process"]
    
    Save --> Check
    Check -->|Yes| Dir
    Check -->|No| Continue
    Dir --> Clone
    Clone --> Write
    Write --> Continue
```

Sources: [src/electron.renderer/ui/ProjectSaver.hx:169-177](), [src/electron.renderer/data/Project.hx:83-100](), [src/electron.renderer/page/CrashReport.hx:91-121]()

## Documentation and Schema Generation

LDtk automatically generates documentation and JSON schemas from the codebase:

1. **JSON_DOC.md**: Human-readable documentation of the JSON format
2. **JSON_SCHEMA.json**: Complete JSON schema for validation
3. **MINIMAL_JSON_SCHEMA.json**: Simplified schema without internal fields

The generation process:
1. Parse type definitions from the codebase
2. Extract field information and metadata
3. Generate Markdown documentation
4. Generate JSON schema
5. Generate minimal JSON schema

```mermaid
flowchart TD
    Source["Haxe Source Code"]
    XML["XML Type Definitions"]
    DocGen["DocGenerator"]
    MD["JSON_DOC.md"]
    Schema["JSON_SCHEMA.json"]
    MinSchema["MINIMAL_JSON_SCHEMA.json"]
    
    Source -->|Export Types| XML
    XML -->|Parse| DocGen
    DocGen -->|Generate| MD
    DocGen -->|Generate| Schema
    DocGen -->|Generate| MinSchema
```

Sources: [src/docGenerator/DocGenerator.hx:1-188](), [src/docGenerator/DocGenerator.hx:200-336](), [src/docGenerator/DocGenerator.hx:340-437]()

## Data Integration with Game Engines

The exported data is designed to be easily integrated with various game engines:

1. **JSON Parsing**: Standard format can be parsed in any engine
2. **Type Definitions**: Auto-generated type definitions for various languages (via quicktype)
3. **PNG Access**: Direct access to level layouts as images
4. **Simplified Format**: Easier integration with minimal parsing

```mermaid
graph LR
    subgraph "LDtk"
        Project["Project Data"]
        Export["Export System"]
    end
    
    subgraph "Game Engines"
        Unity["Unity"]
        Godot["Godot"]
        Custom["Custom Engine"]
    end
    
    Project --> Export
    Export -->|JSON| Unity
    Export -->|JSON| Godot
    Export -->|JSON| Custom
    Export -->|PNG| Unity
    Export -->|PNG| Godot
    Export -->|PNG| Custom
    Export -->|Simplified| Unity
    Export -->|Simplified| Godot
    Export -->|Simplified| Custom
```

Sources: [app/package.json:20-26](), [docs/JSON_DOC.md:1-30]()

## Constants and Configuration

The Data System uses several constants to define file extensions, default values, and other configuration options:

| Constant | Value | Purpose |
|----------|-------|---------|
| FILE_EXTENSION | "ldtk" | Project file extension |
| LEVEL_EXTENSION | "ldtkl" | Level file extension |
| DEFAULT_GRID_SIZE | 16 | Default grid size in pixels |
| DEFAULT_LEVEL_WIDTH | 256 | Default level width |
| DEFAULT_LEVEL_HEIGHT | 256 | Default level height |
| DEFAULT_BACKUP_LIMIT | 10 | Default number of backups to keep |

Sources: [src/electron.renderer/Const.hx:41-48](), [src/electron.renderer/data/Project.hx:4-9]()

---

