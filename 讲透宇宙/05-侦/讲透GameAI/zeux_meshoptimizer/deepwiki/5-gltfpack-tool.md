<!-- source: DeepWiki mcp.deepwiki.com · repo zeux/meshoptimizer · page 5 gltfpack Tool · fetched 2026-11-12 -->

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

