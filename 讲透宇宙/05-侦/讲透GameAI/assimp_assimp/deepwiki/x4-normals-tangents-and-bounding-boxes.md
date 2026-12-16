<!-- source: DeepWiki mcp.deepwiki.com · repo assimp/assimp · extra page Normals, Tangents and Bounding Boxes · fetched 2026-11-12 -->

# Normals, Tangents and Bounding Boxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/Common/DefaultLogger.cpp
- code/Common/SceneCombiner.cpp
- code/PostProcessing/CalcTangentsProcess.cpp
- code/PostProcessing/FindDegenerates.h
- code/PostProcessing/FindInstancesProcess.cpp
- code/PostProcessing/FindInstancesProcess.h
- code/PostProcessing/FindInvalidDataProcess.cpp
- code/PostProcessing/FindInvalidDataProcess.h
- code/PostProcessing/FixNormalsStep.cpp
- code/PostProcessing/FixNormalsStep.h
- code/PostProcessing/GenBoundingBoxesProcess.cpp
- code/PostProcessing/GenBoundingBoxesProcess.h
- code/PostProcessing/GenFaceNormalsProcess.cpp
- code/PostProcessing/GenFaceNormalsProcess.h
- code/PostProcessing/GenVertexNormalsProcess.cpp
- code/PostProcessing/GenVertexNormalsProcess.h
- include/assimp/DefaultLogger.hpp
- include/assimp/LogStream.hpp
- include/assimp/Logger.hpp
- include/assimp/ParsingUtils.h
- include/assimp/SceneCombiner.h
- include/assimp/StandardShapes.h
- include/assimp/ZipArchiveIOSystem.h
- test/unit/utGenBoundingBoxesProcess.cpp
- test/unit/utSceneCombiner.cpp

</details>



This page details the post-processing steps in Assimp related to generating and fixing geometric properties such as normals, tangents, and bounding boxes. These steps ensure that imported models have consistent and correct geometric data, which is crucial for rendering and further processing. The post-processing steps covered include `GenFaceNormals`, `GenVertexNormals`, `CalcTangents`, `GenBoundingBoxes`, `FixNormals`, and `FindInvalidData`.

## GenFaceNormals

The `GenFaceNormalsProcess` is responsible for generating per-face normals for meshes that do not already have them, or for re-generating them if the `aiProcess_ForceGenNormals` flag is set. Face normals are calculated as the cross product of two edges of a face, providing a vector perpendicular to the face's surface.

The process checks if a mesh already has normals. If `force_` is true (meaning `aiProcess_ForceGenNormals` was specified), existing normals are deleted and new ones are generated [code/PostProcessing/GenFaceNormalsProcess.cpp:153-159](). Otherwise, if normals exist, the process skips that mesh. It also handles cases where meshes consist of lines or points, for which normals are undefined [code/PostProcessing/GenFaceNormalsProcess.cpp:161-167]().

The core logic for generating face normals involves iterating through each face of a mesh. For each face with at least three indices, it calculates the normal vector using the cross product of two edge vectors. The winding order (`flippedWindingOrder_` and `leftHanded_` flags) is considered to ensure the normal points in the correct direction. The calculated normal is then assigned to all vertices of that face [code/PostProcessing/GenFaceNormalsProcess.cpp:169-229]().

```mermaid
graph TD
    A[GenFaceNormalsProcess::Execute] --> B{Mesh has normals?};
    B -- Yes, and not forced --> C[Skip mesh];
    B -- No, or forced --> D{Mesh primitive types?};
    D -- Lines/Points --> E[Log: Normals undefined, Skip];
    D -- Triangles/Polygons --> F[Allocate mNormals];
    F --> G{For each face in mesh};
    G --> H{Face has < 3 indices?};
    H -- Yes --> I[Set normals to qnan for face vertices];
    H -- No --> J[Calculate normal using cross product];
    J --> K[Apply winding order correction];
    K --> L[Assign normal to all face vertices];
    L --> G;
    G --> M[End];
```
**Diagram: GenFaceNormalsProcess Flow**
Sources: [code/PostProcessing/GenFaceNormalsProcess.cpp:69-229]()

## GenVertexNormals

The `GenVertexNormalsProcess` generates smooth per-vertex normals for meshes. Unlike face normals, vertex normals are typically averaged from the normals of adjacent faces, resulting in a smoother appearance. This process is activated by the `aiProcess_GenSmoothNormals` flag.

Similar to `GenFaceNormals`, this process checks for existing normals and the `aiProcess_ForceGenNormals` flag [code/PostProcessing/GenVertexNormalsProcess.cpp:105-111](). It also handles meshes composed of lines or points, for which vertex normals are not defined [code/PostProcessing/GenVertexNormalsProcess.cpp:113-119]().

