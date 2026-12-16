<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page Models and Animations · fetched 2026-11-16 -->

# Models and Animations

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
- [include/zenkit/Mesh.hh](include/zenkit/Mesh.hh)
- [readme.md](readme.md)
- [src/Font.cc](src/Font.cc)
- [src/Mesh.cc](src/Mesh.cc)
- [src/ModelScript.cc](src/ModelScript.cc)
- [src/ModelScriptDsl.cc](src/ModelScriptDsl.cc)
- [src/ModelScriptDsl.hh](src/ModelScriptDsl.hh)
- [tests/TestArchive.cc](tests/TestArchive.cc)
- [tests/TestModelScript.cc](tests/TestModelScript.cc)

</details>



This page documents the ZenGin model and animation file formats used for representing 3D characters, creatures, and animated objects in Gothic. These formats define skeletal hierarchies, mesh geometry, and keyframe animations that bring game entities to life.

For information about model animation scripts (.MDS/.MSB) that control animation behavior and events, see [Model Scripts](#3.3.3). For static mesh geometry (.MSH) without skeletal animation support, see [Meshes](#3.3.1).

## Overview

The ZenGin model system uses a compositional architecture where complete animated models are assembled from multiple specialized file formats. Each format handles a distinct aspect of the model:

| Format | Extension | ZenKit Class | Purpose |
|--------|-----------|--------------|---------|
| Model | `.MDL` | `Model` | Container combining mesh and hierarchy |
| Model Hierarchy | `.MDH` | `ModelHierarchy` | Skeletal bone structure and transforms |
| Model Mesh | `.MDM` | `ModelMesh` | Vertex geometry attached to skeleton |
| Model Animation | `.MAN` | `ModelAnimation` | Keyframe animation data |
| Morph Mesh | `.MMB` | `MorphMesh` | Integrated mesh with morph targets for facial animation |

Sources: [readme.md:34-41]()

## File Format Architecture

The model formats follow a hierarchical composition pattern where `.MDL` files serve as containers that reference separate `.MDH` and `.MDM` files. Animations are stored independently in `.MAN` files and applied to models at runtime.

```mermaid
graph TB
    subgraph "Model File (.MDL)"
        MDL["Model<br/>Container"]
    end
    
    subgraph "Skeletal Structure (.MDH)"
        MDH["ModelHierarchy<br/>Bone tree<br/>Node transforms"]
    end
    
    subgraph "Geometry Data (.MDM)"
        MDM["ModelMesh<br/>Vertices<br/>Triangles<br/>Attachments"]
    end
    
    subgraph "Animation Data (.MAN)"
        MAN["ModelAnimation<br/>Keyframes<br/>Sample positions<br/>Sample rotations"]
    end
    
    subgraph "Morph Animation (.MMB)"
        MMB["MorphMesh<br/>Integrated mesh<br/>Morph targets<br/>Animation data"]
    end
    
    MDL -->|"contains"| MDH
    MDL -->|"contains"| MDM
    MAN -.->|"animates"| MDH
    
    style MDL fill:#f9f9f9
    style MAN fill:#f9f9f9
    style MMB fill:#f9f9f9
```

**Model Composition Pattern**: A `.MDL` file embeds both a `ModelHierarchy` and `ModelMesh`. When loaded, the `Model` class provides unified access to both components. Animations are loaded separately and applied to the hierarchy's bone transforms at runtime.

Sources: [readme.md:36-40]()

## Model Class (.MDL)

The `Model` class represents complete Gothic models by combining skeletal hierarchy with mesh geometry. MDL files are composite containers that store both components in a single file.

### Structure

```mermaid
graph LR
    Model["Model"]
    Model --> Hierarchy["ModelHierarchy<br/>hierarchy member"]
    Model --> Mesh["ModelMesh<br/>mesh member"]
    
    Hierarchy --> Nodes["Node tree<br/>Transform matrices"]
    Mesh --> Geometry["Vertex data<br/>Attachments"]
```

The `Model` class provides the `load()` method for parsing MDL files and exposes two primary members:
- `hierarchy` - The skeletal bone structure
- `mesh` - The mesh geometry attached to the skeleton

### Loading Models

Models are loaded through the `Read` stream interface:

```cpp
#include <zenkit/Model.hh>
#include <zenkit/Stream.hh>

// Load from file
auto r = zenkit::Read::from("MyCharacter.MDL");
zenkit::Model mdl {};
mdl.load(r.get());

// Access components
zenkit::ModelHierarchy const& skeleton = mdl.hierarchy;
zenkit::ModelMesh const& geometry = mdl.mesh;
```

Sources: [readme.md:39](), [readme.md:77-112]()

## Model Hierarchy (.MDH)

The `ModelHierarchy` class defines the skeletal bone structure of a model. It stores a tree of nodes representing bones, each with transformation matrices that define the bone's position, rotation, and scale relative to its parent.

### Hierarchy Structure

```mermaid
graph TB
    MDH["ModelHierarchy"]
    MDH --> Nodes["nodes: vector<HierarchyNode>"]
    MDH --> BBox["bbox: AxisAlignedBoundingBox"]
    MDH --> Collision["collision_bbox: AxisAlignedBoundingBox"]
    
    Nodes --> Node1["HierarchyNode<br/>name, parent_index<br/>transform"]
    Nodes --> Node2["HierarchyNode<br/>...]
    Nodes --> NodeN["HierarchyNode<br/>...]
    
    Node1 -.->|"parent relationship"| Node2
    Node2 -.->|"parent relationship"| NodeN
```

Each `HierarchyNode` contains:
- `name` - Bone identifier used by animations
- `parent_index` - Index of parent bone (-1 for root)
- `transform` - 4x4 transformation matrix
- Additional rendering metadata (bounding boxes, collision data)

The hierarchy forms a tree where each bone's world-space transform is computed by concatenating its local transform with all ancestor transforms up to the root.

Sources: [readme.md:37]()

## Model Mesh (.MDM)

The `ModelMesh` class stores the vertex geometry that is deformed by the skeletal hierarchy. Unlike static meshes (`.MSH`), model meshes include vertex weight information for skeletal animation.

### Mesh Data Organization

```mermaid
graph TB
    MDM["ModelMesh"]
    MDM --> Vertices["Vertex data<br/>positions, normals<br/>texture coords"]
    MDM --> Weights["Vertex weights<br/>bone influences"]
    MDM --> Triangles["Triangle indices<br/>material references"]
    MDM --> Attachments["Attachment points<br/>for items, effects"]
    
    Weights -.->|"references"| Bones["Hierarchy bones"]
```

**Vertex Weighting**: Each vertex can be influenced by multiple bones. The mesh stores weight values that determine how much each bone affects each vertex's final position during animation. This allows for smooth deformation at joints.

**Attachments**: Model meshes define attachment points that reference specific bones. These are used to position items (weapons, shields) or particle effects relative to animated bones.

Sources: [readme.md:38]()

## Model Animation (.MAN)

The `ModelAnimation` class stores keyframe animation data that drives skeletal movement. Animations sample bone transforms over time and interpolate between keyframes during playback.

### Animation Data Format

```mermaid
graph TB
    MAN["ModelAnimation"]
    MAN --> Meta["Metadata<br/>name, layer<br/>frame count, fps"]
    MAN --> Samples["Sample data<br/>per-bone, per-frame"]
    MAN --> Checksum["Checksum<br/>node validation"]
    
    Samples --> PosSamples["Position samples<br/>Vec3 per keyframe"]
    Samples --> RotSamples["Rotation samples<br/>Quaternion per keyframe"]
    
    PosSamples -.->|"for each bone"| Bones["Hierarchy nodes"]
    RotSamples -.->|"for each bone"| Bones
```

### Animation Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | string | Animation identifier |
| `layer` | uint32 | Animation layer for blending |
| `frame_count` | uint32 | Total number of keyframes |
| `fps` | float | Playback speed in frames per second |
| `samples` | array | Position and rotation keyframes per bone |

**Sample Data**: For each bone in the hierarchy, the animation stores position and rotation samples. Gothic uses quaternions for rotations to enable smooth interpolation and avoid gimbal lock.

**Checksum**: Animations include a checksum value to validate that the animation matches the model's hierarchy structure (same bone count and names).

Sources: [readme.md:36]()

## Morph Mesh (.MMB)

The `MorphMesh` class provides an integrated format for facial and morph target animation. Unlike the separated MDL/MDH/MDM formats, MMB files contain mesh data, skeleton, and animation in a single file.

### Morph Mesh Structure

```mermaid
graph TB
    MMB["MorphMesh"]
    MMB --> BaseMesh["Base mesh geometry<br/>vertices, triangles"]
    MMB --> Skeleton["Integrated skeleton<br/>bones, hierarchy"]
    MMB --> Morphs["Morph targets<br/>vertex deltas"]
    MMB --> Animation["Morph animation<br/>target weights over time"]
    
    Morphs --> Target1["MorphTarget<br/>vertex offsets"]
    Morphs --> Target2["MorphTarget<br/>vertex offsets"]
    
    Animation -.->|"animates weights"| Morphs
```

**Morph Targets**: Each morph target defines vertex position offsets from the base mesh. By blending multiple morph targets with varying weights, complex facial expressions and deformations are achieved.

**Typical Usage**: MMB files are primarily used for character facial animations in Gothic, where morph targets represent different phonemes (mouth shapes for speech) and emotional expressions.

Sources: [readme.md:40]()

## Loading Workflow

The typical workflow for loading and using Gothic models involves loading the model container, then loading animations separately:

```mermaid
graph LR
    VDF["VDF Archive<br/>or file system"]
    
    VDF -->|"1. Load"| MDL["Model (.MDL)<br/>parse hierarchy + mesh"]
    VDF -->|"2. Load"| MAN["ModelAnimation (.MAN)<br/>parse keyframes"]
    
    MDL --> Hierarchy["ModelHierarchy<br/>bone transforms"]
    MDL --> Mesh["ModelMesh<br/>vertex data"]
    
    MAN -.->|"3. Apply to"| Hierarchy
    Hierarchy -.->|"4. Deform"| Mesh
    
    Mesh --> Render["Rendered model<br/>with animation"]
```

**Load Sequence**:

1. **Load Model**: Parse the `.MDL` file to obtain `ModelHierarchy` (skeleton) and `ModelMesh` (geometry)
2. **Load Animation**: Parse one or more `.MAN` files for the animations to play
3. **Apply Animation**: At runtime, sample the animation at the current time and update bone transforms in the hierarchy
4. **Deform Mesh**: Use the animated bone transforms and vertex weights to compute final vertex positions
5. **Render**: Submit the deformed mesh to the graphics system

### Example: Loading and Accessing Model Data

```cpp
#include <zenkit/Vfs.hh>
#include <zenkit/Model.hh>
#include <zenkit/Stream.hh>

// Mount VDF archive
zenkit::Vfs vfs {};
vfs.mount_disk("Anims.VDF");

// Find and load model
auto* mdl_entry = vfs.find("HUMANS.MDL");
auto mdl_buf = mdl_entry->open_read();

zenkit::Model mdl {};
mdl.load(mdl_buf.get());

// Access hierarchy information
std::cout << "Bone count: " << mdl.hierarchy.nodes.size() << "\n";

// Find and load animation
auto* anim_entry = vfs.find("HUMANS_WALK.MAN");
auto anim_buf = anim_entry->open_read();

zenkit::ModelAnimation anim {};
anim.load(anim_buf.get());

std::cout << "Animation frames: " << anim.frame_count << "\n";
std::cout << "FPS: " << anim.fps << "\n";
```

Sources: [readme.md:77-112]()

## Relationship to Model Scripts

Model Scripts (`.MDS` and `.MSB` files) are distinct from the model and animation formats documented here. Model Scripts define:

- Which animations are available for a model
- Animation blending and transitions
- Animation events (sound effects, particle effects, combat events)
- Animation aliases and combinations

Model Scripts reference `.MAN` animation files by name and provide the control logic for how animations play and transition. The formats documented on this page (`.MDL`, `.MDH`, `.MDM`, `.MAN`, `.MMB`) contain only the raw data, while Model Scripts provide the behavioral layer.

For complete information about animation control and scripting, see [Model Scripts](#3.3.3).

Sources: [readme.md:48]()

## Class Reference Summary

| Class | Primary Method | Key Members | File Format |
|-------|---------------|-------------|-------------|
| `Model` | `load(Read*)` | `hierarchy`, `mesh` | `.MDL` |
| `ModelHierarchy` | `load(Read*)` | `nodes`, `bbox` | `.MDH` |
| `ModelMesh` | `load(Read*)` | `vertices`, `triangles`, `attachments` | `.MDM` |
| `ModelAnimation` | `load(Read*)` | `samples`, `frame_count`, `fps` | `.MAN` |
| `MorphMesh` | `load(Read*)` | `mesh`, `morph_targets`, `animation` | `.MMB` |

All model-related classes follow the standard ZenKit loading pattern: construct the object, then call `load(Read*)` with a stream pointing to the file data.

Sources: [readme.md:34-41]()

---

