<!-- source: DeepWiki mcp.deepwiki.com · repo zeux/meshoptimizer · page 2 Core Mesh Optimization Library · fetched 2026-11-12 -->

# Core Mesh Optimization Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .clang-format
- extern/.clang-format
- src/allocator.cpp
- src/indexgenerator.cpp
- src/meshoptimizer.h
- src/overdrawoptimizer.cpp
- src/stripifier.cpp
- src/vcacheoptimizer.cpp
- src/vfetchoptimizer.cpp

</details>



The Core Mesh Optimization Library is the foundation of the meshoptimizer project, providing fundamental algorithms for optimizing triangle meshes to improve rendering performance on GPUs. This page covers the core optimization algorithms, data structures, and APIs that form the essential functionality of the library.

## Library Overview and Purpose

The Core Mesh Optimization Library focuses on maximizing GPU rendering efficiency by reorganizing geometry data without changing its visual appearance.

1.  **Reorganizing geometry data** to improve GPU cache utilization.
2.  **Minimizing overdraw** to reduce pixel shader invocations.
3.  **Optimizing memory access patterns** for vertex fetching.
4.  **Providing tools** for efficient geometry indexing and vertex deduplication.
5.  **Generating meshlets** for modern GPU architectures.

```mermaid
graph LR
    subgraph "Core Mesh Optimization Pipeline"
        [InputMesh] --> [IndexGen]
        [IndexGen] -- "meshopt_generateVertexRemap" --> [VCache]
        [VCache] -- "meshopt_optimizeVertexCache" --> [Overdraw]
        [Overdraw] -- "meshopt_optimizeOverdraw" --> [VFetch]
        [VFetch] -- "meshopt_optimizeVertexFetch" --> [OutputMesh]
    end

    subgraph "Code Entities"
        [IndexGen]:::code
        [VCache]:::code
        [Overdraw]:::code
        [VFetch]:::code
    end

    classDef code font-family:monospace
```
Sources: [src/meshoptimizer.h:42-125](), [src/indexgenerator.cpp:228-262](), [src/vcacheoptimizer.cpp:169-233](), [src/overdrawoptimizer.cpp:190-210](), [src/vfetchoptimizer.cpp:29-71]()

## Core API Structure

The library provides a C API with C++ wrappers. All public functions use the `MESHOPTIMIZER_API` prefix and follow the naming convention `meshopt_*`. The API is designed to work with raw memory buffers to maximize compatibility and performance. It also includes a custom allocator hook system.

```mermaid
classDiagram
    class meshopt_Stream {
        +const void* data
        +size_t size
        +size_t stride
    }
    
    class meshopt_Allocator {
        +allocate(size_t)
        +deallocate(void*)
    }

    meshopt_Stream --* meshopt_generateVertexRemapMulti
    meshopt_Allocator --* meshopt_setAllocator
```
Sources: [src/meshoptimizer.h:46-51](), [src/allocator.cpp:14-21]()

## Index Generation and Vertex Deduplication

Mesh optimization begins with proper indexing. The library provides tools to identify duplicate vertices and generate optimal index buffers. This is often the first step in the pipeline to ensure subsequent stages work on a clean, manifold-friendly representation.

