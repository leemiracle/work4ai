<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-Omniverse/PhysX · page 4 Asset Authoring · fetched 2026-11-12 -->

# Asset Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/authoring/NvBlastExtAuthoring.h
- blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h
- blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h

</details>



This document covers the Blast SDK authoring tools, which provide the content creation pipeline for generating destructible assets. The authoring tools enable artists and developers to take input meshes and fracture them into destructible chunks with appropriate collision geometry and bonds.

## Overview

The Blast authoring tools provide a comprehensive pipeline for creating destructible assets from input geometry. The authoring system transforms static meshes into fractured chunks with collision hulls and connectivity bonds, ultimately producing `NvBlastAsset` objects ready for runtime simulation.

The authoring pipeline follows this general flow:

```mermaid
graph TB
    INPUT["Input Mesh"] --> MESH["Mesh Creation<br/>NvBlastExtAuthoringCreateMesh()"]
    MESH --> PATTERN["Pattern Generation<br/>VoronoiSitesGenerator<br/>CutoutSet<br/>PatternGenerator"]
    PATTERN --> FRACTURE["Fracture Processing<br/>FractureTool"]
    FRACTURE --> BONDS["Bond Generation<br/>BlastBondGenerator"]
    BONDS --> COLLISION["Collision Building<br/>ConvexMeshBuilder"]
    COLLISION --> RESULT["AuthoringResult<br/>NvBlastAsset + Geometry"]
    
    MESH --> CLEAN["Mesh Cleaning<br/>MeshCleaner"]
    CLEAN --> FRACTURE
    
    ACCEL["Spatial Acceleration<br/>GridAccelerator<br/>SweepingAccelerator<br/>BBoxBasedAccelerator"] --> FRACTURE
    BOOLEAN["Boolean Operations<br/>BooleanTool"] --> FRACTURE
```

Sources: [blast/include/extensions/authoring/NvBlastExtAuthoring.h:57-160](), [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:143-146]()

## Core Authoring Components

The authoring system is built around several key factory functions and tool classes defined in the `NvBlastExtAuthoring` extension. These components bridge the gap between raw geometric data and the structured `NvBlastAsset`.

```mermaid
graph TB
    subgraph "Factory Functions (NvBlastExtAuthoring.h)"
        F1["NvBlastExtAuthoringCreateMesh()"]
        F2["NvBlastExtAuthoringCreateFractureTool()"]
        F3["NvBlastExtAuthoringCreateBondGenerator()"]
        F4["NvBlastExtAuthoringCreateVoronoiSitesGenerator()"]
        F5["NvBlastExtAuthoringCreateCutoutSet()"]
        F6["NvBlastExtAuthoringCreateMeshCleaner()"]
        F7["NvBlastExtAuthoringCreateBooleanTool()"]
    end
    
    subgraph "Core Classes (Code Entity Space)"
        MESH["Nv::Blast::Mesh"]
        FTOOL["Nv::Blast::FractureTool"]
        BONDGEN["Nv::Blast::BlastBondGenerator"]
        VGEN["Nv::Blast::VoronoiSitesGenerator"]
        CUTSET["Nv::Blast::CutoutSet"]
        CLEANER["Nv::Blast::MeshCleaner"]
        BOOL["Nv::Blast::BooleanTool"]
    end
    
    F1 --> MESH
    F2 --> FTOOL
    F3 --> BONDGEN
    F4 --> VGEN
    F5 --> CUTSET
    F6 --> CLEANER
    F7 --> BOOL
    
    MESH -.-> FTOOL
    VGEN -.-> FTOOL
    CUTSET -.-> FTOOL
```

Sources: [blast/include/extensions/authoring/NvBlastExtAuthoring.h:70-152](), [blast/include/extensions/authoring/NvBlastExtAuthoring.h:306-332]()

---

## [Mesh Processing](#4.1)
The pipeline begins with converting raw vertex/index data into an `Nv::Blast::Mesh` object. This process includes handling vertex positions, normals, and UVs [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:69-76](). To ensure stable fracturing, the `Nv::Blast::MeshCleaner` can be used to repair geometry.

For details, see [Mesh Processing](#4.1).

## [Fracture Methods](#4.2)
The `Nv::Blast::FractureTool` is the central class for performing geometric splits [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:237-240](). It supports various methods:
*   **Voronoi**: Uses `Nv::Blast::VoronoiSitesGenerator` to create cellular patterns [blast/include/extensions/authoring/NvBlastExtAuthoring.h:115-116]().
*   **Slicing**: Uses `SlicingConfiguration` for planar cuts [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:159-180]().
*   **Cutout**: Uses `CutoutSet` to project 2D bitmap patterns into 3D space [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:185-226]().

For details, see [Fracture Methods](#4.2).

## [Bond Generation](#4.3)
Once a mesh is fractured into chunks, the `Nv::Blast::BlastBondGenerator` calculates the connectivity between them [blast/include/extensions/authoring/NvBlastExtAuthoring.h:152](). It creates `NvBlastBondDesc` structures which define how chunks are physically attached at runtime.

For details, see [Bond Generation](#4.3).

## [Collision Geometry](#4.4)
For physics simulation, each chunk needs a simplified collision representation. The `Nv::Blast::ConvexMeshBuilder` generates collision hulls [blast/include/extensions/authoring/NvBlastExtAuthoring.h:152](). Configuration is handled via `ConvexDecompositionParams`, controlling hull count and vertex limits [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:197-206]().

For details, see [Collision Geometry](#4.4).

## [Spatial Acceleration](#4.5)
Authoring operations like boolean intersections and fracture site searching are computationally expensive. The system utilizes `Nv::Blast::SpatialAccelerator` implementations to optimize these tasks.

```mermaid
graph LR
    subgraph "Spatial Acceleration Entities"
        SGRID["Nv::Blast::SpatialGrid"]
        GACC["Nv::Blast::GridAccelerator"]
        SACC["Nv::Blast::SweepingAccelerator"]
        BACC["Nv::Blast::BBoxAccelerator"]
    end
    
    FTOOL["Nv::Blast::FractureTool"] -- "Uses" --> SGRID
    FTOOL -- "Uses" --> GACC
```

For details, see [Spatial Acceleration](#4.5).

Sources: [blast/include/extensions/authoring/NvBlastExtAuthoring.h:306-325](), [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:41]()

---

