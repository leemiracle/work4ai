# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Makefile
- README.md
- demo/main.cpp
- gltf/package.json
- js/package.json

</details>



This page explains how to integrate the `meshoptimizer` library into your project and implement the recommended mesh optimization pipeline. `meshoptimizer` is designed to be lightweight, cross-platform, and easy to embed into existing rendering engines or asset processing tools.

## Integration Methods

The library consists of a single C-compatible header [src/meshoptimizer.h:1-1222]() and a collection of C++ source files. It does not require any external dependencies for its core functionality.

### 1. CMake Integration
The recommended way to integrate the library is via CMake. You can include it as a subdirectory or find it if it is installed on the system [CMakeLists.txt:1-22]().

**Available CMake Options:**
| Option | Description | Default |
| :--- | :--- | :--- |
| `MESHOPT_BUILD_DEMO` | Builds the demo application (`meshoptdemo`) [CMakeLists.txt:119-124]() | `OFF` |
| `MESHOPT_BUILD_GLTFPACK` | Builds the `gltfpack` command-line tool [CMakeLists.txt:126-176]() | `OFF` |
| `MESHOPT_BUILD_SHARED_LIBS` | Builds a shared library instead of static [CMakeLists.txt:88-92]() | `OFF` |
| `MESHOPT_WERROR` | Treats all compiler warnings as errors [CMakeLists.txt:80-86]() | `OFF` |

### 2. Direct Source Inclusion
You can add all files in `src/*.cpp` directly to your project's build system [README.md:27-32](). The library is written in C++ but provides a C interface, allowing it to be used in C, C++, or other languages via FFI [README.md:7-8]().

### 3. Build Options and SIMD
The library supports several SIMD instruction sets to accelerate vertex filtering and decoding. These are usually detected automatically, but can be forced via compiler flags in the `Makefile` or `CMakeLists.txt`:
* **AVX2/AVX512**: Enabled via `-mavx` or `-mavx512vl` [Makefile:92-98]().
* **WASM SIMD**: Enabled via `-msimd128` for WebAssembly targets [Makefile:175-177]().
* **Scalar Fallback**: Can be forced with `DMESHOPTIMIZER_NO_SIMD` [Makefile:100-102]().

**Sources:** [README.md:25-35](), [CMakeLists.txt:15-22](), [Makefile:83-102]()

---

## Recommended Optimization Pipeline

To achieve maximum rendering efficiency on modern GPUs, meshes should be processed in a specific sequence. Each step optimizes for a different part of the GPU pipeline.

### Pipeline Flowchart
The following diagram illustrates the data flow from a raw, unindexed mesh to a fully optimized set of buffers.

**Mesh Optimization Sequence**
```mermaid
graph TD
    subgraph "Phase 1: Indexing"
        A["Unindexed Vertices"] --> B["meshopt_generateVertexRemap"]
        B --> C["meshopt_remapIndexBuffer"]
        B --> D["meshopt_remapVertexBuffer"]
    end

    subgraph "Phase 2: GPU Cache & Overdraw"
        C --> E["meshopt_optimizeVertexCache"]
        E --> F["meshopt_optimizeOverdraw"]
    end

    subgraph "Phase 3: Memory Access"
        F --> G["meshopt_optimizeVertexFetch"]
        D --> G
    end

    subgraph "Phase 4: Storage"
        G --> H["meshopt_encodeVertexBuffer"]
        F --> I["meshopt_encodeIndexBuffer"]
    end

    style A stroke-dasharray: 5 5
    style H stroke-width:2px
    style I stroke-width:2px
```
**Sources:** [README.md:36-46](), [demo/main.cpp:134-143]()

### 1. Indexing and Remapping
Most algorithms require an index buffer. If your data is unindexed, you must first generate a remap table to deduplicate vertices based on binary equivalence [README.md:47-63]().

* **Function**: `meshopt_generateVertexRemap` [src/meshoptimizer.h:129-130]()
* **Purpose**: Identifies redundant vertices and produces a mapping for `meshopt_remapIndexBuffer` and `meshopt_remapVertexBuffer` [src/meshoptimizer.h:145-151]().

### 2. Vertex Cache Optimization
Reorders indices to increase the "locality" of vertex access, maximizing the hit rate of the GPU's post-transform vertex cache [README.md:87-95]().

* **Function**: `meshopt_optimizeVertexCache` [src/meshoptimizer.h:210-211]()
* **Result**: Reduced number of vertex shader invocations.

### 3. Overdraw Optimization
Reorders triangles to minimize the number of pixels shaded, by attempting to render front-to-back while maintaining some vertex cache locality [README.md:104-112]().

* **Function**: `meshopt_optimizeOverdraw` [src/meshoptimizer.h:245-246]()
* **Note**: Requires vertex positions to perform basic software rasterization [src/rasterizer.cpp:8-15]().

### 4. Vertex Fetch Optimization
Reorders the vertex buffer itself so that vertices are stored in the order they are accessed by the index buffer [README.md:120-128]().

* **Function**: `meshopt_optimizeVertexFetch` [src/meshoptimizer.h:265-266]()
* **Result**: Improved memory bandwidth utilization and cache hits in the GPU's vertex fetch stage.

**Sources:** [README.md:47-128](), [src/meshoptimizer.h:125-270]()

---

## Reference Implementation: The Demo App

The `demo/main.cpp` file provides a complete reference for loading an OBJ file, applying the optimization pipeline, and validating the results.

### Code-to-System Mapping
This diagram maps the logical optimization steps to the specific function calls and data structures used in the demo application.

**Demo Application Logic**
```mermaid
graph LR
    subgraph "Data Structures"
        M["struct Mesh"] -- "contains" --> V["std::vector&lt;Vertex&gt;"]
        M -- "contains" --> I["std::vector&lt;unsigned int&gt;"]
    end

    subgraph "Implementation Site: demo/main.cpp"
        LOAD["fast_obj_read"] --> GEN["meshopt_generateVertexRemap"]
        GEN --> REMAP_I["meshopt_remapIndexBuffer"]
        GEN --> REMAP_V["meshopt_remapVertexBuffer"]
        
        REMAP_I --> VCACHE["meshopt_optimizeVertexCache"]
        VCACHE --> VFETCH["meshopt_optimizeVertexFetch"]
    end

    V -.-> GEN
    I -.-> VCACHE
```

### Key Components in `demo/main.cpp`:
* **Mesh Loading**: Uses `fast_obj_read` to parse raw OBJ data [demo/main.cpp:70]().
* **Triangulation**: Polygons are triangulated on-the-fly during the initial vertex pass [demo/main.cpp:110-115]().
* **Pipeline Execution**:
    1. Generates remap table: `meshopt_generateVertexRemap` [demo/main.cpp:136]().
    2. Applies remap: `meshopt_remapIndexBuffer` and `meshopt_remapVertexBuffer` [demo/main.cpp:139-142]().
    3. (In the full demo loop) Executes `meshopt_optimizeVertexCache` and `meshopt_optimizeVertexFetch`.

**Sources:** [demo/main.cpp:49-60](), [demo/main.cpp:68-145]()

---

# Page: API Reference Overview

# API Reference Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- gltf/package.json
- js/package.json
- src/meshoptimizer.h

</details>



This page provides a structured overview of the public C/C++ API exposed by `meshoptimizer`. The library is designed as a suite of standalone algorithms that can be used independently or as part of a cohesive optimization pipeline. All core functionality is contained within `src/meshoptimizer.h`.

## Library Infrastructure

The library uses a C-compatible interface to ensure broad compatibility and ease of FFI integration [src/meshoptimizer.h:37-40]().

### Versioning and Configuration
- **Version Macro**: `MESHOPTIMIZER_VERSION` (e.g., `1010` for 1.1) allows for compile-time version checks [src/meshoptimizer.h:14-15]().
- **API Macros**: `MESHOPTIMIZER_API` and `MESHOPTIMIZER_EXPERIMENTAL` control symbol visibility and denote stability [src/meshoptimizer.h:18-34]().
- **Memory Management**: The library allows overriding default allocation behavior via `meshopt_setAllocator` [src/meshoptimizer.h:1115-1116]().

### Core Data Structures
The API primarily operates on raw buffers (`void*` or `unsigned int*`), but defines specific structures for complex inputs:

| Structure | Purpose |
| :--- | :--- |
| `meshopt_Stream` | Defines a vertex attribute stream with `data`, `size`, and `stride` [src/meshoptimizer.h:46-51](). |
| `meshopt_Meshlet` | Represents a meshlet with offsets/counts for vertices and triangles [src/meshoptimizer.h:495-502](). |
| `meshopt_Bounds` | Stores bounding volume data (center, radius, cone parameters) [src/meshoptimizer.h:553-562](). |

### API Organization
The following diagram maps the high-level functional groups to their primary C API entry points.

**API Entity Map**
```mermaid
graph TD
    subgraph "Indexing & Remapping"
        R1["meshopt_generateVertexRemap"]
        R2["meshopt_remapVertexBuffer"]
        R3["meshopt_remapIndexBuffer"]
        R4["meshopt_generateShadowIndexBuffer"]
    end

    subgraph "Optimization"
        O1["meshopt_optimizeVertexCache"]
        O2["meshopt_optimizeVertexFetch"]
        O3["meshopt_optimizeOverdraw"]
    end

    subgraph "Simplification"
        S1["meshopt_simplify"]
        S2["meshopt_simplifySloppy"]
        S3["meshopt_simplifyWithAttributes"]
    end

    subgraph "Compression & Filters"
        C1["meshopt_encodeVertexBuffer"]
        C2["meshopt_decodeVertexBuffer"]
        F1["meshopt_encodeFilterOct"]
        F2["meshopt_encodeFilterExp"]
    end

    subgraph "Modern GPU (Meshlets)"
        M1["meshopt_buildMeshlets"]
        M2["meshopt_computeMeshletBounds"]
    end

    R1 -.-> R2
    R1 -.-> R3
    O1 --> O2
    O2 --> C1
```
**Sources**: [src/meshoptimizer.h:62-1116]()

---

## Function Families

### 1. Indexing and Remapping
These functions are the entry point for most pipelines. They convert raw vertex data into a deduplicated, indexed format.
- **Deduplication**: `meshopt_generateVertexRemap` identifies binary-equivalent vertices to create a remap table [src/meshoptimizer.h:62]().
- **Custom Logic**: `meshopt_generateVertexRemapCustom` allows user-defined equality logic (e.g., floating-point epsilon) [src/meshoptimizer.h:88]().
- **Shadow Buffers**: `meshopt_generateShadowIndexBuffer` creates indices optimized for position-only passes [src/meshoptimizer.h:114]().

### 2. Rendering Optimization
Algorithms designed to improve GPU throughput by reordering data.
- **Vertex Cache**: `meshopt_optimizeVertexCache` reorders indices to minimize post-transform cache misses [src/meshoptimizer.h:145]().
- **Overdraw**: `meshopt_optimizeOverdraw` reorders triangles to reduce pixel shader cost [src/meshoptimizer.h:193]().
- **Vertex Fetch**: `meshopt_optimizeVertexFetch` reorders vertices to match the order they are accessed by the index buffer, improving memory locality [src/meshoptimizer.h:218]().

### 3. Mesh Simplification
Reduces triangle count while preserving visual fidelity.
- **Standard**: `meshopt_simplify` uses quadric error metrics to collapse edges [src/meshoptimizer.h:320]().
- **Attribute-Aware**: `meshopt_simplifyWithAttributes` considers UVs and normals during simplification [src/meshoptimizer.h:352]().
- **Sloppy**: `meshopt_simplifySloppy` is a faster, topology-agnostic simplifier for distant LODs [src/meshoptimizer.h:383]().

### 4. Buffer Compression
Specialized codecs for reducing the storage size of mesh data.
- **Vertex Encoding**: `meshopt_encodeVertexBuffer` uses bit-packing and delta-encoding [src/meshoptimizer.h:743]().
- **Index Encoding**: `meshopt_encodeIndexBuffer` uses a high-compression edge-FIFO algorithm [src/meshoptimizer.h:795]().
- **Filters**: Specialized transforms like `meshopt_encodeFilterOct` (for normals) or `meshopt_encodeFilterExp` (for floating point) prepare data for better compression [src/meshoptimizer.h:885-920]().

### 5. Meshlets
Functions for modern hardware pipelines (Task/Mesh Shaders).
- **Clustering**: `meshopt_buildMeshlets` partitions a mesh into small, coherent clusters [src/meshoptimizer.h:512]().
- **Culling**: `meshopt_computeMeshletBounds` calculates bounding spheres and cones for backface and frustum culling [src/meshoptimizer.h:569]().

---

## Data Flow Architecture

The library follows a "buffer-in, buffer-out" philosophy. The following diagram illustrates how data flows through the typical optimization pipeline using specific API entities.

**Data Flow Pipeline**
```mermaid
flowchart LR
    Raw["Raw Vertex Data"] --> Remap["meshopt_generateVertexRemap"]
    Remap --> RI["meshopt_remapIndexBuffer"]
    Remap --> RV["meshopt_remapVertexBuffer"]
    
    RI --> VCache["meshopt_optimizeVertexCache"]
    VCache --> Overdraw["meshopt_optimizeOverdraw"]
    
    Overdraw --> VFetch["meshopt_optimizeVertexFetch"]
    RV --> VFetch
    
    VFetch --> Simplify["meshopt_simplify"]
    Simplify --> Encode["meshopt_encodeVertexBuffer"]
```
**Sources**: [README.md:38-46](), [src/meshoptimizer.h:62-743]()

## Integration and Compatibility

### C++ Templates
While the API is C-based, `meshoptimizer.h` provides C++ template wrappers for convenience. These allow passing index buffers of any integer type (`uint16_t`, `uint32_t`) directly to functions like `meshopt_optimizeVertexCache` without explicit casting [src/meshoptimizer.h:1130-1145]().

### JavaScript / WebAssembly
The library is also exposed via WebAssembly. The exports are categorized into modules corresponding to the C API families:
- `MeshoptDecoder`: Decoding and filtering [js/package.json:35-38]().
- `MeshoptEncoder`: Optimization and encoding [js/package.json:31-34]().
- `MeshoptSimplifier`: Simplification algorithms [js/package.json:39-42]().

**Sources**: [src/meshoptimizer.h:1-1150](), [README.md:27-36](), [js/package.json:26-54]()

---

# Page: Core Mesh Optimization Library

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

# Page: Vertex Cache Optimization

# Vertex Cache Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/main.cpp
- src/meshoptimizer.h
- src/overdrawoptimizer.cpp
- src/vcacheoptimizer.cpp
- src/vfetchoptimizer.cpp

</details>



## Purpose and Scope

Vertex Cache Optimization is a core optimization technique in the meshoptimizer library that reorders mesh indices to minimize the number of vertex shader invocations by improving GPU post-transform cache utilization. This optimization is typically the first step in the mesh optimization pipeline and provides significant performance benefits for real-time rendering.

For information about optimizing vertex memory access patterns after cache optimization, see Vertex Fetch Optimization. For minimizing pixel overdraw, see Overdraw Optimization.

Sources: [src/vcacheoptimizer.cpp:1-13](), [src/meshoptimizer.h:176-197]()

## Concept and Background

Modern GPUs process vertices using a cache that stores recently processed vertices to avoid redundant transformations when the same vertex is referenced by multiple triangles. When a vertex is not in the cache (a cache miss), the GPU must perform a full vertex shader computation, which is expensive.

Vertex Cache Optimization reorders triangle indices to maximize the likelihood that vertices will already be in the cache when needed, reducing the number of vertex shader invocations and improving rendering performance.

The implementation is based on two key research papers:
- Tom Forsyth. "Linear-Speed Vertex Cache Optimisation" (2006) [src/vcacheoptimizer.cpp:8-8]()
- Pedro Sander, Diego Nehab and Joshua Barczak. "Fast Triangle Reordering for Vertex Locality and Reduced Overdraw" (2007) [src/vcacheoptimizer.cpp:9-9]()

Sources: [src/vcacheoptimizer.cpp:7-9]()

## Algorithm Fundamentals

The primary algorithm implemented in `meshopt_optimizeVertexCache` uses a scoring system to greedily select triangles that are likely to reside in the vertex cache.

### Data Flow and Code Entities

The following diagram bridges the high-level optimization process to the specific internal functions and structures used in `vcacheoptimizer.cpp`.

```mermaid
flowchart TD
    subgraph "vcacheoptimizer.cpp"
        Input["Input Indices"] --> Adj["buildTriangleAdjacency()"]
        Adj --> Init["Initialize vertex_scores & triangle_scores"]
        Init --> Loop["Main Selection Loop"]
        
        subgraph "Scoring Logic"
            Loop --> VScore["vertexScore()"]
            VScore --> Table["VertexScoreTable (kVertexScoreTable)"]
        end
        
        Loop --> Emit["Emit Triangle to Destination"]
        Emit --> Update["Update live_triangles & cache_timestamps"]
        Update --> Loop
        
        Loop --> Finish["Optimized Index Buffer"]
    end
```

Sources: [src/vcacheoptimizer.cpp:41-88](), [src/vcacheoptimizer.cpp:144-151](), [src/vcacheoptimizer.cpp:169-343]()

### Vertex Scoring

The algorithm uses a scoring system to prioritize vertices based on two main factors:
1. **Cache position**: How recently the vertex was used (higher score for more recent usage).
2. **Vertex valence**: How many triangles still reference this vertex (higher score for vertices with few remaining "live" triangles).

The scoring tables are carefully tuned for different scenarios:

```mermaid
graph TD
    subgraph "Scoring Calculation (vertexScore function)"
        Score["Vertex Score"]
        
        subgraph "Cache Component"
            CachePos["cache_position"] --> |"table->cache[1 + pos]"| CacheScore["Cache Score"]
        end
        
        subgraph "Valence Component"
            Live["live_triangles"] --> |"table->live[clamped_valence]"| ValenceScore["Valence Score"]
        end
        
        CacheScore --> Score
        ValenceScore --> Score
    end
```

Sources: [src/vcacheoptimizer.cpp:13-32](), [src/vcacheoptimizer.cpp:144-151]()

## Implementation Details

### Scoring Tables

The library includes two different scoring tables defined in `vcacheoptimizer.cpp`:

1.  **Standard Cache Optimization** (`kVertexScoreTable`): Tuned to minimize the Average Cache Miss Ratio (ACMR) for typical GPU cache profiles like NVIDIA and AMD. [src/vcacheoptimizer.cpp:23-26]()
2.  **Strip-like Cache Optimization** (`kVertexScoreTableStrip`): Tuned to produce results that are more strip-like, which can improve index buffer compression efficiency. [src/vcacheoptimizer.cpp:29-32]()

### Core Data Structures

| Structure | Role |
| :--- | :--- |
| `VertexScoreTable` | Holds precomputed constants for cache and valence scores. [src/vcacheoptimizer.cpp:16-20]() |
| `TriangleAdjacency` | Manages vertex-to-triangle mapping using `counts`, `offsets`, and `data` arrays. [src/vcacheoptimizer.cpp:34-39]() |
| `live_triangles` | An array (aliased from adjacency counts) tracking remaining triangles for each vertex. [src/vcacheoptimizer.cpp:199-199]() |
| `emitted_flags` | Bitmask or byte-array tracking which triangles have already been added to the output. [src/vcacheoptimizer.cpp:202-203]() |

Sources: [src/vcacheoptimizer.cpp:16-39](), [src/vcacheoptimizer.cpp:199-203]()

### Optimization Variants

The library provides three different vertex cache optimization functions in `meshoptimizer.h`:

1.  **Standard Optimization** (`meshopt_optimizeVertexCache`): Best for modern GPUs using the complex scoring scheme. [src/meshoptimizer.h:176-183]()
2.  **FIFO Cache Optimization** (`meshopt_optimizeVertexCacheFifo`): A simpler, faster optimization for FIFO caches that processes triangles in clusters. [src/meshoptimizer.h:185-191]()
3.  **Strip Optimization** (`meshopt_optimizeVertexCacheStrip`): Produces results optimized for strip-like configurations. [src/meshoptimizer.h:193-197]()

Sources: [src/meshoptimizer.h:176-197]()

## Performance Metrics

The library uses these key metrics (calculated in `indexanalyzer.cpp` and used in `demo/main.cpp`) to evaluate optimization quality:

### Average Cache Miss Ratio (ACMR)
ACMR represents the average number of vertex shader invocations per triangle. The theoretical minimum for a triangulated mesh is 0.5. Lower values indicate better cache utilization. [src/meshoptimizer.h:211-211]()

### Average Transformed Vertex Ratio (ATVR)
ATVR represents the ratio of actual vertex transformations to the minimum required (unique vertices). The theoretical minimum is 1.0. [src/meshoptimizer.h:212-212]()

```mermaid
graph LR
    subgraph "Analysis Pipeline"
        Buffer["Optimized Indices"] --> Analyze["meshopt_analyzeVertexCache"]
        Analyze --> Stats["meshopt_VertexCacheStatistics"]
        Stats --> ACMR["acmr"]
        Stats --> ATVR["atvr"]
    end
```

Sources: [src/meshoptimizer.h:203-214](), [demo/main.cpp:777-783]()

## Integration with Optimization Pipeline

Vertex Cache Optimization is typically the first step in a complete mesh optimization pipeline.

```mermaid
flowchart LR
    Input["Raw Mesh"] --> VCache["meshopt_optimizeVertexCache"]
    VCache --> Overdraw["meshopt_optimizeOverdraw"]
    Overdraw --> VFetch["meshopt_optimizeVertexFetch"]
    VFetch --> Output["Final Mesh"]
```

This order is critical because:
1.  **Vertex Cache** provides a good starting triangle order for Overdraw Optimization. [demo/main.cpp:377-380]()
2.  **Vertex Fetch** must be last as it reorders the vertex buffer itself based on the final index order. [demo/main.cpp:385-388]()

Sources: [demo/main.cpp:377-388]()

## API Reference

### Standard Vertex Cache Optimization
```c
void meshopt_optimizeVertexCache(unsigned int* destination, const unsigned int* indices, size_t index_count, size_t vertex_count);
```
[src/meshoptimizer.h:183-183]()

### FIFO Vertex Cache Optimization
```c
void meshopt_optimizeVertexCacheFifo(unsigned int* destination, const unsigned int* indices, size_t index_count, size_t vertex_count, unsigned int cache_size);
```
[src/meshoptimizer.h:191-191]()

### Usage Example
```cpp
// 1. Optimize for vertex cache
meshopt_optimizeVertexCache(indices, indices, index_count, vertex_count);

// 2. (Optional) Optimize for overdraw
meshopt_optimizeOverdraw(indices, indices, index_count, &vertices[0].px, vertex_count, sizeof(Vertex), 1.05f);

// 3. Optimize for vertex fetch
meshopt_optimizeVertexFetch(vertices, indices, index_count, vertices, vertex_count, sizeof(Vertex));
```
Sources: [demo/main.cpp:377-388](), [src/meshoptimizer.h:176-197]()

---

# Page: Vertex Fetch Optimization

# Vertex Fetch Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/meshoptimizer.h
- src/overdrawoptimizer.cpp
- src/vcacheoptimizer.cpp
- src/vfetchoptimizer.cpp

</details>



Vertex Fetch Optimization is a performance optimization technique in the `meshoptimizer` library that rearranges vertex data to improve memory access patterns during GPU vertex fetching. By ensuring that vertices referenced close together in the index buffer are also stored contiguously in memory, it maximizes cache hits and reduces memory bandwidth overhead (overfetch).

## Overview and Purpose

When a GPU renders indexed geometry, it fetches vertex data based on the indices provided in the index buffer. If the vertex buffer is ordered randomly relative to the index sequence, the GPU's vertex fetch unit will perform scattered memory reads, leading to cache misses.

Vertex fetch optimization addresses this by:
1.  Analyzing the order in which vertices are first accessed in the index buffer.
2.  Reordering the vertex buffer to match this linear access pattern.
3.  Updating the index buffer to point to the new vertex locations.

### Data Flow Transformation

```mermaid
graph TD
    subgraph "Before Optimization"
        IB_Old["Index Buffer: [2, 0, 1, 2, 1, 3]"]
        VB_Old["Vertex Buffer: [V0, V1, V2, V3]"]
        IB_Old -- "Scattered Access" --> VB_Old
    end

    subgraph "Optimization Process"
        Remap["meshopt_optimizeVertexFetchRemap"]
    end

    subgraph "After Optimization"
        IB_New["Index Buffer: [0, 1, 2, 0, 2, 3]"]
        VB_New["Vertex Buffer: [V2, V0, V1, V3]"]
        IB_New -- "Linear/Coherent Access" --> VB_New
    end

    IB_Old --> Remap
    Remap --> IB_New
    Remap --> VB_New
```

Sources: [src/vfetchoptimizer.cpp:7-71](), [src/meshoptimizer.h:210-229]()

## Core Algorithm

The optimization follows a greedy "first-seen" approach. It traverses the index buffer from beginning to end. The first time a vertex index is encountered, that vertex is assigned the next available position in the new vertex buffer.

### Implementation Logic

The logic is implemented across two primary functions in `vfetchoptimizer.cpp`:

1.  **Remap Generation**: `meshopt_optimizeVertexFetchRemap` creates a mapping from old indices to new indices.
2.  **Full Optimization**: `meshopt_optimizeVertexFetch` performs the remapping of the vertex buffer and the index buffer simultaneously.

```mermaid
flowchart TD
    A["Start: meshopt_optimizeVertexFetch"] --> B["Allocate vertex_remap table (size: vertex_count)"]
    B --> C["Initialize vertex_remap with -1 (0xFFFFFFFF)"]
    C --> D["Loop through indices (i = 0 to index_count-1)"]
    D --> E{"Is vertex_remap[indices[i]] == -1?"}
    E -- "Yes (First time seeing vertex)" --> F["Copy vertex data to destination[next_vertex]"]
    F --> G["Set vertex_remap[indices[i]] = next_vertex++"]
    G --> H["Update indices[i] = remap"]
    E -- "No (Vertex already moved)" --> H
    H --> I{"More indices?"}
    I -- "Yes" --> D
    I -- "No" --> J["Return next_vertex (unique count)"]
```

Sources: [src/vfetchoptimizer.cpp:7-27](), [src/vfetchoptimizer.cpp:29-71]()

