<!-- source: DeepWiki mcp.deepwiki.com · repo google/draco · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- BUILDING.md
- README.md
- cmake/toolchains/i386-ios.cmake
- cmake/toolchains/x86_64-ios.cmake
- javascript/npm/draco3d/README.md
- javascript/npm/draco3dgltf/README.md

</details>



This guide provides instructions for getting started with Draco, a library for compressing and decompressing 3D geometric meshes and point clouds. It covers building the library from source, basic usage through command-line applications, and introduces the available APIs for integration into your projects.

For a general overview of Draco, see [Overview](#1). For detailed information about specific integration methods, see the respective integration pages such as [Web Integration](#4) or [Platform Integrations](#5).

## Draco Build and Usage Workflow

The following diagram illustrates the relationship between the build system, the resulting tools, and the data flow for 3D model compression.

```mermaid
flowchart TD
    subgraph "Build Process"
        CMake["CMake Configuration"]
        BuildLibs["Build Libraries"]
        BuildTools["Build Command-Line Tools"]
    end
    
    subgraph "Compression Workflow"
        Input3D["3D Models\n(OBJ, PLY, STL, glTF)"]
        DracoEncoder["draco_encoder"]
        DracoFile["Compressed .drc file"]
        DracoDecoder["draco_decoder"]
        Output3D["Reconstructed 3D Models"]
        DracoTranscoder["draco_transcoder\n(for glTF)"]
    end
    
    subgraph "Integration Options"
        CPPApp["C++ Application"]
        WebApp["Web Application"]
        UnityApp["Unity Application"]
        MayaApp["Maya Plugin"]
    end
    
    CMake --> BuildLibs
    CMake --> BuildTools
    BuildLibs --> DracoEncoder
    BuildLibs --> DracoDecoder
    BuildLibs --> DracoTranscoder
    BuildLibs --> CPPApp
    BuildLibs --> WebApp
    BuildLibs --> UnityApp
    BuildLibs --> MayaApp
    
    Input3D --> DracoEncoder
    DracoEncoder --> DracoFile
    DracoFile --> DracoDecoder
    DracoDecoder --> Output3D
    Input3D --> DracoTranscoder
    DracoTranscoder --> Output3D
```

Sources: [README.md:71-73](), [README.md:129-133](), [BUILDING.md:20-23](), [BUILDING.md:89-91]()

## Prerequisites

Before building Draco, ensure you have the following prerequisites installed:

- **CMake**: Version 3.12 or newer.
- **C++ Compiler**: Support for C++11 is required for core functionality.
- **Git**: Required for cloning the repository and managing submodules.

For **transcoder support** (optional), you additionally need:
- **C++17 Compiler**: Required for filesystem and modern C++ features [BUILDING.md:191-192]().
- **Submodules**: You must run `git submodule update --init` to pull dependencies like Eigen, TinyGLTF, and gulrak/filesystem [BUILDING.md:80-87]().

Sources: [BUILDING.md:25-30](), [BUILDING.md:80-87](), [BUILDING.md:184-195]()

## Building Draco

Draco uses CMake as its build system. Follow these steps to build Draco from source:

```bash
# Clone the repository
git clone https://github.com/google/draco
cd draco

# Create a build directory
mkdir build_dir && cd build_dir

# Configure CMake
cmake ../

# Build (using make on Linux/Mac or MSBuild on Windows)
cmake --build .
```

For details, see [Building Draco](#2.1).

### Build Configuration Options

You can customize the build by passing flags to CMake.

```mermaid
flowchart TD
    cmake["cmake .. -D[OPTION]"]
    
    subgraph "Library Types"
        static["Static Library\n(Default)"]
        shared["Shared Library\n-DBUILD_SHARED_LIBS=ON"]
    end
    
    subgraph "Features"
        transcoder["Transcoder Support\n-DDRACO_TRANSCODER_SUPPORTED=ON"]
        gltfBitstream["glTF Bitstream Only\n-DDRACO_GLTF_BITSTREAM=ON"]
        tests["Unit Tests\n-DDRACO_TESTS=ON"]
    end
    
    subgraph "Platform Targets"
        wasm["WebAssembly\n-DDRACO_WASM=ON"]
        ios["iOS Builds\n(Use toolchain files)"]
    end
    
    cmake --> static
    cmake --> shared
    cmake --> transcoder
    cmake --> gltfBitstream
    cmake --> tests
    cmake --> wasm
    cmake --> ios
```

Sources: [BUILDING.md:89-93](), [BUILDING.md:164-169](), [BUILDING.md:203-218](), [README.md:74-77](), [cmake/toolchains/x86_64-ios.cmake:24-26]()

## Command-Line Applications

Draco includes several pre-built tools for processing 3D data. For details, see [Command-Line Tools](#2.2).

### Encoding and Decoding
- **`draco_encoder`**: Compresses OBJ, PLY, or STL files into `.drc` files.
- **`draco_decoder`**: Decompresses `.drc` files back into OBJ or PLY.

### glTF Transcoding
The **`draco_transcoder`** [README.md:71-73]() is a specialized tool for converting glTF assets to use Draco compression (`KHR_draco_mesh_compression`). It requires `DRACO_TRANSCODER_SUPPORTED=ON` at build time [BUILDING.md:89-93]().

Sources: [README.md:71-73](), [BUILDING.md:89-93]()

## Integration Methods

### C++ API
Draco provides a high-level C++ API for decoding. The `DecoderBuffer` class is used to wrap raw bitstream data [README.md:122-123]().

### JavaScript and WASM
Draco is widely used in web environments. The team recommends using versioned GStatic URLs to avoid transient errors during releases [README.md:10-15]().

- **GStatic (Recommended)**: `https://www.gstatic.com/draco/versioned/decoders/1.5.7/*` [README.md:19-20]().
- **NPM**: Use `npm install draco3d` for the full library or `npm install draco3dgltf` for a glTF-optimized subset [javascript/npm/draco3d/README.md:43](), [javascript/npm/draco3dgltf/README.md:45]().

### Core API Entities

The following diagram maps the high-level decoding concepts to the C++ classes found in the codebase.

```mermaid
classDiagram
    class DecoderBuffer {
        <<C++ Class>>
        +Init(data, size)
    }
    
    class Decoder {
        <<C++ Class>>
        +DecodeMeshFromBuffer(buffer)
        +DecodePointCloudFromBuffer(buffer)
    }
    
    class PointCloud {
        <<C++ Class>>
        +num_points()
        +attribute(index)
    }
    
    class Mesh {
        <<C++ Class>>
        +num_faces()
    }
    
    DecoderBuffer --> Decoder : "Input"
    Decoder --> Mesh : "Produces"
    Decoder --> PointCloud : "Produces"
    Mesh --|> PointCloud : "Inherits"
```

Sources: [README.md:122-123](), [javascript/npm/draco3d/README.md:57-58]()

## Next Steps

- [Building Draco](#2.1) — Detailed instructions for different platforms.
- [Command-Line Tools](#2.2) — Documentation for encoder, decoder, and transcoder.
- [JavaScript API](#4.1) — Using Draco in web applications.
- [Unity Integration](#5.2) — Information on Unity plugin builds [README.md:130-133]().

---

