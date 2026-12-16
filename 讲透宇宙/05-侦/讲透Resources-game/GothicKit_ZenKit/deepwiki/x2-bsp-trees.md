<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page BSP Trees · fetched 2026-11-16 -->

# BSP Trees

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/World.hh](include/zenkit/World.hh)
- [include/zenkit/world/BspTree.hh](include/zenkit/world/BspTree.hh)
- [include/zenkit/world/WayNet.hh](include/zenkit/world/WayNet.hh)
- [src/World.cc](src/World.cc)
- [src/vobs/Camera.cc](src/vobs/Camera.cc)
- [src/vobs/MovableObject.cc](src/vobs/MovableObject.cc)
- [src/world/BspTree.cc](src/world/BspTree.cc)
- [src/world/VobTree.cc](src/world/VobTree.cc)
- [src/world/WayNet.cc](src/world/WayNet.cc)
- [tests/TestModelAnimation.cc](tests/TestModelAnimation.cc)
- [tests/TestWorld.cc](tests/TestWorld.cc)

</details>



This page documents the Binary Space Partitioning (BSP) tree implementation in ZenKit, which is used for spatial organization, collision detection, and rapid rendering of Gothic game worlds. For information about the overall world structure that contains the BSP tree, see [World Structure](#3.1.1). For navigation networks, see [Way Networks](#3.1.3).

## Purpose and Overview

BSP trees in the ZenGin are used to organize the polygonal geometry of game worlds into a hierarchical spatial structure. This enables efficient:

- **Spatial queries**: Determining which polygons are visible from a given viewpoint
- **Collision detection**: Quickly finding geometry that intersects with rays or bounding volumes
- **Sector management**: Organizing indoor and outdoor areas into discrete zones
- **Lighting**: Storing pre-computed light points for each spatial region

The `BspTree` class represents this structure and is always embedded within a `World` object as the `world_bsp_tree` member. BSP trees are stored in the binary "MeshAndBsp" section of `.ZEN` world files.

Sources: [include/zenkit/world/BspTree.hh:49-82](), [src/World.cc:89-114]()

## Core Data Structures

### BspTree Class

```mermaid
classDiagram
    class BspTree {
        +BspTreeType mode
        +vector~uint32_t~ polygon_indices
        +vector~uint32_t~ leaf_polygons
        +vector~Vec3~ light_points
        +vector~BspSector~ sectors
        +vector~uint32_t~ portal_polygon_indices
        +vector~BspNode~ nodes
        +vector~uint64_t~ leaf_node_indices
        +load(Read* r, uint32_t version)
        +save(Write* w, GameVersion version)
    }
    
    class BspNode {
        +Vec4 plane
        +AxisAlignedBoundingBox bbox
        +uint32_t polygon_index
        +uint32_t polygon_count
        +int32_t front_index
        +int32_t back_index
        +int32_t parent_index
        +uint8_t lod
        +is_leaf() bool
    }
    
    class BspSector {
        +string name
        +vector~uint32_t~ node_indices
        +vector~uint32_t~ portal_polygon_indices
    }
    
    class BspTreeType {
        <<enumeration>>
        INDOOR
        OUTDOOR
    }
    
    BspTree "1" *-- "many" BspNode
    BspTree "1" *-- "many" BspSector
    BspTree --> BspTreeType
```

Sources: [include/zenkit/world/BspTree.hh:16-82]()

### BspNode Structure

Each `BspNode` represents either a splitting plane (interior node) or a spatial region containing polygons (leaf node). The node structure uses signed indices to build the tree hierarchy:

| Field | Type | Purpose |
|-------|------|---------|
| `plane` | `Vec4` | Plane equation (w, x, y, z) for splitting. Only valid for interior nodes. |
| `bbox` | `AxisAlignedBoundingBox` | Bounding volume of this node's space |
| `polygon_index` | `uint32_t` | Starting index into `polygon_indices` array |
| `polygon_count` | `uint32_t` | Number of polygons in this node |
| `front_index` | `int32_t` | Index of front child node (-1 if none) |
| `back_index` | `int32_t` | Index of back child node (-1 if none) |
| `parent_index` | `int32_t` | Index of parent node (-1 for root) |
| `lod` | `uint8_t` | Level of detail flag (Gothic 1 only) |

Leaf nodes are identified by having both `front_index == -1` and `back_index == -1`, checked by the `is_leaf()` method.

Sources: [include/zenkit/world/BspTree.hh:26-40]()

### BspSector Structure

Sectors divide the world into named regions, primarily used for outdoor environments. Each sector references a set of BSP nodes and portal polygons:

- `name`: Human-readable sector identifier (e.g., "WALD11", "OWCAVE01")
- `node_indices`: List of BSP node indices belonging to this sector
- `portal_polygon_indices`: Polygon indices that form portals to other sectors

Sources: [include/zenkit/world/BspTree.hh:43-47](), [tests/TestWorld.cc:171-180]()

## File Format Structure

BSP trees are serialized using a chunked binary format. Each chunk has a 2-byte type identifier followed by a 4-byte size, then the chunk data.

### Chunk Types

```mermaid
graph TB
    Start["BSP Tree Data Stream"]
    Start --> Header["HEADER Chunk<br/>0xC000"]
    Header --> Polygons["POLYGONS Chunk<br/>0xC010"]
    Polygons --> Tree["TREE Chunk<br/>0xC040"]
    Tree --> Light["LIGHT Chunk<br/>0xC045"]
    Light --> Outdoors["OUTDOORS Chunk<br/>0xC050"]
    Outdoors --> End["END Chunk<br/>0xC0FF"]
    
    Header -.-> H1["ushort: unknown<br/>uint: BspTreeType mode"]
    Polygons -.-> P1["uint: count<br/>uint[]: polygon_indices"]
    Tree -.-> T1["uint: node_count<br/>uint: leaf_count<br/>BspNode[]: nodes"]
    Light -.-> L1["Vec3[]: light_points<br/>(one per leaf node)"]
    Outdoors -.-> O1["uint: sector_count<br/>BspSector[]: sectors<br/>uint[]: portal_polygon_indices"]
    End -.-> E1["ubyte: 'B' (padding)"]
```

Sources: [src/world/BspTree.cc:14-21](), [src/world/BspTree.cc:74-157]()

### TREE Chunk Node Encoding

The TREE chunk contains a recursive node structure. Each node is serialized with conditional children:

1. **Node header** (always present):
   - `AxisAlignedBoundingBox bbox`
   - `uint32_t polygon_index`
   - `uint32_t polygon_count`

2. **Interior node data** (only if not a leaf):
   - `uint8_t flags` - Bit flags indicating child presence
     - Bit 0 (0x01): Front child exists
     - Bit 1 (0x02): Back child exists
     - Bit 2 (0x04): Front child is leaf
     - Bit 3 (0x08): Back child is leaf
   - `Vec4 plane` - Splitting plane equation
   - `uint8_t lod` - LOD flag (Gothic 1 only)
   
3. **Children** (if indicated by flags):
   - Front child node (recursive)
   - Back child node (recursive)

The parser recursively builds the node tree by following these flags, storing children in the order they appear.

Sources: [src/world/BspTree.cc:23-72](), [src/world/BspTree.cc:174-209]()

## Version Differences

BSP trees have different version identifiers between Gothic 1 and Gothic 2:

| Version | Identifier | Differences |
|---------|-----------|-------------|
| Gothic 1 | `0x2090000` | Includes `lod` byte in interior nodes |
| Gothic 2 | `0x4090000` | No `lod` byte in nodes |

The version is stored at the beginning of the "MeshAndBsp" section and is used to automatically detect the game version when loading worlds.

Sources: [src/World.cc:12-13](), [src/World.cc:36-39](), [src/world/BspTree.cc:11-12](), [src/world/BspTree.cc:48-49](), [src/world/BspTree.cc:204-206]()

## Loading Process

### BSP Tree Loading Flow

```mermaid
graph TD
    WorldLoad["World::load()"]
    DetectVersion["determine_world_version()"]
    ParseArchive["ReadArchive::from()"]
    FindMeshAndBsp["Find 'MeshAndBsp' object"]
    ReadVersion["Read BSP version uint"]
    BspLoad["BspTree::load(Read*, version)"]
    
    WorldLoad --> DetectVersion
    DetectVersion --> ParseArchive
    ParseArchive --> FindMeshAndBsp
    FindMeshAndBsp --> ReadVersion
    ReadVersion --> Return["Return GameVersion"]
    WorldLoad --> BspLoad
    
    BspLoad --> ReadChunks["proto::read_chunked()"]
    ReadChunks --> ProcessHeader["Process HEADER chunk"]
    ReadChunks --> ProcessPolygons["Process POLYGONS chunk"]
    ReadChunks --> ProcessTree["Process TREE chunk"]
    ProcessTree --> ParseNodes["_parse_bsp_nodes()"]
    ParseNodes --> BuildLeafPolygons["Build leaf_polygons array"]
    ReadChunks --> ProcessLight["Process LIGHT chunk"]
    ReadChunks --> ProcessOutdoors["Process OUTDOORS chunk"]
    ReadChunks --> ProcessEnd["Process END chunk"]
```

Sources: [src/World.cc:23-46](), [src/World.cc:89-114](), [src/world/BspTree.cc:74-158]()

### Leaf Polygon Collection

After loading the node tree, the loader builds the `leaf_polygons` vector by iterating through all leaf nodes and collecting their polygon indices:

```
For each leaf_node_index in leaf_node_indices:
    node = nodes[leaf_node_index]
    For i in 0..node.polygon_count:
        leaf_polygons.push(polygon_indices[node.polygon_index + i])
Sort leaf_polygons
```

This creates a sorted list of all polygons contained in leaf nodes, which is used by the mesh loading process.

Sources: [src/world/BspTree.cc:100-108]()

## Integration with World

### World-BspTree-Mesh Relationship

```mermaid
graph LR
    ZenFile[".ZEN File"]
    Archive["ReadArchive"]
    World["World"]
    MeshAndBsp["'MeshAndBsp' Section"]
    
    ZenFile --> Archive
    Archive --> World
    World --> MeshAndBsp
    
    MeshAndBsp --> BspVersion["BSP Version (uint)"]
    MeshAndBsp --> Size["Size (uint)"]
    MeshAndBsp --> MeshData["Mesh Chunks"]
    MeshAndBsp --> BspData["BSP Chunks"]
    
    BspVersion --> DetectGame["Detect Gothic 1 vs 2"]
    MeshData --> WorldMesh["World::world_mesh"]
    BspData --> WorldBspTree["World::world_bsp_tree"]
    
    WorldBspTree --> LeafPolygons["BspTree::leaf_polygons"]
    LeafPolygons -.-> MeshLoad["Mesh::load()<br/>uses leaf_polygons"]
```

Sources: [src/World.cc:89-114]()

The BSP tree is loaded from the "MeshAndBsp" section in a specific order:

1. Read BSP version (uint32) and size (uint32)
2. Record mesh data offset
3. Skip to BSP chunks (identified by 0xB060 chunk marker)
4. Load BSP tree with `BspTree::load()`
5. Return to mesh offset
6. Load mesh with `Mesh::load()`, passing `leaf_polygons` from BSP tree
7. Restore position after BSP tree end

Sources: [src/World.cc:89-114]()

## Saving Process

When saving a BSP tree, chunks are written in the same order they were loaded:

1. **HEADER**: Write mode and unknown value (always 2)
2. **POLYGONS**: Write polygon index count and all indices
3. **TREE**: Write node/leaf counts and all nodes recursively
4. **LIGHT**: Write all light points (one per leaf node)
5. **OUTDOORS**: Write sectors and portal polygon indices
6. **END**: Write 'B' padding byte

The node tree must be stored in a specific order such that parent nodes appear before their children in the vector, otherwise the recursive save will produce incorrect output.

Sources: [src/world/BspTree.cc:160-243]()

## Practical Usage

### Accessing BSP Tree Data

The BSP tree is accessed through the `World` object:

```cpp
World world;
world.load(reader);

// Access the BSP tree
BspTree& bsp = world.world_bsp_tree;

// Check tree mode
if (bsp.mode == BspTreeType::OUTDOOR) {
    // Process outdoor sectors
    for (auto& sector : bsp.sectors) {
        // sector.name, sector.node_indices, etc.
    }
}

// Iterate through leaf nodes
for (uint64_t leaf_idx : bsp.leaf_node_indices) {
    BspNode& leaf = bsp.nodes[leaf_idx];
    // Process leaf polygons
    for (uint32_t i = 0; i < leaf.polygon_count; ++i) {
        uint32_t poly_idx = bsp.polygon_indices[leaf.polygon_index + i];
        // poly_idx refers to world_mesh.polygons
    }
}
```

Sources: [include/zenkit/World.hh:83](), [include/zenkit/world/BspTree.hh:53-82]()

### Node Traversal

Interior nodes can be traversed recursively by following the `front_index` and `back_index` fields:

```cpp
void traverse_node(BspTree const& tree, int32_t node_idx) {
    if (node_idx == -1) return;
    
    BspNode const& node = tree.nodes[node_idx];
    
    if (node.is_leaf()) {
        // Process leaf node
    } else {
        // Process interior node plane
        // Recurse into children
        traverse_node(tree, node.front_index);
        traverse_node(tree, node.back_index);
    }
}
```

Sources: [include/zenkit/world/BspTree.hh:37-39](), [src/world/BspTree.cc:23-72]()

### Light Points

Each leaf node has an associated light point stored in `light_points`. The light point for leaf node at index `i` in `leaf_node_indices` is found at `light_points[i]`:

```cpp
for (size_t i = 0; i < bsp.leaf_node_indices.size(); ++i) {
    uint64_t leaf_idx = bsp.leaf_node_indices[i];
    BspNode const& leaf = bsp.nodes[leaf_idx];
    Vec3 const& light_pos = bsp.light_points[i];
    // Use light_pos for lighting calculations
}
```

Sources: [src/world/BspTree.cc:110-116](), [include/zenkit/world/BspTree.hh:68]()

## Summary

BSP trees in ZenKit provide spatial organization for Gothic world geometry through:

- **Hierarchical node structure**: Interior nodes split space via planes, leaf nodes contain polygon lists
- **Chunked binary format**: Efficiently stores nodes, polygons, sectors, and lighting data
- **Version-aware parsing**: Handles differences between Gothic 1 and Gothic 2 formats
- **Tight mesh integration**: Leaf polygon list guides mesh loading process
- **Sector management**: Named outdoor sectors with portal polygon support

The `BspTree` class is always accessed via `World::world_bsp_tree` and works in conjunction with `World::world_mesh` to represent the complete spatial structure of game worlds.

Sources: [include/zenkit/world/BspTree.hh](), [src/world/BspTree.cc](), [src/World.cc]()

---