## API Reference

### Key Functions

| Function | Purpose |
| :--- | :--- |
| `meshopt_optimizeVertexFetch` | Reorders the vertex buffer and updates the index buffer in-place or to a new destination. |
| `meshopt_optimizeVertexFetchRemap` | Generates a remap table without moving any vertex data. Useful for multi-stream meshes. |

#### meshopt_optimizeVertexFetch
This function is the primary entry point for single-stream meshes. It handles the memory management for in-place optimization by creating a temporary copy of the vertices if `destination == vertices` [src/vfetchoptimizer.cpp:36-41]().

**Parameters:**
- `void* destination`: Pointer to the output vertex buffer.
- `unsigned int* indices`: Pointer to the index buffer (modified in-place).
- `size_t index_count`: Number of indices.
- `const void* vertices`: Pointer to the input vertex buffer.
- `size_t vertex_count`: Total number of vertices in the input buffer.
- `size_t vertex_size`: Size of a single vertex in bytes (must be $\le 256$ [src/vfetchoptimizer.cpp:31]()).

#### meshopt_optimizeVertexFetchRemap
This function only populates a `destination` array of `unsigned int` that maps old indices to new ones. It is purely computational and does not touch vertex attribute data [src/vfetchoptimizer.cpp:7-27]().

Sources: [src/meshoptimizer.h:210-229](), [src/vfetchoptimizer.cpp:7-71]()

## Integration with Optimization Pipeline

Vertex Fetch Optimization is sensitive to the order of indices. Therefore, it should always be performed **after** index-reordering stages like Vertex Cache and Overdraw optimization.

### Recommended Sequence

```mermaid
sequenceDiagram
    participant App as Application Code
    participant VCache as vcacheoptimizer.cpp
    participant Overdraw as overdrawoptimizer.cpp
    participant VFetch as vfetchoptimizer.cpp

    App->>VCache: meshopt_optimizeVertexCache
    Note over VCache: Reorders indices for post-transform cache
    VCache-->>App: Updated Indices

    App->>Overdraw: meshopt_optimizeOverdraw
    Note over Overdraw: Reorders triangles to reduce pixel overdraw
    Overdraw-->>App: Updated Indices

    App->>VFetch: meshopt_optimizeVertexFetch
    Note over VFetch: Reorders vertices to match final index order
    VFetch-->>App: Updated Vertices & Indices
```

### Multiple Vertex Streams
When a mesh uses multiple vertex streams (e.g., Position, Normal, and UV in separate buffers), the `meshopt_optimizeVertexFetchRemap` function should be used in conjunction with `meshopt_remapVertexBuffer`.

1.  Call `meshopt_optimizeVertexFetchRemap` to get the `remap` table.
2.  Call `meshopt_remapIndexBuffer` to update the indices.
3.  Call `meshopt_remapVertexBuffer` for **each** attribute stream.

Sources: [src/meshoptimizer.h:96-104](), [src/meshoptimizer.h:229-231]()

## Performance Analysis

The effectiveness of this optimization is measured using the **overfetch ratio**. This is the ratio of total bytes fetched by the GPU to the size of the vertex buffer. An ideal ratio is 1.0, meaning each vertex is fetched from memory exactly once.

The library provides `meshopt_analyzeVertexFetch` to calculate these statistics:
- `bytes_fetched`: Total number of bytes read from the vertex buffer.
- `overfetch`: The ratio of bytes fetched to the theoretical minimum.

Sources: [src/meshoptimizer.h:501-511]()

## Implementation Details in vfetchoptimizer.cpp

The implementation utilizes a `meshopt_Allocator` for temporary memory when performing in-place optimizations [src/vfetchoptimizer.cpp:33-41](). 

- **In-place Safety**: If `destination` and `vertices` pointers are identical, the function allocates a temporary buffer for the source vertices to ensure that the `memcpy` operations do not overwrite data before it is read [src/vfetchoptimizer.cpp:36-41]().
- **Vertex Size Limit**: The implementation asserts that `vertex_size` is between 1 and 256 bytes [src/vfetchoptimizer.cpp:31]().
- **Unused Vertices**: If the input vertex buffer contains vertices that are never referenced by the index buffer, the return value of `meshopt_optimizeVertexFetch` (the `next_vertex` counter) will be less than the input `vertex_count` [src/vfetchoptimizer.cpp:68-70]().

Sources: [src/vfetchoptimizer.cpp:29-71]()

---

# Page: Overdraw Optimization

# Overdraw Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/meshoptimizer.h
- src/overdrawoptimizer.cpp
- src/rasterizer.cpp
- src/vcacheoptimizer.cpp
- src/vfetchoptimizer.cpp

</details>



Overdraw optimization is a technique that reorders triangles in a mesh to minimize the number of times the same pixel is shaded during rendering. This document explains the overdraw optimization algorithm implemented in the meshoptimizer library, which rearranges triangles to reduce pixel shader invocations while maintaining vertex cache efficiency.

For information about other mesh optimization techniques, see Vertex Cache Optimization and Vertex Fetch Optimization.

## Overview

Overdraw occurs when triangles in a 3D mesh overlap and cover the same pixels when rendered. By reordering triangles to draw them in a front-to-back order relative to the camera, we can reduce redundant pixel shading operations. The meshoptimizer library implements the technique described in the paper "Fast Triangle Reordering for Vertex Locality and Reduced Overdraw" (2007).

```mermaid
flowchart LR
    subgraph "Input"
        A["Indexed Mesh"]
    end
    
    subgraph "Process"
        B["meshopt::generateHardBoundaries"]
        C["meshopt::generateSoftBoundaries"]
        D["meshopt::calculateSortData"]
        E["meshopt::calculateSortOrderRadix"]
    end
    
    subgraph "Output"
        F["meshopt_optimizeOverdraw Output"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Sources: [src/overdrawoptimizer.cpp:270-333](), [src/overdrawoptimizer.cpp:9-10]()

## Core Algorithm

The overdraw optimization algorithm in meshoptimizer consists of several key steps:

1.  **Cluster Generation**: Triangles are grouped into clusters based on vertex cache behavior.
2.  **Sort Data Calculation**: Each cluster is assigned a sort key based on its spatial properties.
3.  **Cluster Sorting**: Clusters are sorted based on their sort keys.
4.  **Triangle Reordering**: Triangles are reordered in the output buffer based on the sorted clusters.

```mermaid
flowchart TD
    A["Input Mesh"] --> B["meshopt::generateHardBoundaries"]
    B --> C["meshopt::generateSoftBoundaries"]
    C --> D["meshopt::calculateSortData"]
    D --> E["meshopt::calculateSortOrderRadix"]
    E --> F["Reorder Triangles"]
    F --> G["Output Index Buffer"]
    
    subgraph "Hard Clusters"
        B1["updateCache()"]
        B2["Mark boundary if cache_misses == 3"]
    end
    
    subgraph "Soft Clusters"
        C1["Measure cluster ACMR"]
        C2["Split when target ACMR threshold reached"]
    end
    
    subgraph "Sort Data"
        D1["Calculate Cluster Centroids (Area Weighted)"]
        D2["Calculate Cluster Normals (Summed)"]
        D3["Compute Dot Product with Mesh Centroid Vector"]
    end
    
    B --> B1
    B1 --> B2
    
    C --> C1
    C1 --> C2
    
    D --> D1
    D1 --> D2
    D2 --> D3
```

Sources: [src/overdrawoptimizer.cpp:13-83](), [src/overdrawoptimizer.cpp:161-266]()

### Cluster Generation

The algorithm first generates "hard" cluster boundaries where all three vertices of a triangle miss the vertex cache, indicating potential disjoint patches in the mesh. Then, within these hard clusters, it generates "soft" boundaries based on Average Cache Miss Ratio (ACMR).

*   **Hard Boundaries**: Detected in `generateHardBoundaries`. A boundary is created if `updateCache` returns 3 misses for a triangle, suggesting a jump to a new part of the mesh [src/overdrawoptimizer.cpp:161-188]().
*   **Soft Boundaries**: Detected in `generateSoftBoundaries`. This splits large hard clusters into smaller ones if the ACMR within the cluster exceeds the specified `threshold` [src/overdrawoptimizer.cpp:190-266]().

Sources: [src/overdrawoptimizer.cpp:161-188](), [src/overdrawoptimizer.cpp:190-266]()

### Sort Data Calculation

In `calculateSortData`, the algorithm calculates spatial metadata for each cluster:
- **Mesh Centroid**: The average position of all vertices [src/overdrawoptimizer.cpp:17-30]().
- **Cluster Centroid**: Weighted by triangle area [src/overdrawoptimizer.cpp:57-70]().
- **Cluster Normal**: The normalized sum of all triangle normals in the cluster [src/overdrawoptimizer.cpp:60-77]().
- **Sort Key**: The dot product between the vector (Cluster Centroid - Mesh Centroid) and the Cluster Normal [src/overdrawoptimizer.cpp:81]().

This orders clusters so that those facing "away" from the mesh center (likely the outer surface) are drawn in an order that minimizes overlap from different viewing angles.

Sources: [src/overdrawoptimizer.cpp:13-83]()

### Cluster Sorting and Triangle Reordering

`calculateSortOrderRadix` uses an 11-bit radix sort on the quantized sort keys [src/overdrawoptimizer.cpp:85-133](). High dot products are prioritized to come first in the rendering order [src/overdrawoptimizer.cpp:101-102]().

## API Reference

```cpp
void meshopt_optimizeOverdraw(
    unsigned int* destination, 
    const unsigned int* indices, 
    size_t index_count, 
    const float* vertex_positions, 
    size_t vertex_count, 
    size_t vertex_positions_stride, 
    float threshold
);
```

### Parameters

- **destination**: Output buffer for reordered indices.
- **indices**: Input index buffer (must be optimized for vertex cache first).
- **index_count**: Number of indices in the buffer.
- **vertex_positions**: Vertex position buffer (float3).
- **vertex_count**: Number of vertices.
- **vertex_positions_stride**: Stride between consecutive vertex positions in bytes.
- **threshold**: Controls trade-off between overdraw optimization and vertex cache efficiency (typically 1.01).

Sources: [src/meshoptimizer.h:196-208]()

## Analysis and Rasterization

The library includes a software rasterizer in `src/rasterizer.cpp` used to analyze overdraw statistics.

### meshopt_analyzeOverdraw
This function simulates rendering the mesh from several directions (the 6 faces of a cube) to compute overdraw metrics [src/rasterizer.cpp:217-259]().
- **Viewport**: Uses a 256x256 fixed-point rasterizer [src/rasterizer.cpp:13]().
- **OverdrawBuffer**: Tracks depth (Z) and overdraw counts per pixel [src/rasterizer.cpp:15-19]().
- **Logic**: It calculates `meshopt_OverdrawStatistics`, where `pixels_shaded / (pixels_covered + 1e-6f)` provides the overdraw ratio [src/rasterizer.cpp:253]().

```mermaid
graph TD
    subgraph "src/rasterizer.cpp"
        A["meshopt_analyzeOverdraw"] --> B["transformTriangles"]
        B --> C["rasterizeTriangles (Axis X, Y, Z)"]
        C --> D["rasterize (Half-space fixed point)"]
        D --> E["Update OverdrawBuffer"]
    end
```

Sources: [src/rasterizer.cpp:38-147](), [src/rasterizer.cpp:217-259]()

## Performance Considerations

### Threshold Parameter
The `threshold` parameter defines how much the ACMR is allowed to degrade to improve overdraw.
- **1.0**: No ACMR degradation allowed; minimal overdraw optimization.
- **1.01**: Recommended. Allows 1% ACMR increase for better overdraw [src/meshoptimizer.h:204]().
- **3.0**: Aggressive overdraw optimization at the cost of vertex cache performance.

### Pipeline Integration
Overdraw optimization is position-dependent but does not change vertex data. It should be performed **after** vertex cache optimization because it relies on the cluster boundaries created by efficient cache usage [src/meshoptimizer.h:196-200]().

Sources: [src/meshoptimizer.h:196-208](), [src/overdrawoptimizer.cpp:270-333]()

---

# Page: Index Generation and Remapping

# Index Generation and Remapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/main.cpp
- src/indexanalyzer.cpp
- src/indexgenerator.cpp
- src/meshoptimizer.h

</details>



The meshoptimizer library provides efficient algorithms for generating and manipulating index buffers to optimize meshes for rendering. This page documents the functions related to vertex deduplication, index generation, and buffer remapping operations, which form the foundation for many of the library's more advanced optimizations.

## Overview

Index generation and remapping functions serve several critical purposes in mesh optimization:

1.  **Vertex deduplication** - Eliminating duplicate vertices to reduce memory usage.
2.  **Vertex remapping** - Reordering vertices to improve memory coherence.
3.  **Index buffer generation** - Creating optimized index buffers for specific rendering techniques.
4.  **Specialized indexing** - Supporting advanced rendering techniques like shadow mapping, tessellation, and visibility buffers.

### System Architecture: Remapping Pipeline

The following diagram bridges the high-level remapping concept with the specific code entities in `indexgenerator.cpp`.

```mermaid
graph TD
    subgraph "Data Structures (indexgenerator.cpp)"
        VH["VertexHasher"]
        VSH["VertexStreamHasher"]
        VCH["VertexCustomHasher"]
        HT["hashLookup / hashBuckets"]
    end

    subgraph "Public API (meshoptimizer.h)"
        GVR["meshopt_generateVertexRemap"]
        GVRM["meshopt_generateVertexRemapMulti"]
        GVRC["meshopt_generateVertexRemapCustom"]
        RVB["meshopt_remapVertexBuffer"]
        RIB["meshopt_remapIndexBuffer"]
    end

    GVR --> VH
    GVRM --> VSH
    GVRC --> VCH
    VH & VSH & VCH --> HT
    
    HT --> RT["Remap Table (unsigned int*)"]
    RT --> RVB
    RT --> RIB
```
Sources: [src/meshoptimizer.h:62-104](), [src/indexgenerator.cpp:38-128](), [src/indexgenerator.cpp:178-203]()

## Vertex Deduplication and Remap Generation

Vertex deduplication identifies and eliminates duplicate vertices in a mesh, replacing them with indices to a single shared vertex. This process is fundamental to creating efficient mesh representations.

### Remap Table Generation

The library provides several functions to generate remap tables based on different criteria:

*   `meshopt_generateVertexRemap`: Uses binary equivalence for all `vertex_size` bytes. [src/meshoptimizer.h:62-62]()
*   `meshopt_generateVertexRemapMulti`: Handles multiple vertex streams (up to 16), checking binary equivalence across all streams. [src/meshoptimizer.h:75-75]()
*   `meshopt_generateVertexRemapCustom`: Compares float3 positions first, then uses a user-provided callback for additional equality checks. [src/meshoptimizer.h:88-88]()

Each function produces a **remap table** that maps original vertex indices to new, deduplicated vertex indices.

Sources: [src/indexgenerator.cpp:228-262](), [src/meshoptimizer.h:62-88]()

### Implementation Details: Hashing and Lookup

Deduplication uses a hash table with quadratic probing for collisions.

1.  **Hashing**: `hashUpdate4` implements a MurmurHash2-based approach for binary data. [src/indexgenerator.cpp:14-36]()
2.  **Position Hashing**: `VertexCustomHasher` uses a specialized spatial hashing algorithm to handle floating-point coordinates, ensuring `-0.0` and `0.0` are treated as equal. [src/indexgenerator.cpp:90-128]()
3.  **Table Management**: `hashBuckets` calculates the power-of-two table size, and `hashLookup` performs the actual search. [src/indexgenerator.cpp:169-203]()

Sources: [src/indexgenerator.cpp:14-203]()

## Remapping Buffers

Once a remap table is generated, it is applied to the vertex and index buffers.

### Vertex Buffer Remapping

The `meshopt_remapVertexBuffer` function transforms the original vertex buffer into a compacted buffer containing only unique vertices. It uses a template-based approach `remapVertices` with specialized paths for common block sizes (4, 8, 12, 16 bytes) to optimize memory copies. [src/indexgenerator.cpp:264-307]()

### Index Buffer Remapping

The `meshopt_remapIndexBuffer` function updates the index buffer. If the input indices are `NULL`, it generates a new index buffer from a linear sequence; otherwise, it translates existing indices through the remap table. [src/indexgenerator.cpp:394-405]()

Sources: [src/indexgenerator.cpp:358-405](), [src/meshoptimizer.h:91-104]()

## Specialized Index Buffer Generation

### Shadow and Position-Only Indexing
`meshopt_generateShadowIndexBuffer` and its "Multi" variant create index buffers where all vertices with identical binary data (typically just positions) map to the same index. This is used to reduce vertex shader invocations during Z-prepass or shadow map rendering. [src/meshoptimizer.h:114-125]()

### Adjacency and Tessellation
*   **Adjacency**: `meshopt_generateAdjacencyIndexBuffer` generates 6 indices per triangle (3 original, 3 neighbors) for geometry shaders. [src/indexgenerator.cpp:442-511]()
*   **Tessellation**: `meshopt_generateTessellationIndexBuffer` generates 12 indices per patch, including dominant vertices and opposite edges for crack-free PN-AEN tessellation. [src/indexgenerator.cpp:513-583]()

### Provoking Index Buffer
`meshopt_generateProvokingIndexBuffer` reorders vertices and indices so that each triangle's provoking vertex index equals the primitive ID. This is critical for visibility buffer rendering where the fragment shader needs to identify the primitive. [src/indexgenerator.cpp:585-679]()

Sources: [src/indexgenerator.cpp:407-679](), [src/meshoptimizer.h:107-167]()

## Analysis and Statistics

The library provides `indexanalyzer.cpp` to evaluate the quality of generated index buffers.

```mermaid
graph LR
    subgraph "Analysis Entities"
        AVH["meshopt_analyzeVertexCache"]
        AVF["meshopt_analyzeVertexFetch"]
        VCS["meshopt_VertexCacheStatistics"]
        VFS["meshopt_VertexFetchStatistics"]
    end

    AVH --> VCS
    AVF --> VFS
    
    VCS -- "calculates" --> ACMR["ACMR / ATVR"]
    VFS -- "calculates" --> OF["Overfetch Ratio"]
```

*   **Vertex Cache Analysis**: Simulates a LRU cache to calculate **ACMR** (Average Cache Miss Ratio) and **ATVR** (Average Transformed Vertices Ratio). [src/indexanalyzer.cpp:7-73]()
*   **Vertex Fetch Analysis**: Simulates a direct-mapped cache (approximating typical GPU behavior) to measure memory overfetch. [src/indexanalyzer.cpp:75-125]()

Sources: [src/indexanalyzer.cpp:7-125]()

## Example Usage: Reindexing an OBJ

The demo application demonstrates the standard remapping workflow:

1.  **Generate Remap**: `meshopt_generateVertexRemap` identifies unique vertices. [demo/main.cpp:136-136]()
2.  **Remap Indices**: `meshopt_remapIndexBuffer` updates the topology. [demo/main.cpp:139-139]()
3.  **Remap Vertices**: `meshopt_remapVertexBuffer` compacts the vertex data. [demo/main.cpp:142-142]()

Sources: [demo/main.cpp:130-145]()

---

# Page: Meshlet Generation

# Meshlet Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/main.cpp
- src/clusterizer.cpp
- src/meshletcodec.cpp
- src/meshletutils.cpp
- src/meshoptimizer.h
- src/spatialorder.cpp

</details>



Meshlet generation is a system for breaking down large meshes into smaller, self-contained batches of vertices and triangles optimized for modern GPU rendering architectures, specifically Task and Mesh Shaders. This process balances spatial locality, triangle connectivity, and culling efficiency.

## Core Concepts

Meshlets are designed to fit within hardware constraints while maximizing the efficiency of the GPU's primitive distributor.

- **Size constraints**: Hardware typically limits meshlets to ≤256 vertices and ≤512 triangles [src/meshletutils.cpp:17-20]().
- **Spatial locality**: Vertices within a meshlet are kept close to improve culling and cache utilization [src/spatialorder.cpp:55-67]().
- **Connectivity**: Triangles are clustered to share as many vertices as possible, reducing the vertex-to-triangle ratio.
- **Culling efficiency**: Meshlets include bounding volumes and normal cones for frustum and backface culling at the Task Shader stage [src/meshletutils.cpp:134-173]().

### Meshlet Generation Pipeline

The high-level data flow involves partitioning the mesh and then optimizing the resulting clusters.

```mermaid
graph TD
    subgraph "Meshlet Generation Pipeline"
        Input["Input Mesh\n(Indices & Positions)"] --> Adjacency["buildTriangleAdjacency\n(src/clusterizer.cpp)"]
        Adjacency --> Cluster["meshopt_buildMeshlets*\n(Cluster Growing/Spatial)"]
        Cluster --> Bounds["meshopt_computeMeshletBounds\n(src/meshletutils.cpp)"]
        Bounds --> Optimize["meshopt_optimizeMeshlet\n(src/clusterizer.cpp)"]
        Optimize --> Final["Final Meshlet Data"]
    end
```

Sources: [src/clusterizer.cpp:40-86](), [src/meshletutils.cpp:134-173]().

## Meshlet Data Structures

The library uses the `meshopt_Meshlet` structure to define the topology of each cluster.

```mermaid
classDiagram
    class meshopt_Meshlet {
        unsigned int vertex_offset
        unsigned int triangle_offset
        unsigned int vertex_count
        unsigned int triangle_count
    }

    class meshopt_Bounds {
        float center[3]
        float radius
        float cone_apex[3]
        float cone_axis[3]
        float cone_cutoff
    }

    meshopt_Meshlet -- "references" meshlet_vertices : "Global Indices"
    meshopt_Meshlet -- "references" meshlet_triangles : "Local Indices"
```

- `vertex_offset` / `vertex_count`: Range in the global meshlet vertex buffer containing indices into the original vertex buffer [src/meshoptimizer.h:1028-1031]().
- `triangle_offset` / `triangle_count`: Range in the global meshlet triangle buffer containing local 8-bit indices [src/meshoptimizer.h:1032-1033]().
- `meshopt_Bounds`: Contains a bounding sphere and a normal cone (apex, axis, and cutoff) used for cluster culling [src/meshoptimizer.h:1094-1104]().

Sources: [src/meshoptimizer.h:1026-1033](), [src/meshoptimizer.h:1094-1104]().

## Key Functions and Algorithms

### Allocation and Bounds
- `meshopt_buildMeshletsBound`: Returns the maximum number of meshlets that can be produced for a given index count and constraints [src/meshoptimizer.h:1036-1036]().

### Generation Variants
The library provides several strategies for partitioning triangles into meshlets:

| Function | Implementation | Strategy |
| :--- | :--- | :--- |
| `meshopt_buildMeshlets` | [src/clusterizer.cpp:978-989]() | Greedy cluster growing based on adjacency and normal cones. |
| `meshopt_buildMeshletsScan` | [src/clusterizer.cpp:1012-1022]() | Fast sequential scan; preserves original index order. |
| `meshopt_buildMeshletsFlex` | [src/clusterizer.cpp:991-1010]() | Allows extra parameters like `min_triangles` for better packing. |
| `meshopt_buildMeshletsSpatial` | [src/clusterizer.cpp:1024-1035]() | Uses Morton codes and spatial sorting for partitioning. |

### Adjacency and Scoring
For non-scan algorithms, the library builds a `TriangleAdjacency2` structure [src/clusterizer.cpp:33-38]() to track which triangles share which vertices. During cluster growth, `getMeshletScore` [src/clusterizer.cpp:173-179]() evaluates candidates based on:
1. **Distance**: How far the triangle is from the current meshlet center.
2. **Cone Spread**: How much the triangle's normal deviates from the meshlet's aggregate normal cone [src/clusterizer.cpp:175-178]().

Sources: [src/clusterizer.cpp:33-86](), [src/clusterizer.cpp:173-179]().

## Spatial Partitioning

The `meshopt_buildMeshletsSpatial` function uses `spatialsort.cpp` logic to organize triangles. It computes Morton codes for triangle centroids to ensure that meshlets represent physically contiguous regions of the mesh [src/spatialorder.cpp:55-67]().

```mermaid
graph LR
    subgraph "Spatial Partitioning Logic"
        direction LR
        Pos["Vertex Positions"] --> Morton["computeOrder\n(Morton/Spatial)"]
        Morton --> Split["splitPoints\n(Recursive BVH-style)"]
        Split --> Partition["partitionClusters"]
    end
