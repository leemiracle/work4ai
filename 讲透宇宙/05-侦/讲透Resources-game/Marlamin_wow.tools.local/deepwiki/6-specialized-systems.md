<!-- source: DeepWiki mcp.deepwiki.com · repo Marlamin/wow.tools.local · page 6 Specialized Systems · fetched 2026-11-16 -->

# Specialized Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/ModelController.cs](Controllers/ModelController.cs)
- [Controllers/VOController.cs](Controllers/VOController.cs)
- [Services/FileLinker.cs](Services/FileLinker.cs)
- [Services/SQLiteDB.cs](Services/SQLiteDB.cs)
- [wwwroot/db/broadcasttext.html](wwwroot/db/broadcasttext.html)

</details>



This document covers advanced features in wow.tools.local that handle specific data types and provide specialized workflows beyond basic file access. These systems include automatic asset relationship discovery, voiceover data management, 3D model information extraction, and persistent metadata storage. For basic file browsing and extraction functionality, see [File Browser Interface](#5.1). For database browsing capabilities, see [Database Browser](#5.3).

## File Linking System

The file linking system automatically discovers and tracks relationships between game assets by analyzing file contents and extracting references to other files. This creates a comprehensive dependency map that helps users understand how game assets are interconnected.

### Architecture and Core Components

The `Linker` class in [Services/FileLinker.cs:7-544]() serves as the central component for asset relationship discovery. It processes different file types and extracts FileDataIDs of referenced assets, storing these relationships in the SQLite database.

```mermaid
graph TB
    subgraph "File Type Processors"
        LinkM2["LinkM2()"]
        LinkWMO["LinkWMO()"]
        LinkWDT["LinkWDT()"]
        LinkDB2["LinkDB2()"]
    end
    
    subgraph "File Readers"
        M2Reader["M2Reader<br/>WoWFormatLib"]
        WMOReader["WMOReader<br/>WoWFormatLib"]
        WDTReader["WDTReader<br/>WoWFormatLib"]
        ADTReader["ADTReader<br/>WoWFormatLib"]
    end
    
    subgraph "Storage"
        SQLiteDB["SQLiteDB.dbConn"]
        LinksTable["wow_rootfiles_links<br/>table"]
    end
    
    subgraph "Data Structures"
        LinkedFile["LinkedFile struct<br/>fileDataID + linkType"]
        ExistingParents["existingParents<br/>HashSet<int>"]
    end
    
    LinkM2 --> M2Reader
    LinkWMO --> WMOReader
    LinkWDT --> WDTReader
    LinkWDT --> ADTReader
    
    M2Reader --> LinksTable
    WMOReader --> LinksTable
    WDTReader --> LinksTable
    ADTReader --> LinksTable
    
    LinksTable --> SQLiteDB
    SQLiteDB --> LinkedFile
    SQLiteDB --> ExistingParents
```

Sources: [Services/FileLinker.cs:1-544](), [Services/SQLiteDB.cs:610-658]()

### M2 Model Linking

The `LinkM2` method processes 3D model files and extracts references to textures, animations, skeletal data, and particle effects. This creates a complete dependency tree for character and object models.

The system tracks the following M2 relationships:
- Texture FileDataIDs (`textureFileDataIDs`)
- Animation FileDataIDs (`animFileDataIDs`) 
- Skin FileDataIDs (`skinFileDataIDs`)
- Bone FileDataIDs (`boneFileDataIDs`)
- Particle model FileDataIDs (`recursiveParticleModelFileIDs`, `geometryParticleModelFileIDs`)
- Skeletal and physics FileDataIDs (`skelFileID`, `physFileID`)

Sources: [Services/FileLinker.cs:81-171]()

### WMO Building Linking

The `LinkWMO` method processes World Model Object files, which represent buildings and complex environmental structures. It extracts group files, doodad references, and material textures.

```mermaid
graph LR
    WMO["WMO Root File"] --> Groups["Group Files<br/>groupFileDataIDs"]
    WMO --> Doodads["Doodad Models<br/>doodadIds"]
    WMO --> Materials["Material Textures<br/>texture1, texture2, texture3"]
    
    Groups --> GWMO["GWMO Files<br/>(Group WMO)"]
    Doodads --> M2Models["M2 Model Files"]
    Materials --> Textures["BLP Texture Files"]
```

Sources: [Services/FileLinker.cs:173-309]()

### World Map Linking

The `LinkWDT` method processes World Data Table files, which define world maps and their associated terrain tiles (ADT files). This creates comprehensive maps of world content including terrain, objects, and textures.

The system links:
- Root ADT files (`rootADT`)
- Texture ADT files (`tex0ADT`) 
- Level-of-detail ADT files (`lodADT`)
- Object ADT files (`obj0ADT`, `obj1ADT`)
- Map textures (`mapTexture`, `mapTextureN`, `minimapTexture`)
- World models and doodads within ADT files

Sources: [Services/FileLinker.cs:311-439]()

## Voiceover Data Management

The voiceover system manages creature dialogue audio files and their associations with broadcast text and creature names. It provides functionality for organizing, searching, and maintaining voiceover data across game builds.

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Database Tables"
        SoundKit["SoundKit DBC<br/>DialogType filtering"]
        SoundKitEntry["SoundKitEntry DBC<br/>SoundKit to FileData mapping"]
        BroadcastText["BroadcastText DBC<br/>Text and SoundKit references"]
    end
    
    subgraph "SQLite Storage"
        CreatureTable["wow_creatures"]
        BroadcastTextTable["wow_broadcasttext"]
        FileCreatureTable["wow_files_creature"]
        DisplayIDTable["wow_displayids_creature"]
    end
    
    subgraph "Controller Logic"
        VOController["VOController"]
        VOList["VOList endpoint"]
        UpdateCreature["updateCreatureName endpoint"]
    end
    
    SoundKit --> VOController
    SoundKitEntry --> VOController
    BroadcastText --> BroadcastTextTable
    
    VOController --> VOList
    VOController --> UpdateCreature
    
    UpdateCreature --> FileCreatureTable
    VOList --> CreatureTable
    VOList --> BroadcastTextTable
    VOList --> FileCreatureTable
```

Sources: [Controllers/VOController.cs:1-268](), [Services/SQLiteDB.cs:11-119]()

### Voiceover File Processing

The `VOController` initializes by filtering SoundKit entries where `DialogType` equals 1, identifying them as voiceover audio. It then maps these SoundKits to their constituent audio files through the SoundKitEntry table.

Key data structures:
- `voSoundKitIDs`: List of SoundKit IDs marked as dialogue
- `soundKitIDToFDID`: Maps SoundKit IDs to FileData IDs  
- `fdidToSoundKitID`: Reverse mapping for file lookups
- `soundKitToBroadcastTextID`: Links SoundKits to dialogue text

Sources: [Controllers/VOController.cs:11-69]()

### Creature Name Management

The system provides automated creature name extraction from file paths and manual correction capabilities. The `StartBackfill` method analyzes filenames in the `sound/creature/` directory to automatically associate audio files with creature names.

The process:
1. Extracts creature names from file paths (`sound/creature/creaturename/...`)
2. Normalizes names by removing underscores and version tags
3. Matches against known creature names from the database
4. Stores associations in the `wow_files_creature` table

Sources: [Controllers/VOController.cs:82-135](), [Services/SQLiteDB.cs:324-354]()

## Model Information System

The model information system extracts and presents detailed metadata from 3D model files, particularly WMO (World Model Object) files. This system provides structured access to model properties for debugging and content analysis.

### WMO Information Extraction

The `ModelController.Info` method provides comprehensive WMO analysis including group information, material properties, and texture references. It generates HTML tables displaying:

- Group flags and properties
- Group names and FileDataIDs
- Material shader types and blend modes
- Texture references with FileDataID mappings
- Color values with visual representations

Sources: [Controllers/ModelController.cs:12-129]()

## SQLite Database Schema

The specialized systems rely on a SQLite database (`WTL.db`) to persist relationships and metadata across sessions. The database provides several specialized tables for different types of data.

### Database Tables Structure

```mermaid
erDiagram
    wow_rootfiles_links {
        INTEGER parent
        INTEGER child
        TEXT type
    }
    
    wow_creatures {
        INTEGER creatureID
        TEXT name
        INTEGER LastUpdatedBuild
    }
    
    wow_broadcasttext {
        INTEGER broadcastTextID
        TEXT Text_lang
        TEXT Text1_lang
        INTEGER SoundKitID0
        INTEGER SoundKitID1
        INTEGER LastUpdatedBuild
    }
    
    wow_files_creature {
        INTEGER fileDataID
        TEXT creature
    }
    
    wow_displayids_creature {
        INTEGER displayID
        INTEGER creatureID
    }
    
    wow_rootfiles_chashes {
        INTEGER fileDataID
        TEXT build
        TEXT chash
    }
```

Sources: [Services/SQLiteDB.cs:21-61]()

### Relationship Queries

The `SQLiteDB` class provides methods for querying file relationships:

- `GetParentFiles()`: Returns files that reference a given FileDataID
- `GetFilesByParent()`: Returns files referenced by a given FileDataID  
- `GetFileVersions()`: Returns build history for a FileDataID
- `GetCreatureNames()`: Returns creature name mappings
- `GetBroadcastTextIDToSoundKitIDs()`: Maps dialogue text to audio

These methods enable the frontend to display comprehensive relationship information and support advanced queries across the asset dependency graph.

Sources: [Services/SQLiteDB.cs:610-686]()

---

