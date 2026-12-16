<!-- source: DeepWiki mcp.deepwiki.com · repo recastnavigation/recastnavigation · page 5 DetourTileCache: Dynamic Tile Management · fetched 2026-11-12 -->

# DetourTileCache: Dynamic Tile Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DetourTileCache/Include/DetourTileCache.h
- DetourTileCache/Include/DetourTileCacheBuilder.h
- DetourTileCache/Source/DetourTileCache.cpp
- DetourTileCache/Source/DetourTileCacheBuilder.cpp

</details>



## Purpose and Scope

The DetourTileCache library provides a system for managing navigation mesh tiles with compression and dynamic obstacle integration. It enables efficient storage of navigation mesh data in compressed form and supports runtime modification of navigation meshes when obstacles are added or removed. This is essential for:

- **Large open worlds** where streaming compressed tiles reduces memory footprint
- **Dynamic environments** with destructible objects, moving platforms, or changing obstacles
- **Level streaming** scenarios where navigation data is loaded on-demand

This page introduces the DetourTileCache architecture and its core components. For details on the tile compression format and building pipeline, see [Tile Compression and Streaming](#5.1). For the dynamic obstacle system implementation, see [Dynamic Obstacles](#5.2).

DetourTileCache operates between the Recast build process (see [Recast: Navigation Mesh Generation](#2)) and the Detour runtime (see [Detour: Pathfinding and Navigation](#3)), managing an intermediate layer format that can be efficiently compressed and rebuilt.

Sources: [DetourTileCache/Include/DetourTileCache.h:1-256](), [DetourTileCache/Source/DetourTileCache.cpp:1-826]()

---

## Architecture Overview

DetourTileCache sits between the navmesh generation and runtime pathfinding systems, managing compressed tile data and dynamic obstacle integration.

### System Position in the Pipeline

```mermaid
graph TB
    subgraph "Build Time"
        InputGeom["Input Geometry"]
        Recast["Recast Pipeline<br/>rcHeightfield → rcPolyMesh"]
        TileCacheBuilder["dtBuildTileCacheLayer<br/>Create Layer Format"]
        Compressor["dtTileCacheCompressor<br/>Compress Layer Data"]
    end
    
    subgraph "DetourTileCache System"
        TileCache["dtTileCache<br/>Compressed Tile Manager"]
        CompressedTiles["dtCompressedTile[]<br/>Compressed Storage"]
        Obstacles["dtTileCacheObstacle[]<br/>Dynamic Obstacles"]
    end
    
    subgraph "Runtime"
        NavMesh["dtNavMesh<br/>Active Navigation Mesh"]
        NavQuery["dtNavMeshQuery<br/>Pathfinding"]
    end
    
    InputGeom --> Recast
    Recast --> TileCacheBuilder
    TileCacheBuilder --> Compressor
    Compressor --> TileCache
    TileCache --> CompressedTiles
    TileCache --> Obstacles
    TileCache --> |"buildNavMeshTile()"| NavMesh
    NavMesh --> NavQuery
    
    Obstacles -.-> |"Triggers Rebuild"| TileCache
```

**DetourTileCache manages two primary workflows:**

1. **Storage Workflow**: Compressed tiles are added to the cache and stored in memory or streamed from disk
2. **Rebuild Workflow**: When obstacles change, affected tiles are decompressed, rasterized with obstacles, and rebuilt into navmesh tiles

Sources: [DetourTileCache/Source/DetourTileCache.cpp:657-782](), [DetourTileCache/Include/DetourTileCache.h:101-165]()

---

## Core Components

### Main Classes and Their Roles

| Class | Role | Key Operations |
|-------|------|----------------|
| `dtTileCache` | Central manager coordinating all tile cache operations | `init()`, `addTile()`, `addObstacle()`, `update()`, `buildNavMeshTile()` |
| `dtCompressedTile` | Storage for a single compressed tile with metadata | Stores `header`, `compressed` data, `salt` for versioning |
| `dtTileCacheObstacle` | Represents a dynamic obstacle (cylinder, box, or oriented box) | Contains geometry and state tracking |
| `dtTileCacheLayer` | Intermediate layer format with heights, areas, regions | Used during tile rebuild process |
| `dtTileCacheParams` | Configuration parameters for the tile cache | Defines grid size, walkability, tile/obstacle limits |

Sources: [DetourTileCache/Include/DetourTileCache.h:15-93](), [DetourTileCache/Include/DetourTileCache.h:101-206]()

### Plugin Interfaces

DetourTileCache uses three plugin interfaces for customization:

```mermaid
graph LR
    TileCache["dtTileCache"]
    
    subgraph "Plugin Interfaces"
        Alloc["dtTileCacheAlloc<br/>Memory Management"]
        Comp["dtTileCacheCompressor<br/>Compression Algorithm"]
        MeshProc["dtTileCacheMeshProcess<br/>Post-processing"]
    end
    
    TileCache --> Alloc
    TileCache --> Comp
    TileCache --> MeshProc
    
    Alloc -.-> |"alloc() / free() / reset()"| TileCache
    Comp -.-> |"compress() / decompress()"| TileCache
    MeshProc -.-> |"process(params, areas, flags)"| TileCache
```

**Interface Descriptions:**

- **`dtTileCacheAlloc`**: Custom memory allocator for temporary tile build data. Default implementation uses `dtAlloc()`/`dtFree()`. Reset is called after each tile build.
  
- **`dtTileCacheCompressor`**: Compression algorithm interface. Must implement `maxCompressedSize()`, `compress()`, and `decompress()`. Users typically implement this with FastLZ, LZ4, or similar.

- **`dtTileCacheMeshProcess`**: Post-processing hook called after polygon mesh generation but before navmesh creation. Used to set custom flags or modify areas based on game logic.

Sources: [DetourTileCache/Include/DetourTileCacheBuilder.h:79-105](), [DetourTileCache/Include/DetourTileCache.h:95-99]()

---

## Tile Storage and Management

### Tile Reference System

DetourTileCache uses a tile reference system similar to `dtNavMesh`, encoding both a tile index and a salt value for versioning:

```mermaid
graph TB
    subgraph "Tile Reference Encoding"
        Ref["dtCompressedTileRef<br/>(32-bit unsigned int)"]
        Salt["Salt Bits<br/>(upper bits)"]
        Index["Tile Index Bits<br/>(lower bits)"]
        
        Ref --> Salt
        Ref --> Index
    end
    
    subgraph "Tile Storage"
        TileArray["m_tiles[maxTiles]<br/>Flat Array"]
        PosLookup["m_posLookup[lutSize]<br/>Hash Table by (tx,ty)"]
        FreeList["m_nextFreeTile<br/>Free List Chain"]
    end
    
    Index -.-> TileArray
    Salt -.-> |"Version Check"| TileArray
    TileArray --> PosLookup
    TileArray --> FreeList
```

**Tile Reference Operations:**

```cpp
// From DetourTileCache.h:168-185
encodeTileId(salt, it) -> dtCompressedTileRef
decodeTileIdSalt(ref) -> salt
decodeTileIdTile(ref) -> tileIndex
```

The salt is incremented each time a tile is removed, invalidating old references and preventing stale pointers.

Sources: [DetourTileCache/Include/DetourTileCache.h:168-185](), [DetourTileCache/Source/DetourTileCache.cpp:142-161]()

### Spatial Indexing

Tiles are indexed spatially using a hash table based on `(tx, ty)` coordinates:

```cpp
// Hash function from DetourTileCache.cpp:34-40
int computeTileHash(int x, int y, const int mask)
{
    const unsigned int h1 = 0x8da6b343;
    const unsigned int h2 = 0xd8163841;
    unsigned int n = h1 * x + h2 * y;
    return (int)(n & mask);
}
```

Operations:
- **`getTilesAt(tx, ty)`**: Returns all tiles (possibly multiple layers) at grid position `(tx, ty)`
- **`getTileAt(tx, ty, tlayer)`**: Returns specific tile at grid position and layer
- **`queryTiles(bmin, bmax)`**: Returns all tiles overlapping a bounding box

Sources: [DetourTileCache/Source/DetourTileCache.cpp:34-40](), [DetourTileCache/Source/DetourTileCache.cpp:173-212](), [DetourTileCache/Source/DetourTileCache.cpp:482-521]()

### Tile Data Structure

Each `dtCompressedTile` contains:

| Field | Type | Purpose |
|-------|------|---------|
| `salt` | `unsigned int` | Version counter for reference validation |
| `header` | `dtTileCacheLayerHeader*` | Metadata (position, bounds, dimensions) |
| `compressed` | `unsigned char*` | Compressed layer data (heights, areas, etc.) |
| `compressedSize` | `int` | Size of compressed data |
| `data` | `unsigned char*` | Full data buffer (header + compressed) |
| `dataSize` | `int` | Total size of data buffer |
| `flags` | `unsigned int` | `DT_COMPRESSEDTILE_FREE_DATA` if cache owns memory |
| `next` | `dtCompressedTile*` | Next tile in hash bucket or free list |

The `header` points into the `data` buffer, while `compressed` points to the data immediately after the header.

Sources: [DetourTileCache/Include/DetourTileCache.h:15-25](), [DetourTileCache/Source/DetourTileCache.cpp:247-291]()

---

## Dynamic Obstacle System

### Obstacle Types

DetourTileCache supports three obstacle types:

```mermaid
graph TB
    Obstacle["dtTileCacheObstacle"]
    
    subgraph "Obstacle Types (union)"
        Cylinder["DT_OBSTACLE_CYLINDER<br/>pos[3], radius, height"]
        Box["DT_OBSTACLE_BOX<br/>bmin[3], bmax[3]"]
        OrientedBox["DT_OBSTACLE_ORIENTED_BOX<br/>center[3], halfExtents[3], rotAux[2]"]
    end
    
    Obstacle --> Cylinder
    Obstacle --> Box
    Obstacle --> OrientedBox
    
    subgraph "State Tracking"
        State["state: ObstacleState<br/>EMPTY | PROCESSING | PROCESSED | REMOVING"]
        Touched["touched[8]: Tile refs affected"]
        Pending["pending[8]: Tiles awaiting rebuild"]
    end
    
    Obstacle --> State
    Obstacle --> Touched
    Obstacle --> Pending
```

**Obstacle Geometry:**

- **Cylinder**: Defined by `pos` (base center), `radius`, and `height`. Most common for characters or pillars.
- **AABB Box**: Axis-aligned bounding box defined by `bmin` and `bmax`. Used for walls or static objects.
- **Oriented Box**: Rotatable box defined by `center`, `halfExtents`, and `rotAux` (rotation parameters for Y-axis rotation).

Sources: [DetourTileCache/Include/DetourTileCache.h:35-80](), [DetourTileCache/Source/DetourTileCache.cpp:359-465]()

### Obstacle Lifecycle

```mermaid
stateDiagram-v2
    [*] --> EMPTY: Obstacle created
    EMPTY --> PROCESSING: addObstacle() called
    PROCESSING --> PROCESSED: All affected tiles rebuilt
    PROCESSED --> REMOVING: removeObstacle() called
    REMOVING --> EMPTY: All tiles rebuilt without obstacle
    EMPTY --> [*]: Obstacle freed
```

**State Transitions:**

1. **EMPTY**: Obstacle slot is free or newly allocated
2. **PROCESSING**: Obstacle added, request queued, affected tiles detected, rebuild in progress
3. **PROCESSED**: All affected tiles successfully rebuilt with obstacle
4. **REMOVING**: Removal requested, tiles being rebuilt without obstacle
5. **EMPTY**: Removal complete, obstacle returned to free list

The `touched` array stores references to all tiles affected by the obstacle. The `pending` array tracks which of those tiles still need rebuilding.

Sources: [DetourTileCache/Include/DetourTileCache.h:27-33](), [DetourTileCache/Source/DetourTileCache.cpp:523-638]()

### Obstacle Reference System

Similar to tiles, obstacles use a reference encoding:

```cpp
// From DetourTileCache.h:188-205
encodeObstacleId(salt, idx) -> dtObstacleRef
decodeObstacleIdSalt(ref) -> salt
decodeObstacleIdObstacle(ref) -> obstacleIndex
```

The 16-bit salt prevents reuse issues when obstacles are removed and their slots recycled.

Sources: [DetourTileCache/Include/DetourTileCache.h:188-205](), [DetourTileCache/Source/DetourTileCache.cpp:221-240]()

---

## Update Cycle and Tile Rebuilding

### Request Queue Processing

DetourTileCache uses a request queue system to batch obstacle changes:

```mermaid
graph TB
    subgraph "Request Phase"
        AddObs["addObstacle() / addBoxObstacle()"]
        RemObs["removeObstacle()"]
        ReqQueue["m_reqs[64]<br/>ObstacleRequest Queue"]
        
        AddObs --> ReqQueue
        RemObs --> ReqQueue
    end
    
    subgraph "Update Phase - First Call"
        ProcessReqs["Process m_reqs[]"]
        DetectTiles["queryTiles(obstacleBounds)"]
        BuildUpdateList["Build m_update[] list"]
        
        ProcessReqs --> DetectTiles
        DetectTiles --> BuildUpdateList
    end
    
    subgraph "Update Phase - Subsequent Calls"
        RebuildOne["buildNavMeshTile(m_update[0])"]
        UpdateObstacles["Update obstacle states"]
        CheckComplete["Check if npending == 0"]
        
        RebuildOne --> UpdateObstacles
        UpdateObstacles --> CheckComplete
    end
    
    ReqQueue --> ProcessReqs
    BuildUpdateList --> RebuildOne
```

**The two-phase update process:**

**Phase 1: Request Processing** (when `m_nupdate == 0`)
- Iterate through `m_reqs[]` queue
- For ADD requests: compute obstacle bounds, query affected tiles, add to `m_update[]` list
- For REMOVE requests: mark obstacle as REMOVING, add its touched tiles to `m_update[]`
- Clear request queue (`m_nreqs = 0`)

**Phase 2: Incremental Rebuilding** (when `m_nupdate > 0`)
- Rebuild one tile from `m_update[]` list
- Remove rebuilt tile from all obstacle `pending[]` arrays
- Transition obstacle state when `npending == 0`
- Continue until `m_update[]` is empty

This design allows rebuilds to be spread across multiple frames, preventing hitches in large dynamic environments.

Sources: [DetourTileCache/Source/DetourTileCache.cpp:523-638]()

### Tile Rebuild Pipeline

When a tile is rebuilt via `buildNavMeshTile()`:

```mermaid
graph TB
    CompTile["Compressed Tile<br/>(dtCompressedTile)"]
    
    subgraph "Decompression"
        Decomp["dtDecompressTileCacheLayer<br/>decompress() via plugin"]
        Layer["dtTileCacheLayer<br/>heights, areas, cons, regs"]
    end
    
    subgraph "Obstacle Rasterization"
        Raster["For each active obstacle:<br/>dtMarkCylinderArea<br/>dtMarkBoxArea"]
        Modified["Modified Layer<br/>(obstacles carved out)"]
    end
    
    subgraph "Region and Contour Building"
        Regions["dtBuildTileCacheRegions"]
        Contours["dtBuildTileCacheContours"]
        PolyMesh["dtBuildTileCachePolyMesh"]
    end
    
    subgraph "NavMesh Creation"
        Process["m_tmproc->process()<br/>(optional post-processing)"]
        CreateData["dtCreateNavMeshData"]
        AddToNav["navmesh->addTile()"]
    end
    
    CompTile --> Decomp
    Decomp --> Layer
    Layer --> Raster
    Raster --> Modified
    Modified --> Regions
    Regions --> Contours
    Contours --> PolyMesh
    PolyMesh --> Process
    Process --> CreateData
    CreateData --> AddToNav
```

**Key Steps:**

1. **Decompression** ([DetourTileCache.cpp:677]()): Decompress tile data using `dtDecompressTileCacheLayer()` and the compressor plugin
2. **Obstacle Rasterization** ([DetourTileCache.cpp:682-705]()): Mark obstacle areas in the layer using `dtMarkCylinderArea()` or `dtMarkBoxArea()`, setting area ID to 0 (unwalkable)
3. **Region Building** ([DetourTileCache.cpp:708]()): Run `dtBuildTileCacheRegions()` to partition walkable areas
4. **Contour Extraction** ([DetourTileCache.cpp:712-718]()): Call `dtBuildTileCacheContours()` to extract polygon contours
5. **Polygon Mesh Generation** ([DetourTileCache.cpp:720-725]()): Create `dtTileCachePolyMesh` with `dtBuildTileCachePolyMesh()`
6. **Post-Processing** ([DetourTileCache.cpp:756-759]()): Optionally call user's `dtTileCacheMeshProcess::process()` to modify areas/flags
7. **NavMesh Data Creation** ([DetourTileCache.cpp:763-764]()): Convert to Detour format with `dtCreateNavMeshData()`
8. **Tile Replacement** ([DetourTileCache.cpp:767-778]()): Remove old tile from `dtNavMesh` and add new one

The entire process uses temporary memory from `m_talloc`, which is reset after each tile build.

Sources: [DetourTileCache/Source/DetourTileCache.cpp:657-782](), [DetourTileCacheBuilder.cpp:186-389]() (region building), [DetourTileCacheBuilder.cpp:748-838]() (contours), [DetourTileCacheBuilder.cpp:1726-2018]() (poly mesh)

---

## Initialization and Configuration

### Initialization Sequence

```mermaid
graph TB
    Create["dtAllocTileCache()"]
    
    subgraph "Configuration"
        Params["dtTileCacheParams<br/>orig, cs, ch, width, height<br/>walkable*, maxTiles, maxObstacles"]
        Allocator["dtTileCacheAlloc*<br/>Custom allocator"]
        Compressor["dtTileCacheCompressor*<br/>Custom compressor"]
        MeshProc["dtTileCacheMeshProcess*<br/>Optional post-processor"]
    end
    
    Init["dtTileCache::init(params, alloc, comp, proc)"]
    
    subgraph "Internal Initialization"
        AllocTiles["Allocate m_tiles[maxTiles]"]
        AllocLookup["Allocate m_posLookup[lutSize]"]
        AllocObs["Allocate m_obstacles[maxObstacles]"]
        InitFreeList["Initialize free lists"]
        CalcBits["Calculate salt/tile bits"]
    end
    
    AddTiles["addTile() for each pre-built tile"]
    Ready["dtTileCache ready for use"]
    
    Create --> Params
    Params --> Init
    Allocator --> Init
    Compressor --> Init
    MeshProc --> Init
    
    Init --> AllocTiles
    Init --> AllocLookup
    Init --> AllocObs
    Init --> InitFreeList
    Init --> CalcBits
    
    InitFreeList --> AddTiles
    AddTiles --> Ready
```

**Parameter Configuration:**

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `orig[3]` | World-space origin of the tile grid | Bounding box minimum |
| `cs` | Cell size (XZ plane) | 0.3f |
| `ch` | Cell height (Y axis) | 0.2f |
| `width` | Tile width in cells | 48-128 |
| `height` | Tile height in cells | 48-128 |
| `walkableHeight` | Agent height | 2.0f |
| `walkableRadius` | Agent radius | 0.6f |
| `walkableClimb` | Max step height | 0.9f |
| `maxSimplificationError` | Contour simplification tolerance | 1.3f |
| `maxTiles` | Maximum compressed tiles | 128-2048+ |
| `maxObstacles` | Maximum dynamic obstacles | 128-1024+ |

The system calculates `m_tileBits` and `m_saltBits` based on `maxTiles`, ensuring at least 10 salt bits for version tracking.

Sources: [DetourTileCache/Include/DetourTileCache.h:82-93](), [DetourTileCache/Source/DetourTileCache.cpp:118-171]()

---

## Integration with dtNavMesh

### Relationship to Detour Runtime

```mermaid
graph LR
    subgraph "DetourTileCache"
        TC["dtTileCache"]
        CompTiles["Compressed Tiles<br/>(stored/streamed)"]
    end
    
    subgraph "Detour Runtime"
        NM["dtNavMesh"]
        NavTiles["Active Navmesh Tiles<br/>(ready for pathfinding)"]
        Query["dtNavMeshQuery"]
    end
    
    CompTiles --> TC
    TC --> |"buildNavMeshTile()"| NM
    NM --> NavTiles
    NavTiles --> Query
    
    TC -.-> |"removeTile()<br/>addTile()"| NM
```

**Integration Points:**

1. **Tile Building**: `dtTileCache::buildNavMeshTile()` creates navmesh tiles and adds them to `dtNavMesh` via `addTile()`
2. **Tile Removal**: Before rebuilding, `dtTileCache` removes old tiles using `navmesh->removeTile()`
3. **Coordinate Matching**: Tile coordinates `(tx, ty, tlayer)` match between compressed tiles and navmesh tiles
4. **Separate Lifetimes**: Compressed tiles can exist without navmesh tiles (streaming), navmesh tiles can exist without compressed tiles (static-only scenarios)

**Typical Usage Pattern:**

```cpp
// Initialize tile cache
dtTileCache* tileCache = dtAllocTileCache();
tileCache->init(&params, allocator, compressor, meshProcessor);

// Add pre-built compressed tiles
for (each tile) {
    tileCache->addTile(compressedData, dataSize, DT_COMPRESSEDTILE_FREE_DATA, &ref);
}

// Build initial navmesh tiles
for (each tile) {
    tileCache->buildNavMeshTile(ref, navmesh);
}

// Runtime: add dynamic obstacle
tileCache->addObstacle(pos, radius, height, &obstacleRef);

// Runtime: update until changes are processed
bool upToDate = false;
while (!upToDate) {
    tileCache->update(dt, navmesh, &upToDate);
    // Can spread across multiple frames
}
```

Sources: [DetourTileCache/Source/DetourTileCache.cpp:657-782](), [DetourTileCache/Source/DetourTileCache.cpp:641-655]()

---

## Memory Management

### Memory Allocation Strategy

DetourTileCache uses three memory categories:

| Category | Lifetime | Allocator | Purpose |
|----------|----------|-----------|---------|
| **Permanent** | Cache lifetime | `dtAlloc(DT_ALLOC_PERM)` | Tile array, obstacle array, lookup tables |
| **Compressed Data** | Until tile removed | User-controlled or `DT_COMPRESSEDTILE_FREE_DATA` | Compressed tile layer data |
| **Temporary** | Single tile build | `dtTileCacheAlloc` plugin | Layer decompression, contour sets, poly meshes |

**Temporary Allocation Pattern:**

```mermaid
graph TB
    Start["buildNavMeshTile() called"]
    Reset["m_talloc->reset()"]
    
    subgraph "Allocations during build"
        Layer["dtTileCacheLayer"]
        Contours["dtTileCacheContourSet"]
        PolyMesh["dtTileCachePolyMesh"]
        TempBuffers["Various temporary buffers"]
    end
    
    CreateNav["dtCreateNavMeshData()"]
    Cleanup["NavMeshTileBuildContext::~NavMeshTileBuildContext()<br/>Frees all temporary data"]
    End["Tile built"]
    
    Start --> Reset
    Reset --> Layer
    Reset --> Contours
    Reset --> PolyMesh
    Reset --> TempBuffers
    
    Layer --> CreateNav
    Contours --> CreateNav
    PolyMesh --> CreateNav
    TempBuffers --> CreateNav
    
    CreateNav --> Cleanup
    Cleanup --> End
```

The `reset()` method on `dtTileCacheAlloc` is called before each tile build, allowing linear allocators to reuse memory efficiently.

Sources: [DetourTileCache/Source/DetourTileCache.cpp:43-60](), [DetourTileCache/Source/DetourTileCache.cpp:670](), [DetourTileCache/Include/DetourTileCacheBuilder.h:79-94]()

---

## Performance Considerations

### Incremental Updates

DetourTileCache is designed for incremental processing:

- **Request Queue Limit**: Maximum 64 pending obstacle requests (`MAX_REQUESTS`)
- **Update Queue Limit**: Maximum 64 tiles pending rebuild (`MAX_UPDATE`)
- **One Tile Per Update**: `update()` rebuilds exactly one tile per call, enabling frame-rate-friendly spreading

**Recommended Update Strategy:**

```cpp
// Each frame:
bool upToDate = false;
dtStatus status = tileCache->update(dt, navmesh, &upToDate);

if (upToDate) {
    // No pending work, can add more obstacles
    tileCache->addObstacle(...);
} else {
    // Still processing, will continue next frame
    // Consider showing "updating navigation" indicator
}
```

Sources: [DetourTileCache/Source/DetourTileCache.cpp:244-248]()

### Tile Granularity

Performance tradeoffs for tile size:

| Aspect | Small Tiles (32-64 cells) | Large Tiles (128-256 cells) |
|--------|---------------------------|------------------------------|
| **Rebuild Time** | Fast (few milliseconds) | Slower (tens of milliseconds) |
| **Obstacle Precision** | Many tiles affected per obstacle | Few tiles affected |
| **Memory Overhead** | Higher per-tile overhead | Lower overhead, better compression |
| **Streaming Granularity** | Fine-grained streaming | Coarse streaming |

Most applications use 64-128 cell tiles as a balance.

Sources: [DetourTileCache/Include/DetourTileCache.h:86]() (width/height parameters)

### Compression Efficiency

The choice of compressor affects both memory and CPU:

- **FastLZ**: Moderate compression (~50-60%), very fast
- **LZ4**: Good compression (~55-65%), extremely fast decompression
- **ZLIB**: Better compression (~65-75%), slower

Decompression happens on the critical path during tile rebuilds, so decompression speed is typically more important than compression ratio.

Sources: [DetourTileCache/Include/DetourTileCacheBuilder.h:96-105]()

---

## Example Workflow

### Complete Usage Example

```mermaid
sequenceDiagram
    participant App as Application
    participant TC as dtTileCache
    participant NM as dtNavMesh
    
    Note over App,NM: Initialization Phase
    App->>TC: init(params, alloc, comp, proc)
    App->>TC: addTile(compressed_tile_0)
    App->>TC: addTile(compressed_tile_1)
    App->>TC: buildNavMeshTilesAt(tx, ty, navmesh)
    TC->>NM: addTile(navmesh_tile_0)
    TC->>NM: addTile(navmesh_tile_1)
    
    Note over App,NM: Runtime Phase
    App->>TC: addObstacle(pos, radius, height)
    Note over TC: Queues request
    
    loop Until upToDate == true
        App->>TC: update(dt, navmesh, &upToDate)
        TC->>TC: Decompress tile
        TC->>TC: Rasterize obstacles
        TC->>TC: Build regions/contours/mesh
        TC->>NM: removeTile(old_tile)
        TC->>NM: addTile(new_tile)
    end
    
    Note over NM: Navigation updated
    App->>NM: findPath()
```

**Step-by-Step Integration:**

1. **Create and initialize** tile cache with parameters matching your world
2. **Add compressed tiles** for all areas of your world (can be streamed)
3. **Build initial navmesh** by calling `buildNavMeshTilesAt()` for visible areas
4. **Runtime obstacle management**: Call `addObstacle()` when objects appear
5. **Incremental updates**: Call `update()` each frame or periodically
6. **Obstacle removal**: Call `removeObstacle()` when objects disappear
7. **Continue updating** until `upToDate` returns true

Sources: [DetourTileCache/Source/DetourTileCache.cpp:118-171]() (init), [DetourTileCache/Source/DetourTileCache.cpp:523-638]() (update)

---

