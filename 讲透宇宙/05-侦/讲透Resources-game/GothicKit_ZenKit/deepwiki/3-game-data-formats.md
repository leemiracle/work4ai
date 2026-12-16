<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · page 3 Game Data Formats · fetched 2026-11-16 -->

# Game Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/World.hh](include/zenkit/World.hh)
- [include/zenkit/vobs/Camera.hh](include/zenkit/vobs/Camera.hh)
- [include/zenkit/vobs/Light.hh](include/zenkit/vobs/Light.hh)
- [include/zenkit/vobs/Misc.hh](include/zenkit/vobs/Misc.hh)
- [include/zenkit/vobs/Trigger.hh](include/zenkit/vobs/Trigger.hh)
- [include/zenkit/vobs/Zone.hh](include/zenkit/vobs/Zone.hh)
- [include/zenkit/world/WayNet.hh](include/zenkit/world/WayNet.hh)
- [mkdocs.yml](mkdocs.yml)
- [src/World.cc](src/World.cc)
- [src/vobs/Light.cc](src/vobs/Light.cc)
- [src/vobs/Trigger.cc](src/vobs/Trigger.cc)
- [src/world/WayNet.cc](src/world/WayNet.cc)
- [tests/TestWorld.cc](tests/TestWorld.cc)

</details>



ZenKit provides parsers and serializers for all major Gothic game file formats. This page documents the categories of supported formats, their relationships, and the class architecture used to represent them in memory.