```

Sources: [src/spatialorder.cpp:25-68](), [src/spatialorder.cpp:159-214]().

## Optimization and Culling

After generation, meshlets can be further refined:

- **`meshopt_optimizeMeshlet`**: Reorders the local vertices and triangles within a single meshlet to improve the vertex fetch efficiency of the hardware [src/meshoptimizer.h:1088-1088]().
- **`meshopt_computeMeshletBounds`**: Calculates the `meshopt_Bounds` structure. It uses a bounding sphere algorithm (Ritter/Larsson) and finds a tight cone around all triangle normals [src/meshletutils.cpp:134-173]().

### Normal Cone Logic
The normal cone is calculated by:
1. Treating all triangle normals as points on a unit sphere [src/meshletutils.cpp:189-191]().
2. Finding the bounding sphere of these points to determine the optimal cone axis [src/meshletutils.cpp:193-199]().
3. Calculating the maximum angular spread (`mindp`) from that axis [src/meshletutils.cpp:202-211]().

Sources: [src/meshletutils.cpp:134-211]().

## Performance and Hardware Recommendations

When using these functions in a real-world pipeline (as seen in `demo/main.cpp`):
- **Vertex Count**: Usually 64 or 128 is preferred for modern GPUs [demo/main.cpp:995]().
- **Triangle Count**: Usually 128 or 256 [demo/main.cpp:996]().
- **Cone Weight**: A value of `0.0f` prioritizes spatial locality, while `1.0f` prioritizes cluster culling efficiency [src/meshoptimizer.h:1046-1048]().

Sources: [demo/main.cpp:993-1018](), [src/meshoptimizer.h:1044-1052]().

---

# Page: Opacity Micromaps and Tangent Space

# Opacity Micromaps and Tangent Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/tests.cpp
- src/meshoptimizer.h
- src/opacitymap.cpp
- src/tangentspace.cpp

</details>



This section covers the generation and optimization of Opacity Micromaps (OMM) for ray tracing and the computation of tangent space data for shading. The Opacity Micromap pipeline in `src/opacitymap.cpp` provides utilities to accelerate alpha-testing in modern ray tracing APIs (like Vulkan or DirectX 12) by baking alpha information into a micro-triangle hierarchy. The tangent space utilities in `src/tangentspace.cpp` implement high-quality tangent generation based on the MikkTSpace standard.

## Opacity Micromaps (OMM)

Opacity Micromaps optimize ray-triangle intersection tests for alpha-tested geometry by providing a high-resolution bitmask of opacity states. Instead of invoking an "any-hit" shader for every intersection, the hardware can use the OMM to determine if a hit is guaranteed to be opaque or transparent [src/opacitymap.cpp:11-15]().

### OMM Pipeline Flow

The OMM generation process follows a three-stage pipeline: measurement, rasterization, and compaction.

| Function | Purpose |
| :--- | :--- |
| `meshopt_opacityMapMeasure` | Analyzes a mesh to determine the required storage and optimal subdivision levels for OMMs [src/meshoptimizer.h:1161-1171](). |
| `meshopt_opacityMapRasterize` | Samples the alpha texture and populates the micro-triangle state data using bird traversal [src/meshoptimizer.h:1173-1188](). |
| `meshopt_opacityMapCompact` | Deduplicates identical OMMs to reduce the memory footprint of the final micromap array [src/meshoptimizer.h:1190-1200](). |

### Bird Traversal and Subdivision

OMMs use a "bird" traversal order to recursively subdivide triangles. This order ensures that micro-triangles are indexed in a way that maps efficiently to the hardware's expectations [src/opacitymap.cpp:11-15]().

**OMM Generation Architecture**

```mermaid
graph TD
    subgraph "Input Data"
        V["Vertex Buffer"]
        I["Index Buffer"]
        T["Alpha Texture"]
    end

    subgraph "meshopt_opacityMapMeasure"
        M["Measure Subdivision Levels"]
    end

    subgraph "meshopt_opacityMapRasterize"
        S["sampleTexture"]
        B["Bird Traversal Subdivision"]
        R2["2-state (Opaque/Transparent)"]
        R4["4-state (Opaque/Transp/Unknown)"]
        S --> B
        B --> R2
        B --> R4
    end

    subgraph "meshopt_opacityMapCompact"
        H["OMMHasher"]
        D["Deduplication Table"]
        H --> D
    end

    V & I --> M
    M --> B
    T --> S
    R2 & R4 --> H
```
*Sources: [src/opacitymap.cpp:11-19](), [src/opacitymap.cpp:29-69](), [src/opacitymap.cpp:122-155]()*

### State Encoding
The library supports two encoding modes:
*   **2-state:** Each micro-triangle is either Opaque (1) or Transparent (0). This requires 1 bit per micro-triangle [src/opacitymap.cpp:17-18]().
*   **4-state:** Adds "Unknown-Opaque" and "Unknown-Transparent" states for regions where the alpha value is ambiguous or crosses a threshold. This requires 2 bits per micro-triangle [src/opacitymap.cpp:243-250]().

The size of the OMM buffer is calculated based on the subdivision level and the state count [src/opacitymap.cpp:15-19]().

## Tangent Space Generation

The `meshopt_generateTangents` function computes per-vertex tangents (including the bitangent sign in the `.w` component) required for normal mapping. The implementation is based on "Simulation of wrinkled surfaces revisited" by Morten Mikkelsen [src/tangentspace.cpp:8-12]().

### Implementation Details
1.  **Face Tangents:** The algorithm first computes tangents for every triangle face using the chain rule on position and UV gradients [src/tangentspace.cpp:20-66]().
2.  **Vertex Remapping:** To handle discontinuities in UVs or normals, the library builds a custom remap table that identifies unique vertex configurations [src/tangentspace.cpp:157-177]().
3.  **Adjacency & Averaging:** A `CornerAdjacency` structure is built to find all faces sharing a vertex. Tangents from these faces are then averaged, weighted by the angle of the triangle at that vertex to ensure smoothness [src/tangentspace.cpp:179-204]().
4.  **Orthogonalization:** The final tangent is orthogonalized against the vertex normal using the Gram-Schmidt process [src/tangentspace.cpp:322-330]().

**Tangent Generation Entities**

```mermaid
graph LR
    subgraph "src/tangentspace.cpp"
        GT["meshopt_generateTangents"]
        CFT["computeFaceTangents"]
        BVR["buildVertexRemap"]
        BCA["buildCornerAdjacency"]
        VH["VertexHasherF"]
    end

    GT --> BVR
    BVR --> VH
    GT --> CFT
    GT --> BCA
    CFT --> GT
```
*Sources: [src/tangentspace.cpp:20](), [src/tangentspace.cpp:68](), [src/tangentspace.cpp:157](), [src/tangentspace.cpp:185]()*

### Tangent Space API

The main entry point is `meshopt_generateTangents`:

```c
MESHOPTIMIZER_API void meshopt_generateTangents(
    float* destination, 
    size_t vertex_count, 
    const float* vertex_positions, 
    const float* vertex_normals, 
    const float* vertex_uvs, 
    size_t index_count, 
    const unsigned int* indices, 
    float padding
);
```
[src/meshoptimizer.h:1146-1147]()

The function outputs a 4-component float vector for each vertex, where the `xyz` components are the tangent vector and the `w` component is the bitangent sign (+1 or -1) [src/tangentspace.cpp:15-18]().

## Summary of Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `meshopt_opacityMapMeasure` | `src/opacitymap.cpp` | Computes OMM level and memory requirements. |
| `meshopt_opacityMapRasterize` | `src/opacitymap.cpp` | Generates micro-triangle bits from texture data. |
| `meshopt_opacityMapCompact` | `src/opacitymap.cpp` | Removes duplicate OMM patterns to save memory. |
| `meshopt_generateTangents` | `src/tangentspace.cpp` | Generates MikkTSpace-compatible tangents. |

*Sources: [src/opacitymap.cpp:11-19](), [src/tangentspace.cpp:20-66](), [src/meshoptimizer.h:1146-1200]()*

---

# Page: Mesh Simplification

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

# Page: Quadric Error Metric Simplification

# Quadric Error Metric Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/main.cpp
- src/meshoptimizer.h
- src/simplifier.cpp

</details>



This page documents the Quadric Error Metric (QEM) simplification system in meshoptimizer, which reduces the number of triangles in a 3D mesh while preserving its appearance. This implementation provides high-quality mesh simplification with precise control over geometric error and topology preservation.

## Overview

The QEM simplification algorithm in meshoptimizer is based on several academic papers:

- Michael Garland and Paul S. Heckbert. Surface simplification using quadric error metrics (1997)
- Michael Garland. Quadric-based polygonal surface simplification (1999)
- Peter Lindstrom. Out-of-Core Simplification of Large Polygonal Models (2000)
- Hugues Hoppe. New Quadric Metric for Simplifying Meshes with Appearance Attributes (1999)

The algorithm works by iteratively collapsing edges in the mesh, selecting the collapses that introduce the least visual error based on quadric error metrics. It preserves mesh topology appropriately, handling complex features like boundaries and attribute seams.

Sources: [src/simplifier.cpp:23-29]()

## Key Concepts

### Quadric Error Metrics

A quadric error metric represents the sum of squared distances from a point to a set of planes. For mesh simplification, each vertex accumulates quadrics from its adjacent triangles, and the error of an edge collapse is computed using these quadrics.

```mermaid
graph TD
    subgraph "Quadric Error Computation"
        Triangle["Triangle"] -->|"Creates"| Plane["Plane Equation"]
        Plane -->|"Generates"| Quadric["Quadric Matrix Q"]
        Quadric -->|"Measures"| Error["Error when a vertex moves"]
    end

    subgraph "Error Estimation"
        V1["Vertex v1"] -->|"Has"| Q1["Quadric Q1"]
        V2["Vertex v2"] -->|"Has"| Q2["Quadric Q2"]
        Q1 -->|"Combine"| QSum["Sum Q1+Q2"]
        Q2 -->|"Combine"| QSum
        QSum -->|"Evaluate at"| CollapsePoint["New Position"]
        CollapsePoint -->|"Provides"| CollapseError["Collapse Error"]
    end
```

The quadric for a vertex accumulates geometric information about nearby triangles in the form of a 4×4 matrix. When evaluating a potential edge collapse, the algorithm uses these quadrics to predict how much visual error would be introduced.

Sources: [src/simplifier.cpp:548-555](), [src/simplifier.cpp:597-647](), [src/simplifier.cpp:674-728]()

### Vertex Classification

Vertices are classified into different categories (defined by the `VertexKind` enum) based on their topological properties. This classification dictates the rules for valid edge collapses.

| Kind | Description |
| :--- | :--- |
| `Kind_Manifold` | Standard vertex with a single connected neighborhood. |
| `Kind_Border` | Vertex on the boundary of the mesh. |
| `Kind_Seam` | Vertex on an attribute seam (same position, different attributes). |
| `Kind_Complex` | Vertex with non-manifold topology. |
| `Kind_Locked` | Vertex that cannot be moved or collapsed. |

```mermaid
graph TD
    subgraph "Vertex Classification (VertexKind)"
        Vertex["Mesh Vertex"] --> Classification["Classify"]
        Classification -->|"No borders/seams"| Kind1["Kind_Manifold"]
        Classification -->|"On mesh boundary"| Kind2["Kind_Border"]
        Classification -->|"On attribute seam"| Kind3["Kind_Seam"]
        Classification -->|"Multiple wedges"| Kind4["Kind_Complex"]
        Classification -->|"Cannot move"| Kind5["Kind_Locked"]
    end

    subgraph "Collapse Rules"
        Kind1 -->|"Can collapse to"| Any["Any"]
        Kind2 -->|"Can collapse to"| Border["Border/Locked"]
        Kind3 -->|"Can collapse to"| Seam["Seam/Locked"]
        Kind4 -->|"Can collapse to"| Complex["Complex/Locked"]
        Kind5 -->|"Cannot collapse"| None["None"]
    end
```

Sources: [src/simplifier.cpp:289-310](), [src/simplifier.cpp:336-471]()

## Simplification Pipeline

The QEM simplification process follows these steps:

1. **Preparation**:
   - `buildPositionRemap`: Deduplicates vertices by position using `PositionHasher`.
   - `classifyVertices`: Assigns `VertexKind` to each vertex.
   - `prepareEdgeAdjacency` / `updateEdgeAdjacency`: Builds adjacency structures for fast edge lookups.
   - `rescalePositions`: Normalizes mesh coordinates to improve numerical stability.

2. **Edge Selection and Ranking**:
   - Identify candidate edges for collapse.
   - Compute the error resulting from each potential collapse using `Quadric` structures.
   - Sort edges by increasing error.

3. **Edge Collapse Execution**:
   - Iteratively perform collapses in `meshopt_simplify` loop.
   - Use `rankEdgeCollapses` and `performEdgeCollapses` to batch updates.
   - Continue until reaching target triangle count or error threshold.

4. **Final Mesh Construction**:
   - Remap indices to produce the final simplified mesh.

Sources: [src/simplifier.cpp:111-148](), [src/simplifier.cpp:289-310](), [src/simplifier.cpp:1351-1470]()

## API Usage

The library provides several entry points for simplification depending on the data available and desired output.

### Primary Functions
- `meshopt_simplify`: Standard geometric simplification.
- `meshopt_simplifyWithAttributes`: Simplification that preserves vertex attributes like normals and UVs by incorporating them into the quadric.
- `meshopt_simplifyWithUpdate`: Simplification that also updates a vertex remap table, allowing other streams to be updated.
- `meshopt_simplifyPrune`: Specialized version that removes triangles that don't contribute to the surface (e.g., zero-area).

### Configuration Flags
- `meshopt_SimplifyLockBorder`: Prevents simplification of mesh boundaries.
- `meshopt_SimplifySparse`: Optimized for meshes with many small disconnected components.
- `meshopt_SimplifyErrorAbsolute`: Interprets the error threshold as an absolute distance rather than relative to mesh size.

```mermaid
graph TD
    subgraph "Public API (meshoptimizer.h)"
        meshopt_simplify["meshopt_simplify()"]
        meshopt_simplifyWithAttributes["meshopt_simplifyWithAttributes()"]
        meshopt_simplifyWithUpdate["meshopt_simplifyWithUpdate()"]
        meshopt_simplifyPrune["meshopt_simplifyPrune()"]
    end

    subgraph "Parameters"
        indices["unsigned int* indices"]
        vertex_positions["const float* vertex_positions"]
        target_count["size_t target_index_count"]
        target_error["float target_error"]
    end

    meshopt_simplify --> indices
    meshopt_simplify --> vertex_positions
    meshopt_simplify --> target_count
    meshopt_simplify --> target_error
```

Sources: [src/meshoptimizer.h:412-468](), [src/simplifier.cpp:1351-1470]()

## Edge Collapse Mechanics

The core logic resides in the iterative collapse loop. The simplifier selects the best edge $(v_i, v_j)$ to collapse into a single vertex.

1. **Triangle Flip Prevention**: Before collapsing, `canCollapse` checks if the move would cause any neighboring triangles to flip their normal, which creates significant visual artifacts.
2. **Error Calculation**: The error is computed by evaluating the quadric at the new vertex position. If attributes are present, the error includes the attribute distortion.
3. **Attribute Weights**: In `meshopt_simplifyWithAttributes`, users provide `attribute_weights`. These scale the contribution of attributes (like UVs) to the total quadric error, allowing the user to prioritize geometric shape over texture stretching or vice-versa.

Sources: [src/simplifier.cpp:1044-1103](), [src/simplifier.cpp:1351-1470]()

## Implementation Details

### Data Flow in `simplifier.cpp`

```mermaid
flowchart LR
    Input["Input Indices/Positions"] --> Remap["buildPositionRemap"]
    Remap --> Adjacency["updateEdgeAdjacency"]
    Adjacency --> Quadrics["fillFaceQuadrics / fillEdgeQuadrics"]
    Quadrics --> Loop["Iterative Collapse Loop"]
    Loop --> Rank["rankEdgeCollapses"]
    Rank --> Perform["performEdgeCollapses"]
    Perform --> Loop
    Loop --> Final["Remap Index Buffer"]
```

### Position Rescaling
To ensure numerical stability across different mesh scales, the simplifier computes a bounding box and rescales all positions to a $[0, 1]$ range internally before processing. The error metrics are then scaled back to the original coordinate space for the final `result_error` report.

Sources: [src/simplifier.cpp:479-526](), [src/simplifier.cpp:1351-1470]()

### Performance Considerations
- **Time Complexity**: The algorithm is roughly $O(N \log N)$ due to the priority-based selection of edges.
- **Memory**: The simplifier allocates temporary buffers for quadrics, adjacency, and vertex metadata using the provided `meshopt_Allocator`.
- **Attribute Cost**: Using `meshopt_simplifyWithAttributes` increases memory usage and computation time linearly with the number of attributes, as the quadric matrices grow in size (e.g., a $6 \times 6$ matrix for position + UV).

Sources: [src/simplifier.cpp:1104-1149](), [src/simplifier.cpp:1351-1470]()

---

# Page: Nanite-like LOD System

# Nanite-like LOD System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- demo/clusterlod.h
- demo/nanite.cpp
- js/meshopt_clusterizer.d.ts
- js/meshopt_decoder.d.ts
- js/meshopt_encoder.d.ts
- src/clusterizer.cpp
- src/meshletcodec.cpp
- src/meshoptimizer.h
- src/partition.cpp
- src/spatialorder.cpp
- tools/clusterfuzz.cpp

</details>



## Purpose and Scope

This document describes the hierarchical Level of Detail (LOD) system inspired by Nanite technology, implemented as an experimental extension of the `meshoptimizer` library. The system provides a mechanism for building a Directed Acyclic Graph (DAG) of mesh clusters, allowing for seamless, view-dependent LOD transitions without manual authoring.

The primary implementation resides in the `clusterlod.h` single-header library and is demonstrated in `demo/nanite.cpp`. It leverages core library features such as cluster partitioning (`src/partition.cpp`) and meshlet generation (`src/clusterizer.cpp`).

## System Architecture

The system transforms a static mesh into a hierarchy of clusters. At runtime, a "cut" through this hierarchy is selected based on camera parameters and error bounds.

```mermaid
graph TD
    subgraph "Preprocessing (clusterlod.h)"
        A["Input Mesh (clodMesh)"] --> B["Initial Clusterization"]
        B --> C["Group Partitioning"]
        C --> D["Merge & Simplify"]
        D --> E["LOD Hierarchy (DAG)"]
        E -.-> C
    end

    subgraph "Runtime (demo/nanite.cpp)"
        E --> F["LOD Selection (boundsError)"]
        G["Camera Params"] --> F
        F --> H["Render Selected Clusters"]
    end
```

Sources: [demo/clusterlod.h:149-151](), [demo/nanite.cpp:111-150]()

## Core Data Structures

The system uses specific structures to define the hierarchy and error bounds.

### clodConfig
Defines the parameters for hierarchy generation, including meshlet constraints and simplification logic.
- `max_triangles`: Target triangles per cluster (typically 128) [[demo/clusterlod.h:20]]().
- `partition_size`: Target number of clusters to group before merging and simplifying [[demo/clusterlod.h:26]]().
- `simplify_permissive`: Enables a more aggressive simplification mode [[demo/clusterlod.h:49]]().

### clodMesh
Wraps the input vertex and index data for the build process.
- `vertex_positions`: Pointer to float3 positions [[demo/clusterlod.h:76]]().
- `attribute_protect_mask`: Bitmask to protect specific attributes (like UV seams) during simplification [[demo/clusterlod.h:91]]().

### clodBounds & clodCluster
- `clodBounds`: Stores a bounding sphere (`center`, `radius`) and the geometric `error` introduced by simplification [[demo/clusterlod.h:98-106]]().
- `clodCluster`: Represents a node in the DAG. It contains `indices` and a `refined` ID pointing to the group it was simplified from [[demo/clusterlod.h:108-122]]().

Sources: [demo/clusterlod.h:15-64](), [demo/clusterlod.h:66-92](), [demo/clusterlod.h:98-122]()

## Hierarchy Construction

The construction process is iterative and bottom-up, handled by `clodBuild`.

### 1. Cluster Partitioning
Clusters are grouped into larger "partitions" using `meshopt_partitionClusters`. This function uses an agglomerative clustering algorithm to group clusters that are spatially close and share many edges.
- **Function**: `meshopt_partitionClusters` [[src/partition.cpp:423]]().
- **Logic**: It builds a cluster adjacency graph where edge weights are determined by shared vertices and spatial distance [[src/partition.cpp:98-204]]().

### 2. Merging and Simplification
Each partition (group of clusters) is merged into a single temporary mesh. This mesh is then simplified back down to a target triangle count.
- **Boundary Preservation**: During simplification, vertices on the boundary of the partition are often "locked" to ensure that adjacent partitions remain watertight [[demo/nanite.cpp:71]]().
- **Error Propagation**: The simplification error is tracked and combined with the error of child clusters [[demo/clusterlod.h:37-40]]().

```mermaid
sequenceDiagram
    participant B as clodBuild
    participant P as meshopt_partitionClusters
    participant S as meshopt_simplify
    
    B->>P: Group clusters into partitions
    loop For each Partition
        B->>B: Merge partition indices
        B->>S: Simplify merged geometry
        B->>B: Generate new clusters from simplified result
        B->>B: Compute clodBounds.error
    end
    B->>B: Repeat until root reached
```

Sources: [src/partition.cpp:423-429](), [demo/nanite.cpp:111-150](), [demo/clusterlod.h:176-180]()

## Runtime LOD Selection

The "Nanite-like" behavior is achieved by selecting a cut of the DAG such that the screen-space error is below a certain threshold.

### Error Estimation
The function `boundsError` calculates the projected error in screen space.
- **Formula**: `error / distance * projection_scale`.
- **Implementation**:
  ```cpp
  float d = sqrtf(dx*dx + dy*dy + dz*dz) - bounds.radius;
  return bounds.error / (d > camera_znear ? d : camera_znear) * (camera_proj * 0.5f);
  ```
  [[demo/nanite.cpp:27-32]]().

### DAG Cut Logic
A cluster is selected for rendering if:
1. Its own screen-space error is **below** the threshold.
2. Its parent's screen-space error is **above** the threshold.

This ensures that for any view, the most detailed clusters that satisfy the error requirements are drawn.

```mermaid
flowchart TD
    Start["Evaluate Cluster"] --> ErrorCheck{"Error < Threshold?"}
    ErrorCheck -- No --> Refine["Traverse Children"]
    ErrorCheck -- Yes --> ParentCheck{"Parent Error > Threshold?"}
    ParentCheck -- No --> Coarsen["Traverse Parent"]
    ParentCheck -- Yes --> Render["Render Cluster"]
```

Sources: [demo/nanite.cpp:27-32](), [demo/nanite.cpp:141-143]()

## Integration and Demo

The `nanite.cpp` demo provides a reference implementation of the entire pipeline.

### Key Functions and File Locations
| Component | Code Entity | File |
|-----------|-------------|------|
| **Hierarchy Builder** | `clodBuild` | [demo/clusterlod.h:151]() |
| **Cluster Partitioner** | `meshopt_partitionClusters` | [src/partition.cpp:423]() |
| **Spatial Sorting** | `meshopt_spatialSortRemap` | [src/spatialorder.cpp:218]() |
| **Error Evaluation** | `boundsError` | [demo/nanite.cpp:27]() |
| **Meshlet Construction** | `meshopt_buildMeshlets` | [src/clusterizer.cpp:846]() |

Sources: [demo/nanite.cpp:41-150](), [src/partition.cpp:423](), [src/spatialorder.cpp:218](), [src/clusterizer.cpp:846]()

---

# Page: Buffer Compression

# Buffer Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gltf/fileio.cpp
- gltf/json.cpp
- src/indexcodec.cpp
- src/meshoptimizer.h
- src/vertexcodec.cpp
- src/vertexfilter.cpp

</details>



## Purpose and Overview

The Buffer Compression system provides efficient algorithms for compressing vertex and index buffers in 3D meshes. These algorithms help reduce storage size and transmission bandwidth without sacrificing decoding performance. Unlike general-purpose mesh compression libraries that prioritize compression ratio over performance, this system is designed to maintain fast GPU-friendly vertex/index layouts while still achieving high-speed decoding.

The system is implemented across several core files, primarily [src/vertexcodec.cpp:1-5]() and [src/indexcodec.cpp:1-10](), with specialized attribute filters in [src/vertexfilter.cpp:1-5]().

Sources: [src/vertexcodec.cpp:1-5](), [src/indexcodec.cpp:1-10](), [src/vertexfilter.cpp:1-5]()

## Compression Architecture

The Buffer Compression system consists of two main components: a vertex buffer codec and an index buffer codec. Both provide fast encoding and decoding operations while maintaining lossless compression (assuming input data is already quantized).

### System Component Mapping
The following diagram maps high-level compression concepts to specific code entities within the library.

```mermaid
flowchart TD
    subgraph "Vertex Pipeline (vertexcodec.cpp)"
        V_Enc["meshopt_encodeVertexBuffer"] --> V_Block["getVertexBlockSize"]
        V_Block --> V_Zig["zigzag / rotate"]
        V_Zig --> V_Bits["encodeBytesGroup"]
        V_Bits --> V_Dec["meshopt_decodeVertexBuffer"]
    end
    
    subgraph "Index Pipeline (indexcodec.cpp)"
        I_Enc["meshopt_encodeIndexBuffer"] --> I_FIFO["EdgeFifo / VertexFifo"]
        I_FIFO --> I_VByte["encodeVByte"]
        I_VByte --> I_Dec["meshopt_decodeIndexBuffer"]
    end

    subgraph "Filter Pipeline (vertexfilter.cpp)"
        F_Oct["meshopt_encodeFilterOct"]
        F_Quat["meshopt_encodeFilterQuat"]
        F_Exp["meshopt_encodeFilterExp"]
    end

    V_Dec -.-> F_Oct
