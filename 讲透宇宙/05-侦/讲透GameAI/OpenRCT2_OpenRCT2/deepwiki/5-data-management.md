<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRCT2/OpenRCT2 · page 5 Data Management · fetched 2026-11-12 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2/Editor.h
- src/openrct2/EditorObjectSelectionSession.cpp
- src/openrct2/EditorObjectSelectionSession.h
- src/openrct2/GameStateSnapshots.cpp
- src/openrct2/Identifiers.h
- src/openrct2/object/Object.cpp
- src/openrct2/object/Object.h
- src/openrct2/object/ObjectFactory.cpp
- src/openrct2/object/ObjectList.cpp
- src/openrct2/object/ObjectList.h
- src/openrct2/object/ObjectManager.cpp
- src/openrct2/object/ObjectManager.h
- src/openrct2/object/ObjectRepository.cpp
- src/openrct2/object/ObjectRepository.h
- src/openrct2/object/RideObject.cpp
- src/openrct2/object/RideObject.h
- src/openrct2/peep/GuestPathfinding.cpp
- src/openrct2/rct1/S4Importer.cpp
- src/openrct2/rct2/S6Importer.cpp
- src/openrct2/ride/CableLift.cpp
- src/openrct2/ride/Ride.cpp
- src/openrct2/ride/Ride.h
- src/openrct2/ride/RideEntry.h
- src/openrct2/ride/RideRatings.cpp
- src/openrct2/ride/RideRatings.h
- src/openrct2/ride/RideTypes.h
- src/openrct2/ride/TrackDesignRepository.cpp
- src/openrct2/ride/TrackDesignRepository.h
- src/openrct2/ride/Vehicle.cpp
- src/openrct2/ride/Vehicle.h
- src/openrct2/scenario/ScenarioRepository.cpp
- src/openrct2/scenario/ScenarioRepository.h
- src/openrct2/scenario/ScenarioSources.cpp
- src/openrct2/scenario/ScenarioSources.h
- test/tests/Pathfinding.cpp
- test/tests/S6ImportExportTests.cpp

</details>



OpenRCT2's data management system handles the storage, retrieval, and persistence of game assets, save files, and maintains compatibility with legacy RollerCoaster Tycoon formats. This system encompasses object management for rides, scenery, and other game assets, native save/load functionality, and import/export capabilities for RCT1 and RCT2 files.

