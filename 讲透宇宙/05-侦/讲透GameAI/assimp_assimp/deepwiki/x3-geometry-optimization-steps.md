<!-- source: DeepWiki mcp.deepwiki.com · repo assimp/assimp · extra page Geometry Optimization Steps · fetched 2026-11-12 -->

# Geometry Optimization Steps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/AssetLib/X3D/X3DExporter.hpp
- code/Common/PolyTools.h
- code/Common/ScenePreprocessor.cpp
- code/PostProcessing/CalcTangentsProcess.h
- code/PostProcessing/ComputeUVMappingProcess.cpp
- code/PostProcessing/ComputeUVMappingProcess.h
- code/PostProcessing/ConvertToLHProcess.cpp
- code/PostProcessing/ConvertToLHProcess.h
- code/PostProcessing/DeboneProcess.cpp
- code/PostProcessing/DropFaceNormalsProcess.h
- code/PostProcessing/JoinVerticesProcess.cpp
- code/PostProcessing/MakeVerboseFormat.cpp
- code/PostProcessing/MakeVerboseFormat.h
- code/PostProcessing/OptimizeGraph.cpp
- code/PostProcessing/OptimizeGraph.h
- code/PostProcessing/PretransformVertices.cpp
- code/PostProcessing/PretransformVertices.h
- code/PostProcessing/RemoveRedundantMaterials.cpp
- code/PostProcessing/RemoveVCProcess.cpp
- code/PostProcessing/ScaleProcess.cpp
- code/PostProcessing/SplitByBoneCountProcess.cpp
- code/PostProcessing/SplitLargeMeshes.cpp
- code/PostProcessing/TextureTransform.cpp
- code/PostProcessing/TextureTransform.h
- code/PostProcessing/TriangulateProcess.cpp
- contrib/earcut-hpp/LICENSE
- contrib/earcut-hpp/earcut.hpp
- include/assimp/Vertex.h
- test/unit/utImproveCacheLocality.cpp
- test/unit/utTextureTransform.cpp

</details>



This page details several post-processing steps in Assimp's pipeline focused on optimizing the geometry of imported 3D models. These steps aim to improve rendering performance, reduce memory footprint, and ensure data consistency. The processes covered include `Triangulate`, `JoinVertices`, `OptimizeMeshes`/`OptimizeGraph`, `PretransformVertices`, `SplitLargeMeshes`, `ImproveCacheLocality`, and `FindDegenerates`.

## Triangulate

The `TriangulateProcess` converts all non-triangular faces (polygons with more than three vertices) into triangles. This is a common requirement for many rendering APIs and game engines.

### Implementation Details

The `TriangulateProcess` [code/PostProcessing/TriangulateProcess.cpp:60-66]() uses the `earcut-hpp` library [contrib/earcut-hpp/earcut.hpp]() for efficient polygon triangulation. It iterates through each mesh in the scene and, for each face with more than three indices, it performs triangulation.

The core logic involves:
1.  Identifying faces that are not triangles.
2.  Projecting the polygon vertices onto a 2D plane to perform triangulation.
3.  Using the `mapbox::util::earcut` function to generate a list of triangle indices.
4.  Replacing the original polygon with the newly generated triangles.

A helper struct `NGONEncoder` [code/PostProcessing/TriangulateProcess.cpp:100-173]() is used to manage the encoding of triangles, especially when dealing with quads, to ensure proper NGON encoding and avoid issues with consecutive triangles being incorrectly grouped.

### Data Flow

```mermaid
graph TD
    A[aiScene] --> B{For each aiMesh in aiScene};
    B --> C{For each aiFace in aiMesh};
    C -- mNumIndices > 3 --> D{Project vertices to 2D};
    D --> E[Triangulate using earcut-hpp];
    E --> F{Create new aiFace objects for triangles};
    F --> G[Replace original aiFace with new triangles];
    C -- mNumIndices <= 3 --> H[Keep original aiFace];
    G --> B;
    H --> B;
    B --> I[Updated aiScene with only triangles];
```
**Triangulation Process Data Flow**
Sources: [code/PostProcessing/TriangulateProcess.cpp:60-66](), [code/PostProcessing/TriangulateProcess.cpp:100-173]()

## JoinVertices