```
Sources: [src/vertexcodec.cpp:125-147](), [src/vertexcodec.cpp:149-164](), [src/indexcodec.cpp:19-21](), [src/indexcodec.cpp:80-88](), [src/vertexfilter.cpp:77-110]()

The compression pipeline is designed to work in stages:
1.  **Preparation**: Input data is prepared through quantization, filtering, and optimal vertex ordering.
2.  **Encoding**: The prepared data is encoded using specialized algorithms.
3.  **Optional external compression**: The encoded data can be further compressed with general-purpose compressors like `zstd` or `deflate`.

## Vertex Buffer Compression

The vertex buffer compression algorithm works by exploiting the spatial coherence of vertex data. It processes data in blocks (defined by `kVertexBlockSizeBytes` and `kVertexBlockMaxSize`) to ensure efficient cache usage during decoding [src/vertexcodec.cpp:128-129]().

### Delta and Zigzag Encoding
Vertices are encoded as deltas from previous vertices. The library uses `zigzag` encoding [src/vertexcodec.cpp:154-159]() to map signed integers to unsigned integers, making them more suitable for bit-packing. For 4-byte data, a bit rotation via `rotate` [src/vertexcodec.cpp:149-152]() is often applied to move the sign bit and improve compression.

### Byte Group Encoding
After delta encoding, the resulting data is further encoded using byte groups of 16 bytes (`kByteGroupSize`) [src/vertexcodec.cpp:130](). The encoder selects the most efficient bit representation (0, 1, 2, 4, or 8 bits) for each group [src/vertexcodec.cpp:135-136]().

For details, see [Vertex Buffer Compression](#4.1).

Sources: [src/vertexcodec.cpp:128-136](), [src/vertexcodec.cpp:149-164]()

## Index Buffer Compression

The index buffer compression algorithm is optimized for triangle lists and leverages triangle coherence. It employs two main strategies:

1.  **Edge FIFO**: A 16-entry buffer (`EdgeFifo`) tracks recent edges to encode triangles that share edges with recently processed ones [src/indexcodec.cpp:20]().
2.  **Vertex FIFO**: A 16-entry buffer (`VertexFifo`) tracks recently used vertices to encode them with fewer bits [src/indexcodec.cpp:19]().

The algorithm uses `encodeVByte` [src/indexcodec.cpp:80-88]() to store remaining indices using variable-length encoding. For sequential data like line lists, `meshopt_encodeIndexSequence` provides a specialized delta-encoding scheme.

For details, see [Index Buffer Compression](#4.2).

Sources: [src/indexcodec.cpp:19-21](), [src/indexcodec.cpp:80-88]()

## Vertex Attribute Filtering

Specialized filters are provided for data that doesn't compress well with simple delta encoding, such as normals or floating-point values.

-   **Octahedral Encoding**: `meshopt_encodeFilterOct` compresses 3D unit vectors into 2D octahedral coordinates [src/vertexfilter.cpp:77-108]().
-   **Quaternion Encoding**: `meshopt_encodeFilterQuat` optimizes 4D rotations [src/vertexfilter.cpp:110-148]().
-   **Exponential Encoding**: `meshopt_encodeFilterExp` handles floating-point data by sharing exponents [src/vertexfilter.cpp:150-172]().

For details, see [Vertex Attribute Filtering](#4.3).

Sources: [src/vertexfilter.cpp:77-172]()

## SIMD Optimized Decoding

The decoding process is heavily optimized using SIMD instructions. The library includes a dispatch mechanism that selects the best implementation at compile-time or runtime based on the target architecture [src/vertexcodec.cpp:7-72]().

### SIMD Architecture Support
| Platform | Macro Trigger | Instruction Set |
| :--- | :--- | :--- |
| x86/x64 | `SIMD_SSE` | SSSE3 [src/vertexcodec.cpp:11-13]() |
| x86/x64 (Exp) | `SIMD_AVX` | AVX512 VBMI2 [src/vertexcodec.cpp:15-19]() |
| ARM | `SIMD_NEON` | NEON [src/vertexcodec.cpp:35-37]() |
| WebAssembly | `SIMD_WASM` | WASM SIMD128 [src/vertexcodec.cpp:45-51]() |

The vertex decoder uses these instructions to process 16-byte groups in parallel, reaching speeds of several GB/s on modern hardware.

Sources: [src/vertexcodec.cpp:7-72](), [src/vertexfilter.cpp:7-38]()

## Compatibility and Versioning

The library maintains compatibility through versioned headers. The vertex codec uses `kVertexHeader` (0xa0) and `gEncodeVertexVersion` [src/vertexcodec.cpp:123-125](). The index codec uses `kIndexHeader` (0xe0) and `kSequenceHeader` (0xd0) [src/indexcodec.cpp:13-14]().

To ensure long-term stability of compressed assets, users can pin the encoding version using `meshopt_encodeVertexVersion` and `meshopt_encodeIndexVersion`.

Sources: [src/vertexcodec.cpp:123-125](), [src/indexcodec.cpp:13-17]()

---

# Page: Vertex Buffer Compression

# Vertex Buffer Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/meshoptimizer.h
- src/vertexcodec.cpp
- src/vertexfilter.cpp

</details>



Vertex Buffer Compression in the meshoptimizer library is a specialized system for efficiently encoding 3D mesh vertex data to reduce bandwidth and storage requirements. This page explains the underlying algorithms, the byte-stream format, and the SIMD-accelerated implementation.

## Overview

The vertex buffer compression system is designed for fast decompression with a small memory footprint. It is a lossless codec that preserves the exact binary representation of vertex data. It performs best when vertices have been reordered for vertex fetch efficiency via `meshopt_optimizeVertexFetch` [src/meshoptimizer.h:131-139]() and quantized to integer or fixed-point formats.

```mermaid
flowchart LR
    subgraph "Input Data"
        Vertices["Original Vertex Buffer"]
    end
    
    subgraph "Compression Pipeline (meshopt_encodeVertexBuffer)"
        Transpose["Byte-wise Transpose"] --> 
        Delta["Zigzag/Delta Encoding"] --> 
        BitPack["Bit Packing (0,1,2,4,8 bits)"]
    end
    
    subgraph "Output Data"
        CompressedVB["Compressed Vertex Buffer"]
    end
    
    Vertices --> Transpose
    BitPack --> CompressedVB
```

Sources: [src/vertexcodec.cpp:325-357](), [src/meshoptimizer.h:290-308]()

## Data Structure and Block Format

The algorithm processes vertices in blocks to maintain high cache locality and facilitate SIMD decoding.

### Block Layout
- **Header**: A single byte `kVertexHeader` (0xa0) containing the format version [src/vertexcodec.cpp:123-126]().
- **Vertex Blocks**: Vertices are grouped into blocks. The block size is calculated based on `vertex_size` to fit within internal scratch limits (typically up to 256 vertices) [src/vertexcodec.cpp:128-129](), [src/vertexcodec.cpp:140-147]().
- **Byte Groups**: Within a block, data is transposed so that the first bytes of all vertices are grouped together, followed by the second bytes, etc. These are processed in groups of 16 bytes (`kByteGroupSize`) [src/vertexcodec.cpp:130-130]().

### Bit Packing Levels
The codec uses variable bit-width encoding for each 16-byte group. Version 1 supports five bit-widths [src/vertexcodec.cpp:136-136]():
- **0 bits**: All values in the group are zero.
- **1 bit**: Values are 0 or 1.
- **2 bits**: Values range 0-3.
- **4 bits**: Values range 0-15.
- **8 bits**: Full byte values (no compression).

Sources: [src/vertexcodec.cpp:123-147]()

## Encoding Implementation

The encoding process is handled by `meshopt_encodeVertexBuffer` and `meshopt_encodeVertexBufferLevel` [src/meshoptimizer.h:290-308]().

### Key Functions
- `zigzag`: Converts signed integers to unsigned to make them amenable to bit packing [src/vertexcodec.cpp:154-158]().
- `encodeBytesGroup`: Packs 16 bytes into the destination buffer based on the selected bit width [src/vertexcodec.cpp:210-281]().
- `getVertexBlockSize`: Determines the number of vertices per block based on the vertex stride [src/vertexcodec.cpp:140-147]().

### Compression Levels (0-3)
The `level` parameter in `meshopt_encodeVertexBufferLevel` [src/vertexcodec.cpp:582-595]() controls the search for optimal delta encoding:
- **Level 0**: No delta encoding.
- **Level 1-3**: Increasingly exhaustive search for the best "base" vertex to delta against, using different rotation and component-wise delta strategies [src/vertexcodec.cpp:428-550]().

```mermaid
classDiagram
    class VertexEncoder {
        +meshopt_encodeVertexBuffer()
        +meshopt_encodeVertexBufferLevel()
        -encodeBytesGroup()
        -encodeBytesGroupMeasure()
        -zigzag()
    }
    class VertexDecoder {
        +meshopt_decodeVertexBuffer()
        -decodeBytesGroup()
        -unzigzag()
    }
    VertexEncoder ..> VertexDecoder : "Format: kVertexHeader + Blocks"
```

Sources: [src/vertexcodec.cpp:154-281](), [src/vertexcodec.cpp:582-595]()

## Decoding and SIMD Acceleration

Decompression is performed by `meshopt_decodeVertexBuffer` [src/meshoptimizer.h:310-318](). The library provides highly optimized SIMD paths for SSE, AVX, NEON, and WASM.

### SIMD Dispatch Mechanism
The decoder detects CPU features at runtime (or compile-time for WASM) and selects the appropriate path [src/vertexcodec.cpp:7-72]().

- **SSE**: Uses `SSSE3` (specifically `_mm_shuffle_epi8`) for fast byte shuffling and bit unpacking [src/vertexcodec.cpp:773-813]().
- **NEON**: Uses `vqsubq_u8` and `vshlq_u8` for ARM architectures [src/vertexcodec.cpp:1030-1064]().
- **WASM**: Implements similar logic using `wasm_i8x16_shuffle` [src/vertexcodec.cpp:1153-1188]().

### Decompression Flow
1. **Control Byte Parsing**: Read the bit-width mode for the next 16-byte group [src/vertexcodec.cpp:665-675]().
2. **Bit Unpacking**: Expand 1, 2, or 4-bit data back to full bytes using SIMD shuffles or lookup tables [src/vertexcodec.cpp:773-813]().
3. **Delta/Zigzag Reversal**: Apply `unzigzag` and accumulate deltas to recover original values [src/vertexcodec.cpp:160-164]().
4. **Untranspose**: Move bytes from the group-contiguous format back into the interleaved vertex structure [src/vertexcodec.cpp:732-748]().

Sources: [src/vertexcodec.cpp:7-72](), [src/vertexcodec.cpp:642-760](), [src/vertexcodec.cpp:773-1304]()

## Vertex Attribute Filtering

While the core codec handles raw bytes, `meshoptimizer` provides "filters" in `vertexfilter.cpp` to further optimize specific data types before or after compression.

- **Octahedral Encoding (`meshopt_decodeFilterOct`)**: Compresses 3D normals into 2D octahedral coordinates [src/vertexfilter.cpp:77-108]().
- **Quaternion Encoding (`meshopt_decodeFilterQuat`)**: Encodes unit quaternions using the "smallest three" components [src/vertexfilter.cpp:110-148]().
- **Exponential Encoding (`meshopt_decodeFilterExp`)**: A specialized floating-point filter that stores a shared exponent for components [src/vertexfilter.cpp:150-172]().

These filters are dispatched via `dispatchSimd`, which handles the bulk of the processing using SIMD while processing the tail of the buffer with a scalar fallback [src/vertexfilter.cpp:217-241]().

```mermaid
flowchart TD
    subgraph "Filter Pipeline (vertexfilter.cpp)"
        Input["Compressed/Quantized Data"] --> 
        Dispatch["dispatchSimd()"]
        Dispatch --> SSE["SSE Path"]
        Dispatch --> NEON["NEON Path"]
        Dispatch --> Scalar["Scalar Fallback"]
        SSE --> Output["Filtered Vertex Buffer"]
        NEON --> Output
        Scalar --> Output
    end
```

Sources: [src/vertexfilter.cpp:77-241](), [src/meshoptimizer.h:320-348]()

## API Summary

### Encoding
- `meshopt_encodeVertexBuffer`: Encodes vertex data into a compressed format [src/meshoptimizer.h:290-297]().
- `meshopt_encodeVertexBufferBound`: Calculates the worst-case size required for the compressed buffer [src/meshoptimizer.h:299-299]().
- `meshopt_encodeVertexVersion`: Sets the version of the encoder to use (default is 1) [src/meshoptimizer.h:301-301]().

### Decoding
- `meshopt_decodeVertexBuffer`: Decodes compressed data into a destination vertex buffer [src/meshoptimizer.h:310-318]().
- `meshopt_decodeVertexVersion`: Returns the version of the encoded data [src/meshoptimizer.h:303-303]().

Sources: [src/meshoptimizer.h:290-318]()

---

# Page: Index Buffer Compression

# Index Buffer Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gltf/fileio.cpp
- gltf/json.cpp
- src/clusterizer.cpp
- src/indexcodec.cpp
- src/meshletcodec.cpp
- src/meshoptimizer.h
- src/spatialorder.cpp

</details>



Index Buffer Compression in meshoptimizer provides a highly efficient method for compressing index data used in triangle lists, typically achieving compression ratios of 1.5-4x compared to raw indices (5-10 bits per triangle). This system is specifically designed for GPU-ready 3D meshes and complements the vertex buffer compression system. For information about vertex compression, see Vertex Buffer Compression.

## Compression Approach

The index buffer compression algorithm is based on research by Fabian Giesen (2013) and Conor Stokes (2014), focusing on exploiting patterns in indexed triangle meshes. The algorithm uses a combination of delta encoding, FIFO caches, and pattern recognition to achieve high compression ratios while maintaining fast decode speeds.

Title: Index Compression Data Flow
```mermaid
flowchart LR
    subgraph "Index Buffer Compression"
        Input["Raw Index Data"] --> Optimization["meshopt_optimizeVertexCache"]
        Optimization --> IndexEncoder["meshopt_encodeIndexBuffer"]
        IndexEncoder --> Output["Compressed Index Data"]
        IndexEncoder --> |"uses"| EdgeFIFO["EdgeFifo"]
        IndexEncoder --> |"uses"| VertexFIFO["VertexFifo"]
        IndexEncoder --> |"uses"| DeltaEncoding["encodeVByte"]
    end
```

Sources: [src/indexcodec.cpp:160-161](), [src/meshoptimizer.h:239-241](), [src/indexcodec.cpp:8-10]()

### Key Features

- Achieves compression to approximately 1-1.5 bytes per triangle (5-10 bits per index).
- Fast decompression, optimized for modern CPU architectures.
- Maintains triangle order from the original mesh.
- Supports both 16-bit and 32-bit index formats.
- Safe for untrusted input with bounds checking.

## Compression Algorithm Details

The index buffer compression algorithm uses multiple techniques working together to achieve high compression ratios:

Title: Compression Logic
```mermaid
flowchart TD
    subgraph "Index Compression Algorithm"
        Input["Input Index Buffer"] --> A["Triangle Pattern Analysis"]
        A --> B["getEdgeFifo"]
        A --> C["getVertexFifo"]
        B --> D{"Found in Edge FIFO?"}
        D -- "Yes" --> E["Encode Edge FIFO Reference"]
        D -- "No" --> F["Triangle Encoding"]
        C --> F
        F --> G["encodeIndex (Delta)"]
        E --> H["encodeIndex (Delta)"]
        G --> Output["Compressed Data"]
        H --> Output
    end
```

Sources: [src/indexcodec.cpp:165-338]()

### FIFO Caches

The algorithm uses two types of FIFO (First-In-First-Out) caches to exploit patterns in meshes:

1.  **Edge FIFO**: Tracks the 16 most recently used edges in the mesh [src/indexcodec.cpp:20]().
2.  **Vertex FIFO**: Tracks the 16 most recently used vertices in the mesh [src/indexcodec.cpp:19]().

These caches help identify patterns like strips, fans, and other common mesh configurations, allowing them to be encoded efficiently.

Title: FIFO Cache Interaction
```mermaid
flowchart LR
    subgraph "FIFO Caches"
        Edge["EdgeFifo (16 entries)"]
        Vertex["VertexFifo (16 entries)"]
        
        NewTriangle["New Triangle"] --> FindEdge{"getEdgeFifo"}
        FindEdge -- "Yes" --> EncodeEdgeRef["Encode Edge Reference"]
        FindEdge -- "No" --> CheckVertices["getVertexFifo"]
        
        EncodeEdgeRef --> UpdateCaches["Update FIFOs"]
        CheckVertices --> EncodeVertices["Encode Vertex References"]
        EncodeVertices --> UpdateCaches
        
        UpdateCaches --> |"pushEdgeFifo"| Edge
        UpdateCaches --> |"pushVertexFifo"| Vertex
    end
```

Sources: [src/indexcodec.cpp:19-21](), [src/indexcodec.cpp:40-84]()

### Delta Encoding

For indices that can't be efficiently encoded through FIFO caches, the algorithm uses delta encoding:

1.  Compute the delta between the current index and the last encoded index [src/indexcodec.cpp:118-119]().
2.  Apply zigzag encoding to make small deltas (both positive and negative) encode efficiently [src/indexcodec.cpp:119]().
3.  Store the result using variable-byte encoding (`encodeVByte`) for compact representation [src/indexcodec.cpp:80-88]().

This approach is particularly effective because properly optimized meshes often have good cache locality, leading to small deltas between consecutive indices.

Sources: [src/indexcodec.cpp:116-130]()

## Meshlet Encoding (Specialized)

For modern GPU architectures using mesh shaders, `meshletcodec.cpp` provides specialized encoding via `meshopt_encodeMeshlet`. This codec is optimized for small batches of geometry (meshlets) and uses a more aggressive grouped varint scheme for vertex indices and a bit-packed 4-bit code system for triangles.

### Meshlet Triangle Encoding
Triangles within a meshlet are encoded using 4-bit codes. The encoder uses an `EdgeFifo8` (8 entries) to find edge reuse. If an edge is found, it encodes the reuse; otherwise, it encodes a "restart" which may involve explicit vertex indices or "next" vertex references [src/meshletcodec.cpp:108-195]().

### Meshlet Vertex Encoding
Vertices are encoded using a grouped varint scheme. Every 4 vertices are grouped, and 2 bits per value indicate if the delta uses 0, 1, 2, or 3 bytes [src/meshletcodec.cpp:197-240]().

Sources: [src/meshletcodec.cpp:108-240](), [src/meshoptimizer.h:608-615]()

## API Reference

The index buffer compression system exposes several key functions:

| Function | Description |
|----------|-------------|
| `meshopt_encodeIndexBuffer` | Encodes an index buffer into a compressed format [src/indexcodec.cpp:159]() |
| `meshopt_encodeIndexBufferBound` | Computes the maximum size of compressed data [src/indexcodec.cpp:561]() |
| `meshopt_decodeIndexBuffer` | Decodes a compressed index buffer [src/indexcodec.cpp:376]() |
| `meshopt_encodeIndexSequence` | Encodes a generic index sequence (arbitrary topology) [src/indexcodec.cpp:577]() |
| `meshopt_encodeMeshlet` | Specialized compression for meshlet data [src/meshletcodec.cpp:635]() |

Sources: [src/meshoptimizer.h:239-286](), [src/meshoptimizer.h:608-620]()

## Implementation Details

### Code Structure

The implementation uses several key components:

1.  **FIFO Caches**:
    - `VertexFifo`: A 16-entry array tracking recently used vertices [src/indexcodec.cpp:19]().
    - `EdgeFifo`: A 16-entry array tracking recently used edges (vertex pairs) [src/indexcodec.cpp:20]().
2.  **Encoding Tables**:
    - `kCodeAuxEncodingTable`: Table for efficient encoding of common patterns [src/indexcodec.cpp:22-25]().
3.  **Helper Functions**:
    - `encodeVByte`/`decodeVByte`: Variable-byte encoding for compact representation [src/indexcodec.cpp:80-114]().
    - `encodeIndex`/`decodeIndex`: Delta encoding/decoding of indices [src/indexcodec.cpp:116-130]().

Sources: [src/indexcodec.cpp:19-130]()

### Encoding Format

The index buffer is encoded as:

1.  A header byte (`kIndexHeader | version`) [src/indexcodec.cpp:171]().
2.  A series of code bytes (one per triangle) [src/indexcodec.cpp:185]().
3.  Variable-length data for indices that can't be encoded via FIFOs [src/indexcodec.cpp:186]().
4.  A 16-byte encoding table [src/indexcodec.cpp:195]().

Each triangle is encoded either by:
-   A reference to an edge in the edge FIFO plus a third vertex.
-   Full encoding of three vertices (with references to FIFO where possible).

Sources: [src/indexcodec.cpp:13-16](), [src/indexcodec.cpp:177-338]()

## Best Practices

For maximum compression efficiency:

1.  **Optimize for vertex cache first**: Use `meshopt_optimizeVertexCache` before compression [src/meshoptimizer.h:134]().
2.  **Optimize for vertex fetch**: Use `meshopt_optimizeVertexFetch` to improve locality [src/meshoptimizer.h:161]().
3.  **Use 16-bit indices when possible**: For meshes with fewer than 65536 vertices.

Title: Recommended Pipeline
```mermaid
flowchart LR
    Input["Raw Mesh"] --> VCache["meshopt_optimizeVertexCache"]
    VCache --> VFetch["meshopt_optimizeVertexFetch"]
    VFetch --> Compress["meshopt_encodeIndexBuffer"]
    Compress --> Store["Store/Transmit"]
    Store --> Decompress["meshopt_decodeIndexBuffer"]
    Decompress --> Render["Render"]
```

Sources: [src/meshoptimizer.h:236-237]()

## Version Compatibility

The library supports multiple encoding versions:
-   Version 0: Compatible with all library versions.
-   Version 1: Enhanced compression (default), optimizes strip-like sequences by encoding `last-1` and `last+1` [src/indexcodec.cpp:220-227]().

Sources: [src/indexcodec.cpp:16-17](), [src/meshoptimizer.h:246-247]()

---

# Page: Vertex Attribute Filtering

# Vertex Attribute Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/meshoptimizer.h
- src/quantization.cpp
- src/vertexcodec.cpp
- src/vertexfilter.cpp

</details>



Vertex Attribute Filtering is a specialized system in the meshoptimizer library that provides efficient encoding and decoding of specific vertex attribute types. It implements specialized algorithms for handling normal vectors, quaternions, colors, and floating-point values with optimal precision and compression characteristics.

These filters are typically applied to data before it is processed by the general Vertex Buffer Compression stage.

## Overview

Vertex attributes such as normal vectors and quaternions have special properties (like unit length) that can be exploited for more efficient compression. The Vertex Attribute Filtering system provides algorithms that:

1. Preserve important mathematical properties of these attributes.
2. Optimize the precision-to-bits ratio by using specialized encoding schemes.
3. Provide SIMD-accelerated implementations for fast decoding.

```mermaid
flowchart TB
    subgraph "meshopt_VertexFilters"
        OctFilter["meshopt_encodeFilterOct\n(Normals/Tangents)"]
        QuatFilter["meshopt_encodeFilterQuat\n(Rotations)"]
        ExpFilter["meshopt_encodeFilterExp\n(Float Data)"]
        ColorFilter["meshopt_encodeFilterColor\n(RGBA Colors)"]
    end
    
    RawData["Raw Vertex Stream"] --> FilterSelection["Filter Selection"]
    FilterSelection --> OctFilter & QuatFilter & ExpFilter & ColorFilter
    OctFilter & QuatFilter & ExpFilter & ColorFilter --> EncodedData["Filtered Data"]
    EncodedData --> VertexCodec["meshopt_encodeVertexBuffer"]
```

Sources: [src/meshoptimizer.h:425-460](), [src/vertexfilter.cpp:75-213]()

## Filter Types

### Octahedral Normal Encoding
Octahedral encoding maps unit vectors (normals/tangents) from a 3D sphere to a 2D plane. This preserves the unit-length property more effectively than simple component-wise quantization.

*   **Implementation**: Reconstructs the `z` component using the formula `z = 1 - |x| - |y|` and then performs a folding operation for the negative hemisphere.
*   **Precision**: Supported for both 8-bit (`T=unsigned char`) and 16-bit (`T=unsigned short`) components.
*   **Functions**: `meshopt_encodeFilterOct` and `meshopt_decodeFilterOct`.

Sources: [src/vertexfilter.cpp:78-108](), [src/meshoptimizer.h:425-427]()

### Quaternion Encoding
Quaternions are encoded by dropping the largest component (to be reconstructed via the unit-length property $\sum q_i^2 = 1$) and quantizing the remaining three.

*   **Logic**: The index of the dropped component is stored in the lowest 2 bits of the fourth component.
*   **Scaling**: Uses a shared scale factor to maximize the use of the 16-bit range.
*   **Functions**: `meshopt_encodeFilterQuat` and `meshopt_decodeFilterQuat`.

Sources: [src/vertexfilter.cpp:110-148](), [src/meshoptimizer.h:436-438]()

### Exponential Encoding
This filter is designed for floating-point data where values share a similar dynamic range or where bit-exactness isn't required but relative precision is.

*   **Mechanism**: It encodes values using a shared 8-bit exponent and a 24-bit integer mantissa per value.
*   **Functions**: `meshopt_encodeFilterExp` and `meshopt_decodeFilterExp`.

Sources: [src/vertexfilter.cpp:150-172](), [src/meshoptimizer.h:447-449]()

### Color Encoding (YCoCg-R)
For RGBA color data, the library can use the YCoCg-R color space, which provides better decorrelation than RGB.

*   **Logic**: Converts RGB to Luminance (Y) and Chrominance (Co, Cg).
*   **Alpha**: The alpha channel is preserved, but its high bit is used to store scaling information for the color components.
*   **Functions**: `meshopt_encodeFilterColor` and `meshopt_decodeFilterColor`.

Sources: [src/vertexfilter.cpp:174-213](), [src/meshoptimizer.h:458-460]()

## Implementation Architecture

The system utilizes a `dispatchSimd` mechanism to select the fastest available implementation at runtime.

```mermaid
flowchart TD
    API["meshopt_decodeFilterOct/Quat/Exp/Color"] --> Dispatch["dispatchSimd<T>"]
    
    subgraph "SIMD Dispatcher"
        Dispatch -->|Check Defines| SSE["SIMD_SSE (SSE2/SSSE3)"]
        Dispatch -->|Check Defines| NEON["SIMD_NEON"]
        Dispatch -->|Check Defines| WASM["SIMD_WASM"]
        Dispatch -->|Fallback| Scalar["Scalar Implementation"]
    end

    Scalar --> S_Algo["Loop-based reconstruction"]
    SSE --> SSE_Algo["_mm_add_epi16 / _mm_shuffle_epi8"]
    NEON --> N_Algo["vaddq_s16 / vqrdmulhq_s16"]
    WASM --> W_Algo["wasm_i16x8_add / wasm_v128_bitselect"]
