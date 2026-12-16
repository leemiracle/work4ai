<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · page 6 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/logo-square.png](assets/logo-square.png)
- [assets/logo-square.svg](assets/logo-square.svg)
- [assets/logo.png](assets/logo.png)
- [assets/logo.svg](assets/logo.svg)
- [contributing.md](contributing.md)
- [docs/assets/logo-square.png](docs/assets/logo-square.png)
- [docs/library/misc/v1.2-to-v1.3.md](docs/library/misc/v1.2-to-v1.3.md)
- [include/zenkit/vobs/Camera.hh](include/zenkit/vobs/Camera.hh)
- [include/zenkit/vobs/Light.hh](include/zenkit/vobs/Light.hh)
- [include/zenkit/vobs/Misc.hh](include/zenkit/vobs/Misc.hh)
- [include/zenkit/vobs/Trigger.hh](include/zenkit/vobs/Trigger.hh)
- [include/zenkit/vobs/Zone.hh](include/zenkit/vobs/Zone.hh)
- [mkdocs.yml](mkdocs.yml)
- [readme.md](readme.md)
- [src/vobs/Light.cc](src/vobs/Light.cc)
- [src/vobs/Trigger.cc](src/vobs/Trigger.cc)

</details>



This section provides comprehensive reference documentation for ZenKit's public C++ API. The library exposes classes and functions for parsing, manipulating, and serializing Gothic game engine file formats.

