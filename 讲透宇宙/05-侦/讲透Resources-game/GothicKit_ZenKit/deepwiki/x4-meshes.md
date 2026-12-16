<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page Meshes · fetched 2026-11-16 -->

# Meshes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Mesh.hh](include/zenkit/Mesh.hh)
- [include/zenkit/World.hh](include/zenkit/World.hh)
- [include/zenkit/world/WayNet.hh](include/zenkit/world/WayNet.hh)
- [src/Font.cc](src/Font.cc)
- [src/Mesh.cc](src/Mesh.cc)
- [src/ModelScript.cc](src/ModelScript.cc)
- [src/ModelScriptDsl.cc](src/ModelScriptDsl.cc)
- [src/ModelScriptDsl.hh](src/ModelScriptDsl.hh)
- [src/World.cc](src/World.cc)
- [src/world/WayNet.cc](src/world/WayNet.cc)
- [tests/TestArchive.cc](tests/TestArchive.cc)
- [tests/TestModelScript.cc](tests/TestModelScript.cc)
- [tests/TestWorld.cc](tests/TestWorld.cc)

</details>



This page documents the ZenKit mesh format, which represents static 3D geometry in Gothic engine files. Meshes contain vertex data, polygon definitions, materials, and lightmaps. They appear both as standalone `.MSH` files and embedded within world archives (`.ZEN` files).