```

### SIMD Dispatch Mechanism
The `dispatchSimd` function handles the bulk of the processing using SIMD vectors and then processes any remaining "tail" elements (less than 4 vertices) using a temporary buffer to ensure memory safety.

Sources: [src/vertexfilter.cpp:217-241](), [src/vertexfilter.cpp:7-67]()

### Precision Utilities
The library also provides standalone quantization utilities in `quantization.cpp` for manual attribute handling:
*   `meshopt_quantizeHalf` / `meshopt_dequantizeHalf`: IEEE 754 half-precision (16-bit) floats.
*   `meshopt_quantizeFloat`: Reduces the precision of a 32-bit float by masking mantissa bits.

Sources: [src/quantization.cpp:12-76]()

## Integration in the Pipeline

Filtering is typically the first step in the compression sequence. In `gltfpack`, the choice of filter is determined by the attribute's semantic.

| Attribute | Recommended Filter | gltfpack Flag |
| :--- | :--- | :--- |
| **Normal / Tangent** | Octahedral | `-nrm`, `-atn` |
| **Rotation** | Quaternion | (Automatic for animations) |
| **Color** | Color (YCoCg-R) | (Automatic for vertex colors) |
| **Custom Attributes** | Exponential | (Beneficial for high-range floats) |

### Example Data Flow
1.  **Input**: Raw `float3` normals.
2.  **Filter**: `meshopt_encodeFilterOct` converts them to `int16_t` octahedral pairs.
3.  **Compress**: `meshopt_encodeVertexBuffer` applies delta-encoding and bit-packing to the resulting `int16_t` stream.
4.  **Result**: High-density storage with fast GPU-side or CPU-side reconstruction.

Sources: [src/vertexcodec.cpp:123-140](), [src/vertexfilter.cpp:649-655]()

## Summary Table

| Filter | Data Type | Bytes/Attr (Before) | Bytes/Attr (After) | Key Benefit |
| :--- | :--- | :--- | :--- | :--- |
| **Oct8** | `char[4]` | 12 (float3) | 2 | Sphere-mapped unit vectors |
| **Oct16** | `short[4]` | 12 (float3) | 4 | High-precision unit vectors |
| **Quat12** | `short[4]` | 16 (float4) | 8 | Unit-length rotation preservation |
| **Exp** | `uint32[N]` | 4 * N | 4 * N | Dynamic range float compression |
| **Color** | `uchar[4]` | 4 | 4 | Decorrelated color channels |

Sources: [src/meshoptimizer.h:425-460](), [src/vertexfilter.cpp:75-213]()

---

# Page: gltfpack Tool

# gltfpack Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extern/cgltf.h
- extern/fast_obj.h
- extern/sdefl.h
- gltf/README.md
- gltf/gltfpack.cpp
- gltf/gltfpack.h
- gltf/parsegltf.cpp
- gltf/parseobj.cpp

</details>



gltfpack is a command-line utility for optimizing glTF 3D asset files to reduce download size and improve loading and rendering performance. It serves as a practical application of the meshoptimizer library's optimization algorithms for real-world 3D content.

For information about the core mesh optimization algorithms, see [Core Mesh Optimization Library](#2). For detailed information about the mesh processing within gltfpack, see [Mesh Processing in gltfpack](#5.1).

## Overview

gltfpack transforms glTF, GLB, or OBJ files by applying a series of optimizations:

- Mesh geometry optimization for vertex cache and fetch efficiency.
- Quantization of vertex attributes to reduce memory footprint.
- Mesh simplification to reduce triangle count.
- Mesh merging and deduplication to reduce draw calls and redundant data.
- Animation optimization through resampling and quantization.
- Optional texture compression using Basis Universal (KTX2) or WebP.
- Optional buffer compression using meshoptimizer codecs (`EXT_meshopt_compression`).

The tool produces standard glTF/GLB files that can be loaded by any compliant glTF loader, optionally using extensions like `KHR_mesh_quantization` or `EXT_meshopt_compression` for advanced optimizations.

Sources: [gltf/README.md:1-26](), [gltf/gltfpack.h:1-9]()

## Architecture

gltfpack follows a pipeline-based architecture where the input file is processed through multiple optimization stages before serialization to the output format.

### High-Level Architecture Diagram

```mermaid
flowchart TB
    Input["Input File\n(glTF/GLB/OBJ)"] --> Parser["File Parser\n(parseGltf / parseObj)"]
    Parser --> CoreProcessor["Core Processor\n(process)"]
    
    subgraph "CoreProcessor"
        ParsedData["Parsed Scene Data\n(Mesh / Animation vectors)"] --> MeshOpt["Mesh Optimization\n(processMesh)"]
        MeshOpt --> AnimOpt["Animation Optimization\n(processAnimation)"]
        AnimOpt --> MatOpt["Material Processing\n(optimizeMaterials)"]
        MatOpt --> TextOpt["Texture Processing\n(optimizeTextures)"]
    end
    
    CoreProcessor --> Serializer["glTF Serializer\n(writeGltf / writeGlb)"]
    Serializer --> Output["Output File\n(glTF/GLB)"]
    
    Settings["Settings struct"] --> CoreProcessor
    Settings --> Serializer
```

Sources: [gltf/gltfpack.cpp:1010-1093](), [gltf/gltfpack.cpp:344-953](), [gltf/gltfpack.h:318-327]()

### Processing Pipeline

```mermaid
flowchart LR
    subgraph "Input Processing"
        Parse["Parse Input File"] --> Extract["Extract Meshes & Animations"]
    end
    
    subgraph "Mesh Processing"
        Analyze["Analyze Meshes"] --> Deduplicate["dedupMeshes"]
        Deduplicate --> Merge["mergeMeshes"]
        Merge --> Quantize["Quantization"]
        Quantize --> Simplify["meshopt_simplify"]
        Simplify --> OptimizeVC["meshopt_optimizeVertexCache"]
        OptimizeVC --> OptimizeVF["meshopt_optimizeVertexFetch"]
    end
    
    subgraph "Animation Processing"
        ProcessAnim["processAnimation"] --> ResampleAnim["Resample & Quantize"]
    end
    
    subgraph "Texture Processing"
        AnalyzeTex["analyzeMaterials"] --> OptimizeTex["optimizeTextures"]
        OptimizeTex --> CompressTex["Compress (BasisU/WebP)"]
    end
    
    subgraph "Output Generation"
        GenBuffers["finalizeBufferViews"] --> Compress["compressVertexStream"]
        Compress --> SerializeGLTF["writeJSON"]
    end
    
    Extract --> Analyze
    Extract --> ProcessAnim
    OptimizeVF --> GenBuffers
    ResampleAnim --> GenBuffers
    CompressTex --> SerializeGLTF
```

Sources: [gltf/gltfpack.cpp:344-953](), [gltf/gltfpack.h:325-348]()

## Key Components

### Settings

The `Settings` structure controls the behavior of gltfpack, with numerous options to customize the optimization process.

```cpp
struct Settings {
    // Quantization parameters
    int pos_bits;     // Position quantization bits (default: 14)
    int tex_bits;     // Texture coordinate quantization bits (default: 12)
    int nrm_bits;     // Normal quantization bits (default: 8)
    int col_bits;     // Color quantization bits (default: 8)
    
    // Animation parameters
    int trn_bits;     // Translation quantization bits (default: 16)
    int rot_bits;     // Rotation quantization bits (default: 12)
    int scl_bits;     // Scale quantization bits (default: 16)
    int anim_freq;    // Animation sampling frequency (default: 30)
    
    // Mesh processing options
    bool mesh_dedup;  // Deduplicate meshes (default: true)
    bool mesh_merge;  // Merge meshes (default: false)
    float simplify_ratio; // Mesh simplification ratio (default: 1.0)
    
    // Texture options
    bool texture_ktx2; // Convert textures to KTX2 with BasisU (default: false)
    bool texture_webp; // Convert textures to WebP (default: false)
    
    // Compression options
    bool quantize;    // Quantize attributes (default: true)
    bool compress;    // Use meshopt compression (default: false)
    
    // Other options
    bool keep_nodes;  // Keep named nodes (default: false)
    int verbose;      // Verbosity level (default: 0)
};
```

Sources: [gltf/gltfpack.h:120-181](), [gltf/gltfpack.cpp:1195-1219]()

### Command-Line Interface 

gltfpack exposes its functionality through a command-line interface, where the user can specify input/output files and various optimization settings.

| Option | Description | Default Value |
|--------|-------------|---------------|
| `-i <file>` | Input file (glTF, GLB or OBJ) | Required |
| `-o <file>` | Output file (glTF or GLB) | Required |
| `-c` | Compress meshes using `EXT_meshopt_compression` | Off |
| `-cc` | Use more aggressive compression | Off |
| `-si <value>` | Simplify meshes with target ratio (default: 1; range: 0..1) | 1 |
| `-tc` | Compress textures using KTX2 with BasisU | Off |
| `-tw` | Compress textures using WebP | Off |
| `-mi` | Use mesh instancing (`EXT_mesh_gpu_instancing`) | Off |
| `-kn` | Keep named nodes and meshes | Off |

Sources: [gltf/README.md:45-64](), [gltf/gltfpack.cpp:1010-1193]()

## Processing Flow

The main processing function `process` in [gltf/gltfpack.cpp:344-953]() handles the transformation of input data into an optimized output:

1.  **Parse Input File**: Load and parse the input file (GLTF/OBJ) using `parseGltf` or `parseObj`.
2.  **Scene Analysis**: Mark scenes and animated nodes to determine what can be merged or removed.
3.  **Material Optimization**: Merge materials and analyze requirements (e.g., if tangents are needed).
4.  **Mesh Optimization**:
    - Deduplicate meshes with `dedupMeshes`.
    - Merge meshes with `mergeMeshes` to reduce draw calls.
    - Process each individual mesh via `processMesh` (simplification, optimization).
5.  **Animation Processing**: Resample and quantize tracks via `processAnimation`.
6.  **Texture Processing**: Analyze, resize, and optionally compress images.
7.  **Serialization**: Write the final JSON and binary buffers, applying meshoptimizer codecs if requested.

Sources: [gltf/gltfpack.cpp:344-953](), [gltf/gltfpack.cpp:1010-1193]()

## Buffer Optimization and Compression

gltfpack optimizes buffers in multiple ways:

1.  **Vertex Cache Optimization**: Reorders indices to improve GPU vertex cache hit rate.
2.  **Vertex Fetch Optimization**: Rearranges vertices to improve memory access patterns.
3.  **Quantization**: Reduces precision of vertex attributes (positions, normals, UVs) to save space.
4.  **Compression**: Optional compression using `compressVertexStream` and `compressIndexStream` which wrap core meshoptimizer codecs.

The `BufferView` system manages different types of buffers:

```mermaid
classDiagram
    class BufferView {
        +Kind kind
        +Filter filter
        +Compression compression
        +size_t stride
        +std::string data
        +size_t bytes
    }
    
    BufferView --> "Kind" : has
    BufferView --> "Compression" : has
    
    class Kind {
        <<enumeration>>
        Kind_Vertex
        Kind_Index
        Kind_Skin
        Kind_Time
        Kind_Keyframe
        Kind_Instance
        Kind_Image
    }
    
    class Compression {
        <<enumeration>>
        Compression_None
        Compression_Attribute
        Compression_Index
        Compression_IndexSequence
    }
```

Sources: [gltf/gltfpack.h:275-306](), [gltf/gltfpack.cpp:26-77]()

## Texture Compression

gltfpack supports texture compression using Basis Universal to create KTX2 textures or WebP for standard web compatibility.

For details, see [Material and Texture Processing](#5.2) and [Basis Universal Texture Compression](#5.4).

Sources: [gltf/gltfpack.h:112-118](), [gltf/README.md:25-28]()

## Extensions Support

gltfpack supports multiple glTF extensions to enhance functionality:

| Extension | Purpose |
|-----------|---------|
| `KHR_mesh_quantization` | Enable quantized vertex attributes |
| `EXT_meshopt_compression` | Enable buffer compression |
| `KHR_texture_transform` | Support texture coordinate transforms |
| `KHR_texture_basisu` | Support Basis Universal textures |
| `EXT_mesh_gpu_instancing` | Enable mesh instancing |
| `KHR_materials_*` | Support for PBR extensions (Clearcoat, Sheen, etc.) |

Sources: [gltf/README.md:66-103](), [gltf/gltfpack.cpp:849-882]()

## Integration with Core MeshOptimizer

gltfpack leverages the core meshoptimizer algorithms by including `src/meshoptimizer.h` and calling API functions like `meshopt_optimizeVertexCache`, `meshopt_simplify`, and the various encoding filters.

Sources: [gltf/gltfpack.cpp:17-17](), [gltf/parseobj.cpp:5-5]()

## Performance and Statistics

gltfpack provides detailed statistics about the optimization process, including triangle counts, vertex counts, and buffer sizes per category (vertex, index, image, etc.).

Sources: [gltf/gltfpack.cpp:79-106](), [gltf/gltfpack.cpp:108-124](), [gltf/gltfpack.cpp:191-246]()

## Child Pages

For deeper technical information, see the following sub-pages:
- [Mesh Processing in gltfpack](#5.1) — Details on simplification, quantization, and deduplication.
- [Material and Texture Processing](#5.2) — Details on material merging and WebP encoding.
- [glTF Serialization](#5.3) — Details on the JSON generation and buffer management.
- [Basis Universal Texture Compression](#5.4) — Details on KTX2 and BasisU integration.

---

# Page: Mesh Processing in gltfpack

# Mesh Processing in gltfpack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gltf/animation.cpp
- gltf/gltfpack.cpp
- gltf/mesh.cpp
- gltf/stream.cpp
- src/tangentspace.cpp

</details>



## Purpose and Overview

This document explains how meshes are processed and optimized within gltfpack, the command-line tool for optimizing glTF files using the meshoptimizer library. Mesh processing is a critical component of the optimization pipeline, responsible for deduplication, simplification, vertex/index optimization, and preparing meshes for efficient GPU rendering.

For information about texture and material processing, see Material and Texture Processing. For information about the entire gltfpack tool's architecture, see gltfpack Tool.

## Mesh Processing Pipeline

The mesh processing pipeline in gltfpack transforms input meshes through a series of optimization steps to produce more efficient meshes suitable for real-time rendering.

```mermaid
flowchart TD
    Input["Input glTF Meshes"] --> Parse["Parse glTF Meshes"]
    Parse --> Dedup["Deduplicate Meshes"]
    Dedup --> Filter["Filter Streams"]
    Filter --> Merge["Merge Compatible Meshes"]
    Merge --> Process["Process Meshes"]
    Process --> PosPQ["Position Quantization"]
    Process --> TexPQ["Texture Coordinate Quantization"]
    PosPQ --> Optimize["Optimized Meshes"]
    TexPQ --> Optimize
    
    subgraph "Process Meshes [gltf/mesh.cpp]"
        TypeCheck["Check Primitive Type"]
        TypeCheck --> Points["processMesh (Points)"]
        TypeCheck --> Lines["processMesh (Lines)"]
        TypeCheck --> Triangles["processMesh (Triangles)"]
        
        Triangles --> FilterBones["filterBones"]
        FilterBones --> Reindex["meshopt_generateVertexRemap"]
        Reindex --> FilterTriangles["filterTriangles"]
        FilterTriangles --> Simplify["simplifyMesh"]
        Simplify --> VertexCache["optimizeMesh (Vertex Cache)"]
        VertexCache --> VertexFetch["optimizeMesh (Vertex Fetch)"]
    end
```

Sources: [gltf/mesh.cpp:1098-1123](), [gltf/gltfpack.cpp:344-453]()

## Core Data Structures

Understanding the mesh processing requires familiarity with the primary data structures used by gltfpack.

```mermaid
classDiagram
    class Mesh {
        +int scene
        +vector~cgltf_node*~ nodes
        +vector~Instance~ instances
        +cgltf_material* material
        +cgltf_skin* skin
        +cgltf_primitive_type type
        +vector~Stream~ streams
        +vector~unsigned int~ indices
        +bool geometry_duplicate
        +uint64_t geometry_hash[2]
        +size_t targets
        +vector~float~ target_weights
        +vector~const char*~ target_names
        +vector~cgltf_material_mapping~ variants
    }
    
    class Stream {
        +cgltf_attribute_type type
        +int index
        +int target
        +const char* custom_name
        +vector~Attr~ data
    }
    
    class Attr {
        +float f[4]
    }
    
    class Instance {
        +float data[16]
    }
    
    Mesh "1" --> "*" Stream : streams
    Stream "1" --> "*" Attr : data
    Mesh "1" --> "*" Instance : instances
```

Sources: [gltf/gltfpack.h:25-70]()

## Mesh Parsing and Initial Setup

The process begins by parsing meshes from the glTF file. For each primitive in the glTF file, a `Mesh` object is created with its associated streams, indices, and properties.

### Attaching Meshes to Nodes

After parsing, meshes are attached to their respective nodes or prepared for instancing. This process determines whether meshes should be transformed to world space or kept in their local space via the `detachMesh` logic.

```mermaid
flowchart LR
    Mesh["Mesh"] --> IsInstanced{"Has instances?"}
    IsInstanced -- Yes --> KeepAsIs["Keep as-is with instances"]
    IsInstanced -- No --> HasNodes{"Has nodes?"}
    HasNodes -- Yes --> KeepNodes{"Settings.keep_nodes?"}
    KeepNodes -- Yes --> PreserveAttachment["Preserve mesh-node attachment"]
    KeepNodes -- No --> CanDetach{"Can detach?"}
    CanDetach -- Yes --> AnyAnimated{"Any nodes animated?"}
    AnyAnimated -- Yes --> KeepAttached["Keep node attachment for animation"]
    AnyAnimated -- No --> SceneConsistent{"Consistent scene?"}
    SceneConsistent -- Yes --> InstancingEnabled{"Settings.instancing?"}
    InstancingEnabled -- Yes --> CreateInstances["Convert to instanced mesh"]
    InstancingEnabled -- No --> MergeEnabled{"Merge enabled?"}
    MergeEnabled -- Yes --> TransformWorld["Transform to world space and merge"]
    MergeEnabled -- No --> KeepOriginal["Keep original structure"]
    SceneConsistent -- No --> KeepOriginal
    CanDetach -- No --> KeepAttached
    HasNodes -- No --> WorldSpaceMesh["World space mesh"]
```

Sources: [gltf/gltfpack.cpp:248-321]()

## Mesh Deduplication

Deduplication identifies meshes with identical geometry and merges their node references to reduce redundancy.

### Hash-based Deduplication

The `hashMesh` function computes a 128-bit hash (using two `uint64_t`) of the mesh's indices and attribute streams. If `geometry_duplicate` is detected during `dedupMeshes`, the tool attempts to merge the nodes of the duplicate mesh into the original.

Sources: [gltf/mesh.cpp:278-350](), [gltf/mesh.cpp:374-437](), [gltf/gltfpack.cpp:363]()

## Mesh Stream Filtering

Before optimization, mesh streams (vertex attributes) are filtered to remove unnecessary data, reducing memory usage and improving performance.

### Stream Filtering

The `filterStreams` function removes:
- Texture coordinates not used by materials (checked via `isTextureUsed`).
- Normal data for unlit materials.
- Tangent data when not needed or when requested to be removed via `settings.remove_tangents`.
- Joint/weight data for non-skinned meshes.
- Constant color attributes.
- Unused morph target attributes.

Sources: [gltf/mesh.cpp:558-634](), [gltf/gltfpack.cpp:380-397]()

## Mesh Merging

Compatible meshes can be merged to reduce draw calls and improve rendering performance.

### Mesh Compatibility Criteria

The `canMergeMeshes` function determines if two meshes can be combined. They must:
- Belong to the same scene.
- Have compatible nodes (same parent and transform properties, checked via `canMergeMeshNodes`).
- Share the same material, skin, and primitive type.
- Have identical morph targets and variants.

Sources: [gltf/mesh.cpp:218-259](), [gltf/mesh.cpp:473-522](), [gltf/gltfpack.cpp:399]()

## Mesh Processing by Primitive Type

The `processMesh` function handles mesh processing differently based on the primitive type.

### Points Processing

For point clouds (`cgltf_primitive_type_points`):
1. Simplify the point mesh using `meshopt_simplifyPoints` if requested.
2. Sort points spatially for better compression.

Sources: [gltf/mesh.cpp:1035-1097]()

### Triangles Processing

For triangle meshes:
1. Filter bone influences (`filterBones`) to cap the number of joints per vertex (default 4).
2. Generate a remap table using `meshopt_generateVertexRemap`.
3. Filter degenerate triangles (`filterTriangles`) where indices form a line or point.
4. Generate tangents if required (`meshopt_generateTangents`).
5. Simplify the mesh if requested (`simplifyMesh`).
6. Optimize for vertex cache (`meshopt_optimizeVertexCache`) and fetch efficiency (`meshopt_optimizeVertexFetch`).

Sources: [gltf/mesh.cpp:1098-1124]()

## Mesh Simplification

When requested via `settings.simplify_threshold`, gltfpack reduces triangle count while preserving visual quality.

### Simplification Process

The `simplifyMesh` function:
1. Identifies UV seams to prevent texture stretching during collapse.
2. Calculates target index count based on `threshold`.
3. Applies `meshopt_simplify` (or `meshopt_simplifyWithAttributes` if attributes are weighted).
4. If the target isn't met and `settings.simplify_aggressive` is true, it falls back to `meshopt_simplifySloppy`.

Sources: [gltf/mesh.cpp:844-908](), [gltf/gltfpack.cpp:415-416]()

## Quantization Preparation

Quantization reduces the bit-depth of vertex attributes to save space. gltfpack calculates optimal quantization parameters before serialization.

### Position and Texture Quantization

- **Position**: `prepareQuantizationPosition` computes the global bounding box of all meshes to determine the offset and scale for `uint16` quantization.
- **Texture**: `prepareQuantizationTexture` uses a union-find algorithm to group materials that must share the same quantization scale (to avoid seams at material boundaries).

Sources: [gltf/stream.cpp:130-170](), [gltf/stream.cpp:185-265]()

## Transform Handling

Meshes may need to be transformed to world space when detaching from nodes or when merging instances.

### Instance Merging

The `mergeMeshInstances` function applies the `Instance` transformation (a 4x4 matrix) to all vertex positions, normals, and tangents. If the transformation has a negative determinant, it flips the face winding of triangles and the handedness of tangents.

Sources: [gltf/mesh.cpp:79-131](), [gltf/mesh.cpp:439-471]()

## Key Functions in Mesh Processing

| Function | Purpose | Source |
|----------|---------|--------|
| `processMesh` | Main entry point for per-mesh optimization pipeline | [gltf/mesh.cpp:1098-1123]() |
| `dedupMeshes` | Identifies and merges duplicate meshes using `hashMesh` | [gltf/mesh.cpp:374-437]() |
| `mergeMeshes` | Combines compatible meshes into larger primitives | [gltf/mesh.cpp:473-522]() |
| `filterStreams` | Prunes unused attributes based on material analysis | [gltf/mesh.cpp:558-634]() |
| `simplifyMesh` | High-level wrapper for meshoptimizer simplifiers | [gltf/mesh.cpp:844-908]() |
| `optimizeMesh` | Reorders indices and vertices for GPU efficiency | [gltf/mesh.cpp:910-937]() |
| `prepareQuantizationPosition` | Calculates global scale/offset for position attributes | [gltf/stream.cpp:130-170]() |

Sources: [gltf/mesh.cpp](), [gltf/stream.cpp](), [gltf/gltfpack.cpp]()

## Command-Line Options for Mesh Processing

| Option | Description | Source |
|--------|-------------|--------|
| `-si` | Simplification ratio (0.0-1.0) | [gltf/gltfpack.cpp:1286]() |
| `-sa` | Aggressive mesh simplification (sloppy) | [gltf/gltfpack.cpp:1289]() |
| `-vp` | Position quantization bits (1-16) | [gltf/gltfpack.cpp:1302]() |
| `-vt` | Texture coordinate quantization bits (1-16) | [gltf/gltfpack.cpp:1305]() |
| `-mdd` | Disable mesh deduplication | [gltf/gltfpack.cpp:1326]() |
| `-mm` | Enable mesh merging | [gltf/gltfpack.cpp:1329]() |
| `-mi` | Enable mesh instancing (EXT_mesh_gpu_instancing) | [gltf/gltfpack.cpp:1332]() |

Sources: [gltf/gltfpack.cpp:1271-1390]()

---

# Page: Material and Texture Processing

# Material and Texture Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gltf/encodebasis.cpp
- gltf/encodewebp.cpp
- gltf/gltfpack.cpp
- gltf/image.cpp
- gltf/material.cpp

</details>



This page details how gltfpack processes and optimizes materials and textures within glTF files. The material and texture processing system forms a critical part of the overall optimization pipeline, reducing the size of 3D assets while preserving visual quality. For information about the overall gltfpack tool, see [gltfpack Tool](#5).

## Overview

The material and texture processing system performs several key functions:

1. Material analysis and classification
2. Texture property detection (dimensions, alpha, type)
3. Texture dimension adjustment and rescaling
4. WebP or Basis Universal (KTX2) texture encoding
5. Material merging and deduplication

These processes work together to reduce the overall file size while maintaining appropriate visual fidelity, especially for web deployment.

### Material and Texture Processing Pipeline

```mermaid
flowchart TD
    Input["Input glTF"] --> MatParse["Parse Materials"]
    Input --> TexParse["Parse Textures"]
    
    MatParse --> MatAnalyze["analyzeMaterials()"]
    MatAnalyze --> IdentifyDupes["Identify Duplicate Materials"]
    IdentifyDupes --> MergeMats["Merge Materials"]
    
    TexParse --> TexAnalyze["readImage() & getDimensions()"]
    TexAnalyze --> DetectProps["Detect Properties\n- Dimensions\n- Alpha Channels\n- Type (Color/Normal)"]
    
    MatAnalyze --> TexUsage["Determine Texture Usage"]
    TexUsage --> TexKind["Classify Textures\n- Color\n- Normal\n- Attrib"]
    
    DetectProps --> AdjustDims["adjustDimensions()"]
    TexKind --> CompSettings["Determine Compression Settings"]
    
    CompSettings --> WebPComp["encodeImagesWebP()"]
    CompSettings --> BasisComp["encodeImagesBasis()"]
    
    WebPComp --> OutputTex["Optimized Texture Data"]
    BasisComp --> OutputTex
    
    MergeMats --> UpdateRefs["Update Texture References"]
    OutputTex --> UpdateRefs
    
    UpdateRefs --> Output["Optimized glTF"]
```

Sources: [gltf/material.cpp:567-598](), [gltf/image.cpp:75-110](), [gltf/encodewebp.cpp:134-167](), [gltf/encodebasis.cpp:168-213]()

## Material Processing

The material processing system analyzes all materials in the glTF file, identifies which ones are used by meshes, and optimizes them through deduplication and property adjustments.

### Material Analysis and Classification

Materials are analyzed to determine texture usage, required vertex attributes (like tangents for normal maps), and material flags.

```mermaid
flowchart LR
    subgraph "Material Analysis Flow"
        Material["cgltf_material"] --> AnalyzeMat["analyzeMaterial()"]
        AnalyzeMat --> DetectTextures["Detect Texture Views"]
        DetectTextures --> ClassifyTextures["Classify TextureKind\n- Color\n- Normal\n- Attrib"]
        ClassifyTextures --> SetMaterialFlags["Set MaterialInfo Flags\n- texture_set_mask\n- needs_tangents\n- unlit"]
    end