For details, see [Index Generation and Remapping](#2.4).

### Key Functions
- `meshopt_generateVertexRemap`: Creates a remap table by identifying binary-equivalent vertices [src/meshoptimizer.h:62-62]().
- `meshopt_remapVertexBuffer`: Applies a remap table to vertex data [src/meshoptimizer.h:96-96]().
- `meshopt_remapIndexBuffer`: Applies a remap table to index data [src/meshoptimizer.h:104-104]().

Sources: [src/indexgenerator.cpp:228-262](), [src/meshoptimizer.h:54-104]()

## Vertex Cache Optimization

Vertex cache optimization reorders indices to improve GPU post-transform cache utilization. This reduces the number of times a vertex shader must run for the same vertex shared by multiple triangles.

For details, see [Vertex Cache Optimization](#2.1).

### Key Functions
- `meshopt_optimizeVertexCache`: The primary algorithm for reordering indices [src/meshoptimizer.h:179-179]().
- `meshopt_optimizeVertexCacheFifo`: Optimized for hardware with FIFO caches [src/meshoptimizer.h:188-188]().

The internal scoring system uses `VertexScoreTable` to weigh the benefit of keeping vertices in the cache versus their "live" triangle count [src/vcacheoptimizer.cpp:16-26]().

Sources: [src/vcacheoptimizer.cpp:169-233](), [src/meshoptimizer.h:170-196]()

## Overdraw Optimization

Overdraw optimization reorders triangles to minimize pixel shader invocations. It attempts to sort triangles such that front-to-back order is generally maintained from multiple viewpoints, while trying not to destroy the vertex cache locality gained in the previous step.

For details, see [Overdraw Optimization](#2.3).

### Key Functions
- `meshopt_optimizeOverdraw`: Reorders triangles based on a provided threshold [src/meshoptimizer.h:207-207]().

Sources: [src/overdrawoptimizer.cpp:190-210](), [src/meshoptimizer.h:198-208]()

## Vertex Fetch Optimization

Vertex fetch optimization reorders the vertex buffer itself to match the order in which vertices are referenced by the index buffer. This improves the locality of memory access during the GPU's vertex fetch stage.

For details, see [Vertex Fetch Optimization](#2.2).

### Key Functions
- `meshopt_optimizeVertexFetch`: Reorders vertices and updates the index buffer in-place or to a new destination [src/vfetchoptimizer.cpp:29-29]().
- `meshopt_optimizeVertexFetchRemap`: Generates a remap table specifically for fetch optimization [src/vfetchoptimizer.cpp:7-7]().

Sources: [src/vfetchoptimizer.cpp:1-71](), [src/meshoptimizer.h:210-229]()

## Meshlet Generation

For modern GPU architectures supporting Task and Mesh Shaders, the library provides a clusterizer to break large meshes into "meshlets"—small sub-meshes with limited vertex and triangle counts.

For details, see [Meshlet Generation](#2.5).

### Key Functions
- `meshopt_buildMeshlets`: Splits a mesh into optimized clusters [src/meshoptimizer.h:673-673]().
- `meshopt_computeMeshletBounds`: Computes bounding information (cones/spheres) for cluster culling [src/meshoptimizer.h:716-716]().

Sources: [src/meshoptimizer.h:664-720]()

## Shadow Indexing and Specialized Topologies

The library supports generating specialized index buffers for specific rendering passes or hardware features.

- **Shadow Indexing**: Generates an index buffer where vertices are considered equal if their *positions* match, regardless of other attributes like normals or UVs. This is ideal for Z-prepasses and shadow maps [src/meshoptimizer.h:106-125]().
- **Triangle Strips**: `meshopt_stripify` converts triangle lists into strips to reduce index buffer size [src/stripifier.cpp:52-52]().
- **Adjacency**: `meshopt_generateAdjacencyIndexBuffer` creates buffers for geometry shaders requiring neighbor information [src/meshoptimizer.h:134-134]().

Sources: [src/stripifier.cpp:52-242](), [src/meshoptimizer.h:106-167]()

## Opacity Micromaps and Tangent Space

Advanced utilities for ray tracing and shading are provided in specialized modules.

For details, see [Opacity Micromaps and Tangent Space](#2.6).

- **Opacity Micromaps (OMM)**: Tools for generating micromaps to accelerate alpha-testing in ray tracing [src/meshoptimizer.h:1115-1150]().
- **Tangent Space**: `meshopt_generateTangents` provides a high-performance utility for generating Mikktspace-compatible tangents [src/meshoptimizer.h:1088-1088]().

Sources: [src/meshoptimizer.h:1080-1150]()

---

