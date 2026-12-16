<!-- source: DeepWiki mcp.deepwiki.com · repo recastnavigation/recastnavigation · page 1 Overview · fetched 2026-11-12 -->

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