```

Sources: [gltf/material.cpp:499-565]()

The `analyzeMaterials` function processes each material in the glTF file to build a `MaterialInfo` map. It determines:
- Which textures are used by the material and their purpose (color, normal map, attribute).
- Whether the material needs tangent vectors (if a normal map is present) [gltf/material.cpp:534-535]().
- The texture coordinate sets used via a bitmask `texture_set_mask` [gltf/material.cpp:504-506]().

Sources: [gltf/material.cpp:567-598]()

### Material Optimization and Deduplication

Materials are optimized by identifying duplicates and adjusting alpha modes. The `areMaterialsEqual` function performs a deep comparison of all glTF material components, including PBR factors, alpha modes, and extension data (Clearcoat, Transmission, Sheen, etc.) [gltf/material.cpp:258-366]().

The `optimizeMaterials` function analyzes textures used by materials to determine if alpha information is actually present. If a material uses `ALPHATEST` or `ALPHABLEND` but the underlying image has no alpha channel (checked via `hasAlpha`), the mode is reverted to `OPAQUE` [gltf/material.cpp:608-613]().

Sources: [gltf/material.cpp:258-366](), [gltf/material.cpp:600-618]()

## Texture Analysis and Processing

The texture processing system handles image data extraction, format detection, and property analysis to prepare textures for compression.

### Image Data Extraction and Format Detection

Images are read from glTF using `readImage`, which supports:
- **Data URIs**: Parsed via `parseDataUri` [gltf/image.cpp:26-62]().
- **Buffer Views**: Extracted directly from `cgltf_buffer_view` [gltf/image.cpp:82-91]().
- **External Files**: Loaded from disk [gltf/image.cpp:92-105]().

The system uses `fixupMimeType` to correct headers, such as identifying a PNG file that was incorrectly labeled as a JPEG [gltf/image.cpp:63-73]().

Sources: [gltf/image.cpp:75-110](), [gltf/image.cpp:63-73]()

### Texture Property Analysis

The system analyzes image headers to determine metadata without fully decoding the pixel data:
- **Dimensions**: Parsed for PNG [gltf/image.cpp:134-150]() and JPEG [gltf/image.cpp:153-194]().
- **Transparency**: Checked via `hasAlpha`, which implements format-specific logic for PNG chunks (`tRNS`) [gltf/image.cpp:197-230](), KTX2 Data Format Descriptors [gltf/image.cpp:233-266](), and WebP features [gltf/image.cpp:268-298]().

Sources: [gltf/image.cpp:132-320]()

### Texture Dimension Adjustment

The `adjustDimensions` function prepares images for hardware-friendly consumption by:
1. Scaling dimensions by a user-defined factor [gltf/image.cpp:328-329]().
2. Applying a maximum size limit [gltf/image.cpp:331-332]().
3. Rounding to power-of-2 or 4-pixel block boundaries for compression [gltf/image.cpp:334-345]().

Sources: [gltf/image.cpp:322-346]()

## Texture Encoding

gltfpack supports two primary optimized texture paths: WebP and Basis Universal (KTX2).

### WebP Encoding (encodewebp.cpp)

When `-tc` or `-tp` specifies WebP mode, `encodeImagesWebP` processes images in parallel using `std::thread` [gltf/encodewebp.cpp:156-166]().
- **Quality**: Mapped from settings; normal maps receive higher relative quality to preserve vector data [gltf/encodewebp.cpp:117-120]().
- **Rescaling**: Performed via `WebPPictureRescale` if the target dimensions differ from the source [gltf/encodewebp.cpp:112-113]().

Sources: [gltf/encodewebp.cpp:73-132](), [gltf/encodewebp.cpp:134-167]()

### Basis Universal Encoding (encodebasis.cpp)

Basis Universal compression creates KTX2 files using either **ETC1S** (high compression) or **UASTC** (high quality) modes.
- **Parallelism**: Uses `basisu::basis_parallel_compress` for multi-threaded encoding [gltf/encodebasis.cpp:192]().
- **Settings**: The `kBasisSettings` array maps gltfpack quality levels (1-10) to internal Basis parameters like RDO (Rate-Distortion Optimization) scalars [gltf/encodebasis.cpp:35-46]().
- **Normal Maps**: Configured with `m_no_selector_rdo` and `m_no_endpoint_rdo` to prevent artifacts in vector data [gltf/encodebasis.cpp:91-92]().

Sources: [gltf/encodebasis.cpp:48-133](), [gltf/encodebasis.cpp:168-213]()

## Integration and Serialization

After processing, textures are merged and serialized:
- `mergeTextures` identifies identical textures (same image and sampler) and updates material references [gltf/material.cpp:620-645]().
- During glTF writing, `printImageStats` provides feedback on the final size of processed images by category (Color, Normal, Attrib) [gltf/gltfpack.cpp:168-189]().

Sources: [gltf/material.cpp:620-645](), [gltf/gltfpack.cpp:168-189]()

---

# Page: glTF Serialization

# glTF Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gltf/animation.cpp
- gltf/fileio.cpp
- gltf/gltfpack.cpp
- gltf/json.cpp
- gltf/node.cpp
- gltf/stream.cpp
- gltf/wasistubs.cpp
- gltf/wasistubs.txt
- gltf/write.cpp
- src/indexcodec.cpp

</details>



This page documents the glTF serialization system in the meshoptimizer library, specifically focusing on how optimized mesh data is written to the glTF file format. This system is a key component of the `gltfpack` tool, converting internal data structures into standard glTF/GLB files after the optimization process.

## Serialization Process Overview

The glTF serialization process converts internal mesh data structures, materials, textures, and other elements into the glTF format, including both JSON structure and binary buffers. The entry point for final buffer layout is `finalizeBufferViews` [gltf/gltfpack.cpp:26-77](), which orchestrates the compression of data streams and their placement in the binary payload.

```mermaid
flowchart TD
    InternalData["Internal Data Structures\n(Mesh, Materials, etc)"] --> Buffers["Buffer Generation"]
    InternalData --> JSON["JSON Structure Generation"]
    
    Buffers --> VertexData["Vertex Data\n(positions, normals, UVs)"]
    Buffers --> IndexData["Index Data"]
    Buffers --> ImageData["Image Data"]
    
    VertexData --> Compression["finalizeBufferViews\n(EXT_meshopt_compression)"]
    IndexData --> Compression
    
    Compression --> BinaryOutput["Binary Buffer(s)"]
    ImageData --> BinaryOutput
    
    JSON --> Accessors["writeAccessor"]
    JSON --> BufferViews["writeBufferView"]
    JSON --> Materials["writeMaterial"]
    JSON --> Scenes["markScenes"]
    
    Accessors --> FinalJSON["Final glTF JSON"]
    BufferViews --> FinalJSON
    Materials --> FinalJSON
    Scenes --> FinalJSON
    
    BinaryOutput --> Output["glTF/GLB Output"]
    FinalJSON --> Output
```

Sources: [gltf/gltfpack.cpp:26-77](), [gltf/write.cpp:732-781](), [gltf/write.cpp:783-813]()

## Core Data Structure Mapping

The serialization process maps internal data structures defined in `gltfpack.h` to glTF elements. This mapping ensures that optimized streams are correctly referenced by the scene graph.

```mermaid
flowchart LR
    subgraph "Code Entity Space (gltfpack.h)"
        Mesh["struct Mesh"]
        Stream["struct Stream"]
        Material["struct Material"]
        BufferView["struct BufferView"]
        TextureInfo["struct TextureInfo"]
    end
    
    subgraph "glTF Elements"
        GltfMesh["glTF Mesh"]
        GltfPrimitive["glTF Primitive"]
        GltfMaterial["glTF Material"]
        GltfBufferView["glTF BufferView"]
        GltfAccessor["glTF Accessor"]
        GltfTexture["glTF Texture"]
    end
    
    Mesh --> GltfMesh
    Stream --> GltfAccessor
    Stream --> GltfPrimitive
    Material --> GltfMaterial
    BufferView --> GltfBufferView
    TextureInfo --> GltfTexture
```

Sources: [gltf/gltfpack.h:176-202](), [gltf/gltfpack.h:204-222](), [gltf/write.cpp:989-1042]()

## Buffer Views and Accessors

Buffer views and accessors are key elements in glTF that define how binary data should be interpreted. `gltfpack` uses `finalizeBufferViews` [gltf/gltfpack.cpp:26-77]() to determine whether a view should be compressed or stored as raw data.

### BufferView Types and Compression

BufferViews are categorized by the `BufferView::Kind` enum [gltf/gltfpack.h:118-129]().

| BufferView Kind | Description | Code Symbol |
|-----------------|-------------|-------------|
| `Kind_Vertex` | Vertex attribute data | `BufferView::Kind_Vertex` |
| `Kind_Index` | Triangle index data | `BufferView::Kind_Index` |
| `Kind_Time` | Animation timeline data | `BufferView::Kind_Time` |
| `Kind_Image` | Texture image data | `BufferView::Kind_Image` |
| `Kind_Skin` | Skin matrices | `BufferView::Kind_Skin` |
| `Kind_Instance` | Instancing data | `BufferView::Kind_Instance` |

The `finalizeBufferViews` function applies compression based on the `view.compression` type [gltf/gltfpack.cpp:43-56]():
- `Compression_Attribute`: Calls `compressVertexStream` [gltf/gltfpack.cpp:46]().
- `Compression_Index`: Calls `compressIndexStream` [gltf/gltfpack.cpp:49]().
- `Compression_IndexSequence`: Calls `compressIndexSequence` [gltf/gltfpack.cpp:52]().

Sources: [gltf/gltfpack.cpp:26-77](), [gltf/gltfpack.h:118-138]()

### Accessor and BufferView JSON Generation

The library uses a set of helper functions in `json.cpp` to build the JSON string manually for performance and control. `writeBufferView` [gltf/write.cpp:732-781]() handles the serialization of the `EXT_meshopt_compression` extension if the buffer view is compressed.

```mermaid
flowchart TD
    Data["view.data"] --> CompCheck{"view.compression?"}
    CompCheck -- "None" --> Raw["Append to bin"]
    CompCheck -- "Compressed" --> Comp["meshopt_encode..."]
    
    Comp --> Fallback{"Fallback needed?"}
    Fallback -- "Yes" --> FB["Append raw to fallback bin"]
    
    Raw --> JSON["writeBufferView"]
    Comp --> JSON
    FB --> JSON
    
    JSON --> Ext{"EXT_meshopt_compression"}
    Ext -- "mode" --> Mode["compressionMode()"]
    Ext -- "filter" --> Filt["compressionFilter()"]
```

Sources: [gltf/gltfpack.cpp:26-77](), [gltf/write.cpp:140-180](), [gltf/json.cpp:8-54]()

## Material Serialization

Material serialization in `write.cpp` handles the complex mapping of PBR parameters and extensions. It uses `writeMaterialComponent` overloads to process different PBR models.

### Material Extensions

The serializer supports numerous material extensions [gltf/write.cpp:237-594]():

| Extension | Internal Function |
|-----------|-------------------|
| `KHR_materials_pbrSpecularGlossiness` | `writeMaterialComponent(..., cgltf_pbr_specular_glossiness&, ...)` |
| `KHR_materials_clearcoat` | `writeMaterialComponent(..., cgltf_clearcoat&, ...)` |
| `KHR_materials_transmission` | `writeMaterialComponent(..., cgltf_transmission&, ...)` |
| `KHR_materials_ior` | `writeMaterialComponent(..., cgltf_ior&, ...)` |
| `KHR_materials_unlit` | `writeMaterialComponent(..., cgltf_unlit&, ...)` |

Sources: [gltf/write.cpp:239-274](), [gltf/write.cpp:276-304](), [gltf/write.cpp:596-710]()

## Scene Graph Reconstruction

Before serialization, `node.cpp` performs analysis to prune unnecessary nodes and mark those required for animation or skinning.

1. **`markScenes`**: Identifies which scene each node belongs to [gltf/node.cpp:7-31]().
2. **`markAnimated`**: Flags nodes affected by animation tracks [gltf/node.cpp:33-60]().
3. **`markNeededNodes`**: Determines which nodes must be kept (joints, animated nodes, light/camera nodes) [gltf/node.cpp:62-133]().
4. **`remapNodes`**: Generates new sequential indices for the kept nodes [gltf/node.cpp:135-159]().

Sources: [gltf/node.cpp:7-159]()

## Animation Serialization

Animations are resampled and compressed during serialization. `resampleKeyframes` [gltf/animation.cpp:143-215]() handles the interpolation of disparate timelines into a uniform frequency if requested.

- **`interpolateLinear`**: Handles LERP for translations/scales and a specialized Slerp approximation for rotations [gltf/animation.cpp:61-108]().
- **`interpolateHermite`**: Processes cubic spline interpolation [gltf/animation.cpp:110-141]().

Sources: [gltf/animation.cpp:61-215]()

## Compression Integration

The serializer leverages core meshoptimizer codecs for the `EXT_meshopt_compression` extension.

### Index Compression
Triangle indices are encoded using `meshopt_encodeIndexBuffer` [src/indexcodec.cpp:159](), which utilizes a vertex FIFO and edge FIFO to achieve high compression ratios. The header byte `kIndexHeader` (0xe0) identifies the versioned bitstream [src/indexcodec.cpp:13-17]().

### Vertex Compression
Vertex streams are filtered (e.g., via `StreamFormat::Filter_Oct` [gltf/write.cpp:165]()) and then encoded using the vertex codec, which applies delta encoding and bit packing.

Sources: [src/indexcodec.cpp:159-242](), [gltf/write.cpp:158-180](), [gltf/gltfpack.cpp:45-53]()

---

# Page: Basis Universal Texture Compression

# Basis Universal Texture Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gltf/encodebasis.cpp
- gltf/encodewebp.cpp
- gltf/gltfpack.cpp
- tools/bitmask.py
- tools/gltfbasis.py

</details>



## Overview

Basis Universal Texture Compression is a key feature integrated into the `gltfpack` tool that enables efficient texture compression using the Basis Universal codec. This system converts textures to either **ETC1S** or **UASTC** formats and stores them in **KTX2** containers, significantly reducing file sizes while maintaining visual quality for 3D assets. This feature requires the `KHR_texture_basisu` extension support in glTF loaders.

Sources: [gltf/gltfpack.cpp:520-530](), [gltf/encodebasis.cpp:1-3]()

## Architecture

The Basis Universal integration in `gltfpack` provides a complete pipeline for analyzing, processing, and compressing textures from the input glTF file. The implementation resides primarily in `encodebasis.cpp` and is conditionally compiled using the `WITH_BASISU` flag.

### System Flow and Code Entities

The following diagram maps the high-level texture compression flow to the specific functions and structures in the codebase.

```mermaid
flowchart TD
    subgraph "Texture Compression Pipeline"
        Input["cgltf_data"] -->|images| EB["encodeImagesBasis"]
        EB -->|loop| PE["prepareEncode"]
        PE -->|read| RI["readImage"]
        PE -->|resize| AD["adjustDimensions"]
        PE -->|config| FP["fillParams"]
        FP -->|struct| BS["BasisSettings"]
        
        EB -->|parallel| BPC["basisu::basis_parallel_compress"]
        BPC -->|output| KTX2[".ktx2 file"]
    end
    
    subgraph "Code Entities (encodebasis.cpp)"
        EB_Func["encodeImagesBasis()"]
        PE_Func["prepareEncode()"]
        FP_Func["fillParams()"]
        BS_Array["kBasisSettings[10]"]
    end

    EB_Func -.-> EB
    PE_Func -.-> PE
    FP_Func -.-> FP
    BS_Array -.-> BS
```

Sources: [gltf/encodebasis.cpp:135-166](), [gltf/encodebasis.cpp:168-213](), [gltf/encodebasis.cpp:35-46]()

## Compression Formats

`gltfpack` supports two Basis Universal compression modes via the `TextureMode` enum:

| Format | characteristics | Code Entity | Best For |
| :--- | :--- | :--- | :--- |
| **ETC1S** | Higher compression ratio, lower quality | `TextureMode_ETC1S` | UI textures, background elements |
| **UASTC** | Lower compression ratio, higher quality | `TextureMode_UASTC` | Normal maps, detailed textures |

Sources: [gltf/gltfpack.h:111-114](), [gltf/encodebasis.cpp:48-71]()

## Quality Settings

The system provides 10 quality levels (1-10) defined in the `kBasisSettings` array. These presets map a simplified 1-10 scale to the complex internal parameters of the Basis Universal encoder.

| Level | ETC1S (q) | UASTC (l) | UASTC (q) | Notes |
| :--- | :--- | :--- | :--- | :--- |
| 1 | 1 | 0 | 4.0f | Lowest quality |
| 5 | 128 | 1 | 1.0f | Basis defaults |
| 8 | 192 | 1 | 0.4f | **gltfpack default** |
| 10 | 255 | 2 | 0.0f | Highest quality |

Sources: [gltf/encodebasis.cpp:35-46](), [gltf/encodebasis.cpp:161-163]()

## Encoding Process

The encoding process is orchestrated by `encodeImagesBasis`, which utilizes the Basis Universal library's parallel compression capabilities.

1.  **Preparation**: `prepareEncode` [gltf/encodebasis.cpp:135-166]() reads the source image (PNG/JPEG), adjusts dimensions based on `Settings`, and writes a temporary file.
2.  **Parameterization**: `fillParams` [gltf/encodebasis.cpp:48-133]() configures the `basisu::basis_compressor_params` struct.
3.  **Compression**: `basisu::basis_parallel_compress` [gltf/encodebasis.cpp:192-192]() is called with the requested number of threads.
4.  **Finalization**: The resulting `.ktx2` data is read back into memory, and temporary files are deleted.

### Texture Processing Logic

```mermaid
flowchart TD
    A["encodeImagesBasis"] --> B["basisu::basisu_encoder_init()"]
    B --> C["Loop: prepareEncode"]
    C --> D["fillParams: Set KTX2 & MipGen"]
    D --> E["basisu::basis_parallel_compress"]
    E --> F["Read .ktx2 from disk"]
    F --> G["Cleanup Temp Files"]
```

Sources: [gltf/encodebasis.cpp:168-213]()

## Integration with glTF

The `gltfpack` serialization logic in `gltfpack.cpp` and `write.cpp` ensures that textures compressed via Basis Universal are correctly referenced in the output JSON.

*   **Extension**: The `KHR_texture_basisu` extension is added to `extensionsUsed`.
*   **Buffer Management**: Compressed images are stored in `BufferView::Kind_Image` [gltf/gltfpack.cpp:120-123]().
*   **Stats**: `printImageStats` [gltf/gltfpack.cpp:168-189]() reports the final compressed size of the textures.

Sources: [gltf/gltfpack.cpp:110-124](), [gltf/gltfpack.cpp:188-189]()

## Helper Scripts: gltfbasis.py

The repository includes `tools/gltfbasis.py`, a Python utility for analyzing Basis Universal compression performance.

*   **Purpose**: It runs the `basisu` executable across a range of Rate-Distortion Optimization (RDO) levels.
*   **Metrics**: It extracts and plots BPP (Bits Per Pixel), RMS error, and PSNR (Peak Signal-to-Noise Ratio) using `matplotlib`.
*   **UASTC Analysis**: Specifically evaluates `-uastc_rdo_l` values to find the optimal quality/size tradeoff for a given set of textures.

Sources: [tools/gltfbasis.py:18-30](), [tools/gltfbasis.py:32-49]()

## Special Handling for Texture Types

The encoder adjusts parameters based on the `ImageInfo` and `Settings` structures:

*   **Normal Maps**: If `info.normal_map` is true, `params.m_no_selector_rdo` and `params.m_no_endpoint_rdo` are set to true for ETC1S to prevent artifacts [gltf/encodebasis.cpp:91-92]().
*   **Color Space**: `params.m_perceptual` and `params.m_mip_srgb` are set based on `info.srgb` [gltf/encodebasis.cpp:95-98]().
*   **Supercompression**: UASTC mode uses `basist::KTX2_SS_ZSTANDARD` with level 9 for additional size reduction [gltf/encodebasis.cpp:115-116]().

Sources: [gltf/encodebasis.cpp:48-133]()

## Conditional Compilation and WebP Integration

If `WITH_LIBWEBP_BASIS` is defined in `encodewebp.cpp`, `gltfpack` uses Basis Universal's internal JPEG and PNG decoders (`jpgd` and `pv_png`) to feed the WebP encoder.

*   **JPEG**: Uses `jpgd::decompress_jpeg_image_from_memory` [gltf/encodewebp.cpp:61-61]().
*   **PNG**: Uses `pv_png::load_png` [gltf/encodewebp.cpp:44-44]().

Sources: [gltf/encodewebp.cpp:24-71]()

---

# Page: JavaScript API

# JavaScript API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile
- js/README.md
- js/meshopt_clusterizer.js
- js/meshopt_encoder.js
- js/meshopt_encoder.test.js
- js/meshopt_simplifier.js
- tools/wasmpack.py
- tools/wasmstubs.cpp

</details>



The JavaScript API for meshoptimizer provides web applications with access to high-performance mesh optimization and decompression functionality through WebAssembly. This integration allows for efficient processing and loading of 3D meshes directly in the browser, supporting both ES modules and CommonJS formats.

## Overview

The JavaScript integration is built around several specialized modules, each wrapping a subset of the native C++ library's functionality. These modules are compiled to WebAssembly using a custom pipeline involving `wasmpack.py` to embed and compress the WASM binary within the JavaScript source files.

```mermaid
graph TD
    subgraph "NPM Package Structure"
        Decoder["MeshoptDecoder (.mjs / .cjs)"]
        Encoder["MeshoptEncoder (.js)"]
        Simplifier["MeshoptSimplifier (.js)"]
        Clusterizer["MeshoptClusterizer (.js)"]
        Tangents["MeshoptTangents (.js)"]
    end

    subgraph "WASM Pipeline"
        WasmStubs["wasmstubs.cpp"]
        WasmPack["wasmpack.py"]
        Clang["Clang/WASI-SDK"]
    end

    subgraph "Internal Patterns"
        Ready["ready Promise"]
        Supported["supported Boolean"]
        Workers["WebWorkers (Decoder only)"]
    end

    Clang --> WasmPack
    WasmPack --> Decoder & Encoder & Simplifier & Clusterizer & Tangents
    WasmStubs --> Clang

    Decoder --> Ready & Supported & Workers
    Encoder --> Ready & Supported
    Simplifier --> Ready & Supported
```

Sources: [js/README.md:3-12](), [Makefile:171-194](), [tools/wasmpack.py:1-49]()

## Module Structure and Initialization

Each component follows a consistent pattern for initialization and availability checks. Because WebAssembly compilation is asynchronous, applications must wait for the module to be initialized before calling any API functions.

| Property | Type | Description |
| :--- | :--- | :--- |
| `supported` | `boolean` | Indicates if the current environment supports WebAssembly. |
| `ready` | `Promise` | Resolves when WASM compilation and initialization are complete. |

### Usage Pattern
```javascript
import { MeshoptDecoder } from 'meshoptimizer';

if (MeshoptDecoder.supported) {
    MeshoptDecoder.ready.then(() => {
        // Safe to call functions like decodeVertexBuffer
    });
}
```

Sources: [js/README.md:9-14](), [js/meshopt_simplifier.js:3-12]()

## Compilation Pipeline

The JavaScript modules are generated via a specialized build process defined in the `Makefile`. This process uses the WASI-SDK to target `wasm32-wasi`.

1.  **Stubbing**: `tools/wasmstubs.cpp` provides minimal libc implementations (like `sbrk`, `memcpy`, `memset`) to keep the WASM binary size small.
2.  **Compilation**: `clang++` compiles specific C++ source files for each module (e.g., `src/simplifier.cpp` for the Simplifier).
3.  **Packing**: `tools/wasmpack.py` takes the resulting `.wasm` file, compresses it, and patches it into the `.js` or `.mjs` template as a base64-encoded string.

```mermaid
graph LR
    subgraph "Code Entity Space"
        STUBS["tools/wasmstubs.cpp"]
        PACKER["tools/wasmpack.py"]
        SRC["src/*.cpp"]
    end

    subgraph "Build Targets"
        D_WASM["build/decoder_base.wasm"]
        S_WASM["build/simplifier.wasm"]
        JS_OUT["js/meshopt_simplifier.js"]
    end

    SRC --> D_WASM
    SRC --> S_WASM
    STUBS --> D_WASM
    STUBS --> S_WASM
    D_WASM --> PACKER
    S_WASM --> PACKER
    PACKER --> JS_OUT
```

Sources: [Makefile:36-61](), [Makefile:171-194](), [tools/wasmstubs.cpp:1-32](), [tools/wasmpack.py:34-40]()

## Sub-Modules

The JavaScript API is divided into several child modules, each covering a specific part of the mesh processing pipeline.

### [MeshoptDecoder](#6.1)
The primary module for runtime decompression. It includes both scalar and SIMD WebAssembly variants, automatically selecting the best one for the browser. It supports vertex/index decompression and attribute filters (Octahedral, Quaternion, Exponential, Color).
For details, see [MeshoptDecoder](#6.1).

### [MeshoptSimplifier](#6.2)
This group of modules provides mesh processing capabilities directly in the browser or Node.js:
*   **MeshoptSimplifier**: Edge-collapse simplification (`simplify`, `simplifySloppy`).
*   **MeshoptEncoder**: Compression and optimization (`encodeVertexBuffer`, `reorderMesh`).
*   **MeshoptClusterizer**: Meshlet generation and bounds computation.
*   **MeshoptTangents**: Tangent space generation.
For details, see [MeshoptSimplifier](#6.2).

### [Web Demos](#6.3)
The repository includes interactive web demos that showcase the library's integration with popular engines like `three.js`. These demos demonstrate the use of the `MeshoptDecoder` for loading compressed GLBs and the `MeshoptSimplifier` for real-time LOD generation.
For details, see [Web Demos](#6.3).

Sources: [js/README.md:16-56](), [js/meshopt_encoder.js:3-10](), [js/meshopt_clusterizer.js:3-10]()

---

# Page: MeshoptDecoder

# MeshoptDecoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE.md
- js/README.md
- js/meshopt_decoder.cjs
- js/meshopt_decoder.mjs
- js/meshopt_decoder.test.js
- js/meshopt_decoder_reference.js
- js/meshopt_encoder.test.js

</details>



MeshoptDecoder is a high-performance JavaScript/WebAssembly module designed for decompressing mesh data (vertex and index buffers) encoded with meshoptimizer's compression algorithms. It is the primary tool for web applications to handle 3D models compressed via the `KHR_meshopt_compression` or `EXT_meshopt_compression` glTF extensions. The module features an automatic selection between scalar and SIMD-optimized WebAssembly implementations, reaching speeds of 1-3 GB/s on modern hardware [js/README.md:16-19]().

## Architecture and Implementation Selection

The module encapsulates two distinct WebAssembly payloads: `wasm_base` (scalar) and `wasm_simd` (SIMD-optimized) [js/meshopt_decoder.mjs:6-7](). Upon initialization, the module detects environment capabilities to select the most efficient implementation.

```mermaid
flowchart TB
    subgraph "MeshoptDecoder Initialization"
        [detector] --> ValidSIMD{"WebAssembly.validate\n(SIMD opcodes)?"}
        ValidSIMD -- "Yes" --> [wasm_simd]
        ValidSIMD -- "No" --> [wasm_base]
    end

    subgraph "Interface Selection"
        [Environment] --> EnvType{"Module System?"}
        EnvType -- "ESM (.mjs)" --> MJS["MeshoptDecoder (ES6)"]
        EnvType -- "CommonJS (.cjs)" --> CJS["MeshoptDecoder (Global/require)"]
    end
