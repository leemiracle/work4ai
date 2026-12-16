<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/glTF · page 2 Core Specification · fetched 2026-11-12 -->

# Core Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- specification/2.0/Makefile
- specification/2.0/README.md
- specification/2.0/Specification.adoc
- specification/2.0/docinfo.html
- specification/2.0/figures/coordinate-system.png
- specification/2.0/figures/figures.pptx
- specification/2.0/figures/padding-mat2-1byte.svg
- specification/2.0/figures/padding-mat3-1byte.svg
- specification/2.0/figures/padding-mat3-2byte.svg
- specification/2.0/khronos.css
- specification/2.0/schema/accessor.schema.json
- specification/2.0/schema/accessor.sparse.indices.schema.json
- specification/2.0/schema/accessor.sparse.schema.json
- specification/2.0/schema/accessor.sparse.values.schema.json
- specification/2.0/schema/animation.channel.schema.json
- specification/2.0/schema/animation.channel.target.schema.json
- specification/2.0/schema/animation.sampler.schema.json
- specification/2.0/schema/animation.schema.json
- specification/2.0/schema/bufferView.schema.json
- specification/2.0/schema/camera.schema.json
- specification/2.0/schema/extras.schema.json
- specification/2.0/schema/glTF.schema.json
- specification/2.0/schema/mesh.primitive.schema.json
- specification/2.0/schema/mesh.schema.json
- specification/2.0/schema/node.schema.json
- specification/2.0/schema/sampler.schema.json
- specification/2.0/schema/scene.schema.json
- specification/2.0/schema/skin.schema.json
- specification/2.0/schema/texture.schema.json

</details>



