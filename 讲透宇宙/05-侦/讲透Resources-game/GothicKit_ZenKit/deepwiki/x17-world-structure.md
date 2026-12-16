<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page World Structure · fetched 2026-11-16 -->

# World Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/World.hh](include/zenkit/World.hh)
- [include/zenkit/world/WayNet.hh](include/zenkit/world/WayNet.hh)
- [src/World.cc](src/World.cc)
- [src/world/WayNet.cc](src/world/WayNet.cc)
- [tests/TestWorld.cc](tests/TestWorld.cc)

</details>



This page documents the `World` class, which serves as the top-level container for ZenGin world data. The `World` aggregates all major world components including geometry, spatial organization, virtual objects, and navigation data.

For information about BSP trees used for spatial partitioning, see [BSP Trees](#3.1.2). For waypoint networks used in navigation, see [Way Networks](#3.1.3). For virtual objects that populate the world, see [VOB System Overview](#3.2.1).

---

## World Class Overview

The `World` class ([include/zenkit/World.hh:66-99]()) represents a complete ZenGin world loaded from `.ZEN` files. It aggregates five primary components plus save-game-specific data:

| Component | Type | Purpose |
|-----------|------|---------|
| `world_vobs` | `std::vector<std::shared_ptr<VirtualObject>>` | Root-level virtual objects in the world hierarchy |
| `world_mesh` | `Mesh` | Static world geometry (vertices, materials, lightmaps) |
| `world_bsp_tree` | `BspTree` | Spatial partitioning structure for collision and visibility |
| `way_net` | `std::shared_ptr<WayNet>` | Waypoint network for NPC pathfinding |
| `npcs` | `std::vector<std::shared_ptr<VNpc>>` | Active NPCs (save-games only) |
| `npc_spawns` | `std::vector<SpawnLocation>` | NPC spawn locations (save-games only) |
| `player` | `std::shared_ptr<CutscenePlayer>` | Cutscene playback state (save-games only) |
| `sky_controller` | `std::shared_ptr<SkyController>` | Weather and time-of-day state (save-games only) |

**Sources:** [include/zenkit/World.hh:66-99]()

---

## World Component Relationships

The following diagram illustrates how the `World` class aggregates its major components:

```mermaid
graph TB
    World["World"]
    
    World --> Mesh["world_mesh<br/>(Mesh)"]
    World --> BSP["world_bsp_tree<br/>(BspTree)"]
    World --> VOBs["world_vobs<br/>(vector&lt;VirtualObject&gt;)"]
    World --> WayNet["way_net<br/>(WayNet)"]
    
    subgraph "Save-Game Only Components"
        World --> NPCs["npcs<br/>(vector&lt;VNpc&gt;)"]
        World --> Spawns["npc_spawns<br/>(vector&lt;SpawnLocation&gt;)"]
        World --> Player["player<br/>(CutscenePlayer)"]
        World --> Sky["sky_controller<br/>(SkyController)"]
    end
    
    Mesh --> Vertices["vertices<br/>features<br/>materials"]
    Mesh --> Polygons["polygons"]
    
    BSP --> Nodes["nodes"]
    BSP --> Sectors["sectors"]
    BSP --> PolyIndices["polygon_indices"]
    
    VOBs --> Children["children<br/>(recursive hierarchy)"]
    
    WayNet --> Points["points<br/>(waypoints)"]
    WayNet --> Edges["edges<br/>(connections)"]
    
    Spawns --> SpawnNPC["npc<br/>position<br/>timer"]
```

**Sources:** [include/zenkit/World.hh:76-98](), [src/World.cc:56-173]()

---

## Archive Format Structure

Worlds are serialized in ZenGin archive format within an `oCWorld:zCWorld` root object. The archive contains multiple named sections that are loaded in sequence.

### Section Layout

```mermaid
flowchart TB
    Start["ReadArchive::from()"]
    Root["Read object 'oCWorld:zCWorld'"]
    
    Start --> Root
    Root --> MeshBsp["Section: 'MeshAndBsp'"]
    Root --> VobTree["Section: 'VobTree'"]
    Root --> WayNetSec["Section: 'WayNet'"]
    Root --> EndMark["Section: 'EndMarker'"]
    
    MeshBsp --> BSPVer["BSP version (uint32)"]
    MeshBsp --> Size["Size (uint32)"]
    MeshBsp --> MeshData["Mesh chunks"]
    MeshBsp --> BSPData["BSP tree data"]
    
    BSPVer --> VersionCheck{"Version?"}
    VersionCheck -->|"0x2090000"| G1["Gothic 1"]
    VersionCheck -->|"0x4090000"| G2["Gothic 2"]
    
    VobTree --> ChildCount["childs0 (int)"]
    ChildCount --> ParseVOBs["parse_vob_tree() for each child"]
    
    WayNetSec --> WayNetData["WayNet::load()"]
    
    subgraph "Save-Game Only"
        Root -.-> CutPlayer["Section: 'CutscenePlayer'"]
        Root -.-> SkyCtrl["Section: 'SkyCtrl'"]
        EndMark -.-> NPCData["NPC array"]
        NPCData -.-> SpawnData["Spawn location array"]
        SpawnData -.-> SpawnFlags["Spawn flags"]
    end
```

**Sources:** [src/World.cc:56-173](), [src/World.cc:23-46]()

### Loading Sequence

The `World::load()` method follows this sequence:

1. **Version Detection** ([src/World.cc:23-46]()): The `determine_world_version()` function scans for the `MeshAndBsp` section and reads the BSP version identifier to distinguish Gothic 1 (`0x2090000`) from Gothic 2 (`0x4090000`).

2. **Root Object Validation** ([src/World.cc:61-63]()): Verify the root archive object is `oCWorld:zCWorld`.

3. **Section Processing** ([src/World.cc:77-148]()): Iterate through child objects and dispatch to appropriate handlers based on `object_name`:

   | Section Name | Handler | Description |
   |--------------|---------|-------------|
   | `MeshAndBsp` | Lines 89-114 | Load mesh geometry and BSP tree |
   | `VobTree` | Lines 115-127 | Load virtual object hierarchy |
   | `WayNet` | Line 129 | Load waypoint network |
   | `CutscenePlayer` | Lines 130-131 | Load cutscene state (save-game) |
   | `SkyCtrl` | Lines 132-133 | Load weather state (save-game) |
   | `EndMarker` | Lines 134-136 | Marks end of world sections |

4. **Save-Game Extensions** ([src/World.cc:150-173]()): If the archive is a save-game (`ReadArchive::is_save_game()`), load additional NPC data, spawn locations, and spawn configuration.

**Sources:** [src/World.cc:48-174]()

---

## MeshAndBsp Section Details

The `MeshAndBsp` section contains both mesh geometry and BSP tree data in a complex binary format:

```mermaid
flowchart LR
    Start["MeshAndBsp section start"]
    
    Start --> Ver["read_uint()<br/>BSP version"]
    Ver --> Size["read_uint()<br/>section size"]
    Size --> SavePos["Save mesh_offset"]
    
    SavePos --> ScanChunks["Scan for chunk 0xB060<br/>(end of mesh data)"]
    ScanChunks --> LoadBSP["world_bsp_tree.load()"]
    LoadBSP --> SaveEnd["Save end position"]
    
    SaveEnd --> SeekMesh["Seek back to mesh_offset"]
    SeekMesh --> LoadMesh["world_mesh.load()<br/>with BSP leaf_polygons"]
    LoadMesh --> SeekEnd["Seek to end position"]
```

The loader reads the BSP version and size, then scans forward to find the end of the mesh data (marked by chunk type `0xB060`). It loads the BSP tree first, then seeks back to load the mesh using polygon indices from the BSP tree's `leaf_polygons`.

**Special handling for XZEN worlds:** If the archive header has `user == "XZEN"`, wide vertex indices are forced ([src/World.cc:103-106]()).

**Sources:** [src/World.cc:89-114]()

---

## Save Game vs Regular World

Save-games extend the world format with runtime state data:

| Feature | Regular World | Save-Game |
|---------|---------------|-----------|
| MeshAndBsp section | ✓ Included | ✗ Omitted |
| VobTree section | ✓ Static VObs | ✓ Runtime VOb state |
| NPC array | ✗ Not present | ✓ Active NPCs |
| Spawn locations | ✗ Not present | ✓ Spawn points with timers |
| CutscenePlayer | ✗ Not present | ✓ Playback state |
| SkyController | ✗ Not present | ✓ Weather/time state |

The save-game check is performed using `ReadArchive::is_save_game()` ([src/World.cc:150]()).

**Sources:** [src/World.cc:150-173](), [src/World.cc:176-246]()

---

## Supporting Types

### CutscenePlayer

The `CutscenePlayer` ([include/zenkit/World.hh:19-32]()) tracks cutscene playback state in save-games:

```cpp
struct CutscenePlayer : Object {
    int32_t last_process_day;
    int32_t last_process_hour;
    std::vector<std::weak_ptr<CutsceneContext>> playlists;
};
```

It stores the last time cutscenes were processed (day and hour) and maintains a list of active cutscene contexts.

**Sources:** [include/zenkit/World.hh:19-32](), [src/World.cc:253-271]()

### SkyController

The `SkyController` ([include/zenkit/World.hh:34-57]()) manages weather and time-of-day:

```cpp
struct SkyController : Object {
    float master_time;
    float rain_weight;
    float rain_start;
    float rain_stop;
    float rain_sct_timer;
    float rain_snd_vol;
    float day_ctr;
    
    // Gothic 2 only:
    float fade_scale;
    bool render_lightning;
    bool is_raining;
    int rain_ctr;
};
```

Gothic 2 adds additional rain rendering controls ([src/World.cc:282-287]()).

**Sources:** [include/zenkit/World.hh:34-57](), [src/World.cc:273-305]()

### SpawnLocation

The `SpawnLocation` structure ([include/zenkit/World.hh:59-63]()) defines an NPC spawn point:

```cpp
struct SpawnLocation {
    std::shared_ptr<VNpc> npc;  // NPC instance to spawn
    Vec3 position;               // Spawn position
    float timer;                 // Respawn timer
};
```

**Sources:** [include/zenkit/World.hh:59-63](), [src/World.cc:162-166]()

---

## Version Handling

### Automatic Version Detection

The `World::load(Read* r)` overload ([src/World.cc:48-54]()) automatically detects the world version by:

1. Saving the current stream position
2. Calling `determine_world_version()` to scan for the BSP version
3. Seeking back to the start
4. Loading with the detected version

**Warning:** Automatic detection fails for save-games, which throw a `ParserError` ([src/World.cc:27]()).

### Manual Version Loading

The `World::load(Read* r, GameVersion version)` overload ([src/World.cc:56-71]()) accepts an explicit version parameter, bypassing automatic detection.

### Version Differences

| Aspect | Gothic 1 | Gothic 2 |
|--------|----------|----------|
| BSP version | `0x2090000` | `0x4090000` |
| SkyController fields | Base fields only | Adds `fade_scale`, `render_lightning`, `is_raining`, `rain_ctr` |
| NPC spawn flags | Not present | Includes `npc_spawn_flags` |

**Sources:** [src/World.cc:12-13](), [src/World.cc:170-172](), [src/World.cc:282-287]()

---

## Loading Example Flow

The following diagram shows the complete loading process for a Gothic 1 world file:

```mermaid
sequenceDiagram
    participant Client
    participant World
    participant Archive as ReadArchive
    participant Stream as Read*
    
    Client->>World: load(stream)
    World->>Stream: tell() - save position
    World->>World: determine_world_version()
    World->>Archive: ReadArchive::from()
    Archive->>Archive: scan for MeshAndBsp
    Archive->>Stream: read_uint() - BSP version
    World->>World: version = GOTHIC_1
    World->>Stream: seek(saved position)
    
    World->>Archive: read_object_begin()
    Archive-->>World: oCWorld:zCWorld
    
    loop For each section
        World->>Archive: read_object_begin()
        Archive-->>World: section header
        
        alt MeshAndBsp
            World->>Stream: read_uint() - BSP version
            World->>Stream: read_uint() - size
            World->>Stream: scan for 0xB060
            World->>World: world_bsp_tree.load()
            World->>World: world_mesh.load()
        else VobTree
            World->>Archive: read_int() - childs0
            loop For each root VOb
                World->>World: parse_vob_tree()
            end
        else WayNet
            World->>Archive: read_object<WayNet>()
        else EndMarker
            break End of sections
        end
        
        World->>Archive: read_object_end()
    end
    
    World-->>Client: World loaded
```

**Sources:** [src/World.cc:48-148]()

---

## API Reference

### Core Methods

| Method | Purpose |
|--------|---------|
| `GameVersion load(Read* r)` | Load world with automatic version detection |
| `void load(Read* r, GameVersion version)` | Load world with explicit version |
| `void load(ReadArchive& r, GameVersion version)` | Load from archive object |
| `void save(WriteArchive& w, GameVersion version)` | Save world to archive |

### Implementation Notes

- **Object chunking:** Each section is a named object in the archive, allowing forward-compatible skipping of unknown sections ([src/World.cc:139-147]()).
- **Error handling:** Partial parsing is logged as warnings rather than errors ([src/World.cc:67-69]()).
- **Reference sharing:** VObs in the tree may reference the same `WayPoint` instances, managed via `std::shared_ptr` ([src/world/WayNet.cc:43-44]()).

**Sources:** [include/zenkit/World.hh:69-74](), [src/World.cc:48-247]()

---