For information about animated skeletal models, see [Models and Animations](#3.3.2). For material properties and texture references, see [Textures and Materials](#3.3.4). For the overall world structure that contains meshes, see [World Structure](#3.1.1).

## Overview

The `Mesh` class represents a complete static mesh with all associated rendering data. Meshes in Gothic are used for:

- **World geometry**: The `world_mesh` in `World` objects contains the entire static level geometry
- **Static decorative objects**: Standalone `.MSH` files for props and scenery
- **Lightmap-baked surfaces**: Pre-calculated lighting stored per-polygon

A mesh stores geometry in a polygon-based format that gets triangulated for rendering. The original format uses n-gons (polygons with any number of vertices), which are converted to triangle fans during the triangulation process.

**Sources:** [include/zenkit/Mesh.hh:84-129](), [src/Mesh.cc:33-36]()

## Mesh Data Structure

```mermaid
classDiagram
    class Mesh {
        +Date date
        +string name
        +AxisAlignedBoundingBox bbox
        +OrientedBoundingBox obb
        +vector~Material~ materials
        +vector~Vec3~ vertices
        +vector~VertexFeature~ features
        +vector~LightMap~ lightmaps
        +vector~Polygon~ geometry
        +vector~uint32~ polygon_vertex_indices
        +vector~uint32~ polygon_feature_indices
        +PolygonList polygons
        +load(Read* r, bool force_wide_indices)
        +load(Read* r, vector leaf_polygons, bool force_wide_indices)
        +save(Write* w, GameVersion version)
    }
    
    class VertexFeature {
        +Vec2 texture
        +uint32 light
        +Vec3 normal
    }
    
    class Polygon {
        +uint32 material
        +int32 lightmap
        +PolygonFlagSet flags
        +size_t index_count
        +size_t index_offset
        +float plane_distance
        +Vec3 plane_normal
    }
    
    class PolygonList {
        +vector~uint32~ material_indices
        +vector~int32~ lightmap_indices
        +vector~uint32~ feature_indices
        +vector~uint32~ vertex_indices
        +vector~PolygonFlagSet~ flags
    }
    
    class LightMap {
        +shared_ptr~Texture~ image
        +Vec3[2] normals
        +Vec3 origin
    }
    
    class PolygonFlagSet {
        +uint8 is_portal
        +uint8 is_occluder
        +uint8 is_sector
        +uint8 should_relight
        +uint8 is_outdoor
        +uint8 is_ghost_occluder
        +uint8 is_dynamically_lit
        +int16 sector_index
        +uint8 is_lod
        +uint8 normal_axis
    }
    
    Mesh "1" --> "*" VertexFeature
    Mesh "1" --> "*" Polygon
    Mesh "1" --> "1" PolygonList
    Mesh "1" --> "*" LightMap
    Polygon "1" --> "1" PolygonFlagSet
```

**Sources:** [include/zenkit/Mesh.hh:18-83](), [include/zenkit/Mesh.hh:84-129]()

## Vertex Data

### Vertex Positions

The `vertices` vector contains 3D positions (`Vec3`) for each vertex in the mesh. These are stored in world-space coordinates.

**Sources:** [include/zenkit/Mesh.hh:113-114]()

### Vertex Features

Each vertex has associated rendering attributes stored in the `features` vector as `VertexFeature` structures:

| Field | Type | Description |
|-------|------|-------------|
| `texture` | `Vec2` | UV texture coordinates for material mapping |
| `light` | `uint32_t` | Pre-calculated vertex lighting value (RGBA packed) |
| `normal` | `Vec3` | Vertex normal vector for lighting calculations |

The features are indexed separately from vertices, allowing vertex position sharing while maintaining unique texture coordinates and normals per polygon corner.

**Sources:** [include/zenkit/Mesh.hh:25-35](), [include/zenkit/Mesh.hh:116-117](), [src/Mesh.cc:73-81]()

## Polygon Data and Triangulation

### Original Polygon Format

Meshes store polygons in the `geometry` vector as n-gons (polygons with arbitrary vertex counts). Each `Polygon` contains:

| Field | Type | Description |
|-------|------|-------------|
| `material` | `uint32_t` | Index into `materials` vector |
| `lightmap` | `int32_t` | Index into `lightmaps` vector, or -1 if none |
| `flags` | `PolygonFlagSet` | Polygon rendering and collision flags |
| `index_count` | `size_t` | Number of vertices in this polygon |
| `index_offset` | `size_t` | Starting index in `polygon_vertex_indices` |
| `plane_distance` | `float` | Plane equation D component |
| `plane_normal` | `Vec3` | Plane equation normal vector |

The actual vertex and feature indices are stored in separate arrays:
- `polygon_vertex_indices`: Indices into `vertices`
- `polygon_feature_indices`: Indices into `features`

**Sources:** [include/zenkit/Mesh.hh:72-82](), [include/zenkit/Mesh.hh:122-124](), [src/Mesh.cc:83-138]()

### Triangulated Format

```mermaid
graph TB
    subgraph "Raw Polygon Data"
        Geometry["geometry<br/>(Polygon objects)"]
        PolyVertIdx["polygon_vertex_indices<br/>(per-polygon vertices)"]
        PolyFeatIdx["polygon_feature_indices<br/>(per-polygon features)"]
    end
    
    subgraph "Triangulation Process"
        Triangulate["triangulate()<br/>Convert n-gons to triangles"]
        LeafPolys["leaf_polygons<br/>(BSP leaf polygon indices)"]
    end
    
    subgraph "Triangulated Output"
        PolygonList["polygons (PolygonList)"]
        MatIndices["material_indices<br/>(one per triangle)"]
        LMIndices["lightmap_indices<br/>(one per triangle)"]
        VertIndices["vertex_indices<br/>(3 per triangle)"]
        FeatIndices["feature_indices<br/>(3 per triangle)"]
        Flags["flags<br/>(one per triangle)"]
    end
    
    Geometry --> Triangulate
    PolyVertIdx --> Triangulate
    PolyFeatIdx --> Triangulate
    LeafPolys --> Triangulate
    
    Triangulate --> PolygonList
    PolygonList --> MatIndices
    PolygonList --> LMIndices
    PolygonList --> VertIndices
    PolygonList --> FeatIndices
    PolygonList --> Flags
```

The `triangulate()` method converts n-gons into triangles using a triangle fan decomposition. This process:

1. Filters polygons based on `leaf_polygons` indices (from BSP tree leaves)
2. Skips portals, ghost occluders, and outdoor polygons
3. Decomposes each n-gon into (n-2) triangles
4. Stores results in the `polygons` member as a `PolygonList`

The `PolygonList` contains parallel arrays where every 3 consecutive entries form one triangle. This format is more suitable for direct rendering with modern graphics APIs.

**Sources:** [src/Mesh.cc:192-227](), [include/zenkit/Mesh.hh:54-70]()

### Polygon Flags

The `PolygonFlagSet` structure controls polygon behavior:

| Field | Bits | Description |
|-------|------|-------------|
| `is_portal` | 2 | Portal polygon type (0=none, 1-3=portal types) |
| `is_occluder` | 1 | Blocks visibility for occlusion culling |
| `is_sector` | 1 | Defines a sector boundary |
| `should_relight` | 1 | Gothic 2: Requires dynamic relighting |
| `is_outdoor` | 1 | Exposed to outdoor lighting |
| `is_ghost_occluder` | 1 | Invisible occluder |
| `is_dynamically_lit` | 1 | Gothic 2: Uses dynamic lighting |
| `sector_index` | 16 | Sector ID this polygon belongs to |
| `is_lod` | 1 | Gothic 1: Level of detail flag |
| `normal_axis` | 2 | Gothic 1: Dominant normal axis (0=X, 1=Y, 2=Z) |

**Sources:** [include/zenkit/Mesh.hh:38-52](), [src/Mesh.cc:100-122]()

## Materials and Lightmaps

### Materials

The `materials` vector contains `Material` objects defining surface properties for polygons. Each polygon references a material by index. Materials specify textures, colors, and rendering properties.

See [Textures and Materials](#3.3.4) for detailed material documentation.

**Sources:** [include/zenkit/Mesh.hh:110-111](), [src/Mesh.cc:55-63]()

### Lightmaps

Lightmaps store pre-calculated lighting in texture format. The `lightmaps` vector contains `LightMap` structures:

| Field | Type | Description |
|-------|------|-------------|
| `image` | `shared_ptr<Texture>` | Lightmap texture data |
| `normals` | `Vec3[2]` | Two normal vectors defining UV orientation |
| `origin` | `Vec3` | World-space origin point for UV mapping |

Lightmaps can be stored in two formats:
- **Shared lightmaps** (`LIGHTMAPS_SHARED` chunk): Multiple lightmaps reference shared texture objects
- **Individual lightmaps** (`LIGHTMAPS` chunk): Each lightmap has its own texture

Polygons reference lightmaps by index in the `lightmap` field, or use -1 for no lightmap.

**Sources:** [include/zenkit/Mesh.hh:18-23](), [src/Mesh.cc:140-181]()

## File Format

The mesh binary format uses a chunked structure with the following chunk types:

```mermaid
graph LR
    Start["File Start"] --> Marker["MARKER (0xB000)<br/>Version + Date + Name"]
    Marker --> BBox["BBOX (0xB010)<br/>AABB + OBB"]
    BBox --> Material["MATERIAL (0xB020)<br/>Material Archive"]
    Material --> Vertices["VERTICES (0xB030)<br/>Vertex Positions"]
    Vertices --> Features["FEATURES (0xB040)<br/>Vertex Features"]
    Features --> Polygons["POLYGONS (0xB050)<br/>Polygon Data"]
    Polygons --> Lightmaps["LIGHTMAPS_SHARED (0xB026)<br/>or LIGHTMAPS (0xB025)"]
    Lightmaps --> End["END (0xB060)"]
```

### Chunk Descriptions

| Chunk Type | ID | Content |
|------------|-----|---------|
| `MARKER` | 0xB000 | Version (uint16), creation date, mesh name |
| `BBOX` | 0xB010 | Axis-aligned bounding box, oriented bounding box |
| `MATERIAL` | 0xB020 | Embedded archive containing material objects |
| `VERTICES` | 0xB030 | Count (uint32) + array of Vec3 positions |
| `FEATURES` | 0xB040 | Count (uint32) + array of VertexFeature structs |
| `POLYGONS` | 0xB050 | Count (uint32) + polygon definitions with indices |
| `LIGHTMAPS_SHARED` | 0xB026 | Shared textures + lightmap definitions |
| `LIGHTMAPS` | 0xB025 | Individual lightmap textures + definitions |
| `END` | 0xB060 | Marks end of mesh data |

**Sources:** [src/Mesh.cc:14-24](), [src/Mesh.cc:41-189]()

### Polygon Chunk Format

Each polygon in the `POLYGONS` chunk contains:

1. Material index (uint16)
2. Lightmap index (int16, -1 if none)
3. Plane distance (float)
4. Plane normal (Vec3)
5. Flags (format depends on version)
6. Vertex count (uint8)
7. For each vertex:
   - Vertex index (uint16 for Gothic 1, uint32 for Gothic 2)
   - Feature index (uint32)

The polygon structure stores vertices as a contiguous run, with each polygon tracking its `index_offset` and `index_count` into the shared index arrays.

**Sources:** [src/Mesh.cc:83-138](), [src/Mesh.cc:298-336]()

## Loading and Saving

### Loading Process

```mermaid
flowchart TD
    Start["load(Read* r, ...)"] --> ReadChunks["Read chunked data<br/>proto::read_chunked"]
    ReadChunks --> Marker["Process MARKER<br/>version, date, name"]
    Marker --> BBox["Process BBOX<br/>bbox, obb"]
    BBox --> Materials["Process MATERIAL<br/>ReadArchive::from()"]
    Materials --> Verts["Process VERTICES<br/>read Vec3 array"]
    Verts --> Feats["Process FEATURES<br/>read VertexFeature array"]
    Feats --> Polys["Process POLYGONS<br/>read polygon data"]
    Polys --> LMaps["Process LIGHTMAPS<br/>shared or individual"]
    LMaps --> HasLeafs{"leaf_polygons<br/>provided?"}
    HasLeafs -->|Yes| Triangulate["triangulate()<br/>convert to triangles"]
    HasLeafs -->|No| Done["Done"]
    Triangulate --> Done
```

The mesh can be loaded in two ways:

1. **Basic load**: `load(Read* r, bool force_wide_indices)`
   - Reads mesh data without triangulation
   - Stores raw polygon format in `geometry`

2. **Load with triangulation**: `load(Read* r, std::vector<uint32_t> const& leaf_polygons, bool force_wide_indices)`
   - Reads mesh data
   - Triangulates polygons referenced in BSP leaf nodes
   - Stores triangulated data in `polygons`

The `force_wide_indices` parameter forces 32-bit vertex indices even for Gothic 1 files (used for XZEN format).

**Sources:** [src/Mesh.cc:33-190](), [include/zenkit/Mesh.hh:90-91]()

### Saving Process

The `save(Write* w, GameVersion version)` method writes mesh data in chunked format:

1. Writes `MARKER` chunk with version (9 for Gothic 1, 265 for Gothic 2)
2. Writes `BBOX` chunk with bounding boxes
3. Writes `MATERIAL` chunk as embedded binary archive
4. Writes `LIGHTMAPS_SHARED` chunk with deduplicated textures
5. Writes `VERTICES` chunk with positions
6. Writes `FEATURES` chunk with vertex attributes
7. Writes `POLYGONS` chunk with polygon data
8. Writes `END` chunk

**Sources:** [src/Mesh.cc:229-339]()

## Version Differences

### Gothic 1 vs Gothic 2

| Aspect | Gothic 1 | Gothic 2 |
|--------|----------|----------|
| Version number | 9 | 265 |
| Vertex indices | 16-bit (uint16) | 32-bit (uint32) |
| Polygon flags | 2 bytes | 1 byte + int16 sector |
| Flag: `is_lod` | Present | Absent |
| Flag: `normal_axis` | Present (2 bits) | Absent |
| Flag: `should_relight` | Absent | Present |
| Flag: `is_dynamically_lit` | Absent | Present |

The version affects:
- Index size in polygon vertex references
- Polygon flag layout and available flags
- Binary serialization format

**Sources:** [src/Mesh.cc:11-12](), [src/Mesh.cc:100-122](), [src/Mesh.cc:125-129](), [src/Mesh.cc:308-323]()

### XZEN Format

The XZEN format (used by some tools) forces wide (32-bit) vertex indices even in Gothic 1 files. This is detected by checking the archive header's `user` field and setting `force_wide_indices` to true.

**Sources:** [src/World.cc:103-106]()

---

