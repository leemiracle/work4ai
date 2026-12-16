<!-- source: DeepWiki mcp.deepwiki.com · repo recastnavigation/recastnavigation · page 2 Recast: Navigation Mesh Generation · fetched 2026-11-12 -->

# Recast: Navigation Mesh Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DebugUtils/Include/RecastDebugDraw.h
- Recast/Include/Recast.h
- Recast/Source/Recast.cpp
- Recast/Source/RecastArea.cpp
- Recast/Source/RecastContour.cpp
- Recast/Source/RecastFilter.cpp
- Recast/Source/RecastLayers.cpp
- Recast/Source/RecastMesh.cpp
- Recast/Source/RecastMeshDetail.cpp
- Recast/Source/RecastRasterization.cpp
- Recast/Source/RecastRegion.cpp

</details>



Recast is a powerful navigation mesh generation library that converts 3D geometry into a navigable surface representation. This document explains the process and components involved in the Recast navigation mesh generation pipeline. For information about using the generated navigation mesh for pathfinding and agent navigation, see [Detour: Pathfinding and Navigation](#3).

## Overview of Navigation Mesh Generation

The primary purpose of Recast is to transform arbitrary 3D geometry (like a game level) into a simplified representation optimized for navigation. This representation—a navigation mesh, or navmesh—consists of convex polygons that define walkable surfaces where agents can move.

The process follows several stages, transforming raw geometry first into voxels, then into increasingly refined representations, and finally into a clean polygon mesh suitable for navigation. This transformation balances fidelity with performance, capturing essential navigational information while simplifying the representation to enable efficient runtime pathfinding.

```mermaid
flowchart TB
    subgraph "Navigation Mesh Generation Pipeline"
        A["Input Geometry"] --> B["Voxelization"]
        B --> C["Heightfield Generation"]
        C --> D["Filtering Process"]
        D --> E["Compact Heightfield"]
        E --> F["Region Generation"]
        F --> G["Contour Extraction"]
        G --> H["Polygon Mesh Creation"]
        H --> I["Detail Mesh Generation"]
        I --> J["Final Navigation Mesh"]
    end
```

Sources: Recast/Include/Recast.h, Recast/Source/Recast.cpp, Recast/Source/RecastRasterization.cpp

## Key Data Structures

Recast's pipeline transforms the input geometry through several intermediate representations, each represented by a specialized data structure:

```mermaid
classDiagram
    class rcHeightfield {
        +width, height
        +bmin[3], bmax[3]
        +cs, ch
        +spans
    }
    
    class rcCompactHeightfield {
        +width, height
        +spanCount
        +walkableHeight, walkableClimb
        +cells, spans
        +areas, dist
    }
    
    class rcContourSet {
        +conts
        +nconts
        +bmin[3], bmax[3]
        +cs, ch
    }
    
    class rcPolyMesh {
        +verts
        +polys
        +nverts, npolys
        +maxpolys, nvp
        +areas
    }
    
    class rcPolyMeshDetail {
        +meshes
        +verts
        +tris
        +nmeshes, nverts, ntris
    }
    
    rcHeightfield --> rcCompactHeightfield: "buildCompactHeightfield()"
    rcCompactHeightfield --> rcContourSet: "buildContours()"
    rcContourSet --> rcPolyMesh: "buildPolyMesh()"
    rcPolyMesh --> rcPolyMeshDetail: "buildPolyMeshDetail()"
```

Sources: Recast/Include/Recast.h, Recast/Source/Recast.cpp

### rcHeightfield

The `rcHeightfield` is the initial voxelization of the input geometry, representing space as a grid of columns, each containing a linked list of spans.

```
rcHeightfield
│
├── width, height - Dimensions of the grid
├── bmin, bmax - World bounds of the heightfield
├── cs, ch - Cell size (horizontal) and height (vertical)
└── spans - 2D array of span lists, one per grid cell
    └── rcSpan (linked list)
        ├── smin, smax - Min and max heights of the span
        ├── area - Area ID (walkable or not)
        └── next - Pointer to next span in column
```

Sources: Recast/Include/Recast.h:292-333, Recast/Source/Recast.cpp:96-120

### rcCompactHeightfield

A more memory-efficient representation derived from the heightfield, with spans stored in a contiguous array and advanced information for navigation.

```
rcCompactHeightfield
│
├── width, height - Dimensions of the grid
├── spanCount - Total number of spans
├── walkableHeight, walkableClimb - Agent parameters
├── cells - Array of cells, each pointing to its first span
├── spans - Array of spans with height and connection info
├── areas - Area IDs for each span
└── dist - Distance field used for region generation
```

Sources: Recast/Include/Recast.h:353-379, Recast/Source/Recast.cpp:132-158

### rcContourSet

Stores the boundary outlines (contours) of walkable surfaces.

```
rcContourSet
│
├── conts - Array of contours
│   └── rcContour
│       ├── verts - Vertex and connection data
│       ├── nverts - Number of vertices
│       ├── rverts - Raw contour data
│       └── reg - Region ID
├── nconts - Number of contours
└── cs, ch - Cell size and height
```

Sources: Recast/Include/Recast.h:420-452, Recast/Source/Recast.cpp:198-220

### rcPolyMesh

Represents the walkable surface as a polygon mesh with connectivity information.

```
rcPolyMesh
│
├── verts - Vertex positions
├── polys - Polygon data and neighbor info
├── nverts, npolys - Number of vertices and polygons
├── maxpolys, nvp - Maximum polygons and vertices per polygon
├── areas - Area IDs for each polygon
└── bmin, bmax, cs, ch - Bounds and cell metrics
```

Sources: Recast/Include/Recast.h:456-481, Recast/Source/Recast.cpp:232-258

### rcPolyMeshDetail

Contains detailed triangle meshes for each polygon in the rcPolyMesh.

```
rcPolyMeshDetail
│
├── meshes - Sub-mesh data
├── verts - Vertex positions
├── tris - Triangle data
└── nmeshes, nverts, ntris - Counts of elements
```

Sources: Recast/Include/Recast.h:486-501, Recast/Source/Recast.cpp:277-285

## Navigation Mesh Generation Pipeline

The Recast navigation mesh generation process follows a series of transformations:

```mermaid
flowchart TD
    A["Input Geometry"] --> B["rcHeightfield"]
    B --> |"rcBuildCompactHeightfield()"| C["rcCompactHeightfield"]
    C --> |"rcBuildDistanceField()\nrcBuildRegions()"| D["Regions"]
    D --> |"rcBuildContours()"| E["rcContourSet"]
    E --> |"rcBuildPolyMesh()"| F["rcPolyMesh"]
    F --> |"rcBuildPolyMeshDetail()"| G["rcPolyMeshDetail"]
    
    subgraph "Voxelization"
        B
        H["rcMarkWalkableTriangles()"] --> B
        I["rcRasterizeTriangles()"] --> B
    end
    
    subgraph "Filtering"
        J["rcFilterLowHangingWalkableObstacles()"] --> C
        K["rcFilterLedgeSpans()"] --> C
        L["rcFilterWalkableLowHeightSpans()"] --> C
    end
    
    subgraph "Region & Contour"
        D
        E
    end
    
    subgraph "Polygon Mesh"
        F
        G
    end
```

Sources: Recast/Include/Recast.h, Recast/Source/Recast.cpp, Recast/Source/RecastFilter.cpp, Recast/Source/RecastRegion.cpp, Recast/Source/RecastContour.cpp

### Voxelization and Heightfield Generation

The first stage in the pipeline is voxelizing the input geometry to create a solid representation.

1. **Heightfield Creation**: Initialize a heightfield grid based on world bounds and cell size
   ```c
   rcCreateHeightfield(context, heightfield, width, height, bmin, bmax, cs, ch)
   ```

2. **Triangle Classification**: Mark which triangles represent walkable surfaces
   ```c
   rcMarkWalkableTriangles(context, walkableSlopeAngle, verts, numVerts, tris, numTris, areas)
   ```

3. **Rasterization**: Rasterize triangles into the heightfield
   ```c
   rcRasterizeTriangles(context, verts, numVerts, tris, areas, numTris, heightfield, flagMergeThreshold)
   ```

Sources: Recast/Source/Recast.cpp:306-325, Recast/Source/RecastRasterization.cpp

### Filtering and Walkable Area Identification

After voxelization, filters are applied to refine walkable areas:

1. **Low Hanging Obstacles**: Mark obstacles underneath walkable areas as walkable
   ```c
   rcFilterLowHangingWalkableObstacles(context, walkableClimb, heightfield)
   ```

2. **Ledge Spans**: Remove spans that are too close to ledges/drops
   ```c
   rcFilterLedgeSpans(context, walkableHeight, walkableClimb, heightfield)
   ```

3. **Low Height Spans**: Remove spans with insufficient clearance
   ```c
   rcFilterWalkableLowHeightSpans(context, walkableHeight, heightfield)
   ```

Sources: Recast/Source/RecastFilter.cpp:29-65, Recast/Source/RecastFilter.cpp:67-231

### Compact Heightfield and Region Generation

Next, the heightfield is compacted and regions are identified:

1. **Compact Heightfield**: Convert to a more memory-efficient representation
   ```c
   rcBuildCompactHeightfield(context, walkableHeight, walkableClimb, heightfield, compactHeightfield)
   ```

2. **Distance Field**: Build a distance field to help identify regions
   ```c
   rcBuildDistanceField(context, compactHeightfield)
   ```

3. **Regions**: Group spans into connected regions
   ```c
   rcBuildRegions(context, compactHeightfield, borderSize, minRegionArea, mergeRegionArea)
   ```

Sources: Recast/Source/Recast.cpp:403-462, Recast/Source/RecastRegion.cpp:39-189, Recast/Source/RecastRegion.cpp:470-505

### Contour Extraction and Polygon Mesh Creation

From regions, contours are extracted and converted to a polygon mesh:

1. **Contour Building**: Extract outlines of regions
   ```c
   rcBuildContours(context, compactHeightfield, maxSimplificationError, maxEdgeLen, contourSet, buildFlags)
   ```

2. **Polygon Mesh Building**: Convert contours to a polygon mesh
   ```c
   rcBuildPolyMesh(context, contourSet, maxVertsPerPoly, polyMesh)
   ```

Sources: Recast/Source/RecastContour.cpp:28-183, Recast/Source/RecastContour.cpp:209-451, Recast/Source/RecastMesh.cpp:27-442

### Detail Mesh Generation

Finally, a detailed mesh is created for each polygon:

1. **Detail Mesh Generation**: Add triangulated detail to the polygon mesh
   ```c
   rcBuildPolyMeshDetail(context, polyMesh, compactHeightfield, detailSampleDist, detailSampleMaxError, polyMeshDetail)
   ```

Sources: Recast/Source/RecastMeshDetail.cpp:670-917, Recast/Source/RecastMeshDetail.cpp:1063-1102

## Configuration Parameters

Recast's behavior is controlled through a set of parameters defined in the `rcConfig` structure:

| Parameter | Description | Effect on Navigation Mesh |
|-----------|-------------|---------------------------|
| `cs` | Cell size (horizontal) | Controls horizontal resolution of the voxel grid |
| `ch` | Cell height (vertical) | Controls vertical resolution of the voxel grid |
| `walkableSlopeAngle` | Maximum slope angle | Determines which surfaces are walkable |
| `walkableHeight` | Minimum ceiling clearance | Sets required height for agent passage |
| `walkableClimb` | Maximum height step | How high steps/stairs can be |
| `walkableRadius` | Agent radius | How far to erode walkable areas from obstacles |
| `maxEdgeLen` | Max contour edge length | Controls polygon edge tessellation |
| `maxSimplificationError` | Contour simplification tolerance | Controls how much contours can deviate |
| `minRegionArea` | Minimum region size | Small isolated regions below this size are removed |
| `mergeRegionArea` | Region merge size | Small regions below this size are merged |
| `maxVertsPerPoly` | Max vertices per polygon | Determines polygon complexity |
| `detailSampleDist` | Detail mesh sample distance | Controls detail mesh resolution |
| `detailSampleMaxError` | Detail mesh max error | Controls detail mesh accuracy |

Sources: Recast/Include/Recast.h:214-281

```mermaid
flowchart LR
    subgraph "Area Configuration"
        W["walkableSlopeAngle"] --> X["Slope Filtering"]
        Y["minRegionArea"] --> Z["Region Generation"]
        AA["mergeRegionArea"] --> Z
    end
    
    subgraph "Agent Parameters"
        A["walkableHeight"] --> B["Height Filtering"]
        C["walkableClimb"] --> D["Step Filtering"]
        E["walkableRadius"] --> F["Obstacle Erosion"]
    end
    
    subgraph "Mesh Quality"
        G["maxEdgeLen"] --> H["Contour Tessellation"]
        I["maxSimplificationError"] --> J["Contour Simplification"]
        K["maxVertsPerPoly"] --> L["Polygon Complexity"]
        M["detailSampleDist"] --> N["Detail Mesh Resolution"]
        O["detailSampleMaxError"] --> P["Detail Mesh Accuracy"]
    end
    
    subgraph "Voxelization"
        Q["cs (cell size)"] --> R["Horizontal Resolution"]
        S["ch (cell height)"] --> T["Vertical Resolution"]
        U["borderSize"] --> V["Buffer Zone Size"]
    end
```

Sources: Recast/Include/Recast.h:214-281

## Processing Flow and API Usage

The typical usage flow for Recast navigation mesh generation is:

1. **Initialize Configuration**
   ```c
   rcConfig config;
   config.cs = 0.3f;                // Cell size
   config.ch = 0.2f;                // Cell height
   config.walkableSlopeAngle = 45;  // Maximum walkable slope
   config.walkableHeight = 2;       // Agent height
   config.walkableClimb = 0.5f;     // Maximum climb height
   config.walkableRadius = 0.6f;    // Agent radius
   // Set other configuration parameters...
   ```

2. **Create and Build Heightfield**
   ```c
   rcHeightfield* heightfield = rcAllocHeightfield();
   rcCreateHeightfield(context, *heightfield, config.width, config.height, config.bmin, config.bmax, config.cs, config.ch);
   rcMarkWalkableTriangles(context, config.walkableSlopeAngle, verts, numVerts, tris, numTris, areas);
   rcRasterizeTriangles(context, verts, numVerts, tris, areas, numTris, *heightfield, config.walkableClimb);
   ```

3. **Apply Filters**
   ```c
   rcFilterLowHangingWalkableObstacles(context, config.walkableClimb, *heightfield);
   rcFilterLedgeSpans(context, config.walkableHeight, config.walkableClimb, *heightfield);
   rcFilterWalkableLowHeightSpans(context, config.walkableHeight, *heightfield);
   ```

4. **Build Compact Heightfield**
   ```c
   rcCompactHeightfield* compactHeightfield = rcAllocCompactHeightfield();
   rcBuildCompactHeightfield(context, config.walkableHeight, config.walkableClimb, *heightfield, *compactHeightfield);
   rcFreeHeightField(heightfield);  // Original heightfield no longer needed
   ```

5. **Build Regions and Contours**
   ```c
   rcBuildDistanceField(context, *compactHeightfield);
   rcBuildRegions(context, *compactHeightfield, config.borderSize, config.minRegionArea, config.mergeRegionArea);
   
   rcContourSet* contourSet = rcAllocContourSet();
   rcBuildContours(context, *compactHeightfield, config.maxSimplificationError, config.maxEdgeLen, *contourSet, RC_CONTOUR_TESS_WALL_EDGES);
   ```

6. **Build Polygon Mesh**
   ```c
   rcPolyMesh* polyMesh = rcAllocPolyMesh();
   rcBuildPolyMesh(context, *contourSet, config.maxVertsPerPoly, *polyMesh);
   rcFreeContourSet(contourSet);  // Contour set no longer needed
   ```

7. **Build Detail Mesh (Optional)**
   ```c
   rcPolyMeshDetail* polyMeshDetail = rcAllocPolyMeshDetail();
   rcBuildPolyMeshDetail(context, *polyMesh, *compactHeightfield, config.detailSampleDist, config.detailSampleMaxError, *polyMeshDetail);
   rcFreeCompactHeightfield(compactHeightfield);  // Compact heightfield no longer needed
   ```

The resulting polygon mesh (`polyMesh`) and optionally detail mesh (`polyMeshDetail`) can then be used to create a navigation mesh in Detour for runtime pathfinding.

Sources: Recast/Include/Recast.h, Recast/Source/Recast.cpp

## Memory Management

Recast provides functions for allocating and freeing each data structure:

| Allocation Function | Deallocation Function | Data Structure |
|---------------------|------------------------|----------------|
| `rcAllocHeightfield()` | `rcFreeHeightField()` | `rcHeightfield` |
| `rcAllocCompactHeightfield()` | `rcFreeCompactHeightfield()` | `rcCompactHeightfield` |
| `rcAllocContourSet()` | `rcFreeContourSet()` | `rcContourSet` |
| `rcAllocPolyMesh()` | `rcFreePolyMesh()` | `rcPolyMesh` |
| `rcAllocPolyMeshDetail()` | `rcFreePolyMeshDetail()` | `rcPolyMeshDetail` |

Sources: Recast/Include/Recast.h:507-578, Recast/Source/Recast.cpp:87-275

## Performance Considerations

The navigation mesh generation process can be computationally intensive. Some considerations:

1. **Cell Size**: Larger cell sizes (`cs` and `ch`) result in faster processing but less accurate navigation meshes.

2. **Region Size**: Smaller values for `minRegionArea` and `mergeRegionArea` capture more detail but increase the number of polygons.

3. **Edge Length**: Lower `maxEdgeLen` results in more tessellated contours, increasing polygon count.

4. **Simplification Error**: Higher `maxSimplificationError` simplifies contours more aggressively, reducing polygon count.

5. **Detail Mesh**: Setting `detailSampleDist` to 0 disables detail mesh generation, which can significantly improve performance if detailed surface representation isn't needed.

Sources: Recast/Include/Recast.h:214-281, Recast/Source/RecastContour.cpp:209-451

By adjusting these parameters appropriately for your specific use case, you can balance generation time, memory usage, and navigation mesh quality.

---

