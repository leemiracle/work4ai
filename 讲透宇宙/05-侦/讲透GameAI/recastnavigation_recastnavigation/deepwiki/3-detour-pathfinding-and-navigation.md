<!-- source: DeepWiki mcp.deepwiki.com · repo recastnavigation/recastnavigation · page 3 Detour: Pathfinding and Navigation · fetched 2026-11-12 -->

# Detour: Pathfinding and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Detour/Include/DetourCommon.h
- Detour/Include/DetourNavMesh.h
- Detour/Include/DetourNavMeshBuilder.h
- Detour/Include/DetourNavMeshQuery.h
- Detour/Include/DetourNode.h
- Detour/Source/DetourCommon.cpp
- Detour/Source/DetourNavMesh.cpp
- Detour/Source/DetourNavMeshBuilder.cpp
- Detour/Source/DetourNavMeshQuery.cpp
- Detour/Source/DetourNode.cpp

</details>



Detour is the runtime pathfinding and navigation component of the RecastNavigation library. It operates on navigation meshes produced by Recast and provides A* pathfinding, spatial queries, raycasting, and polygon filtering. The primary classes are `dtNavMesh` (navigation mesh storage), `dtNavMeshQuery` (pathfinding and queries), and `dtQueryFilter` (traversal filtering).