For conceptual overviews of major subsystems, see [Core Systems](#2). For practical usage examples, see [Quick Start Guide](#1.2). For information about building and integrating ZenKit into your project, see [Build System](#5.1).

## API Organization

ZenKit's API is organized into the `zenkit` namespace with several functional groups:

| API Group | Primary Classes | Purpose |
|-----------|----------------|---------|
| **I/O and Streams** | `Read`, `Write`, `ReadArchive`, `WriteArchive` | Low-level data access and serialization ([6.1](#6.1)) |
| **Virtual File System** | `Vfs`, `VfsNode` | Mounting and accessing VDF archives ([6.1](#6.1)) |
| **Virtual Objects** | `VirtualObject`, `VNpc`, `VTrigger`, `VLight`, etc. | Game entity representation ([6.2](#6.2)) |
| **World Data** | `World`, `BspTree`, `WayNet` | Level geometry and navigation ([6.3](#6.3)) |
| **3D Assets** | `Mesh`, `Model`, `ModelAnimation`, `Texture` | Rendering resources ([6.3](#6.3)) |
| **Scripting** | `DaedalusScript`, `DaedalusVm`, `DaedalusInstance` | Script execution and binding ([6.4](#6.4)) |
| **Cutscenes** | `CutsceneLibrary`, `CutsceneBlock`, `CutsceneMessage` | Dialog and narrative content ([6.3](#6.3)) |

All public API types are defined in headers under [include/zenkit/]().

Sources: [readme.md:21-49](), [mkdocs.yml:1-61]()

## Core API Architecture

```mermaid
graph TB
    subgraph "zenkit Namespace"
        subgraph "I/O Layer"
            Read["Read<br/>(base class)"]
            ReadFile["ReadFile"]
            ReadMmap["ReadMmap"]
            ReadMemory["ReadMemory"]
            Write["Write<br/>(base class)"]
            Vfs["Vfs"]
            VfsNode["VfsNode"]
        end
        
        subgraph "Serialization Layer"
            ReadArchive["ReadArchive"]
            WriteArchive["WriteArchive"]
            Object["Object<br/>(base class)"]
        end
        
        subgraph "Game Entities"
            VirtualObject["VirtualObject<br/>(base class)"]
            VNpc["VNpc"]
            VTrigger["VTrigger"]
            VLight["VLight"]
            VZoneMusic["VZoneMusic"]
        end
        
        subgraph "World & Assets"
            World["World"]
            Mesh["Mesh"]
            Model["Model"]
            ModelAnimation["ModelAnimation"]
            Texture["Texture"]
        end
        
        subgraph "Scripting"
            DaedalusScript["DaedalusScript"]
            DaedalusVm["DaedalusVm"]
            DaedalusInstance["DaedalusInstance"]
        end
    end
    
    Read --> ReadArchive
    Write --> WriteArchive
    Vfs --> VfsNode
    VfsNode --> Read
    
    ReadArchive --> Object
    WriteArchive --> Object
    
    Object --> VirtualObject
    Object --> World
    Object --> Mesh
    
    VirtualObject --> VNpc
    VirtualObject --> VTrigger
    VirtualObject --> VLight
    VirtualObject --> VZoneMusic
    
    DaedalusScript --> DaedalusVm
    DaedalusVm --> DaedalusInstance
    DaedalusInstance --> VirtualObject
```

Sources: [include/zenkit/vobs/Misc.hh:1-621](), [include/zenkit/vobs/Trigger.hh:1-495](), [include/zenkit/vobs/Light.hh:1-179](), [include/zenkit/vobs/Zone.hh:1-125]()

## Common API Patterns

### Load/Save Pattern

Most ZenKit data format classes follow a consistent pattern for loading and saving:

```mermaid
graph LR
    subgraph "Loading Pattern"
        File1["File or VFS"] --> Read1["Read*"]
        Read1 --> Load["object.load(Read*, GameVersion)"]
        Load --> Object1["Populated Object"]
    end
    
    subgraph "Saving Pattern"
        Object2["Object"] --> Save["object.save(WriteArchive&, GameVersion)"]
        Save --> Write1["WriteArchive"]
        Write1 --> File2["File"]
    end
```

**Key Methods:**
- `load(Read*, GameVersion)` or `load(ReadArchive&, GameVersion)` — Deserialize from stream or archive
- `save(WriteArchive&, GameVersion)` const — Serialize to archive
- `get_object_type()` const — Return ObjectType enum value
- `get_version_identifier(GameVersion)` const — Return version-specific identifier

Sources: [include/zenkit/vobs/Trigger.hh:181-193](), [src/vobs/Trigger.cc:11-67]()

### Object Type System

ZenKit uses a polymorphic object system based on the `Object` base class with runtime type identification:

```mermaid
graph TB
    Object["Object<br/>get_object_type()<br/>load(ReadArchive&)<br/>save(WriteArchive&)"]
    
    Object --> VirtualObject["VirtualObject<br/>TYPE = zCVob"]
    Object --> World["World<br/>TYPE = zCWorld"]
    
    VirtualObject --> VAnimate["VAnimate<br/>TYPE = zCVobAnimate"]
    VirtualObject --> VItem["VItem<br/>TYPE = oCItem"]
    VirtualObject --> VTrigger["VTrigger<br/>TYPE = zCTrigger"]
    VirtualObject --> VLight["VLight<br/>TYPE = zCVobLight"]
    
    VTrigger --> VMover["VMover<br/>TYPE = zCMover"]
    VTrigger --> VTriggerList["VTriggerList<br/>TYPE = zCTriggerList"]
```

**Macro Usage:**
- `ZK_OBJECT(ObjectType::TypeName)` — Declares object type in class definition

Sources: [include/zenkit/vobs/Misc.hh:78-99](), [include/zenkit/vobs/Trigger.hh:95-194]()

## Class Reference by Category

### Core I/O Classes ([6.1](#6.1))

| Class | Header | Purpose |
|-------|--------|---------|
| `Read` | `Stream.hh` | Abstract base for input streams |
| `ReadFile` | `Stream.hh` | File-based input stream |
| `ReadMmap` | `Stream.hh` | Memory-mapped file input |
| `ReadMemory` | `Stream.hh` | In-memory buffer input |
| `Write` | `Stream.hh` | Abstract base for output streams |
| `Vfs` | `Vfs.hh` | Virtual file system for VDF archives |
| `VfsNode` | `Vfs.hh` | File/directory node in VFS |
| `ReadArchive` | `Archive.hh` | ZenGin archive reader (ASCII/Binary/Binsafe) |
| `WriteArchive` | `Archive.hh` | ZenGin archive writer |

Sources: [readme.md:77-113]()

### VOB (Virtual Object) Classes ([6.2](#6.2))

| Base Class | Derived Types | Header | Purpose |
|------------|---------------|--------|---------|
| `VirtualObject` | — | `vobs/VirtualObject.hh` | Base class for all virtual objects |
| `VAnimate` | — | `vobs/Misc.hh` | Animated decoration objects |
| `VItem` | — | `vobs/Misc.hh` | Pickable items |
| `VNpc` | — | `vobs/Misc.hh` | Non-player characters with AI |
| `VTrigger` | `VMover`, `VTriggerList`, `VTriggerScript`, `VTriggerChangeLevel`, `VCutsceneTrigger` | `vobs/Trigger.hh` | Event-driven objects |
| `VLight` | — | `vobs/Light.hh` | Point and spot light sources |
| `VZoneMusic` | `VZoneMusicDefault` | `vobs/Zone.hh` | Music zone definitions |
| `VZoneFog` | `VZoneFogDefault` | `vobs/Zone.hh` | Fog zone definitions |
| `VCutsceneCamera` | — | `vobs/Camera.hh` | Cutscene camera paths |

Sources: [include/zenkit/vobs/Misc.hh:78-621](), [include/zenkit/vobs/Trigger.hh:95-494](), [include/zenkit/vobs/Light.hh:161-178](), [include/zenkit/vobs/Zone.hh:20-124](), [include/zenkit/vobs/Camera.hh:194-303]()

### Data Format Classes ([6.3](#6.3))

| Class | File Extension | Header | Purpose |
|-------|----------------|--------|---------|
| `World` | `.ZEN` | `World.hh` | World/level data |
| `Mesh` | `.MSH` | `Mesh.hh` | Static geometry |
| `Model` | `.MDL` | `Model.hh` | Hierarchical models |
| `ModelHierarchy` | `.MDH` | `ModelHierarchy.hh` | Skeleton structure |
| `ModelMesh` | `.MDM` | `ModelMesh.hh` | Model geometry |
| `ModelAnimation` | `.MAN` | `ModelAnimation.hh` | Animation data |
| `ModelScript` | `.MDS/.MSB` | `ModelScript.hh` | Animation control |
| `MultiResolutionMesh` | `.MRM` | `MultiResolutionMesh.hh` | LOD meshes |
| `MorphMesh` | `.MMB` | `MorphMesh.hh` | Morph target meshes |
| `Texture` | `.TEX` | `Texture.hh` | Compressed textures |
| `Font` | `.FNT` | `Font.hh` | Font glyphs |
| `CutsceneLibrary` | `.BIN/.CSL/.DAT/.LSC` | `CutsceneLibrary.hh` | Dialog and cutscenes |

Sources: [readme.md:30-49]()

### Scripting Classes ([6.4](#6.4))

| Class | Header | Purpose |
|-------|--------|---------|
| `DaedalusScript` | `DaedalusScript.hh` | Compiled Daedalus script container |
| `DaedalusVm` | `DaedalusVm.hh` | Stack-based virtual machine |
| `DaedalusInstance` | `DaedalusVm.hh` | Base class for script-bound objects |
| `DaedalusSymbol` | `DaedalusScript.hh` | Symbol table entry |
| `DaedalusInstruction` | `DaedalusScript.hh` | VM instruction |

Sources: [readme.md:117-238]()

## Detailed API Documentation

The following subsections provide detailed reference documentation for each API category:

- **[6.1 Core Classes](#6.1)** — In-depth documentation for `Vfs`, `Read`, `Write`, `ReadArchive`, and `WriteArchive`
- **[6.2 VOB Classes](#6.2)** — Complete reference for `VirtualObject` and all 50+ derived VOB types
- **[6.3 Data Format Classes](#6.3)** — Reference for `World`, `Mesh`, `Model`, `Texture`, and other format classes
- **[6.4 Scripting Classes](#6.4)** — Reference for `DaedalusScript`, `DaedalusVm`, and script binding APIs

## Version Compatibility

Most API methods accept a `GameVersion` parameter to handle differences between Gothic 1 and Gothic 2:

```cpp
enum class GameVersion {
    GOTHIC_1,
    GOTHIC_2
};
```

When loading or saving data, always specify the correct version:

```cpp
auto r = Read::from("MyWorld.ZEN");
World world;
world.load(r.get(), GameVersion::GOTHIC_2);
```

For information on version-specific format differences, see [Version Compatibility](#4.2).

Sources: [src/vobs/Trigger.cc:11-44](), [src/vobs/Light.cc:15-80]()

## Code Entity Mapping

```mermaid
graph TB
    subgraph "File Paths to Core Classes"
        VobsDir["include/zenkit/vobs/"]
        VobsDir --> MiscHh["Misc.hh"]
        VobsDir --> TriggerHh["Trigger.hh"]
        VobsDir --> LightHh["Light.hh"]
        VobsDir --> ZoneHh["Zone.hh"]
        VobsDir --> CameraHh["Camera.hh"]
        
        MiscHh --> VAnimate["VAnimate"]
        MiscHh --> VItem["VItem"]
        MiscHh --> VNpc["VNpc"]
        MiscHh --> VMessageFilter["VMessageFilter"]
        MiscHh --> VCodeMaster["VCodeMaster"]
        
        TriggerHh --> VTrigger["VTrigger"]
        TriggerHh --> VMover["VMover"]
        TriggerHh --> VTriggerList["VTriggerList"]
        TriggerHh --> VTriggerScript["VTriggerScript"]
        
        LightHh --> VLight["VLight"]
        LightHh --> LightPreset["LightPreset"]
        
        ZoneHh --> VZoneMusic["VZoneMusic"]
        ZoneHh --> VZoneFog["VZoneFog"]
        
        CameraHh --> VCutsceneCamera["VCutsceneCamera"]
        CameraHh --> VCameraTrajectoryFrame["VCameraTrajectoryFrame"]
    end
    
    subgraph "ObjectType Enum Values"
        VAnimate --> zCVobAnimate["ObjectType::zCVobAnimate"]
        VItem --> oCItem["ObjectType::oCItem"]
        VNpc --> oCNpc["ObjectType::oCNpc"]
        VTrigger --> zCTrigger["ObjectType::zCTrigger"]
        VMover --> zCMover["ObjectType::zCMover"]
        VLight --> zCVobLight["ObjectType::zCVobLight"]
        VZoneMusic --> oCZoneMusic["ObjectType::oCZoneMusic"]
    end
```

Sources: [include/zenkit/vobs/Misc.hh:1-621](), [include/zenkit/vobs/Trigger.hh:1-495](), [include/zenkit/vobs/Light.hh:1-179](), [include/zenkit/vobs/Zone.hh:1-125](), [include/zenkit/vobs/Camera.hh:1-304]()

## Enum Types Reference

Key enumeration types used throughout the API:

| Enum Type | Header | Purpose |
|-----------|--------|---------|
| `ObjectType` | `Object.hh` | Runtime type identification for polymorphic objects |
| `GameVersion` | `Misc.hh` | Gothic 1 vs Gothic 2 format versions |
| `ArchiveFormat` | `Archive.hh` | ASCII, Binary, or Binsafe archive types |
| `MoverBehavior` | `vobs/Trigger.hh` | Movement behavior for VMover objects |
| `TriggerBatchMode` | `vobs/Trigger.hh` | How VTriggerList processes targets |
| `LightType` | `vobs/Light.hh` | Point vs spot light sources |
| `CameraMotion` | `vobs/Camera.hh` | Camera interpolation modes |
| `SpriteAlignment` | `vobs/VirtualObject.hh` | How sprites face the camera |

All enum values use `SCREAMING_SNAKE_CASE` naming (e.g., `ObjectType::zCVob`, `MoverBehavior::SINGLE_KEYS`).

Sources: [include/zenkit/vobs/Trigger.hh:17-83](), [include/zenkit/vobs/Light.hh:16-39](), [include/zenkit/vobs/Camera.hh:16-116]()

---