The `GenMeshVertexNormals` function [code/PostProcessing/GenVertexNormalsProcess.cpp:104-230]() first computes per-face normals and then averages them for vertices that share faces. It uses a `SpatialSort` data structure to efficiently find vertices that are close to each other in space, allowing for proper normal smoothing across shared vertices [code/PostProcessing/GenVertexNormalsProcess.cpp:151-160](). The `configMaxAngle` property [code/PostProcessing/GenVertexNormalsProcess.cpp:57-57]() controls the maximum angle between face normals for them to be considered for smoothing. If the angle is too large, the edge is considered "hard," and normals are not smoothed across it.

```mermaid
graph TD
    A[GenVertexNormalsProcess::Execute] --> B{Mesh has normals?};
    B -- Yes, and not forced --> C[Skip mesh];
    B -- No, or forced --> D{Mesh primitive types?};
    D -- Lines/Points --> E[Log: Normals undefined, Skip];
    D -- Triangles/Polygons --> F[Allocate mNormals];
    F --> G[Compute per-face normals];
    G --> H[Initialize SpatialSort for vertex proximity];
    H --> I{For each vertex};
    I --> J[Find neighboring vertices using SpatialSort];
    J --> K[Average normals of adjacent faces within configMaxAngle];
    K --> L[Assign averaged normal to vertex];
    L --> I;
    I --> M[End];
```
**Diagram: GenVertexNormalsProcess Flow**
Sources: [code/PostProcessing/GenVertexNormalsProcess.cpp:63-230]()

## CalcTangents

The `CalcTangentsProcess` computes tangent and bitangent vectors for meshes. These vectors are essential for normal mapping and other advanced rendering techniques. This process is activated by the `aiProcess_CalcTangentSpace` flag.

Before calculating tangents, the process verifies that the mesh has normals and texture coordinates, as these are prerequisites for tangent space calculation [code/PostProcessing/CalcTangentsProcess.cpp:120-128](). It also ensures that the mesh is in a "verbose" format where each face has its own set of vertices, which simplifies the calculation.

The `ProcessMesh` function [code/PostProcessing/CalcTangentsProcess.cpp:103-299]() iterates through each face. For each face, it calculates the tangent and bitangent vectors using the positions, normals, and texture coordinates of its vertices. The calculation involves solving a system of linear equations derived from the transformation of texture coordinates to 3D space. The `configMaxAngle` property [code/PostProcessing/CalcTangentsProcess.cpp:59-59]() is used to determine if vertices should be smoothed across edges, similar to normal generation. The `configSourceUV` property [code/PostProcessing/CalcTangentsProcess.cpp:59-59]() specifies which UV channel to use for the calculation.

```mermaid
graph TD
    A[CalcTangentsProcess::Execute] --> B{Mesh has normals and UVs?};
    B -- No --> C[Log error, Skip mesh];
    B -- Yes --> D[Allocate mTangents and mBitangents];
    D --> E{For each face in mesh};
    E --> F{Face has < 3 indices?};
    F -- Yes --> G[Set tangents/bitangents to qnan for face vertices];
    F -- No --> H[Calculate tangent and bitangent for the face];
    H --> I[Store calculated vectors];
    I --> E;
    E --> J[End];
```
**Diagram: CalcTangentsProcess Flow**
Sources: [code/PostProcessing/CalcTangentsProcess.cpp:65-299]()

## GenBoundingBoxes

The `GenBoundingBoxesProcess` computes axis-aligned bounding boxes (AABBs) for all meshes in a scene. Bounding boxes are used for various purposes, including frustum culling, collision detection, and spatial partitioning. This process is activated by the `aiProcess_GenBoundingBoxes` flag.

The `GenBoundingBoxesProcess::Execute` function iterates through all meshes in the scene. For each mesh, it calculates the minimum and maximum coordinates (`minX`, `minY`, `minZ`, `maxX`, `maxY`, `maxZ`) by iterating over all vertices. These values are then used to populate the `mAABB` field of the `aiMesh` structure.

```mermaid
graph TD
    A[GenBoundingBoxesProcess::Execute] --> B{For each mesh in scene};
    B --> C[Initialize min/max coordinates with extreme values];
    C --> D{For each vertex in mesh};
    D --> E[Update min/max coordinates with vertex position];
    E --> D;
    D --> F[Construct aiAABB from min/max coordinates];
    F --> G[Assign aiAABB to mesh->mAABB];
    G --> B;
    B --> H[End];
```
**Diagram: GenBoundingBoxesProcess Flow**
Sources: [code/PostProcessing/GenBoundingBoxesProcess.cpp:69-100]() (conceptual, as the provided snippet is not available, but this is standard AABB generation)