The `JoinVerticesProcess` aims to reduce the total number of vertices in a mesh by identifying and merging identical vertices. This can significantly reduce memory usage and improve rendering performance by reducing vertex buffer sizes.

### Implementation Details

The `JoinVerticesProcess` [code/PostProcessing/JoinVerticesProcess.cpp:48-56]() iterates through all meshes in the scene. For each mesh, it builds a list of unique vertices.

The process involves:
1.  Iterating through all existing vertices of a mesh.
2.  For each vertex, it creates a `Vertex` object [include/assimp/Vertex.h:99-112]() which encapsulates all vertex attributes (position, normal, tangents, bitangents, texture coordinates, colors).
3.  It uses an `unordered_map` to store unique `Vertex` objects, mapping them to their new, unique index. The `CompareVerticesAlmostEqual` [code/PostProcessing/JoinVerticesProcess.cpp:103-142]() and `HashVertex` [code/PostProcessing/JoinVerticesProcess.cpp:145-160]() structs define how vertices are compared for equality (with a small epsilon for floating-point comparisons) and hashed.
4.  After identifying all unique vertices, the mesh's vertex data (positions, normals, etc.) is rebuilt using only the unique vertices.
5.  The face indices are updated to point to the new, unique vertex indices.
6.  The `updateXMeshVertices` function [code/PostProcessing/JoinVerticesProcess.cpp:162-182]() handles the actual replacement of vertex data for `aiMesh` and `aiAnimMesh` types.

### Data Flow

```mermaid
graph TD
    A[aiScene] --> B{For each aiMesh in aiScene};
    B --> C{Initialize unique_vertices_map};
    C --> D{For each vertex V in aiMesh};
    D --> E[Create Vertex object from V];
    E --> F{Check if Vertex exists in unique_vertices_map};
    F -- No --> G[Add Vertex to map, assign new index];
    F -- Yes --> H[Use existing index];
    G --> D;
    H --> D;
    D --> I[Rebuild aiMesh vertex data using unique vertices];
    I --> J[Update aiFace indices to new vertex indices];
    J --> B;
    B --> K[Optimized aiScene with fewer vertices];
```
**Join Vertices Process Data Flow**
Sources: [code/PostProcessing/JoinVerticesProcess.cpp:48-56](), [code/PostProcessing/JoinVerticesProcess.cpp:103-142](), [code/PostProcessing/JoinVerticesProcess.cpp:145-160](), [code/PostProcessing/JoinVerticesProcess.cpp:162-182](), [include/assimp/Vertex.h:99-112]()

## OptimizeMeshes / OptimizeGraph

These steps are related to optimizing the mesh structure and the scene graph. `OptimizeMeshes` (not explicitly shown in provided code, but implied by the context of `OptimizeGraph`) typically involves combining meshes that share the same material and other properties, while `OptimizeGraph` focuses on simplifying the node hierarchy.

### OptimizeGraph

The `OptimizeGraphProcess` [code/PostProcessing/OptimizeGraph.cpp]() aims to reduce the number of nodes in the scene graph by merging nodes that do not contribute to the scene's structure or animation. This can simplify traversal and reduce overhead.

### Implementation Details

The `OptimizeGraphProcess` identifies nodes that can be safely removed or merged. This often includes:
*   Nodes with identity transformations.
*   Nodes that have only one child and no meshes or other properties attached.
*   Nodes that can be collapsed into their parent.

The process recursively traverses the scene graph, applying optimizations.

## PretransformVertices

The `PretransformVerticesProcess` transforms all vertices into world space, effectively baking the node transformations into the vertex data. This can simplify rendering by eliminating the need for per-node matrix multiplications.

### Implementation Details

The `PretransformVertices` class [code/PostProcessing/PretransformVertices.cpp:89-94]() processes the scene by:
1.  Iterating through all nodes in the scene graph.
2.  Calculating the accumulated transformation matrix for each node.
3.  Applying this transformation matrix to the vertices, normals, tangents, and bitangents of the meshes attached to that node.
4.  After transformation, the node hierarchy might be flattened or simplified, depending on configuration flags like `AI_CONFIG_PP_PTV_KEEP_HIERARCHY`.
5.  The `GetMeshVFormat` function [code/PostProcessing/PretransformVertices.cpp:59-73]() helps in identifying the vertex format of a mesh, which is used to group meshes with similar formats.
6.  The `CollectData` function [code/PostProcessing/PretransformVertices.cpp:144-164]() gathers and transforms vertex data for output meshes.