For detailed information about the I/O and serialization infrastructure, see [Core Systems](#2). For specifics about individual format categories, see the child pages: [World Data](#3.1), [Virtual Objects](#3.2), [3D Assets](#3.3), [Daedalus Scripting](#3.4), and [Cutscenes and Narrative](#3.5).

## Format Categories

Gothic's data files are organized into five primary categories, each serving distinct purposes in the game engine:

| Category | File Extensions | Purpose | Primary Classes |
|----------|----------------|---------|-----------------|
| **Container Formats** | `.VDF`, `.ZEN` | Archive packaging and world definition | `Vfs`, `World` |
| **3D Asset Formats** | `.MDL`, `.MDH`, `.MDM`, `.MAN`, `.MSH`, `.MRM`, `.MMB`, `.TEX` | Geometry, animations, textures | `Mesh`, `Model`, `MultiResolutionMesh`, `ModelMesh`, `Texture` |
| **Script & Control** | `.DAT`, `.MDS`, `.MSB` | Game logic and animation sequencing | `DaedalusScript`, `ModelScript` |
| **Visual Content** | `.FNT` | Fonts and UI elements | `Font` |
| **Narrative Content** | `.BIN`, `.CSL`, `.LSC` | Cutscenes and dialog | `CutsceneLibrary`, `CutsceneContext` |

**Sources:** [include/zenkit/World.hh:1-100](), Diagram 3 from system architecture

## Format Architecture

The following diagram illustrates how different file formats relate to each other and which classes handle their parsing:

```mermaid
graph TB
    subgraph VFS["VFS Container Layer"]
        VDF[".VDF Files<br/>Vfs::mount_disk()"]
    end
    
    subgraph World["World Container"]
        ZEN[".ZEN Files<br/>World::load()"]
        WorldMesh["Mesh<br/>World::world_mesh"]
        WorldBSP["BspTree<br/>World::world_bsp_tree"]
        WorldWayNet["WayNet<br/>World::way_net"]
        WorldVOBs["VirtualObject tree<br/>World::world_vobs"]
    end
    
    subgraph VOBTypes["Virtual Object Types"]
        VObject["VirtualObject<br/>(base class)"]
        VLight["VLight"]
        VZone["VZoneMusic<br/>VZoneFog"]
        VTrigger["VTrigger<br/>VMover"]
        VNpc["VNpc"]
        VItem["VItem"]
    end
    
    subgraph Assets3D["3D Asset Files"]
        MSH[".MSH<br/>Mesh::load()"]
        MDL[".MDL<br/>Model::load()"]
        TEX[".TEX<br/>Texture::load()"]
        MAN[".MAN<br/>ModelAnimation::load()"]
        MDS[".MDS/.MSB<br/>ModelScript::load()"]
    end
    
    subgraph Scripts["Script Files"]
        DAT[".DAT<br/>DaedalusScript::load()"]
        VM["DaedalusVm"]
    end
    
    subgraph Cutscenes["Cutscene Files"]
        CSL[".BIN/.CSL/.LSC<br/>CutsceneLibrary::load()"]
        CSContext["CutsceneContext"]
    end
    
    VDF -.->|contains| ZEN
    VDF -.->|contains| MSH
    VDF -.->|contains| MDL
    VDF -.->|contains| DAT
    VDF -.->|contains| CSL
    
    ZEN -->|contains| WorldMesh
    ZEN -->|contains| WorldBSP
    ZEN -->|contains| WorldWayNet
    ZEN -->|contains| WorldVOBs
    
    WorldVOBs -->|tree of| VObject
    VObject -->|specializes to| VLight
    VObject -->|specializes to| VZone
    VObject -->|specializes to| VTrigger
    VObject -->|specializes to| VNpc
    VObject -->|specializes to| VItem
    
    VObject -.->|may reference| MDL
    VObject -.->|may reference| TEX
    
    DAT -->|executes in| VM
    
    CSL -->|contains| CSContext
```

**Sources:** [include/zenkit/World.hh:65-99](), [include/zenkit/vobs/VirtualObject.hh](), [src/World.cc:56-174]()

## Core Format Classes

### World Container

The `World` class ([include/zenkit/World.hh:66-99]()) serves as the primary container for level data. It aggregates:

- **Mesh geometry** (`Mesh world_mesh`) - Static world geometry with materials and lightmaps
- **BSP tree** (`BspTree world_bsp_tree`) - Spatial partitioning for collision and rendering
- **Waypoint network** (`WayNet way_net`) - Navigation graph for NPCs
- **Virtual objects** (`std::vector<std::shared_ptr<VirtualObject>> world_vobs`) - Dynamic game entities

The `World::load()` method ([src/World.cc:56-174]()) orchestrates parsing of these subsystems from a `.ZEN` archive:

```mermaid
graph LR
    subgraph "World::load() Processing"
        ReadZEN["Read .ZEN Archive<br/>ReadArchive::from()"]
        ParseMesh["Parse 'MeshAndBsp'<br/>world_mesh.load()<br/>world_bsp_tree.load()"]
        ParseVOBs["Parse 'VobTree'<br/>parse_vob_tree()"]
        ParseWayNet["Parse 'WayNet'<br/>way_net->load()"]
        ParseCS["Parse 'CutscenePlayer'<br/>(save games only)"]
        ParseSky["Parse 'SkyCtrl'<br/>(save games only)"]
    end
    
    ReadZEN --> ParseMesh
    ReadZEN --> ParseVOBs
    ReadZEN --> ParseWayNet
    ReadZEN --> ParseCS
    ReadZEN --> ParseSky
```

**Sources:** [src/World.cc:56-174](), [include/zenkit/World.hh:66-99]()

### Virtual Objects (VOBs)

Virtual Objects are the base class for all dynamic entities in Gothic worlds. The inheritance hierarchy includes over 50 specialized types:

| Base Class | Key Derivatives | File Location |
|------------|----------------|---------------|
| `VirtualObject` | All VOB types | [include/zenkit/vobs/VirtualObject.hh]() |
| `VTrigger` | `VMover`, `VTriggerScript`, `VTriggerList` | [include/zenkit/vobs/Trigger.hh]() |
| `VZoneMusic` | `VZoneMusicDefault` | [include/zenkit/vobs/Zone.hh]() |
| `VLight` | (no derivatives) | [include/zenkit/vobs/Light.hh]() |
| `VNpc` | (no derivatives) | [include/zenkit/vobs/Misc.hh:441-599]() |

Common VOB properties ([include/zenkit/vobs/VirtualObject.hh]()):
- `position`, `rotation` - Spatial transform
- `bbox` - Bounding box
- `visual_name` - Reference to visual asset (model/mesh)
- `cd_static`, `cd_dynamic` - Collision detection flags
- `children` - Hierarchical child VOBs

**Sources:** [include/zenkit/vobs/VirtualObject.hh](), [include/zenkit/vobs/Trigger.hh](), [include/zenkit/vobs/Misc.hh](), [include/zenkit/vobs/Light.hh](), [include/zenkit/vobs/Zone.hh]()

## Serialization Infrastructure

All game data formats share a common serialization infrastructure based on the `Object` base class and archive readers/writers:

```mermaid
graph TB
    subgraph "Serialization Base Classes"
        Object["Object<br/>(abstract base)"]
        ReadArch["ReadArchive<br/>(ASCII/Binary/Binsafe)"]
        WriteArch["WriteArchive<br/>(ASCII/Binary/Binsafe)"]
    end
    
    subgraph "Format Classes Implement"
        World["World::load()<br/>World::save()"]
        VOB["VirtualObject::load()<br/>VirtualObject::save()"]
        WayNet["WayNet::load()<br/>WayNet::save()"]
        Mesh["Mesh::load()<br/>Mesh::save()"]
    end
    
    Object -.->|"requires implementation"| World
    Object -.->|"requires implementation"| VOB
    Object -.->|"requires implementation"| WayNet
    Object -.->|"requires implementation"| Mesh
    
    ReadArch -->|"reads from"| World
    ReadArch -->|"reads from"| VOB
    ReadArch -->|"reads from"| WayNet
    
    WriteArch -->|"writes to"| World
    WriteArch -->|"writes to"| VOB
    WriteArch -->|"writes to"| WayNet
```

**Sources:** [include/zenkit/Object.hh](), [include/zenkit/Archive.hh]()

### Object System

The `Object` base class defines the serialization interface ([include/zenkit/Object.hh]()):

- `void load(ReadArchive& r, GameVersion version)` - Deserialize from archive
- `void save(WriteArchive& w, GameVersion version) const` - Serialize to archive
- `ObjectType get_object_type() const` - Return type identifier
- `uint16_t get_version_identifier(GameVersion game) const` - Return version code

Each format class (e.g., `World`, `VNpc`, `WayPoint`) derives from `Object` and implements these methods.

### Archive Formats

ZenKit supports three variants of ZenGin archives ([Core Systems - Archive Formats](#2.2.1)):

| Format | Identifier | Use Case |
|--------|-----------|----------|
| **ASCII** | `"ZenGin Archive"` | Human-readable, debugging |
| **Binary** | `0x01` | Compact storage |
| **BinSafe** | `0xD1` | Save games, runtime state |

The archive system automatically detects the format type during parsing. Save games use the BinSafe format and include additional runtime state not present in level files.

**Sources:** [include/zenkit/Archive.hh](), Documentation

## Format-to-Class Mapping

The following table maps file extensions to their primary parsing classes:

| Extension | Primary Class | Load Method | Description |
|-----------|---------------|-------------|-------------|
| `.ZEN` | `World` | `World::load()` | Complete level definition |
| `.MSH` | `Mesh` | `Mesh::load()` | Static geometry |
| `.MDL` | `Model` | `Model::load()` | Animated models |
| `.MDH` | `ModelHierarchy` | `ModelHierarchy::load()` | Skeleton structure |
| `.MDM` | `ModelMesh` | `ModelMesh::load()` | Model geometry |
| `.MAN` | `ModelAnimation` | `ModelAnimation::load()` | Keyframe animations |
| `.MDS` | `ModelScript` | `ModelScript::load()` | Animation sequences (ASCII) |
| `.MSB` | `ModelScript` | `ModelScript::load()` | Animation sequences (Binary) |
| `.MRM` | `MultiResolutionMesh` | `MultiResolutionMesh::load()` | LOD meshes |
| `.MMB` | `MorphMesh` | `MorphMesh::load()` | Facial animations |
| `.TEX` | `Texture` | `Texture::load()` | Compressed textures |
| `.FNT` | `Font` | `Font::load()` | Font definitions |
| `.DAT` | `DaedalusScript` | `DaedalusScript::load()` | Compiled bytecode |
| `.BIN` | `CutsceneLibrary` | `CutsceneLibrary::load()` | Cutscene definitions |
| `.VDF` | `Vfs` | `Vfs::mount_disk()` | Archive container |

**Sources:** [include/zenkit/World.hh](), [include/zenkit/Mesh.hh](), [include/zenkit/Model.hh](), [include/zenkit/Texture.hh](), [include/zenkit/Font.hh](), [include/zenkit/DaedalusScript.hh](), [include/zenkit/CutsceneLibrary.hh](), [include/zenkit/Vfs.hh]()

## Version Handling

Gothic 1 and Gothic 2 use different versions of the same formats. ZenKit handles this through the `GameVersion` enum:

```mermaid
graph LR
    subgraph "Version Detection"
        DetectVer["determine_world_version()<br/>(src/World.cc:23-46)"]
        CheckBSP["Check BSP version<br/>0x2090000 = G1<br/>0x4090000 = G2"]
    end
    
    subgraph "Version-Specific Loading"
        LoadG1["Load with<br/>GameVersion::GOTHIC_1"]
        LoadG2["Load with<br/>GameVersion::GOTHIC_2"]
    end
    
    DetectVer --> CheckBSP
    CheckBSP -->|"G1 detected"| LoadG1
    CheckBSP -->|"G2 detected"| LoadG2
```

**Sources:** [src/World.cc:23-46]()

All `load()` and `save()` methods accept a `GameVersion` parameter to handle format differences. The `World::load(Read* r)` overload ([src/World.cc:48-54]()) automatically detects the version by examining the BSP tree version header ([src/World.cc:37-38]()).

## Save Game Extensions

Save game files (BinSafe archives) contain additional runtime state not present in level files:

- **NPC state** - `World::npcs`, `World::npc_spawns` ([include/zenkit/World.hh:89-92]())
- **Trigger state** - `VTrigger::s_next_time_triggerable`, `s_count_can_be_activated` ([include/zenkit/vobs/Trigger.hh:176-179]())
- **Mover state** - `VMover::s_act_keyframe`, `s_mover_state` ([include/zenkit/vobs/Trigger.hh:313-322]())
- **Cutscene state** - `World::player` ([include/zenkit/World.hh:95]())
- **Sky state** - `World::sky_controller` ([include/zenkit/World.hh:98]())

Save game parsing is automatically enabled when `ReadArchive::is_save_game()` returns true ([src/World.cc:150-173]()).

**Sources:** [include/zenkit/World.hh:89-98](), [src/World.cc:150-173](), [include/zenkit/vobs/Trigger.hh]()

## Usage Example

Loading a world file demonstrates the typical parsing workflow:

```cpp
// Load world from file
auto in = Read::from("WORLD.ZEN");
World world;
GameVersion version = world.load(in.get());  // Auto-detect version

// Access parsed data
auto& mesh = world.world_mesh;
auto& bsp = world.world_bsp_tree;
auto& vobs = world.world_vobs;
auto& waynet = world.way_net;

// Iterate through virtual objects
for (auto& vob : vobs) {
    if (vob->get_object_type() == ObjectType::oCNpc) {
        auto npc = std::static_pointer_cast<VNpc>(vob);
        // Process NPC...
    }
}
```

**Sources:** [tests/TestWorld.cc:11-16](), [include/zenkit/World.hh:69-74]()

## Format Interdependencies

Game data formats reference each other through string identifiers and pointers:

```mermaid
graph TB
    World["World (.ZEN)"]
    VOB["VirtualObject"]
    Mesh["Mesh (.MSH)"]
    Model["Model (.MDL)"]
    Texture["Texture (.TEX)"]
    Script["DaedalusScript (.DAT)"]
    MDS["ModelScript (.MDS)"]
    
    World -->|"contains tree"| VOB
    World -->|"embeds"| Mesh
    
    VOB -->|"visual_name references"| Model
    VOB -->|"visual_name references"| Mesh
    
    Model -->|"composed of"| Mesh
    Mesh -->|"materials reference"| Texture
    
    VOB -->|"instance name references"| Script
    
    Model -->|"controlled by"| MDS
```

These references are resolved at runtime by the game engine or application code, not during parsing.

**Sources:** [include/zenkit/vobs/VirtualObject.hh](), [include/zenkit/World.hh](), [include/zenkit/Mesh.hh]()

---

