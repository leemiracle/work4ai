# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Doxyfile
- README.md
- RecastDemo/Source/main.cpp

</details>



This document provides an introduction to Recast Navigation, a state-of-the-art library for pathfinding and spatial navigation in 3D environments. It covers the core architecture, key components, navigation mesh generation process, and runtime pathfinding capabilities.

Sources: [README.md:1-18]()

## What is Recast Navigation?

Recast Navigation is a comprehensive navigation mesh generation and pathfinding system for games and simulations. It enables developers to:

- Create navigation meshes (navmeshes) from arbitrary 3D geometry
- Perform efficient pathfinding queries on these meshes
- Manage multiple agents with avoidance behaviors
- Handle dynamic obstacles and streaming for large worlds

The system is designed to be modular, allowing you to use only the components you need for your specific use case.

Sources: [README.md:11-17]()

## Core Architecture

Recast Navigation is organized into five main modules, each contained in its own directory:

```mermaid
graph TD
    A["Input Geometry"] --> B["Recast"]
    B --> C["Navigation Mesh Data"]
    C --> D["Detour"]
    D --> E["Pathfinding"]
    D --> F["Spatial Queries"]
    D --> G["Agent Movement"]
    
    C --> H["DetourTileCache"]
    H --> I["Streaming & Dynamic Updates"]
    
    D --> J["DetourCrowd"]
    J --> K["Crowd Simulation"]
    J --> L["Obstacle Avoidance"]
    
    M["DebugUtils"] --- B
    M --- D
    M --- H
    M --- J
    
    classDef module fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class B,D,H,J,M module;
```

**Module Descriptions:**

| Module | Directory | Purpose |
|--------|-----------|---------|
| Recast | `Recast/` | Creates navigation meshes from 3D geometry through voxelization and polygon generation |
| Detour | `Detour/` | Provides runtime pathfinding, spatial queries, and navigation mesh loading |
| DetourTileCache | `DetourTileCache/` | Handles navmesh streaming for large environments and dynamic obstacle updates |
| DetourCrowd | `DetourCrowd/` | Manages agent movement, local avoidance, and crowd simulation |
| DebugUtils | `DebugUtils/` | Provides visualization tools for all aspects of the navigation system |

Sources: [README.md:19-26]()

## Navigation Mesh Generation Pipeline

The generation of a navigation mesh through Recast follows a multi-step process, transforming raw 3D geometry into a simplified representation suitable for pathfinding.

```mermaid
flowchart LR
    A["3D Geometry"] --> B["Voxelization"]
    B --> C["Heightfield Generation"]
    C --> D["Walkable Area Filtering"]
    D --> E["Compact Heightfield"]
    E --> F["Region Generation"]
    F --> G["Contour Extraction"]
    G --> H["Polygon Mesh Creation"]
    H --> I["Detail Mesh Generation"]
    I --> J["Navigation Mesh"]
    
    subgraph "rcHeightfield" 
        C
        D
    end
    
    subgraph "rcCompactHeightfield"
        E
        F
    end
    
    subgraph "rcContourSet"
        G
    end
    
    subgraph "rcPolyMesh"
        H
    end
    
    subgraph "dtNavMesh"
        J
    end
```

1. **Voxelization**: The input geometry is rasterized into a 3D voxel grid
2. **Heightfield Generation**: A solid heightfield (`rcHeightfield`) is created from the voxels
3. **Walkable Area Filtering**: Areas where agents cannot move are identified and removed
4. **Compact Heightfield**: The walkable areas are compacted into `rcCompactHeightfield`
5. **Region Generation**: The walkable areas are divided into connected regions
6. **Contour Extraction**: The outline of each region is extracted as a contour (`rcContourSet`)
7. **Polygon Mesh Creation**: Contours are triangulated into a simple polygon mesh (`rcPolyMesh`)
8. **Detail Mesh Generation**: Additional detail is added to create the final navigation mesh

Sources: [README.md:36-43]()

## Navigation Mesh Types

Recast Navigation supports two primary types of navigation meshes:

1. **Solo Mesh**: A single, monolithic navigation mesh suitable for:
   - Small to medium-sized environments
   - Static scenes with limited changes
   - Simpler implementation and use cases

2. **Tiled Mesh**: A navigation mesh divided into tiles that can be:
   - Independently loaded, unloaded, and updated
   - Used for streaming large environments
   - More efficient for dynamic obstacle handling
   - Better suited for complex, large-scale worlds

```mermaid
graph TD
    subgraph "Solo Mesh"
        A1["Single NavMesh"] --> B1["Complete Area Coverage"]
        B1 --> C1["Simple Implementation"]
        C1 --> D1["Limited in Size"]
    end
    
    subgraph "Tiled Mesh"
        A2["Multiple Tiles"] --> B2["Independent Updating"]
        B2 --> C2["Streaming Support"]
        C2 --> D2["Complex Implementation"]
        D2 --> E2["Larger Environments"]
    end
    
    F["NavMesh Types"] --> A1
    F --> A2
```

Sources: [README.md:44-46](), [RecastDemo/Source/main.cpp:65-66]()

## Runtime Pathfinding and Navigation

Once a navigation mesh is generated, Detour provides functionality for pathfinding and navigation at runtime.

```mermaid
graph TD
    A["dtNavMesh"] --> B["dtNavMeshQuery"]
    
    B --> C["findPath()"]
    B --> D["findStraightPath()"]
    B --> E["raycast()"]
    B --> F["findNearestPoly()"]
    B --> G["findPolysAroundCircle()"]
    B --> H["moveAlongSurface()"]
    
    A --> I["dtCrowd"]
    A --> J["dtTileCache"]
    
    I --> K["Agent Management"]
    I --> L["Local Steering"]
    I --> M["Obstacle Avoidance"]
    
    J --> N["Dynamic Obstacle Handling"]
    J --> O["Streaming Large Worlds"]
    
    classDef core fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,I,J core;
```

The core runtime components include:

1. **dtNavMesh**: The runtime representation of the navigation mesh
2. **dtNavMeshQuery**: Interface for performing queries on the navigation mesh, including:
   - Path finding between points
   - Ray casting for line-of-sight tests
   - Finding nearest navigable positions
3. **dtCrowd**: System for managing multiple agents with collision avoidance
4. **dtTileCache**: Handles dynamic updates and streaming for tiled navigation meshes

Sources: [README.md:21-24]()

## Sample Implementations

The Recast Navigation repository includes several sample implementations in the RecastDemo application that demonstrate different navigation mesh approaches:

| Sample | Description |
|--------|-------------|
| Solo Mesh | Demonstrates a single navigation mesh for the entire environment |
| Tile Mesh | Shows a tiled navigation mesh approach for larger worlds |
| Temp Obstacles | Illustrates dynamic obstacle handling with the tile cache |

For those new to Recast Navigation, examining `Sample_SoloMesh.cpp` provides a good starting point for understanding how to build navigation meshes, while `NavMeshTesterTool.cpp` demonstrates how to perform pathfinding with Detour.

Sources: [README.md:31-33](), [RecastDemo/Source/main.cpp:65-68]()

## Integration with Game Engines

Recast Navigation powers the navigation systems in many major game engines and has become an industry standard for AI navigation:

- Unity
- Unreal Engine
- Godot
- Open 3D Engine (O3DE)
- Many custom AAA and indie game engines

The library's modular design makes it adaptable to different engine architectures and requirements.

Sources: [README.md:17]()

## Additional Resources

For more specific information about each component of Recast Navigation, see the following wiki pages:

- [Recast: Navigation Mesh Generation](#2)
- [Detour: Pathfinding and Navigation](#3)
- [DetourCrowd: Agent Management and Local Avoidance](#4)
- [DetourTileCache: Dynamic Tile Management](#5)
- [Demo and Testing Tools](#6)
- [Building and Integration](#7)

Sources: [README.md:48-57]()

---

# Page: Recast: Navigation Mesh Generation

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

# Page: Heightfields and Voxelization

# Heightfields and Voxelization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DebugUtils/Include/RecastDebugDraw.h
- Recast/Include/Recast.h
- Recast/Source/Recast.cpp
- Recast/Source/RecastArea.cpp
- Recast/Source/RecastFilter.cpp
- Recast/Source/RecastLayers.cpp
- Recast/Source/RecastRasterization.cpp

</details>



This page documents the heightfield data structure and voxelization process in Recast Navigation. These components form the first critical stage in navigation mesh generation, where 3D geometry is converted into a voxelized representation that serves as the foundation for all subsequent processing steps.

For information about filtering the generated heightfield, see page 2.2.

## Overview

In Recast Navigation, the process of converting 3D geometry into a navigation mesh begins with creating a voxel-based representation of the space. This representation, called a heightfield, divides the 3D space into a grid along the XZ-plane and tracks occupied space using vertical segments called spans.

```mermaid
flowchart TD
    A["Input Geometry"] --> B["Heightfield Rasterization"]
    B --> C["Filtering & Walkability"]
    C --> D["Compact Heightfield"]
    D --> E["Region Generation"]
    E --> F["Contour Extraction"]
    F --> G["Polygon Mesh Creation"]
    G --> H["Detail Mesh Generation"]
    H --> I["Final Navigation Mesh"]
    
    subgraph "Scope of this document"
      B
    end
```

Sources: [Recast/Include/Recast.h:310-333](), [Recast/Source/RecastRasterization.cpp:517-642]()

## Heightfield Data Structure

The heightfield is implemented as a 2D grid of cells. Each cell contains a linked list of spans representing occupied space along the Y-axis.

```mermaid
classDiagram
    class rcHeightfield {
        +width: int
        +height: int
        +bmin[3]: float
        +bmax[3]: float
        +cs: float
        +ch: float
        +spans: rcSpan**
        +pools: rcSpanPool*
        +freelist: rcSpan*
    }
    
    class rcSpan {
        +smin: unsigned int
        +smax: unsigned int
        +area: unsigned char
        +next: rcSpan*
    }
    
    class rcSpanPool {
        +next: rcSpanPool*
        +items[RC_SPANS_PER_POOL]: rcSpan
    }
    
    rcHeightfield --> rcSpan : "contains"
    rcHeightfield --> rcSpanPool : "allocates from"
    rcSpanPool --> rcSpan : "stores"
```

Sources: [Recast/Include/Recast.h:293-333]()

### The rcHeightfield Structure

The `rcHeightfield` structure represents the voxelized space with the following key components:

| Field | Description |
|-------|-------------|
| `width`, `height` | Dimensions of the grid along the X and Z axes |
| `bmin`, `bmax` | Minimum and maximum bounds of the field in world space |
| `cs` | Cell size (XZ-plane) |
| `ch` | Cell height (Y-axis) |
| `spans` | 2D array of span linked lists (one per grid cell) |
| `pools` | Memory pools for efficient span allocation |
| `freelist` | Free list of spans for reuse |

Sources: [Recast/Include/Recast.h:310-333](), [Recast/Source/Recast.cpp:96-106]()

### Spans and Memory Management

Spans represent vertical segments of occupied space:

| Field | Description |
|-------|-------------|
| `smin` | Lower limit (minimum height) of the span |
| `smax` | Upper limit (maximum height) of the span |
| `area` | Area ID (walkability, area type) |
| `next` | Pointer to the next span higher up in the same column |

For memory efficiency, spans are allocated from pre-allocated pools rather than individually allocated:

```mermaid
graph TD
    A["rcHeightfield"] --> B["freelist"]
    A --> C["pools"]
    C --> D["SpanPool 1"]
    D --> E["SpanPool 2"]
    E --> F["SpanPool 3"]
    D --> G["spans[0...2047]"]
    E --> H["spans[0...2047]"]
    F --> I["spans[0...2047]"]
    B -.-> J["Free spans \nfor reuse"]
```

Sources: [Recast/Include/Recast.h:293-308](), [Recast/Source/RecastRasterization.cpp:44-93]()

## Heightfield Creation and Initialization

A heightfield is created and initialized using `rcCreateHeightfield`:

```mermaid
sequenceDiagram
    participant App as Application
    participant Context as rcContext
    participant HF as rcHeightfield
    
    App->>Context: rcCreateHeightfield()
    Context->>HF: Initialize dimensions
    Context->>HF: Set min/max bounds
    Context->>HF: Set cell sizes
    Context->>HF: Allocate span array
    Context->>App: Return success/failure
```

The key parameters when creating a heightfield are:

| Parameter | Description |
|-----------|-------------|
| `width`, `height` | Grid dimensions (in cells) |
| `minBounds`, `maxBounds` | AABB for the heightfield in world units |
| `cellSize` | The size of each cell in the XZ-plane |
| `cellHeight` | The height increment along the Y-axis |

Sources: [Recast/Source/Recast.cpp:306-325](), [Recast/Include/Recast.h:835-852]()

## The Rasterization Process

Rasterization is the process of converting 3D triangles into the heightfield representation. The main function for this is `rcRasterizeTriangle`.

### Triangle Rasterization

The process for a single triangle is:

```mermaid
flowchart TD
    A["Input Triangle"] --> B["Project to XZ-plane"]
    B --> C["Divide into horizontal strips"]
    C --> D["For each cell in strip"]
    D --> E["Calculate min/max heights"]
    E --> F["Create or merge spans"]
    F --> G{More cells?}
    G -- Yes --> D
    G -- No --> H{More strips?}
    H -- Yes --> C
    H -- No --> I["Done"]
```

Sources: [Recast/Source/RecastRasterization.cpp:517-642]()

### Span Addition and Merging

When a new span is added to a cell, it may overlap with existing spans, requiring merging:

```mermaid
flowchart LR
    A["New Span"] --> B{"Overlaps\nexisting spans?"}
    B -- No --> C["Add as new span"]
    B -- Yes --> D["Merge with existing spans"]
    D --> E["Update min/max heights"]
    E --> F["Combine area IDs"]
    F --> G["Remove merged spans"]
```

The merging rules depend on several factors:

1. Spans are sorted by height within each cell
2. Overlapping spans are merged into a single span
3. Area IDs are merged based on the `flagMergeThreshold` parameter
4. Higher area ID values have priority when merging (representing more specific areas)

Sources: [Recast/Source/RecastRasterization.cpp:105-189]()

## Span Memory Management

Spans are allocated and freed using a memory pool system to improve performance:

```mermaid
sequenceDiagram
    participant RC as Rasterizer
    participant HF as Heightfield
    participant Pool as SpanPool
    
    RC->>HF: allocSpan()
    alt freelist empty
        HF->>Pool: Allocate new pool
        Pool->>HF: Add spans to freelist
    end
    HF->>RC: Return span from freelist
    
    RC->>HF: freeSpan(span)
    HF->>HF: Add span to freelist
```

Each span pool contains a fixed number of spans (defined by `RC_SPANS_PER_POOL`, which is 2048). When a new span is needed, it's taken from the free list. If the free list is empty, a new pool is allocated.

Sources: [Recast/Include/Recast.h:289-290](), [Recast/Source/RecastRasterization.cpp:44-93]()

## Common Usage Pattern

In a typical navigation mesh generation process, the heightfield creation and triangle rasterization occur as follows:

1. Calculate bounding box of input geometry
2. Determine grid size based on the bounding box and desired cell size
3. Create a heightfield with appropriate dimensions
4. Mark triangles as walkable or unwalkable based on slope
5. Rasterize all triangles into the heightfield
6. Apply filtering operations on the heightfield
7. Build a compact heightfield for subsequent processing steps

Sources: [Recast/Source/Recast.cpp:287-304](), [Recast/Source/Recast.cpp:306-325](), [Recast/Source/RecastRasterization.cpp:517-642]()

## Special Considerations

### Area IDs

Each span has an area ID that indicates the type of surface:

- `RC_NULL_AREA` (0): Unwalkable area
- `RC_WALKABLE_AREA` (63): Walkable area
- Other values (1-62): Custom area types

When spans are merged, the higher area ID takes precedence (unless both are special values). Area IDs are assigned during the rasterization process and can be modified afterward using area marking functions.

Sources: [Recast/Include/Recast.h:633-640]()

### Memory Efficiency

The span pool system is designed to be memory efficient, especially for large environments where millions of spans may be needed. It avoids the overhead of individual memory allocations and deallocations.

Sources: [Recast/Include/Recast.h:633-640](), [Recast/Source/RecastRasterization.cpp:105-189]()

## Next Steps

After creating and populating the heightfield, the next steps in the navigation mesh generation pipeline typically include:

1. Filtering operations to refine walkable areas
2. Building a compact heightfield
3. Region generation
4. Contour extraction
5. Polygon mesh creation
6. Detail mesh generation

For more information on these subsequent steps, see [Filtering and Region Generation](#2.2).

Sources: [Recast/Source/RecastFilter.cpp:29-175]()

---

# Page: Region Building and Filtering

# Filtering and Region Generation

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



This page explains how Recast identifies walkable areas, applies filtering techniques to refine them, and divides the navigable space into regions. This is a critical step in the navigation mesh generation pipeline, occurring between the heightfield generation phase (covered in [Heightfields and Rasterization](#2.1)) and the contour extraction phase (covered in [Contour and Polygon Mesh Generation](#2.3)).

## Overview of the Process

After the initial heightfield voxelization and before contour generation, Recast applies a series of filters to identify truly walkable areas and divides them into distinct regions. This step is essential for high-quality navigation mesh generation.

```mermaid
flowchart TD
    A["Input: Compact Heightfield"] --> B["Filtering Phase"]
    B --> C["Region Generation Phase"]
    C --> D["Output: Regions with Distance Field"]
    
    subgraph "Filtering Phase"
        B1["Filter Low Hanging Obstacles"]
        B2["Filter Ledge Spans"]
        B3["Filter Low Height Spans"]
        B4["Apply Area Filters"]
        B5["Erode Walkable Area"]
    end
    
    subgraph "Region Generation Phase"
        C1["Calculate Distance Field"]
        C2["Box Blur Distance Field"]
        C3["Watershed Algorithm"]
        C4["Expand Regions"]
        C5["Merge Small Regions"]
    end
    
    B1 --> B2 --> B3 --> B4 --> B5
    C1 --> C2 --> C3 --> C4 --> C5
```

Sources: [Recast/Source/RecastFilter.cpp:29-265](), [Recast/Source/RecastRegion.cpp:39-189](), [Recast/Source/RecastRegion.cpp:361-672]()

## Filtering Walkable Areas

Filtering identifies which areas of the heightfield are truly navigable by applying a series of filters to remove problematic areas.

### Low Hanging Walkable Obstacles

The low hanging obstacle filter identifies small obstacles that agents can step onto or walk over. Areas are marked as walkable if:
- They are directly above a walkable area
- The height difference is less than or equal to `walkableClimb`

```mermaid
flowchart TB
    subgraph "Before Filtering"
        N1["Non-walkable"]
        W1["Walkable"]
    end
    
    subgraph "After Filtering"
        N2["Now Walkable"]
        W2["Walkable"]
    end
    
    W1 --- H1["Height ≤ walkableClimb"] --- N1
    W2 --- H2["Height ≤ walkableClimb"] --- N2
    
    classDef walkable fill:#eee
    classDef nonwalkable fill:#eee
    class W1,W2 walkable
    class N1,N2 nonwalkable
```

Sources: [Recast/Source/RecastFilter.cpp:29-65](), [Tests/Recast/Tests_RecastFilter.cpp:10-182]()

### Ledge Filtering

The ledge filter marks spans as unwalkable if they're at the edge of a surface where the drop to a neighboring span exceeds `walkableClimb`. This prevents agents from navigating too close to ledges.

```mermaid
flowchart LR
    subgraph "Ledge Filtering"
        A["Walkable Span"] --- B["Edge (drop > walkableClimb)"]
        B --- C["Span Marked Unwalkable"]
        C --- D["Remaining Walkable Area"]
    end
    
    classDef walkable fill:#eee
    classDef unwalkable fill:#eee
    class A,D walkable
    class B,C unwalkable
```

Sources: [Recast/Source/RecastFilter.cpp:67-171](), [Tests/Recast/Tests_RecastFilter.cpp:184-398]()

### Low Height Spans

This filter removes spans where the height clearance (distance to the ceiling) is less than `walkableHeight`. This prevents navigation through areas where an agent would not fit.

```mermaid
flowchart LR
    subgraph "Height Filtering"
        A["Walkable Floor"] --- B["Clearance < walkableHeight"]
        B --- C["Span Marked Unwalkable"]
    end
    
    classDef walkable fill:#eee
    classDef unwalkable fill:#eee
    class A walkable
    class B,C unwalkable
```

Sources: [Recast/Source/RecastFilter.cpp:172-195]()

### Erosion of Walkable Area

The erosion process shrinks walkable areas by a certain number of cells specified by `erosionRadius`. This creates a buffer zone around obstacles, ensuring agents don't navigate too close to them.

```mermaid
flowchart TD
    A["Identify Boundary Cells"] --> B["Mark Cells with Distance to Boundary"]
    B --> C["Remove Cells with Distance < erosionRadius"]
    C --> D["Resulting Eroded Walkable Area"]
    
    classDef process fill:#eee
    class A,B,C,D process
```

Sources: [Recast/Source/RecastArea.cpp:75-236]()

## Region Generation

After filtering, the walkable area is divided into distinct regions using a watershed algorithm.

### Distance Field Generation

First, a distance field is calculated. Each cell in the walkable area is assigned a value based on its distance to the nearest non-walkable cell.

```mermaid
flowchart LR
    A["Compact Heightfield"] --> B["Mark Border Cells (Distance = 0)"]
    B --> C["Propagate Distances (Pass 1: Top-Down)"]
    C --> D["Propagate Distances (Pass 2: Bottom-Up)"]
    D --> E["Complete Distance Field"]
    
    classDef process fill:#eee
    class A,B,C,D,E process
```

Sources: [Recast/Source/RecastRegion.cpp:39-190]()

### Watershed Algorithm

The watershed algorithm divides the walkable area into regions by starting from local maxima in the distance field (cells furthest from obstacles) and expanding outward:

```mermaid
flowchart TD
    A["Sort Cells by Distance Value"] --> B["Start from Cell with Highest Distance"]
    B --> C["Flood Fill from Highest Points"]
    C --> D["Create Initial Regions"] 
    D --> E["Expand Regions to Fill Space"]
    E --> F["Merge Small Regions"]
    
    classDef process fill:#eee
    class A,B,C,D,E,F process
```

The key components of this process are:

1. **Initial Region Identification**: Starting from cells with the highest distance value 
2. **Flood Fill Algorithm**: Used to identify connected cells within similar distance ranges
3. **Region Expansion**: Regions grow by incorporating adjacent unassigned cells
4. **Region Merging**: Small regions (below `mergeRegionArea`) are merged with larger neighbors

Sources: [Recast/Source/RecastRegion.cpp:252-350](), [Recast/Source/RecastRegion.cpp:361-466](), [Recast/Source/RecastRegion.cpp:547-603]()

### Region Data Structure

Each region in the process is represented by an `rcRegion` structure that tracks:

```mermaid
classDiagram
    class rcRegion {
        +int spanCount
        +unsigned short id
        +unsigned char areaType
        +bool remap
        +bool visited
        +bool overlap
        +bool connectsToBorder
        +unsigned short ymin, ymax
        +rcTempVector~int~ connections
        +rcTempVector~int~ floors
    }
```

Sources: [Recast/Source/RecastRegion.cpp:521-545]()

### Region Connections

After region identification, connections between adjacent regions are established:

```mermaid
flowchart LR
    A["Identify Region Boundaries"] --> B["Create Region Links"]
    B --> C["Determine Connection Height"]
    C --> D["Store Connections in Region Data"]
    
    classDef process fill:#eee
    class A,B,C,D process
```

Sources: [Recast/Source/RecastRegion.cpp:684-728]()

## Key Functions and Parameters

The filtering and region generation process is controlled by several important configuration parameters:

| Parameter | Description | Used In | Effect |
|-----------|-------------|---------|--------|
| `walkableHeight` | Minimum height clearance needed | `rcFilterWalkableLowHeightSpans` | Removes spans without sufficient height clearance |
| `walkableClimb` | Maximum height difference an agent can climb | `rcFilterLedgeSpans`, `rcFilterLowHangingWalkableObstacles` | Identifies unwalkable ledges and climbable obstacles |
| `walkableRadius` | Agent radius used for erosion | `rcErodeWalkableArea` | Controls how much walkable area is eroded |
| `minRegionArea` | Minimum region size in cells | `rcBuildRegions` | Smaller regions are merged with neighbors |
| `mergeRegionArea` | Size threshold for region merging | `rcBuildRegions` | Regions smaller than this are prioritized for merging |

### Key Functions

The main public functions for this stage are:

- `rcFilterLowHangingWalkableObstacles`: Marks low obstacles as walkable
- `rcFilterLedgeSpans`: Marks edge spans near drops as unwalkable
- `rcFilterWalkableLowHeightSpans`: Removes spans with insufficient height clearance
- `rcErodeWalkableArea`: Shrinks walkable areas by a specified distance
- `rcBuildDistanceField`: Generates the distance field
- `rcBuildRegions`: Divides the walkable area into regions using watershed algorithm
- `rcBuildRegionsMonotone`: Alternative region building approach for some cases

Sources: [Recast/Include/Recast.h:55-95](), [Recast/Source/RecastRegion.cpp:731-1133]()

## Implementation Details

### Distance Field Calculation

The distance field is calculated in two passes:

1. **First Pass (Top-Down)**: Processes the heightfield from bottom-left to top-right
2. **Second Pass (Bottom-Up)**: Processes from top-right to bottom-left

This two-pass approach ensures accurate distance propagation in all directions.

```mermaid
flowchart LR
    subgraph "First Pass"
        F1["Check Directions:"] --> F2["(-1,0), (-1,-1), (0,-1), (1,-1)"]
    end
    
    subgraph "Second Pass"
        S1["Check Directions:"] --> S2["(1,0), (1,1), (0,1), (-1,1)"]
    end
    
    F2 -.-> S1
```

Sources: [Recast/Source/RecastRegion.cpp:78-184]()

### Watershed Algorithm Implementation

The watershed algorithm works by:

1. Sorting cells by their distance field value
2. Beginning from cells with the highest distance values (furthest from obstacles)
3. Creating initial seed regions at these maxima
4. Expanding regions by incorporating adjacent cells with lower distance values
5. Resolving conflicts when regions meet

```mermaid
flowchart TD
    A["Sort Cells by Distance Value"] --> B["Process Cells in Order"]
    B --> C["Create New Region if Cell is Local Maximum"]
    C --> D["Otherwise, Assign to Adjacent Region"]
    B --> B
```

Sources: [Recast/Source/RecastRegion.cpp:470-505](), [Recast/Source/RecastRegion.cpp:731-835]()

### Region Merging

Small regions (below `minRegionArea`) are merged with neighboring regions in a specific order:

1. Identify small regions
2. For each small region, find the best neighbor to merge with
3. Merge the two regions, combining their connections
4. Repeat until no more merges are possible

The merging process preserves region connectivity and ensures proper navigation between areas.

Sources: [Recast/Source/RecastRegion.cpp:604-682](), [Recast/Source/RecastRegion.cpp:876-931]()

## Output

After filtering and region generation, the compact heightfield contains:

1. **Distance field**: `chf.dist` array storing the distance to the nearest obstacle
2. **Region IDs**: `chf.spans[i].reg` holding the region ID for each span
3. **Area IDs**: `chf.areas` identifying area types

These outputs serve as inputs to the next stage: [Contour and Polygon Mesh Generation](#2.3).

Sources: [Recast/Include/Recast.h:335-379]()

---

# Page: Contours and Polygon Meshes

# Contours and Polygon Meshes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Recast/Source/RecastContour.cpp
- Recast/Source/RecastMesh.cpp
- Recast/Source/RecastMeshDetail.cpp
- Recast/Source/RecastRegion.cpp

</details>



## Purpose and Scope

This page documents the contour extraction and polygon mesh generation phases of the Recast navigation mesh pipeline. After region partitioning creates distinct walkable areas in the compact heightfield, the system extracts simplified boundary contours and converts them into a coarse polygon mesh suitable for runtime navigation.

For information about the preceding region building step, see [Region Building and Filtering](#2.2). For information about the subsequent detail mesh refinement, see [Detail Mesh Refinement](#2.4).

## Pipeline Overview

The contour and polygon mesh generation process consists of two major phases:

```mermaid
graph LR
    CHF["rcCompactHeightfield<br/>(with regions)"]
    Contours["rcBuildContours"]
    CSet["rcContourSet<br/>(boundary contours)"]
    PolyMesh["rcBuildPolyMesh"]
    PMesh["rcPolyMesh<br/>(navigation polygons)"]
    
    CHF --> Contours
    Contours --> CSet
    CSet --> PolyMesh
    PolyMesh --> PMesh
    
    style CHF fill:#f9f9f9
    style CSet fill:#f9f9f9
    style PMesh fill:#f9f9f9
```

**Sources:** [Recast/Source/RecastContour.cpp:814-1095](), [Recast/Source/RecastMesh.cpp:981-1297]()

## Data Structures

### rcContourSet

The `rcContourSet` structure contains all extracted contours for a tile:

| Field | Type | Description |
|-------|------|-------------|
| `conts` | `rcContour*` | Array of contour data |
| `nconts` | `int` | Number of contours |
| `bmin`, `bmax` | `float[3]` | Bounding box of the tile |
| `cs`, `ch` | `float` | Cell size and height |
| `width`, `height` | `int` | Dimensions in cells |
| `borderSize` | `int` | Border size used during building |
| `maxError` | `float` | Maximum edge simplification error |

### rcContour

Each `rcContour` represents a single region's boundary:

| Field | Type | Description |
|-------|------|-------------|
| `verts` | `int*` | Simplified contour vertices (x, y, z, region) |
| `nverts` | `int` | Number of simplified vertices |
| `rverts` | `int*` | Raw unsimplified vertices |
| `nrverts` | `int` | Number of raw vertices |
| `reg` | `unsigned short` | Region ID |
| `area` | `unsigned char` | Area type |

### rcPolyMesh

The final coarse polygon mesh:

| Field | Type | Description |
|-------|------|-------------|
| `verts` | `unsigned short*` | Vertex positions (x, y, z) triplets |
| `nverts` | `int` | Number of vertices |
| `polys` | `unsigned short*` | Polygon vertex indices and neighbor info |
| `npolys` | `int` | Number of polygons |
| `regs` | `unsigned short*` | Region ID per polygon |
| `areas` | `unsigned char*` | Area type per polygon |
| `flags` | `unsigned short*` | User flags per polygon |
| `nvp` | `int` | Max vertices per polygon |

**Sources:** [Recast/Include/Recast.h]()

## Contour Extraction

### Phase 1: Boundary Detection and Tracing

The contour extraction process begins by identifying and walking region boundaries:

```mermaid
graph TD
    Start["For each span in<br/>rcCompactHeightfield"]
    CheckReg["Has valid region?"]
    MarkEdges["Mark disconnected edges<br/>in flags array"]
    FindStart["Find starting edge"]
    Walk["walkContour()<br/>Walk boundary clockwise"]
    Vertices["Collect raw vertices<br/>(x, y, z, region)"]
    
    Start --> CheckReg
    CheckReg -->|Yes| MarkEdges
    MarkEdges --> FindStart
    FindStart --> Walk
    Walk --> Vertices
    CheckReg -->|No| Start
    
    style Vertices fill:#f9f9f9
```

The `walkContour` function [RecastContour.cpp:103-184]() traces the boundary by:

1. Starting at a non-connected edge of a region span
2. Following the contour clockwise around the region
3. Recording vertex positions at each corner where the region changes
4. Marking vertices that lie on tile borders (`RC_BORDER_VERTEX`) or area boundaries (`RC_AREA_BORDER`)

**Sources:** [Recast/Source/RecastContour.cpp:103-184](), [Recast/Source/RecastContour.cpp:859-890]()

### Phase 2: Contour Simplification

Raw contours are simplified using a modified Douglas-Peucker algorithm:

```mermaid
graph TD
    Raw["Raw contour vertices"]
    Seeds["Identify seed points:<br/>- Region transitions<br/>- Area borders<br/>- Corner extrema"]
    Iterate["For each segment"]
    FindMax["Find vertex with<br/>max distance to segment"]
    TestError["Distance > maxError?"]
    Insert["Insert vertex<br/>into simplified contour"]
    TessEdge["Tessellate long edges<br/>if maxEdgeLen > 0"]
    Done["Simplified contour"]
    
    Raw --> Seeds
    Seeds --> Iterate
    Iterate --> FindMax
    FindMax --> TestError
    TestError -->|Yes| Insert
    TestError -->|No| Iterate
    Insert --> Iterate
    Iterate --> TessEdge
    TessEdge --> Done
    
    style Done fill:#f9f9f9
```

The simplification process in `simplifyContour` [RecastContour.cpp:209-451]():

- **Preserves mandatory vertices** at region and area boundaries to ensure portal vertices align between adjacent tiles
- **Uses `maxError` parameter** to control deviation tolerance from the original contour
- **Tessellates long edges** with `maxEdgeLen` to prevent overly long polygon edges that could cause pathfinding artifacts
- **Traverses in lexicographic order** to ensure deterministic results when processing shared edges from different directions

**Sources:** [Recast/Source/RecastContour.cpp:209-451]()

### Phase 3: Hole Merging

Regions with holes (negative winding contours) are merged into their outlines:

```mermaid
graph TD
    Detect["Calculate polygon winding<br/>for each contour"]
    Classify["Classify contours:<br/>Positive = outline<br/>Negative = hole"]
    Group["Group holes with<br/>their parent region"]
    Sort["Sort holes left-to-right"]
    
    subgraph "For each hole"
        FindDiag["Find valid diagonal<br/>from hole to outline"]
        TestIntersect["Test diagonal doesn't<br/>intersect other contours"]
        Merge["mergeContours()<br/>Splice hole into outline"]
    end
    
    Detect --> Classify
    Classify --> Group
    Group --> Sort
    Sort --> FindDiag
    FindDiag --> TestIntersect
    TestIntersect --> Merge
    
    style Merge fill:#f9f9f9
```

The hole merging process [RecastContour.cpp:712-798]():

1. Identifies hole contours by calculating polygon area (negative area = clockwise winding = hole)
2. Sorts holes from left to right for consistent merging order
3. For each hole, finds the leftmost vertex and searches for a valid diagonal connection to the outline
4. Tests potential diagonals to ensure they don't intersect with the outline or other holes
5. Merges the hole into the outline by splicing vertices at the diagonal connection point

**Sources:** [Recast/Source/RecastContour.cpp:999-1092](), [Recast/Source/RecastContour.cpp:712-798]()

## Polygon Mesh Generation

### Phase 1: Contour Triangulation

Each contour is triangulated to create an initial set of polygons:

```mermaid
graph TD
    Contour["Simplified contour vertices"]
    Triangulate["triangulate()<br/>Ear clipping algorithm"]
    
    subgraph "Ear Clipping Process"
        FindEar["Find removable vertex<br/>that forms valid triangle"]
        TestDiag["Test if diagonal is:<br/>- Inside cone<br/>- Doesn't intersect edges"]
        CreateTri["Create triangle<br/>Remove vertex"]
        UpdateFlags["Update diagonalie flags<br/>for remaining vertices"]
    end
    
    InitPolys["Create initial polygons<br/>one per triangle"]
    
    Contour --> Triangulate
    Triangulate --> FindEar
    FindEar --> TestDiag
    TestDiag -->|Valid| CreateTri
    TestDiag -->|Invalid| FindEar
    CreateTri --> UpdateFlags
    UpdateFlags --> FindEar
    FindEar -->|Done| InitPolys
    
    style InitPolys fill:#f9f9f9
```

The triangulation algorithm [RecastMesh.cpp:330-442]():

- Uses an **ear clipping** approach: repeatedly finds and removes vertices that form valid triangles
- Tests the **diagonal property**: ensures new triangle edges don't intersect existing contour edges
- Tests the **cone property**: ensures the vertex is reflex or the diagonal lies within the vertex's cone
- Falls back to a **looser test** if the strict diagonal test fails due to numerical precision issues
- Returns negative triangle count on failure to signal contour simplification should be reduced

**Sources:** [Recast/Source/RecastMesh.cpp:330-442](), [Recast/Source/RecastMesh.cpp:1100-1120]()

### Phase 2: Vertex Deduplication

Vertices from all contours are deduplicated to create a shared vertex pool:

```mermaid
graph TD
    Verts["Vertices from all contours"]
    Hash["computeVertexHash(x, z)<br/>Hash based on XZ position"]
    Bucket["Look up hash bucket<br/>in firstVert array"]
    
    subgraph "Vertex Deduplication"
        Search["Search bucket chain"]
        Compare["Compare vertex:<br/>X matches exactly<br/>Y within tolerance (±2)<br/>Z matches exactly"]
        Found{"Match found?"}
        Reuse["Return existing index"]
        Add["Add new vertex<br/>Link into bucket chain"]
    end
    
    PMesh["rcPolyMesh.verts<br/>Deduplicated vertices"]
    
    Verts --> Hash
    Hash --> Bucket
    Bucket --> Search
    Search --> Compare
    Compare --> Found
    Found -->|Yes| Reuse
    Found -->|No| Add
    Reuse --> PMesh
    Add --> PMesh
    
    style PMesh fill:#f9f9f9
```

The `addVertex` function [RecastMesh.cpp:136-160]() uses spatial hashing:

- **Hash function** based on XZ coordinates (Y is not part of hash to allow small height variations)
- **Y-coordinate tolerance** of ±2 units allows vertices at nearly the same height to be merged
- **Bucket chaining** via `firstVert` and `nextVert` arrays handles hash collisions
- **Constant `VERTEX_BUCKET_COUNT`** = 4096 (2^12) provides good distribution

**Sources:** [Recast/Source/RecastMesh.cpp:125-160]()

### Phase 3: Polygon Merging

Adjacent triangles are merged into larger convex polygons up to `nvp` vertices:

```mermaid
graph TD
    Triangles["Initial triangle polygons"]
    
    subgraph "Iterative Merging"
        FindPairs["For each polygon pair"]
        TestMerge["getPolyMergeValue()<br/>Test if merge is valid"]
        
        subgraph "Merge Tests"
            SharedEdge["Share an edge?"]
            VertCount["Result ≤ nvp vertices?"]
            Convex["Result is convex?"]
        end
        
        Score["Calculate merge score<br/>(shared edge length²)"]
        SelectBest["Select pair with<br/>highest score"]
        DoMerge["mergePolyVerts()<br/>Combine polygons"]
        
        FindPairs --> TestMerge
        TestMerge --> SharedEdge
        SharedEdge --> VertCount
        VertCount --> Convex
        Convex --> Score
        Score --> SelectBest
        SelectBest --> DoMerge
        DoMerge --> FindPairs
    end
    
    Final["Optimized polygon mesh"]
    
    Triangles --> FindPairs
    FindPairs -->|No valid merges| Final
    
    style Final fill:#f9f9f9
```

The polygon merging process [RecastMesh.cpp:1152-1197]():

- **Iterates until no more merges are possible** to maximize polygon size within constraints
- **Checks convexity** by testing that edge vertices are on the left side of adjacent edges
- **Prioritizes shorter edges** for merging to minimize polygon elongation
- **Respects `nvp` limit** (typically 6 for Detour compatibility, see `DT_VERTS_PER_POLYGON`)
- **Preserves topology** by only merging polygons that share exactly one edge

**Sources:** [Recast/Source/RecastMesh.cpp:458-539](), [Recast/Source/RecastMesh.cpp:1152-1197]()

### Phase 4: Border Vertex Removal

Vertices marked as border vertices during contour extraction are removed if possible:

```mermaid
graph TD
    BorderVerts["Vertices with<br/>RC_BORDER_VERTEX flag"]
    
    subgraph "Removal Test"
        CanRemove["canRemoveVertex()"]
        CountPolys["Count polygons<br/>using this vertex"]
        CountEdges["Count remaining edges<br/>after removal"]
        TestTopology["Edges ≤ 2?<br/>Two+ non-adjacent polys?"]
    end
    
    Remove["removeVertex()"]
    
    subgraph "Removal Process"
        CollectEdges["Collect edges not<br/>touching vertex"]
        FormHole["Form hole boundary"]
        Retriangulate["Triangulate hole"]
        Remerge["Merge triangles back<br/>into polygons"]
    end
    
    Adjust["Adjust vertex indices<br/>in remaining polygons"]
    
    BorderVerts --> CanRemove
    CanRemove --> CountPolys
    CountPolys --> CountEdges
    CountEdges --> TestTopology
    TestTopology -->|Safe| Remove
    TestTopology -->|Unsafe| BorderVerts
    Remove --> CollectEdges
    CollectEdges --> FormHole
    FormHole --> Retriangulate
    Retriangulate --> Remerge
    Remerge --> Adjust
    
    style Adjust fill:#f9f9f9
```

The vertex removal process [RecastMesh.cpp:655-973]():

- **Tests removal safety** with `canRemoveVertex` to avoid creating invalid topology
- **Collects affected edges** and forms a hole where the vertex was removed
- **Re-triangulates the hole** using the same triangulation algorithm
- **Re-merges triangles** back into larger polygons following the same rules
- **Adjusts all indices** in the mesh to account for the removed vertex

**Sources:** [Recast/Source/RecastMesh.cpp:555-653](), [Recast/Source/RecastMesh.cpp:655-973](), [Recast/Source/RecastMesh.cpp:1218-1238]()

### Phase 5: Adjacency and Portal Edges

The final step calculates polygon adjacency and marks portal edges:

```mermaid
graph TD
    Mesh["Polygon mesh"]
    
    subgraph "Adjacency Calculation"
        BuildEdges["buildMeshAdjacency()<br/>Build edge list"]
        
        subgraph "Edge Processing"
            FindShared["For each polygon edge<br/>find shared edge"]
            MatchVerts["Match by vertex pair<br/>(order independent)"]
            LinkPolys["Store neighbor polygon ID<br/>in poly adjacency array"]
        end
    end
    
    subgraph "Portal Edge Marking"
        CheckBorders["For each unconnected edge"]
        TestTileBorder["On tile boundary?"]
        MarkPortal["Mark with 0x8000 | dir<br/>dir: 0=left, 1=top,<br/>2=right, 3=bottom"]
    end
    
    Complete["rcPolyMesh ready for<br/>detail mesh generation"]
    
    Mesh --> BuildEdges
    BuildEdges --> FindShared
    FindShared --> MatchVerts
    MatchVerts --> LinkPolys
    LinkPolys --> CheckBorders
    CheckBorders --> TestTileBorder
    TestTileBorder --> MarkPortal
    MarkPortal --> Complete
    
    style Complete fill:#f9f9f9
```

The adjacency calculation [RecastMesh.cpp:33-122]():

- **Builds an edge list** with each edge storing both adjacent polygons
- **Uses spatial hashing** on the first vertex for efficient edge lookup
- **Stores adjacency** in the second half of the polygon vertex array
- **Marks portal edges** with `0x8000 | direction` for edges on tile boundaries that will connect to other tiles

The polygon data layout: each polygon uses `nvp * 2` shorts:
- First `nvp` shorts: vertex indices
- Second `nvp` shorts: neighbor polygon indices (or portal edge markers)

**Sources:** [Recast/Source/RecastMesh.cpp:33-122](), [Recast/Source/RecastMesh.cpp:1240-1276]()

## Key Functions Reference

| Function | File | Purpose |
|----------|------|---------|
| `rcBuildContours` | RecastContour.cpp:814-1095 | Main contour extraction function |
| `walkContour` | RecastContour.cpp:103-184 | Traces region boundary |
| `simplifyContour` | RecastContour.cpp:209-451 | Douglas-Peucker simplification |
| `mergeRegionHoles` | RecastContour.cpp:712-798 | Merges hole contours into outlines |
| `rcBuildPolyMesh` | RecastMesh.cpp:981-1297 | Main polygon mesh building function |
| `triangulate` | RecastMesh.cpp:330-442 | Ear clipping triangulation |
| `addVertex` | RecastMesh.cpp:136-160 | Vertex deduplication via hashing |
| `getPolyMergeValue` | RecastMesh.cpp:458-520 | Tests if polygons can merge |
| `mergePolyVerts` | RecastMesh.cpp:522-539 | Combines two polygons |
| `removeVertex` | RecastMesh.cpp:655-973 | Removes border vertex and retriangulates |
| `buildMeshAdjacency` | RecastMesh.cpp:33-122 | Calculates polygon neighbor data |

**Sources:** [Recast/Source/RecastContour.cpp](), [Recast/Source/RecastMesh.cpp]()

## Configuration Parameters

The contour and polygon mesh generation process is controlled by several parameters:

| Parameter | Type | Purpose | Typical Range |
|-----------|------|---------|---------------|
| `maxError` | `float` | Maximum contour simplification error (in voxel units) | 1.0 - 3.0 |
| `maxEdgeLen` | `int` | Maximum edge length (in voxel units), 0 to disable | 0 or 12-20 |
| `buildFlags` | `int` | Flags controlling tessellation behavior | `RC_CONTOUR_TESS_*` |
| `nvp` | `int` | Max vertices per polygon (must be ≤ `DT_VERTS_PER_POLYGON`) | 6 |

**Build flags:**
- `RC_CONTOUR_TESS_WALL_EDGES` (0x01) - Tessellate edges on region boundaries
- `RC_CONTOUR_TESS_AREA_EDGES` (0x02) - Tessellate edges between different areas

**Sources:** [Recast/Include/Recast.h]()

## Output Format

The `rcPolyMesh` structure provides:

1. **Vertices** in integer coordinates (multiply by `cs` and add `bmin` for world space)
2. **Polygons** with up to `nvp` vertices each, stored as index arrays
3. **Adjacency information** for each polygon edge (neighbor polygon or portal)
4. **Region and area data** for each polygon
5. **Border size** information for proper coordinate transformation

This mesh serves as input to detail mesh generation (page 2.4) and eventual conversion to Detour's runtime navigation mesh format.

**Sources:** [Recast/Source/RecastMesh.cpp:981-1297]()

---

# Page: Detail Mesh Refinement

# Detail Mesh Refinement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Recast/Source/RecastContour.cpp
- Recast/Source/RecastMesh.cpp
- Recast/Source/RecastMeshDetail.cpp
- Recast/Source/RecastRegion.cpp

</details>



## Purpose and Scope

This document explains the detail mesh generation process that adds height accuracy to the coarse polygon mesh created in the previous stage. Detail meshes enable precise height queries at runtime without storing the full heightfield data. For information about creating the coarse polygon mesh, see [Contours and Polygon Meshes](#2.3). For information about how the detail mesh is used at runtime, see [Navigation Mesh Structure](#3.1).

## Overview

The polygon mesh generated from contours provides a simplified representation of walkable surfaces, but it loses height information. The detail mesh refinement process adds triangulated detail within each polygon, sampling height values from the original `rcCompactHeightfield` to capture terrain variation. This provides:

- **Precise height queries**: Agents can query exact height at any point on the navigation mesh
- **Compact storage**: More memory-efficient than storing the full heightfield
- **Runtime performance**: Pre-computed triangulation for fast point-in-triangle tests

The detail mesh is stored separately from the polygon mesh and consists of additional vertices and triangles that subdivide each polygon.

**Diagram: Detail Mesh Concept**

```mermaid
graph TB
    subgraph "Input: Coarse Polygon Mesh"
        PM["rcPolyMesh<br/>Large polygons<br/>No height detail"]
    end
    
    subgraph "Height Source"
        CHF["rcCompactHeightfield<br/>Original height data"]
    end
    
    subgraph "Process: rcBuildPolyMeshDetail"
        Sample["Sample heights from CHF"]
        Tessellate["Tessellate polygon edges"]
        Interior["Add interior sample points"]
        Triangulate["Delaunay triangulation"]
    end
    
    subgraph "Output: Detail Mesh"
        DM["rcPolyMeshDetail<br/>Triangulated surfaces<br/>Height accuracy"]
    end
    
    PM --> Sample
    CHF --> Sample
    Sample --> Tessellate
    Tessellate --> Interior
    Interior --> Triangulate
    Triangulate --> DM
```

Sources: [Recast/Source/RecastMeshDetail.cpp:1182-1398]()

## Data Structures

### Input Structures

**rcPolyMesh**
- Contains the coarse polygon mesh with simplified contours
- Each polygon has up to `nvp` vertices (typically 6)
- Vertices are stored in integer coordinates

**rcCompactHeightfield**
- Stores the original voxelized height data
- Used to sample accurate height values for detail vertices
- Provides height information at cell-level granularity

### Output Structure

**rcPolyMeshDetail**

Key fields:
- `meshes`: Array of submesh descriptors, one per polygon (4 unsigned ints per mesh)
  - `[0]`: Base vertex index
  - `[1]`: Vertex count
  - `[2]`: Base triangle index  
  - `[3]`: Triangle count
- `verts`: Array of all detail vertices (float triplets)
- `tris`: Array of triangle indices (4 bytes per triangle: 3 indices + flags)
- `nmeshes`, `nverts`, `ntris`: Counts for each array

**Triangle Flags**
- Stored in the 4th byte of each triangle
- `DT_DETAIL_EDGE_BOUNDARY` (0x01): Marks edges on polygon boundaries (bits 0, 2, 4 for three edges)

Sources: [Recast/Source/RecastMeshDetail.cpp:1260-1286]()

## Height Data Sampling

Before building the detail mesh for each polygon, the system extracts height data from the `rcCompactHeightfield` using a flood-fill algorithm.

**Diagram: Height Data Extraction Process**

```mermaid
graph TB
    subgraph "getHeightData Function"
        Start["Find seed point<br/>near polygon center"]
        Check{"Region<br/>matches?"}
        Fill["BFS flood fill<br/>within polygon bounds"]
        Sample["Sample height from<br/>chf.spans[i].y"]
    end
    
    subgraph "rcHeightPatch"
        HP["Height patch array<br/>xmin, ymin<br/>width, height<br/>data[]"]
    end
    
    Start --> Check
    Check -->|Yes| Fill
    Check -->|No| Start
    Fill --> Sample
    Sample --> HP
    
    Note["RC_UNSET_HEIGHT (0xffff)<br/>for unsampled cells"]
```

Sources: [Recast/Source/RecastMeshDetail.cpp:1060-1175](), [Recast/Source/RecastMeshDetail.cpp:919-1049]()

### Height Patch Structure

The `rcHeightPatch` structure stores a 2D grid of height values extracted from the compact heightfield:

```
struct rcHeightPatch {
    unsigned short* data;  // Height array
    int xmin, ymin;        // Grid offset
    int width, height;     // Grid dimensions
}
```

The `getHeightData` function fills this patch using a breadth-first search:

1. **Seed Selection**: Finds a starting span near the polygon center using `seedArrayWithPolyCenter` [Recast/Source/RecastMeshDetail.cpp:919-1049]()
2. **Region Filtering**: Only samples spans belonging to the same region
3. **Border Detection**: Marks region borders as seeds for expansion
4. **BFS Expansion**: Propagates height values to neighboring cells

The `getHeight` function [Recast/Source/RecastMeshDetail.cpp:202-280]() retrieves height at specific coordinates, using a spiral search pattern if the exact cell has `RC_UNSET_HEIGHT`.

Sources: [Recast/Source/RecastMeshDetail.cpp:1060-1175](), [Recast/Source/RecastMeshDetail.cpp:919-1049](), [Recast/Source/RecastMeshDetail.cpp:202-280]()

## Detail Mesh Generation Process

The `buildPolyDetail` function [Recast/Source/RecastMeshDetail.cpp:671-917]() processes each polygon through multiple stages to create a detailed triangulation.

**Diagram: buildPolyDetail Pipeline**

```mermaid
graph TB
    Input["Input: polygon vertices<br/>nin vertices"]
    
    subgraph "Edge Tessellation"
        InitVerts["Initialize vertices<br/>from polygon"]
        EdgeLoop["For each edge"]
        SampleEdge["Sample points along edge<br/>spacing = sampleDist"]
        GetHeight["getHeight for each point"]
        Simplify["Simplify using<br/>distancePtSeg"]
        AddVerts["Add to vertex array"]
    end
    
    subgraph "Interior Sampling"
        GridCheck{"minExtent ><br/>sampleDist*2?"}
        CreateGrid["Create sample grid<br/>x0,z0 to x1,z1"]
        FilterDist["Filter: distToPoly > -sampleDist/2"]
        CalcError["Calculate distance to mesh<br/>distToTriMesh"]
        AddBest["Add point with max error"]
        ErrorCheck{"error ><br/>sampleMaxError?"}
    end
    
    subgraph "Triangulation"
        TriType{"Polygon<br/>type?"}
        DelaunayTri["delaunayHull<br/>Delaunay triangulation"]
        SimpleTri["triangulateHull<br/>Ear clipping"]
        SetFlags["setTriFlags<br/>Mark boundary edges"]
    end
    
    Output["Output: verts, tris arrays"]
    
    Input --> InitVerts
    InitVerts --> EdgeLoop
    EdgeLoop --> SampleEdge
    SampleEdge --> GetHeight
    GetHeight --> Simplify
    Simplify --> AddVerts
    
    AddVerts --> GridCheck
    GridCheck -->|Yes| CreateGrid
    GridCheck -->|No| SimpleTri
    CreateGrid --> FilterDist
    FilterDist --> CalcError
    CalcError --> AddBest
    AddBest --> ErrorCheck
    ErrorCheck -->|Yes| AddBest
    ErrorCheck -->|No| TriType
    
    TriType -->|Complex| DelaunayTri
    TriType -->|Simple| SimpleTri
    DelaunayTri --> SetFlags
    SimpleTri --> SetFlags
    SetFlags --> Output
```

Sources: [Recast/Source/RecastMeshDetail.cpp:671-917]()

### Edge Tessellation

The first phase tessellates polygon edges to ensure seamless connections between adjacent polygons:

1. **Ordered Processing**: Edges are processed in lexicographical order to ensure consistent sampling across shared edges [Recast/Source/RecastMeshDetail.cpp:703-725]()

2. **Sample Generation**: Points are placed at intervals of `sampleDist` along each edge [Recast/Source/RecastMeshDetail.cpp:726-744]()

3. **Height Sampling**: Each sample point queries height using `getHeight` from the height patch [Recast/Source/RecastMeshDetail.cpp:743]()

4. **Simplification**: Douglas-Peucker-style algorithm removes points within `sampleMaxError` threshold [Recast/Source/RecastMeshDetail.cpp:746-779]()

The hull array tracks which vertices form the polygon boundary for later triangulation.

**Parameters**:
- `sampleDist`: Spacing between edge samples (world units)
- `sampleMaxError`: Maximum allowed deviation during simplification (world units)

Sources: [Recast/Source/RecastMeshDetail.cpp:698-802]()

### Interior Point Sampling

After edge tessellation, the algorithm adds interior points to capture height variation within the polygon:

1. **Grid Creation**: A regular grid of sample points is created covering the polygon bounding box [Recast/Source/RecastMeshDetail.cpp:827-856]()

2. **Filtering**: Points outside the polygon (determined by `distToPoly` [Recast/Source/RecastMeshDetail.cpp:184-199]()) are rejected

3. **Iterative Refinement**: 
   - For each iteration, find the sample point with maximum distance to the current triangulation [Recast/Source/RecastMeshDetail.cpp:862-892]()
   - Use `distToTriMesh` [Recast/Source/RecastMeshDetail.cpp:168-182]() to calculate perpendicular distance
   - If distance exceeds `sampleMaxError`, add the point and retriangulate [Recast/Source/RecastMeshDetail.cpp:894-904]()
   - Continue until all points are within tolerance or vertex limit reached

4. **Jittering**: Sample locations are slightly jittered using `getJitterX`/`getJitterY` [Recast/Source/RecastMeshDetail.cpp:627-635]() to avoid symmetric degeneracies

**Vertex Limits**:
- `MAX_VERTS = 127`: Maximum vertices per polygon detail mesh
- `MAX_TRIS = 255`: Maximum triangles per polygon detail mesh

Sources: [Recast/Source/RecastMeshDetail.cpp:825-905](), [Recast/Source/RecastMeshDetail.cpp:168-182](), [Recast/Source/RecastMeshDetail.cpp:184-199](), [Recast/Source/RecastMeshDetail.cpp:627-635]()

## Triangulation Algorithms

Two triangulation methods are available depending on polygon complexity:

### Delaunay Triangulation

The `delaunayHull` function [Recast/Source/RecastMeshDetail.cpp:458-532]() implements an incremental Delaunay triangulation:

**Algorithm Steps**:
1. Initialize edges from the hull (polygon boundary)
2. For each incomplete edge:
   - Find the point that forms the smallest circumcircle with the edge endpoints
   - Check circumcircle test using `circumCircle` [Recast/Source/RecastMeshDetail.cpp:66-93]()
   - Verify the new triangle doesn't intersect existing edges (`overlapEdges` [Recast/Source/RecastMeshDetail.cpp:347-360]())
   - Create triangle and add new edges
3. Continue until all edges are completed

**Edge Tracking**:
- Each edge stores: `[v0, v1, left_face, right_face]`
- `EV_UNDEF = -1`: Edge not yet in triangulation
- `EV_HULL = -2`: Edge is on the convex hull

This produces high-quality triangles with good aspect ratios, important for accurate height interpolation.

Sources: [Recast/Source/RecastMeshDetail.cpp:458-532](), [Recast/Source/RecastMeshDetail.cpp:66-93](), [Recast/Source/RecastMeshDetail.cpp:347-360]()

### Simple Triangulation

The `triangulateHull` function [Recast/Source/RecastMeshDetail.cpp:559-624]() uses a simpler ear-clipping approach for small or simple polygons:

**Algorithm Steps**:
1. Find the ear with shortest perimeter as starting point
2. Create first triangle from this ear
3. Iteratively extend triangulation by choosing shorter perimeter between left/right advancement
4. Continue until polygon is fully triangulated

This method is faster but may produce lower quality triangles for complex shapes. It's used when:
- The polygon extent is smaller than `sampleDist * 2` [Recast/Source/RecastMeshDetail.cpp:804-810]()
- As a fallback for simple cases

Sources: [Recast/Source/RecastMeshDetail.cpp:559-624](), [Recast/Source/RecastMeshDetail.cpp:804-810]()

### Boundary Edge Marking

The `setTriFlags` function [Recast/Source/RecastMeshDetail.cpp:653-669]() marks which triangle edges lie on the polygon boundary:

```
For each triangle edge:
  if edge connects two hull vertices in sequence:
    set DT_DETAIL_EDGE_BOUNDARY flag
```

This information is stored in the 4th byte of each triangle and used at runtime to:
- Prevent agents from crossing polygon boundaries inappropriately
- Optimize pathfinding by identifying transition edges

**Diagram: Triangle Flag Encoding**

```mermaid
graph LR
    subgraph "Triangle Data (4 bytes)"
        V0["Byte 0: vertex 0"]
        V1["Byte 1: vertex 1"]
        V2["Byte 2: vertex 2"]
        Flags["Byte 3: edge flags"]
    end
    
    subgraph "Edge Flags (byte 3)"
        E0["Bits 0-1: edge 0-1"]
        E1["Bits 2-3: edge 1-2"]
        E2["Bits 4-5: edge 2-0"]
    end
    
    V0 --> Flags
    V1 --> Flags
    V2 --> Flags
    Flags --> E0
    Flags --> E1
    Flags --> E2
    
    Note["DT_DETAIL_EDGE_BOUNDARY = 0x1"]
```

Sources: [Recast/Source/RecastMeshDetail.cpp:653-669]()

## Complete Build Process

The `rcBuildPolyMeshDetail` function [Recast/Source/RecastMeshDetail.cpp:1182-1398]() orchestrates the entire detail mesh generation:

**Diagram: rcBuildPolyMeshDetail Flow**

```mermaid
graph TB
    Init["Initialize<br/>rcPolyMeshDetail"]
    
    subgraph "For Each Polygon"
        GetBounds["Calculate bounds<br/>in heightfield"]
        GetHeightData["getHeightData<br/>Extract height patch"]
        BuildDetail["buildPolyDetail<br/>Tessellate and triangulate"]
        Transform["Transform vertices<br/>to world space"]
        Store["Store in dmesh.verts/tris"]
    end
    
    Resize["Resize arrays<br/>if needed"]
    Return["Return detail mesh"]
    
    Init --> GetBounds
    GetBounds --> GetHeightData
    GetHeightData --> BuildDetail
    BuildDetail --> Transform
    Transform --> Store
    Store --> Resize
    Resize --> Return
    
    Resize -.->|More polygons| GetBounds
```

Sources: [Recast/Source/RecastMeshDetail.cpp:1182-1398]()

### Processing Loop

For each polygon in the input mesh [Recast/Source/RecastMeshDetail.cpp:1288-1395]():

1. **Bounds Calculation**: Find polygon bounding box in heightfield space [Recast/Source/RecastMeshDetail.cpp:1223-1251]()

2. **Height Patch**: Extract height data for the polygon region [Recast/Source/RecastMeshDetail.cpp:1305-1309]()

3. **Detail Generation**: Call `buildPolyDetail` with the polygon vertices and height patch [Recast/Source/RecastMeshDetail.cpp:1313-1320]()

4. **World Space Transform**: Convert vertices from heightfield space to world coordinates [Recast/Source/RecastMeshDetail.cpp:1323-1335]()

5. **Storage**: Append vertices and triangles to the output arrays [Recast/Source/RecastMeshDetail.cpp:1340-1394]()

6. **Dynamic Allocation**: Arrays are resized as needed with 256-element increments [Recast/Source/RecastMeshDetail.cpp:1346-1361](), [Recast/Source/RecastMeshDetail.cpp:1371-1384]()

**Memory Management**:
- Initial capacity estimated from polygon count: `vcap = nPolyVerts + nPolyVerts/2`, `tcap = vcap*2`
- Arrays grow dynamically to accommodate all detail geometry
- Temporary buffers use `RC_ALLOC_TEMP`, output uses `RC_ALLOC_PERM`

Sources: [Recast/Source/RecastMeshDetail.cpp:1288-1395](), [Recast/Source/RecastMeshDetail.cpp:1223-1251](), [Recast/Source/RecastMeshDetail.cpp:1270-1286]()

## Merging Detail Meshes

The `rcMergePolyMeshDetails` function [Recast/Source/RecastMeshDetail.cpp:1401-1475]() combines multiple detail meshes (e.g., from tiled generation) into a single mesh:

**Process**:
1. Calculate total vertex and triangle counts across all input meshes
2. Allocate output arrays
3. For each input mesh:
   - Copy vertices to output, updating base indices in mesh descriptors
   - Copy triangles to output
   - Update submesh descriptors with new base indices

The function maintains the submesh organization, where each submesh corresponds to one polygon from the original coarse mesh.

Sources: [Recast/Source/RecastMeshDetail.cpp:1401-1475]()

## Configuration Parameters

| Parameter | Type | Description | Impact |
|-----------|------|-------------|---------|
| `sampleDist` | float | Spacing between edge and interior samples (world units) | Controls detail density; smaller = more vertices |
| `sampleMaxError` | float | Maximum height deviation allowed (world units) | Controls accuracy; smaller = more vertices added |
| `heightSearchRadius` | int | Radius for height search in cells | Derived from `mesh.maxEdgeError`, typically 1-3 |

**Typical Values**:
- `sampleDist`: 0.0 (disabled) or 6.0 - 10.0 for moderate detail
- `sampleMaxError`: 1.0 - 3.0 world units
- Setting `sampleDist = 0` disables edge tessellation and interior sampling

Sources: [Recast/Source/RecastMeshDetail.cpp:1182-1198]()

## Performance Characteristics

**Time Complexity**:
- Per polygon: O(n log n) where n is the number of detail vertices
- Dominated by Delaunay triangulation and interior point insertion
- Height sampling is relatively fast due to BFS caching

**Memory**:
- Temporary: O(maxVerts) per polygon (height patch, edge samples, triangulation buffers)
- Output: Proportional to detail vertex count, typically 5-20x the coarse vertex count

**Optimization Strategies**:
1. Increase `sampleDist` to reduce vertex count
2. Increase `sampleMaxError` for faster generation with less accuracy
3. Use `triangulateHull` for simple polygons (automatically chosen for small extents)
4. Pre-allocate with appropriate capacity estimates

Sources: [Recast/Source/RecastMeshDetail.cpp:1270-1286](), [Recast/Source/RecastMeshDetail.cpp:677-678]()

---

# Page: Detour: Pathfinding and Navigation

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

# Page: Navigation Mesh Structure

# Navigation Mesh Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Detour/Include/DetourNavMesh.h
- Detour/Source/DetourNavMesh.cpp

</details>



## Purpose and Scope

This document describes the runtime structure of the navigation mesh as implemented in the `dtNavMesh` class and its associated data structures. It covers the tile-based organization, polygon representation, connectivity system, and spatial indexing mechanisms that enable efficient pathfinding and spatial queries at runtime.

For information about generating navigation mesh data from input geometry, see [Recast: Navigation Mesh Generation](#2). For information about pathfinding algorithms and query operations on the navigation mesh, see [Pathfinding and Query Operations](#3.2). For information about converting Recast output to the Detour runtime format, see [Navigation Mesh Building](#3.3).

## Core Data Structures

The navigation mesh consists of several interconnected data structures that work together to provide efficient spatial queries and pathfinding.

### dtNavMesh: The Navigation Mesh Container

The `dtNavMesh` class is the top-level container for navigation mesh data. It manages a collection of tiles organized in a spatial grid and provides methods for adding, removing, and querying tiles.

```mermaid
graph TB
    NavMesh["dtNavMesh"]
    Params["dtNavMeshParams<br/>Configuration"]
    TileArray["m_tiles[]<br/>Tile Storage"]
    PosLookup["m_posLookup[]<br/>Spatial Hash Table"]
    FreeList["m_nextFree<br/>Free Tile List"]
    
    NavMesh --> Params
    NavMesh --> TileArray
    NavMesh --> PosLookup
    NavMesh --> FreeList
    
    Params --> Origin["orig[3]<br/>World Origin"]
    Params --> TileSize["tileWidth/tileHeight<br/>Tile Dimensions"]
    Params --> MaxTiles["maxTiles<br/>Capacity"]
    Params --> MaxPolys["maxPolys<br/>Per-Tile Capacity"]
```

**Sources:** [Detour/Include/DetourNavMesh.h:327-334](), [Detour/Include/DetourNavMesh.h:338-677](), [Detour/Source/DetourNavMesh.cpp:188-207]()

Key member variables in `dtNavMesh`:

| Member | Type | Purpose |
|--------|------|---------|
| `m_params` | `dtNavMeshParams` | Initialization parameters including world origin and tile dimensions |
| `m_tiles` | `dtMeshTile*` | Array of all tile slots |
| `m_posLookup` | `dtMeshTile**` | Hash table for spatial tile lookup by grid coordinates |
| `m_nextFree` | `dtMeshTile*` | Head of the free tile linked list |
| `m_maxTiles` | `int` | Maximum number of tiles the mesh can hold |
| `m_tileWidth`, `m_tileHeight` | `float` | Dimensions of each tile in world units |
| `m_tileLutSize`, `m_tileLutMask` | `int` | Size and mask for the hash table |

**Sources:** [Detour/Include/DetourNavMesh.h:659-674]()

### dtMeshTile: Individual Tile Data

Each tile contains a complete navigation mesh segment with its own polygons, vertices, links, and spatial index. Tiles are stored in a flat array but can be dynamically added and removed.

```mermaid
graph TB
    Tile["dtMeshTile"]
    Header["header*<br/>dtMeshHeader"]
    Polys["polys*<br/>dtPoly[]"]
    Verts["verts*<br/>float[]"]
    Links["links*<br/>dtLink[]"]
    DetailMeshes["detailMeshes*<br/>dtPolyDetail[]"]
    DetailVerts["detailVerts*<br/>float[]"]
    DetailTris["detailTris*<br/>unsigned char[]"]
    BVTree["bvTree*<br/>dtBVNode[]"]
    OffMesh["offMeshCons*<br/>dtOffMeshConnection[]"]
    
    Tile --> Header
    Tile --> Polys
    Tile --> Verts
    Tile --> Links
    Tile --> DetailMeshes
    Tile --> DetailVerts
    Tile --> DetailTris
    Tile --> BVTree
    Tile --> OffMesh
    
    Header --> GridPos["x, y, layer<br/>Grid Position"]
    Header --> Counts["polyCount, vertCount<br/>Element Counts"]
    Header --> Bounds["bmin[3], bmax[3]<br/>AABB"]
```

**Sources:** [Detour/Include/DetourNavMesh.h:281-312](), [Detour/Include/DetourNavMesh.h:249-277]()

The tile structure includes:

| Member | Type | Purpose |
|--------|------|---------|
| `header` | `dtMeshHeader*` | Tile metadata including grid position, bounds, and counts |
| `polys` | `dtPoly*` | Array of navigation polygons |
| `verts` | `float*` | Vertex coordinates (x, y, z) for all polygons |
| `links` | `dtLink*` | Connectivity links between polygons |
| `detailMeshes` | `dtPolyDetail*` | Detail mesh descriptors for height queries |
| `detailVerts` | `float*` | Additional vertices for detail triangles |
| `detailTris` | `unsigned char*` | Detail triangle indices |
| `bvTree` | `dtBVNode*` | Bounding volume hierarchy for spatial queries |
| `offMeshCons` | `dtOffMeshConnection*` | Off-mesh connection data |
| `salt` | `unsigned int` | Version counter for detecting stale references |
| `linksFreeList` | `unsigned int` | Head of free link list |
| `data` | `unsigned char*` | Raw tile data blob |

**Sources:** [Detour/Include/DetourNavMesh.h:281-312]()

### dtPoly: Polygon Representation

Polygons are the fundamental walkable units in the navigation mesh. Each polygon has up to 6 vertices and stores connectivity information for its edges.

```mermaid
graph LR
    Poly["dtPoly"]
    Verts["verts[6]<br/>Vertex Indices"]
    Neis["neis[6]<br/>Neighbor Data"]
    FirstLink["firstLink<br/>Link List Head"]
    Flags["flags<br/>User Flags"]
    AreaType["areaAndtype<br/>Area ID + Type"]
    
    Poly --> Verts
    Poly --> Neis
    Poly --> FirstLink
    Poly --> Flags
    Poly --> AreaType
    
    Neis --> Internal["Internal: Poly Index"]
    Neis --> External["External: DT_EXT_LINK | Side"]
```

**Sources:** [Detour/Include/DetourNavMesh.h:155-188]()

Key fields:

| Field | Type | Purpose |
|-------|------|---------|
| `verts[DT_VERTS_PER_POLYGON]` | `unsigned short` | Indices into the tile's vertex array |
| `neis[DT_VERTS_PER_POLYGON]` | `unsigned short` | Neighbor information per edge (internal poly index or external link marker) |
| `firstLink` | `unsigned int` | Index of first link in the tile's link array (or `DT_NULL_LINK`) |
| `flags` | `unsigned short` | User-defined flags for traversal filtering |
| `vertCount` | `unsigned char` | Number of vertices (3-6) |
| `areaAndtype` | `unsigned char` | Packed area ID (6 bits) and polygon type (2 bits) |

**Sources:** [Detour/Include/DetourNavMesh.h:155-188]()

The `neis` array encodes neighbor relationships:
- **Internal edge**: Contains the neighboring polygon index within the same tile (1-based, 0 means no neighbor)
- **External edge**: Has `DT_EXT_LINK` bit set plus the side direction (0-7)

**Sources:** [Detour/Include/DetourNavMesh.h:726-743](), [Detour/Source/DetourNavMesh.cpp:407-412]()

## Tile-Based Organization

The navigation mesh is divided into tiles arranged in a regular 2D grid. This tiled structure enables streaming, dynamic updates, and efficient spatial partitioning.

### Tile Grid Coordinate System

```mermaid
graph TB
    WorldPos["World Position<br/>(x, y, z)"]
    TileCoords["Tile Coordinates<br/>(tx, ty)"]
    TileRef["Tile Reference<br/>dtTileRef"]
    
    WorldPos -->|"calcTileLoc()"| TileCoords
    TileCoords -->|"getTileAt(tx, ty, layer)"| TileRef
    
    Formula["tx = floor((x - orig[0]) / tileWidth)<br/>ty = floor((z - orig[2]) / tileHeight)"]
    
    WorldPos -.-> Formula
    Formula -.-> TileCoords
```

**Sources:** [Detour/Source/DetourNavMesh.cpp:1195-1199](), [Detour/Include/DetourNavMesh.h:388]()

The tile grid system:
- **Origin**: The navigation mesh has a world-space origin (`m_orig`) defined in `dtNavMeshParams`
- **Tile dimensions**: Each tile covers `tileWidth` × `tileHeight` world units
- **Grid coordinates**: Tiles are identified by integer `(x, y, layer)` coordinates
- **Layers**: Multiple tiles can exist at the same `(x, y)` location in different layers for multi-level environments

**Sources:** [Detour/Include/DetourNavMesh.h:327-334](), [Detour/Source/DetourNavMesh.cpp:224-269]()

### Tile Hash Lookup

Tiles are stored in both a flat array and a spatial hash table for efficient access.

```mermaid
graph TB
    subgraph "Tile Storage"
        TileArray["m_tiles[maxTiles]<br/>Flat Array"]
        HashTable["m_posLookup[lutSize]<br/>Hash Buckets"]
    end
    
    subgraph "Lookup Process"
        Coords["(x, y)"]
        Hash["computeTileHash(x, y, mask)"]
        Bucket["Hash Bucket"]
        Chain["Linked List"]
        Result["dtMeshTile*"]
    end
    
    Coords --> Hash
    Hash --> Bucket
    HashTable --> Bucket
    Bucket --> Chain
    Chain --> Result
    TileArray --> Result
    
    HashFunc["hash = (h1 * x + h2 * y) & mask"]
    Hash -.-> HashFunc
```

**Sources:** [Detour/Source/DetourNavMesh.cpp:114-120](), [Detour/Source/DetourNavMesh.cpp:1061-1078]()

The hash table mechanism:
- **Hash function**: `computeTileHash(x, y, mask)` combines x and y coordinates using multiplicative hashing
- **Collision resolution**: Tiles at the same hash bucket are chained together using the `next` pointer in `dtMeshTile`
- **Lookup**: `getTileAt(x, y, layer)` hashes the coordinates and traverses the chain to find the matching tile
- **Size**: Hash table size is a power of two (typically `maxTiles/4`) to ensure fast modulo operations

**Sources:** [Detour/Source/DetourNavMesh.cpp:114-120](), [Detour/Source/DetourNavMesh.cpp:231-235](), [Detour/Source/DetourNavMesh.cpp:1061-1078]()

### Tile Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Free: init()
    Free --> Allocated: addTile()
    Allocated --> Active: Link to neighbors
    Active --> Allocated: Unlink from neighbors
    Allocated --> Free: removeTile()
    Free --> [*]
    
    note right of Free
        In m_nextFree list
        salt value preserved
    end note
    
    note right of Active
        In m_posLookup hash
        Links connected
        Available for queries
    end note
```

**Sources:** [Detour/Source/DetourNavMesh.cpp:912-1059](), [Detour/Source/DetourNavMesh.cpp:1244-1337]()

Tile lifecycle stages:
1. **Initialization**: All tile slots are added to the free list with salt=1
2. **Addition**: `addTile()` allocates a tile from the free list, patches pointers, and connects links
3. **Active use**: Tile is accessible via hash lookup and connected to neighbors
4. **Removal**: `removeTile()` disconnects links, removes from hash table, increments salt, returns to free list

**Sources:** [Detour/Source/DetourNavMesh.cpp:224-269](), [Detour/Source/DetourNavMesh.cpp:912-1059](), [Detour/Source/DetourNavMesh.cpp:1244-1337]()

## Polygon References

Polygon references (`dtPolyRef`) are unique identifiers that encode the tile index, polygon index, and a salt value to detect stale references.

### Reference Encoding

```mermaid
graph LR
    subgraph "32-bit dtPolyRef (default)"
        Salt32["Salt Bits<br/>(typically 10-21)"]
        Tile32["Tile Bits<br/>(variable)"]
        Poly32["Poly Bits<br/>(variable)"]
    end
    
    subgraph "64-bit dtPolyRef (optional)"
        Salt64["Salt: 16 bits"]
        Tile64["Tile: 28 bits"]
        Poly64["Poly: 20 bits"]
    end
    
    Encoding["salt << (tBits+pBits) |<br/>tileIdx << pBits |<br/>polyIdx"]
    
    Salt32 --> Encoding
    Tile32 --> Encoding
    Poly32 --> Encoding
```

**Sources:** [Detour/Include/DetourNavMesh.h:25-57](), [Detour/Include/DetourNavMesh.h:529-562]()

The encoding scheme:

| Configuration | Salt Bits | Tile Bits | Poly Bits | Total |
|---------------|-----------|-----------|-----------|-------|
| 32-bit (default) | Dynamic (10-21) | Based on maxTiles | Based on maxPolys | 32 bits |
| 64-bit (DT_POLYREF64) | 16 | 28 | 20 | 64 bits |

**Sources:** [Detour/Include/DetourNavMesh.h:42-49](), [Detour/Source/DetourNavMesh.cpp:254-266]()

Functions for encoding/decoding:

```mermaid
graph TB
    EncDec["Encoding/Decoding"]
    
    Encode["encodePolyId(salt, tileIdx, polyIdx)<br/>→ dtPolyRef"]
    Decode["decodePolyId(ref, &salt, &tileIdx, &polyIdx)<br/>← dtPolyRef"]
    DecodeSalt["decodePolyIdSalt(ref) → salt"]
    DecodeTile["decodePolyIdTile(ref) → tileIdx"]
    DecodePoly["decodePolyIdPoly(ref) → polyIdx"]
    
    EncDec --> Encode
    EncDec --> Decode
    EncDec --> DecodeSalt
    EncDec --> DecodeTile
    EncDec --> DecodePoly
```

**Sources:** [Detour/Include/DetourNavMesh.h:529-607]()

### Salt Values for Reference Invalidation

The salt value is a version counter that detects stale references when tiles are removed and re-added:

- **Initial value**: Each tile starts with `salt = 1`
- **Increment on removal**: When a tile is removed, its salt is incremented
- **Salt wraparound**: Salt wraps around at the maximum value (never 0)
- **Reference validation**: `isValidPolyRef()` checks if the reference's salt matches the tile's current salt

**Sources:** [Detour/Source/DetourNavMesh.cpp:246-251](), [Detour/Source/DetourNavMesh.cpp:1323-1330](), [Detour/Source/DetourNavMesh.cpp:1227-1236]()

### Base References

Each tile has a base reference that can be combined with polygon indices to form full polygon references:

```cpp
dtPolyRef base = navmesh->getPolyRefBase(tile);
dtPolyRef polyRef = base | (dtPolyRef)polyIndex;
```

**Sources:** [Detour/Include/DetourNavMesh.h:1346-1365](), [Detour/Source/DetourNavMesh.cpp:1360-1365]()

## Connectivity System

Polygons are connected through a link system that enables graph traversal for pathfinding. Links are stored in a shared pool per tile and organized into per-polygon linked lists.

### Link Structure

```mermaid
graph TB
    subgraph "dtLink Structure"
        LinkRef["ref<br/>dtPolyRef to neighbor"]
        LinkEdge["edge<br/>Edge index (0-5)"]
        LinkSide["side<br/>Direction (0-7 or 0xff)"]
        LinkBmin["bmin<br/>Portal start (0-255)"]
        LinkBmax["bmax<br/>Portal end (0-255)"]
        LinkNext["next<br/>Next link index"]
    end
    
    subgraph "Link Types"
        Internal["Internal Link<br/>Same tile<br/>side = 0xff"]
        External["External Link<br/>Neighbor tile<br/>side = 0-7"]
        OffMesh["Off-Mesh Link<br/>Jump connection<br/>edge = 0xff"]
    end
    
    LinkSide -.-> Internal
    LinkSide -.-> External
    LinkEdge -.-> OffMesh
```

**Sources:** [Detour/Include/DetourNavMesh.h:202-210]()

Key `dtLink` fields:

| Field | Type | Purpose |
|-------|------|---------|
| `ref` | `dtPolyRef` | Reference to the connected polygon |
| `edge` | `unsigned char` | Which edge of the source polygon this link is for (0-5, or 0xff for off-mesh) |
| `side` | `unsigned char` | Tile edge direction (0-7) or 0xff for internal/off-mesh |
| `bmin`, `bmax` | `unsigned char` | Portal extent along the edge (0-255 normalized) |
| `next` | `unsigned int` | Index of next link in the polygon's link list |

**Sources:** [Detour/Include/DetourNavMesh.h:202-210]()

### Internal Links

Internal links connect polygons within the same tile:

```mermaid
graph LR
    subgraph "Tile"
        P1["Polygon 1<br/>firstLink = L1"]
        P2["Polygon 2<br/>firstLink = L2"]
        P3["Polygon 3"]
        
        L1["Link: edge=0<br/>ref=base|2<br/>side=0xff<br/>next=NULL"]
        L2["Link: edge=1<br/>ref=base|1<br/>side=0xff<br/>next=NULL"]
    end
    
    P1 --> L1
    L1 -.-> P2
    P2 --> L2
    L2 -.-> P1
```

**Sources:** [Detour/Source/DetourNavMesh.cpp:528-563]()

Internal link creation:
- Built during tile initialization by `connectIntLinks()`
- Created for each edge where `neis[j]` contains a neighbor polygon index (not 0 and not `DT_EXT_LINK`)
- The link's `ref` is computed as `base | (poly->neis[j] - 1)` (neis stores 1-based indices)
- The `side` is set to 0xff to indicate an internal link
- Portal extents (`bmin`, `bmax`) are set to 0 (unused for internal links)

**Sources:** [Detour/Source/DetourNavMesh.cpp:528-563]()

### External Links

External links connect polygons across tile boundaries:

```mermaid
graph TB
    subgraph "Tile A (0,0)"
        PA["Polygon in Tile A<br/>Edge marked DT_EXT_LINK | SIDE_EAST"]
        LA["Link: ref → PB<br/>side = 0 (East)<br/>bmin/bmax = portal"]
    end
    
    subgraph "Tile B (1,0)"
        PB["Polygon in Tile B<br/>Edge marked DT_EXT_LINK | SIDE_WEST"]
        LB["Link: ref → PA<br/>side = 4 (West)<br/>bmin/bmax = portal"]
    end
    
    PA --> LA
    LA -.->|"Connects East"| PB
    PB --> LB
    LB -.->|"Connects West"| PA
    
    Sides["Side Encoding:<br/>0=+X, 2=+Z, 4=-X, 6=-Z<br/>1,3,5,7 = diagonals"]
```

**Sources:** [Detour/Source/DetourNavMesh.cpp:391-456](), [Detour/Source/DetourNavMesh.cpp:304-355]()

External link creation:
- Built when tiles are added or when neighbors are connected
- `connectExtLinks()` finds matching edges on adjacent tiles
- `findConnectingPolys()` locates overlapping portal segments between tiles
- Portal extents are compressed to byte values (0-255) representing the portion of the edge that connects
- Links are bidirectional: both tiles get a link to each other

**Sources:** [Detour/Source/DetourNavMesh.cpp:391-456](), [Detour/Source/DetourNavMesh.cpp:304-355](), [Detour/Source/DetourNavMesh.cpp:31-65]()

Side encoding (8 directions):

| Value | Direction | Neighbor Offset |
|-------|-----------|-----------------|
| 0 | +X (East) | (x+1, y) |
| 1 | +X+Z (Northeast) | (x+1, y+1) |
| 2 | +Z (North) | (x, y+1) |
| 3 | -X+Z (Northwest) | (x-1, y+1) |
| 4 | -X (West) | (x-1, y) |
| 5 | -X-Z (Southwest) | (x-1, y-1) |
| 6 | -Z (South) | (x, y-1) |
| 7 | +X-Z (Southeast) | (x+1, y-1) |

**Sources:** [Detour/Source/DetourNavMesh.cpp:1080-1096]()

### Off-Mesh Connection Links

Off-mesh connections are special links that enable traversal between non-adjacent locations:

```mermaid
graph TB
    subgraph "Off-Mesh Connection"
        OMPoly["Off-Mesh Polygon<br/>(2 vertices)<br/>type = OFFMESH_CONNECTION"]
        OMCon["dtOffMeshConnection<br/>pos[6] = start + end<br/>rad, flags, userId"]
        
        StartLink["Link from Start Poly<br/>edge = 0<br/>ref → OM Poly"]
        EndLink["Link from OM Poly<br/>edge = 1<br/>ref → End Poly"]
        BiDirLink["Bidirectional Link<br/>(optional)<br/>End → Start"]
    end
    
    StartPoly["Landing Polygon<br/>(start)"]
    EndPoly["Landing Polygon<br/>(end)"]
    
    StartPoly --> StartLink
    StartLink --> OMPoly
    OMPoly --> EndLink
    EndLink --> EndPoly
    EndPoly -.->|"if BIDIR"| BiDirLink
    BiDirLink -.-> OMPoly
    
    OMPoly --> OMCon
```

**Sources:** [Detour/Include/DetourNavMesh.h:224-245](), [Detour/Source/DetourNavMesh.cpp:565-621](), [Detour/Source/DetourNavMesh.cpp:458-526]()

Off-mesh connection linking:
- Off-mesh connections are stored as special polygons with `type = DT_POLYTYPE_OFFMESH_CONNECTION`
- Each connection has 2 vertices: start and end positions
- `baseOffMeshLinks()` connects the start vertex to a nearby landing polygon in the mesh
- `connectExtOffMeshLinks()` connects the end vertex to a landing polygon (potentially in a different tile)
- If `DT_OFFMESH_CON_BIDIR` flag is set, a reverse link is also created
- Links use `edge = 0xff` to indicate they are off-mesh connections

**Sources:** [Detour/Source/DetourNavMesh.cpp:565-621](), [Detour/Source/DetourNavMesh.cpp:458-526]()

### Link Memory Management

Links are allocated from a per-tile pool using a free list:

```mermaid
graph TB
    Tile["dtMeshTile"]
    LinksArray["links[]<br/>Link Pool"]
    FreeList["linksFreeList<br/>Free Link Index"]
    
    Tile --> LinksArray
    Tile --> FreeList
    
    subgraph "Free List Chain"
        Free1["Link[5]<br/>next = 8"]
        Free2["Link[8]<br/>next = 12"]
        Free3["Link[12]<br/>next = NULL"]
    end
    
    FreeList --> Free1
    Free1 --> Free2
    Free2 --> Free3
    
    Alloc["allocLink(tile)<br/>→ index"]
    Free["freeLink(tile, index)"]
    
    FreeList -.-> Alloc
    Alloc -.-> Free
    Free -.-> FreeList
```

**Sources:** [Detour/Source/DetourNavMesh.cpp:122-135](), [Detour/Source/DetourNavMesh.cpp:1006-1010]()

Link allocation process:
- Each tile has a fixed-size link array (`maxLinkCount` defined in tile header)
- Free links are chained together using the `next` field
- `allocLink()` removes the first free link from the list and returns its index
- `freeLink()` returns a link to the free list
- When a tile is initialized, all links are added to the free list in order

**Sources:** [Detour/Source/DetourNavMesh.cpp:122-135](), [Detour/Source/DetourNavMesh.cpp:1006-1010]()

## Spatial Indexing with BV-Trees

Each tile can optionally contain a bounding volume tree (BV-tree) for efficient spatial queries. The BV-tree is a binary tree of axis-aligned bounding boxes that accelerates polygon lookup.

### BV-Tree Node Structure

```mermaid
graph TB
    subgraph "dtBVNode"
        Bmin["bmin[3]<br/>Quantized Min Bounds<br/>(unsigned short)"]
        Bmax["bmax[3]<br/>Quantized Max Bounds<br/>(unsigned short)"]
        Index["i<br/>Poly Index or Escape"]
    end
    
    Leaf["Leaf Node<br/>i >= 0<br/>Contains polygon index"]
    Internal["Internal Node<br/>i < 0<br/>Abs(i) = escape offset"]
    
    Index --> Leaf
    Index --> Internal
```

**Sources:** [Detour/Include/DetourNavMesh.h:215-220]()

The `dtBVNode` structure:

| Field | Type | Purpose |
|-------|------|---------|
| `bmin[3]` | `unsigned short` | Minimum bounds (quantized x, y, z) |
| `bmax[3]` | `unsigned short` | Maximum bounds (quantized x, y, z) |
| `i` | `int` | Polygon index (if >= 0) or escape index (if < 0) |

**Sources:** [Detour/Include/DetourNavMesh.h:215-220]()

### BV-Tree Traversal

The BV-tree enables efficient spatial queries by pruning branches that don't overlap the query region:

```mermaid
graph TB
    Start["Start at root node"]
    CheckOverlap{"Query overlaps<br/>node bounds?"}
    IsLeaf{"Is leaf node?<br/>(i >= 0)"}
    AddPoly["Add polygon i<br/>to results"]
    NextNode["node++"]
    EscapeNode["node += abs(i)"]
    Done{"node < end?"}
    
    Start --> CheckOverlap
    CheckOverlap -->|"Yes"| IsLeaf
    CheckOverlap -->|"No"| EscapeNode
    IsLeaf -->|"Yes"| AddPoly
    IsLeaf -->|"No"| NextNode
    AddPoly --> NextNode
    NextNode --> Done
    EscapeNode --> Done
    Done -->|"Yes"| CheckOverlap
    Done -->|"No"| End["Return results"]
```

**Sources:** [Detour/Source/DetourNavMesh.cpp:812-863]()

Key traversal features:
- **Linear storage**: Tree nodes are stored in a flat array in depth-first order
- **Implicit tree structure**: Left child is always at `node + 1`, right child uses escape index
- **Escape mechanism**: If a node doesn't overlap, skip its entire subtree by jumping forward
- **Quantized bounds**: Bounds are stored as 16-bit integers to reduce memory (dequantized using `bvQuantFactor`)
- **Query function**: `queryPolygonsInTile()` returns all polygons whose bounds overlap a query box

**Sources:** [Detour/Source/DetourNavMesh.cpp:812-894](), [Detour/Include/DetourNavMesh.h:745-760]()

### Quantization

BV-tree bounds are quantized to reduce memory footprint:

```cpp
// World space to quantized
quantized = (unsigned short)(bvQuantFactor * (worldCoord - tileMin))

// Quantized to world space  
worldCoord = tileMin + quantized / bvQuantFactor
```

The `bvQuantFactor` is stored in the tile header and is calculated during mesh building to map the tile's bounding box to the 16-bit range.

**Sources:** [Detour/Include/DetourNavMesh.h:275-276](), [Detour/Include/DetourNavMesh.h:745-760](), [Detour/Source/DetourNavMesh.cpp:823-838]()

## Detail Meshes

Detail meshes provide accurate height information for points on the navigation mesh surface. Each navigation polygon has an associated detail mesh consisting of triangles that capture the original geometry's height variation.

### Detail Mesh Structure

```mermaid
graph TB
    subgraph "dtPolyDetail"
        VertBase["vertBase<br/>Index into detailVerts"]
        TriBase["triBase<br/>Index into detailTris"]
        VertCount["vertCount<br/>Additional vertices"]
        TriCount["triCount<br/>Number of triangles"]
    end
    
    subgraph "Detail Vertices"
        SharedVerts["Shared with dtPoly<br/>verts[0..vertCount-1]"]
        ExtraVerts["Additional vertices<br/>detailVerts[vertBase..<br/>vertBase+vertCount]"]
    end
    
    subgraph "Detail Triangles"
        TriIndices["detailTris[triBase*4..<br/>triBase*4 + triCount*4]<br/>(v0, v1, v2, flags)"]
    end
    
    VertBase --> ExtraVerts
    TriBase --> TriIndices
    
    SharedVerts --> TriIndices
    ExtraVerts --> TriIndices
```

**Sources:** [Detour/Include/DetourNavMesh.h:191-197](), [Detour/Include/DetourNavMesh.h:770-771]()

The detail mesh system:
- **Per-polygon detail**: Each polygon has a corresponding `dtPolyDetail` descriptor
- **Shared vertices**: Detail triangles reference both the polygon's main vertices and additional detail vertices
- **Vertex indexing**: If triangle vertex index < `poly->vertCount`, use `tile->verts[poly->verts[i]]`; otherwise use `tile->detailVerts[pd->vertBase + (i - poly->vertCount)]`
- **Triangle storage**: Each triangle is 4 bytes: 3 vertex indices + 1 flags byte
- **Edge flags**: The flags byte encodes which triangle edges are on the polygon boundary

**Sources:** [Detour/Include/DetourNavMesh.h:191-197](), [Detour/Source/DetourNavMesh.cpp:681-730]()

### Height Queries

The detail mesh enables precise height queries:

```mermaid
graph TB
    Query["Query: (x, z) position"]
    CheckInPoly{"Point inside<br/>polygon bounds?"}
    IterateTris["Iterate detail triangles"]
    CheckInTri{"Point inside<br/>triangle?"}
    CalcHeight["Calculate height<br/>using triangle plane"]
    Return["Return height"]
    Fallback["Find closest edge<br/>and use its height"]
    
    Query --> CheckInPoly
    CheckInPoly -->|"No"| Fallback
    CheckInPoly -->|"Yes"| IterateTris
    IterateTris --> CheckInTri
    CheckInTri -->|"Yes"| CalcHeight
    CheckInTri -->|"No"| IterateTris
    CalcHeight --> Return
    Fallback --> Return
```

**Sources:** [Detour/Source/DetourNavMesh.cpp:681-730](), [Detour/Source/DetourNavMesh.cpp:732-762]()

Height query process (`getPolyHeight()`):
1. Check if the query point is inside the polygon's 2D bounds
2. Iterate through the polygon's detail triangles
3. For each triangle, check if the query point is inside (2D test)
4. If inside, calculate the height using the triangle's plane equation
5. If no triangle contains the point (edge case), find the closest point on the polygon boundary

**Sources:** [Detour/Source/DetourNavMesh.cpp:681-730]()

### Boundary Edge Flags

Detail triangle edges are flagged to indicate polygon boundaries:

```cpp
// Get flags for edge between vertices j and k
int flags = dtGetDetailTriEdgeFlags(triFlags, edgeIndex);
if (flags & DT_DETAIL_EDGE_BOUNDARY) {
    // This edge is on the polygon boundary
}
```

Edge flags are stored in the triangle's flags byte, with 2 bits per edge (3 edges × 2 bits = 6 bits used).

**Sources:** [Detour/Include/DetourNavMesh.h:133-136](), [Detour/Include/DetourNavMesh.h:314-321](), [Detour/Source/DetourNavMesh.cpp:639-643]()

## Off-Mesh Connections

Off-mesh connections provide a mechanism for defining custom traversable links between locations that may not be directly connected by the navigation mesh surface, such as ladders, jump pads, or teleporters.

### Off-Mesh Connection Structure

```mermaid
graph LR
    subgraph "dtOffMeshConnection"
        Pos["pos[6]<br/>Start (x,y,z) + End (x,y,z)"]
        Rad["rad<br/>Connection radius"]
        Poly["poly<br/>Index of polygon"]
        Flags["flags<br/>BIDIR, etc."]
        Side["side<br/>Tile edge"]
        UserId["userId<br/>User data"]
    end
    
    subgraph "Associated Polygon"
        OMPoly["dtPoly<br/>type = OFFMESH_CONNECTION<br/>vertCount = 2"]
        Vert0["verts[0] → start pos"]
        Vert1["verts[1] → end pos"]
    end
    
    Poly --> OMPoly
    Pos --> Vert0
    Pos --> Vert1
```

**Sources:** [Detour/Include/DetourNavMesh.h:224-245]()

Off-mesh connection fields:

| Field | Type | Purpose |
|-------|------|---------|
| `pos[6]` | `float` | Start point (x, y, z) and end point (x, y, z) |
| `rad` | `float` | Search radius for snapping to the mesh |
| `poly` | `unsigned short` | Index of the associated off-mesh polygon in the tile |
| `flags` | `unsigned char` | Connection flags (e.g., `DT_OFFMESH_CON_BIDIR` for bidirectional) |
| `side` | `unsigned char` | Which tile edge the connection crosses (for external connections) |
| `userId` | `unsigned int` | User-defined identifier |

**Sources:** [Detour/Include/DetourNavMesh.h:224-245]()

### Off-Mesh Connection Topology

```mermaid
graph TB
    subgraph "Tile A"
        StartArea["Landing Area<br/>(normal polygon)"]
        OMPolyA["Off-Mesh Polygon<br/>vert[0] snapped to landing<br/>vert[1] = end position"]
        LinkA1["Link: Landing → OM Poly"]
    end
    
    subgraph "Tile B (optional)"
        EndArea["Landing Area<br/>(normal polygon)"]
        LinkA2["Link: OM Poly → Landing"]
        LinkB["Link: Landing → OM Poly<br/>(if bidirectional)"]
    end
    
    StartArea --> LinkA1
    LinkA1 --> OMPolyA
    OMPolyA --> LinkA2
    LinkA2 --> EndArea
    EndArea -.->|"BIDIR"| LinkB
    LinkB -.-> OMPolyA
    
    Note["Off-mesh polygons are<br/>indexed starting at<br/>header->offMeshBase"]
```

**Sources:** [Detour/Source/DetourNavMesh.cpp:565-621](), [Detour/Source/DetourNavMesh.cpp:458-526]()

Connection setup:
- Off-mesh connections are defined at build time and stored in the tile data
- The start vertex is "snapped" to a nearby polygon during tile initialization
- The end vertex may be in a different tile (cross-tile connections)
- Each connection creates a special 2-vertex polygon of type `DT_POLYTYPE_OFFMESH_CONNECTION`
- The polygon index starts at `header->offMeshBase` (off-mesh polygons are stored after regular polygons)

**Sources:** [Detour/Include/DetourNavMesh.h:268](), [Detour/Source/DetourNavMesh.cpp:565-621]()

### Traversal Direction

Off-mesh connections can be traversed in a specific direction:

```mermaid
graph LR
    Prev["Previous Polygon<br/>(before connection)"]
    OM["Off-Mesh Polygon"]
    GetEndpoints["getOffMeshConnectionPolyEndPoints()"]
    Start["Start Position"]
    End["End Position"]
    
    Prev --> GetEndpoints
    OM --> GetEndpoints
    GetEndpoints --> Start
    GetEndpoints --> End
    
    Note["Direction determined by<br/>which link was used to<br/>enter the off-mesh poly"]
```

**Sources:** [Detour/Source/DetourNavMesh.cpp:1463-1503]()

The `getOffMeshConnectionPolyEndPoints()` function:
- Takes the previous polygon reference and the off-mesh polygon reference
- Examines the off-mesh polygon's links to determine entry direction
- Returns start and end positions in the correct order based on traversal direction
- Essential for correctly orienting the agent during off-mesh traversal

**Sources:** [Detour/Source/DetourNavMesh.cpp:1463-1503]()

---

**Sources:** [Detour/Include/DetourNavMesh.h](), [Detour/Source/DetourNavMesh.cpp]()

---

# Page: Pathfinding and Query Operations

# Pathfinding and Query Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Detour/Include/DetourNavMesh.h
- Detour/Include/DetourNavMeshQuery.h
- Detour/Include/DetourNode.h
- Detour/Source/DetourNavMesh.cpp
- Detour/Source/DetourNavMeshQuery.cpp
- Detour/Source/DetourNode.cpp

</details>



## Purpose and Scope

This document describes the runtime pathfinding and spatial query system provided by the Detour library. The `dtNavMeshQuery` class performs A* pathfinding, spatial queries, raycasts, and other navigation operations on navigation meshes created by Recast. For information about the navigation mesh structure itself, see [Navigation Mesh Structure](#3.1). For information about creating navigation mesh data, see [Navigation Mesh Building](#3.3).

**Sources:** [Detour/Include/DetourNavMeshQuery.h:162-524]()

---

## Core Query System Architecture

The `dtNavMeshQuery` class provides thread-local query operations on a `dtNavMesh` instance. Each query object maintains its own search state (node pools and open lists) to enable concurrent queries from multiple threads on the same navigation mesh.

### Query System Components

```mermaid
graph TB
    subgraph "Query Object (Thread-Local)"
        Query["dtNavMeshQuery<br/>Query Interface"]
        NodePool["dtNodePool<br/>Search Node Allocation"]
        TinyPool["dtNodePool (tiny)<br/>Small Queries"]
        OpenList["dtNodeQueue<br/>Priority Queue (Min-Heap)"]
        QueryData["dtQueryData<br/>Sliced Query State"]
    end
    
    subgraph "Navigation Mesh (Shared)"
        NavMesh["dtNavMesh<br/>Tile-based Structure"]
        Tiles["Mesh Tiles<br/>Polygons, Links"]
    end
    
    subgraph "Query Configuration"
        Filter["dtQueryFilter<br/>Traversal Rules"]
        AreaCosts["Area Costs [0-63]"]
        Flags["Include/Exclude Flags"]
    end
    
    Query --> NodePool
    Query --> TinyPool
    Query --> OpenList
    Query --> QueryData
    Query --> NavMesh
    Query --> Filter
    
    NavMesh --> Tiles
    Filter --> AreaCosts
    Filter --> Flags
    
    NodePool -.allocates.-> Nodes["dtNode<br/>Search State"]
    OpenList -.orders.-> Nodes
```

**Sources:** [Detour/Include/DetourNavMeshQuery.h:165-577](), [Detour/Source/DetourNavMeshQuery.cpp:143-224]()

### Initialization

The query object must be initialized with a navigation mesh and a maximum node count before use:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `dtNavMeshQuery::init()` | Initializes query with nav mesh reference | `maxNodes`: Maximum search nodes (limit: 0 < value ≤ 65535) |
| `m_nodePool` | Main node pool for A* searches | Allocated with `maxNodes` capacity |
| `m_tinyNodePool` | Small node pool for lightweight queries | Fixed 64-node capacity |
| `m_openList` | Priority queue for A* algorithm | Min-heap with `maxNodes` capacity |

The initialization creates persistent data structures that are reused across multiple queries. Node pools and the open list are cleared between queries but the memory is retained.

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:171-224]()

---

## Query Filtering System

The `dtQueryFilter` class controls polygon traversal during pathfinding and spatial queries through two mechanisms: flag-based filtering and per-area traversal costs.

### Filter Mechanics

```mermaid
graph LR
    subgraph "Polygon Evaluation"
        Poly["Polygon<br/>(flags, area)"]
        PassFilter["passFilter()<br/>Flag Check"]
        GetCost["getCost()<br/>Distance × Area Cost"]
    end
    
    subgraph "Filter Configuration"
        IncludeFlags["m_includeFlags<br/>Default: 0xFFFF"]
        ExcludeFlags["m_excludeFlags<br/>Default: 0x0000"]
        AreaCosts["m_areaCost[64]<br/>Default: 1.0 each"]
    end
    
    Poly --> PassFilter
    Poly --> GetCost
    
    PassFilter --> IncludeFlags
    PassFilter --> ExcludeFlags
    GetCost --> AreaCosts
    
    PassFilter -.returns.-> Traversable["bool: Can Traverse"]
    GetCost -.returns.-> Cost["float: Movement Cost"]
```

### Flag Filtering Logic

A polygon is traversable if:
- At least one of its flags matches `m_includeFlags` (bitwise AND is non-zero)
- None of its flags match `m_excludeFlags` (bitwise AND is zero)

```
bool passFilter(ref, tile, poly):
    return (poly->flags & m_includeFlags) != 0 && 
           (poly->flags & m_excludeFlags) == 0
```

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:63-101]()

### Cost Calculation

The default cost function calculates traversal cost as the Euclidean distance multiplied by the area's cost modifier:

```
float getCost(pa, pb, prevRef, prevTile, prevPoly, 
              curRef, curTile, curPoly, 
              nextRef, nextTile, nextPoly):
    return distance(pa, pb) × m_areaCost[curPoly->getArea()]
```

This allows defining "preferred" paths (area cost < 1.0) or "avoided" paths (area cost > 1.0). The area cost must remain ≥ 1.0 for A* to function correctly.

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:79-100]()

### Custom Filter Implementations

When `DT_VIRTUAL_QUERYFILTER` is defined, both `passFilter()` and `getCost()` become virtual functions that can be overridden. Custom implementations can implement arbitrarily complex traversal logic, such as dynamic obstacle avoidance or context-sensitive costs, but must ensure costs remain proportional to distance.

**Sources:** [Detour/Include/DetourNavMeshQuery.h:26-120](), [Detour/Source/DetourNavMeshQuery.cpp:71-101]()

---

## Search State Management

Pathfinding operations maintain search state using a node pool for allocation and a priority queue for ordering. Understanding these structures is essential for interpreting pathfinding behavior and performance characteristics.

### Node Structure and Lifecycle

The `dtNode` structure represents a polygon in the search space with associated search state:

| Field | Type | Purpose |
|-------|------|---------|
| `pos[3]` | `float` | Position within polygon (typically edge midpoint) |
| `cost` | `float` | Accumulated cost from start to this node |
| `total` | `float` | Total cost (cost + heuristic to goal) |
| `pidx` | `unsigned int : 24` | Index of parent node for path reconstruction |
| `state` | `unsigned int : 2` | Extra state information for tile boundary crossings |
| `flags` | `unsigned int : 3` | Node status: `DT_NODE_OPEN`, `DT_NODE_CLOSED` |
| `id` | `dtPolyRef` | Polygon reference this node represents |

**Sources:** [Detour/Include/DetourNode.h:36-45]()

### Node Pool Management

```mermaid
graph TB
    subgraph "dtNodePool Structure"
        Pool["Node Array<br/>dtNode m_nodes[maxNodes]"]
        Hash["Hash Table<br/>dtNodeIndex m_first[hashSize]"]
        Next["Linked Lists<br/>dtNodeIndex m_next[maxNodes]"]
    end
    
    subgraph "Node Lookup Process"
        PolyRef["dtPolyRef + state"]
        HashFunc["dtHashRef()<br/>Hash Function"]
        Bucket["Bucket Index"]
        Search["Linear Search<br/>in Bucket Chain"]
        Result["dtNode* or Allocate"]
    end
    
    PolyRef --> HashFunc
    HashFunc --> Bucket
    Bucket --> Hash
    Hash --> Search
    Next -.chains.-> Search
    Search --> Result
    Result -.new node.-> Pool
```

The node pool uses hash table chaining to provide O(1) average-case lookup for existing nodes and allocation of new nodes. Multiple nodes can exist for the same polygon with different `state` values to handle tile boundary crossings.

**Key Operations:**

| Operation | Complexity | Purpose |
|-----------|------------|---------|
| `getNode(id, state)` | O(1) average | Find existing node or allocate new |
| `findNode(id, state)` | O(1) average | Find existing node, don't allocate |
| `clear()` | O(hashSize) | Reset pool for new query |

**Sources:** [Detour/Include/DetourNode.h:49-106](), [Detour/Source/DetourNode.cpp:51-152]()

### Priority Queue (Open List)

The `dtNodeQueue` implements a binary min-heap that orders nodes by their `total` cost (f-score in A* terminology):

```mermaid
graph TB
    subgraph "dtNodeQueue Operations"
        Heap["Binary Min-Heap<br/>dtNode* m_heap[]"]
        
        Push["push(node)<br/>Insert at end,<br/>bubble up"]
        Pop["pop()<br/>Remove root,<br/>trickle down"]
        Modify["modify(node)<br/>Update position<br/>after cost change"]
        Top["top()<br/>Peek minimum"]
    end
    
    Heap --> Push
    Heap --> Pop
    Heap --> Modify
    Heap --> Top
    
    Push -.O log n.-> BubbleUp["bubbleUp()"]
    Pop -.O log n.-> TrickleDown["trickleDown()"]
    Modify -.O n + log n.-> BubbleUp
```

The heap maintains the invariant that parent nodes have lower or equal `total` costs than their children, ensuring `top()` always returns the most promising node in O(1) time.

**Sources:** [Detour/Include/DetourNode.h:108-165](), [Detour/Source/DetourNode.cpp:156-201]()

---

## A* Pathfinding Algorithm

The `findPath()` method implements the A* pathfinding algorithm with customizable costs through the query filter. The search expands nodes in order of estimated total path cost until the goal is reached or the node pool is exhausted.

### A* Algorithm Flow

```mermaid
graph TB
    Start["findPath(startRef, endRef,<br/>startPos, endPos, filter)"]
    Init["Initialize:<br/>- Clear node pool and open list<br/>- Create start node<br/>- Set cost=0, total=heuristic"]
    Loop{"Open list<br/>empty?"}
    
    Pop["Pop best node from open list<br/>(lowest total cost)"]
    Goal{"Node ID<br/>== endRef?"}
    GetNeighbors["Iterate polygon links<br/>Get neighbor polygons"]
    
    FilterCheck{"Filter passes<br/>neighbor?"}
    EdgeCost["Calculate edge midpoint<br/>Compute cost via filter->getCost()"]
    Heuristic["Add heuristic:<br/>distance to goal × 0.999"]
    
    NodeExists{"Neighbor node<br/>exists?"}
    BetterPath{"New total<br/>< old total?"}
    
    UpdateNode["Update node:<br/>- Set parent<br/>- Update cost, total<br/>- Modify in open list"]
    
    AddNode["Create new node:<br/>- Allocate from pool<br/>- Set cost, total<br/>- Add to open list"]
    
    TrackBest["Track best node<br/>closest to goal"]
    
    BuildPath["Build path from goal<br/>to start via parent links"]
    Return["Return path array"]
    
    Start --> Init
    Init --> Loop
    Loop -->|No| Pop
    Loop -->|Yes| BuildPath
    
    Pop --> Goal
    Goal -->|Yes| BuildPath
    Goal -->|No| GetNeighbors
    
    GetNeighbors --> FilterCheck
    FilterCheck -->|Fail| GetNeighbors
    FilterCheck -->|Pass| EdgeCost
    
    EdgeCost --> Heuristic
    Heuristic --> NodeExists
    
    NodeExists -->|Yes| BetterPath
    NodeExists -->|No| AddNode
    
    BetterPath -->|Yes| UpdateNode
    BetterPath -->|No| GetNeighbors
    
    UpdateNode --> TrackBest
    AddNode --> TrackBest
    TrackBest --> GetNeighbors
    
    GetNeighbors -.all neighbors.-> Loop
    
    BuildPath --> Return
```

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:973-1165]()

### Cost and Heuristic Calculation

The algorithm uses two cost components:

1. **Actual Cost (g-score):** Accumulated from start through `filter->getCost()` calls
   ```
   cost = parentNode->cost + getCost(parentPos, neighborPos, ..., curPoly, ...)
   ```

2. **Heuristic Cost (h-score):** Straight-line distance to goal, scaled by `H_SCALE = 0.999`
   ```
   heuristic = distance(neighborPos, endPos) × 0.999
   total = cost + heuristic
   ```

The heuristic scale factor (0.999) makes the heuristic slightly inadmissible, which trades theoretical optimality for practical performance by encouraging the search toward the goal.

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:103](), [Detour/Source/DetourNavMeshQuery.cpp:1088-1119]()

### Neighbor Expansion

For each polygon being expanded, the algorithm:

1. Iterates through the polygon's link list starting at `poly->firstLink`
2. Skips invalid neighbors and the parent polygon
3. Checks if the neighbor passes the query filter
4. Calculates the edge midpoint between polygons using `getEdgeMidPoint()`
5. Computes movement cost using `filter->getCost()`
6. Either creates a new node or updates an existing node if a better path is found

**Special handling for tile boundaries:** When crossing tile boundaries, nodes are created with different `state` values (derived from `link->side`) to distinguish multiple paths to the same polygon.

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:1050-1154]()

### Path Reconstruction

When the goal is reached (or node pool exhausted), the path is reconstructed by following parent links from the end node back to the start:

```mermaid
graph LR
    End["End Node<br/>(pidx → parent)"]
    N3["Node 3<br/>(pidx → parent)"]
    N2["Node 2<br/>(pidx → parent)"]
    N1["Node 1<br/>(pidx → parent)"]
    Start["Start Node<br/>(pidx = 0)"]
    
    End --> N3
    N3 --> N2
    N2 --> N1
    N1 --> Start
    
    Path["Path Array<br/>[startRef, ref1, ref2, ref3, endRef]"]
    
    End -.writes backward.-> Path
```

The `getPathToNode()` helper function walks the parent chain to determine path length, then writes polygon references into the output array in forward order.

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:1167-1205]()

### Partial Paths and Status Flags

If the goal is unreachable, the algorithm returns a partial path to the node closest to the goal:

| Status Flag | Meaning |
|-------------|---------|
| `DT_SUCCESS` | Path found to goal |
| `DT_PARTIAL_RESULT` | Path to closest reachable node |
| `DT_OUT_OF_NODES` | Node pool exhausted during search |
| `DT_BUFFER_TOO_SMALL` | Path buffer too small for complete path |

The algorithm tracks `lastBestNode` and `lastBestNodeCost` (heuristic distance to goal) throughout the search to identify the best partial result.

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:1015-1016](), [Detour/Source/DetourNavMeshQuery.cpp:1148-1163]()

---

## Sliced Pathfinding

Sliced pathfinding distributes A* search across multiple frames or time slices, preventing single-frame performance spikes for long paths. The search state is preserved in the `dtQueryData` structure between calls.

### Sliced Query Workflow

```mermaid
graph TB
    Init["initSlicedFindPath()<br/>Initialize search state"]
    Update["updateSlicedFindPath(maxIter)<br/>Expand up to maxIter nodes"]
    Status{"Status"}
    Continue["Continue next frame"]
    Finalize["finalizeSlicedFindPath()<br/>Build complete path"]
    Partial["finalizeSlicedFindPathPartial()<br/>Build partial path"]
    
    Init --> Update
    Update --> Status
    Status -->|DT_IN_PROGRESS| Continue
    Status -->|DT_SUCCESS| Finalize
    Status -->|Goal unreachable| Partial
    Continue --> Update
    
    Finalize --> Result["Complete path"]
    Partial --> Result2["Path to closest point"]
```

**Sources:** [Detour/Include/DetourNavMeshQuery.h:213-257]()

### Query State Preservation

The `dtQueryData` structure maintains search state across slices:

| Field | Purpose |
|-------|---------|
| `status` | Current query status (in progress, success, failure) |
| `startRef`, `endRef` | Start and end polygon references |
| `startPos[3]`, `endPos[3]` | Start and end positions |
| `filter` | Pointer to query filter (must remain valid) |
| `options` | Query options (e.g., `DT_FINDPATH_ANY_ANGLE`) |
| `lastBestNode` | Best node found so far (for partial paths) |
| `lastBestNodeCost` | Heuristic cost of best node |
| `raycastLimitSqr` | Raycast distance limit for any-angle mode |

**Warning:** The filter pointer is stored and must remain valid for the duration of the sliced query. The node pool and open list also maintain state between calls.

**Sources:** [Detour/Include/DetourNavMeshQuery.h:562-573]()

### Initialization Phase

`initSlicedFindPath()` prepares the search:

1. Validates input parameters (polygon references, positions)
2. Clears node pool and open list
3. Creates start node with initial cost and heuristic
4. Pushes start node to open list
5. Initializes `lastBestNode` tracking
6. If `DT_FINDPATH_ANY_ANGLE` option is set, calculates raycast limit based on agent radius

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:1216-1282]()

### Update Phase

`updateSlicedFindPath(maxIter)` performs up to `maxIter` iterations of the A* loop:

```
while (maxIter-- > 0 && !openList->empty()):
    - Pop best node from open list
    - Mark as closed
    - Check if goal reached → return DT_SUCCESS
    - Expand neighbors (same as findPath)
    - Update lastBestNode if closer to goal
    
return openList->empty() ? DT_SUCCESS : DT_IN_PROGRESS
```

The function returns `DT_IN_PROGRESS` if more work remains, allowing the caller to resume the search in the next frame.

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:1284-1470]()

### Finalization Phase

Two finalization methods are available:

1. **`finalizeSlicedFindPath()`**: Builds complete path from start to goal
   - Uses standard path reconstruction via parent links
   - Returns `DT_PARTIAL_RESULT` if goal was never reached

2. **`finalizeSlicedFindPathPartial(existing, existingSize)`**: Builds path to furthest explored node
   - Useful when goal is unreachable or time budget exhausted
   - Finds the explored node from `existing` path that is closest to goal
   - Returns path from start to that node

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:1472-1598]()

---

## Spatial Query Operations

Beyond pathfinding, `dtNavMeshQuery` provides various spatial query operations for locating polygons, finding heights, and performing geometric tests.

### Polygon Location Queries

#### findNearestPoly

Finds the navigation polygon closest to a query point within a search box:

```mermaid
graph LR
    Input["center[3]<br/>halfExtents[3]"]
    CalcBox["Calculate AABB<br/>bmin, bmax"]
    GetTiles["Get overlapping tiles<br/>calcTileLoc()"]
    QueryTile["For each tile:<br/>queryPolygonsInTile()"]
    BVTree["Use BV-tree<br/>to filter polygons"]
    TestPoly["For each candidate:<br/>closestPointOnPoly()"]
    Compare["Compare distance<br/>Prefer vertical overlap"]
    Result["nearestRef<br/>nearestPt[3]"]
    
    Input --> CalcBox
    CalcBox --> GetTiles
    GetTiles --> QueryTile
    QueryTile --> BVTree
    BVTree --> TestPoly
    TestPoly --> Compare
    Compare --> Result
```

The search prioritizes polygons where the query point's XZ projection lies within the polygon bounds, using vertical distance minus `walkableClimb`. Otherwise, it uses 3D Euclidean distance.

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:693-730]()

#### queryPolygons

Returns all polygons whose bounding boxes overlap a search box:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `queryPolygons(center, halfExtents, filter, polys, polyCount, maxPolys)` | Polygon array | Simple polygon list |
| `queryPolygons(center, halfExtents, filter, dtPolyQuery*)` | Callback interface | Batched processing |

The callback-based version invokes `dtPolyQuery::process()` with batches of up to 32 polygons, allowing custom processing without intermediate buffers.

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:899-960]()

### Height and Position Queries

#### closestPointOnPoly

Projects a point onto the polygon surface using the detail mesh:

1. Iterates through detail triangles in the polygon's `dtPolyDetail`
2. For each triangle, tests if point projects onto triangle surface
3. Uses `dtClosestHeightPointTriangle()` for precise height calculation
4. Falls back to boundary edge projection if point is outside polygon

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:511-523](), [Detour/Source/DetourNavMesh.cpp:732-762]()

#### getPolyHeight

Returns the height of the polygon at a given XZ position:

- Uses detail mesh triangulation for accuracy
- Requires point to be within polygon's XZ bounds
- Returns `DT_FAILURE | DT_INVALID_PARAM` if point is outside
- Special handling for off-mesh connections (interpolates between endpoints)

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:591-621]()

#### closestPointOnPolyBoundary

Fast boundary projection that ignores height detail:

- Collects polygon vertices
- Uses `dtDistancePtPolyEdgesSqr()` to find closest edge
- Returns point projected onto polygon boundary
- Much faster than `closestPointOnPoly()` but less accurate

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:536-584]()

### Raycasting

The `raycast()` method casts a ray through the navigation mesh, detecting walls and computing traversal cost:

```mermaid
graph TB
    Start["raycast(startRef, startPos, endPos)"]
    Setup["Initialize:<br/>- Current poly = startRef<br/>- Current pos = startPos"]
    
    Loop{"Reached<br/>endPos?"}
    GetTile["Get current poly tile and data"]
    
    IntersectEdges["Test ray against<br/>polygon edges"]
    HitWall{"Hit<br/>wall?"}
    
    PortalEdge["Edge is portal<br/>to neighbor"]
    FilterCheck{"Neighbor<br/>passes filter?"}
    
    AccumCost["Accumulate cost:<br/>filter->getCost()"]
    CrossPortal["Move to neighbor polygon"]
    
    RecordHit["Record hit:<br/>- t parameter<br/>- hitNormal<br/>- hitEdgeIndex"]
    
    Complete["Complete traversal:<br/>Reached end"]
    
    BuildPath["Build visited<br/>polygon path"]
    Return["Return dtRaycastHit"]
    
    Start --> Setup
    Setup --> Loop
    
    Loop -->|No| GetTile
    Loop -->|Yes| Complete
    
    GetTile --> IntersectEdges
    IntersectEdges --> HitWall
    
    HitWall -->|Yes| RecordHit
    HitWall -->|No| PortalEdge
    
    PortalEdge --> FilterCheck
    FilterCheck -->|Fail| RecordHit
    FilterCheck -->|Pass| AccumCost
    
    AccumCost --> CrossPortal
    CrossPortal --> Loop
    
    RecordHit --> BuildPath
    Complete --> BuildPath
    BuildPath --> Return
```

**Key Features:**
- Returns `t` parameter along ray (0.0 = start, 1.0 = end, > 1.0 if end position reached)
- Computes `hitNormal` for collision response
- Optionally accumulates traversal cost with `DT_RAYCAST_USE_COSTS`
- Records visited polygons for path visualization

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:2043-2201]()

### Distance Queries

#### findDistanceToWall

Searches for the nearest wall within a specified radius:

```mermaid
graph LR
    Start["findDistanceToWall()<br/>(startRef, centerPos, maxRadius)"]
    SearchPolys["Find polygons around center<br/>using neighbor search"]
    TestEdges["For each polygon:<br/>Test all edges"]
    FilterPortal["Skip portal edges<br/>that pass filter"]
    CalcDist["Calculate distance<br/>from center to edge"]
    TrackMin["Track minimum distance"]
    Result["hitDist, hitPos[3], hitNormal[3]"]
    
    Start --> SearchPolys
    SearchPolys --> TestEdges
    TestEdges --> FilterPortal
    FilterPortal --> CalcDist
    CalcDist --> TrackMin
    TrackMin --> Result
```

This is used for local steering and collision avoidance by identifying nearby obstacles.

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:2406-2567]()

### Random Point Generation

#### findRandomPoint

Selects a random point on the entire navigation mesh using weighted reservoir sampling:

1. **Tile Selection:** Randomly selects a tile using reservoir sampling (uniform probability)
2. **Polygon Selection:** Within the tile, selects a polygon weighted by area
3. **Point Generation:** Generates random barycentric coordinates within the selected polygon
4. **Height Projection:** Projects point onto polygon surface via `closestPointOnPoly()`

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:226-315]()

#### findRandomPointAroundCircle

Generates a random point within a circular region around a start location:

1. Performs Dijkstra-style expansion from start polygon up to `maxRadius`
2. Accumulates total area of reachable ground polygons
3. Uses weighted reservoir sampling to select polygon by area
4. Generates random point within selected polygon

This is useful for spawning or placing objects near existing locations while respecting navigation constraints.

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:317-498]()

---

## Dijkstra-based Area Queries

Several query methods use Dijkstra-style expansion (A* without heuristic) to find all polygons within a region. These methods flood-fill the navigation graph rather than searching for a specific goal.

### Query Methods Comparison

| Method | Shape | Output | Use Case |
|--------|-------|--------|----------|
| `findPolysAroundCircle()` | Circle (center + radius) | Polygons, parents, costs | Local awareness, threat detection |
| `findPolysAroundShape()` | Convex polygon | Polygons, parents, costs | Complex area queries |
| `findLocalNeighbourhood()` | Circle (non-overlapping) | Polygons, parents | Immediate neighbors only |

### Expansion Algorithm

```mermaid
graph TB
    Init["Initialize:<br/>- Add start poly to open list<br/>- Set cost = 0"]
    
    Loop{"Open list<br/>empty?"}
    Pop["Pop polygon<br/>with lowest cost"]
    Mark["Mark as closed"]
    
    TestShape{"Polygon<br/>intersects<br/>query shape?"}
    AddResult["Add to result set"]
    
    GetNeighbors["Iterate neighbor links"]
    FilterNeighbor{"Neighbor<br/>passes filter?"}
    
    CalcCost["Calculate cost:<br/>parent->cost + distance"]
    UpdateNode["Update/add neighbor<br/>in open list"]
    
    Return["Return result arrays:<br/>refs, parents, costs"]
    
    Init --> Loop
    Loop -->|No| Pop
    Loop -->|Yes| Return
    
    Pop --> Mark
    Mark --> TestShape
    
    TestShape -->|Yes| AddResult
    TestShape -->|No| GetNeighbors
    AddResult --> GetNeighbors
    
    GetNeighbors --> FilterNeighbor
    FilterNeighbor -->|Yes| CalcCost
    FilterNeighbor -->|No| GetNeighbors
    
    CalcCost --> UpdateNode
    UpdateNode --> GetNeighbors
    GetNeighbors -.all checked.-> Loop
```

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:1600-1804]()

### Shape Intersection Tests

- **Circle:** Tests if polygon bounding box intersects search circle, then performs edge-circle tests
- **Convex Polygon:** Projects navigation polygon onto XZ plane and tests overlap with query polygon
- **Local Neighbourhood:** Like circle, but uses `dtOverlapPolyPoly2D()` to ensure non-overlapping results

The parent and cost information enables path reconstruction back to the start polygon, useful for visualization or subsequent pathfinding.

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:1682-1711](), [Detour/Source/DetourNavMeshQuery.cpp:1806-1891]()

---

## Thread Safety and Performance Considerations

### Thread-Local Query Instances

The `dtNavMesh` object is thread-safe for read-only operations. Multiple `dtNavMeshQuery` instances can safely query the same `dtNavMesh` concurrently because:

1. Each query maintains its own node pool and open list
2. Navigation mesh data is read-only during queries
3. No shared mutable state exists between query objects

**Pattern for multi-threaded use:**
```
// Shared across threads
dtNavMesh* navMesh = ...;

// Per-thread instances
thread_local dtNavMeshQuery* query = dtAllocNavMeshQuery();
query->init(navMesh, maxNodes);
```

**Sources:** [Detour/Include/DetourNavMeshQuery.h:162-170]()

### Node Pool Sizing

The `maxNodes` parameter in `init()` directly affects:

- **Memory usage:** Each node is ~40 bytes (node + hash entry + next pointer)
- **Maximum search extent:** Complex searches may exhaust the pool before finding a path
- **Performance:** Larger pools have more hash collisions but can solve longer paths

**Recommended values:**
- Small environments: 512-2048 nodes
- Medium environments: 2048-8192 nodes  
- Large/open environments: 8192-65535 nodes

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:171-224]()

### Query Performance Characteristics

| Operation | Typical Complexity | Notes |
|-----------|-------------------|-------|
| `findPath()` | O(n log n) where n = visited polygons | Dominated by priority queue operations |
| `findNearestPoly()` | O(k) where k = polygons in search box | BV-tree acceleration reduces k significantly |
| `queryPolygons()` | O(t × k) where t = tiles, k = polys per tile | Linear scan if no BV-tree |
| `raycast()` | O(h) where h = polygons along ray | Fast, typically 10-50 polygons |
| `closestPointOnPoly()` | O(d) where d = detail triangles | Usually 1-20 triangles per polygon |

BV-tree (bounding volume tree) acceleration is critical for spatial queries. Tiles without BV-trees fall back to linear polygon iteration.

**Sources:** [Detour/Source/DetourNavMeshQuery.cpp:732-847]()

---

## Summary

The Detour query system provides a complete pathfinding and spatial query API built around these key components:

1. **`dtNavMeshQuery`**: Thread-local query interface with node pool and open list
2. **`dtQueryFilter`**: Configurable traversal rules via flags and area costs
3. **A* Pathfinding**: Optimal pathfinding with customizable costs and heuristics
4. **Sliced Queries**: Time-sliced pathfinding for frame-rate-friendly operation
5. **Spatial Queries**: Polygon location, height queries, raycasting, distance tests
6. **Dijkstra Expansion**: Area flood-fill for local awareness and shape queries

All operations respect the query filter's traversal rules and efficiently navigate the tile-based navigation mesh structure described in [Navigation Mesh Structure](#3.1).

**Sources:** [Detour/Include/DetourNavMeshQuery.h:1-524](), [Detour/Source/DetourNavMeshQuery.cpp:1-3866]()

---

# Page: Navigation Mesh Building

# Navigation Mesh Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Detour/Include/DetourCommon.h
- Detour/Include/DetourNavMeshBuilder.h
- Detour/Source/DetourCommon.cpp
- Detour/Source/DetourNavMeshBuilder.cpp
- Recast/Source/RecastContour.cpp
- Recast/Source/RecastMesh.cpp
- Recast/Source/RecastMeshDetail.cpp
- Recast/Source/RecastRegion.cpp

</details>



## Purpose and Scope

This page documents the process of creating Detour navigation mesh data from Recast output. Navigation mesh building is the bridge between the Recast mesh generation pipeline (covered in [section 2](#2)) and the Detour runtime navigation system. Specifically, this process converts the voxel-based polygon mesh and detail mesh produced by Recast into the compact binary format used by `dtNavMesh` for pathfinding and spatial queries.

For information about the resulting navigation mesh structure and how it is stored at runtime, see [Navigation Mesh Structure](#3.1). For information about how the navigation mesh is used for pathfinding, see [Pathfinding and Query Operations](#3.2).

## Overview

The navigation mesh building process is implemented by the `dtCreateNavMeshData` function in [Detour/Source/DetourNavMeshBuilder.cpp:280-703](). This function takes as input the polygon mesh and detail mesh generated by Recast (encapsulated in a `dtNavMeshCreateParams` structure) and produces a binary tile data blob suitable for loading into a `dtNavMesh` at runtime.

The building process performs several key operations:

1. **Data validation** - Ensures input parameters are valid and within limits
2. **Off-mesh connection classification** - Determines which off-mesh connections belong to this tile
3. **Memory layout calculation** - Computes the size of each data section
4. **Data serialization** - Writes all navigation data into a contiguous binary buffer
5. **BV-tree construction** - Builds a spatial acceleration structure for polygon queries

```mermaid
graph TD
    subgraph "Input: Recast Output"
        PolyMesh["rcPolyMesh<br/>Coarse polygon mesh"]
        DetailMesh["rcPolyMeshDetail<br/>Height detail triangles"]
        OffMesh["Off-Mesh Connections<br/>Custom edges"]
    end
    
    subgraph "dtCreateNavMeshData Process"
        Params["dtNavMeshCreateParams<br/>Input parameters"]
        Classify["classifyOffMeshPoint()<br/>Determine tile ownership"]
        Calculate["Calculate Data Sizes<br/>headerSize, vertsSize, etc."]
        Allocate["Allocate Binary Buffer<br/>dtAlloc()"]
        Serialize["Serialize Data<br/>Header, Verts, Polys, Detail, etc."]
        BuildTree["createBVTree()<br/>Build BV-tree"]
    end
    
    subgraph "Output: Detour Binary Data"
        Header["dtMeshHeader"]
        Verts["Vertex Array"]
        Polys["dtPoly Array"]
        Links["dtLink Array (empty)"]
        DetailMeshes["dtPolyDetail Array"]
        DetailVerts["Detail Vertex Array"]
        DetailTris["Detail Triangle Array"]
        BVTree["dtBVNode Array"]
        OffMeshData["dtOffMeshConnection Array"]
    end
    
    PolyMesh --> Params
    DetailMesh --> Params
    OffMesh --> Params
    
    Params --> Classify
    Classify --> Calculate
    Calculate --> Allocate
    Allocate --> Serialize
    Serialize --> BuildTree
    
    BuildTree --> Header
    BuildTree --> Verts
    BuildTree --> Polys
    BuildTree --> Links
    BuildTree --> DetailMeshes
    BuildTree --> DetailVerts
    BuildTree --> DetailTris
    BuildTree --> BVTree
    BuildTree --> OffMeshData
```

**Figure 1: Navigation Mesh Building Pipeline**

Sources: [Detour/Source/DetourNavMeshBuilder.cpp:280-703](), [Detour/Include/DetourNavMeshBuilder.h:26-105]()

## Input Parameters: dtNavMeshCreateParams

The `dtNavMeshCreateParams` structure ([Detour/Include/DetourNavMeshBuilder.h:26-105]()) encapsulates all data required to build a navigation mesh tile. This structure marshals data from the Recast pipeline to the Detour builder.

### Parameter Categories

| Category | Fields | Description |
|----------|--------|-------------|
| **Polygon Mesh** | `verts`, `vertCount`, `polys`, `polyFlags`, `polyAreas`, `polyCount`, `nvp` | Coarse navigation polygon mesh from `rcPolyMesh` |
| **Detail Mesh** | `detailMeshes`, `detailVerts`, `detailVertsCount`, `detailTris`, `detailTriCount` | Height detail triangles from `rcPolyMeshDetail` |
| **Off-Mesh Connections** | `offMeshConVerts`, `offMeshConRad`, `offMeshConFlags`, `offMeshConAreas`, `offMeshConDir`, `offMeshConUserID`, `offMeshConCount` | Custom traversable edges |
| **Tile Location** | `userId`, `tileX`, `tileY`, `tileLayer`, `bmin`, `bmax` | Tile position in multi-tile mesh |
| **Agent Parameters** | `walkableHeight`, `walkableRadius`, `walkableClimb`, `cs`, `ch` | Agent and voxel configuration |
| **Build Options** | `buildBvTree` | Whether to construct BV-tree |

### Key Fields

- **`verts`** - Polygon mesh vertices in voxel coordinates `[x, y, z]` format, stored as `unsigned short` arrays
- **`polys`** - Polygon definitions where each polygon has `nvp*2` entries: first `nvp` are vertex indices, next `nvp` are neighbor polygon indices or edge flags
- **`detailMeshes`** - Per-polygon detail mesh descriptors `[vertBase, vertCount, triBase, triCount]`
- **`detailVerts`** - High-resolution vertices in world units for accurate height queries
- **`detailTris`** - Detail triangles using indices into both polygon vertices and detail vertices
- **`offMeshConVerts`** - Off-mesh connection endpoints `[(ax, ay, az, bx, by, bz) * offMeshConCount]`
- **`bmin`, `bmax`** - Tile bounds in world units
- **`cs`, `ch`** - Cell size (XZ-plane) and cell height (Y-axis) used to convert voxel coordinates to world units

Sources: [Detour/Include/DetourNavMeshBuilder.h:26-105](), [Detour/Source/DetourNavMeshBuilder.cpp:280-290]()

## Building Process

The `dtCreateNavMeshData` function performs the following steps to create a navigation mesh tile:

### 1. Validation

```mermaid
graph LR
    Check1["nvp <= DT_VERTS_PER_POLYGON"]
    Check2["vertCount < 0xffff"]
    Check3["vertCount > 0 && verts != null"]
    Check4["polyCount > 0 && polys != null"]
    
    Check1 --> Valid["Validation Passed"]
    Check2 --> Valid
    Check3 --> Valid
    Check4 --> Valid
    Valid --> Continue["Continue Building"]
    
    Check1 -.fail.-> Fail["Return false"]
    Check2 -.fail.-> Fail
    Check3 -.fail.-> Fail
    Check4 -.fail.-> Fail
```

**Figure 2: Input Validation**

Sources: [Detour/Source/DetourNavMeshBuilder.cpp:282-289]()

### 2. Off-Mesh Connection Classification

Off-mesh connections may span multiple tiles. The builder classifies each connection endpoint to determine if it belongs to the current tile using `classifyOffMeshPoint` ([Detour/Source/DetourNavMeshBuilder.cpp:243-269]()):

```mermaid
graph TD
    Start["For each off-mesh connection"]
    ClassifyP0["classifyOffMeshPoint(p0, bmin, bmax)"]
    ClassifyP1["classifyOffMeshPoint(p1, bmin, bmax)"]
    
    CheckP0["offMeshConClass[i*2+0] == 0xff?"]
    CheckP1["offMeshConClass[i*2+1] == 0xff?"]
    
    HeightCheck["p0[1] < bmin[1] || p0[1] > bmax[1]?"]
    
    Start --> ClassifyP0
    ClassifyP0 --> ClassifyP1
    ClassifyP1 --> CheckP0
    
    CheckP0 -->|"Inside (0xff)"| HeightCheck
    CheckP0 -->|"Outside (0-7)"| CheckP1
    
    HeightCheck -->|"Out of bounds"| SetZero["offMeshConClass[i*2+0] = 0"]
    HeightCheck -->|"In bounds"| CountLink["offMeshConLinkCount++"]
    
    SetZero --> CheckP1
    CountLink --> CheckP1
    
    CheckP1 -->|"Inside"| CountStore["storedOffMeshConCount++"]
    CheckP1 -->|"Outside"| Next["Next connection"]
```

**Figure 3: Off-Mesh Connection Classification**

The classification returns a value 0-7 indicating which edge/corner of the tile bounds the point is near, or `0xff` if the point is inside the tile bounds. Connections are stored only if their start point is inside the tile.

Sources: [Detour/Source/DetourNavMeshBuilder.cpp:243-269](), [Detour/Source/DetourNavMeshBuilder.cpp:299-359]()

### 3. Memory Layout Calculation

The builder calculates the size of each data section and allocates a contiguous buffer:

| Section | Size Calculation | Alignment |
|---------|------------------|-----------|
| Header | `sizeof(dtMeshHeader)` | 4-byte |
| Vertices | `sizeof(float)*3*totVertCount` | 4-byte |
| Polygons | `sizeof(dtPoly)*totPolyCount` | 4-byte |
| Links | `sizeof(dtLink)*maxLinkCount` | 4-byte |
| Detail Meshes | `sizeof(dtPolyDetail)*polyCount` | 4-byte |
| Detail Vertices | `sizeof(float)*3*uniqueDetailVertCount` | 4-byte |
| Detail Triangles | `sizeof(unsigned char)*4*detailTriCount` | 4-byte |
| BV-Tree | `sizeof(dtBVNode)*polyCount*2` | 4-byte |
| Off-Mesh Connections | `sizeof(dtOffMeshConnection)*storedOffMeshConCount` | 4-byte |

Where:
- `totVertCount = vertCount + storedOffMeshConCount*2` (each off-mesh connection adds 2 vertices)
- `totPolyCount = polyCount + storedOffMeshConCount` (each off-mesh connection adds 1 polygon)
- `maxLinkCount = edgeCount + portalCount*2 + offMeshConLinkCount*2`

Sources: [Detour/Source/DetourNavMeshBuilder.cpp:365-439]()

### 4. Data Serialization

The builder writes all navigation data into the allocated buffer using `dtGetThenAdvanceBufferPointer` to manage pointer advancement:

```mermaid
graph TD
    Buffer["Allocated Buffer<br/>(unsigned char* data)"]
    
    Header["Write dtMeshHeader<br/>magic, version, tile coords, etc."]
    
    Verts["Write Vertices<br/>Convert voxel to world coords<br/>v = bmin + iv * cs/ch"]
    
    Polys["Write dtPoly Array<br/>Copy indices, flags, areas<br/>Set neighbor connections"]
    
    SkipLinks["Skip dtLink Array<br/>Populated at load time"]
    
    DetailMesh["Write dtPolyDetail Array<br/>vertBase, vertCount, triBase, triCount"]
    
    DetailVerts["Write Detail Vertices<br/>Copy float vertices"]
    
    DetailTris["Write Detail Triangles<br/>Triangle indices + flags"]
    
    BVTree["Build and Write BV-Tree<br/>createBVTree()"]
    
    OffMesh["Write Off-Mesh Connections<br/>pos, rad, poly, flags, side, userId"]
    
    Buffer --> Header
    Header --> Verts
    Verts --> Polys
    Polys --> SkipLinks
    SkipLinks --> DetailMesh
    DetailMesh --> DetailVerts
    DetailVerts --> DetailTris
    DetailTris --> BVTree
    BVTree --> OffMesh
```

**Figure 4: Data Serialization Order**

#### Vertex Conversion

Polygon mesh vertices are stored in voxel coordinates (unsigned short) and must be converted to world coordinates (float) during serialization ([Detour/Source/DetourNavMeshBuilder.cpp:488-497]()):

```
navVerts[i*3 + 0] = bmin[0] + verts[i*3 + 0] * cs
navVerts[i*3 + 1] = bmin[1] + verts[i*3 + 1] * ch  
navVerts[i*3 + 2] = bmin[2] + verts[i*3 + 2] * cs
```

#### Polygon Serialization

Each `dtPoly` ([Detour/Source/DetourNavMeshBuilder.cpp:513-578]()) contains:
- Vertex indices (first `nvp` entries)
- Neighbor polygon indices or portal directions (next `nvp` entries)
- Flags, area type, and vertex count

Portal edges (connections to adjacent tiles) are marked with the high bit set (`0x8000`) and encode the portal direction in the lower 4 bits.

Sources: [Detour/Source/DetourNavMeshBuilder.cpp:441-703]()

## BV-Tree Construction

When `buildBvTree` is enabled, the builder creates a bounding volume tree for fast spatial queries. The BV-tree is a binary tree of axis-aligned bounding boxes (AABBs) that hierarchically organize the navigation polygons.

### BVItem Structure

The builder first creates temporary `BVItem` structures ([Detour/Source/DetourNavMeshBuilder.cpp:33-38]()) containing:
- `bmin[3]`, `bmax[3]` - Polygon AABB in quantized coordinates
- `i` - Polygon index

AABBs are computed from either detail mesh vertices (if available) or polygon vertices ([Detour/Source/DetourNavMeshBuilder.cpp:176-233]()):

```mermaid
graph TD
    Start["For each polygon"]
    HasDetail{"detailMeshes != null?"}
    
    UseDetail["Use detail vertices<br/>More accurate bounds"]
    UsePoly["Use polygon vertices<br/>Coarse bounds"]
    
    Quantize["Quantize to unsigned short<br/>bmin[i] = (v[i] - params->bmin[i]) * quantFactor"]
    
    RemapY["Remap Y coordinate<br/>bmin[1] = floor(bmin[1] * ch / cs)<br/>bmax[1] = ceil(bmax[1] * ch / cs)"]
    
    Start --> HasDetail
    HasDetail -->|Yes| UseDetail
    HasDetail -->|No| UsePoly
    UseDetail --> Quantize
    UsePoly --> Quantize
    Quantize --> RemapY
```

**Figure 5: BVItem Creation**

Sources: [Detour/Source/DetourNavMeshBuilder.cpp:171-241]()

### Tree Subdivision

The `subdivide` function ([Detour/Source/DetourNavMeshBuilder.cpp:113-169]()) recursively partitions the BVItems into a binary tree:

```mermaid
graph TD
    Start["subdivide(items, imin, imax)"]
    CheckLeaf{"inum == 1?"}
    
    CreateLeaf["Create Leaf Node<br/>Copy item bounds<br/>node.i = item.i"]
    
    CalcBounds["Calculate Node Bounds<br/>Union of child bounds"]
    
    FindAxis["Find Longest Axis<br/>longestAxis(bmax - bmin)"]
    
    Sort["Sort items by axis<br/>qsort(compareItemX/Y/Z)"]
    
    Split["Split at midpoint<br/>isplit = imin + inum/2"]
    
    Left["Subdivide Left<br/>subdivide(imin, isplit)"]
    Right["Subdivide Right<br/>subdivide(isplit, imax)"]
    
    SetEscape["Set Escape Index<br/>node.i = -(curNode - icur)"]
    
    Start --> CheckLeaf
    CheckLeaf -->|Yes| CreateLeaf
    CheckLeaf -->|No| CalcBounds
    CalcBounds --> FindAxis
    FindAxis --> Sort
    Sort --> Split
    Split --> Left
    Left --> Right
    Right --> SetEscape
```

**Figure 6: BV-Tree Recursive Subdivision**

Leaf nodes store the polygon index in `node.i`. Internal nodes store a negative escape index that indicates how many nodes to skip to reach the next sibling subtree. This enables efficient tree traversal without recursion at query time.

Sources: [Detour/Source/DetourNavMeshBuilder.cpp:113-169](), [Detour/Source/DetourNavMeshBuilder.cpp:171-241]()

## Off-Mesh Connections

Off-mesh connections are stored as special polygons at the end of the polygon array. Each connection creates:

1. **Two vertices** - The start and end points in world coordinates
2. **One polygon** - A degenerate polygon with `vertCount=2` 
3. **Two links** - Bidirectional if `DT_OFFMESH_CON_BIDIR` flag is set

### Off-Mesh Connection Storage

The `dtOffMeshConnection` structure ([Detour/Source/DetourNavMeshBuilder.cpp:579-617]()) stores:

| Field | Description |
|-------|-------------|
| `pos[6]` | Start and end point coordinates `[ax, ay, az, bx, by, bz]` |
| `rad` | Connection radius |
| `poly` | Index of the connection's polygon (base poly + i) |
| `flags` | User-defined flags |
| `side` | Which tile edge the connection exits (0-7, or 0xff for internal) |
| `userId` | User-defined identifier |

The builder copies connection data and determines the `side` value based on which tile boundary the start point is nearest ([Detour/Source/DetourNavMeshBuilder.cpp:579-617]()):

```mermaid
graph LR
    subgraph "Tile Bounds"
        P0["Start Point (p0)"]
        P1["End Point (p1)"]
    end
    
    ClassifyStart["offMeshConClass[i*2+0]"]
    
    ClassifyStart -->|"0xff (inside)"| StoreCon["Store in tile"]
    ClassifyStart -->|"0-7 (edge/corner)"| SkipCon["Skip (not owned)"]
    
    StoreCon --> SetSide["con.side = class value"]
```

**Figure 7: Off-Mesh Connection Assignment**

Sources: [Detour/Source/DetourNavMeshBuilder.cpp:299-359](), [Detour/Source/DetourNavMeshBuilder.cpp:579-617]()

## Binary Data Format

The resulting binary data has a specific layout optimized for memory-mapped loading. All sections are 4-byte aligned using `dtAlign4`:

```mermaid
graph TD
    subgraph "Binary Tile Data Layout"
        Header["dtMeshHeader<br/>Magic: DT_NAVMESH_MAGIC<br/>Version: DT_NAVMESH_VERSION<br/>Tile coordinates, bounds<br/>Counts for all arrays"]
        
        Verts["Vertex Array<br/>float[3] * totVertCount<br/>World coordinates"]
        
        Polys["dtPoly Array<br/>polyCount + offMeshConCount<br/>Vertex indices, neighbors"]
        
        Links["dtLink Array<br/>maxLinkCount slots<br/>(Populated at load time)"]
        
        DMeshes["dtPolyDetail Array<br/>polyCount descriptors<br/>References detail verts/tris"]
        
        DVerts["Detail Vertex Array<br/>float[3] * uniqueDetailVertCount<br/>High-res height data"]
        
        DTris["Detail Triangle Array<br/>unsigned char[4] * detailTriCount<br/>Indices + edge flags"]
        
        BVTree["dtBVNode Array<br/>polyCount * 2 nodes (max)<br/>Spatial acceleration"]
        
        OffMesh["dtOffMeshConnection Array<br/>storedOffMeshConCount<br/>Custom connections"]
    end
    
    Header --> Verts
    Verts --> Polys
    Polys --> Links
    Links --> DMeshes
    DMeshes --> DVerts
    DVerts --> DTris
    DTris --> BVTree
    BVTree --> OffMesh
```

**Figure 8: Navigation Mesh Tile Binary Layout**

### Header Fields

The `dtMeshHeader` ([Detour/Source/DetourNavMeshBuilder.cpp:462-483]()) contains:

| Field | Description |
|-------|-------------|
| `magic` | Magic number `DT_NAVMESH_MAGIC` for validation |
| `version` | Format version `DT_NAVMESH_VERSION` |
| `x`, `y`, `layer` | Tile coordinates in multi-tile mesh |
| `userId` | User-defined tile identifier |
| `polyCount` | Total polygons (navigation + off-mesh) |
| `vertCount` | Total vertices |
| `maxLinkCount` | Allocated link capacity |
| `detailMeshCount`, `detailVertCount`, `detailTriCount` | Detail mesh counts |
| `bvNodeCount` | BV-tree node count |
| `offMeshConCount`, `offMeshBase` | Off-mesh connection info |
| `walkableHeight`, `walkableRadius`, `walkableClimb` | Agent parameters |
| `bmin`, `bmax` | Tile bounds in world coordinates |
| `bvQuantFactor` | BV-tree quantization factor `1.0 / cs` |

### Loading

The binary data is designed for efficient loading:

1. The tile data can be memory-mapped directly without deserialization
2. Pointers are offset-based, calculated at load time
3. The `dtLink` array is allocated but empty; links are created when the tile is added to `dtNavMesh` using `dtNavMesh::addTile()`
4. The `dtNavMesh::connectExtLinks()` function establishes connections between adjacent tiles

Sources: [Detour/Source/DetourNavMeshBuilder.cpp:426-483](), [Detour/Include/DetourNavMesh.h]()

## Usage Example

The typical workflow for building navigation mesh tiles:

```mermaid
graph LR
    subgraph "Recast Generation"
        Build["rcBuildPolyMesh()<br/>rcBuildPolyMeshDetail()"]
    end
    
    subgraph "Prepare Parameters"
        Params["Create dtNavMeshCreateParams<br/>Set verts, polys, detail, etc.<br/>Set tile coordinates<br/>Set agent parameters"]
    end
    
    subgraph "Build Tile"
        Create["dtCreateNavMeshData(params,<br/>&data, &dataSize)"]
    end
    
    subgraph "Load to NavMesh"
        Init["dtNavMesh::init() (single tile)<br/>OR<br/>dtNavMesh::addTile() (multi-tile)"]
    end
    
    Build --> Params
    Params --> Create
    Create --> Init
```

**Figure 9: Complete Build and Load Workflow**

The function returns `true` on success and allocates the output data using `dtAlloc()`. The caller is responsible for freeing this memory, typically by passing ownership to `dtNavMesh::addTile()` with appropriate flags.

Sources: [Detour/Source/DetourNavMeshBuilder.cpp:280-703](), [Detour/Include/DetourNavMeshBuilder.h:107-113]()

---

# Page: DetourCrowd: Agent Management and Simulation

# DetourCrowd: Agent Management and Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DetourCrowd/Include/DetourCrowd.h
- DetourCrowd/Include/DetourLocalBoundary.h
- DetourCrowd/Include/DetourPathCorridor.h
- DetourCrowd/Source/DetourCrowd.cpp
- DetourCrowd/Source/DetourLocalBoundary.cpp
- DetourCrowd/Source/DetourPathCorridor.cpp
- DetourCrowd/Source/DetourPathQueue.cpp

</details>



## Purpose and Scope

The **DetourCrowd** library provides multi-agent simulation with local steering and collision avoidance. It manages groups of agents navigating on a navigation mesh, coordinating their movement to prevent collisions while following paths to their targets. DetourCrowd sits on top of the Detour pathfinding system and automates path following, dynamic obstacle avoidance, and local steering behaviors.

This page covers the crowd manager (`dtCrowd`), agent lifecycle, and the core update loop. For path management details, see [Path Corridors and Local Steering](#4.2). For obstacle avoidance algorithms, see [Velocity Planning and Collision Avoidance](#4.3). For general pathfinding concepts, see [Pathfinding and Query Operations](#3.2).

**Sources:** [DetourCrowd/Include/DetourCrowd.h:375-423]()

## Core Architecture

### The dtCrowd Manager

The `dtCrowd` class is the central manager that orchestrates all agent simulation. It maintains a pool of agents, handles asynchronous pathfinding requests, manages spatial queries, and executes the multi-phase update loop each frame.

```mermaid
graph TB
    subgraph "dtCrowd Manager"
        Crowd[dtCrowd]
        
        subgraph "Agent Pool"
            Agents["m_agents<br/>dtCrowdAgent[]"]
            ActiveAgents["m_activeAgents<br/>dtCrowdAgent**"]
            Anims["m_agentAnims<br/>dtCrowdAgentAnimation[]"]
        end
        
        subgraph "Pathfinding"
            PathQueue["m_pathq<br/>dtPathQueue"]
            NavQuery["m_navquery<br/>dtNavMeshQuery*"]
        end
        
        subgraph "Collision Detection"
            Grid["m_grid<br/>dtProximityGrid*"]
            ObstQuery["m_obstacleQuery<br/>dtObstacleAvoidanceQuery*"]
        end
        
        subgraph "Configuration"
            Filters["m_filters<br/>dtQueryFilter[16]"]
            AvoidParams["m_obstacleQueryParams<br/>dtObstacleAvoidanceParams[8]"]
        end
    end
    
    Crowd --> Agents
    Crowd --> ActiveAgents
    Crowd --> Anims
    Crowd --> PathQueue
    Crowd --> NavQuery
    Crowd --> Grid
    Crowd --> ObstQuery
    Crowd --> Filters
    Crowd --> AvoidParams
```

**dtCrowd Key Members:**

| Member | Type | Purpose |
|--------|------|---------|
| `m_agents` | `dtCrowdAgent*` | Pool of all agents (active and inactive) |
| `m_activeAgents` | `dtCrowdAgent**` | Array of pointers to active agents |
| `m_pathq` | `dtPathQueue` | Asynchronous pathfinding request queue |
| `m_navquery` | `dtNavMeshQuery*` | Shared query object for local searches |
| `m_grid` | `dtProximityGrid*` | Spatial hash for fast neighbor queries |
| `m_obstacleQuery` | `dtObstacleAvoidanceQuery*` | Velocity planning system |
| `m_filters` | `dtQueryFilter[16]` | Query filters for different agent types |
| `m_obstacleQueryParams` | `dtObstacleAvoidanceParams[8]` | Avoidance configurations |

**Sources:** [DetourCrowd/Include/DetourCrowd.h:203-228](), [DetourCrowd/Source/DetourCrowd.cpp:331-349]()

### Initialization

The `dtCrowd::init()` method allocates the agent pool and initializes all subsystems:

```mermaid
graph LR
    Init["dtCrowd::init()"]
    
    Init --> AllocGrid["Allocate dtProximityGrid<br/>m_grid->init()"]
    Init --> AllocObst["Allocate dtObstacleAvoidanceQuery<br/>m_obstacleQuery->init()"]
    Init --> InitParams["Initialize 8 avoidance<br/>parameter sets"]
    Init --> AllocPath["Allocate path result buffer<br/>m_pathResult[256]"]
    Init --> InitPathQ["Initialize dtPathQueue<br/>m_pathq.init()"]
    Init --> AllocAgents["Allocate agent pool<br/>m_agents[maxAgents]"]
    Init --> InitCorridors["Initialize dtPathCorridor<br/>for each agent"]
    Init --> AllocQuery["Allocate dtNavMeshQuery<br/>m_navquery->init()"]
```

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:381-462]()

## Agent Structure and Lifecycle

### dtCrowdAgent Structure

Each agent is represented by a `dtCrowdAgent` struct containing its state, configuration, path corridor, and movement data:

```mermaid
graph TB
    subgraph "dtCrowdAgent"
        State["State Data<br/>active, state, partial<br/>targetState, targetRef"]
        
        Path["Path Management<br/>corridor: dtPathCorridor<br/>boundary: dtLocalBoundary"]
        
        Neighbors["Neighbor Data<br/>neis[6]: dtCrowdNeighbour<br/>nneis: int"]
        
        Corners["Steering Corners<br/>cornerVerts[12]<br/>cornerFlags[4]<br/>cornerPolys[4]<br/>ncorners: int"]
        
        Velocity["Velocity Data<br/>npos[3]: current position<br/>vel[3]: actual velocity<br/>dvel[3]: desired velocity<br/>nvel[3]: planned velocity<br/>desiredSpeed: float"]
        
        Target["Target Data<br/>targetPos[3]<br/>targetPathqRef<br/>targetReplan: bool<br/>targetReplanTime: float"]
        
        Config["Configuration<br/>params: dtCrowdAgentParams"]
        
        Timing["Timing<br/>topologyOptTime: float"]
    end
    
    State --> Path
    Path --> Neighbors
    Neighbors --> Corners
    Corners --> Velocity
    Velocity --> Target
    Target --> Config
    Config --> Timing
```

**Key Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `active` | `bool` | Whether agent is in use (agents are pooled) |
| `state` | `unsigned char` | Current state: INVALID, WALKING, or OFFMESH |
| `corridor` | `dtPathCorridor` | Sliding window path corridor |
| `boundary` | `dtLocalBoundary` | Local collision boundaries |
| `neis` | `dtCrowdNeighbour[6]` | Nearby agents for avoidance |
| `cornerVerts` | `float[12]` | Next 4 corners to steer toward |
| `npos` | `float[3]` | Current position |
| `vel` | `float[3]` | Current velocity |
| `dvel` | `float[3]` | Desired velocity (from steering) |
| `nvel` | `float[3]` | New velocity (after obstacle avoidance) |
| `params` | `dtCrowdAgentParams` | Agent configuration parameters |

**Sources:** [DetourCrowd/Include/DetourCrowd.h:116-172]()

### Agent State Machine

Agents transition through several states during their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Inactive: Agent pool slot unused
    Inactive --> Invalid: addAgent()<br/>fails to find navmesh
    Inactive --> Walking: addAgent()<br/>success
    
    Invalid --> Inactive: removeAgent()
    
    Walking --> OffMesh: Reaching off-mesh<br/>connection
    Walking --> Invalid: Lost navmesh<br/>position
    Walking --> Inactive: removeAgent()
    
    OffMesh --> Walking: Off-mesh traversal<br/>complete
    OffMesh --> Invalid: Off-mesh traversal<br/>failed
    OffMesh --> Inactive: removeAgent()
```

**State Descriptions:**

| State | Enum Value | Description |
|-------|------------|-------------|
| Inactive | N/A | Agent slot available for reuse (`active == false`) |
| Invalid | `DT_CROWDAGENT_STATE_INVALID` | Agent not on valid navmesh |
| Walking | `DT_CROWDAGENT_STATE_WALKING` | Agent traversing normal polygons |
| Off-Mesh | `DT_CROWDAGENT_STATE_OFFMESH` | Agent traversing off-mesh connection |

**Sources:** [DetourCrowd/Include/DetourCrowd.h:65-70](), [DetourCrowd/Source/DetourCrowd.cpp:511-566](), [DetourCrowd/Source/DetourCrowd.cpp:1138-1176]()

### Agent Lifecycle

```mermaid
sequenceDiagram
    participant App as Application
    participant Crowd as dtCrowd
    participant Agent as dtCrowdAgent
    participant NavQuery as dtNavMeshQuery
    
    App->>Crowd: addAgent(pos, params)
    Crowd->>Crowd: Find empty slot in m_agents
    Crowd->>NavQuery: findNearestPoly(pos)
    NavQuery-->>Crowd: polyRef, nearest position
    Crowd->>Agent: corridor.reset(polyRef, pos)
    Crowd->>Agent: Set state = WALKING
    Crowd->>Agent: active = true
    Crowd-->>App: Return agent index
    
    Note over App,Crowd: Agent is now active
    
    App->>Crowd: requestMoveTarget(idx, ref, pos)
    Crowd->>Agent: targetState = REQUESTING
    
    App->>Crowd: update(dt)
    Note over Crowd,Agent: See Update Loop section
    
    App->>Crowd: removeAgent(idx)
    Crowd->>Agent: active = false
    Note over Agent: Slot available for reuse
```

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:511-578](), [DetourCrowd/Source/DetourCrowd.cpp:607-662]()

### dtCrowdAgentParams Configuration

Agent behavior is controlled through `dtCrowdAgentParams`:

```mermaid
graph LR
    Params[dtCrowdAgentParams]
    
    Params --> Physical["Physical Properties<br/>radius: float<br/>height: float<br/>maxAcceleration: float<br/>maxSpeed: float"]
    
    Params --> Query["Query Parameters<br/>collisionQueryRange: float<br/>pathOptimizationRange: float<br/>queryFilterType: unsigned char"]
    
    Params --> Behavior["Behavior Flags<br/>updateFlags: unsigned char<br/>obstacleAvoidanceType: unsigned char<br/>separationWeight: float"]
    
    Params --> User["User Data<br/>userData: void*"]
```

**Update Flags:**

| Flag | Value | Purpose |
|------|-------|---------|
| `DT_CROWD_ANTICIPATE_TURNS` | 1 | Use smooth steering instead of direct corners |
| `DT_CROWD_OBSTACLE_AVOIDANCE` | 2 | Enable velocity-based obstacle avoidance |
| `DT_CROWD_SEPARATION` | 4 | Apply separation force from neighbors |
| `DT_CROWD_OPTIMIZE_VIS` | 8 | Optimize path with visibility raycasts |
| `DT_CROWD_OPTIMIZE_TOPO` | 16 | Optimize path topology periodically |

**Sources:** [DetourCrowd/Include/DetourCrowd.h:74-101](), [DetourCrowd/Include/DetourCrowd.h:185-192]()

## Movement Request State Machine

Each agent's movement request progresses through several states:

```mermaid
stateDiagram-v2
    [*] --> NONE: Initial state
    
    NONE --> REQUESTING: requestMoveTarget()
    NONE --> VELOCITY: requestMoveVelocity()
    
    REQUESTING --> VALID: Quick path found<br/>(partial search)
    REQUESTING --> WAITING_FOR_QUEUE: Need full pathfinding
    REQUESTING --> FAILED: Invalid target
    
    WAITING_FOR_QUEUE --> WAITING_FOR_PATH: Path request submitted<br/>to dtPathQueue
    
    WAITING_FOR_PATH --> VALID: Path computation<br/>succeeded
    WAITING_FOR_PATH --> REQUESTING: Path computation<br/>failed, retry
    WAITING_FOR_PATH --> FAILED: Path failed,<br/>invalid target
    
    VALID --> REQUESTING: Replan needed<br/>(path invalid)
    VALID --> NONE: resetMoveTarget()
    
    VELOCITY --> NONE: resetMoveTarget()
    
    FAILED --> REQUESTING: requestMoveTarget()<br/>(new target)
    FAILED --> NONE: resetMoveTarget()
```

**Movement Request States:**

| State | Enum | Description |
|-------|------|-------------|
| `NONE` | `DT_CROWDAGENT_TARGET_NONE` | No active movement request |
| `FAILED` | `DT_CROWDAGENT_TARGET_FAILED` | Movement request failed |
| `VALID` | `DT_CROWDAGENT_TARGET_VALID` | Valid path to target |
| `REQUESTING` | `DT_CROWDAGENT_TARGET_REQUESTING` | Quick path search in progress |
| `WAITING_FOR_QUEUE` | `DT_CROWDAGENT_TARGET_WAITING_FOR_QUEUE` | Waiting for pathfinding slot |
| `WAITING_FOR_PATH` | `DT_CROWDAGENT_TARGET_WAITING_FOR_PATH` | Pathfinding in progress |
| `VELOCITY` | `DT_CROWDAGENT_TARGET_VELOCITY` | Direct velocity control |

**Sources:** [DetourCrowd/Include/DetourCrowd.h:103-112](), [DetourCrowd/Source/DetourCrowd.cpp:677-903]()

## The Update Loop

The `dtCrowd::update()` method executes a multi-phase simulation loop each frame. Each phase processes all active agents:

```mermaid
graph TB
    Start[dtCrowd::update dt]
    
    Start --> GetActive["Get active agents<br/>getActiveAgents()"]
    
    GetActive --> Phase1["Phase 1: Path Validity<br/>checkPathValidity()"]
    Phase1 --> Phase2["Phase 2: Move Requests<br/>updateMoveRequest()"]
    Phase2 --> Phase3["Phase 3: Topology Opt<br/>updateTopologyOptimization()"]
    
    Phase3 --> Phase4["Phase 4: Register Agents<br/>m_grid->addItem()"]
    Phase4 --> Phase5["Phase 5: Update Boundaries<br/>boundary.update()"]
    Phase5 --> Phase6["Phase 6: Find Neighbors<br/>getNeighbours()"]
    
    Phase6 --> Phase7["Phase 7: Find Corners<br/>corridor.findCorners()"]
    Phase7 --> Phase8["Phase 8: Path Visibility<br/>corridor.optimizePathVisibility()"]
    Phase8 --> Phase9["Phase 9: Off-Mesh Check<br/>overOffmeshConnection()"]
    
    Phase9 --> Phase10["Phase 10: Calculate Steering<br/>calcSmoothSteerDirection()"]
    Phase10 --> Phase11["Phase 11: Separation Forces<br/>Apply separation weight"]
    Phase11 --> Phase12["Phase 12: Velocity Planning<br/>m_obstacleQuery->sampleVelocity()"]
    
    Phase12 --> Phase13["Phase 13: Integration<br/>integrate() - Update position"]
    Phase13 --> Phase14["Phase 14: Collision Resolution<br/>4 iterations of agent-agent"]
    Phase14 --> Phase15["Phase 15: Move Corridors<br/>corridor.movePosition()"]
    
    Phase15 --> Phase16["Phase 16: Off-Mesh Animation<br/>Update dtCrowdAgentAnimation"]
    
    Phase16 --> End[End Update]
```

**Update Loop Phases:**

| Phase | Function | Purpose |
|-------|----------|---------|
| 1 | `checkPathValidity()` | Validate agent and target positions on navmesh |
| 2 | `updateMoveRequest()` | Process path requests and async pathfinding |
| 3 | `updateTopologyOptimization()` | Periodically optimize path topology |
| 4 | Grid Registration | Register agents to `dtProximityGrid` |
| 5 | Boundary Update | Update `dtLocalBoundary` for each agent |
| 6 | Neighbor Query | Find nearby agents using proximity grid |
| 7 | Corner Finding | Extract steering corners from path corridor |
| 8 | Visibility Optimization | Shortcut path with raycasts (optional) |
| 9 | Off-Mesh Detection | Check if agent reached off-mesh connection |
| 10 | Steering Calculation | Compute desired velocity toward corners |
| 11 | Separation | Apply separation forces from neighbors |
| 12 | Velocity Planning | Sample collision-free velocity |
| 13 | Integration | Update position based on velocity |
| 14 | Collision Resolution | Resolve agent-agent penetrations |
| 15 | Corridor Movement | Move corridor position on navmesh |
| 16 | Off-Mesh Animation | Animate agents on off-mesh connections |

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:1046-1430]()

### Phase 1: Path Validity Checking

The first phase validates that both the agent's current position and target remain on valid navmesh:

```mermaid
graph TB
    Start[checkPathValidity]
    
    Start --> CheckCurrent["Check agent position<br/>isValidPolyRef(agentRef)"]
    
    CheckCurrent -->|Invalid| Reposition["Find nearest poly<br/>findNearestPoly()"]
    CheckCurrent -->|Valid| CheckTarget
    
    Reposition -->|Found| FixStart["corridor.fixPathStart()<br/>Update position"]
    Reposition -->|Not found| SetInvalid["state = INVALID<br/>corridor.reset()"]
    
    FixStart --> Replan1[Mark for replan]
    
    CheckTarget["Check target position<br/>isValidPolyRef(targetRef)"]
    
    CheckTarget -->|Invalid| RepositionTarget["Find nearest poly for target<br/>findNearestPoly()"]
    CheckTarget -->|Valid| CheckCorridor
    
    RepositionTarget -->|Found| Replan2[Mark for replan]
    RepositionTarget -->|Not found| FailTarget["targetState = NONE"]
    
    CheckCorridor["Check corridor validity<br/>corridor.isValid()"]
    
    CheckCorridor -->|Invalid| Replan3[Mark for replan]
    CheckCorridor -->|Valid| CheckDistance
    
    CheckDistance["Check distance to target<br/>corridor.getPathCount()"]
    
    CheckDistance -->|Too close but not at target| Replan4[Mark for replan]
    CheckDistance -->|OK| Continue
    
    Replan1 --> RequestReplan
    Replan2 --> RequestReplan
    Replan3 --> RequestReplan
    Replan4 --> RequestReplan
    
    RequestReplan["requestMoveTargetReplan()"]
    RequestReplan --> Continue[Continue]
    
    SetInvalid --> End
    FailTarget --> End
    Continue --> End[End]
```

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:940-1044]()

### Phase 2: Movement Request Processing

This phase handles pathfinding requests, including quick searches and asynchronous full pathfinding:

```mermaid
graph TB
    Start[updateMoveRequest]
    
    Start --> CheckState["For each agent<br/>Check targetState"]
    
    CheckState -->|REQUESTING| QuickSearch["Quick sliced search<br/>initSlicedFindPath()<br/>updateSlicedFindPath(20)"]
    
    QuickSearch --> Finalize["finalizeSlicedFindPath()"]
    
    Finalize -->|Path reaches target| SetValid["targetState = VALID<br/>corridor.setCorridor()"]
    Finalize -->|Partial path| QueueFull["targetState = WAITING_FOR_QUEUE"]
    
    QueueFull --> AddQueue["Add to path queue<br/>m_pathq.request()"]
    
    AddQueue --> SetWaiting["targetState = WAITING_FOR_PATH"]
    
    CheckState -->|WAITING_FOR_PATH| PollQueue["Poll path queue<br/>m_pathq.getRequestStatus()"]
    
    PollQueue -->|Success| GetResult["m_pathq.getPathResult()"]
    PollQueue -->|Failed| Retry["targetState = REQUESTING"]
    PollQueue -->|In progress| Continue
    
    GetResult --> MergePath["Merge with existing corridor<br/>Handle path changes"]
    
    MergePath --> SetValid2["targetState = VALID<br/>corridor.setCorridor()"]
    
    Start --> UpdateQueue["m_pathq.update(100)<br/>Process async requests"]
    
    SetValid --> End[End]
    SetWaiting --> End
    SetValid2 --> End
    Retry --> End
    Continue --> End
    UpdateQueue --> End
```

**Key Implementation Details:**

- Quick search attempts to find path in 20 iterations using sliced pathfinding
- If quick search doesn't reach target, request is queued for full async pathfinding
- `dtPathQueue` processes up to 100 iterations of pathfinding per update
- Completed paths are merged with the agent's existing corridor
- Path merging handles cases where agent moved during pathfinding

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:677-904]()

### Phase 10-11: Steering and Separation

Steering calculates the desired velocity toward the target, with optional separation forces:

```mermaid
graph LR
    Start[For each agent]
    
    Start --> CheckTarget{targetState?}
    
    CheckTarget -->|VELOCITY| CopyVel["dvel = targetPos<br/>Direct velocity control"]
    
    CheckTarget -->|Other| CalcSteer{Update flags?}
    
    CalcSteer -->|ANTICIPATE_TURNS| Smooth["calcSmoothSteerDirection()<br/>Blend toward next 2 corners"]
    
    CalcSteer -->|Default| Straight["calcStraightSteerDirection()<br/>Direct to first corner"]
    
    Smooth --> Speed["Calculate speed scale<br/>Slow down near goal"]
    Straight --> Speed
    
    Speed --> SetSpeed["dvel = direction * maxSpeed * scale"]
    
    SetSpeed --> CheckSep{SEPARATION flag?}
    CopyVel --> CheckSep
    
    CheckSep -->|No| End[Continue]
    
    CheckSep -->|Yes| CalcSep["For each neighbor:<br/>Calculate repulsion force"]
    
    CalcSep --> ApplySep["dvel += separation forces<br/>Clamp to maxSpeed"]
    
    ApplySep --> End
```

**Smooth Steering vs Straight Steering:**

- **Straight:** Steers directly toward first corner
- **Smooth:** Blends between first and second corners based on distance, producing smoother turns

**Separation Force Calculation:**

```
For each neighbor within collisionQueryRange:
    diff = agentPos - neighborPos
    dist = length(diff)
    weight = separationWeight * (1 - (dist / collisionQueryRange)²)
    disp += (diff / dist) * weight
```

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:1178-1255](), [DetourCrowd/Source/DetourCrowd.cpp:104-145]()

### Phase 12: Velocity Planning

When `DT_CROWD_OBSTACLE_AVOIDANCE` is enabled, the system samples multiple velocities to find the safest option:

```mermaid
graph TB
    Start[For each agent]
    
    Start --> CheckFlag{OBSTACLE_AVOIDANCE?}
    
    CheckFlag -->|No| DirectCopy["nvel = dvel<br/>Use desired velocity directly"]
    
    CheckFlag -->|Yes| Reset["m_obstacleQuery->reset()"]
    
    Reset --> AddNeighbors["For each neighbor:<br/>addCircle(pos, radius, vel, dvel)"]
    
    AddNeighbors --> AddSegments["For each boundary segment:<br/>addSegment(start, end)"]
    
    AddSegments --> Sample["sampleVelocityAdaptive()<br/>Test velocity samples"]
    
    Sample --> StoreBest["nvel = best safe velocity"]
    
    StoreBest --> End[Continue]
    DirectCopy --> End
```

The velocity planning system:
1. Adds all nearby agents as circular obstacles
2. Adds nearby navmesh boundaries as line segments
3. Samples velocities in a grid or adaptive pattern
4. Evaluates each sample for:
   - Time to collision with obstacles
   - Alignment with desired velocity
   - Alignment with current velocity
5. Selects the velocity with the best weighted score

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:1257-1312]()

### Phase 13: Integration

Position integration applies the planned velocity with acceleration constraints:

```mermaid
graph LR
    Start[integrate]
    
    Start --> CalcDelta["dv = nvel - vel<br/>Calculate velocity change"]
    
    CalcDelta --> Clamp["Clamp dv to maxAcceleration * dt"]
    
    Clamp --> ApplyDelta["vel += dv"]
    
    ApplyDelta --> CheckVel{vel > 0.0001?}
    
    CheckVel -->|Yes| Move["npos += vel * dt<br/>Update position"]
    
    CheckVel -->|No| Zero["vel = 0<br/>Agent stopped"]
    
    Move --> End[End]
    Zero --> End
```

**Key Point:** Acceleration is constrained by `dtCrowdAgentParams::maxAcceleration`, preventing instant velocity changes and creating smooth motion.

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:58-74](), [DetourCrowd/Source/DetourCrowd.cpp:1314-1321]()

### Phase 14-15: Collision Resolution and Corridor Movement

After integration, agents may overlap. The system resolves these collisions and updates path corridors:

```mermaid
graph TB
    Start[4 collision iterations]
    
    Start --> CheckOverlap["For each agent pair:<br/>Check if overlapping"]
    
    CheckOverlap -->|Overlapping| CalcDisp["Calculate displacement<br/>based on overlap depth"]
    
    CalcDisp --> AccumDisp["Accumulate in agent.disp"]
    
    AccumDisp --> Next1[Next pair]
    CheckOverlap -->|Not overlapping| Next1
    
    Next1 --> AllChecked{All pairs?}
    
    AllChecked -->|No| CheckOverlap
    AllChecked -->|Yes| ApplyDisp["For each agent:<br/>npos += disp * 0.7"]
    
    ApplyDisp --> NextIter{More iterations?}
    
    NextIter -->|Yes| Start
    NextIter -->|No| MoveCorridor["For each agent:<br/>corridor.movePosition(npos)"]
    
    MoveCorridor --> End[End]
```

**Collision Resolution Details:**

- 4 iterations of iterative collision resolution
- Displacement scaled by `COLLISION_RESOLVE_FACTOR = 0.7`
- After resolution, `dtPathCorridor::movePosition()` updates the corridor along the navmesh
- `movePosition()` uses `moveAlongSurface()` to project the new position onto valid navmesh

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:1323-1387](), [DetourCrowd/Source/DetourPathCorridor.cpp:439-462]()

## Integration with Detour Pathfinding

DetourCrowd uses several Detour components to operate on the navigation mesh:

```mermaid
graph TB
    subgraph "DetourCrowd"
        Crowd[dtCrowd]
        Agent[dtCrowdAgent]
        Corridor[dtPathCorridor]
        PathQueue[dtPathQueue]
    end
    
    subgraph "Detour Core"
        NavMesh[dtNavMesh]
        NavQuery[dtNavMeshQuery]
        Filter[dtQueryFilter]
    end
    
    subgraph "Operations"
        FindPath[findPath /<br/>slicedFindPath]
        MoveAlong[moveAlongSurface]
        RayCast[raycast]
        FindNearest[findNearestPoly]
        GetHeight[getPolyHeight]
        FindCorners[findStraightPath]
    end
    
    Crowd --> NavQuery
    PathQueue --> NavQuery
    Corridor --> NavQuery
    Agent --> Filter
    
    NavQuery --> NavMesh
    NavQuery --> FindPath
    NavQuery --> MoveAlong
    NavQuery --> RayCast
    NavQuery --> FindNearest
    NavQuery --> GetHeight
    NavQuery --> FindCorners
    
    Filter --> NavQuery
```

**Key Integration Points:**

| Operation | Method | Purpose |
|-----------|--------|---------|
| Agent Placement | `findNearestPoly()` | Find valid navmesh position for new agents |
| Path Request | `initSlicedFindPath()` | Start quick or async path search |
| Path Result | `finalizeSlicedFindPath()` | Complete path search and get results |
| Corridor Movement | `moveAlongSurface()` | Project agent position onto navmesh |
| Height Adjustment | `getPolyHeight()` | Get correct height on polygon |
| Corner Extraction | `findStraightPath()` | Get steering points from path |
| Visibility Opt | `raycast()` | Check if target is visible for shortcuts |
| Validity Check | `isValidPolyRef()` | Verify polygon still valid |

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:426-427](), [DetourCrowd/Source/DetourCrowd.cpp:534](), [DetourCrowd/Source/DetourCrowd.cpp:707-718](), [DetourCrowd/Source/DetourPathCorridor.cpp:261-262](), [DetourCrowd/Source/DetourPathCorridor.cpp:336]()

## Asynchronous Pathfinding with dtPathQueue

Long-distance pathfinding is expensive. DetourCrowd uses `dtPathQueue` to process path requests incrementally over multiple frames:

```mermaid
graph TB
    subgraph "Path Request Lifecycle"
        Request[Agent requests path]
        Request --> Submit["dtPathQueue::request()<br/>Returns dtPathQueueRef"]
        Submit --> Queue["Added to m_queue<br/>status = 0"]
        
        Queue --> Update1["dtCrowd::update() calls<br/>dtPathQueue::update(100)"]
        
        Update1 --> Process["For each request:<br/>initSlicedFindPath()"]
        Process --> Iterate["updateSlicedFindPath()<br/>Process up to 100 iters"]
        
        Iterate --> Complete{Complete?}
        
        Complete -->|No| Update2["Next dtCrowd::update()"]
        Update2 --> Iterate
        
        Complete -->|Yes| Finalize["finalizeSlicedFindPath()<br/>Store result in m_queue[i].path"]
        
        Finalize --> Poll["Agent polls:<br/>getRequestStatus()"]
        Poll --> Retrieve["Agent retrieves:<br/>getPathResult()"]
        
        Retrieve --> Free["Free request slot<br/>ref = DT_PATHQ_INVALID"]
    end
```

**dtPathQueue Configuration:**

- Maximum queue size: `MAX_QUEUE = 8` [DetourCrowd/Include/DetourPathQueue.h:32]()
- Maximum path size: 256 polygons (configurable)
- Node pool size: 4096 nodes (configurable)
- Iterations per update: 100 (fixed in `dtCrowd::update()`)

**Keep-Alive Mechanism:**

- Completed paths remain in queue for retrieval
- If not retrieved within `MAX_KEEP_ALIVE = 2` update ticks, slot is freed
- Prevents memory leaks from abandoned requests

**Sources:** [DetourCrowd/Source/DetourPathQueue.cpp:53-75](), [DetourCrowd/Source/DetourPathQueue.cpp:77-133](), [DetourCrowd/Source/DetourPathQueue.cpp:135-200](), [DetourCrowd/Source/DetourCrowd.cpp:48-51]()

## Proximity Grid and Neighbor Queries

The `dtProximityGrid` enables fast spatial queries for neighbor detection:

```mermaid
graph LR
    subgraph "Proximity Grid"
        Grid[dtProximityGrid]
        Cells["2D spatial hash grid<br/>Cell size = maxAgentRadius * 3"]
    end
    
    subgraph "Per Update"
        Clear[Clear grid]
        Clear --> Register["For each agent:<br/>addItem(agentIdx, bounds)"]
        Register --> Query["For each agent:<br/>queryItems(range) -> neighbors"]
    end
    
    subgraph "Neighbor Processing"
        Query --> Filter["Filter by height<br/>Check vertical overlap"]
        Filter --> Sort["Sort by distance"]
        Sort --> Limit["Keep nearest 6 neighbors"]
    end
    
    Grid --> Cells
    Grid --> Clear
    Limit --> Agent[Store in agent.neis]
```

**Neighbor Query Process:**

1. **Grid Registration** (Phase 4):
   ```
   For each active agent:
       bounds = [npos.x - radius, npos.z - radius, 
                 npos.x + radius, npos.z + radius]
       m_grid->addItem(agentIndex, bounds)
   ```

2. **Neighbor Query** (Phase 6):
   ```
   queryItems(pos.x - range, pos.z - range,
              pos.x + range, pos.z + range)
   ```

3. **Filtering**:
   - Check vertical height overlap: `|pos.y - neighbor.y| < (height + neighbor.height) / 2`
   - Calculate 2D distance: `sqrt((pos.x - neighbor.x)² + (pos.z - neighbor.z)²)`
   - Keep only neighbors within `collisionQueryRange`

4. **Sorting and Limiting**:
   - Sort by distance
   - Keep at most `DT_CROWDAGENT_MAX_NEIGHBOURS = 6` closest

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:1064-1096](), [DetourCrowd/Source/DetourCrowd.cpp:187-218]()

## Performance Characteristics

DetourCrowd performance depends on several factors:

**Computational Complexity per Update:**

| Operation | Complexity | Notes |
|-----------|------------|-------|
| Path Validity | O(N * 10) | 10 polygons checked per agent |
| Move Requests | O(M * 100) | M agents with active requests, 100 path iters |
| Topology Opt | O(1 * 32) | Max 1 agent, 32 iterations |
| Grid Registration | O(N) | All active agents |
| Neighbor Query | O(N * K) | K = grid cell occupancy |
| Corner Finding | O(N * 4) | 4 corners max per agent |
| Visibility Opt | O(N_opt) | Only agents with OPTIMIZE_VIS |
| Steering | O(N) | All walking agents |
| Velocity Sampling | O(N_avoid * S) | N_avoid with OBSTACLE_AVOIDANCE, S samples |
| Integration | O(N) | All walking agents |
| Collision Resolution | O(N² * 4) | 4 iterations, all agent pairs |
| Corridor Movement | O(N) | All walking agents |

**Scalability Guidelines:**

- **Recommended max agents:** 20-30 active agents
- **Target frame budget:** 0.5ms per update at 25 agents
- **Primary bottlenecks:**
  - Collision resolution: O(N²) with all agent pairs
  - Velocity sampling: Can test 33×33 = 1089 samples per agent with grid sampling
  - Asynchronous pathfinding: Shared 100 iteration budget

**Optimization Strategies:**

1. Disable features per agent based on needs:
   - Remove `DT_CROWD_OBSTACLE_AVOIDANCE` for simple agents
   - Remove `DT_CROWD_SEPARATION` if not needed
   - Disable visibility/topology optimization if path quality sufficient

2. Use lower obstacle avoidance quality settings
3. Increase `collisionQueryRange` less for less important agents
4. Spatial partitioning limits neighbor queries to nearby agents

**Sources:** [DetourCrowd/Include/DetourCrowd.h:416-420](), [DetourCrowd/Source/DetourCrowd.cpp:1046-1430]()

---

# Page: Crowd Manager and Agent Lifecycle

# Crowd Manager and Agent Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DetourCrowd/Include/DetourCrowd.h
- DetourCrowd/Include/DetourLocalBoundary.h
- DetourCrowd/Include/DetourPathCorridor.h
- DetourCrowd/Source/DetourCrowd.cpp
- DetourCrowd/Source/DetourLocalBoundary.cpp
- DetourCrowd/Source/DetourPathCorridor.cpp
- DetourCrowd/Source/DetourPathQueue.cpp

</details>



This document describes the `dtCrowd` manager class, which handles initialization, lifecycle management, and movement requests for multiple agents. It covers agent creation and destruction, configuration parameters, and the state machines that control agent behavior. For information about path corridor management and local steering, see [Path Corridors and Local Steering](#4.2). For details on collision avoidance and velocity planning, see [Velocity Planning and Collision Avoidance](#4.3).

## Crowd Manager Overview

The `dtCrowd` class is the central manager for multi-agent simulation in DetourCrowd. It maintains a pool of agents, coordinates pathfinding requests, and orchestrates the overall crowd simulation update cycle.

**Sources:** [DetourCrowd/Include/DetourCrowd.h:203-355](), [DetourCrowd/Source/DetourCrowd.cpp:293-329]()

### Key Responsibilities

| Responsibility | Description |
|----------------|-------------|
| **Agent Pool Management** | Maintains a fixed-size pool of `dtCrowdAgent` objects, reusing slots when agents are removed |
| **Pathfinding Coordination** | Routes pathfinding requests through `dtPathQueue` for asynchronous processing |
| **Spatial Partitioning** | Uses `dtProximityGrid` to efficiently query nearby agents for collision avoidance |
| **Obstacle Avoidance** | Manages shared `dtObstacleAvoidanceQuery` and multiple avoidance parameter configurations |
| **Update Orchestration** | Coordinates the multi-phase update cycle that advances all active agents |

**Sources:** [DetourCrowd/Include/DetourCrowd.h:205-229]()

## Crowd Manager Initialization

### Initialization Process

The crowd manager must be initialized before use with `dtCrowd::init()`, which allocates resources for a specified maximum number of agents:

```mermaid
graph TB
    Init["dtCrowd::init()"]
    Params["maxAgents, maxAgentRadius, nav"]
    
    Init --> Params
    
    Params --> Grid["dtProximityGrid<br/>Spatial partitioning"]
    Params --> ObstQuery["dtObstacleAvoidanceQuery<br/>Velocity planning"]
    Params --> PathQueue["dtPathQueue<br/>Async pathfinding"]
    Params --> NavQuery["dtNavMeshQuery<br/>Local queries"]
    Params --> AgentPool["m_agents array<br/>Agent pool"]
    Params --> ActiveList["m_activeAgents array<br/>Active agent pointers"]
    Params --> AnimPool["m_agentAnims array<br/>Offmesh animations"]
    
    Grid --> Success["init() returns true"]
    ObstQuery --> Success
    PathQueue --> Success
    NavQuery --> Success
    AgentPool --> Success
    ActiveList --> Success
    AnimPool --> Success
```

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:381-462]()

### Resource Allocation

The `init()` method allocates the following resources:

| Resource | Type | Size | Purpose |
|----------|------|------|---------|
| `m_agents` | `dtCrowdAgent` array | `maxAgents` | Pool of all agent slots |
| `m_activeAgents` | `dtCrowdAgent*` array | `maxAgents` | Pointers to active agents only |
| `m_agentAnims` | `dtCrowdAgentAnimation` array | `maxAgents` | Animation state for off-mesh connections |
| `m_grid` | `dtProximityGrid` | `maxAgents*4` cells | Spatial grid for neighbor queries |
| `m_obstacleQuery` | `dtObstacleAvoidanceQuery` | 6 circles, 8 segments | Velocity sampling workspace |
| `m_pathResult` | `dtPolyRef` array | 256 polygons | Temporary buffer for path merging |
| `m_navquery` | `dtNavMeshQuery` | 512 nodes | Local pathfinding queries |
| `m_pathq` | `dtPathQueue` | 4096 nodes | Asynchronous pathfinding queue |

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:381-462]()

### Obstacle Avoidance Parameters

The crowd maintains up to `DT_CROWD_MAX_OBSTAVOIDANCE_PARAMS` (8) different avoidance configurations. Default parameters are initialized in `init()`:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `velBias` | 0.4 | Bias toward current velocity |
| `weightDesVel` | 2.0 | Weight for desired velocity |
| `weightCurVel` | 0.75 | Weight for current velocity |
| `weightSide` | 0.75 | Weight for side preference |
| `weightToi` | 2.5 | Weight for time-of-impact |
| `horizTime` | 2.5 | Prediction horizon in seconds |
| `gridSize` | 33 | Velocity sample grid dimension |
| `adaptiveDivs` | 7 | Adaptive sampling divisions |
| `adaptiveRings` | 2 | Adaptive sampling rings |
| `adaptiveDepth` | 5 | Adaptive sampling depth |

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:403-418]()

## Agent Structure and Configuration

### dtCrowdAgent Structure

Each agent in the pool is represented by a `dtCrowdAgent` structure:

```mermaid
graph LR
    Agent["dtCrowdAgent"]
    
    Agent --> State["state: CrowdAgentState<br/>INVALID/WALKING/OFFMESH"]
    Agent --> Active["active: bool<br/>Is slot in use"]
    Agent --> Partial["partial: bool<br/>Path incomplete"]
    
    Agent --> Corridor["corridor: dtPathCorridor<br/>Path management"]
    Agent --> Boundary["boundary: dtLocalBoundary<br/>Collision walls"]
    
    Agent --> Position["npos[3]: float<br/>Current position"]
    Agent --> Vel["vel[3]: float<br/>Actual velocity"]
    Agent --> NVel["nvel[3]: float<br/>Planned velocity"]
    Agent --> DVel["dvel[3]: float<br/>Desired velocity"]
    
    Agent --> Target["targetRef: dtPolyRef<br/>targetPos[3]: float<br/>targetState: MoveRequestState"]
    
    Agent --> Neighbors["neis[6]: dtCrowdNeighbour<br/>nneis: int"]
    Agent --> Corners["cornerVerts[12]: float<br/>cornerFlags[4]: byte<br/>cornerPolys[4]: dtPolyRef<br/>ncorners: int"]
    
    Agent --> Params["params: dtCrowdAgentParams<br/>Configuration"]
```

**Sources:** [DetourCrowd/Include/DetourCrowd.h:116-172]()

### dtCrowdAgentParams Configuration

The `dtCrowdAgentParams` structure defines agent behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `radius` | `float` | Agent radius for collision detection [Limit: >= 0] |
| `height` | `float` | Agent height for vertical clearance [Limit: > 0] |
| `maxAcceleration` | `float` | Maximum acceleration when adjusting velocity [Limit: >= 0] |
| `maxSpeed` | `float` | Maximum speed the agent can move [Limit: >= 0] |
| `collisionQueryRange` | `float` | Range for querying nearby obstacles and agents [Limit: > 0] |
| `pathOptimizationRange` | `float` | Range for path visibility optimization [Limit: > 0] |
| `separationWeight` | `float` | Weight for separation force from other agents [Limit: >= 0] |
| `updateFlags` | `unsigned char` | Combination of `UpdateFlags` bits |
| `obstacleAvoidanceType` | `unsigned char` | Index into obstacle avoidance parameter array [Limit: 0-7] |
| `queryFilterType` | `unsigned char` | Index into query filter array [Limit: 0-15] |
| `userData` | `void*` | User-defined data pointer |

**Sources:** [DetourCrowd/Include/DetourCrowd.h:74-101]()

### Update Flags

The `updateFlags` field controls optional steering behaviors:

| Flag | Value | Description |
|------|-------|-------------|
| `DT_CROWD_ANTICIPATE_TURNS` | 1 | Use smooth steering that anticipates turns |
| `DT_CROWD_OBSTACLE_AVOIDANCE` | 2 | Enable velocity-based obstacle avoidance |
| `DT_CROWD_SEPARATION` | 4 | Apply separation force to avoid crowding |
| `DT_CROWD_OPTIMIZE_VIS` | 8 | Optimize path visibility with raycasts |
| `DT_CROWD_OPTIMIZE_TOPO` | 16 | Optimize path topology with local searches |

**Sources:** [DetourCrowd/Include/DetourCrowd.h:185-192]()

## Agent Lifecycle

### Agent Pool Management

The crowd uses a fixed-size pool where agents are added and removed dynamically:

```mermaid
graph TB
    Pool["Agent Pool<br/>m_agents[maxAgents]"]
    
    Pool --> Slot0["Slot 0<br/>active=false"]
    Pool --> Slot1["Slot 1<br/>active=true<br/>Agent A"]
    Pool --> Slot2["Slot 2<br/>active=false"]
    Pool --> Slot3["Slot 3<br/>active=true<br/>Agent B"]
    Pool --> SlotN["Slot N-1<br/>active=true<br/>Agent C"]
    
    AddAgent["addAgent()"]
    RemoveAgent["removeAgent()"]
    
    AddAgent -->|"Find first<br/>active=false"| Slot0
    AddAgent -->|"Find first<br/>active=false"| Slot2
    
    RemoveAgent -->|"Set<br/>active=false"| Slot1
    RemoveAgent -->|"Set<br/>active=false"| Slot3
    
    GetActive["getActiveAgents()"]
    Slot1 --> GetActive
    Slot3 --> GetActive
    SlotN --> GetActive
    
    style Slot0 fill:#eee
    style Slot2 fill:#eee
```

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:511-578]()

### Adding Agents

The `addAgent()` method finds an available slot and initializes a new agent:

```mermaid
sequenceDiagram
    participant Client
    participant dtCrowd
    participant NavQuery as m_navquery
    participant Corridor as agent.corridor
    participant Boundary as agent.boundary
    
    Client->>dtCrowd: addAgent(pos, params)
    
    dtCrowd->>dtCrowd: Find empty slot<br/>(active=false)
    
    alt No empty slot
        dtCrowd-->>Client: return -1
    else Slot found
        dtCrowd->>dtCrowd: Copy params to agent
        dtCrowd->>NavQuery: findNearestPoly(pos)
        NavQuery-->>dtCrowd: nearest, ref
        
        dtCrowd->>Corridor: reset(ref, nearest)
        dtCrowd->>Boundary: reset()
        
        dtCrowd->>dtCrowd: Initialize state:<br/>topologyOptTime = 0<br/>targetReplanTime = 0<br/>nneis = 0<br/>dvel = nvel = vel = 0<br/>desiredSpeed = 0
        
        alt ref valid
            dtCrowd->>dtCrowd: state = WALKING
        else ref invalid
            dtCrowd->>dtCrowd: state = INVALID
        end
        
        dtCrowd->>dtCrowd: targetState = TARGET_NONE<br/>active = true
        
        dtCrowd-->>Client: return agent_index
    end
```

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:511-566]()

### Key Initialization Steps

When an agent is added, the following initialization occurs:

1. **Position Placement**: The requested position is projected onto the navigation mesh using `findNearestPoly()` with half-extents `[maxAgentRadius*2, maxAgentRadius*1.5, maxAgentRadius*2]`
2. **Corridor Reset**: The `dtPathCorridor` is initialized with a single-polygon path at the projected position
3. **Boundary Reset**: The `dtLocalBoundary` is cleared
4. **State Initialization**: 
   - `state` set to `DT_CROWDAGENT_STATE_WALKING` if on navmesh, otherwise `DT_CROWDAGENT_STATE_INVALID`
   - `targetState` set to `DT_CROWDAGENT_TARGET_NONE`
   - All velocities set to zero
   - Neighbor count reset to zero

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:526-565]()

### Removing Agents

Agent removal is simple and immediate:

```mermaid
graph LR
    RemoveAgent["removeAgent(idx)"]
    CheckIdx["idx >= 0 &&<br/>idx < maxAgents"]
    SetInactive["m_agents[idx]<br/>.active = false"]
    
    RemoveAgent --> CheckIdx
    CheckIdx -->|Valid| SetInactive
    CheckIdx -->|Invalid| Return["return"]
    SetInactive --> Return
```

The agent slot remains allocated and can be reused by a subsequent `addAgent()` call. The slot retains its `dtPathCorridor` and other resources for reuse.

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:572-578]()

### Updating Agent Parameters

Agent parameters can be updated dynamically using `updateAgentParameters()`:

**Note:** The crowd manager owns agent positions. You cannot update an active agent's position directly. If you need to reposition an agent, you must remove and re-add it.

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:501-506](), [DetourCrowd/Include/DetourCrowd.h:314-316]()

## Agent State Machine

### CrowdAgentState

Each agent has a `state` field indicating its current navigation state:

```mermaid
stateDiagram-v2
    [*] --> INVALID: addAgent() fails<br/>to find navmesh
    
    INVALID --> WALKING: Path validity check<br/>repositions agent
    
    WALKING --> INVALID: Current position<br/>becomes invalid
    
    WALKING --> OFFMESH: Agent reaches<br/>off-mesh connection
    
    OFFMESH --> WALKING: Off-mesh animation<br/>completes
    
    OFFMESH --> INVALID: Off-mesh connection<br/>fails or blocked
```

**Sources:** [DetourCrowd/Include/DetourCrowd.h:65-70](), [DetourCrowd/Source/DetourCrowd.cpp:1137-1176]()

| State | Value | Description |
|-------|-------|-------------|
| `DT_CROWDAGENT_STATE_INVALID` | 0 | Agent is not on valid navmesh (e.g., outside mesh boundaries) |
| `DT_CROWDAGENT_STATE_WALKING` | 1 | Agent is traversing normal navigation mesh polygons |
| `DT_CROWDAGENT_STATE_OFFMESH` | 2 | Agent is traversing an off-mesh connection (teleport, jump, etc.) |

### MoveRequestState

The `targetState` field tracks the status of movement requests:

```mermaid
stateDiagram-v2
    [*] --> TARGET_NONE: Initial state or<br/>resetMoveTarget()
    
    TARGET_NONE --> TARGET_VELOCITY: requestMoveVelocity()
    TARGET_NONE --> TARGET_REQUESTING: requestMoveTarget()
    
    TARGET_VELOCITY --> TARGET_NONE: resetMoveTarget()
    TARGET_VELOCITY --> TARGET_REQUESTING: requestMoveTarget()
    
    TARGET_REQUESTING --> TARGET_VALID: Quick path search<br/>reaches target
    TARGET_REQUESTING --> TARGET_WAITING_FOR_QUEUE: Quick path search<br/>is partial
    TARGET_REQUESTING --> TARGET_FAILED: Path search fails
    
    TARGET_WAITING_FOR_QUEUE --> TARGET_WAITING_FOR_PATH: Request added<br/>to path queue
    TARGET_WAITING_FOR_QUEUE --> TARGET_REQUESTING: Queue full,<br/>retry next frame
    
    TARGET_WAITING_FOR_PATH --> TARGET_VALID: Path found
    TARGET_WAITING_FOR_PATH --> TARGET_FAILED: Path failed
    TARGET_WAITING_FOR_PATH --> TARGET_REQUESTING: Replan triggered<br/>by validity check
    
    TARGET_VALID --> TARGET_REQUESTING: Replan triggered<br/>by validity check
    TARGET_VALID --> TARGET_NONE: resetMoveTarget()
    
    TARGET_FAILED --> TARGET_REQUESTING: Target repositioned<br/>by validity check
    TARGET_FAILED --> TARGET_NONE: resetMoveTarget()
```

**Sources:** [DetourCrowd/Include/DetourCrowd.h:103-112](), [DetourCrowd/Source/DetourCrowd.cpp:677-902]()

| State | Value | Description |
|-------|-------|-------------|
| `DT_CROWDAGENT_TARGET_NONE` | 0 | No active movement request |
| `DT_CROWDAGENT_TARGET_FAILED` | 1 | Movement request failed (target unreachable or invalid) |
| `DT_CROWDAGENT_TARGET_VALID` | 2 | Valid path to target exists |
| `DT_CROWDAGENT_TARGET_REQUESTING` | 3 | Quick search in progress to establish initial path |
| `DT_CROWDAGENT_TARGET_WAITING_FOR_QUEUE` | 4 | Waiting for slot in async path queue |
| `DT_CROWDAGENT_TARGET_WAITING_FOR_PATH` | 5 | Async pathfinding in progress |
| `DT_CROWDAGENT_TARGET_VELOCITY` | 6 | Direct velocity control (no pathfinding) |

## Movement Requests

### Request Types

The crowd manager supports three types of movement requests:

```mermaid
graph TB
    Agent["dtCrowdAgent"]
    
    MoveTarget["requestMoveTarget()<br/>Navigate to position"]
    MoveVelocity["requestMoveVelocity()<br/>Direct velocity control"]
    ResetTarget["resetMoveTarget()<br/>Stop movement"]
    
    MoveTarget --> TargetRef["targetRef = ref<br/>targetPos = pos<br/>targetState = REQUESTING"]
    MoveVelocity --> VelControl["targetPos = vel<br/>targetState = VELOCITY"]
    ResetTarget --> None["targetRef = 0<br/>targetState = NONE<br/>dvel = 0"]
    
    TargetRef --> Agent
    VelControl --> Agent
    None --> Agent
```

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:607-662]()

### requestMoveTarget

Submits a pathfinding request to move the agent to a target position:

| Parameter | Description |
|-----------|-------------|
| `idx` | Agent index in the pool |
| `ref` | Polygon reference containing the target position |
| `pos` | Target position within the polygon |

**Processing:**
1. Sets `targetRef` and `targetPos` on the agent
2. Sets `targetState` to `DT_CROWDAGENT_TARGET_REQUESTING`
3. Will be processed in next `update()` call by `updateMoveRequest()`

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:607-627]()

### requestMoveVelocity

Sets the agent to move with a specified velocity vector (no pathfinding):

| Parameter | Description |
|-----------|-------------|
| `idx` | Agent index in the pool |
| `vel` | Desired velocity vector (not normalized) |

**Processing:**
1. Stores velocity in `targetPos` field (reused for velocity storage)
2. Sets `targetState` to `DT_CROWDAGENT_TARGET_VELOCITY`
3. Agent will move directly with this velocity (clamped by obstacles)

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:629-644]()

### resetMoveTarget

Clears any active movement request, stopping the agent:

| Parameter | Description |
|-----------|-------------|
| `idx` | Agent index in the pool |

**Processing:**
1. Clears `targetRef` and `targetPos`
2. Clears `dvel` (desired velocity)
3. Sets `targetState` to `DT_CROWDAGENT_TARGET_NONE`

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:646-662]()

### Movement Request Processing

Movement requests are processed during the `update()` cycle in `updateMoveRequest()`:

```mermaid
graph TB
    Start["updateMoveRequest()"]
    
    Start --> FireNew["Fire new requests<br/>(REQUESTING state)"]
    
    FireNew --> QuickSearch["Quick sliced path search<br/>(20 iterations)"]
    
    QuickSearch --> CheckResult{Result?}
    
    CheckResult -->|"Reaches target"| Valid["targetState = VALID<br/>Update corridor"]
    CheckResult -->|"Partial path"| Queue["targetState =<br/>WAITING_FOR_QUEUE"]
    CheckResult -->|"Failed"| Failed["targetState = FAILED"]
    
    Queue --> AddQueue["Add to path queue<br/>(up to 8 agents)"]
    AddQueue --> WaitPath["targetState =<br/>WAITING_FOR_PATH"]
    
    Start --> UpdateQueue["Update path queue<br/>(MAX_ITERS_PER_UPDATE)"]
    
    Start --> ProcessResults["Process completed<br/>path results"]
    
    ProcessResults --> MergePath["Merge new path<br/>with existing corridor"]
    MergePath --> UpdateTarget["Update agent corridor<br/>targetState = VALID"]
```

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:677-904]()

### Quick Search vs Full Search

The movement request system uses a two-tiered approach:

| Phase | Description | Max Iterations | Purpose |
|-------|-------------|----------------|---------|
| **Quick Search** | Immediate sliced pathfinding from current corridor position | 20 | Establish initial path quickly, handle simple requests |
| **Full Search** | Asynchronous pathfinding via `dtPathQueue` | Distributed across frames | Handle complex paths that exceed quick search limits |

When a quick search completes but doesn't reach the target (partial path), the agent transitions to `WAITING_FOR_QUEUE` and will be added to the async queue for a full search.

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:694-778]()

### Path Replanning

The crowd automatically triggers path replanning in several situations:

| Trigger | Condition | Action |
|---------|-----------|--------|
| Invalid current position | Agent position no longer on navmesh | Reposition and replan |
| Invalid target position | Target no longer on navmesh | Find nearest valid position and replan |
| Invalid corridor | Path corridor polygons become invalid | Mark for replan |
| Path too short | Corridor has < 10 polygons and doesn't reach target | Replan after delay (1 second) |
| Explicit replan request | `requestMoveTargetReplan()` called | Force immediate replan |

Replanning uses the same quick/full search mechanism but attempts to preserve as much of the existing path as possible using `finalizeSlicedFindPathPartial()`.

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:940-1044](), [DetourCrowd/Source/DetourCrowd.cpp:710-714]()

## Integration with Other Systems

The agent lifecycle integrates with several other DetourCrowd systems:

```mermaid
graph TB
    CrowdAgent["dtCrowdAgent"]
    
    CrowdAgent --> Corridor["dtPathCorridor<br/>Path management"]
    CrowdAgent --> Boundary["dtLocalBoundary<br/>Collision segments"]
    CrowdAgent --> Neighbors["dtCrowdNeighbour[6]<br/>Nearby agents"]
    CrowdAgent --> Corners["Corner buffers<br/>Steering waypoints"]
    
    Crowd["dtCrowd"]
    
    Crowd --> PathQueue["dtPathQueue<br/>Async pathfinding"]
    Crowd --> ProxGrid["dtProximityGrid<br/>Spatial queries"]
    Crowd --> ObstQuery["dtObstacleAvoidanceQuery<br/>Velocity planning"]
    Crowd --> NavQuery["dtNavMeshQuery<br/>Local searches"]
    
    PathQueue -.->|"Path results"| Corridor
    ProxGrid -.->|"Neighbor detection"| Neighbors
    NavQuery -.->|"Boundary segments"| Boundary
    NavQuery -.->|"Corner finding"| Corners
```

**Sources:** [DetourCrowd/Include/DetourCrowd.h:205-229](), [DetourCrowd/Include/DetourCrowd.h:116-172]()

### Relationship to Update Cycle

Agent lifecycle operations affect the crowd update cycle:

| Lifecycle Operation | Impact on Update |
|---------------------|------------------|
| `addAgent()` | Agent included in next `update()` if `active=true` and `state!=INVALID` |
| `removeAgent()` | Agent excluded from next `update()` (active flag cleared) |
| `requestMoveTarget()` | Triggers move request processing in next `updateMoveRequest()` |
| `updateAgentParameters()` | New parameters used immediately in next `update()` |

The update cycle consists of several phases executed in order:

1. `checkPathValidity()` - Validate and replan paths
2. `updateMoveRequest()` - Process movement requests  
3. `updateTopologyOptimization()` - Optimize path topology
4. Boundary and neighbor updates
5. Corner finding
6. Off-mesh connection handling
7. Steering calculation
8. Velocity planning
9. Integration and collision resolution

**Sources:** [DetourCrowd/Source/DetourCrowd.cpp:1046-1468]()

---

# Page: Path Corridors and Local Steering

# Path Corridors and Local Steering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DetourCrowd/Include/DetourCrowd.h
- DetourCrowd/Include/DetourLocalBoundary.h
- DetourCrowd/Include/DetourPathCorridor.h
- DetourCrowd/Source/DetourCrowd.cpp
- DetourCrowd/Source/DetourLocalBoundary.cpp
- DetourCrowd/Source/DetourPathCorridor.cpp
- DetourCrowd/Source/DetourPathQueue.cpp

</details>



This document describes the path corridor system and steering calculations in DetourCrowd. The path corridor (`dtPathCorridor`) manages a sliding window of navigation mesh polygons that constrains agent movement, while local steering computes movement directions based on upcoming path corners. These mechanisms work together to enable smooth agent navigation along planned paths.

## Overview

The path corridor system provides a fundamental abstraction for managing agent paths in DetourCrowd. Rather than tracking the entire path from start to goal, the system maintains a limited corridor of polygons (typically up to 256) that represents the agent's immediate path environment. This corridor automatically adjusts as the agent moves, handling inaccuracies in agent locomotion and dynamic path changes.

The path corridor and steering system architecture:

```mermaid
flowchart TB
    subgraph "Path Corridor and Steering System"
        direction TB
        A["dtPathCorridor<br/>m_path[]<br/>m_pos, m_target"] --> B["findCorners()<br/>cornerVerts[]<br/>cornerFlags[]"]
        B --> C["Steering Calculation<br/>calcSmoothSteerDirection()<br/>calcStraightSteerDirection()"]
        C --> D["dvel (Desired Velocity)"]
        A --> E["Path Optimization<br/>optimizePathVisibility()<br/>optimizePathTopology()"]
        E --> A
        F["movePosition()<br/>moveTargetPosition()"] --> A
    end
```

Sources: [DetourCrowd/Include/DetourPathCorridor.h:24-140](), [DetourCrowd/Include/DetourCrowd.h:116-172](), [DetourCrowd/Source/DetourCrowd.cpp:104-145]()

Each agent in the crowd (`dtCrowdAgent`) contains a `dtPathCorridor` instance that manages its path. The corridor system handles:

1. Maintaining a dynamic window of path polygons
2. Finding steering corners along the path
3. Optimizing the path for more efficient movement
4. Adjusting the corridor as agents move through the environment
5. Handling agent position and target updates

## The dtPathCorridor Class

The `dtPathCorridor` class is the core component for path management in DetourCrowd. Each agent maintains its own corridor instance that stores a sequence of connected navigation mesh polygons forming a path.

### Corridor Data Structure

The corridor maintains three primary pieces of data:

| Member | Type | Description |
|--------|------|-------------|
| `m_path` | `dtPolyRef*` | Array of polygon references forming the corridor |
| `m_pos` | `float[3]` | Current position in the first polygon |
| `m_target` | `float[3]` | Target position in the last polygon |
| `m_npath` | `int` | Current number of polygons in the corridor |
| `m_maxPath` | `int` | Maximum corridor capacity (typically 256) |

Sources: [DetourCrowd/Include/DetourPathCorridor.h:28-33]()

The corridor is initialized with `init()` to allocate the path buffer, then populated using `reset()` or `setCorridor()`:

```mermaid
flowchart LR
    subgraph "Corridor Initialization"
        A["init(maxPath)"] --> B["Allocate m_path buffer"]
        B --> C["reset(ref, pos)"]
        C --> D["Set single polygon corridor"]
        E["setCorridor(target, path, npath)"] --> F["Load full path"]
    end
```

Sources: [DetourCrowd/Source/DetourPathCorridor.cpp:215-224](), [DetourCrowd/Source/DetourPathCorridor.cpp:230-237](), [DetourCrowd/Source/DetourPathCorridor.cpp:511-520]()

### Corridor Path Limits

The corridor has a fixed capacity limit (typically 256 polygons). This design reflects the local nature of crowd management:

- Agents are intended for local movement within a limited area
- Long-distance paths require external planning with intermediate targets
- The 256 polygon limit is documented as a key constraint of the system

Sources: [DetourCrowd/Include/DetourCrowd.h:324-325]()

When paths exceed this limit, only the first 256 polygons are stored in the corridor, and the agent must be given new targets as it progresses.

## Corner Finding and Steering

The corridor's `findCorners()` method extracts steering waypoints from the path. These corners guide local steering calculations.

### Corner Extraction Process

The corner finding process converts the corridor polygon sequence into discrete steering targets:

```mermaid
flowchart TB
    subgraph "findCorners() Process"
        A["m_pos (agent position)"] --> B["dtNavMeshQuery::findStraightPath()"]
        C["m_target (corridor target)"] --> B
        D["m_path[] (corridor polygons)"] --> B
        B --> E["cornerVerts[]<br/>cornerFlags[]<br/>cornerPolys[]"]
        E --> F["Prune corners too close to position"]
        F --> G["Prune corners after off-mesh connection"]
        G --> H["Return corner count"]
    end
```

Sources: [DetourCrowd/Source/DetourPathCorridor.cpp:251-290]()

The method returns up to `maxCorners - 1` corners (due to internal optimizations). Key characteristics:

- Corners too close to the agent's current position (< 0.01 units) are removed
- Only corners up to the first off-mesh connection are returned
- Each corner includes a vertex position, flags, and polygon reference

### Steering Direction Calculation

Once corners are extracted, the crowd manager calculates steering direction using one of two methods:

#### Smooth Steering (Turn Anticipation)

The `calcSmoothSteerDirection()` function considers both the immediate and next corner to anticipate turns:

```mermaid
flowchart TB
    subgraph "calcSmoothSteerDirection()"
        A["cornerVerts[0] (p0)"] --> B["dir0 = p0 - agent.npos"]
        C["cornerVerts[1] (p1)"] --> D["dir1 = p1 - agent.npos"]
        B --> E["dir = dir0 - dir1 * len0 * 0.5"]
        D --> E
        E --> F["normalize(dir)"]
    end
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:104-133]()

This method blends the directions to the first and second corners, causing agents to begin turning before reaching the corner point.

#### Straight Steering (Direct Movement)

The `calcStraightSteerDirection()` function computes direction directly to the first corner:

Sources: [DetourCrowd/Source/DetourCrowd.cpp:135-145]()

The steering mode is selected by the `DT_CROWD_ANTICIPATE_TURNS` flag in `dtCrowdAgentParams::updateFlags`.

### Steering Integration in Update Cycle

During the crowd update cycle, steering calculation occurs after corners are found:

```mermaid
flowchart TB
    subgraph "Steering in Crowd Update"
        A["findCorners()"] --> B["Store in ag->cornerVerts<br/>ag->cornerFlags<br/>ag->cornerPolys"]
        B --> C{"DT_CROWD_ANTICIPATE_TURNS?"}
        C -->|"Yes"| D["calcSmoothSteerDirection()"]
        C -->|"No"| E["calcStraightSteerDirection()"]
        D --> F["dvel (desired velocity)"]
        E --> F
        F --> G["Apply speed scale near goal"]
        G --> H["ag->desiredSpeed<br/>ag->dvel"]
    end
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1098-1209]()

The desired velocity (`dvel`) is then scaled by the agent's maximum speed and adjusted for goal proximity:

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1204-1208]()

Agents slow down within `2 * radius` of their goal to create natural stopping behavior.

## Path Corridor Movement

The path corridor must adjust dynamically as agents move through the environment. The `dtPathCorridor` class provides two key methods for updating corridor positions.

### Moving the Agent Position

The `movePosition()` method updates the agent's current position within the corridor:

```mermaid
flowchart TB
    subgraph "movePosition() Process"
        A["npos (new position)"] --> B["dtNavMeshQuery::moveAlongSurface()"]
        C["m_path[0] (current polygon)"] --> B
        D["m_pos (old position)"] --> B
        B --> E["result position<br/>visited[] polygons"]
        E --> F["dtMergeCorridorStartMoved()"]
        F --> G["Update m_path[]<br/>Update m_pos"]
        G --> H["getPolyHeight() to adjust Y"]
    end
```

Sources: [DetourCrowd/Source/DetourPathCorridor.cpp:439-462]()

The method constrains movement to the navigation mesh surface and automatically adjusts the corridor:

1. `moveAlongSurface()` projects the new position onto the navmesh, tracking visited polygons
2. `dtMergeCorridorStartMoved()` merges visited polygons into the corridor path
3. The agent position is updated and clamped to the polygon height

This process ensures the corridor remains valid even when agent locomotion causes drift from the ideal path.

### Moving the Target Position

The `moveTargetPosition()` method updates the corridor's target (goal) position:

```mermaid
flowchart TB
    subgraph "moveTargetPosition() Process"
        A["npos (new target)"] --> B["dtNavMeshQuery::moveAlongSurface()"]
        C["m_path[m_npath-1] (last polygon)"] --> B
        D["m_target (old target)"] --> B
        B --> E["result position<br/>visited[] polygons"]
        E --> F["dtMergeCorridorEndMoved()"]
        F --> G["Update m_path[]<br/>Update m_target"]
    end
```

Sources: [DetourCrowd/Source/DetourPathCorridor.cpp:477-503]()

This is useful when the target is moving (e.g., following a moving entity) or when providing intermediate waypoints to agents.

### Path Merging Functions

Three specialized functions handle corridor path updates:

| Function | Purpose | Usage |
|----------|---------|-------|
| `dtMergeCorridorStartMoved` | Merges visited polygons at path start | Called by `movePosition()` |
| `dtMergeCorridorEndMoved` | Merges visited polygons at path end | Called by `moveTargetPosition()` |
| `dtMergeCorridorStartShortcut` | Applies shortcut to path start | Called by path optimization |

Sources: [DetourCrowd/Source/DetourPathCorridor.cpp:27-156]()

These functions ensure the corridor polygon sequence remains valid and connected after movement or optimization operations.

### Off-Mesh Connections

Special handling occurs when agents traverse off-mesh connections (jumps, teleports):

```mermaid
flowchart TB
    subgraph "moveOverOffmeshConnection()"
        A["offMeshConRef<br/>(connection polygon)"] --> B["Find connection in m_path[]"]
        B --> C["Prune path up to connection"]
        C --> D["getOffMeshConnectionPolyEndPoints()"]
        D --> E["Update m_pos to end position<br/>Return refs[0], refs[1]"]
    end
```

Sources: [DetourCrowd/Source/DetourPathCorridor.cpp:380-422]()

The method advances the corridor past the off-mesh connection and updates the agent position to the connection endpoint.

## Path Corridor Optimization

The path corridor provides two optimization methods that improve path quality over time. These optimizations are essential for handling agent locomotion inaccuracies and creating natural movement.

### Visibility-Based Path Optimization

The `optimizePathVisibility()` method attempts to create shortcuts by testing line-of-sight to future path points:

```mermaid
flowchart TB
    subgraph "optimizePathVisibility() Process"
        A["next (target point)"] --> B["Clamp ray to pathOptimizationRange"]
        B --> C["dtNavMeshQuery::raycast()"]
        D["m_path[0] (start polygon)"] --> C
        E["m_pos (agent position)"] --> C
        C --> F["res[] (visited polygons)<br/>t (hit parameter)"]
        F --> G{"t > 0.99?<br/>(clear path)"}
        G -->|"Yes"| H["dtMergeCorridorStartShortcut()"]
        H --> I["Update m_path[]"]
        G -->|"No"| J["Keep existing path"]
    end
```

Sources: [DetourCrowd/Source/DetourPathCorridor.cpp:310-341]()

The optimization process:

1. Projects a ray from the agent position toward a future target point
2. Limits ray length to `pathOptimizationRange` (typically radius * 30)
3. If the ray reaches at least 99% of the distance without obstacles, applies the shortcut
4. Shortcuts allow agents to cut corners and follow more direct paths

This optimization is triggered in the crowd update when `DT_CROWD_OPTIMIZE_VIS` is enabled:

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1114-1125]()

The target point is typically the second corner (`cornerVerts[1]`) when available, allowing agents to skip the first corner if possible.

### Topology-Based Path Optimization

The `optimizePathTopology()` method performs partial replanning to improve the overall path:

```mermaid
flowchart TB
    subgraph "optimizePathTopology() Process"
        A["m_path[0] (start)"] --> B["initSlicedFindPath()"]
        C["m_path[m_npath-1] (end)"] --> B
        D["m_pos (start position)"] --> B
        E["m_target (end position)"] --> B
        B --> F["updateSlicedFindPath(MAX_ITER)"]
        F --> G["finalizeSlicedFindPathPartial()"]
        G --> H["res[] (new path segment)"]
        H --> I["dtMergeCorridorStartShortcut()"]
        I --> J["Update m_path[]"]
    end
```

Sources: [DetourCrowd/Source/DetourPathCorridor.cpp:353-378]()

This optimization:

1. Performs a limited pathfinding search (32 iterations) between corridor endpoints
2. Uses `finalizeSlicedFindPathPartial()` to get a partial result that overlaps the existing path
3. Merges the new path segment with the existing corridor
4. Only optimizes if the corridor has 3 or more polygons

Topology optimization occurs periodically when `DT_CROWD_OPTIMIZE_TOPO` is enabled:

```mermaid
flowchart TB
    subgraph "Topology Optimization in Crowd Update"
        A["For each walking agent"] --> B["topologyOptTime += dt"]
        B --> C{"topologyOptTime >= 0.5s?"}
        C -->|"Yes"| D["Add to optimization queue"]
        D --> E["Process 1 agent per frame"]
        E --> F["corridor.optimizePathTopology()"]
        F --> G["topologyOptTime = 0"]
    end
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:907-937]()

The system processes at most one agent per frame to distribute computational cost.

### Path Validity Checking

The corridor provides `isValid()` to check if the path remains valid:

Sources: [DetourCrowd/Source/DetourPathCorridor.cpp:586-597]()

This method checks that polygons in the corridor still pass the query filter. Invalid polygons can occur due to:

- Navigation mesh updates (e.g., via DetourTileCache)
- Query filter changes (e.g., area cost or flag modifications)
- Tile removal or replacement

The crowd manager uses this during path validation to detect when agents need replanning.

### Path Fixing Methods

Additional methods handle corridor path repair:

| Method | Purpose |
|--------|---------|
| `fixPathStart()` | Repairs the first polygon when agent position becomes invalid |
| `trimInvalidPath()` | Removes invalid polygons from the end of the path |

Sources: [DetourCrowd/Source/DetourPathCorridor.cpp:522-580]()

These are used during path validity checking in the crowd update cycle to maintain corridor integrity.

## Integration with Agent Movement

The path corridor system integrates with the crowd update cycle to enable agent movement. The corridor is used throughout the update process.

### Corridor in the Update Cycle

The path corridor participates in multiple stages of the crowd update:

```mermaid
flowchart TB
    subgraph "Corridor Usage in dtCrowd::update()"
        A["checkPathValidity()"] --> B["corridor.isValid()<br/>corridor.fixPathStart()"]
        B --> C["updateMoveRequest()"]
        C --> D["corridor.setCorridor()<br/>(initial path setup)"]
        D --> E["updateTopologyOptimization()"]
        E --> F["corridor.optimizePathTopology()"]
        F --> G["Find corners for steering"]
        G --> H["corridor.findCorners()"]
        H --> I["Path visibility optimization"]
        I --> J["corridor.optimizePathVisibility()"]
        J --> K["Off-mesh connection handling"]
        K --> L["corridor.moveOverOffmeshConnection()"]
    end
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1046-1176]()

### Agent Path Request Flow

When an agent requests a new target, the corridor is updated through several stages:

```mermaid
flowchart TB
    subgraph "Move Target Request Flow"
        A["requestMoveTarget(idx, ref, pos)"] --> B["ag->targetState = REQUESTING"]
        B --> C["updateMoveRequest()"]
        C --> D["Quick sliced path search (20 iter)"]
        D --> E["finalizeSlicedFindPathPartial()"]
        E --> F["corridor.setCorridor(reqPos, reqPath)"]
        F --> G{"Path complete?"}
        G -->|"Yes"| H["targetState = VALID"]
        G -->|"No"| I["targetState = WAITING_FOR_QUEUE"]
        I --> J["Full path request via dtPathQueue"]
        J --> K["Path result ready"]
        K --> L["Merge with existing corridor"]
        L --> M["corridor.setCorridor(targetPos, merged)"]
    end
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:677-902]()

The system attempts a quick path search first, then falls back to asynchronous pathfinding for longer paths. When the full path is ready, it's merged with any path segments the agent has already traversed.

### Corridor State During Movement

Each agent's corridor tracks the agent's current movement state:

| Agent State | Corridor Behavior |
|-------------|-------------------|
| `DT_CROWDAGENT_STATE_WALKING` | Normal corridor operations, corners found, optimizations applied |
| `DT_CROWDAGENT_STATE_OFFMESH` | Corridor frozen during off-mesh traversal, no corners found |
| `DT_CROWDAGENT_STATE_INVALID` | Corridor may be reset or have single polygon |

Sources: [DetourCrowd/Include/DetourCrowd.h:65-70](), [DetourCrowd/Source/DetourCrowd.cpp:1138-1176]()

The corridor's polygon path (`getPath()`) and positions (`getPos()`, `getTarget()`) can be queried at any time for debugging or visualization.

## Agent Update Flags

Several flags control the behavior of local steering and avoidance:

| Flag | Description | Effect |
|------|-------------|--------|
| `DT_CROWD_ANTICIPATE_TURNS` | Enables turn anticipation | Uses smooth steering |
| `DT_CROWD_OBSTACLE_AVOIDANCE` | Enables obstacle avoidance | Samples velocities to avoid obstacles |
| `DT_CROWD_SEPARATION` | Enables agent separation | Applies separation forces |
| `DT_CROWD_OPTIMIZE_VIS` | Enables visibility optimization | Creates shortcuts when possible |
| `DT_CROWD_OPTIMIZE_TOPO` | Enables topology optimization | Periodically reoptimizes paths |

Sources: [DetourCrowd/Include/DetourCrowd.h:183-192](), [DetourCrowd/Source/DetourCrowd.cpp:1196-1251]()

These flags can be combined to achieve the desired agent behavior, balancing realism against computational cost.

## Configuration and Parameter Tuning

Effective local steering and avoidance requires proper parameter tuning:

```mermaid
flowchart LR
    subgraph "Key Steering Parameters"
        A["maxSpeed"] --> B["Maximum Agent Movement Speed"]
        C["maxAcceleration"] --> D["Maximum Velocity Change"]
        E["separationWeight"] --> F["Agent Spacing Force"]
        G["collisionQueryRange"] --> H["Detection Range"]
        I["pathOptimizationRange"] --> J["Shortcut Range"]
        K["obstacleAvoidanceType"] --> L["Avoidance Quality"]
    end
```

Sources: [DetourCrowd/Include/DetourCrowd.h:74-100](), [RecastDemo/Source/CrowdTool.cpp:644-664]()

Key parameters for tuning include:

1. **collisionQueryRange**: Controls how far agents look for obstacles
2. **pathOptimizationRange**: Controls how far agents look for shortcuts
3. **separationWeight**: Controls how strongly agents avoid each other
4. **obstacleAvoidanceType**: Selects the quality level for obstacle avoidance
5. **maxAcceleration**: Limits how quickly agents can change velocity
6. **maxSpeed**: Caps maximum agent movement speed

## Debug Visualization

The DetourCrowd system provides extensive visualization options for debugging steering and avoidance behavior:

| Visualization Option | Description |
|----------------------|-------------|
| Show Corners | Displays path corners used for steering |
| Show Collision Segments | Shows boundary segments used for collision avoidance |
| Show Neighbors | Displays links between neighboring agents |
| Show VO | Visualizes velocity obstacle samples |
| Show Path | Displays the agent's current path corridor |
| Show Optimization | Visualizes path optimization operations |

Sources: [RecastDemo/Source/CrowdTool.cpp:202-515](), [RecastDemo/Include/CrowdTool.h:30-39]()

These visualizations are invaluable for understanding agent behavior and diagnosing issues with steering and avoidance.

## Performance Considerations

Local steering and avoidance can be computationally intensive, especially with many agents:

1. **Obstacle Avoidance Quality**: Higher quality settings greatly increase computation time
2. **Agent Count**: Performance scales with the number of active agents
3. **Update Frequency**: Performance impact increases with update frequency
4. **Optimization Flags**: Visual and topology optimization add computational cost

For performance-critical applications, consider using lower obstacle avoidance quality settings and disabling some optimization features for distant agents.

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1046-1415](), [DetourCrowd/Include/DetourCrowd.h:417-420]()

---

# Page: Velocity Planning and Collision Avoidance

# Velocity Planning and Collision Avoidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DetourCrowd/Include/DetourCrowd.h
- DetourCrowd/Include/DetourLocalBoundary.h
- DetourCrowd/Include/DetourPathCorridor.h
- DetourCrowd/Source/DetourCrowd.cpp
- DetourCrowd/Source/DetourLocalBoundary.cpp
- DetourCrowd/Source/DetourPathCorridor.cpp
- DetourCrowd/Source/DetourPathQueue.cpp

</details>



This document covers the velocity planning and collision avoidance mechanisms in DetourCrowd. These systems compute safe velocities for agents to move along their paths while avoiding collisions with static obstacles and other agents. For information about path corridors and steering, see page 4.2.

## Overview of Velocity Planning and Collision Avoidance

The velocity planning system transforms the desired movement direction into a safe velocity that avoids collisions. This occurs during each frame update after path corridors and steering directions have been computed.

Velocity Planning and Collision Avoidance System Architecture

```mermaid
flowchart TB
    subgraph "Velocity Planning Pipeline"
        A["ag->dvel<br/>(Desired Velocity)"] --> B["dtObstacleAvoidanceQuery"]
        C["Neighboring Agents<br/>(from dtProximityGrid)"] --> B
        D["Boundary Segments<br/>(from dtLocalBoundary)"] --> B
        B --> E["sampleVelocityAdaptive()/<br/>sampleVelocityGrid()"]
        E --> F["ag->nvel<br/>(New Velocity)"]
        F --> G["integrate()"]
        G --> H["ag->vel<br/>(Actual Velocity)"]
        H --> I["ag->npos<br/>(New Position)"]
    end
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1257-1322](), [DetourCrowd/Include/DetourCrowd.h:145-149]()

The velocity planning process involves:

1. **Desired Velocity Calculation**: Computing the direction and speed the agent wants to move based on path following and separation forces
2. **Neighbor Detection**: Identifying nearby agents using `dtProximityGrid`
3. **Obstacle Registration**: Adding neighbors and boundary segments to `dtObstacleAvoidanceQuery`
4. **Velocity Sampling**: Testing multiple candidate velocities to find the safest option
5. **Integration**: Applying acceleration constraints to smoothly transition from current velocity to the planned velocity
6. **Collision Resolution**: Resolving any remaining overlaps between agents

## Neighbor Detection System

Before performing velocity planning, the crowd manager must identify which agents are near each other. This is accomplished using `dtProximityGrid`, a spatial partitioning structure that enables efficient proximity queries.

Neighbor Detection Using dtProximityGrid

```mermaid
flowchart TB
    subgraph "Neighbor Detection Process"
        A["m_grid->clear()"] --> B["For each active agent"]
        B --> C["m_grid->addItem(i, bounds)"]
        C --> D["For each agent needing avoidance"]
        D --> E["grid->queryItems(bounds, ids)"]
        E --> F["getNeighbours()"]
        F --> G["Filter by height overlap"]
        G --> H["Store in ag->neis[]"]
    end
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1064-1096](), [DetourCrowd/Source/DetourCrowd.cpp:187-217]()

### Proximity Grid Registration

Each update cycle, all active agents are registered in the proximity grid:

```
// Register agents to proximity grid.
m_grid->clear();
for (int i = 0; i < nagents; ++i)
{
    dtCrowdAgent* ag = agents[i];
    const float* p = ag->npos;
    const float r = ag->params.radius;
    m_grid->addItem((unsigned short)i, p[0]-r, p[2]-r, p[0]+r, p[2]+r);
}
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1064-1072]()

The grid uses 2D bounds (X-Z plane) for each agent based on their position and radius.

### Neighbor Query and Filtering

For each agent, neighbors are queried within the `collisionQueryRange`:

```
ag->nneis = getNeighbours(ag->npos, ag->params.height, ag->params.collisionQueryRange,
                          ag, ag->neis, DT_CROWDAGENT_MAX_NEIGHBOURS,
                          agents, nagents, m_grid);
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1091-1093]()

The `getNeighbours` function:
1. Queries the proximity grid for agents within range
2. Filters out agents with insufficient vertical overlap (height check)
3. Returns up to `DT_CROWDAGENT_MAX_NEIGHBOURS` (6) closest neighbors
4. Stores results in the agent's `neis` array with distances

Sources: [DetourCrowd/Source/DetourCrowd.cpp:187-217]()

## Desired Velocity Calculation

The desired velocity (`ag->dvel`) represents where the agent wants to move before collision avoidance is applied. It is computed from the steering direction and modified by separation forces.

Desired Velocity Calculation Flow

```mermaid
flowchart TB
    subgraph "Desired Velocity Computation"
        A["Calculate steering direction<br/>(calcSmoothSteerDirection/<br/>calcStraightSteerDirection)"] --> B["dvel = direction * desiredSpeed"]
        B --> C{"DT_CROWD_SEPARATION<br/>enabled?"}
        C -->|"Yes"| D["Calculate separation forces<br/>from neighbors"]
        D --> E["dvel += separation forces"]
        E --> F["Clamp to desiredSpeed"]
        C -->|"No"| F
        F --> G["ag->dvel (final)"]
    end
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1178-1255]()

### Steering Direction

The steering direction is calculated using `calcSmoothSteerDirection()` or `calcStraightSteerDirection()` based on the `DT_CROWD_ANTICIPATE_TURNS` flag. The resulting direction vector is then scaled by the agent's desired speed:

```
ag->desiredSpeed = ag->params.maxSpeed;
dtVscale(dvel, dvel, ag->desiredSpeed * speedScale);
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1198-1208]()

### Separation Forces

When `DT_CROWD_SEPARATION` is enabled, the system applies repulsive forces to maintain spacing between agents:

```
// Separation
if (ag->params.updateFlags & DT_CROWD_SEPARATION)
{
    const float separationDist = ag->params.collisionQueryRange; 
    const float invSeparationDist = 1.0f / separationDist; 
    const float separationWeight = ag->params.separationWeight;
    
    float w = 0;
    float disp[3] = {0,0,0};
    
    for (int j = 0; j < ag->nneis; ++j)
    {
        const dtCrowdAgent* nei = &m_agents[ag->neis[j].idx];
        
        float diff[3];
        dtVsub(diff, ag->npos, nei->npos);
        diff[1] = 0;
        
        const float distSqr = dtVlenSqr(diff);
        if (distSqr < 0.00001f)
            continue;
        if (distSqr > dtSqr(separationDist))
            continue;
        const float dist = dtMathSqrtf(distSqr);
        const float weight = separationWeight * (1.0f - dtSqr(dist*invSeparationDist));
        
        dtVmad(disp, disp, diff, weight/dist);
        w += 1.0f;
    }
    
    if (w > 0.0001f)
    {
        // Adjust desired velocity.
        dtVmad(dvel, dvel, disp, 1.0f/w);
        // Clamp desired velocity to desired speed.
        const float speedSqr = dtVlenSqr(dvel);
        const float desiredSqr = dtSqr(ag->desiredSpeed);
        if (speedSqr > desiredSqr)
            dtVscale(dvel, dvel, desiredSqr/speedSqr);
    }
}
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1211-1251]()

The separation force uses an inverse-square falloff, creating stronger repulsion when agents are closer together. The `separationWeight` parameter controls the strength of this effect.

## Velocity Obstacle Avoidance System

When `DT_CROWD_OBSTACLE_AVOIDANCE` is enabled in the agent's update flags, the system uses `dtObstacleAvoidanceQuery` to sample and evaluate potential velocities that avoid collisions.

dtObstacleAvoidanceQuery Processing

```mermaid
flowchart TB
    subgraph "Obstacle Avoidance Processing"
        A["m_obstacleQuery->reset()"] --> B["Add neighbor agents<br/>as circular obstacles"]
        B --> C["Add boundary segments<br/>as line obstacles"]
        C --> D["sampleVelocityAdaptive()<br/>or sampleVelocityGrid()"]
        D --> E["Evaluate samples against<br/>obstacles and desired velocity"]
        E --> F["Return best velocity<br/>ag->nvel"]
    end
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1265-1306]()

### Obstacle Registration

Before sampling velocities, all potential obstacles are registered with the obstacle query:

```
if (ag->params.updateFlags & DT_CROWD_OBSTACLE_AVOIDANCE)
{
    m_obstacleQuery->reset();
    
    // Add neighbours as obstacles.
    for (int j = 0; j < ag->nneis; ++j)
    {
        const dtCrowdAgent* nei = &m_agents[ag->neis[j].idx];
        m_obstacleQuery->addCircle(nei->npos, nei->params.radius, nei->vel, nei->dvel);
    }

    // Append neighbour segments as obstacles.
    for (int j = 0; j < ag->boundary.getSegmentCount(); ++j)
    {
        const float* s = ag->boundary.getSegment(j);
        if (dtTriArea2D(ag->npos, s, s+3) < 0.0f)
            continue;
        m_obstacleQuery->addSegment(s, s+3);
    }
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1265-1283]()

Neighboring agents are added as circles with their current position, radius, current velocity, and desired velocity. This allows the system to predict future positions and potential collisions. Boundary segments from `dtLocalBoundary` represent static obstacles like walls.

### Velocity Sampling Algorithms

The system supports two velocity sampling approaches:

Velocity Sampling Comparison

```mermaid
flowchart LR
    subgraph "Sampling Methods"
        A["ag->dvel<br/>(desired)"] --> B{"adaptive flag"}
        B -->|"true"| C["sampleVelocityAdaptive()"]
        B -->|"false"| D["sampleVelocityGrid()"]
        C --> E["Adaptive ring pattern<br/>focused on promising areas"]
        D --> F["Regular grid pattern<br/>uniform sampling"]
        E --> G["ag->nvel"]
        F --> G
    end
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1290-1305]()

**Adaptive Sampling** (`sampleVelocityAdaptive`):
- Uses an adaptive ring pattern that focuses sampling around promising velocity directions
- Controlled by `adaptiveDivs`, `adaptiveRings`, and `adaptiveDepth` parameters
- More efficient for complex scenarios with many obstacles
- Default approach (adaptive flag set to true)

**Grid Sampling** (`sampleVelocityGrid`):
- Samples velocities in a uniform grid pattern around the desired velocity
- Controlled by `gridSize` parameter
- More predictable but potentially less efficient

The sampling process evaluates each candidate velocity based on:
- **Desired Velocity Weight** (`weightDesVel`): Preference for velocities similar to desired direction
- **Current Velocity Weight** (`weightCurVel`): Preference for maintaining current velocity (reduces oscillation)
- **Side Bias Weight** (`weightSide`): Preference for moving to one side of obstacles
- **Time-to-Impact Weight** (`weightToi`): Penalty based on predicted collision time
- **Velocity Bias** (`velBias`): Bias toward forward movement

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1293-1304]()

## Obstacle Avoidance Parameters

The crowd manager maintains up to `DT_CROWD_MAX_OBSTAVOIDANCE_PARAMS` (8) parameter sets. Each agent references one of these sets via `ag->params.obstacleAvoidanceType`.

dtObstacleAvoidanceParams Structure

| Parameter | Type | Description |
|-----------|------|-------------|
| `velBias` | float | Bias for forward movement (default: 0.4) |
| `weightDesVel` | float | Weight for desired velocity similarity (default: 2.0) |
| `weightCurVel` | float | Weight for current velocity preservation (default: 0.75) |
| `weightSide` | float | Weight for side preference (default: 0.75) |
| `weightToi` | float | Weight for time-to-impact penalty (default: 2.5) |
| `horizTime` | float | Time horizon for collision prediction (default: 2.5s) |
| `gridSize` | unsigned char | Grid sampling resolution (default: 33) |
| `adaptiveDivs` | unsigned char | Adaptive sampling divisions (default: 7) |
| `adaptiveRings` | unsigned char | Adaptive sampling rings (default: 2) |
| `adaptiveDepth` | unsigned char | Adaptive sampling depth (default: 5) |

Sources: [DetourCrowd/Source/DetourCrowd.cpp:404-418]()

Default initialization in `dtCrowd::init()`:

```
for (int i = 0; i < DT_CROWD_MAX_OBSTAVOIDANCE_PARAMS; ++i)
{
    dtObstacleAvoidanceParams* params = &m_obstacleQueryParams[i];
    params->velBias = 0.4f;
    params->weightDesVel = 2.0f;
    params->weightCurVel = 0.75f;
    params->weightSide = 0.75f;
    params->weightToi = 2.5f;
    params->horizTime = 2.5f;
    params->gridSize = 33;
    params->adaptiveDivs = 7;
    params->adaptiveRings = 2;
    params->adaptiveDepth = 5;
}
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:404-418]()

Applications can customize these parameters using `dtCrowd::setObstacleAvoidanceParams()` to create different quality levels or behavioral profiles for different agent types.

## Velocity Integration and Collision Resolution

After velocity planning, the system integrates agent movement and resolves any remaining collisions.

### Velocity Integration

The `integrate()` function applies the planned velocity to update agent position, respecting acceleration constraints:

Agent Velocity Integration

```mermaid
flowchart TB
    subgraph "integrate() Function"
        A["ag->nvel<br/>(planned velocity)"] --> B["Calculate velocity delta<br/>dv = nvel - vel"]
        B --> C["Clamp delta by<br/>maxAcceleration * dt"]
        C --> D["ag->vel += dv<br/>(actual velocity)"]
        D --> E["ag->npos += vel * dt<br/>(new position)"]
    end
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:58-74](), [DetourCrowd/Source/DetourCrowd.cpp:1314-1321]()

The integration process:

```
static void integrate(dtCrowdAgent* ag, const float dt)
{
    // Fake dynamic constraint.
    const float maxDelta = ag->params.maxAcceleration * dt;
    float dv[3];
    dtVsub(dv, ag->nvel, ag->vel);
    float ds = dtVlen(dv);
    if (ds > maxDelta)
        dtVscale(dv, dv, maxDelta/ds);
    dtVadd(ag->vel, ag->vel, dv);
    
    // Integrate
    if (dtVlen(ag->vel) > 0.0001f)
        dtVmad(ag->npos, ag->npos, ag->vel, dt);
    else
        dtVset(ag->vel,0,0,0);
}
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:58-74]()

The `maxAcceleration` parameter prevents instantaneous velocity changes, creating more realistic movement. The actual velocity (`ag->vel`) is gradually adjusted toward the planned velocity (`ag->nvel`).

### Collision Resolution

After integration, agents may overlap due to imperfect avoidance or crowded situations. The system resolves these overlaps through iterative displacement:

Collision Resolution Process

```mermaid
flowchart TB
    subgraph "Collision Resolution Loop"
        A["For iter = 0 to 3"] --> B["For each agent pair"]
        B --> C{"Agents overlapping?"}
        C -->|"Yes"| D["Calculate overlap amount"]
        D --> E["Compute separation vector"]
        E --> F["ag->disp += separation * 0.7"]
        F --> G["Next pair"]
        C -->|"No"| G
        G --> H{"More pairs?"}
        H -->|"Yes"| B
        H -->|"No"| I["Apply displacements<br/>ag->npos += ag->disp"]
        I --> J["Move on navmesh"]
    end
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1324-1363]()

The collision resolution algorithm:

```
// Handle collisions.
static const float COLLISION_RESOLVE_FACTOR = 0.7f;

for (int iter = 0; iter < 4; ++iter)
{
    for (int i = 0; i < nagents; ++i)
    {
        dtCrowdAgent* ag = agents[i];
        if (ag->state != DT_CROWDAGENT_STATE_WALKING)
            continue;
        
        dtVset(ag->disp, 0,0,0);
        
        float w = 0;
        
        for (int j = 0; j < ag->nneis; ++j)
        {
            const dtCrowdAgent* nei = &m_agents[ag->neis[j].idx];
            if (nei->state != DT_CROWDAGENT_STATE_WALKING)
                continue;
            
            float diff[3];
            dtVsub(diff, ag->npos, nei->npos);
            diff[1] = 0;
            
            float dist = dtVlenSqr(diff);
            if (dist > dtSqr(ag->params.radius + nei->params.radius))
                continue;
            dist = dtMathSqrtf(dist);
            float pen = (ag->params.radius + nei->params.radius) - dist;
            if (dist < 0.0001f)
            {
                // Agents on top of each other, try to choose diverging separation directions.
                if (nei->id > ag->id)
                    dtVset(diff, -ag->dvel[2],0,ag->dvel[0]);
                else
                    dtVset(diff, ag->dvel[2],0,-ag->dvel[0]);
                pen = 0.01f;
            }
            else
            {
                pen = (1.0f/dist) * (pen*0.5f) * COLLISION_RESOLVE_FACTOR;
            }
            
            dtVmad(ag->disp, ag->disp, diff, pen);
            
            w += 1.0f;
        }
        
        if (w > 0.0001f)
        {
            const float iw = 1.0f / w;
            dtVscale(ag->disp, ag->disp, iw);
        }
    }
    
    for (int i = 0; i < nagents; ++i)
    {
        dtCrowdAgent* ag = agents[i];
        if (ag->state != DT_CROWDAGENT_STATE_WALKING)
            continue;
        
        dtVadd(ag->npos, ag->npos, ag->disp);
    }
}
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1324-1384]()

Key aspects:
- **4 iterations**: Multiple passes handle complex multi-agent collisions
- **COLLISION_RESOLVE_FACTOR (0.7)**: Partial resolution prevents oscillation
- **Per-neighbor calculation**: Each overlapping pair contributes to displacement
- **Special handling**: Agents at identical positions use perpendicular separation based on desired velocity
- **Final navmesh clamping**: After displacement, positions are clamped to the navigation mesh surface

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1385-1395]()

## Multi-Phase Update Loop

The velocity planning and collision avoidance system is part of a larger multi-phase update loop in `dtCrowd::update()`:

dtCrowd Update Phases

```mermaid
flowchart TB
    subgraph "dtCrowd::update() Phases"
        A["1. checkPathValidity()"] --> B["2. updateMoveRequest()"]
        B --> C["3. updateTopologyOptimization()"]
        C --> D["4. Register agents in m_grid"]
        D --> E["5. Update ag->boundary for each agent"]
        E --> F["6. Query ag->neis for each agent"]
        F --> G["7. findCorners() for each agent"]
        G --> H["8. Handle off-mesh connections"]
        H --> I["9. Calculate ag->dvel (steering + separation)"]
        I --> J["10. Velocity planning (obstacle avoidance)"]
        J --> K["11. integrate() - apply ag->nvel"]
        K --> L["12. Collision resolution (4 iterations)"]
        L --> M["13. Move agents on navmesh surface"]
    end
```

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1046-1415]()

### Phase Breakdown

**Phases 1-3**: Path management and optimization
- Path validity checking
- Async path request processing
- Topology optimization for long-term path quality

**Phases 4-6**: Spatial awareness
- Register all agents in `dtProximityGrid`
- Update `dtLocalBoundary` for nearby walls
- Query neighbors within `collisionQueryRange`

**Phases 7-8**: Path following
- Extract corners from path corridor
- Handle off-mesh connection traversal

**Phases 9-10**: Velocity planning (focus of this page)
- Calculate desired velocity from steering and separation
- Sample safe velocities using obstacle avoidance

**Phases 11-13**: Motion and collision handling
- Integrate velocities with acceleration constraints
- Resolve agent-agent overlaps
- Clamp positions to navigation mesh

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1046-1415]()

### Update Flags Control

The behavior of velocity planning and collision avoidance is controlled by agent update flags:

| Flag | Effect | Performance Impact |
|------|--------|-------------------|
| `DT_CROWD_ANTICIPATE_TURNS` | Uses smooth steering | Minimal |
| `DT_CROWD_OBSTACLE_AVOIDANCE` | Enables velocity sampling | High |
| `DT_CROWD_SEPARATION` | Applies separation forces | Low-Medium |
| `DT_CROWD_OPTIMIZE_VIS` | Ray casting for path shortcuts | Medium |
| `DT_CROWD_OPTIMIZE_TOPO` | Periodic path replanning | Medium |

Sources: [DetourCrowd/Include/DetourCrowd.h:185-192]()

Agents can have different flag combinations to balance behavior quality against computational cost.

## Agent Velocity Fields

The `dtCrowdAgent` structure maintains several velocity-related fields that track the progression through the planning pipeline:

Agent Velocity Field Progression

| Field | Type | Description | When Set |
|-------|------|-------------|----------|
| `dvel[3]` | float | Desired velocity from steering and separation | Phase 9: Steering calculation |
| `nvel[3]` | float | New velocity after obstacle avoidance | Phase 10: Velocity planning |
| `vel[3]` | float | Actual velocity after acceleration constraint | Phase 11: Integration |
| `npos[3]` | float | New position after integration | Phase 11: Integration |
| `desiredSpeed` | float | Target speed from path following | Phase 9: Steering calculation |

Sources: [DetourCrowd/Include/DetourCrowd.h:145-149](), [DetourCrowd/Source/DetourCrowd.cpp:1178-1321]()

This multi-stage velocity computation allows the system to separate concerns:
- **dvel**: What the agent wants to do (path following + spacing)
- **nvel**: What the agent should do (collision-free)
- **vel**: What the agent can do (physics constraints)

## Configuration Parameters

Effective velocity planning requires proper tuning of agent parameters and obstacle avoidance settings.

### Key Agent Parameters

dtCrowdAgentParams for Velocity Planning

| Parameter | Type | Default | Effect on Velocity Planning |
|-----------|------|---------|----------------------------|
| `maxSpeed` | float | - | Scales desired velocity magnitude |
| `maxAcceleration` | float | - | Limits velocity change per frame in `integrate()` |
| `collisionQueryRange` | float | - | Range for neighbor detection and boundary segments |
| `separationWeight` | float | - | Strength of separation forces in desired velocity |
| `obstacleAvoidanceType` | unsigned char | 0 | Index into `m_obstacleQueryParams[]` array |
| `updateFlags` | unsigned char | - | Controls which features are active |

Sources: [DetourCrowd/Include/DetourCrowd.h:74-100]()

### Obstacle Avoidance Parameter Tuning

Applications can create custom parameter sets via `dtCrowd::setObstacleAvoidanceParams()`:

```
dtObstacleAvoidanceParams params;
params.velBias = 0.5f;           // Forward movement preference
params.weightDesVel = 3.0f;      // Strong preference for desired direction
params.weightCurVel = 0.5f;      // Less emphasis on current velocity
params.weightSide = 0.75f;       // Neutral side preference
params.weightToi = 2.0f;         // Moderate collision time penalty
params.horizTime = 3.0f;         // 3 second prediction horizon
params.gridSize = 33;            // Default grid resolution
params.adaptiveDivs = 7;         // Adaptive sampling divisions
params.adaptiveRings = 2;        // Two rings of samples
params.adaptiveDepth = 5;        // Depth of adaptive subdivision

crowd->setObstacleAvoidanceParams(0, &params);
```

Sources: [DetourCrowd/Include/DetourCrowd.h:253-254]()

Higher `weightDesVel` creates more direct movement toward goals but less responsive avoidance. Higher `weightToi` creates more cautious avoidance but may cause agents to slow down early. The `horizTime` parameter controls how far ahead the system predicts collisions.

### Velocity Sample Count

The crowd tracks the total number of velocity samples evaluated per update:

```
inline int getVelocitySampleCount() const { return m_velocitySampleCount; }
```

Sources: [DetourCrowd/Include/DetourCrowd.h:338]()

This metric helps profile obstacle avoidance performance. Higher sample counts indicate more computational cost.

## Performance Considerations

Local steering and avoidance can be computationally intensive, especially with many agents:

1. **Obstacle Avoidance Quality**: Higher quality settings greatly increase computation time
2. **Agent Count**: Performance scales with the number of active agents
3. **Update Frequency**: Performance impact increases with update frequency
4. **Optimization Flags**: Visual and topology optimization add computational cost

For performance-critical applications, consider using lower obstacle avoidance quality settings and disabling some optimization features for distant agents.

Sources: [DetourCrowd/Source/DetourCrowd.cpp:1046-1415](), [DetourCrowd/Include/DetourCrowd.h:417-420]()

---

# Page: DetourTileCache: Dynamic Tile Management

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

# Page: Tile Compression and Streaming

# Tile Compression and Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DetourTileCache/Include/DetourTileCache.h
- DetourTileCache/Include/DetourTileCacheBuilder.h
- DetourTileCache/Source/DetourTileCache.cpp
- DetourTileCache/Source/DetourTileCacheBuilder.cpp

</details>



This document describes the tile layer format, compression system, and tile building pipeline used by DetourTileCache for efficient storage and streaming of navigation mesh tiles. The compression system enables large open-world scenarios by storing tiles in a compact format that can be decompressed on-demand. For information about dynamic obstacle handling and incremental tile rebuilding, see [Dynamic Obstacles](#5.2).

## Tile Layer Format

The DetourTileCache system stores navigation mesh tiles in a compressed intermediate format called a **tile layer**. This format is more compact than the final Detour navigation mesh format and can be quickly rebuilt when obstacles change.

### Tile Layer Header

Each tile layer begins with a `dtTileCacheLayerHeader` that describes the tile's metadata and spatial bounds:

| Field | Type | Description |
|-------|------|-------------|
| `magic` | `int` | Magic number `DT_TILECACHE_MAGIC` ('DTLR') for format validation |
| `version` | `int` | Format version `DT_TILECACHE_VERSION` (currently 1) |
| `tx`, `ty`, `tlayer` | `int` | Tile coordinates and layer index |
| `bmin`, `bmax` | `float[3]` | Tile bounding box in world space |
| `hmin`, `hmax` | `unsigned short` | Height range within the tile |
| `width`, `height` | `unsigned char` | Tile dimensions in cells (typically 255 or less) |
| `minx`, `maxx`, `miny`, `maxy` | `unsigned char` | Usable sub-region within the tile |

The header allows the system to quickly determine tile extents without decompressing the entire tile data. The usable sub-region (`minx`/`maxx`/`miny`/`maxy`) indicates which portion of the tile contains actual walkable geometry, enabling tighter bounds calculations.

**Sources:** [DetourTileCache/Include/DetourTileCacheBuilder.h:32-41]()

### Tile Layer Data Structure

The `dtTileCacheLayer` structure contains the actual tile data in a simplified grid format:

```mermaid
graph TB
    subgraph "dtTileCacheLayer Structure"
        Header["header<br/>(dtTileCacheLayerHeader*)"]
        RegCount["regCount<br/>(unsigned char)"]
        Heights["heights<br/>(unsigned char*)"]
        Areas["areas<br/>(unsigned char*)"]
        Cons["cons<br/>(unsigned char*)"]
        Regs["regs<br/>(unsigned char*)"]
    end
    
    Header --> |"metadata"| Grid["Grid Data<br/>width × height cells"]
    Heights --> |"per-cell"| Grid
    Areas --> |"per-cell"| Grid
    Cons --> |"per-cell"| Grid
    Regs --> |"per-cell"| Grid
```

**Tile Layer Data Arrays:**

| Array | Type | Size | Description |
|-------|------|------|-------------|
| `heights` | `unsigned char*` | `width × height` | Height value for each cell |
| `areas` | `unsigned char*` | `width × height` | Area type ID (walkable, null, etc.) |
| `cons` | `unsigned char*` | `width × height` | Connectivity flags (4 bits) and portal flags (4 bits) |
| `regs` | `unsigned char*` | `width × height` | Region ID assignment |

The `cons` array encodes cell connectivity in a compact format: the lower 4 bits indicate which neighboring cells are connected (one bit per cardinal direction), while the upper 4 bits mark portal edges at tile boundaries.

**Sources:** [DetourTileCache/Include/DetourTileCacheBuilder.h:43-51]()

### Memory Layout

The complete tile data layout in memory follows this structure:

```mermaid
graph LR
    subgraph "Compressed Tile Memory Layout"
        TileData["Tile Data Block"]
        Header["dtTileCacheLayerHeader<br/>(aligned to 4 bytes)"]
        Compressed["Compressed Grid Data<br/>(heights, areas, cons, regs)"]
    end
    
    TileData --> Header
    Header --> Compressed
```

When stored in a `dtCompressedTile`, the data pointer references the beginning of this block, while the `compressed` pointer points directly to the compressed grid data following the header.

**Sources:** [DetourTileCache/Source/DetourTileCache.cpp:279-285]()

## Compression System

The tile cache uses a pluggable compression interface to reduce memory footprint and enable efficient streaming.

### Compression Interface

The `dtTileCacheCompressor` is an abstract interface that must be implemented by the application:

```mermaid
graph TB
    Interface["dtTileCacheCompressor<br/>(abstract interface)"]
    
    Interface --> MaxSize["maxCompressedSize()<br/>Returns max buffer size needed"]
    Interface --> Compress["compress()<br/>Compresses tile data"]
    Interface --> Decompress["decompress()<br/>Decompresses tile data"]
    
    Implementation["User Implementation<br/>(FastLZ, LZ4, etc.)"]
    Implementation -.implements.-> Interface
```

The interface defines three pure virtual methods:

- **`maxCompressedSize(bufferSize)`** - Returns the maximum possible compressed size for a given input buffer
- **`compress(buffer, bufferSize, compressed, maxCompressedSize, *compressedSize)`** - Compresses the input buffer
- **`decompress(compressed, compressedSize, buffer, maxBufferSize, *bufferSize)`** - Decompresses the compressed data

This design allows applications to choose their preferred compression algorithm (FastLZ, LZ4, zlib, etc.) based on their specific performance and compression ratio requirements.

**Sources:** [DetourTileCache/Include/DetourTileCacheBuilder.h:96-105]()

### Building Compressed Layers

The `dtBuildTileCacheLayer` function creates a compressed tile layer from raw grid data:

```mermaid
graph LR
    Input["Input Grid Data<br/>heights, areas, cons"]
    Header["dtTileCacheLayerHeader<br/>with metadata"]
    
    Input --> Combine["Combine into<br/>uncompressed buffer"]
    Header --> Combine
    Combine --> Compress["dtTileCacheCompressor::compress()"]
    Compress --> Output["Compressed Tile Data<br/>(header + compressed)"]
```

The function performs the following steps:

1. Allocates a buffer for the uncompressed layer data (4 bytes per cell for heights, areas, cons, regs)
2. Copies the input arrays into the buffer
3. Calls the compressor's `compress()` method on the grid data
4. Allocates the final output buffer with aligned header + compressed data
5. Returns a pointer to the complete compressed tile data

**Sources:** [DetourTileCache/Source/DetourTileCacheBuilder.cpp:1977-2041]()

### Decompression Process

When a tile needs to be processed (e.g., to rebuild the navigation mesh), the system decompresses it using `dtDecompressTileCacheLayer`:

```mermaid
graph LR
    CompressedData["Compressed Tile Data<br/>(in dtCompressedTile)"]
    Header["Read Header<br/>(already uncompressed)"]
    
    CompressedData --> Header
    Header --> AllocLayer["Allocate dtTileCacheLayer<br/>and grid arrays"]
    AllocLayer --> Decompress["dtTileCacheCompressor::decompress()"]
    Decompress --> GridData["Uncompressed Grid<br/>heights, areas, cons, regs"]
    GridData --> Output["dtTileCacheLayer*"]
```

The decompression process:

1. Reads the tile header to determine dimensions
2. Allocates a `dtTileCacheLayer` structure
3. Allocates arrays for heights, areas, cons, and regs (width × height each)
4. Calls the compressor's `decompress()` method to restore the grid data
5. Returns the fully populated layer structure

**Sources:** [DetourTileCache/Source/DetourTileCacheBuilder.cpp:2051-2100](), [DetourTileCache/Source/DetourTileCache.cpp:676-679]()

## Tile Building Pipeline

The tile cache implements a specialized building pipeline that converts decompressed tile layers into navigation mesh data. This pipeline is optimized for speed and generates navigation meshes suitable for dynamic obstacle integration.

### Pipeline Overview

```mermaid
graph TB
    Layer["dtTileCacheLayer<br/>(decompressed)"]
    
    Layer --> Regions["dtBuildTileCacheRegions()<br/>Region Partitioning"]
    Regions --> RegionData["Layer with<br/>region assignments"]
    
    RegionData --> Contours["dtBuildTileCacheContours()<br/>Contour Extraction"]
    Contours --> ContourSet["dtTileCacheContourSet"]
    
    ContourSet --> PolyMesh["dtBuildTileCachePolyMesh()<br/>Mesh Generation"]
    PolyMesh --> FinalMesh["dtTileCachePolyMesh"]
    
    FinalMesh --> NavMesh["dtCreateNavMeshData()<br/>Convert to Detour format"]
```

The three main stages are executed sequentially during tile rebuilding, with each stage preparing data for the next.

**Sources:** [DetourTileCache/Source/DetourTileCache.cpp:707-725]()

### Region Building

The `dtBuildTileCacheRegions` function partitions the tile layer's walkable cells into monotone regions using a scan-line algorithm:

**Algorithm Steps:**

1. **Horizontal Sweep** - For each row (y-coordinate):
   - Scan from left to right
   - Assign temporary sweep IDs to connected cells
   - Track connections to cells in the previous row

2. **Region ID Assignment** - For each sweep span:
   - If it has exactly one continuous connection to a region above, merge with that region
   - Otherwise, create a new unique region ID

3. **Neighbor Detection** - Build adjacency information between regions by scanning region boundaries

4. **Region Merging** - Merge small regions with compatible neighbors to reduce fragmentation

5. **ID Compaction** - Renumber region IDs to be consecutive starting from 0

The resulting region IDs are stored in the layer's `regs` array, and the total count in `regCount`.

**Sources:** [DetourTileCache/Source/DetourTileCacheBuilder.cpp:186-390]()

### Contour Extraction

The `dtBuildTileCacheContours` function traces contours around each region and simplifies them:

```mermaid
graph TB
    Layer["Layer with regions"]
    
    Layer --> Walk["walkContour()<br/>Trace region boundary"]
    Walk --> RawContour["Raw Contour<br/>(all boundary vertices)"]
    
    RawContour --> Simplify["simplifyContour()<br/>Douglas-Peucker simplification"]
    Simplify --> SimplifiedContour["Simplified Contour<br/>(key vertices only)"]
    
    SimplifiedContour --> Corner["getCornerHeight()<br/>Adjust vertex heights"]
    Corner --> FinalContour["dtTileCacheContour<br/>(stored in ContourSet)"]
```

**Contour Tracing Process:**

1. **Boundary Walking** (`walkContour`) - Starting from a region edge, follow the boundary clockwise:
   - Check each cardinal direction for region boundaries
   - Append vertices where direction changes
   - Encode neighbor region IDs and portal information in vertex data

2. **Contour Simplification** (`simplifyContour`) - Use Douglas-Peucker algorithm with error tolerance:
   - Find vertices where the contour changes direction (region boundaries)
   - Iteratively add vertices that deviate from line segments beyond `maxError` threshold
   - Result is a simplified polygon with fewer vertices

3. **Corner Height Calculation** (`getCornerHeight`) - For each vertex:
   - Sample heights from surrounding cells
   - Use maximum height to avoid gaps
   - Detect and mark removable vertices (interior corners of portals)

The output `dtTileCacheContourSet` contains one contour per region, with vertex data encoded as [x, height, z, neighbor_info].

**Sources:** [DetourTileCache/Source/DetourTileCacheBuilder.cpp:748-838](), [DetourTileCache/Source/DetourTileCacheBuilder.cpp:460-539](), [DetourTileCache/Source/DetourTileCacheBuilder.cpp:565-692](), [DetourTileCache/Source/DetourTileCacheBuilder.cpp:694-744]()

### Polygon Mesh Generation

The `dtBuildTileCachePolyMesh` function converts contours into a polygon mesh:

```mermaid
graph TB
    ContourSet["dtTileCacheContourSet"]
    
    ContourSet --> Triangulate["triangulate()<br/>Ear clipping triangulation"]
    Triangulate --> Tris["Triangle mesh"]
    
    Tris --> Merge["Merge triangles<br/>into convex polygons"]
    Merge --> Polys["Polygon mesh<br/>(up to 6 verts each)"]
    
    Polys --> RemoveVerts["removeVertex()<br/>Simplify marked vertices"]
    RemoveVerts --> Adjacency["buildMeshAdjacency()<br/>Connect neighbors"]
    Adjacency --> PolyMesh["dtTileCachePolyMesh"]
```

**Mesh Generation Steps:**

1. **Vertex Addition** - Add all contour vertices to a shared vertex pool using spatial hashing to merge duplicates within tolerance

2. **Triangulation** - For each contour polygon:
   - Use ear clipping algorithm (`triangulate`) to create triangles
   - Triangles are stored with vertex indices

3. **Polygon Merging** - Iteratively merge adjacent triangles:
   - Check if merged polygon would remain convex
   - Verify vertex count doesn't exceed `MAX_VERTS_PER_POLY` (6)
   - Prefer merging polygons with shared edges of minimum length

4. **Vertex Removal** - Process vertices marked for removal during contour extraction:
   - Verify removal doesn't create invalid topology
   - Retriangulate the resulting hole
   - Re-merge triangles into polygons

5. **Adjacency Building** - Construct polygon-to-polygon connectivity:
   - Build edge hash table
   - Mark shared edges between polygons
   - Encode portal edges at tile boundaries

The result is a `dtTileCachePolyMesh` with simplified convex polygons suitable for navigation.

**Sources:** [DetourTileCache/Source/DetourTileCacheBuilder.cpp:1726-1975](), [DetourTileCache/Source/DetourTileCacheBuilder.cpp:1200-1284](), [DetourTileCache/Source/DetourTileCacheBuilder.cpp:887-1075](), [DetourTileCache/Source/DetourTileCacheBuilder.cpp:1496-1723]()

## Compressed Tile Storage

The `dtTileCache` manages a pool of compressed tiles that can be dynamically loaded, unloaded, and rebuilt.

### Compressed Tile Structure

The `dtCompressedTile` structure holds all data for a single cached tile:

| Field | Type | Description |
|-------|------|-------------|
| `salt` | `unsigned int` | Version counter for safe referencing |
| `header` | `dtTileCacheLayerHeader*` | Pointer to uncompressed header |
| `data` | `unsigned char*` | Complete tile data block |
| `dataSize` | `int` | Total size of data block |
| `compressed` | `unsigned char*` | Pointer to compressed portion (after header) |
| `compressedSize` | `int` | Size of compressed data only |
| `flags` | `unsigned int` | Flags (e.g., `DT_COMPRESSEDTILE_FREE_DATA`) |
| `next` | `dtCompressedTile*` | Linked list pointer for hash table |

The `salt` field increments each time a tile is removed, preventing stale references from accessing incorrect tiles.

**Sources:** [DetourTileCache/Include/DetourTileCache.h:15-25]()

### Tile Management Operations

```mermaid
graph TB
    subgraph "Tile Lifecycle"
        Add["addTile()<br/>Add compressed tile data"]
        Store["Store in hash table<br/>by (tx, ty, tlayer)"]
        Build["buildNavMeshTile()<br/>Decompress and rebuild"]
        NavMesh["Add to dtNavMesh"]
        Remove["removeTile()<br/>Remove from cache"]
    end
    
    Add --> Store
    Store --> Build
    Build --> NavMesh
    NavMesh --> Remove
    Remove -.recycle.-> Add
```

**Adding Tiles** - `addTile(data, dataSize, flags, *result)`:
1. Validates tile header magic number and version
2. Checks that tile location is not already occupied
3. Allocates a tile slot from the free list
4. Inserts tile into spatial hash table by (tx, ty)
5. Initializes tile with header pointer and compressed data pointer
6. Returns a `dtCompressedTileRef` handle

**Removing Tiles** - `removeTile(ref, **data, *dataSize)`:
1. Decodes tile reference to find tile slot
2. Validates salt matches (prevents stale references)
3. Removes tile from hash table
4. Optionally returns data pointer to caller (if not owned by cache)
5. Increments salt and returns tile to free list

**Rebuilding Tiles** - `buildNavMeshTile(ref, navmesh)`:
1. Decompresses tile layer from compressed data
2. Rasterizes dynamic obstacles onto layer
3. Runs building pipeline: regions → contours → poly mesh
4. Converts to Detour navmesh format
5. Removes old navmesh tile and adds new one

The hash table lookup uses `(tx, ty)` coordinates hashed with large prime constants to distribute tiles across buckets. Multiple tiles at the same location are chained together via the `next` pointer to support layered tiles.

**Sources:** [DetourTileCache/Source/DetourTileCache.cpp:247-291](), [DetourTileCache/Source/DetourTileCache.cpp:293-356](), [DetourTileCache/Source/DetourTileCache.cpp:657-782](), [DetourTileCache/Source/DetourTileCache.cpp:34-40]()

### Tile Streaming Workflow

```mermaid
graph TB
    Disk["Tile Data on Disk<br/>or Network"]
    
    Disk --> |"Load compressed data"| AddTile["dtTileCache::addTile()"]
    AddTile --> Cache["Compressed Tile Cache<br/>(in memory)"]
    
    Cache --> |"When needed"| Decompress["dtDecompressTileCacheLayer()"]
    Decompress --> |"Apply obstacles"| Build["Build Pipeline"]
    Build --> NavMesh["dtNavMesh::addTile()"]
    
    NavMesh --> |"When far from player"| RemoveTile["dtNavMesh::removeTile()"]
    RemoveTile --> |"Keep compressed"| Cache
    
    Cache --> |"Release memory"| FreeTile["dtTileCache::removeTile()"]
    FreeTile --> |"Save if needed"| Disk
```

This streaming workflow enables large worlds by:
- **Keeping tiles compressed** - Only decompress when actively rebuilding
- **Lazy building** - Only build navmesh tiles near active agents
- **Two-tier caching** - Compressed tiles in memory, full navmesh tiles only when needed
- **Incremental loading** - Add tiles progressively as player moves through world

The compression ratio and streaming behavior depend on the user-provided `dtTileCacheCompressor` implementation and the application's tile management strategy.

**Sources:** [DetourTileCache/Source/DetourTileCache.cpp:247-291](), [DetourTileCache/Source/DetourTileCache.cpp:293-356](), [DetourTileCache/Source/DetourTileCache.cpp:676-679]()

---

# Page: Dynamic Obstacles

# Dynamic Obstacles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DetourTileCache/Include/DetourTileCache.h
- DetourTileCache/Include/DetourTileCacheBuilder.h
- DetourTileCache/Source/DetourTileCache.cpp
- DetourTileCache/Source/DetourTileCacheBuilder.cpp

</details>



## Purpose and Scope

This document explains the dynamic obstacle system in DetourTileCache, focusing on three key mechanisms: obstacle request queuing, affected tile detection, and incremental tile rebuilding. The system enables runtime modifications to navigation meshes by adding or removing obstacles (cylinders, boxes, oriented boxes) without rebuilding the entire mesh, processing changes through a request queue and updating only affected tiles incrementally.

For tile compression and streaming fundamentals, see page 5.1.

## System Architecture

The dynamic obstacle system in `dtTileCache` processes obstacle modifications through a request queue, identifies affected tiles using spatial queries, and performs incremental tile rebuilding to avoid frame rate spikes. Each obstacle is represented by a `dtTileCacheObstacle` structure, managed through a freelist pool.

**System Flow Diagram**

```mermaid
flowchart TB
    A["Application Code"] --> |"addObstacle()<br/>removeObstacle()"|B["dtTileCache"]
    B --> |"enqueues to"|C["m_reqs[MAX_REQUESTS]<br/>ObstacleRequest Queue"]
    C --> |"processed by"|D["update() method"]
    D --> |"calls"|E["queryTiles()<br/>Spatial Query"]
    E --> |"populates"|F["m_update[MAX_UPDATE]<br/>Tile Update Queue"]
    F --> |"incremental"|G["buildNavMeshTile()<br/>Single Tile Per Frame"]
    G --> |"modifies"|H["dtNavMesh"]
    
    D --> |"updates"|I["dtTileCacheObstacle.state<br/>PROCESSING→PROCESSED"]
```

Sources: [DetourTileCache/Include/DetourTileCache.h:136-156](), [DetourTileCache/Source/DetourTileCache.cpp:359-479](), [DetourTileCache/Source/DetourTileCache.cpp:523-638]()

## Obstacle Types

DetourTileCache supports three types of obstacle shapes, each with its own geometric properties:

1. **Cylinder**: Defined by position, radius, and height
2. **Box (AABB)**: Defined by min and max points of an axis-aligned bounding box
3. **Oriented Box (OBB)**: Defined by center, half-extents, and rotation around the Y-axis

```mermaid
classDiagram
    class dtTileCacheObstacle {
        +salt: unsigned short
        +type: unsigned char
        +state: unsigned char
        +ntouched: unsigned char
        +npending: unsigned char
        +touched[]: dtCompressedTileRef
        +pending[]: dtCompressedTileRef
        +next: dtTileCacheObstacle*
    }
    
    class dtObstacleCylinder {
        +pos[3]: float
        +radius: float
        +height: float
    }
    
    class dtObstacleBox {
        +bmin[3]: float
        +bmax[3]: float
    }
    
    class dtObstacleOrientedBox {
        +center[3]: float
        +halfExtents[3]: float
        +rotAux[2]: float
    }
    
    dtTileCacheObstacle *-- dtObstacleCylinder
    dtTileCacheObstacle *-- dtObstacleBox
    dtTileCacheObstacle *-- dtObstacleOrientedBox
    
    note for dtTileCacheObstacle "Stores one of the three\nobstacle types in a union"
    note for dtObstacleOrientedBox "rotAux stores precomputed\nrotation values"
```

Sources: [DetourTileCache/Include/DetourTileCache.h:27-80]()

## Obstacle State Management

Obstacles in the tile cache go through several states during their lifecycle. Understanding these states is important for tracking the progress of obstacle processing.

```mermaid
stateDiagram-v2
    [*] --> "DT_OBSTACLE_EMPTY"
    "DT_OBSTACLE_EMPTY" --> "DT_OBSTACLE_PROCESSING": addObstacle
    "DT_OBSTACLE_PROCESSING" --> "DT_OBSTACLE_PROCESSED": All tiles updated
    "DT_OBSTACLE_PROCESSED" --> "DT_OBSTACLE_REMOVING": removeObstacle
    "DT_OBSTACLE_REMOVING" --> "DT_OBSTACLE_EMPTY": All tiles updated
    "DT_OBSTACLE_EMPTY" --> [*]
```

Sources: [DetourTileCache/Include/DetourTileCache.h:27-33](), [DetourTileCache/Source/DetourTileCache.cpp:583-634]()

## Adding Obstacles

You can add three types of obstacles to the navigation mesh at runtime:

1. **Cylinder**:
```cpp
dtStatus addObstacle(const float* pos, const float radius, const float height, dtObstacleRef* result);
```

2. **Axis-Aligned Box**:
```cpp
dtStatus addBoxObstacle(const float* bmin, const float* bmax, dtObstacleRef* result);
```

3. **Oriented Box**:
```cpp
dtStatus addBoxObstacle(const float* center, const float* halfExtents, const float yRadians, dtObstacleRef* result);
```

When you add an obstacle, the system:
1. Allocates a free obstacle from the obstacle pool
2. Initializes the obstacle with the provided parameters
3. Creates an "add" request for processing during the next update
4. Returns an obstacle reference that can be used to remove the obstacle later

Example of adding a cylinder obstacle:

```cpp
dtObstacleRef obstacleRef;
float pos[3] = {10.0f, 0.0f, 10.0f};
float radius = 2.0f;
float height = 5.0f;
dtStatus status = tileCache->addObstacle(pos, radius, height, &obstacleRef);
```

Sources: [DetourTileCache/Source/DetourTileCache.cpp:359-465]()

## Removing Obstacles

Removing an obstacle is straightforward:

```cpp
dtStatus removeObstacle(const dtObstacleRef ref);
```

When you remove an obstacle, the system:
1. Creates a "remove" request for the specified obstacle reference
2. The obstacle will be removed during the next update cycle
3. Tiles affected by the obstacle will be rebuilt without it

Example of removing an obstacle:

```cpp
dtStatus status = tileCache->removeObstacle(obstacleRef);
```

Sources: [DetourTileCache/Source/DetourTileCache.cpp:467-479]()

## Obstacle Request Queuing

The `dtTileCache` maintains a fixed-size request queue (`m_reqs[MAX_REQUESTS]`) to buffer obstacle add/remove operations. When `addObstacle()` or `removeObstacle()` is called, an `ObstacleRequest` is created but not immediately processed. This allows batching of multiple obstacle changes before processing.

**Request Queue Structure**

| Field | Type | Description |
|-------|------|-------------|
| `m_reqs[]` | `ObstacleRequest[64]` | Fixed-size request queue in `dtTileCache` |
| `m_nreqs` | `int` | Current number of pending requests |
| `action` | `ObstacleRequestAction` | Either `REQUEST_ADD` or `REQUEST_REMOVE` |
| `ref` | `dtObstacleRef` | Reference to the obstacle being modified |

When the queue fills (`m_nreqs >= MAX_REQUESTS`), additional obstacle operations return `DT_FAILURE | DT_BUFFER_TOO_SMALL`. Applications should call `update()` regularly to drain the queue.

Sources: [DetourTileCache/Include/DetourTileCache.h:213-246](), [DetourTileCache/Source/DetourTileCache.cpp:359-479]()

## Affected Tile Detection

When processing an obstacle request, the system must determine which tiles are affected by the obstacle's bounding volume. This is performed by the `queryTiles()` method using spatial bounds.

**Tile Detection Process**

```mermaid
flowchart LR
    A["ObstacleRequest"] --> B["getObstacleBounds()<br/>Calculate AABB"]
    B --> C["queryTiles()<br/>bmin, bmax"]
    C --> D["Convert to<br/>tile coords<br/>tx0-tx1, ty0-ty1"]
    D --> E["getTilesAt(tx,ty)<br/>for each coord"]
    E --> F["dtOverlapBounds()<br/>Precise check"]
    F --> G["Populate<br/>ob->touched[]<br/>ob->ntouched"]
    G --> H["Add to<br/>m_update[]<br/>if not duplicate"]
```

The `getObstacleBounds()` method computes conservative AABBs for each obstacle type:
- **Cylinder**: `[pos.x±radius, pos.y, pos.z±radius]` to `[pos.x±radius, pos.y+height, pos.z±radius]`
- **Box**: Direct copy of `bmin`/`bmax`
- **Oriented Box**: Conservative AABB using `1.41*max(halfExtents.x, halfExtents.z)` for rotational extent

Each affected tile reference is stored in the obstacle's `touched[]` array (max `DT_MAX_TOUCHED_TILES = 8`), and also added to the global update queue `m_update[]` if not already present.

Sources: [DetourTileCache/Source/DetourTileCache.cpp:482-521](), [DetourTileCache/Source/DetourTileCache.cpp:795-825](), [DetourTileCache/Source/DetourTileCache.cpp:541-560]()

## Incremental Tile Rebuilding

The `update()` method implements incremental rebuilding by processing only **one tile per call**. This is critical for real-time applications to avoid frame rate spikes.

**Update Cycle Diagram**

```mermaid
flowchart TD
    A["update() called"] --> B{"m_nupdate == 0?"}
    B -->|"Yes"| C["Process m_reqs[]<br/>Request Phase"]
    C --> D["For each request:<br/>queryTiles()<br/>populate m_update[]"]
    D --> E["m_nreqs = 0<br/>Clear request queue"]
    E --> F{"m_nupdate > 0?"}
    B -->|"No"| F
    
    F -->|"Yes"| G["ref = m_update[0]<br/>Take first tile"]
    G --> H["buildNavMeshTile(ref)<br/>Rebuild single tile"]
    H --> I["memmove(m_update)<br/>Shift queue left"]
    I --> J["m_nupdate--"]
    J --> K["Update all obstacles:<br/>remove ref from pending[]"]
    K --> L{"ob->npending == 0?"}
    L -->|"Yes"| M["Change state<br/>PROCESSING→PROCESSED<br/>or REMOVING→EMPTY"]
    L -->|"No"| N
    M --> N["upToDate = false"]
    
    F -->|"No"| O["upToDate = true"]
    N --> P["Return status"]
    O --> P
```

The two-phase approach separates request processing from tile rebuilding:

1. **Request Phase** (when `m_nupdate == 0`): Processes all pending requests, identifies affected tiles, and populates `m_update[]` queue. Sets `m_nreqs = 0` to clear the request queue.

2. **Rebuild Phase**: Processes tiles from `m_update[]` one at a time. After each tile rebuild, updates all obstacles by removing the processed tile from their `pending[]` arrays. When an obstacle's `npending` reaches zero, its state transitions to `DT_OBSTACLE_PROCESSED` or `DT_OBSTACLE_EMPTY`.

The `upToDate` output parameter indicates whether all work is complete (`m_nupdate == 0 && m_nreqs == 0`).

Sources: [DetourTileCache/Source/DetourTileCache.cpp:523-638]()

## Tile Rebuilding with Obstacle Rasterization

The `buildNavMeshTile()` method reconstructs a single tile by decompressing its layer data, rasterizing all active obstacles into the heightfield, and generating a new navigation mesh. This is invoked once per `update()` call for incremental processing.

**Tile Build Pipeline**

```mermaid
flowchart LR
    A["buildNavMeshTile(ref)"] --> B["dtDecompressTileCacheLayer()<br/>Decompress tile data"]
    B --> C["Iterate m_obstacles[]<br/>Check contains(touched,ref)"]
    C --> D{"Obstacle type?"}
    D -->|"DT_OBSTACLE_CYLINDER"| E["dtMarkCylinderArea()<br/>Mark unwalkable"]
    D -->|"DT_OBSTACLE_BOX"| F["dtMarkBoxArea()<br/>bmin,bmax"]
    D -->|"DT_OBSTACLE_ORIENTED_BOX"| G["dtMarkBoxArea()<br/>center,halfExtents,rotAux"]
    E --> H["dtBuildTileCacheRegions()"]
    F --> H
    G --> H
    H --> I["dtBuildTileCacheContours()"]
    I --> J["dtBuildTileCachePolyMesh()"]
    J --> K["m_tmproc->process()<br/>Set areas/flags"]
    K --> L["dtCreateNavMeshData()"]
    L --> M["navmesh->removeTile()<br/>navmesh->addTile()"]
```

**Obstacle Rasterization Loop** [DetourTileCache/Source/DetourTileCache.cpp:682-705]():

The method iterates through all obstacles in `m_obstacles[]` and checks if the current tile reference is in the obstacle's `touched[]` array using `contains()`. Only obstacles in `DT_OBSTACLE_PROCESSING` or `DT_OBSTACLE_PROCESSED` states are rasterized (obstacles in `DT_OBSTACLE_EMPTY` or `DT_OBSTACLE_REMOVING` are skipped).

The rasterization functions mark areas in the `dtTileCacheLayer` heightfield as unwalkable (area ID 0):

- `dtMarkCylinderArea()`: Marks cells within the cylinder's radius and height range
- `dtMarkBoxArea()`: Marks cells within the AABB or OBB volume

After rasterization, the standard tile cache building pipeline continues: region building, contour extraction, and polymesh generation, all using the modified heightfield with obstacle areas removed.

Sources: [DetourTileCache/Source/DetourTileCache.cpp:657-782](), [DetourTileCache/Source/DetourTileCache.cpp:682-705]()

## Obstacle-Tile Tracking Arrays

Each `dtTileCacheObstacle` maintains two critical arrays for tracking which tiles need updating:

**Tracking Arrays in dtTileCacheObstacle**

| Array | Type | Max Size | Purpose |
|-------|------|----------|---------|
| `touched[]` | `dtCompressedTileRef` | `DT_MAX_TOUCHED_TILES` (8) | All tiles spatially intersecting the obstacle |
| `pending[]` | `dtCompressedTileRef` | `DT_MAX_TOUCHED_TILES` (8) | Subset of `touched[]` still awaiting rebuild |
| `ntouched` | `unsigned char` | - | Count of entries in `touched[]` |
| `npending` | `unsigned char` | - | Count of entries in `pending[]` |

**Tracking Lifecycle**

```mermaid
flowchart TB
    A["addObstacle() called"] --> B["Create obstacle request"]
    B --> C["update() processes request"]
    C --> D["queryTiles(bmin,bmax)<br/>Spatial query"]
    D --> E["Populate ob->touched[]<br/>ob->ntouched"]
    E --> F["Copy touched[] to pending[]<br/>ob->npending = ob->ntouched"]
    F --> G["Add to m_update[] queue"]
    
    G --> H["buildNavMeshTile(ref)"]
    H --> I["Remove ref from<br/>ob->pending[]"]
    I --> J{"ob->npending == 0?"}
    J -->|"No"| H
    J -->|"Yes"| K["ob->state =<br/>DT_OBSTACLE_PROCESSED"]
    
    K --> L["removeObstacle() called"]
    L --> M["Create remove request"]
    M --> N["update() processes request"]
    N --> O["Copy touched[] to pending[]<br/>again"]
    O --> P["buildNavMeshTile(ref)<br/>without obstacle"]
    P --> Q["Remove ref from<br/>ob->pending[]"]
    Q --> R{"ob->npending == 0?"}
    R -->|"No"| P
    R -->|"Yes"| S["ob->state =<br/>DT_OBSTACLE_EMPTY<br/>Return to freelist"]
```

The `touched[]` array is populated once during the add request processing and remains constant for the obstacle's lifetime. The `pending[]` array is a working copy that gets entries removed as tiles are rebuilt. When `npending` reaches zero, the obstacle state transitions.

This double-array design enables efficient tracking: `contains(ob->touched, ob->ntouched, ref)` is used in `buildNavMeshTile()` to determine if an obstacle should be rasterized into a tile, while `pending[]` manages the asynchronous rebuild progress.

Sources: [DetourTileCache/Include/DetourTileCache.h:62-80](), [DetourTileCache/Source/DetourTileCache.cpp:541-577](), [DetourTileCache/Source/DetourTileCache.cpp:595-630]()

## Performance Considerations

When using dynamic obstacles, consider these performance tips:

| Consideration | Description |
|---------------|-------------|
| Obstacle Count | Keep the number of dynamic obstacles below the `maxObstacles` parameter set during initialization. |
| Obstacle Size | Smaller obstacles affect fewer tiles and cause less rebuilding work. |
| Update Frequency | Call `update()` regularly, but be aware that each call only rebuilds one tile. |
| Batching Changes | Try to batch obstacle additions and removals before calling `update()`. |
| Obstacle Types | Cylinders and axis-aligned boxes are more efficient to process than oriented boxes. |
| Tile Size | Smaller tiles result in more granular updates but increase the overall tile count. |

Sources: [DetourTileCache/Source/DetourTileCache.cpp:523-638]()

## Obstacle Pool and Memory Management

The `dtTileCache` uses a fixed-size pool of `dtTileCacheObstacle` structures to avoid dynamic allocation during runtime. All obstacles are pre-allocated during `init()` and managed via a freelist linked through the `next` pointer.

**Freelist Implementation**

[DetourTileCache/Source/DetourTileCache.cpp:130-140]() shows initialization:
```
m_nextFreeObstacle = 0;
for (int i = m_params.maxObstacles-1; i >= 0; --i)
{
    m_obstacles[i].salt = 1;
    m_obstacles[i].next = m_nextFreeObstacle;
    m_nextFreeObstacle = &m_obstacles[i];
}
```

**Allocation and Deallocation**

| Operation | Code Path | Freelist Manipulation |
|-----------|-----------|----------------------|
| Allocate | `addObstacle()` [DetourTileCache/Source/DetourTileCache.cpp:364-369]() | `ob = m_nextFreeObstacle; m_nextFreeObstacle = ob->next;` |
| Deallocate | `update()` after `DT_OBSTACLE_REMOVING` [DetourTileCache/Source/DetourTileCache.cpp:625-627]() | `ob->next = m_nextFreeObstacle; m_nextFreeObstacle = ob;` |

The `salt` field is incremented on deallocation and used to encode/decode `dtObstacleRef` to detect stale references. If `addObstacle()` is called when `m_nextFreeObstacle == NULL`, it returns `DT_FAILURE | DT_OUT_OF_MEMORY`.

Sources: [DetourTileCache/Source/DetourTileCache.cpp:130-140](), [DetourTileCache/Source/DetourTileCache.cpp:359-391](), [DetourTileCache/Source/DetourTileCache.cpp:621-627]()

## Example Usage Pattern

Here's a typical usage pattern for dynamic obstacles:

1. **Initialize the tile cache with obstacle capacity**:
```cpp
dtTileCacheParams params;
// Set params...
params.maxObstacles = 128;
tileCache->init(&params, allocator, compressor, meshProcess);
```

2. **Add obstacles as needed**:
```cpp
dtObstacleRef obstacleRef;
tileCache->addObstacle(position, radius, height, &obstacleRef);
```

3. **Call update regularly** (e.g., every frame):
```cpp
bool upToDate;
tileCache->update(deltaTime, navMesh, &upToDate);
```

4. **Remove obstacles when no longer needed**:
```cpp
tileCache->removeObstacle(obstacleRef);
```

The system is designed to be incremental, allowing you to spread the computational cost of updating the navigation mesh across multiple frames, which is critical for real-time applications like games.

Sources: [DetourTileCache/Include/DetourTileCache.h:136-156](), [DetourTileCache/Source/DetourTileCache.cpp:523-638]()

---

# Page: RecastDemo Application

# RecastDemo Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- RecastDemo/Source/Sample_TileMesh.cpp
- RecastDemo/Source/main.cpp

</details>



RecastDemo is an interactive visualization and testing application that demonstrates all aspects of the Recast Navigation library. The application provides a complete environment for loading 3D geometry, generating navigation meshes, testing pathfinding queries, and visualizing the internal data structures used throughout the navigation mesh pipeline. It serves as both a learning tool for understanding the system and a practical tool for debugging and tuning navigation mesh parameters.

## Purpose and Capabilities

RecastDemo provides the following capabilities:

1. **Mesh Loading**: Load 3D geometry files in OBJ format or GSET (geometry set) format
2. **Sample Implementations**: Multiple sample types demonstrating different navigation mesh generation approaches
3. **Interactive Building**: Configure parameters and build navigation meshes interactively
4. **Debug Visualization**: Visualize intermediate data structures (voxels, regions, contours, etc.)
5. **Testing Tools**: Interactive tools for pathfinding, tile editing, obstacle management, and crowd simulation
6. **Camera Controls**: Navigate the 3D viewport using mouse and keyboard

The application uses SDL2 for windowing and input handling, OpenGL for 3D rendering, and a custom immediate-mode GUI (imgui) for the user interface.

## High-Level Architecture

**Application Structure**

```mermaid
graph TB
    subgraph "RecastDemo Application"
        Main[main.cpp<br/>Main Loop & SDL/OpenGL Setup]
        
        subgraph "Core Components"
            InputGeom[InputGeom<br/>Geometry Loading & Management]
            BuildContext[BuildContext<br/>Logging & Timing]
            Sample[Sample Base Class<br/>Virtual Interface]
        end
        
        subgraph "Sample Implementations"
            SoloMesh[Sample_SoloMesh<br/>Single Mesh Generation]
            TileMesh[Sample_TileMesh<br/>Tiled Mesh Generation]
            TempObst[Sample_TempObstacles<br/>Dynamic Obstacles]
        end
        
        subgraph "Interactive Tools"
            NavTest[NavMeshTesterTool<br/>Pathfinding Queries]
            TileTool[NavMeshTileTool<br/>Tile Build/Remove]
            CrowdTool[CrowdTool<br/>Multi-Agent Simulation]
            Other[OffMeshConnectionTool<br/>ConvexVolumeTool<br/>NavMeshPruneTool]
        end
        
        subgraph "Rendering & Debug"
            DebugDraw[DebugUtils<br/>Debug Drawing API]
            ImGui[imgui<br/>UI Rendering]
        end
    end
    
    Main --> InputGeom
    Main --> BuildContext
    Main --> Sample
    
    Sample --> SoloMesh
    Sample --> TileMesh
    Sample --> TempObst
    
    Sample --> NavTest
    Sample --> TileTool
    Sample --> CrowdTool
    Sample --> Other
    
    Sample --> DebugDraw
    Main --> ImGui
```

Sources: [RecastDemo/Source/main.cpp:71-197](), [RecastDemo/Source/main.cpp:59-68]()

## Component Overview

### Geometry Management

The `InputGeom` class handles loading and storing the input 3D geometry. It supports:
- Triangle mesh vertices and indices
- Off-mesh connections (custom links between areas)
- Convex volumes (areas with special properties)
- Chunky tri-mesh structures for efficient spatial queries

The geometry can be loaded from OBJ files or GSET files, which include additional metadata like build settings and custom area definitions.

Sources: [RecastDemo/Source/main.cpp:177-178](), [RecastDemo/Source/main.cpp:709-710]()

### Sample System

Samples are self-contained implementations demonstrating different navigation mesh generation approaches. Each sample:
- Inherits from the `Sample` base class
- Implements the full navigation mesh generation pipeline
- Provides UI for configuration parameters
- Handles rendering and debug visualization
- Manages one or more interactive tools

The demo includes three primary samples:
- **Sample_SoloMesh**: Generates a single contiguous navigation mesh
- **Sample_TileMesh**: Generates a tiled navigation mesh for large worlds
- **Sample_TempObstacles**: Demonstrates dynamic obstacle management using DetourTileCache

Details on sample implementations are covered in [Sample Implementations](#6.2).

Sources: [RecastDemo/Source/main.cpp:59-68](), [RecastDemo/Source/Sample_TileMesh.cpp:177-208]()

### Interactive Tools

Tools provide interactive functionality for testing and manipulating navigation meshes. Each tool:
- Inherits from the `SampleTool` base class
- Responds to mouse clicks in the 3D viewport
- Provides UI controls for configuration
- Renders debug visualization
- Works with the currently active sample

Available tools include pathfinding testing, tile editing, off-mesh connection creation, convex volume definition, and crowd simulation. Tools are detailed in [Interactive Tools](#6.3).

Sources: [RecastDemo/Source/Sample_TileMesh.cpp:74-175](), [RecastDemo/Source/Sample_TileMesh.cpp:300-337]()

## Application Flow

**Typical Usage Workflow**

```mermaid
sequenceDiagram
    participant User
    participant Main as main.cpp
    participant Sample as Sample Instance
    participant Geom as InputGeom
    participant Recast as Recast Library
    participant Detour as Detour Library
    participant Tool as Interactive Tool
    
    User->>Main: Select Sample Type
    Main->>Sample: Create Sample Instance
    User->>Main: Load Mesh File
    Main->>Geom: Load OBJ/GSET
    Geom-->>Main: Return InputGeom
    Main->>Sample: handleMeshChanged(geom)
    
    User->>Main: Configure Settings
    Main->>Sample: handleSettings()
    
    User->>Main: Click "Build"
    Main->>Sample: handleBuild()
    Sample->>Recast: Voxelization Pipeline
    Recast-->>Sample: rcPolyMesh/rcPolyMeshDetail
    Sample->>Detour: dtCreateNavMeshData()
    Detour-->>Sample: Navigation Mesh Data
    Sample->>Detour: dtNavMesh::addTile()
    
    User->>Main: Select Tool
    Main->>Tool: Create Tool Instance
    Tool->>Sample: Access NavMesh/NavQuery
    
    User->>Main: Click in Viewport
    Main->>Tool: handleClick(start, end, shift)
    Tool->>Detour: Query/Modify NavMesh
    Tool->>Main: Update Visualization
```

Sources: [RecastDemo/Source/main.cpp:197-929](), [RecastDemo/Source/main.cpp:590-636]()

## User Interface Layout

The application window consists of several panels:

| Panel | Location | Purpose |
|-------|----------|---------|
| 3D Viewport | Center | Main visualization area for geometry and navigation mesh |
| Properties | Right | Sample selection, mesh loading, build settings, and build button |
| Tools | Left | Tool selection and tool-specific controls |
| Log | Bottom | Build log and error messages |

The UI supports:
- Sample selection dropdown
- Mesh file browser
- Parameter sliders and checkboxes
- Build/save/load buttons
- Debug visualization mode selection
- Tool activation toggles

Sources: [RecastDemo/Source/main.cpp:539-620](), [RecastDemo/Source/main.cpp:884-902]()

## Debug Visualization

A key feature of RecastDemo is its ability to visualize the intermediate data structures from the navigation mesh generation pipeline. This includes:

**Recast Pipeline Stages:**
- Voxelized heightfield (`rcHeightfield`)
- Compact heightfield (`rcCompactHeightfield`)
- Distance field and regions
- Contour sets (raw and simplified)
- Polygon mesh (`rcPolyMesh`)
- Detail mesh (`rcPolyMeshDetail`)

**Detour Runtime Data:**
- Final navigation mesh polygons
- BVTree structure
- Portal connections between tiles
- Pathfinding search nodes
- Disabled polygons

Each visualization mode can be toggled from the Properties panel, allowing you to step through the generation process and understand how each stage transforms the data.

Sources: [RecastDemo/Source/Sample_TileMesh.cpp:339-419](), [RecastDemo/Source/Sample_TileMesh.cpp:421-547]()

## Test Case Support

RecastDemo supports loading predefined test cases from the TestCases folder. A test case defines:
- The sample type to use
- The geometry file to load
- Build settings
- Expected pathfinding results

This feature enables automated testing and regression verification. Test cases are loaded and executed programmatically, with results compared against expected values.

Sources: [RecastDemo/Source/main.cpp:763-880]()

## Related Documentation

For detailed information about specific aspects of the RecastDemo application:
- [Application Architecture](#6.1) - Main loop, input handling, rendering pipeline
- [Sample Implementations](#6.2) - Detailed documentation of each sample type
- [Interactive Tools](#6.3) - Documentation of all available tools and their usage

For information about the core libraries demonstrated by this application:
- [Recast: Navigation Mesh Generation](#2) - The build-time mesh generation pipeline
- [Detour: Pathfinding and Navigation](#3) - The runtime pathfinding system
- [DetourCrowd: Agent Management and Simulation](#4) - Multi-agent crowd simulation
- [DetourTileCache: Dynamic Tile Management](#5) - Dynamic obstacle support

## Sample Implementations

The demo application includes multiple sample implementations that demonstrate different aspects of the navigation system. Each sample provides a specific configuration and use case for navigation mesh generation and pathfinding.

### Sample Types

| Sample Name | Description | Key Features |
|-------------|-------------|--------------|
| SoloMesh | Single contiguous navigation mesh | Demonstrates basic navmesh generation |
| TileMesh | Tiled navigation mesh construction | Shows dynamic loading/unloading of navmesh tiles |
| TempObstacles | Handling dynamic obstacles | Demonstrates adding/removing obstacles at runtime |
| Debug | Debugging visualization | Shows internal data structures and algorithm steps |

The sample implementation structure follows a common base class pattern:

```mermaid
classDiagram
    class Sample {
        <<abstract>>
        +setContext()
        +handleSettings()
        +handleBuild()
        +handleMeshChanged()
        +handleRender()
        +handleRenderOverlay()
        +handleTools()
        +handleClick()
        +handleUpdate()
    }
    
    class Sample_SoloMesh {
        -m_solid: rcHeightfield*
        -m_chf: rcCompactHeightfield*
        -m_pmesh: rcPolyMesh*
        -m_dmesh: rcPolyMeshDetail*
        +handleBuild()
        +handleSettings()
    }
    
    class Sample_TileMesh {
        -m_maxTiles: int
        -m_maxPolysPerTile: int
        -m_tileSize: float
        +buildTile()
        +buildAllTiles()
        +removeTile()
        +removeAllTiles()
    }
    
    class Sample_TempObstacles {
        -m_tileCache: dtTileCache*
        +addObstacle()
        +removeObstacle()
        +clearAllObstacles()
    }
    
    Sample <|-- Sample_SoloMesh
    Sample <|-- Sample_TileMesh
    Sample <|-- Sample_TempObstacles
```

Sources: [RecastDemo/Source/main.cpp:59-62](), [RecastDemo/Source/Sample_TileMesh.cpp:177-208]()

## Sample_TileMesh

The `Sample_TileMesh` sample demonstrates navigation mesh generation using a tiled approach. This approach is particularly useful for large environments, as it allows for:

1. Partial rebuilding of the navigation mesh
2. Lower memory usage through streaming
3. Improved build performance through better parallelism potential

The tiled approach divides the navigation area into a grid of fixed-size tiles, each of which can be built, loaded, and unloaded independently.

```mermaid
flowchart TB
    A["Input Geometry"] --> B["Calculate Grid Size"]
    B --> C["Determine Tile Count"]
    C --> D["Create NavMesh\n(dtNavMesh)"]
    D --> E["Process Individual Tiles"]
    
    E --> F["Build Tile Mesh"]
    F --> G["Generate NavMesh Data"]
    G --> H["Add Tile to NavMesh"]
    
    I["NavMeshTileTool"] --> J["buildTile()"]
    I --> K["buildAllTiles()"]
    I --> L["removeTile()"]
    I --> M["removeAllTiles()"]
    
    J --> F
    K --> E
    L --> N["Remove Tile from NavMesh"]
    M --> O["Clear All Tiles"]
```

Sources: [RecastDemo/Source/Sample_TileMesh.cpp:646-664](), [RecastDemo/Source/Sample_TileMesh.cpp:724-791]()

### Tile Processing

Each tile is processed through the same navigation mesh generation pipeline as a solo mesh, but with some additional considerations for tile boundaries. The process involves:

1. Computing the tile boundaries based on the global bounds
2. Expanding the area slightly to ensure proper connection with adjacent tiles
3. Rasterizing only the geometry that intersects with the expanded tile area
4. Building a navigation mesh for just that tile
5. Adding the tile to the main navigation mesh

The key functions for tile operations are:

```
buildTile(const float* pos) - Build a single tile at the specified position
buildAllTiles() - Build all tiles in the navigation mesh bounds
removeTile(const float* pos) - Remove a tile at the specified position
removeAllTiles() - Remove all tiles from the navigation mesh
```

Sources: [RecastDemo/Source/Sample_TileMesh.cpp:794-1172](), [RecastDemo/Source/Sample_TileMesh.cpp:646-698]()

## Navigation Mesh Testing Tools

The demo application includes several specialized tools for testing and modifying navigation meshes. These tools extend the `SampleTool` base class and provide interactive functionality within the demo environment.

### Available Testing Tools

```mermaid
classDiagram
    class SampleTool {
        <<abstract>>
        +init(Sample*)
        +type()
        +reset()
        +handleMenu()
        +handleClick()
        +handleRender()
        +handleRenderOverlay()
    }
    
    class NavMeshTesterTool {
        -m_navMesh: dtNavMesh*
        -m_navQuery: dtNavMeshQuery*
        +handleClick()
        +findPath()
        +randomPoint()
    }
    
    class NavMeshTileTool {
        -m_sample: Sample_TileMesh*
        -m_hitPos: float[3]
        +handleClick()
    }
    
    class NavMeshPruneTool {
        -m_flags: unsigned short
        +handleClick()
        +removePoly()
    }
    
    class OffMeshConnectionTool {
        -m_startPos: float[3]
        -m_endPos: float[3]
        +handleClick()
        +addConnection()
    }
    
    class ConvexVolumeTool {
        -m_polyPoints: float[MAX_PTS*3]
        -m_areaType: int
        +handleClick()
        +addVolume()
    }
    
    class CrowdTool {
        -m_crowd: dtCrowd*
        -m_targetPos: float[3]
        +handleClick()
        +addAgent()
        +removeAgent()
    }
    
    SampleTool <|-- NavMeshTesterTool
    SampleTool <|-- NavMeshTileTool
    SampleTool <|-- NavMeshPruneTool
    SampleTool <|-- OffMeshConnectionTool
    SampleTool <|-- ConvexVolumeTool
    SampleTool <|-- CrowdTool
```

Sources: [RecastDemo/Source/Sample_TileMesh.cpp:74-175](), [RecastDemo/Source/Sample_TileMesh.cpp:300-327]()

### Tool Functionality

Each tool provides specific functionality for working with navigation meshes:

1. **NavMeshTesterTool** - Test pathfinding between points on the navigation mesh
2. **NavMeshTileTool** - Create or remove individual tiles in a tiled navigation mesh
3. **NavMeshPruneTool** - Remove specific polygons from the navigation mesh
4. **OffMeshConnectionTool** - Create special connections between distant parts of the mesh
5. **ConvexVolumeTool** - Define custom areas with specific properties (like water or doors)
6. **CrowdTool** - Place and control multiple agents navigating the environment

The tools are selected through the demo application's UI and interact with the current sample to perform their functions:

```mermaid
sequenceDiagram
    participant User
    participant DemoApp as "Demo Application"
    participant Tool as "Testing Tool"
    participant Sample as "Sample Implementation"
    participant NavMesh as "Navigation Mesh"
    
    User->>DemoApp: Select Tool
    DemoApp->>Tool: Create Tool Instance
    DemoApp->>Tool: init(sample)
    User->>DemoApp: Click in 3D View
    DemoApp->>Tool: handleClick(start, end, shift)
    Tool->>Sample: Access Navigation Mesh
    Tool->>NavMesh: Modify/Query
    NavMesh-->>Tool: Results
    Tool-->>DemoApp: Update Visualization
    DemoApp-->>User: Display Results
```

Sources: [RecastDemo/Source/main.cpp:504-528](), [RecastDemo/Source/Sample_TileMesh.cpp:115-126]()

## NavMeshTileTool Details

The `NavMeshTileTool`, used in the `Sample_TileMesh` implementation, provides functionality for working with individual tiles in a tiled navigation mesh. This tool allows you to:

1. Build a specific tile by clicking on its location
2. Remove a specific tile by shift-clicking on its location
3. Build all tiles at once
4. Remove all tiles at once

The tool provides visual feedback by drawing a marker at the clicked position and displaying the tile coordinates (tx, ty) as an overlay.

When a tile is built, the demo displays:
- Build time in milliseconds
- Triangle count in the processed geometry
- Memory usage in kilobytes

Sources: [RecastDemo/Source/Sample_TileMesh.cpp:74-175](), [RecastDemo/Source/Sample_TileMesh.cpp:549-560]()

## Debug Visualization

One of the key features of the demo application is its ability to visualize the internal data structures used in the navigation mesh generation process. This helps in understanding and debugging issues with navigation mesh generation.

### Visualization Modes

The demo supports multiple visualization modes, each showing different aspects of the navigation mesh generation process:

| Mode | Description |
|------|-------------|
| Input Mesh | The original 3D geometry |
| Navmesh | The final navigation mesh |
| Navmesh Invis | Navigation mesh with transparency |
| Navmesh Trans | Semi-transparent navigation mesh |
| Navmesh BVTree | Bounding volume hierarchy for the navigation mesh |
| Navmesh Nodes | Search nodes from a pathfinding query |
| Navmesh Portals | Portal edges between polygons |
| Voxels | Voxelized representation of the geometry |
| Walkable Voxels | Voxels that are determined to be walkable |
| Compact | Compact heightfield representation |
| Compact Distance | Distance field within the compact heightfield |
| Compact Regions | Region identifiers in the compact heightfield |
| Region Connections | Connections between regions |
| Raw Contours | Unmodified contours extracted from regions |
| Both Contours | Raw and simplified contours |
| Contours | Simplified contours |
| Poly Mesh | Polygon mesh without detail |
| Poly Mesh Detail | Final detailed polygon mesh |

Sources: [RecastDemo/Source/Sample_TileMesh.cpp:339-419](), [RecastDemo/Source/Sample_TileMesh.cpp:421-547]()

## Running the Demo Application

The demo application provides a comprehensive user interface for working with all aspects of the navigation mesh generation and pathfinding system. The interface includes:

1. A 3D view for visualizing and interacting with the navigation mesh
2. A properties panel for configuring settings
3. A tools panel for selecting and using testing tools
4. A log panel for displaying output messages
5. Dropdown menus for selecting samples and input meshes

The application flow typically involves:

1. Loading a 3D mesh from the "Meshes" folder
2. Selecting a sample implementation (SoloMesh, TileMesh, etc.)
3. Configuring generation parameters
4. Building the navigation mesh
5. Using the testing tools to interact with the mesh
6. Visualizing the results using different debug modes

Sources: [RecastDemo/Source/main.cpp:197-929]()

## Integration with Test Cases

The demo application also supports loading and running predefined test cases stored in the "TestCases" folder. These test cases define:

1. The sample implementation to use
2. The input geometry to load
3. Specific tests to run on the generated navigation mesh

This feature allows for automated testing of the navigation system with predefined scenarios, helping to identify issues and verify correct behavior.

Sources: [RecastDemo/Source/main.cpp:763-880]()

---

The demo and testing tools provide a powerful environment for working with the RecastNavigation library, allowing you to visualize, test, and debug all aspects of the navigation mesh generation and pathfinding system. Through the combination of sample implementations, specialized tools, and comprehensive visualization options, you can gain a deep understanding of how the system works and how to configure it for your specific needs.

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- RecastDemo/Source/main.cpp

</details>



## Purpose and Scope

This document describes the architecture of the RecastDemo application, which serves as an interactive visualization and testing tool for the Recast Navigation library. The RecastDemo application provides a graphical interface for loading 3D meshes, configuring navigation mesh generation parameters, visualizing the build process, and testing pathfinding queries.

For details about the specific demonstration samples (Solo Mesh, Tile Mesh, etc.), see [Sample Implementations](#6.2). For interactive debugging tools provided by the demo, see [Interactive Tools](#6.3).

## Application Structure

The RecastDemo application is organized around a main loop architecture that coordinates rendering, input handling, simulation updates, and user interface management. The application uses SDL2 for windowing and input, OpenGL for 3D rendering, and an immediate-mode GUI library (imgui) for the user interface.

```mermaid
graph TB
    subgraph "Main Application - main.cpp"
        MainFunc["main()"]
        MainLoop["Main Loop<br/>(while !done)"]
    end
    
    subgraph "Core Components"
        InputGeom["InputGeom<br/>Mesh Loading"]
        Sample["Sample*<br/>Active Sample Instance"]
        TestCase["TestCase*<br/>Test Execution"]
        BuildContext["BuildContext ctx<br/>Build Logging"]
    end
    
    subgraph "Sample Types - g_samples[]"
        SoloMesh["Sample_SoloMesh"]
        TileMesh["Sample_TileMesh"]
        TempObstacles["Sample_TempObstacles"]
    end
    
    subgraph "Rendering Subsystems"
        SDL["SDL2<br/>Window & Events"]
        OpenGL["OpenGL<br/>3D Rendering"]
        ImGui["imgui<br/>UI Rendering"]
    end
    
    MainFunc --> MainLoop
    MainLoop --> InputGeom
    MainLoop --> Sample
    MainLoop --> TestCase
    MainLoop --> BuildContext
    
    Sample -.instantiated from.-> SoloMesh
    Sample -.instantiated from.-> TileMesh
    Sample -.instantiated from.-> TempObstacles
    
    MainLoop --> SDL
    MainLoop --> OpenGL
    MainLoop --> ImGui
    
    InputGeom -.passed to.-> Sample
    BuildContext -.passed to.-> Sample
```

**Sources:** [RecastDemo/Source/main.cpp:54-69](), [RecastDemo/Source/main.cpp:177-183]()

### Key Application State

The application maintains several key state variables throughout its execution:

| Variable | Type | Purpose |
|----------|------|---------|
| `geom` | `InputGeom*` | Loaded 3D mesh geometry and volumes |
| `sample` | `Sample*` | Active sample implementation (polymorphic) |
| `test` | `TestCase*` | Currently executing test case |
| `ctx` | `BuildContext` | Build logging and error reporting |
| `cameraPos`, `cameraEulers` | `float[]` | Camera position and orientation |
| `showMenu`, `showLog`, `showTools` | `bool` | UI visibility flags |

**Sources:** [RecastDemo/Source/main.cpp:177-183]()

## Main Loop Architecture

The main loop executes continuously until the user exits the application. It follows a fixed-timestep simulation pattern with frame rate limiting to prevent excessive CPU usage.

```mermaid
flowchart TD
    Start["Application Start<br/>SDL_Init, OpenGL setup"]
    LoopStart["Main Loop Begin<br/>line 197"]
    
    Events["Poll SDL Events<br/>SDL_PollEvent<br/>lines 205-359"]
    KeyInput["Process Keyboard Input<br/>SDLK_ESCAPE, SDLK_TAB, etc.<br/>lines 209-252"]
    MouseInput["Process Mouse Input<br/>Rotation, Clicks, Scroll<br/>lines 254-335"]
    WindowEvents["Handle Window Resize<br/>SDL_WINDOWEVENT_RESIZED<br/>lines 336-351"]
    
    HitTest["Hit Test Processing<br/>geom->raycastMesh<br/>lines 372-404"]
    
    SimUpdate["Fixed-Timestep Simulation<br/>SIM_RATE = 20 Hz<br/>lines 407-419"]
    SampleUpdate["sample->handleUpdate<br/>DELTA_TIME = 1/20s<br/>lines 414-417"]
    
    FrameLimit["Frame Rate Limiter<br/>MIN_FRAME_TIME = 1/40s<br/>lines 422-428"]
    
    ClearScreen["Clear Screen<br/>glClear<br/>lines 430-441"]
    SetupMatrices["Setup Projection & Modelview<br/>gluPerspective, glRotatef<br/>lines 443-457"]
    
    RenderGeom["Render Sample<br/>sample->handleRender<br/>lines 501-504"]
    
    RenderGUI["Render GUI<br/>imgui system<br/>lines 508-926"]
    MenuRendering["Properties Menu<br/>lines 539-621"]
    SampleDialog["Sample Selection Dialog<br/>lines 624-679"]
    LevelDialog["Level Selection Dialog<br/>lines 682-760"]
    TestDialog["Test Cases Dialog<br/>lines 763-880"]
    ToolsMenu["Tools Menu<br/>lines 894-903"]
    
    SwapBuffers["Swap Buffers<br/>SDL_GL_SwapWindow<br/>line 929"]
    
    CheckDone{"done?"}
    Cleanup["Cleanup<br/>Delete objects, SDL_Quit<br/>lines 932-939"]
    End["Application End"]
    
    Start --> LoopStart
    LoopStart --> Events
    Events --> KeyInput
    KeyInput --> MouseInput
    MouseInput --> WindowEvents
    WindowEvents --> HitTest
    HitTest --> SimUpdate
    SimUpdate --> SampleUpdate
    SampleUpdate --> FrameLimit
    FrameLimit --> ClearScreen
    ClearScreen --> SetupMatrices
    SetupMatrices --> RenderGeom
    RenderGeom --> RenderGUI
    RenderGUI --> MenuRendering
    MenuRendering --> SampleDialog
    SampleDialog --> LevelDialog
    LevelDialog --> TestDialog
    TestDialog --> ToolsMenu
    ToolsMenu --> SwapBuffers
    SwapBuffers --> CheckDone
    CheckDone -->|No| LoopStart
    CheckDone -->|Yes| Cleanup
    Cleanup --> End
```

**Sources:** [RecastDemo/Source/main.cpp:197-930]()

### Simulation Update Logic

The application uses a fixed-timestep simulation with time accumulation to ensure consistent physics regardless of frame rate:

```mermaid
flowchart LR
    DeltaTime["Calculate Delta Time<br/>dt = (currentTime - prevTime) / 1000"]
    Accumulate["Accumulate Time<br/>timeAcc += dt<br/>clamp to [-1, 1]"]
    CheckAcc{"timeAcc ><br/>DELTA_TIME?"}
    UpdateSample["sample->handleUpdate<br/>(DELTA_TIME)"]
    DecrementAcc["timeAcc -= DELTA_TIME<br/>simIter++"]
    CheckIter{"simIter < 5?"}
    Continue["Continue to Rendering"]
    
    DeltaTime --> Accumulate
    Accumulate --> CheckAcc
    CheckAcc -->|Yes| CheckIter
    CheckIter -->|Yes| UpdateSample
    CheckIter -->|No| CheckAcc
    UpdateSample --> DecrementAcc
    DecrementAcc --> CheckAcc
    CheckAcc -->|No| Continue
```

This pattern ensures that simulations run at exactly 20 Hz (`SIM_RATE = 20`, `DELTA_TIME = 1.0f / 20 = 0.05s`), with a maximum of 5 iterations per frame to prevent spiral of death scenarios.

**Sources:** [RecastDemo/Source/main.cpp:407-419]()

## Sample Management System

The RecastDemo application uses a factory pattern to instantiate different sample implementations. Each sample demonstrates a particular navigation mesh generation approach.

### Sample Factory Registration

```mermaid
graph LR
    subgraph "Factory Functions"
        createSolo["createSolo()<br/>returns Sample_SoloMesh*"]
        createTile["createTile()<br/>returns Sample_TileMesh*"]
        createTempObstacle["createTempObstacle()<br/>returns Sample_TempObstacles*"]
    end
    
    subgraph "g_samples Array"
        Item0["index 0:<br/>create=createSolo<br/>name='Solo Mesh'"]
        Item1["index 1:<br/>create=createTile<br/>name='Tile Mesh'"]
        Item2["index 2:<br/>create=createTempObstacle<br/>name='Temp Obstacles'"]
    end
    
    createSolo -.function pointer.-> Item0
    createTile -.function pointer.-> Item1
    createTempObstacle -.function pointer.-> Item2
```

**Sources:** [RecastDemo/Source/main.cpp:54-69]()

### Sample Lifecycle

When a user selects a sample from the UI, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant MainLoop as "Main Loop"
    participant GUI as "imgui UI"
    participant Factory as "g_samples[i].create()"
    participant Sample as "Sample* instance"
    participant Geom as "InputGeom* geom"
    
    User->>GUI: Click sample name
    GUI->>MainLoop: imguiItem returns true
    MainLoop->>Factory: Call create() function
    Factory->>Sample: new Sample_XXX()
    MainLoop->>MainLoop: delete old sample
    MainLoop->>Sample: setContext(&ctx)
    
    alt Has geometry loaded
        MainLoop->>Sample: handleMeshChanged(geom)
        Sample->>Geom: Access mesh data
    end
    
    MainLoop->>MainLoop: Update sampleName string
    MainLoop->>MainLoop: showSample = false
```

**Sources:** [RecastDemo/Source/main.cpp:630-650]()

### Sample Interface Methods

Each `Sample` subclass must implement the following virtual methods, which are called by the main loop:

| Method | Purpose | Called From |
|--------|---------|-------------|
| `handleMeshChanged(InputGeom*)` | Notification when geometry is loaded | [main.cpp:647]() |
| `handleSettings()` | Render sample-specific settings UI | [main.cpp:594]() |
| `handleBuild()` | Build navigation mesh with current settings | [main.cpp:599]() |
| `handleUpdate(float dt)` | Update simulation state | [main.cpp:416]() |
| `handleRender()` | Render 3D scene | [main.cpp:502]() |
| `handleRenderOverlay(...)` | Render 2D overlay | [main.cpp:522]() |
| `handleDebugMode()` | Render debug mode UI controls | [main.cpp:617]() |
| `handleTools()` | Render tool-specific UI | [main.cpp:900]() |
| `handleClick(...)` | Handle mouse click in 3D scene | [main.cpp:393]() |
| `handleToggle()` | Handle space bar toggle | [main.cpp:229]() |
| `handleStep()` | Handle single-step (key '1') | [main.cpp:234]() |

**Sources:** [RecastDemo/Source/main.cpp:228-234](), [RecastDemo/Source/main.cpp:393](), [RecastDemo/Source/main.cpp:416](), [RecastDemo/Source/main.cpp:502](), [RecastDemo/Source/main.cpp:522](), [RecastDemo/Source/main.cpp:594-617](), [RecastDemo/Source/main.cpp:900]()

## Input Handling System

The application processes input through SDL's event system, handling keyboard, mouse, and window events.

### Keyboard Input

```mermaid
graph TD
    KeyEvent["SDL_KEYDOWN Event"]
    
    Escape["SDLK_ESCAPE<br/>Exit application<br/>done = true"]
    Tab["SDLK_TAB<br/>Toggle menu<br/>showMenu = !showMenu"]
    T["SDLK_t<br/>Show test cases<br/>scanDirectory testCasesFolder"]
    Space["SDLK_SPACE<br/>sample->handleToggle"]
    One["SDLK_1<br/>sample->handleStep"]
    Nine["SDLK_9<br/>Save geometry set<br/>geom->saveGeomSet"]
    
    Movement["Movement Keys<br/>WASD, Arrow Keys<br/>Update move* variables"]
    UpDown["QE, PageUp/PageDown<br/>Vertical movement<br/>Update moveUp/moveDown"]
    
    KeyEvent --> Escape
    KeyEvent --> Tab
    KeyEvent --> T
    KeyEvent --> Space
    KeyEvent --> One
    KeyEvent --> Nine
    KeyEvent --> Movement
    KeyEvent --> UpDown
```

Continuous movement is handled separately through `SDL_GetKeyboardState()` polling, which updates movement variables (`moveFront`, `moveBack`, `moveLeft`, `moveRight`, `moveUp`, `moveDown`) that are smoothly interpolated using `rcClamp()`.

**Sources:** [RecastDemo/Source/main.cpp:209-252](), [RecastDemo/Source/main.cpp:471-477]()

### Mouse Input

Mouse input handles both camera rotation and hit testing for interaction with the 3D scene:

```mermaid
flowchart TD
    MouseButton["Mouse Button Event"]
    
    RightPress["SDL_BUTTON_RIGHT<br/>Pressed"]
    RightRelease["SDL_BUTTON_RIGHT<br/>Released"]
    LeftRelease["SDL_BUTTON_LEFT<br/>Released"]
    
    StartRotate["rotate = true<br/>Save origMousePos<br/>Save origCameraEulers"]
    
    CheckMoved{"movedDuringRotate?"}
    ProcessHit["processHitTest = true"]
    ProcessHitShift["Check KMOD_SHIFT"]
    
    MouseMotion["SDL_MOUSEMOTION"]
    UpdateRotate["Calculate dx, dy<br/>Update cameraEulers<br/>Set movedDuringRotate"]
    
    Raycast["geom->raycastMesh<br/>rayStart, rayEnd, hitTime"]
    
    CheckCtrl{"KMOD_CTRL?"}
    SetMarker["Set markerPosition"]
    SampleClick["sample->handleClick<br/>rayStart, pos, shift"]
    
    MouseButton --> RightPress
    MouseButton --> RightRelease
    MouseButton --> LeftRelease
    
    RightPress --> StartRotate
    RightRelease --> CheckMoved
    CheckMoved -->|No| ProcessHit
    CheckMoved -->|Yes| EndRotate["rotate = false"]
    
    LeftRelease --> ProcessHit
    ProcessHit --> ProcessHitShift
    
    MouseMotion --> UpdateRotate
    
    ProcessHitShift --> Raycast
    Raycast --> CheckCtrl
    CheckCtrl -->|Yes| SetMarker
    CheckCtrl -->|No| SampleClick
```

**Sources:** [RecastDemo/Source/main.cpp:279-335](), [RecastDemo/Source/main.cpp:372-404]()

### Camera Movement

Camera movement is computed from the accumulated movement variables and applied to the camera position:

```
movex = (moveRight - moveLeft) * keybSpeed * dt
movey = (moveBack - moveFront) * keybSpeed * dt + scrollZoom * 2.0f

cameraPos[0] += movex * modelviewMatrix[0]
cameraPos[1] += movex * modelviewMatrix[4]
cameraPos[2] += movex * modelviewMatrix[8]

cameraPos[0] += movey * modelviewMatrix[2]
cameraPos[1] += movey * modelviewMatrix[6]
cameraPos[2] += movey * modelviewMatrix[10]

cameraPos[1] += (moveUp - moveDown) * keybSpeed * dt
```

This transforms movement from camera-relative space to world space using the modelview matrix columns.

**Sources:** [RecastDemo/Source/main.cpp:479-497]()

## Rendering Pipeline

The rendering pipeline consists of two phases: 3D scene rendering and 2D GUI overlay rendering.

### 3D Scene Rendering Phase

```mermaid
flowchart TD
    SetViewport["glViewport(0, 0, width, height)"]
    ClearBuffers["glClear<br/>COLOR_BUFFER_BIT | DEPTH_BUFFER_BIT"]
    
    SetupBlend["glEnable(GL_BLEND)<br/>glBlendFunc(GL_SRC_ALPHA, ONE_MINUS_SRC_ALPHA)"]
    
    SetupDepth["glEnable(GL_DEPTH_TEST)<br/>glDepthFunc(GL_LEQUAL)"]
    
    SetupFog["glEnable(GL_FOG)<br/>glFogi(GL_FOG_MODE, GL_LINEAR)<br/>fogColor = 0.32, 0.31, 0.30"]
    
    ProjectionMatrix["glMatrixMode(GL_PROJECTION)<br/>glLoadIdentity<br/>gluPerspective(50.0, aspect, 1.0, camr)"]
    
    ModelviewMatrix["glMatrixMode(GL_MODELVIEW)<br/>glLoadIdentity<br/>glRotatef(cameraEulers)<br/>glTranslatef(-cameraPos)"]
    
    RenderSample["sample->handleRender()<br/>Draws navmesh, agents, etc"]
    RenderTest["test->handleRender()<br/>Draws test visualization"]
    
    SetViewport --> ClearBuffers
    ClearBuffers --> SetupBlend
    SetupBlend --> SetupDepth
    SetupDepth --> SetupFog
    SetupFog --> ProjectionMatrix
    ProjectionMatrix --> ModelviewMatrix
    ModelviewMatrix --> RenderSample
    RenderSample --> RenderTest
```

**Sources:** [RecastDemo/Source/main.cpp:430-504]()

### GUI Rendering Phase

After 3D rendering completes, the GUI is rendered using an orthographic projection:

```mermaid
flowchart TD
    DisableDepth["glDisable(GL_DEPTH_TEST)"]
    SetupOrtho["glMatrixMode(GL_PROJECTION)<br/>glLoadIdentity<br/>gluOrtho2D(0, width, 0, height)"]
    
    BeginFrame["imguiBeginFrame<br/>mousePos, mouseButtonMask, mouseScroll"]
    
    SampleOverlay["sample->handleRenderOverlay"]
    TestOverlay["test->handleRenderOverlay"]
    
    PropertiesMenu["Properties ScrollArea<br/>Sample selection<br/>Mesh selection<br/>Build button<br/>Settings"]
    
    SampleDialog["Sample Selection Dialog<br/>imguiBeginScrollArea<br/>List g_samples"]
    
    LevelDialog["Level Selection Dialog<br/>scanDirectory meshesFolder<br/>Load .obj or .gset files"]
    
    TestDialog["Test Cases Dialog<br/>scanDirectory testCasesFolder<br/>Load .txt test files"]
    
    LogWindow["Log ScrollArea<br/>ctx.getLogText(i)"]
    
    ToolsMenu["Tools ScrollArea<br/>sample->handleTools"]
    
    Marker["Draw Marker Circle<br/>glBegin(GL_LINE_LOOP)"]
    
    EndFrame["imguiEndFrame<br/>imguiRenderGLDraw"]
    
    SwapBuffers["SDL_GL_SwapWindow"]
    
    DisableDepth --> SetupOrtho
    SetupOrtho --> BeginFrame
    BeginFrame --> SampleOverlay
    SampleOverlay --> TestOverlay
    TestOverlay --> PropertiesMenu
    PropertiesMenu --> SampleDialog
    SampleDialog --> LevelDialog
    LevelDialog --> TestDialog
    TestDialog --> LogWindow
    LogWindow --> ToolsMenu
    ToolsMenu --> Marker
    Marker --> EndFrame
    EndFrame --> SwapBuffers
```

**Sources:** [RecastDemo/Source/main.cpp:508-929]()

## Geometry Loading System

The `InputGeom` class manages loading and storage of 3D mesh data. When a user selects a mesh file, the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant MainLoop as "Main Loop"
    participant FileDialog as "Level Dialog"
    participant InputGeom as "InputGeom"
    participant BuildContext as "BuildContext ctx"
    participant Sample as "Sample* sample"
    
    User->>FileDialog: Select mesh file
    FileDialog->>MainLoop: levelToLoad set
    MainLoop->>MainLoop: delete old geom
    MainLoop->>InputGeom: new InputGeom()
    MainLoop->>InputGeom: load(&ctx, path)
    
    alt Load Success
        InputGeom->>BuildContext: Log success
        MainLoop->>Sample: handleMeshChanged(geom)
        MainLoop->>MainLoop: Update camera bounds
    else Load Failure
        InputGeom->>BuildContext: Log errors
        MainLoop->>MainLoop: delete geom, set to null
        MainLoop->>MainLoop: showLog = true
    end
```

The system supports two file formats:
- `.obj` files: Standard Wavefront OBJ mesh format
- `.gset` files: Geometry set format that includes convex volumes and off-mesh connections

**Sources:** [RecastDemo/Source/main.cpp:699-756]()

### Camera Auto-Adjustment

When geometry is loaded, the camera automatically adjusts to frame the mesh bounds:

```
camr = sqrt(sqr(bmax[0]-bmin[0]) + sqr(bmax[1]-bmin[1]) + sqr(bmax[2]-bmin[2])) / 2
cameraPos = (bmax + bmin) / 2 + camr
camr *= 3

cameraEulers[0] = 45
cameraEulers[1] = -45

glFogf(GL_FOG_START, camr * 0.1f)
glFogf(GL_FOG_END, camr * 1.25f)
```

This positions the camera at a 45-degree angle above and to the side of the mesh, with fog distances scaled to the mesh size.

**Sources:** [RecastDemo/Source/main.cpp:662-676](), [RecastDemo/Source/main.cpp:741-755]()

## Test Case System

The application includes a test case execution system that can automatically load a sample, build a navigation mesh, and run pathfinding tests:

```mermaid
flowchart TD
    SelectTest["User selects test from UI"]
    LoadTest["test = new TestCase<br/>test->load(path)"]
    
    GetSample["test->getSampleName"]
    CreateSample["Create matching Sample instance<br/>from g_samples array"]
    
    GetGeom["test->getGeomFileName"]
    LoadGeom["Load InputGeom from meshesFolder"]
    
    SetContext["sample->setContext(&ctx)"]
    MeshChanged["sample->handleMeshChanged(geom)"]
    Settings["sample->handleSettings"]
    Build["sample->handleBuild"]
    
    RunTests["test->doTests<br/>sample->getNavMesh<br/>sample->getNavMeshQuery"]
    
    UpdateCamera["Adjust camera bounds"]
    
    SelectTest --> LoadTest
    LoadTest --> GetSample
    GetSample --> CreateSample
    CreateSample --> GetGeom
    GetGeom --> LoadGeom
    LoadGeom --> SetContext
    SetContext --> MeshChanged
    MeshChanged --> Settings
    Settings --> Build
    Build --> RunTests
    RunTests --> UpdateCamera
```

Test cases are stored as `.txt` files in the `TestCases` folder and contain sample configuration, mesh references, and test parameters.

**Sources:** [RecastDemo/Source/main.cpp:763-877]()

## Initialization and Cleanup

### Application Initialization

The application initialization sequence:

```mermaid
flowchart LR
    SDLInit["SDL_Init<br/>SDL_INIT_EVERYTHING"]
    SetHints["SDL_SetHint<br/>RENDER_DRIVER = 'opengl'"]
    GLAttributes["SDL_GL_SetAttribute<br/>DOUBLEBUFFER, DEPTH_SIZE<br/>MULTISAMPLESAMPLES = 4"]
    CreateWindow["SDL_CreateWindowAndRenderer<br/>width x height<br/>SDL_WINDOW_OPENGL | RESIZABLE"]
    ImGuiInit["imguiRenderGLInit<br/>'DroidSans.ttf'"]
    GLSetup["OpenGL Setup<br/>glEnable(GL_FOG)<br/>glEnable(GL_CULL_FACE)<br/>glDepthFunc(GL_LEQUAL)"]
    
    SDLInit --> SetHints
    SetHints --> GLAttributes
    GLAttributes --> CreateWindow
    CreateWindow --> ImGuiInit
    ImGuiInit --> GLSetup
```

**Sources:** [RecastDemo/Source/main.cpp:73-195]()

### Application Cleanup

On exit, the application performs cleanup in the following order:

```
imguiRenderGLDestroy()
SDL_Quit()
delete sample
delete geom
```

**Sources:** [RecastDemo/Source/main.cpp:932-939]()

## Build System Integration

The RecastDemo application links against multiple libraries:

| Library | Purpose |
|---------|---------|
| SDL2 | Window management and input handling |
| OpenGL/GLU | 3D graphics rendering |
| Recast | Navigation mesh generation |
| Detour | Pathfinding and queries |
| DetourCrowd | Agent crowd simulation |
| DetourTileCache | Dynamic obstacle management |
| DebugUtils | Debug visualization utilities |

The `Sample` implementations use these libraries to demonstrate their functionality. The main application remains library-agnostic, delegating all navigation-specific logic to the active `Sample` instance.

**Sources:** [RecastDemo/Source/main.cpp:22-44]()

---

# Page: Sample Implementations

# Sample Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- RecastDemo/Source/Sample_TileMesh.cpp
- RecastDemo/Source/main.cpp

</details>



## Purpose and Scope

This document describes the sample implementations provided in the RecastDemo application that demonstrate different approaches to navigation mesh generation. Each sample showcases a specific use case: single continuous meshes, tiled meshes for large worlds, and dynamic obstacle handling. The samples serve as reference implementations for integrating Recast Navigation into applications.

For information about the demo application architecture and main loop, see [Application Architecture](#6.1). For interactive tools used within these samples, see [Interactive Tools](#6.3).

## Sample Registration System

The RecastDemo application uses a factory pattern to register and instantiate different sample types. The sample selection is managed through the main application loop.

```mermaid
graph TB
    MainLoop["main.cpp<br/>Application Main Loop"]
    SampleItem["SampleItem<br/>Factory Structure"]
    
    SoloFactory["createSolo()<br/>Factory Function"]
    TileFactory["createTile()<br/>Factory Function"]
    TempFactory["createTempObstacle()<br/>Factory Function"]
    
    SoloSample["Sample_SoloMesh<br/>Single Continuous Mesh"]
    TileSample["Sample_TileMesh<br/>Tiled Mesh"]
    TempSample["Sample_TempObstacles<br/>Dynamic Obstacles"]
    
    SamplesArray["g_samples[]<br/>Registered Samples"]
    
    MainLoop --> SamplesArray
    SamplesArray --> SampleItem
    SampleItem --> SoloFactory
    SampleItem --> TileFactory
    SampleItem --> TempFactory
    
    SoloFactory --> SoloSample
    TileFactory --> TileSample
    TempFactory --> TempSample
    
    SoloSample --> Sample["Sample<br/>Base Class"]
    TileSample --> Sample
    TempSample --> Sample
```

**Sources:** [RecastDemo/Source/main.cpp:54-69]()

The registration array defines available samples with their display names and factory functions:

| Sample Name | Factory Function | Class | Primary Use Case |
|------------|------------------|-------|------------------|
| "Solo Mesh" | `createSolo()` | `Sample_SoloMesh` | Single continuous navigation mesh |
| "Tile Mesh" | `createTile()` | `Sample_TileMesh` | Tiled navigation mesh for large worlds |
| "Temp Obstacles" | `createTempObstacle()` | `Sample_TempObstacles` | Dynamic obstacle integration |

**Sources:** [RecastDemo/Source/main.cpp:59-68]()

## Sample_SoloMesh: Single Continuous Mesh

`Sample_SoloMesh` generates a single continuous navigation mesh covering the entire input geometry. This approach is suitable for small to medium-sized environments where the entire navigable area fits in memory.

### Key Characteristics

- **Single Mesh**: Generates one contiguous `dtNavMesh` without tiling
- **Simpler Setup**: No tile coordinate management required
- **Memory**: Entire mesh loaded in memory at once
- **Rebuild**: Requires full regeneration for any changes
- **Best For**: Indoor levels, small outdoor areas, static geometry

The build process follows the complete Recast pipeline from voxelization through detail mesh generation, producing a single Detour navigation mesh tile.

**Sources:** [RecastDemo/Source/main.cpp:59]()

## Sample_TileMesh: Tiled Navigation Mesh

`Sample_TileMesh` demonstrates tiled navigation mesh generation, dividing the world into a grid of tiles. This approach scales to large worlds and supports incremental updates.

```mermaid
graph TB
    subgraph "Sample_TileMesh Class Structure"
        Sample_TileMesh["Sample_TileMesh"]
        
        Config["Configuration<br/>m_tileSize<br/>m_maxTiles<br/>m_maxPolysPerTile"]
        
        IntermediateData["Intermediate Data<br/>m_solid: rcHeightfield<br/>m_chf: rcCompactHeightfield<br/>m_cset: rcContourSet<br/>m_pmesh: rcPolyMesh<br/>m_dmesh: rcPolyMeshDetail"]
        
        BuildMethods["Build Methods<br/>buildTileMesh(tx, ty)<br/>buildTile(pos)<br/>buildAllTiles()<br/>removeTile(pos)"]
        
        NavMesh["dtNavMesh<br/>Tiled Storage"]
        NavQuery["dtNavMeshQuery<br/>Pathfinding"]
        
        Sample_TileMesh --> Config
        Sample_TileMesh --> IntermediateData
        Sample_TileMesh --> BuildMethods
        Sample_TileMesh --> NavMesh
        Sample_TileMesh --> NavQuery
    end
    
    subgraph "Supporting Classes"
        NavMeshTileTool["NavMeshTileTool<br/>Interactive Tile Building"]
        Tools["Tool Integration<br/>NavMeshTesterTool<br/>OffMeshConnectionTool<br/>ConvexVolumeTool<br/>CrowdTool"]
    end
    
    Sample_TileMesh --> NavMeshTileTool
    Sample_TileMesh --> Tools
```

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:177-201](), [RecastDemo/Source/Sample_TileMesh.cpp:74-175]()

### Tile Configuration

The tile size and capacity parameters are calculated based on the input geometry bounds and available tile ID bits:

```mermaid
graph LR
    InputBounds["Input Geometry Bounds<br/>bmin, bmax"]
    CellSize["Cell Size<br/>m_cellSize"]
    
    GridCalc["Grid Calculation<br/>rcCalcGridSize()"]
    TileSize["Tile Size<br/>m_tileSize"]
    
    TileGrid["Tile Grid<br/>tw x th tiles"]
    
    BitAllocation["Bit Allocation<br/>22 bits total"]
    TileBits["Tile Bits<br/>min(ilog2(tw*th), 14)"]
    PolyBits["Poly Bits<br/>22 - tileBits"]
    
    MaxTiles["m_maxTiles<br/>1 << tileBits"]
    MaxPolys["m_maxPolysPerTile<br/>1 << polyBits"]
    
    InputBounds --> GridCalc
    CellSize --> GridCalc
    GridCalc --> TileGrid
    
    TileSize --> TileGrid
    TileGrid --> BitAllocation
    
    BitAllocation --> TileBits
    BitAllocation --> PolyBits
    
    TileBits --> MaxTiles
    PolyBits --> MaxPolys
```

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:239-268]()

The tile ID encoding uses 22 bits total, divided between tile identification and polygon identification within a tile. The allocation is:
- **Tile Bits**: Up to 14 bits for tile coordinates (maximum 16,384 tiles)
- **Polygon Bits**: Remaining bits for polygons per tile (e.g., 8 bits = 256 polygons per tile)

This ensures that polygon references (`dtPolyRef`) can uniquely identify any polygon in the entire tiled mesh.

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:252-262]()

### Tile Building Pipeline

Individual tiles are built using the complete Recast pipeline with border expansion to ensure connectivity:

```mermaid
graph TB
    TileRequest["Tile Build Request<br/>buildTile(pos) or<br/>buildTileMesh(tx, ty)"]
    
    CalculateBounds["Calculate Tile Bounds<br/>Expand by borderSize"]
    
    Voxelization["Voxelization<br/>rcCreateHeightfield<br/>rcRasterizeTriangles"]
    
    Filtering["Filtering<br/>rcFilterLowHangingWalkableObstacles<br/>rcFilterLedgeSpans<br/>rcFilterWalkableLowHeightSpans"]
    
    Compact["Compact Heightfield<br/>rcBuildCompactHeightfield<br/>rcErodeWalkableArea"]
    
    Regions["Region Partitioning<br/>Watershed/Monotone/Layers"]
    
    Contours["Contour Extraction<br/>rcBuildContours"]
    
    PolyMesh["Polygon Mesh<br/>rcBuildPolyMesh"]
    
    DetailMesh["Detail Mesh<br/>rcBuildPolyMeshDetail"]
    
    NavMeshData["Navigation Mesh Data<br/>dtCreateNavMeshData"]
    
    AddToNavMesh["Add to dtNavMesh<br/>addTile()"]
    
    TileRequest --> CalculateBounds
    CalculateBounds --> Voxelization
    Voxelization --> Filtering
    Filtering --> Compact
    Compact --> Regions
    Regions --> Contours
    Contours --> PolyMesh
    PolyMesh --> DetailMesh
    DetailMesh --> NavMeshData
    NavMeshData --> AddToNavMesh
```

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:794-1172]()

### Border Expansion

Tiles are expanded by a border size to ensure proper connectivity at tile boundaries. The border area processes geometry from neighboring tiles but does not generate navigable polygons:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `cfg.borderSize` | `walkableRadius + 3` | Padding around tile |
| `cfg.width` | `tileSize + borderSize*2` | Total heightfield width |
| `cfg.height` | `tileSize + borderSize*2` | Total heightfield height |
| Border geometry | Expanded bounds | Includes neighbor data |
| Border polygons | Removed | Not added to final mesh |

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:826-858]()

The expanded bounding box queries input geometry from neighboring areas, ensuring that rasterization and region building produce meshes that connect seamlessly. No polygons are generated in the border region itself.

### Chunked Geometry Processing

The implementation uses `rcChunkyTriMesh` for efficient spatial queries when rasterizing tiles:

```mermaid
graph LR
    ChunkyMesh["rcChunkyTriMesh<br/>Spatial Partitioning"]
    TileBounds["Tile Bounds<br/>tbmin, tbmax"]
    
    OverlapQuery["rcGetChunksOverlappingRect<br/>Find Relevant Chunks"]
    
    ChunkList["Chunk IDs<br/>cid[] array"]
    
    ChunkIteration["Iterate Chunks<br/>for each chunk"]
    
    TriangleData["Triangle Data<br/>verts, ctris, nctris"]
    
    MarkWalkable["rcMarkWalkableTriangles<br/>Classify triangles"]
    
    Rasterize["rcRasterizeTriangles<br/>Add to heightfield"]
    
    ChunkyMesh --> OverlapQuery
    TileBounds --> OverlapQuery
    OverlapQuery --> ChunkList
    ChunkList --> ChunkIteration
    ChunkIteration --> TriangleData
    TriangleData --> MarkWalkable
    MarkWalkable --> Rasterize
```

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:893-919]()

This approach only processes triangles that intersect the tile bounds, significantly improving performance for large meshes.

### Tile Management Methods

The `Sample_TileMesh` class provides methods for interactive and programmatic tile management:

| Method | Parameters | Description |
|--------|-----------|-------------|
| `buildTile()` | `const float* pos` | Build single tile at world position |
| `removeTile()` | `const float* pos` | Remove single tile at world position |
| `buildAllTiles()` | None | Build all tiles in grid |
| `removeAllTiles()` | None | Remove all tiles from navmesh |
| `getTilePos()` | `const float* pos, int& tx, int& ty` | Convert world position to tile coordinates |
| `buildTileMesh()` | `int tx, int ty, const float* bmin, const float* bmax, int& dataSize` | Core tile building implementation |

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:646-791]()

The `buildTile()` method demonstrates the typical workflow:

1. Convert world position to tile coordinates (tx, ty)
2. Calculate tile bounds based on tile size and cell size
3. Call `buildTileMesh()` to generate navigation data
4. Remove any existing tile at that location
5. Add new tile data to `dtNavMesh` with `DT_TILE_FREE_DATA` flag

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:646-686]()

### Region Partitioning Strategies

`Sample_TileMesh` supports three region partitioning methods, selectable through `m_partitionType`:

```mermaid
graph TB
    CompactField["rcCompactHeightfield"]
    
    PartitionChoice{"Partition Type"}
    
    Watershed["SAMPLE_PARTITION_WATERSHED<br/>rcBuildDistanceField<br/>rcBuildRegions"]
    Monotone["SAMPLE_PARTITION_MONOTONE<br/>rcBuildRegionsMonotone"]
    Layers["SAMPLE_PARTITION_LAYERS<br/>rcBuildLayerRegions"]
    
    WatershedResult["Nice tessellation<br/>Slow<br/>Best for precompute"]
    MonotoneResult["Fastest<br/>Long thin polygons<br/>Quick generation"]
    LayersResult["Balanced speed<br/>Good tessellation<br/>Best for tiled"]
    
    CompactField --> PartitionChoice
    PartitionChoice -->|"m_partitionType == WATERSHED"| Watershed
    PartitionChoice -->|"m_partitionType == MONOTONE"| Monotone
    PartitionChoice -->|"m_partitionType == LAYERS"| Layers
    
    Watershed --> WatershedResult
    Monotone --> MonotoneResult
    Layers --> LayersResult
```

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:997-1031]()

The implementation includes detailed comments on the trade-offs:

- **Watershed**: Classic Recast partitioning, produces best tessellation but slowest. Can have corner cases with holes/overlaps
- **Monotone**: Fastest option, guaranteed no holes/overlaps but creates long thin polygons that may cause path detours
- **Layer**: Good balance for tiled navmeshes with medium/small tiles, faster than watershed with better tessellation than monotone

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:971-995]()

### NavMeshTileTool Integration

The `NavMeshTileTool` class provides interactive tile building within the demo:

```mermaid
graph TB
    NavMeshTileTool["NavMeshTileTool<br/>SampleTool"]
    
    ClickHandler["handleClick<br/>Mouse Input"]
    
    BuildAction["Left Click<br/>buildTile(hitPos)"]
    RemoveAction["Shift + Left Click<br/>removeTile(hitPos)"]
    
    MenuHandler["handleMenu<br/>UI Controls"]
    
    BuildAll["Create All Button<br/>buildAllTiles()"]
    RemoveAll["Remove All Button<br/>removeAllTiles()"]
    
    Render["handleRender<br/>Visual Feedback"]
    
    TileCoords["Tile Coordinates<br/>Display tx, ty"]
    
    NavMeshTileTool --> ClickHandler
    NavMeshTileTool --> MenuHandler
    NavMeshTileTool --> Render
    
    ClickHandler --> BuildAction
    ClickHandler --> RemoveAction
    
    MenuHandler --> BuildAll
    MenuHandler --> RemoveAll
    
    Render --> TileCoords
```

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:74-175]()

The tool tracks the hit position and displays a crosshair marker at the current mouse location, showing the tile coordinates when hovering over the mesh.

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:134-169]()

## Sample_TempObstacles: Dynamic Obstacle Handling

`Sample_TempObstacles` demonstrates the `DetourTileCache` library for handling dynamic obstacles. This sample extends the tiled approach with support for adding and removing obstacles at runtime, triggering incremental tile rebuilds.

### Key Characteristics

- **Base**: Extends tiled mesh approach
- **Dynamic Updates**: Add/remove cylindrical or box obstacles
- **Tile Cache**: Compressed tile storage with `dtTileCache`
- **Incremental Rebuild**: Only affected tiles are regenerated
- **Best For**: Environments with moving obstacles, doors, destructible objects

The sample maintains a base layer of navigation data in compressed form, allowing efficient rebuilds when obstacles change.

**Sources:** [RecastDemo/Source/main.cpp:61]()

## Tool Integration Across Samples

All sample implementations support integration with various interactive tools through the `Sample` base class interface:

| Tool | Type Constant | Class | Purpose |
|------|--------------|-------|---------|
| Test Navmesh | `TOOL_NAVMESH_TESTER` | `NavMeshTesterTool` | Pathfinding queries and visualization |
| Prune Navmesh | `TOOL_NAVMESH_PRUNE` | `NavMeshPruneTool` | Remove specific polygons |
| Create Tiles | `TOOL_TILE_EDIT` | `NavMeshTileTool` | Interactive tile building (TileMesh only) |
| Off-Mesh Links | `TOOL_OFFMESH_CONNECTION` | `OffMeshConnectionTool` | Manual connection creation |
| Convex Volumes | `TOOL_CONVEX_VOLUME` | `ConvexVolumeTool` | Area type marking |
| Crowds | `TOOL_CROWD` | `CrowdTool` | Multi-agent simulation |

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:300-337]()

The `handleTools()` method in each sample creates radio buttons for tool selection and delegates menu rendering to the active tool through its `handleMenu()` interface.

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:300-337]()

## Debug Visualization Modes

Samples support multiple debug visualization modes to inspect intermediate build stages:

```mermaid
graph TB
    Sample["Sample Implementation"]
    
    KeepInterResults["m_keepInterResults<br/>Configuration Flag"]
    
    IntermediateData["Intermediate Data<br/>m_solid<br/>m_chf<br/>m_cset<br/>m_pmesh<br/>m_dmesh"]
    
    DrawModes["Debug Draw Modes"]
    
    Voxels["DRAWMODE_VOXELS<br/>DRAWMODE_VOXELS_WALKABLE"]
    Compact["DRAWMODE_COMPACT<br/>DRAWMODE_COMPACT_DISTANCE<br/>DRAWMODE_COMPACT_REGIONS"]
    Contours["DRAWMODE_RAW_CONTOURS<br/>DRAWMODE_CONTOURS<br/>DRAWMODE_BOTH_CONTOURS"]
    Mesh["DRAWMODE_POLYMESH<br/>DRAWMODE_POLYMESH_DETAIL"]
    NavMesh["DRAWMODE_NAVMESH<br/>DRAWMODE_NAVMESH_TRANS<br/>DRAWMODE_NAVMESH_BVTREE"]
    
    Sample --> KeepInterResults
    KeepInterResults -->|"true"| IntermediateData
    IntermediateData --> DrawModes
    
    DrawModes --> Voxels
    DrawModes --> Compact
    DrawModes --> Contours
    DrawModes --> Mesh
    DrawModes --> NavMesh
```

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:339-419](), [RecastDemo/Source/Sample_TileMesh.cpp:421-547]()

When `m_keepInterResults` is enabled, the sample retains intermediate data structures after building, allowing visualization of:

- **Voxels**: Raw heightfield spans showing voxelization results
- **Compact Heightfield**: Compacted representation with distance field and regions
- **Contours**: Raw and simplified contours before polygonization
- **Polygon Mesh**: Coarse navigation mesh without detail
- **Detail Mesh**: Final mesh with height detail triangulation
- **Navigation Mesh**: Final runtime format with BVTree, portals, nodes

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:230-234](), [RecastDemo/Source/Sample_TileMesh.cpp:921-956](), [RecastDemo/Source/Sample_TileMesh.cpp:1080-1086]()

## Settings and Parameters

Each sample exposes configuration parameters through the `handleSettings()` interface, rendering UI controls for:

| Parameter Category | Sample_TileMesh Parameters | Description |
|-------------------|---------------------------|-------------|
| Tiling | `m_tileSize` | Voxels per tile edge (16-1024) |
| Build Control | `m_keepInterResults` | Retain intermediate data for visualization |
| Build Control | `m_buildAll` | Build all tiles on mesh load |
| Persistence | Save/Load buttons | Serialize entire tiled navmesh |

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:226-298]()

Common parameters inherited from the base `Sample` class include cell size, agent parameters (height, radius, max climb), region sizes, and edge parameters. See [Application Architecture](#6.1) for base class documentation.

## Performance Metrics

The samples track and display build performance metrics:

```mermaid
graph LR
    BuildTimer["RC_TIMER_TOTAL<br/>Build Timer"]
    
    TileBuild["Tile Build<br/>buildTileMesh()"]
    
    Metrics["Performance Metrics"]
    
    BuildTime["m_tileBuildTime<br/>Milliseconds"]
    MemUsage["m_tileMemUsage<br/>Kilobytes"]
    TriCount["m_tileTriCount<br/>Triangle Count"]
    
    Overlay["Render Overlay<br/>Display Stats"]
    
    BuildTimer --> TileBuild
    TileBuild --> Metrics
    
    Metrics --> BuildTime
    Metrics --> MemUsage
    Metrics --> TriCount
    
    Metrics --> Overlay
```

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:802-803](), [RecastDemo/Source/Sample_TileMesh.cpp:1160-1168](), [RecastDemo/Source/Sample_TileMesh.cpp:549-565]()

For multi-tile builds, `m_totalBuildTimeMs` accumulates the time across all tiles, providing overall build performance data.

**Sources:** [RecastDemo/Source/Sample_TileMesh.cpp:180](), [RecastDemo/Source/Sample_TileMesh.cpp:771](), [RecastDemo/Source/Sample_TileMesh.cpp:291]()

---

# Page: Interactive Tools

# Interactive Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- RecastDemo/Source/main.cpp

</details>



This document describes the interactive tools provided by the RecastDemo application that allow users to test, visualize, and manipulate navigation meshes and agents. These tools provide functionality for pathfinding testing, off-mesh connection creation, convex volume definition, and debug visualization. For information about the overall demo application structure, see [Application Architecture](#6.1). For details on the sample implementations that host these tools, see [Sample Implementations](#6.2).

## Tool System Overview

The RecastDemo application provides an interactive tool system that enables users to perform various operations on navigation meshes through mouse and keyboard input. Tools are managed by the active `Sample` instance and rendered in the left-side "Tools" panel of the UI.

Each tool provides specific functionality:
- **NavMeshTesterTool**: Tests pathfinding queries including path finding, distance queries, and raycasting
- **OffMeshConnectionTool**: Creates bidirectional or unidirectional off-mesh connections between navigation mesh polygons
- **ConvexVolumeTool**: Defines convex volume regions that modify area costs or mark areas as unwalkable
- **Debug Visualization**: Renders navigation mesh internals, search graphs, and agent states

Tools operate through a common interaction pattern: they receive hit test events from mouse clicks, process the input based on their current mode, and render their state in both the 3D viewport and the UI panel.

**Sources:** [RecastDemo/Source/main.cpp:893-903]()

## Tool Architecture and Lifecycle

```mermaid
graph TB
    subgraph "Main Loop"
        EventLoop["Main Event Loop<br/>(main.cpp)"]
        HitTest["Hit Test Processing<br/>raycastMesh()"]
        ToolPanel["Tools UI Panel<br/>imguiBeginScrollArea()"]
    end
    
    subgraph "Sample Management"
        Sample["Sample Instance<br/>(Sample_SoloMesh, etc)"]
        HandleClick["handleClick()<br/>(rayStart, hitPos, shift)"]
        HandleTools["handleTools()<br/>(render tool UI)"]
    end
    
    subgraph "Individual Tools"
        NavTester["NavMeshTesterTool<br/>(pathfinding tests)"]
        OffMesh["OffMeshConnectionTool<br/>(link creation)"]
        ConvexVol["ConvexVolumeTool<br/>(area marking)"]
    end
    
    subgraph "Rendering"
        RenderOverlay["handleRenderOverlay()<br/>(3D visualization)"]
        DebugDraw["Debug Draw API<br/>(duDebugDraw)"]
    end
    
    EventLoop --> HitTest
    HitTest --> HandleClick
    EventLoop --> ToolPanel
    ToolPanel --> HandleTools
    
    Sample --> HandleClick
    Sample --> HandleTools
    
    HandleClick --> NavTester
    HandleClick --> OffMesh
    HandleClick --> ConvexVol
    
    HandleTools --> NavTester
    HandleTools --> OffMesh
    HandleTools --> ConvexVol
    
    NavTester --> RenderOverlay
    OffMesh --> RenderOverlay
    ConvexVol --> RenderOverlay
    
    RenderOverlay --> DebugDraw
```

**Diagram: Tool system data flow from input events to rendering**

The tool system follows this execution flow:

1. **Event Processing**: The main loop captures mouse clicks and determines the 3D ray from screen coordinates
2. **Hit Testing**: Ray intersection with the input geometry determines the 3D position
3. **Tool Dispatch**: The active sample's `handleClick()` method dispatches to the current tool
4. **Tool State Update**: Tools update their internal state based on the click position and modifiers
5. **UI Rendering**: Tools render controls and status in the left panel via `handleTools()`
6. **3D Visualization**: Tools render markers, paths, and regions via `handleRenderOverlay()`

**Sources:** [RecastDemo/Source/main.cpp:372-404](), [RecastDemo/Source/main.cpp:893-903]()

## Input Handling and Hit Testing

The demo application provides a hit testing system that converts 2D screen coordinates into 3D world positions by raycasting against the input geometry.

### Ray Generation and Hit Detection

```mermaid
graph LR
    subgraph "Screen Space"
        MousePos["Mouse Position<br/>(mousePos[2])"]
    end
    
    subgraph "Projection"
        Unproject["gluUnProject()<br/>(screen to world)"]
        RayStart["rayStart[3]<br/>(near plane)"]
        RayEnd["rayEnd[3]<br/>(far plane)"]
    end
    
    subgraph "Intersection"
        Raycast["geom->raycastMesh()<br/>(triangle intersection)"]
        HitTime["hitTime<br/>(parametric distance)"]
        HitPos["3D Hit Position<br/>(rayStart + t * dir)"]
    end
    
    subgraph "Dispatch"
        CheckMod["Check Modifiers<br/>(Ctrl, Shift)"]
        Marker["Set Marker<br/>(Ctrl+Click)"]
        ToolClick["sample->handleClick()<br/>(tool processing)"]
    end
    
    MousePos --> Unproject
    Unproject --> RayStart
    Unproject --> RayEnd
    RayStart --> Raycast
    RayEnd --> Raycast
    Raycast --> HitTime
    HitTime --> HitPos
    HitPos --> CheckMod
    CheckMod --> Marker
    CheckMod --> ToolClick
```

**Diagram: Hit testing pipeline from mouse input to tool dispatch**

The hit testing process occurs when the user clicks in the 3D viewport:

| Step | Operation | Code Reference |
|------|-----------|----------------|
| **1. Ray Generation** | Convert mouse coordinates to 3D ray using projection matrices | [RecastDemo/Source/main.cpp:459-468]() |
| **2. Triangle Intersection** | Test ray against all input mesh triangles | [RecastDemo/Source/main.cpp:375]() |
| **3. Hit Position Calculation** | Compute 3D position from hit time: `pos = rayStart + (rayEnd - rayStart) * hitTime` | [RecastDemo/Source/main.cpp:389-392]() |
| **4. Modifier Detection** | Check for Ctrl (marker mode) or Shift (alternate tool mode) | [RecastDemo/Source/main.cpp:379, 314]() |
| **5. Tool Dispatch** | Forward hit to active tool via `sample->handleClick()` | [RecastDemo/Source/main.cpp:393]() |

### Marker System

The demo provides a marker system for placing reference points in the scene. When the user Ctrl+clicks on the geometry, a yellow marker circle is placed at the hit position. The marker persists across frames and can be used as a reference point for tool operations.

```cpp
// Marker placement on Ctrl+Click
if (SDL_GetModState() & KMOD_CTRL)
{
    markerPositionSet = true;
    markerPosition[0] = rayStart[0] + (rayEnd[0] - rayStart[0]) * hitTime;
    markerPosition[1] = rayStart[1] + (rayEnd[1] - rayStart[1]) * hitTime;
    markerPosition[2] = rayStart[2] + (rayEnd[2] - rayStart[2]) * hitTime;
}
```

The marker is rendered as a 2D screen-space circle using `gluProject()` to convert the 3D position back to screen coordinates.

**Sources:** [RecastDemo/Source/main.cpp:379-402](), [RecastDemo/Source/main.cpp:905-923]()

## Tool Panel Interface

Tools are accessed through a scrollable panel on the left side of the screen when the "Tools" menu is visible. The panel is rendered using the immediate-mode GUI system (imgui).

```mermaid
graph TB
    subgraph "Main UI State"
        ShowTools["showTools flag<br/>(toggle visibility)"]
        ToolsScroll["toolsScroll<br/>(scroll position)"]
    end
    
    subgraph "Panel Rendering"
        BeginArea["imguiBeginScrollArea()<br/>('Tools', dimensions)"]
        SampleTools["sample->handleTools()<br/>(tool-specific UI)"]
        EndArea["imguiEndScrollArea()"]
    end
    
    subgraph "Tool UI Elements"
        Buttons["imguiButton()<br/>(mode selection)"]
        Sliders["imguiSlider()<br/>(parameters)"]
        Labels["imguiLabel()<br/>(status display)"]
        Values["imguiValue()<br/>(numeric output)"]
    end
    
    ShowTools --> BeginArea
    ToolsScroll --> BeginArea
    BeginArea --> SampleTools
    SampleTools --> Buttons
    SampleTools --> Sliders
    SampleTools --> Labels
    SampleTools --> Values
    SampleTools --> EndArea
    EndArea --> ToolsScroll
```

**Diagram: Tool panel UI rendering flow**

The tools panel is conditionally rendered based on several flags:
- `showTools`: Controls overall tools panel visibility (toggled with checkbox in Properties panel)
- `showMenu`: Master visibility flag for all UI panels
- `showTestCases`: Tools panel is hidden when running test cases

Each sample implements `handleTools()` to render its tool-specific interface. This method is called within the tools scroll area and can use any imgui widgets to present controls.

**Sources:** [RecastDemo/Source/main.cpp:158](), [RecastDemo/Source/main.cpp:544-545](), [RecastDemo/Source/main.cpp:894-903]()

## NavMeshTesterTool

The `NavMeshTesterTool` provides interactive pathfinding and query testing capabilities. Users can click to set start and end points, then visualize the resulting path, search graph, and various query operations.

### Primary Operations

| Operation | Description | Typical Use Case |
|-----------|-------------|------------------|
| **Path Finding** | Compute A* path between two points | Test navigation between locations |
| **Straight Path** | Generate simplified straight-line segments from corridor | Evaluate path smoothness |
| **Distance to Wall** | Query nearest obstacle distance | Test agent awareness radius |
| **Raycast** | Line-of-sight test between points | Evaluate visibility and direct paths |
| **Find Polygons in Circle** | Spatial query for nearby polygons | Test area queries |
| **Find Local Neighborhood** | Get connected polygon set | Test connectivity |

### Visualization Features

The NavMeshTesterTool renders several visual elements to help debug pathfinding:

- **Path Corridor**: The sequence of polygons traversed by the path
- **Visited Nodes**: All nodes explored during A* search (shows search extent)
- **Smooth Path**: The final simplified path with waypoints
- **Query Circles**: Visual feedback for radius-based queries
- **Distance Lines**: Lines showing distance to nearest walls

**Sources:** Based on common Recast/Detour tool patterns and navigation query operations from [Pathfinding and Query Operations](#3.2)

## OffMeshConnectionTool

The `OffMeshConnectionTool` enables users to create manual connections between navigation mesh polygons that are not naturally connected. These connections represent actions like jumping, teleporting, opening doors, or climbing ladders.

### Connection Creation Workflow

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> StartSet: First Click
    StartSet --> WaitingEnd: Start Point Recorded
    WaitingEnd --> EndSet: Second Click
    EndSet --> ConnectionCreated: Add to NavMesh
    ConnectionCreated --> Idle: Ready for Next
    
    note right of StartSet: Records start position<br/>and nearest polygon
    note right of EndSet: Records end position<br/>and nearest polygon
    note right of ConnectionCreated: Creates bidirectional<br/>or unidirectional link
```

**Diagram: Off-mesh connection creation state machine**

### Connection Properties

Off-mesh connections have several configurable properties:

| Property | Description | Impact |
|----------|-------------|--------|
| **Bidirectional** | Connection can be traversed in both directions | Enables two-way movement (e.g., stairs) |
| **Radius** | Width of the connection | Affects which agents can use it |
| **Flag** | Connection type identifier | Used for filtering (e.g., "jump required") |
| **Area** | Area type assigned to connection | Affects pathfinding cost |
| **User ID** | Custom identifier | Application-specific usage |

When building a navigation mesh, off-mesh connections are passed to `dtNavMeshBuilder` and embedded in the tile data. At runtime, the pathfinding system treats them as special edges in the navigation graph.

**Sources:** Based on off-mesh connection concepts from [Navigation Mesh Building](#3.3) and typical tool interaction patterns

## ConvexVolumeTool

The `ConvexVolumeTool` allows users to define convex polygonal regions that modify navigation mesh generation. These volumes can mark areas as unwalkable or assign different area types with custom traversal costs.

### Volume Definition Process

Users define convex volumes by clicking to place vertices that form a convex polygon. The volume extends vertically to cover a height range.

```mermaid
graph LR
    subgraph "Volume Creation"
        Click1["Click 1<br/>(vertex 1)"]
        Click2["Click 2<br/>(vertex 2)"]
        Click3["Click 3<br/>(vertex 3)"]
        ClickN["Click N<br/>(vertex N)"]
        Complete["Complete Volume<br/>(min 3 vertices)"]
    end
    
    subgraph "Volume Properties"
        AreaType["Area Type<br/>(walkable, water, etc)"]
        HeightRange["Height Range<br/>(hmin, hmax)"]
        ConvexCheck["Convexity Check<br/>(must be convex)"]
    end
    
    subgraph "Application"
        Rasterize["Heightfield Rasterization<br/>(rcMarkConvexPolyArea)"]
        NavMeshBuild["NavMesh Rebuild<br/>(with modified areas)"]
    end
    
    Click1 --> Click2
    Click2 --> Click3
    Click3 --> ClickN
    ClickN --> Complete
    Complete --> AreaType
    Complete --> HeightRange
    Complete --> ConvexCheck
    AreaType --> Rasterize
    HeightRange --> Rasterize
    Rasterize --> NavMeshBuild
```

**Diagram: Convex volume definition and application to navigation mesh**

### Common Use Cases

| Use Case | Area Type | Effect |
|----------|-----------|--------|
| **Water Bodies** | RC_WALKABLE_AREA with high cost | Agents avoid unless necessary |
| **Restricted Zones** | RC_NULL_AREA | Completely unwalkable |
| **Speed Zones** | Custom area type | Faster/slower movement |
| **Terrain Types** | Grass, mud, stone | Different movement costs |

Convex volumes are stored as part of the input geometry and applied during the voxelization phase of navmesh generation. They mark voxels within their bounds with the specified area type, which is then preserved through the region building and mesh generation pipeline.

**Sources:** Based on area marking concepts from [Heightfields and Voxelization](#2.1) and convex volume operations

## Debug Visualization

The demo application provides extensive debug visualization capabilities to inspect navigation mesh internals and understand how the generation process works.

### Debug Draw System

```mermaid
graph TB
    subgraph "Debug Draw API"
        DuDebugDraw["duDebugDraw Interface<br/>(abstract drawing API)"]
        DebugDrawGL["DebugDrawGL Implementation<br/>(OpenGL rendering)"]
    end
    
    subgraph "Visualization Types"
        NavMeshViz["Navigation Mesh<br/>(polygons, edges)"]
        HeightfieldViz["Heightfield<br/>(voxel spans)"]
        RegionViz["Regions<br/>(color-coded areas)"]
        ContourViz["Contours<br/>(polygon boundaries)"]
        DetailViz["Detail Mesh<br/>(height detail)"]
    end
    
    subgraph "Rendering Functions"
        DrawPoly["duDebugDrawNavMesh<br/>(render polygons)"]
        DrawHeightfield["duDebugDrawHeightfieldSolid<br/>(render spans)"]
        DrawRegions["duDebugDrawRegionConnections<br/>(region graph)"]
        DrawContours["duDebugDrawRawContours<br/>(contour lines)"]
    end
    
    DuDebugDraw --> DebugDrawGL
    
    NavMeshViz --> DrawPoly
    HeightfieldViz --> DrawHeightfield
    RegionViz --> DrawRegions
    ContourViz --> DrawContours
    
    DrawPoly --> DebugDrawGL
    DrawHeightfield --> DebugDrawGL
    DrawRegions --> DebugDrawGL
    DrawContours --> DebugDrawGL
```

**Diagram: Debug draw system architecture**

### Visualization Modes

The demo provides multiple visualization modes accessible through the sample's debug mode interface:

| Mode | What It Shows | Purpose |
|------|---------------|---------|
| **Navmesh** | Final navigation mesh polygons | Verify walkable surface |
| **Navmesh BVTree** | Bounding volume hierarchy | Debug spatial queries |
| **Voxels** | Heightfield solid spans | Verify voxelization |
| **Walkable Voxels** | Filtered walkable spans | Check filtering results |
| **Compact** | Compact heightfield | Verify compaction |
| **Compact Distance** | Distance field | Check erosion |
| **Compact Regions** | Region colors | Verify segmentation |
| **Region Connections** | Region connectivity graph | Debug region merging |
| **Raw Contours** | Unprocessed contours | Verify contour extraction |
| **Contours** | Simplified contours | Verify simplification |
| **Poly Mesh** | Coarse polygon mesh | Verify mesh generation |
| **Poly Mesh Detail** | Detail height mesh | Verify detail refinement |

These modes are typically selected through a dropdown in the Properties panel. The active sample's `handleDebugMode()` method renders the mode selector, and `handleRender()` renders the appropriate visualization.

**Sources:** [RecastDemo/Source/main.cpp:617](), visualization concepts from debug draw utilities

## Tool Integration with Samples

Each sample implementation (Solo Mesh, Tile Mesh, Temp Obstacles) provides its own set of tools appropriate for its navigation mesh type.

### Sample-Tool Relationship

```mermaid
graph TB
    subgraph "Sample_SoloMesh"
        SoloTools["Solo Mesh Tools"]
        SoloNav["Single NavMesh Tester"]
        SoloOffMesh["OffMesh Connections"]
        SoloConvex["Convex Volumes"]
    end
    
    subgraph "Sample_TileMesh"
        TileTools["Tile Mesh Tools"]
        TileNav["Tiled NavMesh Tester"]
        TileOffMesh["Per-Tile Connections"]
        TileConvex["Tile-Aware Volumes"]
        TileCreate["Tile Creation Tool"]
        TileRemove["Tile Removal Tool"]
    end
    
    subgraph "Sample_TempObstacles"
        ObsTools["Temp Obstacle Tools"]
        ObsNav["Dynamic NavMesh Tester"]
        ObsCreate["Obstacle Creation"]
        ObsRemove["Obstacle Removal"]
        ObsCache["TileCache Visualization"]
    end
    
    subgraph "Tool Base Classes"
        NavTesterBase["NavMeshTesterTool"]
        OffMeshBase["OffMeshConnectionTool"]
        ConvexBase["ConvexVolumeTool"]
    end
    
    SoloNav -.inherits.-> NavTesterBase
    TileNav -.inherits.-> NavTesterBase
    ObsNav -.inherits.-> NavTesterBase
    
    SoloOffMesh -.uses.-> OffMeshBase
    TileOffMesh -.uses.-> OffMeshBase
    
    SoloConvex -.uses.-> ConvexBase
    TileConvex -.uses.-> ConvexBase
```

**Diagram: Tool availability across different sample types**

### Tool Lifecycle within Samples

Samples manage their tools through a standard interface:

1. **Initialization**: Tools are created when the sample is instantiated
2. **Mesh Changed**: Tools reset when new geometry is loaded
3. **Build**: Tools may need to update after navmesh rebuild
4. **Click Handling**: Tools receive mouse clicks via `handleClick()`
5. **UI Rendering**: Tools render controls via `handleTools()`
6. **3D Rendering**: Tools render visualization via `handleRenderOverlay()`
7. **Cleanup**: Tools are destroyed with the sample

The main loop orchestrates tool interaction by:
- Processing input events and generating hit tests
- Calling `sample->handleClick()` with hit positions
- Rendering the tools panel by calling `sample->handleTools()`
- Rendering 3D overlays by calling `sample->handleRenderOverlay()`

**Sources:** [RecastDemo/Source/main.cpp:393](), [RecastDemo/Source/main.cpp:900](), [RecastDemo/Source/main.cpp:522]()

## Keyboard and Mouse Controls

The demo application provides keyboard shortcuts and mouse controls for tool interaction:

### Mouse Controls

| Input | Action | Code Reference |
|-------|--------|----------------|
| **Left Click** | Activate tool at hit position | [RecastDemo/Source/main.cpp:309-316]() |
| **Ctrl + Left Click** | Place/remove marker | [RecastDemo/Source/main.cpp:379-402]() |
| **Shift + Left Click** | Alternate tool mode (passed to tool) | [RecastDemo/Source/main.cpp:314]() |
| **Right Click** | Begin camera rotation | [RecastDemo/Source/main.cpp:280-292]() |
| **Right Click (no drag)** | Alternative to shift-click | [RecastDemo/Source/main.cpp:298-307]() |
| **Mouse Wheel** | Zoom camera in/out | [RecastDemo/Source/main.cpp:254-277]() |

### Keyboard Shortcuts

| Key | Action | Code Reference |
|-----|--------|----------------|
| **Tab** | Toggle menu visibility | [RecastDemo/Source/main.cpp:222-225]() |
| **Space** | Toggle tool mode (sample-specific) | [RecastDemo/Source/main.cpp:226-230]() |
| **1** | Step tool mode (sample-specific) | [RecastDemo/Source/main.cpp:231-235]() |
| **T** | Show test cases dialog | [RecastDemo/Source/main.cpp:215-221]() |
| **W/S/A/D** | Move camera (forward/back/left/right) | [RecastDemo/Source/main.cpp:472-477]() |
| **Q/E** | Move camera (up/down) | [RecastDemo/Source/main.cpp:476-477]() |
| **Escape** | Exit application | [RecastDemo/Source/main.cpp:211-214]() |

Camera movement can be accelerated by holding Shift while using movement keys.

**Sources:** [RecastDemo/Source/main.cpp:209-252](), [RecastDemo/Source/main.cpp:470-498]()

## Performance Considerations

Interactive tools in the demo are designed for visualization and testing rather than runtime performance. However, several optimizations are employed:

- **Hit Testing**: Only performed when the user clicks, not every frame
- **Tool Updates**: Tools update state only when receiving input events
- **Rendering**: Debug visualization can be toggled off to improve framerate
- **Simulation Rate**: Update loop is clamped to 20Hz with fixed timestep to prevent tool state from advancing too quickly

The simulation update loop uses time accumulation to maintain consistent behavior:

```cpp
const float SIM_RATE = 20;
const float DELTA_TIME = 1.0f / SIM_RATE;
timeAcc = rcClamp(timeAcc + dt, -1.0f, 1.0f);
while (timeAcc > DELTA_TIME)
{
    timeAcc -= DELTA_TIME;
    if (simIter < 5 && sample)
        sample->handleUpdate(DELTA_TIME);
    simIter++;
}
```

This ensures that tools receive consistent time deltas regardless of rendering framerate.

**Sources:** [RecastDemo/Source/main.cpp:407-419](), [RecastDemo/Source/main.cpp:421-428]()

---

# Page: Building and Integration

# Building and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Detour/CMakeLists.txt
- Recast/CMakeLists.txt
- RecastDemo/premake5.lua
- Tests/Detour/Tests_Detour.cpp
- Tests/Recast/Tests_Recast.cpp

</details>



This page provides an overview of building Recast Navigation from source and integrating it into applications. The library is designed for portability and minimal dependencies, with support for both CMake and Premake5 build systems. Detailed configuration is covered in child pages: [Build System Configuration](#7.1), [Integration Patterns](#7.2), and [Testing and Validation](#7.3).

## Library Architecture

Recast Navigation is organized as five independent static libraries with minimal dependencies:

```mermaid
graph TB
    subgraph "Core Libraries (C++98)"
        Recast["Recast<br/>Navigation Mesh Generation"]
        Detour["Detour<br/>Pathfinding Runtime"]
    end
    
    subgraph "Extension Libraries"
        DetourCrowd["DetourCrowd<br/>Multi-Agent Simulation"]
        DetourTileCache["DetourTileCache<br/>Dynamic Obstacles"]
        DebugUtils["DebugUtils<br/>Visualization Helpers"]
    end
    
    subgraph "Build Outputs"
        RecastLib["libRecast.a / Recast.lib"]
        DetourLib["libDetour.a / Detour.lib"]
        CrowdLib["libDetourCrowd.a / DetourCrowd.lib"]
        CacheLib["libDetourTileCache.a / DetourTileCache.lib"]
        DebugLib["libDebugUtils.a / DebugUtils.lib"]
    end
    
    Recast --> RecastLib
    Detour --> DetourLib
    DetourCrowd --> CrowdLib
    DetourTileCache --> CacheLib
    DebugUtils --> DebugLib
    
    DetourCrowd -.depends on.-> Detour
    DetourCrowd -.depends on.-> Recast
    DetourTileCache -.depends on.-> Detour
    DetourTileCache -.depends on.-> Recast
    DebugUtils -.depends on.-> Detour
    DebugUtils -.depends on.-> Recast
    DebugUtils -.depends on.-> DetourTileCache
```

Sources: [RecastDemo/premake5.lua:59-154](), [CMakeLists.txt:52-56]()

## Supported Platforms and Compilers

Recast Navigation is written in C++98 and compiles on multiple platforms with no external dependencies for the core libraries:

| Platform | Compilers | Build Tools |
|----------|-----------|-------------|
| Windows | MSVC, MinGW | CMake, Premake5, Visual Studio |
| Linux | GCC, Clang | CMake, Premake5, Make |
| macOS | Clang, Xcode | CMake, Premake5, Xcode |

The libraries use no RTTI and no exceptions (`exceptionhandling "Off"`, `rtti "Off"` in [RecastDemo/premake5.lua:24-25]()) for maximum portability and performance.

Sources: [RecastDemo/premake5.lua:28-57](), [CMakeLists.txt:10]()

## Quick Start

### Building with CMake

```bash
# Clone repository
git clone https://github.com/recastnavigation/recastnavigation.git
cd recastnavigation

# Build
mkdir build && cd build
cmake ..
cmake --build .

# Optional: Install
cmake --install . --prefix /usr/local
```

### Building with Premake5

```bash
# Clone repository
git clone https://github.com/recastnavigation/recastnavigation.git
cd recastnavigation/RecastDemo

# Generate project files
premake5 vs2019  # or gmake, xcode4, etc.

# Build using generated project
# For Visual Studio: open Build/vs2019/recastnavigation.sln
# For Make: cd Build/gmake && make
```

Build outputs are placed in `RecastDemo/Bin` for executables and `Build/[action]/lib/[config]` for libraries.

Sources: [RecastDemo/premake5.lua:6-39](), [CMakeLists.txt:1-4]()

## Build Process Overview

The build process follows a standard workflow for both CMake and Premake:

```mermaid
graph LR
    A["Source Files"] --> B["Build Configuration"]
    B --> C["Compiler"]
    C --> D["Static Libraries"]
    D --> E["Link Applications"]
    
    B1["CMakeLists.txt<br/>premake5.lua"] -.configures.-> B
    
    subgraph "Build Artifacts"
        D1["Recast.lib/.a"]
        D2["Detour.lib/.a"]
        D3["DetourCrowd.lib/.a"]
        D4["DetourTileCache.lib/.a"]
        D5["DebugUtils.lib/.a"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D --> D5
    
    E1["RecastDemo"] -.links.-> D
    E2["Tests"] -.links.-> D
    E3["Your Application"] -.links.-> D
```

Sources: [RecastDemo/premake5.lua:59-154](), [CMakeLists.txt:52-97]()

## Configuration Options

Both build systems support configuration through options that control behavior at compile time:

| Option | CMake | Premake | Description |
|--------|-------|---------|-------------|
| 64-bit poly refs | `RECASTNAVIGATION_DT_POLYREF64=ON` | Manual define | Enables 64-bit polygon references in `dtNavMesh` |
| Virtual query filter | `RECASTNAVIGATION_DT_VIRTUAL_QUERYFILTER=ON` | Manual define | Enables dynamic dispatch for `dtQueryFilter` |
| Disable asserts | `RECASTNAVIGATION_ENABLE_ASSERTS=OFF` | `RC_DISABLE_ASSERTS` | Disables assertions for release builds |
| Fast math | N/A | `floatingpoint "Fast"` | Enables fast math optimizations |

These options are applied via preprocessor definitions (`DT_POLYREF64`, `DT_VIRTUAL_QUERYFILTER`, `RC_DISABLE_ASSERTS`) that affect compiled behavior. See [Build System Configuration](#7.1) for details.

Sources: [CMakeLists.txt:15-17](), [Detour/CMakeLists.txt:9-18](), [RecastDemo/premake5.lua:17-22]()

## Integration with Your Projects

After building the libraries, you can integrate them into your own projects in several ways.

### CMake Integration

If your project uses CMake, you can use the installed RecastNavigation package:

```cmake
find_package(recastnavigation REQUIRED)

target_link_libraries(YourApp PRIVATE 
    RecastNavigation::Recast
    RecastNavigation::Detour
    RecastNavigation::DetourCrowd
    RecastNavigation::DetourTileCache
    RecastNavigation::DebugUtils
)
```

### Manual Integration

For projects not using CMake, you'll need to:

1. Add the include directories for each component
2. Link against the static/shared libraries
3. Define compile-time options as needed

```mermaid
graph TD
    A["Your Application"] --> B["Include Headers"]
    A --> C["Link Libraries"]
    A --> D["Configure Options"]
    
    subgraph "Include Headers"
        B1["Recast/Include"]
        B2["Detour/Include"]
        B3["DetourCrowd/Include"]
        B4["DetourTileCache/Include"]
        B5["DebugUtils/Include"]
    end
    
    subgraph "Link Libraries"
        C1["libRecast.a/.lib"]
        C2["libDetour.a/.lib"]
        C3["libDetourCrowd.a/.lib"]
        C4["libDetourTileCache.a/.lib"]
        C5["libDebugUtils.a/.lib"]
    end
    
    subgraph "Configure Options"
        D1["DT_POLYREF64"]
        D2["DT_VIRTUAL_QUERYFILTER"]
        D3["RC_DISABLE_ASSERTS"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
    
    D --> D1
    D --> D2
    D --> D3
```

### Required Compile-Time Definitions

Depending on your configuration, you might need to define these preprocessor macros:

| Macro | Description | When to Use |
|-------|-------------|-------------|
| `DT_POLYREF64` | Use 64-bit poly references instead of 32-bit | For very large navigation meshes |
| `DT_VIRTUAL_QUERYFILTER` | Enable virtual dtQueryFilter | For custom query filter implementations |
| `RC_DISABLE_ASSERTS` | Disable assertion checks | In release builds for performance |

Sources: [CMakeLists.txt:12-17](), [Detour/CMakeLists.txt:8-18](), [Recast/CMakeLists.txt:13-15]()

## Memory Management

RecastNavigation allows for customization of memory management through the Recast and Detour APIs. While there isn't a dedicated memory management API, there are mechanisms to control allocation behavior:

1. The `rcContext` class in Recast provides mechanisms for tracking allocations and custom logging
2. Some functions accept custom allocator callbacks

Example of using `rcContext` to track memory usage:

```cpp
class MyCustomContext : public rcContext {
public:
    virtual void doResetLog() override { ... }
    virtual void doLog(const rcLogCategory category, const char* msg, const int len) override { ... }
};

MyCustomContext ctx;
// Use ctx with Recast functions that accept an rcContext*
```

For tests and debugging, RecastNavigation has built-in assertion checks that can be disabled via the `RC_DISABLE_ASSERTS` preprocessor definition, typically in release builds.

Sources: [Tests/Recast/Tests_Recast.cpp:400-437]()

## Debug Visualization

RecastNavigation provides debug visualization utilities through the DebugUtils library. This library offers classes and functions to render navigation meshes and internal data structures, which is useful for debugging.

```mermaid
graph TD
    A["Your Application"] --> B["DebugUtils Library"]
    B --> C["Duktape"]
    B --> D["Recast Debug Draw"]
    B --> E["Detour Debug Draw"]
    
    C --> F["duDebugDraw Interface"]
    D --> G["rcDebugDraw Interface"]
    E --> H["dtDebugDraw Interface"]
    
    subgraph "DebugDraw Implementations"
        I["RecastDebugDraw"]
        J["DetourDebugDraw"]
    end
    
    F --> I
    G --> I
    H --> J
    
    I --> K["Rendering Backend"]
    J --> K
```

To use the debug visualization:

1. Include the DebugUtils headers
2. Link against the DebugUtils library
3. Implement the debug draw interfaces or use the provided implementations
4. Call the appropriate debug visualization functions

The DebugUtils library allows for:
- Visualizing the input mesh
- Showing the voxelization process
- Rendering the resulting navigation mesh
- Displaying pathfinding queries
- Visualizing agent movement in crowds

Sources: [RecastDemo/premake5.lua:59-71]()

## Testing

RecastNavigation includes a comprehensive test suite that uses the Catch2 framework. The tests cover both Recast and Detour functionality and can be built using either CMake or Premake.

Building and running tests:

```bash
# CMake
cmake -DRECASTNAVIGATION_TESTS=ON ..
cmake --build .
cd Tests
./Tests

# Premake
premake5 vs2019  # or other action
# Build Tests project
# Run Tests executable
```

The test suite is useful for verifying that your integration of RecastNavigation is working correctly, especially if you've made modifications to the library.

Sources: [RecastDemo/premake5.lua:204-288](), [CMakeLists.txt:94-97]()

---

# Page: Build System Configuration

# Build System Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Detour/CMakeLists.txt
- Recast/CMakeLists.txt
- RecastDemo/premake5.lua
- Tests/Detour/Tests_Detour.cpp
- Tests/Recast/Tests_Recast.cpp

</details>



## Purpose and Scope

This document covers the build system configuration for the Recast Navigation libraries. It explains both the CMake and Premake5 build systems, their configuration options, platform-specific compiler flags, and how libraries are compiled and installed. For information about integrating the libraries into your own project, see [Integration Patterns](#7.2). For information about the testing infrastructure, see [Testing and Validation](#7.3).

## Build System Overview

Recast Navigation supports two build systems that generate platform-specific project files:

| Build System | Primary Use Case | Configuration File |
|--------------|------------------|-------------------|
| **CMake** | Modern cross-platform builds, package management, system integration | `CMakeLists.txt` |
| **Premake5** | Legacy projects, custom build configurations, simple setup | `RecastDemo/premake5.lua` |

Both systems produce the same five core static libraries (`Recast`, `Detour`, `DetourCrowd`, `DetourTileCache`, `DebugUtils`) plus optional demo and test applications.

```mermaid
graph TB
    subgraph "Build System Entry Points"
        CMakeRoot["CMakeLists.txt<br/>Root Configuration"]
        PremakeRoot["RecastDemo/premake5.lua<br/>Workspace Configuration"]
    end
    
    subgraph "Core Libraries (Static)"
        Recast["Recast<br/>NavMesh Generation"]
        Detour["Detour<br/>Pathfinding Runtime"]
        DetourCrowd["DetourCrowd<br/>Crowd Simulation"]
        DetourTileCache["DetourTileCache<br/>Dynamic Updates"]
        DebugUtils["DebugUtils<br/>Debug Rendering"]
    end
    
    subgraph "Optional Applications"
        RecastDemo["RecastDemo<br/>Interactive Visualization"]
        Tests["Tests<br/>Unit Testing"]
    end
    
    CMakeRoot --> Recast
    CMakeRoot --> Detour
    CMakeRoot --> DetourCrowd
    CMakeRoot --> DetourTileCache
    CMakeRoot --> DebugUtils
    CMakeRoot -.->|"RECASTNAVIGATION_DEMO=ON"| RecastDemo
    CMakeRoot -.->|"RECASTNAVIGATION_TESTS=ON"| Tests
    
    PremakeRoot --> Recast
    PremakeRoot --> Detour
    PremakeRoot --> DetourCrowd
    PremakeRoot --> DetourTileCache
    PremakeRoot --> DebugUtils
    PremakeRoot --> RecastDemo
    PremakeRoot --> Tests
    
    Detour --> DetourCrowd
    Detour --> DetourTileCache
    Recast --> DetourCrowd
    Recast --> DetourTileCache
    
    style CMakeRoot fill:#f9f9f9
    style PremakeRoot fill:#f9f9f9
```

**Build System Selection Diagram**

Sources: [CMakeLists.txt:1-98](), [RecastDemo/premake5.lua:1-289]()

## CMake Configuration

### Root Configuration Options

The root CMake configuration defines build-time options that control library features and build targets:

```mermaid
graph LR
    subgraph "CMake Options"
        Demo["RECASTNAVIGATION_DEMO<br/>Default: ON"]
        Tests["RECASTNAVIGATION_TESTS<br/>Default: ON"]
        Examples["RECASTNAVIGATION_EXAMPLES<br/>Default: ON"]
        PolyRef64["RECASTNAVIGATION_DT_POLYREF64<br/>Default: OFF"]
        VirtualFilter["RECASTNAVIGATION_DT_VIRTUAL_QUERYFILTER<br/>Default: OFF"]
        Asserts["RECASTNAVIGATION_ENABLE_ASSERTS<br/>Generator Expression"]
    end
    
    subgraph "Compiler Definitions"
        DefPolyRef["DT_POLYREF64"]
        DefVirtual["DT_VIRTUAL_QUERYFILTER"]
        DefDisableAssert["RC_DISABLE_ASSERTS"]
    end
    
    Demo --> RecastDemoTarget["RecastDemo Target"]
    Tests --> TestsTarget["Tests Target"]
    PolyRef64 -.->|"if ON"| DefPolyRef
    VirtualFilter -.->|"if ON"| DefVirtual
    Asserts -.->|"if OFF"| DefDisableAssert
    
    DefPolyRef --> DetourLib["Detour Library"]
    DefVirtual --> DetourLib
    DefDisableAssert --> RecastLib["Recast Library"]
    DefDisableAssert --> DetourLib
```

**CMake Configuration Options Flow**

| Option | Purpose | Default | Affected Targets |
|--------|---------|---------|------------------|
| `RECASTNAVIGATION_DEMO` | Build interactive demo application | `ON` | RecastDemo |
| `RECASTNAVIGATION_TESTS` | Build unit test suite | `ON` | Tests |
| `RECASTNAVIGATION_EXAMPLES` | Build example programs | `ON` | Examples |
| `RECASTNAVIGATION_DT_POLYREF64` | Use 64-bit polygon references | `OFF` | Detour, DetourCrowd, DetourTileCache |
| `RECASTNAVIGATION_DT_VIRTUAL_QUERYFILTER` | Enable virtual dispatch for `dtQueryFilter` | `OFF` | Detour |
| `RECASTNAVIGATION_ENABLE_ASSERTS` | Enable assertion checks | `$<IF:$<CONFIG:Debug>,ON,OFF>` | All libraries |

Sources: [CMakeLists.txt:12-17](), [CMakeLists.txt:39-44]()

### Library Target Configuration

Each library is configured through its own `CMakeLists.txt` file. The pattern is consistent across all libraries:

```mermaid
graph TB
    subgraph "Detour Library Configuration"
        DetourSources["file(GLOB SOURCES Source/*.cpp)"]
        DetourTarget["add_library(Detour ${SOURCES})"]
        DetourAlias["add_library(RecastNavigation::Detour ALIAS Detour)"]
        DetourPostfix["set_target_properties(DEBUG_POSTFIX -d)"]
        DetourInclude["target_include_directories(BUILD_INTERFACE)"]
        DetourDefs["target_compile_definitions"]
    end
    
    subgraph "Compile Definitions"
        DefPolyRef64["DT_POLYREF64<br/>(if enabled)"]
        DefVirtual["DT_VIRTUAL_QUERYFILTER<br/>(if enabled)"]
        DefNoAssert["RC_DISABLE_ASSERTS<br/>(if disabled)"]
    end
    
    DetourSources --> DetourTarget
    DetourTarget --> DetourAlias
    DetourTarget --> DetourPostfix
    DetourTarget --> DetourInclude
    DetourTarget --> DetourDefs
    
    DetourDefs --> DefPolyRef64
    DetourDefs --> DefVirtual
    DetourDefs --> DefNoAssert
```

**Library Target Build Configuration**

The same pattern applies to all five libraries. Key features:

- **Debug Postfix**: Debug builds append `-d` to library names (e.g., `Detour-d.lib`)
- **Namespace Aliases**: Libraries expose `RecastNavigation::LibraryName` aliases for modern CMake usage
- **Public Include Directories**: Headers are exposed through `BUILD_INTERFACE` and `INSTALL_INTERFACE`
- **Conditional Definitions**: Compile definitions are conditionally applied based on configuration options

Sources: [Detour/CMakeLists.txt:1-45](), [Recast/CMakeLists.txt:1-38]()

### Version Configuration and Package Management

CMake generates version information and package configuration files:

```mermaid
graph TB
    subgraph "Version Management"
        SetVersion["SET(SOVERSION 1)<br/>set(LIB_VERSION 1.6.0)"]
        VersionH["configure_file(version.h.in)"]
        PkgConfig["configure_file(recastnavigation.pc.in)"]
    end
    
    subgraph "CMake Package Export"
        ConfigFile["configure_package_config_file<br/>(recastnavigation-config.cmake)"]
        VersionFile["write_basic_package_version_file<br/>(recastnavigation-config-version.cmake)"]
        ExportTargets["export(recastnavigation-targets)"]
    end
    
    subgraph "Installation"
        InstallTargets["install(TARGETS with EXPORT)"]
        InstallHeaders["install(FILES *.h)"]
        InstallConfig["install(CONFIG and VERSION files)"]
    end
    
    SetVersion --> VersionH
    SetVersion --> PkgConfig
    ConfigFile --> InstallConfig
    VersionFile --> InstallConfig
    ExportTargets --> InstallTargets
    InstallTargets --> InstallHeaders
```

**CMake Package Configuration Pipeline**

The version system serves multiple purposes:

- **Shared Library Versioning**: `SOVERSION` controls binary compatibility versioning
- **pkg-config Support**: Generates `.pc` files for traditional Unix package management
- **CMake Package Config**: Creates `find_package(RecastNavigation)` support with version matching

Sources: [CMakeLists.txt:5-8](), [CMakeLists.txt:26-30](), [CMakeLists.txt:58-88]()

### Platform-Specific Installation

CMake installation follows standard GNU directory conventions:

| Component | Destination | Variable |
|-----------|------------|----------|
| Libraries (`.a`, `.lib`, `.so`, `.dll`) | `${CMAKE_INSTALL_LIBDIR}` | Typically `lib` or `lib64` |
| Headers (`.h`) | `${CMAKE_INSTALL_INCLUDEDIR}/recastnavigation` | Typically `include/recastnavigation` |
| Executables | `${CMAKE_INSTALL_BINDIR}` | Typically `bin` |
| CMake Config | `${CMAKE_INSTALL_LIBDIR}/cmake/recastnavigation` | For `find_package()` |
| pkg-config | `${CMAKE_INSTALL_LIBDIR}/pkgconfig` | For `pkg-config` |

Sources: [CMakeLists.txt:23-24](), [CMakeLists.txt:29-30](), [CMakeLists.txt:49-50]()

## Premake5 Configuration

### Workspace and Project Structure

Premake5 uses a single Lua script that defines a workspace containing all projects:

```mermaid
graph TB
    subgraph "Workspace 'recastnavigation'"
        Configs["configurations {Debug, Release}"]
        Location["location(Build/{action})"]
        GlobalSettings["Global Build Settings"]
    end
    
    subgraph "Global Compiler Settings"
        FloatingPoint["floatingpoint Fast"]
        FastMath["defines RC_FAST_MATH"]
        NoExceptions["exceptionhandling Off"]
        NoRTTI["rtti Off"]
        Symbols["symbols On"]
        FatalWarnings["flags FatalCompileWarnings"]
        Cpp98["cppdialect C++98"]
    end
    
    subgraph "Configuration-Specific"
        DebugSettings["Debug:<br/>defines DEBUG<br/>targetdir lib/Debug"]
        ReleaseSettings["Release:<br/>defines RC_DISABLE_ASSERTS<br/>optimize On<br/>targetdir lib/Release"]
    end
    
    Configs --> DebugSettings
    Configs --> ReleaseSettings
    GlobalSettings --> FloatingPoint
    GlobalSettings --> FastMath
    GlobalSettings --> NoExceptions
    GlobalSettings --> NoRTTI
    GlobalSettings --> Symbols
    GlobalSettings --> FatalWarnings
    GlobalSettings --> Cpp98
```

**Premake5 Workspace Configuration**

Sources: [RecastDemo/premake5.lua:6-39]()

### Compilation Flags and Optimizations

Premake5 applies aggressive optimization and portability settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `floatingpoint` | `"Fast"` | Enable fast floating-point operations (may reduce precision) |
| `RC_FAST_MATH` | Defined | Short-circuit floating-point checks in `dtMathIsfinite` |
| `exceptionhandling` | `"Off"` | Disable C++ exceptions for smaller binary size |
| `rtti` | `"Off"` | Disable runtime type information |
| `symbols` | `"On"` | Include debug symbols even in release builds |
| `cppdialect` | `"C++98"` | Enforce C++98 compatibility for maximum portability |
| `flags` | `"FatalCompileWarnings"` | Treat all warnings as errors |

The fast-math optimization requires conditional compilation in the codebase because some standard library functions exhibit undefined behavior with `-ffast-math`:

```
#ifdef RC_FAST_MATH
  // Short-circuit floating-point checks that are undefined with fast-math
#else
  // Use standard floating-point checks
#endif
```

Sources: [RecastDemo/premake5.lua:17-28]()

### Per-Project Configuration

Each library and application is defined as a separate project. Here's the pattern for core libraries:

```mermaid
graph LR
    subgraph "Recast Project"
        RecastProj["project 'Recast'<br/>language C++<br/>kind StaticLib"]
        RecastInc["includedirs<br/>{../Recast/Include}"]
        RecastFiles["files<br/>{Include/*.h, Source/*.cpp}"]
    end
    
    subgraph "Detour Project"
        DetourProj["project 'Detour'<br/>language C++<br/>kind StaticLib"]
        DetourInc["includedirs<br/>{../Detour/Include}"]
        DetourFiles["files<br/>{Include/*.h, Source/*.cpp}"]
        GccWorkaround["filter toolset:gcc<br/>buildoptions workarounds"]
    end
    
    subgraph "DetourCrowd Project"
        CrowdProj["project 'DetourCrowd'<br/>language C++<br/>kind StaticLib"]
        CrowdInc["includedirs<br/>{DetourCrowd, Detour, Recast}"]
        CrowdFiles["files<br/>{Include/*.h, Source/*.cpp}"]
    end
```

**Library Project Definitions**

Sources: [RecastDemo/premake5.lua:59-125]()

### Platform-Specific Build Options

Premake5 applies different settings based on the target platform:

```mermaid
graph TB
    subgraph "Windows Platform"
        WinPlatforms["platforms {Win32, Win64}"]
        WinDefines["defines<br/>{WIN32, _WINDOWS,<br/>_CRT_SECURE_NO_WARNINGS,<br/>_HAS_EXCEPTIONS=0}"]
        WinBuildOpts["/W3 /wd4351"]
    end
    
    subgraph "Linux Platform"
        LinuxWarnings["warnings Extra"]
        LinuxSDL["pkg-config --cflags sdl2"]
        LinuxGL["pkg-config --cflags gl glu"]
        LinuxLink["pkg-config --libs sdl2 gl glu<br/>-lpthread"]
    end
    
    subgraph "macOS Platform"
        MacKind["kind ConsoleApp<br/>(xcode4 workaround)"]
        MacFrameworks["links<br/>{OpenGL.framework,<br/>SDL2.framework,<br/>Cocoa.framework}"]
        MacInclude["includedirs<br/>Bin/SDL2.framework/Headers"]
    end
    
    subgraph "Architecture Selection"
        Win32["filter platforms:Win32<br/>architecture x32"]
        Win64["filter platforms:Win64<br/>architecture x64"]
    end
    
    WinPlatforms --> Win32
    WinPlatforms --> Win64
```

**Platform-Specific Configuration**

**Windows Settings:**
- Defines `WIN32`, `_WINDOWS`, `_CRT_SECURE_NO_WARNINGS` to suppress common warnings
- Sets `_HAS_EXCEPTIONS=0` to match the disabled exception handling
- Uses warning level `/W3` and disables specific warnings like C4351 (array initialization behavior)
- Includes pre-built SDL2 libraries from `RecastDemo/Contrib/SDL`

**Linux Settings:**
- Uses `pkg-config` to automatically detect system library paths
- Enables extra warnings (`-Wextra`)
- Disables specific warnings like `-Wno-ignored-qualifiers` for RecastDemo
- Links against `pthread` for multi-threading support

**macOS Settings:**
- Uses `ConsoleApp` kind due to Xcode 4 limitations with `WindowedApp`
- Links against system frameworks (OpenGL, SDL2, Cocoa)
- Expects `SDL2.framework` in the `Bin` directory

Sources: [RecastDemo/premake5.lua:41-57](), [RecastDemo/premake5.lua:159-203]()

### Tests Project Configuration

The Tests project has special requirements that differ from the core libraries:

```mermaid
graph TB
    subgraph "Tests Project Differences"
        Cpp14["cppdialect C++14<br/>(Catch2 requirement)"]
        Exceptions["exceptionhandling On<br/>(Catch2 requirement)"]
        RTTI["rtti On<br/>(Catch2 requirement)"]
    end
    
    subgraph "Sanitizers (Clang Only)"
        UBSan["fsanitize=undefined"]
        ASan["fsanitize=address"]
        NoNanWarn["-Wno-nan-infinity-disabled<br/>(conflicts with fast-math)"]
    end
    
    subgraph "Test Sources"
        TestIncludes["includedirs<br/>{Tests, Tests/Recast,<br/>Tests/Contrib, Libraries}"]
        TestFiles["files<br/>{Tests/*.cpp,<br/>Tests/Recast/*.cpp,<br/>Tests/Detour/*.cpp,<br/>Tests/Contrib/catch2/*.cpp}"]
    end
    
    Cpp14 --> TestIncludes
    Exceptions --> TestIncludes
    RTTI --> TestIncludes
    
    TestIncludes --> TestFiles
```

**Tests Project Special Configuration**

The Tests project must use modern C++ features and enable RTTI/exceptions because the Catch2 testing framework requires them. This is an exception to the general rule that core libraries avoid these features for portability.

Clang builds enable undefined behavior sanitizer (UBSan) and address sanitizer (ASan) to catch potential bugs during testing. The `-Wno-nan-infinity-disabled` flag is necessary because Catch2 uses `std::isnan()` which generates warnings when combined with `-ffast-math`.

Sources: [RecastDemo/premake5.lua:204-289]()

## Compiler Settings Summary

### Core Library Settings (C++98)

```mermaid
graph LR
    subgraph "Portability Requirements"
        Cpp98Std["C++98 Standard"]
        NoExcept["No Exceptions"]
        NoRTTI["No RTTI"]
    end
    
    subgraph "Optimization Settings"
        FastMath["Fast Math<br/>(optional)"]
        Optimize["O2/O3 in Release"]
        Symbols["Debug Symbols<br/>(all builds)"]
    end
    
    subgraph "Quality Settings"
        Warnings["Warnings as Errors"]
        Asserts["Asserts in Debug<br/>(disabled in Release)"]
    end
    
    Cpp98Std --> Compatible["Maximum<br/>Compatibility"]
    NoExcept --> Compatible
    NoRTTI --> Compatible
    
    FastMath --> Performance["High<br/>Performance"]
    Optimize --> Performance
    
    Warnings --> Quality["Code<br/>Quality"]
    Asserts --> Quality
```

**Compiler Settings Philosophy**

| Feature | Setting | Rationale |
|---------|---------|-----------|
| C++ Standard | C++98 | Maximum platform compatibility, including embedded systems |
| Exceptions | Disabled | Reduce code size, improve performance, increase portability |
| RTTI | Disabled | Reduce binary size, no dynamic type information needed |
| Optimization | Release: On, Debug: Off | Balance between debug experience and release performance |
| Fast Math | Optional | Trade precision for speed in non-critical calculations |
| Assertions | Debug: On, Release: Off | Catch bugs during development, no overhead in production |
| Warnings | Treated as errors | Enforce code quality standards |

### Build Output Structure

Both build systems produce similar output structures:

**CMake Output:**
```
build/
├── Recast/
│   ├── libRecast.a (or Recast.lib)
│   └── Recast-d.pdb (Windows Debug only)
├── Detour/
│   ├── libDetour.a
│   └── Detour-d.pdb
├── DetourCrowd/
├── DetourTileCache/
├── DebugUtils/
└── RecastDemo/
    └── RecastDemo (or RecastDemo.exe)
```

**Premake5 Output:**
```
Build/{action}/
├── lib/
│   ├── Debug/
│   │   ├── Recast.lib (or libRecast.a)
│   │   ├── Detour.lib
│   │   └── ... (all libraries)
│   └── Release/
│       └── ... (all libraries)
└── Bin/
    ├── RecastDemo (or RecastDemo.exe)
    └── Tests
```

Where `{action}` is the Premake5 action (e.g., `vs2019`, `gmake2`, `xcode4`).

Sources: [CMakeLists.txt:15](), [RecastDemo/premake5.lua:7](), [RecastDemo/premake5.lua:33-39](), [RecastDemo/premake5.lua:157]()

## Conditional Compilation Defines

The build systems expose several preprocessor defines that affect library behavior:

| Define | Set By | Effect |
|--------|--------|--------|
| `DT_POLYREF64` | CMake/Premake | Changes `dtPolyRef` from 32-bit to 64-bit, enabling larger navigation meshes |
| `DT_VIRTUAL_QUERYFILTER` | CMake | Makes `dtQueryFilter` methods virtual for custom filter implementations |
| `RC_DISABLE_ASSERTS` | CMake/Premake | Disables all `rcAssert()` and `dtAssert()` macros in release builds |
| `RC_FAST_MATH` | Premake | Enables fast math optimizations and short-circuits certain floating-point checks |
| `WIN32`, `_WINDOWS` | Premake (Windows) | Windows platform identification |
| `_CRT_SECURE_NO_WARNINGS` | Premake (Windows) | Suppresses Microsoft CRT security warnings |
| `_HAS_EXCEPTIONS=0` | Premake (Windows) | Tells MSVC STL that exceptions are disabled |
| `DEBUG` | CMake/Premake | Indicates debug build configuration |

These defines can be used in client code to conditionally compile features based on how Recast Navigation was built.

Sources: [CMakeLists.txt:9-17](), [Detour/CMakeLists.txt:9-18](), [Recast/CMakeLists.txt:13-15](), [RecastDemo/premake5.lua:22](), [RecastDemo/premake5.lua:32](), [RecastDemo/premake5.lua:37](), [RecastDemo/premake5.lua:47]()

---

# Page: Integration Patterns

# Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Detour/CMakeLists.txt
- Doxyfile
- README.md
- Recast/CMakeLists.txt

</details>



## Purpose and Scope

This document explains common patterns for integrating Recast Navigation into applications. It covers module selection, API usage workflows, and architectural decisions for different use cases including offline baking, runtime generation, large open worlds, dynamic environments, and multi-agent simulation.

For information about the build system and compilation options, see [Build System Configuration](#7.1). For details about the testing infrastructure, see [Testing and Validation](#7.3).

## Module Dependencies and Selection

Recast Navigation is divided into five core modules that can be integrated independently based on application requirements. Understanding the dependency structure is essential for selecting the appropriate modules.

```mermaid
graph TB
    App["Application Code"]
    
    subgraph "Core Libraries"
        Recast["Recast<br/>Navigation Mesh Generation"]
        Detour["Detour<br/>Pathfinding & Queries"]
        DetourCrowd["DetourCrowd<br/>Multi-Agent Simulation"]
        DetourTileCache["DetourTileCache<br/>Dynamic Obstacles & Streaming"]
        DebugUtils["DebugUtils<br/>Visualization API"]
    end
    
    App --> Recast
    App --> Detour
    App --> DetourCrowd
    App --> DetourTileCache
    App --> DebugUtils
    
    DetourCrowd --> Detour
    DetourCrowd --> Recast
    DetourTileCache --> Detour
    DetourTileCache --> Recast
    DebugUtils --> Recast
    DebugUtils --> Detour
    DebugUtils --> DetourTileCache
    
    style Recast fill:#ffe1e1
    style Detour fill:#e1e1ff
```

**Module Selection Table**

| Scenario | Recast | Detour | DetourCrowd | DetourTileCache | Notes |
|----------|--------|--------|-------------|-----------------|-------|
| Offline Baking Only | Yes | No | No | No | Generate navmesh files during development |
| Runtime Pathfinding | No | Yes | No | No | Load pre-baked navmesh data |
| Runtime Generation | Yes | Yes | No | No | Generate navmesh at runtime (procedural levels) |
| Crowd Simulation | Optional | Yes | Yes | No | Multiple agents with steering |
| Dynamic Obstacles | Optional | Yes | Optional | Yes | Environments with moving obstacles |
| Large Open World | Optional | Yes | Optional | Yes | Streaming and tile management |

Sources: [README.md:19-27](), [CMakeLists.txt:52-56]()

## Pattern 1: Offline Navmesh Baking

The most common integration pattern separates navmesh generation from runtime pathfinding. Recast runs in a content pipeline or editor tool to generate navmesh data files, which are then loaded by Detour at runtime.

```mermaid
graph LR
    subgraph "Build-Time Tool"
        InputMesh["Input Geometry<br/>OBJ, FBX, etc."]
        RecastPipeline["Recast Pipeline<br/>rcContext<br/>rcBuildPolyMesh<br/>rcBuildPolyMeshDetail"]
        NavMeshBuilder["dtNavMeshCreateParams<br/>dtCreateNavMeshData"]
        DataFile["Navmesh.bin<br/>Binary Data File"]
        
        InputMesh --> RecastPipeline
        RecastPipeline --> NavMeshBuilder
        NavMeshBuilder --> DataFile
    end
    
    subgraph "Runtime Application"
        LoadFile["Load Binary File<br/>fread / asset system"]
        NavMesh["dtNavMesh<br/>addTile"]
        Query["dtNavMeshQuery<br/>init<br/>findPath"]
        
        DataFile -.-> LoadFile
        LoadFile --> NavMesh
        NavMesh --> Query
    end
```

### Build-Time Integration

The build-time tool includes only the Recast library and uses the following workflow:

1. **Initialize Recast context**: Create an `rcContext` instance for logging and progress tracking
2. **Configure generation**: Set parameters in `rcConfig` structure (cell size, agent height, etc.)
3. **Execute Recast pipeline**: Call the multi-stage Recast functions:
   - `rcCreateHeightfield`
   - `rcRasterizeTriangles`
   - `rcBuildCompactHeightfield`
   - `rcBuildDistanceField`
   - `rcBuildRegions`
   - `rcBuildContours`
   - `rcBuildPolyMesh`
   - `rcBuildPolyMeshDetail`
4. **Create Detour data**: Use `dtCreateNavMeshData` to convert Recast output to Detour format
5. **Save to disk**: Write the binary data to a file

### Runtime Integration

The runtime application includes only the Detour library:

1. **Load binary data**: Read the navmesh file from disk or asset system
2. **Initialize dtNavMesh**: Create `dtNavMesh` instance with `dtAllocNavMesh`
3. **Add tiles**: Call `dtNavMesh::addTile` to load the navmesh data
4. **Create query object**: Initialize `dtNavMeshQuery` with the navmesh
5. **Perform pathfinding**: Use `dtNavMeshQuery::findPath` and related query methods

**Advantages**: Minimal runtime memory and CPU overhead, faster game startup, deterministic navmesh quality.

**Disadvantages**: Cannot adapt to runtime level changes, requires content pipeline integration.

Sources: [README.md:21-22](), [README.md:39-46]()

## Pattern 2: Runtime Navmesh Generation

For procedurally generated levels or environments that change at runtime, both Recast and Detour must be included in the application. The navmesh is generated on-demand as new areas are revealed.

```mermaid
graph TB
    subgraph "Runtime Application"
        ProcGen["Procedural Level Generator"]
        GeomBuffer["Triangle Buffer<br/>float* verts<br/>int* tris"]
        
        RecastCtx["rcContext"]
        RecastConfig["rcConfig"]
        RecastPipeline["Recast Generation Pipeline<br/>rcCreateHeightfield<br/>rcBuildPolyMesh"]
        
        Builder["dtNavMeshCreateParams<br/>dtCreateNavMeshData"]
        NavMesh["dtNavMesh<br/>addTile / removeTile"]
        Query["dtNavMeshQuery<br/>findPath"]
        
        ProcGen --> GeomBuffer
        GeomBuffer --> RecastCtx
        RecastConfig --> RecastPipeline
        RecastCtx --> RecastPipeline
        RecastPipeline --> Builder
        Builder --> NavMesh
        NavMesh --> Query
    end
```

### Implementation Considerations

**Memory Management**: Recast generates intermediate data structures (`rcHeightfield`, `rcCompactHeightfield`, `rcContourSet`, `rcPolyMesh`, `rcPolyMeshDetail`) that must be allocated and freed. Use `rcAllocHeightfield`, `rcFreeHeightfield`, etc.

**Timing**: Navmesh generation is CPU-intensive. For large areas, consider:
- Generating during loading screens
- Amortizing generation over multiple frames
- Using background threads (Recast is not thread-safe per context, but multiple contexts can run in parallel)
- Generating smaller tile sizes for incremental updates

**Tile Boundaries**: When generating tiled navmeshes at runtime, ensure proper tile connectivity by:
- Using consistent `rcConfig::tileSize` across all tiles
- Providing border geometry from adjacent tiles
- Calling `dtNavMesh::connectExtLinks` after adding multiple tiles

Sources: [README.md:39-46](), [CMakeLists.txt:10]()

## Pattern 3: Single vs Tiled Navmesh Architecture

The choice between single and tiled navmeshes significantly impacts API usage and system architecture.

### Single Navmesh Pattern

```mermaid
graph LR
    Config["rcConfig<br/>width = entire level<br/>height = entire level"]
    Recast["Recast Pipeline"]
    SingleMesh["rcPolyMesh<br/>single large mesh"]
    NavMeshData["dtCreateNavMeshData<br/>single tile"]
    NavMesh["dtNavMesh<br/>single tile at 0,0"]
    
    Config --> Recast
    Recast --> SingleMesh
    SingleMesh --> NavMeshData
    NavMeshData --> NavMesh
```

**Use Cases**: Small to medium levels, static environments, simple navigation requirements.

**API Pattern**:
```cpp
// Single mesh uses tileSize = 0 in rcConfig
rcConfig cfg;
cfg.tileSize = 0;  // Indicates single mesh
cfg.width = levelWidth;
cfg.height = levelHeight;

// Generate single polyMesh and detailMesh
// ...

// Create navmesh data
dtNavMeshCreateParams params;
params.tileX = 0;
params.tileY = 0;
// ...
unsigned char* navData;
int navDataSize;
dtCreateNavMeshData(&params, &navData, &navDataSize);

// Initialize dtNavMesh for single tile
dtNavMeshParams navMeshParams;
navMeshParams.tileWidth = cfg.bmax[0] - cfg.bmin[0];
navMeshParams.tileHeight = cfg.bmax[2] - cfg.bmin[2];
navMeshParams.maxTiles = 1;
navMeshParams.maxPolys = maxPolysPerTile;
dtNavMesh* navMesh = dtAllocNavMesh();
navMesh->init(&navMeshParams);
navMesh->addTile(navData, navDataSize, DT_TILE_FREE_DATA, 0, NULL);
```

### Tiled Navmesh Pattern

```mermaid
graph TB
    Config["rcConfig<br/>tileSize = 32-128<br/>tile coordinates tx,ty"]
    
    subgraph "Per-Tile Generation"
        Tile00["Tile 0,0"]
        Tile10["Tile 1,0"]
        Tile01["Tile 0,1"]
        TileNN["Tile N,M"]
    end
    
    NavMesh["dtNavMesh<br/>maxTiles = large number"]
    
    Config --> Tile00
    Config --> Tile10
    Config --> Tile01
    Config --> TileNN
    
    Tile00 --> NavMesh
    Tile10 --> NavMesh
    Tile01 --> NavMesh
    TileNN --> NavMesh
```

**Use Cases**: Large open worlds, dynamic obstacles, streaming, selective tile updates.

**API Pattern**:
```cpp
// Tiled mesh uses non-zero tileSize
rcConfig cfg;
cfg.tileSize = 64;  // Typical values: 32, 48, 64, 96, 128
cfg.borderSize = cfg.walkableRadius + 3;  // Border for connectivity

// Initialize dtNavMesh for multiple tiles
dtNavMeshParams navMeshParams;
rcVcopy(navMeshParams.orig, cfg.bmin);
navMeshParams.tileWidth = cfg.tileSize * cfg.cs;
navMeshParams.tileHeight = cfg.tileSize * cfg.cs;
navMeshParams.maxTiles = maxTilesX * maxTilesY;
navMeshParams.maxPolys = 32768;  // Max polygons per tile
dtNavMesh* navMesh = dtAllocNavMesh();
navMesh->init(&navMeshParams);

// Generate and add each tile
for (int ty = 0; ty < tilesY; ++ty) {
    for (int tx = 0; tx < tilesX; ++tx) {
        // Generate tile at (tx, ty)
        // ...
        dtNavMeshCreateParams params;
        params.tileX = tx;
        params.tileY = ty;
        // ...
        unsigned char* navData;
        int navDataSize;
        dtCreateNavMeshData(&params, &navData, &navDataSize);
        navMesh->addTile(navData, navDataSize, DT_TILE_FREE_DATA, 0, NULL);
    }
}
```

**Tile Size Selection**: Smaller tiles (32-64) enable finer-grained updates but increase overhead. Larger tiles (96-128) improve pathfinding performance but reduce flexibility.

Sources: [README.md:44-46]()

## Pattern 4: Dynamic Obstacles with DetourTileCache

DetourTileCache enables dynamic obstacle integration by maintaining compressed tile data and rebuilding affected tiles when obstacles change. This pattern is essential for destructible environments, moving platforms, and dynamic doors.

```mermaid
graph TB
    subgraph "Initialization"
        TileCacheInit["dtTileCache<br/>dtAllocTileCache<br/>init with dtTileCacheParams"]
        CompressedLayers["Tile Layers<br/>dtTileCacheLayerHeader<br/>compressed voxel data"]
        TileCacheMeshProc["dtTileCacheMeshProcess<br/>custom processing callback"]
        
        TileCacheInit --> CompressedLayers
        TileCacheMeshProc --> TileCacheInit
    end
    
    subgraph "Runtime Updates"
        ObstacleAdd["Add Obstacle<br/>dtTileCache::addObstacle<br/>cylinder or box"]
        MarkDirty["Mark Affected Tiles<br/>internal tile tracking"]
        Update["dtTileCache::update<br/>rebuild dirty tiles"]
        NavMeshUpdate["dtNavMesh::removeTile<br/>dtNavMesh::addTile"]
        
        ObstacleAdd --> MarkDirty
        MarkDirty --> Update
        Update --> NavMeshUpdate
    end
    
    CompressedLayers -.decompress.-> Update
```

### Integration Workflow

**1. Initialization Phase**:
```cpp
// Setup tile cache parameters
dtTileCacheParams tcParams;
rcVcopy(tcParams.orig, navMeshParams.orig);
tcParams.cs = cfg.cs;
tcParams.ch = cfg.ch;
tcParams.width = cfg.tileSize;
tcParams.height = cfg.tileSize;
tcParams.maxTiles = maxTiles;
tcParams.maxObstacles = maxObstacles;  // Typical: 128-1024

// Create tile cache with compressor and mesh processor
dtTileCache* tileCache = dtAllocTileCache();
tileCache->init(&tcParams, allocator, compressor, meshProc);

// Build compressed tile layers using Recast
for (int ty = 0; ty < tilesY; ++ty) {
    for (int tx = 0; tx < tilesX; ++tx) {
        // Generate tile layer data
        dtTileCacheLayerHeader header;
        unsigned char* data;
        int dataSize;
        dtBuildTileCacheLayer(compressor, &header, /*...*/, &data, &dataSize);
        
        // Add to tile cache
        tileCache->addTile(data, dataSize, DT_TILE_FREE_DATA, NULL);
    }
}
```

**2. Dynamic Obstacle Management**:
```cpp
// Add a cylindrical obstacle (e.g., barrel)
float obstaclePos[3] = {x, y, z};
float obstacleRadius = 0.5f;
float obstacleHeight = 2.0f;
dtObstacleRef obstacleRef;
tileCache->addObstacle(obstaclePos, obstacleRadius, obstacleHeight, &obstacleRef);

// Remove obstacle when it's destroyed
tileCache->removeObstacle(obstacleRef);

// Add a box obstacle (e.g., crate)
float bmin[3] = {x - halfExtent, y, z - halfExtent};
float bmax[3] = {x + halfExtent, y + height, z + halfExtent};
tileCache->addBoxObstacle(bmin, bmax, &obstacleRef);
```

**3. Tile Rebuilding**:
```cpp
// Update tile cache each frame or when obstacles change
// This rebuilds dirty tiles incrementally
int maxUpdates = 10;  // Limit per frame to avoid spikes
tileCache->update(dt, navMesh, &maxUpdates);

// Force rebuild of specific tiles if needed
int tileX = getTileX(worldX);
int tileY = getTileY(worldZ);
tileCache->buildNavMeshTile(tileX, tileY, navMesh);
```

**Performance Considerations**: Tile rebuilding is expensive. Limit updates per frame and use appropriate tile sizes. Smaller obstacles can often be handled through filtering in `dtQueryFilter` without rebuilding tiles.

Sources: [README.md:23](), [DetourTileCache/CMakeLists.txt:1-45]()

## Pattern 5: Multi-Agent Crowd Simulation

DetourCrowd manages multiple agents with local steering, collision avoidance, and path following. It integrates with dtNavMeshQuery for pathfinding and provides a high-level API for agent management.

```mermaid
graph TB
    subgraph "Crowd System Initialization"
        NavMesh["dtNavMesh<br/>loaded navmesh"]
        CrowdInit["dtCrowd<br/>dtAllocCrowd<br/>init with maxAgents"]
        CrowdParams["Agent Parameters<br/>radius, height<br/>maxSpeed, maxAcceleration"]
        ObstAvoid["Obstacle Avoidance Params<br/>dtObstacleAvoidanceParams<br/>quality levels"]
        
        NavMesh --> CrowdInit
        CrowdParams --> CrowdInit
        ObstAvoid --> CrowdInit
    end
    
    subgraph "Per-Agent Management"
        AddAgent["dtCrowd::addAgent<br/>returns agent index"]
        SetTarget["dtCrowd::requestMoveTarget<br/>target position + polyRef"]
        UpdateAgent["dtCrowd::update<br/>dt parameter"]
        
        AgentState["dtCrowdAgent<br/>npos - position<br/>nvel - velocity<br/>corridor - dtPathCorridor"]
        
        AddAgent --> SetTarget
        SetTarget --> UpdateAgent
        UpdateAgent --> AgentState
    end
    
    CrowdInit --> AddAgent
```

### Integration Steps

**1. Crowd Initialization**:
```cpp
// Create crowd manager
dtCrowd* crowd = dtAllocCrowd();
int maxAgents = 128;
float maxAgentRadius = 0.6f;
crowd->init(maxAgents, maxAgentRadius, navMesh);

// Configure obstacle avoidance quality levels
dtObstacleAvoidanceParams params;
params.velBias = 0.4f;
params.weightDesVel = 2.0f;
params.weightCurVel = 0.75f;
params.weightSide = 0.75f;
params.weightToi = 2.5f;
// ... more parameters
crowd->setObstacleAvoidanceParams(0, &params);  // Quality level 0

// Configure agent parameters template
dtCrowdAgentParams ap;
ap.radius = 0.6f;
ap.height = 2.0f;
ap.maxAcceleration = 8.0f;
ap.maxSpeed = 3.5f;
ap.collisionQueryRange = ap.radius * 12.0f;
ap.pathOptimizationRange = ap.radius * 30.0f;
ap.updateFlags = DT_CROWD_ANTICIPATE_TURNS |
                 DT_CROWD_OPTIMIZE_VIS |
                 DT_CROWD_OPTIMIZE_TOPO |
                 DT_CROWD_OBSTACLE_AVOIDANCE;
ap.obstacleAvoidanceType = 0;  // Use quality level 0
ap.separationWeight = 2.0f;
```

**2. Agent Management**:
```cpp
// Add an agent
float agentPos[3] = {x, y, z};
dtPolyRef nearestPoly = findNearestPoly(agentPos);  // Use dtNavMeshQuery
int agentIdx = crowd->addAgent(agentPos, &ap);

// Set agent target
float targetPos[3] = {destX, destY, destZ};
dtPolyRef targetPoly = findNearestPoly(targetPos);
crowd->requestMoveTarget(agentIdx, targetPoly, targetPos);

// Update crowd each frame
float dt = 1.0f / 60.0f;  // Time delta
crowd->update(dt, NULL);  // NULL for debug data

// Get updated agent state
const dtCrowdAgent* agent = crowd->getAgent(agentIdx);
if (agent->active) {
    // agent->npos contains new position
    // agent->nvel contains velocity
    // agent->corridor contains path corridor
    renderAgent(agent->npos, agent->nvel);
}

// Remove agent when no longer needed
crowd->removeAgent(agentIdx);
```

**3. Path Queue Integration**:

DetourCrowd uses `dtPathQueue` internally for asynchronous pathfinding. Agents are automatically queued for path replanning when needed:

```cpp
// The crowd automatically handles:
// - Initial path requests when target is set
// - Path replanning when agents move off their corridor
// - Path updates when target changes
// - Stale path detection and replanning

// Agents in different states:
// DT_CROWDAGENT_STATE_WALKING - following path
// DT_CROWDAGENT_STATE_WAITING - waiting for path
// DT_CROWDAGENT_STATE_OFFMESH - traversing off-mesh connection
```

**Threading Considerations**: `dtCrowd` is not thread-safe. Create separate crowd instances for different threads, or synchronize access. Path queue updates happen during `crowd->update()`.

Sources: [README.md:24](), [DetourCrowd/CMakeLists.txt:1-42]()

## Pattern 6: Thread Safety and Concurrency

Understanding thread safety is critical for proper integration, especially in multi-threaded game engines.

```mermaid
graph TB
    subgraph "Thread-Safe Components"
        NavMesh["dtNavMesh<br/>read-only after initialization<br/>thread-safe queries"]
        QueryPerThread["dtNavMeshQuery<br/>per-thread instances<br/>share same dtNavMesh"]
    end
    
    subgraph "Not Thread-Safe Components"
        RecastCtx["rcContext<br/>one per thread for generation"]
        Crowd["dtCrowd<br/>single-threaded update<br/>or use separate instances"]
        TileCache["dtTileCache<br/>synchronize updates"]
    end
    
    Thread1["Game Thread 1"] --> QueryPerThread
    Thread2["Game Thread 2"] --> QueryPerThread
    Thread3["Game Thread 3"] --> QueryPerThread
    
    QueryPerThread -.read-only.-> NavMesh
    
    Thread1 -.exclusive.-> Crowd
    Thread1 -.exclusive.-> TileCache
```

### Thread-Safe Patterns

**dtNavMesh Queries**: Once initialized and populated with tiles, `dtNavMesh` can be queried from multiple threads. Each thread must have its own `dtNavMeshQuery` instance:

```cpp
// Shared navmesh (read-only)
dtNavMesh* sharedNavMesh = /* initialized once */;

// Per-thread query objects
thread_local dtNavMeshQuery* query = nullptr;

void initThreadQuery() {
    if (!query) {
        query = dtAllocNavMeshQuery();
        query->init(sharedNavMesh, maxNodes);
    }
}

// Each thread can now safely call:
void threadSafeFindPath() {
    initThreadQuery();
    dtPolyRef path[maxPath];
    int pathCount;
    query->findPath(startRef, endRef, startPos, endPos,
                   filter, path, &pathCount, maxPath);
}
```

**Recast Generation**: Create separate `rcContext` instances for parallel tile generation:

```cpp
// Parallel tile generation
#pragma omp parallel for
for (int i = 0; i < tileCount; ++i) {
    int tx = i % tilesX;
    int ty = i / tilesX;
    
    // Each thread gets its own context
    rcContext ctx;
    
    // Generate tile with thread-local context
    generateTile(tx, ty, &ctx);
}
```

**dtCrowd Updates**: Not thread-safe. Options:
1. Update on single thread
2. Partition agents across multiple crowd instances
3. Use job system with synchronization

Sources: [Detour/CMakeLists.txt:1-45](), [README.md:16]()

## Pattern 7: Memory Management and Allocation

Recast Navigation provides flexibility in memory management through custom allocators and explicit control over data lifetime.

### Allocation Patterns

**Stack-Based Temporary Data**:
```cpp
// Recast intermediate structures can use stack or custom allocators
rcHeightfield* heightfield = rcAllocHeightfield();
// ... use heightfield
rcFreeHeightfield(heightfield);
```

**Persistent Navigation Data**:
```cpp
// Navmesh data uses DT_TILE_FREE_DATA flag to transfer ownership
unsigned char* navData = nullptr;
int navDataSize = 0;
dtCreateNavMeshData(&params, &navData, &navDataSize);

// Transfer ownership to dtNavMesh
dtStatus status = navMesh->addTile(navData, navDataSize,
                                   DT_TILE_FREE_DATA,  // dtNavMesh will free
                                   0, nullptr);

// Without DT_TILE_FREE_DATA, caller must manage memory:
// navMesh->addTile(navData, navDataSize, 0, 0, nullptr);
// Application must keep navData alive and free it later
```

**Custom Allocators**:

DetourTileCache requires custom allocator for compressed tile storage:

```cpp
class MyAllocator : public dtTileCacheAlloc {
public:
    virtual void reset() { /* reset allocator */ }
    virtual void* alloc(const size_t size) {
        return malloc(size);
    }
    virtual void free(void* ptr) {
        ::free(ptr);
    }
};

MyAllocator allocator;
tileCache->init(&params, &allocator, compressor, meshProc);
```

### Memory Budgets

Typical memory usage per component:

| Component | Size | Notes |
|-----------|------|-------|
| rcHeightfield | `width × height × 16 bytes` | Temporary during generation |
| rcCompactHeightfield | `width × height × 8 bytes` | Temporary during generation |
| rcPolyMesh | `~2KB per tile` | Intermediate data |
| dtNavMesh tile | `~4-16KB per tile` | Runtime persistent |
| dtNavMeshQuery | `~32KB + (maxNodes × 48 bytes)` | Per query object |
| dtCrowd | `~2KB + (maxAgents × 1KB)` | Per crowd instance |
| dtTileCache compressed tile | `~1-2KB per tile` | Compressed storage |

Sources: [CMakeLists.txt:1-98]()

## Pattern 8: Configuration and Tuning

Configuration parameters significantly impact both navmesh quality and performance. Understanding common patterns helps achieve optimal results.

### Core Configuration Pattern

```cpp
rcConfig cfg;
memset(&cfg, 0, sizeof(cfg));

// World space configuration
rcVcopy(cfg.bmin, worldBoundsMin);
rcVcopy(cfg.bmax, worldBoundsMax);

// Voxelization parameters
cfg.cs = 0.3f;         // Cell size (XZ resolution)
cfg.ch = 0.2f;         // Cell height (Y resolution)

// Agent parameters (defines walkable space)
cfg.walkableHeight = (int)ceilf(agentHeight / cfg.ch);      // e.g., 2.0m / 0.2 = 10
cfg.walkableRadius = (int)ceilf(agentRadius / cfg.cs);      // e.g., 0.6m / 0.3 = 2
cfg.walkableClimb = (int)floorf(agentMaxClimb / cfg.ch);    // e.g., 0.9m / 0.2 = 4

// Slope and step filtering
cfg.walkableSlopeAngle = 45.0f;  // Max walkable slope in degrees

// Region and edge generation
cfg.minRegionArea = (int)rcSqr(8);          // Min region size (8×8 cells)
cfg.mergeRegionArea = (int)rcSqr(20);       // Region merge threshold

// Polygon generation
cfg.maxEdgeLen = (int)(12.0f / cfg.cs);     // Max edge length in world units
cfg.maxSimplificationError = 1.3f;          // Edge simplification threshold
cfg.maxVertsPerPoly = 6;                    // Usually 6 (DT_VERTS_PER_POLYGON)

// Detail mesh
cfg.detailSampleDist = 6.0f * cfg.cs;       // Detail mesh sample spacing
cfg.detailSampleMaxError = 1.0f * cfg.ch;   // Detail mesh max error

// Tiling (0 for single mesh)
cfg.tileSize = 48;                          // Tile size in cells (0 = single mesh)
cfg.borderSize = cfg.walkableRadius + 3;    // Required for tile connectivity

// Calculate grid dimensions
rcCalcGridSize(cfg.bmin, cfg.bmax, cfg.cs, &cfg.width, &cfg.height);
```

### Quality vs Performance Trade-offs

**High Quality (Slower)**:
```cpp
cfg.cs = 0.2f;                    // Smaller cells = more detail
cfg.ch = 0.1f;                    // Finer height resolution
cfg.detailSampleDist = 4.0f;      // Denser detail mesh
cfg.maxSimplificationError = 1.0f; // Less simplification
```

**High Performance (Faster)**:
```cpp
cfg.cs = 0.5f;                    // Larger cells = faster
cfg.ch = 0.3f;                    // Coarser height resolution
cfg.detailSampleDist = 8.0f;      // Sparser detail mesh
cfg.maxSimplificationError = 2.0f; // More simplification
```

**Tile Size Selection**:
- Small tiles (32 cells): Fine-grained updates, more overhead
- Medium tiles (48-64 cells): Balanced for most use cases
- Large tiles (96-128 cells): Better performance, less flexibility

Sources: [README.md:39-46]()

## Example: Complete Integration Workflow

This example demonstrates a complete offline baking and runtime loading workflow combining the patterns described above.

```mermaid
graph TB
    subgraph "Offline Tool"
        LoadGeom["Load Level Geometry<br/>parseObj / parseFBX"]
        CreateCtx["rcContext ctx"]
        CreateCfg["rcConfig cfg<br/>configure parameters"]
        
        GenHF["rcCreateHeightfield<br/>rcRasterizeTriangles"]
        GenCHF["rcBuildCompactHeightfield<br/>rcErodeWalkableArea"]
        GenRegions["rcBuildDistanceField<br/>rcBuildRegions"]
        GenContours["rcBuildContours"]
        GenPoly["rcBuildPolyMesh"]
        GenDetail["rcBuildPolyMeshDetail"]
        
        CreateNavData["dtNavMeshCreateParams<br/>dtCreateNavMeshData"]
        SaveFile["Write to disk<br/>navmesh.bin"]
        
        LoadGeom --> CreateCtx
        CreateCtx --> CreateCfg
        CreateCfg --> GenHF
        GenHF --> GenCHF
        GenCHF --> GenRegions
        GenRegions --> GenContours
        GenContours --> GenPoly
        GenPoly --> GenDetail
        GenDetail --> CreateNavData
        CreateNavData --> SaveFile
    end
    
    subgraph "Runtime Game"
        LoadFile["Load from disk<br/>fread navmesh.bin"]
        InitNavMesh["dtAllocNavMesh<br/>init<br/>addTile"]
        InitQuery["dtAllocNavMeshQuery<br/>init maxNodes=2048"]
        
        GameLoop["Game Loop"]
        FindPath["dtNavMeshQuery::findPath"]
        RenderDebug["Debug visualization"]
        
        LoadFile --> InitNavMesh
        InitNavMesh --> InitQuery
        InitQuery --> GameLoop
        GameLoop --> FindPath
        GameLoop --> RenderDebug
    end
    
    SaveFile -.file.-> LoadFile
```

### Offline Tool Code Pattern

```cpp
// 1. Initialize
rcContext ctx;
rcConfig cfg;
setupConfig(&cfg, worldMin, worldMax);

// 2. Create heightfield
rcHeightfield* solid = rcAllocHeightfield();
rcCreateHeightfield(&ctx, *solid, cfg.width, cfg.height,
                   cfg.bmin, cfg.bmax, cfg.cs, cfg.ch);

// 3. Rasterize geometry
rcRasterizeTriangles(&ctx, verts, nverts, tris, normals, ntris,
                    *solid, cfg.walkableClimb);

// 4. Filter and compact
rcFilterLowHangingWalkableObstacles(&ctx, cfg.walkableClimb, *solid);
rcFilterLedgeSpans(&ctx, cfg.walkableHeight, cfg.walkableClimb, *solid);
rcFilterWalkableLowHeightSpans(&ctx, cfg.walkableHeight, *solid);

rcCompactHeightfield* chf = rcAllocCompactHeightfield();
rcBuildCompactHeightfield(&ctx, cfg.walkableHeight, cfg.walkableClimb,
                         *solid, *chf);

// 5. Generate regions
rcErodeWalkableArea(&ctx, cfg.walkableRadius, *chf);
rcBuildDistanceField(&ctx, *chf);
rcBuildRegions(&ctx, *chf, cfg.borderSize, cfg.minRegionArea,
              cfg.mergeRegionArea);

// 6. Generate contours and polygon mesh
rcContourSet* cset = rcAllocContourSet();
rcBuildContours(&ctx, *chf, cfg.maxSimplificationError, cfg.maxEdgeLen,
               *cset);

rcPolyMesh* pmesh = rcAllocPolyMesh();
rcBuildPolyMesh(&ctx, *cset, cfg.maxVertsPerPoly, *pmesh);

rcPolyMeshDetail* dmesh = rcAllocPolyMeshDetail();
rcBuildPolyMeshDetail(&ctx, *pmesh, *chf, cfg.detailSampleDist,
                     cfg.detailSampleMaxError, *dmesh);

// 7. Create Detour data
dtNavMeshCreateParams params;
memset(&params, 0, sizeof(params));
params.verts = pmesh->verts;
params.vertCount = pmesh->nverts;
params.polys = pmesh->polys;
params.polyAreas = pmesh->areas;
params.polyFlags = pmesh->flags;
params.polyCount = pmesh->npolys;
params.nvp = pmesh->nvp;
params.detailMeshes = dmesh->meshes;
params.detailVerts = dmesh->verts;
params.detailVertsCount = dmesh->nverts;
params.detailTris = dmesh->tris;
params.detailTriCount = dmesh->ntris;
// ... set other params ...

unsigned char* navData = nullptr;
int navDataSize = 0;
dtCreateNavMeshData(&params, &navData, &navDataSize);

// 8. Save to file
FILE* fp = fopen("navmesh.bin", "wb");
fwrite(&navDataSize, sizeof(int), 1, fp);
fwrite(navData, 1, navDataSize, fp);
fclose(fp);
dtFree(navData);

// 9. Cleanup
rcFreePolyMeshDetail(dmesh);
rcFreePolyMesh(pmesh);
rcFreeContourSet(cset);
rcFreeCompactHeightfield(chf);
rcFreeHeightfield(solid);
```

### Runtime Game Code Pattern

```cpp
// 1. Load navmesh data
FILE* fp = fopen("navmesh.bin", "rb");
int navDataSize;
fread(&navDataSize, sizeof(int), 1, fp);
unsigned char* navData = (unsigned char*)malloc(navDataSize);
fread(navData, 1, navDataSize, fp);
fclose(fp);

// 2. Initialize dtNavMesh
dtNavMesh* navMesh = dtAllocNavMesh();
dtNavMeshParams meshParams;
memset(&meshParams, 0, sizeof(meshParams));
// Set params from navmesh header...
navMesh->init(&meshParams);
navMesh->addTile(navData, navDataSize, DT_TILE_FREE_DATA, 0, nullptr);

// 3. Create query object
dtNavMeshQuery* navQuery = dtAllocNavMeshQuery();
navQuery->init(navMesh, 2048);  // maxNodes

// 4. Setup filter
dtQueryFilter filter;
filter.setIncludeFlags(0xffff);  // Include all polygon types
filter.setExcludeFlags(0);       // Exclude none

// 5. Find path in game loop
float startPos[3] = {playerX, playerY, playerZ};
float endPos[3] = {targetX, targetY, targetZ};

dtPolyRef startRef, endRef;
navQuery->findNearestPoly(startPos, extents, &filter, &startRef, nullptr);
navQuery->findNearestPoly(endPos, extents, &filter, &endRef, nullptr);

dtPolyRef path[256];
int pathCount;
navQuery->findPath(startRef, endRef, startPos, endPos, &filter,
                  path, &pathCount, 256);

// 6. Extract straight path for movement
float straightPath[256*3];
unsigned char straightPathFlags[256];
dtPolyRef straightPathRefs[256];
int straightPathCount;
navQuery->findStraightPath(startPos, endPos, path, pathCount,
                           straightPath, straightPathFlags,
                           straightPathRefs, &straightPathCount, 256);

// 7. Cleanup at shutdown
dtFreeNavMeshQuery(navQuery);
dtFreeNavMesh(navMesh);
```

Sources: [README.md:33](), [README.md:39-46]()

---

This document covers the primary integration patterns for Recast Navigation. For specific implementation details of individual components, refer to the respective sections: [Recast](#2), [Detour](#3), [DetourCrowd](#4), and [DetourTileCache](#5).

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- RecastDemo/premake5.lua
- Tests/Detour/Tests_Detour.cpp
- Tests/Recast/Tests_Recast.cpp

</details>



This document covers the unit test infrastructure for the Recast Navigation library, including the test framework configuration, test organization, coverage of different components, and validation approaches. For information about the build system that compiles the tests, see [Build System Configuration](#7.1). For examples of how to integrate and use the libraries, see [Integration Patterns](#7.2).

## Overview

The Recast Navigation project includes a comprehensive unit test suite built with the Catch2 testing framework. The test suite validates core functionality across the Recast and Detour libraries, focusing on mathematical utilities, voxelization, filtering operations, and pathfinding queries. Tests are implemented in C++14 and require RTTI and exceptions, unlike the main libraries which use C++98 without these features.

**Sources:** [RecastDemo/premake5.lua:204-289]()

## Test Infrastructure

### Framework and Build Configuration

The test suite uses **Catch2**, a modern C++ testing framework that provides behavior-driven development (BDD) style test organization through `TEST_CASE` and `SECTION` macros.

```mermaid
graph TB
    subgraph "Test Project Configuration"
        TestProj["Tests Project<br/>(C++14)"]
        Catch2["Catch2 Framework<br/>(Contrib/catch2)"]
        
        TestProj --> Catch2
    end
    
    subgraph "Dependencies"
        TestProj --> Recast["Recast Library"]
        TestProj --> Detour["Detour Library"]
        TestProj --> DetourCrowd["DetourCrowd Library"]
        TestProj --> DetourTileCache["DetourTileCache Library"]
        TestProj --> DebugUtils["DebugUtils Library"]
    end
    
    subgraph "Build Settings"
        RTTI["RTTI Enabled"]
        Exceptions["Exception Handling Enabled"]
        CPP14["C++14 Standard"]
        Sanitizers["Clang: UBSan + ASan"]
    end
    
    TestProj --> RTTI
    TestProj --> Exceptions
    TestProj --> CPP14
    TestProj --> Sanitizers
    
    subgraph "Output"
        Executable["Tests Executable<br/>(RecastDemo/Bin/)"]
    end
    
    TestProj --> Executable
```

**Diagram: Test Project Structure and Dependencies**

The test project differs from the main libraries in several important ways:

| Configuration | Main Libraries | Tests Project |
|--------------|----------------|---------------|
| C++ Standard | C++98 | C++14 |
| RTTI | Disabled | Enabled |
| Exceptions | Disabled | Enabled |
| Target Type | Static Libraries | Console Application |
| Sanitizers | None | UBSan + ASan (Clang only) |

**Sources:** [RecastDemo/premake5.lua:204-211](), [RecastDemo/premake5.lua:248-254]()

### Test Compilation Settings

The Premake5 build configuration enables runtime sanitizers when compiling with Clang:

- **Undefined Behavior Sanitizer (UBSan)**: Detects undefined behavior like integer overflow, null pointer dereference, and type mismatches
- **Address Sanitizer (ASan)**: Detects memory errors like buffer overflows, use-after-free, and memory leaks

These sanitizers add runtime checks that help catch subtle bugs during test execution.

**Sources:** [RecastDemo/premake5.lua:248-254]()

### Running Tests

The test executable is built to the `RecastDemo/Bin/` directory and can be run directly:

```
./RecastDemo/Bin/Tests
```

Catch2 provides command-line options for filtering and controlling test execution:
- Run specific tests: `./Tests "[recast]"`
- List all tests: `./Tests --list-tests`
- Show detailed output: `./Tests -s`
- Run with specific reporter: `./Tests -r xml`

**Sources:** [RecastDemo/premake5.lua:246]()

## Test Organization

### Directory Structure

```mermaid
graph TB
    TestsRoot["Tests/"]
    
    TestsRoot --> MainFiles["Main Test Files<br/>*.cpp, *.h, *.hpp"]
    TestsRoot --> RecastTests["Recast/<br/>Recast-specific tests"]
    TestsRoot --> DetourTests["Detour/<br/>Detour-specific tests"]
    TestsRoot --> DetourCrowdTests["DetourCrowd/<br/>Crowd simulation tests"]
    TestsRoot --> Contrib["Contrib/<br/>catch2/*.cpp"]
    
    RecastTests --> RecastTestsCpp["Tests_Recast.cpp"]
    DetourTests --> DetourTestsCpp["Tests_Detour.cpp"]
    DetourCrowdTests --> CrowdTestsCpp["*.cpp"]
```

**Diagram: Test Directory Organization**

The test files are organized by the library component they test:

- `Tests/Recast/` - Tests for the Recast navigation mesh generation library
- `Tests/Detour/` - Tests for the Detour pathfinding library  
- `Tests/DetourCrowd/` - Tests for the DetourCrowd agent simulation library
- `Tests/Contrib/catch2/` - Catch2 framework implementation files

**Sources:** [RecastDemo/premake5.lua:220-234]()

### Test File Structure

Each test file follows a consistent structure using Catch2 macros:

```
TEST_CASE("Function name or description", "[module-tag]")
{
    SECTION("Specific behavior or scenario")
    {
        // Setup
        // Execute
        // Assert with REQUIRE()
    }
    
    SECTION("Another behavior")
    {
        // Test code
    }
}
```

The `[module-tag]` groups related tests together (e.g., `[recast]`, `[detour]`), allowing selective test execution.

**Sources:** [Tests/Recast/Tests_Recast.cpp:8-18]()

## Recast Test Coverage

### Mathematical Utility Functions

The test suite extensively validates Recast's mathematical utility functions, which form the foundation for all geometric calculations.

```mermaid
graph LR
    subgraph "Scalar Operations"
        rcMin["rcMin<br/>Min of two values"]
        rcMax["rcMax<br/>Max of two values"]
        rcAbs["rcAbs<br/>Absolute value"]
        rcSqr["rcSqr<br/>Square"]
        rcSqrt["rcSqrt<br/>Square root"]
        rcClamp["rcClamp<br/>Clamp to range"]
        rcSwap["rcSwap<br/>Swap two values"]
    end
    
    subgraph "Vector Operations"
        rcVcopy["rcVcopy<br/>Copy vector"]
        rcVadd["rcVadd<br/>Vector addition"]
        rcVsub["rcVsub<br/>Vector subtraction"]
        rcVmad["rcVmad<br/>Multiply-add"]
        rcVdot["rcVdot<br/>Dot product"]
        rcVcross["rcVcross<br/>Cross product"]
        rcVmin["rcVmin<br/>Component-wise min"]
        rcVmax["rcVmax<br/>Component-wise max"]
        rcVdist["rcVdist<br/>Distance"]
        rcVdistSqr["rcVdistSqr<br/>Squared distance"]
        rcVnormalize["rcVnormalize<br/>Normalize to unit"]
    end
    
    subgraph "Geometric Calculations"
        rcCalcBounds["rcCalcBounds<br/>Compute bounds"]
        rcCalcGridSize["rcCalcGridSize<br/>Grid dimensions"]
    end
```

**Diagram: Tested Mathematical Functions in Recast**

**Scalar Function Tests:**
- `rcSwap` - Verifies correct swapping of two values [Tests/Recast/Tests_Recast.cpp:8-18]()
- `rcMin` / `rcMax` - Tests minimum/maximum selection including edge cases with equal values [Tests/Recast/Tests_Recast.cpp:20-46]()
- `rcAbs` - Validates absolute value for positive, negative, and zero [Tests/Recast/Tests_Recast.cpp:48-56]()
- `rcSqr` - Tests squaring including negative numbers [Tests/Recast/Tests_Recast.cpp:58-66]()
- `rcClamp` - Verifies clamping behavior when value is above, within, or below range [Tests/Recast/Tests_Recast.cpp:68-84]()
- `rcSqrt` - Checks square root calculation [Tests/Recast/Tests_Recast.cpp:86-93]()

**Vector Function Tests:**
- `rcVcross` - Tests cross product calculation and verifies that cross product of a vector with itself is zero [Tests/Recast/Tests_Recast.cpp:95-117]()
- `rcVdot` - Tests dot product with normalized and zero vectors [Tests/Recast/Tests_Recast.cpp:119-136]()
- `rcVmad` - Validates multiply-add operation (result = v1 + v2 * scalar) [Tests/Recast/Tests_Recast.cpp:138-161]()
- `rcVadd` / `rcVsub` - Tests vector addition and subtraction [Tests/Recast/Tests_Recast.cpp:163-189]()
- `rcVmin` / `rcVmax` - Verifies component-wise min/max selection [Tests/Recast/Tests_Recast.cpp:191-255]()
- `rcVcopy` - Tests vector copying [Tests/Recast/Tests_Recast.cpp:257-271]()
- `rcVdist` / `rcVdistSqr` - Validates distance calculations including relationship to magnitude [Tests/Recast/Tests_Recast.cpp:273-313]()
- `rcVnormalize` - Verifies normalization reduces magnitude to 1 [Tests/Recast/Tests_Recast.cpp:315-327]()

**Sources:** [Tests/Recast/Tests_Recast.cpp:8-327]()

### Heightfield and Voxelization Tests

The test suite validates the core voxelization pipeline that converts triangle meshes into heightfields.

```mermaid
graph TB
    subgraph "Setup Phase"
        Verts["Input Vertices<br/>float verts[]"]
        CalcBounds["rcCalcBounds<br/>Compute bmin, bmax"]
        CalcGrid["rcCalcGridSize<br/>Compute width, height"]
        
        Verts --> CalcBounds
        CalcBounds --> CalcGrid
    end
    
    subgraph "Heightfield Creation"
        CreateHF["rcCreateHeightfield<br/>Allocate structure"]
        HFStruct["rcHeightfield<br/>width, height, cellSize, cellHeight<br/>spans[], bmin, bmax"]
        
        CalcGrid --> CreateHF
        CreateHF --> HFStruct
    end
    
    subgraph "Triangle Processing"
        MarkWalk["rcMarkWalkableTriangles<br/>Set areas[] based on slope"]
        ClearUnwalk["rcClearUnwalkableTriangles<br/>Clear areas[] based on slope"]
        
        Verts --> MarkWalk
        Verts --> ClearUnwalk
    end
    
    subgraph "Rasterization"
        AddSpan["rcAddSpan<br/>Add single span to heightfield"]
        RasterTri["rcRasterizeTriangle<br/>Rasterize one triangle"]
        RasterTris["rcRasterizeTriangles<br/>Rasterize multiple triangles"]
        
        RasterTri --> AddSpan
        RasterTris --> AddSpan
        HFStruct --> AddSpan
    end
```

**Diagram: Heightfield and Voxelization Test Flow**

**Bounds Calculation Tests:**
- `rcCalcBounds` - Tests bounding box calculation for single vertex and multiple vertices [Tests/Recast/Tests_Recast.cpp:329-365]()
- `rcCalcGridSize` - Verifies grid dimension calculation from bounds and cell size [Tests/Recast/Tests_Recast.cpp:367-389]()

**Heightfield Creation Tests:**
- `rcCreateHeightfield` - Validates heightfield structure initialization including dimensions, bounds, cell parameters, and span array allocation [Tests/Recast/Tests_Recast.cpp:391-435]()

**Triangle Marking Tests:**
- `rcMarkWalkableTriangles` - Tests walkability determination based on slope angle:
  - Walkable triangles receive `RC_WALKABLE_AREA`
  - Non-walkable triangles remain `RC_NULL_AREA` or preserve existing area ID
  - Triangles at exactly the slope threshold are considered unwalkable
  - [Tests/Recast/Tests_Recast.cpp:437-477]()

- `rcClearUnwalkableTriangles` - Validates clearing unwalkable triangle areas:
  - Unwalkable triangles set to `RC_NULL_AREA`
  - Walkable triangles preserve their area ID
  - [Tests/Recast/Tests_Recast.cpp:479-512]()

**Span Addition Tests:**
- `rcAddSpan` - Tests span insertion into heightfield:
  - Adding to empty heightfield
  - Merging adjacent spans with same area
  - Merging span between two existing spans
  - [Tests/Recast/Tests_Recast.cpp:514-601]()

**Rasterization Tests:**
- `rcRasterizeTriangle` - Validates single triangle rasterization:
  - Correct span creation in affected cells
  - Proper span height and area values
  - [Tests/Recast/Tests_Recast.cpp:603-653]()

- Edge case: Triangle bounding box overlaps heightfield but triangle doesn't [Tests/Recast/Tests_Recast.cpp:655-690]()
- Edge case: Triangles smaller than half a voxel in one dimension [Tests/Recast/Tests_Recast.cpp:692-757]()

- `rcRasterizeTriangles` - Tests batch rasterization with multiple overloads:
  - Indexed triangle list with `int` indices
  - Indexed triangle list with `unsigned short` indices  
  - Non-indexed triangle list (vertices in sequence)
  - [Tests/Recast/Tests_Recast.cpp:759-937]()

**Sources:** [Tests/Recast/Tests_Recast.cpp:329-937]()

### Test Coverage Summary for Recast

| Component | Functions Tested | Coverage Notes |
|-----------|-----------------|----------------|
| Scalar Math | 7 functions | Complete coverage of utility functions |
| Vector Math | 11 functions | Complete coverage of 3D vector operations |
| Bounds/Grid | 2 functions | Setup utilities for voxelization |
| Heightfield | 1 function | Heightfield creation and initialization |
| Triangle Marking | 2 functions | Walkability determination based on slope |
| Span Operations | 1 function | Span insertion and merging |
| Rasterization | 3 overloads | Triangle to voxel conversion |

## Detour Test Coverage

The Detour test suite is more limited in scope compared to Recast. Currently, it focuses on specific geometric utility functions.

```mermaid
graph LR
    subgraph "Tested Functions"
        dtRandomPoint["dtRandomPointInConvexPoly<br/>Generate random point in polygon"]
    end
    
    subgraph "Test Cases"
        Case1["s=0.0, t=1.0<br/>Point at vertex"]
        Case2["s=0.5, t=1.0<br/>Point at edge midpoint"]
        Case3["s=1.0, t=1.0<br/>Point at opposite vertex"]
    end
    
    dtRandomPoint --> Case1
    dtRandomPoint --> Case2
    dtRandomPoint --> Case3
```

**Diagram: Detour Test Coverage**

**Random Point Generation Tests:**
- `dtRandomPointInConvexPoly` - Validates random point generation within a convex polygon:
  - Tests with triangular polygon (3 vertices)
  - Verifies correct interpolation with parameter values 0.0, 0.5, and 1.0
  - Ensures generated points lie on polygon edges/vertices
  - [Tests/Detour/Tests_Detour.cpp:5-33]()

**Sources:** [Tests/Detour/Tests_Detour.cpp:1-34]()

### Coverage Gaps

The Detour library has significantly less test coverage compared to Recast. Notable components without unit tests include:

- **dtNavMesh** - Navigation mesh storage and tile management
- **dtNavMeshQuery** - Pathfinding algorithms (A*, Dijkstra)
- **dtPathCorridor** - Path corridor management
- **dtLocalBoundary** - Local boundary detection
- Node pool and queue operations
- Query filter functionality
- Off-mesh connection handling

## Testing Patterns and Approaches

### Arrange-Act-Assert Pattern

All tests follow the Arrange-Act-Assert (AAA) pattern:

1. **Arrange**: Set up test data (vertices, heightfields, parameters)
2. **Act**: Execute the function under test
3. **Assert**: Verify results using `REQUIRE()` macros

Example from vector distance test:
```cpp
// Arrange
float v1[3] = {3, 1, 3};
float v2[3] = {1, 3, 1};

// Act
float result = rcVdist(v1, v2);

// Assert
REQUIRE(result == Catch::Approx(3.4641f));
```

**Sources:** [Tests/Recast/Tests_Recast.cpp:273-282]()

### Floating-Point Comparison

Tests use `Catch::Approx()` for floating-point comparisons to handle rounding errors:

```cpp
REQUIRE(result[0] == Catch::Approx(-15));
```

This is critical for geometric calculations where exact equality is unreliable.

**Sources:** [Tests/Recast/Tests_Recast.cpp:103-105]()

### Edge Case Testing

The test suite specifically validates edge cases and boundary conditions:

- **Zero vectors**: Cross product, dot product, distance calculations [Tests/Recast/Tests_Recast.cpp:108-116]()
- **Equal values**: Min/max with identical inputs [Tests/Recast/Tests_Recast.cpp:29-31]()
- **Self-operations**: Normalization, cross product with self [Tests/Recast/Tests_Recast.cpp:108-116]()
- **Boundary values**: Slope exactly at threshold [Tests/Recast/Tests_Recast.cpp:472-476]()
- **Empty heightfields**: Adding first span [Tests/Recast/Tests_Recast.cpp:544-552]()
- **Non-overlapping geometry**: Triangle outside heightfield bounds [Tests/Recast/Tests_Recast.cpp:655-690]()
- **Degenerate geometry**: Triangles smaller than voxel size [Tests/Recast/Tests_Recast.cpp:692-757]()

### Regression Test Cases

Some tests explicitly document bug fixes:

```cpp
TEST_CASE("rcRasterizeTriangle overlapping bb but non-overlapping triangle", "[recast]")
{
    // This is a minimal repro case for the issue fixed in PR #476
    // (https://github.com/recastnavigation/recastnavigation/pull/476)
    ...
}
```

This creates a permanent regression test preventing the bug from reoccurring.

**Sources:** [Tests/Recast/Tests_Recast.cpp:655-658]()

## Validation Strategies

### Manual Validation with RecastDemo

While unit tests validate individual functions, the **RecastDemo** application provides interactive validation of complete workflows. Developers can:

- Visualize navigation mesh generation steps
- Inspect heightfield spans and regions
- Test pathfinding queries interactively
- Validate crowd simulation behavior
- Debug issues with visual feedback

For details on RecastDemo's validation capabilities, see [RecastDemo Application](#6).

### Static Analysis

The build configuration enables several static analysis features:

**Compiler Warnings:**
- Fatal warnings (`FatalCompileWarnings` flag in Premake)
- Extra warnings on non-Windows platforms
- Specific warnings disabled for known issues (e.g., `-Wno-parentheses` for Catch2 macros)

**Sources:** [RecastDemo/premake5.lua:27](), [RecastDemo/premake5.lua:41-42](), [RecastDemo/premake5.lua:258-262]()

**Runtime Sanitizers (Clang only):**
- Undefined Behavior Sanitizer (UBSan) - detects undefined behavior
- Address Sanitizer (ASan) - detects memory errors

**Sources:** [RecastDemo/premake5.lua:248-254]()

### Continuous Integration Considerations

While not explicitly configured in the provided files, the test infrastructure supports CI/CD integration:

- Tests compile to a standalone executable
- Exit codes indicate test success/failure
- Command-line filtering enables selective test execution
- XML/JUnit output format available via `-r xml`
- Cross-platform compatibility (Windows, Linux, macOS)

## Extending the Test Suite

### Adding New Test Cases

To add tests for a new function or scenario:

1. **Choose the appropriate test file** based on the library component
2. **Create a TEST_CASE** with descriptive name and tag:
   ```cpp
   TEST_CASE("rcNewFunction", "[recast]")
   {
   ```

3. **Use SECTION for different scenarios**:
   ```cpp
   SECTION("Normal case")
   {
       // Test code
   }
   
   SECTION("Edge case")
   {
       // Test code
   }
   ```

4. **Use REQUIRE for assertions**:
   ```cpp
   REQUIRE(result == expected);
   REQUIRE(value == Catch::Approx(3.14f));
   ```

**Sources:** [Tests/Recast/Tests_Recast.cpp:8-18]()

### Adding Tests for New Components

To add tests for a new library component:

1. Create new test file in appropriate directory (e.g., `Tests/Detour/Tests_NewComponent.cpp`)
2. Add file to build configuration in [RecastDemo/premake5.lua:224-234]()
3. Include necessary headers from the component being tested
4. Follow existing test patterns for consistency

### Test Coverage Priorities

Based on current coverage gaps, high-priority areas for additional tests include:

1. **Detour pathfinding algorithms** - A* search, node pool/queue operations
2. **Detour query operations** - `findPath`, `findNearestPoly`, `raycast`, `moveAlongSurface`
3. **DetourCrowd simulation** - Agent updates, collision avoidance, path planning
4. **DetourTileCache** - Tile compression, obstacle integration, incremental rebuilding
5. **Recast region building** - Watershed, monotone, layer partitioning algorithms
6. **Recast contour extraction** - Simplification, polygon generation
7. **Integration tests** - Complete pipeline tests from input geometry to pathfinding

**Sources:** [RecastDemo/premake5.lua:204-289](), [Tests/Recast/Tests_Recast.cpp](), [Tests/Detour/Tests_Detour.cpp]()