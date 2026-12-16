<!-- source: DeepWiki mcp.deepwiki.com · repo zeux/meshoptimizer · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- CONTRIBUTING.md
- README.md
- gltf/package.json
- js/package.json
- src/meshoptimizer.h

</details>



## Purpose and Scope

Meshoptimizer is a high-performance mesh optimization library designed to improve the efficiency of 3D model rendering on GPUs. It provides algorithms to optimize mesh data for various stages of the GPU pipeline, as well as techniques to reduce mesh complexity and storage requirements. 

The library is designed with a "zero-dependency" philosophy, requiring only a C++98 compiler and no external libraries (not even the STL). This makes it highly portable across platforms, from modern desktop systems to legacy console toolchains.

For detailed information about specific components, please refer to their respective wiki pages:
- [Getting Started](#1.1) — Integration and the recommended optimization pipeline.
- [API Reference Overview](#1.2) — A structured guide to the `meshoptimizer.h` public interface.

Sources: [README.md:3-9](), [CMakeLists.txt:15](), [CONTRIBUTING.md:31-36]()

## Key Features

Meshoptimizer provides a comprehensive set of mesh optimization algorithms that address different aspects of GPU rendering efficiency:

- **Vertex Cache Optimization**: Reorders indices to maximize GPU post-transform cache utilization.
- **Vertex Fetch Optimization**: Reorders vertices to improve memory access patterns.
- **Overdraw Optimization**: Reorders triangles to minimize pixel shader invocations.
- **Mesh Simplification**: Reduces triangle count while preserving mesh appearance and topology.
- **Index Buffer Generation**: Generates efficient index buffers and remap tables.
- **Buffer Compression**: Specialized codecs for vertex and index data for smaller memory and disk footprint.
- **Meshlet Generation**: Partitions meshes into clusters (meshlets) for modern Task/Mesh shader pipelines.
- **Vertex Attribute Filtering**: Specialized encoding for normals, quaternions, and color data.
- **Shadow Indexing**: Creates specialized index buffers for depth-only rendering passes.

Sources: [src/meshoptimizer.h:62-130](), [README.md:5-9](), [js/package.json:2-5]()

## Architecture Overview

Meshoptimizer is structured as a collection of standalone C++ source files that implement specific optimization families. The public interface is defined in a single C-compatible header.

### System Mapping: Code Entities to Systems

The following diagram bridges the high-level optimization systems to the specific implementation files and public functions.

```mermaid
graph TD
    subgraph "Core Library (src/)"
        Remap["Remapping System
        (indexgenerator.cpp)
        meshopt_generateVertexRemap"]
        
        VCache["Vertex Cache System
        (vcacheoptimizer.cpp)
        meshopt_optimizeVertexCache"]
        
        VFetch["Vertex Fetch System
        (vfetchoptimizer.cpp)
        meshopt_optimizeVertexFetch"]
        
        Simplify["Simplification System
        (simplifier.cpp)
        meshopt_simplify"]
        
        Codec["Compression System
        (vertexcodec.cpp, indexcodec.cpp)
        meshopt_encodeVertexBuffer"]
        
        Cluster["Meshlet System
        (clusterizer.cpp)
        meshopt_buildMeshlets"]
    end
    
    subgraph "Tools & Integration"
        GltfPack["gltfpack (gltf/)
        gltfpack.cpp"]
        Demo["Demo App (demo/)
        main.cpp"]
        JS["JavaScript API (js/)
        meshopt_decoder.mjs"]
    end

    Remap --> VCache
    VCache --> VFetch
    VFetch --> Codec
    Simplify --> VCache
    
    Remap & VCache & VFetch & Simplify & Codec & Cluster --> GltfPack
    Remap & VCache & VFetch & Simplify & Codec & Cluster --> Demo
    Codec & Simplify & Cluster --> JS
```

Sources: [CMakeLists.txt:28-50](), [src/meshoptimizer.h:62-1000](), [js/package.json:31-50]()

## Recommended Optimization Pipeline

The library is designed to be used in a specific sequence to maximize the benefits of each stage without undoing previous optimizations.

```mermaid
flowchart LR
    Input["[Raw Mesh Data]"] --> Indexing["1. Indexing
    meshopt_generateVertexRemap"]
    Indexing --> Simplify["2. Optional: Simplify
    meshopt_simplify"]
    Simplify --> VCache["3. Vertex Cache
    meshopt_optimizeVertexCache"]
    VCache --> Overdraw["4. Overdraw
    meshopt_optimizeOverdraw"]
    Overdraw --> VFetch["5. Vertex Fetch
    meshopt_optimizeVertexFetch"]
    VFetch --> Compress["6. Optional: Compress
    meshopt_encodeVertexBuffer"]
    Compress --> Output["[Optimized Mesh]"]
```

1.  **Indexing**: Generates a remap table to remove redundant vertices based on binary equivalence.
2.  **Simplification**: Reduces the complexity of the mesh while maintaining visual fidelity.
3.  **Vertex Cache**: Reorders indices to minimize vertex shader invocations.
4.  **Overdraw**: Reorders triangles to reduce fragment shader cost.
5.  **Vertex Fetch**: Reorders the vertex buffer itself to match the index access order.
6.  **Compression**: Encodes the resulting data into a compact format for storage or transmission.

For details on implementing this pipeline, see [Getting Started](#1.1).

Sources: [README.md:35-46](), [src/meshoptimizer.h:62-130]()

## Core Components

### 1. Optimization and Remapping
The foundation of the library lies in `indexgenerator.cpp` and `vcacheoptimizer.cpp`. These files provide the logic for converting raw vertex data into optimized, indexed representations that are ready for the GPU.
For details, see [API Reference Overview](#1.2).

### 2. Mesh Simplification
The library provides two primary simplification paths in `simplifier.cpp`:
- **High-Quality**: `meshopt_simplify` uses edge collapses and quadric error metrics.
- **Sloppy**: `meshopt_simplifySloppy` provides aggressive simplification for far-away LODs by ignoring topology.

### 3. Buffer Compression and Filtering
Specialized codecs in `vertexcodec.cpp` and `indexcodec.cpp` provide high-speed compression. These are often paired with filters in `vertexfilter.cpp` (e.g., `meshopt_encodeFilterOct` for normals) to maximize compression ratios.

### 4. Meshlets and Clusters
For modern hardware, `clusterizer.cpp` provides `meshopt_buildMeshlets`, which breaks meshes into small clusters optimized for Mesh Shaders, including bounding volume computation for frustum and backface culling.

Sources: [src/meshoptimizer.h:317-409](), [src/meshoptimizer.h:410-491](), [src/meshoptimizer.h:512-650]()

## Platform Support and Integration

### Native C/C++
Meshoptimizer is distributed as a set of C++ source files and a single header. It can be integrated via CMake using `add_subdirectory` or by directly adding `src/*.cpp` to your build system.
Sources: [README.md:26-32](), [CMakeLists.txt:88-92]()

### JavaScript/WebAssembly
The library is available as a set of WebAssembly modules for use in browsers or Node.js. This includes decoders used by major engines like `three.js` and `Babylon.js`.
Sources: [js/package.json:1-54](), [README.md:204-217]()

### gltfpack Tool
A significant part of the project is `gltfpack`, a command-line utility that automates the entire optimization pipeline for glTF files, including texture compression via Basis Universal and WebP.
Sources: [gltf/package.json:1-28](), [CMakeLists.txt:126-176]()

## Version and Availability
The current version of meshoptimizer is **1.1**.
Sources: [src/meshoptimizer.h:15](), [CMakeLists.txt:15]()

---