Detour is designed for runtime use in games and simulations. While [Recast: Navigation Mesh Generation](#2) converts 3D geometry into navigation meshes during build time, Detour provides the query interface at runtime.

## Core Components Overview

Detour consists of several classes that work together to provide pathfinding and navigation functionality:

| Class | Header File | Purpose |
|-------|-------------|---------|
| `dtNavMesh` | DetourNavMesh.h | Stores navigation mesh tiles, polygons, vertices, and connectivity |
| `dtNavMeshQuery` | DetourNavMeshQuery.h | Performs pathfinding and spatial queries on the navigation mesh |
| `dtQueryFilter` | DetourNavMeshQuery.h | Filters polygon traversal based on area costs and flags |
| `dtNodePool` | DetourNode.h | Allocates and manages search nodes for A* pathfinding |
| `dtNodeQueue` | DetourNode.h | Priority queue for A* open list |

```mermaid
classDiagram
    class dtNavMesh {
        -dtMeshTile* m_tiles
        -dtNavMeshParams m_params
        +init(params)
        +addTile(data, dataSize, flags, lastRef, result)
        +removeTile(ref, data, dataSize)
        +getTileAndPolyByRef(ref, tile, poly)
        +getTileByRef(ref)
        +isValidPolyRef(ref)
        +getPolyRefBase(tile)
    }
    
    class dtNavMeshQuery {
        -dtNavMesh* m_nav
        -dtNodePool* m_nodePool
        -dtNodeQueue* m_openList
        -dtQueryData m_query
        +init(nav, maxNodes)
        +findPath(startRef, endRef, startPos, endPos, filter, path, pathCount, maxPath)
        +findStraightPath(startPos, endPos, path, pathSize, straightPath, straightPathFlags, straightPathRefs, straightPathCount, maxStraightPath, options)
        +initSlicedFindPath(startRef, endRef, startPos, endPos, filter, options)
        +updateSlicedFindPath(maxIter, doneIters)
        +finalizeSlicedFindPath(path, pathCount, maxPath)
        +findNearestPoly(center, halfExtents, filter, nearestRef, nearestPt)
        +queryPolygons(center, halfExtents, filter, polys, polyCount, maxPolys)
        +raycast(startRef, startPos, endPos, filter, hit, path, pathCount, maxPath)
        +moveAlongSurface(startRef, startPos, endPos, filter, resultPos, visited, visitedCount, maxVisitedSize)
    }
    
    class dtQueryFilter {
        -float m_areaCost[DT_MAX_AREAS]
        -unsigned short m_includeFlags
        -unsigned short m_excludeFlags
        +passFilter(ref, tile, poly)
        +getCost(pa, pb, prevRef, prevTile, prevPoly, curRef, curTile, curPoly, nextRef, nextTile, nextPoly)
        +getAreaCost(i)
        +setAreaCost(i, cost)
        +getIncludeFlags()
        +setIncludeFlags(flags)
        +getExcludeFlags()
        +setExcludeFlags(flags)
    }
    
    class dtNodePool {
        -dtNode* m_nodes
        -dtNodeIndex* m_first
        -dtNodeIndex* m_next
        -int m_maxNodes
        -int m_hashSize
        +getNode(id, state)
        +findNode(id, state)
        +clear()
    }
    
    class dtNodeQueue {
        -dtNode** m_heap
        -int m_capacity
        -int m_size
        +push(node)
        +pop()
        +top()
        +modify(node)
        +empty()
    }
    
    class dtNode {
        +float pos[3]
        +float cost
        +float total
        +unsigned int pidx
        +unsigned int state
        +unsigned int flags
        +dtPolyRef id
    }
    
    dtNavMeshQuery --> dtNavMesh : "queries via m_nav"
    dtNavMeshQuery --> dtQueryFilter : "uses for filtering"
    dtNavMeshQuery --> dtNodePool : "m_nodePool for search"
    dtNavMeshQuery --> dtNodeQueue : "m_openList priority queue"
    dtNodePool --> dtNode : "allocates"
    dtNodeQueue --> dtNode : "stores pointers"
```

**Detour Core Classes and Their Relationships**

Sources: 
- [Detour/Include/DetourNavMesh.h:338-677]()
- [Detour/Include/DetourNavMeshQuery.h:35-120]()
- [Detour/Include/DetourNavMeshQuery.h:165-528]()
- [Detour/Include/DetourNode.h:24-165]()
- [Detour/Source/DetourNavMeshQuery.cpp:143-224]()

## Navigation Mesh Structure

The `dtNavMesh` class is the core data structure that represents the navigable space. It consists of one or more tiles, each containing polygons that define the walkable areas.

```mermaid
graph TD
    subgraph "dtNavMesh"
        A["dtMeshTile[]"] --> B["dtPoly[]"]
        A --> C["Links (Connections)"]
        A --> D["Detail Mesh"]
        A --> E["Off-mesh Connections"]
        
        B --> F["Vertices"]
        B --> G["Neighbors"]
        B --> H["Flags & Areas"]
        
        D --> I["Detail Vertices"]
        D --> J["Detail Triangles"]
    end
```

**Navigation Mesh Structure Diagram**

Sources:
- [Detour/Include/DetourNavMesh.h:153-312]()
- [Detour/Source/DetourNavMesh.cpp:158-186]()

### Polygons and Tiles

The navigation mesh is organized into:

- **Polygons (`dtPoly`)**: Convex polygons with up to `DT_VERTS_PER_POLYGON` (6) vertices representing walkable areas.
- **Tiles (`dtMeshTile`)**: Collections of polygons that can be loaded/unloaded independently.

Each polygon is defined in [Detour/Include/DetourNavMesh.h:155-188]():

```cpp
struct dtPoly
{
    unsigned int firstLink;                      // Index to first link in linked list
    unsigned short verts[DT_VERTS_PER_POLYGON]; // Indices to vertices in tile
    unsigned short neis[DT_VERTS_PER_POLYGON];  // Neighbor polygon references
    unsigned short flags;                        // User defined polygon flags
    unsigned char vertCount;                     // Number of vertices
    unsigned char areaAndtype;                   // Area id and polygon type
    
    void setArea(unsigned char a);
    void setType(unsigned char t);
    unsigned char getArea() const;
    unsigned char getType() const;
};
```

Each tile is defined in [Detour/Include/DetourNavMesh.h:281-312]():

```cpp
struct dtMeshTile
{
    unsigned int salt;           // Counter for tile modifications
    unsigned int linksFreeList;  // Index to next free link
    dtMeshHeader* header;        // Tile header
    dtPoly* polys;              // Tile polygons
    float* verts;               // Tile vertices (x,y,z)
    dtLink* links;              // Tile links
    dtPolyDetail* detailMeshes; // Detail sub-meshes
    float* detailVerts;         // Detail vertices
    unsigned char* detailTris;  // Detail triangles
    dtBVNode* bvTree;          // BV-tree for spatial queries
    dtOffMeshConnection* offMeshCons; // Off-mesh connections
    unsigned char* data;        // Raw tile data
    int dataSize;              // Size of raw data
    int flags;                 // Tile flags
    dtMeshTile* next;         // Next tile in grid or free list
};
```

Sources:
- [Detour/Include/DetourNavMesh.h:155-188]()
- [Detour/Include/DetourNavMesh.h:281-312]()
- [Detour/Source/DetourNavMesh.cpp:188-207]()

### Off-mesh Connections

Off-mesh connections provide a way to connect otherwise disconnected areas of the navigation mesh. These are represented as special polygons with exactly two vertices, forming a traversable link. Examples include:

- Jumping down from ledges
- Climbing over low walls
- Using doors or teleporters

Sources:
- [Detour/Include/DetourNavMesh.h:222-245]()
- [Detour/Source/DetourNavMesh.cpp:457-525]()

## Pathfinding with dtNavMeshQuery

The `dtNavMeshQuery` class provides pathfinding functionality using an A* search algorithm. The search uses a `dtNodePool` to allocate search nodes and a `dtNodeQueue` (binary heap) to maintain the open list.

```mermaid
sequenceDiagram
    participant Client
    participant dtNavMeshQuery
    participant dtNavMesh
    participant dtNodePool
    participant dtNodeQueue
    participant dtQueryFilter
    
    Client->>dtNavMeshQuery: init(nav, maxNodes)
    Note over dtNavMeshQuery: Initializes m_nodePool(maxNodes)<br/>and m_openList(maxNodes)
    
    Client->>dtNavMeshQuery: findPath(startRef, endRef, startPos, endPos, filter, path, pathCount, maxPath)
    activate dtNavMeshQuery
    
    dtNavMeshQuery->>dtNodePool: clear()
    dtNavMeshQuery->>dtNodeQueue: clear()
    
    dtNavMeshQuery->>dtNodePool: getNode(startRef)
    Note over dtNodePool: Returns dtNode with<br/>id=startRef, cost=0,<br/>total=heuristic
    dtNavMeshQuery->>dtNodeQueue: push(startNode)
    
    loop while !m_openList->empty()
        dtNavMeshQuery->>dtNodeQueue: pop()
        Note over dtNavMeshQuery: bestNode = lowest total cost
        
        alt bestNode->id == endRef
            Note over dtNavMeshQuery: Goal reached, exit loop
        end
        
        dtNavMeshQuery->>dtNavMesh: getTileAndPolyByRefUnsafe(bestRef, &bestTile, &bestPoly)
        
        loop for link in bestPoly->firstLink
            dtNavMeshQuery->>dtNavMesh: getTileAndPolyByRefUnsafe(neighbourRef, &neighbourTile, &neighbourPoly)
            dtNavMeshQuery->>dtQueryFilter: passFilter(neighbourRef, neighbourTile, neighbourPoly)
            
            alt passFilter returns true
                dtNavMeshQuery->>dtNodePool: getNode(neighbourRef, crossSide)
                dtNavMeshQuery->>dtQueryFilter: getCost(bestNode->pos, neighbourNode->pos, ...)
                Note over dtNavMeshQuery: Calculate cost = bestNode->cost + curCost<br/>heuristic = dtVdist(neighbourNode->pos, endPos) * H_SCALE<br/>total = cost + heuristic
                
                alt neighbourNode not in OPEN or total < neighbourNode->total
                    dtNavMeshQuery->>dtNodeQueue: push(neighbourNode) or modify(neighbourNode)
                end
            end
        end
    end
    
    dtNavMeshQuery->>dtNavMeshQuery: getPathToNode(lastBestNode, path, pathCount, maxPath)
    Note over dtNavMeshQuery: Backtrace from goal/closest node<br/>to start using pidx pointers
    
    dtNavMeshQuery->>Client: Return path as dtPolyRef[]
    deactivate dtNavMeshQuery
```

**A* Pathfinding Process in findPath()**

The key steps in `findPath()` implementation [Detour/Source/DetourNavMeshQuery.cpp:973-1165]():

1. **Initialize search** - Clear node pool and open list, create start node with heuristic estimate
2. **A* loop** - Pop lowest cost node from priority queue
3. **Goal check** - If current node is the goal, exit loop
4. **Expand neighbors** - Iterate through polygon links using `bestPoly->firstLink` and `bestTile->links[i].next`
5. **Filter neighbors** - Call `filter->passFilter()` to check if neighbor is traversable
6. **Calculate costs** - Use `filter->getCost()` for actual cost, `dtVdist()` for heuristic (scaled by `H_SCALE = 0.999f`)
7. **Update open list** - Add/update neighbor nodes in priority queue if better path found
8. **Backtrack path** - Follow `pidx` (parent index) pointers from goal back to start

Sources:
- [Detour/Source/DetourNavMeshQuery.cpp:973-1165]()
- [Detour/Source/DetourNavMeshQuery.cpp:171-224]()
- [Detour/Source/DetourNavMeshQuery.cpp:1167-1205]()
- [Detour/Include/DetourNavMeshQuery.h:180-193]()

### Navigation Path Types

Detour supports different types of pathfinding:

1. **Standard Pathfinding**: The `findPath()` method returns a path as a series of polygon references.
2. **Sliced Pathfinding**: Methods like `initSlicedFindPath()`, `updateSlicedFindPath()`, and `finalizeSlicedFindPath()` allow you to spread pathfinding over multiple frames for better performance with large or complex paths.
3. **Straight Path**: `findStraightPath()` converts a corridor of polygons into a series of straightline segments for agent movement.

Sources:
- [Detour/Include/DetourNavMeshQuery.h:180-210]()
- [Detour/Include/DetourNavMeshQuery.h:218-256]()

### Path Optimization

Detour can optimize paths in several ways:

1. **Raycasting**: Uses ray casts to find shortcuts in the path.
2. **Straight Path Options**: Controls how path corners are smoothed and simplified.
3. **Any-angle Paths**: The DT_FINDPATH_ANY_ANGLE option allows paths to cut across polygon edges when possible.

```
Straight Path Options:
- DT_STRAIGHTPATH_AREA_CROSSINGS: Add points where area types change
- DT_STRAIGHTPATH_ALL_CROSSINGS: Add points at all polygon edges
```

Sources:
- [Detour/Include/DetourNavMesh.h:106-118]()
- [Detour/Include/DetourNavMesh.h:121-125]()
- [Detour/Include/DetourNavMeshQuery.h:204-210]()

## Spatial Queries

Beyond pathfinding, `dtNavMeshQuery` provides spatial query operations for agent placement, line-of-sight checks, and local movement.

| Method | Purpose | Key Parameters | Returns |
|--------|---------|----------------|---------|
| `findNearestPoly()` | Find closest polygon to a point | `center`, `halfExtents`, `filter` | `nearestRef`, `nearestPt` |
| `queryPolygons()` | Find all polygons in a box | `center`, `halfExtents`, `filter` | `polys[]`, `polyCount` |
| `raycast()` | Cast ray along navmesh surface | `startRef`, `startPos`, `endPos`, `filter` | `hit` (with `t`, `hitNormal`, `path`) |
| `moveAlongSurface()` | Project movement onto navmesh | `startRef`, `startPos`, `endPos`, `filter` | `resultPos`, `visited[]` |
| `findDistanceToWall()` | Distance to nearest obstacle | `startRef`, `centerPos`, `maxRadius`, `filter` | `hitDist`, `hitPos`, `hitNormal` |
| `closestPointOnPoly()` | Project point onto polygon | `ref`, `pos` | `closest` |
| `getPolyHeight()` | Get height on polygon at XZ position | `ref`, `pos` | `height` |

### Nearest Polygon Queries

The `findNearestPoly()` method [Detour/Source/DetourNavMeshQuery.cpp:693-730]() searches for the closest polygon within a search box:

1. Calls `queryPolygons()` to find all polygons overlapping the search box defined by `center` and `halfExtents`
2. For each polygon, calls `closestPointOnPoly()` to project the center point onto the polygon surface
3. Computes distance, favoring polygons where the point is directly above (within `walkableClimb` height)
4. Returns the polygon reference and closest point

This is used for:
- Placing agents on the navigation mesh at spawn
- Snapping arbitrary 3D positions to valid navmesh locations
- Finding valid start/end positions for pathfinding

Sources:
- [Detour/Source/DetourNavMeshQuery.cpp:693-730]()
- [Detour/Source/DetourNavMeshQuery.cpp:732-960]()
- [Detour/Source/DetourNavMeshQuery.cpp:511-523]()

### Raycasting

The `raycast()` method [Detour/Include/DetourNavMeshQuery.h:393-423]() traces a line segment across the navmesh surface. It returns a `dtRaycastHit` structure containing:

```cpp
struct dtRaycastHit
{
    float t;                  // Hit parameter (0.0-1.0, FLT_MAX if no wall hit)
    float hitNormal[3];       // Normal of nearest wall hit
    int hitEdgeIndex;         // Edge index on final polygon where wall was hit
    dtPolyRef* path;          // Array of visited polygon references
    int pathCount;            // Number of visited polygons
    int maxPath;              // Maximum path array size
    float pathCost;           // Cost of path until hit
};
```

The raycast traverses polygon edges, testing for walls (edges without neighbor connections or filtered by `dtQueryFilter::passFilter()`). If `DT_RAYCAST_USE_COSTS` is specified, it accumulates movement costs along the ray.

Use cases:
- Line-of-sight checks between agents
- Projectile trajectory simulation
- Visibility testing for AI sensors

Sources:
- [Detour/Include/DetourNavMeshQuery.h:122-147]()
- [Detour/Include/DetourNavMeshQuery.h:393-423]()

### Local Movement

The `moveAlongSurface()` method [Detour/Include/DetourNavMeshQuery.h:377-390]() projects a desired movement vector onto the navmesh surface, handling polygon boundaries:

1. Starts from `startRef` polygon at `startPos`
2. Attempts to move toward `endPos`
3. Slides along polygon edges when hitting walls
4. Returns the final position and list of visited polygons

This is useful for:
- Implementing local steering for agents
- Handling collisions with navmesh boundaries
- Moving agents frame-by-frame without full pathfinding

Sources:
- [Detour/Include/DetourNavMeshQuery.h:377-390]()

### Dijkstra Search Operations

Detour provides Dijkstra-based search methods for finding polygons around a location:

- `findPolysAroundCircle()` [Detour/Include/DetourNavMeshQuery.h:262-277]() - Finds polygons within a circular radius
- `findPolysAroundShape()` [Detour/Include/DetourNavMeshQuery.h:279-295]() - Finds polygons overlapping a convex polygon
- `findLocalNeighbourhood()` [Detour/Include/DetourNavMeshQuery.h:363-375]() - Finds non-overlapping polygons in local area

These methods use Dijkstra's algorithm (A* without heuristic) to flood-fill outward from a start polygon, returning all polygons within the search area along with their parent polygons and costs.

Sources:
- [Detour/Include/DetourNavMeshQuery.h:262-277]()
- [Detour/Include/DetourNavMeshQuery.h:279-295]()
- [Detour/Include/DetourNavMeshQuery.h:363-375]()

### Random Point Generation

For procedural NPC behaviors, Detour generates random points on the navmesh:

- `findRandomPoint()` [Detour/Source/DetourNavMeshQuery.cpp:226-315]() - Selects a random point on any polygon, weighted by polygon area using reservoir sampling
- `findRandomPointAroundCircle()` [Detour/Source/DetourNavMeshQuery.cpp:317-498]() - Selects a random point within a specified radius of a start position

Both methods use two random values (`s` and `t`) and the function `dtRandomPointInConvexPoly()` to generate a uniformly distributed point within the selected polygon.

Sources:
- [Detour/Source/DetourNavMeshQuery.cpp:226-315]()
- [Detour/Source/DetourNavMeshQuery.cpp:317-498]()
- [Detour/Source/DetourCommon.cpp:332-369]()

## Polygon Filtering

The `dtQueryFilter` class [Detour/Include/DetourNavMeshQuery.h:35-120]() controls which polygons can be traversed and the cost of traversing them during pathfinding and spatial queries.

```mermaid
graph TB
    dtQueryFilter["dtQueryFilter"] --> areaCost["m_areaCost[DT_MAX_AREAS]<br/>float array"]
    dtQueryFilter --> includeFlags["m_includeFlags<br/>unsigned short"]
    dtQueryFilter --> excludeFlags["m_excludeFlags<br/>unsigned short"]
    
    areaCost --> getCost["getCost(pa, pb, ..., curPoly, ...)<br/>returns distance * m_areaCost[curPoly->getArea()]"]
    includeFlags --> passFilter1["passFilter(ref, tile, poly)<br/>checks (poly->flags & m_includeFlags) != 0"]
    excludeFlags --> passFilter2["passFilter(ref, tile, poly)<br/>checks (poly->flags & m_excludeFlags) == 0"]
    
    passFilter1 --> result["Controls which polygons<br/>can be visited"]
    passFilter2 --> result
    getCost --> result2["Controls relative cost<br/>of traversing polygons"]
```

**dtQueryFilter Structure and Logic**

The `dtQueryFilter` provides two main functions:

1. **`passFilter(ref, tile, poly)`** [Detour/Source/DetourNavMeshQuery.cpp:87-92]() - Returns `true` if the polygon can be traversed:
   ```cpp
   inline bool dtQueryFilter::passFilter(const dtPolyRef /*ref*/,
                                         const dtMeshTile* /*tile*/,
                                         const dtPoly* poly) const
   {
       return (poly->flags & m_includeFlags) != 0 && (poly->flags & m_excludeFlags) == 0;
   }
   ```
   A polygon must have at least one of the `includeFlags` and none of the `excludeFlags` to pass.

2. **`getCost(pa, pb, ..., curPoly, ...)`** [Detour/Source/DetourNavMeshQuery.cpp:94-100]() - Returns the cost to traverse from `pa` to `pb`:
   ```cpp
   inline float dtQueryFilter::getCost(const float* pa, const float* pb,
                                       const dtPolyRef /*prevRef*/, const dtMeshTile* /*prevTile*/, const dtPoly* /*prevPoly*/,
                                       const dtPolyRef /*curRef*/, const dtMeshTile* /*curTile*/, const dtPoly* curPoly,
                                       const dtPolyRef /*nextRef*/, const dtMeshTile* /*nextTile*/, const dtPoly* /*nextPoly*/) const
   {
       return dtVdist(pa, pb) * m_areaCost[curPoly->getArea()];
   }
   ```
   The base distance is multiplied by the area cost for the current polygon's area type.

Sources:
- [Detour/Include/DetourNavMeshQuery.h:35-120]()
- [Detour/Source/DetourNavMeshQuery.cpp:63-101]()

### Area Types and Costs

Each polygon has an area type (0-63, stored in `dtPoly::areaAndtype`). The `dtQueryFilter` stores a cost multiplier for each area in `m_areaCost[DT_MAX_AREAS]` where `DT_MAX_AREAS = 64`.

Default behavior [Detour/Source/DetourNavMeshQuery.cpp:63-69]():
```cpp
dtQueryFilter::dtQueryFilter() :
    m_includeFlags(0xffff),  // Include all flags by default
    m_excludeFlags(0)        // Exclude nothing by default
{
    for (int i = 0; i < DT_MAX_AREAS; ++i)
        m_areaCost[i] = 1.0f;  // All areas have cost 1.0 by default
}
```

Example usage:
```cpp
dtQueryFilter filter;
filter.setAreaCost(AREA_WATER, 5.0f);   // Water is 5x more expensive
filter.setAreaCost(AREA_ROAD, 0.5f);    // Roads are 2x faster
filter.setAreaCost(AREA_GRASS, 1.0f);   // Grass is standard cost
```

The area cost directly multiplies the Euclidean distance when calculating path costs in A*.

Sources:
- [Detour/Include/DetourNavMeshQuery.h:91-98]()
- [Detour/Source/DetourNavMeshQuery.cpp:63-69]()
- [Detour/Include/DetourNavMesh.h:95]()

### Polygon Flags

Polygons have 16-bit user-defined flags (`dtPoly::flags`). The filter uses these for inclusion/exclusion:

- **`m_includeFlags`** - Polygon must have at least one of these flags set to be traversable
- **`m_excludeFlags`** - Polygon must have none of these flags set to be traversable

API methods [Detour/Include/DetourNavMeshQuery.h:100-116]():
```cpp
unsigned short getIncludeFlags() const;
void setIncludeFlags(unsigned short flags);
unsigned short getExcludeFlags() const;
void setExcludeFlags(unsigned short flags);
```

Example usage:
```cpp
const unsigned short WALKABLE = 0x01;
const unsigned short SWIM = 0x02;
const unsigned short DOOR = 0x04;

dtQueryFilter filter;
filter.setIncludeFlags(WALKABLE | SWIM);  // Can traverse walk or swim areas
filter.setExcludeFlags(DOOR);             // Cannot traverse doors
```

A polygon passes the filter only if:
```cpp
(poly->flags & includeFlags) != 0 && (poly->flags & excludeFlags) == 0
```

Sources:
- [Detour/Include/DetourNavMeshQuery.h:100-116]()
- [Detour/Source/DetourNavMeshQuery.cpp:87-92]()
- [Detour/Include/DetourNavMesh.h:168]()

### Custom Filters

For advanced filtering logic, define `DT_VIRTUAL_QUERYFILTER` and override the virtual methods:

```cpp
// In build configuration:
#define DT_VIRTUAL_QUERYFILTER 1

// Custom filter class:
class MyCustomFilter : public dtQueryFilter
{
public:
    virtual bool passFilter(const dtPolyRef ref,
                           const dtMeshTile* tile,
                           const dtPoly* poly) const override
    {
        // Custom logic, e.g., time-of-day based filtering
        return customLogic(ref, tile, poly);
    }
    
    virtual float getCost(const float* pa, const float* pb,
                         const dtPolyRef prevRef, const dtMeshTile* prevTile, const dtPoly* prevPoly,
                         const dtPolyRef curRef, const dtMeshTile* curTile, const dtPoly* curPoly,
                         const dtPolyRef nextRef, const dtMeshTile* nextTile, const dtPoly* nextPoly) const override
    {
        // Custom cost calculation, e.g., slope-based costs
        return customCostCalculation(pa, pb, curPoly);
    }
};
```

When `DT_VIRTUAL_QUERYFILTER` is not defined, the methods are inlined for performance.

Sources:
- [Detour/Include/DetourNavMeshQuery.h:26-85]()
- [Detour/Source/DetourNavMeshQuery.cpp:71-101]()

## Performance Considerations

### Memory Management

Detour uses fixed-size allocations for predictable memory usage:

**Node Pool Allocation** [Detour/Source/DetourNavMeshQuery.cpp:171-224]():
```cpp
dtStatus dtNavMeshQuery::init(const dtNavMesh* nav, const int maxNodes)
{
    m_nav = nav;
    
    // Allocate node pool for A* search
    m_nodePool = new (dtAlloc(sizeof(dtNodePool), DT_ALLOC_PERM)) 
                     dtNodePool(maxNodes, dtNextPow2(maxNodes/4));
    
    // Allocate tiny node pool for small queries
    m_tinyNodePool = new (dtAlloc(sizeof(dtNodePool), DT_ALLOC_PERM)) 
                         dtNodePool(64, 32);
    
    // Allocate priority queue for A*
    m_openList = new (dtAlloc(sizeof(dtNodeQueue), DT_ALLOC_PERM)) 
                     dtNodeQueue(maxNodes);
}
```

The `maxNodes` parameter limits the maximum number of polygons that can be explored in a single pathfinding query. Typical values range from 2048 (small environments) to 16384 (large worlds).

**Memory Usage Calculation**:
- Each `dtNode` is ~32 bytes
- `dtNodePool` uses hash table with size = `maxNodes` and hash size = `nextPow2(maxNodes/4)`
- `dtNodeQueue` uses binary heap with size = `maxNodes`
- Total memory ≈ `maxNodes * (32 + 8 + 4)` bytes + hash table overhead

Sources:
- [Detour/Source/DetourNavMeshQuery.cpp:171-224]()
- [Detour/Source/DetourNode.cpp:51-74]()
- [Detour/Source/DetourNode.cpp:156-165]()
- [Detour/Include/DetourNode.h:36-106]()

### Sliced Pathfinding

For real-time applications, sliced pathfinding spreads the A* search across multiple frames:

**Three-Step Process**:

1. **`initSlicedFindPath(startRef, endRef, startPos, endPos, filter, options)`** [Detour/Source/DetourNavMeshQuery.cpp:1216-1276]()
   - Initializes search state in `m_query`
   - Sets up start node
   - Returns immediately

2. **`updateSlicedFindPath(maxIter, doneIters)`** [Detour/Source/DetourNavMeshQuery.cpp:1278-1461]()
   - Processes up to `maxIter` A* iterations
   - Returns `DT_SUCCESS` when complete, `DT_IN_PROGRESS` if more iterations needed
   - Typical `maxIter` values: 16-256 per frame

3. **`finalizeSlicedFindPath(path, pathCount, maxPath)`** [Detour/Source/DetourNavMeshQuery.cpp:1463-1469]()
   - Extracts the final path from search state
   - Returns polygon reference array

Example usage:
```cpp
// Frame 1: Initialize
query->initSlicedFindPath(startRef, endRef, startPos, endPos, &filter, 0);

// Frames 2-N: Update until complete
dtStatus status;
do {
    int doneIters;
    status = query->updateSlicedFindPath(128, &doneIters);
} while (status == DT_IN_PROGRESS);

// Final frame: Get result
dtPolyRef path[256];
int pathCount;
query->finalizeSlicedFindPath(path, &pathCount, 256);
```

Sources:
- [Detour/Include/DetourNavMeshQuery.h:218-256]()
- [Detour/Source/DetourNavMeshQuery.cpp:1216-1276]()
- [Detour/Source/DetourNavMeshQuery.cpp:1278-1461]()

### Polygon References (dtPolyRef)

Polygon references encode tile index, polygon index, and salt value into a single integer:

**32-bit references** (default):
- Calculated bit allocation based on `maxTiles` and `maxPolys` parameters
- Salt bits = `min(31, 32 - tileBits - polyBits)`
- Minimum 10 salt bits required to prevent reference reuse issues

**64-bit references** [Detour/Include/DetourNavMesh.h:30-49]():
```cpp
#define DT_POLYREF64 1  // Enable in build config

// Fixed bit allocation:
static const unsigned int DT_SALT_BITS = 16;
static const unsigned int DT_TILE_BITS = 28;  // Up to 268M tiles
static const unsigned int DT_POLY_BITS = 20;  // Up to 1M polys per tile
typedef uint64_t dtPolyRef;
```

Reference encoding [Detour/Include/DetourNavMesh.h:529-536]():
```cpp
inline dtPolyRef encodePolyId(unsigned int salt, unsigned int it, unsigned int ip) const
{
    return ((dtPolyRef)salt << (m_polyBits+m_tileBits)) | 
           ((dtPolyRef)it << m_polyBits) | 
           (dtPolyRef)ip;
}
```

Salt values prevent stale references after tile removal/re-addition.

Sources:
- [Detour/Include/DetourNavMesh.h:25-57]()
- [Detour/Include/DetourNavMesh.h:529-560]()
- [Detour/Source/DetourNavMesh.cpp:253-266]()

## Integration with Other Components

Detour is designed to work with other RecastNavigation components:

- **Recast**: Provides the navigation mesh that Detour operates on
- **DetourCrowd**: Builds on top of Detour to manage multiple agents
- **DetourTileCache**: Enables dynamic obstacle handling and tile streaming

For crowd simulation and agent management, see [DetourCrowd: Agent Management and Local Avoidance](#4).

For handling large worlds with streaming tiles, see [DetourTileCache: Dynamic Tile Management](#5).

Sources:
- [Detour/Include/DetourNavMesh.h:675-677]()

---

