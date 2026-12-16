<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page VOB System Overview · fetched 2026-11-16 -->

# VOB System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/vobs/VirtualObject.hh](include/zenkit/vobs/VirtualObject.hh)
- [include/zenkit/world/BspTree.hh](include/zenkit/world/BspTree.hh)
- [src/vobs/Camera.cc](src/vobs/Camera.cc)
- [src/vobs/Misc.cc](src/vobs/Misc.cc)
- [src/vobs/MovableObject.cc](src/vobs/MovableObject.cc)
- [src/vobs/VirtualObject.cc](src/vobs/VirtualObject.cc)
- [src/world/BspTree.cc](src/world/BspTree.cc)
- [src/world/VobTree.cc](src/world/VobTree.cc)
- [tests/TestModelAnimation.cc](tests/TestModelAnimation.cc)

</details>



This document provides an architectural overview of the Virtual Object (VOB) system in ZenKit, which represents the core entity framework for all objects in Gothic game worlds. This page covers the base `VirtualObject` class, its composition model, serialization mechanisms, and hierarchical organization. For detailed information on specific VOB types and their properties, see [VOB Types Reference](#3.2.2). For information on trigger systems and interactive mechanics, see [Triggers and Interactive Objects](#3.2.3).

## Purpose and Role

Virtual Objects (VOBs) are the fundamental building blocks of Gothic game worlds. Every entity in a Gothic level—from static decoration to NPCs, items, lights, triggers, and interactive objects—is represented as a VOB. The VOB system provides:

- **Spatial representation**: Position, rotation, and bounding box for every object
- **Visual presentation**: Attachment of meshes, models, decals, or particle effects
- **Behavioral composition**: Optional AI, physics, and event management components
- **Hierarchical organization**: Parent-child relationships forming scene graphs
- **Serialization infrastructure**: Loading and saving from ZenGin archives

The VOB system integrates with the World data structures ([World Structure](#3.1.1)), archive serialization ([Archive Formats](#2.2.1)), and Daedalus scripting ([Daedalus Scripting](#3.4)).

## VirtualObject Base Class

The `VirtualObject` class serves as the polymorphic base for all VOB types. It inherits from `Object` ([src/vobs/VirtualObject.cc:308]()) to participate in ZenGin's serialization system.

### Core Spatial Properties

```mermaid
graph LR
    VirtualObject["VirtualObject"]
    
    VirtualObject --> bbox["AxisAlignedBoundingBox bbox"]
    VirtualObject --> position["Vec3 position"]
    VirtualObject --> rotation["Mat3 rotation"]
    
    bbox --> bbox_desc["3D collision volume"]
    position --> pos_desc["World-space coordinates"]
    rotation --> rot_desc["3x3 rotation matrix"]
```

**Spatial Properties**

| Property | Type | Purpose |
|----------|------|---------|
| `bbox` | `AxisAlignedBoundingBox` | Collision and culling volume |
| `position` | `Vec3` | World-space position (trafoOSToWSPos) |
| `rotation` | `Mat3` | Rotation matrix (trafoOSToWSRot) |

Sources: [include/zenkit/vobs/VirtualObject.hh:339-347]()

### Visual Rendering Configuration

```mermaid
graph TB
    VirtualObject["VirtualObject"]
    VirtualObject --> show_visual["bool show_visual"]
    VirtualObject --> sprite_camera_facing_mode["SpriteAlignment sprite_camera_facing_mode"]
    VirtualObject --> dynamic_shadows["ShadowType dynamic_shadows"]
    VirtualObject --> anim_mode["AnimationType anim_mode"]
    VirtualObject --> far_clip_scale["float far_clip_scale"]
    
    show_visual --> show_desc["Toggle visual rendering"]
    sprite_camera_facing_mode --> align_desc["NONE / YAW / FULL"]
    dynamic_shadows --> shadow_desc["NONE / BLOB"]
    anim_mode --> anim_desc["NONE / WIND / WIND_ALT"]
    far_clip_scale --> clip_desc["Draw distance multiplier"]
```

**Rendering Flags**

| Property | Type | Values | Purpose |
|----------|------|--------|---------|
| `show_visual` | `bool` | true/false | Controls visual rendering |
| `sprite_camera_facing_mode` | `SpriteAlignment` | NONE, YAW, FULL | Billboard alignment |
| `dynamic_shadows` | `ShadowType` | NONE, BLOB | Shadow casting mode |
| `anim_mode` | `AnimationType` | NONE, WIND, WIND_ALT | Wind animation type (G2) |
| `anim_strength` | `float` | 0.0+ | Wind animation intensity (G2) |
| `far_clip_scale` | `float` | 0.0-2.0 | Draw distance factor (G2) |

Sources: [include/zenkit/vobs/VirtualObject.hh:349-446]()

### Collision Detection Flags

```mermaid
graph LR
    VirtualObject["VirtualObject"]
    
    VirtualObject --> cd_static["bool cd_static"]
    VirtualObject --> cd_dynamic["bool cd_dynamic"]
    VirtualObject --> vob_static["bool vob_static"]
    
    cd_static --> static_desc["Spacer editor collision"]
    cd_dynamic --> dynamic_desc["Runtime collision with NPCs/Player"]
    vob_static --> lightmap_desc["Include in static lighting"]
```

| Property | Purpose |
|----------|---------|
| `cd_static` | Editor-time collision detection (Spacer placement) |
| `cd_dynamic` | Runtime collision with player, NPCs, items |
| `vob_static` | Include in compile-time light-map generation |

Sources: [include/zenkit/vobs/VirtualObject.hh:369-386]()

## Composition Model

Unlike traditional inheritance-heavy designs, the VOB system uses composition for attaching functionality. Each `VirtualObject` contains optional component pointers that can be independently attached.

```mermaid
graph TB
    VirtualObject["VirtualObject<br/>(Base Entity)"]
    
    VirtualObject --> visual["shared_ptr&lt;Visual&gt; visual"]
    VirtualObject --> ai["shared_ptr&lt;Ai&gt; ai"]
    VirtualObject --> event_manager["shared_ptr&lt;EventManager&gt; event_manager"]
    VirtualObject --> rigid_body["optional&lt;RigidBody&gt; rigid_body"]
    VirtualObject --> children["vector&lt;shared_ptr&lt;VirtualObject&gt;&gt; children"]
    
    visual --> Visual["Visual hierarchy<br/>VisualDecal<br/>VisualMesh<br/>VisualModel<br/>etc."]
    ai --> Ai["Ai hierarchy<br/>AiHuman<br/>AiMove"]
    event_manager --> EventManager["EventManager<br/>Cutscene state"]
    rigid_body --> RigidBody["RigidBody<br/>Physics state"]
    children --> ChildVOBs["Child VOB tree"]
```

Sources: [include/zenkit/vobs/VirtualObject.hh:464-478](), [src/vobs/VirtualObject.cc:158-189]()

### Visual Component

The `Visual` component determines how a VOB appears in the game world. The base `Visual` class is polymorphic with specialized types:

```mermaid
graph TB
    Visual["Visual<br/>(base class)"]
    
    Visual --> VisualDecal["VisualDecal<br/>ObjectType::zCDecal"]
    Visual --> VisualMesh["VisualMesh<br/>ObjectType::zCMesh"]
    Visual --> VisualMultiResolutionMesh["VisualMultiResolutionMesh<br/>ObjectType::zCProgMeshProto"]
    Visual --> VisualParticleEffect["VisualParticleEffect<br/>ObjectType::zCParticleFX"]
    Visual --> VisualModel["VisualModel<br/>ObjectType::zCModel"]
    Visual --> VisualMorphMesh["VisualMorphMesh<br/>ObjectType::zCMorphMesh"]
    Visual --> VisualCamera["VisualCamera<br/>ObjectType::zCAICamera"]
    
    VisualDecal --> DecalProps["dimension: Vec2<br/>offset: Vec2<br/>two_sided: bool<br/>alpha_func: AlphaFunction"]
```

**Visual Type Mapping**

| ObjectType | VisualType | Purpose |
|------------|------------|---------|
| `zCDecal` | `DECAL` | Surface decals (texture projection) |
| `zCMesh` | `MESH` | Static geometry |
| `zCProgMeshProto` | `MULTI_RESOLUTION_MESH` | LOD meshes |
| `zCParticleFX` | `PARTICLE_EFFECT` | Particle systems |
| `zCModel` | `MODEL` | Animated skeletal models |
| `zCMorphMesh` | `MORPH_MESH` | Facial animation meshes |
| `zCAICamera` | `AI_CAMERA` | Game-controlled cameras |

The visual type is determined during deserialization by examining the `ObjectType` of the loaded object ([src/vobs/VirtualObject.cc:162-167]()).

Sources: [include/zenkit/vobs/VirtualObject.hh:88-128](), [src/vobs/VirtualObject.cc:14-23](), [src/vobs/VirtualObject.cc:25-59]()

### AI Component

The `Ai` component manages NPC behavior and movement automation:

```mermaid
graph TB
    Ai["Ai<br/>(base class)"]
    
    Ai --> AiHuman["AiHuman<br/>ObjectType::oCAIHuman"]
    Ai --> AiMove["AiMove<br/>ObjectType::oCAIVobMove"]
    
    AiHuman --> AiHumanProps["water_level: int<br/>floor_y: float<br/>npc: weak_ptr&lt;VNpc&gt;<br/>walk_mode: int<br/>weapon_mode: int"]
    
    AiMove --> AiMoveProps["vob: weak_ptr&lt;VirtualObject&gt;<br/>owner: weak_ptr&lt;VNpc&gt;"]
```

- **AiHuman**: Manages NPC navigation state, weapon modes, and environmental collision (floor/ceiling/water levels)
- **AiMove**: Controls VOB movement and ownership for dynamic objects

Sources: [include/zenkit/vobs/VirtualObject.hh:210-243](), [src/vobs/VirtualObject.cc:354-406]()

### EventManager Component

The `EventManager` tracks cutscene execution state for VOBs participating in narrative sequences:

```mermaid
graph LR
    EventManager["EventManager"]
    
    EventManager --> cleared["bool cleared"]
    EventManager --> active["bool active"]
    EventManager --> cutscene["weak_ptr&lt;CutsceneContext&gt; cutscene"]
    
    cutscene --> CutsceneContext["CutsceneContext<br/>(narrative state)"]
```

Sources: [include/zenkit/vobs/VirtualObject.hh:197-206](), [src/vobs/VirtualObject.cc:342-352]()

### RigidBody Component

The `RigidBody` stores physics simulation state, only present in save-games when `physics_enabled` is true:

```mermaid
graph LR
    RigidBody["RigidBody"]
    
    RigidBody --> vel["Vec3 vel"]
    RigidBody --> mode["uint8_t mode"]
    RigidBody --> gravity_enabled["bool gravity_enabled"]
    RigidBody --> gravity_scale["float gravity_scale"]
    RigidBody --> slide_direction["Vec3 slide_direction"]
```

Sources: [include/zenkit/vobs/VirtualObject.hh:186-195](), [src/vobs/VirtualObject.cc:326-340]()

## Serialization Mechanisms

VOBs support two serialization modes: **packed** and **unpacked**. The mode is controlled by a global flag toggled via `VirtualObject::enable_packed_save(bool)`.

### Packed Format

The packed format stores spatial and flag data in a compact binary representation to reduce archive size:

```mermaid
graph TB
    PackedFormat["Packed Format"]
    
    PackedFormat --> pack_flag["write_int('pack', 1)"]
    PackedFormat --> dataRaw["write_raw('dataRaw', binary_blob)"]
    PackedFormat --> conditional["Conditional string fields"]
    
    dataRaw --> bbox["AxisAlignedBoundingBox (24 bytes)"]
    dataRaw --> position["Vec3 position (12 bytes)"]
    dataRaw --> rotation["Mat3 rotation (36 bytes)"]
    dataRaw --> bit0["uint8 bit0 (flags)"]
    dataRaw --> bit1["uint16 bit1 (flags, G1=uint8)"]
    dataRaw --> g2_floats["float anim_strength, far_clip_scale (G2)"]
    
    conditional --> preset_name["presetName (if !empty)"]
    conditional --> vob_name["vobName (if !empty)"]
    conditional --> visual_name["visual (if has visual)"]
```

**Bit-Packed Flags**

The packed format encodes boolean and enum flags into two bitfields:

**bit0 (uint8_t)**:
- Bit 0: `show_visual`
- Bits 1-2: `sprite_camera_facing_mode` (2 bits)
- Bit 3: `cd_static`
- Bit 4: `cd_dynamic`
- Bit 5: `vob_static`
- Bits 6-7: `dynamic_shadows` (2 bits)

**bit1 (uint16_t in G2, uint8_t in G1)**:
- Bit 0: Has preset_name
- Bit 1: Has vob_name
- Bit 2: Has visual_name
- Bit 3: Has visual object
- Bit 4: Has AI object
- Bit 5: Has event_manager (save-games only)
- Bit 6: `physics_enabled`
- Bits 7-8: `anim_mode` (G2, 2 bits)
- Bits 9-13: `bias` (G2, 5 bits)
- Bit 14: `ambient` (G2)

Sources: [src/vobs/VirtualObject.cc:68-156](), [src/vobs/VirtualObject.cc:206-281]()

### Unpacked Format

The unpacked format writes each property as a named archive entry, useful for human-readable ASCII archives:

| Field Name | Type | Example |
|------------|------|---------|
| `presetName` | string | "" |
| `bbox3DWS` | bbox | Bounding box |
| `trafoOSToWSRot` | mat3x3 | Rotation matrix |
| `trafoOSToWSPos` | vec3 | Position vector |
| `vobName` | string | "CAMPFIRE_01" |
| `visual` | string | "CAMPFIRE.3DS" |
| `showVisual` | bool | true |
| `visualCamAlign` | enum | 0 (NONE) |
| `cdStatic` | bool | true |
| `cdDyn` | bool | true |
| `staticVob` | bool | false |
| `dynShadow` | enum | 1 (BLOB) |

Sources: [src/vobs/VirtualObject.cc:129-156](), [src/vobs/VirtualObject.cc:254-280]()

### Component Serialization

After base properties, components are serialized conditionally:

```mermaid
graph TB
    BaseProps["Base VirtualObject properties<br/>(spatial, flags)"]
    
    BaseProps --> CheckVisual{Has Visual?}
    CheckVisual -->|Yes| WriteVisual["write_object(visual)"]
    CheckVisual -->|No| CheckAi
    
    WriteVisual --> CheckAi{Has Ai?}
    CheckAi -->|Yes| WriteAi["write_object(ai)"]
    CheckAi -->|No| CheckEM
    
    WriteAi --> CheckEM{Has EventManager?}
    CheckEM -->|Yes| WriteEM["write_object(event_manager)"]
    CheckEM -->|No| CheckSaveGame
    
    WriteEM --> CheckSaveGame{Is SaveGame?}
    CheckSaveGame -->|Yes| WriteSaveState["write_byte(sleep_mode)<br/>write_float(next_on_timer)<br/>write RigidBody if present"]
    CheckSaveGame -->|No| End["End"]
    WriteSaveState --> End
```

Sources: [src/vobs/VirtualObject.cc:158-200](), [src/vobs/VirtualObject.cc:294-315]()

## VOB Tree Structure

VOBs are organized hierarchically through the `children` vector, forming a scene graph:

```mermaid
graph TB
    World["World"]
    World --> VobTree["parse_vob_tree()"]
    
    VobTree --> RootVOB["VirtualObject (root)"]
    RootVOB --> children["vector&lt;shared_ptr&lt;VirtualObject&gt;&gt; children"]
    
    children --> Child1["VirtualObject (child 1)"]
    children --> Child2["VirtualObject (child 2)"]
    children --> ChildN["VirtualObject (child N)"]
    
    Child1 --> Grandchildren1["children (recursive)"]
    Child2 --> Grandchildren2["children (recursive)"]
```

### Tree Parsing

The `parse_vob_tree()` function recursively builds the VOB hierarchy:

```mermaid
graph TB
    Start["parse_vob_tree(archive, version)"]
    
    Start --> ReadObject["read_object(version)"]
    ReadObject --> CheckType{Is VirtualObject?}
    
    CheckType -->|No| ReturnNull["return nullptr"]
    CheckType -->|Yes| ReadChildCount["child_count = read_int()"]
    
    ReadChildCount --> Loop["for i in 0..child_count"]
    Loop --> RecursiveCall["child = parse_vob_tree(archive, version)"]
    RecursiveCall --> CheckChild{child != nullptr?}
    
    CheckChild -->|Yes| AddChild["object.children.push_back(child)"]
    CheckChild -->|No| Continue
    AddChild --> Continue["Continue loop"]
    Continue --> Loop
    
    Loop -->|Complete| ReturnObject["return object"]
```

Sources: [src/world/VobTree.cc:8-43]()

### Tree Serialization

When saving, the tree structure is written depth-first with child counts:

```mermaid
graph LR
    SaveRoot["write_object(root_vob)"]
    SaveRoot --> WriteChildCount["write_int('childs' + n++, root_vob.children.size())"]
    WriteChildCount --> IterateChildren["for each child in root_vob.children"]
    IterateChildren --> RecursiveSave["save_vob_tree(child)"]
```

Sources: [src/world/VobTree.cc:45-58]()

## Integration with Other Systems

### Archive System Integration

VOBs are serialized through the archive system ([Archive Formats](#2.2.1)):

```mermaid
graph LR
    ReadArchive["ReadArchive"]
    ReadArchive --> read_object["read_object&lt;VirtualObject&gt;(version)"]
    
    read_object --> VirtualObject_load["VirtualObject::load(archive, version)"]
    VirtualObject_load --> Object_load["Object::load(archive, version)"]
    
    Object_load --> ParseData["Parse VOB properties<br/>(packed or unpacked)"]
    ParseData --> ParseComponents["Parse Visual, Ai, EventManager"]
```

Sources: [src/vobs/VirtualObject.cc:61-201]()

### World Integration

The `World` class contains the root of the VOB tree ([World Structure](#3.1.1)):

```mermaid
graph TB
    World["World"]
    World --> root_vobs["vector&lt;shared_ptr&lt;VirtualObject&gt;&gt; root_vobs"]
    World --> way_net["WayNet (navigation)"]
    World --> bsp_tree["BspTree (spatial partitioning)"]
    
    root_vobs --> VOBs["VOB hierarchy"]
    bsp_tree --> Sectors["BspSector list"]
    
    VOBs -.->|Spatial indexing| bsp_tree
    VOBs -.->|NPC pathfinding| way_net
```

Sources: [src/world/VobTree.cc:8-58]()

### BSP Tree Spatial Indexing

While VOBs maintain their own bounding boxes, the `BspTree` provides spatial partitioning for efficient rendering and collision detection ([BSP Trees](#3.1.2)):

```mermaid
graph LR
    BspTree["BspTree"]
    BspTree --> nodes["vector&lt;BspNode&gt; nodes"]
    BspTree --> leaf_node_indices["vector&lt;uint64_t&gt; leaf_node_indices"]
    
    nodes --> BspNode["BspNode"]
    BspNode --> bbox["AxisAlignedBoundingBox bbox"]
    BspNode --> polygon_index["uint32_t polygon_index"]
    BspNode --> front_index["int32_t front_index"]
    BspNode --> back_index["int32_t back_index"]
```

The BSP tree partitions the world mesh geometry; VOB collision detection queries this structure using VOB bounding boxes.

Sources: [include/zenkit/world/BspTree.hh:25-81](), [src/world/BspTree.cc:23-72]()

## Version Differences

### Gothic 1 vs Gothic 2

The VOB serialization format has several version-specific differences:

| Feature | Gothic 1 | Gothic 2 |
|---------|----------|----------|
| Packed data size | 74 bytes | 83 bytes |
| `bit1` type | `uint8_t` | `uint16_t` |
| Animation properties | Not present | `anim_mode`, `anim_strength`, `far_clip_scale` |
| Depth bias | Not present | `bias` (zbias) |
| Ambient flag | Not present | `ambient` (isAmbient) |
| Version identifier | 12289 | 52224 |

Sources: [src/vobs/VirtualObject.cc:74](), [src/vobs/VirtualObject.cc:83-115](), [src/vobs/VirtualObject.cc:318-320]()

### Save-Game Extensions

Save-game archives contain additional runtime state not present in level files:

| Property | Type | Purpose |
|----------|------|---------|
| `sleep_mode` | `uint8_t` | VOB sleep/wake state |
| `next_on_timer` | `float` | Timer for periodic updates |
| `rigid_body` | `RigidBody` | Physics simulation state |
| `event_manager` | `EventManager` | Cutscene execution state |

Sources: [src/vobs/VirtualObject.cc:191-200](), [src/vobs/VirtualObject.cc:307-315]()

## Key Implementation Details

### Object Type Registry

The `is_vobject()` function determines if an `ObjectType` represents a VOB for proper polymorphic deserialization:

```cpp
bool is_vobject(ObjectType type);
```

This function checks if the object type falls within the VOB hierarchy, allowing `parse_vob_tree()` to filter non-VOB objects.

Sources: [src/world/VobTree.cc:10-11]()

### Packed Save Toggle

A global flag controls serialization mode:

```cpp
static bool pack = true;

void VirtualObject::enable_packed_save(bool enable) {
    pack = enable;
}
```

This affects all subsequent VOB serialization operations until changed.

Sources: [src/vobs/VirtualObject.cc:12](), [src/vobs/VirtualObject.cc:322-324]()

### Visual Type Mapping

A static lookup table maps `ObjectType` to `VisualType` during deserialization:

```cpp
static std::unordered_map<ObjectType, VisualType> visual_type_map = {
    {ObjectType::zCDecal, VisualType::DECAL},
    {ObjectType::zCMesh, VisualType::MESH},
    {ObjectType::zCProgMeshProto, VisualType::MULTI_RESOLUTION_MESH},
    // ...
};
```

Sources: [src/vobs/VirtualObject.cc:15-23]()

### Default Visual Singleton

A shared default visual is used for VOBs without visual components to avoid null pointer checks:

```cpp
static std::shared_ptr<Visual> const DEFAULT_VISUAL = std::make_shared<Visual>();
```

Sources: [src/vobs/VirtualObject.cc:11](), [src/vobs/VirtualObject.cc:175-178]()

---

**Sources for this document**: [include/zenkit/vobs/VirtualObject.hh:1-530](), [src/vobs/VirtualObject.cc:1-407](), [src/vobs/Misc.cc:1-628](), [src/vobs/MovableObject.cc:1-161](), [src/world/VobTree.cc:1-59](), [include/zenkit/world/BspTree.hh:1-82]()

---