For information about the configuration and settings persistence, see [Configuration System](#2.1). For details about the scripting system's data interfaces, see [Plugin System](#7).

## Object Repository System

The `ObjectRepository` serves as the central registry for all game objects including rides, scenery, paths, and other assets. It provides a unified interface for discovering, indexing, and accessing objects from multiple sources.

### Object Repository Architecture

```mermaid
graph TB
    subgraph "Object Discovery"
        OFI["ObjectFileIndex<br/>File System Scanner"]
        SCAN["Scanner<br/>Directory Traversal"]
        CACHE["Index Cache<br/>.cache/objects"]
    end
    
    subgraph "Object Repository Core"
        OR["ObjectRepository<br/>Central Registry"]
        ORI["ObjectRepositoryItem<br/>Metadata Storage"]
        IDX_MAP["ObjectIdentifierMap<br/>String -> Index"]
        ENTRY_MAP["ObjectEntryMap<br/>RCTObjectEntry -> Index"]
    end
    
    subgraph "Object Sources"
        DAT[".dat files<br/>Legacy Objects"]
        JSON[".json files<br/>New Format"]
        POB[".pob/.parkobj<br/>Packed Objects"]
        ZIP["ZIP Archives<br/>Object Bundles"]
    end
    
    subgraph "Object Factory"
        OF["ObjectFactory<br/>Object Creation"]
        LEGACY["CreateObjectFromLegacyFile"]
        JSON_F["CreateObjectFromJsonFile"]
        ZIP_F["CreateObjectFromZipFile"]
    end
    
    SCAN --> OFI
    OFI --> CACHE
    OFI --> OR
    OR --> ORI
    OR --> IDX_MAP
    OR --> ENTRY_MAP
    
    DAT --> OF
    JSON --> OF
    POB --> OF
    ZIP --> OF
    
    OF --> LEGACY
    OF --> JSON_F
    OF --> ZIP_F
    
    OR --> OF
```

The `ObjectFileIndex` class scans configured directories for object files and maintains a cached index. It inherits from `FileIndex` and specializes in object file types with the pattern `*.dat;*.pob;*.json;*.parkobj`.

**Sources:** [src/openrct2/object/ObjectRepository.cpp:75-94](), [src/openrct2/object/ObjectFactory.cpp:1-50]()

### Object Loading and Management

```mermaid
graph TB
    subgraph "Runtime Object Management"
        OM["ObjectManager<br/>Runtime Object Store"]
        LOADED["_loadedObjects<br/>Array per ObjectType"]
        RIDE_MAP["_rideTypeToObjectMap<br/>Ride Type Mapping"]
    end
    
    subgraph "Object Lifecycle"
        OTL["ObjectToLoad<br/>Loading Queue Item"]
        REPO_ITEM["RepositoryItem<br/>Metadata"]
        LOADED_OBJ["LoadedObject<br/>Runtime Instance"]
    end
    
    subgraph "Object Types"
        RIDE_OBJ["RideObject<br/>Ride Definitions"]
        SCENERY_OBJ["SceneryObject<br/>Small/Large Scenery"]
        PATH_OBJ["PathObject<br/>Footpath Types"]
        WALL_OBJ["WallObject<br/>Wall Scenery"]
    end
    
    OR --> OM
    OM --> LOADED
    OM --> RIDE_MAP
    
    OM --> OTL
    OTL --> REPO_ITEM
    OTL --> LOADED_OBJ
    
    LOADED_OBJ --> RIDE_OBJ
    LOADED_OBJ --> SCENERY_OBJ
    LOADED_OBJ --> PATH_OBJ
    LOADED_OBJ --> WALL_OBJ
```

The `ObjectManager` maintains arrays of loaded objects organized by `ObjectType` and provides lookup tables for efficient runtime access. Objects are loaded on-demand and cached in memory for the duration of the game session.

**Sources:** [src/openrct2/object/ObjectManager.cpp:56-78](), [src/openrct2/object/ObjectManager.h:1-50]()

## Save/Load System

OpenRCT2 uses a native park file format for saving and loading game states, distinct from the legacy RCT formats. The system handles complete game state serialization including entities, tile elements, and park data.

### Park File Structure

```mermaid
graph TB
    subgraph "ParkFile Format"
        HEADER["Park File Header<br/>Version & Metadata"]
        OBJECTS["Required Objects<br/>Object Dependencies"]
        GAMESTATE["Game State<br/>Core Game Data"]
        ENTITIES["Entity Data<br/>Guests, Staff, Vehicles"]
        TILES["Tile Elements<br/>World Geometry"]
    end
    
    subgraph "Serialization System"
        DS["DataSerialiser<br/>Binary Serialization"]
        STREAM["IStream<br/>Data Stream Interface"]
        COMPRESS["Compression<br/>Optional Compression"]
    end
    
    subgraph "Game State Components"
        PARK["Park Data<br/>Settings & Stats"]
        RIDES["Ride Instances<br/>Ride State"]
        FINANCE["Financial Data<br/>Money & History"]
        RESEARCH["Research Progress<br/>Available Items"]
    end
    
    HEADER --> DS
    OBJECTS --> DS
    GAMESTATE --> DS
    ENTITIES --> DS
    TILES --> DS
    
    DS --> STREAM
    STREAM --> COMPRESS
    
    GAMESTATE --> PARK
    GAMESTATE --> RIDES
    GAMESTATE --> FINANCE
    GAMESTATE --> RESEARCH
```

**Sources:** [src/openrct2/park/ParkFile.h:1-50](), [src/openrct2/GameStateSnapshots.cpp:42-56]()

### Entity Serialization

The save system handles complex entity hierarchies through a unified serialization interface. Each entity type implements its own `Serialise` method for persistence.

```mermaid
graph TB
    subgraph "Entity Persistence"
        ESS["EntitySnapshot<br/>Serialization Container"]
        GSS["GameStateSnapshot_t<br/>Complete State Snapshot"]
        SPRITE_STREAM["storedSprites<br/>MemoryStream"]
    end
    
    subgraph "Entity Types"
        VEHICLE["Vehicle<br/>Ride Vehicles"]
        GUEST["Guest<br/>Park Visitors"]
        STAFF["Staff<br/>Park Employees"]
        EFFECTS["Effects<br/>Visual Effects"]
    end
    
    subgraph "Serialization Methods"
        V_SER["Vehicle::Serialise"]
        G_SER["Guest::Serialise"]
        S_SER["Staff::Serialise"]
        E_SER["Effect::Serialise"]
    end
    
    GSS --> ESS
    ESS --> SPRITE_STREAM
    
    VEHICLE --> V_SER
    GUEST --> G_SER
    STAFF --> S_SER
    EFFECTS --> E_SER
    
    V_SER --> ESS
    G_SER --> ESS
    S_SER --> ESS
    E_SER --> ESS
```

**Sources:** [src/openrct2/GameStateSnapshots.cpp:74-158](), [src/openrct2/ride/Vehicle.h:280]()

## Import/Export System

OpenRCT2 maintains compatibility with original RollerCoaster Tycoon file formats through specialized importers that convert legacy data structures to the modern format.

### RCT1/RCT2 Import Pipeline

```mermaid
graph TB
    subgraph "Legacy File Formats"
        SC4[".sc4 files<br/>RCT1 Scenarios"]
        SV4[".sv4 files<br/>RCT1 Saved Games"]
        SC6[".sc6 files<br/>RCT2 Scenarios"]
        SV6[".sv6 files<br/>RCT2 Saved Games"]
    end
    
    subgraph "Import System"
        S4IMP["S4Importer<br/>RCT1 Import"]
        S6IMP["S6Importer<br/>RCT2 Import"]
        SAWYER["SawyerChunkReader<br/>Legacy Decoding"]
    end
    
    subgraph "Data Conversion"
        OBJECT_MAP["Object Mapping<br/>Legacy to Modern"]
        ENTITY_CONV["Entity Conversion<br/>Structure Migration"]
        TILE_CONV["Tile Conversion<br/>World Import"]
    end
    
    subgraph "Modern Format"
        GAMESTATE["GameState_t<br/>Current Format"]
        OBJECTS["Object Repository<br/>Modern Objects"]
    end
    
    SC4 --> S4IMP
    SV4 --> S4IMP
    SC6 --> S6IMP
    SV6 --> S6IMP
    
    S4IMP --> SAWYER
    S6IMP --> SAWYER
    
    S4IMP --> OBJECT_MAP
    S6IMP --> OBJECT_MAP
    OBJECT_MAP --> ENTITY_CONV
    ENTITY_CONV --> TILE_CONV
    
    TILE_CONV --> GAMESTATE
    OBJECT_MAP --> OBJECTS
```

**Sources:** [src/openrct2/rct1/S4Importer.cpp:99-147](), [src/openrct2/rct2/S6Importer.cpp:101-123]()

### Object Compatibility Mapping

The import system maintains complex mapping tables to convert RCT1/RCT2 hard-coded object types to OpenRCT2's dynamic object system.

```mermaid
graph TB
    subgraph "RCT1 Compatibility"
        S4["S4 Data Structure"]
        RIDE_MAP["_rideTypeToRideEntryMap<br/>Ride Type Conversion"]
        SCENERY_MAP["_smallSceneryTypeToEntryMap<br/>Scenery Mapping"]
        PATH_MAP["_pathTypeToEntryMap<br/>Path Conversion"]
    end
    
    subgraph "RCT2 Compatibility"
        S6["S6 Data Structure"]
        PATH_SURFACE["_pathToSurfaceMap<br/>Path Surface Mapping"]
        TERRAIN_MAP["_terrainSurfaceEntries<br/>Terrain Mapping"]
    end
    
    subgraph "Modern Object System"
        ENTRY_LIST["RCT12::EntryList<br/>Dynamic Entry Lists"]
        OBJ_REPO["ObjectRepository<br/>Modern Object Store"]
    end
    
    S4 --> RIDE_MAP
    S4 --> SCENERY_MAP
    S4 --> PATH_MAP
    
    S6 --> PATH_SURFACE
    S6 --> TERRAIN_MAP
    
    RIDE_MAP --> ENTRY_LIST
    SCENERY_MAP --> ENTRY_LIST
    PATH_MAP --> ENTRY_LIST
    PATH_SURFACE --> ENTRY_LIST
    TERRAIN_MAP --> ENTRY_LIST
    
    ENTRY_LIST --> OBJ_REPO
```

**Sources:** [src/openrct2/rct1/S4Importer.cpp:123-137](), [src/openrct2/rct2/S6Importer.cpp:112-117]()

## Track Design Management

The track design system provides a repository for saved ride layouts, enabling players to save, share, and reuse track designs across different parks.

### Track Design Repository

```mermaid
graph TB
    subgraph "Track Design Storage"
        TDR["TrackDesignRepository<br/>Design Management"]
        TDI["TrackDesignFileIndex<br/>File Indexing"]
        CACHE["Track Design Cache<br/>Metadata Storage"]
    end
    
    subgraph "Track Design Files"
        TD4[".td4 files<br/>RCT1 Designs"]
        TD6[".td6 files<br/>RCT2 Designs"]
        JSON_TD[".json files<br/>Modern Designs"]
    end
    
    subgraph "Track Design Data"
        TD_META["TrackDesign Metadata<br/>Name, Type, Stats"]
        TD_ELEMENTS["Track Elements<br/>Layout Data"]
        TD_SCENERY["Scenery Elements<br/>Associated Decoration"]
    end
    
    TDR --> TDI
    TDI --> CACHE
    
    TD4 --> TDR
    TD6 --> TDR
    JSON_TD --> TDR
    
    TDR --> TD_META
    TDR --> TD_ELEMENTS
    TDR --> TD_SCENERY
```

**Sources:** [src/openrct2/ride/TrackDesignRepository.cpp:1-50]()

## Scenario Management

The scenario repository manages available scenarios, handling both official scenarios from the original games and custom user-created content.

### Scenario Repository System

```mermaid
graph TB
    subgraph "Scenario Discovery"
        SR["ScenarioRepository<br/>Scenario Management"]
        SFI["ScenarioFileIndex<br/>File Scanner"]
        SS["ScenarioSources<br/>Official Scenario Metadata"]
    end
    
    subgraph "Scenario Types"
        OFFICIAL["Official Scenarios<br/>RCT1/RCT2 Built-in"]
        CUSTOM["Custom Scenarios<br/>User Created"]
        DOWNLOADED["Downloaded Scenarios<br/>Community Content"]
    end
    
    subgraph "Scenario Data"
        INDEX_ENTRY["ScenarioIndexEntry<br/>Scenario Metadata"]
        OBJECTIVE["Objective Data<br/>Win Conditions"]
        PREVIEW["Park Preview<br/>Scenario Overview"]
    end
    
    SR --> SFI
    SR --> SS
    
    SFI --> OFFICIAL
    SFI --> CUSTOM
    SFI --> DOWNLOADED
    
    SR --> INDEX_ENTRY
    INDEX_ENTRY --> OBJECTIVE
    INDEX_ENTRY --> PREVIEW
```

**Sources:** [src/openrct2/scenario/ScenarioRepository.cpp:1-50](), [src/openrct2/scenario/ScenarioSources.cpp:1-50]()

## Data Persistence Architecture

The overall data management system coordinates between different persistence mechanisms to provide comprehensive save/load functionality while maintaining backward compatibility.

```mermaid
graph TB
    subgraph "High-Level Interface"
        PI["ParkImporter<br/>Import Factory"]
        CTX["OpenRCT2::Context<br/>Application Context"]
        GS["GameState_t<br/>Central Game State"]
    end
    
    subgraph "Import/Export Implementations"
        S4["S4Importer<br/>RCT1 Compatibility"]
        S6["S6Importer<br/>RCT2 Compatibility"]
        PARK["ParkFileImporter<br/>Native Format"]
    end
    
    subgraph "Data Sources"
        LEGACY["Legacy Files<br/>.sc4, .sv4, .sc6, .sv6"]
        MODERN["Modern Files<br/>.park"]
        TEMP["Temporary Objects<br/>Runtime Data"]
    end
    
    subgraph "Core Systems"
        OR["ObjectRepository<br/>Asset Management"]
        OM["ObjectManager<br/>Runtime Objects"]
        SR["ScenarioRepository<br/>Scenario Catalog"]
    end
    
    CTX --> PI
    PI --> S4
    PI --> S6
    PI --> PARK
    
    S4 --> GS
    S6 --> GS
    PARK --> GS
    
    LEGACY --> S4
    LEGACY --> S6
    MODERN --> PARK
    
    CTX --> OR
    OR --> OM
    CTX --> SR
    
    OM --> GS
```

**Sources:** [src/openrct2/Context.h:1-50](), [src/openrct2/ParkImporter.h:1-50](), [src/openrct2/GameState.h:1-50]()

---