The glTF Core Specification defines the fundamental structure, data format, and semantics of glTF 2.0 assets. This page provides a technical overview of the core components and their relationships without covering extensions (for extension information, see [Extension System](#3)).

## Overview of the glTF Format

glTF (GL Transmission Format) is an API-neutral runtime asset delivery format designed for efficient transmission and loading of 3D content. The format consists of a JSON document describing the asset structure and references to binary data and image resources.

### Format Structure

A glTF asset consists of:

1. A JSON document (`.gltf`) containing the scene graph, materials, animations, and metadata
2. Binary files (`.bin`) containing geometry, animation keyframes, and other buffer-based data
3. Image files (`.png`, `.jpg`) for textures

Binary and image resources may be stored as separate files, embedded in the JSON using Data URIs, or packaged in a GLB container.

**glTF Asset Components**
```mermaid
graph TB
    subgraph "Separate Files"
        JSON[".gltf JSON file"]
        BIN[".bin binary files"]
        IMG["image files (.png/.jpg)"]
    end
    
    subgraph "GLB Container"
        GLB_JSON["JSON chunk"]
        GLB_BIN["BIN chunk"]
    end
    
    JSON -.references.-> BIN
    JSON -.references.-> IMG
    GLB_JSON -.embedded with.-> GLB_BIN
```

Sources: [specification/2.0/Specification.adoc:415-423](), [specification/2.0/README.md:10-15]()

### Coordinate System and Units

glTF uses a right-handed coordinate system where +Y is up, +Z is forward, and -X is right. All linear distances are in meters and angles are in radians. Positive rotation is counterclockwise.

| Axis | Direction |
|------|-----------|
| +X   | Left      |
| +Y   | Up        |
| +Z   | Forward   |

RGB color primaries use ITU-R BT.709 chromaticity coordinates.

Sources: [specification/2.0/Specification.adoc:657-677]()

### JSON Structure and References

The glTF JSON document is structured as a set of top-level arrays containing objects. Objects reference each other by indices into these arrays rather than by pointers or names.

**Index-Based Reference Pattern**
```mermaid
graph LR
    subgraph "glTF Root"
        buffers["buffers[]"]
        bufferViews["bufferViews[]"]
    end
    
    buffers -->|index 0| buffer0["buffer 0"]
    bufferViews -->|index 0| bufferView0["bufferView 0"]
    
    bufferView0 -->|"buffer: 0"| buffer0
```

For example, a `bufferView` references a `buffer` using the buffer's index: `"buffer": 0`.

Sources: [specification/2.0/Specification.adoc:624-654]()

## Data Model Architecture

The glTF format organizes data in a hierarchical, reference-based system. The root glTF object contains arrays of components, and these components reference each other by array indices.

**glTF Root Object Structure**
```mermaid
graph TB
    subgraph "glTF Root Object"
        asset["asset (required)"]
        scene["scene"]
        scenes["scenes[]"]
        nodes["nodes[]"]
        meshes["meshes[]"]
        materials["materials[]"]
        textures["textures[]"]
        images["images[]"]
        samplers["samplers[]"]
        accessors["accessors[]"]
        bufferViews["bufferViews[]"]
        buffers["buffers[]"]
        animations["animations[]"]
        skins["skins[]"]
        cameras["cameras[]"]
        extensionsUsed["extensionsUsed[]"]
        extensionsRequired["extensionsRequired[]"]
    end
```

Sources: [specification/2.0/schema/glTF.schema.json:1-156]()

**Component Reference Hierarchy**
```mermaid
graph TD
    scenes["scenes[]"] -->|nodes| nodes["nodes[]"]
    nodes -->|children| nodes
    nodes -->|mesh| meshes["meshes[]"]
    nodes -->|camera| cameras["cameras[]"]
    nodes -->|skin| skins["skins[]"]
    
    meshes -->|primitives| primitives["primitive objects"]
    primitives -->|attributes| accessors["accessors[]"]
    primitives -->|indices| accessors
    primitives -->|material| materials["materials[]"]
    
    materials -->|pbrMetallicRoughness| pbr["PBR properties"]
    materials -->|normalTexture| textures["textures[]"]
    materials -->|occlusionTexture| textures
    materials -->|emissiveTexture| textures
    
    textures -->|source| images["images[]"]
    textures -->|sampler| samplers["samplers[]"]
    
    animations["animations[]"] -->|channels| channels["channel objects"]
    channels -->|target.node| nodes
    animations -->|samplers| animSamplers["animation sampler objects"]
    animSamplers -->|input/output| accessors
    
    skins -->|joints| nodes
    skins -->|inverseBindMatrices| accessors
    
    accessors -->|bufferView| bufferViews["bufferViews[]"]
    bufferViews -->|buffer| buffers["buffers[]"]
```

Sources: [specification/2.0/Specification.adoc:591-597](), [specification/2.0/schema/glTF.schema.json:1-156]()

### Asset Metadata

Every glTF asset **MUST** include an `asset` object. The `asset` object defines:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `version` | string | Yes | glTF version ("2.0") |
| `minVersion` | string | No | Minimum glTF version required |
| `generator` | string | No | Tool that generated the file |
| `copyright` | string | No | Copyright information |

Example:
```json
{
    "asset": {
        "version": "2.0",
        "generator": "collada2gltf",
        "copyright": "2021 Khronos Group"
    }
}
```

Clients **MUST** check the `version` property. If `minVersion` is specified, clients **MUST** ensure they support that version or higher.

Sources: [specification/2.0/Specification.adoc:600-620]()

## Scene Graph Hierarchy

### Scenes

A glTF asset **MAY** contain zero or more `scene` objects in the `scenes` array. The optional root-level `scene` property specifies the default scene to display at load time.

Each `scene` object contains:
- `nodes`: Array of indices to root nodes
- `name`: Optional display name

All nodes listed in `scene.nodes` **MUST** be root nodes (not listed in any `node.children` array).

Sources: [specification/2.0/Specification.adoc:680-713](), [specification/2.0/schema/scene.schema.json:1-22]()

### Node Hierarchy

Nodes form the scene graph. The node hierarchy **MUST** be a set of disjoint strict trees (no cycles, each node has zero or one parent).

**Node Hierarchy Structure**
```mermaid
graph TB
    scene["scene"]
    scene -->|"nodes: [0, 3]"| node0["node 0 (root)"]
    scene -->|"nodes: [0, 3]"| node3["node 3 (root)"]
    
    node0 -->|"children: [1, 2]"| node1["node 1"]
    node0 -->|"children: [1, 2]"| node2["node 2"]
    node3 -->|"children: [4]"| node4["node 4"]
```

Sources: [specification/2.0/Specification.adoc:716-754](), [specification/2.0/schema/node.schema.json:13-21]()

### Node Properties

Each `node` object may contain:

| Property | Type | Description |
|----------|------|-------------|
| `children` | integer[] | Indices of child nodes |
| `mesh` | integer | Index of mesh to instantiate |
| `camera` | integer | Index of camera |
| `skin` | integer | Index of skin (requires `mesh`) |
| `matrix` | number[16] | 4×4 transformation matrix (column-major) |
| `translation` | number[3] | Translation vector [x, y, z] |
| `rotation` | number[4] | Rotation quaternion [x, y, z, w] |
| `scale` | number[3] | Scale vector [x, y, z] |
| `weights` | number[] | Morph target weights (requires `mesh`) |
| `name` | string | Optional display name |

Sources: [specification/2.0/schema/node.schema.json:1-97]()

### Transformations

A node defines its local space transformation using **either**:
- A `matrix` property (4×4 column-major transformation matrix), **OR**
- TRS properties: `translation`, `rotation`, and `scale`

When TRS properties are used, they **MUST** be postmultiplied in `T * R * S` order:
1. Scale is applied to vertices first
2. Then rotation
3. Then translation

The `matrix` property **MUST NOT** be present when a node is animated. When `matrix` is defined, it **MUST** be decomposable to TRS (no skew or shear).

The global transformation of a node is the product of its parent's global transformation and its own local transformation. Root nodes have global transformation equal to their local transformation.

**Default Values**
- `translation`: [0.0, 0.0, 0.0]
- `rotation`: [0.0, 0.0, 0.0, 1.0] (identity quaternion)
- `scale`: [1.0, 1.0, 1.0]
- `matrix`: 4×4 identity matrix

Sources: [specification/2.0/Specification.adoc:756-845](), [specification/2.0/schema/node.schema.json:27-95]()

## Binary Data Storage

glTF uses a three-tier data access pattern: **buffers** store raw binary data, **bufferViews** define subranges of buffers, and **accessors** provide typed views into bufferViews.

**Three-Tier Data Access Pattern**
```mermaid
graph TB
    subgraph "Data Sources"
        uri[".bin file URI"]
        datauri["Data URI"]
        glb["GLB BIN chunk"]
    end
    
    subgraph "buffers[]"
        buffer0["buffer 0<br/>byteLength: 102400<br/>uri: 'data.bin'"]
    end
    
    subgraph "bufferViews[]"
        bv0["bufferView 0<br/>buffer: 0<br/>byteOffset: 0<br/>byteLength: 25600<br/>target: 34962"]
        bv1["bufferView 1<br/>buffer: 0<br/>byteOffset: 25600<br/>byteLength: 6400<br/>target: 34963"]
    end
    
    subgraph "accessors[]"
        acc0["accessor 0<br/>bufferView: 0<br/>byteOffset: 0<br/>componentType: 5126<br/>count: 2399<br/>type: 'VEC3'"]
        acc1["accessor 1<br/>bufferView: 1<br/>componentType: 5123<br/>count: 3200<br/>type: 'SCALAR'"]
    end
    
    subgraph "Consumers"
        positions["primitive.attributes.POSITION"]
        indices["primitive.indices"]
    end
    
    uri -.-> buffer0
    datauri -.-> buffer0
    glb -.-> buffer0
    
    buffer0 --> bv0
    buffer0 --> bv1
    
    bv0 --> acc0
    bv1 --> acc1
    
    acc0 --> positions
    acc1 --> indices
```

All buffer data **MUST** use little-endian byte order.

Sources: [specification/2.0/Specification.adoc:848-883]()

### Buffers

A `buffer` points to binary data stored externally or embedded in the JSON. The `buffer` object defines:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `uri` | string | No | URI to binary data (or Data URI) |
| `byteLength` | integer | Yes | Length of buffer in bytes |

The `uri` property may be:
- A relative path to a `.bin` file
- An HTTP(S) URL
- A Data URI with base64-encoded data
- Omitted (buffer data is in GLB BIN chunk)

The size limit for buffers is 2^53 bytes (JSON number limit). GLB binary chunks are limited to 2^32-1 bytes.

Sources: [specification/2.0/Specification.adoc:856-883]()

### BufferViews

A `bufferView` defines a contiguous segment within a buffer. The `bufferView` object defines:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `buffer` | integer | Yes | Index of buffer |
| `byteOffset` | integer | No | Offset into buffer (default: 0) |
| `byteLength` | integer | Yes | Length of view in bytes |
| `byteStride` | integer | No | Stride for interleaved data (4-252, multiple of 4) |
| `target` | integer | No | GPU buffer type hint: 34962 (ARRAY_BUFFER) or 34963 (ELEMENT_ARRAY_BUFFER) |

When two or more accessors use the same bufferView, `byteStride` **MUST** be defined.

Sources: [specification/2.0/schema/bufferView.schema.json:1-57]()

### Accessors

An `accessor` defines typed access to data in a bufferView. The `accessor` object defines:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `bufferView` | integer | No | Index of bufferView (if undefined, initialized with zeros) |
| `byteOffset` | integer | No | Offset into bufferView (default: 0, must be multiple of component size) |
| `componentType` | integer | Yes | Data type: 5120 (BYTE), 5121 (UNSIGNED_BYTE), 5122 (SHORT), 5123 (UNSIGNED_SHORT), 5125 (UNSIGNED_INT), 5126 (FLOAT) |
| `normalized` | boolean | No | Whether integer data should be normalized |
| `count` | integer | Yes | Number of elements (not bytes) |
| `type` | string | Yes | Element type: "SCALAR", "VEC2", "VEC3", "VEC4", "MAT2", "MAT3", "MAT4" |
| `max` | number[] | No | Maximum value per component |
| `min` | number[] | No | Minimum value per component |
| `sparse` | object | No | Sparse storage of deviating values |

**Component Type Constants**
- 5120 = BYTE (signed 8-bit integer)
- 5121 = UNSIGNED_BYTE (unsigned 8-bit integer)
- 5122 = SHORT (signed 16-bit integer)
- 5123 = UNSIGNED_SHORT (unsigned 16-bit integer)
- 5125 = UNSIGNED_INT (unsigned 32-bit integer)
- 5126 = FLOAT (32-bit floating-point)

UNSIGNED_INT **MUST NOT** be used except for `mesh.primitive.indices`.

Sources: [specification/2.0/schema/accessor.schema.json:1-136]()

## Core Components

### Meshes and Primitives

Meshes are collections of primitives, each defining geometry to be rendered. Each primitive includes:
- `attributes`: Vertex attributes (positions, normals, texcoords)
- `indices` (optional): Element indices for indexed geometry
- `material`: Reference to a material
- `mode`: Topology type (e.g., TRIANGLES, LINES)
- `targets` (optional): Morph targets

```mermaid
flowchart TD
    MESH["mesh"]
    PRIM1["primitive 1"]
    PRIM2["primitive 2"]
    
    MESH --> PRIM1
    MESH --> PRIM2
    
    subgraph "Primitive"
        ATTR["attributes"]
        POS["POSITION (accessor)"]
        NORM["NORMAL (accessor)"]
        TEX["TEXCOORD_0 (accessor)"]
        IND["indices (accessor)"]
        MAT["material"]
        MODE["mode (TRIANGLES, etc.)"]
    end
    
    ATTR --> POS
    ATTR --> NORM
    ATTR --> TEX
```

Sources: [specification/2.0/schema/mesh.schema.json:1-31](), [specification/2.0/schema/mesh.primitive.schema.json:1-89]()

### Materials

Materials define the appearance of meshes, primarily using a Physically Based Rendering (PBR) model with:
- `pbrMetallicRoughness`: Defines base color, metallic and roughness properties
- `normalTexture`: For normal mapping
- `occlusionTexture`: For ambient occlusion
- `emissiveTexture` and `emissiveFactor`: For emissive surfaces
- `alphaMode` and `alphaCutoff`: For transparency

Sources: [specification/2.0/Specification.adoc:656-677]()

### Animations

Animations contain keyframe data to animate nodes. Each animation includes:
- `channels`: Links animation data to target properties on nodes
- `samplers`: Defines interpolation curves

```mermaid
flowchart LR
    subgraph "Animation"
        ANIM["animation"]
        CHANNEL["channel"]
        SAMPLER["sampler"]
        TARGET["target"]
        
        ANIM --> CHANNEL
        CHANNEL --> SAMPLER
        CHANNEL --> TARGET
        
        TARGET --> NODE["node"]
        TARGET --> PATH["path (translation/rotation/scale/weights)"]
        
        SAMPLER --> INPUT["input (time accessor)"]
        SAMPLER --> OUTPUT["output (keyframe data accessor)"]
        SAMPLER --> INTERP["interpolation"]
    end
```

Sources: [specification/2.0/schema/animation.schema.json:1-30](), [specification/2.0/schema/animation.sampler.schema.json:1-44](), [specification/2.0/schema/animation.channel.target.schema.json:1-37]()

### Textures, Samplers, and Images

Textures combine image data with sampling parameters:
- `texture`: References an image and a sampler
- `sampler`: Defines filtering and wrapping modes
- `image`: Stores or references the actual image data

Sources: [specification/2.0/schema/texture.schema.json:1-22](), [specification/2.0/schema/sampler.schema.json:1-122]()

### Cameras

Cameras define the projection for viewing a scene:
- `perspective`: For perspective projection
- `orthographic`: For orthographic projection
- `type`: Specifies the camera type

Sources: [specification/2.0/schema/camera.schema.json:1-40]()

### Skins

Skins define joints and matrices for skeletal animation:
- `joints`: Indices of nodes used as joints
- `inverseBindMatrices`: Accessor containing inverse bind matrices
- `skeleton` (optional): Root node of the skeleton

Sources: [specification/2.0/schema/skin.schema.json:1-34]()

## Binary Data Encoding

glTF specifies precise rules for binary data encoding:
- All buffer data uses little-endian byte order
- Vertex attributes have specific alignment requirements
- Matrix data is stored in column-major order

## Versioning and Compatibility

The glTF 2.0 specification uses semantic versioning:
- Minor version updates (2.x) must be backward and forward compatible
- Major version updates may introduce breaking changes

## File Extensions and Media Types

- JSON glTF files use `.gltf` extension and `model/gltf+json` media type
- GLB files use `.glb` extension and `model/gltf-binary` media type
- Buffer files typically use `.bin` extension and `application/octet-stream` media type

Sources: [specification/2.0/Specification.adoc:428-460]()

## Relationship to Extensions

The core specification defines baseline functionality for glTF assets. Additional features can be added through extensions:
- Extensions declare their usage in `extensionsUsed` array
- Required extensions are listed in `extensionsRequired` array
- For detailed information on extensions, see [Extension System](#3)

Sources: [specification/2.0/README.md:17-19](), [specification/2.0/schema/glTF.schema.json:9-26]()

---