```
Sources: [js/meshopt_decoder.mjs:3-11](), [js/meshopt_decoder.cjs:3-11](), [js/README.md:20-21]()

### Reference Implementation
In addition to the optimized WASM versions, a reference implementation `meshopt_decoder_reference.js` is provided. This is a pure JavaScript version intended for educational purposes or as a drop-in replacement for debugging. It manually handles bit-unpacking, zigzag decoding (`dezig`), and attribute block processing [js/meshopt_decoder_reference.js:4-20]().

## Core API

The decoder operates primarily on `Uint8Array` buffers. The `ready` promise must be awaited before calling any decoding functions to ensure WASM initialization is complete [js/README.md:12]().

### Decoding Functions

| Function | Data Type | Requirement |
| :--- | :--- | :--- |
| `decodeVertexBuffer` | Vertex Attributes | `size` must be divisible by 4 [js/README.md:30]() |
| `decodeIndexBuffer` | Triangle/Line Indices | `size` must be 2 or 4 [js/README.md:30]() |
| `decodeIndexSequence` | Sequential Indices | Used for non-triangle index data [js/README.md:27]() |

```mermaid
flowchart LR
    subgraph "Input Space"
        Source["source: Uint8Array\n(Compressed)"]
        Count["count: number\n(Elements)"]
        Size["size: number\n(Stride)"]
    end

    subgraph "Code Entity Space"
        DV["decodeVertexBuffer"]
        DI["decodeIndexBuffer"]
        DS["decodeIndexSequence"]
        DG["decodeGltfBuffer"]
    end

    Source --> DG
    Count --> DG
    Size --> DG
    
    DG -- "mode: ATTRIBUTES" --> DV
    DG -- "mode: TRIANGLES" --> DI
    DG -- "mode: INDICES" --> DS
```
Sources: [js/README.md:22-40](), [js/meshopt_decoder.mjs:67-78]()

### Attribute Filtering
Vertex data often requires post-processing to restore original values. The `filter` parameter supports the following [js/README.md:34-35]():
*   `OCTAHEDRAL`: Decodes 3D unit vectors (normals/tangents) from 2D octahedral coordinates.
*   `QUATERNION`: Decodes unit quaternions using the "smallest-three" encoding.
*   `EXPONENTIAL`: Decodes floating-point data stored with shared exponents.
*   `COLOR`: Decodes RGBA colors, often utilizing YCoCg-R color space transformations.

## Asynchronous Decoding and Workers

For large meshes, synchronous decoding can block the main thread. MeshoptDecoder supports offloading work to a pool of Web Workers [js/README.md:42-44]().

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Pool as "Worker Pool"
    participant Worker as "Web Worker"
    
    Main->>Main: MeshoptDecoder.useWorkers(4)
    Main->>Pool: decodeGltfBufferAsync(count, size, source, mode)
    Pool->>Worker: Post Task
    Note over Worker: WASM Decompression
    Worker-->>Pool: Return Uint8Array
    Pool-->>Main: Resolve Promise<Uint8Array>
```
Sources: [js/README.md:43-48](), [js/meshopt_decoder.mjs:100-162]()

## Integration and Testing

### Loader Integration
The module is the standard decoder for `three.js` and `Babylon.js` when loading glTF files optimized by `gltfpack`. It handles the `EXT_meshopt_compression` extension by mapping glTF "modes" to internal decoder functions [js/README.md:36-39]().

### Verification
The decoder's correctness is verified through a suite of roundtrip tests where data is encoded by `MeshoptEncoder` and then decoded to ensure bit-perfect matching [js/meshopt_encoder.test.js:37-55]().

```javascript
// Example Roundtrip Test Logic
var encoded = encoder.encodeVertexBuffer(data, 16, 4);
var decoded = new Uint8Array(16 * 4);
decoder.decodeVertexBuffer(decoded, 16, 4, encoded);
assert.deepStrictEqual(decoded, data);
```
Sources: [js/meshopt_decoder.test.js:10-27](), [js/meshopt_encoder.test.js:37-55]()

## Data Flow: Decompression Pipeline

```mermaid
flowchart TB
    A["Compressed source: Uint8Array"] --> B{"WASM Interface"}
    B --> C["Block-based Decoding"]
    C --> D["Byte-group Unpacking"]
    D --> E["ZigZag/Delta Decoding"]
    E --> F{"Filter Applied?"}
    F -- "Yes" --> G["Filter Post-process\n(Oct/Quat/Exp/Color)"]
    F -- "No" --> H["Final Target Buffer"]
    G --> H
```
Sources: [js/meshopt_decoder_reference.js:48-160](), [js/README.md:34-35]()

Sources:
- [js/README.md:1-48]()
- [js/meshopt_decoder.mjs:3-78]()
- [js/meshopt_decoder.cjs:3-78]()
- [js/meshopt_decoder_reference.js:1-160]()
- [js/meshopt_decoder.test.js:1-27]()
- [js/meshopt_encoder.test.js:37-55]()

---

# Page: MeshoptSimplifier

# MeshoptSimplifier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/README.md
- js/index.d.ts
- js/index.js
- js/meshopt_clusterizer.js
- js/meshopt_encoder.js
- js/meshopt_encoder.test.js
- js/meshopt_simplifier.d.ts
- js/meshopt_simplifier.js
- js/meshopt_tangents.d.ts
- js/meshopt_tangents.js

</details>



MeshoptSimplifier, MeshoptEncoder, and MeshoptClusterizer are JavaScript/WebAssembly modules that provide high-performance mesh processing capabilities for web applications. These modules allow for mesh simplification, compression, and the generation of meshlets for modern GPU pipelines directly in the browser.

## Overview and Architecture

The JavaScript API is organized into several specialized modules, each wrapping a WebAssembly binary compiled from the core C++ library.

| Module | File | Key Responsibilities |
| :--- | :--- | :--- |
| **MeshoptSimplifier** | `meshopt_simplifier.js` | Edge-collapse and sloppy simplification, point cloud reduction. |
| **MeshoptEncoder** | `meshopt_encoder.js` | Vertex/Index encoding, vertex cache optimization, attribute filtering. |
| **MeshoptClusterizer** | `meshopt_clusterizer.js` | Meshlet generation and bounding volume computation. |
| **MeshoptTangents** | `meshopt_tangents.js` | Tangent space generation (MikkTSpace compatible). |

### System Entity Mapping
The following diagram bridges the high-level JavaScript API names to the underlying WebAssembly exports and internal data flow.

```mermaid
graph TD
    subgraph "JavaScript Space"
        JS_Simp["MeshoptSimplifier"]
        JS_Enc["MeshoptEncoder"]
        JS_Clust["MeshoptClusterizer"]
    end

    subgraph "WebAssembly Space (WASM)"
        W_Simp["meshopt_simplify"]
        W_SimpAttr["meshopt_simplifyWithAttributes"]
        W_EncV["meshopt_encodeVertexBuffer"]
        W_EncI["meshopt_encodeIndexBuffer"]
        W_BuildM["meshopt_buildMeshlets"]
        W_Sbrk["sbrk (Memory Allocation)"]
    end

    JS_Simp -- "calls" --> W_Simp
    JS_Simp -- "calls" --> W_SimpAttr
    JS_Enc -- "calls" --> W_EncV
    JS_Enc -- "calls" --> W_EncI
    JS_Clust -- "calls" --> W_BuildM

    JS_Simp & JS_Enc & JS_Clust -- "manages heap via" --> W_Sbrk
```
Sources: [js/meshopt_simplifier.js:203-250](), [js/meshopt_encoder.js:125-160](), [js/meshopt_clusterizer.js:101-135]()

## MeshoptSimplifier Module

The simplifier module provides high-quality mesh reduction. It supports attribute-aware simplification to preserve UVs and normals, as well as a "sloppy" mode for aggressive reduction where topology preservation is less critical.

### Key Functions
- `simplify`: Reduces triangle count based on geometry. [js/meshopt_simplifier.js:217-250]()
- `simplifyWithAttributes`: Reduces triangle count while weighing attributes like UVs or Normals. [js/meshopt_simplifier.js:252-312]()
- `simplifySloppy`: A faster, coarser simplification that doesn't guarantee topological equivalence. [js/meshopt_simplifier.js:359-395]()
- `simplifyPoints`: Specifically for point cloud reduction. [js/meshopt_simplifier.js:326-357]()

### Simplification Flags
Flags are passed as an array of strings to control algorithm behavior:
- `LockBorder`: Constraints boundary edges to prevent gaps.
- `Sparse`: Optimized for meshes with many disconnected components.
- `ErrorAbsolute`: Interprets the error threshold in world space units.
- `Prune`: Removes redundant vertices after simplification.

Sources: [js/meshopt_simplifier.d.ts:3-6](), [js/meshopt_simplifier.js:195-201]()

## MeshoptEncoder Module

This module implements data preprocessing and compression. It is the counterpart to `MeshoptDecoder` and is used to prepare buffers for efficient transmission or storage.

### Encoding Pipeline
The encoding process typically follows a specific sequence to maximize compression ratios:

```mermaid
flowchart LR
    Input["Raw Mesh Data"] --> Reorder["reorderMesh / optimizeVertexCache"]
    Reorder --> Quantize["Quantization / Filtering"]
    Quantize --> Encode["encodeVertexBuffer / encodeIndexBuffer"]
    Encode --> Output["Compressed Binary"]
```
Sources: [js/README.md:52-61](), [js/meshopt_encoder.js:125-160]()

### Core Encoding Functions
- `optimizeVertexCache`: Reorders indices to improve GPU post-transform cache hit rates. [js/meshopt_encoder.js:125-141]()
- `encodeVertexBuffer`: Compresses vertex data using bit-stream encoding. [js/meshopt_encoder.js:205-224]()
- `encodeIndexBuffer`: Compresses index data using edge-FIFO and varint encoding. [js/meshopt_encoder.js:252-271]()
- `encodeFilterOct`: Encodes unit vectors (normals/tangents) into 8-bit or 12-bit octahedral representation. [js/meshopt_encoder.js:315-334]()

## MeshoptClusterizer Module

Designed for modern rendering pipelines (Task/Mesh Shaders), this module partitions a mesh into small, coherent clusters called meshlets.

### Meshlet Generation Logic
Meshlets are defined by a maximum number of vertices and triangles (typically 64 vertices and 124 triangles).

```mermaid
flowchart TD
    subgraph "buildMeshlets(indices, vertex_count, ...)"
        Init["Allocate Result Buffers"]
        CallWasm["WASM: meshopt_buildMeshlets"]
        Process["Process Meshlet Offsets"]
        Return["Return Meshlet Array"]
    end

    subgraph "Data Structure"
        M["Meshlet Object"]
        M --> V["vertices: Uint32Array"]
        M --> T["triangles: Uint8Array"]
    end
```
Sources: [js/meshopt_clusterizer.js:101-135](), [js/meshopt_clusterizer.js:145-179]()

### Key Functions
- `buildMeshlets`: Partitions a mesh into clusters. [js/meshopt_clusterizer.js:101-135]()
- `computeMeshletBounds`: Calculates bounding spheres and cones (for backface culling) for a specific meshlet. [js/meshopt_clusterizer.js:181-209]()

## MeshoptTangents Module

This module provides a standalone utility for generating tangent spaces, essential for normal mapping.

- `generateTangents`: Computes tangents using an algorithm compatible with MikkTSpace. It requires positions, normals, and UV coordinates as input. [js/meshopt_tangents.js:50-106]()

Sources: [js/meshopt_tangents.d.ts:10-19]()

## Memory and Lifecycle Management

All modules share a common WebAssembly infrastructure. Since WASM operates on a linear memory heap, the JavaScript wrappers manage data transfer.

1.  **Ready Promise**: Each module exposes a `.ready` promise that must resolve before any functions are called. [js/README.md:12]()
2.  **Heap Allocation**: The `sbrk` export from the WASM instance is used to allocate space on the heap for input/output buffers. [js/meshopt_simplifier.js:41-49]()
3.  **Data Flow**:
    - JavaScript `TypedArray` is copied into the WASM heap.
    - The WASM function is executed on the heap pointers.
    - Results are copied back into a new JavaScript `TypedArray`.

Sources: [js/meshopt_simplifier.js:21-26](), [js/meshopt_simplifier.js:50-69]()

---

# Page: Web Demos

# Web Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/index.html
- demo/simplify.html
- gltf/cli.js
- gltf/library.js
- js/meshopt_decoder.cjs
- js/meshopt_decoder.mjs

</details>



## Purpose and Scope

This document describes the web-based demonstrations that showcase the capabilities of the meshoptimizer library in a browser environment. The web demos provide an interactive way to visualize and experiment with the library's mesh optimization algorithms, particularly mesh simplification and decompression. These demos utilize WebAssembly (WASM) modules to provide near-native performance for mesh processing directly in the browser.

## Overview of Web Demo Architecture

The meshoptimizer web demos leverage WebAssembly to bring the library's native C++ implementation to the browser. The demos are built using [three.js](https://threejs.org/) for rendering and visualization, with core mesh processing performed by WASM modules.

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["HTML/CSS UI Elements"]
        Controls["lil-gui Controls"]
        FileInput["File Input (.obj, .glb)"]
        Stats["Stats Display"]
    end

    subgraph "Rendering Layer"
        ThreeJS["Three.js Renderer"]
        Scene["Three.js Scene"]
        Camera["PerspectiveCamera"]
        Models["Mesh / Points Objects"]
    end

    subgraph "Mesh Processing (WASM)"
        MeshoptSimplifier["MeshoptSimplifier"]
        MeshoptDecoder["MeshoptDecoder"]
        Gltfpack["gltfpack JS CLI"]
    end

    FileInput -->|Load| ThreeJS
    UI --> Controls
    Controls -->|Params| MeshoptSimplifier
    MeshoptSimplifier -->|Update| Models
    MeshoptDecoder -->|Decompress| Models
    Scene --> ThreeJS
    ThreeJS --> Stats
    Gltfpack -->|Optimize| Models
```

Sources: [demo/simplify.html:125-132](), [demo/index.html:49-51](), [gltf/library.js:15-22]()

## Mesh Viewer Demo (index.html)

The `demo/index.html` file serves as a baseline viewer for optimized glTF models. It specifically demonstrates the integration of `MeshoptDecoder` with the Three.js `GLTFLoader` to handle compressed mesh data.

### Implementation and Data Flow
The demo initializes a standard Three.js scene and configures the `GLTFLoader` to use the `MeshoptDecoder` module. This allows the browser to transparently decompress files that use the `EXT_meshopt_compression` extension.

- **Initialization**: Sets up `THREE.PerspectiveCamera` [demo/index.html:67-70]() and `THREE.Scene` [demo/index.html:71-72]().
- **Decompression**: The loader is provided with the decoder via `loader.setMeshoptDecoder(MeshoptDecoder)` [demo/index.html:89]().
- **Asset Loading**: Loads `pirate.glb` [demo/index.html:91](), scales it to fit the view [demo/index.html:94-96](), and plays the last animation clip using `THREE.AnimationMixer` [demo/index.html:101-105]().

Sources: [demo/index.html:63-120](), [demo/index.html:49-51]()

## Interactive Simplification Demo (simplify.html)

The `demo/simplify.html` demo provides an interactive interface for experimenting with mesh simplification. It allows users to load models and apply various simplification algorithms with different parameters to see results in real-time.

### Features and Capabilities
- **Multi-Model Support**: Load multiple `.obj` or `.glb` files simultaneously [demo/simplify.html:179-184]().
- **Grid Layout**: View models in a configurable grid (up to 6 columns) for side-by-side comparison [demo/simplify.html:204-205]().
- **Real-time Statistics**: Displays triangle/vertex counts and error metrics for each view [demo/simplify.html:542-559]().
- **Advanced Simplification**: Supports "Sloppy" simplification [demo/simplify.html:208](), attribute-aware simplification [demo/simplify.html:216](), and border locking [demo/simplify.html:211]().

### UI to Code Mapping

```mermaid
classDiagram
    class Settings {
        +boolean wireframe
        +number ratio
        +boolean sloppy
        +boolean lockBorder
        +boolean useAttributes
        +number normalWeight
        +number colorWeight
        +number textureWeight
        +boolean autoLod
        +function loadFile()
    }
    
    class SimplifierJS {
        +simplify(indices, positions, target)
        +simplifyWithAttributes(indices, positions, target, attributes, weights)
        +simplifySloppy(indices, positions, target)
    }

    class SimplifyHTML {
        +simplifyMesh(mesh, ratio)
        +updateStatsDisplay(index, stats)
    }

    Settings --> SimplifyHTML : drives parameters
    SimplifyHTML --> SimplifierJS : calls WASM wrapper
```

Sources: [demo/simplify.html:149-195](), [js/meshopt_simplifier.js:217-312](), [demo/simplify.html:307-428]()

### Key Implementation Logic
The core of the demo is the `simplifyMesh` function [demo/simplify.html:307](). It extracts geometry data from Three.js `BufferGeometry`, converts it to typed arrays, and passes it to the `MeshoptSimplifier`.

- **Attribute Weighting**: When `useAttributes` is enabled, it passes weights for normals, colors, and UVs to `MeshoptSimplifier.simplifyWithAttributes` [demo/simplify.html:380-394]().
- **Automatic LOD**: The `updateAutoLod` function [demo/simplify.html:209-219]() dynamically recalculates the simplification ratio based on the distance from the `camera` to the model.
- **WASM Memory Management**: The `MeshoptSimplifier` wrapper handles the allocation and deallocation of buffers in the WASM heap during these calls.

Sources: [demo/simplify.html:307-428](), [demo/simplify.html:209-219](), [js/meshopt_simplifier.js:79-97]()

## gltfpack JavaScript CLI

The `gltf/` directory contains a JavaScript-based interface for the `gltfpack` tool, allowing it to run in Node.js or browser environments.

### Component Structure
- **gltf/library.js**: The core wrapper that initializes the `library.wasm` module [gltf/library.js:10-23](). It implements a virtual file system (VFS) using the WASI (WebAssembly System Interface) pattern to handle file I/O within the WASM environment [gltf/library.js:79-111]().
- **gltf/cli.js**: A Node.js entry point that maps the local file system to the `pack` function's interface [gltf/cli.js:8-15]().

### WASI Implementation in gltfpack
Since the native `gltfpack` code expects a file system, `library.js` provides a `wasi` object that emulates standard system calls:
- `fd_read` / `fd_write`: Transfers data between the WASM memory heap and the provided JavaScript interface [gltf/library.js:238-287]().
- `path_open32`: Intercepts file open requests to call the `iface.read` or `iface.write` methods [gltf/library.js:114-150]().

```mermaid
flowchart LR
    subgraph "JavaScript Host"
        CLI["cli.js / Browser Script"]
        Iface["iface (read/write)"]
    end

    subgraph "gltf/library.js"
        Pack["pack() function"]
        WASI["WASI Emulation Layer"]
    end

    subgraph "WebAssembly"
        NativePack["pack (C++ export)"]
        Heap["WASM Memory"]
    end

    CLI --> Pack
    Pack --> NativePack
    NativePack --> WASI
    WASI --> Iface
    Iface --> CLI
```

Sources: [gltf/library.js:36-64](), [gltf/library.js:79-287](), [gltf/cli.js:8-17]()

## Summary of Web Demo Files

| File | Purpose | Key Dependencies |
| :--- | :--- | :--- |
| `demo/index.html` | Basic viewer for meshopt-compressed GLB files. | `MeshoptDecoder`, `three.js` |
| `demo/simplify.html` | Interactive testbed for simplification algorithms. | `MeshoptSimplifier`, `lil-gui` |
| `gltf/library.js` | WASM wrapper for `gltfpack` with VFS support. | `library.wasm` |
| `gltf/cli.js` | Node.js command line interface for `gltfpack`. | `gltf/library.js`, `fs` |

Sources: [demo/index.html:49-51](), [demo/simplify.html:125-132](), [gltf/library.js:1-10](), [gltf/cli.js:1-4]()

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .github/workflows/cifuzz.yml
- .github/workflows/release.yml
- CMakeLists.txt
- Makefile

</details>



This document provides an overview of how to build and test the meshoptimizer library. It covers the available build systems, configuration options, testing approaches, and compilation of various components including the core library, tools, and WebAssembly modules.

## Build System Overview

Meshoptimizer provides flexible build options to accommodate different integration needs and development workflows. It maintains a dual build system: a standard `Makefile` for Unix-like environments and WebAssembly compilation, and `CMakeLists.txt` for cross-platform support (including Windows/MSVC).

### Build System Architecture
```mermaid
graph TD
    subgraph "Build Systems"
        "CMakeLists.txt"["CMake Build System"] --> "meshoptimizer"["meshoptimizer Library"]
        "CMakeLists.txt" --> "demo"["demo (meshoptdemo)"]
        "CMakeLists.txt" --> "gltfpack"["gltfpack Tool"]
        
        "Makefile"["Makefile Build System"] --> "libmeshoptimizer.a"["libmeshoptimizer.a"]
        "Makefile" --> "meshoptdemo"["meshoptdemo"]
        "Makefile" --> "gltfpack_make"["gltfpack"]
        "Makefile" --> "js"["JavaScript Modules"]
        "Makefile" --> "wasm"["WebAssembly Modules"]
        
        "DirectSource"["Direct Source Integration"] --> "ProjectBuild"["Project Build System"]
    end
    
    "meshoptimizer" --> "LibOutput"["Static/Shared Library"]
    "libmeshoptimizer.a" --> "LibOutput"
    "ProjectBuild" --> "ApplicationOutput"["Application with Embedded Library"]
```

Sources: [CMakeLists.txt:1-176](), [Makefile:1-125]()

## Building the Core Library

The library can be built using three main approaches:

### Using CMake
CMake is the recommended approach for most users, especially on Windows.

```bash
cmake -B build
cmake --build build
```

Key CMake configuration options defined in `CMakeLists.txt`:

| Option | Description | Default |
|--------|-------------|---------|
| `MESHOPT_BUILD_DEMO` | Build the demo application | OFF |
| `MESHOPT_BUILD_GLTFPACK` | Build the gltfpack tool | OFF |
| `MESHOPT_BUILD_SHARED_LIBS` | Build shared libraries | OFF |
| `MESHOPT_WERROR` | Treat warnings as errors | OFF |
| `MESHOPT_INSTALL` | Install the library | ON |

For details, see [Build System](#7.1).

Sources: [CMakeLists.txt:17-22](), [CMakeLists.txt:80-86](), [CMakeLists.txt:119-126]()

### Using Makefile
The `Makefile` supports various configurations via the `config` variable:

```bash
make config=release
```

| Config | Description |
|--------|-------------|
| `debug` | Debug build with `-g` (default) |
| `release` | Optimized build with `-O3 -DNDEBUG` |
| `coverage` | Code coverage instrumentation |
| `sanitize` | Address and UB sanitizers |
| `release-avx2` | Release build with AVX2 support |
| `release-avx512` | Release build with AVX-512 support |
| `release-scalar` | Release build without SIMD (`MESHOPTIMIZER_NO_SIMD`) |

Sources: [Makefile:3-6](), [Makefile:83-102](), [Makefile:109-112]()

### Direct Inclusion
For simpler projects, you can directly include the source files listed in the `SOURCES` variable of `CMakeLists.txt` [CMakeLists.txt:28-50]() into your own build system.

## Building Tools and Applications

### Demo Application
The demo application (built from `demo/main.cpp`, `demo/nanite.cpp`, and `demo/tests.cpp`) serves as both a reference implementation and a test runner.

*   **CMake**: Enable `MESHOPT_BUILD_DEMO`.
*   **Makefile**: Run `make all` or `make meshoptdemo`.

Sources: [CMakeLists.txt:119-124](), [Makefile:20-21](), [Makefile:127]()

### Building gltfpack
`gltfpack` is a command-line tool for optimizing glTF files. It can be linked against optional dependencies like `basis_universal` and `libwebp` for advanced texture compression.

*   **CMake**: Set `MESHOPT_GLTFPACK_BASISU_PATH` or `MESHOPT_GLTFPACK_LIBWEBP_PATH`.
*   **Makefile**: Use `BASISU=/path/to/basisu` variable.

Sources: [CMakeLists.txt:25-26](), [CMakeLists.txt:136-172](), [Makefile:30-34]()

### Building WebAssembly/JavaScript Modules
The `Makefile` contains specialized targets for building WASM modules using `wasi-sdk`.

```bash
make js
```

This generates modules like `meshopt_decoder.js`, `meshopt_encoder.js`, and `meshopt_simplifier.js` by compiling specific source subsets (e.g., `WASM_DECODER_SOURCES`) with targeted exports.

Sources: [Makefile:48-61](), [Makefile:147](), [Makefile:171-193]()

## Testing Framework

Meshoptimizer includes a multi-layered testing infrastructure.

### Test Suite Components
```mermaid
graph TD
    subgraph "Testing Entities"
        "tests.cpp"["demo/tests.cpp"] -- "Unit Tests" --> "meshoptdemo"
        "codectest.cpp"["tools/codectest.cpp"] -- "Compatibility" --> "codectest"
        "codecfuzz.cpp"["tools/codecfuzz.cpp"] -- "Fuzzing" --> "codecfuzz"
        "gltfpack" -- "Validation" --> "gltfpack -test"
    end

    subgraph "CI/CD (GitHub Actions)"
        "build.yml"["build.yml"] -- "Platform matrix" --> "Unix/Windows/NodeJS"
        "cifuzz.yml"["cifuzz.yml"] -- "Continuous Fuzzing" --> "OSS-Fuzz"
        "release.yml"["release.yml"] -- "Artifacts" --> "NPM/Binaries"
    end