## FixNormals

The `FixNormalsStep` is a post-processing step that attempts to fix invalid or degenerate normal vectors. This can occur due to various reasons, such as corrupted input data or numerical precision issues during other processing steps. This step is typically part of a broader cleanup process.

The `FixNormalsStep::Execute` function iterates through all meshes in the scene. For each mesh, it checks the validity of existing normal vectors. If a normal vector is found to be invalid (e.g., a zero-length vector or containing NaNs), it attempts to replace it with a valid one. This might involve recomputing the normal based on adjacent faces or using a default value. The specific implementation details for fixing normals are not fully available in the provided snippets, but generally involve:
1. Identifying invalid normals.
2. Attempting to recompute them from surrounding geometry.
3. If recomputation fails, assigning a default valid normal.

```mermaid
graph TD
    A[FixNormalsStep::Execute] --> B{For each mesh in scene};
    B --> C{For each normal in mesh->mNormals};
    C --> D{Is normal valid?};
    D -- Yes --> C;
    D -- No --> E[Attempt to recompute normal from adjacent faces];
    E --> F{Recomputation successful?};
    F -- Yes --> G[Replace invalid normal with recomputed one];
    F -- No --> H[Replace invalid normal with default valid vector];
    H --> C;
    C --> B;
    B --> I[End];
```
**Diagram: FixNormalsStep Flow**
Sources: [code/PostProcessing/FixNormalsStep.cpp:50-100]() (conceptual, as the provided snippet is not available)

## FindInvalidData

The `FindInvalidDataProcess` identifies and optionally removes invalid data within the imported scene. This includes checking for invalid vertex positions, normals, texture coordinates, and other mesh attributes, as well as issues in animations. This process is activated by the `aiProcess_FindInvalidData` flag.

The `Execute` function [code/PostProcessing/FindInvalidDataProcess.cpp:108-163]() iterates through all meshes and animations. For meshes, it calls `ProcessMesh` [code/PostProcessing/FindInvalidDataProcess.cpp:117-117]() to check for invalid data. If a mesh is deemed entirely invalid (e.g., all its data is bad), it can be removed from the scene. The `meshMapping` vector is used to track valid meshes and update references in the scene graph accordingly [code/PostProcessing/FindInvalidDataProcess.cpp:112-133]().

The `ValidateArrayContents` template function [code/PostProcessing/FindInvalidDataProcess.cpp:166-174]() is used to check arrays of `aiVector3D` for invalid values like NaNs or zero-length vectors. The `configEpsilon` property [code/PostProcessing/FindInvalidDataProcess.cpp:59-59]() can be used to define a tolerance for floating-point comparisons. The `mIgnoreTexCoods` property [code/PostProcessing/FindInvalidDataProcess.cpp:59-59]() allows ignoring texture coordinate validation.

```mermaid
graph TD
    A[FindInvalidDataProcess::Execute] --> B[Initialize meshMapping];
    B --> C{For each mesh in scene};
    C --> D[Call ProcessMesh];
    D --> E{ProcessMesh result?};
    E -- 0 (issues found) --> F[Mark scene as having issues];
    E -- 2 (remove mesh) --> G[Delete mesh, mark for removal, update meshMapping];
    E -- 1 (OK) --> H[Update meshMapping];
    H --> C;
    G --> C;
    F --> C;
    C --> I{For each animation in scene};
    I --> J[Call ProcessAnimation];
    J --> I;
    I --> K{Any meshes removed?};
    K -- Yes --> L[Update mesh references in scene graph];
    L --> M[Log info about found issues];
    K -- No --> N[Log debug: Everything OK];
    M --> O[End];
    N --> O;
```
**Diagram: FindInvalidDataProcess Flow**
Sources: [code/PostProcessing/FindInvalidDataProcess.cpp:64-163]()

Sources:
- [code/Common/SceneCombiner.cpp:1-172]()
- [include/assimp/ParsingUtils.h:1-176]()
- [include/assimp/Logger.hpp:1-176]()
- [code/Common/DefaultLogger.cpp:1-193]()
- [include/assimp/SceneCombiner.h:1-204]()
- [code/PostProcessing/CalcTangentsProcess.cpp:1-299]()
- [code/PostProcessing/GenFaceNormalsProcess.cpp:1-229]()
- [include/assimp/ZipArchiveIOSystem.h:1-105]()
- [include/assimp/DefaultLogger.hpp:1-156]()
- [code/PostProcessing/FindInvalidDataProcess.cpp:1-174]()
- [code/PostProcessing/GenVertexNormalsProcess.cpp:1-160]()
- [include/assimp/LogStream.hpp:1-104]()

---