### Configuration Properties

The behavior of `PretransformVertices` can be configured using several properties [code/PostProcessing/PretransformVertices.cpp:104-114]():
*   `AI_CONFIG_PP_PTV_KEEP_HIERARCHY`: If set, the original node hierarchy is preserved, but all transformations are still applied to the vertices.
*   `AI_CONFIG_PP_PTV_NORMALIZE`: Normalizes the scene's bounding box to a unit cube.
*   `AI_CONFIG_PP_PTV_ADD_ROOT_TRANSFORMATION`: Adds a custom root transformation.
*   `AI_CONFIG_PP_PTV_ROOT_TRANSFORMATION`: Specifies the custom root transformation matrix.
*   `AI_CONFIG_EXPORT_POINT_CLOUDS`: Influences how point clouds are handled.

## SplitLargeMeshes

The `SplitLargeMeshesProcess` (implemented in `SplitLargeMeshes.cpp`) breaks down meshes that exceed a certain vertex or face count into smaller sub-meshes. This is useful for APIs or hardware that have limitations on the size of vertex buffers or index buffers.

### Implementation Details

This process iterates through all meshes and checks if their vertex or face count exceeds a configurable limit. If a mesh is too large, it is split into multiple smaller meshes. The splitting strategy aims to preserve material boundaries and other mesh properties as much as possible.

A related process, `SplitByBoneCountProcess` [code/PostProcessing/SplitByBoneCountProcess.cpp:46-57](), splits meshes if the number of bones influencing a single vertex or face exceeds a specified maximum (`mMaxBoneCount`). This is crucial for skeletal animation, where hardware often has limits on the number of bone influences per vertex. The `SplitMesh` function [code/PostProcessing/SplitByBoneCountProcess.cpp:136-164]() handles the actual splitting logic based on bone counts.

## ImproveCacheLocality

The `ImproveCacheLocalityProcess` (tested in `test/unit/utImproveCacheLocality.cpp`) reorders the vertices and faces of a mesh to improve spatial and temporal locality when accessing them. This can lead to better cache utilization by the GPU, resulting in faster rendering.

### Implementation Details

This process typically employs algorithms like Tom Forsyth's Linear-Speed Vertex Cache Optimization to reorder indices and vertices. The goal is to make sure that vertices accessed consecutively by the GPU are close to each other in memory.

## FindDegenerates

The `FindDegeneratesProcess` (not explicitly shown in provided code, but a common optimization step) identifies and removes degenerate primitives (e.g., triangles with zero area, lines with zero length). These primitives do not contribute to the visual representation of the model but can cause issues with rendering or physics calculations.

### Implementation Details

This process scans through the faces and vertices of each mesh. It checks for conditions that indicate a degenerate primitive, such as:
*   Triangles where all three vertices are collinear or identical.
*   Faces with duplicate indices.

Degenerate primitives are then removed from the mesh.

Sources:
*   [code/PostProcessing/JoinVerticesProcess.cpp:1-366]()
*   [code/PostProcessing/TriangulateProcess.cpp:1-507]()
*   [code/Common/ScenePreprocessor.cpp:1-287]()
*   [code/PostProcessing/SplitByBoneCountProcess.cpp:1-415]()
*   [code/PostProcessing/TextureTransform.cpp:1-546]()
*   [include/assimp/Vertex.h:1-298]()
*   [code/PostProcessing/PretransformVertices.cpp:1-690]()
*   [code/PostProcessing/MakeVerboseFormat.cpp:1-233]()
*   [code/PostProcessing/ComputeUVMappingProcess.cpp:1-450]()
*   [code/PostProcessing/RemoveRedundantMaterials.cpp:1-207]()
*   [code/Common/PolyTools.h:1-217]()
*   [code/PostProcessing/TextureTransform.h:1-201]()
*   [code/PostProcessing/OptimizeGraph.cpp]()
*   [code/PostProcessing/SplitLargeMeshes.cpp]()
*   [test/unit/utImproveCacheLocality.cpp]()

---