```

Sources: [Makefile:129-133](), [.github/workflows/build.yml:13-150](), [.github/workflows/cifuzz.yml:1-34]()

### Running Tests
*   **Basic Check**: `make check` runs the unit tests in `demo/tests.cpp`.
*   **Model Test**: `make test files=path/to/model.obj` runs the optimization pipeline on a specific asset.
*   **gltfpack Test**: `gltfpack -test` validates optimized files against the original input.
*   **Node.js Tests**: CI runs specific JS tests like `node js/meshopt_decoder.test.js`.

For details, see [Test Suite](#7.2).

Sources: [Makefile:129-133](), [.github/workflows/build.yml:82-91](), [.github/workflows/build.yml:113]()

## Continuous Integration (CI/CD)

The project uses GitHub Actions to automate building and testing across a wide matrix of environments:
*   **Unix**: Ubuntu (x64, ARM), macOS.
*   **Windows**: x64, x86, ARM64 via MSVC.
*   **Web**: Node.js tests for WASM/JS modules.
*   **Fuzzing**: Integration with OSS-Fuzz via `cifuzz.yml`.

For details, see [CI/CD Workflows](#7.3).

Sources: [.github/workflows/build.yml:14-62](), [.github/workflows/cifuzz.yml:11-27]()

## Code Formatting

Consistency is maintained via automated formatting:
*   **C++**: `make format` uses `clang-format`.
*   **JavaScript**: `make formatjs` uses `prettier`.

Sources: [Makefile:141-145]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Makefile
- extern/cgltf.h
- extern/fast_obj.h
- extern/sdefl.h
- gltf/parseobj.cpp
- tools/wasmpack.py
- tools/wasmstubs.cpp

</details>



The meshoptimizer library features a robust build system designed to support a wide range of platforms, from native desktop environments (Windows, Linux, macOS) to mobile (iOS) and web (WebAssembly). The system is dual-tracked, providing both a high-performance **Makefile** for Unix-like environments and WASM compilation, and a **CMake** system for cross-platform integration and Windows development.

## Build Tools and Prerequisites

The library is designed with minimal dependencies, but specific components require external tools:

*   **C/C++ Compiler**: Supports C++98 for the core library [Makefile:26]() and C++11 for tools like `gltfpack` and the demo [Makefile:27-28]().
*   **WASI SDK**: Required for compiling the library into WebAssembly modules [Makefile:36-38]().
*   **Python 3**: Used by the `wasmpack.py` script to post-process and embed WASM binaries into JavaScript wrappers [tools/wasmpack.py:1-4]().
*   **External Dependencies (gltfpack)**: 
    *   **cgltf**: Single-file glTF 2.0 parser [extern/cgltf.h:2-4]().
    *   **fast_obj**: Fast Wavefront OBJ parser [extern/fast_obj.h:2-4]().
    *   **sdefl**: Small Deflate implementation for compression [extern/sdefl.h:1-3]().
    *   **Basis Universal**: Optional for texture compression [CMakeLists.txt:25]().
    *   **libwebp**: Optional for WebP image encoding [CMakeLists.txt:26]().

Sources: [Makefile:26-38](), [CMakeLists.txt:25-26](), [tools/wasmpack.py:1-4]()

## Build Configurations

The build system uses a `config` variable to toggle compiler optimizations, SIMD features, and diagnostic tools.

```mermaid
graph TD
    subgraph "Configuration Mapping"
        Config["config=..."] --> Debug["debug: -g"]
        Config --> Release["release: -O3 -DNDEBUG"]
        Config --> RelAVX["release-avx: -mavx"]
        Config --> RelAVX512["release-avx512: -mavx512vl -mavx512vbmi..."]
        Config --> RelScalar["release-scalar: -DMESHOPTIMIZER_NO_SIMD"]
        Config --> Sanitize["sanitize: -fsanitize=address,undefined"]
        Config --> Fuzz["fuzz: -fsanitize=fuzzer"]
    end
```
Sources: [Makefile:3](), [Makefile:83-119]()

| Configuration | Key Compiler Flags | Description |
| :--- | :--- | :--- |
| `debug` | `-g -Wall -Wextra` | Default development build [Makefile:3, 22](). |
| `release` | `-O3 -DNDEBUG` | Standard optimized build [Makefile:83-85](). |
| `release-avx512` | `-mavx512vl -mavx512vbmi2` | Enables advanced SIMD for vertex filtering [Makefile:96-98](). |
| `release-scalar` | `-DMESHOPTIMIZER_NO_SIMD` | Forces portable scalar code paths [Makefile:100-102](). |
| `iphone` | `-arch arm64 -isysroot ...` | iOS cross-compilation target [Makefile:68-73](). |

Sources: [Makefile:22-119]()

## Project Components and Build Targets

The build system produces three primary categories of artifacts: the static library, command-line tools, and WebAssembly modules.

```mermaid
graph LR
    subgraph "Source Space"
        SRC["src/*.cpp"]
        GLTF["gltf/*.cpp"]
        DEMO["demo/*.cpp"]
    end

    subgraph "Build Artifacts"
        LIB["libmeshoptimizer.a"]
        GPACK["gltfpack"]
        DEMOBIN["meshoptdemo"]
    end

    SRC -- "Makefile: LIBRARY_SOURCES" --> LIB
    LIB -- "link" --> GPACK
    LIB -- "link" --> DEMOBIN
    GLTF -- "Makefile: GLTFPACK_SOURCES" --> GPACK
    DEMO -- "Makefile: DEMO_SOURCES" --> DEMOBIN
```
Sources: [Makefile:8-20](), [Makefile:163-164]()

### Main Targets
*   **libmeshoptimizer.a**: The core static library containing all optimization algorithms [Makefile:19]().
*   **meshoptdemo**: A diagnostic tool that runs the test suite and provides performance benchmarks [Makefile:20, 129-130]().
*   **gltfpack**: A command-line tool for optimizing glTF files [Makefile:152-153](). It links against the core library and optionally against `basisu_encoder` and `webp` [CMakeLists.txt:149, 162]().

Sources: [Makefile:19-164](), [CMakeLists.txt:149-162]()

## WebAssembly and JavaScript Pipeline

The library provides a specialized pipeline for generating WebAssembly modules used in the `meshoptimizer` NPM package.

### WASM Modules
The Makefile defines several WASM targets, each exporting a subset of the API to minimize binary size:
*   **decoder**: Contains `meshopt_decodeVertexBuffer`, `meshopt_decodeIndexBuffer`, and filters [Makefile:48-49]().
*   **encoder**: Contains optimization and encoding functions [Makefile:51-52]().
*   **simplifier**: Contains `meshopt_simplify` and variants [Makefile:54-55]().
*   **clusterizer**: Contains meshlet and bounding volume utilities [Makefile:57-58]().

### wasmpack.py Post-processing
Because these modules are intended for use in environments without easy file access, the build system uses `tools/wasmpack.py` to embed the `.wasm` binary directly into a JavaScript string.

1.  **Compression**: The script uses a custom frequency-based encoding table to represent WASM bytes as printable characters [tools/wasmpack.py:7-22]().
2.  **Patching**: The script identifies a placeholder in the `.js` or `.mjs` files (marked with `// embed!`) and replaces it with the encoded WASM string [tools/wasmpack.py:34-40]().

Sources: [Makefile:48-61](), [tools/wasmpack.py:7-40]()

## CMake Configuration Options

For integration into larger projects, `CMakeLists.txt` provides several toggles:

*   `MESHOPT_BUILD_DEMO`: Enables building the `meshoptdemo` executable [CMakeLists.txt:17]().
*   `MESHOPT_BUILD_GLTFPACK`: Enables building the `gltfpack` tool [CMakeLists.txt:18]().
*   `MESHOPT_WERROR`: Treats all compiler warnings as errors [CMakeLists.txt:21]().
*   `MESHOPT_BUILD_SHARED_LIBS`: Switches from static to shared library (.dll/.so) [CMakeLists.txt:19]().
*   `MESHOPT_GLTFPACK_BASISU_PATH`: Path to the Basis Universal source for texture compression support [CMakeLists.txt:25]().

### SIMD and WASM SIMD128
The build system detects and enables SIMD where possible. For WebAssembly, a specific `decoder_simd.wasm` is built using the `-msimd128` flag and the `MESHOPTIMIZER_VERTEXFILTER_SIMDNOTAIL` definition to optimize the filter loops [Makefile:175-177]().

Sources: [CMakeLists.txt:17-25](), [Makefile:175-177]()

## External Dependencies

The `gltfpack` tool relies on several external single-header libraries located in the `extern/` directory:

| Dependency | File | Purpose |
| :--- | :--- | :--- |
| **cgltf** | `extern/cgltf.h` | glTF 2.0 parsing [extern/cgltf.h:2](). |
| **fast_obj** | `extern/fast_obj.h` | Wavefront OBJ parsing [extern/fast_obj.h:2](). |
| **sdefl** | `extern/sdefl.h` | RFC 1951 (Deflate) compression [extern/sdefl.h:3](). |

These are integrated into the `gltfpack` build target [CMakeLists.txt:52-68](). When building for WASM, the library uses `tools/wasmstubs.cpp` to provide minimal `libc` replacements like `sbrk`, `memcpy`, and `memset` to avoid bloat from standard libraries [tools/wasmstubs.cpp:14-103]().

Sources: [extern/cgltf.h:2](), [extern/fast_obj.h:2](), [extern/sdefl.h:3](), [CMakeLists.txt:52-68](), [tools/wasmstubs.cpp:14-103]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/pirate.obj
- demo/tests.cpp
- gltf/fuzz.dict
- gltf/fuzz.glb
- src/opacitymap.cpp
- tools/codecbench.cpp
- tools/codecfuzz.cpp
- tools/codectest.cpp

</details>



This document describes the test suite of the meshoptimizer library, explaining the implementation of unit tests, fuzzing targets, and benchmarking tools used to ensure algorithmic correctness and performance.

## Overview

The meshoptimizer test suite provides comprehensive verification of library functionality, ensuring algorithmic correctness and maintaining compatibility across changes. It consists of focused unit tests, automated fuzzing targets, and regression tests for the `gltfpack` tool.

```mermaid
flowchart TD
    subgraph "Test Suite Components"
        UnitTests["demo/tests.cpp (Unit Tests)"]
        Fuzzers["tools/*fuzz.cpp (Fuzzing)"]
        Tools["tools/codectest.cpp (Codec Testing)"]
        Bench["tools/codecbench.cpp (Benchmarking)"]
        GltfTest["gltfpack -test (Regression)"]
    end

    UnitTests --> Codecs["Index/Vertex Codecs"]
    UnitTests --> Simplifier["Mesh Simplification"]
    UnitTests --> Filters["Vertex Filters"]
    UnitTests --> Meshlets["Meshlet Generation"]

    Fuzzers --> Robustness["Memory Safety & Robustness"]
    Bench --> Performance["Throughput & Latency"]
    GltfTest --> Integration["End-to-End glTF Optimization"]
```

Sources: [demo/tests.cpp:1-13](), [tools/codecfuzz.cpp:143-184](), [tools/codecbench.cpp:58-106]()

## Unit Tests (`demo/tests.cpp`)

The primary test suite is contained in `demo/tests.cpp`. It is designed as a standalone test runner that uses standard `assert()` statements to verify library behavior. To ensure tests are effective, `NDEBUG` is explicitly undefined [demo/tests.cpp:10-13]().

### Data Flow and Implementation
The unit tests typically follow a "Roundtrip" pattern:
1. Define a known input (e.g., `kIndexBuffer` [demo/tests.cpp:24]()).
2. Process the input (e.g., `meshopt_encodeIndexBuffer` [demo/tests.cpp:142]()).
3. Verify the output against a golden reference or decode it back and compare with the original.

### Key Test Categories

| Category | Description | Key Functions |
| :--- | :--- | :--- |
| **Index Codec** | Verifies V0/V1 encoding, restarts, and memory safety. | `decodeIndexV0`, `decodeIndexV1`, `decodeIndexMemorySafe` |
| **Vertex Codec** | Tests bit groups, deltas, and sentinel values. | `decodeVertexV0`, `decodeVertexV1`, `decodeVertexMemorySafe` |
| **Filters** | Validates octahedral, quaternion, and exponential filters. | `decodeFilterOct8`, `decodeFilterQuat12`, `decodeFilterExp` |
| **Simplification** | Tests edge collapses, attribute weights, and border locks. | `simplify`, `simplifyAttr`, `simplifyLockBorder` |
| **Meshlets** | Validates cluster generation and local optimization. | `meshletsDense`, `meshletsSparse`, `meshletsMax` |
| **Utilities** | Tests quantization, adjacency, and custom allocators. | `quantizeFloat`, `adjacency`, `customAllocator` |

Sources: [demo/tests.cpp:80-117](), [demo/tests.cpp:403-450](), [demo/tests.cpp:716-750](), [demo/tests.cpp:1460-1500](), [demo/tests.cpp:1169-1200](), [demo/tests.cpp:2300-2395]()

## Fuzzing Targets

The library includes specialized fuzzers located in the `tools/` directory. These are designed to be used with `libFuzzer` or `AFL` to discover memory safety issues and edge-case crashes.

### `codecfuzz.cpp`
This target fuzzes the vertex and index decoders with untrusted data. It checks:
- **Decoder Robustness**: Ensuring `meshopt_decodeIndexBuffer` and `meshopt_decodeVertexBuffer` handle malformed input without crashing [tools/codecfuzz.cpp:145-158]().
- **Roundtrip Integrity**: Generating random data, encoding it, and ensuring the decoded result matches exactly [tools/codecfuzz.cpp:20-44]().
- **Meshlet Safety**: Validating `meshopt_decodeMeshlet` against randomized byte streams [tools/codecfuzz.cpp:51-67]().

### Other Fuzzers
- **`simplifyfuzz.cpp`**: Targets the mesh simplifier by providing randomized mesh topologies and attribute data.
- **`clusterfuzz.cpp`**: Targets the meshlet generation and cluster bounds logic.

Sources: [tools/codecfuzz.cpp:1-184](), [gltf/fuzz.dict:1-225]()

## Codec Testing and Benchmarking

### `codectest.cpp`
This tool is used to evaluate compression ratios across a variety of datasets. It can compare meshoptimizer's native vertex encoding against general-purpose compressors like `LZ4` and `Zstandard` [tools/codectest.cpp:40-49](). It includes a `-test` mode to run regression tests on specific encoded files [tools/codectest.cpp:161-170]().

### `codecbench.cpp`
This utility measures the throughput of the codecs and filters. It provides metrics in GB/sec for:
- **Decoding**: `meshopt_decodeVertexBuffer` and `meshopt_decodeIndexBuffer` [tools/codecbench.cpp:82-104]().
- **Filtering**: `meshopt_decodeFilterOct`, `meshopt_decodeFilterQuat`, and `meshopt_decodeFilterExp` [tools/codecbench.cpp:122-160]().
- **Meshlets**: `meshopt_decodeMeshlet` performance [tools/codecbench.cpp:201-218]().

```mermaid
graph LR
    subgraph "Benchmarking Flow"
        Source["Source Data"] --> Opt["meshopt_optimizeVertexCache"]
        Opt --> Encode["meshopt_encodeVertexBuffer"]
        Encode --> Loop["Benchmark Loop (50 iterations)"]
        Loop --> Decode["meshopt_decodeVertexBuffer"]
        Decode --> Metrics["Throughput (GB/sec)"]
    end
```

Sources: [tools/codectest.cpp:15-38](), [tools/codecbench.cpp:58-106](), [tools/codecbench.cpp:108-162]()

## gltfpack Regression Testing

The `gltfpack` tool features a `-test` mode used for large-scale regression testing against the `glTF-Sample-Assets` repository.

### Test Assets
- **`pirate.obj`**: A standard reference mesh used for unit tests and manual verification [demo/pirate.obj:1-20]().
- **`fuzz.glb`**: A minimal glTF binary file used as a seed for the gltfpack fuzzer [gltf/fuzz.glb:1-24]().

### Implementation Details
When `gltfpack` is run in test mode, it performs the following:
1. Loads a glTF file.
2. Applies the optimization pipeline (simplification, quantization, compression).
3. Validates the output structure.
4. Optionally compares the rendered result or geometric error against known baselines.

Sources: [gltf/fuzz.glb:1-24](), [demo/pirate.obj:1-20]()

## Running the Tests

Tests can be executed via the provided Makefile targets:

| Command | Action |
| :--- | :--- |
| `make check` | Compiles and runs the `demo/tests.cpp` unit tests. |
| `make codectest` | Builds the codec testing tool. |
| `make codecfuzz` | Builds the fuzzer (requires `clang` with `-fsanitize=fuzzer`). |
| `make test` | Runs gltfpack regression tests (requires external assets). |

Sources: [demo/tests.cpp:2397-2506]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/codecov.yml
- .github/workflows/build.yml
- .github/workflows/cifuzz.yml
- .github/workflows/release.yml
- tools/codecbench.cpp
- tools/codecfuzz.cpp
- tools/codectest.cpp
- tools/vcachetester.cpp
- tools/vcachetuner.cpp

</details>



This document details the continuous integration and delivery pipelines for the meshoptimizer library. These workflows automate building, testing, benchmarking, and releasing the library across multiple platforms and environments using GitHub Actions.

## CI/CD Overview

The project utilizes GitHub Actions to manage its lifecycle. The pipelines are triggered by pushes to the `master` branch or pull requests, excluding changes to markdown files.

```mermaid
flowchart TD
    subgraph "Triggers"
        Push["push: master"]
        PR["pull_request"]
    end

    subgraph "Workflows"
        Build["build.yml\nContinuous Integration"]
        Release["release.yml\nContinuous Delivery"]
        CIFuzz["cifuzz.yml\nContinuous Fuzzing"]
    end

    subgraph "External Tools"
        Codecov["Codecov\nCoverage Reporting"]
        OSSFuzz["OSS-Fuzz\nFuzzing Infrastructure"]
    end

    Push --> Build & Release & CIFuzz
    PR --> Build & CIFuzz

    Build -- "gcov data" --> Codecov
    CIFuzz -- "Build/Run" --> OSSFuzz
```
Sources: [.github/workflows/build.yml:3-11](), [.github/workflows/release.yml:3-9](), [.github/workflows/cifuzz.yml:3-9]()

## GitHub Actions Workflows

### Main CI Pipeline (build.yml)

The `build.yml` workflow is the primary integration pipeline. It ensures that every commit compiles and passes tests across a matrix of operating systems and compilers.

#### Jobs and Configurations

| Job | OS/Runner | Purpose |
| :--- | :--- | :--- |
| `unix` | `ubuntu-latest`, `ubuntu-arm`, `macos-latest` | Tests with `clang` and `gcc`. Runs `make test` with `sanitize`, `debug`, `release`, and `coverage` configs. [.github/workflows/build.yml:14-50]() |
| `windows` | `windows-latest` (x64/x86), `windows-11-arm` | Validates MSVC builds via CMake. Runs `meshoptdemo.exe` on `pirate.obj`. [.github/workflows/build.yml:52-73]() |
| `nodejs` | `ubuntu-latest` | Validates JavaScript/WASM modules. Tests `meshopt_decoder`, `meshopt_encoder`, `meshopt_simplifier`, and `meshopt_clusterizer`. [.github/workflows/build.yml:75-98]() |
| `gltfpack` | `ubuntu-latest` | Functional testing of `gltfpack` using `glTF-Sample-Assets`. Validates output with `gltf_validator`. [.github/workflows/build.yml:100-121]() |
| `gltfpack-js` | `ubuntu-latest` | Builds `library.wasm` using `wasi-sdk` and tests the JS CLI. [.github/workflows/build.yml:123-148]() |
| `gltfpack-full` | `ubuntu-latest` | Build test for `gltfpack` with external dependencies: `basis_universal` and `libwebp`. [.github/workflows/build.yml:150-167]() |
| `gltfpack-coverage` | `ubuntu-latest` | Specialized `gltfpack` run to maximize code coverage for the CLI tool. [.github/workflows/build.yml:169-214]() |

Sources: [.github/workflows/build.yml:13-214]()

### Release Automation (release.yml)

The `release.yml` workflow automates the creation of production-ready binaries and NPM packages.

*   **gltfpack Binaries**: Builds optimized executables for Windows, Ubuntu, and macOS. These builds include full support for texture compression by integrating `zeux/basis_universal` and `webmproject/libwebp`. [.github/workflows/release.yml:11-54]()
*   **NPM Packages**: Builds the WASM modules using `wasi-sdk` and generates `.tgz` packages for both the `gltfpack` tool and the `meshoptimizer` JS library. [.github/workflows/release.yml:56-86]()

Sources: [.github/workflows/release.yml:10-87]()

### Continuous Fuzzing (cifuzz.yml)

The `cifuzz.yml` workflow integrates with Google's OSS-Fuzz. It builds and runs fuzzers on every PR to detect memory safety issues or logic errors in decoders and simplifiers.

*   **Fuzzing Targets**: Targets defined in `tools/codecfuzz.cpp`, `tools/simplifyfuzz.cpp`, and `tools/clusterfuzz.cpp`.
*   **Implementation**: Uses `LLVMFuzzerTestOneInput` to feed random data into functions like `meshopt_decodeIndexBuffer`, `meshopt_decodeVertexBuffer`, and `meshopt_decodeMeshlet`. [tools/codecfuzz.cpp:143-184]()

Sources: [.github/workflows/cifuzz.yml:1-34](), [tools/codecfuzz.cpp:143-184]()

## Benchmarking and Tuning Tools

Beyond CI, the repository contains specialized tools for performance analysis and algorithmic tuning.

### Codec Benchmarking (codecbench.cpp)

`codecbench.cpp` measures the throughput (GB/sec) of the various codecs and filters.

*   **Key Function**: `benchCodecs` reorders a mesh using `meshopt_optimizeVertexCache` and `meshopt_optimizeVertexFetch`, then benchmarks `meshopt_decodeVertexBuffer` and `meshopt_decodeIndexBuffer`. [tools/codecbench.cpp:58-106]()
*   **Filter Benchmarking**: `benchFilters` measures the performance of `meshopt_decodeFilterOct`, `meshopt_decodeFilterQuat`, `meshopt_decodeFilterColor`, and `meshopt_decodeFilterExp`. [tools/codecbench.cpp:108-162]()

Sources: [tools/codecbench.cpp:58-162]()

### Vertex Cache Tuner (vcachetuner.cpp)

`vcachetuner.cpp` is used to find optimal scoring parameters for the vertex cache optimizer.

*   **Logic**: It uses a genetic algorithm or random search to adjust the `VertexScoreTable` (cache scores and valence scores). [tools/vcachetuner.cpp:21-26]()
*   **Optimization**: It calls `meshopt_optimizeVertexCacheTable` to test new score tables against a set of meshes and calculates a fitness score based on the resulting ATVR (Average Transformed Vertex Ratio). [tools/vcachetuner.cpp:210-254]()

Sources: [tools/vcachetuner.cpp:21-254]()

## Data Flow: From Code to Artifacts

The following diagram illustrates how source entities are transformed into CI artifacts and coverage reports.

```mermaid
flowchart LR
    subgraph "Source Entities"
        S_CODE["src/*.cpp\n(Codecs, Simplifier)"]
        S_JS["js/*.js\n(WASM Wrappers)"]
        S_GLTF["gltf/*.cpp\n(gltfpack)"]
    end

    subgraph "CI Processes"
        direction TB
        P_MAKE["Makefile\n(config=coverage)"]
        P_WASI["wasi-sdk\n(WASM Build)"]
        P_CMAKE["CMake\n(MSVC/BasisU)"]
    end

    subgraph "Entities & Artifacts"
        A_GCOV["*.gcov\n(Coverage Reports)"]
        A_WASM["library.wasm\n(WebAssembly)"]
        A_BIN["gltfpack.exe\n(Binary)"]
        A_NPM["meshoptimizer-*.tgz\n(NPM Package)"]
    end

    S_CODE --> P_MAKE --> A_GCOV
    S_CODE & S_JS --> P_WASI --> A_WASM
    S_GLTF --> P_CMAKE --> A_BIN
    A_WASM & S_JS --> A_NPM
```
Sources: [.github/workflows/build.yml:45-49](), [.github/workflows/release.yml:35-44](), [.github/workflows/release.yml:70-86]()

## Quality Metrics and Reporting

### Code Coverage

Coverage is collected during the `unix` and `gltfpack-coverage` jobs.
1.  **Instrumentation**: Code is compiled with `--coverage`.
2.  **Processing**: The `gcov` tool generates `.gcov` files. [.github/workflows/build.yml:47]()
3.  **Reporting**: Results are uploaded to Codecov using the token defined in `secrets.CODECOV_TOKEN`. [.github/workflows/build.yml:49]()
4.  **Configuration**: `.github/codecov.yml` is configured to ignore `demo`, `extern`, and `tools` directories to focus on the core library. [.github/codecov.yml:8-12]()

Sources: [.github/workflows/build.yml:45-50](), [.github/codecov.yml:1-12]()

### Fuzzing Roundtrip Validation

The `codecfuzz.cpp` tool performs roundtrip validation to ensure that any data encoded by the library can be perfectly reconstructed, which is a critical safety check for compression algorithms.

*   **`fuzzRoundtrip`**: Encodes a buffer using `meshopt_encodeVertexBufferLevel` and immediately decodes it with `meshopt_decodeVertexBuffer`, asserting that the result matches the original input. [tools/codecfuzz.cpp:20-44]()

Sources: [tools/codecfuzz.cpp:20-44]()

---

# Page: Glossary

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