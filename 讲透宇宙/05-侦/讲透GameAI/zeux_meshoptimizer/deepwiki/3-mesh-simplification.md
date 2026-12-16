<!-- source: DeepWiki mcp.deepwiki.com · repo zeux/meshoptimizer · page 3 Mesh Simplification · fetched 2026-11-12 -->

# Mesh Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- demo/nanite.cpp
- src/meshoptimizer.h
- src/partition.cpp
- src/simplifier.cpp
- tools/clusterfuzz.cpp

</details>



## Purpose and Scope

The Mesh Simplification system in `meshoptimizer` provides algorithms to reduce the number of triangles in 3D meshes while preserving their visual appearance. This is a critical component for level-of-detail (LOD) systems, reducing rendering and transmission costs.

Unlike the core optimization techniques (see [Vertex Cache Optimization](#2.1)), simplification deliberately modifies mesh geometry to reduce complexity within controlled error bounds.

Sources: [src/meshoptimizer.h:320-322](), [src/simplifier.cpp:23-30]()

## Simplification Approaches

The library offers several distinct approaches to simplification, ranging from high-fidelity edge-collapse algorithms to structure-agnostic "sloppy" methods and hierarchical cluster-based systems.

### 1. High-Quality Quadric Simplification
The primary simplifier uses iterative edge collapses guided by **Quadric Error Metrics (QEM)**. It is designed to preserve mesh topology and attribute seams (UVs, normals).
*   **Standard:** `meshopt_simplify` [src/meshoptimizer.h:345]()
*   **Attribute-Aware:** `meshopt_simplifyWithAttributes` [src/meshoptimizer.h:383]()
*   **For details, see [Quadric Error Metric Simplification](#3.1).**

### 2. Sloppy Simplification
`meshopt_simplifySloppy` is a structure-agnostic simplifier that does not preserve topology. It is significantly faster (5-6x) than the regular simplifier and is ideal for generating very low-detail LODs where the mesh may become manifold-discontinuous or change genus.
*   **Function:** `meshopt_simplifySloppy` [src/meshoptimizer.h:414]()

### 3. Point Cloud Simplification
For data without connectivity (indices), `meshopt_simplifyPoints` reduces the number of points in a point cloud while maintaining the overall shape.
*   **Function:** `meshopt_simplifyPoints` [src/meshoptimizer.h:436]()

### 4. Cluster LOD (Nanite-like) System
A hierarchical system that partitions the mesh into clusters, simplifies them, and builds a Directed Acyclic Graph (DAG) for seamless runtime LOD transitions.
*   **Core Logic:** `meshopt_partitionClusters` [src/partition.cpp:535]() and `clusterlod.h`.
*   **For details, see [Nanite-like LOD System](#3.2).**

## System Architecture

The following diagram maps the high-level simplification concepts to the specific code entities and files that implement them.

### Mapping Concepts to Code Entities
```mermaid
graph TD
    subgraph "Public API (meshoptimizer.h)"
        API_REG["meshopt_simplify"]
        API_ATTR["meshopt_simplifyWithAttributes"]
        API_SLOPPY["meshopt_simplifySloppy"]
        API_PART["meshopt_partitionClusters"]
    end

    subgraph "Core Implementation (simplifier.cpp)"
        COLLAPSE["Edge Collapse Loop"]
        QUADRICS["Quadric Error Math"]
        CLASSIFY["Vertex Classification"]
    end

    subgraph "Hierarchical LOD (clusterlod.h / partition.cpp)"
        DAG["clodBuild (DAG Construction)"]
        PARTITION["meshopt_partitionClusters"]
    end

    API_REG --> COLLAPSE
    API_ATTR --> COLLAPSE
    COLLAPSE --> QUADRICS
    COLLAPSE --> CLASSIFY
    
    API_PART --> PARTITION
    PARTITION --> DAG
```
Sources: [src/meshoptimizer.h:345-436](), [src/simplifier.cpp:971-1103](), [src/partition.cpp:535-560]()

## Simplification Pipeline

The simplification process is iterative. It classifies the mesh structure, calculates the cost of removing details, and performs collapses until a target triangle count or error threshold is met.

### The Iterative Collapse Loop
```mermaid
flowchart TD
    start["Input: Indices & Vertices"] --> classify["Classify Vertices (Kind_Manifold, Kind_Border, etc.)"]
    classify --> adjacency["Build Edge Adjacency"]
    adjacency --> initial_q["Compute Initial Quadrics"]
    
    subgraph Loop ["Iterative Loop"]
        pick["Pick Best Edge Collapse"]
        valid["Check for Triangle Flips"]
        perform["Execute Collapse & Update Adjacency"]
    end
    
    initial_q --> Loop
    Loop --> target{"Target Reached?"}
    target -- No --> Loop
    target -- Yes --> finish["Output: Simplified Index Buffer"]
```
Sources: [src/simplifier.cpp:1115-1250](), [src/simplifier.cpp:289-311]()

## Key Data Structures

The simplifier relies on internal structures to track mesh connectivity and geometric error during the collapse process.

| Structure | File | Purpose |
| :--- | :--- | :--- |
| `EdgeAdjacency` | [src/simplifier.cpp:34]() | Maps vertices to the edges/triangles they belong to. |
| `Quadric` | [src/simplifier.cpp:548]() | Symmetric 4x4 matrix representing the distance to a set of planes. |
| `clodConfig` | [demo/clusterlod.h:46]() | Configuration for the hierarchical cluster-based simplifier. |
| `clodBounds` | [demo/clusterlod.h:25]() | Stores bounding sphere and error for a cluster group. |

Sources: [src/simplifier.cpp:34-548](), [demo/clusterlod.h:25-46]()

## Integration and Performance

Simplification is typically the first step in a production optimization pipeline, followed by re-indexing and cache optimization.

*   **Performance:** Regular simplification processes ~3M triangles/sec, while sloppy simplification reaches ~20M triangles/sec on modern desktop CPUs.
*   **Error Metrics:** The library returns a `result_error` [src/meshoptimizer.h:352](), which is the maximum deviation from the original mesh (normalized to the mesh bounding box). This value is essential for runtime LOD switching logic.

Sources: [src/meshoptimizer.h:352](), [demo/nanite.cpp:27-32]()

## Child Pages

For deep technical dives into the algorithms and hierarchical systems, refer to the following:

*   **[Quadric Error Metric Simplification](#3.1):** Detailed mechanics of `meshopt_simplify`, vertex classification (Manifold, Border, Seam, Locked), and attribute weighting.
*   **[Nanite-like LOD System](#3.2):** Explanation of the cluster-based DAG hierarchy, cluster partitioning, and the `clusterlod.h` implementation.

---

