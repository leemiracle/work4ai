<!-- source: DeepWiki mcp.deepwiki.com · repo zeux/meshoptimizer · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- demo/tests.cpp
- gltf/gltfpack.cpp
- gltf/package.json
- js/package.json
- src/clusterizer.cpp
- src/meshletcodec.cpp
- src/meshoptimizer.h
- src/opacitymap.cpp
- src/simplifier.cpp
- src/spatialorder.cpp
- src/vertexcodec.cpp
- src/vertexfilter.cpp

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used throughout the `meshoptimizer` library. It covers GPU rendering concepts, internal algorithm names, data structures, and file/function references relevant to an onboarding engineer.

## Optimization Metrics

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **ACMR** | **Average Cache Miss Ratio**. The ratio of vertex shader invocations to the number of triangles. A lower value indicates better vertex cache utilization. | [src/meshoptimizer.h:185-185]() |
| **ATVR** | **Average Transformed Vertex Ratio**. The ratio of vertex shader invocations to the number of vertices. | [src/meshoptimizer.h:193-193]() |
| **Overdraw** | The average number of times a pixel is shaded. Optimized by reordering triangles to minimize pixel shader overhead. | [src/meshoptimizer.h:234-234]() |

**Sources:** [src/meshoptimizer.h:185-234]()

---

## Core Library Concepts

### Vertex Remapping
The process of identifying duplicate vertices based on binary equivalence and generating a "Remap Table". This table is used to consolidate vertex buffers and generate optimized index buffers.

*   **Canonical Vertex**: The first occurrence of a vertex in the buffer that all subsequent identical vertices point to after remapping.
*   **Wedge**: A set of vertices that share the same position but have different attributes (e.g., different normals or UVs).
*   **Shadow Index Buffer**: An index buffer optimized for position-only rendering (e.g., depth pre-pass or shadow maps), where all vertices with the same position are treated as identical.

**Key Functions:**
*   `meshopt_generateVertexRemap`: [src/meshoptimizer.h:62-62]()
*   `meshopt_remapVertexBuffer`: [src/meshoptimizer.h:96-96]()
*   `meshopt_generateShadowIndexBuffer`: [src/meshoptimizer.h:114-114]()

### Meshlets
Small, fixed-size sub-meshes designed for modern GPU "Mesh Shading" pipelines. Each meshlet contains a subset of vertices and indices that fit within hardware limits (e.g., 64 vertices and 124 triangles).

*   **Cluster**: Often used interchangeably with "meshlet" in the codebase, representing a spatially coherent group of triangles.
*   **Cone**: A bounding volume (position, axis, and angle) used for backface culling of an entire meshlet.

**Key Entities:**
*   `meshopt_Meshlet` struct: [src/meshoptimizer.h:351-357]()
*   `meshopt_buildMeshlets`: [src/meshoptimizer.h:373-373]()
*   `meshopt_computeMeshletBounds`: [src/meshoptimizer.h:436-436]()

**Sources:** [src/meshoptimizer.h:62-436](), [src/clusterizer.cpp:167-171]()

---

## Simplification Jargon

### Quadric Error Metric (QEM)
The mathematical foundation for the simplifier. It uses a 4x4 symmetric matrix to represent the sum of squared distances from a point to a set of planes (triangles) meeting at a vertex.

*   **Edge Collapse**: The fundamental operation of the simplifier where an edge `(u, v)` is replaced by a single vertex `w`, removing two triangles.
*   **Vertex Kind**: Classification of vertices that determines collapse constraints:
    *   `Kind_Manifold`: Standard interior vertex.
    *   `Kind_Border`: Vertex on the edge of an open mesh.
    *   `Kind_Seam`: Vertex on a texture or attribute seam.
    *   `Kind_Locked`: Vertex that cannot be moved or removed.

**Key Entities:**
*   `meshopt_simplify`: [src/meshoptimizer.h:276-276]()
*   `meshopt_simplifySloppy`: [src/meshoptimizer.h:314-314]()
*   `EdgeAdjacency`: Internal structure for tracking triangle connectivity. [src/simplifier.cpp:34-44]()

**Sources:** [src/meshoptimizer.h:276-314](), [src/simplifier.cpp:34-44]()

---

## Compression & Filtering

### Vertex Codec
The subsystem responsible for compressing vertex data. It uses a block-based approach with bit-packing and delta encoding.

*   **Byte Group**: A 16-byte chunk of vertex data processed as a unit, often using SIMD instructions. [src/vertexcodec.cpp:130-130]()
*   **ZigZag Encoding**: A method to map signed integers to unsigned integers (e.g., 0, -1, 1, -2, 2...) to make them more efficient for varint encoding. [src/vertexcodec.cpp:155-164]()

### Filters
Specialized transformations applied to vertex attributes before compression to improve ratios.

*   **Octahedral Encoding**: Compresses 3D unit vectors (normals/tangents) into 2D coordinates. [src/vertexfilter.cpp:78-108]()
*   **Exp Filter**: A shared-exponent encoding for floating-point data. [src/vertexfilter.cpp:150-172]()

**Sources:** [src/vertexcodec.cpp:130-164](), [src/vertexfilter.cpp:78-172]()

---

## Code Entity Space Mapping

The following diagrams map natural language concepts to specific code entities and file locations.

### Simplification Data Flow
Title: Simplification Implementation Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Collapse["Edge Collapse"]
        Topology["Mesh Connectivity"]
        Error["Error Metric"]
    end

    subgraph "Code Entity Space"
        Collapse --> F1["meshopt_simplify (src/meshoptimizer.h)"]
        Topology --> S1["EdgeAdjacency (src/simplifier.cpp)"]
        Error --> S2["Quadric (src/simplifier.cpp)"]
        F1 --> S3["collapseEdge (src/simplifier.cpp)"]
    end
```
**Sources:** [src/meshoptimizer.h:276-276](), [src/simplifier.cpp:34-44]()

### Meshlet Generation Pipeline
Title: Meshlet System Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Partition["Triangle Partitioning"]
        Culling["Backface Culling Data"]
        Storage["Meshlet Storage"]
    end

    subgraph "Code Entity Space"
        Partition --> F2["meshopt_buildMeshlets (src/clusterizer.cpp)"]
        Culling --> F3["meshopt_computeMeshletBounds (src/clusterizer.cpp)"]
        Storage --> S4["meshopt_Meshlet (src/meshoptimizer.h)"]
        F2 --> S5["TriangleAdjacency2 (src/clusterizer.cpp)"]
    end
```
**Sources:** [src/meshoptimizer.h:351-436](), [src/clusterizer.cpp:33-38]()

---

## Tooling and Integration

*   **gltfpack**: A command-line tool that consumes glTF files and applies the full optimization pipeline, including compression via `EXT_meshopt_compression`. [gltf/gltfpack.cpp:1-24]()
*   **WASM/JS Modules**: The library is compiled to WebAssembly for browser use. Key modules include `MeshoptDecoder`, `MeshoptEncoder`, and `MeshoptSimplifier`. [js/package.json:31-50]()
*   **SIMD Dispatch**: The library uses a dispatch mechanism to select the fastest available instruction set (SSE, NEON, AVX, or WASM SIMD) at runtime. [src/vertexfilter.cpp:217-241]()

**Sources:** [gltf/gltfpack.cpp:1-24](), [js/package.json:31-50](), [src/vertexfilter.cpp:217-241]()